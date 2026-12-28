// Independent oracle: visit every whole-unit allocation, not subsets.
'use strict'
const assert=require('node:assert/strict')
const {solve,review,parse,analyze}=require('./features/allocation-model.js')
const variants=[
 ['1,200.05',120005],['١٬٢٠٠٫٠٥',120005],['۱۲۰۰٫۰۵',120005],[' 0.4 ',40],
 ['.1',null],['0',0],['1,21',null],['10e2',null],['12.000',null],['-5',null],['',null],
 ['12 0',null],['1,000,00',null],['99.۹a',null],['Infinity',null],['9'.repeat(100),null]
]
for(const [input,want]of variants)assert.equal(parse(input,2,0,1000000000),want,input)
assert.equal(parse('7.5',0,1,100),null)
assert.equal(parse('10',0,1,9),null)
const offer=(price,fee,cap,min=1,days=7,gate='pass')=>({price,fee,cap,min,days,gate})
const sample={demand:1000,limit:7000,minSources:2,deadline:14,bids:[offer(4000,90000,1000,100,10),offer(4200,0,700,100,7),offer(3900,45000,500,200,18)]}
const result=analyze(sample)
assert.deepEqual(result.plan.units,[700,300,0])
assert.equal(result.plan.total,4150000)
assert.equal(result.basic.total,4090000)
assert.equal(result.plan.total-result.basic.total,60000)
assert.equal(result.outages[0].plan,null)
assert.equal(result.outages[0].shortfall,300)
assert.equal(result.outages[1].shortfall,300)
assert.equal(review(sample,[400,600,0]).total,4210000)
assert.deepEqual(review(sample,[700,200,100]).issues.map(x=>x.code),['late'])
assert.deepEqual(review(sample,[701,299,0]).issues.map(x=>x.code),['share'])
assert.ok(review(sample,[700,0,0]).issues.some(x=>x.code==='demand'))
assert.ok(review(sample,[700,0,0]).issues.some(x=>x.code==='sources'))
assert.ok(review(sample,[700,300,1.2]).issues.some(x=>x.code==='whole'))
assert.ok(review(sample,[700,-1,301]).issues.some(x=>x.code==='whole'))
assert.ok(review(sample,[700,300]).issues.some(x=>x.code==='whole'))
const paused=structuredClone(sample)
paused.bids[1].gate='pending'
assert.equal(analyze(paused).state,'pending')
assert.ok(review(paused,[700,300,0]).issues.some(x=>x.code==='pending'))
paused.bids[1].gate='fail'
assert.equal(analyze(paused).state,'infeasible')
assert.ok(review(paused,[700,300,0]).issues.some(x=>x.code==='fail'))
const tie={...sample,limit:10000,minSources:1,bids:[offer(10,0,1000),offer(10,0,1000)]}
assert.equal(solve(tie).plan.tie,true)
assert.deepEqual(solve(tie).plan.units,[1000,0])
assert.equal(solve({...tie,minSources:2}).plan.tie,true)
assert.equal(solve({...tie,minSources:2,demand:2}).plan.tie,false)
assert.equal(solve({...tie,limit:5000,demand:3}).shortfall,1)
const max={...tie,demand:1e6,bids:Array.from({length:4},()=>offer(1e9,1e12,1e6,1,0))}
assert.equal(solve(max).plan.total,1001000000000000)
assert.equal(solve({...max,minSources:4}).plan.total,1004000000000000)
function oracle(t,drop=-1){
 const {demand:n,bids,deadline,minSources,limit}=t
 let best=Infinity,ways=0,example
 const q=Array(bids.length).fill(0)
 const visit=(i,left)=>{
  if(i===q.length) {
   if(left||q.filter(Boolean).length<minSources)return
   let sum=0
   for(let j=0;j<q.length;j++){
    if(!q[j])continue
    const b=bids[j]
    if(j===drop||b.gate!=='pass'||b.days>deadline||q[j]>b.cap||q[j]<b.min||q[j]*10000>limit*n)return
    sum+=b.fee+q[j]*b.price
   }
   if(sum<best){best=sum;ways=0;example=q.slice()}
   if(sum===best)ways++
   return
  }
  for(let u=i===q.length-1?left:0;u<=left;u++){q[i]=u;visit(i+1,left-u)}
 }
 visit(0,n)
 return {total:best===Infinity?null:best,tie:ways>1,example}
}
let seed=0x5353
function r(n){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return Math.floor(seed*n/4294967296)}
let tested=0,feasible=0,multiple=0
for(let k=0;k<10000;k++){
 const n=1+r(14),cnt=2+r(3)
 const data={demand:n,limit:[10000,5000,7500,3333,8000,9999,10000,10000][r(8)],minSources:1+r(Math.min(3,cnt)),deadline:10,
 bids:Array.from({length:cnt},()=>{
 const cap=1+r(n+4)
 return offer(r(7),r(8),cap,1+r(Math.min(4,cap)),r(13),r(8)===0?'fail':'pass')
 })}
 for(const drop of [-1,r(cnt)]){
  tested++
  const got=solve(data,drop).plan,want=oracle(data,drop)
  assert.equal(got?.total??null,want.total,JSON.stringify({data,drop,got,want}))
  if(got){
   feasible++
   assert.equal(got.tie,want.tie,JSON.stringify({data,drop,got,want}))
   if(got.tie)multiple++
   const checked=review(data,got.units)
   assert.equal(checked.total,want.total)
   assert.deepEqual(checked.issues,[])
   assert.equal(got.units[drop]||0,0)
  }
 }
}
console.log(JSON.stringify({runs:tested,feasible,multiple,invalidAndBoundaryChecks:true,seed:'0x5353'}))
