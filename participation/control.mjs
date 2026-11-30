import catalog from "./catalog.json" with { type: "json" };
import { expected } from "./tasks.mjs";
import { reviewPage, participationPage } from "./review.mjs";

const cards = new Map(catalog.projects.map(p => [p.id, p]));
const CAPACITY = 256;
const LEASE = 300;
const ATTEMPTS = 3;
const utf8 = new TextEncoder();
const nowSeconds = () => Math.floor(Date.now() / 1000);
const statement = (db, sql, ...args) => args.length ? db.prepare(sql).bind(...args) : db.prepare(sql);
const rows = async (db, sql, ...args) => (await statement(db, sql, ...args).all()).results;
const first = (db, sql, ...args) => statement(db, sql, ...args).first();
const mutate = (db, sql, ...args) => statement(db, sql, ...args).run();
const projectFor = x => { if (!cards.has(x)) fail(400, "unknown_project"); return x; };
// The persisted key namespaces every seed by its immutable catalogue release.
const firstRelease = "2026-11-30.1";
const storageKey = (project,version=catalog.version) => version + "/" + project;
function series(key) {
  const parts=key.split("/");
  return parts.length===2 ? {version:parts[0],project:parts[1]} : {version:firstRelease,project:key};
}

class HttpError extends Error {
  constructor(status, code) { super(code); this.status = status; }
}
function fail(status, code) { throw new HttpError(status, code); }
function response(data, status = 200, isPublic = false) {
  const headers = {"Content-Type":"application/json; charset=utf-8","Cache-Control":"no-store","X-Content-Type-Options":"nosniff"};
  if (isPublic) headers["Access-Control-Allow-Origin"] = "*";
  return new Response(JSON.stringify(data), {status,headers});
}
function keys(obj, allowed) {
  if (!obj || typeof obj !== "object" || Array.isArray(obj) ||
      Object.keys(obj).some(key => !allowed.includes(key))) fail(400, "invalid_fields");
}
function canon(obj) {
  if (Array.isArray(obj)) return "[" + obj.map(canon).join(",") + "]";
  if (obj && typeof obj === "object") return "{" + Object.keys(obj).sort().map(k => JSON.stringify(k) + ":" + canon(obj[k])).join(",") + "}";
  return JSON.stringify(obj);
}
async function digest(value) {
  const hash = await crypto.subtle.digest("SHA-256", utf8.encode(value));
  return Array.from(new Uint8Array(hash), x => x.toString(16).padStart(2,"0")).join("");
}
async function readBody(request) {
  if (!/^application\/json(?:;|$)/i.test(request.headers.get("content-type") || "")) fail(415, "json_required");
  const max = 12 * 1024;
  if (Number(request.headers.get("content-length")) > max) fail(413,"too_large");
  const reader = request.body?.getReader();
  if (!reader) fail(400,"empty_body");
  const decoder = new TextDecoder("utf-8",{fatal:true});
  let text = "", size = 0;
  while (true) {
    const {done,value} = await reader.read();
    if (done) break;
    size += value.byteLength;
    if (size > max) { await reader.cancel(); fail(413,"too_large"); }
    try { text += decoder.decode(value,{stream:true}); } catch { fail(400,"invalid_utf8"); }
  }
  let body;
  try { body = JSON.parse(text + decoder.decode()); } catch { fail(400,"invalid_json"); }
  if (!body || typeof body !== "object" || Array.isArray(body)) fail(400,"object_required");
  return body;
}
function unitView(row) {
  const scope=series(row.project);
  const view = {...scope, seed:row.seed, generation:row.generation, backend:row.backend, state:row.state,
    work_unit_id:storageKey(scope.project,scope.version) + "/" + row.seed};
  if (row.state === "accepted") Object.assign(view, {receipt:row.receipt, digest:row.digest, result:JSON.parse(row.result), accepted_at:row.accepted_at});
  else view.expires = row.expires;
  return view;
}
async function publicStatus(db, now) {
  const grouped = await rows(db,"SELECT u.project, COUNT(CASE WHEN u.state='accepted' THEN 1 END) accepted, " +
    "COUNT(CASE WHEN u.state='leased' AND u.expires>? THEN 1 END) leased, " +
    "COUNT(CASE WHEN u.state!='accepted' AND u.generation>=? AND u.expires<=? THEN 1 END) exhausted FROM units u GROUP BY u.project",
    now,ATTEMPTS,now);
  const notes = await rows(db,"SELECT u.project, COUNT(CASE WHEN n.state='pending' THEN 1 END) review_pending, " +
    "COUNT(CASE WHEN n.state IN ('adopted','published') THEN 1 END) review_adopted,COUNT(CASE WHEN n.state='published' THEN 1 END) published " +
    "FROM notes n JOIN units u ON u.receipt=n.work_receipt GROUP BY u.project");
  return {version:catalog.version, capacity_per_project:CAPACITY, updated_at:now, projects:catalog.projects.map(p => {
    const d = grouped.find(x=>x.project === storageKey(p.id)) || {};
    const n = notes.find(x=>x.project === storageKey(p.id)) || {};
    return {id:p.id, total:CAPACITY, accepted:d.accepted||0, leased:d.leased||0, exhausted:d.exhausted||0,
      open:CAPACITY-(d.accepted||0)-(d.leased||0)-(d.exhausted||0), review_pending:n.review_pending||0,
      review_adopted:n.review_adopted||0, published:n.published||0};
  })};
}
async function deviceId(request) {
  const match = /^Bearer ([A-Za-z0-9_-]{43})$/.exec(request.headers.get("authorization") || "");
  if (!match) fail(401,"device_token_required");
  return digest("mindupload-device/v1/" + match[1]);
}
async function register(db, id, body, request, now) {
  keys(body,["projects","version"]);
  if (body.version !== catalog.version) fail(409,"update_client");
  if (!Array.isArray(body.projects) || !body.projects.length || body.projects.length > cards.size) fail(400,"invalid_projects");
  const chosen = [...new Set(body.projects.map(projectFor))];
  const previous = await first(db,"SELECT mode FROM devices WHERE id=?",id);
  if (previous?.mode === "revoked") fail(403,"revoked_device");
  if (!previous) {
    const day = Math.floor(now / 86400);
    const ip = request.headers.get("cf-connecting-ip");
    const bucket = await digest("registration/" + day + "/" + (ip || "shared"));
    const count = await first(db,"INSERT INTO registration_limits(bucket,count,day) VALUES(?,1,?) ON CONFLICT(bucket) DO UPDATE SET count=count+1 WHERE count<? RETURNING count",bucket,day,ip?64:1000);
    if (!count) fail(429,"registration_limit");
    await mutate(db,"DELETE FROM registration_limits WHERE day<?",day-1);
  }
  await mutate(db,"INSERT INTO devices(id,projects,mode,created) VALUES(?,?,'active',?) ON CONFLICT(id) DO UPDATE SET " +
    "projects=(SELECT json_group_array(value) FROM (SELECT value FROM json_each(devices.projects) UNION SELECT value FROM json_each(excluded.projects))) WHERE devices.mode!='revoked'",
    id,JSON.stringify(chosen),now);
  return {registered:true,version:catalog.version};
}
async function lease(db, id, body, allowed, now) {
  keys(body,["project","request_id","backend","version"]);
  if (body.version !== catalog.version) fail(409,"update_client");
  const project = projectFor(body.project);
  if (!allowed.includes(project)) fail(403,"project_not_enabled");
  if (!/^[0-9a-f]{32}$/.test(String(body.request_id))) fail(400,"invalid_request_id");
  if (body.backend !== "cpu" && !(body.backend === "gpu" && project === "neurocore")) fail(400,"unsupported_backend");
  const key=storageKey(project);
  const prior = await first(db,"SELECT * FROM units WHERE holder=? AND project=? AND request_id=?",id,key,body.request_id);
  if (prior && (prior.state === "accepted" || (prior.state === "leased" && prior.expires > now))) return unitView(prior);
  // One atomic write chooses a vacant seed, replaces an expired generation and checks the current device mode.
  await mutate(db,"WITH RECURSIVE seeds(n) AS (VALUES(0) UNION ALL SELECT n+1 FROM seeds WHERE n+1<?) " +
    "INSERT INTO units(project,seed,state,holder,generation,expires,request_id,backend) " +
    "SELECT ?,s.n,'leased',?,1,?,?,? FROM seeds s LEFT JOIN units u ON u.project=? AND u.seed=s.n " +
    "WHERE (u.seed IS NULL OR (u.state!='accepted' AND u.expires<=? AND u.generation<?)) " +
    "AND EXISTS(SELECT 1 FROM devices WHERE id=? AND mode='active') " +
    "AND NOT EXISTS(SELECT 1 FROM units WHERE holder=? AND project=? AND " +
    "((state='leased' AND expires>?) OR (state='accepted' AND request_id=?))) " +
    "ORDER BY s.n LIMIT 1 ON CONFLICT(project,seed) DO UPDATE SET state='leased',holder=excluded.holder,generation=units.generation+1," +
    "expires=excluded.expires,request_id=excluded.request_id,backend=excluded.backend",
    CAPACITY,key,id,now+LEASE,body.request_id,body.backend,key,now,ATTEMPTS,id,id,key,now,body.request_id);
  const active = await first(db,"SELECT * FROM units WHERE holder=? AND project=? AND " +
    "((request_id=? AND state='accepted') OR (state='leased' AND expires>?)) ORDER BY state='accepted' DESC LIMIT 1",id,key,body.request_id,now);
  return active ? unitView(active) : {state:"no_work",project};
}
function identity(b) {
  projectFor(b.project);
  if (!Number.isInteger(b.seed) || b.seed<0 || b.seed>=CAPACITY || !Number.isInteger(b.generation) || b.generation<1) fail(400,"invalid_attempt");
}
async function attempt(db, id, body, now, heartbeat) {
  keys(body,heartbeat?["project","seed","generation","version"]:["project","seed","generation","version","result"]);
  identity(body);
  if ((body.version ?? firstRelease)!==catalog.version) fail(409,"update_client");
  const args=[storageKey(body.project),body.seed,id,body.generation];
  const load = () => first(db,"SELECT * FROM units WHERE project=? AND seed=? AND holder=? AND generation=?",...args);
  const row = await load();
  if (!row) fail(409,"stale_generation");
  if (row.state==="accepted") {
    if (!heartbeat && canon(body.result)!==row.result) fail(409,"different_result");
    return unitView(row);
  }
  const current = " WHERE project=? AND seed=? AND holder=? AND generation=? AND state='leased' AND expires>? " +
    "AND EXISTS(SELECT 1 FROM devices WHERE id=? AND mode IN ('active','paused'))";
  const params=[...args,now,id];
  if (row.state!=="leased" || row.expires<=now) fail(409,"stale_generation");
  if (heartbeat) {
    const update=await mutate(db,"UPDATE units SET expires=?" + current,now+LEASE,...params);
    if (!update.meta.changes) fail(409,"stale_generation");
  } else {
    const reference=canon(expected(body.project,row.seed));
    if (canon(body.result)!==reference) {
      await mutate(db,"UPDATE units SET state='open',expires=0" + current,...params);
      fail(422,"independent_check_failed");
    }
    const checksum=await digest(canon({version:catalog.version,project:body.project,seed:row.seed,result:JSON.parse(reference)}));
    await mutate(db,"UPDATE units SET state='accepted',receipt=?,digest=?,result=?,accepted_at=?,expires=0" + current,
      crypto.randomUUID(),checksum,reference,now,...params);
  }
  const result=await load();
  if (!result || (!heartbeat && result.state!=="accepted")) fail(409,"stale_generation");
  return unitView(result);
}
function proposalText(value) {
  if (typeof value!=="string" || value.trim().length<10 || [...value].length>600 ||
    /[\u0000-\u0008\u000b-\u001f]|https?:\/\/|-----BEGIN|(?:sk-|gh[pousr]_|github_pat_)[A-Za-z0-9_-]{12,}/i.test(value)) fail(400,"short_original_text_required");
  return value.trim();
}
async function note(db,id,b,now,allowed) {
  keys(b,["receipt","locator","observation","next_check"]);
  const assigned = await first(db,"SELECT project,holder FROM units WHERE receipt=? AND state='accepted'",String(b.receipt||""));
  if (!assigned) fail(404,"receipt_not_found");
  const scope=series(assigned.project);
  if (scope.version!==catalog.version) fail(409,"catalogue_closed");
  if (!allowed.includes(scope.project)) fail(403,"project_not_enabled");
  if (b.locator !== cards.get(scope.project).locator) fail(422,"source_locator_mismatch");
  const observation=proposalText(b.observation), next=proposalText(b.next_check);
  const own=assigned.holder===id;
  await mutate(db,"INSERT INTO notes(receipt,work_receipt,holder,locator,observation,next_check,created) " +
    "SELECT ?,?,?,?,?,?,? WHERE ?=1 OR (SELECT COUNT(*) FROM notes WHERE work_receipt=? AND holder!=?)<2 " +
    "ON CONFLICT(work_receipt,holder) DO NOTHING",own?b.receipt:crypto.randomUUID(),b.receipt,id,b.locator,observation,next,now,own?1:0,b.receipt,assigned.holder);
  const saved=await first(db,"SELECT * FROM notes WHERE work_receipt=? AND holder=?",b.receipt,id);
  if (!saved) fail(409,"case_fully_reviewed");
  if (saved.observation!==observation || saved.next_check!==next) fail(409,"different_note_already_received");
  return {receipt:saved.receipt,work_receipt:b.receipt,project:scope.project,review:saved.state};
}
function editorIdentity(request,env) {
  const signedEmail=request.headers.get("oai-authenticated-user-email");
  return Boolean(request.headers.get("oai-authenticated-user-id") && env.REVIEWER_EMAIL && signedEmail && signedEmail.toLowerCase()===env.REVIEWER_EMAIL.toLowerCase());
}
async function dispatch(request,env) {
  const url=new URL(request.url), path=url.pathname, method=request.method, now=nowSeconds();
  const db=env.DB;
  if (method==="GET" && path==="/") return Response.redirect("https://mind-upload.com/contribute/",302);
  if (method==="GET" && path==="/participate") return participationPage(url.searchParams.get("lang")==="en"?"en":"ja");
  if (method==="GET" && path==="/v1/catalog") return response(catalog,200,true);
  if (method==="GET" && path==="/v1/status") return response(await publicStatus(db,now),200,true);
  if (method==="GET" && (path==="/v1/results" || path==="/v1/published")) {
    const project=projectFor(url.searchParams.get("project"));
    const version=url.searchParams.get("version")??catalog.version;
    if (!/^\d{4}-\d\d-\d\d\.\d{1,4}$/.test(version)) fail(400,"invalid_version");
    const rawAfter=url.searchParams.get("after") ?? "-1";
    if (!/^(?:-1|0|[1-9]\d{0,2})$/.test(rawAfter)) fail(400,"invalid_cursor");
    const query=path==="/v1/results"
      ? "SELECT * FROM units WHERE project=? AND state='accepted' AND seed>? ORDER BY seed LIMIT 64"
      : "SELECT u.seed,n.receipt,n.work_receipt,n.locator,n.observation,n.next_check FROM notes n JOIN units u ON u.receipt=n.work_receipt WHERE u.project=? AND n.state='published' AND u.seed>? ORDER BY u.seed,n.receipt LIMIT 768";
    const batch=await rows(db,query,storageKey(project,version),Number(rawAfter));
    return response({project,version,results:path==="/v1/results"?batch.map(unitView):batch,next_after:path==="/v1/results" && batch.length===64?batch.at(-1).seed:null},200,true);
  }
  if (path==="/review" || path.startsWith("/v1/editor/")) {
    if (!editorIdentity(request,env)) {
      if(path==="/review" && method==="GET" && !request.headers.get("oai-authenticated-user-id"))
        return Response.redirect(url.origin+"/signin-with-chatgpt?return_to=%2Freview",302);
      fail(403,"editor_only");
    }
    if(path==="/review" && method==="GET") return reviewPage();
    if(path==="/v1/editor/queue" && method==="GET") {
      const queue=await rows(db,"SELECT u.project,u.seed,u.result,n.receipt,n.locator,n.observation,n.next_check,n.state FROM notes n JOIN units u ON u.receipt=n.work_receipt WHERE n.state IN ('pending','adopted') ORDER BY n.created LIMIT 100");
      return response(queue.map(n=>({...n,...series(n.project)})));
    }
    if(path==="/v1/editor/decide" && method==="POST"){
      if(request.headers.get("origin")!==url.origin) fail(403,"same_origin_required");
      const b=await readBody(request); keys(b,["receipt","decision"]);
      const from={adopted:"pending",declined:"pending",published:"adopted"}[b.decision];
      if(typeof from!=="string") fail(400,"invalid_decision");
      const updated=await mutate(db,"UPDATE notes SET state=?,reviewed=? WHERE receipt=? AND state=?",b.decision,now,String(b.receipt),from);
      if(!updated.meta.changes) fail(409,"review_state_changed");
      return response({receipt:b.receipt,review:b.decision});
    }
    fail(404,"unknown_route");
  }
  const deviceRoutes=["/v1/device","/v1/mine","/v1/lease","/v1/reading","/v1/result","/v1/heartbeat","/v1/note","/v1/pause","/v1/stop","/v1/resume","/v1/revoke"];
  if(!deviceRoutes.includes(path)) fail(404,"unknown_route");
  if((path==="/v1/mine" && method!=="GET") || (path!=="/v1/mine" && method!=="POST")) fail(405,"method_not_allowed");
  const id=await deviceId(request);
  const body=method==="POST"?await readBody(request):null;
  if(path==="/v1/device") return response(await register(db,id,body,request,now));
  const device=await first(db,"SELECT projects,mode FROM devices WHERE id=?",id);
  if(!device || device.mode==="revoked") fail(401,"unknown_or_revoked_device");
  if(path==="/v1/mine"){
    const mine=await rows(db,"SELECT u.*,n.state AS review FROM units u LEFT JOIN notes n ON u.receipt=n.work_receipt AND n.holder=u.holder WHERE u.holder=? AND u.state='accepted' ORDER BY accepted_at DESC,project LIMIT 256",id);
    const editorial=await rows(db,"SELECT u.project,n.receipt,n.work_receipt,n.state review FROM notes n JOIN units u ON u.receipt=n.work_receipt WHERE n.holder=? ORDER BY n.created DESC LIMIT 256",id);
    return response({mode:device.mode,projects:JSON.parse(device.projects),receipts:mine.map(r=>({...unitView(r),review:r.review})),editorial:editorial.map(n=>({...n,...series(n.project)}))});
  }
  if (["/v1/pause","/v1/stop","/v1/resume","/v1/revoke"].includes(path)) {
    keys(body,[]);
    const mode={"/v1/pause":"paused","/v1/stop":"stopped","/v1/resume":"active","/v1/revoke":"revoked"}[path];
    const updates=[statement(db,"UPDATE devices SET mode=? WHERE id=? AND mode!='revoked'",mode,id)];
    if(mode==="stopped" || mode==="revoked") updates.push(statement(db,"UPDATE units SET state='open',expires=0 WHERE holder=? AND state='leased'",id));
    await db.batch(updates);
    return response({mode});
  }
  if (device.mode==="stopped") fail(409,"device_stopped");
  if(path==="/v1/note") return response(await note(db,id,body,now,JSON.parse(device.projects)));
  if(path==="/v1/reading"){
    keys(body,["project"]); const project=projectFor(body.project);
    if(device.mode!=="active" || !JSON.parse(device.projects).includes(project)) fail(403,"reading_not_enabled");
    const work=await first(db,"SELECT u.* FROM units u WHERE project=? AND state='accepted' AND NOT EXISTS " +
      "(SELECT 1 FROM notes WHERE work_receipt=u.receipt AND holder=?) AND (u.holder=? OR (SELECT COUNT(*) FROM notes WHERE work_receipt=u.receipt AND holder!=u.holder)<2) " +
      "ORDER BY seed LIMIT 1",storageKey(project),id,id);
    return response(work?{...unitView(work),card:cards.get(project)}:{project,state:"no_work"});
  }
  if(path==="/v1/lease"){
    if(device.mode!=="active") fail(409,"device_"+device.mode);
    return response(await lease(db,id,body,JSON.parse(device.projects),now));
  }
  return response(await attempt(db,id,body,now,path==="/v1/heartbeat"));
}
export default {
  async fetch(request,env) {
    try { return await dispatch(request,env); }
    catch(error) {
      if(error instanceof HttpError) return response({error:error.message},error.status);
      return response({error:"service_unavailable"},503);
    }
  }
};
