import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";
import {createCipheriv, createDecipheriv, createPrivateKey, createPublicKey, privateDecrypt, publicEncrypt,
  randomBytes, webcrypto} from "node:crypto";
import {before, test} from "node:test";
import {fileURLToPath} from "node:url";
import {commitmentFor, openNote, sealNote, validateEnvelope} from "../participation/seal.mjs";
import {batchInterval, maxBatch, runReviewer} from "../participation/reviewer.mjs";

const kid = "editor-test";
const note = {locator: "evidence-example", observation: "参加者の分割ごとに合成結果が変わりました。",
  next_check: "別のシードで分母と正答数を独立に再計算します。"};
const noteId = "d93d3716-5ce6-43fe-bf02-f5fb528e3480";
let publicJwk, privateJwk, envelope;
before(async () => {
  const keys = await webcrypto.subtle.generateKey({name: "RSA-OAEP", modulusLength: 3072,
    publicExponent: new Uint8Array([1, 0, 1]), hash: "SHA-256"}, true, ["encrypt", "decrypt", "wrapKey", "unwrapKey"]);
  publicJwk = {...await webcrypto.subtle.exportKey("jwk", keys.publicKey), kid};
  privateJwk = {...await webcrypto.subtle.exportKey("jwk", keys.privateKey), kid};
  envelope = await sealNote(publicJwk, note);
});

test("salted SHA-256 matches the UTF-8 JSON array including quotes, newlines and combining marks", async () => {
  const payload = {salt: "AAECAwQFBgcICQoLDA0ODw", locator: "evidence-example",
    observation: "参加者ごとの観察 🧠", next_check: '二重引用符" と改行\n、e\u0301 を確認します。'};
  assert.equal(await commitmentFor(payload), "fe7fea052b2accc9ec65be4d27abdaa099c670aa74fd1a6735827530a1af27f7");
  await assert.rejects(commitmentFor({...payload, salt: payload.salt + "="}));
  await assert.rejects(commitmentFor({...payload, extra: true}));
});

test("independent OAEP-SHA256 and AES-256-GCM decoders open the browser wire format", async () => {
  assert.deepEqual(Object.keys(envelope).sort(), ["v", "kid", "ek", "iv", "ct", "commitment"].sort());
  assert.equal(validateEnvelope(envelope, kid), true);
  const key = privateDecrypt({key: createPrivateKey({key: privateJwk, format: "jwk"}), oaepHash: "sha256"},
    Buffer.from(envelope.ek, "base64url"));
  assert.equal(key.length, 32);
  const ciphertext = Buffer.from(envelope.ct, "base64url");
  const decipher = createDecipheriv("aes-256-gcm", key, Buffer.from(envelope.iv, "base64url"));
  decipher.setAuthTag(ciphertext.subarray(-16));
  const payload = JSON.parse(Buffer.concat([decipher.update(ciphertext.subarray(0, -16)), decipher.final()]).toString());
  assert.deepEqual(await openNote(privateJwk, envelope), payload);
  assert.deepEqual(payload, {salt: payload.salt, ...note});
  assert.equal(Buffer.from(payload.salt, "base64url").length, 16);
  assert.equal(envelope.commitment, await commitmentFor(payload));
  assert.doesNotMatch(JSON.stringify(envelope), /evidence-example|参加者|next_check/);
  const again = await sealNote(publicJwk, note);
  for (const field of ["ek", "iv", "ct", "commitment"]) assert.notEqual(again[field], envelope[field]);
});

test("accepts RSA JWKs with encrypt/decrypt usages, and rejects private or undersized submission keys", async () => {
  const encrypted = await sealNote({...publicJwk, key_ops: ["encrypt"]}, note);
  const decrypted = await openNote({...privateJwk, key_ops: ["decrypt"]}, encrypted);
  assert.equal(decrypted.observation, note.observation);
  await assert.rejects(sealNote(privateJwk, note));
  await assert.rejects(sealNote({...publicJwk, n: publicJwk.n.slice(0, 340)}, note));
  await assert.rejects(sealNote(publicJwk, {...note, file: "extra"}));
  await assert.rejects(openNote({...privateJwk, kid: "another-key"}, encrypted));
});

