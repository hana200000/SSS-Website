/* Independent small- and large-number checks for packs and inventory. */
const assert=require('node:assert/strict');
const {check,fields}=require('./features/quantities-model.js');
const all=(...values)=>Object.fromEntries(fields.packs.map((k,i)=>[k,String(values[i])]));
const flow=(...values)=>Object.fromEntries(fields.reorder.map((k,i)=>[k,String(values[i])]));
const p=all(97,24,120,10,10,52,20);
const r=flow(12.5,7,20,80,35,10);
const result=check('packs',p), repl=check('reorder',r);
assert.deepEqual(result.A,{count:5n,units:120n,extra:23n,total:61000n});
assert.deepEqual(result.B,{count:10n,units:100n,extra:3n,total:54000n});
assert.equal(result.lower,'B');
assert.equal(result.gap,7000n);
assert.equal(repl.demand,8750n);
assert.equal(repl.threshold,108n);
assert.equal(repl.position,105n);
assert.equal(repl.margin,-3n);
assert.equal(repl.review,true);
let rejected=0;
for(const [mode,base] of [['packs',p],['reorder',r]]){
  for(const key of fields[mode]){
    const invalid=['','?','009,999','1٬0','-0','NaN','Infinity',' \u200b','abc','+15','١٬٢٣','0.001','1.0,0', '1e2', '1,000,001','۱۰۰۰۰۰۰٫۰۱','5\n','7\t','١'.repeat(23),null,true,4.5,[],{}];
    if(['need','sizeA','sizeB','daily'].includes(key))invalid.push('0','٠');
    if(!/price|fee|daily/.test(key))invalid.push('2.0','٢٫٥');
    for(const value of invalid){
      const fail=check(mode,{...base,[key]:value});
      assert.equal(fail.errors.length,1);
      assert.equal(fail.errors[0].key,key);
      assert.deepEqual(Object.keys(fail),['errors']);
      rejected++;
    }
  }
}
assert.equal(check('packs',{...p,priceA:'١٬٠٠٠٫٢٥',feeA:'٢٫۱'}).A.total,500335n);
assert.equal(check('reorder',{...r,stock:'۸۳'}).margin,0n);
assert.equal(check('reorder',{...r,stock:'۸۳'}).review,true);
assert.equal(check('reorder',{...r,stock:'۸۴'}).review,false);
assert.equal(check('reorder',flow('0.01',1,0,0,0,0)).threshold,1n);
assert.equal(check('reorder',flow('0.01',0,0,0,0,1)).position,-1n);
assert.equal(check('packs',all(1000000,1,1000000,1000000,1,1000000,'999999.99')).gap,1n);
assert.equal(check('packs',all(1,999999,0,0,1,0,0)).lower,'tie');
assert.throws(()=>check('__proto__',{}),RangeError);
let seed=261226;
function pick(n){
  seed=(Math.imul(seed,1664525)+1013904223)>>>0;
  return Math.floor(seed/4294967296*n);
}
const cents=x=>String(Math.floor(x/100))+'.'+String(x%100).padStart(2,'0');
let ties=0,below=0,over=0,negative=0,limit=0;
for(let i=0;i<20000;i++){
  const sizeA=1+pick(1000000), priceA=pick(100000001), feeA=pick(100000001);
  const need=i%5===0?sizeA:1+pick(1000000);
  const sizeB=i%17===0?sizeA:1+pick(1000000),priceB=i%17===0?priceA:pick(100000001);
  const feeB=i%17===0?feeA:pick(100000001);
  // Safe integers throughout. Derive surplus from remainders, then cost.
  const extra=(n,size)=>(size-n%size)%size;
  const ref=(size,price,fee)=>{
    const more=extra(need,size), units=need+more, count=units/size;
    return {count:BigInt(count),units:BigInt(units),extra:BigInt(more),total:BigInt(count*price+fee)};
  };
  const A=ref(sizeA,priceA,feeA),B=ref(sizeB,priceB,feeB);
  const got=check('packs',all(need,sizeA,cents(priceA),cents(feeA),sizeB,cents(priceB),cents(feeB)));
  assert.deepEqual(got.A,A);assert.deepEqual(got.B,B);
  assert.equal(got.gap,BigInt(Math.abs(Number(A.total)-Number(B.total))));
  assert.equal(got.lower,A.total<B.total?'A':B.total<A.total?'B':'tie');
  if(got.lower==='tie')ties++;
  const daily=1+pick(200000),days=pick(180),buffer=pick(2000),due=pick(200000),backlog=pick(200000);
  const demand=daily*days;
  const threshold=Math.ceil(demand/100)+buffer;
  const stock=i%4===0&&threshold+backlog>=due?threshold+backlog-due:pick(400000);
  const a=check('reorder',flow(cents(daily),days,buffer,stock,due,backlog));
  assert.equal(a.demand,BigInt(demand));assert.equal(a.threshold,BigInt(threshold));
  assert.equal(a.position,BigInt(stock+due-backlog));
  assert.equal(a.margin,BigInt(stock+due-backlog-threshold));
  assert.equal(a.review,(stock+due-backlog-buffer)*100<=demand+99-((demand+99)%100));
  if(a.position<0n)negative++;
  if(a.margin===0n)limit++;
  else if(a.review)below++;
  else over++;
}
assert.ok(ties&&negative&&limit&&over&&below);
console.log('PASS 20,000 pack comparisons and 20,000 stock checks, seed 261226', {ties,negative,limit,below,over,rejected});
