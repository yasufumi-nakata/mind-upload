import assert from "node:assert/strict";
import { generateKeyPairSync, randomUUID } from "node:crypto";
import { mkdir, mkdtemp, readFile, rm, stat, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";
import publicKey from "../participation/review-key.json" with { type: "json" };
import { BatchError, exportNotes, insideRepository, parseArgs } from "../participation/review-batch.mjs";
import { sealNote } from "../participation/seal.mjs";

const version = "2026-12-02.1";
const pair = generateKeyPairSync("rsa", { modulusLength: 3072 });
const jwk = key => ({ ...key.export({ format: "jwk" }), kid: publicKey.kid, alg: "RSA-OAEP-256" });

async function ledgerWith(notes) {
  const folder = await mkdtemp(join(tmpdir(), "mindupload-review-ledger-"));
  await mkdir(join(folder, "notes"));
  const state = { schema: 3, version, versions: { [version]: { projects: [
    { id: "theory", seeds: 256, locator: "evidence-example" }, { id: "openri", seeds: 256, locator: "evidence-example" }] } },
  units: {}, notes: {} };
  let seed = 0;
  for (const { project, text, locator = "evidence-example", noteState = "pending" } of notes) {
    const receipt_id = randomUUID(), note_id = randomUUID();
    state.units[`${version}/${project}/${seed}`] = { version, project, seed, state: "accepted", receipt_id, result: { seed } };
    const envelope = await sealNote(jwk(pair.publicKey), { locator, ...text });
    state.notes[note_id] = { note_id, receipt_id, version, project, actor: 75, issue: 9, state: noteState, created_at: 1000 + seed,
      commitment: envelope.commitment };
    await writeFile(join(folder, "notes", note_id + ".json"), JSON.stringify({ ...state.notes[note_id], envelope }));
    seed++;
  }
  await writeFile(join(folder, "state.json"), JSON.stringify(state));
  return folder;
}

const note = (observation, next_check) => ({ observation, next_check });

test("decrypts pending notes on this device, checks them and marks repeats", async t => {
  const ledgerDir = await ledgerWith([
    { project: "theory", text: note("Inputs 1 and -6 separate every coefficient pair (R05).", "Repeat with width-two bins to test M1 identifiability.") },
    { project: "theory", text: note("Inputs 1 and -6 separate every coefficient pair (R05).", "Repeat with width-two bins to test M1 identifiability.") },
    { project: "theory", text: note("Inputs 1 and -6 separate every coefficient pair (R05)!", "Repeat with width-two bins to test M1 identifiability!") },
    { project: "openri", text: note("The printed value 0.00 matches the exact fraction.", "Check two printed precisions for the same test."), locator: "elsewhere" },
    { project: "openri", text: note("An adopted note stays out of the pending sheet.", "Nothing to check for this adopted note."), noteState: "adopted" },
  ]);
  const keyFile = join(ledgerDir, "editor.jwk");
  await writeFile(keyFile, JSON.stringify(jwk(pair.privateKey)));
  const out = await mkdtemp(join(tmpdir(), "mindupload-review-out-"));
  t.after(() => Promise.all([rm(ledgerDir, { recursive: true, force: true }), rm(out, { recursive: true, force: true })]));

  const summary = await exportNotes({ key: keyFile, out, state: "pending", ledgerDir });
  assert.equal(summary.notes, 4);
  assert.equal(summary.decrypted, 4);
  assert.equal(summary.duplicates, 1);
  assert.equal(summary.similar, 1);
  assert.deepEqual(summary.problems, { locator_mismatch: 1 });
  assert.equal(summary.with_plan_ids, 3);
  const sheet = JSON.parse(await readFile(join(out, "review.json"), "utf8"));
  const theory = sheet.notes.filter(n => n.project === "theory");
  assert.deepEqual(theory[0].plan_ids, ["M1", "R05"]);
  assert.equal(theory[1].duplicate_of, theory[0].note_id);
  assert.equal(theory[2].similar_to.note_id, theory[0].note_id);
  assert.deepEqual(theory[0].result, { seed: 0 });
  for (const name of ["review.json", "review.md"]) assert.equal((await stat(join(out, name))).mode & 0o777, 0o600);
  assert.match(await readFile(join(out, "review.md"), "utf8"), /公開リポジトリに入れないでください/);
});

test("a different key leaves every note unread instead of failing the sheet", async t => {
  const ledgerDir = await ledgerWith([{ project: "theory", text: note("A note sealed for the editor key.", "Only that key can read it.") }]);
  const other = generateKeyPairSync("rsa", { modulusLength: 3072 });
  const keyFile = join(ledgerDir, "other.jwk");
  await writeFile(keyFile, JSON.stringify(jwk(other.privateKey)));
  const out = await mkdtemp(join(tmpdir(), "mindupload-review-out-"));
  t.after(() => Promise.all([rm(ledgerDir, { recursive: true, force: true }), rm(out, { recursive: true, force: true })]));
  const summary = await exportNotes({ key: keyFile, out, state: "all", ledgerDir });
  assert.deepEqual([summary.decrypted, summary.problems], [0, { decrypt_failed: 1 }]);
});

test("the sheet is never written inside the repository, and options are strict", async () => {
  const repository = fileURLToPath(new URL("..", import.meta.url));
  assert.equal(insideRepository(repository), true);
  assert.equal(insideRepository(join(repository, ".claude", "review")), true);
  assert.equal(insideRepository(tmpdir()), false);
  await assert.rejects(exportNotes({ key: "missing.jwk", out: join(repository, "review"), state: "pending" }), BatchError);
  assert.throws(() => parseArgs(["--key", "k.jwk"]), BatchError);
  assert.throws(() => parseArgs(["--key", "k.jwk", "--out", "o", "--state", "rejected"]), BatchError);
  assert.deepEqual(parseArgs(["--key", "k.jwk", "--out", "o", "--ledger-dir", "l"]),
    { key: "k.jwk", out: "o", state: "pending", ref: "origin/participation-ledger", ledgerDir: "l" });
});
