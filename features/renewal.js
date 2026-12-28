(window.SSLanguage?.init || (fn=>fn({paired:false})))(lifetime=>{
 const root=document.getElementById('renewal');
 if(!root)return;
 const ar=document.documentElement.lang==='ar',t=(en,ara)=>ar?ara:en;
 const get=k=>root.querySelector('#rn-'+k);
 const set=(k,value)=>{if(get(k).textContent!==value)get(k).textContent=value;};
 const inputs=[...root.querySelectorAll('input')];
 const locale=ar?'ar-SA-u-ca-gregory-nu-arab':'en-GB';
 const num=new Intl.NumberFormat(locale);
 const n=value=>num.format(value);
 const date=new Intl.DateTimeFormat(locale,{day:'numeric',month:'short',year:'numeric',timeZone:'UTC',calendar:'gregory'});
 const when=iso=>date.format(new Date(iso+'T00:00:00Z'));
 const money=value=>{
   const mag=value<0n?-value:value;
   const dec=mag%100n?new Intl.NumberFormat(locale,{minimumIntegerDigits:2}).format(mag%100n):'';
   const shown=n(mag/100n)+(dec?t('.','٫')+dec:'');
   return t('SAR '+shown,shown+' ريال');
 };
 const sample=()=>inputs.every(e=>e.value===e.defaultValue);
 const mode=()=>sample()?t('Fictional example','مثال افتراضي'):t('Your scenario','السيناريو الذي أدخلته');
 const current=()=>Object.fromEntries(inputs.map(e=>[e.id.slice(3),e.validity.badInput?'!':e.value]));
 const go=e=>{e.focus({preventScroll:true});e.scrollIntoView({block:'center',behavior:'instant'});};
 const problem={
   date:t('Enter a Gregorian date such as 2028-01-31.','أدخل تاريخًا ميلاديًا صحيحًا مثل 2028-01-31.'),
   days:t('Use a whole number from 0 to 3,650.','أدخل عددًا صحيحًا من صفر إلى ٣٬٦٥٠.'),
   price:t('Enter a positive amount up to SAR 100 billion with at most two decimals.','أدخل مبلغًا موجبًا حتى ١٠٠ مليار ريال وبمنزلتين عشريتين على الأكثر.'),
   move:t('Use zero or a cost up to SAR 100 billion with at most two decimals.','أدخل صفرًا أو تكلفة حتى ١٠٠ مليار ريال وبمنزلتين عشريتين على الأكثر.'),
   empty:t('Complete this field.','أكمل هذا الحقل.'),
   early:t('The result precedes the supported calendar. Check these dates and durations.','تتجاوز النتيجة بداية التقويم المدعوم. راجع التواريخ والمدد.')
 };
 const controls={
    notice:t('Notice sets the earlier date.','مهلة الإشعار تفرض القرار الأسبق.'),
    handover:t('The changeover sets the earlier date.','مهلة الانتقال تفرض القرار الأسبق.'),
    both:t('Both constraints give the same date.','كلا القيدين يحدّد الموعد نفسه.')
 };
 for(const e of inputs){
   if(e.getAttribute('type')==='date'&&e.type==='text'){
     e.placeholder='YYYY-MM-DD';
     get('format').setAttribute('dir',ar?'rtl':'ltr');
   }
 }
 if(get('notice').type==='text')get('format').append(t(' Date format 2027-09-30.',' مثال لتنسيق التاريخ 2027-09-30.'));
 function margin(d){
   if(d===null)return '';
   if(d===0)return t('The proposed date leaves no extra time.','التاريخ المقترح لا يترك وقتًا إضافيًا.');
   const count=n(Math.abs(d));
   if(ar)return (d>0?'الأيام المتاحة قبل الحدّ المخطّط · ':'أيام التأخير عن الحدّ المخطّط · ')+count+'.';
   return 'The proposed decision is '+count+(Math.abs(d)===1?' day':' days')+(d>0?' early.':' late.');
 }
 function planNote(p){
   return [controls[p.limit],margin(p.margin),p.checkOrder?
      t('Recheck the dates. Notice falls on or after the new start.','راجع التاريخين، فموعد الإشعار يوافق بداية الخدمة الجديدة أو يليها.'):''].filter(Boolean).join(' ');
 }
 const noTie=t('No non-negative amount','لا تعادل بتكلفة انتقال غير سالبة');
 function difference(v){
    return v.lower==='tie'?t('Equal cost','التكلفة متساوية'):v.lower==='renew'?
      t('Renewal costs less by '+money(v.gap),'التجديد أقل تكلفة بمقدار '+money(v.gap)):
      t('Switching costs less by '+money(v.gap),'التغيير أقل تكلفة بمقدار '+money(v.gap));
 }
 function pricingNote(v){
   return v.equal<0n?t('The alternative already costs more before any transition.','تكلفة الخدمة البديلة أعلى حتى قبل إضافة تكاليف الانتقال.'):
     t('At '+money(v.equal)+' in transition costs, both options cost the same.','تتساوى التكلفتان عندما تبلغ تكلفة الانتقال '+money(v.equal)+'.');
 }
 const touched=new Set();
 let result;
 function update(){
    const {issues,plan:p,prices:v}=result=RenewalModel.calculate(current());
    for(const input of inputs){
       const k=input.id.slice(3),code=issues[k];
       const show=code&&(code!=='empty'||touched.has(k));
       if(show)input.setAttribute('aria-invalid','true');
       else input.removeAttribute('aria-invalid');
       set('err-'+k,show?problem[code]:'');
    }
    set('mode',mode());
    get('sample').hidden=sample();
    get('clock-steps').hidden=!p;
    get('cost-steps').hidden=!v;
    const wait=t('Incomplete','غير مكتمل');
    set('clock-lead',p?when(p.decide):wait);
    set('clock-note',p?planNote(p):t('Check dates and lead times below.','تحقّق من التواريخ والمدد أدناه.'));
    set('begin',p?when(p.begin):'');
    set('send',p?when(p.sendBy):'');
    set('appoint',p?when(p.appointBy):'');
    set('cost-lead',v?v.gap===0n?t('Equal cost','التكلفة متساوية'):money(v.gap):wait);
    const priceNote=v?.lower==='tie'?t('Compare service quality and continuity.','قارن جودة الخدمة واستمراريتها.'):
      v?.lower==='renew'?t('Renewal costs less. Check the corrective plan.','التجديد أقل تكلفة. راجع خطة تصحيح الأعطال.'):
      t('Switching costs less. Check the handover plan.','تغيير المورّد أقل تكلفة. راجع خطة الانتقال.');
    set('cost-note',v?priceNote:t('Check all three costs below.','راجع التكاليف الثلاث أدناه.'));
    set('incumbent',v?money(v.renew):'');
    set('alternative',v?money(v.total):'');
    set('ceiling',v?v.equal<0n?noTie:money(v.equal):'');
    set('ready',p&&v?t('Includes dates, costs and assumptions.','يشمل الملف التواريخ والتكاليف والافتراضات.'):
      p?t('Dates only. The cost comparison is incomplete.','التواريخ فقط. مقارنة التكلفة غير مكتملة.'):
      v?t('Costs only. The timeline is incomplete.','التكاليف فقط. الجدول الزمني غير مكتمل.'):
      t('Complete dates or costs to download a scenario.','أكمل التواريخ أو التكاليف لتنزيل السيناريو.'));
    get('export').disabled=!(p||v);
    set('live',[p?when(p.decide)+' · '+planNote(p):get('clock-note').textContent,v?difference(v):get('cost-note').textContent].join(' '));
 }
 for(const e of inputs){
   e.addEventListener('input',()=>{touched.add(e.id.slice(3));update();});
   e.addEventListener('change',update);
 }
 for(const key of ['clock','cost']){
    const panel=get(key==='clock'?'calendar':'budget');
    const title=get(key+'-title');
    title.tabIndex=-1;
    panel.querySelector('button').addEventListener('click',()=>{
       const fields=[...panel.querySelectorAll('input')];
       fields.forEach(e=>touched.add(e.id.slice(3)));
       update();
       const error=fields.find(e=>result.issues[e.id.slice(3)]);
       if(error){go(error);return;}
       panel.open=false;go(title);
    });
 }
 function replace(demo){
    if(!sample()&&inputs.some(e=>e.value||e.validity.badInput)&&
       !window.confirm(t('Replace the current dates and costs?','هل تريد استبدال التواريخ والتكاليف الحالية؟')))return;
    touched.clear();
    for(const e of inputs)e.value=demo?e.defaultValue:'';
    update();
    get('calendar').open=!demo;get('budget').open=false;
    go(get(demo?'clock-title':'notice'));
 }
 get('sample').onclick=()=>replace(true);
 get('empty').onclick=()=>replace(false);
 function exportScenario(sheet){
    update();
    const {plan:p,prices:v}=result;
    if(!p&&!v)return;
    const rows=[[t('Renewal planning','تخطيط التجديد'),mode()],[get('ready').textContent]];
    const push=(label,value)=>rows.push([label,String(value)]);
    const input=(k,val)=>push(root.querySelector('label[for="rn-'+k+'"]').textContent,val);
    const output=(k,val)=>push(get(k).previousElementSibling.textContent,val);
    const dec=x=>String(x/100n)+'.'+String(x%100n).padStart(2,'0');
    if(p){
      rows.push([], [get('basis').textContent],[get('format').textContent]);
      for(const k of ['notice','delivery','start','switch','review','planned']){
        input(k,(k==='switch'?p.switchDays:p[k])??'');
      }
      output('begin',p.begin);output('send',p.sendBy);output('appoint',p.appointBy);
      push(get('clock-title').textContent,p.decide);
      rows.push([planNote(p)]);
    }
    if(v){
      rows.push([], [t('SAR for 12 months, excluding VAT','ريال لمدة ١٢ شهرًا دون ضريبة القيمة المضافة')]);
      for(const k of ['renew','base','move'])input(k,dec(v[k]));
      output('alternative',dec(v.total));
      push(get('cost-title').textContent,dec(v.gap<0n?-v.gap:v.gap));
      output('ceiling',v.equal>=0n?dec(v.equal):noTie);
      rows.push([difference(v)],[pricingNote(v)]);
    }
    rows.push([], [get('limits').textContent]);
    // Only fixed copy and canonical amounts or ISO days enter the file.
    if(sheet)return sheet('SS-Sphere-Renewal-'+t('EN','AR')+'.csv',rows);
    const csv=rows.map(row=>row.map(cell=>'"'+cell.replace(/"/g,'""')+'"').join(',')).join('\r\n');
    const a=document.createElement('a');
    const url=URL.createObjectURL(new Blob(['\uFEFF',csv,'\r\n'],{type:'text/csv;charset=utf-8'}));
    a.download='SS-Sphere-Renewal-'+t('EN','AR')+'.csv';
    a.href=url;document.body.append(a);a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(url),45000);
 }
 get('export').addEventListener('click',()=>exportScenario());
 window.SphereBooks?.attach(get('export'),exportScenario);
 update();
 for(const input of inputs)input.disabled=false;
 for(const button of root.querySelectorAll('button:not(#rn-export)'))button.disabled=false;
 get('tools').hidden=false;get('mode').hidden=false;get('fallback').hidden=true;
});
