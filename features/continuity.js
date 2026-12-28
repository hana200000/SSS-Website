/* Keep the guide and controls independent. No storage, remote calls or URL state. */
(()=>{
  'use strict';
  const root=document.getElementById('supply-check');
  if(!root)return;
  const mode=root.dataset.cpMode,transit=mode==='transit';
  const at=k=>root.querySelector('#cp-'+k);
  const fields=[...root.querySelectorAll('input[data-cp-key]')];
  let ar=root.lang==='ar',state,first,summary='';
  const t=(en,alt)=>ar?alt:en;
  const digits=s=>ar?String(s).replace(/[0-9,.]/g,c=>'٠١٢٣٤٥٦٧٨٩٬٫'['0123456789,.'.indexOf(c)]):String(s);
  const n=v=>digits(String(v).replace(/\B(?=(\d{3})+(?!\d))/g,','));
  const sar=c=>t('SAR ','')+n(c/100n)+digits('.'+String(c%100n).padStart(2,'0'))+t('',' ريال');
  function add(parent,tag,text,cls){
    const a=document.createElement(tag);
    if(text!=null)a.textContent=text;
    if(cls)a.className=cls;
    parent.append(a);
    return a;
  }
  function focus(node){
    node.focus({preventScroll:true});
    node.scrollIntoView({behavior:'instant',block:'start'});
  }
  const changed=()=>fields.some(e=>e.value!==e.defaultValue);
  function issue(k,type){
    if(type==='overlap')return t('Shared units cannot exceed either reserve.','لا يمكن أن تتجاوز الكمية المشتركة أيًا من المخزونين.');
    if(k==='days'||k==='fast')return (k==='days'?t('Enter 1 to 3,650 whole days.','أدخل عدد أيام صحيحًا من ١ إلى ٣٬٦٥٠.'):
      t('Enter 0 to 3,650 whole days.','أدخل عدد أيام صحيحًا من ٠ إلى ٣٬٦٥٠.'));
    if(k==='premium'||k==='fixed')return t('Use SAR 0 to 1,000,000 with up to two decimals.','أدخل مبلغًا من ٠ إلى ١٬٠٠٠٬٠٠٠ ريال بمنزلتين عشريتين كحد أقصى.');
    if(k==='daily')return t('Enter 1 to 1,000,000 whole units.','أدخل عددًا صحيحًا من ١ إلى ١٬٠٠٠٬٠٠٠ وحدة.');
    return t('Enter 0 to 1,000,000,000 whole units.','أدخل عددًا صحيحًا من ٠ إلى ١٬٠٠٠٬٠٠٠٬٠٠٠ وحدة.');
  }
  function row(list,label,num,id){
    const group=add(list,'div');
    add(group,'dt',label);
    const cell=add(group,'dd',num);
    if(id)cell.dataset.cpOut=id;
  }
  function headline(parent,caption,num,key){
    add(parent,'h3',caption);
    add(parent,'p',num,'cp-figure').dataset.cpOut=key;
    summary=caption+' '+num;
  }
  function transitPlan(p,r){
    const {base,v,earlyLoss,lateLoss,move,slack,residual}=r;
    headline(p,t('Units to expedite','الكمية المطلوب تعجيلها'),n(move),'move');
    const notes=[];
    if(!base.lost)notes.push(t('Stock covers the full wait. No express freight is needed in this scenario.',
      'المخزون يكفي طوال فترة الانتظار. لا حاجة لشحن عاجل وفق هذه الأرقام.'));
    else if(slack!==null){
      notes.push(slack===0n?t('No whole day remains to wait. Confirm today’s booking cutoff now.','لا يوجد يوم كامل للانتظار. تحقّق الآن من الموعد النهائي لحجز اليوم.'):
        t('Whole days left to dispatch','المهلة المتبقية لإرسال الشحنة بالأيام')+' · '+n(slack)+'. '+
        t('Confirm the carrier’s actual cutoff.','تحقّق من الموعد الفعلي لدى الناقل.'));
    }else{
      if(v.fast>=v.days)notes.push(t('Express stock would be usable no sooner than the regular delivery.',
          'لن تتاح الشحنة العاجلة قبل الشحنة العادية.'));
      else if(earlyLoss)notes.push(t('Some demand falls before express stock can be used. Check an earlier route.',
          'جزء من الطلب يسبق إتاحة الشحنة العاجلة. تحقّق من مسار أسرع.'));
      if(lateLoss)notes.push(t('The available order cannot cover the remaining gap. Check another source.',
          'كمية الطلب المتاحة لا تغطي العجز المتبقي. تحقّق من مصدر آخر.'));
    }
    add(p,'p',notes.join(' '),'cp-reason');
    const counts=add(p,'dl');
    row(counts,t('Demand before normal delivery','الطلب قبل إتاحة الشحنة العادية'),n(r.total),'total');
    row(counts,t('First day with unmet demand before action','أول يوم بعجز قبل الإجراء'),base.first?n(base.first):t('None','لا يوجد'),'first');
    row(counts,t('Units short without express freight','العجز دون شحن عاجل'),n(base.lost),'lost');
    row(counts,t('Units missed before an early shipment','عجز يسبق وصول الشحنة العاجلة'),n(earlyLoss),'early');
    row(counts,t('Shortfall after express delivery','العجز بعد الشحنة العاجلة'),n(lateLoss),'late');
    row(counts,t('Units still short in total','إجمالي العجز المتبقي'),n(residual),'residual');
    row(counts,t('Extra freight for these units','تكلفة تعجيل الكمية المطلوبة'),sar(r.partial),'partial');
    if(move&&move<v.order){
      row(counts,t('Extra freight for all available units','تكلفة تعجيل الكمية المتاحة كلها'),sar(r.all),'all');
      row(counts,t('Extra cost of sending all units','فرق تكلفة تعجيل الكمية كلها'),sar(r.extra),'extra');
    }
    summary+=' · '+t('Units still short','العجز المتبقي')+' '+n(residual)+' · '+sar(r.partial);
    add(p,'p',t('A fixed fee applies once if any units move. Verify the capacity and quote before booking.',
      'يُحتسب الرسم الثابت مرة واحدة عند تعجيل أي كمية. تحقّق من الطاقة والسعر قبل الحجز.'),'cp-tail');
  }
  function plantPlan(p,r){
    const {both,v,total}=r;
    headline(p,t('Units short with both suppliers','العجز بالوحدات مع المورّدين'),n(both.lost),'lost');
    add(p,'p',both.first?t('First day with a shortfall','أول يوم بعجز')+' · '+n(both.first)+'  /  '+
       t('Days affected','الأيام المتأثرة')+' · '+n(both.affected):
       t('The combined reserve covers the wait. Check if one supplier becomes unavailable.',
         'يكفي المخزون المجمّع طوال فترة الانتظار. اختبر تعذّر الوصول إلى أحد المورّدين.'),'cp-reason');
    const counts=add(p,'dl');
    row(counts,t('Demand before replacement','الطلب قبل إتاحة البديل'),n(total),'total');
    row(counts,t('Distinct units available','الوحدات المتاحة دون تكرار'),n(both.stock),'stock');
    row(counts,t('Full days of demand in reserve','أيام كاملة يغطيها المخزون'),n(both.full),'full');
    if(v.shared)row(counts,t('Shortfall hidden by double counting','عجز أخفاه التكرار'),n(r.undercount),'hidden');
    const chart=add(p,'div',null,'cp-chart');
    add(chart,'h4',t('Units covered during the wait','الوحدات المغطاة خلال الانتظار'));
    for(const [key,label]of [['both',t('Both','الاثنان')],['onlyA',t('A only','أ فقط')],['onlyB',t('B only','ب فقط')],['neither',t('Neither','لا أحد')]]){
      const data=r[key],bar=add(chart,'div');
      const line=add(bar,'p');
      add(line,'span',label);
      add(line,'bdi',n(data.met)+t(' of ',' من أصل ')+n(total)).dataset.cpOut=key;
      const meter=add(bar,'progress');
      meter.max=Number(total);
      meter.value=Number(data.met);
      meter.setAttribute('aria-hidden','true');
    }
    add(p,'p',t('An affected day includes any day with some demand unmet. One shared factory can stop further deliveries through both suppliers.',
      'يُحسب اليوم متأثرًا ولو تعذّر تلبية جزء من احتياجه. قد يتوقّف التوريد من المورّدين معًا عند تعطّل مصنع مشترك.'),'cp-tail');
    summary+=' · '+t('Full days of demand','أيام تغطية كاملة')+' '+n(both.full);
  }
  function show(announce=false){
    const raw=Object.fromEntries(fields.map(e=>[e.dataset.cpKey,e.value]));
    const r=SupplyWindow.calculate(mode,raw);
    first=null;state=null;
    for(const field of fields){
      const k=field.dataset.cpKey,err=r.errors[k];
      const message=at('error-'+k);
      message.hidden=!err;
      message.textContent=err?issue(k,err):'';
      if(err){
        field.setAttribute('aria-invalid','true');
        if(!first)first=field;
      }else field.removeAttribute('aria-invalid');
    }
    at('origin').textContent=changed()?t('Your figures','أرقامك'):t('Worked example','مثال تطبيقي');
    at('print').disabled=!!first;
    const p=at('results');
    p.replaceChildren();
    if(first){
      summary=t('Check the highlighted figures to see a result.','راجع الأرقام المشار إليها لعرض النتيجة.');
      add(p,'p',summary,'cp-error');
    }else{
      state=r;
      (transit?transitPlan:plantPlan)(p,r);
    }
    const glance=at('glance');
    glance.replaceChildren();
    function fact(label,amount){
      const part=add(glance,'span');
      add(part,'span',label);
      add(part,'bdi',amount);
    }
    if(!state)glance.textContent=t('Check the figures','راجع الأرقام');
    else if(transit){
      fact(t('Units to expedite','الكمية العاجلة'),n(state.move));
      if(state.residual)fact(t('Still short','العجز المتبقي'),n(state.residual));
      fact(t('Extra freight','تكلفة التعجيل'),sar(state.partial));
    }else{
      fact(t('Units short','العجز بالوحدات'),n(state.both.lost));
      fact(t('Days affected','الأيام المتأثرة'),n(state.both.affected));
    }
    at('link').textContent=state?t('View calculation','اعرض الحساب'):t('Go to first error','انتقل إلى أول خطأ');
    at('live').textContent=announce?summary:'';
  }
  function closePrint(){
    document.body.classList.remove('cp-printing');
    document.getElementById('cp-paper')?.remove();
  }
  function printCheck(){
    show();
    if(!state){focus(first);return;}
    closePrint();
    const sheet=add(document.body,'div');
    sheet.id='cp-paper';sheet.hidden=true;
    sheet.lang=root.lang;sheet.dir=root.dir;
    add(sheet,'p','SS Sphere  /  '+at('origin').textContent,'cp-source');
    add(sheet,'h2',at('heading').textContent);
    add(sheet,'p',root.querySelector('.cp-basis').textContent);
    const list=add(sheet,'dl');
    for(const field of fields){
      const k=field.dataset.cpKey;
      row(list,field.labels[0].textContent,field.inputMode==='decimal'?sar(state.v[k]):n(state.v[k]));
    }
    const result=add(sheet,'div');
    for(const child of at('results').children)result.append(child.cloneNode(true));
    add(sheet,'p',at('basis').textContent,'cp-tail');
    document.body.classList.add('cp-printing');
    try{window.print();}catch(e){closePrint();throw e;}
  }
  function switchLabel(){
    at('switch').lang=t('ar','en');
    at('switch').textContent=t('بالعربية','In English');
    at('switch').setAttribute('aria-label',t('بالعربية، غيّر لغة الحاسبة','In English, change the calculator language'));
  }
  for(const field of fields){
    field.addEventListener('input',()=>show());
    field.addEventListener('change',()=>show(true));
  }
  at('switch').addEventListener('click',()=>{
    ar=!ar;root.lang=t('en','ar');root.dir=t('ltr','rtl');
    for(const label of root.querySelectorAll('[data-cp-alt]')){
      const next=label.dataset.cpAlt;
      label.dataset.cpAlt=label.textContent;label.textContent=next;
    }
    switchLabel();show(true);
  });
  at('reset').addEventListener('click',()=>{
    if(changed()&&!window.confirm(t('Replace your figures with the example?','هل تريد استبدال أرقامك بأرقام المثال؟')))return;
    for(const field of fields)field.value=field.defaultValue;
    show(true);focus(fields[0]);
  });
  for(const k of ['quick','review'])at(k).addEventListener('click',()=>{show(true);focus(first||at('summary'));});
  at('edit').addEventListener('click',()=>focus(first||fields[0]));
  at('print').addEventListener('click',printCheck);
  window.addEventListener('afterprint',closePrint);
  window.addEventListener('pageshow',()=>{closePrint();show();});
  // A mobile print dialog may close without sending afterprint.
  document.addEventListener('pointerdown',closePrint,true);
  document.addEventListener('keydown',closePrint,true);
  switchLabel();show();
  at('switch').hidden=false;at('work').hidden=false;at('fallback').hidden=true;
})();
