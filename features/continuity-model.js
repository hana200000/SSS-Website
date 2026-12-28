/* Whole units, constant demand. Each lead L is the count of demand days
   before usable supply arrives on the morning of day L+1. No backfilling. */
const SupplyWindow=(()=>{
  'use strict';
  const cap={
    stock:[0n,1000000000n],a:[0n,1000000000n],b:[0n,1000000000n],shared:[0n,1000000000n],
    daily:[1n,1000000n],days:[1n,3650n],fast:[0n,3650n],order:[0n,1000000000n],
    premium:[0n,100000000n],fixed:[0n,100000000n]
  };
  const keys={
    transit:['stock','daily','days','fast','order','premium','fixed'],
    plant:['a','b','shared','daily','days']
  };
  function parse(k,raw){
    if(typeof raw!=='string'||raw.length>26||!/^[ 0-9٠-٩۰-۹.,٬٫]+$/.test(raw)||/[\r\n]/.test(raw))return;
    const s=raw.trim().replace(/[٠-٩۰-۹]/g,c=>String(c.charCodeAt(0)&15))
      .replace(/٬/g,',').replace(/٫/g,'.');
    const m=/^([0-9]+|[1-9][0-9]{0,2}(?:,[0-9]{3})+)(?:\.([0-9]{1,2}))?$/.exec(s);
    const money=k==='premium'||k==='fixed';
    if(!m||(!money&&m[2]))return;
    const whole=BigInt(m[1].replace(/,/g,''));
    const n=money?100n*whole+BigInt((m[2]||'').padEnd(2,'0')):whole;
    if(n>=cap[k][0]&&n<=cap[k][1])return n;
  }
  function calculate(mode,raw){
    if(mode!=='transit'&&mode!=='plant')throw new TypeError('Unknown model');
    const v={},errors={};
    for(const k of keys[mode]){
      v[k]=parse(k,raw?.[k]);
      if(v[k]===undefined)errors[k]='number';
    }
    if(mode==='plant'&&(v.shared>v.a||v.shared>v.b))errors.shared='overlap';
    if(Object.keys(errors).length)return {errors};
    const {daily,days}=v;
    const positive=x=>x>0n?x:0n;
    const total=daily*days;
    const cover=stock=>{
      const full=stock/daily;
      const lost=positive(total-stock);
      return {stock,full,met:total-lost,lost,affected:positive(days-full),first:lost>0n?full+1n:null};
    };
    if(mode==='plant'){
      // The shared units can be accessed through either route independently,
      // but cannot be counted twice when both routes remain available.
      const {a,b,shared}=v;
      const both=cover(a+b-shared);
      return {errors,v,total,both,onlyA:cover(a),onlyB:cover(b),neither:cover(0n),
              undercount:both.lost-cover(a+b).lost};
    }
    const {stock,fast,order,premium,fixed}=v;
    const base=cover(stock);
    const earlyLoss=positive(daily*(fast<days?fast:days)-stock);
    const avoidable=base.lost-earlyLoss;
    const move=order<avoidable?order:avoidable;
    const lateLoss=avoidable-move;
    const residual=earlyLoss+lateLoss;
    const price=q=>q>0n?q*premium+fixed:0n;
    const partial=price(move),all=price(order);
    // A later booking is feasible only when the order can cover the gap
    // and this lead is short enough to prevent every missed unit.
    const slack=base.lost>0n&&!residual?base.full-fast:null;
    return {errors,v,total,base,earlyLoss,lateLoss,avoidable,move,residual,
            partial,all,extra:all-partial,slack};
  }
  return Object.freeze({calculate});
})();
if(typeof module!=='undefined'&&module.exports)module.exports=SupplyWindow;
