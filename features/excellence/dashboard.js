(() => {
'use strict';
// @locale
function mount(initial){
const ux=document.querySelector('#ux'), ar=document.documentElement.lang==='ar', t=(en,arabic)=>ar?arabic:en;
const $=id=>ux.querySelector('#ux-'+id), icon=k=>$('symbols').querySelector('.ux-'+k).outerHTML;
const esc=x=>String(x).replace(/[&<>"']/g,k=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[k]));
const b=x=>'<bdi>'+esc(x)+'</bdi>', btn=(k,x,c='ux-link')=>'<button type="button" data-do="'+k+'" class="'+c+'">'+x+'</button>';
const lang=ar?'ar-SA-u-ca-gregory-nu-latn':'en-GB';
const formats=[0,1,2,3].map(d=>new Intl.NumberFormat('en-US',{minimumFractionDigits:d,maximumFractionDigits:d}));
const num=(n,d=0)=>formats[d].format(n);
const money=n=>n===null?'—':num(n/100,n%100?2:0), sar=t('SAR','ر.س'), cash=n=>n===null?'—':money(n)+' '+sar;
const pct=(n,d)=>d?num(n/d*100,1)+'%':'—', pad=x=>String(x).padStart(2,'0');
// Keep target checks in integer halalas, order counts or days. Do not let
// one-decimal display rounding disguise a near miss (or an overachievement).
function atTarget(n,d,target){
 const value=n/d,delta=n-target*d;
 if(!delta||Math.abs(delta)*20>d)return num(value,1);
 const close=num(value,3);
 return close===num(target,3)?(delta<0?'< ':'> ')+target:close;
}
function rate(n,d,target){
 return d?atTarget(n*100,d,target)+'%':'—';
}
// Like the import template and all monetary KPIs, use Latin digits in both
// languages. Arabic one, dual and counted forms differ even in short labels.
function orderCount(n,closed=false){
 if(!ar)return n+(closed?' closed':'')+(n===1?' order':' orders');
 if(!n)return closed?'لا توجد أوامر شراء مغلقة':'لا توجد أوامر';
 if(n===1)return closed?'أمر شراء مغلق واحد':'أمر واحد';
 if(n===2)return closed?'أمرا شراء مغلقان':'أمران';
 if(n%100>=3&&n%100<=10)return n+(closed?' أوامر شراء مغلقة':' أوامر');
 if(n%100>=11)return n+(closed?' أمر شراء مغلقًا':' أمرًا');
 return n+(closed?' أمر شراء مغلق':' أمر');
}
function supplierCount(n){
 if(!ar)return n+(n===1?' supplier':' suppliers');
 if(!n)return 'لا يوجد مورّدون';
 if(n===1)return 'مورّد واحد';
 if(n===2)return 'مورّدان';
 return n+(n%100>=3&&n%100<=10?' مورّدين':n%100>=11?' مورّدًا':' مورّد');
}
function dayCount(label){
 if(/^[<>] /.test(label))return t(label[0]+' ',label[0]==='<'?'أقل من ':'أكثر من ')+dayCount(label.slice(2));
 const n=Number(label.replace(/,/g,''));
 if(!ar)return label+(n===1?' day':' days');
 if(n===2)return 'يومان';
 if(n%100>=3&&n%100<=10&&Number.isInteger(n))return label+' أيام';
 return label+(n%100>=11||!Number.isInteger(n)?' يومًا':' يوم');
}
const fmt=new Intl.DateTimeFormat(lang,{month:'short',year:'numeric',timeZone:'UTC'});
const monthShort=new Intl.DateTimeFormat(lang,{month:'short',timeZone:'UTC'});
const month=m=>fmt.format(new Date(m+'-01T00:00:00Z'));
const header='order_id,requested,released,category,supplier,spend_sar,baseline_sar,contract,otif';
const catList=t(['Technology','Logistics','Facilities','Professional services','Operations'],['التقنية','الخدمات اللوجستية','المرافق','الخدمات المهنية','التشغيل']);
const amount=n=>Math.floor(n/100)+'.'+pad(n%100);
function sample(){
 const list=[header];
 for(let i=0;i<12;i++)for(let j=0;j<15;j++){
  const key=i*15+j, m=(i===0?'2025-12':'2026-'+pad(i)), d=1+(i*3+j*7)%12, c=j%5;
  const cost=[23500,18200,14650,11100,7500][c]*[90,98,85,116,104,113,78,101,108,94,125,117][i]+(key*41397)%474000;
  const base=key%13===0?'':amount(cost+Math.floor(cost*((key*31%21)-4)/100));
  list.push(['PO-'+(4100+key),m+'-'+pad(d),m+'-'+pad(d+(key%19===0?11:(key*7)%8)),catList[c],t('Supplier ','مورّد ')+String.fromCharCode(65+c*2+(j>9?1:0)),amount(cost),base,key%7===2?'N':'Y',key%17===0?'NA':key%11===1?'N':'Y'].join(','));
 }
 return list.join('\r\n');
}
function date(s){
 if(!/^20\d\d-\d\d-\d\d$/.test(s))return NaN;
 const v=Date.parse(s+'T00:00:00Z');
 return Number.isFinite(v)&&new Date(v).toISOString().slice(0,10)===s?v/86400000:NaN;
}
function cents(s){
 if(!/^\d{1,8}(\.\d{1,2})?$/.test(s))return 0;
 const [w,f='']=s.split('.'),n=Number(w)*100+Number(f.padEnd(2,'0'));
 return n<=1000000000?n:0;
}
// Single-line fields only. Parse quotes strictly and reject the full file on any bad row.
function cells(s,bad,width=0){
 const row=[];
 for(let i=0;i<=s.length;){
  let x='';
  if(s[i]==='"'){
   i++;let end=false;
   while(i<s.length){
    if(s[i]==='"'){i++;if(s[i]!=='"'){end=true;break}}
    x+=s[i++];
   }
   if(!end||i<s.length&&s[i]!==',')bad('CSV');
  }else{
   const j=s.indexOf(',',i);x=s.slice(i,j<0?s.length:j);i+=x.length;if(x.includes('"'))bad('CSV');
  }
  row.push(x.trim());i++;
  if(row.length>(width||20))bad('CSV');
 }
 if(width&&row.length!==width)bad('CSV');
 return row;
}
function parse(text){
 const lines=text.replace(/^\uFEFF/,'').replace(/\r\n?/g,'\n').replace(/\n+$/,'').split('\n');
 if(lines.length<2||lines.length>5001)throw Error(t('Supply 1–5,000 orders.','أدخل من 1 إلى 5000 أمر.'));
 const fail=()=>{throw Error(t('Use the template header exactly.','استخدم عناوين القالب كما هي.'))};
 const names=cells(lines.shift(),fail),columns=names.join(','),width=names.length;
 if(!(width===9&&columns===header||width===20&&columns===extended))fail();
 const ids=new Set(),agreements=new Map(),events=new Map();
 return lines.map((line,i)=>{
  const bad=field=>{throw Error(t('Check row ','تحقق من الصف ')+(i+2)+' · '+field)};
  const [id,req,rel,cat,sup,a,v,contract,otif,...raw]=cells(line,bad,width);
  for(const [key,x] of [['order_id',id],['category',cat],['supplier',sup]]){
   if(!labelOK(x))bad(key);
  }
  if(ids.has(id.toUpperCase()))bad('order_id');ids.add(id.toUpperCase());
  const days=date(rel)-date(req);
  if(!Number.isFinite(days)||days<0)bad('requested / released');
  const cost=cents(a),base=v?cents(v):null;
  if(!cost||base===0)bad('spend_sar / baseline_sar');
  if(!['Y','N'].includes(contract)||!['Y','N','NA'].includes(otif))bad('contract / otif');
  return {id,req,rel,cat,sup,cost,base,contract,otif,days,m:rel.slice(0,7),...parseExtras(raw,contract,cost,sup,agreements,events,bad)};
 });
}
function download(name,txt){
 const csv=name.endsWith('.csv');
 const a=document.createElement('a');
 a.href=URL.createObjectURL(new Blob(['\ufeff',txt],{type:(csv?'text/csv':'text/plain')+';charset=utf-8'}));
 a.download='SS-Sphere-'+name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),30000);
}
function rowsCSV(rows){
 const field=s=>'"'+String(s).replace(/"/g,'""')+'"';
 return [rows[0]?.full?extended:header,...rows.map(r=>[r.id,r.req,r.rel,r.cat,r.sup,amount(r.cost),r.base===null?'':amount(r.base),r.contract,r.otif,...(r.full?extraColumns(r):[])].map(field).join(','))].join('\r\n');
}
// @extended
const demo=sample(),fullDemo=demoFile(demo);
let all=parse(fullDemo),custom=false,view=[],goals=[90,95,5],queues=[],lines=[],active='all',page=0,query='',mode='cat';
const sum=(rows,f)=>rows.reduce((n,r)=>n+f(r),0), total=rows=>sum(rows,r=>r.cost);
const group=(rows,key)=>{
 const a=new Map();
 for(const r of rows)a.set(r[key],(a.get(r[key])||0)+r.cost);
 return [...a.entries()].sort((a,b)=>b[1]-a[1]);
};
const uniques=k=>[...new Set(all.map(r=>r[k]))].sort();
function options(id,vals,first){
 const s=$(id);s.replaceChildren();
 if(first)s.add(new Option(first,''));
 for(const v of vals)s.add(new Option(first?v:month(v),v));
}
// @analytics
function reset(){
 const periods=uniques('m');
 for(const s of ['from','to'])options(s,periods);
 $('to').value=periods.at(-1);
 options('category',uniques('cat'),t('All categories','كل الفئات'));
 options('supplier',uniques('sup'),t('All suppliers','كل المورّدين'));
 mode='cat';refresh();
}
function chart(data){
 const title=t('Spend by release month','الإنفاق حسب شهر الإصدار'), note=t('Select a month to filter','اختر شهرًا للتصفية');
 const groups=data.sort(([a],[b])=>a.localeCompare(b)), peak=Math.max(...groups.map(x=>x[1]));
 const tick=n=>n>=1e8?num(n/1e8,1)+'M':n>=1e5?num(n/1e5,1)+'k':money(n);
 const span=groups.map(([k,n])=>{
  const h=Math.max(.65,n/peak*122),label=month(k)+' · '+cash(n);
  const short=monthShort.format(new Date(k+'-01T00:00:00Z'));
  return '<button data-month="'+k+'" aria-label="'+short+' '+k.slice(2,4)+' · '+label+'" title="'+label+'"><svg width="38" height="128" viewBox="0 0 38 128" aria-hidden="true"><rect x="3" y="'+(127-h)+'" width="32" height="'+h+'" rx="4" fill="'+(n===peak?'#076e66':'#398d88')+'"/></svg><span>'+short+'</span><small> '+k.slice(2,4)+'</small></button>';
 }).join('');
 return '<div class="ux-panel"><div class="ux-row ux-between"><h2>'+title+'</h2><small>'+sar+'</small></div><div class="ux-flexchart"><div aria-hidden="true" class="ux-axis"><span>'+tick(peak)+'</span><span>'+tick(Math.round(peak/2))+'</span><span>0</span></div><div class="ux-over"><div class="ux-bars">'+span+'</div></div></div><div class="ux-row ux-between"><small id="ux-hint">'+note+'</small><details><summary>'+t('Data table','جدول البيانات')+'</summary><dl>'+groups.map(([m,n])=>'<div><dt>'+month(m)+'</dt><dd>'+b(cash(n))+'</dd></div>').join('')+'</dl></details></div></div>';
}
const hues=['#0a3154','#08776c','#cd8232','#5678b4','#8fcab9','#9679aa'];
function mix(){
 const items=group(view,mode), spend=total(view), top=items.slice(0,5);
 if(items.length>5)top.push([t('Other','أخرى'),sum(items.slice(5),x=>x[1])]);
 let progress=0;
 const arcs=top.map(([,n],i)=>{
  const ratio=n/spend*100, tag='<circle r="46" cx="55" cy="55" pathLength="100" stroke="'+hues[i]+'" stroke-dasharray="'+Math.max(0,ratio-(top.length>1?.65:0))+' 100" stroke-dashoffset="-'+progress+'"/>';
  progress+=ratio;return tag;
 }).join('');
 const key=top.map(([s,n],i)=>{
  const v='<svg aria-hidden="true" width="11" height="11"><circle r="5" cx="5.5" cy="5.5" fill="'+hues[i]+'"/></svg>'+b(s)+'<strong>'+pct(n,spend)+'</strong>';
  return i===5?'<div>'+v+'</div>':'<button data-part="'+i+'" title="'+esc(cash(n))+'">'+v+'</button>';
 }).join('');
 return '<div class="ux-row ux-between"><h2>'+t('Spend mix','توزيع الإنفاق')+'</h2><div class="ux-seg">'+['cat','sup'].map((k,i)=>'<button data-mode="'+k+'" aria-pressed="'+(k===mode)+'">'+(i?t('Suppliers','المورّدون'):t('Categories','الفئات'))+'</button>').join('')+'</div></div><div class="ux-mix"><div class="ux-ring" aria-hidden="true"><svg viewBox="0 0 110 110" fill="none" stroke-width="15"><g transform="rotate(-90 55 55)">'+arcs+'</g></svg><strong>'+items.length+'</strong></div><div class="ux-key">'+key+'</div></div>';
}

function refresh(){
 const from=$('from').value,to=$('to').value, cat=$('category').value,sup=$('supplier').value;
 view=all.filter(r=>r.m>=from&&r.m<=to&&(!cat||cat===r.cat)&&(!sup||sup===r.sup));
 const n=view.length, result=$('result');
 result.setAttribute('aria-busy','false');clearSlice();active='all';page=0;query='';
 $('report').disabled=!n;
 $('source').textContent=custom?t('Local CSV','ملف محلي'):t('Fictional data','بيانات افتراضية');
 $('demo').hidden=!custom;
 $('scope').textContent=orderCount(n,true)+t(' · SAR excluding VAT',' · ريال سعودي قبل الضريبة');
 lines=['SS Sphere  /  '+ux.querySelector('h1').textContent,$('source').textContent,$('scope').textContent,from+' — '+to,cat||t('All categories','كل الفئات'),sup||t('All suppliers','كل المورّدين'),''];
 if(!n){
  const msg=from>to?t('The start month must precede or match the end month.','يجب ألا يسبق شهر النهاية شهر البداية.'):t('No orders match these filters. Try another selection.','لا توجد أوامر مطابقة. جرّب خيارات أخرى.');
  result.innerHTML='<div class="ux-panel" role="alert">'+msg+' '+btn('reset',t('Reset filters','إعادة ضبط الفلاتر'))+'</div>';return;
 }
 const spend=total(view),covered=total(view.filter(r=>r.contract==='Y')),eligible=view.filter(r=>r.base!==null);
 const net=eligible.length?sum(eligible,r=>r.base-r.cost):null,assessed=view.filter(r=>r.otif!=='NA').length,ok=view.filter(r=>r.otif==='Y').length;
 const days=sum(view,r=>r.days), [main,share]=group(view,'sup')[0],vendors=group(view,'sup').length;
 const count=(v,d)=>v+t(' / ',' من ')+d;
 const minimum=goal=>t('Target ≥ ','الحد الأدنى ')+goal+'%';
 // The minimum increase in contracted spend at a fixed denominator, in whole halalas.
 const gap=Math.ceil((spend*goals[0]-covered*100)/100);
 const shortfall=gap>0?' · '+t('Shortfall ','الفجوة ')+cash(gap):'';
 const marks=[
 ['chart',t('Invoiced spend','الإنفاق المفوتر'),money(spend),sar+' · '+supplierCount(vendors)],
 ['price',t('Net variance','صافي الفرق'),money(net),sar+' · '+count(eligible.length,n)+' '+t('with baseline','بمرجع'),net===null?null:net>=0],
 ['contract',t('Contract coverage','التغطية التعاقدية'),rate(covered,spend,goals[0]),minimum(goals[0])+shortfall,covered*100>=spend*goals[0]],
 ['truck',t('On time in full','التسليم الكامل في الموعد'),rate(ok,assessed,goals[1]),count(ok,assessed)+' · '+minimum(goals[1]),assessed?ok*100>=goals[1]*assessed:null],
 ['clock',t('PO cycle','مدة إصدار الأمر'),dayCount(atTarget(days,n,goals[2])),t('Target ≤ ','الحد الأقصى ')+dayCount(String(goals[2])),days<=goals[2]*n]
 ];
 const kpis=marks.map(([symbol,name,value,note,good],i)=>{
  const state=good===undefined?'':good===null?t('No data','غير متاح'):i===1?(net===0?t('Even','متعادل'):good?t('Favourable','إيجابي'):t('Adverse','سلبي')):good?t('Met','محقق'):t('Review','للمراجعة');
  lines.push(name+'   '+value+'   '+note+'   '+state);
  return '<div class="ux-panel ux-kpi"><div class="ux-row ux-between">'+icon(symbol)+(state?'<small class="'+(good===false?'warn':'')+'">'+state+'</small>':'')+'</div><h2>'+name+'</h2><strong><bdi dir="'+(ar&&symbol==='clock'?'rtl':'ltr')+'">'+esc(value)+'</bdi></strong><span>'+esc(note)+'</span></div>';
 }).join('');
 queues=[
 ['coverage',t('Outside contract','خارج العقود'),r=>r.contract==='N'],
 ['delivery',t('Late or incomplete','تسليم متأخر أو ناقص'),r=>r.otif==='N'],
 ['value',t('Above reference cost','أعلى من التكلفة المرجعية'),r=>r.base!==null&&r.cost>r.base],
 ['cycle',t('Over cycle target','تجاوز مدة الإصدار'),r=>r.days>goals[2]],
 ['value',t('Missing reference','مرجع غير متوفر'),r=>r.base===null],
 ['delivery',t('Unassessed delivery','تسليم غير مُقيّم'),r=>r.otif==='NA']
 ].map(([key,name,f])=>{const rows=view.filter(f);return {key,name,rows,amount:total(rows)}}).filter(q=>q.rows.length).sort((a,b)=>b.amount-a.amount);
 const heading=t('Review priorities','أولويات المراجعة'),note=t('Ordered by affected spend. Orders may appear in more than one group.','مرتّبة حسب الإنفاق المتأثر. قد يتكرر الأمر في أكثر من مجموعة.');
 const leading=t('Largest supplier','أكبر مورّد')+' · '+main+' · '+pct(share,spend);
 lines.push('',t('Spend covered','الإنفاق المغطى')+'   '+cash(covered),leading,t('Variance is not validated savings.','الفرق ليس وفرًا معتمدًا.'),'',heading,note);
 const href=ux.querySelector('.ux-links a').getAttribute('href');
 const qhtml=queues.map(({key,name,rows,amount},i)=>{
  lines.push(name+'   '+cash(amount)+'   '+orderCount(rows.length));
  return '<div class="ux-queue"><strong>'+name+'</strong>'+b(cash(amount))+btn('q'+i,orderCount(rows.length))+'<a href="'+href+'#'+key+'">'+t('Review guide','دليل المراجعة')+icon('next')+'</a></div>';
 }).join('');
 for(const [k,title] of [['m',t('Month','الشهر')],['cat',t('Category','الفئة')],['sup',t('Supplier','المورّد')]]){
  lines.push('',title);
  for(const [name,amount] of group(view,k).sort((a,b)=>k==='m'?a[0].localeCompare(b[0]):b[1]-a[1]))lines.push(name+'   '+cash(amount)+'   '+pct(amount,spend));
 }
 lines.push('',t('Decision / Owner / Due date','القرار / المسؤول / الموعد'),'___________________________________');
 result.innerHTML='<div id="ux-kpis">'+kpis+'</div><div id="ux-charts">'+chart(group(view,'m'))+'<div class="ux-panel" id="ux-breakdown">'+mix()+'</div></div>'+
 '<div id="ux-inspect"></div><div class="ux-panel" id="ux-queuebox"><div class="ux-row ux-between"><h2>'+heading+'</h2><a href="'+href+'#resilience">'+b(leading)+icon('next')+'</a></div><p>'+note+'</p>'+(qhtml||t('No exceptions in these checks.','لا توجد استثناءات ضمن هذه الفحوص.'))+'</div>'+
 '<div class="ux-panel" id="ux-ledger"><div class="ux-row ux-between"><h2 tabindex="-1" id="ux-list-title"></h2>'+btn('clear',t('All filtered orders','كل الأوامر المطابقة'))+'</div><div class="ux-row ux-between"><input id="ux-find" type="search" autocomplete="off" placeholder="'+t('Find order ID','ابحث برقم الأمر')+'" aria-label="'+t('Find order ID','ابحث برقم الأمر')+'">'+btn('export',icon('down')+t('Export rows · CSV','تنزيل الصفوف · CSV'))+'</div><div id="ux-table"></div></div>';
 $('find').oninput=()=>{query=$('find').value.trim().toLowerCase();page=0;table()};
 for(const el of ux.querySelectorAll('[data-month]')){
  el.onmouseenter=el.onfocus=()=>$('hint').textContent=el.title;
  el.onmouseleave=el.onblur=()=>$('hint').textContent=t('Select a month to filter','اختر شهرًا للتصفية');
 }
 for(const a of ux.querySelectorAll('a[href*="excellence/"],a[href*="Library-"]')){
  a.target='_blank';a.rel='noopener';a.title=t('Opens a guide in a new tab','يفتح الدليل في علامة تبويب جديدة');
 }
 inspect();table();
}
function listed(){
 return (drill?drill.rows:active==='all'?view:queues[active].rows).filter(r=>r.id.toLowerCase().includes(query)).slice().sort((a,b)=>b.cost-a.cost);
}
function table(){
 const rows=listed(),start=page*10, n=rows.length;
 $('list-title').textContent=drill?drill.label:active==='all'?t('Order detail','تفاصيل الأوامر'):queues[active].name;
 const heads=t(['Order','Released','Category','Supplier','Spend','Baseline','Contract','OTIF','Days'],['الأمر','الإصدار','الفئة','المورّد','الإنفاق','المرجع','عقد','تسليم كامل في الموعد','الأيام']);
 const yn=x=>x==='Y'?t('Yes','نعم'):x==='N'?t('No','لا'):'—';
 const details=ledgerFields();
 heads.push(...details.map(d=>d[0]));
 const body=rows.slice(start,start+10).map(r=>'<tr>'+[r.id,r.rel,r.cat,r.sup,money(r.cost),money(r.base),yn(r.contract),yn(r.otif),r.days,...details.map(d=>d[1](r))].map(x=>'<td>'+b(x)+'</td>').join('')+'</tr>').join('');
 ux.querySelector('[data-do="export"]').disabled=!n;
 $('table').innerHTML=(n?'<div class="ux-over" tabindex="0" role="region" aria-labelledby="ux-list-title"><table><thead><tr>'+heads.map(h=>'<th scope="col">'+h+'</th>').join('')+'</tr></thead><tbody>'+body+'</tbody></table></div>':'')+
 '<div class="ux-row ux-between"><span role="status">'+(n?(start+1)+'–'+Math.min(n,start+10)+t(' / ',' من ')+n:t('No matches','لا توجد نتائج'))+'</span><div class="ux-row">'+(page>0?btn('back',t('Previous','السابق')):'')+(start+10<n?btn('next',t('Next','التالي')):'')+'</div></div>';
}
$('result').onclick=e=>{
 const button=e.target.closest('button');if(!button)return;
 if(button.closest('#ux-inspect')){handleInspect(button);return}
 const {do:k,mode:m,month:period,part}=button.dataset;
 if(m){mode=m;$('breakdown').innerHTML=mix();ux.querySelector('[data-mode="'+m+'"]').focus();return}
 if(period){$('from').value=$('to').value=period;refresh();$('from').focus();return}
 if(part!==undefined){const f=$(mode==='cat'?'category':'supplier');f.value=group(view,mode)[+part][0];refresh();f.focus();return}
 if(k==='reset'){reset();$('from').focus();return}
 if(k==='export'){download('orders.csv',rowsCSV(listed()));return}
 if(k==='next'||k==='back')page+=k==='next'?1:-1;
 else{drill=null;active=k==='clear'?'all':Number(k.slice(1));page=0;query=$('find').value=''}
 table();$('list-title').focus();$('ledger').scrollIntoView({block:'start'});
};
for(const [trigger,panel] of [['load','import'],['tune','goals']])$(trigger).onclick=()=>{
 $(panel).hidden=!$(panel).hidden;$(trigger).setAttribute('aria-expanded',!$(panel).hidden);
};
for(const id of ['from','to','category','supplier'])$(id).onchange=refresh;
$('reset').onclick=reset;
$('apply').onclick=()=>{
 const fields=['cover','otif','days'].map($);
 for(const f of fields)if(!f.value||!f.checkValidity()){
  $('confirm').textContent=t('Use 0–100% and 1–365 whole days. Targets unchanged.','أدخل 0–100٪ ومدة من 1 إلى 365 يومًا بأعداد صحيحة. لم تتغير الأهداف.');f.focus();return;
 }
 goals=fields.map(f=>Number(f.value));refresh();$('confirm').textContent=t('Targets applied.','تم تطبيق الأهداف.');
};
$('report').onclick=()=>download('brief-'+(ar?'AR':'EN')+'.txt',[...lines,...extraBrief].join('\r\n'));
$('full-example').onclick=()=>download('extended-example.csv',fullDemo);
$('full-blank').onclick=()=>download('extended-template.csv',extended+'\r\n');
$('example').onclick=()=>download('example.csv',demo);
$('blank').onclick=()=>download('template.csv',header+'\r\n');
let generation=0;
$('demo').onclick=()=>{generation++;all=parse(fullDemo);custom=false;$('error').textContent='';$('file').value='';reset();$('load').focus()};
$('file').onchange=async()=>{
 const f=$('file').files[0];if(!f)return;
 const current=++generation;$('file').value='';
 $('error').textContent='';
 try{
  if(f.size>2097152||!f.name.toLowerCase().endsWith('.csv'))throw Error(t('Choose a CSV up to 2 MiB.','اختر ملف CSV حتى 2 ميبيبايت.'));
  const data=await f.arrayBuffer();
  if(current!==generation)return;
  const next=parse(new TextDecoder('utf-8',{fatal:true}).decode(data));
  all=next;custom=true;reset();if(!$('import').hidden)$('load').click();$('load').focus();
 }catch(err){
  $('error').textContent=(err instanceof TypeError?t('Use UTF-8.','استخدم UTF-8.'):err.message)+' · '+t('Data unchanged.','لم تتغير البيانات.');
 }
};
startDashboards(initial);
}
mount();
})();
