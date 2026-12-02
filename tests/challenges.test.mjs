import assert from "node:assert/strict";
import { randomUUID } from "node:crypto";
import test from "node:test";
import catalogue from "../participation/challenges.json" with { type: "json" };
import { applyStep, evaluateStep, initialClasses, pairs, parity, summarize, validDefinition } from "../participation/challenges.mjs";
import { applyRequest, challenges, initialState, publicChallenges, views } from "../participation/ledger.mjs";
import { eventInput, publishChallenges, transact } from "../participation/github-intake.mjs";
import { expected as legacyExpected } from "../participation/tasks-2026-11-30.1.mjs";
import { boardFromDefinitions, checkStep, readBoard, stepDraft } from "../assets/contribute-challenge.js";

const def = catalogue.challenges[0];
const visitor = { issue: 700, author: 9, actor: 9, login: "solver-one", opened: true, now: 5000 };
const step = (fields, id = randomUUID()) => ({ v: 2, kind: "step", id, ...fields });

function memoryRepo(state) {
  let rev = 0;
  const snapshots = [{ "state.json": state }];
  return {
    snapshots,
    head: async () => rev,
    read: async (path, revision) => snapshots[revision][path] ?? null,
    commit: async (parent, files) => {
      if (parent !== rev) throw Object.assign(new Error("ref advanced"), { status: 422 });
      snapshots.push({ ...snapshots[parent], ...files });
      rev++;
    },
  };
}

test("every curated challenge is valid and starts from the verified case it cites", () => {
  assert.equal(challenges.size, catalogue.challenges.length);
  assert.ok(catalogue.challenges.every(validDefinition));
  // 2026-11-30.1/leanneuro/0: eight states and masks seed & 7 = 0 and (seed >> 3) & 7 = 0.
  assert.equal(def.source.work_unit_id, "2026-11-30.1/leanneuro/0");
  const verified = legacyExpected("leanneuro", 0);
  assert.equal(verified.states, def.states.length);
  assert.equal(verified.joint_pairs, pairs(def.states.length));
  assert.deepEqual(def.existing_masks, [0 & 7, (0 >> 3) & 7]);
  const start = summarize(def, initialClasses(def));
  assert.deepEqual([start.status, start.total_pairs, start.remaining_pairs], ["open", 28, 28]);
  assert.deepEqual(start.open_classes.map(c => c.class), ["r"]);
});

test("a parity observation is checked by enumerating the class, and parts compose into the whole", () => {
  assert.deepEqual([parity(5, 1), parity(5, 4), parity(5, 5), parity(6, 7)], [1, 1, 0, 0]);
  let classes = initialClasses(def);
  for (const [mask, error] of [[0, "invalid_mask"], [8, "invalid_mask"], [1.5, "invalid_mask"]]) {
    assert.equal(evaluateStep(def, classes, "r", mask).error, error);
  }
  assert.equal(evaluateStep(def, classes, "r1", 1).error, "unknown_class");
  assert.equal(evaluateStep(def, classes, "x", 1).error, "unknown_class");
  const first = applyStep(def, classes, "r", 1, "step-1");
  assert.equal(first.separated.length, 16);
  assert.deepEqual(first.groups, [[0, 2, 4, 6], [1, 3, 5, 7]]);
  classes = first.classes;
  assert.equal(summarize(def, classes).remaining_pairs, 12);
  assert.equal(evaluateStep(def, classes, "r", 2).error, "class_not_open");
  // Mask 1 reads the same value for every state of r0, so it cannot split that class.
  assert.equal(evaluateStep(def, classes, "r0", 1).error, "no_progress");
  // Independent sub-challenges: r0 and r1 can be solved by different participants in any order.
  for (const [id, mask] of [["r1", 2], ["r0", 2], ["r00", 4], ["r01", 4], ["r11", 4]]) {
    const outcome = applyStep(def, classes, id, mask, "step-" + id);
    assert.ok(!outcome.error, id);
    classes = outcome.classes;
  }
  let board = summarize(def, classes);
  assert.deepEqual([board.status, board.remaining_pairs, board.open_classes.map(c => c.class)], ["open", 1, ["r10"]]);
  assert.equal(classes.r1.status, "split");
  classes = applyStep(def, classes, "r10", 4, "step-last").classes;
  board = summarize(def, classes);
  assert.deepEqual([board.status, board.remaining_pairs, board.masks_used], ["solved", 0, [1, 2, 4]]);
  assert.equal(classes.r1.status, "solved");
});

