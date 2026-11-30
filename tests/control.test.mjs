import { test } from "node:test";
import assert from "node:assert/strict";
import { DatabaseSync } from "node:sqlite";
import { readFileSync } from "node:fs";
import { randomBytes, randomUUID } from "node:crypto";
import worker from "../participation/control.mjs";
import { expected } from "../participation/tasks.mjs";
import catalog from "../participation/catalog.json" with {type:"json"};

function service() {
  const sqlite=new DatabaseSync(":memory:");
  const hooks={};
  sqlite.exec(readFileSync(new URL("../participation/0000_participation.sql",import.meta.url),"utf8"));
  function prepare(sql, values=[]) {
    const query=sqlite.prepare(sql);
    return {bind:(...args)=>prepare(sql,args), first:async()=>query.get(...values)??null,
      all:async()=>({results:query.all(...values)}), run:async()=>{
        if (sql.startsWith("WITH RECURSIVE") && hooks.beforeAllocation) await hooks.beforeAllocation();
        return {meta:query.run(...values)};
      }};
  }
  const env={DB:{prepare,batch:async a=>{
    sqlite.exec("BEGIN"); try { const b=[]; for(const x of a)b.push(await x.run()); sqlite.exec("COMMIT");return b; }
    catch(e){sqlite.exec("ROLLBACK");throw e;}
  }},REVIEWER_EMAIL:"editor@example.test"};
  async function call(path, body, token, headers={}) {
    const init={method:body===undefined?"GET":"POST",headers:{"Content-Type":"application/json",...headers}};
    if(token) init.headers.authorization="Bearer "+token;
    if(body!==undefined)init.body=JSON.stringify(body);
    const r=await worker.fetch(new Request("https://example.test"+path,init),env);
    return {status:r.status,body:await r.json(),headers:r.headers};
  }
  async function device(projects=catalog.projects.map(x=>x.id)) {
    const token=randomBytes(32).toString("base64url");
    assert.equal((await call("/v1/device",{projects,version:catalog.version},token)).status,200);
    return token;
  }
  async function lease(project,token,request_id=randomUUID().replaceAll("-","")){
    return (await call("/v1/lease",{project,backend:"cpu",request_id,version:catalog.version},token)).body;
  }
  const result=(a)=>({project:a.project,seed:a.seed,generation:a.generation,result:expected(a.project,a.seed)});
  return {sqlite,call,device,lease,result,hooks};
}

test("a duplicate acquisition arriving during acceptance reuses the first receipt",async()=>{
  const {hooks,sqlite,call,device,lease,result}=service(), token=await device(["theory"]);
  const requestId=randomUUID().replaceAll("-","");
  let accepted;
  hooks.beforeAllocation=async()=>{
    delete hooks.beforeAllocation;
    const other=await lease("theory",token,requestId);
    accepted=(await call("/v1/result",result(other),token)).body;
  };
  const same=await lease("theory",token,requestId);
  assert.deepEqual(same,accepted);
  assert.equal(sqlite.prepare("SELECT count(*) AS n FROM units").get().n,1);
});

test("all eight work units are independently checked, published once, and attributable to a private device",async()=>{
  const {call,device,lease,result}=service(), token=await device();
  for(const card of catalog.projects){
    const a=await lease(card.id,token);
    assert.equal(a.state,"leased",card.id);
    assert.deepEqual(await lease(card.id,token),a);
    const payload=result(a);
    const ack=await call("/v1/result",payload,token);
    assert.equal(ack.status,200,JSON.stringify(ack));
    assert.equal(ack.body.state,"accepted");
    assert.deepEqual((await call("/v1/result",payload,token)).body,ack.body);
    assert.equal((await call("/v1/results?project="+card.id)).body.results[0].digest,ack.body.digest);
  }
  assert.equal((await call("/v1/mine",undefined,token)).body.receipts.length,8);
  const overview=await call("/v1/status");
  assert.equal(overview.headers.get("access-control-allow-origin"),"*");
  assert.ok(overview.body.projects.every(p=>p.open===255 && p.accepted===1));
  assert.equal((await call("/v1/mine")).status,401);
});

