/* Interactive worked examples. The page and downloads still work without JavaScript. */
(function mount(state){
'use strict';
const root=document.getElementById('analysis');
if(!root?.dataset.model||!window.SphereAnalytics)return;
const api=window.SphereAnalytics, spec=JSON.parse(root.dataset.model),t=spec.key;
const ar=document.documentElement.lang==='ar',L=(en,ab)=>ar?ab:en;
const el=id=>document.getElementById('mx-'+id),one=s=>root.querySelector(s);
const esc=v=>String(v??'').replace(/[&<>"']/g,k=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[k]));
const iso=v=>'<bdi>'+esc(v).replace(/([+−-]?[0-9][0-9,.]*%?(?: – [0-9]+[.,0-9]*)?)/g,'<bdi dir="ltr">$1</bdi>')+'</bdi>';
const dec=new Intl.NumberFormat('en-US',{maximumFractionDigits:2}),money=new Intl.NumberFormat('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});
const f=x=>x==null?'—':dec.format(Math.abs(x)<0.0000001?0:x);
const pc=x=>x==null?'—':f(x)+'%';
const unit=L('SAR','ريال'),sar=(x,d=false)=>x==null?'—':ar?(d?money.format(x):f(x))+' ريال':'SAR '+(d?money.format(x):f(x));
const plus=x=>(x>1e-8?'+':'')+f(x);
const label=[L('Leverage','قوة تفاوضية'),L('Strategic','استراتيجية'),L('Bottleneck','عنق زجاجة'),L('Routine','روتينية')];
const actions=[L('Compete on equal terms','نافس بشروط متكافئة'),L('Test a joint recovery plan','اختبر خطة تعافٍ مشتركة'),L('Secure a buffer or substitute','أمّن مخزونًا أو بديلًا'),L('Simplify repeat orders','بسّط الطلبات المتكرّرة')];
const statuses=[L('Meets target','حقّق الهدف'),L('Review','مراجعة'),L('Escalate','تصعيد')];
const yes=L('Yes','نعم'),no=L('No','لا'),blank=L('Unknown','غير معلوم');
const rowTitle=L('Row','صف'),totalTitle=L('Total','الإجمالي'),countTitle=L('Count','العدد'),shareTitle=L('Share','الحصة');
const allTitles=spec.cols.map(c=>c[1]);
const byIndex=(o,i)=>o.entries?.find(r=>r.i===i);
const isSingle=t===3,oneAtTime=t===1||t===5;
const changeLabel=one('#mx-change span');
const trial=changeLabel.dataset.original||changeLabel.textContent;
changeLabel.dataset.original=trial;
const copy=v=>JSON.parse(JSON.stringify(v));
const defaults=()=>Object.fromEntries(spec.settings.map(([k,,,x])=>[k,x]));
let data=copy(spec.rows),settings=defaults(),index=0,mode='demo',history=null,pin=null,valid=null,report=null,timer,queue=0;
let selectedQuadrant=null;
const currentMode=()=>({demo:L('Worked example','مثال محلول'),alternative:L('Test case','حالة بديلة'),own:L('Your entries','مدخلاتك'),file:L('Imported CSV','ملف مستورد')})[mode];
const errors={
 empty:L('Enter a value. Use 0 only when it is the actual value.','أدخل قيمة. استخدم الصفر فقط إذا كانت القيمة صفرًا فعلًا.'),
 label:L('Use up to 60 characters with at least one letter or number. Avoid control characters and formula prefixes.','استخدم حتى 60 محرفًا بينها حرف أو رقم. تجنّب محارف التحكّم ورموز الصيغ في البداية.'),
 targets:L('The A target must be lower than the A + B target.','يجب أن يكون حد A أقل من حد A وB معًا.'),
 limits:L('The X limit must be lower than the Y limit.','يجب أن يكون حد X أقل من حد Y.'),
 dupe:L('Use one row per unique name or code. Consolidate duplicates.','استخدم صفًا واحدًا لكل اسم أو رمز. اجمع الصفوف المكرّرة.'),
 orders:L('On-time complete orders cannot exceed orders due.','لا يمكن أن تتجاوز الطلبات الكاملة في الموعد عدد الطلبات المستحقة.'),
 lots:L('Accepted lots cannot exceed inspected lots.','لا يمكن أن تتجاوز الدفعات المقبولة عدد الدفعات المفحوصة.'),
 weights:L('Weights exceed 100%. Reduce one or more component weights.','مجموع الأوزان يتجاوز 100%. خفّض وزن بند أو أكثر.'),
 zero:L('Enter positive spend for at least one supplier.','أدخل إنفاقًا أكبر من صفر لمورّد واحد على الأقل.'),
 big:L('The total is too large for exact currency calculations. Use a smaller scope.','الإجمالي أكبر من حد الحساب النقدي الدقيق. استخدم نطاقًا أصغر.'),
 file:L('Choose a UTF-8 CSV file up to 500 KB.','اختر ملف CSV بترميز UTF-8 حتى 500 كيلوبايت.'),
 csv:L('Check the CSV quotes and separators.','راجع علامات الاقتباس والفواصل في الملف.'),
 headers:L('The column names or order do not match. Use the blank CSV above.','أسماء الأعمدة أو ترتيبها غير مطابق. استخدم نموذج CSV أعلاه.'),
 size:isSingle?L('Use exactly one data row.','استخدم صف بيانات واحدًا.'):L('Use 1 to 250 rows.','استخدم من صف واحد إلى 250 صفًا.'),
 cols:L('Check the column count.','راجع عدد الأعمدة.'),fields:L('Too many columns.','عدد الأعمدة أكبر من المطلوب.')
};
function errorText(err){
 const {i,j,code,more}=err;
 let message=errors[code]||errors.csv;
 if(more){
  const [lo,hi,d]=more;
  const suffix=d?L('Up to '+d+' decimal places. Use a decimal point.','حتى '+d+' منازل عشرية. استخدم النقطة أو الفاصل العشري العربي.'):L('Whole numbers only.','أعداد صحيحة فقط.');
  message=L('Use '+lo+' to '+hi+'. ','أدخل قيمة من '+lo+' إلى '+hi+'. ')+suffix;
 }
 return (i>=0?rowTitle+' '+(i+1)+' · '+(allTitles[j]||'')+' · ':more||['targets','limits','empty'].includes(code)?(spec.settings[j]?.[1]||'')+' · ':'')+message;
}
function button(text,attrs=''){return '<button type="button" '+attrs+'>'+text+'</button>'}
const del=i=>button('×','class="mx-delete" data-del="'+i+'" aria-label="'+L('Remove row ','حذف الصف ')+(i+1)+'"');
function field(i,j,explicit){
 const option=i===-1,[k,title,kind]=option?spec.settings[j]:spec.cols[j];
 const id='mx-c-'+(option?'s':i)+'-'+j;
 const v=(option?settings[k]:data[i][j])??'';
 const name=(!option&&!isSingle?rowTitle+' '+(i+1)+' · ':'')+title;
 const base='id="'+id+'" data-r="'+i+'" data-c="'+j+'" aria-label="'+esc(name)+'"';
 let content;
 if(kind==='flag'||kind==='score'||kind==='split'){
   const entries=kind==='flag'?[[1,yes],[0,no]]:[1,2,3,4,5].slice(kind==='split'?1:0).map(n=>[n,n]);
   content='<select '+base+'><option value=""'+(v===''?' selected':'')+'>—</option>'+entries.map(([id,term])=>'<option value="'+id+'"'+(String(id)===String(v)?' selected':'')+'>'+term+'</option>').join('')+'</select>';
 }else{
  const attr=kind==='label'?'dir="auto" maxlength="60"':'dir="ltr" maxlength="24" inputmode="'+(api.limits[kind][2]?'decimal':'numeric')+'"';
  content='<input '+base+' '+attr+' autocomplete="off" spellcheck="false" type="text" value="'+esc(v)+'">';
 }
 return '<label for="'+id+'"><span'+(explicit?'':' class="mx-vlabel"')+'>'+esc(title)+'</span>'+content+'</label>';
}
function renderInputs(){
 if(spec.settings.length)el('options').innerHTML=spec.settings.map((_,j)=>field(-1,j,true)).join('');
 const fields=el('fields');
 if(isSingle||oneAtTime){
  let head='';
  if(oneAtTime){
   const picker=data.map((r,i)=>'<option value="'+i+'"'+(i===index?' selected':'')+'>'+(i+1)+' · '+esc(r[0]||L('New row','صف جديد'))+'</option>').join('');
   head='<div class="mx-picker">'+button('‹','data-step="-1" aria-label="'+L('Previous row','الصف السابق')+'"')+'<select aria-label="'+L('Row to edit','الصف المطلوب تعديله')+'" id="mx-picker">'+picker+'</select>'+button('›','data-step="1" aria-label="'+L('Next row','الصف التالي')+'"')+del(index)+'</div>';
  }
  fields.innerHTML=head+'<div class="mx-formset mx-form-'+t+'">'+spec.cols.map((c,j)=>field(index,j,true)).join('')+'</div>';
 }else{
  fields.innerHTML='<div class="mx-rows mx-rows-'+t+'"><div class="mx-captions">'+allTitles.map(x=>'<span>'+esc(x)+'</span>').join('')+'</div>'+
   data.map((r,i)=>'<div class="mx-row" data-line="'+i+'">'+spec.cols.map((c,j)=>field(i,j,false)).join('')+del(i)+'</div>').join('')+'</div>';
 }
 if(!isSingle)el('add').disabled=data.length>=250;
 el('history').hidden=!history;
 el('mode').textContent=currentMode();
}
function bring(node,navigate=true){
 if(!node)return;
 node.focus({preventScroll:true});
 if(navigate)node.scrollIntoView({block:'center',behavior:'instant'});
}
function jump(i,j=0){
 if(i<0){el('options').parentElement.open=true}
 else if(oneAtTime&&index!==i){index=i;renderInputs();update(false)}
 bring(el('c-'+(i<0?'s':i)+'-'+j));
}
function replaceRows(rows,next,options=defaults(),remember=true){
 if(remember)history={data,settings,index,mode,pin};
 data=rows;index=0;settings=options;mode=next;if(remember)pin=null;selectedQuadrant=t===0?(mode==='alternative'?0:null):null;
 el('file-error').textContent='';
 renderInputs();update();
}
function speak(text){
 clearTimeout(timer);
 timer=setTimeout(()=>{el('speak').textContent=text},350);
}
function pretty(n){
 if(n===null||n===undefined)return '—';
 return typeof n==='number'?f(n):n;
}
function table(rows,name){
 const [head,...body]=rows;
 return '<div class="mx-scroll" tabindex="0" role="region" aria-label="'+esc(name)+'"><table><caption>'+esc(name)+'</caption><thead><tr>'+head.map(x=>'<th scope="col">'+esc(x)+'</th>').join('')+'</tr></thead><tbody>'+
 body.map(line=>'<tr>'+line.map((x,i)=>i?'<td>'+iso(pretty(x))+'</td>':'<th scope="row">'+iso(pretty(x))+'</th>').join('')+'</tr>').join('')+'</tbody></table></div>';
}
function headline(value,caption,other='',sub=''){
 return '<div class="mx-figure"><div><strong>'+iso(value)+'</strong><span>'+esc(caption)+'</span></div>'+(other!==''?'<div><b>'+iso(other)+'</b><span>'+esc(sub)+'</span></div>':'')+'</div>';
}
function bar(name,value,p,color=0,idx=null){
 const inner='<span>'+iso(name)+iso(value)+'</span><svg width="100%" height="8" preserveAspectRatio="none" aria-hidden="true"><rect width="100%" height="8" rx="4" fill="#ffffff29"/><rect rx="4" class="mx-fill-'+color+'" width="'+Math.min(100,Math.max(0,p))+'%" height="8"/></svg>';
 return idx===null?'<div class="mx-meter">'+inner+'</div>':button(inner,'class="mx-meter" data-edit="'+idx+'"');
}
function detail(title,msg){return '<div class="mx-annotation"><b>'+iso(title)+'</b> '+esc(msg)+'</div>'}
function wrapBars(html){return '<div class="mx-bars">'+html+'</div>'}
const frac=(x,y)=>y?100*x/y:0;
const plain=x=>x==null?'':Number(x.toFixed(6));
const colLabel=x=>x+' (%)';
function matrix(o){
 const metric=L('High supply risk','فئات مرتفعة المخاطر');
 const order=[0,1,3,2],risk=L('Supply risk','مخاطر التوريد'),impact=L('Impact','الأثر');
 let chart=headline(o.risky+' / '+o.entries.length,metric,sar(o.total),L('Annual spend','الإنفاق السنوي'));
 chart+='<div class="mx-matrix"><span class="mx-y"><b>↑</b><span>'+impact+'</span></span><div>';
 for(const k of order){
   const g=o.groups[k],r=g.items;
   const sample=r.slice(0,2).map(z=>iso(z.name)).join(' · ')+(r.length>2?' +'+(r.length-2):'');
   chart+=button('<span>'+label[k]+'<b>'+r.length+'</b></span><strong>'+iso(sar(g.value))+'</strong><small>'+(sample||'—')+'</small>','data-quadrant="'+k+'" aria-pressed="'+(selectedQuadrant===k)+'" class="mx-q mx-q'+k+'"');
 }
 chart+='</div><span class="mx-x">'+risk+' '+(ar?'←':'→')+'</span></div>';
 const q=selectedQuadrant??(mode==='alternative'?0:1);
 chart+=detail(label[q],actions[q]+'. '+L('Select a quadrant for its action.','اختر ربعًا لمعرفة الإجراء.'));
 const rows=[[allTitles[0],allTitles[1],colLabel(shareTitle),impact,risk,L('Category type','التصنيف'),L('Next step','الإجراء')],...o.entries.map(r=>[r.name,r.value,plain(frac(r.value,o.total)),r.impact,r.risk,label[r.q],actions[r.q]])];
 return {chart,metric,value:o.risky,rows,action:L('Review high-risk categories with operations before changing suppliers.','راجع الفئات مرتفعة المخاطر مع التشغيل قبل تغيير المورّدين.')};
}
function pareto(o){
 const list=o.entries.slice(0,10),size=list.length,dx=416/size,w=Math.min(59,dx*.55);
 let shapes='',points=[],dots='';
 list.forEach((r,i)=>{
   const x=18+(i+0.5)*dx,h=135*frac(r.value,list[0].value)/100,y=151-r.cum*1.35;
   shapes+='<rect class="mx-fill-'+(r.abc==='A'?0:r.abc==='B'?1:2)+'" x="'+(x-w/2)+'" y="'+(151-h)+'" rx="4" width="'+w+'" height="'+h+'"/>';
   points.push(x+','+y);
   dots+='<circle cx="'+x+'" cy="'+y+'" r="4.5" fill="#d5fa87" stroke="#072d40" stroke-width="1.5"/><text x="'+x+'" y="173" fill="#fff" text-anchor="middle" font-size="14">'+(r.abc||'–')+(r.xyz||'–')+'</text>';
 });
 const svg='<svg viewBox="0 0 462 182" class="mx-pareto" aria-hidden="true" direction="ltr"><path d="M9 16H444M9 83H444M9 151H444" stroke="#b6e6df" opacity=".22" stroke-dasharray="4 5"/>'+shapes+'<polyline class="mx-line" fill="none" stroke-width="3" stroke="#d5fa87" points="'+points.join(' ')+'"/>'+dots+'</svg>';
 const r=byIndex(o,index),metric=L('Critical outside A','أصناف حرجة خارج A');
 let chart=headline(sar(o.total),L('Consumption value','قيمة الاستهلاك'),o.exceptions,metric);
 chart+='<div class="mx-key"><span>A</span><span>B</span><span>C</span><span>'+L('Cumulative share','الحصة التراكمية')+'</span></div>'+svg;
 chart+=detail(r.name,' · '+(r.abc||'–')+(r.xyz||'–')+' · '+pc(r.share)+' · CV '+(r.cv===null?'—':pc(r.cv))+(r.critical?' · '+L('Critical','حرج'):''));
 if(size<o.entries.length)chart+='<small>'+L('Chart shows the top 10 by value.','يعرض الرسم أعلى 10 أصناف بالقيمة.')+'</small>';
 const rows=[[allTitles[0],L('Units','الكمية'),L('Value (SAR)','القيمة (ريال)'),colLabel(shareTitle),L('Cum. share (%)','تراكمي (%)'),'ABC','CV (%)','XYZ',L('Critical','حرج'),L('Check','المراجعة')],
 ...o.entries.map(r=>[r.name,r.units,r.value,plain(r.share),plain(r.cum),r.abc||'—',plain(r.cv),r.xyz||'—',r.critical?yes:no,!r.units?L('No demand','بلا طلب'):!r.value?L('Check zero price','راجع السعر الصفري'):r.critical&&r.abc!=='A'?L('Protect continuity','احمِ الاستمرارية'):r.xyz==='Z'?L('Check irregular use','راجع تذبذب الاستهلاك'):L('Monitor','متابعة')])];
 return {chart,metric,value:o.exceptions,rows,action:L('Always check critical items separately, even when value is low. Confirm the stockout impact and replenishment time.','راجع الأصناف الحرجة منفردة مهما انخفضت قيمتها. تحقّق من أثر النفاد ومدة إعادة التوريد.')};
}
function concentration(o){
 const metric=L('HHI by owner','المؤشر حسب المالك'),g=o.groups[0];
 const groups=new Map();o.groups.forEach((r,i)=>{groups.set(r.name.trim().normalize('NFKC').replace(/\s+/gu,' ').toLowerCase(),i)});
 const parts=items=>{
   let start=0;
   return items.map(r=>{
     const i=groups.get((r.owner||r.name).trim().normalize('NFKC').replace(/\s+/gu,' ').toLowerCase()),x=start;start+=r.share;
     return '<rect class="mx-fill-'+(i%5)+'" x="'+x+'%" y="3" width="'+r.share+'%" height="35" stroke="#092f40" stroke-width="2"/>'+(r.share>=14?'<text x="'+(x+r.share/2)+'%" y="25" fill="#082838" font-size="13" text-anchor="middle" font-weight="bold">'+f(r.share)+'%</text>':'');
   }).join('');
 };
 const band=(name,arr)=>'<div class="mx-band"><span>'+name+' · '+arr.length+'</span><svg direction="ltr" aria-hidden="true" width="100%" height="41">'+parts(arr)+'</svg></div>';
 let chart=headline(f(o.group),metric,f(o.legal),L('HHI by supplier','المؤشر حسب المورّد'));
 chart+=band(L('Suppliers','المورّدون'),o.entries.slice().sort((a,b)=>b.share-a.share))+band(L('Owners','المالكون'),o.groups);
 chart+=detail(g.name,' · '+pc(g.share)+' · '+sar(g.value)+' · '+L('Largest owner group','أكبر مجموعة مالكة'));
 const rows=[[allTitles[0],allTitles[1],allTitles[2],colLabel(shareTitle),L('HHI points','نقاط المؤشر')],...o.entries.map(r=>[r.name,r.owner,r.value,plain(r.share),plain(r.share**2)])];
 const second=[[allTitles[1],countTitle,allTitles[2],colLabel(shareTitle),L('HHI points','نقاط المؤشر')],...o.groups.map(r=>[r.name,r.count,r.value,plain(r.share),plain(r.share**2)])];
 return {chart,metric,value:o.group,rows,second,action:L('Change in HHI after grouping','التغير في المؤشر بعد التجميع')+' '+plus(o.group-o.legal)+' · '+L('Also check shared sites and routes.','تحقّق كذلك من المواقع والمسارات المشتركة.')};
}
function negotiate(o){
 const metric=L('Ceiling per unit','السقف للوحدة'),none=L('No feasible price','لا يوجد سعر ممكن');
 const sum=L('Alternative','البديل'),bid=L('Offer','العرض'),max=Math.max(o.offer,o.fallback)||1;
 const change=o.delta>0?L('Below alternative','أقل من البديل'):o.delta<0?L('Above alternative','أعلى من البديل'):L('Same total','التكلفة متساوية');
 const range=o.ceiling===null?none:o.floor===null?blank:o.gap<0?L('No overlap','لا يوجد تداخل'):o.gap===0?sar(o.ceiling,true):money.format(o.floor)+' – '+money.format(o.ceiling)+' '+unit;
 let chart=headline(o.ceiling==null?none:sar(o.ceiling,true),metric,sar(Math.abs(o.delta),true),change);
 chart+=wrapBars(bar(sum,sar(o.fallback),frac(o.fallback,max))+bar(bid,sar(o.offer),frac(o.offer,max),o.delta<0?2:1));
 chart+=detail('ZOPA',range);
 const rows=[[L('Measure','المؤشر'),unit],[sum,o.fallback],[bid,o.offer],[L('Alternative minus offer','البديل ناقص العرض'),o.delta],[metric,o.ceiling??none],[allTitles[5],o.floor??blank],[L('Possible range','النطاق المحتمل'),range]];
 const action=o.ceiling==null?L('Fees alone exceed the alternative. Revisit the fee structure.','تتجاوز الرسوم وحدها تكلفة البديل. راجع هيكل الرسوم.'):o.floor===null?L('You know your ceiling. The supplier minimum is unknown.','تعرف سقفك ولا تعرف الحد الأدنى للمورّد.'):o.gap<0?L('If the assumed minimum is correct, revisit scope or terms before bidding again.','إن صح الحد الأدنى المفترض، راجع النطاق أو الشروط قبل إعادة التفاوض.'):L('The assumed range is conditional on comparable delivery, quality and risk.','يشترط النطاق المفترض تكافؤ التسليم والجودة والمخاطر.');
 return {chart,metric,value:o.ceiling,rows,action};
}
function indices(o){
 const metric=L('Adjusted payment','الدفعة المعدّلة'),entryName=L('Contribution (pp)','المساهمة بالنقاط');
 const list=o.entries.slice().sort((a,b)=>Math.abs(b.pp)-Math.abs(a.pp)).slice(0,4);
 const max=Math.max(.01,...list.map(r=>Math.abs(r.pp)));
 let chart=headline(sar(o.newPrice),metric,plus(o.applied)+'%',L('Applied change','التغير المطبّق'));
 chart+=wrapBars(list.map(r=>bar(r.name,plus(r.pp)+' '+L('pp','نقطة'),Math.abs(r.pp)*100/max,r.pp<0?2:0,r.i)).join(''));
 chart+=detail(L('Before cap','قبل تطبيق الحد')+' '+plus(o.raw)+'%',L('Fixed share','الجزء الثابت')+' '+pc(o.fixed)+(list.length<o.entries.length?' · '+L('Top four shown','أكبر أربع مساهمات'):''));
 const rows=[[...allTitles,L('Change (%)','التغير (%)'),entryName],...o.entries.map(r=>[r.name,r.w,r.base,r.current,plain(r.change),plain(r.pp)])];
 const second=[[L('Measure','المؤشر'),L('Result','النتيجة')],[L('Fixed (%)','الثابت (%)'),plain(o.fixed)],[L('Uncapped (%)','قبل الحد (%)'),plain(o.raw)],[L('Applied (%)','المطبّق (%)'),plain(o.applied)],[L('Change (SAR)','الفرق (ريال)'),o.delta],[metric+' · '+unit,o.newPrice]];
 return {chart,metric,value:o.newPrice,rows,second,action:L('Payment change','تغيّر الدفعة')+' '+sar(o.delta,true)+' · '+(Math.abs(o.applied-o.raw)>1e-9?L('The cap changes the outcome. Document the contract limit.','يغيّر الحد نتيجة الحساب. وثّق الحد المتفق عليه.'):L('The limit has no effect at these values.','لا يؤثر الحد عند هذه القيم.'))};
}
function scorecard(o){
 const metric=L('Open critical breaches','مخالفات حرجة مفتوحة'),r=byIndex(o,index);
 let chart=headline(o.critical,metric,o.review,L('Other reviews','مراجعات أخرى'));
 const circles=[r.otif,r.quality].map((n,i)=>'<circle fill="none" stroke="#ffffff24" stroke-width="9" cx="79" cy="79" r="'+(69-i*15)+'"/><circle class="mx-loop mx-stroke-'+i+'" cx="79" cy="79" r="'+(69-i*15)+'" stroke-width="9" fill="none" pathLength="100" stroke-dasharray="'+n+' 100" stroke-linecap="round" transform="rotate(-90 79 79)"/>').join('');
 chart+='<div class="mx-ring"><div><svg viewBox="0 0 158 158" aria-hidden="true">'+circles+'</svg><strong>'+iso(pc(r.score))+'</strong></div><div><b>'+iso(r.name)+'</b><span>OTIF '+iso(pc(r.otif))+'</span><span>'+L('Quality','الجودة')+' '+iso(pc(r.quality))+'</span></div></div>';
 chart+=detail(statuses[r.status],r.critical?L('Verify the corrective action before closure.','تحقّق من الإجراء التصحيحي قبل الإغلاق.'):L('Review sample size and each KPI.','راجع حجم العينة وكل مؤشر.'));
 const rows=[[allTitles[0],allTitles[1],allTitles[3],'OTIF (%)',L('Quality (%)','الجودة (%)'),L('Score (%)','النتيجة (%)'),L('Critical','حرجة'),L('Action','الإجراء')],...o.entries.map(r=>[r.name,r.due,r.inspected,plain(r.otif),plain(r.quality),plain(r.score),r.critical?yes:no,statuses[r.status]])];
 return {chart,metric,value:o.critical,rows,action:L('Open breaches appear first. Check the sample sizes before comparing suppliers.','تظهر المخالفات المفتوحة أولًا. راجع حجم العينة قبل المقارنة بين المورّدين.')};
}
const renderers=[matrix,pareto,concentration,negotiate,indices,scorecard];
const caption=L('Analysis details','تفاصيل التحليل'),additional=t===2?L('By owner','حسب المالك'):L('Adjusted amounts','المبالغ المعدّلة');
const inputsLabel=L('Inputs','المدخلات');
function compare(){
 const btn=el('pin');
 if(!report)return;
 if(!pin){
  el('comparison').textContent='';
  btn.disabled=report.value===null;
  btn.textContent=L('Pin for comparison','ثبّت النتيجة للمقارنة');
 }else{
  btn.disabled=false;
  btn.textContent=L('Unpin','إلغاء التثبيت');
  const delta=report.value===null?'—':plus(report.value-pin.value);
  el('comparison').innerHTML='<small>'+esc(L('Pinned','المثبّت'))+' · '+esc(report.metric)+' '+iso(f(pin.value))+' · '+esc(L('Change','التغيّر'))+' '+iso(delta)+'</small>';
 }
}
function testInsight(){
 const changes=[
 L('Seals move from strategic to leverage. Risk falls from 5 to 2. The annual bill stays the same.','انتقلت حلقات الإحكام من الفئة الاستراتيجية إلى القوة التفاوضية. انخفضت المخاطر من 5 إلى 2 مع ثبات الإنفاق السنوي.'),
 L('Filters move from AX to AZ. One demand spike changes the forecast risk even though they remain in A.','تغيّر تصنيف المرشّحات من AX إلى AZ. رفعت قفزة الطلب مخاطر التنبؤ رغم بقاء الصنف في الفئة A.'),
 L('The same payments now produce an owner HHI of 2,750 instead of 4,750. Only the ownership assumption changed.','انخفض مؤشر المالك من 4,750 إلى 2,750 للمدفوعات نفسها. التغيير الوحيد هو افتراض استقلال المُلّاك.'),
 L('The ceiling falls from SAR 50.50 to SAR 46.50. The assumed supplier minimum is now above it.','انخفض السقف من 50.50 إلى 46.50 ريال للوحدة. الحد الأدنى المفترض للمورّد يتجاوز السقف الآن.'),
 L('The basket rises 24%. The 8% limit keeps SAR 160,000 out of this payment.','ارتفعت السلة 24%. خفّض حدّ 8% هذه الدفعة بمقدار 160 ألف ريال مقارنة بالزيادة الكاملة.'),
 L('The 98% score stays the same. Closing the confirmed breach changes the action for S1.','ظلّت الدرجة 98%. تغيّر الإجراء المطلوب للمورّد S1 بعد التحقق من إغلاق المخالفة.')
 ];
 return changes[t];
}
function update(announce=true){
 root.querySelectorAll('.mx-inline-error').forEach(x=>x.remove());
 root.querySelectorAll('[aria-invalid]').forEach(x=>{x.removeAttribute('aria-invalid');x.removeAttribute('aria-describedby')});
 el('error').textContent='';
 el('alternative').textContent=mode==='alternative'?testInsight():'';
 el('mode').textContent=currentMode();el('live').textContent=currentMode();
 const active=mode==='demo'||mode==='alternative';
 el('change').hidden=!active;
 one('#mx-change span').textContent=mode==='alternative'?L('Return to the original example','ارجع إلى المثال الأصلي'):trial;
 el('history').hidden=!history;
 el('save').disabled=false;
 let o;
 try{o=api.evaluate(spec,data,settings)}
 catch(err){
   if(!err.code)throw err;
   valid=null;report=null;
   const msg=errorText(err),i=err.i??0,j=err.j??0;
   const field=el('c-'+(i===-1?'s':i)+'-'+j);
   if(field){
     field.setAttribute('aria-invalid','true');field.setAttribute('aria-describedby','mx-msg');
     // On narrow screens the result card sits above the worksheet. Keep a
     // second visual hint with the row without doubling the spoken alert.
     const hint=document.createElement('p');
     hint.className='mx-inline-error';hint.setAttribute('aria-hidden','true');hint.textContent=msg;
     field.closest('.mx-row,.mx-formset,#mx-options').append(hint);
   }else{
     const jumpBack=document.createElement('button');
     jumpBack.type='button';jumpBack.className='mx-inline-error';
     jumpBack.dataset.fix=i;jumpBack.dataset.col=j;
     jumpBack.textContent=msg+' · '+L('Go to field','انتقل للحقل');
     el('fields').append(jumpBack);
   }
   el('output').innerHTML='';el('comparison').innerHTML='';
   el('error').innerHTML='<p id="mx-msg">'+esc(msg)+'</p>'+button(L('Go to field','انتقل للحقل'),'data-fix="'+i+'" data-col="'+j+'"');
   el('save').disabled=true;el('results').hidden=true;
   el('change').hidden=true;one('.mx-view .mx-resultbar').hidden=true;
   el('speak').textContent='';clearTimeout(timer);
   el('record').textContent='';el('table').textContent='';el('next').textContent='';
   one('.mx-print-inputs').textContent='';
   return;
 }
 valid=o;report=renderers[t](o);
 el('results').hidden=false;one('.mx-view .mx-resultbar').hidden=false;
 el('output').innerHTML=report.chart;
 compare();
 const assumptions=spec.settings.map(([k,label])=>label+' '+f(o.opt[k])).join(' · ');
 el('record').textContent=[currentMode(),assumptions,report.metric+' '+f(report.value)].filter(Boolean).join('   ·   ');
 el('table').innerHTML=table(report.rows,caption)+(report.second?table(report.second,additional):'');
 el('next').textContent=report.action;
 if(announce)speak(mode==='alternative'?testInsight():currentMode()+' · '+report.metric+' '+f(report.value));
}
function download(name,rows){
 const url=URL.createObjectURL(new Blob([api.toCSV(rows)],{type:'text/csv;charset=utf-8'}));
 const a=document.createElement('a');a.href=url;a.download=spec.slug+'-'+name+'.csv';
 document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),10000);
}
function edited(ev){
 const n=ev.target;
 if(n.dataset.r===undefined)return;
 queue++;
 const i=Number(n.dataset.r),j=Number(n.dataset.c);
 if(i===-1)settings[spec.settings[j][0]]=n.value;
 else data[i][j]=n.value;
 if(oneAtTime&&i>=0&&!j)el('picker').options[index].textContent=(index+1)+' · '+n.value;
 mode='own';
 update();
}
root.addEventListener('input',ev=>{if(ev.target.tagName==='INPUT')edited(ev)});
root.addEventListener('change',ev=>{
 if(ev.target.id==='mx-picker'){index=Number(ev.target.value);renderInputs();update();bring(el('picker'),false)}
 else if(ev.target.tagName==='SELECT')edited(ev);
});
root.addEventListener('click',ev=>{
 const b=ev.target.closest('button');
 if(!b||b.disabled)return;
 const values=b.dataset;
 if('fix' in values)return jump(+values.fix,+values.col);
 if('step' in values){
   index=(index+Number(values.step)+data.length)%data.length;renderInputs();update();
   return bring(one('[data-step="'+values.step+'"]'),false);
 }
 if('quadrant'in values){
   selectedQuadrant=+values.quadrant;
   el('output').querySelectorAll('[data-quadrant]').forEach(c=>c.setAttribute('aria-pressed',String(c===b)));
   const annotation=one('#mx-output .mx-annotation');annotation.innerHTML='<b>'+label[selectedQuadrant]+'</b> '+actions[selectedQuadrant];
   speak(annotation.textContent);return;
 }
 if('edit'in values)return jump(+values.edit);
 if('del' in values){
   queue++;const j=Number(values.del);
   history={data:copy(data),settings:copy(settings),index,mode,pin};
   data.splice(j,1);
   if(!data.length)data=[spec.cols.map(()=>'')];
   index=Math.min(j,data.length-1);mode='own';renderInputs();update();
   return jump(index);
 }
 switch(b.id){
  case 'mx-reset':queue++;replaceRows(copy(spec.rows),'demo');break;
  case 'mx-clear':queue++;replaceRows([spec.cols.map(()=>'')],'own');jump(0);break;
  case 'mx-change':{
   const next=mode==='demo';
   queue++;replaceRows(next?api.example(spec):copy(spec.rows),next?'alternative':'demo',defaults(),false);
   break;
  }
  case 'mx-undo':{
   if(!history)break;
   queue++;({data,settings,index,mode,pin}=history);history=null;renderInputs();update();bring(el('reset'),false);break;
  }
  case 'mx-add':queue++;if(data.length<250){
    data.push(spec.cols.map(()=>''));index=data.length-1;mode='own';renderInputs();update();jump(index);
   }break;
  case 'mx-import':el('files').hidden=!el('files').hidden;b.setAttribute('aria-expanded',String(!el('files').hidden));break;
  case 'mx-pin':pin=pin?null:{value:report.value,metric:report.metric};compare();speak(pin?el('comparison').textContent:L('Comparison removed','أُزيلت المقارنة'));break;
  case 'mx-save':if(valid)download('inputs',[spec.cols.map(c=>c[0]),...valid.rows]);break;
  case 'mx-export':if(valid){
   const lines=[['SS Sphere',document.querySelector('.mx h1').textContent,currentMode()],[L('Method','المنهج'),'https://ss-sphere.com'+location.pathname],[report.metric,plain(report.value)],...spec.settings.map(([k,label])=>[label,valid.opt[k]]),[],[caption],...report.rows];
   if(report.second)lines.push([],[additional],...report.second);
   lines.push([],[report.action],[],[inputsLabel],allTitles,...valid.rows);
   download(ar?'results-ar':'results-en',lines);
  }break;
  case 'mx-print':if(valid)window.print();break;
 }
});
el('upload').addEventListener('change',async ev=>{
 const file=ev.target.files?.[0];if(!file)return;
 const ticket=++queue;
 ev.target.value='';el('file-error').textContent='';
 try{
   if(file.size>512000)throw {code:'file'};
   const text=new TextDecoder('utf-8',{fatal:true}).decode(await file.arrayBuffer());
   if(ticket!==queue)return;
   const raw=api.fromCSV(spec,text);
   const imported=api.evaluate(spec,raw,settings);
   replaceRows(imported.rows,'file',copy(settings));
   el('files').hidden=true;el('import').setAttribute('aria-expanded','false');
   bring(el('import'),false);speak(L('Imported rows','الصفوف المستوردة')+' '+raw.length);
 }catch(err){
   if(ticket!==queue)return;
   el('file-error').textContent=errorText(typeof err.code==='string'?err:{code:'file'})+' '+L('Your previous entries are unchanged.','بقيت بياناتك السابقة كما هي.');
 }
});
window.addEventListener('beforeprint',()=>{one('.mx-print-inputs').innerHTML=valid?table([allTitles,...valid.rows],inputsLabel):''});
window.addEventListener('afterprint',()=>{one('.mx-print-inputs').textContent=''});
// Localize only the built-in example. Preserve uploaded codes, imperfect entries,
// selected rows, the undo snapshot and pins exactly as the visitor left them.
function localRows(view){
 return view.mode==='demo'?copy(spec.rows):view.mode==='alternative'?api.example(spec):view.data;
}
if(state){
 data=localRows(state);
 ({settings,mode,index,pin,selectedQuadrant,history}=state);
 if(history)history={...history,data:localRows(history)};
 if(one('.mx-assume'))one('.mx-assume').open=state.assume;
}
renderInputs();update(false);
one('.mx-panels').hidden=false;el('worksheet').hidden=true;
transferLanguage(root,'toolkit/'+spec.slug,()=>({
 data,settings,mode,index,pin,selectedQuadrant,history,assume:!!one('.mx-assume')?.open
}),mount);
})();
