/* Review the original phrases locally. Only fixed questions may be exported. */
(window.SSLanguage?.init||(start=>start({paired:false})))(lifetime=>{
  'use strict';
  const root=document.querySelector('.sp-wording');
  if(!root)return;
  const ar=document.documentElement.lang==='ar',S=window.Sphere;
  const t=(en,arabic)=>ar?arabic:en;
  const n=value=>value.toString().replace(/\d/g,d=>ar?'٠١٢٣٤٥٦٧٨٩'[d]:d);
  const el=id=>root.querySelector('#wd-'+id);
  const txt=(id,value)=>{el(id).textContent=value;};
  const click=(id,handler)=>el(id).addEventListener('click',handler);
  const focus=target=>{target.focus({preventScroll:true});target.scrollIntoView({block:'start',behavior:'instant'});};
  const node=(tag,style,text)=>{
    const e=document.createElement(tag);
    if(style)e.className=style;
    if(text)e.textContent=text;
    return e;
  };
  const fields=['en','ar'];
  const example=()=>fields.every(k=>el(k).value===el(k).defaultValue);
  const blank=()=>fields.every(k=>!el(k).value.trim());
  const errors={
    empty:t('Enter an excerpt to compare.','أدخل النص المطلوب مقارنته.'),
    direction:t('Remove hidden formatting characters. Paste plain text or retype the clause.','احذف محارف التنسيق الخفية. الصق النص دون تنسيق أو أعد كتابة البند.'),
    language:t('Check the language of this excerpt.','تأكّد من لغة النص في هذا الحقل.'),
    long:t('Shorten the excerpt to 1,200 characters or fewer.','اختصر النص إلى ١٬٢٠٠ حرف أو أقل.')
  };
  const categories={
    duty:[t('Obligation or permission','إلزام أم إذن؟'),
      t('Is the action required, optional, recommended or prohibited in each version?',
        'هل الفعل واجب أم اختياري أم مستحب أم محظور في كل نسخة؟')],
    party:[t('Responsible party','الطرف المسؤول'),
      t('Who must act, and who has the right to accept or reject the result?',
        'من عليه التنفيذ، ومن يملك حق قبول النتيجة أو رفضها؟')],
    event:[t('Required action','الفعل المطلوب'),
      t('Which event satisfies the obligation, and what record proves it happened?',
        'ما الفعل الذي يفي بالالتزام؟ وما المستند الذي يثبت حصوله؟')],
    deadline:[t('Deadline','الموعد'),
      t('From which date do we count, and is the event due before, on or no later than the stated day?',
        'من أي تاريخ يبدأ العدّ؟ وهل يلزم التنفيذ قبل اليوم المحدد أم فيه أم في موعد أقصاه ذلك اليوم؟')],
    period:[t('Time period','المدة'),
      t('When does the period start and end? Are these working days or calendar days?',
        'متى تبدأ المدة وتنتهي؟ وهل تُحسب بأيام العمل أم بالأيام التقويمية؟')],
    quantity:[t('Quantity and unit','الكمية والوحدة'),
      t('Do both versions specify the same quantity, unit and pack size for the same item?',
        'هل تتطابق الكمية ووحدة القياس وحجم العبوة للصنف نفسه في النسختين؟')],
    amount:[t('Price or percentage','المبلغ أو النسبة'),
      t('Do the amount, currency, decimal separator, tax treatment and percentage basis agree?',
        'هل يتطابق المبلغ والعملة والفاصل العشري والمعالجة الضريبية وأساس احتساب النسبة؟')],
    other:[t('Other figures','أرقام أخرى'),
      t('What does each remaining figure refer to? Confirm dates, calendars, references and units.',
        'إلى ماذا يشير كل رقم متبقٍ؟ تحقّق من التواريخ والتقويم وأرقام المراجع والوحدات.')],
    condition:[t('Conditions and exceptions','الشروط والاستثناءات'),
      t('Which conditions or exceptions change the obligation or the deadline in either version?',
        'ما الشروط أو الاستثناءات التي تغيّر الالتزام أو موعد تنفيذه في أي من النسختين؟')]
  };
  const states={
    missing:t('Found on one side','رُصد في نص واحد'),
    different:t('Different cues','دلالات مختلفة'),
    check:t('Check in context','راجع السياق'),
    similar:t('Similar cues','دلالات متقاربة')
  };
  const always=[
    t('Does either version omit a qualification, exception, definition or attachment?',
      'هل أغفلت أي نسخة قيدًا أو استثناءً أو تعريفًا أو مرفقًا؟'),
    t('Which approved text governs if the versions differ, and who will record the clarification?',
      'أي نص معتمد يُرجع إليه عند الاختلاف؟ ومن سيوثّق الإيضاح؟')
  ];
  let active=null,questions=[];
  const refresh=()=>{
    txt('title',example()?t('Example clause','بند تجريبي'):t('Your excerpts','النصّان'));
    el('reset').hidden=example();
    el('clear').disabled=blank();
    for(const key of fields){
      const length=el(key).value.length;
      txt('length-'+key,n(length)+t(' / 1,200',' من ١٬٢٠٠'));
      el('length-'+key).classList.toggle('wd-long',length>Wording.limit);
    }
  };
  const clean=()=>{
    active=null;questions=[];
    el('checked').checked=false;
    el('results').hidden=true;
    for(const k of ['summary','result','list','questions','notice'])el(k).replaceChildren();
    for(const k of fields){
      el(k).removeAttribute('aria-invalid');
      txt('error-'+k,'');
    }
    refresh();
  };
  function edit(){
    const had=!!active;
    clean();
    if(had)txt('notice',t('The excerpts changed. Compare again for current results.','تغيّر النص. أعد المقارنة لعرض النتيجة الحالية.'));
  }
  function reset(load){
    if(!blank()&&!example()&&!window.confirm(t('Replace both excerpts? Your edits will be lost.','هل تريد استبدال النصّين؟ ستفقد تعديلاتك.')))return;
    for(const k of fields)el(k).value=load?el(k).defaultValue:'';
    el('context').checked=false;
    clean();
    focus(el('en'));
  }
  function sourcePanel(key,items){
    const panel=node('div','wd-source');
    const label=key==='en'?t('English','الإنجليزية'):t('Arabic','العربية');
    panel.append(node('strong','wd-name',label));
    if(!items.length){
      panel.append(node('p','wd-none',t('No phrase recognized','لم ترصد الأداة عبارة')));
      return panel;
    }
    const list=node('ul');
    list.setAttribute('role','list');
    const value=el(key).value,around=el('context').checked;
    for(const item of items.slice(0,6)){
      const entry=node('li');
      entry.dir=key==='en'?'ltr':'rtl';entry.lang=key;entry.translate=false;
      if(around){
        const left=value.slice(0,item.start).split(/\s+/u);
        if(left.length>6)entry.append('… ');
        entry.append(left.slice(-6).join(' '));
      }
      entry.append(node('mark','',item.text));
      if(around){
        const right=value.slice(item.end).split(/\s+/u);
        entry.append(right.slice(0,6).join(' '));
        if(right.length>6)entry.append(' …');
      }
      list.append(entry);
    }
    panel.append(list);
    if(items.length>6)panel.append(node('p','wd-none',
      t('Showing 6 of '+n(items.length)+'. Review all occurrences in the original.',
        'عرض ٦ من '+n(items.length)+' عبارات. راجع جميع المواضع في النص الأصلي.')));
    return panel;
  }
  function evidence(){
    if(!active)return;
    const section=node('div','wd-comparisons');
    for(const row of active.rows){
      const [title,question]=categories[row.key];
      const article=node('article','wd-row');
      article.dataset.result=row.result;
      article.dataset.key=row.key;
      const h=node('h3','',title);
      const heading=node('div','wd-heading');
      heading.append(h,node('span','wd-status',states[row.result]));
      const sides=node('div','wd-columns');
      sides.append(sourcePanel('en',row.from),sourcePanel('ar',row.to));
      article.append(heading,sides);
      if(row.result!=='similar')article.append(node('p','wd-ask',question));
      section.append(article);
    }
    el('list').replaceChildren(section);
  }
  function review(move){
    clean();
    const data=Wording.compare(el('en').value,el('ar').value);
    if(data.errors){
      let first;
      data.errors.forEach((value,i)=>{
        if(!value)return;
        const k=fields[i];
        first??=el(k);
        txt('error-'+k,errors[value]);
        el(k).setAttribute('aria-invalid','true');
      });
      if(move)focus(first);
      return;
    }
    active=data;
    const total=n(data.rows.length),flag=n(data.flags);
    txt('result',!data.rows.length?t('No common terms recognized','لم نرصد ألفاظًا من القائمة'):
      data.flags?t('Review first · '+flag+' of '+total,'أولويات المراجعة · '+flag+' من '+total):
      t('Similar cues still need review','الدلالات المتقاربة تحتاج إلى مراجعة'));
    txt('summary',!data.rows.length?
      t('The rules found no cues in these excerpts. Read both texts in full. No conclusion is possible.',
        'لم ترصد القواعد أي دلالة في هذين النصّين. اقرأ النسختين كاملتين، فلا يمكن استخلاص نتيجة.'):
      t('The highlighted phrases are the exact matches found by the rules. Check the originals for meaning, omissions and exceptions even when the cues look similar.',
        'العبارات المظللة من النصّين كما وردت. راجع المعنى وأي حذف أو استثناء في الأصلين حتى عند تقارب الدلالات.'));
    el('switch').hidden=!data.rows.length;
    evidence();
    questions=data.rows.filter(row=>row.result!=='similar').map(row=>categories[row.key][1]).concat(always);
    el('questions').replaceChildren(...questions.map(q=>node('li','',q)));
    el('checked').checked=true;
    el('results').hidden=false;
    if(move)focus(el('result'));
  }
  function exportQuestions(copy){
    if(!active)return;
    const text=[el('next').textContent,'',...questions.map((q,i)=>n(i+1)+'. '+q)].join('\r\n');
    if(copy)S.copy(text,el('copy'));
    else S.download('SS-Sphere-wording-'+t('EN','AR')+'.txt','\ufeff'+text+'\r\n');
  }
  for(const k of fields)el(k).addEventListener('input',edit);
  click('check',()=>review(true));click('clear',()=>reset(false));click('reset',()=>reset(true));
  click('back',()=>focus(el(ar?'ar':'en')));
  click('copy',()=>exportQuestions(true));click('save',()=>exportQuestions(false));
  el('context').addEventListener('change',evidence);
  S.activate(root);
  el('fallback').hidden=true;
  if(el('checked').checked)review(false);
  else clean();
  lifetime.listen?.(window,'pageshow',e=>{
    if(e.persisted){if(el('checked').checked)review(false);else clean();}
  });
});
