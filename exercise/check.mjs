// Offline checker. Use only the included, reviewed sample.
import fs from 'node:fs';
import {createHash} from 'node:crypto';
import vm from 'node:vm';
import assert from 'node:assert/strict';
// Git clients on Windows can check out this text fixture with CRLF.
const data=fs.readFileSync(new URL('./n8n-request-replays.json',import.meta.url),'utf8').replace(/\r\n/g,'\n');
const sha=createHash('sha256').update(data).digest('hex');
assert.equal(sha,'b4cb078515d5ea4b3ec8afa9780c26767d54b2a54d541544980eafa85b7216ae',
  'The fixture differs from the reviewed example. Restore the supplied file first.');
const flow=JSON.parse(data);
assert.equal(flow.active,false);
assert.deepEqual(flow.nodes.map(n=>n.name),['Run manually','Create sample requests','Review requests']);
assert(flow.nodes.every(n=>!n.credentials));
const ctx=vm.createContext({}, {codeGeneration:{strings:false,wasm:false}});
const makeBody=flow.nodes[1].parameters.jsCode,checkBody=flow.nodes[2].parameters.jsCode;
const [create,review]=new vm.Script('[(function(){'+makeBody+'}), (function($input){'+checkBody+'})]').runInContext(ctx);
const rows=Array.from(create(),e=>Object.freeze({json:Object.freeze({...e.json})}));
assert.equal(rows.length,7);
const variations=new Set();
const firstReady={Quote:0,other:0}, conflictSeen={quote:0,support:0};
const split={pairs:0,conflictBoth:0,duplicateBoth:0,overlap:0};
function checkSplit(order,cut) {
  const parts=[order.slice(0,cut),order.slice(cut)];
  const results=parts.flatMap(part=>review({all:()=>part})).map(row=>row.json);
  assert.equal(results.length,7);
  const ready=id=>results.filter(row=>row.event_id===id && row.status==='ready').map(row=>row.queue).sort();
  const apart=id=>parts.every(part=>part.some(row=>row.json.event_id===id));
  const conflict=apart('demo-203'), replay=apart('demo-201');
  assert.deepEqual(ready('demo-203'),conflict?['sales','support']:[]);
  assert.deepEqual(ready('demo-201'),replay?['sales','sales']:['sales']);
  assert.deepEqual(ready('demo-202'),['support']);
  split.pairs++;
  if (conflict) split.conflictBoth++;
  if (replay) split.duplicateBoth++;
  if (conflict && replay) split.overlap++;
}
function inspect(indices) {
  const order=indices.map(i=>rows[i]);
  const output=review({all:()=>order});
  const valid={}, counted={};let conflicted=0;
  assert.equal(output.length,7);
  output.forEach(({json:v,pairedItem:pair},idx)=>{
    assert.equal(pair.item,idx);
    const src=order[idx].json;
    const id=src.event_id??null;
    const topic=src.topic.trim().toLowerCase();
    assert.equal(v.event_id,id);
    counted[v.status]=(counted[v.status]??0)+1;
    if(id==='demo-201'){
      if(valid[id]) {
        assert.equal(v.reason,'identical_retry');
        assert.equal(v.status,'duplicate');
      } else {
        assert.equal(v.status,'ready');
        firstReady[src.topic==='Quote'?'Quote':'other']++;
      }
    } else if(id==='demo-202'){ assert.equal(v.status,'ready'); }
    else if(id==='demo-203'){
      if(!conflicted) conflictSeen[topic]++;
      conflicted++;
      assert.equal(v.reason,'conflicting_topics');
      assert.equal(v.status,'manual_review');
    } else {
      assert.equal(v.status,'manual_review');
      assert.equal(v.reason,id===null?'invalid_event_id':'unsupported_topic');
    }
    if(v.status==='ready'){
      assert.equal(v.reason,null); assert(!valid[id]);valid[id]=v.queue;
    }else assert.equal(v.queue,null);
  });
  assert.equal(conflicted,2);
  assert.deepEqual(valid,{'demo-201':'sales','demo-202':'support'});
  assert.deepEqual(counted,{ready:2,duplicate:1,manual_review:4});
  for (let cut=1;cut<order.length;cut++) checkSplit(order,cut);
  variations.add(indices.join(''));
}
function visit(order,remaining){
  if(!remaining.length){inspect(order);return}
  for(const n of remaining)visit([...order,n],remaining.filter(i=>i!==n));
}
visit([],rows.map((r,i)=>i));
assert.equal(variations.size,5040);
assert.deepEqual(firstReady,{Quote:2520,other:2520});
assert.deepEqual(conflictSeen,{quote:2520,support:2520});
const firstConflict=rows.filter(r=>r.json.event_id==='demo-203');
const separated=firstConflict.map(row=>review({all:()=>[row]})[0].json);
assert.deepEqual(separated.map(x=>x.status),['ready','ready']);
assert.deepEqual(separated.map(x=>x.queue),['sales','support']);
const countPair=Array.from({length:6},(_,j)=>(j+1)*(6-j)).reduce((a,b)=>a+b,0)*2*120;
assert.equal(split.pairs,5040*6);
assert.equal(split.conflictBoth,countPair);
assert.equal(split.duplicateBoth,countPair);
const countOverlap=Array.from({length:6},(_,j)=>(j+1)*j*(6-j)*(5-j)).reduce((a,b)=>a+b,0)*4*6;
assert.equal(split.overlap,countOverlap);
console.log(JSON.stringify({split,fixture_sha256:sha,environment:'node-vm offline, original Code node bodies, no n8n runtime',
  permutations:variations.size,each:{ready:2,duplicate:1,manual_review:4},conflictSeen,firstReady,
  split_conflict:separated.map(v=>v.queue),external_calls:0,queue_writes:0}));
