import { createHash, randomUUID } from "node:crypto";
import catalog from "./catalog.json" with { type: "json" };
import challengeCatalog from "./challenges.json" with { type: "json" };
import reviewKey from "./review-key.json" with { type: "json" };
import { applyStep, initialClasses, summarize, validDefinition } from "./challenges.mjs";
import { commitmentFor, validateEnvelope } from "./seal.mjs";
import { expected } from "./tasks.mjs";
import { expected as legacyExpected } from "./tasks-2026-11-30.1.mjs";

// The catalogue version this code serves. Only this version leases work and checks results.
// Earlier versions stay in the state with their receipts, notes, locators and review route.
export const version = catalog.version;
export const schema = 3;
// The ledger fields of each task. A retired task is never leased again, but it keeps its
// locator, its register row and its review path so notes already received can still be published.
const offer = catalog.projects.map(({ id, seeds, locator, retired }) =>
  retired ? { id, seeds, locator, retired: true } : { id, seeds, locator });
export const projects = offer.filter(p => !p.retired).map(p => p.id);
export const retired = offer.filter(p => p.retired).map(p => p.id);
export const leaseSeconds = 3600;
export const requestMarker = "<!-- mindupload:v2 -->\n";
export const replyMarker = "<!-- mindupload:reply:v2 -->\n";
export const uuid = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;
const checksum = /^[0-9a-f]{64}$/;
const loginPattern = /^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$/;

// Open challenges curated from verified cases. Their progress lives in state.challenges.
export const challenges = new Map(challengeCatalog.challenges.map(def => [def.id, def]));
if (challenges.size !== challengeCatalog.challenges.length || ![...challenges.values()].every(validDefinition)) {
  throw new Error("Invalid challenge catalogue");
}

// Schema 2 held a single catalogue version, and only 2026-11-30.1 was ever served with it.
// Its ledger fields are frozen here so the upgrade does not depend on a later catalogue.
const legacy = {
  version: "2026-11-30.1",
  projects: ["unsolved", "theory", "leanneuro", "neurocore", "resources", "distributed", "openri", "engram"]
    .map(id => ({ id, seeds: 256, locator: "evidence-example", ...(id === "engram" ? { retired: true } : {}) })),
};

export function canonical(x) {
  if (Array.isArray(x)) return "[" + x.map(canonical).join(",") + "]";
  if (x && typeof x === "object") {
    return "{" + Object.keys(x).sort().map(k => JSON.stringify(k) + ":" + canonical(x[k])).join(",") + "}";
  }
  return JSON.stringify(x);
}

export function hash(x) {
  return createHash("sha256").update(canonical(x)).digest("hex");
}

export function checkedResult(project, seed) {
  const result = expected(project, seed);
  return { result, digest: hash({ version, project, seed, result }) };
}

export class RequestError extends Error {}
function requireField(condition, error) {
  if (!condition) throw new RequestError(error);
}

function exact(obj, fields) {
  return obj && typeof obj === "object" && !Array.isArray(obj)
    && Object.keys(obj).length === fields.length && fields.every(f => Object.hasOwn(obj, f));
}

function items(list) {
  requireField(Array.isArray(list) && list.length > 0 && list.length <= offer.length, "invalid_batch");
}

function unique(values) {
  requireField(new Set(values).size === values.length, "duplicate_item");
}

const validUUID = id => typeof id === "string" && uuid.test(id);
const record = x => Boolean(x) && typeof x === "object" && !Array.isArray(x);
const workId = (release, project, seed) => release + "/" + project + "/" + seed;
const card = (state, release, project) => state.versions[release]?.projects.find(p => p.id === project);

export function initialState() {
  return { schema, version, versions: { [version]: { opened_at: null, closed_at: null, projects: structuredClone(offer) } },
    units: {}, notes: {} };
}

