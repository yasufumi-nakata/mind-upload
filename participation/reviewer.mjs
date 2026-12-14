import {spawnSync} from "node:child_process";
import {randomUUID} from "node:crypto";
import {readFile} from "node:fs/promises";
import {pathToFileURL} from "node:url";
import {openNote, validateEnvelope, validProposalText} from "./seal.mjs";

const repo = "yasufumi-nakata/mind-upload";
const branch = "participation-ledger";
const states = ["pending", "adopted", "declined", "published"];
export const maxBatch = 30;
export const batchInterval = 15000;
const uuid = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;
const help = `編集者用コマンド（Node.js 18以降とGitHub CLI）

  node participation/reviewer.mjs list [pending|adopted|declined|published|all]
  node participation/reviewer.mjs inspect <提案ID> --key <手元の秘密JWKファイル>
  node participation/reviewer.mjs adopt <提案ID>
  node participation/reviewer.mjs decline <提案ID>
  node participation/reviewer.mjs decide <判断ファイル> [--confirm-send]
  node participation/reviewer.mjs publish <提案ID> --key <手元の秘密JWKファイル> --confirm-publication

list は初期状態で編集待ちと採用済みの提案を表示します。
inspect は暗号文を手元で復号し、原稿をこの端末に表示します。
adopt と decline は判断を公式リポジトリに送信します。
decide は判断ファイル（[{"note_id": "<提案ID>", "decision": "adopt"}, ...]、decision は adopt か decline）の
全件を台帳と照合します。--confirm-send がなければ予定だけを表示し、何も送信しません。
指定すると1件ずつ15秒の間隔を空けて送信します。1回に送れるのは30件までです。
publish は採用後に使います。確認フラグを指定すると、復号した原稿と検証用のsaltが公開Issueに掲載されます。
送信後は受付Issueと台帳で判定結果をご確認ください。`;

class ReviewError extends Error {}

function gh(method, args, input) {
  const result = spawnSync("gh", ["api", "--hostname", "github.com", "--method", method, ...args], {
    input, encoding: "utf8", maxBuffer: 16 * 1024 * 1024, windowsHide: true,
  });
  if (result.error?.code === "ENOENT") throw new ReviewError("GitHub CLI（gh）を用意してください。");
  if (result.error || result.status !== 0) throw new Error("github_request_failed");
  return JSON.parse(result.stdout);
}

function readLedger(path) {
  const endpoint = "repos/" + repo + "/contents/" + path + "?ref=" + branch;
  try { return gh("GET", ["-H", "Accept: application/vnd.github.raw+json", endpoint]); }
  catch (e) {
    if (e instanceof ReviewError) throw e;
    throw new ReviewError("公式リポジトリの台帳を取得できませんでした。提案IDと接続をご確認ください。");
  }
}

async function readKey(file) {
  try { return JSON.parse(await readFile(file, "utf8")); }
  catch { throw new ReviewError("指定された秘密JWKファイルを読み取れませんでした。"); }
}

function submit(request) {
  const title = "[mindupload] " + request.id;
  const body = "<!-- mindupload:v2 -->\n" + JSON.stringify(request);
  try {
    const issue = gh("POST", ["repos/" + repo + "/issues", "--input", "-"], JSON.stringify({title, body}));
    if (!Number.isSafeInteger(issue.number) || issue.number <= 0) throw new Error("invalid_issue");
    return "https://github.com/" + repo + "/issues/" + issue.number;
  } catch (e) {
    if (e instanceof ReviewError) throw e;
    throw new ReviewError("受付を確認できませんでした。再送の前に公式リポジトリのIssueで「" + title + "」を検索してください。");
  }
}

function inspectOptions(args) {
  let keyFile;
  let confirmed = false;
  for (let i = 0; i < args.length; i++) {
    if (args[i] === "--key" && !keyFile && args[i + 1] && !args[i + 1].startsWith("--")) keyFile = args[++i];
    else if (args[i] === "--confirm-publication" && !confirmed) confirmed = true;
    else throw new ReviewError(help);
  }
  return {keyFile, confirmed};
}

function safeDisplay(object) {
  // Escape terminal control and direction-changing characters when showing untrusted notes.
  return JSON.stringify(object, null, 2).replace(/[\u007f-\u009f\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069]/gu,
    char => "\\u" + char.charCodeAt(0).toString(16).padStart(4, "0"));
}

