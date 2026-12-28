/* Exact integer pack ordering and a continuous-review stock trigger.
   All monetary values and average daily usage are stored in hundredths. */
const Quantities=(()=>{
  'use strict';
  const scale={
    need:'positive',sizeA:'positive',priceA:'money',feeA:'money',
    sizeB:'positive',priceB:'money',feeB:'money',
    daily:'usage',days:'whole',buffer:'whole',stock:'whole',due:'whole',backlog:'whole'
  };
  function parse(raw,type){
    if(typeof raw!=='string'||raw.length>22||/[^\d٠-٩۰-۹,.٬٫ ]/u.test(raw))return null;
    const s=raw.trim().replace(/[٠-٩۰-۹]/g,c=>String(c.charCodeAt(0)&15)).replace(/٬/g,',').replace(/٫/g,'.');
    const m=/^(\d+|[1-9]\d{0,2}(?:,\d{3})+)(?:\.(\d{1,2}))?$/.exec(s);
    const decimal=type==='money'||type==='usage';
    if(!m||(!decimal&&m[2]))return null;
    const factor=decimal?100n:1n;
    const n=BigInt(m[1].replace(/,/g,''))*factor+BigInt((m[2]||'').padEnd(2,'0'));
    if(!n&&(type==='positive'||type==='usage'))return null;
    return n>1000000n*factor?null:n;
  }
  const ceil=(n,d)=>(n+d-1n)/d;
  const fields={packs:['need','sizeA','priceA','feeA','sizeB','priceB','feeB'],
                reorder:['daily','days','buffer','stock','due','backlog']};
  function check(mode,input){
    const errors=[], v={};
    if(mode!=='packs'&&mode!=='reorder')throw new RangeError('Choose a quantity model');
    for(const key of fields[mode]){
      v[key]=parse(input?.[key],scale[key]);
      if(v[key]===null)errors.push({key,code:scale[key]});
    }
    if(errors.length)return {errors};
    if(mode==='reorder'){
      const {daily,days,buffer,stock,due,backlog}=v;
      const demand=daily*days;
      const threshold=ceil(demand,100n)+buffer;
      const position=stock+due-backlog;
      return {errors,v,demand,threshold,position,margin:position-threshold,review:position<=threshold};
    }
    const pack=side=>{
      const size=v['size'+side], count=ceil(v.need,size), units=count*size;
      return {count,units,extra:units-v.need,total:count*v['price'+side]+v['fee'+side]};
    };
    const A=pack('A'), B=pack('B'), delta=A.total-B.total;
    return {errors,v,A,B,gap:delta<0n?-delta:delta,lower:delta===0n?'tie':delta<0n?'A':'B'};
  }
  return Object.freeze({check,fields,scale});
})();
if(typeof module!=='undefined'&&module.exports)module.exports=Quantities;
