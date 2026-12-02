/* Open challenges: read the public board, check a step on this device, and prepare the issue that submits it.
   The checks use the same rules as the official intake. The participant opens the issue on GitHub. */
import {classesFromBoard, evaluateStep, initialClasses, summarize} from '../participation/challenges.mjs';

const issueUrl = 'https://github.com/yasufumi-nakata/mind-upload/issues/new';

export function readBoard(data) {
  if (!data || !Array.isArray(data.challenges) || data.challenges.length > 64) throw new Error('Invalid board');
  for (const entry of data.challenges) {
    if (typeof entry?.id !== 'string' || !Number.isInteger(entry.bits) || !Array.isArray(entry.classes) ||
        !Array.isArray(entry.steps) || !Array.isArray(entry.contributors) || !Number.isInteger(entry.remaining_pairs)) {
      throw new Error('Invalid challenge');
    }
    for (const node of entry.classes) {
      if (typeof node?.class !== 'string' || !Array.isArray(node.states) || !Array.isArray(node.children) ||
          !node.states.every(Number.isInteger)) throw new Error('Invalid class');
    }
  }
  return data.challenges;
}

// The starting board from the curated definitions, shown until the public ledger publishes progress.
export function boardFromDefinitions(definitions) {
  return definitions.map(def => {
    const classes = initialClasses(def);
    return {id: def.id, project: def.project, bits: def.bits, states: def.states,
      title: {ja: def.title_ja, en: def.title_en}, question: {ja: def.question_ja, en: def.question_en},
      ...summarize(def, classes), classes: Object.entries(classes).map(([id, node]) => ({class: id, ...node})),
      steps: [], contributors: []};
  });
}

export function checkStep(entry, classId, mask) {
  return evaluateStep({bits: entry.bits}, classesFromBoard(entry), classId, mask);
}

export function stepDraft(challengeId, classId, mask) {
  const id = crypto.randomUUID();
  const packet = {v: 2, kind: 'step', id, challenge: challengeId, class: classId, mask};
  const body = '<!-- mindupload:v2 -->\n' + JSON.stringify(packet);
  const url = new URL(issueUrl);
  url.searchParams.set('title', '[mindupload] ' + id);
  url.searchParams.set('body', body);
  return {packet, body, href: url.href};
}

function add(parent, tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  parent.append(node);
  return node;
}

function renderEntry(list, entry, ja, source) {
  const lang = ja ? 'ja' : 'en';
  const card = add(list, 'article', undefined, 'join-task');
  card.id = 'challenge-' + entry.id;
  add(card, 'h3', entry.title?.[lang] || entry.id);
  add(card, 'p', entry.question?.[lang] || '');
  add(add(card, 'p'), 'code', entry.id);
  if (source) card.append(source);
  add(card, 'p', entry.status === 'solved'
    ? (ja ? 'すべての組を区別できました。課題は解決済みです。' : 'Every pair is distinguished. The challenge is solved.')
    : (ja ? `残りの組：${entry.remaining_pairs}／${entry.total_pairs}` : `Remaining pairs: ${entry.remaining_pairs} of ${entry.total_pairs}`));
  const open = entry.classes.filter(node => node.status === 'open');
  if (open.length) {
    add(card, 'p', ja ? 'まだ区別できない状態の集まり（クラス）：' : 'Groups of states not yet distinguished (classes):');
    const items = add(card, 'ul');
    for (const node of open) add(items, 'li', `${node.class}: ${node.states.join(', ')}`);
  }
  if (entry.contributors.length) {
    const names = entry.contributors.map(c => (c.login ? '@' + c.login : String(c.actor)) + (ja ? `（${c.steps}件）` : ` (${c.steps})`));
    add(card, 'p', (ja ? '貢献者：' : 'Contributors: ') + names.join(ja ? '、' : ', '));
  }
  if (!open.length) return;
  const form = add(card, 'div', undefined, 'join-challenge-form');
  const classLabel = add(form, 'label', ja ? 'クラス' : 'Class');
  const select = add(classLabel, 'select');
  for (const node of open) {
    const option = add(select, 'option', node.class);
    option.value = node.class;
  }
  const maskLabel = add(form, 'label', ja ? `マスク（1〜${2 ** entry.bits - 1}）` : `Mask (1–${2 ** entry.bits - 1})`);
  const mask = add(maskLabel, 'input');
  Object.assign(mask, {type: 'number', min: '1', max: String(2 ** entry.bits - 1), step: '1', value: '1'});
  const check = add(form, 'button', ja ? '手元で確かめる' : 'Check on this device');
  check.type = 'button';
  const result = add(form, 'p');
  result.setAttribute('role', 'status');
  const submit = add(form, 'a', ja ? 'GitHubで提出画面を開く' : 'Open the submission on GitHub');
  submit.hidden = true;
  submit.rel = 'noopener';
  check.addEventListener('click', () => {
    const value = Number(mask.value);
    const outcome = checkStep(entry, select.value, value);
    submit.hidden = Boolean(outcome.error);
    if (outcome.error) {
      result.textContent = (ja ? '提出できません：' : 'Not accepted: ') + outcome.error;
      return;
    }
    const pairs = outcome.separated.map(([a, b]) => `${a}-${b}`).join(', ');
    result.textContent = ja
      ? `${outcome.separated.length}組を区別できます（${pairs}）。分かれた集まり：${outcome.groups.map(g => g.join(', ')).join(' ／ ')}`
      : `Separates ${outcome.separated.length} pairs (${pairs}). Resulting groups: ${outcome.groups.map(g => g.join(', ')).join(' / ')}`;
    submit.href = stepDraft(entry.id, select.value, value).href;
  });
}

export async function startBoard(element, ja) {
  const status = element.querySelector('[data-board-status]');
  const list = element.querySelector('[data-board-list]');
  const sources = new Map(Array.from(list.querySelectorAll('[data-source-for]'), node => [node.dataset.sourceFor, node]));
  let entries;
  try {
    const response = await fetch(element.dataset.boardUrl, {cache: 'no-store', credentials: 'omit'});
    if (!response.ok) throw new Error('Unavailable');
    entries = readBoard(await response.json());
    const open = entries.filter(entry => entry.status === 'open').length;
    const solved = entries.filter(entry => entry.status === 'solved').length;
    status.textContent = ja ? `公開台帳では受付中が${open}件、解決済みが${solved}件です。`
      : `The public register lists ${open} open and ${solved} solved.`;
  } catch {
    const definitions = JSON.parse(element.querySelector('[data-challenge-definitions]').textContent).challenges;
    entries = boardFromDefinitions(definitions);
    status.textContent = ja ? '公開台帳を読み込めなかったため、各課題の登録時の状態を表示しています。'
      : 'The public register is unavailable. Each challenge is shown as it was registered.';
  }
  list.replaceChildren();
  const ordered = entries.slice().sort((a, b) => Number(a.status === 'solved') - Number(b.status === 'solved'));
  for (const entry of ordered) renderEntry(list, entry, ja, sources.get(entry.id));
}
