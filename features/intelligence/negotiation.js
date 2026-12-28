(() => {
  'use strict';
  const root = document.getElementById('iq-tool');
  if (!root) return;
  const ar = document.documentElement.lang === 'ar';
  const t = (en, arabic) => ar ? arabic : en;
  const $ = id => document.getElementById(id);
  const text = id => $(id).value.trim();
  const digits = str => str.normalize('NFC')
    .replace(/[٠-٩۰-۹]/g, c => String(c.charCodeAt(0) & 15))
    .replace(/٫/g, '.');
  const key = s => s.normalize('NFC').replace(/\s+/g, ' ').toLowerCase();
  const field = (id, label, n = 140, attrs = '') =>
    '<div><label for="' + id + '">' + label + '</label><input dir="auto" type="text" autocomplete="off" id="' + id + '" maxlength="' + n + '" ' + attrs + '></div>';
  const area = (id, label) =>
    '<div><label for="' + id + '">' + label + '</label><textarea dir="auto" id="' + id + '" rows="2" maxlength="420" autocomplete="off"></textarea></div>';
  const pair = (...parts) => '<div class="iq-grid">' + parts.join('') + '</div>';
  const panel = (title, content) => '<section class="iq-panel"><h2>' + title + '</h2>' + content + '</section>';
  const btn = (id, label, main = false, disabled = false) => '<button id="' + id +
    '" type="button"' + (main ? '' : ' class="secondary"') + (disabled ? ' disabled' : '') + '>' + label + '</button>';
  const header = '<div class="iq-actions">' +
    btn('iq-example', t('Try a fictional example', 'جرّب مثالًا افتراضيًا')) +
    btn('iq-clear', t('Clear all', 'مسح الكل')) + '</div>' +
    '<p class="iq-note">' + t(
      'Use anonymous examples. Inputs stay on this page. Your downloaded file includes your entries. Save it before reloading or switching languages.',
      'استخدم بيانات بلا أسماء أو معلومات سرية. تبقى المدخلات في هذه الصفحة، ويتضمن الملف المنزّل البيانات التي أدخلتها. احفظه قبل إعادة التحميل أو تغيير اللغة.') + '</p>' +
    '<p role="status" id="iq-sample"></p>';
  const end = (runLabel, extra = '') => '<div class="iq-actions">' + extra +
    btn('iq-run', runLabel, true) + btn('iq-save', t('Download report (.txt)', 'تنزيل التقرير (\u200e.txt)'), false, true) + '</div>' +
    '<p role="alert" id="iq-warning" class="iq-error"></p><p role="status" id="iq-status"></p>' +
    '<section id="iq-result" class="iq-results" tabindex="-1" hidden></section>';
  let download = '', demo = false;
  const sampleLabel = t('Fictional example, including edits. Clear all to start your own.', 'مثال افتراضي يشمل أي تعديلات. امسح الكل للبدء ببياناتك.');
  function invalidate() {
    const stale = download !== '';
    download = '';
    $('iq-save').disabled = true;
    $('iq-result').hidden = true;
    $('iq-result').replaceChildren();
    $('iq-warning').textContent = '';
    if (stale) $('iq-status').textContent = t('Values changed. Run the review again.', 'تغيّرت المدخلات. أعد المراجعة.');
    root.querySelectorAll('[aria-invalid]').forEach(el => {
      el.removeAttribute('aria-invalid');
      el.removeAttribute('aria-describedby');
    });
  }
  function fail(id, message) {
    const input = $(id);
    const msg = input.labels[0].textContent + ' — ' + message;
    input.setAttribute('aria-invalid', 'true');
    input.setAttribute('aria-describedby', 'iq-warning');
    $('iq-warning').textContent = msg;
    input.focus();
    throw new RangeError(msg);
  }
  function required(id) {
    const v = text(id);
    if (!v || !/[\p{L}\p{N}]/u.test(v)) fail(id, t('Enter a value.', 'أدخل قيمة.'));
    if (/[\u202a-\u202e\u2066-\u2069]/.test(v)) fail(id, t('Remove hidden direction controls.', 'احذف محارف التحكم الخفية في اتجاه النص.'));
    return v.replace(/\s+/g, ' ');
  }
  function show(title, summary, sections) {
    const parent = $('iq-result');
    const node = (tag, value) => {
      const el = document.createElement(tag);
      el.textContent = value;
      if (tag === 'p') el.dir = 'auto';
      parent.appendChild(el);
    };
    node('h2', title);
    if (demo) node('p', sampleLabel);
    node('p', summary);
    const rows = ['SS Sphere • ' + title, demo ? sampleLabel : '', summary];
    for (const [heading, ...lines] of sections) {
      node('h3', heading);
      for (const line of lines) node('p', line);
      rows.push('', heading, ...lines);
    }
    download = rows.join('\r\n');
    $('iq-save').disabled = false;
    parent.hidden = false;
    $('iq-status').textContent = t('Report ready.', 'التقرير جاهز.');
    parent.focus({preventScroll:true});
    $('iq-save').closest('.iq-actions').scrollIntoView({block:'start',behavior:'instant'});
  }
  function wire(filename, example, review, reset = () => {}) {
    const clear = () => {
      invalidate();
      root.querySelectorAll('input,select,textarea').forEach(el => { el.value = ''; });
      $('iq-sample').textContent = '';
      $('iq-status').textContent = '';
      demo = false;
      reset();
    };
    const run = fn => {
      invalidate();
      $('iq-status').textContent = '';
      try { fn(); } catch (error) {
        if (!(error instanceof RangeError) || !$('iq-warning').textContent) throw error;
      }
    };
    root.addEventListener('input', invalidate);
    root.addEventListener('change', invalidate);
    $('iq-clear').addEventListener('click', () => {
      clear();
      $('iq-status').textContent = t('Cleared.', 'تم المسح.');
    });
    $('iq-example').addEventListener('click', () => {
      if (!demo && [...root.querySelectorAll('input,textarea,select')].some(el => el.value.trim()) &&
          !window.confirm(t('Replace your entries with fictional values?', 'هل تريد استبدال مدخلاتك ببيانات افتراضية؟'))) return;
      clear();
      demo = true;
      $('iq-sample').textContent = sampleLabel;
      for (const [id, value] of Object.entries(example)) $(id).value = value;
    });
    $('iq-run').addEventListener('click', () => run(review));
    $('iq-save').addEventListener('click', () => {
      if (!download) return;
      const href = URL.createObjectURL(new Blob(['\uFEFF', download], {type: 'text/plain;charset=utf-8'}));
      const link = document.createElement('a');
      link.href = href;
      link.download = (demo ? 'example-' : '') + 'ss-sphere-' + filename + '-' + (ar ? 'ar' : 'en') + '.txt';
      root.appendChild(link);
      link.click();
      link.remove();
      setTimeout(() => URL.revokeObjectURL(href), 10000);
    });
    return run;
  }

  const choices = (id, label, rows) => '<div><label for="' + id + '">' + label + '</label><select id="' + id + '">' +
    [['', t('Choose', 'اختر')], ...rows].map(([v,display]) => '<option value="' + v + '">' + display + '</option>').join('') + '</select></div>';
  const price = (id, label) => field(id, label, 18, 'inputmode="decimal"');
  root.innerHTML = header +
    panel(t('1. Set the buying objective', '١. حدّد هدف الشراء'),
      '<p>' + t('Use a single scope, term, currency and tax basis. Enter positive totals with up to two decimals. Omit thousands separators. All fields are required except where marked.',
        'وحّد النطاق والمدة والعملة والأساس الضريبي. أدخل إجماليات موجبة بمنزلتين عشريتين على الأكثر دون فواصل الآلاف. جميع الحقول مطلوبة ما لم يُذكر خلاف ذلك.') + '</p>' +
      area('objective', t('Objective, scope, term and tax basis', 'الهدف والنطاق والمدة والأساس الضريبي')) +
      area('source', t('Dated evidence for the quote, spend and service performance', 'مرجع مؤرّخ للعرض والإنفاق وأداء الخدمة')) +
      pair(choices('currency', t('Currency', 'العملة'), [['SAR',t('Saudi riyal (SAR)','ريال سعودي (SAR)')],['USD',t('US dollar (USD)','دولار أمريكي (USD)')],['EUR',t('Euro (EUR)','يورو (EUR)')]]),
        price('quote', t('Supplier quote', 'عرض المورّد')))) +
    panel(t('2. Set buyer limits', '٢. حدّد حدود المشتري'),
      '<p>' + t('Enter your starting offer, preferred total and the most you could pay. Check authority before making any offer.',
        'حدّد عرضك الافتتاحي والإجمالي المستهدف وأقصى مبلغ يمكنك دفعه. تحقّق من الصلاحية قبل تقديم أي عرض.') + '</p>' +
      pair(price('open', t('Opening offer', 'العرض الافتتاحي')), price('target', t('Target', 'المستهدف')),
        price('limit', t('Walk-away ceiling', 'الحد الأعلى للتفاوض')),
        choices('authority', t('Mandate status', 'حالة التفويض'), [
          ['pending',t('Approval pending', 'بانتظار الاعتماد')],
          ['approved',t('Approval documented', 'اعتماد موثّق')]])) +
      field('author-ref', t('Approval reference or outstanding approval and owner', 'مرجع الاعتماد أو الموافقة المعلّقة والمسؤول عنها'))) +
    panel(t('3. Check the alternative', '٣. تحقّق من البديل'),
      area('alternative',t('Best alternative if no deal is reached, including timing and feasibility', 'أفضل بديل إذا تعذّر الاتفاق مع توقيته وإمكانية تنفيذه')) +
      pair(choices('validation',t('Alternative status','حالة البديل'),[
        ['unverified',t('Hypothesis only','افتراض غير موثّق')],
        ['confirmed',t('Comparable terms verified','تم التحقق من تكافؤ الشروط')]]),
        price('fallback',t('Alternative cost including transition (optional if unverified)','تكلفة البديل شاملة الانتقال (اختيارية إن لم يُوثّق)'))) +
      field('alt-ref',t('Alternative evidence or open question','دليل البديل أو السؤال المعلّق'))) +
    panel(t('4. Plan one conditional trade', '٤. خطّط لتبادل مشروط'),
      '<p>' + t('These are proposals only. Include any extra cost of your concession in the conditional total.',
        'هذه مقترحات فقط. أدرج أي تكلفة إضافية لتنازلك في الإجمالي المشروط.') + '</p>' +
      pair(field('give',t('What could you offer?', 'ما التنازل الممكن؟')),field('get',t('What must you receive in return?', 'ما المقابل المطلوب؟')),
        price('trade',t('Conditional total after the trade', 'الإجمالي المشروط بعد التبادل')),
        field('trade-owner',t('Required approval and decision date', 'الموافقة المطلوبة وتاريخ القرار'))) +
      area('ask', t('What question would test the supplier’s assumptions?', 'ما السؤال الذي تختبر به افتراضات المورّد؟'))) +
    end(t('Prepare my negotiation brief', 'إعداد موجز التفاوض'));

  // Keep every comparison in minor units. Display rounding cannot move the ceiling.
  function amount(id) {
    const raw = digits(text(id));
    if (!/^[0-9]{1,12}(?:\.[0-9]{1,2})?$/.test(raw))
      fail(id, t('Use up to 12 whole digits and 2 decimal places, without grouping.',
        'استخدم حتى 12 رقمًا صحيحًا ومنزلتين عشريتين دون فواصل الآلاف.'));
    const [whole, fraction = ''] = raw.split('.');
    const units = BigInt(whole) * 100n + BigInt(fraction.padEnd(2,'0'));
    if (units === 0n) fail(id, t('Use a positive amount.', 'أدخل مبلغًا موجبًا.'));
    return units;
  }
  function review() {
    const objective = required('objective'), source = required('source'), currency = required('currency');
    const money = n => '\u2066' + currency + ' ' + (n / 100n).toLocaleString('en-US') + '.' + String(n % 100n).padStart(2, '0') + '\u2069';
    const quote = amount('quote'), open = amount('open'), target = amount('target'), limit = amount('limit');
    if (open > target) fail('open', t('The opening offer cannot exceed the target.', 'لا يمكن أن يتجاوز العرض الافتتاحي المستهدف.'));
    if (target > limit) fail('limit', t('The ceiling cannot be lower than the target.', 'لا يمكن أن يقل الحد الأعلى عن المستهدف.'));
    const approved = required('authority') === 'approved', mandate = required('author-ref');
    const alternative = required('alternative'), confirmed = required('validation') === 'confirmed';
    const alternativePrice = confirmed || text('fallback') ? amount('fallback') : null;
    const evidence = required('alt-ref'), give = required('give'), get = required('get');
    if (key(give) === key(get)) fail('get',t('Specify a separate commitment in return.', 'حدّد مقابلًا مختلفًا للتنازل.'));
    const trade = amount('trade');
    if (trade > limit) fail('trade',t('This exceeds the ceiling. Revise the trade or obtain a new mandate first.', 'يتجاوز هذا المبلغ الحد الأعلى. عدّل التبادل أو احصل أولًا على تفويض جديد.'));
    if (trade < open) fail('trade',t('A buyer concession cannot be less than the opening offer in this model.', 'لا يمكن أن يقل مبلغ التنازل عن العرض الافتتاحي في هذا النموذج.'));
    const owner = required('trade-owner'), ask = required('ask');
    const gap = quote > target ? t('Reduction needed to reach target · ', 'الخفض اللازم لبلوغ المستهدف · ') + money(quote - target)
      : t('The quote already meets the price target. Check scope before proposing any increase.', 'العرض ضمن السعر المستهدف بالفعل. تحقّق من النطاق قبل اقتراح أي زيادة.');
    const boundary = quote > limit ? t('Quote exceeds the ceiling by ', 'يتجاوز العرض الحد الأعلى بمقدار ') + money(quote - limit) +
      t('. Do not commit on these terms.', '. لا تلتزم بهذه الشروط.') :
      t('Quote is within the price ceiling. Review quality and delivery separately.', 'العرض ضمن الحد الأعلى للسعر. راجع الجودة والتسليم على حدة.');
    const status = approved ?
      t('Approval reported by the user. Verify authority and conditions before any commitment.', 'أفاد المستخدم بتوثيق الاعتماد. تحقّق من الصلاحيات والشروط قبل أي التزام.') :
      t('Approval pending. Hold any offer until the mandate is confirmed.', 'الموافقة معلّقة. لا تقدّم أي عرض حتى تأكيد التفويض.');
    const fallback = !confirmed ?
      t('Unverified. Do not present this scenario as a competing offer.', 'البديل غير موثّق. لا تعرض هذا السيناريو على أنه عرض منافس.') :
      quote === alternativePrice ?
        t('The alternative matches the quoted total. Compare non-price terms.', 'يتساوى إجمالي البديل مع العرض. قارن الشروط الأخرى.') :
        quote > alternativePrice ?
          t('Alternative below quote by ', 'يقل البديل عن العرض بمقدار ') + money(quote - alternativePrice) :
          t('Alternative above quote by ', 'يزيد البديل على العرض بمقدار ') + money(alternativePrice - quote);
    const tradeCheck = trade > quote ?
      t('Review this trade. It exceeds the current quote. Do not volunteer a price increase.', 'راجع هذا التبادل فهو يتجاوز العرض الحالي. تجنّب المبادرة بزيادة السعر.') :
      trade > target ?
        t('The trade exceeds the target by ', 'يتجاوز التبادل المستهدف بمقدار ') + money(trade - target) :
        t('The trade stays within target.', 'التبادل ضمن المستهدف.');
    const sections = [
      [t('Negotiating position','الموقف التفاوضي'),objective,source,
        t('Quoted total · ', 'إجمالي العرض · ') + money(quote),gap,boundary],
      [t('Confidential buyer limits','حدود المشتري السرية'),
        t('Opening offer · ', 'العرض الافتتاحي · ') + money(open),
        t('Target · ', 'المستهدف · ') + money(target),
        t('Ceiling · ', 'الحد الأعلى · ') + money(limit),mandate],
      [t('Alternative to an agreement','البديل عند تعذّر الاتفاق'),alternative,evidence,
        ...(alternativePrice === null ? [] : [(confirmed ? t('Comparable cost · ', 'التكلفة المقارنة · ') : t('Unverified estimate · ', 'تقدير غير موثّق · ')) + money(alternativePrice)]),
        fallback],
      [t('Proposed trade only','تبادل مقترح فقط'),
        t('Offer · ', 'التنازل · ') + give,t('Only in exchange for · ', 'مقابل · ') + get,
        t('Conditional total · ', 'الإجمالي المشروط · ') + money(trade),tradeCheck,
        t('Remaining headroom to ceiling · ', 'المتبقي حتى الحد الأعلى · ') + money(limit - trade),
        t('Approval and timing · ', 'الاعتماد والتوقيت · ') + owner],
      [t('At the table','على طاولة التفاوض'),ask,
        t('These differences are negotiation scenarios. No savings are realised and no commitment has been sent.',
          'هذه الفروق سيناريوهات تفاوضية. لم تتحقق وفورات ولم يُرسَل أي التزام.')]
    ];
    show(t('Private negotiation brief','موجز تفاوض سري'), status, sections);
    if (!approved) {
      ssStudioNext($('authority'), t('Review the mandate', 'راجع التفويض'),
        t('Confirm the scope and limits of your authority with the approver before making any offer.',
          'تأكّد من نطاق التفويض وحدوده مع صاحب الصلاحية قبل تقديم أي عرض.'));
    } else {
      ssStudioNext('lab/#cost', t('Compare life-cycle costs', 'قارن تكاليف دورة الحياة'),
        t('Test how transition, operating and exit costs affect the value of each alternative.',
          'اختبر أثر تكاليف الانتقال والتشغيل وإنهاء التعاقد على قيمة كل بديل.'));
    }
  }
  wire('negotiation', {
    objective:t('One year of maintenance for ten lifts. Include callouts and parts. Compare totals before VAT.',
      'صيانة عشرة مصاعد لسنة شاملة البلاغات وقطع الغيار. قارن الإجماليات قبل ضريبة القيمة المضافة.'),
    source:t('Training records • 7 May 2027. Quote A-01, invoice summary 18 and service log 7.',
      'سجلات تدريبية • 7 مايو 2027. عرض A-01 وملخص الفواتير 18 وسجل الخدمة 7.'),
    currency:'SAR', quote:'1150000', open:'1080000',target:'1100000',limit:'1130000',
    authority:'pending', 'author-ref':t('Finance to confirm training scenario B-17.', 'بانتظار تأكيد المالية للسيناريو التدريبي B-17.'),
    alternative:t('Change provider at expiry after a four-week mobilisation.', 'تغيير المورّد عند نهاية العقد بعد أربعة أسابيع من التجهيز.'),
    validation:'confirmed', fallback:'1170000', 'alt-ref':t('Training file B-02 • SAR 1,080,000 plus SAR 90,000 handover.', 'ملف تدريبي B-02 • 1,080,000 ريال إضافة إلى 90,000 ريال للانتقال.'),
    give:t('Offer fixed monthly access windows.', 'تخصيص فترات دخول شهرية ثابتة.'),
    get:t('Include repeat repairs at no extra charge for 30 days.', 'إعادة الإصلاح دون رسوم إضافية لمدة 30 يومًا.'),
    trade:'1110000', 'trade-owner':t('Facilities director review by 20 May 2027.', 'مراجعة مدير المرافق بحلول 20 مايو 2027.'),
    ask:t('Which callouts and replacement parts are excluded?', 'ما البلاغات وقطع الغيار المستثناة؟')
  }, review);
})();