test("sealing checks short original text on this device and trims outer whitespace", async () => {
  const encrypted = await sealNote(publicJwk, {...note, observation: "  " + note.observation + "\n"});
  assert.equal((await openNote(privateJwk, encrypted)).observation, note.observation);
  for (const text of ["🧠".repeat(9), "🧠".repeat(601), "  https://example.com/  ",
    "An example -----BEGIN PRIVATE KEY-----", "An example github_pat_abcdefghijklmno",
    "A hidden\u001b control character", "Direction\u202e change example"]) {
    await assert.rejects(sealNote(publicJwk, {...note, observation: text}));
    await assert.rejects(sealNote(publicJwk, {...note, next_check: text}));
  }
  for (const length of [10, 600]) {
    const text = "🧠".repeat(length);
    assert.equal((await openNote(privateJwk, await sealNote(publicJwk, {...note, observation: text}))).observation, text);
  }
});

test("envelope validation rejects extra fields, invalid lengths and noncanonical base64url", async () => {
  assert.equal(validateEnvelope(null, kid), false);
  assert.equal(validateEnvelope(envelope, "unknown"), false);
  for (const change of [{v: "1"}, {extra: note.observation}, {ct: envelope.ct + "="}, {iv: "A".repeat(15)},
    {iv: "A".repeat(15) + "+"}, {ek: "A".repeat(511)}, {ct: "A".repeat(22)}, {ct: "A".repeat(22) + "B"},
    {ct: "A".repeat(23000)}, {commitment: "G".repeat(64)}]) {
    assert.equal(validateEnvelope({...envelope, ...change}, kid), false);
  }
  const flip = value => (value[0] === "A" ? "B" : "A") + value.slice(1);
  for (const field of ["ek", "iv", "ct"]) {
    await assert.rejects(openNote(privateJwk, {...envelope, [field]: flip(envelope[field])}));
  }
  await assert.rejects(openNote(privateJwk, {...envelope, commitment: "0".repeat(64)}), /commitment_mismatch/);
});

test("stdin command emits just the envelope and keeps rejected input out of diagnostics", async () => {
  const cli = fileURLToPath(new URL("../participation/seal.mjs", import.meta.url));
  const run = input => spawnSync(process.execPath, [cli], {encoding: "utf8", input: JSON.stringify(input)});
  const good = run({key: publicJwk, note});
  assert.equal(good.status, 0);
  assert.equal(good.stderr, "");
  assert.equal((await openNote(privateJwk, JSON.parse(good.stdout))).next_check, note.next_check);
  const bad = run({key: privateJwk, note: {...note, observation: "private-sentinel"}});
  assert.equal(bad.status, 1);
  assert.equal(bad.stdout, "");
  assert.ok(bad.stderr && !bad.stderr.includes("sentinel") && !bad.stderr.includes(privateJwk.d));
});

