// Each view uses the same filtered orders. Monetary and effort amounts are in
// hundredths. No details from the fictional example are attached to a user file.
const views=Array.from(ux.querySelectorAll('[data-view-link]')),names=views.map(a=>a.dataset.viewLink);
let section='procurement',drill=null,board=null,extraBrief=[],boardPage=0,sorting=null;
const prefix=ar?'/ar/':'/';
const limit=8,NA='—';
const namesOf={sup:t('Supplier','المورّد'),cat:t('Category','الفئة'),owner:t('Buyer','المشتري'),m:t('Release month','شهر الإصدار')};
const labelOf=(k,v)=>k==='m'?month(v):v||t('Unassigned','غير مسند');
const areaName=k=>views[names.indexOf(k)].textContent.trim();
const input=k=>$(k).value, get=k=>Number(input(k));
const filtered=['from','to','category','supplier'];
const prefs=['minimum','split','asof','notice','vgroup','lgroup','ambition','pgroup','team','capacity'];
const dimension=k=>namesOf[k]||t('Segment','المجموعة');
const values=(rows,k)=>rows.filter(r=>r[k]!==null);
const metric=(name,value,note='',ratio=null)=>({name,value,note,ratio});
const mark=(value,sort,ratio=null)=>({value:String(value),sort,ratio});
const moneyCell=n=>mark(money(n),n);
const countCell=n=>mark(n===null?NA:num(n),n);
const shareCell=(a,d)=>mark(pct(a,d),d?a/d:null,d?a/d:null);
const item=(title,rows,cells)=>({title,rows,cells});
const queue=(name,rows)=>({name,rows});
const avg=(n,d,k=1)=>d?num(n/d,k):NA;
const sumField=(rows,key)=>sum(rows,r=>r[key]);
const ratio=(n,d)=>d?n/d:null;
const sortedDays=rows=>rows.map(r=>r.days).sort((a,b)=>a-b);
const med=a=>a.length?(a[(a.length-1)>>1]+a[a.length>>1])/2:null;
const p90=a=>a[Math.ceil(a.length*.9)-1];
const short=n=>n===null?NA:num(n,n%1?1:0);
const num2=n=>n===null?NA:num(n,2);

const setList=(key,rows=view)=>{
 const data=new Map();
 for(const r of rows){const v=typeof key==='function'?key(r):r[key];if(!data.has(v))data.set(v,[]);data.get(v).push(r)}
 return [...data].map(([k,rows])=>({k,rows,sum:total(rows)})).sort((a,b)=>b.sum-a.sum);
};
const listFor=(key,rows=view)=>{
 const list=setList(key,rows);
 if(key==='m')list.sort((a,b)=>a.k.localeCompare(b.k));
 return list;
};
const spanMonths=()=>{
 const index=x=>Number(x.slice(0,4))*12+Number(x.slice(5));
 return index(input('to'))-index(input('from'))+1;
};
const coverage=rs=>total(rs.filter(r=>r.contract==='Y'));
const orderText=t('Orders','الأوامر'),costText=t('Spend · SAR','الإنفاق · ر.س'),shareText=t('Spend share','حصة الإنفاق');