test("each new project challenge accepts steps down to singletons without changing another challenge", async () => {
  let state = initialState();
  const original = publicChallenges(state).challenges[0];
  for (const def of catalogue.challenges.slice(1)) {
    let board = publicChallenges(state).challenges.find(entry => entry.id === def.id);
    assert.equal(board.status, "open");
    assert.ok(board.remaining_pairs > 0);
    while (board.open_classes.length) {
      const target = board.open_classes[0].class;
      const mask = Array.from({length: def.bits}, (_, bit) => 2 ** bit)
        .find(value => !checkStep(board, target, value).error);
      assert.ok(mask, def.id + "/" + target);
      const checked = checkStep(board, target, mask);
      const accepted = await applyRequest(state, step({challenge: def.id, class: target, mask}), visitor);
      assert.equal(accepted.reply.state, "accepted");
      assert.deepEqual(accepted.reply.separated, checked.separated);
      assert.equal(accepted.reply.remaining_pairs, board.remaining_pairs - checked.separated.length);
      state = accepted.state;
      board = publicChallenges(state).challenges.find(entry => entry.id === def.id);
    }
    assert.equal(board.status, "solved");
    assert.equal(board.remaining_pairs, 0);
  }
  assert.deepEqual(publicChallenges(state).challenges[0], original);
});

test("the official intake accepts a step from the participant's own issue and publishes it with their name", async () => {
  const sent = await applyRequest(initialState(), step({ challenge: def.id, class: "r", mask: 3 }), visitor);
  assert.equal(sent.reply.state, "accepted");
  assert.equal(sent.reply.separated.length, 16);
  assert.equal(sent.reply.remaining_pairs, 12);
  assert.deepEqual(sent.reply.children.map(c => c.class), ["r0", "r1"]);
  const board = views(sent.state, visitor.now)["challenges.json"].challenges.find(c => c.id === def.id);
  assert.deepEqual(board.contributors, [{ login: "solver-one", actor: 9, steps: 1 }]);
  assert.deepEqual(board.steps.map(s => [s.class, s.mask, s.login, s.issue, s.separated_pairs]), [["r", 3, "solver-one", 700, 16]]);
  assert.deepEqual(board.open_classes.map(c => c.class), ["r0", "r1"]);

  // Errors leave the ledger unchanged and say why.
  const errors = [
    [step({ challenge: def.id, class: "r", mask: 1 }), visitor, "class_not_open"],
    [step({ challenge: "unknown", class: "r", mask: 1 }), visitor, "unknown_challenge"],
    [step({ challenge: def.id, class: "r0", mask: 1, extra: 1 }), visitor, "invalid_fields"],
    [step({ challenge: def.id, class: "r0", mask: 1 }), { ...visitor, opened: false }, "step_requires_own_issue"],
    [step({ challenge: def.id, class: "r0", mask: 3 }), visitor, "no_progress"],
  ];
  for (const [request, ctx, message] of errors) {
    await assert.rejects(applyRequest(sent.state, request, ctx), e => e.message === message, message);
  }
  // A login that is not a GitHub user name is not published.
  const odd = await applyRequest(sent.state, step({ challenge: def.id, class: "r0", mask: 2 }), { ...visitor, login: "<b>x</b>" });
  assert.equal(publicChallenges(odd.state).challenges[0].steps.at(-1).login, null);
});

test("a catalogue release publishes open challenges without a participant and preserves receipts", async () => {
  const sent = await applyRequest(initialState(), step({challenge: def.id, class: "r", mask: 4}), visitor);
  const repo = memoryRepo(sent.state);
  const expected = publicChallenges(sent.state);
  const original = expected.challenges.find(entry => entry.id === def.id);
  await repo.commit(0, {"challenges.json": {challenges: [original]}});
  await publishChallenges(repo);
  assert.deepEqual(repo.snapshots[2], {"state.json": sent.state, "challenges.json": expected});
  assert.equal(repo.snapshots[2]["challenges.json"].challenges[0].steps[0].receipt_id, sent.reply.receipt_id);
  await publishChallenges(repo);
  assert.equal(repo.snapshots.length, 3);
});