test("editor lookup, local inspection, adoption and explicit publication use separate operations", async () => {
  const record = {note_id: noteId, receipt_id: "fixture-receipt", project: "neurocore", state: "pending",
    envelope, commitment: envelope.commitment};
  const sent = [], shown = [], paths = [];
  let keyReads = 0;
  const io = {ledger: path => {
    paths.push(path);
    if (path === "state.json") return {notes: {[noteId]: record}};
    assert.equal(path, "notes/" + noteId + ".json");
    return record;
  }, keyFromFile: () => {keyReads++; return privateJwk;}, send: request => {sent.push(request); return "fixture";},
    show: value => shown.push(value)};
  const run = (...args) => runReviewer(args, io);
  await run("list");
  assert.equal(JSON.parse(shown.at(-1))[0].note_id, noteId);
  assert.ok(!shown.at(-1).includes("envelope"));
  await run("inspect", noteId, "--key", "private.jwk");
  assert.equal(JSON.parse(shown.at(-1)).observation, note.observation);
  assert.ok(!shown.at(-1).includes('"salt"'));
  await assert.rejects(run("publish", noteId, "--key", "private.jwk", "--confirm-publication"));
  assert.equal(sent.length, 0);
  await run("adopt", noteId);
  await run("decline", noteId);
  assert.equal(keyReads, 1);
  for (const request of sent) {
    assert.deepEqual(Object.keys(request).sort(), ["v", "id", "kind", "note_id", "decision"].sort());
    assert.equal(request.v, 2);
    assert.equal(request.kind, "review");
    assert.equal(request.note_id, noteId);
  }
  assert.deepEqual(sent.map(r => r.decision), ["adopt", "decline"]);
  record.state = "adopted";
  await assert.rejects(run("adopt", noteId));
  await assert.rejects(run("publish", noteId, "--key", "private.jwk"));
  await assert.rejects(run("publish", noteId, "--confirm-publication"));
  assert.equal(sent.length, 2);
  await run("publish", noteId, "--key", "private.jwk", "--confirm-publication");
  assert.equal(sent.at(-1).decision, "publish");
  assert.equal(await commitmentFor(sent.at(-1).payload), record.commitment);
  assert.equal(sent.at(-1).payload.observation, note.observation);
  assert.ok(!JSON.stringify(sent).includes(privateJwk.d));
  assert.ok(paths.includes("state.json"));
});

test("publication checks the ledger commitment, expected source locator and short prose before sending", async () => {
  let record = {note_id: noteId, project: "neurocore", state: "adopted", envelope, commitment: "0".repeat(64)};
  let sends = 0;
  const io = {ledger: () => record, keyFromFile: () => privateJwk, send: () => {sends++;}, show() {}};
  const publish = () => runReviewer(["publish", noteId, "--key", "private.jwk", "--confirm-publication"], io);
  await assert.rejects(publish());
  for (const patch of [{locator: "another-source"}, {observation: "https://example.com/"}]) {
    // Another implementation can encrypt arbitrary prose with the public key.
    const payload = {salt: randomBytes(16).toString("base64url"), ...note, ...patch};
    const aes = randomBytes(32), iv = randomBytes(12);
    const cipher = createCipheriv("aes-256-gcm", aes, iv);
    const ct = Buffer.concat([cipher.update(JSON.stringify(payload)), cipher.final(), cipher.getAuthTag()]);
    const ek = publicEncrypt({key: createPublicKey({key: publicJwk, format: "jwk"}), oaepHash: "sha256"}, aes);
    const changed = {v: 1, kid, ek: ek.toString("base64url"), iv: iv.toString("base64url"),
      ct: ct.toString("base64url"), commitment: await commitmentFor(payload)};
    record = {...record, envelope: changed, commitment: changed.commitment};
    await assert.rejects(publish());
  }
  assert.equal(sends, 0);
});

test("publication of a note from an earlier catalogue version checks that version's locator", async () => {
  // The local catalogue may have moved on; the ledger keeps the locator of the receipt's own version.
  const earlier = {...note, locator: "evidence-earlier"};
  const sealed = await sealNote(publicJwk, earlier);
  const record = {note_id: noteId, project: "neurocore", state: "adopted", version: "2026-01-01.1", envelope: sealed,
    commitment: sealed.commitment};
  const registry = locator => ({versions: {"2026-01-01.1": {projects: [{id: "neurocore", seeds: 256, locator}]}}});
  const sent = [];
  const publish = state => runReviewer(["publish", noteId, "--key", "private.jwk", "--confirm-publication"], {
    ledger: path => path === "state.json" ? state : record, keyFromFile: () => privateJwk,
    send: request => {sent.push(request); return "fixture";}, show() {}});
  await assert.rejects(publish(registry("evidence-example")));
  assert.equal(sent.length, 0);
  await publish(registry("evidence-earlier"));
  assert.equal(sent.at(-1).payload.locator, "evidence-earlier");
});

