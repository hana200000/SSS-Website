/* Backward planning from two independently verified constraints. All amounts
   are whole halalas. There is no contract interpretation or date inference. */
const RenewalModel=(()=>{
 'use strict';
 const day=typeof module!=='undefined'&&module.exports?require('./calendar.js'):CalendarDay;
 const fold=s=>typeof s==='string'?s.trim().replace(/[٠-٩۰-۹]/g,c=>String(c.charCodeAt(0)&15))
   .replace(/٬/g,',').replace(/٫/g,'.'):'';
 const integer=s=>/^\d{1,4}$/.test(fold(s))&&+fold(s)<=3650?Number(fold(s)):null;
 function sar(s,allowZero){
    const raw=fold(s);
    if(raw.length>25)return null;
    const parts=/^(\d+|[1-9]\d{0,2}(?:,\d{3})+)(?:\.(\d{1,2}))?$/.exec(raw);
    if(!parts)return null;
    const minor=BigInt(parts[1].replace(/,/g,''))*100n+BigInt((parts[2]||'').padEnd(2,'0'));
    return minor>10000000000000n||(!allowZero&&minor===0n)?null:minor;
 }
 function calculate(input){
    const issues={};
    const serial=key=>{
      const out=day.ordinal(input[key]);
      if(out===null)issues[key]=fold(input[key])?'date':'empty';
      return out;
    };
    const days=key=>{
      const out=integer(input[key]);
      if(out===null)issues[key]=fold(input[key])?'days':'empty';
      return out;
    };
    const cost=key=>{
      const out=sar(input[key],key==='move');
      if(out===null)issues[key]=fold(input[key])?key==='move'?'move':'price':'empty';
      return out;
    };
    const notice=serial('notice'),start=serial('start'),delivery=days('delivery'),switchDays=days('switch'),review=days('review');
    const planned=fold(input.planned)?serial('planned'):null;
    let plan=null,prices=null;
    if(!Object.keys(issues).length){
      const sendBy=notice-delivery,appointBy=start-switchDays;
      const decide=Math.min(sendBy,appointBy);
      const begin=decide-review;
      if(!day.label(sendBy))issues.notice='early';
      if(!day.label(appointBy))issues.start='early';
      if(!Object.keys(issues).length&&!day.label(begin))issues.review='early';
      if(!Object.keys(issues).length)plan={
        notice:day.label(notice),start:day.label(start),switchDays,delivery,review,planned:day.label(planned),
        sendBy:day.label(sendBy),appointBy:day.label(appointBy),decide:day.label(decide),begin:day.label(begin),
        limit:sendBy===appointBy?'both':sendBy<appointBy?'notice':'handover',
        margin:planned===null?null:decide-planned,checkOrder:notice>=start
      };
    }
    const renew=cost('renew'),base=cost('base'),move=cost('move');
    if(renew!==null&&base!==null&&move!==null){
      const total=base+move,gap=total-renew;
      prices={renew,base,move,total,gap,equal:renew-base,lower:gap===0n?'tie':gap>0n?'renew':'switch'};
    }
    return {issues,plan,prices};
 }
 return Object.freeze({calculate});
})();
if(typeof module!=='undefined'&&module.exports)module.exports=RenewalModel;