async function openRecord(record, key) {
  try { return await openNote(key, record.envelope); }
  catch { throw new ReviewError("復号または原稿ハッシュの照合に失敗しました。対応する秘密JWKをご確認ください。"); }
}

// A note cites the locator of its receipt's catalogue version, which the ledger keeps after a
// later version changes it. Records written before versions were registered use this catalogue.
async function expectedLocator(record, ledger) {
  if (typeof record.version === "string") {
    const tasks = (await ledger("state.json"))?.versions?.[record.version]?.projects;
    const task = Array.isArray(tasks) ? tasks.find(p => p?.id === record.project) : undefined;
    if (typeof task?.locator === "string") return task.locator;
  }
  const catalog = JSON.parse(await readFile(new URL("./catalog.json", import.meta.url), "utf8"));
  return catalog.projects.find(p => p.id === record.project)?.locator;
}

async function checkPublication(record, payload, ledger) {
  if (await expectedLocator(record, ledger) !== payload.locator)
    throw new ReviewError("原稿の出典位置が、この案件のカタログと一致しません。");
  for (const text of [payload.observation, payload.next_check]) {
    if (!validProposalText(text))
      throw new ReviewError("公開文の長さ、URL、制御文字、認証情報に見える文字列をご確認ください。");
  }
}

async function readDecisions(file) {
  try { return JSON.parse(await readFile(file, "utf8")); }
  catch { throw new ReviewError("判断ファイルを読み取れませんでした。JSON の配列でご用意ください。"); }
}

export function checkDecisions(list) {
  if (!Array.isArray(list) || list.length === 0)
    throw new ReviewError("判断ファイルは、1件以上の判断を含む JSON の配列にしてください。");
  if (list.length > maxBatch)
    throw new ReviewError("1回に送れる判断は" + maxBatch + "件までです。判断ファイルを分けてください。");
  const seen = new Set();
  return list.map((item, index) => {
    const where = (index + 1) + "件目";
    if (!item || typeof item !== "object" || Array.isArray(item) ||
        Object.keys(item).sort().join(",") !== "decision,note_id")
      throw new ReviewError(where + "は note_id と decision の2項目だけにしてください（本文は書かないでください）。");
    if (typeof item.note_id !== "string" || !uuid.test(item.note_id))
      throw new ReviewError(where + "の提案IDの形式が正しくありません。");
    if (!["adopt", "decline"].includes(item.decision))
      throw new ReviewError(where + "の decision は adopt か decline にしてください。");
    if (seen.has(item.note_id)) throw new ReviewError(where + "の提案IDが重複しています：" + item.note_id);
    seen.add(item.note_id);
    return {note_id: item.note_id, decision: item.decision};
  });
}

// Checks every decision against the ledger before anything is sent, then sends them one at a time
// with a pause, so the intake workflow is not asked to write the ledger many times at once.
// A failure stops the run and lists what was sent, so the rest can be resent after checking the ledger.
async function runBatch(flags, {ledger, decisionsFromFile, send, show, wait}) {
  const [file, ...rest] = flags;
  if (!file || file.startsWith("--") || rest.length > 1 || (rest.length && rest[0] !== "--confirm-send"))
    throw new ReviewError(help);
  const confirmed = rest[0] === "--confirm-send";
  const decisions = checkDecisions(await decisionsFromFile(file));
  for (const item of decisions) {
    let record;
    try { record = await ledger("notes/" + item.note_id + ".json"); }
    catch (e) {
      if (e instanceof ReviewError) throw e;
      throw new ReviewError("台帳に提案が見つかりません：" + item.note_id + "（何も送信していません）");
    }
    if (record?.note_id !== item.note_id || record.state !== "pending")
      throw new ReviewError("確認待ちではない提案が含まれています：" + item.note_id + "（何も送信していません）");
    if (!validateEnvelope(record.envelope, record.envelope?.kid) ||
        (record.commitment !== undefined && record.commitment !== record.envelope.commitment))
      throw new ReviewError("台帳の暗号文または原稿ハッシュを確認できません：" + item.note_id + "（何も送信していません）");
  }
  const count = decision => decisions.filter(d => d.decision === decision).length;
  show(safeDisplay({decisions: decisions.length, adopt: count("adopt"), decline: count("decline"),
    send: confirmed, interval_seconds: batchInterval / 1000}));
  if (!confirmed) {
    show("送信していません。内容を確かめてから --confirm-send を付けて実行してください。");
    return;
  }
  const sent = [];
  for (const [index, item] of decisions.entries()) {
    if (index > 0) await wait(batchInterval);
    let issue;
    try {
      issue = await send({v: 2, id: randomUUID(), kind: "review", note_id: item.note_id, decision: item.decision});
    } catch (e) {
      show(safeDisplay({sent, unsent: decisions.slice(index)}));
      throw new ReviewError((e instanceof ReviewError ? e.message + "\n" : "") + sent.length +
        "件を送信した後に停止しました。未送信の判断は、台帳で状態を確かめてから送り直してください。");
    }
    sent.push({...item, issue});
    show("編集判断の受付Issue　" + issue + "（" + item.decision + "　" + item.note_id + "）");
  }
  show(sent.length + "件を送信しました。受付Issueと台帳で判定結果をご確認ください。");
}