test("lease expiry, retry generation, independent mismatch, pause and revoke",async()=>{
  const {sqlite,call,device,lease,result}=service(), a=await device(["theory"]), b=await device(["theory"]);
  const old=await lease("theory",a);
  assert.equal((await lease("resources",a)).error,"project_not_enabled");
  assert.equal((await call("/v1/heartbeat",{project:"theory",seed:old.seed,generation:old.generation},a)).status,200);
  sqlite.prepare("UPDATE units SET expires=0 WHERE project=?").run(catalog.version+"/theory");
  const newer=await lease("theory",b);
  assert.equal(newer.seed,old.seed); assert.equal(newer.generation,2);
  assert.equal((await call("/v1/result",result(old),a)).status,409);
  assert.equal((await call("/v1/result",{...result(newer),result:{}},b)).status,422);
  const last=await lease("theory",a); assert.equal(last.generation,3);
  await call("/v1/pause",{},a);
  assert.equal((await lease("theory",a)).error,"device_paused");
  assert.equal((await call("/v1/result",result(last),a)).status,200);
  await call("/v1/resume",{},a); await lease("theory",a);
  await call("/v1/stop",{},a);
  assert.equal((await lease("theory",a)).error,"device_stopped");
  assert.equal((await call("/v1/status")).body.projects.find(x=>x.id==="theory").leased,0);
  await call("/v1/revoke",{},a);
  assert.equal((await call("/v1/device",{projects:["theory"],version:catalog.version},a)).status,403);
});

test("browser-only and device proposals are private and only appear after separate editorial decisions",async()=>{
  const {call,device,lease,result}=service(), a=await device(), b=await device();
  const assigned=await lease("openri",a);
  const work=(await call("/v1/result",result(assigned),a)).body;
  const reading=(await call("/v1/reading",{project:"openri"},b)).body;
  assert.equal(reading.receipt,work.receipt);
  const note={receipt:work.receipt,locator:reading.card.locator,observation:"A rounding boundary needs independent review.",next_check:"Compare both neighboring displayed intervals."};
  const mine=await call("/v1/note",note,a), reader=await call("/v1/note",note,b);
  assert.equal(mine.body.review,"pending"); assert.equal(reader.body.review,"pending");
  assert.notEqual(reader.body.receipt,work.receipt);
  assert.deepEqual((await call("/v1/note",note,b)).body,reader.body);
  assert.equal((await call("/v1/note",{...note,observation:"A different text with the same receipt."},b)).status,409);
  assert.equal((await call("/v1/note",{...note,locator:"unverified"},b)).status,422);
  assert.equal((await call("/v1/reading",{project:"openri"},b)).body.state,"no_work");
  assert.deepEqual((await call("/v1/published?project=openri")).body.results,[]);
  assert.equal((await call("/v1/status")).body.projects.find(x=>x.id==="openri").accepted,1);
  const editor={"oai-authenticated-user-id":"site-user","oai-authenticated-user-email":"editor@example.test",origin:"https://example.test"};
  assert.equal((await call("/v1/editor/queue")).status,403);
  assert.equal((await call("/v1/editor/queue",undefined,null,editor)).body.length,2);
  const decision={receipt:reader.body.receipt,decision:"published"};
  assert.equal((await call("/v1/editor/decide",decision,null,editor)).status,409);
  assert.equal((await call("/v1/editor/decide",{...decision,decision:"adopted"},null,editor)).status,200);
  assert.deepEqual((await call("/v1/published?project=openri")).body.results,[]);
  assert.equal((await call("/v1/editor/decide",decision,null,editor)).status,200);
  assert.equal((await call("/v1/published?project=openri")).body.results.length,1);
  assert.equal((await call("/v1/mine",undefined,b)).body.editorial[0].review,"published");
});
