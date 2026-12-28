/* Independent daily consumption and enumerated dispatch checks. */
'use strict';
const {calculate}=require('./features/continuity-model.js');
const {strict:assert}=require('node:assert');
let seed=261226;
function random(exclusive){
  seed=(Math.imul(seed,1664525)+1013904223)>>>0;
  return seed%exclusive;
}
function asText(values){return Object.fromEntries(Object.entries(values).map(([key,v])=>[key,String(v)]));}
function visit(stock,daily,days,fast=-1,move=0){
  let lost=0,affected=0,first=null,before=0;
  for(let t=0;t<days;t++){
    if(t===fast)stock+=move;
    const used=Math.min(stock,daily);
    if(used<daily){
      affected++;
      if(first===null)first=BigInt(t+1);
      if(t<fast)before+=daily-used;
    }
    lost+=daily-used;
    stock-=used;
  }
  return {lost,affected,first,before};
}
const serial=h=>String(Math.floor(h/100))+'.'+String(h%100).padStart(2,'0');
let checked=0,trials=0,slacks=0,late=0,partial=0,noshort=0,double=0;
function compare(actual,start,daily,days){
  const result=visit(start,daily,days);
  assert.equal(actual.lost,BigInt(result.lost));
  assert.equal(actual.affected,BigInt(result.affected));
  assert.equal(actual.first,result.first);
  assert.equal(actual.met,BigInt(daily*days-result.lost));
  assert.equal(actual.full,BigInt(Math.floor(start/daily)));
}
for(let i=0;i<18000;i++){
  const daily=1+random(19),days=1+random(42);
  const stock=random(1+Math.floor(1.3*daily*days)),fast=random(days+6),order=random(97);
  const price=random(130224),fee=random(450056);
  const input=asText({stock,daily,days,fast,order,premium:serial(price),fixed:serial(fee)});
  const r=calculate('transit',input);
  assert.deepEqual(r.errors,{});
  compare(r.base,stock,daily,days);
  let best=null;
  for(let q=0;q<=order;q++){
    const test=visit(stock,daily,days,fast,q);
    if(!best||test.lost<best.lost)best={...test,q};
    trials++;
  }
  assert.equal(r.move,BigInt(best.q));
  assert.equal(r.residual,BigInt(best.lost));
  assert.equal(r.earlyLoss,BigInt(best.before));
  assert.equal(r.lateLoss,BigInt(best.lost-best.before));
  assert.equal(r.partial,best.q?BigInt(best.q*price+fee):0n);
  assert.equal(r.all,order?BigInt(order*price+fee):0n);
  assert.equal(r.extra,r.all-r.partial);
  assert.equal(r.base.lost,r.residual+r.move);
  let last=null;
  if(r.base.lost>0n){
    for(let t=0;t<=days;t++){
      if(visit(stock,daily,days,fast+t,order).lost===0)last=BigInt(t);
    }
  }else noshort++;
  assert.equal(r.slack,last);
  slacks+=Number(last!==null);
  partial+=Number(best.q>0&&best.lost>0);
  late+=Number(best.before>0);
  const a=random(daily*days+5),b=random(daily*days+5),shared=random(Math.min(a,b)+1);
  const plant=calculate('plant',asText({a,b,shared,daily,days}));
  assert.deepEqual(plant.errors,{});
  const units=new Set();
  for(let n=0;n<a;n++)units.add('A'+n);
  for(let n=0;n<b;n++)units.add((n<shared?'A':'B')+n);
  compare(plant.both,units.size,daily,days);
  compare(plant.onlyA,a,daily,days);
  compare(plant.onlyB,b,daily,days);
  compare(plant.neither,0,daily,days);
  assert.equal(plant.undercount,plant.both.lost-BigInt(visit(a+b,daily,days).lost));
  double+=Number(plant.undercount>0n);
  checked+=2;
}
const example={stock:'٣٢٠',daily:'٤٠',days:'14',fast:'۴',order:'600',premium:'٢٠٫٠٠',fixed:'٠'};
const normal=calculate('transit',example);
assert.deepEqual([normal.move,normal.partial,normal.slack,normal.base.first,normal.residual],
  [240n,480000n,4n,9n,0n]);
assert.equal(calculate('transit',{...example,fast:'٨'}).slack,0n);
const delayed=calculate('transit',{...example,fast:'١٠'});
assert.deepEqual([delayed.move,delayed.residual,delayed.slack],[160n,80n,null]);
const cap=calculate('transit',{...example,fast:'١٠',order:'100',fixed:'٠٫٠١'});
assert.deepEqual([cap.earlyLoss,cap.lateLoss,cap.move,cap.partial],[80n,60n,100n,200001n]);
const plant={daily:'10',days:'35',a:'120',b:'80',shared:'0'};
assert.deepEqual(calculate('plant',plant).both,{stock:200n,full:20n,met:200n,lost:150n,affected:15n,first:21n});
assert.equal(calculate('plant',{...plant,shared:'80'}).both.lost,230n);
let invalid=0;
for(const [k,ex] of [['transit',example],['plant',plant]]){
  for(const key of Object.keys(ex)){
    for(const bad of ['','-1','-0.01','0.010','1٫٧٠٠','١٬٢','1e2','ت','+5','2,40','1\n','1\u200d','١ ٠٠٠','0x10','1,0,234','1.00.00',null,false,NaN,123,undefined,'9'.repeat(27)]){
      const r=calculate(k,{...ex,[key]:bad});
      assert.ok(r.errors[key],key+' '+bad);
      assert.deepEqual(Object.keys(r),['errors']);
      invalid++;
    }
    if(key!=='premium'&&key!=='fixed'){
      assert.ok(calculate(k,{...ex,[key]:'2.10'}).errors[key]);invalid++;
    }
  }
}
for(const [key,bad] of [['days','3651'],['daily','1000001'],['days','0'],['daily','0'],['premium','1,000,000.01'],['fixed','1,000,000.01'],['stock','1000000001'],['order','1000000001'],['fast','3651']]){
  assert.ok(calculate('transit',{...example,[key]:bad}).errors[key]);invalid++;
}
assert.equal(calculate('plant',{...plant,shared:'81'}).errors.shared,'overlap');invalid++;
const max=calculate('transit',{stock:'0',daily:'1,000,000',days:'3650',fast:'0',order:'1,000,000,000',premium:'1,000,000.00',fixed:'999999.99'});
assert.equal(max.partial,100000000099999999n);
assert.equal(max.residual,2650000000n);
assert.throws(()=>calculate('both',{}),TypeError);
console.log('PASS',checked,'scenarios',trials,'dispatch quantities',invalid,'invalid inputs',JSON.stringify({slacks,late,partial,noshort,double}));
