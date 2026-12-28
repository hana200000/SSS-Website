/* One period, one currency. Reconcile credits before aggregating, never guess a parent. */
const SpendModel=(()=>{
 'use strict';
 const columns=['REF','SUPPLIER','GROUP','CATEGORY','COVER','SAR'];
 const statuses=['C','U','O','X'];
 const maxRows=2000,maxBytes=524288,maxEntry=10000000000000n,maxTotal=999999999999999n;
 const badChars=/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f-\u009f\u061c\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]/u;
 const digits=s=>s.replace(/[٠-٩۰-۹]/g,c=>String(c.charCodeAt(0)&15)).replace(/٫/g,'.').replace(/٬/g,',').replace(/−/g,'-');
 const minor=x=>(x<0n?'-':'')+String((x<0n?-x:x)/100n)+'.'+String((x<0n?-x:x)%100n).padStart(2,'0');
 function money(s){
   const m=/^(-?)(\d+|[1-9]\d{0,2}(?:,\d{3})+)(?:\.(\d{1,2}))?$/.exec(digits(s));
   if(!m||s.length>25)return null;
   const value=BigInt(m[2].replace(/,/g,''))*100n+BigInt((m[3]||'').padEnd(2,'0'));
   return value<=0n||value>maxEntry?null:(m[1]?-value:value);
 }
 function percent(s){
   if(typeof s!=='string'||s.length>12)return null;
   const m=/^(\d{1,3})(?:\.(\d{1,2}))?$/.exec(digits(s.trim()));
   if(!m)return null;
   const v=BigInt(m[1])*100n+BigInt((m[2]||'').padEnd(2,'0'));
   return v<=10000n?v:null;
 }
 // Single-line CSV with doubled quote escapes. Newlines within a cell are
 // invalid in every supported column, so each issue has a unique line number.
 function split(s,sep){
   let parts=[],token='',quoted=false,ended=false;
   for(let i=0;i<s.length;i++){
     const ch=s[i];
     if(quoted){
       if(ch!=='"')token+=ch;
       else if(s[i+1]==='"'){token+='"';i++;}
       else{quoted=false;ended=true;}
     }else if(ch===sep){
       parts.push(token);token='';ended=false;
       if(parts.length>columns.length)return null;
     }else if(ended)return null;
     else if(ch==='"'){if(token)return null;quoted=true;}
     else token+=ch;
   }
   if(quoted)return null;
   parts.push(token);
   return parts;
 }
 function row(values){
   if(!values||values.length!==6)return {code:'columns'};
   const result=[];
   for(let j=0;j<6;j++){
     const raw=values[j];
     if(typeof raw!=='string'||badChars.test(raw))return {code:'character',j};
     let x=raw.trim();
     if(j<=3){
       if(j===2&&x==='؟')x='?';
       // Shared spreadsheet exporter protects the standalone dash marker.
       if(j===2&&x==="'-")x='-';
       // Aliases are identifiers. Similar names, spelling variants and letter
       // case are never silently merged, even in Arabic.
       if(!(j===2&&(x==='?'||x==='-'))&&!/^[A-Zء-غف-ي][A-Z0-9ء-غف-ي٠-٩_-]{0,23}$/u.test(x))return {code:'alias',j};
     }else if(j===4){
       if(!statuses.includes(x))return {code:'status',j};
     }else{
       x=money(x);
       if(x===null)return {code:'money',j};
     }
     result.push(x);
   }
   const [id,supplier,parent,category,cover,sar]=result;
   return {id,supplier,parent,category,cover,sar};
 }
 const fields=r=>[r.id,r.supplier,r.parent,r.category,r.cover,minor(r.sar)];
 // A header is evidence of order only when every supported heading occurs once.
 // A short code is not evidence that it denotes a supplier rather than a category.
 const headings=[
   ['REF','رمز الصف'],['SUPPLIER','المورد','المورّد'],['GROUP','المجموعة الأم'],
   ['CATEGORY','الفئة'],['COVER','التغطية','إثبات التغطية'],['SAR','المبلغ بالريال','صافي المبلغ بالريال']
 ];
 const identity=columns.map((_,k)=>k);
 const sequence=p=>Array.isArray(p)&&p.length===columns.length&&identity.every(i=>p.includes(i));
 function readTable(raw){
   if(typeof raw!=='string'||raw.length>maxBytes||new TextEncoder().encode(raw).length>maxBytes)return {code:'size'};
   const text=raw.replace(/^\ufeff/,'');
   const lines=text.split(/\r\n?|\n/);
   if(lines.length>maxRows*2+2)return {code:'rows'};
   const header=lines.find(x=>x.trim()||badChars.test(x));
   if(!header)return {code:'empty'};
   const sep=['\t','|',';',','].find(x=>header.includes(x))||',';
   return {lines,header,sep};
 }
 function heading(parts){
   if(parts?.length!==6||parts.some(x=>badChars.test(x)))return null;
   const found=parts.map(v=>{
     const text=v.trim();
     const key=/^[a-zA-Z]+$/.test(text)?text.toUpperCase():text;
     return headings.findIndex(names=>names.includes(key));
   });
   if(!sequence(found))return null;
   return identity.map(i=>found.indexOf(i));
 }
 function columnPlan(raw){
   const data=readTable(raw);
   if(data.code)return null;
   const heads=split(data.header,data.sep), map=heading(heads);
   if(heads?.length!==6)return null;
   const samples=[];
   let first=true;
   for(const line of data.lines){
     if(!line.trim()&&!badChars.test(line))continue;
     if(first){first=false;if(map)continue;}
     const cells=split(line,data.sep);
     if(cells?.length!==6||cells.some(x=>badChars.test(x)))return null;
     const values=cells.map(x=>x.trim());
     // Preview only short, valid codes and amounts. Never display an arbitrary file header.
     if(values.some(x=>!(/^[A-Zء-غف-ي][A-Z0-9ء-غف-ي٠-٩_-]{0,23}$/u.test(x)||["'-",'-','?','؟'].includes(x)||money(x)!==null)))return null;
     samples.push(values);
     if(samples.length===2)break;
   }
   if(!samples.length)return null;
   return {named:!!map,heads:map?heads.map(x=>x.trim()):[],order:map||identity.slice(),samples,
      standard:!!map&&heads.every((v,j)=>v.trim()===columns[j])};
 }
 function parse(raw,order=null){
   const data=readTable(raw);
   if(data.code)return {errors:[{code:data.code}]};
   const {lines,sep}=data;
   if(order!==null&&!sequence(order))return {errors:[{code:'mapping'}]};
   let first=true;
   const seen=new Map(),parents=new Map(),net=new Map(),rows=[],errors=[];
   let gross=0n;
   for(let i=0;i<lines.length;i++){
     const line=lines[i];
     if(!line.trim()&&!badChars.test(line))continue;
     const parts=split(line,sep);
     if(first){
       first=false;
       const actual=heading(parts);
       if(actual){
         if(actual.some((v,j)=>v!==(order||identity)[j]))return {errors:[{code:'mapping',line:i+1}]};
         continue;
       }
     }
     if(rows.length+errors.length>=maxRows)return {errors:[{code:'rows'}]};
     const record=row(order&&parts?.length===6?order.map(j=>parts[j]):parts);
     record.line=i+1;
     if(record.code){errors.push(record);continue;}
     if(seen.has(record.id)){errors.push({line:i+1,code:'duplicate',other:seen.get(record.id)});continue;}
     seen.set(record.id,i+1);
     const was=parents.get(record.supplier);
     if(was&&was.parent!==record.parent){
       errors.push({line:i+1,code:'parent',other:was.line});continue;
     }
     if(!was)parents.set(record.supplier,record);
     const key=[record.category,record.supplier,record.cover].join('/');
     if(!net.has(key))net.set(key,{amount:0n,line:i+1});
     const entry=net.get(key);
     entry.amount+=record.sar;
     if(record.sar<0n)entry.line=i+1;
     else gross+=record.sar;
     rows.push(record);
   }
   if(!errors.length){
     if(!rows.length)errors.push({code:'empty'});
     if(gross>maxTotal)errors.push({code:'total'});
     for(const bucket of net.values())if(bucket.amount<0n)errors.push({code:'credit',line:bucket.line});
   }
   if(errors.length)return {errors};
   return {errors,rows,categories:[...new Set(rows.map(r=>r.category))].sort()};
 }
 const largestFirst=(a,b)=>a.value===b.value?(a.key<b.key?-1:a.key>b.key?1:0):a.value>b.value?-1:1;
 const sum=(values,key)=>values.reduce((a,r)=>a+r[key],0n);
 function rank(rows,combine){
   const map=new Map();
   for(const r of rows){
     if(r.cover==='X')continue;
     const joint=combine&&r.parent!=='?'&&r.parent!=='-';
     const name=joint?r.parent:r.supplier;
     const key=(joint?'G/':'S/')+name;
     if(!map.has(key))map.set(key,{key,name,joint,parts:new Map(),value:0n,open:0n,unverified:0n});
     const e=map.get(key);
     e.parts.set(r.supplier,(e.parts.get(r.supplier)||0n)+r.sar);
     e.value+=r.sar;
     if(r.cover==='O')e.open+=r.sar;
     if(r.cover==='U')e.unverified+=r.sar;
   }
   const entries=[...map.values()].filter(r=>r.value>0n).sort(largestFirst);
   const total=sum(entries,'value');
   let running=0n;
   let count=0;
   for(const e of entries){
     if(running*5n<total*4n)count++;
     running+=e.value;e.cumulative=running;
     e.suppliers=[...e.parts.keys()].filter(k=>e.parts.get(k)>0n).sort();
   }
   return {entries,count,first:entries[0]?.value||0n};
 }
 function analyze(data,target,category='',combine=true){
   if(data.errors?.length)return {errors:data.errors};
   const pct=percent(target);
   if(pct===null)return {errors:[{code:'target'}]};
   if(category&&!data.categories.includes(category))return {errors:[{code:'category'}]};
   const rows=category?data.rows.filter(r=>r.category===category):data.rows;
   const totals={C:0n,U:0n,O:0n,X:0n};
   let gross=0n,credits=0n,unmapped=0n;
   for(const r of rows){
     totals[r.cover]+=r.sar;
     if(r.sar>0n)gross+=r.sar;else credits-=r.sar;
     if(r.parent==='?'&&r.cover!=='X')unmapped+=r.sar;
   }
   const {C,U,O,X}=totals;
   const eligible=C+U+O,net=gross-credits;
   if(eligible+X!==net)throw Error('Unreconciled total');
   const suppliers=rank(rows,false);
   const groups=combine?rank(rows,true):suppliers;
   const need=(eligible*pct+9999n)/10000n;
   const gap=need>C?need-C:0n;
   const residual=gap>U?gap-U:0n;
   const state=!eligible?'na':!gap?'met':residual?'below':'review';
   return {errors:[],rows,totals,eligible,net,gross,credits,unmapped,suppliers,groups,need,gap,residual,state,pct,combine,category};
 }
 // Percentages are presented at two places. Only a true endpoint may be
 // labelled 0 or 100. Decisions use exact halalas, independent of display.
 function ratio(n,d){
   if(d===0n)return null;
   const v=(n*20000n+d)/(2n*d);
   if(v===0n&&n>0n)return '<0.01';
   if(v===10000n&&n<d)return '>99.99';
   return minor(v).replace(/\.00$/,'').replace(/(\.\d)0$/,'$1');
 }
 return Object.freeze({parse,columnPlan,analyze,row,fields,minor,ratio,percent,columns,statuses,maxRows,maxBytes});
})();
if(typeof module!=='undefined'&&module.exports)module.exports=SpendModel;
