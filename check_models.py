"""Independent high-precision calculations for every worksheet, workbench and lab row.

Only run against the locally assembled trusted website. Node loads the same
JS as the browser. Python Decimal calculates expected amounts independently.
"""
from decimal import Decimal as D, getcontext, ROUND_HALF_UP, ROUND_CEILING
from pathlib import Path
from collections import Counter
import json, random, argparse, subprocess
getcontext().prec=100
SEED=261226
rng=random.Random(SEED)
node=r"""
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const assets=path.resolve(process.argv[1],'assets');
const worksheet=require(path.join(assets,'calc13.js'));
function localModel(name,begin,end,functions){
 const source=fs.readFileSync(path.join(assets,name+'.js'),'utf8');
 const start=source.indexOf(begin), stop=source.indexOf(end,start);
 if(start<0||stop<start)throw new Error(name);
 // Only the named, trusted release modules are compiled. Test cases enter as JSON values.
 const engine=new vm.Script(source.slice(start,stop)+'\n;('+functions+')',{filename:name});
 return engine.runInNewContext({document:{documentElement:{lang:'en'}}});
}
const models=localModel('tools','  const pair=', '  // Only the selected model ID','models');
const lab=localModel('lab','  const round =',"  const root = document.getElementById('dl');",'{cost,scenario,crossing,sensitivities}');
const fmt=new Map();
function formatted(n,p){
 if(!fmt.has(p))fmt.set(p,new Intl.NumberFormat('en-US',{useGrouping:false,maximumFractionDigits:p}));
 return fmt.get(p).format(n);
}
const rows=JSON.parse(fs.readFileSync(0,'utf8'));
const result=rows.map(([scope,key,x])=>{
 if(scope==='worksheet'){
  let r=worksheet.calculate(key,x);
  if(!r.rows)return {error:r.message};
  return r.rows.map(v=>formatted(v.display??v.v,v.digits));
 }
 if(scope==='benchmark'){
  let m=models.find(u=>u.id===key);
  for(const f of m.fields){
    let a=x[f.key];
    if(f.unit!=='choice'&&(a===undefined||a<f.min||a>f.max||f.whole&&!Number.isInteger(a)))throw new Error('invalid fixture '+key+' '+f.key+' '+a);
  }
  let r=m.calc(x);
  if(!r.rows)return {error:r.error};
  return r.rows.map(v=>formatted(v.rounded??v.value,v.value!==0&&Math.abs(v.value)<.005?4:2));
 }
 if(scope==='lab'&&key==='pv')return Object.values(lab.cost(x,x.years,x.rate));
 if(scope==='lab'&&key==='scenario'){
  const score=lab.scenario(x.rows,x.weights);
  const crossing=lab.crossing(x.rows,x.weights);
  const tests=lab.sensitivities(x.rows,x.weights);
  return [score.top,...score.scores.flatMap(r=>[r.price,...r.parts,r.total]),crossing?.equal??-1,crossing?.higher??-1,crossing?.lower??-1,...tests.flatMap(t=>[...t.weights,t.top])];
 }
 throw new Error('unknown '+scope);
});
process.stdout.write(JSON.stringify(result));
"""

def rounded(v,places=2):
    return D(v).quantize(D(1).scaleb(-places),rounding=ROUND_HALF_UP)


def w(v):
    return rounded(v,4 if v and abs(v)<D('.005') else 2)


def num(d):
    if isinstance(d,D):
        return float(d)
    raise TypeError(d)


