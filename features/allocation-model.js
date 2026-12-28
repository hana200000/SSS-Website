/* One divisible line in whole units. All money is integer halalas, all shares
   are basis points. This module has no browser, persistence or network dependency. */
const AllocationModel = (() => {
  'use strict';
  const integer = (x,min,max) => Number.isSafeInteger(x) && x>=min && x<=max;
  function parse(input,places,min,max) {
    const raw=String(input).trim().replace(/[٠-٩۰-۹]/g,d=>String(d.charCodeAt(0)&15))
      .replace(/٫/g,'.').replace(/٬/g,',');
    if(raw.length>28 || !/^(?:\d+|[1-9]\d{0,2}(?:,\d{3})+)(?:\.\d+)?$/.test(raw))return null;
    const [base,fraction='']=raw.replace(/,/g,'').split('.');
    if(fraction.length>places)return null;
    const value=Number(base+fraction.padEnd(places,'0'));
    return integer(value,min,max)?value:null;
  }
  const bounds=Object.freeze({
    demand:[0,1,1000000],limit:[2,1,10000],minSources:[0,1,4],deadline:[0,0,3650],
    price:[2,0,1000000000],fee:[2,0,1000000000000],cap:[0,1,1000000],min:[0,1,1000000],days:[0,0,3650]
  });
  const inRange=(x,k)=>integer(x,bounds[k][1],bounds[k][2]);
  function validate(t) {
    if(!t||!Array.isArray(t.bids)||!integer(t.bids.length,2,4)||
      !['demand','limit','minSources','deadline'].every(k=>inRange(t[k],k))||
      t.bids.some(b=>!b||!['pass','fail','pending'].includes(b.gate)||
        (b.gate==='pass'&&(!['price','fee','cap','min','days'].every(k=>inRange(b[k],k))||b.min>b.cap))))
      throw new RangeError('Invalid sourcing inputs');
  }
  function status(t,j,units=1,drop=-1) {
    const b=t.bids[j];
    if(j===drop)return 'out';
    if(b.gate!=='pass')return b.gate;
    if(b.days>t.deadline)return 'late';
    if(units>b.cap)return 'capacity';
    if(units*10000>t.demand*t.limit)return 'share';
    if(units<b.min)return 'minimum';
    return null;
  }
  const capacity=(t,j)=>Math.min(t.bids[j].cap,Math.floor(t.demand*t.limit/10000));
  function review(t,units) {
    validate(t);
    const issues=[];
    if(!Array.isArray(units)||units.length!==t.bids.length||
      !Array.from(units).every(n=>integer(n,0,1000000)))return {issues:[{code:'whole'}],total:null};
    if(t.bids.some(b=>b.gate==='pending'))issues.push({code:'pending'});
    if(units.reduce((a,b)=>a+b,0)!==t.demand)issues.push({code:'demand'});
    if(units.filter(Boolean).length<t.minSources)issues.push({code:'sources'});
    let total=0;
    for(const [j,n] of units.entries()){
      if(!n)continue;
      const reason=status(t,j,n);
      if(reason){if(reason!=='pending')issues.push({code:reason,j});continue;}
      total+=t.bids[j].fee+n*t.bids[j].price;
    }
    return {issues,total:issues.length?null:total};
  }
  function solve(t,drop=-1) {
    validate(t);
    const {bids,demand,minSources}=t;
    if(bids.some(b=>b.gate==='pending'))return {state:'pending',plan:null};
    const eligible=bids.map((b,j)=>j).filter(j=>!status(t,j,bids[j].min,drop));
    const max=eligible.reduce((q,j)=>q+capacity(t,j),0);
    const shortfall=Math.max(0,demand-max);
    let best=null, alternatives=0;
    // At most 15 nonempty subsets. For any one subset the activation fees
    // are fixed. First satisfy every minimum and then fill the cheapest
    // remaining capacity. Any costlier assignment has a non-improving exchange.
    for(let mask=1;mask<(1<<eligible.length);mask++){
      const selected=eligible.filter((_,bit)=>mask&(1<<bit));
      if(selected.length<minSources)continue;
      const units=bids.map(()=>0);
      let remaining=demand;
      for(const j of selected){units[j]=bids[j].min;remaining-=units[j];}
      if(remaining<0)continue;
      selected.sort((a,b)=>bids[a].price-bids[b].price||a-b);
      for(const j of selected){
        const n=Math.min(remaining,capacity(t,j)-units[j]);
        remaining-=n;units[j]+=n;
      }
      if(remaining)continue;
      alternatives++;
      const amounts=units.map((n,j)=>n?n*bids[j].price+bids[j].fee:0);
      const total=amounts.reduce((a,b)=>a+b,0);
      const tie=selected.some(j=>units[j]>bids[j].min&&selected.some(k=>
        j!==k&&bids[j].price===bids[k].price&&units[k]<capacity(t,k)));
      const plan={units,amounts,total,tie,sources:selected.length};
      if(!best||best.total>total)best=plan;
      else if(best.total===total){
        // A deterministic representative only. Do not present an arbitrary
        // tie-break as a purchasing recommendation.
        if(plan.sources<best.sources)best=plan;
        best.tie=true;
      }
    }
    const reason=best?null:shortfall?'shortfall':eligible.length<minSources?'sources':'lots';
    return {state:best?'ready':'infeasible',plan:best,eligible,shortfall,reason,alternatives};
  }
  function analyze(t) {
    const result=solve(t);
    if(result.state==='pending')return result;
    // The comparison relaxes only the diversification rules. It never
    // ignores eligibility, minimums, the delivery date, or supplier capacity.
    result.basic=solve({...t,limit:10000,minSources:1}).plan;
    if(result.plan)result.outages=result.plan.units.flatMap((n,j)=>n?[{j,...solve(t,j)}]:[]);
    return result;
  }
  return Object.freeze({parse,bounds,validate,review,solve,analyze,status,capacity});
})();
if(typeof module!=='undefined'&&module.exports)module.exports=AllocationModel;