// Returns a schema-3 copy of a stored state. A schema-2 state is converted once: units gain their
// version and the result their digest commits to; notes gain the version of their receipt.
export function upgrade(previous) {
  if (previous?.schema === schema) {
    if (typeof previous.version !== "string" || !record(previous.versions) || !record(previous.versions[previous.version])
        || !record(previous.units) || !record(previous.notes)) throw new Error("Unsupported ledger state");
    return structuredClone(previous);
  }
  if (previous?.schema !== 2 || previous.version !== legacy.version || !record(previous.units) || !record(previous.notes)) {
    throw new Error("Unsupported ledger state");
  }
  const state = { schema, version: legacy.version,
    versions: { [legacy.version]: { opened_at: null, closed_at: null, projects: structuredClone(legacy.projects) } }, units: {}, notes: {} };
  for (const [key, unit] of Object.entries(previous.units)) {
    const { project, seed } = unit;
    if (key !== workId(legacy.version, project, seed)) throw new Error("Unsupported ledger state");
    const next = { version: legacy.version, ...structuredClone(unit) };
    if (unit.state === "accepted") {
      // Keep the result this receipt certifies. Later catalogues compute seeds differently, so the
      // frozen 2026-11-30.1 verifier reproduces what that version accepted.
      let result;
      try { result = legacyExpected(project, seed); } catch { result = undefined; }
      if (result === undefined || hash({ version: legacy.version, project, seed, result }) !== unit.digest) {
        throw new Error("Upgrade the ledger with the " + legacy.version + " verifier: " + key + " does not reproduce its digest");
      }
      next.result = result;
    }
    state.units[key] = next;
  }
  const receipts = new Map(Object.values(state.units).filter(u => u.state === "accepted").map(u => [u.receipt_id, u]));
  for (const [id, note] of Object.entries(previous.notes)) {
    const unit = receipts.get(note.receipt_id);
    if (!unit || unit.project !== note.project) throw new Error("Unsupported ledger state");
    const { note_id, receipt_id, ...rest } = structuredClone(note);
    state.notes[id] = { note_id, receipt_id, version: unit.version, ...rest };
  }
  return state;
}

// Opening the version this code serves closes the one the state served until now. A closed
// version takes no more leases or results; its receipts and notes stay open for review.
function advance(state, now) {
  if (state.version !== version) {
    state.versions[state.version].closed_at ??= now;
    state.version = version;
  }
  const opened = state.versions[version]?.opened_at;
  state.versions[version] = { opened_at: opened === undefined ? now : opened, closed_at: null, projects: structuredClone(offer) };
  return state;
}

export function publicUnit(u) {
  const { version: release, project, seed, generation, backend, state } = u;
  const job = { version: release, project, seed, generation, backend, state, work_unit_id: workId(release, project, seed) };
  if (state === "leased") return { ...job, expires: u.expires };
  return { ...job, receipt_id: u.receipt_id, receipt: u.receipt_id, digest: u.digest, result: u.result, accepted_at: u.accepted_at };
}

function claim(state, req, ctx) {
  requireField(exact(req, ["v","kind","id","version","projects","gpu"]), "invalid_fields");
  requireField(ctx.opened && ctx.author === ctx.actor, "claim_requires_own_issue");
  // A client built for another catalogue version is told to update instead of receiving no reply.
  requireField(req.version === version, "update_client");
  items(req.projects);
  unique(req.projects);
  requireField(typeof req.gpu === "boolean" && req.projects.every(p => card(state, version, p)), "invalid_claim");
  const jobs = [];
  for (const project of req.projects) {
    const { seeds, retired: closed } = card(state, version, project);
    // A client released before the retirement may still ask for this task: lease the others.
    if (closed) continue;
    const active = Object.values(state.units).some(u => u.version === version && u.actor === ctx.actor
      && u.project === project && u.state === "leased" && u.expires > ctx.now);
    if (active) continue;
    for (let seed = 0; seed < seeds; seed++) {
      const key = workId(version, project, seed);
      const previous = state.units[key];
      if (previous && (previous.state === "accepted" || previous.expires > ctx.now)) continue;
      const unit = { version, project, seed, generation: (previous?.generation || 0) + 1,
        backend: req.gpu && project === "neurocore" ? "gpu" : "cpu", state: "leased",
        actor: ctx.actor, issue: ctx.issue, expires: ctx.now + leaseSeconds };
      state.units[key] = unit;
      jobs.push(publicUnit(unit));
      break;
    }
  }
  return { jobs };
}

