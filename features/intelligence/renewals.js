// SS Sphere · renewal planning. Local calendar arithmetic, no notices or integrations.
(() => {
  'use strict';
  const root = document.getElementById('iq-tool');
  if (!root) return;
  const ar = document.documentElement.lang === 'ar';
  const t = (en, arabic) => ar ? arabic : en;
  const by = id => document.getElementById('iq-' + id);
  const labels = {
    ref: t('Contract alias', 'رمز العقد'),
    supplier: t('Supplier alias','رمز المورّد'),
    owner: t('Decision owner · use a role', 'صاحب القرار · المسمى الوظيفي'),
    clause: t('Renewal clause and source version', 'بند التجديد ونسخة المصدر'),
    amendments: t('Changes to dates or notice terms', 'التعديلات على المواعيد أو شروط الإشعار'),
    addendum: t('Controlling amendment and clause', 'التعديل الحاكم ورقم البند'),
    end: t('Current term end', 'نهاية المدة السارية'),
    basis: t('Notice rule in the contract', 'قاعدة الإشعار الواردة في العقد'),
    offset: t('Full calendar days before term end', 'عدد الأيام التقويمية الكاملة قبل نهاية المدة'),
    fixed: t('Explicit notice date in the clause', 'تاريخ الإشعار الصريح في البند'),
    lead: t('Internal review lead time in calendar days', 'مهلة المراجعة الداخلية بالأيام التقويمية'),
    service: t('Service evidence and decision to prepare', 'دليل أداء الخدمة والقرار المطلوب تحضيره')
  };
  const unknown = t('Choose one', 'اختر أحد الخيارات');
  const options = {
    amendments: [
      ['', unknown], ['none', t('Checked · no applicable change', 'تم التحقق ولا يوجد تعديل مؤثر')],
      ['applied', t('Checked · current amendment applied', 'تم التحقق وأُخذ التعديل الساري بالحسبان')],
      ['pending', t('Not checked or conflicting', 'لم يُراجَع أو توجد تعارضات')]
    ],
    basis: [
      ['', unknown], ['calendar', t('Subtract a whole number of calendar days', 'طرح عدد صحيح من الأيام التقويمية')],
      ['fixed', t('Use an explicit date from the clause', 'تاريخ محدد صراحة في البند')],
      ['other', t('Working days, months or a different rule', 'أيام عمل أو أشهر أو قاعدة أخرى')]
    ]
  };
  const field = (key, type = 'text') => {
    const id = 'iq-' + key;
    const attr = ' id="' + id + '" required';
    const control = options[key]
      ? '<select' + attr + '>' + options[key].map(([k,label]) => '<option value="' + k + '">' + label + '</option>').join('') + '</select>'
      : type === 'date'
        ? '<input' + attr + ' type="date" dir="ltr" placeholder="YYYY-MM-DD" min="1900-01-01" max="9999-12-31">'
        : type === 'number'
          ? '<input' + attr + ' type="text" dir="ltr" inputmode="numeric" maxlength="8" placeholder="0">'
          : '<input' + attr + ' type="text" dir="auto" maxlength="160">';
    return '<div id="' + id + '-field"><label for="' + id + '">' + labels[key] + '</label>' + control + '</div>';
  };
  root.innerHTML = '<form novalidate autocomplete="off">' +
    '<div class="iq-actions"><button class="secondary" type="button" id="iq-example">' + t('Try an example','جرّب مثالًا') +
    '</button><button class="secondary" type="button" id="iq-clear">' + t('Clear plan','امسح الخطة') + '</button></div>' +
    '<p>' + t('Use aliases and short references only. All visible fields are required. Work stays on this page until you leave. Save a copy before switching languages.',
    'استخدم رموزًا ومراجع مختصرة فقط. جميع الحقول الظاهرة مطلوبة. تُمحى البيانات عند مغادرة الصفحة، فاحتفظ بنسخة قبل تبديل اللغة.') + '</p>' +
    '<p class="iq-note" id="iq-demo" hidden>' + t('Fictional contract · edits stay in example mode. Clear to start your own plan.', 'عقد افتراضي · تظل التعديلات ضمن المثال. امسح الخطة لتبدأ ببياناتك.') + '</p>' +
    '<section class="iq-panel"><h2>' + t('Which terms apply?', 'ما الشروط السارية؟') + '</h2><div class="iq-grid">' +
    field('ref') + field('supplier') + field('owner') + field('clause') + field('amendments') + field('addendum') + field('service') + '</div></section>' +
    '<section class="iq-panel"><h2>' + t('Work back from the contract', 'احسب المواعيد من واقع العقد') + '</h2><p>' +
    t('Use Gregorian dates. The calculation subtracts days without counting the end date. No adjustments for weekends, holidays, time of receipt or delivery method.',
    'استخدم التاريخ الميلادي. يُطرح عدد الأيام دون احتساب تاريخ النهاية. لا تُعدّل النتيجة لعطل نهاية الأسبوع أو الإجازات أو ساعة الاستلام أو وسيلة الإبلاغ.') +
    '</p><div class="iq-grid">' + field('end', 'date') + field('basis') + field('offset','number') + field('fixed','date') + field('lead','number') +
    '</div><p>' + t('Enter whole days from 0 to 36,500, without separators. The internal lead time is your planning margin.',
    'أدخل عددًا صحيحًا من ٠ إلى ٣٦٥٠٠ دون فواصل. مهلة المراجعة الداخلية هامش تختاره للتخطيط.') +
    '</p><div class="iq-actions"><button id="iq-run" type="submit">' + t('Build my calendar','أنشئ جدول المواعيد') + '</button></div>' +
    '<p id="iq-error" class="iq-error" role="alert"></p></section></form>' +
    '<p id="iq-status" role="status"></p><section id="iq-result" class="iq-results" hidden tabindex="-1">' +
    '<h2>' + t('Renewal milestones', 'مواعيد التجديد') + '</h2><div id="iq-dates" class="iq-grid"></div>' +
    '<p id="iq-method"></p><p id="iq-action"></p><p id="iq-limits">' +
    t('Confirm the clause, amendments, exact cut-off, receipt conditions and authority before acting. The calendar file contains only an all-day internal review event. Import it once. No legal notice is sent and no renewal is authorised.',
    'تحقق من البند والتعديلات وساعة الإقفال وشروط الاستلام والصلاحيات قبل التصرف. ملف التقويم يتضمن موعد مراجعة داخليًا ليوم كامل فقط. استورده مرة واحدة. لا يُرسَل إشعار تعاقدي ولا يُعتمَد التجديد.') +
    '</p><div class="iq-actions"><button id="iq-save" type="button">' + t('Download plan (.txt)','تنزيل الخطة (\u200e.txt)') +
    '</button><button id="iq-calendar" class="secondary" type="button">' + t('Download review event (.ics)','تنزيل موعد المراجعة (\u200e.ics)') +
    '</button></div></section>';
  const form = root.querySelector('form');
  const val = key => by(key).value.trim();
  const digits = text => text.replace(/[٠-٩۰-۹]/g, ch => String(ch.charCodeAt(0) & 15));
  const number = key => {
    const s = digits(val(key));
    return /^\d{1,8}$/.test(s) && +s <= 36500 ? +s : null;
  };
  const iso = ms => new Date(ms).toISOString().slice(0,10);
  const day = 86400000;
  const earliest = Date.UTC(1900,0,1);
  const parseDate = key => {
    const s = digits(val(key));
    if (!/^\d{4}-\d{2}-\d{2}$/.test(s)) return null;
    const ms = Date.parse(s + 'T00:00:00Z');
    return Number.isFinite(ms) && ms >= earliest && iso(ms) === s ? ms : null;
  };
  let report = '', calendar = '', demo = false;
  function invalidate() {
    report = calendar = '';
    by('result').hidden = true;
    by('save').disabled = by('calendar').disabled = true;
    by('error').textContent = by('status').textContent = '';
    form.querySelectorAll('[aria-invalid]').forEach(n => n.removeAttribute('aria-invalid'));
    for (const [key, visible] of [['addendum', val('amendments') === 'applied'], ['offset',val('basis') === 'calendar'],['fixed',val('basis') === 'fixed']]) {
      by(key + '-field').hidden = by(key).disabled = !visible;
    }
    by('demo').hidden = !demo;
    by('example').disabled = demo || Object.keys(labels).some(k => val(k));
  }
  const fail = (key, message) => {
    by(key).setAttribute('aria-invalid','true');
    by('error').textContent = labels[key] + ' — ' + message;
    by(key).focus();
  };
  const save = (blob, suffix) => {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = (demo ? 'example-' : '') + 'ss-sphere-renewal-' + (ar ? 'ar' : 'en') + suffix;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 60000);
  };
  form.addEventListener('input', invalidate);
  form.addEventListener('change', invalidate);
  by('clear').addEventListener('click', () => {
    form.reset();
    demo = false;
    invalidate();
    by('ref').focus();
  });
  by('example').addEventListener('click', () => {
    const example = {
      ref:'FM-028', supplier:'SUP-B', owner:t('Facilities lead','مسؤول المرافق'),
      clause:t('Version 2 · clause 9','النسخة ٢ · البند ٩'), amendments:'applied',
      addendum:t('Amendment 1 · clause 4','التعديل ١ · البند ٤'),
      end:'2028-03-31', basis:'calendar', offset:'31', lead:'14',
      service:t('Review repeated faults before deciding whether to renew.', 'راجع الأعطال المتكررة قبل اتخاذ قرار التجديد.')
    };
    for (const [key,value] of Object.entries(example)) by(key).value = value;
    demo = true;
    invalidate();
  });
  by('save').addEventListener('click', () => {
    if (report) save(new Blob(['\ufeff',report],{type:'text/plain;charset=utf-8'}),'.txt');
  });
  by('calendar').addEventListener('click', () => {
    if (calendar) save(new Blob([calendar],{type:'text/calendar;charset=utf-8'}),'.ics');
  });
  form.addEventListener('submit', event => {
    event.preventDefault();
    invalidate();
    const dateError = t('Enter a valid Gregorian date between 1900 and 9999.', 'أدخل تاريخًا ميلاديًا صحيحًا من عام ١٩٠٠ إلى عام ٩٩٩٩.');
    const offsetError = t('Enter a whole number of days from 0 to 36,500.', 'أدخل عددًا صحيحًا من الأيام من ٠ إلى ٣٦٥٠٠.');
    for (const key of ['ref','supplier','owner','clause','amendments','addendum','service']) {
      if (by(key).disabled) continue;
      if (!val(key) || /[\u2028-\u202e\u2066-\u2069]/.test(val(key))) {
        return fail(key, t('Enter a clear reference or choose a confirmed option.', 'أدخل مرجعًا واضحًا أو اختر الحالة المؤكدة.'));
      }
      if (key === 'amendments' && val(key) === 'pending') {
        return fail(key, t('Resolve any changes and confirm the governing version before calculating.', 'احسم التعديلات وحدد النسخة الحاكمة قبل الحساب.'));
      }
    }
    const end = parseDate('end');
    if (end === null) return fail('end', dateError);
    const basis = val('basis');
    let notice, method;
    if (basis === 'calendar') {
      const offset = number('offset');
      if (offset === null) return fail('offset', offsetError);
      notice = end - offset * day;
      if (notice < earliest) return fail('offset', dateError);
      method = t('Notice date calculated by subtracting ','حُسب تاريخ الإشعار بطرح ') + offset +
        t(' calendar days from the term end.', ' يومًا تقويميًا من تاريخ انتهاء المدة.');
    } else if (basis === 'fixed') {
      notice = parseDate('fixed');
      if (notice === null) return fail('fixed', dateError);
      if (notice > end) return fail('fixed', t('This planner only supports notice on or before the end of the term.', 'تقتصر الأداة على الإشعار قبل نهاية المدة أو في يوم انتهائها.'));
      method = t('Notice date taken directly from the clause you identified.', 'تاريخ الإشعار مأخوذ مباشرة من البند الذي حددته.');
    } else {
      return fail('basis', t('Only explicit dates or whole calendar days are supported. Have the responsible team resolve other rules before using this planner.', 'تدعم الأداة تاريخًا صريحًا أو عددًا صحيحًا من الأيام التقويمية فقط. اعرض القواعد الأخرى على الفريق المسؤول قبل استخدام الأداة.'));
    }
    const lead = number('lead');
    if (lead === null) return fail('lead', offsetError);
    const review = notice - lead * day;
    if (review < earliest) return fail('lead', dateError);
    const timeline = [
      [t('Internal review', 'المراجعة الداخلية'), iso(review), 'review-date'],
      [t('Notice deadline', 'آخر موعد للإشعار'), iso(notice), 'notice-date'],
      [labels.end, iso(end), 'term-end']
    ];
    by('dates').replaceChildren();
    for (const [label,date,key] of timeline) {
      const row = document.createElement('p');
      const dateText = document.createElement('bdi');
      dateText.id = 'iq-' + key;
      dateText.dir = 'ltr';
      dateText.textContent = date;
      const caption = document.createElement('strong');
      caption.textContent = label;
      row.append(caption, document.createElement('br'), dateText);
      by('dates').append(row);
    }
    by('method').textContent = method + ' ' + t('Review margin in days','هامش المراجعة بالأيام') + ' · ' + lead;
    by('action').textContent = val('owner') + ' — ' + val('service');
    const lines = [
      t('SS Sphere | Renewal plan · proposed dates', 'SS Sphere | خطة التجديد · مواعيد مقترحة'),
      demo ? by('demo').textContent.split('·')[0] : '',
      ...['ref','supplier','owner','clause','amendments','addendum','service'].filter(k => !by(k).disabled)
        .map(k => labels[k] + ' — ' + (k === 'amendments' ? by(k).selectedOptions[0].textContent : val(k))),
      ...timeline.map(([label,date]) => label + ' — ' + date),
      by('method').textContent, by('limits').textContent
    ];
    report = lines.filter(Boolean).join('\r\n') + '\r\n';
    // An all-day event with no alarm, participants, identifying data or outgoing invitation.
    const uid = Array.from(crypto.getRandomValues(new Uint32Array(4)), n => n.toString(16).padStart(8,'0')).join('');
    const eventName = demo ? t('Sample renewal review', 'مثال مراجعة التجديد') : t('Internal renewal review','مراجعة التجديد الداخلية');
    calendar = [
      'BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//SS Sphere//Renewal Plan//EN','CALSCALE:GREGORIAN',
      'BEGIN:VEVENT','UID:' + uid + '@ss-sphere.com',
      'DTSTAMP:' + new Date().toISOString().replace(/[-:]/g,'').slice(0,15) + 'Z',
      'DTSTART;VALUE=DATE:' + iso(review).replace(/-/g,''), 'DURATION:P1D',
      'SUMMARY:' + eventName, 'CLASS:PRIVATE', 'TRANSP:TRANSPARENT', 'END:VEVENT', 'END:VCALENDAR',''
    ].join('\r\n');
    by('save').disabled = by('calendar').disabled = false;
    ssStudioNext('fieldnotes/renewal/', t('Work through a renewal case', 'طبّق مثالًا على تجديد عقد'),
      t('Use a maintenance example to weigh service quality and switching costs before the notice deadline.',
        'وازن بين جودة الخدمة وتكلفة تغيير المورّد قبل آخر موعد للإشعار من خلال مثال لعقد صيانة.'));
    by('result').hidden = false;
    by('status').textContent = t('Plan prepared. Check the three dates below.', 'أُعدّت الخطة. راجع التواريخ الثلاثة أدناه.');
    by('result').focus();
  });
  invalidate();
})();
