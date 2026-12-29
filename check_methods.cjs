'use strict';
const a=require('./analysis_math.js'),assert=require('node:assert/strict');
const {spawnSync}=require('node:child_process');
const source=spawnSync(process.env.PYTHON||'python',['-B','-X','utf8','-c',
 "import methods_data as m,json;print(json.dumps([[m.model(x,l) for x in m.MODELS] for l in ('en','ar')]))"],{cwd:__dirname,encoding:'utf8'});
assert.equal(source.status,0,String(source.error||source.stderr));
let checks=0;
function eq(v,x){assert.deepEqual(v,x);checks++}
function near(v,x,eps=1e-7){assert(Math.abs(v-x)<eps,v+' vs '+x);checks++}
function bad(fn,code){assert.throws(fn,e=>e.code===code);checks++}
for(const specs of JSON.parse(source.stdout)){
 const [K,A,H,N,I,S]=specs;
 for(const spec of specs){
   const fixture=[spec.cols.map(r=>r[0]),...spec.rows];
   const raw=a.toCSV(fixture);
   const original=a.evaluate(spec,spec.rows);
   for(const input of [raw,raw.replace(/\r\n/g,'\n'),raw.replace(/","/g,'";"')]){
     eq(a.evaluate(spec,a.fromCSV(spec,input)),original);
   }
   assert.notDeepEqual(a.evaluate(spec,a.example(spec)),original);
   bad(()=>a.fromCSV(spec,'wrong,fields\n1,2'),'headers');
   bad(()=>a.fromCSV(spec,raw+'"a'),'csv');
   bad(()=>a.evaluate(spec,[]),'size');
   bad(()=>a.evaluate(spec,[[0]]),'cols');
   for(let j=0;j<spec.cols.length;j++){
     const data=spec.rows.map(r=>r.slice());data[0][j]='';
     if(spec.cols[j][2]!=='optional')bad(()=>a.evaluate(spec,data),'empty');
     data[0][j]='-5'; bad(()=>a.evaluate(spec,data),spec.cols[j][2]==='label'?'label':'format');
   }
   if(spec!==N)bad(()=>a.evaluate(spec,spec.rows.concat([spec.rows[0]])),'dupe');
 }
 const kr=a.evaluate(K,K.rows);
 eq([kr.total,kr.risky,kr.groups.map(o=>o.value)],[1000000,3,[645000,304000,36000,15000]]);
 eq(a.evaluate(K,a.example(K)).entries[0].q,0);
 eq(a.evaluate(K,[['T',3,4,4]]).entries[0].q,1);
 eq(a.evaluate(K,[['T',3,4,4]],{split:5}).entries[0].q,3);
 bad(()=>a.evaluate(K,K.rows,{split:1}),'range');
 bad(()=>a.evaluate(K,[['X',5,0,1]]),'range');
 const abc=a.evaluate(A,A.rows);
 eq(abc.total,147000);
 eq(abc.entries.map(r=>r.abc+r.xyz),['AX','AZ','AX','BY','BX','CZ','CZ','']);
 near(abc.entries[0].cv,Math.sqrt(250/6));
 near(abc.entries[0].share,100*72/147);
 eq(abc.exceptions,1);
 eq(a.evaluate(A,a.example(A)).entries[0].xyz,'Z');
 const abcRows=(...nums)=>nums.map((n,i)=>['item'+i,n,0,1,1,1,1,1,1]);
 eq(a.evaluate(A,abcRows(80,15,5)).entries.map(r=>r.abc),['A','B','C']);
 eq(a.evaluate(A,abcRows(70,15,15)).entries.map(r=>r.abc),['A','A','A']);
 eq(a.evaluate(A,abcRows(0)).entries[0].xyz,'X');
 // Exactly 20% CV and one additional unit of dispersion.
 eq(a.evaluate(A,[['a',1,0,40000000,40000000,40000000,60000000,60000000,60000000]],{x:20,y:40}).entries[0].xyz,'X');
 eq(a.evaluate(A,[['a',1,0,40000001,39999999,40000000,60000000,60000000,60000000]],{x:20,y:40}).entries[0].xyz,'Y');
 eq(a.evaluate(A,abcRows(0)).entries[0].abc,'');
 eq(a.evaluate(A,[['X',1,0,2,2,2,6,6,6]]).entries[0].xyz,'Y');
 bad(()=>a.evaluate(A,A.rows,{a:95}),'targets');
 bad(()=>a.evaluate(A,A.rows,{x:51}),'limits');
 bad(()=>a.evaluate(A,[['X',1e10,0,1e8,0,0,0,0,0]]),'big');
 const h=a.evaluate(H,H.rows);
 eq([h.total,h.legal,h.group,h.groups[0].share],[1000000,2750,4750,65]);
 eq(a.evaluate(H,a.example(H)).group,h.legal);
 eq(a.evaluate(H,[['1','Ａ',1],['2','a',2]]).group,10000);
 bad(()=>a.evaluate(H,[['x','y',0]]),'zero');
 const n=a.evaluate(N,N.rows);
 eq([n.ceiling,n.offer,n.fallback,n.delta,n.gap],[50.5,52500,52000,-500,1.5]);
 eq(a.evaluate(N,a.example(N)).gap,-2.5);
 eq(a.evaluate(N,[[3,1,0,1,0.67,'']]).ceiling,0.66);
 eq(a.evaluate(N,[[1,1,0,1,0,'']]).gap,null);
 eq(a.evaluate(N,[[1,1,0,2,0,0]]).ceiling,null);
 eq(a.evaluate(N,[[3,0.29,0,0,0.29,0.29]]).gap,0);
 const p=a.evaluate(I,I.rows);
 eq([p.newPrice,p.fixed,p.delta],[1050000,20,50000]);near(p.raw,5);
 eq(a.evaluate(I,a.example(I)).newPrice,1080000);
 eq(a.evaluate(I,[['a',100,10,1]]).newPrice,920000);
 eq(a.evaluate(I,I.rows,{cap:0}).newPrice,1000000);
 // Half a halala is rounded up after the full capped calculation.
 eq(a.evaluate(I,[['a',95,57,64]],{base:10000000.50,cap:25}).newPrice,11166667.23);
 eq(a.evaluate(I,[['a',50,100,200]],{base:.01,cap:50}).newPrice,.02);
 eq(a.evaluate(I,[['a',50,100,0.0001]],{base:.01,cap:100}).newPrice,.01);
 eq(a.evaluate(I,[['a',100,100,50]],{base:.01,cap:50}).newPrice,.01);
 eq(a.evaluate(I,[['a',100,100,49.9999]],{base:.01,cap:100}).newPrice,0);
 const large=Array.from({length:250},(_,j)=>['index '+j,0.4,9999999-j,9999999-j]);
 eq(a.evaluate(I,large,{base:1234567890.45,cap:95}).newPrice,1234567890.45);
 bad(()=>a.evaluate(I,[['a',80,1,2],['b',20.01,2,3]]),'weights');
 bad(()=>a.evaluate(I,[['a',80,0,1]]),'range');
 const s=a.evaluate(S,S.rows);
 eq([s.critical,s.review,s.entries[0].score],[1,1,98]);
 eq(a.evaluate(S,a.example(S)).critical,0);
 eq(a.evaluate(S,[['x',10,9,10,9,0]]).entries[0].status,0);
 eq(a.evaluate(S,[['x',100000000,99999999,1,1,0]],{service:.01,target:100}).entries[0].status,1);
 bad(()=>a.evaluate(S,[['x',0,0,1,1,0]]),'range');
 bad(()=>a.evaluate(S,[['x',1,2,1,1,0]]),'orders');
 bad(()=>a.evaluate(S,[['x',1,0,1,2,0]]),'lots');
 eq(a.evaluate(K,a.fromCSV(K,a.toCSV([K.cols.map(c=>c[0]),['صنف, "أ"',120,5,2]]))).entries[0].name,'صنف, "أ"');
 let state=123;
 const rand=n=>((state=16807*state%2147483647)%n)+1;
 for(let z=0;z<200;z++){
   const rr=Array.from({length:rand(25)},(_,j)=>['s'+j,'g'+rand(6),rand(500)/100]);
   const o=a.evaluate(H,rr);assert(o.group+1e-7>=o.legal&&o.group<=10000+1e-7);checks++;
   near(o.groups.reduce((n,r)=>n+r.share,0),100);
   const cc=abcRows(...rr.map(r=>r[2]));
   const m1=a.evaluate(A,cc),m2=a.evaluate(A,cc.reverse());
   near(m1.entries.at(-1).cum,100);
   eq(m1.entries.map(r=>r.abc),m2.entries.map(r=>r.abc));
 }
}
eq(a.parse('١٬٢٣٤٫٥٦','amount'),1234.56);
eq(a.parse('۱۲۳','money'),123);
for(const v of ['12,30','0.001','1e4','1 2','9x','0x01','٤..٣'])bad(()=>a.parse(v,'money'),'format');
for(const v of [' =cmd','＠a','+1','-1','\u202E=1','X\u0000x'])bad(()=>a.parse(v,'label'),'label');
assert(a.toCSV([['=1','＋X']]).includes('"\'=1","\'＋X"'));
console.log('PASS',checks,'checks across English and Arabic models');
