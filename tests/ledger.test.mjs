import assert from "node:assert/strict";
import { generateKeyPairSync, randomUUID } from "node:crypto";
import test from "node:test";
import publicKey from "../participation/review-key.json" with { type: "json" };
import { applyRequest, checkedResult, initialState, leaseSeconds, projects, requestMarker, retired, version, views } from "../participation/ledger.mjs";
import { eventInput, transact } from "../participation/github-intake.mjs";
import { openNote, sealNote } from "../participation/seal.mjs";

const owner = { author: 75, actor: 75, issue: 100, opened: true, now: 100000, editor: false };
const comment = { ...owner, opened: false };
function request(kind, fields = {}) { return { v: 2, id: randomUUID(), kind, ...fields }; }
function claim(projectList = projects, gpu = true) { return request("claim", { version, projects: projectList, gpu }); }
function answers(jobs) {
  return jobs.map(({project, seed, generation}) => ({project, seed, generation, digest: checkedResult(project,seed).digest}));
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
  const privateText = {locator:"evidence-example",observation:"Synthetic editorial observation.",next_check:"Perform a second synthetic calculation."};
  const pair = generateKeyPairSync("rsa",{modulusLength:3072});
  const testKey = k => ({...k.export({format:"jwk"}),kid:publicKey.kid,alg:"RSA-OAEP-256"});
  const envelope = await sealNote(testKey(pair.publicKey),privateText);
  const payload = await openNote(testKey(pair.privateKey),envelope);
  const posted = await applyRequest(checked.state, request("notes",{items:[{receipt_id,envelope}]}), owner);
  const note_id = posted.reply.notes[0].note_id;
  const original = posted.files["notes/" + note_id + ".json"];
  assert.ok(!JSON.stringify(posted).includes(privateText.observation));
  const decision = (decision,extra={}) => request("review",{decision,note_id,...extra});
  const editor = {...comment,editor:true,loadNote: async () => original};
  await assert.rejects(applyRequest(posted.state,decision("adopt"),comment), /write_permission/);
  await assert.rejects(applyRequest(posted.state,decision("publish",{payload}),editor), /invalid_review_transition/);
  const adopted = await applyRequest(posted.state,decision("adopt"),editor);
  assert.deepEqual(views(adopted.state,owner.now)["published/theory.json"].notes,[]);
  await assert.rejects(applyRequest(adopted.state,decision("publish",{payload:{...payload,observation:"Changed the observation."}}),editor), /commitment_mismatch/);
  const published = await applyRequest(adopted.state,decision("publish",{payload}),editor);
  assert.equal(views(published.state,owner.now)["published/theory.json"].notes[0].observation,privateText.observation);
  const declined = await applyRequest(posted.state,decision("decline"),editor);
  await assert.rejects(applyRequest(declined.state,decision("publish",{payload}),editor), /invalid_review_transition/);
});

test("a retired task is never leased again, yet keeps its register row and review route", async () => {
  assert.deepEqual(retired, ["engram"]);
  assert.ok(!projects.includes("engram"));
  // An older client's `join all` still lists the retired task; the others must be leased.
  const older = await applyRequest(initialState(), claim([...projects, ...retired]), owner);
  assert.deepEqual(older.reply.jobs.map(job => job.project), projects);
  assert.deepEqual((await applyRequest(initialState(), claim(["engram"]), owner)).reply.jobs, []);
  await assert.rejects(applyRequest(initialState(), claim(["unknown-project"]), owner), /invalid_claim/);

  // A receipt accepted before the retirement, as the public register holds today.
  const state = initialState();
  const receipt_id = randomUUID();
  state.units[version + "/engram/0"] = { project:"engram", seed:0, generation:1, backend:"cpu", state:"accepted",
    actor:75, issue:100, receipt_id, digest:checkedResult("engram",0).digest, accepted_at:owner.now };
  const privateText = {locator:"evidence-example",observation:"Synthetic editorial observation.",next_check:"Perform a second synthetic calculation."};
  const pair = generateKeyPairSync("rsa",{modulusLength:3072});
  const testKey = k => ({...k.export({format:"jwk"}),kid:publicKey.kid,alg:"RSA-OAEP-256"});
  const envelope = await sealNote(testKey(pair.publicKey),privateText);
  const payload = await openNote(testKey(pair.privateKey),envelope);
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
  let rev = 0;
  const snapshots = [{"state.json": initialState()}];
  const repo = {
    head: async () => rev,
    read: async (path, revision) => snapshots[revision][path] ?? null,
    commit: async (parent, files) => {
      if (parent !== rev) throw Object.assign(new Error("ref advanced"),{status:422});
      snapshots.push({...snapshots[parent],...files});
      rev++;
    },
  };
  const a = claim(["theory"]), b = claim(["theory"]);
  const ctxB = {...owner,actor:99,author:99,issue:88};
  const [x,y] = await Promise.all([transact(repo,a,owner),transact(repo,b,ctxB)]);
  assert.deepEqual([x.jobs[0].seed,y.jobs[0].seed].sort(),[0,1]);
  assert.deepEqual(await transact(repo,a,owner),x);
  assert.equal(rev,2);
  await assert.rejects(transact(repo,{...a,gpu:false},owner), /request_id_conflict/);
});
