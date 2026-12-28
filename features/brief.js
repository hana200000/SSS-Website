/* Bilingual guided intake. Nothing is posted, tracked or stored between visits. */
(window.SSLanguage?.init || (start=>start({paired:false})))(lifetime=>{
  'use strict';
  const root=document.querySelector('.sp-brief');
  if(!root)return;
  const B=BriefModel, S=window.Sphere, ar=document.documentElement.lang==='ar';
  const t=(en,arabic)=>ar?arabic:en, prefix=t('/','/ar/');
  const integer=new Intl.NumberFormat(t('en-US','ar-SA-u-nu-arab'),{useGrouping:false});
  const n=v=>integer.format(v), join=items=>items.join(t(', ','، '));
  const el=k=>root.querySelector('#br-'+k);
  const replace=(k,x)=>{if(el(k).textContent!==x)el(k).textContent=x;};
  const say=x=>replace('file-note',x);
  const tap=(k,action)=>el(k).addEventListener('click',action);
  const node=(tag,text,cls)=>{
    const obj=document.createElement(tag);
    if(text)obj.textContent=text;
    if(cls)obj.className=cls;
    return obj;
  };
  const sample=arabic=>({
    kind:'goods',days:arabic?'١٠':'10',scope:'defined',supply:'several',critical:true,access:false,recurring:false,
    goal:arabic?'توفير ٤٠٠ فلتر مطابق للمواصفات لثلاثة مواقع قبل الصيف.':'Supply 400 compatible filters to three sites before summer.',
    test:arabic?'افحص طراز الفلتر وسلامة التغليف وطابق الكميات مع طلب كل موقع.':'Check the model, intact seals and quantity against each site’s order.'
  });
  const fields={
    kind:t('Request','الطلب'),goal:t('Outcome','النتيجة'),test:t('Acceptance test','معيار القبول'),
    days:t('Decision timing','موعد القرار'),scope:t('Comparable scope','وضوح النطاق'),supply:t('Potential sources','المصادر المحتملة'),
    critical:t('Service continuity','استمرارية الخدمة'),access:t('System or data access','الوصول للأنظمة أو البيانات'),
    recurring:t('Operating costs','تكاليف التشغيل')
  };
  const routes={
    define:[t('Set out the need','وضّح الاحتياج'),
      t('Agree on the outcome and how you will test it. Confirm that suppliers can quote on the same basis.','اتفق مع صاحب الطلب على النتيجة ومعيار القبول. تحقّق من أن المورّدين يستطيعون التسعير على أساس موحّد.')],
    renewal:[t('Check the notice window first','راجع مهلة الإشعار أولًا'),
      t('Read the signed terms. Work back from the last notice date and compare renewal with a change of supplier.','راجع بنود العقد الموقّع. ابدأ من آخر موعد للإشعار وحدّد المهل اللازمة، ثم قارن التجديد بتغيير المورّد.')],
    market:[t('Test the market','استطلع السوق'),
      t('Ask potential suppliers the same short set of questions about fit, capacity and lead time before seeking prices.','اسأل المورّدين المحتملين أسئلة موحّدة عن الملاءمة والطاقة المتاحة ومدة التوريد قبل طلب الأسعار.')],
    source:[t('Test the single-source case','تحقّق من حصر التوريد بمصدر واحد'),
      t('Look for substitutes and challenge specifications that narrow the field. Record the evidence and seek independent review.','ابحث عن البدائل وراجع المواصفات التي تضيّق المنافسة. وثّق الأدلة واطلب مراجعة مستقلة.')],
    quote:[t('Prepare a request for quotation','أعدّ طلب عرض سعر'),
      t('Ask for comparable quantities, delivery dates, freight and tax treatment. Confirm eligibility before comparing prices.','وحّد الكميات ومواعيد التسليم وأساس احتساب الشحن والضريبة. تحقّق من الأهلية قبل مقارنة الأسعار.')],
    proposal:[t('Choose how to compare services','حدّد أسلوب مقارنة الخدمات'),
      t('If delivery methods matter, request technical and commercial proposals. For identical, measurable services, a price quotation may be enough.','إذا أثّرت طريقة التنفيذ في النتيجة، فاطلب عروضًا فنية ومالية. وقد يكفي طلب سعر للخدمات المتطابقة القابلة للقياس.')]
  };
  const tools={
    scope:['templates/#scope',t('Write the scope','اكتب نطاق العمل')],
    rfi:['workbooks/#rfi',t('Ask for market information','اطلب معلومات من السوق')],
    rfq:['templates/#rfq',t('Prepare a price request','أعدّ طلب عرض سعر')],
    rfp:['workbooks/#rfp',t('Prepare a proposal request','أعدّ طلب تقديم عروض')],
    renew:['renewal-memo/',t('Build a renewal memo','أعدّ مذكرة التجديد')],
    risk:['workbooks/#risk-register',t('Record the risks','سجّل المخاطر')],
    continuity:['guides/continuity/',t('Plan for a disruption','خطّط لمواجهة الانقطاع')],
    split:['allocation/',t('Test a split order','اختبر توزيع الطلب')],
    cost:['lab/#cost',t('Compare life-cycle costs','قارن تكلفة دورة الحياة')],
    compare:['decision/',t('Compare two offers','قارن عرضين')],
    log:['audit/#register',t('Track the review actions','تابع إجراءات المراجعة')]
  };
  const primary={define:['scope'],renewal:['renew','rfi'],market:['rfi'],source:['rfi','risk'],quote:['rfq','compare'],proposal:['rfp','rfq']};
  const labels=[...root.querySelectorAll('.br-proof')];
  const inputs=()=>Object.fromEntries(B.fields.map(k=>[k,B.flags.includes(k)?el(k).checked:el(k).value]));
  const tidy=d=>({...d,goal:B.clean(d.goal),test:B.clean(d.test),days:d.days.trim()});
  const started=d=>B.fields.some(k=>d[k]!==false && d[k]!=='');
  const hasProof=()=>labels.some(label=>el(label.dataset.track).checked);
  const clearProof=()=>{for(const label of labels)el(label.dataset.track).checked=false;};
  const replaceOK=()=>!started(inputs())&&!hasProof()||confirm(t('Replace your current draft and clear its evidence checks?','هل تريد استبدال المسودة الحالية ومسح علامات التحقّق؟'));
  let revision=0,loadID=0,latest;
  function review(reset=false){
    const d=tidy(inputs()), active=started(d);
    const {route,days,missing,checks}=B.review(d), invalid=days===-1;
    const sampleMode=el('sample').value==='yes';
    el('error').hidden=!invalid;
    el('days').setAttribute('aria-invalid',String(invalid));
    const explanation=t('Enter a whole number from 0 to 3,650 or leave this blank.','أدخل عددًا صحيحًا من ٠ إلى ٣٬٦٥٠ أو اترك الحقل فارغًا.');
    replace('error',invalid?explanation:'');
    for(const key of ['save','word','print'])el(key).disabled=invalid||!active;
    const items=[];
    for(const label of labels){
      const k=label.dataset.track;
      label.hidden=!checks.includes(k);
      if(label.hidden){el(k).checked=false;continue;}
      items.push({label:label.querySelector('strong').textContent,role:label.querySelector('.br-who').textContent,done:el(k).checked});
    }
    const done=items.filter(item=>item.done).length;
    const status=sampleMode?t('Example','مثال'):missing.length||done<checks.length?t('Draft','مسودة'):t('For review','للمراجعة');
    const [title,why]=routes[route];
    const count=t(n(done)+' of '+n(checks.length)+' checks marked complete','المراجعات المؤكّدة — '+n(done)+' من '+n(checks.length));
    const required=missing.length?t('Complete these items — ','استكمل البيانات التالية — ')+join(missing.map(k=>fields[k])):
      t('All required fields have entries.','جميع الحقول المطلوبة معبّأة.');
    const notSet=t('Unspecified','غير محدد');
    const timing=invalid?t('Check the number of days','راجع عدد الأيام'):days===null?notSet:
      days===0?t('Today','اليوم'):days===1?t('Tomorrow','غدًا'):days===2?t('In 2 days','بعد يومين'):
      t('In '+n(days)+' days','بعد '+n(days)+(days<11?' أيام':' يومًا'));
    const facts=['kind','goal','test','days','scope','supply'].map(k=>[fields[k],k==='days'?timing:
      !B.present(d[k])?notSet:B.choices[k]?el(k).selectedOptions[0].textContent:d[k]]);
    facts.push([t('Review areas','محاور المراجعة'),join(B.flags.filter(k=>d[k]).map(k=>fields[k]))||t('None marked','لم تُحدَّد')]);
    const links=new Set(primary[route]);
    if(d.critical){
      links.add('continuity');
      if(route==='quote')links.add('split');
    }
    if(d.recurring)links.add('cost');
    if(d.access||d.supply==='one')links.add('log');
    if(links.size===1)links.add(route==='define'?'rfi':'scope');
    const next=[...links].map(k=>tools[k]);
    replace('state',status);replace('title',title);replace('why',why);
    replace('signal',(reset?t('Confirmations cleared. ','مُسحت علامات التحقّق. '):'')+count);
    el('bar').max=checks.length;el('bar').value=done;
    el('snapshot').replaceChildren(...facts.map(([key,value])=>{
      const row=node('div'),dd=node('dd',value);dd.dir='auto';row.append(node('dt',key),dd);return row;
    }));
    const gaps=el('gaps');
    gaps.replaceChildren(node('h3',required));
    if(invalid)gaps.append(node('p',explanation));
    for(const complete of [false,true]){
      const subset=items.filter(item=>item.done===complete);
      if(!subset.length)continue;
      const h=node('h3',complete?t('Reported complete','أُفيد بإتمامها'):t('Evidence still needed','الأدلة المطلوبة'));
      const ul=node('ul');
      if(complete){h.className='br-print-only';ul.className='br-print-only';}
      for(const item of subset){
        const li=node('li');
        li.append(node('strong',item.role),' — '+item.label);
        ul.append(li);
      }
      gaps.append(h,ul);
    }
    if(done===checks.length)gaps.append(node('p',t('Review the records together before seeking approval.','راجعوا المستندات معًا قبل طلب الموافقة.')));
    const follow=el('route');
    follow.replaceChildren(...next.map(([path,label])=>{const a=node('a',label);a.href=prefix+path;return a;}));
    latest={label:root.querySelector('.br-strip span').textContent,status,title,why,facts,required,missing:!!missing.length,
      checks:items,count,next:next.map(([,name])=>name),warning:root.querySelector('.br-foot p').textContent};
    replace('download-note',invalid?explanation:!active?t('Start a draft to save or print it.','ابدأ بإدخال البيانات للحفظ أو الطباعة.'):'');
  }
  function showStep(number){
    const section=el('part-'+number);
    let focus=el('title');
    if(section){
      for(const details of root.querySelectorAll('.br-fields details'))details.open=details===section;
      focus=section.querySelector('summary');
    }
    focus.focus({preventScroll:true});focus.scrollIntoView({block:'start'});
  }
  function setDraft(d,mode=false){
    for(const k of B.fields){
      if(B.flags.includes(k))el(k).checked=!!d[k];
      else el(k).value=d[k]||'';
    }
    el('sample').value=mode?'yes':'';
    revision++;clearProof();say('');review();showStep(1);
  }
  for(const k of B.fields){
    const input=el(k);
    input.addEventListener(input.tagName==='SELECT'||input.type==='checkbox'?'change':'input',()=>{
      revision++;el('sample').value='';
      const reset=hasProof();clearProof();say('');review(reset);
    });
  }
  for(const label of labels)el(label.dataset.track).addEventListener('change',()=>{revision++;review();});
  for(const btn of root.querySelectorAll('[data-br-next]')){
    btn.addEventListener('click',()=>{
      if(btn.dataset.brNext==='2'&&B.parseDays(el('days').value)===-1){el('days').focus();return;}
      showStep(btn.dataset.brNext);
    });
  }
  tap('clear',()=>{if(replaceOK())setDraft({});});
  tap('example',()=>{if(replaceOK())setDraft(sample(ar),true);});
  tap('save',()=>{
    const data=tidy(inputs());
    if(B.parseDays(data.days)===-1||!started(data))return;
    S.download('SS-Sphere-brief.json',B.serialize(data),'application/json');
    say(t('The copy includes your request. Verify the evidence again when you open it.','تشمل النسخة بيانات الطلب. أعد التحقّق من الأدلة عند فتحها.'));
  });
  tap('open',()=>el('file').click());
  el('file').addEventListener('change',async()=>{
    const file=el('file').files[0];el('file').value='';
    if(!file)return;
    const token=++loadID, start=revision;
    let fields;
    try{
      if(file.size>16384)throw Error('size');
      const bytes=await file.arrayBuffer();
      fields=B.restore(new TextDecoder('utf-8',{fatal:true}).decode(bytes));
    }catch{
      if(token===loadID&&root.isConnected)say(t('Select a JSON copy saved by this tool. Your draft is unchanged.','اختر نسخة JSON من هذه الأداة. لم تتغيّر مسودتك.'));
      return;
    }
    if(token!==loadID||!root.isConnected)return;
    if(start!==revision){say(t('You edited the draft while the copy was opening. Your edits are still here.','عدّلت المسودة أثناء فتح النسخة. احتفظنا بتعديلاتك.'));return;}
    if(!replaceOK())return;
    const example=[sample(false),sample(true)].some(candidate=>B.fields.every(k=>fields[k]===candidate[k]));
    setDraft(example?sample(ar):fields,example);
    say(t('Request restored. Verify every evidence check again.','استُعيد الطلب. تحقّق من جميع الأدلة من جديد.'));
  });
  tap('word',()=>{
    if(el('word').disabled)return;
    review();
    S.download('SS-Sphere-brief-'+t('EN','AR')+'.docx',briefDocument(latest,ar));
    replace('download-note',t('The Word file contains your entries and the checks you marked. Review it before sharing.','يحتوي ملف وورد على بياناتك وعلامات التحقّق. راجعه قبل مشاركته.'));
  });
  tap('print',()=>window.print());
  if(lifetime.paired&&el('sample').value==='yes'){
    const previous=sample(!ar),current=sample(ar),d=inputs();
    if(B.fields.every(k=>d[k]===previous[k])){
      for(const k of ['goal','test','days'])el(k).value=current[k];
    }else el('sample').value='';
  }
  S.activate(root);review();
  // A fresh history document can recover the brief without its hidden
  // example marker. Derive the marker from the complete draft. Evidence
  // confirmations must never migrate to an unrelated set of facts.
  lifetime.listen?.(window,'pageshow',event=>{
    if(!event.persisted && revision===0)clearProof();
    const d=inputs();
    const example=[sample(false),sample(true)].some(s=>B.fields.every(k=>s[k]===d[k]));
    el('sample').value=example?'yes':'';
    review();
  });
  el('fallback').hidden=true;
  root.classList.add('br-live');
});
