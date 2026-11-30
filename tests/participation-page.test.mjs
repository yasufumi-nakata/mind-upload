import assert from 'node:assert/strict';
import {randomUUID} from 'node:crypto';
import test from 'node:test';
import {issueDraft, readCases} from '../assets/contribute-note.js';
import publicKey from '../participation/review-key.json' with {type: 'json'};
import {applyRequest, checkedResult, initialState, requestMarker, version, views} from '../participation/ledger.mjs';
import {sealNote} from '../participation/seal.mjs';

const visitor = {issue: 100, author: 1, actor: 1, opened: true, now: 1000, editor: false};
const note = {locator: 'evidence-example', observation: 'An original observation on this case.', next_check: 'Repeat the check on an independent example.'};

async function checkedCase() {
  const claim = {v: 2, id: randomUUID(), kind: 'claim', version, projects: ['theory'], gpu: false};
  const leased = await applyRequest(initialState(), claim, visitor);
  const {project, seed, generation} = leased.reply.jobs[0];
  const digest = checkedResult(project, seed).digest;
  const sent = await applyRequest(leased.state, {v: 2, id: randomUUID(), kind: 'results',
    items: [{project, seed, generation, digest}]}, {...visitor, opened: false});
  const data = views(sent.state, visitor.now)['cases/theory.json'];
  return {state: sent.state, data, receipt: sent.reply.receipts[0].receipt_id};
}

test('the browser reads checked cases and prepares a packet the official ledger accepts', async () => {
  const {state, data, receipt} = await checkedCase();
  assert.equal(readCases(data, version, 'theory').get(receipt).seed, 0);
  assert.equal(readCases({...data, results: []}, version, 'theory').size, 0);
  assert.throws(() => readCases(data, version, 'engram'));
  assert.throws(() => readCases({...data, results: [{...data.results[0], state: 'leased'}]}, version, 'theory'));
  const encrypted = await sealNote(publicKey, note);
  const draft = issueDraft(receipt, encrypted, publicKey.kid);
  const url = new URL(draft.href);
  assert.equal(url.origin + url.pathname, 'https://github.com/yasufumi-nakata/mind-upload/issues/new');
  assert.equal(draft.prefilled, true);
  assert.equal(url.searchParams.get('body'), draft.body);
  assert.ok(draft.body.startsWith(requestMarker));
  const packet = JSON.parse(draft.body.slice(requestMarker.length));
  assert.equal(url.searchParams.get('title'), '[mindupload] ' + packet.id);
  assert.deepEqual(packet.items, [{receipt_id: receipt, envelope: encrypted}]);
  assert.ok(!draft.body.includes(note.observation) && !draft.body.includes(note.next_check));
  const accepted = await applyRequest(state, packet, {...visitor, issue: 101});
  assert.equal(accepted.reply.notes[0].state, 'pending');
  assert.equal(accepted.reply.notes[0].receipt_id, receipt);
});

test('a long encrypted note can be copied without placing the body in a long URL', async () => {
  const long = {locator: note.locator, observation: '🔎'.repeat(600), next_check: '🔬'.repeat(600)};
  const encrypted = await sealNote(publicKey, long);
  const draft = issueDraft(randomUUID(), encrypted, publicKey.kid);
  const url = new URL(draft.href);
  assert.equal(draft.prefilled, false);
  assert.equal(url.searchParams.has('body'), false);
  assert.ok(draft.body.startsWith(requestMarker));
  assert.ok(!draft.body.includes('🔎'));
  assert.throws(() => issueDraft(randomUUID(), note, publicKey.kid));
  assert.throws(() => issueDraft(randomUUID(), {...encrypted, observation: note.observation}, publicKey.kid));
  assert.throws(() => issueDraft('bad receipt', encrypted, publicKey.kid));
});