function results(state, req, ctx) {
  requireField(!ctx.opened && ctx.author === ctx.actor, "results_require_original_issue");
  requireField(exact(req, ["v","kind","id","items"]), "invalid_fields");
  items(req.items);
  // This verifier cannot check a round leased under an earlier catalogue version.
  requireField(!Object.values(state.units).some(u => u.issue === ctx.issue && u.actor === ctx.actor && u.version !== version),
    "update_client");
  const receipts = [];
  for (const item of req.items) {
    requireField(exact(item, ["project","seed","generation","digest"]), "invalid_fields");
    const { project, seed, generation, digest } = item;
    requireField(Number.isInteger(seed) && seed >= 0 && seed < (card(state, version, project)?.seeds ?? 0)
      && Number.isSafeInteger(generation) && generation > 0 && typeof digest === "string" && checksum.test(digest), "invalid_result");
    const unit = state.units[workId(version, project, seed)];
    requireField(unit && unit.actor === ctx.actor && unit.issue === ctx.issue && unit.generation === generation, "stale_generation");
    requireField(unit.state === "accepted" || unit.expires > ctx.now, "lease_expired");
    const checked = checkedResult(project, seed);
    requireField(checked.digest === digest, "independent_check_failed");
    if (unit.state !== "accepted") {
      Object.assign(unit, { state: "accepted", receipt_id: randomUUID(), digest, result: checked.result, accepted_at: ctx.now });
      delete unit.expires;
    }
    receipts.push(publicUnit(unit));
  }
  unique(receipts.map(r => r.project));
  const batch_complete = !Object.values(state.units).some(u =>
    u.issue === ctx.issue && u.state === "leased" && u.expires > ctx.now);
  return { receipts, batch_complete };
}

function proposals(state, req, ctx, files) {
  requireField(exact(req, ["v","kind","id","items"]), "invalid_fields");
  items(req.items);
  const notes = [];
  for (const item of req.items) {
    requireField(exact(item, ["receipt_id","envelope"]) && validUUID(item.receipt_id), "invalid_note");
    const { receipt_id, envelope } = item;
    requireField(validateEnvelope(envelope, reviewKey.kid), "invalid_envelope");
    // Receipts from every catalogue version can still receive a note.
    const unit = Object.values(state.units).find(u => u.state === "accepted" && u.receipt_id === receipt_id);
    requireField(unit, "unknown_receipt");
    let note = Object.values(state.notes).find(n => n.actor === ctx.actor && n.receipt_id === receipt_id);
    if (note) {
      requireField(note.commitment === envelope.commitment, "different_note_already_received");
    } else {
      const note_id = randomUUID();
      note = { note_id, receipt_id, version: unit.version, project: unit.project, actor: ctx.actor, issue: ctx.issue,
        state: "pending", created_at: ctx.now, commitment: envelope.commitment };
      state.notes[note_id] = note;
      files["notes/" + note_id + ".json"] = { ...note, envelope };
    }
    notes.push({ note_id: note.note_id, receipt_id, state: note.state });
  }
  unique(notes.map(n => n.receipt_id));
  return { notes };
}

