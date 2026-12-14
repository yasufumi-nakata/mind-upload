// Editor-side review sheet for encrypted notes. It reads the public ledger from a git ref or a folder,
// decrypts each note on this device with the editor's private JWK, checks it against its ledger record,
// and writes review.json and review.md to a folder outside the repository. Nothing is sent to GitHub;
// decisions are submitted with reviewer.mjs adopt or decline, or several at once with reviewer.mjs decide.
import { spawnSync } from "node:child_process";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { isAbsolute, join, relative, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { openNote, validateEnvelope, validProposalText } from "./seal.mjs";

const root = resolve(fileURLToPath(new URL("..", import.meta.url)));
const states = ["pending", "adopted", "declined", "published", "all"];
// Research-plan IDs used by the site (content/research_plan.py): R01–R12 and milestones M1–M4.
const planPattern = /(?<![A-Za-z0-9])(R(?:0[1-9]|1[0-2])|M[1-4])(?![0-9])/gu;
export const similarityThreshold = 0.8;
export const help = `編集者用の一括確認（Node.js 18以降、Git）

  node participation/review-batch.mjs --key <手元の秘密JWK> --out <リポジトリ外のフォルダー>
      [--state pending|adopted|declined|published|all] [--ref origin/participation-ledger | --ledger-dir <フォルダー>]

公開台帳の提案を手元で復号し、確認表（review.json と review.md）を --out に保存します。
GitHub への送信は行いません。採否は reviewer.mjs の adopt・decline、または複数件を decide で送ります。
復号した本文を含むため、--out にはリポジトリの外のフォルダーを指定してください。`;

export class BatchError extends Error {}

export function parseArgs(args) {
  const options = { state: "pending", ref: "origin/participation-ledger" };
  const names = { "--key": "key", "--out": "out", "--state": "state", "--ref": "ref", "--ledger-dir": "ledgerDir" };
  for (let i = 0; i < args.length; i += 2) {
    const name = names[args[i]];
    if (!name || args[i + 1] === undefined || args[i + 1].startsWith("--")) throw new BatchError(help);
    options[name] = args[i + 1];
  }
  if (!options.key || !options.out || !states.includes(options.state)) throw new BatchError(help);
  return options;
}

export function insideRepository(folder) {
  const path = relative(root, resolve(folder));
  return path === "" || (!path.startsWith("..") && !isAbsolute(path));
}

function ledgerReader({ ref, ledgerDir }) {
  if (ledgerDir) return async path => JSON.parse(await readFile(join(ledgerDir, path), "utf8"));
  return async path => {
    const shown = spawnSync("git", ["-C", root, "show", ref + ":" + path], { encoding: "utf8", maxBuffer: 64 * 1024 * 1024 });
    if (shown.status !== 0) throw new BatchError("台帳を読めません（" + path + "）。git fetch origin participation-ledger を実行してください。");
    return JSON.parse(shown.stdout);
  };
}

const normalize = text => text.normalize("NFKC").toLowerCase().replace(/\s+/gu, " ").trim();

function trigrams(text) {
  const chars = Array.from(normalize(text).replace(/\s/gu, ""));
  const set = new Set();
  for (let i = 0; i + 3 <= chars.length; i++) set.add(chars.slice(i, i + 3).join(""));
  return set;
}

function jaccard(a, b) {
  let shared = 0;
  for (const gram of a) if (b.has(gram)) shared++;
  const union = a.size + b.size - shared;
  return union ? shared / union : 0;
}

// Marks exact repeats and close paraphrases among the notes of the same project, in review order.
function markRepeats(rows) {
  const seen = new Map();
  for (const row of rows) {
    if (row.observation === undefined) continue;
    const text = row.observation + "\n" + row.next_check;
    const key = row.project + "\n" + normalize(text);
    const grams = trigrams(text);
    const earlier = seen.get(row.project) ?? [];
    const same = earlier.find(other => other.key === key);
    if (same) row.duplicate_of = same.note_id;
    else {
      let best;
      for (const other of earlier) {
        const score = jaccard(grams, other.grams);
        if (score >= similarityThreshold && (!best || score > best.score)) best = { note_id: other.note_id, score };
      }
      if (best) row.similar_to = { note_id: best.note_id, score: Math.round(best.score * 100) / 100 };
    }
    earlier.push({ note_id: row.note_id, key, grams });
    seen.set(row.project, earlier);
  }
}

function summarize(rows) {
  const problems = {};
  for (const row of rows) for (const problem of row.problems) problems[problem] = (problems[problem] ?? 0) + 1;
  const projects = {};
  for (const row of rows) projects[row.project] = (projects[row.project] ?? 0) + 1;
  return {
    notes: rows.length, decrypted: rows.filter(r => r.observation !== undefined).length, problems,
    duplicates: rows.filter(r => r.duplicate_of).length, similar: rows.filter(r => r.similar_to).length,
    with_plan_ids: rows.filter(r => r.plan_ids?.length).length, projects,
  };
}

function cell(value) {
  return String(value ?? "—").replace(/\|/gu, "\\|").replace(/\s*\n\s*/gu, " ");
}

function renderSheet(rows, summary, source) {
  const lines = ["# 提案の確認表", "", `- 台帳：${source}`, `- 件数：${summary.notes}（復号 ${summary.decrypted}、完全一致の重複 ${summary.duplicates}、類似 ${summary.similar}、研究課題の番号あり ${summary.with_plan_ids}）`,
    `- 問題：${Object.entries(summary.problems).map(([k, v]) => `${k} ${v}`).join("、") || "なし"}`, "",
    "このファイルは復号した本文を含みます。公開リポジトリに入れないでください。", ""];
  let project;
  for (const row of rows) {
    if (row.project !== project) { project = row.project; lines.push(`## ${project}`, ""); }
    lines.push(`### ${row.note_id}`, "",
      `- 提出：${cell(row.actor)}（Issue ${cell(row.issue)}、版 ${cell(row.version)}、状態 ${cell(row.state)}）`,
      `- 確認事項：${row.problems.join("、") || "なし"}${row.duplicate_of ? `、${row.duplicate_of} と同文` : ""}${row.similar_to ? `、${row.similar_to.note_id} と類似（${row.similar_to.score}）` : ""}`,
      `- 研究課題の番号：${row.plan_ids?.join("・") || "なし"}`,
      `- 観察：${cell(row.observation)}`, `- 次の検証：${cell(row.next_check)}`,
      `- 検算結果：\`${cell(JSON.stringify(row.result ?? null))}\``, "");
  }
  return lines.join("\n");
}

export async function exportNotes(options) {
  if (insideRepository(options.out)) throw new BatchError("復号した本文を含むため、--out にはリポジトリの外のフォルダーを指定してください。");
  let key;
  try { key = JSON.parse(await readFile(options.key, "utf8")); }
  catch { throw new BatchError("指定された秘密JWKファイルを読み取れませんでした。"); }
  const ledger = ledgerReader(options);
  const state = await ledger("state.json");
  if (!state?.notes || typeof state.notes !== "object" || Array.isArray(state.notes)) throw new BatchError("台帳の提案一覧を読み取れません。");
  const receipts = new Map(Object.values(state.units ?? {}).filter(u => u.state === "accepted").map(u => [u.receipt_id, u]));
  const time = note => note.created_at ?? note.imported_at ?? 0;
  const selected = Object.values(state.notes).filter(n => options.state === "all" || n.state === options.state)
    .sort((a, b) => a.project.localeCompare(b.project) || time(a) - time(b) || a.note_id.localeCompare(b.note_id));
  const rows = [];
  for (const note of selected) {
    const row = { note_id: note.note_id, receipt_id: note.receipt_id, project: note.project, version: note.version ?? null,
      actor: note.actor ?? note.origin ?? null, issue: note.issue ?? null, state: note.state, problems: [] };
    rows.push(row);
    let record;
    try { record = await ledger("notes/" + note.note_id + ".json"); }
    catch { row.problems.push("record_missing"); continue; }
    if (record?.note_id !== note.note_id || !validateEnvelope(record.envelope, record.envelope?.kid) ||
        (record.commitment !== undefined && record.commitment !== record.envelope.commitment)) {
      row.problems.push("record_invalid");
      continue;
    }
    let payload;
    try { payload = await openNote(key, record.envelope); }
    catch { row.problems.push("decrypt_failed"); continue; }
    const locator = state.versions?.[note.version]?.projects?.find(p => p.id === note.project)?.locator;
    if (locator !== undefined && payload.locator !== locator) row.problems.push("locator_mismatch");
    for (const field of ["observation", "next_check"]) if (!validProposalText(payload[field])) row.problems.push(field + "_invalid");
    const unit = receipts.get(note.receipt_id);
    if (!unit || unit.project !== note.project) row.problems.push("receipt_missing");
    Object.assign(row, { locator: payload.locator, observation: payload.observation, next_check: payload.next_check,
      result: unit?.result ?? null,
      plan_ids: [...new Set([...(payload.observation + " " + payload.next_check).matchAll(planPattern)].map(m => m[1]))].sort() });
  }
  markRepeats(rows);
  const summary = summarize(rows);
  const source = options.ledgerDir ? options.ledgerDir : options.ref;
  await mkdir(options.out, { recursive: true, mode: 0o700 });
  await writeFile(join(options.out, "review.json"), JSON.stringify({ source, state: options.state, summary, notes: rows }, null, 2) + "\n", { mode: 0o600 });
  await writeFile(join(options.out, "review.md"), renderSheet(rows, summary, source) + "\n", { mode: 0o600 });
  return summary;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  try {
    const options = parseArgs(process.argv.slice(2));
    const summary = await exportNotes(options);
    process.stdout.write(JSON.stringify({ out: resolve(options.out), ...summary }, null, 2) + "\n");
  } catch (e) {
    process.stderr.write((e instanceof BatchError ? e.message : "確認表を作成できませんでした。") + "\n");
    process.exitCode = 1;
  }
}
