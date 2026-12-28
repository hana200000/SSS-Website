// No network. The expected order, spend and concentrations are set independently of the mapper.
'use strict';
const M=require('./features/spend-model.js');
const assert=require('node:assert/strict');
const EN=['REF','SUPPLIER','GROUP','CATEGORY','COVER','SAR'];
const AR=['رمز الصف','المورّد','المجموعة الأم','الفئة','التغطية','المبلغ بالريال'];
const rows=[
 ['R1','A','NORTH','PACK','C','400'],
 ['R2','B','NORTH','PACK','U','300'],
 ['R3','D','SOUTH','OPS','O','300']];
const amount=new Map([['R1',40000n],['R2',30000n],['R3',30000n]]);
const identity=[0,1,2,3,4,5];
function* perms(seq){
 if(!seq.length){yield [];return;}
 for(const v of seq)for(const z of perms(seq.filter(k=>k!==v)))yield[v,...z];
}
function render(data,order,delim){
 return '\ufeff'+data.map(r=>order.map(j=>'"'+r[j]+'"').join(delim)).join('\r\n')+'\r\n';
}
let recognized=0,unnamed=0,wrong=0;
for(const order of perms(identity)){
 const map=identity.map(x=>order.indexOf(x));
 for(const head of [EN,AR,EN.map(t=>t.toLowerCase()),null])for(const sep of [',',';','|','\t']){
  const text=render(head?[head,...rows]:rows,order,sep);
  const proposal=M.columnPlan(text);
  assert.equal(proposal.named,!!head);
  assert.deepEqual(proposal.order,head?map:identity);
  if(head){
   recognized++;
   const alternate=map.slice();
   [alternate[0],alternate[1]]=[alternate[1],alternate[0]];
   assert.equal(M.parse(text,alternate).errors[0].code,'mapping');
   wrong++;
  }else unnamed++;
  const parsed=M.parse(text,map);
  assert.deepEqual(parsed.errors,[]);
  for(const [i,record]of parsed.rows.entries()){
    assert.deepEqual(M.fields(record).slice(0,5),rows[i].slice(0,5));
    assert.equal(record.sar,amount.get(record.id));
    assert.equal(record.line,i+(head?2:1));
  }
  const a=M.analyze(parsed,'85');
  assert.deepEqual([a.net,a.eligible,a.totals.C,a.totals.U,a.totals.O,a.totals.X,a.suppliers.first,a.groups.first,a.gap],
     [100000n,100000n,40000n,30000n,30000n,0n,40000n,70000n,45000n]);
  assert.equal(a.suppliers.entries[0].name,'A');
 }
}
const src=render(rows,identity,',');
for(const m of [[0,0,2,3,4,5],[],[1,2,3,4,5,6],['0',1,2,3,4,5],false,[1,2,3,4,5],[0,1,2,3,4,5,6]]){
 assert.equal(M.parse(src,m).errors[0].code,'mapping');
}
for(const bad of ['','R,G,?,X,C,','R,G,?,X,C,20,30','R,G,\u202e?,X,C,20','R,<X>,P,C,C,3','R,=SUM,P,C,C,3','R,G,\u200c,X,C,20','R,G,?,X,C,1.00001','X'.repeat(524289),'ر'.repeat(262145)]){
 assert.equal(M.columnPlan(bad),null);
 assert(M.parse(bad,identity).errors.length);
}
const invalid=[
 'REF,SUPPLIER,SUPPLIER,CATEGORY,COVER,SAR',
 'REF,SUPPLIER,GROUP,CATEGORY,COVER,USD',
 'REF,SUPPLIER,GROUP,CATEGORY,COVER,AMOUNT',
 'REF,SUPPLIER,GROUP,CATEGORY,COVER,\ufeffSAR',
 'REF,SUPPLIER,GROUP,CATEGORY,COVER,SAR,OTHER',
 'REF,SUPPLIER,GROUP,CATEGORY,COVER'];
for(const x of invalid){
 const text=x+'\nR1,K,?,G,C,20';
 assert(!M.columnPlan(text)?.named);
 assert(M.parse(text,identity).errors.length);
}
const Arabic='\r\n'+AR.join('|')+'\r\nر١|مورد|؟|خدمات|C|١٬٢٣٤٫٥٦\r\nر٢|مورد|؟|خدمات|C|−١٫٥٦';
assert(M.columnPlan(Arabic).named);
assert.equal(M.analyze(M.parse(Arabic,M.columnPlan(Arabic).order),'100').eligible,123300n);
const mixed='GROUP|SUPPLIER|CATEGORY|REF|SAR|COVER\nP|S|PACK|R1|150|C\nP|S|PACK|R1|20|C';
assert.deepEqual(M.parse(mixed,M.columnPlan(mixed).order).errors[0],{code:'duplicate',line:3,other:2});
const long=[AR.join('\t'),...Array.from({length:2000},(_,i)=>'R'+i+'\tC\t-\tOPS\tU\t1250.05')].join('\n');
assert.equal(M.analyze(M.parse(long,M.columnPlan(long).order),'0').eligible,250010000n);
assert.equal(M.parse(long+'\nRNEW\tC\t-\tOPS\tC\t175.05',identity).errors[0].code,'rows');
console.log('PASS',recognized,'named orders,',unnamed,'manually assigned orders,',wrong,'conflicting assignments blocked, 7 invalid maps, 16 malformed inputs, Arabic credits, line references, 2000 rows and excess');