async function review(state, req, ctx, files) {
  requireField(ctx.editor, "repository_write_permission_required");
  const publishing = req.decision === "publish";
  const fields = ["v","kind","id","note_id","decision"];
  if (publishing) fields.push("payload");
  requireField(exact(req, fields) && validUUID(req.note_id) && ["adopt","decline","publish"].includes(req.decision), "invalid_review");
  const note = state.notes[req.note_id];
  requireField(note, "unknown_note");
  const next = { adopt: "adopted", decline: "declined", publish: "published" }[req.decision];
  requireField(note.state === next || note.state === (publishing ? "adopted" : "pending"), "invalid_review_transition");
  if (publishing) {
    const p = req.payload;
    // The note must cite the locator of its receipt's catalogue version, which a later version may change.
    requireField(exact(p, ["salt","locator","observation","next_check"]) && typeof p.locator === "string"
      && p.locator === card(state, note.version, note.project)?.locator
      && typeof p.salt === "string" && /^[A-Za-z0-9_-]{22}$/.test(p.salt), "invalid_publication");
    for (const field of ["observation", "next_check"]) {
      requireField(typeof p[field] === "string" && [...p[field].trim()].length >= 10 && [...p[field]].length <= 600
        && !/[\u0000-\u0008\u000b-\u001f\u007f-\u009f\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069]|https?:\/\/|-----BEGIN|(?:sk-|gh[pousr]_|github_pat_)[\w-]{12,}/iu.test(p[field]), "invalid_publication");
    }
    let commitment;
    try { commitment = await commitmentFor(p); }
    catch { throw new RequestError("invalid_publication"); }
    requireField(commitment === note.commitment, "commitment_mismatch");
    note.published = { note_id: note.note_id, receipt_id: note.receipt_id, version: note.version, locator: p.locator,
      observation: p.observation, next_check: p.next_check, published_at: note.published?.published_at || ctx.now };
  }
  if (note.state !== next) {
    note.state = next;
    note.reviewed_at = ctx.now;
    note.editor = ctx.actor;
    const original = await ctx.loadNote(note.note_id);
    if (!original?.envelope) throw new Error("Missing sealed note in ledger");
    files["notes/" + note.note_id + ".json"] = { ...note, envelope: original.envelope };
  }
  return { note_id: note.note_id, receipt_id: note.receipt_id, state: note.state };
}

// One observation that splits one open class of a challenge. The intake enumerates the class to check it,
// records the participant's account with the accepted step, and publishes the remaining classes.
function step(state, req, ctx) {
  requireField(exact(req, ["v","kind","id","challenge","class","mask"]), "invalid_fields");
  requireField(ctx.opened && ctx.author === ctx.actor, "step_requires_own_issue");
  const def = typeof req.challenge === "string" ? challenges.get(req.challenge) : undefined;
  requireField(def, "unknown_challenge");
  state.challenges ??= {};
  const entry = state.challenges[def.id] ??= { classes: initialClasses(def), steps: [] };
  const receipt_id = randomUUID();
  const outcome = applyStep(def, entry.classes, req.class, req.mask, receipt_id);
  requireField(!outcome.error, outcome.error);
  entry.classes = outcome.classes;
  const login = typeof ctx.login === "string" && loginPattern.test(ctx.login) ? ctx.login : null;
  entry.steps.push({ receipt_id, class: req.class, mask: req.mask, actor: ctx.actor, login, issue: ctx.issue,
    accepted_at: ctx.now, separated_pairs: outcome.separated.length, children: outcome.children });
  const summary = summarize(def, entry.classes);
  if (summary.status === "solved") entry.solved_at ??= ctx.now;
  return { challenge: def.id, class: req.class, mask: req.mask, state: "accepted", receipt_id, separated: outcome.separated,
    children: outcome.children.map(id => ({ class: id, states: entry.classes[id].states, status: entry.classes[id].status })),
    remaining_pairs: summary.remaining_pairs, challenge_status: summary.status };
}