test("batch decisions are checked against the ledger before any is sent, and sent only with confirmation", async () => {
  const ids = ["11111111-1111-4111-8111-111111111111", "22222222-2222-4222-8222-222222222222",
    "33333333-3333-4333-8333-333333333333"];
  const records = Object.fromEntries(ids.map(id => [id, {note_id: id, project: "neurocore", state: "pending",
    envelope, commitment: envelope.commitment}]));
  const decisions = [{note_id: ids[0], decision: "adopt"}, {note_id: ids[1], decision: "decline"},
    {note_id: ids[2], decision: "adopt"}];
  const sent = [], shown = [], waits = [];
  let failAt = -1;
  const io = {
    ledger: path => {
      const record = records[path.replace(/^notes\/|\.json$/gu, "")];
      if (!record) throw new Error("missing");
      return record;
    },
    decisionsFromFile: () => structuredClone(decisions),
    send: request => {
      if (sent.length === failAt) throw new Error("network");
      sent.push(request);
      return "issue-" + sent.length;
    },
    show: value => shown.push(value), wait: ms => {waits.push(ms);}, keyFromFile: () => assert.fail("no key is read"),
  };
  const run = (...args) => runReviewer(["decide", ...args], io);

  await run("decisions.json");
  assert.equal(sent.length, 0);
  assert.deepEqual(JSON.parse(shown[0]), {decisions: 3, adopt: 2, decline: 1, send: false, interval_seconds: 15});

  await run("decisions.json", "--confirm-send");
  assert.deepEqual(sent.map(r => [r.note_id, r.decision]), decisions.map(d => [d.note_id, d.decision]));
  for (const request of sent) {
    assert.deepEqual(Object.keys(request).sort(), ["v", "id", "kind", "note_id", "decision"].sort());
    assert.equal(request.kind, "review");
  }
  assert.deepEqual(waits, [batchInterval, batchInterval]);

  // One decided note blocks the whole run before anything is sent.
  sent.length = 0;
  records[ids[2]] = {...records[ids[2]], state: "adopted"};
  await assert.rejects(run("decisions.json", "--confirm-send"), /33333333/u);
  assert.equal(sent.length, 0);
  records[ids[2]] = {...records[ids[2]], state: "pending"};

  // A failed send stops the run and lists the unsent decisions.
  failAt = 1;
  shown.length = 0;
  await assert.rejects(run("decisions.json", "--confirm-send"), /1件を送信した後に停止/u);
  assert.equal(sent.length, 1);
  assert.deepEqual(JSON.parse(shown.at(-1)).unsent.map(d => d.note_id), ids.slice(1));
  failAt = -1;

  // Malformed files, extra fields that could carry note text, duplicates, unknown flags and oversize batches.
  sent.length = 0;
  const reject = async (list, ...flags) => {
    io.decisionsFromFile = () => list;
    await assert.rejects(run("decisions.json", ...flags));
  };
  await reject({});
  await reject([]);
  await reject([{note_id: ids[0], decision: "publish"}]);
  await reject([{note_id: "not-an-id", decision: "adopt"}]);
  await reject([{note_id: ids[0], decision: "adopt", observation: "本文"}]);
  await reject([decisions[0], decisions[0]]);
  await reject(decisions, "--confirm-publication");
  await reject(Array.from({length: maxBatch + 1}, (_, i) =>
    ({note_id: "44444444-4444-4444-8444-" + String(i).padStart(12, "0"), decision: "decline"})));
  io.decisionsFromFile = () => decisions;
  await assert.rejects(runReviewer(["decide"], io));
  await assert.rejects(run("--confirm-send"));
  assert.equal(sent.length, 0);
});
