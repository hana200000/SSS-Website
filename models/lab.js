  function cost(row, years, rate) {
    const pv=present(exact(row.price).plus(row.start),row.run,exact(row.end).minus(row.salvage),years,rate);
    return Object.fromEntries(Object.entries(pv).map(([key,value])=>[key,value.round()]));
  }
  function scenario(rows, weights) {
    const min = Math.min(...rows.map(r => r.quote));
    const scores = rows.map(r => {
      // Quotes may be large linked totals. They have already been rounded
      // once to the nearest halala. Recover cents without a 4-place rescale.
      const price=new Ratio(BigInt(Math.round(min*100))*100n,BigInt(Math.round(r.quote*100)));
      const parts=[price,r.quality,r.service].map((v,i)=>exact(v).times(weights[i]).over(100));
      return {j:r.j,price:price.round(),parts:parts.map(v=>v.round()),
        total:parts.reduce((sum,v)=>sum.plus(v),exact(0)).round()};
    });
    const top=Math.max(...scores.map(r=>r.total));
    return {weights,scores,top,leaders:scores.filter(r=>r.total===top).map(r=>r.j)};
  }
  function sensitivities(rows, weights) {
    const [base,q,s]=weights;
    const ratio=q+s>0?exact(q).over(exact(q).plus(s)):exact(.5);
    return [Math.max(0,exact(base).minus(10).round()),Math.min(100,exact(base).plus(10).round())]
      .filter(p=>p!==base).map(p=>{
        const rest=exact(100).minus(p), quality=rest.times(ratio).round();
        return scenario(rows,[p,quality,rest.minus(quality).round()]);
      });
  }
  // The analytical equality keeps quality and service in proportion.
  // Use cents for linked costs and avoid subtracting almost equal reciprocals.
  function crossing(rows, weights) {
    if(rows.length!==2 || weights[0]===100)return null;
    const [a,b]=rows;
    const cents=x=>BigInt(Math.round(x*100));
    const ca=cents(a.quote), cb=cents(b.quote);
    const price=new Ratio(100n*(cb-ca), ca>cb?ca:cb);
    const merit=exact(a.quality).minus(b.quality).times(weights[1])
      .plus(exact(a.service).minus(b.service).times(weights[2]))
      .over(exact(weights[1]).plus(weights[2]));
    if(price.n*merit.n>=0n)return null;
    const equal=merit.times(100).over(merit.minus(price));
    if(equal.minus(.01).n<0n||equal.minus(99.99).n>0n)return null;
    return {equal:equal.round(),higher:price.n>0n?a.j:b.j,lower:price.n>0n?b.j:a.j};
  }