// The public board: every curated challenge, its classes, accepted steps and contributors.
export function publicChallenges(state) {
  return { challenges: [...challenges.values()].map(def => {
    const entry = state.challenges?.[def.id] ?? { classes: initialClasses(def), steps: [] };
    const contributors = new Map();
    for (const s of entry.steps) {
      const key = s.login ?? String(s.actor);
      contributors.set(key, { login: s.login, actor: s.actor, steps: (contributors.get(key)?.steps ?? 0) + 1 });
    }
    return {
      id: def.id, project: def.project, observation: def.observation, bits: def.bits, states: def.states,
      existing_masks: def.existing_masks, source: def.source, opened: def.opened,
      title: { ja: def.title_ja, en: def.title_en }, question: { ja: def.question_ja, en: def.question_en },
      ...summarize(def, entry.classes), solved_at: entry.solved_at ?? null,
      classes: Object.entries(entry.classes).map(([id, node]) => ({ class: id, ...node }))
        .sort((a, b) => a.class.length - b.class.length || a.class.localeCompare(b.class)),
      steps: entry.steps.map(s => ({ ...s })),
      contributors: [...contributors.values()].sort((a, b) => b.steps - a.steps || String(a.login).localeCompare(String(b.login))),
    };
  }) };
}

// All mutations are staged together. A bad last item, lost reply or racing writer
// must never leave a partially accepted batch.
export async function applyRequest(previous, req, ctx) {
  requireField(req && req.v === 2 && validUUID(req.id), "invalid_request");
  // A catalogue change takes effect with the first request after it reaches the official repository.
  const state = advance(upgrade(previous), ctx.now);
  const files = {};
  let result;
  switch (req.kind) {
    case "claim": result = claim(state, req, ctx); break;
    case "results": result = results(state, req, ctx); break;
    case "notes": result = proposals(state, req, ctx, files); break;
    case "review": result = await review(state, req, ctx, files); break;
    case "step": result = step(state, req, ctx); break;
    default: throw new RequestError("unknown_request_kind");
  }
  return { state, files, reply: { v: 2, kind: req.kind, id: req.id, ...result } };
}

export function views(stored, now) {
  const state = upgrade(stored);
  const files = {};
  const totals = [];
  const units = Object.values(state.units);
  const notes = Object.values(state.notes);
  const accepted = (release, id) => units.filter(u => u.version === release && u.project === id && u.state === "accepted")
    .sort((a,b) => a.seed-b.seed);
  const offered = state.versions[state.version].projects;
  // Tasks that only an earlier version offered keep a row, so their notes remain countable.
  const ids = [...new Set([...offered, ...Object.values(state.versions).flatMap(v => v.projects)].map(p => p.id))];
  for (const id of ids) {
    const task = offered.find(p => p.id === id);
    const closed = !task || Boolean(task.retired);
    const total = task ? task.seeds : 0;
    const cases = accepted(state.version, id);
    const leased = units.filter(u => u.version === state.version && u.project === id && u.state === "leased" && u.expires > now).length;
    const scoped = notes.filter(n => n.project === id);
    const published = scoped.filter(n => n.state === "published").map(n => n.published)
      .sort((a,b) => a.published_at-b.published_at || a.note_id.localeCompare(b.note_id));
    totals.push({ id, retired: closed, total, accepted: cases.length, leased, exhausted: 0,
      open: closed ? 0 : total-cases.length-leased, review_pending: scoped.filter(n => n.state === "pending").length,
      review_adopted: scoped.filter(n => ["adopted","published"].includes(n.state)).length, published: published.length });
    if (task) files["cases/" + id + ".json"] = { version: state.version, project: id, results: cases.map(publicUnit) };
    files["published/" + id + ".json"] = { version: state.version, project: id, notes: published };
  }
  // A closed version takes no more results, so its register is written once and then stays fixed.
  for (const [release, entry] of Object.entries(state.versions)) {
    if (release === state.version) continue;
    for (const { id } of entry.projects) {
      files["cases/" + release + "/" + id + ".json"] = { version: release, project: id, results: accepted(release, id).map(publicUnit) };
    }
  }
  const sizes = new Set(offered.map(p => p.seeds));
  files["status.json"] = { version: state.version, capacity_per_project: sizes.size === 1 ? [...sizes][0] : null,
    updated_at: now, projects: totals,
    versions: Object.entries(state.versions).map(([release, entry]) => ({ version: release, opened_at: entry.opened_at,
      closed_at: entry.closed_at, accepted: units.filter(u => u.version === release && u.state === "accepted").length })) };
  files["challenges.json"] = publicChallenges(state);
  return files;
}
