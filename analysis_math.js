/* Calculation and validation rules shared by the six tools. No network or persistent storage. */
(function(global){
'use strict';
const limits = {
  amount:[0,1e11,2],money:[0,1e9,2],pay:[0.01,1e11,2],optional:[0,1e9,2],
  score:[1,5,0],split:[2,5,0],pct:[0.01,100,2],cv:[0,250,2],
  weight:[0,100,2],qty:[0,1e8,0],units:[1,1e8,0],count:[0,1e8,0],
  index:[0.0001,1e7,4],flag:[0,1,0]
};
const sum=(a,fn=n=>n)=>a.reduce((s,n)=>s+fn(n),0);
const cents=n=>Math.round(n*100);
const safe=v=>Number.isSafeInteger(v);
const pct=(x,y)=>y?100*x/y:0;
const norm=v=>v.normalize('NFKC').trim().replace(/\s+/gu,' ').toLowerCase();
const fail=(code,i=-1,j=0,more=null)=>{throw {code,i,j,more}};
const badLabel=/^[=+\-@]|[\u0000-\u001f\u007f-\u009f\u061c\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]/u;
function parse(value,kind,i=-1,j=0){
  let s=String(value??'').trim();
  if (kind==='optional' && !s) return null;
  if (!s) fail('empty',i,j);
  if (kind==='label'){
    if(s.length>60||badLabel.test(norm(s))||badLabel.test(s)||!(/[\p{L}\p{N}]/u.test(s)))fail('label',i,j);
    return s;
  }
  const [low,high,d]=limits[kind];
  s=s.replace(/[٠-٩۰-۹]/g,v=>String(v.charCodeAt(0)%16)).replace(/٫/g,'.').replace(/٬/g,',');
  if (s.length>24||! /^(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d+)?$/.test(s)
      ||(s.split('.')[1]||'').length>d)fail('format',i,j,limits[kind]);
  const v=Number(s.replace(/,/g,''));
  if(!Number.isFinite(v)||v<low||v>high)fail('range',i,j,limits[kind]);
  return v;
}
function evaluate(spec,data,settings={}){
  const t=spec.key;
  const opt=Object.fromEntries(spec.settings.map(([k,_,kind,def],j)=>[k,parse(Object.hasOwn(settings,k)?settings[k]:def,kind,-1,j)]));
  if(t===1&&opt.a>=opt.b)fail('targets',-1,1);
  if(t===1&&opt.x>=opt.y)fail('limits',-1,3);
  if(!data.length || data.length>(t===3?1:250))fail('size');
  const seen=new Set();
  const rows=data.map((v,i)=>{
    if(v.length!==spec.cols.length)fail('cols',i);
    const row=v.map((n,j)=>parse(n,spec.cols[j][2],i,j));
    if(t!==3){
      const k=norm(row[0]); if(seen.has(k))fail('dupe',i);
      seen.add(k);
    }
    if(t===5){
      if(row[2]>row[1])fail('orders',i,2);
      if(row[4]>row[3])fail('lots',i,4);
    }
    return row;
  });
  const out={t,opt,rows};
  if(t===0){
    // Clockwise from the high-impact, low-risk quadrant.
    const entries=rows.map(([name,value,impact,risk],i)=>({
      i,name,value,impact,risk,q:impact>=opt.split?(risk>=opt.split?1:0):(risk>=opt.split?2:3)
    }));
    const groups=[0,1,2,3].map(q=>{
      const items=entries.filter(r=>r.q===q);
      return {q,items,value:sum(items,r=>cents(r.value))/100};
    });
    return {...out,entries,groups,total:sum(entries,r=>cents(r.value))/100,risky:groups[1].items.length+groups[2].items.length};
  }
  if(t===1){
    const entries=rows.map(([name,price,critical,...periods],i)=>{
      const units=sum(periods),mean=units/6,m=cents(price)*units;
      if(!safe(m))fail('big',i,1);
      const cv=units?100*Math.sqrt(sum(periods,x=>(x-mean)**2)/6)/mean:null;
      // CV squared = (6 * sum(q²) - sum(q)²) / sum(q)².
      // Use integer counts for decisions and the decimal CV only for display.
      const square=BigInt(units)**2n;
      const spread=6n*periods.reduce((s,q)=>s+BigInt(q)**2n,0n)-square;
      const within=limit=>spread*10000n**2n<=square*BigInt(cents(limit))**2n;
      const xyz=cv===null?'':within(opt.x)?'X':within(opt.y)?'Y':'Z';
      return {i,name,critical,units,cv,xyz,m,value:m/100};
    }).sort((a,b)=>b.m-a.m||a.i-b.i);
    const total=sum(entries,r=>r.m);
    if(!safe(total))fail('big',0,1);
    let running=0,prior=0,prev=null;
    entries.forEach(r=>{
      if(r.m!==prev)prior=running;
      prev=r.m;
      running+=r.m;
      // Compare integers, including an exact 80% boundary, before display rounding.
      const below=k=>BigInt(prior)*10000n < BigInt(total)*BigInt(cents(k));
      r.abc=r.m===0?'':below(opt.a)?'A':below(opt.b)?'B':'C';
      r.share=pct(r.m,total); r.before=pct(prior,total); r.cum=pct(running,total);
    });
    return {...out,total:total/100,entries,exceptions:entries.filter(r=>r.critical&&r.abc!=='A').length};
  }
  if(t===2){
    const owners=new Map(),total=sum(rows,r=>cents(r[2]));
    if(!total)fail('zero',0,2);
    const entries=rows.map(([name,owner,value],i)=>{
      const k=norm(owner),g=owners.get(k)||{name:owner,m:0,count:0};
      g.m+=cents(value); g.count++; owners.set(k,g);
      return {i,name,owner,value,share:pct(cents(value),total)};
    });
    const groups=[...owners.values()].map(g=>({...g,value:g.m/100,share:pct(g.m,total)})).sort((a,b)=>b.value-a.value);
    const hhi=items=>sum(items,r=>r.share**2);
    return {...out,total:total/100,entries,groups,legal:hhi(entries),group:hhi(groups)};
  }
  if(t===3){
    const [units,alt,sw,fee,price,floor]=rows[0];
    const fallback=units*cents(alt)+cents(sw),offer=units*cents(price)+cents(fee);
    if(!safe(fallback)||!safe(offer))fail('big',0,0);
    const available=fallback-cents(fee);
    const ceiling=available<0?null:Number(BigInt(available)/BigInt(units))/100;
    const gap=floor===null||ceiling===null?null:(cents(ceiling)-cents(floor))/100;
    return {...out,units,fee,price,floor,ceiling,gap,fallback:fallback/100,offer:offer/100,delta:(fallback-offer)/100};
  }
  if(t===4){
    const weight=sum(rows,r=>cents(r[1]));
    if(weight>10000)fail('weights',rows.length-1,1);
    const entries=rows.map(([name,w,base,current],i)=>{
      const change=100*((current-base)/base);
      return {name,i,w,base,current,change,pp:change*w/100};
    });
    const raw=sum(entries,r=>r.pp);
    const applied=Math.min(opt.cap,Math.max(-opt.cap,raw));
    // Keep the basket in exact fractional basis points. Component weights
    // have two decimals and each published index has at most four.
    let n=0n,d=1n;
    const index=v=>BigInt(Math.round(v*10000));
    for(const {w,base,current} of entries){
      if(!w||base===current)continue;
      const start=index(base);
      n=n*start+BigInt(cents(w))*(index(current)-start)*d;
      d*=start;
    }
    const limit=BigInt(cents(opt.cap))*d;
    const capped=n>limit?limit:n< -limit?-limit:n;
    // Apply the cap once, then round the nonnegative payment to a halala.
    const scale=10000n*d;
    const newPrice=Number((BigInt(cents(opt.base))*(scale+capped)+scale/2n)/scale);
    return {...out,entries,raw,applied,newPrice:newPrice/100,delta:(newPrice-cents(opt.base))/100,fixed:(10000-weight)/100};
  }
  if(t===5){
    const entries=rows.map(([name,due,on,inspected,passed,critical],i)=>{
      const otif=pct(on,due),quality=pct(passed,inspected);
      const score=(otif*opt.service+quality*(100-opt.service))/100;
      // Cross multiply the unrounded ratios, including targets of 100%.
      const w=BigInt(cents(opt.service)),target=BigInt(cents(opt.target));
      const actual=w*BigInt(on)*BigInt(inspected)+(10000n-w)*BigInt(passed)*BigInt(due);
      const status=critical?2:actual<target*BigInt(due)*BigInt(inspected)?1:0;
      return {i,name,due,on,inspected,passed,critical,otif,quality,score,status};
    }).sort((a,b)=>b.status-a.status||a.score-b.score||a.i-b.i);
    return {...out,entries,critical:entries.filter(r=>r.critical).length,review:entries.filter(r=>r.status===1).length};
  }
  fail('type');
}
// Parse an explicit, portable UTF-8 worksheet. No inference of columns or numeric locale.
function fromCSV(spec,text){
  if(text.length>512000||text.includes('\0'))fail('file');
  const src=text.replace(/^\uFEFF/,'').replace(/\r\n?/g,'\n');
  const records=[]; let row=[],v='',quoted=false,end=false;
  const delim=src.split('\n',1)[0].includes(';')?';':',';
  for(let i=0;i<=src.length;i++){
    const c=src[i]??'\n';
    if(quoted){
      if(c==='"'){
        if(src[i+1]==='"'){v+='"'; i++}else{quoted=false;end=true}
      }else v+=c;
    }else if(c===delim||c==='\n'){
      row.push(v);v='';end=false;
      if(row.length>spec.cols.length)fail('fields',records.length-1);
      if(c==='\n'){
        if(row.some(x=>x.trim()))records.push(row);
        row=[];
        if(records.length>251)fail('size');
      }
    }else if(end)fail('csv');
    else if(c==='"'){if(v!=='')fail('csv');quoted=true}
    else v+=c;
  }
  if(quoted)fail('csv');
  const header=records.shift()||[];
  if(header.length!==spec.cols.length||spec.cols.some(([key],i)=>header[i].trim()!==key))fail('headers');
  if(!records.length||records.length>(spec.key===3?1:250))fail('size');
  return records;
}
function toCSV(rows){
  const quote=v=>{
    // The same escaping is used for imported and manually edited cells.
    let s=String(v??'').replace(/[\r\n]/g,' ');
    if(typeof v!=='number'&&/^[\s\u0000-\u001f\uFEFF]*[=+\-@]/u.test(s.normalize('NFKC')))s="'"+s;
    return '"'+s.replace(/"/g,'""')+'"';
  };
  return '\uFEFF'+rows.map(r=>r.map(quote).join(',')).join('\r\n')+'\r\n';
}
function example(spec){
  const data=spec.rows.map(row=>row.slice());
  switch(spec.key){
    case 0:data[0][3]=2;break;
    case 1:data[0][8]=500;break;
    case 2:data.forEach((r,i)=>r[1]='G'+(i+1));break;
    case 3:data[0][2]=0;break;
    case 4:data[0][3]=150;break;
    case 5:data[0][5]=0;break;
  }
  return data;
}
const api={limits,parse,evaluate,example,toCSV,fromCSV};
if(typeof module==='object'&&module.exports)module.exports=api;
else global.SphereAnalytics=api;
})(globalThis);
