/* Exercise all column comparisons, independent arithmetic, match keys, limits and unsupported claims. */
const assert=require('node:assert/strict');
const m=require('./features/verify-model.js');
const line='QA-P2\tA\t300\t110\t2200\t35200\tARRIVE_BY\t10';
const other='QB-P3\tB\t300\t116\t0\t34800\tMAY_SHIP\t12';
const a=[line,other].join('\n');
const b='QA-P2|A|300|110|2200|37400|ARRIVE_BY|10\nQB-P3|B|300|116|0|34800|ARRIVE_BY|10';
const compare=(v=a,r=a,d='10')=>m.reconcile(r,v,d);
let sample=compare(b);
assert.deepEqual([sample.paired,sample.changes,sample.arithmetic,sample.unresolved],[2,3,1,1]);
assert.deepEqual(sample.issues.map(it=>it.code),['changed','math','changed','changed']);
assert.equal(sample.issues[1].expected,3520000n);
assert.equal(sample.notes[0].code,'shipment');
assert.equal(compare().issues.length,0);
assert.equal(compare().notes.length,1);
assert.equal(compare([other,line].join('\r\n')).issues.length,0);
assert.equal(compare('\ufeff'+m.keys.join('\t')+'\n'+a).issues.length,0);
assert.deepEqual(compare(line.replace('QA','NEW')).issues.map(r=>r.code),['omitted','omitted','unsupported']);
assert.deepEqual(compare(line.replace('QA','NEW'),line).issues.map(r=>r.code),['omitted','unsupported']);
assert.deepEqual(compare(line.replace('QA','QX'),line).notes,[]);
assert.equal(compare(a.replace('34800','?')).issues[0].code,'notInDraft');
assert.equal(compare(a,a.replace('34800','?')).issues[0].code,'notInRecord');
assert.equal(compare(a,a.replace('34800','?')).notes[0].code,'missing');
assert.equal(compare(a.replace('34800','?'),a.replace('34800','?')).notes[0].code,'missing');
assert.deepEqual(compare(a.replace('34800','3'),a.replace('34800','3')).issues.map(r=>r.side),['source','draft']);
for(const [i,replacement]of [[1,'B'],[2,'301'],[3,'109.99'],[4,'2100'],[5,'35200.01'],[6,'SHIP_BY'],[7,'11']]){
 const cols=line.split('\t');cols[i]=replacement;
 const x=compare(cols.join('\t'),line);
 assert.equal(x.changes,1);
 assert.equal(x.issues[0].index,i);
}
for(const v of ['','\t',line+'\n'+line,line.replace('QA','=MARK'),line.replace('QA','-QA'),line.replace('QA','QA\u202e'),line.replace('300','٣٠٠٫٠١'),
 line.replace('300','0'),line.replace('300','1000001'),line.replace('110','10.111'),line.replace('110','100000000000.01'),line.replace('110','NaN'),
 line.replace('110','-3'),line.replace('110','1e2'),line.replace('110','0,123'),line.replace('110','2,7'),line.replace('110',''),
 line.replace('ARRIVE_BY','?'),line.replace('ARRIVE_BY','ARRIVAL'),line+'|extra',line.replace(/\t10$/,'\t0'),line.replace(/\t10$/,'\t3651'),
 '\r'.repeat(227),line+' '.repeat(33000)])assert.ok(compare(v).errors.length,'Accepted '+v.slice(0,100));
for(const s of ['','1.5','0','3,651','-1','\ufeff1'])assert.equal(compare(a,a,s).errors[0].side,'due');
for(const d of ['?', ' ؟ ']){
 const review=compare(b,a,d);
 assert.equal(review.due,null);
 assert.deepEqual(review.notes.map(x=>x.code),['noDeadline','shipment']);
 assert.deepEqual([review.changes,review.arithmetic,review.unresolved],[3,1,2]);
}
for(const s of ['\u200f؟','？','??','1?','?2','\ufeff?'])assert.equal(compare(a,a,s).errors[0].side,'due');
for(const [term,day,code]of [['SHIP_BY','4','shipment'],['MAY_SHIP','9','shipment'],['MAY_ARRIVE','5','tentative'],['ARRIVE_BY','11','late'],['ARRIVE_BY','?','noDay'],['?','?','noTerm'],['ARRIVE_BY','10',undefined]]){
 const v=line.replace('ARRIVE_BY\t10',term+'\t'+day);
 assert.equal(compare(v,v).notes[0]?.code,code);
}
const robust='QA-P2|A|٣٠٠|۱۱۰٫۰۰|٢٬٢٠٠|35,200|ARRIVE_BY|۱۰';
assert.equal(compare(robust,line,'١٠').issues.length,0);
const fifty=Array.from({length:50},(_,i)=>line.replace('QA','R'+i)).join('\n');
assert.equal(compare(fifty,fifty).paired,50);
assert.equal(compare(fifty+'\n'+line).errors[0].code,'limit');
let seed=261226;
function num(n){seed=Math.imul(seed,1664525)+1013904223>>>0;return seed%n;}
for(let i=0;i<10000;i++){
 const qty=1+num(1000000),price=num(5000000),fee=num(10000000),total=qty*price+fee;
 assert.ok(Number.isSafeInteger(total));
 const money=v=>Math.floor(v/100)+'.'+String(v%100).padStart(2,'0');
 const row=['R'+i,'A',qty,money(price),money(fee),money(total),'ARRIVE_BY','10'];
 const original=row.join('\t'),draft=[...row];
 draft[5]=money(total+1);
 const result=compare(draft.join('\t'),original);
 assert.equal(result.arithmetic,1);assert.equal(result.changes,1);
 assert.equal(result.issues[0].expected,BigInt(total));assert.equal(result.issues[1].expected,BigInt(total));
 assert.deepEqual(compare(original,original).issues,[]);
}
const extreme='R|A|1000000|100000000000|0.01|1|ARRIVE_BY|1';
assert.equal(compare(extreme,extreme).issues[0].expected,10000000000000000001n);
console.log('PASS 10000 exact pairs plus 10000 one-halala changes, source keys, unknown fields, deadlines, row limits, syntax and 20-digit calculation');