test("a release racing a participant and an older intake both preserve published challenges", async () => {
  const repo = memoryRepo(initialState());
  const [, accepted] = await Promise.all([publishChallenges(repo),
    transact(repo, step({challenge: def.id, class: "r", mask: 4}), visitor)]);
  const current = repo.snapshots.at(-1);
  const board = current["challenges.json"];
  assert.deepEqual(board, publicChallenges(current["state.json"]));
  assert.equal(board.challenges[0].steps[0].receipt_id, accepted.receipt_id);

  // This release knows about a challenge the in-flight intake code has never seen.
  const future = {...board.challenges[1], id: "future-challenge"};
  const nextBoard = {challenges: [...board.challenges, future]};
  await repo.commit(await repo.head(), {"challenges.json": nextBoard});
  const claim = {v: 2, kind: "claim", id: randomUUID(), version: initialState().version, projects: ["theory"], gpu: false};
  await transact(repo, claim, visitor);
  assert.deepEqual(repo.snapshots.at(-1)["challenges.json"], nextBoard);
  await transact(repo, step({challenge: def.id, class: "r0", mask: 2}), visitor);
  assert.deepEqual(repo.snapshots.at(-1)["challenges.json"].challenges.at(-1), future);
});

test("the intake recognises step issues and can initialize a missing board", async () => {
  const request = step({ challenge: def.id, class: "r", mask: 4 });
  const body = "<!-- mindupload:v2 -->\n" + JSON.stringify(request);
  const event = { action: "opened", sender: { id: 9, login: "solver-one" },
    issue: { number: 700, title: "[mindupload] " + request.id, body, user: { id: 9 } } };
  const input = eventInput("issues", event);
  assert.equal(input.req.kind, "step");
  assert.equal(input.ctx.login, "solver-one");
  const repo = memoryRepo(initialState());
  const claim = { v: 2, kind: "claim", id: randomUUID(), version: initialState().version, projects: ["theory"], gpu: false };
  await transact(repo, claim, { ...visitor, issue: 1 });
  // A request of another kind publishes the starting board, so agents can read it before the first step.
  assert.equal(repo.snapshots[1]["challenges.json"].challenges[0].remaining_pairs, 28);
  const reply = await transact(repo, input.req, { ...input.ctx, now: 6000 });
  assert.equal(reply.state, "accepted");
  assert.equal(repo.snapshots[2]["challenges.json"].challenges[0].remaining_pairs, 12);
  // Re-sending the same request returns the stored reply instead of a second step.
  assert.deepEqual(await transact(repo, input.req, { ...input.ctx, now: 7000 }), reply);
  assert.equal(repo.snapshots.length, 3);
});

test("the browser checks a step with the intake's rules and prepares a request the intake accepts", async () => {
  const start = boardFromDefinitions(catalogue.challenges);
  assert.equal(readBoard({ challenges: start }).length, catalogue.challenges.length);
  assert.throws(() => readBoard({ challenges: [{ id: "x" }] }));
  const entry = start.find(c => c.id === def.id);
  assert.equal(checkStep(entry, "r", 0).error, "invalid_mask");
  const outcome = checkStep(entry, "r", 6);
  assert.equal(outcome.separated.length, 16);
  const draft = stepDraft(def.id, "r", 6);
  const url = new URL(draft.href);
  assert.equal(url.origin + url.pathname, "https://github.com/yasufumi-nakata/mind-upload/issues/new");
  assert.equal(url.searchParams.get("title"), "[mindupload] " + draft.packet.id);
  const input = eventInput("issues", { action: "opened", sender: { id: 9, login: "solver-one" },
    issue: { number: 701, title: url.searchParams.get("title"), body: url.searchParams.get("body"), user: { id: 9 } } });
  const sent = await applyRequest(initialState(), input.req, { ...input.ctx, now: 5000 });
  assert.equal(sent.reply.separated.length, outcome.separated.length);
  // The published board can be read back by the browser and checked again.
  const published = readBoard(views(sent.state, 5000)["challenges.json"]).find(c => c.id === def.id);
  assert.equal(checkStep(published, "r", 6).error, "class_not_open");
  assert.equal(checkStep(published, "r0", 1).separated.length, 4);
});
