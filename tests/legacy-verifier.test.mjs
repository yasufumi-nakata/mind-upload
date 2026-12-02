import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFile } from "node:fs/promises";
import test from "node:test";
import { canonical, hash } from "../participation/ledger.mjs";
import { expected as legacyExpected } from "../participation/tasks-2026-11-30.1.mjs";
import { expected } from "../participation/tasks.mjs";

const legacy = "2026-11-30.1";
const source = new URL("../participation/tasks-2026-11-30.1.mjs", import.meta.url);
const fixture = JSON.parse(await readFile(new URL("./fixtures/participation-2026-11-30.1-results.json", import.meta.url), "utf8"));

test("the frozen verifier reproduces receipts recorded in the public 2026-11-30.1 ledger", () => {
  // Digests of accepted units in participation-ledger at 1976ed14 (Issue #591).
  const receipts = {
    "theory/0": "30a47fe25549ecf9b3f69da7a399b0e98b40e102b181b548866fc3874d45ce65",
    "engram/0": "4b934738d0ff8863f0c4ffef8a9e6ef963f325397cc33a4c7749486c2d1cd769",
    "openri/1": "dac86d6e7ba06929cffbfd45e6452518701f54a243b80262c5b9e27801784c9b",
  };
  for (const [key, digest] of Object.entries(receipts)) {
    const [project, seed] = [key.split("/")[0], Number(key.split("/")[1])];
    assert.equal(hash({ version: legacy, project, seed, result: legacyExpected(project, seed) }), digest, key);
  }
});

test("the frozen verifier matches every recorded 2026-11-30.1 result and stays independent of the catalogue", async () => {
  assert.equal(fixture.version, legacy);
  // The fixture lists the distinct results of seeds 0..255; some seeds of a task share a result.
  for (const [project, digests] of Object.entries(fixture.results)) {
    const actual = new Set(Array.from({ length: 256 }, (_, seed) =>
      createHash("sha256").update(canonical(legacyExpected(project, seed))).digest("hex").slice(0, 16)));
    assert.deepEqual([...actual].sort(), [...digests].sort(), project);
  }
  assert.throws(() => legacyExpected("theory", 256), RangeError);
  assert.doesNotMatch(await readFile(source, "utf8"), /catalog\.json/);
});

test("the served verifier no longer reproduces 2026-11-30.1, so the upgrade must not use it", () => {
  const changed = ["unsolved", "theory", "openri"].filter(project =>
    hash({ version: legacy, project, seed: 0, result: expected(project, 0) })
      !== hash({ version: legacy, project, seed: 0, result: legacyExpected(project, 0) }));
  assert.ok(changed.length > 0);
});
