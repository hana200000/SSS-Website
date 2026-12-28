/* A second implementation uses individually numbered units and integer price ticks. */
const assert=require('node:assert/strict');
const M=require('./features/invoice-model.js');
const demo={ordered:'40',agreed:'120',accepted:'36',returned:'2',prior:'10',billed:'30',rate:'125',stated:'3750',duplicate:'checked'};
const test=fields=>M.check({...demo,...fields});
let a=test({});
assert.deepEqual([a.state,a.flags,a.net,a.available,a.matched,a.excess,a.actual,a.basis,a.quantityGap,a.priceGap,a.mathGap,a.difference,a.balanced],
 ['review',['receipt','rate'],34n,24n,24n,6n,375000n,288000n,72000n,15000n,0n,87000n,true]);
const ok={billed:'24',rate:'120',stated:'2880'};
assert.equal(test(ok).state,'aligned');
assert.equal(test({...ok,duplicate:'unknown'}).state,'incomplete');
assert.deepEqual(test({...ok,duplicate:'possible'}).flags,['possibleDuplicate']);
assert.deepEqual(test({...ok,agreed:'119.99'}).priceGap,24n);
assert.equal(test({...ok,stated:'2879.99'}).mathGap,-1n);
assert.equal(test({...ok,ordered:'٤٠',agreed:'۱۲۰٫۰۰',accepted:'٣٦',stated:'٢٬٨٨٠'}).state,'aligned');
const netzero=test({billed:'30',rate:'96',stated:'2880'});
assert.equal(netzero.difference,0n);
assert.deepEqual(netzero.flags,['receipt','rate']);
const prior=test({prior:'42',billed:'3',rate:'120',stated:'360'});
assert.equal(prior.priorGap,8n);
assert.equal(prior.excess,3n);
assert.deepEqual(prior.flags,['priorOrder','priorReceipt','order','receipt']);
assert.deepEqual(test({accepted:'41',returned:'0'}).flags,['overReceipt','rate']);
assert.deepEqual(test({accepted:'?',rate:'120',stated:'3600'}).missing,['accepted']);
assert.equal(test({ordered:'',agreed:'؟'}).actual,375000n);
assert.equal(test({ordered:'',agreed:'؟'}).basis,null);
assert.equal(test({ordered:'',agreed:'؟'}).mathGap,0n);
for(const key of M.keys){
 for(const value of ['=1','1-','1e6','3 5','\t1','\u200f4','+2','\ufeff2','-1','1.000','1,2','2.4.0','∞','1\n','6,34','00,000','1'.repeat(29),null,3]){
    assert(test({[key]:value}).errors.some(e=>e.key===key),key+' accepted '+value);
 }
 for(const val of ['?','؟','','  ']){
    const x=test({...ok,[key]:val});
    assert.equal(x.state,'incomplete',key);
    assert.deepEqual(x.missing,[key]);
    assert(!x.balanced,key);
 }
}
for(const key of ['billed','ordered'])assert.equal(test({[key]:'0'}).errors[0].code,'positive');
assert.equal(test({accepted:'0',returned:'1'}).errors[0].code,'returns');
assert.equal(test({duplicate:'bogus'}).errors[0].key,'duplicate');
assert.equal(test({agreed:'1000000.01'}).errors[0].key,'agreed');
assert.equal(test({stated:'1000000000000.01'}).errors[0].key,'stated');
assert.equal(test({billed:'1000001'}).errors[0].key,'billed');
let cap=test({ordered:'1,000,000',billed:'1000000',prior:'0',accepted:'1000000',returned:'0',rate:'1000000',agreed:'1000000',stated:'1000000000000.00'});
assert.equal(cap.actual,100000000000000n);assert.equal(cap.state,'aligned');
let seed=261226;
const roll=max=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(seed/4294967296*max);};
const money=n=>Math.floor(n/100)+'.'+String(n%100).padStart(2,'0');
let aligned=0,neg=0,both=0;
for(let trial=0;trial<30000;trial++){
 const ordered=1+roll(59),accepted=roll(71),returned=roll(accepted+1),prior=roll(55),billed=1+roll(40);
 const agreed=roll(99999999),rate=roll(2)?agreed:roll(99999999);
 const stated=Math.max(0,billed*rate+(roll(2)?0:roll(41)-20));
 const dupe=['checked','checked','possible','unknown'][roll(4)];
 const r=M.check({ordered:String(ordered),accepted:String(accepted),returned:String(returned),prior:String(prior),
   billed:String(billed),agreed:money(agreed),rate:money(rate),stated:money(stated),duplicate:dupe});
 const received=accepted-returned;
 let qty=0,base=0,uncovered=0,priorGap=0,priceDelta=0;
 for(let unit=1;unit<=prior+billed;unit++){
    const covered=unit<=ordered&&unit<=received;
    if(unit<=prior){if(!covered)priorGap++;continue;}
    if(covered){base+=agreed;qty++;}
    else uncovered+=agreed;
    priceDelta+=rate-agreed;
 }
 const bad=dupe==='possible'||received>ordered||priorGap>0||qty<billed||rate!==agreed||stated!==billed*rate;
 const status=bad?'review':dupe==='unknown'?'incomplete':'aligned';
 assert.equal(r.state,status);
 assert.deepEqual([r.matched,r.excess,r.priorGap,r.basis,r.quantityGap,r.priceGap,r.mathGap,r.difference],
   [qty,billed-qty,priorGap,base,uncovered,priceDelta,stated-billed*rate,stated-base].map(BigInt));
 assert(r.balanced);
 if(status==='aligned')aligned++;
 if(stated<base)neg++;
 if(prior+billed>ordered&&prior+billed>received)both++;
}
console.log('PASS 30000 itemized trials, including',both,'overlapping order and receipt exceptions,',neg,'negative net differences and',aligned,'aligned cases. Plus explicit unknowns, offsetting differences, duplicates, halalas, Arabic digits and limits.');
