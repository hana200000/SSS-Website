// Optional records are only generated for the explicitly labelled fictional sample.
const extended=header+',agreement_id,notice_by,owner,effort_hours,local_scope,eligible_sar,verified_local_sar,event_id,method,bidders,qualified';
const labelOK=x=>/^[\p{L}\p{N}][\p{L}\p{N}\p{M} &.,،()_/'"-]{0,79}$/u.test(x);
function demoFile(data){
 const rows=data.split('\r\n').slice(1);
 return [extended,...rows.map((line,i)=>{
   const fields=line.split(','),m=Math.floor(i/15),c=i%5,s=c*2+(i%15>9?1:0);
   const event=m*10+s,method=event%11===3?'DIRECT':event%8===5?'CALLOFF':event%4===0?'SELECTIVE':'OPEN';
   const compete=['OPEN','SELECTIVE'].includes(method);
   const count=compete&&event%13!==4?1+event*7%6:'';
   const cover=fields[7]==='Y'&&i%29!==2;
   const days=['2026-11-15','2026-12-08','2027-01-18','2027-03-06','2027-06-12','2027-09-01','2026-12-29','2027-02-14','','2027-07-30'];
   const scope=i%13===2?'NA':i%7===0?'N':'Y';
   const eligible=scope==='Y'?Math.round(cents(fields[5])*(50+i%51)/100):null;
   const contribution=eligible===null||i%11===0?null:Math.round(eligible*((i*13)%72)/100);
   const extra=[cover?'AG-'+pad(1+s):'',cover?days[s]:'',i%23===1?'':'B-'+pad((37*i+m)%7+1),
     i%31===1?'':(3.5+(i*7%19)+(i%4)*1.25).toFixed(2),scope,
     eligible===null?'':amount(eligible),contribution===null?'':amount(contribution),
     'EV-'+(300+event),method,count,count?Math.max(1,count-(event%3)):'' ];
   return line+','+extra.join(',');
 })].join('\r\n');
}
function parseExtras(raw,contract,cost,sup,agreements,events,bad){
 const empty={agreement:'',notice:'',owner:'',effort:null,scope:'NA',eligible:null,verified:null,event:'',method:'',bidders:null,qualified:null};
 if(!raw.length)return {full:false,...empty};
 const [agreement,notice,owner,hours,scopeRaw,eligibleRaw,verifiedRaw,event,method,biddersRaw,qualifiedRaw]=raw;
 const scope=scopeRaw||'NA';
 if(agreement&&!labelOK(agreement)||notice&&!agreement||contract!=='Y'&&agreement)bad('agreement_id');
 if(notice&&!Number.isFinite(date(notice)))bad('notice_by');
 const consistent=(map,key,signature,error)=>{
   if(!key)return;
   const alias=key.normalize('NFC').toUpperCase();
   const prior=map.get(alias);
   if(prior&&prior!==signature)bad(error);
   map.set(alias,signature);
 };
 consistent(agreements,agreement,[agreement,sup,notice].join('|'),'agreement_id / supplier / notice_by');
 if(owner&&!labelOK(owner))bad('owner');
 const zeroOrAmount=(s,name,max)=>{
   if(!s)return null;
   if(/^0{1,8}(\.0{1,2})?$/.test(s))return 0;
   const v=cents(s);
   if(!v||v>max)bad(name);
   return v;
 };
 const effort=zeroOrAmount(hours,'effort_hours',1000000);
 if(!['Y','N','NA'].includes(scope)||scope!=='Y'&&(eligibleRaw||verifiedRaw))bad('local_scope');
 const eligible=zeroOrAmount(eligibleRaw,'eligible_sar',cost);
 if(scope==='Y'&&!eligible)bad('eligible_sar');
 const verified=zeroOrAmount(verifiedRaw,'verified_local_sar',eligible);
 if(event&&!labelOK(event)||!event&&(method||biddersRaw||qualifiedRaw))bad('event_id');
 if(event&&!['OPEN','SELECTIVE','DIRECT','CALLOFF'].includes(method))bad('method');
 const count=s=>/^[1-9]\d{0,4}$/.test(s)&&+s<=10000;
 if((biddersRaw||qualifiedRaw)&&(!['OPEN','SELECTIVE'].includes(method)||!count(biddersRaw)||!count(qualifiedRaw)||+qualifiedRaw>+biddersRaw))bad('bidders / qualified');
 const bidders=biddersRaw?+biddersRaw:null,qualified=qualifiedRaw?+qualifiedRaw:null;
 consistent(events,event,[event,method,bidders,qualified].join('|'),'event_id / method / bidders / qualified');
 return {full:true,agreement,notice,owner,effort,scope,eligible,verified,event,method,bidders,qualified};
}
function extraColumns(r){
 const number=n=>n===null?'':amount(n);
 return [r.agreement,r.notice,r.owner,number(r.effort),r.scope,number(r.eligible),number(r.verified),r.event,r.method,r.bidders??'',r.qualified??''];
}
