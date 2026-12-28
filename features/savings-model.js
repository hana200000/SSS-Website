/* One comparable item, one period. Integer quantities and exact SAR halalas.
   Positive effects increase the saving. Lower demand is never booked as a saving. */
const SavingCheck=(()=>{
  'use strict';
  const million=1000000n,trillion=1000000000000n;
  const keys=Object.freeze(['base','price','forecast','units','other','contract','outside','freight','setup','ledger']);
  const quantity=k=>k==='forecast'||k==='units'||k==='other';
  const ceiling=k=>quantity(k)?million:(k==='base'||k==='price'?million:k==='ledger'?4n*trillion:trillion)*100n;
  const order=Object.freeze(['plan','volume','billing','route','extra','transition','net']);
  const decimal=s=>s.replace(/[٠-٩۰-۹]/g,c=>String(c.charCodeAt(0)&15)).replace(/٬/g,',').replace(/٫/g,'.');
  function amount(k,raw){
    if(typeof raw!=='string'||raw.length>33||/[\p{Cf}\p{Cc}\u034f]/u.test(raw))return undefined;
    const value=decimal(raw.trim());
    if(!value&&k==='ledger')return null;
    const parts=/^(\d+|[1-9]\d{0,2}(?:,\d{3})+)(?:\.(\d{1,2}))?$/.exec(value);
    if(!parts||quantity(k)&&parts[2])return undefined;
    let v=BigInt(parts[1].replace(/,/g,''));
    if(!quantity(k))v=v*100n+BigInt((parts[2]||'').padEnd(2,'0'));
    if(v>ceiling(k)||(v===0n&&k==='base'))return undefined;
    return v;
  }
  const abs=x=>x<0n?-x:x;
  const money=v=>(v<0n?'-':'')+String(abs(v)/100n)+'.'+String(abs(v)%100n).padStart(2,'0');
  function calculate(raw){
    const errors={},input={};
    for(const k of keys){
      const v=amount(k,raw?.[k]);
      if(v===undefined)errors[k]=quantity(k)?'units':k==='base'?'base':k==='price'?'price':k==='ledger'?'ledger':'amount';
      else input[k]=v;
    }
    const {base,price,forecast,units,other,contract,outside,freight,setup,ledger}=input;
    if(other>units)errors.other='excess';
    if(other===0n&&outside>0n)errors.outside='off';
    if(units!==undefined&&units===other&&contract>0n)errors.contract='on';
    if(Object.keys(errors).length)return {errors};
    const covered=units-other;
    const spread=base-price;
    const prior=base*units;
    const recorded=contract+outside+freight+setup;
    const gap=ledger===null?null:recorded-ledger;
    const amounts={
      plan:spread*forecast,
      volume:spread*(units-forecast),
      billing:price*covered-contract,
      route:price*other-outside,
      extra:-freight,
      transition:-setup,
      net:prior-recorded
    };
    let running=0n;
    const steps=order.map(k=>{
      const start=k==='net'?0n:running;
      const end=start+amounts[k];
      if(k!=='net')running=end;
      return {k,start,end,amount:amounts[k]};
    });
    if(running!==amounts.net)throw Error('Savings do not reconcile');
    const status=gap===null?'unmatched':gap!==0n?'gap':raw.scope===true?'matched':'scope';
    return {input,covered,prior,recorded,gap,amounts,steps,status,variance:amounts.net-amounts.plan,
      priceEffect:spread*units,actualRateDifference:amounts.billing+amounts.route};
  }
  return Object.freeze({keys,order,quantity,abs,money,calculate});
})();
if(typeof module!=='undefined'&&module.exports)module.exports=SavingCheck;