def cases(count):
    ri=rng.randint
    def money():return D(ri(1,9_999_999))/100
    def rate():return D(ri(0,10_000))/100
    def value():return D(ri(100,999_999_999))/10_000
    def eoq(d,fee,carry):
        q=(2*d*fee/carry).sqrt()
        # Find the minimum across a neighborhood plus the lower bound.
        neighbors=sorted({1,*range(max(1,int(q)-5),int(q)+7)})
        def model(x):return d*fee/x+carry*x/2
        best=min(neighbors,key=model)
        return best,q,D(d)/best,model(best)
    def item(key,data,results,places=()):
        return 'worksheet',key,data,[rounded(a,places[j] if j<len(places) else 2) for j,a in enumerate(results)]
    def bench(key,data,results):
        return 'benchmark',key,data,[w(a) for a in results]
    for _ in range(count):
        n=ri(1,20000);trips=ri(1,n)
        a,af,b,bf=[money() for k in range(4)]
        A=a*n+af*trips;B=b*n+bf*trips
        yield item('bids',dict(n=n,trips=trips,a=a,af=af,b=b,bf=bf),[abs(A-B),A,B])
        buy,run,end,sale=[money() for k in range(4)]
        years=ri(1,50);r=rng.choice([rate(),D(0),D('.01'),D(100)])
        # Sum each cash flow directly. Do not use the site's closed annuity expression.
        cost=sum(run/(1+r/100)**year for year in range(1,years+1))
        final=(end-sale)/(1+r/100)**years
        yield item('tco',dict(buy=buy,run=run,rate=r,years=years,end=end,sale=sale),[buy+cost+final,cost,final,buy+run*years+end-sale])
        init=money()
        yield 'lab','pv',dict(price=buy,start=init,run=run,end=end,salvage=sale,years=years,rate=r),[rounded(t) for t in (buy+init,cost,final,buy+init+cost+final)]
        wp=rate();wq=D(ri(0,int((100-wp)*100)))/100;ws=100-wp-wq
        q,p,s=rate(),rate(),rate()
        yield item('scoring',dict(q=q,wq=wq,p=p,wp=wp,s=s,ws=ws),[(q*wq+p*wp+s*ws)/100,q*wq/100,p*wp/100,s*ws/100])
        old,ask,paid,fee=money(),money(),money(),money()
        diff=n*(old-paid);avoid=n*max(0,ask-old-max(0,paid-old))
        yield item('savings',dict(old=old,ask=ask,paid=paid,fees=fee,n=n),[diff-fee,diff,avoid])
        yield bench('savings',dict(base=old,ask=ask,paid=paid,q=n),[diff,avoid,(old-paid)*100/old])
        initial,benefit,running=money(),money(),money()
        annual=benefit-running
        yield item('roi',dict(initial=initial,benefit=benefit,cost=running,years=years),
                   [(annual*years/initial-1)*100,annual*years-initial,annual]+([initial/annual] if annual>0 else []),(2,2,2,3))
        yield bench('roi',dict(setup=initial,cost=running,benefit=benefit),[(benefit/(initial+running)-1)*100,annual-initial,initial+running])
        material,wage=money(),money()
        hours=D(ri(0,99999))/1000;loss=min(D('99.99'),rate());oh=rate();markup=rate()
        gross=material/(1-loss/100);labor=hours*wage*(1+oh/100)
        yield item('should-cost',dict(material=material,loss=loss,hours=hours,wage=wage,overhead=oh,markup=markup),[(gross+labor)*(1+markup/100),gross,labor,(gross+labor)*markup/100])
        margin=rate()
        cost=hours*wage+material+oh;target=cost*(1+margin/100)+af
        yield bench('shouldcost',dict(m=material,h=hours,r=wage,oh=oh,margin=margin,delivery=af,quote=old),[target,cost,old-target])
        m,b=money(),money();fixed=money();opp=money();transition=money()
        internal=m*n+fixed+opp;external=b*n+transition
        yield item('make-buy',{'n':n,'make':m,'fixed':fixed,'opp':opp,'buy':b,'switch':transition},[abs(internal-external),internal,external])
        price=m*n+fixed
        threshold=(transition-fixed)/(m-b) if m!=b else None
        yield bench('makebuy',dict(q=n,mf=fixed,mv=m,bf=transition,bv=b),[abs(price-external),price,external]+([threshold] if threshold is not None and threshold>=0 else []))
        d=ri(1,8_000_000)
        order,carry=money(),money()
        lot=eoq(d,order,carry)
        yield item('eoq',dict(d=d,fee=order,carry=carry),lot,(0,2,4,2))
        yield bench('eoq',dict(d=d,s=order,h=carry),lot)
        cap,space,obsol=rate(),rate(),rate()
        stock=n*paid;c=cap+space+obsol
        yield item('carrying',dict(qty=n,price=paid,cap=cap,space=space,obsol=obsol),[stock*c/100,stock,c,paid*c/100])
        storage=money();carrying=stock*(cap+obsol)/100+storage
        yield bench('inventory',dict(q=n,price=paid,capital=cap,loss=obsol,storage=storage),[carrying,stock,carrying/12])
        spend=money();before=ri(0,365);after=ri(0,365);rate0=rate()
        change=spend*(after-before)/365
        yield item('terms',dict(spend=spend,before=before,after=after,rate=rate0,fee=fee),[change,after-before,change*rate0/100,change*rate0/100-fee])
        early=ri(0,150);due=ri(early+1,365);discount=min(rate(),D("99.99"))
        payable=paid*(1-discount/100);lost=payable*rate0/100*(due-early)/365
        yield bench('terms',dict(amount=paid,discount=discount,early=early,due=due,rate=rate0),[paid-payable-lost,paid-payable,lost,payable])
        inv=ri(0,365);target=ri(0,365);inventory=ask*(inv-target)/365
        yield bench('workingcapital',dict(spend=spend,old=before,next=after,usage=ask,stock=inv,target=target),[change+inventory,change,inventory])
        base=money();share=rate();start=D(ri(10000,999000))/1000;stop=D(ri(1,999999))/1000
        relative=(stop-start)*100/start;adj=relative*share/100;amount=base*adj/100
        yield item('escalation',dict(base=base,share=share,start=start,end=stop),[base+amount,relative,adj,amount],(2,4,4,2))
        yield bench('escalation',dict(base=base,share=share,old=start,now=stop),[base+amount,amount,adj])
        levels=[ri(0,4) for k in range(6)]
        yield item('maturity',dict(zip('plan govern market award manage data'.split(),levels)),[D(100)*sum(levels)/24,sum(levels),min(levels)])
        yield bench('maturity',dict(zip('strategy policy data supplier skills'.split(),levels)),[sum(levels[:5])*5,D(sum(levels[:5]))/5])
        chance,residual=rate(),rate();impact,newimpact,cost=money(),money(),money()
        x=impact*chance/100;y=newimpact*residual/100
        yield item('risk',dict(p=chance,r=residual,loss=impact,res=newimpact,cost=cost),[x-y-cost,x,y,y+cost])
        yield bench('risk',dict(chance=chance,impact=impact,residual=residual,newImpact=newimpact,cost=cost),[x-y-cost,x,y])
        a,b=ri(1,10000),ri(1,10000)
        ah,bh=money(),money()
        yield item('productivity',dict(a=a,b=b,ah=ah,bh=bh),[(b*ah-a*bh)*100/a/bh,a/ah,b/bh,b*ah/a-bh],(2,4,4,2))
        total=money();local=D(ri(0,int(total*100)))/100;unknown=D(ri(0,int((total-local)*100)))/100
        yield item('local-content',dict(total=total,local=local,unknown=unknown,target=share),[100*local/total,max(0,total*share/100-local),unknown*100/total])
        newH=D(ri(100,87_600_000))/10000;oldH=D(ri(100,87_600_000))/10000;co2=value()
        yield bench('value',dict(base=base,new=total,setup=fee,oldDays=before,newDays=after,oldStop=oldH,newStop=newH,pilots=n,co2=co2,local=local),
                    [base-total-fee,total*(after-before)/365,oldH-newH,n,co2,100*local/total])
        capacity=D(ri(1,8784));use=max(D('.01'),rate());hours=D(ri(1,75000))/10000
        fte=hours*n/(capacity*(use/100))
        yield bench('staffing',dict(work=n,hours=hours,capacity=capacity,use=use),[fte.to_integral_value(rounding=ROUND_CEILING),fte,hours*n])
        released=(oldH-newH)*n/60
        yield bench('efficiency',dict(n=n,before=oldH,after=newH,setup=initial),[released-initial,released,100*(oldH-newH)/oldH])
        closed=ri(0,n);opened=ri(0,closed)
        yield bench('closure',dict(all=n,closed=closed,opened=opened),[D(100)*(closed-opened)/n,closed-opened])
        price=rate();pa,pb=value(),value();qa,qb=rate(),rate()
        sa,sb=[rounded(min(pa,pb)*price/cost+quality*(1-price/100)) for cost,quality in ((pa,qa),(pb,qb))]
        yield bench('evaluation',dict(a='yes',b='yes',pA=pa,pB=pb,qA=qa,qB=qb,price=price,quality=100-price),
                    [max(sa,sb),sa,sb,min(pa,pb)*100/pa,min(pa,pb)*100/pb])
        rows=[dict(j=j,quote=money(),quality=rate(),service=rate()) for j in range(rng.choice([2,2,3,4]))]
        if _==0:
            rows=[dict(j=0,quote=D('99.99'),quality=D('0'),service=D(0)),dict(j=1,quote=D(100),quality=D('.31'),service=D(0))]
            wp,wq,ws=D(50),D(50),D(0)
        low=min(row['quote'] for row in rows)
        def prices(P,Q,S):
            detail=[]
            for row in rows:
                price=low*100/row['quote']
                subs=[P*price/100,row['quality']*Q/100,row['service']*S/100]
                detail.append([rounded(price),*map(rounded,subs),rounded(sum(subs))])
            return max(x[-1] for x in detail),detail
        top,detail=prices(wp,wq,ws)
        cross=[-1,-1,-1]
        if len(rows)==2 and wp<100:
            aa,bb=rows
            price_gap=(bb['quote']-aa['quote'])*100/max(aa['quote'],bb['quote'])
            nonprice=((aa['quality']-bb['quality'])*wq+(aa['service']-bb['service'])*ws)/(wq+ws)
            if price_gap*nonprice<0:
                crossing=abs(nonprice)*100/(abs(price_gap)+abs(nonprice))
                if D('.01')<=crossing<=D('99.99'):
                    cross=[rounded(crossing),int(price_gap<0),int(price_gap>0)]
        tests=[]
        for weight in [max(D(0),wp-10),min(D(100),wp+10)]:
            if weight==wp:continue
            q=rounded((100-weight)*wq/(wq+ws)) if wq+ws else rounded((100-weight)/2)
            weights=[weight,q,100-weight-q]
            tests.extend([*weights,prices(*weights)[0]])
        yield 'lab','scenario',dict(rows=rows,weights=[wp,wq,ws]),[top,*sum(detail,[]),*cross,*tests]


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('--count',type=int,default=240)
    p.add_argument('--out',type=Path)
    args=p.parse_args()
    fixtures=list(cases(args.count))
    counts=Counter();failures=[];fields=0
    payload=json.dumps([x[:3] for x in fixtures],default=num)
    actual=json.loads(subprocess.check_output(['node','-e',node,str(args.root.resolve())],input=payload,encoding='utf8'))
    assert len(fixtures)==len(actual)
    for (scope,key,x,expected),got in zip(fixtures,actual):
        counts[scope+' / '+key]+=1
        fields+=len(expected)
        if type(got)!=list or [D(str(v)) for v in got]!=expected:
            failures.append(dict(model=scope+' / '+key,inputs=x,expected=[str(v) for v in expected],observed=got))
    report=dict(seed=SEED,rows=len(actual),outputValues=fields,groups=counts,failed=len(failures),examples=failures[:12])
    if args.out:args.out.write_text(json.dumps(report,ensure_ascii=False,indent=2,default=num)+'\n',encoding='utf8')
    print(len(actual),'runs',len(counts),'models or groups',fields,'numeric values',len(failures),'failures')
    if failures:
        for f in failures[:4]:print(json.dumps(f,default=num))
        raise SystemExit(1)
