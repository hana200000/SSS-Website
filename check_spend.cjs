// Independent integer-cent ledger, deterministic synthetic populations only.
'use strict';
const assert = require('node:assert/strict');
const M = require('./features/spend-model.js');
const test = [
 ['A1','A','NORTH','PACK','C','280000'],
 ['A2','B','NORTH','PACK','C','180000'],
 ['A3','A','NORTH','PACK','U','120000'],
 ['A4','A','NORTH','PACK','C','-10000'],
 ['A5','C','-','FREIGHT','C','160000'],
 ['A6','C','-','FREIGHT','O','140000'],
 ['A7','D','?','SERVICE','U','80000'],
 ['A8','E','-','SERVICE','C','50000'],
 ['A9','F','-','SERVICE','X','75000']
];
const sample=[M.columns,...test].map(r=>r.join(',')).join('\r\n');
const d=M.parse(sample);
assert.deepEqual(d.errors,[]);
let a=M.analyze(d,'85');
assert.deepEqual([a.eligible,a.gross,a.credits,a.net,a.totals.X,a.gap,a.residual,a.unmapped],
  [1000000n,1085000n,10000n,1075000n,75000n,190000n,0n,80000n].map(n=>n*100n));
assert.equal(a.state,'review');
assert.deepEqual([a.suppliers.count,a.groups.count,a.suppliers.first,a.groups.first],[3,2,39000000n,57000000n]);
assert.equal(M.analyze(d,'86.01').state,'below');
assert.equal(M.analyze(d,'86.01').residual,10000n);
assert.equal(M.analyze(d,'66').state,'met');
assert.equal(M.analyze(d,'66.01').state,'review');
assert.equal(M.analyze(d,'١٠٠','PACK').gap,12000000n);
assert.equal(M.analyze(d,'٨٥٫٥','FREIGHT').state,'below');
assert.equal(M.analyze(d,'85','SERVICE').unmapped,8000000n);
for(const sep of [',',';','\t','|']){
 const s=[M.columns,...test].map(r=>r.map(x=>'"'+x+'"').join(sep)).join('\n');
 assert.deepEqual(M.parse('\ufeff'+s),d);
}
const bad=(s,code)=>assert.equal(M.parse(s).errors[0]?.code,code,s.slice(0,75));
const one='R1,A,P,CAT,C,100.01';
for(const v of ['','0','0.00','-0','-0.00','1.234','2e5','1 00','+8','1%','NaN','Infinity',
                 '١٬٢٣','100000000000.01','=1','2+2','1.','\u0000','1,00','4,00,000']){
 assert(M.row(['R','S','-','CAT','O',v]).code,v);
}
for(const token of ['a','@Id','+C','=C','a:b','A B','1','A/1','A\\1','-C','A"','A'.repeat(25),'<data>','__proto__','A\u200fB']){
 assert(M.row(['R','S','-',token,'O','1']).code,token);
}
for(const [amt,want] of [['١٬٠٠٠٫٣٢',100032n],['۱۰۰٫۹',10090n],['−0.01',-1n],['100,000,000,000',10000000000000n]]){
 assert.equal(M.row(['ر١','مورد','؟','خدمات','C',amt]).sar,want);
}
assert.equal(M.parse('R,A,P,CAT,C,"1,200.65"').rows[0].sar,120065n);
bad(one+'\n'+one,'duplicate');
bad(one+'\nR2,A,?,CAT,O,22','parent');
bad(one+'\nR2,A,P,CAT,C,-100.02','credit');
bad(one+'\nR2,B,P,CAT,C,-0.01','credit');
bad(one+'\nR2,A,P,CAT2,C,-0.01','credit');
bad(one+'\nR2,A,P,CAT,O,-0.01','credit');
bad(one+'\nR2,A,P,CAT,C,2,342.00','columns');
bad(one+'\nR2,A,P,CAT,C,"2','columns');
bad(one+'\nR2,A,P,CAT,C,"2"3','columns');
bad(one+'\nR2,A,P,CAT,FULL,2','status');
bad('REF,SUPPLIER,GROUP,CATEGORY,COVER,SAR','empty');
bad('','empty');
bad('X'.repeat(524289),'size');
bad('أ'.repeat(262145),'size');
const many=(n,s='1')=>Array.from({length:n},(_,i)=>'R'+i+',A,-,C,C,'+s).join('\n');
bad(many(2001),'rows');
bad(many(100,'100000000000'),'total');
assert.equal(M.parse(many(2000)).rows.length,2000);
assert.equal(M.analyze(M.parse('A,A,-,C,X,10'),'0').state,'na');
assert.equal(M.analyze(M.parse(one+'\nR2,A,P,CAT,C,-100.01'),'50').state,'na');
assert.equal(M.analyze(M.parse('A,S,-,K,O,0.01'),'0.01').need,1n);
assert.equal(M.analyze(d,'-1').errors[0].code,'target');
assert.equal(M.analyze(d,'101').errors[0].code,'target');
assert.equal(M.analyze(d,'1','UNKNOWN').errors[0].code,'category');
assert.equal(M.ratio(1n,1000000n),'<0.01');
assert.equal(M.ratio(999999n,1000000n),'>99.99');
assert.equal(M.ratio(0n,0n),null);
assert.equal(M.ratio(1n,1n),'100');
assert.equal(M.ratio(0n,900n),'0');
assert.equal(M.ratio(1n,32n),'3.13');
assert.equal(M.ratio(380n,1000n),'38');
let seed=261226;
const draw=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor((seed/4294967296)*n)};
const count=12000;
const totals={met:0,below:0,review:0,na:0};
for(let i=0;i<count;i++){
 const n=1+draw(28),categories=['A','B','C','D','E'];
 let population=[];
 for(let j=0;j<n;j++){
   let s=draw(9),g=['P','P','P','Q','Q','-','?','?','-'][s];
   const k=categories[draw(5)];
   const bucket=['C','U','O','X'][draw(4)];
   const v=1+draw(10000000);
   population.push(['S'+s,g,k,bucket,v]);
   if(draw(4)===0)population.push(['S'+s,g,k,bucket,-1-draw(v)]);
 }
 const data=M.parse(population.map(([s,g,k,b,v],j)=>['L'+j,s,g,k,b,(v/100).toFixed(2)].join('\t')).join('\r\n'));
 assert.deepEqual(data.errors,[]);
 const threshold=draw(10001);
 const byGroup=!!draw(2),filter=draw(2)?population[draw(n)][2]:'';
 const set=population.filter(r=>!filter||r[2]===filter);
 const reviewed=M.analyze(data,(threshold/100).toFixed(2),filter,byGroup);
 const subset=set.filter(r=>r[3]!=='X');
 const sum=ls=>ls.reduce((v,r)=>v+r[4],0);
 const total=sum(subset),c=sum(subset.filter(r=>r[3]==='C')),u=sum(subset.filter(r=>r[3]==='U'));
 const required=Math.ceil(total*threshold/10000);
 const seats=[...new Set(subset.map(r=>byGroup&&['P','Q'].includes(r[1])?r[1]:r[0]))];
 const spends=seats.map(k=>sum(subset.filter(r=>r[0]===k||r[1]===k))).filter(x=>x>0).sort((a,b)=>b-a);
 assert.deepEqual(reviewed.groups.entries.map(x=>Number(x.value)),spends);
 const reach=spends.findIndex((_,i)=>spends.slice(0,i+1).reduce((v,r)=>v+r,0)*100>=80*total)+1;
 assert.equal(reviewed.groups.count,reach);
 const state=total===0?'na':c*10000>=total*threshold?'met':(c+u)*10000>=total*threshold?'review':'below';
 totals[state]++;
 assert.equal(reviewed.state,state);
 assert.equal(reviewed.net,BigInt(sum(set)));
 assert.equal(reviewed.eligible,BigInt(total));
 assert.equal(reviewed.gap,BigInt(Math.max(0,required-c)));
 assert.equal(reviewed.residual,BigInt(Math.max(0,required-c-u)));
 assert.equal(reviewed.unmapped,BigInt(sum(subset.filter(r=>r[1]==='?'))));
}
console.log('PASS',count,'independent net-spend, credit, parent, 80% share, target and coverage tests',totals);
