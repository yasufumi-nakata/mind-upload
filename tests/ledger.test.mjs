import assert from "node:assert/strict";
import { generateKeyPairSync, randomUUID } from "node:crypto";
import { cp, mkdtemp, readFile, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import { fileURLToPath, pathToFileURL } from "node:url";
import publicKey from "../participation/review-key.json" with { type: "json" };
import { applyRequest, checkedResult, hash, initialState, leaseSeconds, projects, RequestError, requestMarker, retired, upgrade,
  version, views } from "../participation/ledger.mjs";
import { expected } from "../participation/tasks.mjs";
import { expected as legacyExpected } from "../participation/tasks-2026-11-30.1.mjs";
import { eventInput, transact } from "../participation/github-intake.mjs";
import { openNote, sealNote } from "../participation/seal.mjs";

const owner = { author: 75, actor: 75, issue: 100, opened: true, now: 100000, editor: false };
const comment = { ...owner, opened: false };
function request(kind, fields = {}) { return { v: 2, id: randomUUID(), kind, ...fields }; }
function claim(projectList = projects, gpu = true) { return request("claim", { version, projects: projectList, gpu }); }
function answers(jobs) {
  return jobs.map(({project, seed, generation}) => ({project, seed, generation, digest: checkedResult(project,seed).digest}));
}
// The project list of the clients released before #353 (`git show bfa66ecf:participation/catalog.json`).
const preRetirementClient = ["unsolved", "theory", "leanneuro", "neurocore", "resources", "distributed", "openri", "engram"];
const synthetic = {locator:"evidence-example",observation:"Synthetic editorial observation.",next_check:"Perform a second synthetic calculation."};
let testPair;
// Seal with a throwaway key carrying the official kid, so the ledger accepts the envelope and the test can open it.
async function sealedNote(text = synthetic) {
  testPair ??= generateKeyPairSync("rsa",{modulusLength:3072});
  const testKey = k => ({...k.export({format:"jwk"}),kid:publicKey.kid,alg:"RSA-OAEP-256"});
  const envelope = await sealNote(testKey(testPair.publicKey),text);
  return {envelope, payload: await openNote(testKey(testPair.privateKey),envelope)};
}
function memoryRepo(state) {
  let rev = 0;
  const snapshots = [{"state.json": state}];
  return {
    snapshots,
    head: async () => rev,
    read: async (path, revision) => snapshots[revision][path] ?? null,
    commit: async (parent, files) => {
      if (parent !== rev) throw Object.assign(new Error("ref advanced"),{status:422});
      snapshots.push({...snapshots[parent],...files});
      rev++;
    },
  };
}
// Load a second copy of the intake whose catalogue has the next version, as main would after a catalogue PR.
async function nextRelease(t, change) {
  const folder = await mkdtemp(join(tmpdir(), "mindupload-release-"));
  t.after(() => rm(folder, {recursive: true, force: true}));
  for (const name of ["ledger.mjs", "github-intake.mjs", "tasks.mjs", "tasks-2026-11-30.1.mjs", "challenges.mjs", "challenges.json", "seal.mjs", "review-key.json"]) {
    await cp(fileURLToPath(new URL("../participation/" + name, import.meta.url)), join(folder, name));
  }
  const current = JSON.parse(await readFile(new URL("../participation/catalog.json", import.meta.url), "utf8"));
  await writeFile(join(folder, "catalog.json"), JSON.stringify(change(current)));
  return {ledger: await import(pathToFileURL(join(folder, "ledger.mjs")).href),
    intake: await import(pathToFileURL(join(folder, "github-intake.mjs")).href)};
}

test("every job receives an independent check and a stable public receipt", async () => {
  const leased = await applyRequest(initialState(), claim(), owner);
  const jobs = leased.reply.jobs;
  assert.equal(jobs.length, projects.length);
  assert.equal(jobs.filter(x => x.backend === "gpu")[0].project, "neurocore");
  const submitted = request("results", {items: answers(jobs)});
  const first = await applyRequest(leased.state, submitted, comment);
  const repeat = await applyRequest(first.state, {...submitted,id:randomUUID()}, comment);
  assert.deepEqual(first.reply.receipts, repeat.reply.receipts);
  const files = views(first.state, owner.now);
  for (const r of first.reply.receipts) {
    assert.equal(r.digest, checkedResult(r.project,0).digest);
    assert.equal(files["cases/" + r.project + ".json"].results[0].receipt_id, r.receipt_id);
    assert.equal(files["status.json"].projects.find(p => p.id === r.project).open, 255);
  }
  assert.ok(!JSON.stringify(files).includes('"actor":'));
});

test("an invalid last item leaves every previous unit intact, with no receipts", async () => {
  const leased = await applyRequest(initialState(), claim(), owner);
  const items = answers(leased.reply.jobs);
  items.at(-1).digest = "f".repeat(64);
  await assert.rejects(applyRequest(leased.state, request("results",{items}), comment), /independent_check_failed/);
  assert.ok(Object.values(leased.state.units).every(u => u.state === "leased" && !u.receipt_id));
  await assert.rejects(applyRequest(leased.state, request("results",{items}), {...comment,actor:12}), /original_issue/);
  await assert.rejects(applyRequest(leased.state, request("results",{items}), {...comment,issue:33}), /stale_generation/);
});

test("expiry, reallocation and same-account concurrent rounds", async () => {
  const first = await applyRequest(initialState(), claim(["openri"]), owner);
  const noJobs = await applyRequest(first.state, claim(["openri"]), {...owner,issue:20});
  assert.deepEqual(noJobs.reply.jobs, []);
  const now = owner.now + leaseSeconds;
  await assert.rejects(applyRequest(first.state, request("results",{items:answers(first.reply.jobs)}), {...comment,now}), /lease_expired/);
  const other = { author:11, actor:11, issue:21, opened:true, now };
  const next = await applyRequest(first.state, claim(["openri"]), other);
  assert.equal(next.reply.jobs[0].generation, 2);
  assert.equal(next.reply.jobs[0].seed, first.reply.jobs[0].seed);
  await assert.rejects(applyRequest(next.state, request("results",{items:answers(first.reply.jobs)}), {...comment,now}), /stale_generation/);
});

test("notes stay sealed through adoption; only a writer can publish the original committed fields", async () => {
  const acquired = await applyRequest(initialState(), claim(["theory"]), owner);
  const checked = await applyRequest(acquired.state, request("results",{items:answers(acquired.reply.jobs)}), comment);
  const {receipt_id} = checked.reply.receipts[0];
  const privateText = synthetic;
  const {envelope, payload} = await sealedNote();
  const posted = await applyRequest(checked.state, request("notes",{items:[{receipt_id,envelope}]}), owner);
  const note_id = posted.reply.notes[0].note_id;
  const original = posted.files["notes/" + note_id + ".json"];
  assert.equal(original.version, version);
  assert.ok(!JSON.stringify(posted).includes(privateText.observation));
  const decision = (decision,extra={}) => request("review",{decision,note_id,...extra});
  const editor = {...comment,editor:true,loadNote: async () => original};
  await assert.rejects(applyRequest(posted.state,decision("adopt"),comment), /write_permission/);
  await assert.rejects(applyRequest(posted.state,decision("publish",{payload}),editor), /invalid_review_transition/);
  const adopted = await applyRequest(posted.state,decision("adopt"),editor);
  assert.deepEqual(views(adopted.state,owner.now)["published/theory.json"].notes,[]);
  await assert.rejects(applyRequest(adopted.state,decision("publish",{payload:{...payload,observation:"Changed the observation."}}),editor), /commitment_mismatch/);
  const published = await applyRequest(adopted.state,decision("publish",{payload}),editor);
  const shown = views(published.state,owner.now)["published/theory.json"].notes[0];
  assert.deepEqual([shown.observation, shown.version], [privateText.observation, version]);
  const declined = await applyRequest(posted.state,decision("decline"),editor);
  await assert.rejects(applyRequest(declined.state,decision("publish",{payload}),editor), /invalid_review_transition/);
});

test("a retired task is never leased again, yet keeps its register row and review route", async () => {
  assert.deepEqual(retired, ["engram"]);
  assert.ok(!projects.includes("engram"));
  // A client released before #353 still lists the retired task in `join all`; the others must be leased.
  assert.deepEqual(preRetirementClient, [...projects, ...retired]);
  const older = await applyRequest(initialState(), claim(preRetirementClient), owner);
  assert.deepEqual(older.reply.jobs.map(job => job.project), projects);
  assert.deepEqual((await applyRequest(initialState(), claim(["engram"]), owner)).reply.jobs, []);
  await assert.rejects(applyRequest(initialState(), claim(["unknown-project"]), owner), /invalid_claim/);

  // A receipt accepted before the retirement, as the public register holds today.
  const state = initialState();
  const receipt_id = randomUUID();
  const {result, digest} = checkedResult("engram",0);
  state.units[version + "/engram/0"] = { version, project:"engram", seed:0, generation:1, backend:"cpu", state:"accepted",
    actor:75, issue:100, receipt_id, digest, result, accepted_at:owner.now };
  const privateText = synthetic;
  const {envelope, payload} = await sealedNote();
  const posted = await applyRequest(state, request("notes",{items:[{receipt_id,envelope}]}), owner);
  const note_id = posted.reply.notes[0].note_id;
  const row = views(posted.state,owner.now)["status.json"].projects.find(p => p.id === "engram");
  assert.deepEqual([row.retired,row.open,row.accepted,row.review_pending],[true,0,1,1]);

  const editor = {...comment,editor:true,loadNote: async () => posted.files["notes/" + note_id + ".json"]};
  const adopted = await applyRequest(posted.state, request("review",{decision:"adopt",note_id}), editor);
  const published = await applyRequest(adopted.state, request("review",{decision:"publish",note_id,payload}), editor);
  assert.equal(views(published.state,owner.now)["published/engram.json"].notes[0].observation, privateText.observation);
});

test("events ignore PRs, malformed envelopes, bot echoes and changed issue titles", () => {
  const req = claim();
  const issue = {number:1,user:{id:75},title:"[mindupload] " + req.id,body:requestMarker + JSON.stringify(req)};
  const event = {action:"opened",sender:{id:75,login:"participant"},issue};
  assert.equal(eventInput("issues",event).req.id,req.id);
  assert.equal(eventInput("issues",{...event,issue:{...issue,body:issue.body.replaceAll("\n","\r\n")}}).req.id,req.id);
  for (const change of [{pull_request:{}},{title:"unrelated"},{body:"ordinary issue"},{title:"[mindupload] " + randomUUID()}]) {
    assert.equal(eventInput("issues",{...event,issue:{...issue,...change}}),null);
  }
  assert.equal(eventInput("issues",{...event,sender:{id:41898282}}),null);
});

test("two racing commits and a lost issue reply preserve the allocation and request IDs", async () => {
  const repo = memoryRepo(initialState());
  const a = claim(["theory"]), b = claim(["theory"]);
  const ctxB = {...owner,actor:99,author:99,issue:88};
  const [x,y] = await Promise.all([transact(repo,a,owner),transact(repo,b,ctxB)]);
  assert.deepEqual([x.jobs[0].seed,y.jobs[0].seed].sort(),[0,1]);
  assert.deepEqual(await transact(repo,a,owner),x);
  assert.equal(repo.snapshots.length,3);
  await assert.rejects(transact(repo,{...a,gpu:false},owner), /request_id_conflict/);
});

// The only version a schema-2 ledger ever held.
const legacy = "2026-11-30.1";
// A 2026-11-30.1 ledger as stored before versions were registered: migrated and live receipts, pending notes.
// The digests come from the frozen 2026-11-30.1 verifier, which reproduces every receipt in the public ledger,
// so this is a state that version could actually have produced.
function schemaTwo(commitment) {
  const units = {}, notes = {};
  for (const [project, seed, actor] of [["theory",0,null],["engram",0,null],["openri",1,75]]) {
    const receipt_id = randomUUID();
    units[legacy + "/" + project + "/" + seed] = {project, seed, generation:1, backend:"cpu", state:"accepted", accepted_at:90000,
      receipt_id, digest:hash({version:legacy, project, seed, result:legacyExpected(project, seed)}), actor, issue:actor && 99};
    notes[receipt_id] = {note_id:receipt_id, receipt_id, project, actor, issue:actor && 99, state:"pending", created_at:null, commitment};
  }
  return {schema:2, version:legacy, units, notes};
}

test("the schema-2 ledger of 2026-11-30.1 upgrades in place without losing a receipt or note", async () => {
  const {envelope, payload} = await sealedNote();
  const stored = schemaTwo(envelope.commitment);
  const before = JSON.stringify(stored);
  const upgraded = upgrade(stored);
  assert.equal(JSON.stringify(stored), before);
  assert.equal(upgraded.schema, 3);
  assert.deepEqual(Object.keys(upgraded.units), Object.keys(stored.units));
  for (const u of Object.values(upgraded.units)) {
    assert.equal(u.version, legacy);
    assert.deepEqual(u.result, legacyExpected(u.project, u.seed));
  }
  assert.ok(Object.values(upgraded.notes).every(n => n.version === legacy && n.state === "pending"));
  assert.deepEqual(views(stored, owner.now), views(upgraded, owner.now));
  // A digest the served verifier cannot reproduce stops the upgrade instead of publishing a different result.
  const tampered = schemaTwo(envelope.commitment);
  Object.values(tampered.units)[0].digest = "0".repeat(64);
  await assert.rejects(applyRequest(tampered, claim(["theory"]), owner), e => !(e instanceof RequestError) && /reproduce/.test(e.message));

  // The first request through the intake writes schema 3. The served version differs from 2026-11-30.1,
  // so the same commit closes that version and leases the served version's first seed.
  const repo = memoryRepo(stored);
  assert.equal((await transact(repo, claim(["theory"]), owner)).jobs[0].work_unit_id, version + "/theory/0");
  const migrated = repo.snapshots[1]["state.json"];
  assert.equal(migrated.schema, 3);
  // The intake stamps the switch with the request's own clock.
  assert.ok(Number.isInteger(migrated.versions[legacy].closed_at));
  assert.equal(migrated.versions[version].opened_at, migrated.versions[legacy].closed_at);
  assert.equal(migrated.units[legacy + "/theory/0"].receipt_id, stored.units[legacy + "/theory/0"].receipt_id);
  // An imported note, including one for the retired task, is adopted and published.
  const note_id = Object.values(stored.notes).find(n => n.project === "engram").note_id;
  const editor = {...comment, editor:true, loadNote: async () => ({...stored.notes[note_id], envelope})};
  const adopted = await applyRequest(stored, request("review",{decision:"adopt",note_id}), editor);
  const published = await applyRequest(adopted.state, request("review",{decision:"publish",note_id,payload}), editor);
  assert.equal(views(published.state, owner.now)["published/engram.json"].notes[0].version, legacy);
});

test("a catalogue version bump keeps the intake replying and earlier receipts reviewable", async t => {
  // Under the served version: a verified round with a sealed note, and a second round still in flight.
  const leased = await applyRequest(initialState(), claim(), owner);
  const checked = await applyRequest(leased.state, request("results",{items:answers(leased.reply.jobs)}), comment);
  const theory = checked.reply.receipts.find(r => r.project === "theory");
  const {envelope, payload} = await sealedNote();
  const posted = await applyRequest(checked.state, request("notes",{items:[{receipt_id:theory.receipt_id,envelope}]}), owner);
  const note_id = posted.reply.notes[0].note_id;
  const inflight = await applyRequest(posted.state, claim(["openri"]), {...owner, issue:101});

  // The next version changes a locator, adds seeds to one task and ends another.
  const next = "2026-12-03.1";
  const {ledger, intake} = await nextRelease(t, c => ({...c, version:next, projects:c.projects.filter(p => p.id !== "engram")
    .map(p => p.id === "theory" ? {...p, locator:"evidence-revised"} : p.id === "openri" ? {...p, seeds:300} : p)}));
  const later = owner.now + 60;
  const updateClient = e => e instanceof ledger.RequestError && e.message === "update_client";
  // Old clients receive a reply telling them to update, for a new round and for a round already leased.
  await assert.rejects(ledger.applyRequest(inflight.state, claim(preRetirementClient), {...owner, issue:102, now:later}), updateClient);
  await assert.rejects(ledger.applyRequest(inflight.state, request("results",{items:answers(inflight.reply.jobs)}),
    {...comment, issue:101, now:later}), updateClient);

  // A current client is leased the new version's first seeds; the earlier units keep their IDs.
  const fresh = await ledger.applyRequest(inflight.state, request("claim",{version:next, projects:ledger.projects, gpu:false}),
    {...owner, issue:103, now:later});
  assert.deepEqual(fresh.reply.jobs.map(j => j.work_unit_id), ledger.projects.map(p => next + "/" + p + "/0"));
  assert.deepEqual([fresh.state.versions[version].closed_at, fresh.state.versions[next].opened_at], [later, later]);
  assert.equal(fresh.state.units[version + "/theory/0"].receipt_id, theory.receipt_id);

  // The earlier note is reviewed under its own version's locator, not the revised one.
  const editor = {...comment, editor:true, now:later, loadNote: async () => posted.files["notes/" + note_id + ".json"]};
  const adopted = await ledger.applyRequest(fresh.state, request("review",{decision:"adopt",note_id}), editor);
  await assert.rejects(ledger.applyRequest(adopted.state, request("review",{decision:"publish",note_id,
    payload:{...payload, locator:"evidence-revised"}}), editor), /invalid_publication/);
  const published = await ledger.applyRequest(adopted.state, request("review",{decision:"publish",note_id,payload}), editor);

  const files = ledger.views(published.state, later);
  assert.deepEqual([files["cases/theory.json"].version, files["cases/theory.json"].results], [next, []]);
  const archived = files["cases/" + version + "/theory.json"].results[0];
  assert.deepEqual([archived.receipt_id, archived.result], [theory.receipt_id, checkedResult("theory",0).result]);
  assert.equal(files["published/theory.json"].notes[0].version, version);
  const status = files["status.json"];
  assert.deepEqual([status.version, status.capacity_per_project], [next, null]);
  assert.equal(status.projects.find(p => p.id === "openri").total, 300);
  assert.deepEqual(status.projects.find(p => p.id === "engram"), {id:"engram", retired:true, total:0, accepted:0, leased:0,
    exhausted:0, open:0, review_pending:0, review_adopted:0, published:0});
  assert.deepEqual(status.versions.map(v => [v.version, v.closed_at]), [[version, later], [next, null]]);

  // Through the intake, the first request after the bump replies and archives the closed version in the same commit.
  const repo = memoryRepo(inflight.state);
  await assert.rejects(intake.transact(repo, claim(), {...owner, issue:104}), updateClient);
  const reply = await intake.transact(repo, request("claim",{version:next, projects:["theory"], gpu:false}), {...owner, issue:105});
  assert.equal(reply.jobs[0].work_unit_id, next + "/theory/0");
  const commit = repo.snapshots[1];
  assert.equal(commit["cases/" + version + "/theory.json"].results[0].receipt_id, theory.receipt_id);
  assert.deepEqual([commit["state.json"].version, commit["cases/theory.json"].version], [next, next]);
});
