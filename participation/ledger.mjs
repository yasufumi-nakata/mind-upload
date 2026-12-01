import { createHash, randomUUID } from "node:crypto";
import catalog from "./catalog.json" with { type: "json" };
import reviewKey from "./review-key.json" with { type: "json" };
import { commitmentFor, validateEnvelope } from "./seal.mjs";
import { expected } from "./tasks.mjs";

export const version = catalog.version;
// A retired task is never leased again, but it keeps its locator, its register row and
// its review path so notes already received can still be adopted and published.
export const projects = catalog.projects.filter(p => !p.retired).map(p => p.id);
export const retired = catalog.projects.filter(p => p.retired).map(p => p.id);
const known = catalog.projects.map(p => p.id);
export const capacity = 256;
export const leaseSeconds = 3600;
export const requestMarker = "<!-- mindupload:v2 -->\n";
export const replyMarker = "<!-- mindupload:reply:v2 -->\n";
export const uuid = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;
const checksum = /^[0-9a-f]{64}$/;
const sources = new Map(catalog.projects.map(p => [p.id, p.locator]));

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
  requireField(Array.isArray(list) && list.length > 0 && list.length <= known.length, "invalid_batch");
}

function unique(values) {
  requireField(new Set(values).size === values.length, "duplicate_item");
}

const validUUID = id => typeof id === "string" && uuid.test(id);
const workId = (project, seed) => version + "/" + project + "/" + seed;

export function initialState() {
  return { schema: 2, version, units: {}, notes: {} };
}

export function publicUnit(u) {
  const { project, seed, generation, backend, state } = u;
  const job = { version, project, seed, generation, backend, state, work_unit_id: workId(project, seed) };
  if (state === "leased") return { ...job, expires: u.expires };
  return { ...job, receipt_id: u.receipt_id, receipt: u.receipt_id, digest: u.digest,
    result: expected(project, seed), accepted_at: u.accepted_at };
}

function claim(state, req, ctx) {
  requireField(exact(req, ["v","kind","id","version","projects","gpu"]), "invalid_fields");
  requireField(ctx.opened && ctx.author === ctx.actor, "claim_requires_own_issue");
  requireField(req.version === version, "update_client");
  items(req.projects);
  unique(req.projects);
  requireField(typeof req.gpu === "boolean" && req.projects.every(p => sources.has(p)), "invalid_claim");
  const jobs = [];
  for (const project of req.projects) {
    // A client released before the retirement may still ask for this task: lease the others.
    if (retired.includes(project)) continue;
    const active = Object.values(state.units).some(u => u.actor === ctx.actor && u.project === project
      && u.state === "leased" && u.expires > ctx.now);
    if (active) continue;
    for (let seed = 0; seed < capacity; seed++) {
      const key = workId(project, seed);
      const previous = state.units[key];
      if (previous && (previous.state === "accepted" || previous.expires > ctx.now)) continue;
      const unit = { project, seed, generation: (previous?.generation || 0) + 1,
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
  const receipts = [];
  for (const item of req.items) {
    requireField(exact(item, ["project","seed","generation","digest"]), "invalid_fields");
    const { project, seed, generation, digest } = item;
    requireField(sources.has(project) && Number.isInteger(seed) && seed >= 0 && seed < capacity
      && Number.isSafeInteger(generation) && generation > 0 && typeof digest === "string" && checksum.test(digest), "invalid_result");
    const unit = state.units[workId(project, seed)];
    requireField(unit && unit.actor === ctx.actor && unit.issue === ctx.issue && unit.generation === generation, "stale_generation");
    requireField(unit.state === "accepted" || unit.expires > ctx.now, "lease_expired");
    requireField(checkedResult(project, seed).digest === digest, "independent_check_failed");
    if (unit.state !== "accepted") {
      Object.assign(unit, { state: "accepted", receipt_id: randomUUID(), digest, accepted_at: ctx.now });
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
    const unit = Object.values(state.units).find(u => u.state === "accepted" && u.receipt_id === receipt_id);
    requireField(unit, "unknown_receipt");
    let note = Object.values(state.notes).find(n => n.actor === ctx.actor && n.receipt_id === receipt_id);
    if (note) {
      requireField(note.commitment === envelope.commitment, "different_note_already_received");
    } else {
      const note_id = randomUUID();
      note = { note_id, receipt_id, project: unit.project, actor: ctx.actor, issue: ctx.issue,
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
    requireField(exact(p, ["salt","locator","observation","next_check"]) && p.locator === sources.get(note.project)
      && typeof p.salt === "string" && /^[A-Za-z0-9_-]{22}$/.test(p.salt), "invalid_publication");
    for (const field of ["observation", "next_check"]) {
      requireField(typeof p[field] === "string" && [...p[field].trim()].length >= 10 && [...p[field]].length <= 600
        && !/[\u0000-\u0008\u000b-\u001f\u007f-\u009f\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069]|https?:\/\/|-----BEGIN|(?:sk-|gh[pousr]_|github_pat_)[\w-]{12,}/iu.test(p[field]), "invalid_publication");
    }
    let commitment;
    try { commitment = await commitmentFor(p); }
    catch { throw new RequestError("invalid_publication"); }
    requireField(commitment === note.commitment, "commitment_mismatch");
    note.published = { note_id: note.note_id, receipt_id: note.receipt_id, locator: p.locator,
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

// All mutations are staged together. A bad last item, lost reply or racing writer
// must never leave a partially accepted batch.
export async function applyRequest(previous, req, ctx) {
  if (previous.schema !== 2 || previous.version !== version) throw new Error("Unsupported ledger version");
  requireField(req && req.v === 2 && validUUID(req.id), "invalid_request");
  const state = structuredClone(previous);
  const files = {};
  let result;
  switch (req.kind) {
    case "claim": result = claim(state, req, ctx); break;
    case "results": result = results(state, req, ctx); break;
    case "notes": result = proposals(state, req, ctx, files); break;
    case "review": result = await review(state, req, ctx, files); break;
    default: throw new RequestError("unknown_request_kind");
  }
  return { state, files, reply: { v: 2, kind: req.kind, id: req.id, ...result } };
}

export function views(state, now) {
  const files = {};
  const totals = [];
  const units = Object.values(state.units);
  const notes = Object.values(state.notes);
  for (const id of known) {
    const closed = retired.includes(id);
    const cases = units.filter(u => u.project === id && u.state === "accepted").sort((a,b) => a.seed-b.seed);
    const leased = units.filter(u => u.project === id && u.state === "leased" && u.expires > now).length;
    const scoped = notes.filter(n => n.project === id);
    const published = scoped.filter(n => n.state === "published").map(n => n.published)
      .sort((a,b) => a.published_at-b.published_at || a.note_id.localeCompare(b.note_id));
    totals.push({ id, retired: closed, total: capacity, accepted: cases.length, leased, exhausted: 0,
      open: closed ? 0 : capacity-cases.length-leased, review_pending: scoped.filter(n => n.state === "pending").length,
      review_adopted: scoped.filter(n => ["adopted","published"].includes(n.state)).length, published: published.length });
    files["cases/" + id + ".json"] = { version, project: id, results: cases.map(publicUnit) };
    files["published/" + id + ".json"] = { version, project: id, notes: published };
  }
  files["status.json"] = { version, capacity_per_project: capacity, updated_at: now, projects: totals };
  return files;
}
