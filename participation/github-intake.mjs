import { readFile } from "node:fs/promises";
import { pathToFileURL } from "node:url";
import { applyRequest, hash, publicChallenges, replyMarker, requestMarker, RequestError, uuid, views } from "./ledger.mjs";

const repository = "yasufumi-nakata/mind-upload";
const branch = "participation-ledger";
const botId = 41898282;
const titlePrefix = "[mindupload] ";
const kinds = ["claim","results","notes","review","step"];
const delay = ms => new Promise(resolve => setTimeout(resolve, ms));

export function eventInput(eventName, event) {
  const issue = event.issue;
  if (!issue || issue.pull_request || !issue.title.startsWith(titlePrefix) || !uuid.test(issue.title.slice(titlePrefix.length))) return null;
  const opened = eventName === "issues" && event.action === "opened";
  const commented = eventName === "issue_comment" && event.action === "created";
  if (!opened && !commented) return null;
  const message = opened ? issue : event.comment;
  const actor = message?.user?.id;
  if (!Number.isSafeInteger(actor) || actor <= 0 || actor === botId || actor !== event.sender?.id) return null;
  const body = message.body?.replaceAll("\r\n", "\n");
  if (!body?.startsWith(requestMarker) || Buffer.byteLength(body) > 65536) return null;
  let req;
  try { req = JSON.parse(body.slice(requestMarker.length)); } catch { return null; }
  if (!req || req.v !== 2 || !kinds.includes(req.kind) || typeof req.id !== "string" || !uuid.test(req.id)) return null;
  if (opened && issue.title !== titlePrefix + req.id) return null;
  return { req, ctx: { issue: issue.number, author: issue.user.id, actor, login: event.sender.login, opened } };
}

class GitHubError extends Error {
  constructor(method, status) {
    super("GitHub " + method + " returned HTTP " + status);
    this.status = status;
  }
}

class GitHub {
  constructor(token) { this.token = token; }

  async api(method, path, data, raw = false) {
    const response = await fetch("https://api.github.com/repos/" + repository + path, {
      method, redirect: "error", signal: AbortSignal.timeout(45000),
      headers: { Authorization: "Bearer " + this.token,
        Accept: raw ? "application/vnd.github.raw+json" : "application/vnd.github+json",
        "Content-Type": "application/json", "X-GitHub-Api-Version": "2022-11-28" },
      body: data === undefined ? undefined : JSON.stringify(data)
    });
    if (!response.ok) throw new GitHubError(method, response.status);
    return response.json();
  }

  async read(path, rev, optional = false) {
    try { return await this.api("GET", "/contents/" + path + "?ref=" + rev, undefined, true); }
    catch (e) { if (optional && e.status === 404) return null; throw e; }
  }

  async head() { return (await this.api("GET", "/git/ref/heads/" + branch)).object.sha; }

  async commit(parent, files, message) {
    const base = await this.api("GET", "/git/commits/" + parent);
    const tree = Object.entries(files).map(([path, value]) => ({
      path, mode: "100644", type: "blob", content: JSON.stringify(value) + "\n"
    }));
    const nextTree = await this.api("POST", "/git/trees", { base_tree: base.tree.sha, tree });
    const next = await this.api("POST", "/git/commits", { message, tree: nextTree.sha, parents: [parent] });
    // Ref updates must be fast-forwards. A concurrent writer wins intact and we replay against its snapshot.
    await this.api("PATCH", "/git/refs/heads/" + branch, { sha: next.sha, force: false });
  }

  async editor(login) {
    try {
      const { permission } = await this.api("GET", "/collaborators/" + encodeURIComponent(login) + "/permission");
      return ["write", "maintain", "admin"].includes(permission);
    } catch (e) {
      if (e.status === 404) return false;
      throw e;
    }
  }

  async reply(issue, reply) {
    const body = replyMarker + JSON.stringify(reply);
    const path = "/issues/" + issue + "/comments";
    for (let page = 1; ; page++) {
      const comments = await this.api("GET", path + "?per_page=100&page=" + page);
      if (comments.some(c => c.user?.id === botId && c.body === body)) return;
      if (comments.length < 100) break;
    }
    await this.api("POST", path, { body });
  }
}

