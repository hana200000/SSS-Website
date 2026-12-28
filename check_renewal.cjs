'use strict';
const assert=require('node:assert/strict'),M=require('./features/renewal-model.js');
const fields={notice:'2027-09-30',delivery:'4',start:'2028-01-01',switch:'90',review:'14',planned:'2027-09-26',
              renew:'1140000',base:'1080000',move:'90000'};
function run(args={}){return M.calculate({...fields,...args});}
assert.deepEqual(run().plan,{notice:'2027-09-30',start:'2028-01-01',switchDays:90,delivery:4,review:14,planned:'2027-09-26',
  sendBy:'2027-09-26',appointBy:'2027-10-03',decide:'2027-09-26',begin:'2027-09-12',limit:'notice',margin:0,checkOrder:false});
assert.deepEqual(run().prices,{renew:114000000n,base:108000000n,move:9000000n,total:117000000n,gap:3000000n,equal:6000000n,lower:'renew'});
assert.equal(run({switch:'97'}).plan.limit,'both');
assert.equal(run({switch:'98'}).plan.margin,-1);
assert.equal(run({planned:''}).plan.margin,null);
assert.equal(run({move:'٦٠٬٠٠٠٫٠٠'}).prices.lower,'tie');
assert.equal(run({move:'۵۹۹۹۹٫۹۹'}).prices.gap,-1n);
assert.equal(run({notice:'٢٠٢٨-٠٣-٠١',delivery:'1',start:'2030-03-04'}).plan.decide,'2028-02-29');
assert.equal(run({notice:'2028-03-01'}).plan.checkOrder,true);
assert.equal(run({notice:'0001-01-01'}).issues.notice,'early');
assert.equal(run({notice:'0001-01-06'}).issues.review,'early');
assert.equal(run({start:'0001-01-06'}).issues.start,'early');
for(const k of ['review','delivery','switch','start','notice','planned']){
 for(const v of ['-1','2029-02-29','1e2','1.0','2027/10/11','3651','١،٢']){
  const r=run({[k]:v});assert.equal(r.plan,null);assert.ok(r.prices&&r.issues[k]);
 }
}
for(const k of ['renew','base','move']){
 for(const v of ['-1','100,12','0.001','1,50.20','0x1','1e2','100000000000.01','',true]){
  const r=run({[k]:v});assert.equal(r.prices,null);assert.ok(r.plan&&r.issues[k]);
 }
 assert.ok(run({[k]:'100,000,000,000'}).prices);
 assert.equal(!!run({[k]:'0'}).prices,k==='move');
}
// Construct the two decision dates first, then count forward independently.
let seed=261226;
function sample(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%n;}
function iso(y,m,d){return new Date(Date.UTC(y,m,d)).toISOString().slice(0,10);}
function money(n){return (n/100).toFixed(2);}
const limits={notice:0,handover:0,both:0},lower={renew:0,switch:0,tie:0};
for(let i=0;i<20000;i++){
 const y=1900+sample(400),month=sample(12),d=1+sample(28),review=sample(3651),delivery=sample(3651),days=sample(3651);
 const shift=i%5===0?0:sample(2001)-1000,offset=sample(601)-300;
 const incumbent=1+sample(200000000),service=1+sample(200000000),cost=sample(200000000);
 const renew=i%6===0?service+cost:incumbent;
 const {plan:p,prices:v,issues}=run({
   notice:iso(y,month,d+delivery),start:iso(y,month,d+shift+days),planned:iso(y,month,d+offset),
   delivery:String(delivery),switch:String(days),review:String(review),renew:money(renew),base:money(service),move:money(cost)});
 assert.deepEqual(issues,{});
 const delta=Math.min(0,shift);
 assert.equal(p.sendBy,iso(y,month,d));assert.equal(p.appointBy,iso(y,month,d+shift));
 assert.equal(p.decide,iso(y,month,d+delta));assert.equal(p.begin,iso(y,month,d+delta-review));
 assert.equal(p.margin,delta-offset);assert.equal(p.limit,shift===0?'both':shift<0?'handover':'notice');
 const signed=service+cost-renew;
 assert.equal(Number(v.gap),signed);assert.equal(Number(v.equal),renew-service);
 assert.equal(v.lower,signed===0?'tie':signed<0?'switch':'renew');
 limits[p.limit]++;lower[v.lower]++;
}
console.log('PASS 20000 independent date and price scenarios; invalid, partial, leap and one-halala cases',limits,lower);
