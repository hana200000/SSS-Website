/* Verify both ends of the file exchange. No provenance or approvals are inferred from a file. */
const assert=require('node:assert/strict');
const Q=require('./features/verify-model.js');
const P=require('./features/quote-pair.js')(Q);
const set=(a='120',b='136',day='10')=>'A1\tNORTH\t120\t'+a+'\t1.50\t14401.50\tARRIVE_BY\t8\nB2\tWEST\t120\t'+b+'\t0\t16320\tARRIVE_BY\t'+day;
const review=(a=set(),b=a,due='10')=>Q.reconcile(a,b,due);
const success=P.fromReview(review());
assert.equal(success.error,'');
assert.equal(success.basis,'ENTERED');
assert.deepEqual(P.read(success.text),success);
assert.equal(P.read('\ufeff'+success.text).text,success.text);
assert.deepEqual(P.read(success.text.replaceAll('\r','')),success);
assert.equal(P.fromReview(review(),true).basis,'EXAMPLE');
for(const [a,b,due,code] of [
  [set(),set('119'),'10','review'],
  [set().split('\n')[0],undefined,'10','count'],
  [set(),undefined,'?','due'],
  [set(),undefined,'9','arrival'],
  [set().replace('WEST','NORTH'),undefined,'10','distinct'],
  [set().replace('WEST\t120','WEST\t121').replace('16320','16456'),undefined,'10','quantity'],
  [set().replace('ARRIVE_BY','SHIP_BY'),undefined,'10','arrival'],
  [set().replace('ARRIVE_BY','MAY_ARRIVE'),undefined,'10','arrival'],
  [set().replace('14401.50','?'),undefined,'10','numbers']
]){
  assert.equal(P.fromReview(review(a,b,due)).error,code);
}
let invalid=0;
const bad=(v,code='format')=>{
  const r=P.read(v);
  assert.deepEqual(r,{error:code});invalid++;
};
for(const x of [null,12,undefined,false,[],{},'', 'junk', 'A'.repeat(2049),success.text+'\r\n',success.text.replace('UNIT_SAR','UNIT'),success.text.replace('REF\t','REF,'),success.text.replace('\tWEST\t','\twest\t'),
   success.text.replace('A1','\u061cA1'),success.text.replace('WEST','=SUM(1)'),success.text.replace('WEST','@X'),
   success.text.replace('WEST','<img>'),success.text.replace('WEST','constructor'),
   success.text.replace('0.00','0.000'),success.text.replace('16320.00','1e3'),success.text.replace('ENTERED','EXAMPLE'),
   success.text.replace('ENTERED','YES'),success.text.replace('\t10\tENTERED','\t11\tENTERED'),
   success.text.replace('A1','A1'+'X'.repeat(19)),success.text.replace('WEST','WEST\u2060')])bad(x);
for(const [start,end,code]of [
  ['NORTH','WEST','distinct'],['A1','B2','distinct'],['\t120\t120.00','\t?\t120.00','numbers'],
  ['16320.00','16320.01','math'],['ARRIVE_BY','MAY_SHIP','arrival'],['ARRIVE_BY','MAY_ARRIVE','arrival'],
  ['ARRIVE_BY\t8','ARRIVE_BY\t?','arrival'],['ARRIVE_BY\t8','ARRIVE_BY\t11','arrival'],
  ['\t10\tENTERED','\t0\tENTERED','due'],['120\t136.00\t0.00\t16320.00','1\t136.00\t0.00\t136.00','quantity']
])bad(success.text.replace(start,end),code);
let seed=261226;
const rnd=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(seed*n/4294967296)};
const money=c=>String(Math.floor(c/100))+'.'+String(c%100).padStart(2,'0');
const arabic=s=>s.replace(/\d/g,d=>'٠١٢٣٤٥٦٧٨٩'[Number(d)]).replaceAll('.','٫');
for(let i=0;i<10000;i++){
  const n=1+rnd(1000000),due=1+rnd(3650);
  const row=x=>{
    const price=rnd(9500000),fee=rnd(9999999),total=n*price+fee;
    return [x+'1','SUP-'+x,n,money(price),money(fee),money(total),'ARRIVE_BY',1+rnd(due)];
  };
  const list=[row('A'),row('B')];
  const a=list.map(x=>x.join('\t')).join('\n');
  const b=list.slice().reverse().map(x=>x.map((e,j)=>j>=2?arabic(String(e)):e).join('|')).join('\n');
  const pair=P.fromReview(review(a,b,arabic(String(due))),i%3===0);
  assert.equal(pair.error,'');
  assert.equal(pair.text.split('\r\n')[1],list[0].join('\t')+'\t'+due+'\t'+pair.basis);
  assert.deepEqual(P.read(pair.text),pair);
  const lines=pair.text.split('\r\n'), entry=lines[1].split('\t');
  entry[5]=money(n*Math.round(Number(list[0][3])*100)+Math.round(Number(list[0][4])*100)+1);
  lines[1]=entry.join('\t');
  bad(lines.join('\r\n'),'math');
}
console.log('PASS 10,000 re-ordered bilingual round trips, 9 blocked review states and '+invalid+' rejected files including 10,000 one-halala edits');
