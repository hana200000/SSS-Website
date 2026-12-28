/* One PO line, one unit, tax-exclusive SAR. Whole units, integer halalas.
 * Prior posted quantities include unit credits but exclude the current invoice.
 * No tolerances, settlement commands or inferred document validation.
 */
const InvoiceMatch=(()=>{
  'use strict';
  const keys=Object.freeze(['ordered','agreed','accepted','returned','prior','billed','rate','stated']);
  const amounts=new Set(['agreed','rate','stated']);
  const zeroOK=new Set(['accepted','returned','prior','agreed','rate','stated']);
  const digits=raw=>raw.replace(/[٠-٩۰-۹]/g,c=>String(c.charCodeAt(0)&15)).replace(/٬/g,',').replace(/٫/g,'.');
  const max=(a,b)=>a>b?a:b,min=(a,b)=>a<b?a:b;
  function parse(raw,key){
    if(typeof raw!=='string'||raw.length>28||/[^\d٠-٩۰-۹,.٬٫ ]/u.test(raw))return null;
    const m=/^(\d+|[1-9]\d{0,2}(?:,\d{3})+)(?:\.(\d{1,2}))?$/.exec(digits(raw.trim()));
    if(!m||(!amounts.has(key)&&m[2]))return null;
    const whole=BigInt(m[1].replace(/,/g,''));
    const scale=amounts.has(key)?100n:1n;
    const n=whole*scale+BigInt((m[2]||'').padEnd(2,'0'));
    if(n===0n&&!zeroOK.has(key))return null;
    return n>(key==='stated'?1000000000000n:1000000n)*scale?null:n;
  }
  const known=(...xs)=>xs.every(x=>typeof x==='bigint');
  function check(input){
    const fields={},errors=[],missing=[];
    for(const key of keys){
      const text=input?.[key];
      const unknown=typeof text==='string'&&/^ *(?:[?؟])? *$/.test(text)&&text.length<=28;
      fields[key]=unknown?null:parse(text,key);
      if(unknown)missing.push(key);
      else if(fields[key]===null)errors.push({key,code:amounts.has(key)?(key==='stated'?'total':'money'):zeroOK.has(key)?'whole':'positive'});
    }
    const duplicate=input?.duplicate;
    if(!['unknown','checked','possible'].includes(duplicate))errors.push({key:'duplicate',code:'invalid'});
    const {ordered,agreed,accepted,returned,prior,billed,rate,stated}=fields;
    if(known(accepted,returned)&&returned>accepted)errors.push({key:'returned',code:'returns'});
    if(errors.length)return {errors};
    const net=known(accepted,returned)?accepted-returned:null;
    const orderOpen=known(ordered,prior)?max(0n,ordered-prior):null;
    const receiptOpen=known(net,prior)?max(0n,net-prior):null;
    const available=known(orderOpen,receiptOpen)?min(orderOpen,receiptOpen):null;
    const matched=known(available,billed)?min(available,billed):null;
    const excess=known(matched)?billed-matched:null;
    const priorGap=known(ordered,net,prior)?max(0n,prior-min(ordered,net)):null;
    const actual=known(billed,rate)?billed*rate:null;
    const basis=known(matched,agreed)?matched*agreed:null;
    const quantityGap=known(excess,agreed)?excess*agreed:null;
    const priceGap=known(billed,rate,agreed)?billed*(rate-agreed):null;
    const mathGap=known(stated,actual)?stated-actual:null;
    const difference=known(basis,stated)?stated-basis:null;
    const flags=[];
    const add=(code,when)=>{if(when)flags.push(code);};
    add('possibleDuplicate',duplicate==='possible');
    add('priorOrder',known(prior,ordered)&&prior>ordered);
    add('priorReceipt',known(prior,net)&&prior>net);
    add('overReceipt',known(net,ordered)&&net>ordered);
    add('order',known(billed,orderOpen)&&billed>orderOpen);
    add('receipt',known(billed,receiptOpen)&&billed>receiptOpen);
    add('rate',known(rate,agreed)&&rate!==agreed);
    add('math',known(mathGap)&&mathGap!==0n);
    const state=flags.length?'review':missing.length||duplicate!=='checked'?'incomplete':'aligned';
    return {state,fields,missing,flags,errors,duplicate,net,orderOpen,receiptOpen,available,matched,excess,priorGap,
      actual,basis,quantityGap,priceGap,mathGap,difference,
      balanced:known(quantityGap,priceGap,mathGap,difference)&&quantityGap+priceGap+mathGap===difference};
  }
  return Object.freeze({keys,check,money:key=>amounts.has(key)});
})();
if(typeof module==='object'&&module.exports)module.exports=InvoiceMatch;
