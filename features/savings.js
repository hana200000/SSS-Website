/* One item, one period. No tracking, supplier names or invoice files. */
(window.SSLanguage?.init||(start=>start({paired:false})))(lifetime=>{
  'use strict';
  const root=document.querySelector('.sp-savings');
  if(!root)return;
  const ar=document.documentElement.lang==='ar',M=SavingCheck,S=window.Sphere;
  const t=(en,arabic)=>ar?arabic:en;
  const el=k=>root.querySelector('#sc-'+k);
  const put=(k,text)=>{el(k).textContent=text;};
  const click=(k,fn)=>el(k).addEventListener('click',fn);
  const focus=node=>{node.focus({preventScroll:true});node.scrollIntoView({block:'start',behavior:'instant'});};
  const fields=[...M.keys];
  const heading=k=>root.querySelector('label[for="sc-'+k+'"]').textContent;
  const row=k=>el('step-'+k);
  const name=k=>row(k).querySelector('span').textContent;
  const digits=s=>ar?String(s).replace(/[0-9,.]/g,x=>'٠١٢٣٤٥٦٧٨٩٬٫'['0123456789,.'.indexOf(x)]):String(s);
  const groups=s=>digits(String(s).replace(/\B(?=(\d{3})+(?!\d))/g,','));
  const amount=v=>{
    const [whole,fraction]=M.money(M.abs(v)).split('.');
    return (v<0n?'−':'')+groups(whole)+digits('.'+fraction);
  };
  const sar=v=>ar?amount(v)+' ريال':'SAR '+amount(v);
  const signed=(k,n)=>k!=='plan'&&k!=='net'&&n>0n?'+'+amount(n):amount(n);
  const labels={example:t('Worked example','مثال تطبيقي'),mixed:t('Example with a difference','مثال فيه فرق'),manual:t('Your figures','أرقامك')};
  const otherExample={other:'100',contract:'64400',outside:'10300',freight:'300',ledger:'76700'};
  const errors={
    units:t('Enter 0 to 1,000,000 whole units.','أدخل عددًا صحيحًا من ٠ إلى ١٬٠٠٠٬٠٠٠ وحدة.'),
    base:t('Enter SAR 0.01 to 1,000,000 with up to two decimal places.','أدخل من ٠٫٠١ إلى ١٬٠٠٠٬٠٠٠ ريال بمنزلتين عشريتين كحد أقصى.'),
    price:t('Enter SAR 0 to 1,000,000 with up to two decimal places.','أدخل من ٠ إلى ١٬٠٠٠٬٠٠٠ ريال بمنزلتين عشريتين كحد أقصى.'),
    amount:t('Enter SAR 0 to 1 trillion with up to two decimal places.','أدخل من صفر إلى تريليون ريال بمنزلتين عشريتين كحد أقصى.'),
    ledger:t('Use SAR 0 to 4 trillion with up to two decimal places, or leave blank.','أدخل من صفر إلى ٤ تريليونات ريال بمنزلتين عشريتين كحد أقصى أو اترك الحقل فارغًا.'),
    excess:t('Outside units cannot exceed the actual quantity.','لا يمكن أن تتجاوز وحدات الشراء خارج العقد الكمية الفعلية.'),
    off:t('There are no outside units. Check the quantity or set this amount to 0.','لم تسجّل وحدات خارج العقد. تحقّق من الكمية أو أدخل صفرًا في هذا الحقل.'),
    on:t('There are no contract units. Check the quantity or set this amount to 0.','لم تسجّل وحدات ضمن العقد. تحقّق من الكمية أو أدخل صفرًا في هذا الحقل.')
  };
  const read=()=>Object.fromEntries([...fields.map(k=>[k,el(k).value]),['scope',el('scope').checked]]);
  const mode=()=>labels[el('source').value]||labels.manual;
  function example(k,source){
    if(source==='manual')return '';
    if(source==='mixed'&&Object.hasOwn(otherExample,k))return digits(otherExample[k]);
    return el(k).defaultValue;
  }
  function notice(text,editing=false){
    const box=el('notice');
    if(editing)box.setAttribute('aria-busy','true');
    if(box.textContent!==text)box.textContent=text;
    if(!editing)box.removeAttribute('aria-busy');
  }
  function match(v){
    if(v.status==='unmatched')return t('No independent total yet. The estimate is provisional.',
      'لم تُدخل إجماليًا مستقلًا بعد. النتيجة أولية.');
    if(v.status==='gap'){
      const value=sar(M.abs(v.gap));
      return v.gap>0n?t('Entered costs are '+value+' above the Finance total. Reconcile before reporting.',
        'تزيد التكاليف المدخلة على الإجمالي المالي بمقدار '+value+'. طابقها قبل رفع التقرير.'):
        t('Entered costs are '+value+' below the Finance total. Reconcile before reporting.',
        'تقل التكاليف المدخلة عن الإجمالي المالي بمقدار '+value+'. طابقها قبل رفع التقرير.');
    }
    if(v.status==='scope')return t('The totals agree. Confirm the scope and quantities against the source records.',
      'الإجماليان متطابقان. تأكّد من تطابق النطاق والكميات مع المستندات الأصلية.');
    return t('Totals agree and scope is marked as checked. Finance approval is still separate.',
      'الإجماليان متطابقان وأشرت إلى مراجعة النطاق. يبقى اعتماد الإدارة المالية مستقلًا.');
  }
  function next(v){
    const checks=[];
    const x=v.input,a=v.amounts;
    if(v.status==='gap')checks.push(t('Look for missing or duplicated amounts. Confirm returns, credits, extra freight and the ledger period.',
      'ابحث عن أي مبلغ ناقص أو مكرّر. راجع المرتجعات والإشعارات الدائنة والشحن الإضافي وفترة القيد.'));
    if(v.status==='unmatched')checks.push(t('Request the comparable ledger total from Finance. Do not copy the computed figure into that field.',
      'اطلب من الإدارة المالية الإجمالي المقابل في السجل. لا تنسخ إليه القيمة المحسوبة هنا.'));
    if(x.units===0n)checks.push(t('No units were bought. Report any setup or freight costs separately.',
      'لم تشترِ أي وحدات. اعرض أي تكاليف تهيئة أو شحن بصورة مستقلة.'));
    else if(x.units<x.forecast)checks.push(t('Actual demand was lower than planned. A drop in volume is not a price saving.',
      'الكمية الفعلية دون المتوقّع. انخفاض الكمية لا يُعدّ وفرًا في السعر.'));
    else if(x.units>x.forecast)checks.push(t('Actual volume exceeded the plan. Report the extra units separately from any change in price.',
      'تجاوزت الكمية الفعلية الخطة. افصل أثر الوحدات الإضافية عن تغيّر السعر.'));
    if((v.covered&&x.contract===0n)||(x.other&&x.outside===0n))checks.push(t('One group of units has a zero invoice total. Check for missing invoices or confirm that no charge applies.',
      'إجمالي فواتير إحدى المجموعتين صفر رغم وجود كميات. تحقّق من اكتمال الفواتير أو من عدم استحقاق مبلغ.'));
    if(a.billing!==0n)checks.push(t('Compare billed prices and credits with the agreed rate. Check for authorized adjustments before treating a difference as an error.',
      'قارن أسعار الفواتير والإشعارات الدائنة بسعر العقد. تحقّق من التعديلات المعتمدة قبل عدّ الفرق خطأ.'));
    if(x.other)checks.push(t('Confirm the contract covered these items and the supplier had capacity before assigning a cause to outside buying.',
      'تأكّد من شمول العقد لهذه الوحدات وتوافر القدرة لدى المورّد قبل تفسير الشراء خارج العقد.'));
    if(x.freight||x.setup)checks.push(t('Confirm the fees belong to this period and were included only once.',
      'تحقّق من أن الرسوم تخص الفترة نفسها وأنها احتُسبت مرة واحدة.'));
    if(!checks.length)checks.push(t('Retain the price basis and invoice references. Check service and product quality before renewal.',
      'احتفظ بأساس التسعير ومراجع الفواتير. راجع مستوى الخدمة وجودة المنتج قبل التجديد.'));
    return checks;
  }
  function plot(v){
    let low=0n,high=0n;
    for(const step of v.steps){
      if(step.end<low)low=step.end;
      if(step.end>high)high=step.end;
    }
    const position=n=>high===low?500:20+Number((n-low)*960000n/(high-low))/1000;
    const zero=position(0n);
    for(const {k,start,end,amount:value} of v.steps){
      const item=row(k),bar=item.querySelector('rect');
      const tone=k==='plan'||k==='net'?'total':value<0n?'minus':value>0n?'plus':'flat';
      item.dataset.tone=tone;
      item.querySelector('bdi').textContent=signed(k,value);
      const left=position(start),right=position(end);
      bar.setAttribute('x',Math.min(left,right));
      bar.setAttribute('width',Math.abs(left-right));
      for(const attr of ['x1','x2']){
        item.querySelector('.sc-axis').setAttribute(attr,zero);
        item.querySelector('.sc-cap').setAttribute(attr,right);
      }
    }
  }
  let active,firstIssue;
  function show(feedback=true){
    const raw=read(),v=M.calculate(raw);
    if(el('source').value!=='manual'&&fields.some(k=>raw[k]!==example(k,el('source').value)))el('source').value='manual';
    const empty=fields.every(k=>!raw[k].trim());
    el('new').disabled=empty;
    el('scope').disabled=!!v.errors;
    firstIssue=null;
    for(const k of fields){
      const reason=v.errors?.[k];
      if(reason&&!firstIssue)firstIssue=el(k);
      const display=reason&&(feedback||raw[k]!=='');
      if(display)el(k).setAttribute('aria-invalid','true');else el(k).removeAttribute('aria-invalid');
      put('err-'+k,display?errors[reason]:'');
    }
    const bad=!!v.errors;
    active=bad?null:v;
    put('mode',mode());
    for(const key of ['csv','print'])el(key).disabled=bad;
    for(const key of ['bars','caption','checks','gap','net'])el(key).hidden=bad;
    el('wait').hidden=!bad;
    root.dataset.state=bad?'invalid':v.status;
    root.toggleAttribute('data-rise',!bad&&v.amounts.net<0n);
    if(bad){
      el('scope').checked=false;
      put('headline',empty?t('Enter the figures','أدخل الأرقام'):t('Incomplete calculation','الحساب غير مكتمل'));
      put('result',empty?t('Start with the previous price for one item.','ابدأ بالسعر السابق لصنف واحد.'):
        t('Complete the figures before using the estimate.','أكمل الأرقام قبل استخدام التقدير.'));
      put('covered','');
      return;
    }
    const net=v.amounts.net;
    for(const k of fields){
      const value=v.input[k];
      put('paper-'+k,value===null?'—':M.quantity(k)?groups(value):amount(value));
    }
    put('headline',net<0n?t('Estimated cost increase','الزيادة التقديرية في التكلفة'):
      net===0n?t('No net change','لا فرق في الصافي'):t('Estimated net saving','صافي الوفر التقديري'));
    put('net',sar(M.abs(net)));
    const d=sar(M.abs(v.variance));
    put('gap',v.variance===0n?t('Matches the gross forecast.','يطابق التقدير الإجمالي.'):v.variance<0n?
      t(d+' below the gross forecast.','أقل من التقدير الإجمالي بمقدار '+d+'.'):
      t(d+' above the gross forecast.','أعلى من التقدير الإجمالي بمقدار '+d+'.'));
    put('result',match(v));
    put('covered',t('Units under contract · ','عدد الوحدات ضمن العقد · ')+groups(v.covered));
    put('prior',sar(v.prior));put('recorded',sar(v.recorded));
    const missing=t('Not entered','لم يُدخل');
    put('total',v.input.ledger===null?missing:sar(v.input.ledger));
    put('delta',v.gap===null?t('Unknown','غير معلوم'):sar(v.gap));
    put('check',match(v));
    el('next').replaceChildren(...next(v).map(s=>{const li=document.createElement('li');li.textContent=s;return li;}));
    plot(v);
  }
  const summary=()=>el('headline').textContent+' '+el('net').textContent+'. '+el('result').textContent;
  function report(write){
    show();
    if(!active)return;
    const v=active,x=v.input;
    const sarLabel=t('SAR before VAT','ريال قبل الضريبة');
    const section=t('Source figure','المدخل');
    const cash=c=>c===null?'':Number(c)/100;
    const confirm=value=>value?t('Yes','نعم'):t('No','لا');
    const check=t('Reconciliation','المطابقة');
    const rows=[
      [t('Section','القسم'),t('Measure','البيان'),t('Value','القيمة'),t('Unit','الوحدة')],
      [mode(),t('Scope checked by user','تأكيد النطاق من المستخدم'),confirm(el('scope').checked),''],
      ...fields.map(k=>[section,heading(k),M.quantity(k)?Number(x[k]):cash(x[k]),M.quantity(k)?t('units','وحدة'):sarLabel]),
      [check,t('Units under contract','الكمية ضمن العقد'),Number(v.covered),t('units','وحدة')],
      ...v.steps.map(step=>[t('Effect','الأثر'),name(step.k),cash(step.amount),sarLabel]),
      [check,t('Difference from gross forecast','الفرق عن التقدير الإجمالي'),cash(v.variance),sarLabel],
      [check,t('Actual quantity at previous price','الكمية الفعلية بالسعر السابق'),cash(v.prior),sarLabel],
      [check,t('Invoices and extra costs','الفواتير والتكاليف الإضافية'),cash(v.recorded),sarLabel],
      [check,t('Entered costs minus Finance total','التكاليف المدخلة ناقص الإجمالي المالي'),cash(v.gap),sarLabel],
      [check,match(v),'',''],
      ...next(v).map(note=>[t('Review','المراجعة'),note,'','']),
      [t('Limit','حدود الاستخدام'),el('policy').textContent,'','']
    ];
    write('SS-Sphere-Savings-review-'+t('EN','AR')+'.csv',rows);
  }
  function load(source){
    if(el('source').value==='manual'&&fields.some(k=>el(k).value.trim())&&
      !window.confirm(t('Replace your figures? Unsaved changes will be lost.','هل تريد استبدال الأرقام؟ ستفقد التعديلات غير المحفوظة.')))return;
    for(const k of fields)el(k).value=example(k,source);
    el('scope').checked=false;
    el('source').value=source;
    show(false);
    notice(active?summary():'');
    focus(source==='manual'?el('base'):el('overview'));
  }
  for(const k of fields){
    const field=el(k);
    let reconfirm=false;
    function update(committed){
      const cleared=el('scope').checked;
      if(cleared)reconfirm=true;
      el('scope').checked=false;
      el('source').value='manual';
      show(false);
      // On narrow screens this status is above the export button. Give it
      // its final height on input so a subsequent change event cannot shift
      // the pressed button before release. Announce on commit or loss of scope.
      const warning=reconfirm?t('Figures changed. Reconfirm the scope.','تغيّرت الأرقام. أكّد النطاق من جديد.'):'';
      notice([warning,active?summary():''].filter(Boolean).join(' '),!committed&&!cleared);
      if(committed)reconfirm=false;
    }
    field.addEventListener('input',()=>update(false));
    field.addEventListener('change',()=>update(true));
    field.addEventListener('blur',()=>{
      // Restoring the initial text does not always dispatch change.
      reconfirm=false;
      el('notice').removeAttribute('aria-busy');
    });
  }
  el('scope').addEventListener('change',()=>{show();if(active)notice(match(active));});
  click('new',()=>load('manual'));click('mixed',()=>load('mixed'));click('reset',()=>load('example'));
  function review(){
    show();
    if(firstIssue){focus(firstIssue);return;}
    focus(el('title'));
    notice(summary());
  }
  click('review',review);click('correct',review);
  S.pair(el('csv'),report);
  click('print',()=>{show();if(active)window.print();});
  lifetime.listen?.(window,'beforeprint',()=>show(false));
  lifetime.listen?.(window,'pageshow',()=>show(false));
  S.activate(root);el('fallback').hidden=true;
  show(false);
});
