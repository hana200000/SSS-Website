'use strict';
// Independent exhaustive search. No pruning, masks shared with the solver or price parsing helpers.
const assert=require('node:assert/strict');
const L=require('./features/lines-model.js');
const sample='item\tunit\tqty\tA\tB\tC\nfees\t-\t-\t60\t0\t180\nK1\tea\t100\t10\t11\t12\nK2\tea\t50\t22\t19\t18\nK3\tea\t20\t49\t50\t48';
function parse(s){let x=L.read(s);assert(x.ok,JSON.stringify(x.error));return x.grid}
function run(s){return L.solve(parse(s))}
let demo=run(sample);
assert.equal(demo.plans[1].amount,305000n);
assert.equal(demo.plans[1].answer,'BBB');
assert.equal(demo.plans[2].amount,299000n);
assert.equal(demo.plans[2].answer,'ABA');
assert.equal(demo.plans[3].amount,299000n);
assert.equal(demo.lowest.amount,310000n);
assert.deepEqual(demo.backup[2].map(x=>x.amount),[305000n,310000n,299000n]);
let missing=run(sample.replace('10\t11\t12','x\tX\tx'));
assert.deepEqual(missing.missing,[0]);assert.equal(missing.plans[3],null);
let forced=run(sample.replace('10\t11\t12','x\t11\tx').replace('22\t19\t18','22\tx\tx'));
assert.equal(forced.plans[1],null);assert.equal(forced.plans[2].answer,'BAA');
assert.equal(forced.backup[2][1],null);
let isolated=sample.split('\n').slice(0,2).join('\n')+'\n';
assert.throws(()=>L.solve(L.read(isolated,true).grid),RangeError);
let arabic=isolated+'ص-٣\tكجم\t٣\t٠٫٠٠٥\tX\t۱٫۴۲۷۱';
assert.equal(run(arabic).plans[1].amount,6002n);
assert.deepEqual(parse(arabic).lines[0].totals,[2n,null,428n]);
let half=run('item\tunit\tqty\tA\tB\nfees\t-\t-\t0\t0\nT1\taa\t1\t0.005\t0.015\nT2\taa\t1\t0.005\t0.0049');
assert.equal(half.plans[2].amount,1n);assert.equal(half.plans[2].answer,'AB');
assert.equal(half.plans[1].ways,2n);
assert.equal(L.read('\ufeff'+sample.replaceAll('\n','\r\n')+'\r\n').ok,true);
assert.deepEqual(parse(L.format(parse(arabic))),parse(arabic));
const invalid=[
 '', sample+'\n\n', sample.replace('item','product'),sample.replace('\tA\tB','\tA\tA'),
 sample.replace('fees','Fee'),sample.replace('fees\t-','fees\tUSD'),sample.replace('\t180\n','\t\n'),
 sample.replace('\t180\n','\t0.001\n'),sample.replace('\t180\n','\t10000000\n'),
 sample.replace('\t100\t','\t0\t'),sample.replace('\t100\t','\t1.5\t'),sample.replace('\t100\t','\t1000001\t'),
 sample.replace('K2','k1'),sample.replace('K2','K١'),sample.replace('K2','K\u200b2'),
 sample.replace('K1','K\u061c1'),sample.replace('K1','fees'),sample.replace('K1','@quote'),sample.replace('K1','1+2'),
 sample.replace('K1','=SAMPLE'),sample.replace('K1','X\nY'),sample.replace('K1','K'.repeat(25)),
 sample.replace('ea','ea:pack'),sample.replace('ea','\u0640'),sample.replace('ea','\u064b'),
 sample.replace('10\t','10\t\t'),sample.replace('\t10\t','\t\t'),sample.replace('\t10\t','\t \t'),
 sample.replace('\t10\t','\t-1\t'),sample.replace('\t10\t','\t1.00000\t'),sample.replace('\t10\t','\t1e5\t'),
 sample.replace('\t10\t','\t1,3\t'),sample.replace('\t10\t','\t1٬00\t'),sample.replace('\t10\t','\t💡\t'),
 sample.replace('\t10\t','\t10000000\t'),sample.replace('100\t10','1000000\t10000'),
 sample.replace('K3','K۲'),sample.replace('K2','K1 '),sample.replace('K2','Ｋ１'),
 sample.replace('K2','K1\ufeff'),sample.replace('K3','K3\u202e'),
 sample.replace('K1','رمز').replace('K2','رَمْز'),sample.replace('K1','ا١').replace('K3','أ1'),
 sample.replace('K1','رمز').replace('K2','رـمز'),sample.replace('K1','K١').replace('K2','K1'),
 isolated, sample+'\nK4\tea\t2\t0\t1\t2\t3',sample+'\n'+'h'.repeat(55000)
];
for(const bad of invalid){let x=L.read(bad);assert.equal(x.ok,false,bad.slice(-120));assert(x.error.code&&Number.isInteger(x.error.row));}
let state=261226,rand=x=>{state=(Math.imul(state,1664525)+1013904223)>>>0;return Math.floor(state*x/4294967296)};
function exhaustive(rates,fees){
 const count=fees.length,o=Array.from({length:count+1},()=>Array(count+1).fill(null));
 function loop(i,chosen,mat){
  if(i<rates.length){
   rates[i].forEach((v,j)=>{if(v!==null)loop(i+1,chosen.concat(j),mat+v)});
   return;
  }
  const used=new Set(chosen),n=used.size,fee=[...used].reduce((v,j)=>v+fees[j],0);
  const amount=mat+fee,answer=chosen.map(j=>'ABCDEF'[j]).join('');
  for(let c=n;c<=count;c++)for(let j=0;j<=count;j++){
   if(used.has(j))continue;
   const prior=o[c][j];
   if(prior&&prior.amount<amount)continue;
   let wins=1;
   if(prior&&prior.amount===amount){
    wins=++prior.ways;
    if(prior.used<n||(prior.used===n&&prior.answer<=answer))continue;
   }
   o[c][j]={answer,amount,fee,materials:mat,ways:wins,used:n};
  }
 }
 loop(0,[],0);return o;
}
let cases=Number(process.argv[2]||15000),tested=0,blocked=0,ties=0;
for(let n=0;n<cases;n++){
 const m=2+rand(5),k=1+rand(m>4?4:5),fees=Array.from({length:m},()=>rand(11));
 let rates=[],lines=[],s='item\tunit\tqty\t'+'ABCDEF'.slice(0,m).split('').join('\t')+'\nfees\t-\t-\t'+fees.map(f=>(f/100).toFixed(2)).join('\t');
 for(let j=0;j<k;j++){
  let qty=1+rand(8),values=Array.from({length:m},()=>rand(5)?rand(600):null);
  rates.push(values.map(v=>v===null?null:Math.floor((v*qty+50)/100)));
  s+='\nL'+j+'\tea\t'+qty+'\t'+values.map(v=>v===null?'x':(v/10000).toFixed(4)).join('\t');
 }
 let parsed=parse(s);
 if(!n||n%100===0)assert.deepEqual(parse(L.format(parsed)),parsed);
 let model=L.solve(parsed),ref=exhaustive(rates,fees);
 for(let c=1;c<=m;c++)for(let j=0;j<=m;j++){
  let got=j===m?model.plans[c]:model.backup[c][j],want=ref[c][j];tested++;
  if(!want){assert.equal(got,null);blocked++;continue;}
  if(want.ways>1)ties++;
  for(let key of Object.keys(want))assert.equal(typeof got[key]==='bigint'?Number(got[key]):got[key],want[key],key+' '+n+' '+s);
 }
}
let many='item\tunit\tqty\tA\tB\tC\tD\tE\tF\nfees\t-\t-\t0\t0\t0\t0\t0\t0';
for(let i=0;i<100;i++)many+='\nR'+i+'\tlot\t1000000\t'+'9999.9999\t'.repeat(5)+'9999.9999';
const biggest=run(many);
assert.equal(biggest.plans[6].ways,6n**100n);
assert.equal(biggest.plans[6].amount,99999999000000n);
assert.equal(biggest.plans[6].used,1);assert.equal(biggest.plans[1].ways,6n);
assert.equal(L.read(many+'\nR101\tbox\t1\t1\t2\t3\t4\t5\t6').ok,false);
console.log('PASS', JSON.stringify({cases,tested,blocked,ties,invalid:invalid.length+1,max:'100 lines · 6 suppliers · 6^100 ties'}));