export async function runReviewer(args, {
  ledger = readLedger, keyFromFile = readKey, send = submit, show = value => console.log(value),
  decisionsFromFile = readDecisions, wait = ms => new Promise(done => setTimeout(done, ms)),
} = {}) {
  const [command, id, ...flags] = args;
  if (!command || command === "--help" || command === "-h") { show(help); return; }
  if (command === "decide") {
    await runBatch(id === undefined ? flags : [id, ...flags], {ledger, decisionsFromFile, send, show, wait});
    return;
  }
  if (command === "list") {
    if (flags.length || (id && id !== "all" && !states.includes(id))) throw new ReviewError(help);
    const state = await ledger("state.json");
    if (!state.notes || Array.isArray(state.notes) || typeof state.notes !== "object")
      throw new ReviewError("台帳の提案一覧を読み取れません。");
    const entries = Object.values(state.notes)
      .filter(n => id === "all" || (id ? n.state === id : ["pending", "adopted"].includes(n.state)))
      .map(n => ({note_id: n.note_id, receipt_id: n.receipt_id, project: n.project, state: n.state}));
    show(safeDisplay(entries));
    return;
  }
  if (!["inspect", "adopt", "decline", "publish"].includes(command) || !id || id.length !== 36 || !uuid.test(id))
    throw new ReviewError(help);
  const {keyFile, confirmed} = inspectOptions(flags);
  if (command === "publish" && !confirmed)
    throw new ReviewError("原稿と検証用のsaltは公開Issueに掲載されます。公開する際は --confirm-publication を指定してください。");
  if (Boolean(keyFile) !== ["inspect", "publish"].includes(command) || (confirmed && command !== "publish"))
    throw new ReviewError(help);

  const record = await ledger("notes/" + id + ".json");
  if (record?.note_id !== id || !states.includes(record.state)) throw new ReviewError("提案IDまたは審査状態が一致しません。");
  if (command === "publish" && record.state !== "adopted") throw new ReviewError("公開は採用済みの提案に対して実行できます。");
  if (["adopt", "decline"].includes(command) && record.state !== "pending") throw new ReviewError("この提案には既に編集判断が記録されています。");
  if (!validateEnvelope(record.envelope, record.envelope?.kid) ||
      (record.commitment !== undefined && record.commitment !== record.envelope.commitment))
    throw new ReviewError("台帳の暗号文または原稿ハッシュを確認できません。");

  const payload = keyFile ? await openRecord(record, await keyFromFile(keyFile)) : undefined;
  if (command === "inspect") {
    show(safeDisplay({note_id: id, receipt_id: record.receipt_id, project: record.project, state: record.state,
      locator: payload.locator, observation: payload.observation, next_check: payload.next_check}));
    return;
  }
  const request = {v: 2, id: randomUUID(), kind: "review", note_id: id, decision: command};
  if (command === "publish") {
    await checkPublication(record, payload, ledger);
    request.payload = payload;
  }
  show("編集判断の受付Issue　" + await send(request));
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  try { await runReviewer(process.argv.slice(2)); }
  catch (e) {
    process.stderr.write((e instanceof ReviewError ? e.message : "編集操作を完了できませんでした。") + "\n");
    process.exitCode = 1;
  }
}
