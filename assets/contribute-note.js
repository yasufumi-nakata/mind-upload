/* The project ledger is read-only here. The encrypted issue is opened by the participant. */
import {sealNote, validateEnvelope} from '../participation/seal.mjs';

const issueUrl = 'https://github.com/yasufumi-nakata/mind-upload/issues/new';
const uuid = /^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/;
const prohibited = /[\u0000-\u0008\u000b-\u001f\u007f-\u009f\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069]|https?:\/\/|-----BEGIN|(?:sk-|gh[pousr]_|github_pat_)[a-z0-9_-]{12,}/iu;

async function readJson(url) {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 10000);
  try {
    const response = await fetch(url, {signal: controller.signal, credentials: 'omit', cache: 'no-store'});
    if (!response.ok) throw new Error('Unavailable');
    return await response.json();
  } finally {
    clearTimeout(timeout);
  }
}

export function readCases(data, version, project) {
  if (data.version !== version || data.project !== project || !Array.isArray(data.results)) throw new Error('Invalid case list');
  const byReceipt = new Map();
  for (const row of data.results) {
    if (row?.version !== version || row.project !== project || row.state !== 'accepted' ||
        typeof row.receipt_id !== 'string' || !uuid.test(row.receipt_id) ||
        byReceipt.has(row.receipt_id) || !Number.isSafeInteger(row.seed) || row.seed < 0 ||
        typeof row.work_unit_id !== 'string' || !/^[0-9a-f]{64}$/.test(row.digest) || row.result == null) {
      throw new Error('Invalid case');
    }
    byReceipt.set(row.receipt_id, row);
  }
  return byReceipt;
}

export function issueDraft(receiptId, envelope, kid) {
  if (!uuid.test(receiptId) || !validateEnvelope(envelope, kid)) throw new Error('Invalid encrypted note');
  const id = crypto.randomUUID();
  const packet = {v: 2, kind: 'notes', id, items: [{receipt_id: receiptId, envelope}]};
  const body = '<!-- mindupload:v2 -->\n' + JSON.stringify(packet);
  const url = new URL(issueUrl);
  url.searchParams.set('title', '[mindupload] ' + id);
  url.searchParams.set('body', body);
  const prefilled = url.href.length <= 6000;
  if (!prefilled) url.searchParams.delete('body');
  return {body, href: url.href, prefilled};
}

