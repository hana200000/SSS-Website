/* Local comparison of entered figures. Never infer a posting or a payment instruction. */
(window.SSLanguage?.init||(start=>start({paired:false})))(lifetime=>{
  'use strict';
  const root=document.querySelector('.sp-invoice');
  if(!root)return;
  const M=InvoiceMatch,S=window.Sphere,ar=document.documentElement.lang==='ar';
  const t=(en,arabic)=>ar?arabic:en;
  const el=key=>root.querySelector('#iv-'+key);
  const put=(key,value)=>{el(key).textContent=value;};
  const click=(key,fn)=>el(key).addEventListener('click',fn);
  const show=(key,v)=>{el(key).hidden=!v;};
  const fields=[...M.keys,'duplicate'];
  const inputs=()=>Object.fromEntries(fields.map(k=>[k,el(k).value]));
  const label=k=>root.querySelector('label[for="iv-'+k+'"]').textContent;
  const emptyInput=v=>M.keys.every(k=>!v[k].trim())&&v.duplicate==='unknown';
  const example={...Object.fromEntries(M.keys.map(k=>[k,el(k).defaultValue])),duplicate:'checked'};
  const demo=v=>fields.every(k=>v[k]===example[k]);
  const df=new Intl.NumberFormat(ar?'ar-SA-u-nu-arab':'en-US');
  const units=v=>v===null?'—':df.format(v);
  const abs=n=>n<0n?-n:n;
  const sign=n=>n<0n?'−':n>0n?'+':'';
  const missing=t('Unknown','غير معلوم');
  const sar=(n,signed=false)=>{
    if(n===null)return '—';
    const u=abs(n),f=u%100n;
    const cents=f?t('.','٫')+df.format(f/10n)+df.format(f%10n):'';
    return (signed?sign(n):'')+df.format(u/100n)+cents+t(' SAR',' ريال');
  };
  const price=n=>String(abs(n)/100n)+'.'+String(abs(n)%100n).padStart(2,'0');
  const focus=target=>{target.focus({preventScroll:true});target.scrollIntoView({block:'start',behavior:'instant'});};
  const messages={
    positive:t('Use 1 to 1,000,000 whole units.','أدخل عددًا صحيحًا من ١ إلى مليون.'),
    whole:t('Use 0 to 1,000,000 whole units.','أدخل عددًا صحيحًا من صفر إلى مليون.'),
    money:t('Enter SAR 0–1,000,000 with up to two decimal places.','أدخل مبلغًا من صفر إلى مليون ريال بمنزلتين عشريتين كحد أقصى.'),
    total:t('Enter SAR 0–1 trillion with up to two decimal places.','أدخل مبلغًا من صفر إلى تريليون ريال بمنزلتين عشريتين كحد أقصى.'),
    invalid:t('Select a review status.','اختر حالة التحقّق.'),
    returns:t('Returns cannot exceed the cumulative accepted quantity.','لا يمكن أن تتجاوز المرتجعات إجمالي الكمية المقبولة.')
  };
  const findings={
    possibleDuplicate:t('Accounts payable · A possible duplicate needs the original posting, credit and reversal history. Keep it separate from price and quantity differences.',
      'الحسابات الدائنة · راجع القيد الأصلي والإشعارات الدائنة والقيود العكسية للتحقّق من احتمال التكرار. افصله عن فروق السعر والكمية.'),
    priorOrder:t('Buyer · Earlier bills already exceed the order quantity. Reconcile amendments and unit credits first.',
      'المشتري · تجاوزت الفواتير السابقة كمية الأمر. طابق التعديلات والإشعارات الدائنة للكميات أولًا.'),
    priorReceipt:t('Receiving · Prior bills exceed the net accepted quantity. Trace conflicting returns and credit dates.',
      'مسؤول الاستلام · تجاوزت الفواتير السابقة صافي المقبول. تتبّع المرتجعات وتواريخ الإشعارات الدائنة.'),
    overReceipt:t('Receiving · Net acceptance exceeds the order. Check extra deliveries and approved amendments.',
      'مسؤول الاستلام · تجاوز صافي المقبول كمية الأمر. راجع التوريد الزائد والتعديلات المعتمدة.'),
    order:t('Buyer · This quantity exceeds the remaining order. Verify the approved quantity and all previous bills.',
      'المشتري · الكمية تتجاوز المتبقي من الأمر. تحقّق من الكمية المعتمدة والفواتير السابقة.'),
    receipt:t('Receiving · This quantity exceeds the remaining acceptance. Reconcile receipts, inspection records and returns.',
      'مسؤول الاستلام · الكمية تتجاوز رصيد القبول. طابق سجلات الاستلام والفحص والمرتجعات.'),
    rate:t('Buyer · The unit prices differ. Compare the order version, unit of measure and any documented price change.',
      'المشتري · يختلف سعر الوحدة. راجع نسخة الأمر ووحدة القياس وأي تغيير موثّق في السعر.'),
    math:t('Accounts payable · The printed amount differs from quantity × invoice price. Check transcription, discounts and charges.',
      'الحسابات الدائنة · يختلف المبلغ المدوّن عن حاصل ضرب الكمية في سعر الفاتورة. تحقّق من النقل والخصومات والرسوم.')
  };
  const counts={acceptedNet:'net',orderedLeft:'orderOpen',receivedLeft:'receiptOpen',historical:'priorGap',matched:'matched',over:'excess'};
  const amounts={base:'basis',qtyGap:'quantityGap',priceGap:'priceGap',mathGap:'mathGap',actual:'actual',netGap:'difference'};
  const descriptors=Object.fromEntries([...Object.keys(counts),...Object.keys(amounts)].map(k=>[k,el(k).closest('div').querySelector('dt').textContent]));
  const putSigned=(key,n)=>{put(key,sar(n,true));el(key).dataset.kind=n===null?'':n===0n?'same':'delta';};
  const original=Object.fromEntries(['source','result','story'].map(k=>[k,el(k).textContent]));
  const title=r=>r.state==='aligned'?t('Entered figures agree','تطابقت الأرقام المدخلة'):
      r.state==='incomplete'?t('More evidence needed','الأدلة غير مكتملة'):t('Review the exceptions','راجع الفروق');
  const origin=v=>demo(v)?original.source:t('Your figures','أرقامك');
  const openAny=r=>r.duplicate!=='checked'||r.missing.length||r.flags.length;
  function actions(r){
    const tasks=r.flags.map(tag=>findings[tag]);
    if(r.missing.length)tasks.push(t('Obtain the missing figures for ','استكمل الأرقام الناقصة في ')+r.missing.map(label).join(t(', ','، '))+'.');
    if(r.duplicate==='unknown')tasks.push(t('Accounts payable · Check the vendor ledger for earlier postings, reversals and credits.',
      'الحسابات الدائنة · راجع سجل المورّد للتحقّق من القيود السابقة والعكسية والإشعارات الدائنة.'));
    if(!openAny(r))tasks.push(t('Confirm the original PO, acceptance, invoice, unit basis and approvals with an independent reviewer.',
      'طابق أصل الأمر والقبول والفاتورة ووحدة القياس والموافقات مع مراجع مستقل.'));
    return tasks;
  }
  function explanation(r){
    if(r.duplicate==='possible')return t('A possible duplicate needs an independent check even when the figures match.','يتطلّب احتمال تكرار الفاتورة تحققًا مستقلًا حتى عند تطابق الأرقام.');
    if(r.missing.length)return t('A dash marks an unknown result. The review uses only complete calculations.','تعني الشرطة أن النتيجة غير معلومة. لا تظهر إلا الحسابات المكتملة.');
    if(r.difference===0n&&r.flags.length)return t('The net difference is zero. Check offsetting changes and earlier records separately.','صافي الفرق صفر. راجع الفروق المتقابلة والسجلات السابقة كلًا على حدة.');
    if(r.state==='incomplete')return t('The figures agree. The duplicate check is still open.','تتطابق الأرقام. ما زال التحقّق من التكرار مطلوبًا.');
    if(r.state==='aligned')return t('The amount matches the entered order and receipt balances. Have the records reviewed.','يتوافق المبلغ مع رصيدي الأمر والاستلام المدخلين. أحِل المستندات للمراجعة.');
    return t(units(r.matched)+' of '+units(r.fields.billed)+' units fit both balances. Check each variance below.',
             'يقع ضمن الرصيدين '+units(r.matched)+' من أصل '+units(r.fields.billed)+' وحدة. راجع كل فرق أدناه.');
  }
  function reconcile(go=false){
    const v=inputs(),r=M.check(v);
    put('message','');put('source',origin(v));
    const blank=emptyInput(v);
    show('static',false);
    for(const key of fields){
      const error=r.errors.find(x=>x.key===key);
      if(error)el(key).setAttribute('aria-invalid','true');
      else el(key).removeAttribute('aria-invalid');
      put('warning-'+key,error?messages[error.code]:'');
    }
    const ready=!r.errors.length&&!blank;
    for(const action of ['csv','print'])el(action).disabled=!ready;
    show('skip',ready);show('review',ready);
    if(!ready){
      put('total','—');put('basis','—');putSigned('net',null);
      put('result',blank?t('Enter one invoice line','أدخل بندًا واحدًا من الفاتورة'):t('Check your entries','راجع المدخلات'));
      put('story',blank?t('Start with the order, then add acceptance, returns and billing history.','ابدأ بأمر الشراء ثم أضف المقبول والمرتجعات والفواتير السابقة.'):
            t('Correct the marked fields before using the comparison.','صحّح الحقول المحدّدة قبل استخدام المقارنة.'));
      if(go){
        put('message',el('result').textContent);
        focus(el(blank?'ordered':r.errors[0].key));
      }
      return null;
    }
    const summary=demo(v)?original.result:title(r),story=demo(v)?original.story:explanation(r);
    put('result',summary);put('story',story);
    put('total',sar(r.fields.stated));put('basis',sar(r.basis));
    putSigned('net',r.difference);
    put('print-mode',origin(v));
    el('print-data').replaceChildren(...M.keys.map(k=>{
      const row=document.createElement('div'),term=document.createElement('dt'),value=document.createElement('dd');
      term.textContent=label(k);
      value.textContent=r.fields[k]===null?missing:M.money(k)?sar(r.fields[k]):units(r.fields[k]);
      row.append(term,value);
      return row;
    }));
    put('review-title',summary);
    put('footing',t('Duplicate check · ','التحقّق من التكرار · ')+el('duplicate').selectedOptions[0].textContent);
    put('delta',r.difference===null?t('Difference unknown','الفرق غير معلوم'):t('Net difference ','صافي الفرق ')+sar(r.difference,true));
    for(const [id,prop]of Object.entries(counts))put(id,units(r[prop]));
    for(const [id,prop]of Object.entries(amounts)){
      if(id==='base'||id==='actual')put(id,sar(r[prop]));else putSigned(id,r[prop]);
    }
    put('balance',r.balanced?t('Quantity, price and arithmetic differences add up to the net difference. Additional units count once.',
      'مجموع فروق الكمية والسعر والحساب يساوي صافي الفرق. تُحسب الوحدات الزائدة مرة واحدة.'):
      t('Some components are unknown. A full reconciliation is pending.','بعض المكوّنات غير معروفة. لم تكتمل المطابقة بعد.'));
    el('flags').replaceChildren(...actions(r).map(text=>{const li=document.createElement('li');li.textContent=text;return li;}));
    if(go)focus(el('review-title'));
    return r;
  }
  function swap(reset){
    const v=inputs();
    if(!demo(v)&&!emptyInput(v)&&!confirm(t('Replace the current invoice figures?','هل تريد استبدال أرقام الفاتورة الحالية؟')))return;
    for(const k of fields)el(k).value=reset?example[k]:k==='duplicate'?'unknown':'';
    reconcile();focus(el(reset?'result':'ordered'));
  }
  function download(write){
    const r=reconcile();
    if(!r)return;
    const side=t('Section','القسم'),item=t('Item','البند'),unit=t('Unit','الوحدة'),direction=t('Direction','الاتجاه'),size=t('Absolute value','القيمة المطلقة');
    const input=t('Input','مدخل'),check=t('Review','مراجعة'),count=t('Units','وحدة'),riyals=t('SAR','ريال');
    const rows=[[side,item,unit,direction,size],[origin(inputs()),el('result').textContent,'','','']];
    function row(group,caption,n,money,signed=false){
      const how=n===null||!signed?'':n>0n?t('Add','زيادة'):n<0n?t('Subtract','نقص'):t('Zero','صفر');
      rows.push([group,caption,money?riyals:count,how,n===null?missing:money?price(n):String(n)]);
    }
    for(const key of M.keys)row(input,label(key),r.fields[key],M.money(key));
    rows.push([input,label('duplicate'),'','',el('duplicate').selectedOptions[0].textContent]);
    for(const [id,key] of Object.entries(counts))row(check,descriptors[id],r[key],false);
    for(const [id,key] of Object.entries(amounts))row(check,descriptors[id],r[key],true,id!=='base'&&id!=='actual');
    for(const flag of actions(r))rows.push([t('Next step','الخطوة التالية'),flag,'','','']);
    for(const key of ['balance','limit'])rows.push([check,el(key).textContent,'','','']);
    rows.push([check,t('One line, common unit and cutoff. SAR before VAT, excluding separate charges.','بند واحد ووحدة وتاريخ قطع موحّدان. بالريال قبل الضريبة ودون الرسوم المنفصلة.'),'','','']);
    write('SS-Sphere-invoice-'+t('EN','AR')+'.csv',rows);
    put('message',t('This file includes your entries. Store it privately.','يتضمّن الملف المدخلات. احفظه في مكان آمن.'));
  }
  click('new',()=>swap(false));click('clear',()=>swap(false));click('demo',()=>swap(true));
  click('check',()=>reconcile(true));
  S.pair(el('csv'),download);click('print',()=>{if(reconcile())window.print();});
  for(const k of fields){
    el(k).addEventListener('input',()=>reconcile());
    el(k).addEventListener('change',()=>reconcile());
  }
  lifetime.listen?.(window,'pageshow',()=>reconcile());
  show('details',true);
  lifetime.listen?.(window,'beforeprint',()=>reconcile());
  S.activate(root);reconcile();
});