function clearSlice(){
 drill=null;board=null;boardPage=0;extraBrief=[];sorting=null;
}
function cycleView(){
 const p=sortedDays(view),late=view.filter(r=>r.days>goals[2]),early=view.length-late.length,ts=spanMonths();
 const ranges=[[0,1],[2,3],[4,5],[6,10],[11,Infinity]];
 const data=ranges.map(([l,h])=>{
   const rows=view.filter(r=>r.days>=l&&r.days<=h);if(!rows.length)return null;
   return item(l+(h===Infinity?'+':'–'+h),rows,[countCell(rows.length),shareCell(rows.length,view.length),moneyCell(total(rows)),countCell(rows.filter(r=>r.days>goals[2]).length)]);
 }).filter(Boolean);
 return {
   title:t('Where do orders slow down?','أين تتأخر الأوامر؟'),
   action:t('Check the slowest requests for avoidable approval waits.','افحص أطول الطلبات بحثًا عن انتظار يمكن اختصاره في الاعتماد.'),
   path:'procurement-journey/#order',link:t('Review order release','راجع إصدار الأمر'),
   stats:[
     metric(t('Median days','وسيط الأيام'),short(med(p)),t('Request to release','من الطلب إلى الإصدار')),
     metric(t('90th percentile days','الأيام عند المئين 90'),num(p90(p)),t('Longest ','الأطول ')+num(p.at(-1))),
     metric(t('Orders within target','أوامر ضمن الهدف'),pct(early,view.length),num(early) + t(' / ',' من ') + num(view.length)+t(' · Maximum ',' · الحد الأقصى ')+dayCount(String(goals[2])),early/view.length),
     metric(t('Spend over cycle target','إنفاق تجاوزت مدته الهدف'),cash(total(late)),orderCount(late.length))],
   heads:[t('Calendar days','أيام تقويمية'),orderText,t('Share of orders','حصة الأوامر'),costText,t('Over target','تجاوز الهدف')],
   data,queues:[queue(t('Over cycle target','تجاوز مدة الإصدار'),late),queue(t('Same day','في اليوم نفسه'),view.filter(r=>!r.days))],
   note:t('The median averages the middle pair for an even count. P90 takes the order at the next whole rank at 90%. This cycle uses calendar days. Stage SLAs use their own working calendar.','الوسيط متوسط القيمتين الوسطيتين للعدد الزوجي. المئين 90 هو القيمة عند رتبة 90٪ مقرّبة للأعلى. تُقاس الدورة بالأيام التقويمية ولكل مرحلة تقويم عمل خاص.')+
   ' '+t('Months with orders in this selection','الأشهر التي تحتوي على أوامر في الاختيار')+' '+new Set(view.map(r=>r.m)).size + t(' / ',' من ') + ts+'.'
 };
}
function supplierView(){
 const groups=setList('sup'),spend=total(view),minimum=get('minimum');
 const assessed=view.filter(r=>r.otif!=='NA'),on=assessed.filter(r=>r.otif==='Y');
 const weak=[],few=[];
 const data=groups.map(({k,rows,sum})=>{
   const d=rows.filter(r=>r.otif!=='NA').length,n=rows.filter(r=>r.otif==='Y').length;
   const small=d<minimum,below=d&&100*n<goals[1]*d;
   if(small)few.push(...rows);else if(below)weak.push(...rows);
   return item(k,rows,[moneyCell(sum),shareCell(sum,spend),countCell(rows.length),countCell(d),
      mark(rate(n,d,goals[1]),ratio(n,d)),countCell(d-n),shareCell(coverage(rows),sum),
      mark(small?t('Small sample','عينة محدودة'):below?t('Review','للمراجعة'):t('Met','محقّق'),small?1:below?2:0)]);
 });
 return {
   title:t('Which suppliers need a review?','أيّ المورّدين يحتاج إلى مراجعة؟'),
   action:t('Separate delivery failures from missing assessments. Look at volume and the individual orders before discussing a corrective plan.','افصل التعثّر عن غياب التقييم. راجع الحجم والأوامر قبل الاتفاق على خطة تصحيح.'),
   path:'toolkit/supplier-scorecard/',link:t('Build a scorecard','أعدّ بطاقة تقييم'),
   stats:[
     metric(t('Active suppliers','المورّدون في العينة'),groups.length,orderCount(view.length)),
     metric(t('Largest supplier share','حصة أكبر مورّد'),pct(groups[0].sum,spend),groups[0].k,groups[0].sum/spend),
     metric(t('On time in full','تسليم كامل في الموعد'),rate(on.length,assessed.length,goals[1]),on.length + t(' / ',' من ') + assessed.length+t(' · Minimum ',' · الحد الأدنى ')+goals[1]+'%',ratio(on.length,assessed.length)),
     metric(t('Below delivery target','دون هدف التسليم'),new Set(weak.map(r=>r.sup)).size,t('Suppliers with ≥ ','مورّدون لديهم على الأقل ')+minimum+t(' assessed',' مُقيّمة'))],
   heads:[dimension('sup'),costText,shareText,orderText,t('Assessed','مُقيّمة'),'OTIF',t('Misses','إخفاقات'),t('Contracted','تغطية تعاقدية'),t('Status','الحالة')],
   data,queues:[queue(t('Late or incomplete','متأخرة أو ناقصة'),view.filter(r=>r.otif==='N')),queue(t('Unassessed','غير مقيّمة'),view.filter(r=>r.otif==='NA')),queue(t('Small samples','عيّنات محدودة'),few),queue(t('Below-target suppliers','مورّدون دون الهدف'),weak)],
   note:t('A supplier is flagged only with enough assessed orders. The minimum is a review rule, not a test of statistical significance. OTIF counts assessed orders equally. Spend share uses all orders.','تتطلب إشارة المراجعة عيّنة كافية. الحد الأدنى قاعدة للمراجعة ولا يثبت الدلالة الإحصائية. تتساوى أوزان الأوامر المقيّمة في التسليم، وتشمل حصة الإنفاق جميع الأوامر.')
 };
}
function spendView(){
 const split=input('split'),spend=total(view),suppliers=setList('sup'),segments=listFor(split);
 let running=0,number=0;
 for(const row of suppliers){if(running*5>=spend*4)break;running+=row.sum;number++}
 const hhi=sum(suppliers,r=>(r.sum/spend)**2)*10000;
 const months=setList('m').sort((a,b)=>b.k.localeCompare(a.k));
 const m=months[0],prior=new Date(input('to')+'-01T00:00:00Z');prior.setUTCMonth(prior.getUTCMonth()-1);
 const pair=m.k===input('to')&&months.length>1&&months[1].k===prior.toISOString().slice(0,7);
 const change=pair?(m.sum-months[1].sum)/months[1].sum:null;
 let cumul=0;
 const data=segments.map(({k,rows,sum})=>{
   cumul+=sum;
   return item(labelOf(split,k),rows,[moneyCell(sum),shareCell(sum,spend),mark(pct(cumul,spend),cumul),countCell(rows.length),
     moneyCell(Math.round(sum/rows.length)),countCell(new Set(rows.map(r=>r.sup)).size),shareCell(coverage(rows),sum)]);
 });
 return {
   title:t('Where is the spend concentrated?','أين يتركّز الإنفاق؟'),
   action:t('Review high-dependency categories with operations. For smaller suppliers, check the transaction cost before consolidating.','راجع الفئات الأعلى اعتمادًا مع التشغيل. افحص تكلفة المعاملات لدى صغار المورّدين قبل الدمج.'),
   path:'toolkit/supplier-concentration/',link:t('Test a supply disruption','اختبر انقطاع الإمداد'),
   stats:[
     metric(t('Invoiced spend','الإنفاق المفوتر'),cash(spend),orderCount(view.length)),
     metric(t('Suppliers for 80%','مورّدون لتغطية 80٪'),number + t(' / ',' من ') + suppliers.length,pct(running,spend)+t(' of spend',' من الإنفاق'),running/spend),
     metric(t('Supplier HHI','مؤشر تركّز المورّدين'),num(hhi),t('Within this selection','داخل هذا الاختيار')),
     metric(t('Last month change','تغيّر الشهر الأخير'),change===null?NA:(change>0?'+':'')+num(change*100,1)+'%',pair?month(m.k)+t(' vs ',' مقابل ')+month(months[1].k):t('Two consecutive months needed','يلزم شهران متتاليان'))],
   heads:[dimension(split),costText,shareText,split==='m'?t('Cumulative by date','تراكمي زمني'):t('Cumulative by spend rank','تراكمي حسب ترتيب الإنفاق'),orderText,t('Mean SAR','المتوسط بالريال'),t('Suppliers','المورّدون'),t('Contracted','تغطية تعاقدية')],
   data,queues:[queue(t('Top 80% group','مجموعة الـ80٪'),suppliers.slice(0,number).flatMap(x=>x.rows)),queue(t('Remaining suppliers','بقية المورّدين'),suppliers.slice(number).flatMap(x=>x.rows))],
   note:t('HHI is the sum of squared supplier spend shares times 10,000. This describes the selected purchase mix only. The smallest set reaching 80% includes the supplier that crosses the threshold. Cumulative shares keep their original rank or month. A month without orders cannot support a comparison.','المؤشر مجموع مربعات حصص إنفاق المورّدين مضروبًا في 10,000 ويصف مزيج المشتريات المختار فقط. تشمل أصغر مجموعة تبلغ 80٪ المورّد الذي تتجاوز به الحد. تبقى النسب التراكمية بحسب ترتيب الإنفاق الأصلي أو الشهر. لا تصحّ المقارنة بشهر بلا أوامر.')
 };
}
function competitionView(){
 const known=view.filter(r=>r.event),events=setList('event',known);
 const compete=events.filter(g=>['OPEN','SELECTIVE'].includes(g.rows[0].method));
 const assessed=compete.filter(g=>g.rows[0].bidders!==null);
 const single=assessed.filter(g=>g.rows[0].bidders===1),thin=assessed.filter(g=>g.rows[0].qualified===1);
 const direct=known.filter(r=>r.method==='DIRECT');
 const methodLabels={OPEN:t('Open','مفتوحة'),SELECTIVE:t('Selective','محدودة'),DIRECT:t('Direct','مباشر'),CALLOFF:t('Call-off','طلب بموجب اتفاقية')};
 const data=events.map(({k,rows,sum})=>{
   const {method,bidders,qualified}=rows[0];
   return item(k,rows,[mark(methodLabels[method],method),countCell(bidders),countCell(qualified),
     shareCell(qualified,bidders),countCell(rows.length),moneyCell(sum)]);
 });
 const amount=total(known);
 return {
   title:t('Was there a real choice?','هل توفّر خيار فعلي؟'),
   action:t('Compare the specification, response window and exclusion reasons for events with limited participation. A single response is a review signal.','راجع المواصفات ومدة التقديم وأسباب الاستبعاد عند محدودية المشاركة. ورود عرض واحد يستدعي المراجعة.'),
   path:'procurement-journey/#tender',link:t('Review the invitation process','راجع طرح المنافسة'),
   stats:[
     metric(t('Events identified','عمليات معرّفة'),events.length||NA,pct(amount,total(view))+t(' of spend linked',' من الإنفاق مرتبط'),amount/total(view)),
     metric(t('Single bidder','متنافس واحد'),pct(single.length,assessed.length),single.length + t(' / ',' من ') + assessed.length,ratio(single.length,assessed.length)),
     metric(t('One qualified bidder','مؤهّل واحد'),pct(thin.length,assessed.length),thin.length + t(' / ',' من ') + assessed.length,ratio(thin.length,assessed.length)),
     metric(t('Direct spend share','حصة الشراء المباشر'),pct(total(direct),amount),amount?cash(total(direct)):NA,ratio(total(direct),amount))],
   heads:[t('Event','العملية'),t('Method','الأسلوب'),t('Bidders','المتنافسون'),t('Qualified','المؤهّلون'),t('Qualification','نسبة التأهيل'),orderText,costText],
   data,queues:[queue(t('One bidder','متنافس واحد'),single.flatMap(g=>g.rows)),queue(t('One qualified','مؤهّل واحد'),thin.flatMap(g=>g.rows)),queue(t('Direct','مباشر'),direct),
      queue(t('Counts missing','غياب عدد المتنافسين'),compete.filter(g=>!g.rows[0].bidders).flatMap(g=>g.rows)),queue(t('Event missing','بلا مرجع للعملية'),view.filter(r=>!r.event))],
   note:t('Count each event ID once within the selection. Only open or selective awards with counts enter the two participation ratios. The same process may appear in both. Direct spend uses linked spend, including call-offs. These records exclude cancelled and unsuccessful tenders. Check the original file before drawing a conclusion.','تُحسب العملية مرة واحدة برمزها داخل النطاق. تشمل نسبتا المشاركة الترسيات المفتوحة أو المحدودة المتوفرة أعدادها، وقد تتداخلان. مقام حصة الشراء المباشر هو الإنفاق المرتبط بما فيه طلبات الاتفاقيات. لا تشمل السجلات المنافسات الملغاة أو التي لم تُرسَّ. راجع الملف الأصلي قبل الاستنتاج.')+
       ' '+t('Competitive events with counts','عمليات تنافسية بأعداد موثقة')+' '+assessed.length + t(' / ',' من ') + compete.length+'.'
 };
}
function contractView(){
 const dateOf=input('asof'),asof=date(dateOf),window=get('notice');
 const cost=total(view),covered=coverage(view),inside=view.filter(r=>r.contract==='Y'),outside=view.filter(r=>r.contract==='N');
 const records=inside.filter(r=>r.agreement),contracts=setList('agreement',records);
 const unlinked=inside.filter(r=>!r.agreement),missing=records.filter(r=>!r.notice);
 const due=[],past=[],data=[];
 let soon=0,elapsed=0;
 const statuses=[t('Passed','مضى الموعد'),t('In window','داخل المدة'),t('Later','لاحقًا'),t('Missing date','بلا تاريخ')];
 for(const {k,rows,sum} of contracts){
   const r=rows[0],days=r.notice?date(r.notice)-asof:null;
   const ix=days===null?3:days<0?0:days<=window?1:2;
   if(ix===1){soon++;due.push(...rows)}
   if(ix===0){elapsed++;past.push(...rows)}
   data.push(item(k,rows,[mark(r.sup,r.sup),mark(r.notice||NA,r.notice||null),countCell(days),mark(statuses[ix],ix),countCell(rows.length),moneyCell(sum)]));
 }
 const any=contracts.some(g=>g.rows[0].notice);
 const gap=Math.max(0,Math.ceil((cost*goals[0]-covered*100)/100));
 return {
   title:t('Which notice dates need action?','أيّ إشعارات العقود تستدعي إجراءً؟'),
   action:t('Confirm the signed notice terms, any notice already sent and the decision owner. Review uncovered purchases separately.','ثبّت شروط الإشعار الموقّعة وما أُرسل فعليًا وصاحب القرار. راجع الشراء خارج العقود على حدة.'),
   path:'procurement-journey/#exit',link:t('Plan renewal or exit','خطّط للتجديد أو الخروج'),
   stats:[
     metric(t('Spend covered','الإنفاق المغطّى'),rate(covered,cost,goals[0]),t('Gap to target ','فجوة الهدف ')+cash(gap),covered/cost),
     metric(t('Outside contract','خارج العقود'),cash(total(outside)),orderCount(outside.length)),
     metric(t('Notices in window','إشعارات ضمن المدة'),any?soon:NA,any?cash(total(due))+t(' linked spend',' إنفاق مرتبط'):t('No dates','لا تواريخ')),
     metric(t('Notice date passed','مضى موعد الإشعار'),any?elapsed:NA,dateOf+' · '+num(contracts.length)+t(' linked agreements',' عقد مرتبط'))],
   heads:[t('Agreement','العقد'),dimension('sup'),t('Notice by','آخر موعد'),t('Days left','الأيام الباقية'),t('Status','الحالة'),orderText,costText],
   data,queues:[queue(t('Due soon','قرب الموعد'),due),queue(t('Passed dates','مواعيد مضت'),past),queue(t('No notice date','بلا موعد'),missing),queue(t('Covered without ID','مغطّى بلا رمز'),unlinked),queue(t('Outside contract','خارج العقود'),outside)],
   note:t('Notice window includes the review date and the following ','تشمل المدة تاريخ المراجعة والأيام التالية وعددها ')+window+t(' calendar days. Amounts are historical invoices linked to agreements, not future commitments. A past date alone cannot establish a missed notice. Coverage comes from the contract flag.',' يومًا تقويميًا. المبالغ فواتير تاريخية مرتبطة بالعقود ولا تمثّل الالتزامات المستقبلية. مضيّ الموعد وحده لا يثبت فوات الإشعار. تُحتسب التغطية من حقل العقد.')+
     ' '+t('Covered spend linked to an ID','الإنفاق المغطّى المرتبط برمز')+' '+pct(total(records),covered)+'.'
 };
}
function valueView(){
 const key=input('vgroup'),calc=rows=>{
   const known=values(rows,'base'),pos=known.filter(r=>r.base>r.cost),neg=known.filter(r=>r.cost>r.base);
   const delta=rs=>sum(rs,r=>r.base-r.cost);
   const gross=known.length?delta(pos):null,loss=known.length?-delta(neg)||0:null;
   return {known,pos,neg,gross,loss,net:known.length?delta(known):null,base:known.length?sumField(known,'base'):null,ratio:ratio(total(known),total(rows))};
 };
 const r=calc(view);
 const data=listFor(key).map(({k,rows,sum})=>{
   const a=calc(rows);
   return item(labelOf(key,k),rows,[moneyCell(a.base),moneyCell(a.known.length?total(a.known):null),moneyCell(a.gross),moneyCell(a.loss),
     moneyCell(a.net),mark(pct(a.net,a.base),ratio(a.net,a.base)),shareCell(total(a.known),sum)]);
 });
 return {
   title:t('What changed against the reference?','ما الفرق عن التكلفة المرجعية؟'),
   action:t('Reconcile volume, scope and timing with Finance before recording realised savings.','طابق الكميات والنطاق والتوقيت مع المالية قبل تسجيل أي وفر محقّق.'),
   path:'savings/',link:t('Review the savings case','راجع حالة الوفر'),
   stats:[
      metric(t('Net variance','صافي الفرق'),cash(r.net),pct(r.net,r.base)+t(' of baseline',' من المرجع')),
      metric(t('Favourable amounts','فروق لصالح المشتري'),cash(r.gross),orderCount(r.pos.length)),
      metric(t('Adverse amounts','فروق لغير صالح المشتري'),cash(r.loss),orderCount(r.neg.length)),
      metric(t('Spend with baseline','إنفاق بمرجع'),pct(total(r.known),total(view)),r.known.length + t(' / ',' من ') + view.length,r.ratio)],
   heads:[dimension(key),t('Reference SAR','المرجع ر.س'),t('Matched spend SAR','المقارن ر.س'),t('Favourable SAR','إيجابي ر.س'),t('Adverse SAR','سلبي ر.س'),t('Net SAR','الصافي ر.س'),t('Net %','الصافي ٪'),t('Coverage','التغطية')],
   data,queues:[queue(t('Above reference','أعلى من المرجع'),r.neg),queue(t('Missing baseline','بلا مرجع'),view.filter(r=>r.base===null)),queue(t('Below reference','أقل من المرجع'),r.pos)],
   note:t('Net equals favourable amounts less adverse amounts. Divide net by the sum of matched reference costs for the percentage. Compare only like-for-like volumes. The unmatched amount stays outside all three variance totals.','الصافي يساوي الفروق الإيجابية مطروحًا منها السلبية. نسبته إلى مجموع التكاليف المرجعية المقارنة. قارن كميات متماثلة فقط، ويبقى الإنفاق بلا مرجع خارج الفروق الثلاثة.')+' '+t('Unmatched spend ','الإنفاق بلا مرجع ')+cash(total(view)-total(r.known))+'.'
 };
}
function localView(){
 const key=input('lgroup'),target=get('ambition');
 function calc(rows){
   const inside=rows.filter(r=>r.scope==='Y'),documented=values(inside,'verified'),excluded=rows.filter(r=>r.scope==='N');
   const eligible=sumField(inside,'eligible'),checked=sumField(documented,'eligible');
   const local=sumField(documented,'verified'),missing=eligible-checked;
   return {inside,excluded,eligible,checked,local,missing,documented};
 }
 const a=calc(view),unassigned=view.filter(r=>r.scope==='NA');
 const data=listFor(key).map(({k,rows,sum})=>{
   const {eligible,checked,local,missing}=calc(rows);
   return item(labelOf(key,k),rows,[moneyCell(sum),moneyCell(eligible||null),moneyCell(checked||null),moneyCell(checked?local:null),
     mark(rate(local,checked,target),ratio(local,checked),ratio(local,checked)),shareCell(checked,eligible),moneyCell(eligible?missing:null)]);
 });
 const lower=rate(a.local,a.eligible,target),upper=rate(a.local+a.missing,a.eligible,target);
 const relation=!a.eligible?t('Scope needed','حدّد النطاق'):a.local*100>=target*a.eligible?t('Supported by the minimum','يتحقق حتى عند الحد الأدنى'):
   (a.local+a.missing)*100<target*a.eligible?t('Above the maximum','يتجاوز الحد الأعلى'):t('Depends on missing evidence','يتوقّف على الإثبات الناقص');
 return {
   title:t('How much contribution is documented?','كم تبلغ المساهمة المحلية الموثّقة؟'),
   action:t('Obtain attributable amounts for the missing orders. Confirm the applicable measure with the authorised local content lead.','استكمل المبالغ المنسوبة للأوامر الناقصة. ثبّت المقياس الواجب مع مسؤول المحتوى المحلي المخوّل.'),
   path:'procurement-journey/#scope',link:t('Set evidence requirements','حدّد متطلبات الإثبات'),
   stats:[
     metric(t('Documented local share','نسبة المساهمة الموثّقة'),rate(a.local,a.checked,target),a.checked?money(a.local) + t(' / ',' من ') + money(a.checked)+' '+sar:t('Evidence needed','يلزم إثبات'),ratio(a.local,a.checked)),
     metric(t('Eligible amount evidenced','تغطية المبلغ المؤهل'),pct(a.checked,a.eligible),a.eligible?cash(a.checked) + t(' / ',' من ') + cash(a.eligible):NA,ratio(a.checked,a.eligible)),
     metric(t('In-scope range','النطاق المحتمل للمشمول'),a.eligible?lower+' – '+upper:NA,target+'% · '+relation),
     metric(t('Unclassified spend','إنفاق غير مصنّف'),cash(total(unassigned)),orderCount(unassigned.length))],
   heads:[dimension(key),costText,t('Eligible SAR','المؤهل ر.س'),t('Evidenced base SAR','أساس موثّق ر.س'),t('Local SAR','محلي ر.س'),t('Local share','الحصة المحلية'),t('Evidence','تغطية الإثبات'),t('Evidence gap SAR','فجوة الإثبات ر.س')],
   data,queues:[queue(t('Find evidence','استكمال الإثبات'),a.inside.filter(r=>r.verified===null)),queue(t('Classify scope','تصنيف النطاق'),unassigned),queue(t('Documented zero','صفر موثّق'),a.documented.filter(r=>r.verified===0)),queue(t('Excluded','مستبعد'),a.excluded)],
   note:t('This is a purchasing scenario only. It cannot establish a Saudi local content percentage, certificate or legal compliance. Divide attributable documented SAR by the eligible SAR on those same orders. Evidence coverage uses all known eligible SAR. The range allows 0% to 100% on missing evidence and excludes unclassified or out-of-scope amounts. Supplier location is never a substitute. The target is illustrative.','هذا سيناريو للشراء فقط ولا يثبت نسبة المحتوى المحلي السعودية أو الشهادة أو الامتثال. اقسم المبالغ المحلية الموثّقة على المؤهل للأوامر ذاتها. تُحتسب تغطية الإثبات من إجمالي المؤهل المعلوم. يسمح النطاق بمساهمة من صفر إلى 100٪ للمبالغ الناقصة الإثبات ويستبعد غير المصنّف وخارج النطاق. لا يُستعاض بموقع المورّد عن الدليل. الهدف افتراضي.'),
   source:['https://my.gov.sa/'+(ar?'ar':'en')+'/services/2159370',t('Saudi local content certificate','شهادة المحتوى المحلي السعودية')]
 };
}
function peopleView(){
 const key=input('pgroup'),periods=spanMonths(),hours=Math.round(get('capacity')*100),fte=Math.round(get('team')*100);
 const known=values(view,'effort'),allEffort=sumField(known,'effort'),months=listFor('m');
 const peaks=months.filter(g=>values(g.rows,'effort').length).map(g=>[g.k,sumField(values(g.rows,'effort'),'effort')]).sort((a,b)=>b[1]-a[1]);
 const cap=hours*fte/100,observed=known.length?allEffort/(periods*hours):null,peak=peaks[0];
 const data=listFor(key).map(({k,rows,sum})=>{
   const records=values(rows,'effort'),effort=records.length?sumField(records,'effort'):null;
   const equiv=effort===null?null:effort/(hours*(key==='m'?1:periods));
   const over=rows.filter(r=>r.days>goals[2]).length;
   return item(labelOf(key,k),rows,[countCell(rows.length),shareCell(records.length,rows.length),moneyCell(effort),mark(num2(equiv),equiv),
       mark(avg(effort,records.length*100,2),ratio(effort,records.length)),shareCell(over,rows.length),moneyCell(sum)]);
 });
 const above=months.filter(g=>sumField(values(g.rows,'effort'),'effort')>cap);
 return {
   title:t('How much capacity does the work use?','كم من الطاقة يستغرق هذا العمل؟'),
   action:t('Compare the busiest month with available capacity. Add planning, supplier development, projects and leave in the staffing model.','قارن الشهر الأعلى جهدًا بالطاقة المتاحة. أضف التخطيط وتطوير المورّدين والمشاريع والإجازات في نموذج القوى العاملة.'),
   path:'staffing/',link:t('Model staffing needs','قدّر احتياجات الفريق'),
   stats:[
    metric(t('Recorded hours','الساعات المسجّلة'),known.length?money(allEffort):NA,t('Tracked orders ','الأوامر المُقاسة ')+known.length + t(' / ',' من ') + view.length,known.length/view.length),
    metric(t('Monthly FTE equivalent','مكافئ الدوام الشهري'),num2(observed),num(periods)+t(' calendar months',' من الأشهر التقويمية')),
    metric(t('Recorded load','الحمل المسجّل'),known.length?pct(allEffort,periods*cap):NA,t('Available FTE ','دوام متاح ')+num2(fte/100),known.length?allEffort/(periods*cap):null),
    metric(t('Peak observed FTE','ذروة مكافئ الدوام'),peak?num2(peak[1]/hours):NA,peak?month(peak[0]):t('Hours needed','أدخل الساعات'))],
   heads:[dimension(key),orderText,t('Hours coverage','تغطية الساعات'),t('Hours','الساعات'),t('FTE equivalent','مكافئ التفرّغ'),t('Hours per tracked order','ساعات لكل أمر مقاس'),t('Slow orders','الأوامر البطيئة'),costText],
   data,queues:[queue(t('Effort missing','بلا ساعات'),view.filter(r=>r.effort===null)),queue(t('Unassigned','بلا مسؤول'),view.filter(r=>!r.owner)),queue(t('Above capacity months','أشهر تجاوز الطاقة'),above.flatMap(g=>g.rows))],
   note:t('FTE means full-time equivalent. Hours are attributed to the PO release month. Divide recorded hours by productive hours per FTE and calendar months selected, including gaps. Load divides that result by allocated FTE for this scope. Missing hours, absent months and ongoing work may understate demand. Avoid ranking individual productivity from these orders.','المكافئ هو دوام موظف متفرّغ. تُنسب الساعات إلى شهر إصدار الأمر. اقسم الساعات المسجّلة على ساعات الموظف الإنتاجية وعدد أشهر الفترة شاملة الفجوات. الحمل هو المكافئ مقسومًا على المتاح للنطاق. قد يقل التقدير بسبب غياب ساعات أو أشهر أو أعمال مستمرة. تجنّب ترتيب إنتاجية الأفراد من هذه الأوامر.')+
     ' '+t('Months represented ','أشهر ممثّلة ')+months.length + t(' / ',' من ') + periods+'.'
 };
}
function ledgerFields(){
 const missing=s=>s||NA,display=x=>x??NA;
 const cols={
   local:[[t('Scope','النطاق'),r=>r.scope],[t('Eligible SAR','المؤهل ر.س'),r=>money(r.eligible)],[t('Local SAR','محلي ر.س'),r=>money(r.verified)]],
   people:[[dimension('owner'),r=>missing(r.owner)],[t('Hours','الساعات'),r=>money(r.effort)]],
   contracts:[[t('Agreement','العقد'),r=>missing(r.agreement)],[t('Notice by','آخر موعد'),r=>missing(r.notice)]],
   competition:[[t('Event','العملية'),r=>missing(r.event)],[t('Method','الأسلوب'),r=>missing(r.method)],[t('Bidders','المتنافسون'),r=>display(r.bidders)],[t('Qualified','المؤهّلون'),r=>display(r.qualified)]],
   value:[[t('Net SAR','الصافي ر.س'),r=>money(r.base===null?null:r.base-r.cost)]],
   procurement:[[t('Requested','الطلب'),r=>r.req]]
 };
 return cols[section]||[];
}
function displayRows(){
 const rows=board.data.map((r,i)=>({...r,i}));
 if(!sorting)return rows;
 const [k,factor]=sorting,key=r=>k?r.cells[k-1].sort:r.title;
 const collator=new Intl.Collator(lang,{numeric:true});
 return rows.sort((x,y)=>{
   const a=key(x),b=key(y);
   if(a===null||b===null)return a===b?0:a===null?1:-1;
   return factor*(typeof a==='number'?a-b:collator.compare(a,b));
 });
}
function rowMatrix(){
 const result=sorting?displayRows():board.data;
 return [board.heads,...result.map(r=>[r.title,...r.cells.map(c=>c.value)])];
}
function bar(ratio){
 return ratio===null?'':'<progress aria-hidden="true" value="'+Math.min(1,Math.max(0,ratio))+'" max="1"></progress>';
}
function displayGrid(){
 const keys=sorting?displayRows():board.data,start=boardPage*limit;
 if(!keys.length){
   $('matrix').innerHTML='<p>'+t('No linked records in this selection. Check the extended template and filters.','لا توجد سجلات مرتبطة ضمن الاختيار. راجع النموذج الموسّع والفلاتر.')+'</p>';
   return;
 }
 const heads=board.heads.map((s,i)=>{
   const on=sorting?.[0]===i,dir=on&&sorting[1]===1?'ascending':'descending';
   return '<th scope="col"'+(on?' aria-sort="'+dir+'"':'')+'><button type="button" data-sort="'+i+'">'+esc(s)+' <span aria-hidden="true">'+(on?(dir==='ascending'?'↑':'↓'):'↕')+'</span></button></th>';
 }).join('');
 const body=keys.slice(start,start+limit).map(({i,title,cells},offset)=>
   '<tr><th scope="row"><button type="button" data-row="'+(i??(start+offset))+'">'+b(title)+icon('next')+'</button></th>'+
   cells.map(c=>'<td>'+b(c.value)+bar(c.ratio)+'</td>').join('')+'</tr>').join('');
 $('matrix').innerHTML='<div class="ux-over" tabindex="0" role="region" aria-labelledby="ux-matrix-title"><table><thead><tr>'+heads+'</tr></thead><tbody>'+body+'</tbody></table></div>'+
    '<div class="ux-row ux-between"><span role="status">'+(start+1)+'–'+Math.min(keys.length,start+limit) + t(' / ',' من ') + keys.length+'</span><div class="ux-row">'+
    (start?'<button type="button" data-shift="-1">'+t('Previous','السابق')+'</button>':'')+
    (start+limit<keys.length?'<button type="button" data-shift="1">'+t('Next','التالي')+'</button>':'')+'</div></div>';
}
function handleInspect(button){
 if(!board)return;
 const d=button.dataset;
 if(d.sort!==undefined){
   const n=Number(d.sort);sorting=[n,sorting?.[0]===n?-sorting[1]:n===0?1:-1];
   boardPage=0;displayGrid();ux.querySelector('[data-sort="'+n+'"]').focus();return;
 }
 if(d.shift){boardPage+=Number(d.shift);displayGrid();$('matrix-title').focus();return}
 if(button.id==='ux-board-file'){
   // Labels and group names come from validated identifiers or the static catalogue.
   const csvCell=s=>{
     let v=String(s);if(/^(\s*[=+@]|\s*-(?!\d))/.test(v))v="'"+v;
     if(/^-?\d{1,3}(,\d{3})+(\.\d+)?$/.test(v))v=v.replace(/,/g,'');
     return '"'+v.replace(/"/g,'""')+'"';
   };
   const rows=rowMatrix();
   download(section+'-'+(ar?'AR':'EN')+'.csv',rows.map((r,i)=>r.map((x,j)=>j===0?'"'+String(x).replace(/"/g,'""')+'"':csvCell(x)).join(',')).join('\r\n')+'\r\n');
   return;
 }

 if(d.plot!==undefined||d.queue!==undefined||d.row!==undefined){
   const entry=d.plot!==undefined?board.plot.marks[+d.plot]:d.row!==undefined?board.data[+d.row]:board.queues[+d.queue];
   drill={label:entry.title||entry.name||entry.label,rows:entry.rows};active='all';page=0;query=$('find').value='';
   table();$('list-title').focus();$('ledger').scrollIntoView({block:'start'});
 }
}
function inspect(){
 const node=$('inspect');if(!node)return;
 for(const el of ['kpis','charts','queuebox'])$(el).hidden=section!=='procurement';
 if(!optionsOK()){
   node.replaceChildren();return;
 }
 const build={procurement:cycleView,suppliers:supplierView,spend:spendView,competition:competitionView,contracts:contractView,value:valueView,local:localView,people:peopleView};
 board=build[section]();
 board.plot=comparison();
 const a=board,mode=areaName(section),full=['local','people','contracts','competition'].includes(section);
 const need=full&&!all[0].full;
 const alerts=need?t('This nine-column file has no extended fields. Use the extended template for this view.','هذا الملف من تسعة أعمدة ولا يشمل الحقول الإضافية. استخدم النموذج الموسّع لهذه اللوحة.'):'';
 const notesTitle=t('Method and limits','المنهج والحدود');
 const heading=t('Select a row to inspect the orders','اختر صفًا لمراجعة أوامره');
 const inspectLabel=t('Inspect matching orders','راجع الأوامر المطابقة');
 const stats=a.stats.map(({name,value,note,ratio})=>'<div><span>'+esc(name)+'</span><strong>'+b(value)+'</strong>'+bar(ratio)+'<small>'+b(note)+'</small></div>').join('');
 const queues=a.queues.map(({name,rows},i)=>!rows.length?'':'<button type="button" data-queue="'+i+'">'+esc(name)+' <bdi>'+orderCount(rows.length)+'</bdi></button>').join('');
 const sources=a.source?' <a href="'+a.source[0]+'" rel="noopener" target="_blank">'+esc(a.source[1])+icon('next')+'</a>':'';
 const scopeText=Array.from($('options').querySelectorAll('[data-options]:not([hidden]) label')).map(l=>{
   const field=l.querySelector('input,select');return l.firstChild.textContent+' '+(field.selectedOptions?field.selectedOptions[0].textContent:field.value);
 });
 extraBrief=['',mode,a.title,...scopeText,alerts,...a.stats.map(s=>s.name+'   '+s.value+'   '+s.note),'',a.action,a.note,...(a.plot?['',a.plot.heading,a.plot.caption,...a.plot.marks.map(m=>[m.label,m.value,m.hint].join('   '))]:[]),
   ...a.queues.filter(q=>q.rows.length).map(q=>q.name+'  '+orderCount(q.rows.length)+'  '+cash(total(q.rows))),
   'https://ss-sphere.com'+prefix+a.path,'',...rowMatrix().map(r=>r.join('   '))];
 node.innerHTML='<section class="ux-panel ux-analysis" aria-labelledby="ux-board-title"><div class="ux-row ux-between"><div>'+
    '<span class="ux-cap">'+esc(mode)+'</span><h2 tabindex="-1" id="ux-board-title">'+esc(a.title)+'</h2></div>'+
    '<a href="'+prefix+a.path+'" target="_blank" rel="noopener">'+esc(a.link)+icon('next')+'</a></div>'+
    (need?'<p class="ux-notice">'+alerts+' <button type="button" class="ux-link" id="ux-get-template">'+t('Get template','تنزيل النموذج')+icon('down')+'</button></p>':'')+
    '<div class="ux-figures">'+stats+'</div>'+
    renderPlot(board.plot)+'<div class="ux-context"><p>'+esc(a.action)+'</p>'+(section==='local'?'<p>'+esc(a.note)+sources+'</p>':
      '<details><summary>'+notesTitle+'</summary><p>'+esc(a.note)+sources+'</p></details>')+'</div>'+
    (queues?'<div class="ux-row ux-scan" role="group" aria-label="'+inspectLabel+'">'+queues+'</div>':'')+
    '<div class="ux-row ux-between"><h3 tabindex="-1" id="ux-matrix-title">'+heading+'</h3>'+
    (a.data.length?'<button type="button" class="ux-link" id="ux-board-file">'+icon('down')+t('All groups · CSV','جميع المجموعات · CSV')+'</button>':'')+
    '</div><div id="ux-matrix"></div></section>';
 if($('get-template'))$('get-template').onclick=()=>$('full-blank').click();
 displayGrid();
}
function controls(){
 for(const link of views){
   if(link.dataset.viewLink===section)link.setAttribute('aria-current','page');
   else link.removeAttribute('aria-current');
 }
 const matches=$('options').querySelector('[data-options="'+section+'"]');
 $('options').hidden=!matches;
 for(const node of $('options').querySelectorAll('[data-options]'))node.hidden=node!==matches;
 optionsOK();
}
function optionsOK(){
 const invalid=Array.from($('options').querySelectorAll('[data-options]:not([hidden]) input')).filter(f=>!f.value||!f.checkValidity());
 for(const f of $('options').querySelectorAll('input')){if(invalid.includes(f))f.setAttribute('aria-invalid','true');else f.removeAttribute('aria-invalid')}
 const field=invalid[0];
 $('option-error').textContent=field?t('Check ','تحقّق من ')+field.parentNode.firstChild.textContent+' · '+field.min+' – '+field.max:'';
 $('report').disabled=!!field||!view.length;
 return !invalid.length;
}
function setSection(next,update=true){
 if(!names.includes(next))return;
 section=next;controls();
 if($('inspect')){
   clearSlice();active='all';page=0;query='';$('find').value='';
   inspect();table();
 }else refresh();
 if(update&&location.hash!=='#'+section)history.replaceState(null,'','#'+section);
}
function startDashboards(state){
 function take(){
   const map={};
   for(const k of [...prefs,...filtered,'cover','otif','days'])map[k]=input(k);
   return {section,all:custom?all:null,goals,mode,map,cat:$('category').selectedIndex,sup:$('supplier').selectedIndex,
     active:active==='all'?null:queues[active].name,activeIndex:active,page,query,
     slice:drill?.rows.map(r=>r.id),boardPage,sorting,optionsOpen:!$('goals').hidden,importOpen:!$('import').hidden};
 }
 for(const a of views)a.addEventListener('click',e=>{
   if(e.button||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
   e.preventDefault();setSection(a.dataset.viewLink);
   if(window.innerWidth<=760&&$('board-title')){
     const anchor=section==='procurement'?$('kpis'):$('options').hidden?$('inspect'):$('options');
     anchor.scrollIntoView({block:'start'});
   }
 });
 window.addEventListener('hashchange',()=>setSection(location.hash.slice(1)||'procurement',false));
 for(const k of prefs){
   const f=$(k);
   f.addEventListener('change',()=>{
     if($('inspect')){clearSlice();page=0;query='';active='all';$('find').value='';inspect();table()}
     else optionsOK();
   });
 }
 $('asof').value=new Intl.DateTimeFormat('sv-SE',{timeZone:'Asia/Riyadh',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
 const id=location.hash.slice(1);
 section=state?.section||(names.includes(id)?id:'procurement');
 if(state){
   if(state.all){all=state.all;custom=true}
   goals=state.goals;
   for(const k of [...prefs,'cover','otif','days'])$(k).value=state.map[k];
 }
 controls();reset();
 if(state){
   mode=state.mode;
   for(const k of filtered)$(k).value=state.map[k];
   if(!custom){
     // Translate sample labels by matching the original record, never by alphabetical rank.
     const old=ar?['Technology','Logistics','Facilities','Professional services','Operations']:['التقنية','الخدمات اللوجستية','المرافق','الخدمات المهنية','التشغيل'];
     const c=old.indexOf(state.map.category);$('category').value=c===-1?'':catList[c];
     $('supplier').value=state.map.supplier?t('Supplier ','مورّد ')+state.map.supplier.slice(-1):'';
   }
   refresh();
   if(state.optionsOpen)$('tune').click();
   if(state.importOpen)$('load').click();
   if($('inspect')&&board){
     sorting=state.sorting;boardPage=state.boardPage;displayGrid();
     if(state.slice){
       const ids=new Set(state.slice),same=g=>g.rows.length===ids.size&&g.rows.every(r=>ids.has(r.id));
       const prev=[...board.queues,...board.data,...(board.plot?.marks||[])].find(same);
       if(prev)drill={label:prev.title||prev.name||prev.label,rows:prev.rows};
     }
     if(state.active&&queues[state.activeIndex])active=state.activeIndex;
     query=state.query;$('find').value=query;page=state.page;table();
   }
   history.replaceState(null,'','#'+section);
 }
 transferLanguage(ux,'dashboard',take,mount,{anchor:'#ux-views',heading:'#ux h1',scripts:['tools','harbor','dashboard','world'],navigation:[0,1,3]});
}