export function startEditor(editor, ja) {
  const element = id => editor.querySelector('#' + id);
  const project = element('note-project');
  const caseSelect = element('note-case');
  const casePanel = element('note-cases');
  const caseStatus = element('case-status');
  const observation = element('note-observation');
  const nextCheck = element('note-check');
  const encrypt = element('encrypt-note');
  const message = element('note-status');
  const draftPanel = element('note-draft');
  const body = element('note-body');
  const issue = element('note-issue');
  const fallback = document.querySelector('#note-fallback');
  if (!globalThis.crypto?.subtle || !crypto.randomUUID) {
    fallback.hidden = false;
    return;
  }
  const drafts = new Map();
  let cases = new Map();
  let receipt = '';
  let revision = 0;
  let projectRequest = 0;

  function clearPacket() {
    revision++;
    draftPanel.hidden = true;
    body.value = '';
    issue.removeAttribute('href');
    message.textContent = '';
    encrypt.disabled = false;
  }

  function showPacket(packet) {
    body.value = packet.body;
    issue.href = packet.href;
    draftPanel.hidden = false;
    if (packet.prefilled) {
      message.textContent = ja
        ? '暗号化しました。GitHubにログインしてIssueを作成し、Actionsの返信で提案IDと受付状態をご確認ください。'
        : 'Encrypted. Sign in to GitHub and create the issue. Check the Actions reply for your note ID and status.';
    } else {
      message.textContent = ja
        ? '暗号文が長いため、下の本文をコピーしてください。GitHubにログインして提出画面の本文に貼り付け、Issueを作成してください。'
        : 'Copy the encrypted body below. Sign in to GitHub, paste it into the new issue and create the issue.';
    }
  }

  function showCase() {
    clearPacket();
    receipt = caseSelect.value;
    const row = cases.get(receipt);
    if (!row) return;
    const saved = drafts.get(receipt);
    observation.value = saved?.observation || '';
    nextCheck.value = saved?.nextCheck || '';
    element('note-result').textContent = JSON.stringify({
      work_unit_id: row.work_unit_id, seed: row.seed, backend: row.backend,
      receipt_id: row.receipt_id, digest: row.digest, result: row.result,
    }, null, 2);
    if (saved?.packet) showPacket(saved.packet);
  }

  async function selectProject() {
    const request = ++projectRequest;
    clearPacket();
    receipt = '';
    cases = new Map();
    caseSelect.replaceChildren();
    casePanel.hidden = true;
    caseStatus.textContent = '';
    const option = project.selectedOptions[0];
    if (!option?.value) return;
    caseStatus.textContent = ja ? '検算済みのケースを読み込んでいます。' : 'Loading verified cases…';
    try {
      const data = await readJson(option.dataset.cases);
      if (request !== projectRequest) return;
      cases = readCases(data, editor.dataset.plan, option.value);
      if (!cases.size) {
        caseStatus.textContent = ja ? 'この案件には、まだ検算済みのケースがありません。上のクライアントから計算に参加できます。'
          : 'No verified cases are available for this project yet. Use the client above to contribute a calculation.';
        return;
      }
      for (const row of cases.values()) {
        caseSelect.add(new Option((ja ? 'ケース ' : 'Case ') + row.seed + ' · ' + row.receipt_id, row.receipt_id));
      }
      element('note-source').href = option.dataset.source;
      element('note-question').textContent = option.dataset.question;
      element('note-criteria').textContent = option.dataset.criteria;
      caseStatus.textContent = ja ? '検算済みのケースが' + cases.size + '件あります。'
        : cases.size + (cases.size === 1 ? ' verified case is available.' : ' verified cases are available.');
      casePanel.hidden = false;
      showCase();
    } catch {
      if (request === projectRequest) caseStatus.textContent = ja
        ? '検算済みのケースを取得できませんでした。別の案件を選ぶか、この案件を再度選んでください。'
        : 'Could not load verified cases. Choose another project or reselect this one to retry.';
    }
  }

  function editDraft() {
    clearPacket();
    drafts.set(receipt, {observation: observation.value, nextCheck: nextCheck.value});
  }

  async function prepare() {
    const row = cases.get(receipt);
    if (!row) return;
    const saved = drafts.get(receipt);
    if (saved?.packet) { showPacket(saved.packet); return; }
    const note = {locator: project.selectedOptions[0].dataset.locator,
      observation: observation.value.trim(), next_check: nextCheck.value.trim()};
    for (const [input, value] of [[observation, note.observation], [nextCheck, note.next_check]]) {
      const length = [...value].length;
      if (length < 10 || length > 600 || prohibited.test(value)) {
        message.textContent = ja
          ? '観察と次の検証は各10〜600字で記入してください。URL、認証情報、制御文字は除いてください。'
          : 'Write 10–600 characters in each field. Remove URLs, credentials and control characters.';
        input.focus();
        return;
      }
    }
    const started = ++revision;
    encrypt.disabled = true;
    message.textContent = ja ? '端末で暗号化しています。' : 'Encrypting on your device…';
    try {
      const key = await readJson('/participation/review-key.json');
      const envelope = await sealNote(key, note);
      if (started !== revision) return;
      const packet = issueDraft(row.receipt_id, envelope, key.kid);
      drafts.set(receipt, {observation: observation.value, nextCheck: nextCheck.value, packet});
      showPacket(packet);
    } catch {
      if (started === revision) message.textContent = ja
        ? '提案を暗号化できませんでした。入力はこのページに残っています。公開鍵を取得できる状態で再度お試しください。'
        : 'Could not encrypt your note. Your text is still on this page. Check the connection and try again.';
    } finally {
      if (started === revision) encrypt.disabled = false;
    }
  }

  element('copy-note').addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(body.value);
      message.textContent = ja ? '暗号文をコピーしました。GitHubのIssue本文に貼り付けられます。'
        : 'Encrypted body copied. You can paste it into the GitHub issue.';
    } catch {
      body.focus();
      body.select();
      message.textContent = ja ? '暗号文を選択しました。端末のコピー操作を使ってください。'
        : 'Encrypted body selected. Use your device’s copy command.';
    }
  });
  project.addEventListener('change', selectProject);
  caseSelect.addEventListener('change', showCase);
  observation.addEventListener('input', editDraft);
  nextCheck.addEventListener('input', editDraft);
  encrypt.addEventListener('click', prepare);
  editor.hidden = false;
  if (project.value) selectProject();
}
