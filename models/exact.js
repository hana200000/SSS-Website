  // The input validators above accept up to four decimal places. Convert once,
  // before arithmetic. Carry exact ratios through the calculation, then round
  // absolute midpoints up, including credits. No arbitrary epsilon or early rounding.
  class Ratio {
    constructor(n,d=1n) {
      if (!d) throw new RangeError('A ratio needs a nonzero denominator');
      this.n=d<0n?-n:n; this.d=d<0n?-d:d;
    }
    plus(value) {
      const y=exact(value);
      return this.d===y.d ? new Ratio(this.n+y.n,this.d) :
        new Ratio(this.n*y.d+y.n*this.d,this.d*y.d);
    }
    minus(value) { const y=exact(value); return this.plus(new Ratio(-y.n,y.d)); }
    times(value) { const y=exact(value); return new Ratio(this.n*y.n,this.d*y.d); }
    over(value) { const y=exact(value); return new Ratio(this.n*y.d,this.d*y.n); }
    abs() { return new Ratio(this.n<0n?-this.n:this.n,this.d); }
    ceil() { return Number(this.n/this.d+(this.n%this.d>0n?1n:0n)); }
    round(places=2) {
      const scale=10n**BigInt(places);
      const magnitude=((this.n<0n?-this.n:this.n)*scale+this.d/2n)/this.d;
      return Number(this.n<0n?-magnitude:magnitude)/Number(scale);
    }
    valueOf() {
      // Rounding and comparisons at commercial boundaries use integer math.
      // For display approximations the denominator can be large after 50 years.
      if(this.d>10n**260n) return this.round(8);
      return Number(this.n)/Number(this.d);
    }
  }
  function exact(value) {
    if(value instanceof Ratio)return value;
    if(Number.isSafeInteger(value))return new Ratio(BigInt(value));
    const n=Math.round(value*10000);
    if(!Number.isSafeInteger(n))throw new RangeError('Check the scale of the input');
    return new Ratio(BigInt(n),10000n);
  }
  function present(initial,annual,terminal,years,rate) {
    // Basis points. The geometric sum for a uniform end-of-year annuity
    // shares its denominator with the disposal flow. Zero rate is explicit.
    const b=10000n, r=BigInt(Math.round(rate*100)), t=BigInt(years);
    const a=(b+r)**t, k=b**t;
    const annuity=r===0n?exact(years):new Ratio((a-k)*b,a*r);
    const running=annuity.times(annual);
    const final=new Ratio(k,a).times(terminal);
    return {initial:exact(initial),running,final,total:exact(initial).plus(running).plus(final)};
  }
  function lotSize(demand,fee,carry) {
    // The square root identifies neighbors only. Compare their exact costs.
    const expense=exact(demand).times(fee);
    const q=Math.sqrt(Number(expense.times(2).over(carry)));
    const lo=Math.max(1,Math.floor(q)),hi=Math.max(1,Math.ceil(q));
    const annual=n=>expense.over(n).plus(exact(carry).times(n).over(2));
    const best=annual(lo).minus(annual(hi)).n<=0n?lo:hi;
    return {best,q,annual:annual(best)};
  }
