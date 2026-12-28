/* Independent integer checks. Run node check_savings.cjs. No supplier records. */
const assert=require('node:assert/strict');
const S=require('./features/savings-model.js');
const base={base:'100',price:'90',forecast:'1000',units:'800',other:'0',contract:'72000',outside:'0',freight:'0',setup:'2000',ledger:'74000',scope:false};
const mixed={...base,other:'100',contract:'64400',outside:'10300',freight:'300',ledger:'76700'};
const test=x=>S.calculate({...base,...x});
const good=test({});
assert.equal(good.status,'scope');
assert.equal(good.recorded,7400000n);
assert.equal(good.covered,800n);
assert.equal(good.prior,8000000n);
assert.equal(good.priceEffect,800000n);
assert.deepEqual(good.amounts,{plan:1000000n,volume:-200000n,billing:0n,route:0n,extra:0n,transition:-200000n,net:600000n});
assert.deepEqual(good.steps.map(x=>x.end),[1000000n,800000n,800000n,800000n,800000n,600000n,600000n]);
assert.equal(test({scope:true}).status,'matched');
assert.equal(test({ledger:''}).status,'unmatched');
assert.equal(test({scope:'yes'}).status,'scope');
assert.equal(test({scope:true,ledger:'74000.01'}).gap,-1n);
const diff=test({...mixed,scope:true});
assert.equal(diff.status,'gap');
assert.equal(diff.gap,30000n);
assert.equal(diff.actualRateDifference,-270000n);
assert.equal(diff.variance,-700000n);
assert.deepEqual(diff.amounts,{plan:1000000n,volume:-200000n,billing:-140000n,route:-130000n,extra:-30000n,transition:-200000n,net:300000n});
assert.equal(test({...mixed,scope:true,ledger:'٧٧٬٠٠٠٫٠٠'}).status,'matched');
assert.equal(test({units:'0',contract:'0',ledger:'2000'}).amounts.net,-200000n);
assert.equal(test({price:'100',units:'0',contract:'0',ledger:'0',setup:'0'}).amounts.net,0n);
assert.equal(test({base:'89.99',units:'10',contract:'900',setup:'0',ledger:'900'}).amounts.net,-10n);
assert.equal(test({other:'800',contract:'0',outside:'71200'}).amounts.route,80000n);
assert.equal(test({forecast:'0'}).amounts.volume,800000n);
assert.equal(test({price:'0',contract:'0',ledger:'0',setup:'0'}).amounts.net,8000000n);
assert.equal(S.money(-1n),'-0.01');
assert.equal(S.money(0n),'0.00');
assert.equal(S.money(100n),'1.00');
const boundary=test({base:'1,000,000.00',price:'1,000,000',units:'۱٬۰۰۰٬۰۰۰',other:'1',forecast:'1000000',
  contract:'1,000,000,000,000',outside:'1000000000000',setup:'1000000000000',freight:'1000000000000',ledger:'4,000,000,000,000',scope:true});
assert.equal(boundary.status,'matched');
assert.equal(boundary.amounts.net,-300000000000000n);
let invalid=0;
for(const [key,value] of [
  ['units','1.00'],['forecast','1,000,001'],['other','801'],['base','0'],['base','1,000,000.01'],['price','1000001'],
  ['outside','0.01'],['ledger','4000000000000.01'],['contract','1000000000000.01'],['setup','0.001'],
  ...S.keys.flatMap(k=>['-1','+1','1e2','12,34','٠٬٣٠٠','۱٫۲٫۳','1 000','1\n','\u200d0','\ufeff1','١.٢.٣','NaN',null,undefined,false,1,'7'.repeat(34)].map(x=>[k,x])),
  ...S.keys.filter(k=>k!=='ledger').map(k=>[k,''])
]){
  const result=test({[key]:value});
  assert(result.errors?.[key]&&!result.amounts,[key,value].join(' '));
  invalid++;
}
assert.equal(test({other:'800'}).errors.contract,'on');
assert.equal(test({outside:'1'}).errors.outside,'off');
assert.equal(test({other:'1000'}).errors.other,'excess');
// The independent trail first prices the actual mix at the prior and agreed
// rates, then replaces the contracted portion, then the noncontracted portion.
const original=26612026;let seed=original,negative=0,positive=0;
const rand=m=>{seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed%m;};
const arabic=x=>x.replace(/\d/g,s=>'٠١٢٣٤٥٦٧٨٩'[+s]).replaceAll('.', '٫');
const units=n=>rand(2)?String(n):arabic(String(n));
const money=c=>units((c/100).toFixed(2));
const runs=35000;
for(let i=0;i<runs;i++){
  const f=rand(1000001),q=rand(1000001),o=rand(q+1),c=q-o,b=1+rand(99999999),a=rand(100000001);
  const p=c*rand(100000001),r=o*rand(100000001),x=rand(99999999),s=rand(99999999);
  const total=p+r+x+s,check=i%6,ledger=check===0?'':money(total+(check===1?1:check===2?-1:0));
  const decision=check===3||check<3;
  const input={base:money(b),price:money(a),forecast:units(f),units:units(q),other:units(o),
    contract:money(p),outside:money(r),freight:money(x),setup:money(s),ledger,scope:decision};
  const v=S.calculate(input);
  assert(!v.errors,JSON.stringify([i,input,v.errors]));
  const path=[(b*f)-(a*f),q*b-a*q,q*b-(p+o*a),q*b-(r+p),q*b-r-p-x,q*b-r-p-x-s];
  assert(path.every(Number.isSafeInteger));
  assert.deepEqual(v.steps.map(e=>Number(e.end)),[...path,path[5]]);
  assert.deepEqual(v.steps.map(e=>Number(e.start)),[0,...path.slice(0,5),0]);
  assert.equal(v.priceEffect,BigInt(path[1]));assert.equal(v.variance,BigInt(path[5]-path[0]));
  assert.equal(v.actualRateDifference,BigInt(path[3]-path[1]));
  assert.equal(v.gap,[null,-1n,1n,0n,0n,0n][check]);
  assert.equal(v.status,['unmatched','gap','gap','matched','scope','scope'][check]);
  assert.equal(v.recorded,BigInt(total));
  assert.equal(v.amounts.net,BigInt(q*b-total));
  assert.equal(S.money(v.amounts.net),(path[5]/100).toFixed(2));
  if(path[5]>0)positive++;
  if(path[5]<0)negative++;
}
console.log('PASS savings',runs,'independent reconciliations,',positive,'positive,',negative,'negative,',invalid+3,'invalid, worked examples, zero cases, one halala and caps. Seed',original);
