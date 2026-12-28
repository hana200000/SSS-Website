(() => {
  'use strict';
  const scope = document.querySelector('.sp-audit');
  if (!scope) return;
  window.Sphere.activate(scope);
  const $ = key => document.getElementById('au-' + key);
  const ar = document.documentElement.lang === 'ar';
  const text = (english, arabic) => ar ? arabic : english;
  const number = n => n.toLocaleString(ar ? 'ar-SA-u-nu-arab' : 'en-US');
  const blank = text('Unverified','غير مثبت');
  const na = text('Not applicable','لا ينطبق');
  const money = n => n === null ? blank : text('SAR ' + number(n), number(n) + ' ريال');
  const txt = (file,content) => window.Sphere.download(file + '-' + (ar?'AR':'EN') + '.txt','\uFEFF'+content,'text/plain;charset=utf-8');

  // Payments are a fixed fictional case. Keep its evidence separate from the working register.
  const dates = Object.fromEntries(['due','retest','when','later'].map(k=>[k,CalendarDay.optional($(k),ar)]));
  let factSheet = '';
  function updatePayment() {
    const bank = $('bank').value, refund = $('refund').value;
    const both = bank === '0';
    const due = 48000;
    const paid = both ? 2 * due : bank === '1' ? due : null;
    const excess = paid === null ? null : paid - due;
    const returned = both ? [30000,0,48000][Number(refund)] : null;
    const balance = both ? excess - returned : excess;
    const recovery = both ? 100 * returned / excess : 0;
    $('refund-block').hidden = !both;
    $('returned').textContent = both ? money(returned) : bank === '1' ? na : blank;
    for (const [key,n] of Object.entries({balance,paid,owed:due,excess})) $(key).textContent = money(n);
    $('recovery').hidden = !both;
    $('fill').className = recovery === 100 ? 'au-full' : recovery ? 'au-partial' : 'au-zero';
    $('percent').textContent = text(number(recovery)+'% recovered · '+number(100-recovery)+'% open',
      number(recovery)+'٪ مسترد · '+number(100-recovery)+'٪ متبقٍ');
    const conclusion = bank === '2' ?
      text('Two instructions cannot establish settlement. Obtain both bank references, confirm the payee and reconcile the ledger.',
        'أمرا الدفع لا يثبتان السداد. اطلب مرجعي الحوالتين وتحقق من المستفيد وطابق دفتر الأستاذ.') :
      bank === '1' ? text('One payment stands. Check the bank return and ledger reversal, then investigate the second instruction.',
        'بقيت دفعة واحدة. تحقق من الإرجاع البنكي والقيد العكسي ثم افحص سبب صدور أمر الدفع الثاني.') :
      refund === '1' ? text('A promise is still outstanding. Count recovery only after bank and ledger confirmation.',
        'يبقى الوعد مبلغًا مستحقًا. لا تحتسب الاسترداد إلا بعد تأكيده من البنك ودفتر الأستاذ.') :
      refund === '2' ? text('Cash recovery is complete. Retest later payments and overrides before concluding the control works.',
        'اكتمل الاسترداد. أعد اختبار مدفوعات لاحقة وحالات تجاوز الضابط قبل الحكم على فاعليته.') :
      text('The percentages use the excess payment. The open balance is exposure. Establish any loss separately.',
        'أساس النسب هو المبلغ الزائد. الرصيد المتبقي تعرّض مالي، وإثبات الخسارة يتطلب تقييمًا مستقلًا.');
    $('lesson').textContent = conclusion;
    $('finance').disabled = $('due').disabled = !both || balance === 0;
    const selected = field => $(field).selectedOptions[0].textContent;
    factSheet = [
      text('Exercise B21 · Two instructions for one invoice','تمرين ب٢١ · أمرا دفع لفاتورة واحدة'),
      selected('bank'), ...(both ? [selected('refund')] : []),
      ...Array.from(scope.querySelectorAll('.au-result dl div'), div => div.firstElementChild.textContent+' · '+div.lastElementChild.textContent),
      text('Outstanding recovery','المتبقي للتحصيل')+' · '+money(balance)
    ].join('\n');
    const calendar = {due:dates.due(),retest:dates.retest()};
    const read = key => (calendar[key]??$(key).value.trim()) || text('To assign','لم يُحدّد');
    $('finding').value = [
      factSheet, conclusion, '',
      ...(both && balance>0 ? [text('Verify recovery','التحقق من الاسترداد')+' · '+read('finance')+' · '+read('due')] : []),
      text('Investigate the trigger and retest later payments, including overrides','فحص السبب وإعادة اختبار مدفوعات لاحقة تشمل حالات التجاوز')+' · '+read('owner')+' · '+read('retest'),
      text('For review. Verify the evidence and applicable control before issuing any finding.','للمراجعة. تحقق من الأدلة والضابط المنطبق قبل إصدار أي ملاحظة.')
    ].join('\n');
  }
  for (const k of ['bank','refund','finance','owner','due','retest']) {
    $(k).addEventListener('input',updatePayment);
    $(k).addEventListener('change',updatePayment);
  }
  updatePayment();
  $('note').onclick = () => {
    updatePayment();
    txt('SS-Sphere-B21',$('finding').value);
  };
  $('prompt').onclick = () => window.Sphere.copy(text(
    'Review this fictional payment case. Reconcile amounts using only the evidence below. Separate instructions from settlements, promised refunds from verified receipts, exposure from loss, and recovery from control repair. Show the calculation, missing facts and a proposed retest in a short table. Cite each supporting line. Do not infer intent, close a finding or authorize a payment.',
    'راجع حالة السداد الافتراضية التالية وفق الأدلة الواردة فقط. فرّق بين أمر الدفع والتسوية، والوعد بالرد والاسترداد المثبت، والتعرّض والخسارة، والتحصيل وإصلاح الضابط. اعرض الحساب والحقائق الناقصة وإعادة الاختبار المقترحة في جدول موجز مع الإحالة إلى السطر الداعم. لا تفترض القصد أو تغلق ملاحظة أو تعتمد دفعة.'
  )+'\n\n'+factSheet,$('prompt'));

  // One editor for all 72 entries. Never persist workpaper data to browser storage or URLs.
  const records = Array.from(scope.querySelectorAll('[data-check]'), row=>({
    code: row.dataset.check, stage: row.dataset.stage, row,
    toggle: row.querySelector('.au-toggle'), title: row.querySelector('.au-label').textContent,
    pill: row.querySelector('.au-pill')
  }));
  const keys = ['result','ref','test','action','who','when','later'];
  const labels = keys.map(k=>scope.querySelector('label[for="au-'+k+'"]').textContent);
  const statuses = Array.from($('result').options, option=>option.textContent);
  const empty = () => Object.fromEntries(records.map(({code})=>[code, ['0','','','','','','']]));
  let data = empty(), open = null, revision = 0;
  // Keep the original bidi text for the reviewer. Direction and joining
  // marks on their own are not evidence or an exclusion explanation.
  const present = s => /[^\s\p{Default_Ignorable_Code_Point}\p{M}\p{Cc}\u0640]/u.test(s);
  const complete = ([result,ref,note]) => result !== '0' && present(note) && (result === '4' || present(ref));
  const partial = text('Incomplete','غير مكتمل');
  const yes = text('Documented','موثّق');
  function updateCount() {
    const values = Object.values(data);
    const done = values.filter(complete).length;
    const flagged = values.filter(item => item[0] === '2').length;
    const missing = values.filter(item => item[0] === '3').length;
    const exclusions = values.filter(item => item[0] === '4').length;
    $('progress').value = done;
    $('summary').textContent = [
      number(done)+' / '+number(records.length)+' '+text('documented','موثّق'),
      number(flagged)+' '+text('exceptions','استثناء'),
      number(missing)+' '+text('inconclusive','بأدلة غير كافية'),
      number(exclusions)+' '+text('excluded','مستبعد')
    ].join(' · ');
  }
  function refresh(record) {
    const item = data[record.code];
    const done = complete(item);
    record.row.dataset.result = item[0];
    record.row.classList.toggle('au-ready',done);
    record.pill.textContent = statuses[item[0]] +
      (done ? ' · '+yes : item[0] !== '0' ? ' · '+partial : '');
    if (open === record) $('state').textContent = done ? yes :
      item[0] === '4' ? text('Explain the exclusion.','اذكر مبرر الاستبعاد.') :
      text('Choose a result and add a reference and note.','اختر النتيجة وأضف المرجع والملاحظة.');
  }
  function close() {
    if (!open) return;
    open.toggle.setAttribute('aria-expanded','false');
    $('editor').hidden = true;
    open = null;
  }
  function edit(record) {
    close();
    open = record;
    keys.forEach((key,i)=>{ $(key).value = data[record.code][i]; });
    dates.when();dates.later();
    $('follow').open = data[record.code].slice(3).some(Boolean);
    record.row.appendChild($('editor'));
    $('editor').hidden = false;
    record.toggle.setAttribute('aria-expanded','true');
    refresh(record);
  }
  const normalize = s => s.trim().toLowerCase().replace(/[٠-٩]/g,ch=>String('٠١٢٣٤٥٦٧٨٩'.indexOf(ch)))
    .replace(/[إأآ]/g,'ا').replace(/[\u064b-\u065f\u0670]/g,'');
  function filter() {
    const stage = $('stage').value, outcome = $('filter').value;
    const term = normalize($('query').value).replace(/^([abcابج])\s*(\d{1,2})$/,(_,stage,num)=>
      ({ا:'a',ب:'b',ج:'c'}[stage]||stage)+num.padStart(2,'0'));
    let shown = 0;
    for (const record of records) {
      const item = data[record.code];
      const visible = (stage === 'all' || stage === record.stage) &&
        (outcome === 'all' || outcome === item[0] || (outcome === 'todo' && !complete(item))) &&
        (!term || normalize(record.toggle.firstElementChild.textContent+' '+record.title).includes(term));
      record.row.hidden = !visible;
      if (visible) shown++;
    }
    $('count').textContent = shown ? number(shown) + text(' checks shown',' بندًا معروضًا') : text('No matching checks','لا توجد بنود مطابقة');
  }
  function reset(stage='all') {
    $('stage').value=stage;
    $('filter').value='all';
    $('query').value='';
    filter();
  }
  for (const record of records) {
    record.toggle.onclick = () => {
      if (open === record) {
        close();
        filter();
        if (record.row.hidden) $('filter').focus();
      } else {
        const reposition = open && open.code < record.code;
        // Keep the current editor stable during entry. Apply any changes to
        // the previous check when moving straight to a different check.
        if (open) filter();
        edit(record);
        if (reposition) record.toggle.scrollIntoView({block:'nearest'});
      }
    };
  }
  function changed() {
    if (!open) return;
    revision++;
    data[open.code] = keys.map(key=>dates[key]?dates[key]():$(key).value);
    refresh(open);
    updateCount();
    $('loaded').textContent = '';
  }
  $('editor').addEventListener('input',changed);
  $('editor').addEventListener('change',changed);
  $('close').onclick = () => {
    const record = open;
    close();
    filter();
    (record.row.hidden ? $('filter') : record.toggle).focus();
  };
  for (const key of ['stage','filter','query']) $(key).addEventListener(key==='query'?'input':'change', () => {
    close();
    if (key==='query' && $('query').value.trim()) $('stage').value='all';
    filter();
  });
  $('all').onclick = () => { close();reset(); };
  function reveal(hash) {
    const record = records.find(row=>'#check-'+row.code===hash);
    if (!record) return;
    reset(record.stage);
    edit(record);
    record.toggle.focus({preventScroll:true});
    record.toggle.scrollIntoView({block:'start'});
  }
  scope.querySelectorAll('a[href^="#check-"]').forEach(link=>{
    link.addEventListener('click',()=>reveal(link.hash));
  });
  window.addEventListener('hashchange',()=>reveal(location.hash));
  updateCount();
  filter();
  reveal(location.hash);
  // A history traversal can restore fields after load without an input event.
  // Reconcile the visible exercise and filters without storing any evidence.
  window.addEventListener('pageshow',()=>{
    updatePayment();
    filter();
  });

  function exportRows() {
    return records.map(({code,title})=>{
      const item = data[code];
      return [code,title,complete(item)?yes:partial,statuses[item[0]],...item.slice(1)];
    });
  }
  window.Sphere.pair($('csv'), write => write('SS-Sphere-Audit-'+(ar?'AR':'EN')+'.csv',[
    [text('ID','الرمز'),text('Check','البند'),text('Documentation','التوثيق'),...labels],
    ...exportRows()
  ]));
  $('report').onclick = () => {
    const output = [
      text('SS Sphere · Audit review draft','SS Sphere · مسودة مراجعة التدقيق'),
      $('summary').textContent,
      text('Documentation counts include explained exclusions. A reviewer must verify the evidence, severity and follow-up. No assurance opinion is implied.',
        'يشمل التوثيق الاستبعادات المبررة. على المراجع التحقق من الأدلة والأهمية والمتابعة. لا يمثل هذا الملخص رأي تأكيد.'),
      ''
    ];
    exportRows().forEach(([code,title,completion,...values])=>{
      if (data[code][0] === '0' && !data[code].slice(1).some(Boolean)) return;
      output.push(code+' · '+title+' · '+completion);
      values.forEach((value,i)=>{ if (value) output.push(labels[i]+' · '+value); });
      output.push('');
    });
    txt('SS-Sphere-Audit',output.join('\n'));
  };
  // Guard a deliberate locale change without retaining a copy of the evidence.
  let lastExport=0;
  document.querySelectorAll('a.language').forEach(link=>link.addEventListener('click',event=>{
    if(event.defaultPrevented||event.ctrlKey||event.altKey||event.metaKey||event.shiftKey||event.button!==0)return;
    if(revision!==lastExport&&!window.confirm(text('You have unsaved checks. Cancel to save a working copy first, or continue to start with a blank register.','لديك بنود لم تحفظها. ألغِ الانتقال لحفظ نسخة عمل أو تابع لفتح سجل فارغ.')))event.preventDefault();
  }));
  const version = 'ss-sphere-audit-v1';
  $('json').onclick = () => {window.Sphere.download('SS-Sphere-Audit.json',JSON.stringify({version,data},null,2),'application/json');lastExport=revision;};
  // Retain a native local file chooser. Show the full, isolated filename even on narrow screens.
  const picker=$('file');
  $('choose').onclick=()=>picker.click();
  picker.addEventListener('change',()=>{
    $('name').textContent=picker.files[0]?.name||text('No file selected','لم تختر ملفًا');
    $('loaded').textContent='';
  });
  picker.hidden=true;
  $('picker').hidden=false;
  $('load').onclick = async () => {
    const file = $('file').files[0];
    const snapshot = revision;
    try {
      if (!file || file.size>1000000) throw Error();
      const raw = await file.arrayBuffer();
      if (picker.files[0] !== file) return;
      const saved = JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(raw));
      if (saved.version!==version || !saved.data || Object.keys(saved.data).length!==records.length) throw Error();
      const restored = empty();
      for (const {code} of records) {
        const item = saved.data[code];
        if (!Array.isArray(item) || item.length!==keys.length || !item.every((s,i)=>typeof s==='string' && (i===0 || s.length<=$(keys[i]).maxLength))) throw Error();
        if (!/^[0-4]$/.test(item[0])) throw Error();
        if (item.some(s=>s.includes('\0')) || [1,4].some(i=>/[\r\n]/.test(item[i]))) throw Error();
        for (const idx of [5,6]) {
          if (!item[idx]) continue;
          if (CalendarDay.iso(item[idx])!==item[idx]) throw Error();
        }
        restored[code]=item;
      }
      if (snapshot!==revision) {
        $('loaded').textContent = text('The register changed while the file was opening. Your edits were kept.','تغيّر السجل أثناء فتح الملف. احتُفظ بتعديلاتك.');
        return;
      }
      if (Object.values(data).some(item=>item[0]!=='0'||item.slice(1).some(Boolean)) &&
        !window.confirm(text('Replace your current entries with this copy?','هل تريد استبدال المدخلات الحالية بهذه النسخة؟'))) return;
      close();
      data = restored;
      lastExport=++revision;
      records.forEach(refresh);
      updateCount();
      reset();
      $('loaded').textContent = text('Working copy loaded.','فُتحت نسخة العمل.');
    } catch {
      if (picker.files[0] !== file) return;
      $('loaded').textContent = text('Select an intact SS Sphere audit JSON copy. Current entries were kept.',
        'اختر نسخة عمل سليمة من سجل التدقيق بصيغة JSON. بقيت المدخلات الحالية كما هي.');
    }
  };
})();