async function updateLedger(repo, update) {
  for (let attempt = 0; attempt < 10; attempt++) {
    const rev = await repo.head();
    try {
      return await update(rev);
    } catch (e) {
      if (![409,422].includes(e.status) || await repo.head() === rev) throw e;
      await delay(100 + Math.random() * Math.min(3500, 250 * (attempt + 1)));
    }
  }
  throw new Error("Ledger changed repeatedly; rerun this workflow.");
}

export function publishChallenges(repo) {
  return updateLedger(repo, async rev => {
    const [state, published] = await Promise.all([repo.read("state.json", rev), repo.read("challenges.json", rev, true)]);
    const board = publicChallenges(state);
    if (hash(board) !== hash(published)) {
      await repo.commit(rev, {"challenges.json": board}, "検算済みケースから公開課題の一覧を更新");
    }
  });
}

export function transact(repo, req, ctx) {
  const key = "requests/" + ctx.issue + "/" + ctx.actor + "/" + req.id + ".json";
  const fingerprint = hash(req);
  return updateLedger(repo, async rev => {
    const saved = await repo.read(key, rev, true);
    if (saved) {
      if (saved.fingerprint !== fingerprint) throw new RequestError("request_id_conflict");
      return saved.reply;
    }
    const [before, published] = await Promise.all([repo.read("state.json", rev), repo.read("challenges.json", rev, true)]);
    const now = Math.floor(Date.now() / 1000);
    const { state, files, reply } = await applyRequest(before, req, {
      ...ctx, now, loadNote: id => repo.read("notes/" + id + ".json", rev)
    });
    const priorViews = views(before, now);
    for (const [path, output] of Object.entries(views(state, now))) {
      if (path === "challenges.json" && published) {
        // An intake run started before a release may still be processing a step.
        // Keep the other challenges exactly as the latest release published them.
        if (req.kind === "step") {
          const entries = new Map(published.challenges.map(entry => [entry.id, entry]));
          entries.set(req.challenge, output.challenges.find(entry => entry.id === req.challenge));
          files[path] = {challenges: [...entries.values()]};
        }
      } else if (path === "status.json" || path === "challenges.json" || JSON.stringify(output) !== JSON.stringify(priorViews[path])) {
        files[path] = output;
      }
    }
    files["state.json"] = state;
    files[key] = { fingerprint, reply };
    await repo.commit(rev, files, "参加受付 #" + ctx.issue + " " + req.kind);
    return reply;
  });
}

async function main() {
  if (process.env.GITHUB_REPOSITORY !== repository || !process.env.GITHUB_TOKEN) throw new Error("Official repository required");
  const repo = new GitHub(process.env.GITHUB_TOKEN);
  if (process.env.GITHUB_EVENT_NAME === "push" && process.env.GITHUB_REF === "refs/heads/main") {
    await publishChallenges(repo);
    return;
  }
  const event = JSON.parse(await readFile(process.env.GITHUB_EVENT_PATH, "utf8"));
  const input = eventInput(process.env.GITHUB_EVENT_NAME, event);
  if (!input) return;
  const { req, ctx } = input;
  // Retrying a lost POST acknowledgement is safe because both the ledger request
  // and the bot reply can be found at the official repository before writing again.
  for (let attempt = 0; ; attempt++) {
    try {
      ctx.editor = req.kind === "review" && await repo.editor(ctx.login);
      let response;
      try { response = await transact(repo, req, ctx); }
      catch (e) {
        if (!(e instanceof RequestError)) throw e;
        response = { v: 2, kind: req.kind, id: req.id, error: e.message };
      }
      await repo.reply(ctx.issue, response);
      if (!response.error && ((req.kind === "results" && response.batch_complete)
          || (req.kind === "claim" && response.jobs.length === 0)
          || (ctx.opened && ["notes","review","step"].includes(req.kind)))) {
        await repo.api("PATCH", "/issues/" + ctx.issue, { state: "closed", state_reason: "completed" });
      }
      break;
    } catch (e) {
      const transient = ["TypeError","TimeoutError","AbortError"].includes(e.name)
        || [408,429,500,502,503,504].includes(e.status);
      if (!transient || attempt >= 3) throw e;
      await delay(1000 * 2 ** attempt);
    }
  }
  console.log("Processed issue #" + ctx.issue + " (" + req.kind + ").");
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main().catch(e => { console.error(e.message); process.exitCode = 1; });
}
