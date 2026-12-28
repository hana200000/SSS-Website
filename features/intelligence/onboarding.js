// SS Sphere · local supplier intake review. No supplier activation or payment changes.
(() => {
  'use strict';
  const root = document.getElementById('iq-tool');
  if (!root) return;
  const ar = document.documentElement.lang === 'ar';
  const t = (en, arabic) => ar ? arabic : en;
  const by = id => document.getElementById('iq-' + id);
  const val = key => by(key).value.trim();
  const labels = {
    alias:t('Supplier alias','رمز المورّد'),
    scope:t('Service and receiving entity · use aliases','الخدمة والجهة المستفيدة · استخدم رموزًا'),
    policy:t('Applicable policy and version','السياسة المعمول بها ونسختها'),
    asof:t('Review date · Gregorian','تاريخ المراجعة الميلادي'),
    owner:t('Case owner · role','المسؤول عن الملف · المسمى الوظيفي')
  };
  const rows = [
    ['identity',t('Supplier identity','هوية المورّد'),
      t('Match the entity name and identifiers across the submitted records and check for existing master records. Keep identifiers in the authorised system.',
      'طابق اسم المنشأة ومعرّفاتها بين المستندات وتحقق من عدم تكرار سجل المورّد. احتفظ بالمعرّفات في النظام المعتمد.')],
    ['service',t('Scope and purchasing policy','النطاق وسياسة الشراء'),
      t('Confirm which policy applies to this buyer, service and supplier category. Record the category proposed for the master record.',
      'تأكد من السياسة المطبقة على الجهة المشترية والخدمة وفئة المورّد. دوّن الفئة المقترحة للسجل الأساسي.')],
    ['bank',t('Independent payment verification','التحقق المستقل من بيانات الدفع'),
      t('Use the approved independent verification process. An email alone is insufficient. Enter only a case reference, never bank or account details.',
      'اتبع إجراء التحقق المستقل المعتمد. لا تكفي رسالة بريد إلكتروني وحدها. استخدم مرجع التحقق فقط، ولا تُدخل أي بيانات مصرفية أو أرقام حسابات.')],
    ['validity',t('Required documents and validity','المستندات المطلوبة وسريانها'),
      t('Match documents to the same supplier and service. If any expire, enter the earliest expiry. Use the policy reference if no document is required.',
      'طابق المستندات مع المورّد والخدمة. أدخل أقرب تاريخ انتهاء إن وُجد، واستند إلى بند السياسة إذا لم تُطلب مستندات.')],
    ['other',t('Additional policy checks','المتطلبات الإضافية للسياسة'),
      t('Record other applicable approvals or conditions and identify the reviewer for any exception. If more checks are needed, keep this item pending.',
      'سجّل الموافقات والشروط الأخرى المنطبقة وحدّد مراجع الاستثناءات. أبقِ هذا البند معلقًا إذا لزم مزيد من الفحص.')]
  ];
  const statusText = {
    pending:t('Pending evidence','بانتظار الإثبات'),
    verified:t('Checked against source','تم التحقق من المصدر'),
    conflict:t('Conflict or failed check','تعارض أو عدم استيفاء'),
    exception:t('Exception requested','استثناء مطلوب'),
    outside:t('Outside scope under policy','خارج النطاق وفق السياسة')
  };
  const req = t('Required', 'مطلوب');
  const field = (id,label,type = 'text',required = false) => {
    const attrs = type === 'date' ? 'dir="ltr" min="1900-01-01" max="9999-12-31" placeholder="YYYY-MM-DD"' : 'dir="auto" maxlength="130"';
    return '<div id="iq-' + id + '-field"><label for="iq-' + id + '">' + label + (required ? ' *' : '') +
      '</label><input type="' + type + '" ' + attrs + ' id="iq-' + id + '"' + (required ? ' required' : '') + '></div>';
  };
  const choose = (id,label,opts) =>
    '<div id="iq-' + id + '-field"><label for="iq-' + id + '">' + label + '</label><select id="iq-' + id + '">' +
    opts.map(([key,value]) => '<option value="' + key + '">' + value + '</option>').join('') + '</select></div>';
  const dates = [['',t('Select validity rule','اختر قاعدة السريان')],['dated',t('Earliest expiry known','أقرب تاريخ انتهاء معروف')],['open',t('No expiry · checked against source','لا يوجد تاريخ انتهاء بحسب المصدر')]];
  const section = ([key,title,body],i) => {
    const opts = Object.entries(statusText).filter(([value]) => i >= 3 || !['outside','exception'].includes(value));
    return '<section class="iq-panel"><h3>' + (i+1) + ' · ' + title + '</h3><p>' + body +
      '</p><div class="iq-grid">' +
      choose(key,t('Finding','نتيجة الفحص'),opts) +
      field(key + '-source',t('Source, version or verification reference','المصدر أو النسخة أو مرجع التحقق')) +
      (key === 'validity' ? choose('rule',t('Validity rule','قاعدة السريان'),dates) + field('expires',t('Earliest expiry','أقرب تاريخ انتهاء'),'date') : '') +
      field(key + '-role',t('Follow-up role · defaults to case owner','مسؤول المتابعة · الافتراضي مسؤول الملف')) +
      field(key + '-note',t('Proposed value, gap or exception reason','القيمة المقترحة أو النقص أو مبرر الاستثناء')) +
      '</div></section>';
  };
  root.innerHTML = '<form novalidate autocomplete="off">' +
    '<div class="iq-actions"><button type="button" class="secondary" id="iq-example">' + t('Try an example','جرّب مثالًا') +
    '</button><button type="button" class="secondary" id="iq-clear">' + t('Clear review','امسح المراجعة') + '</button></div>' +
    '<p>' + t('For the initial review of a supplier to be paid. Use aliases and reference codes only. Never enter personal, bank or confidential details. Data is temporary. Export before leaving or switching languages.',
    'للمراجعة الأولية لمورّد ستُصرف له دفعات. استخدم الرموز والمراجع فقط. لا تُدخل بيانات شخصية أو مصرفية أو سرية. البيانات مؤقتة، فنزّل نسخة قبل المغادرة أو تغيير اللغة.') + '</p>' +
    '<p class="iq-note" id="iq-demo" hidden>' + t('Fictional review · edits remain in example mode. Clear to start your own.', 'مراجعة افتراضية · تظل التعديلات ضمن المثال. امسح المراجعة لتبدأ ببياناتك.') + '</p>' +
    '<section class="iq-panel"><h2>' + t('Supplier file', 'ملف المورّد') + '</h2><p>* ' + req + '</p><div class="iq-grid">' +
    Object.entries(labels).map(([key,label]) => field(key,label,key === 'asof' ? 'date' : 'text',true)).join('') + '</div></section>' +
    '<h2>' + t('Review the controls','مراجعة الضوابط') + '</h2><p>' +
    t('These five controls are a starting point. Identity, scope and payment verification must be checked. Every verified item needs a source. For exceptions or items outside scope, add the policy reference and reason. Unresolved items hold the file.',
    'هذه الضوابط الخمسة نقطة بداية. يلزم التحقق من الهوية والنطاق وبيانات الدفع. أضف مصدرًا لكل بند متحقق منه، ومرجع السياسة والمبرر للاستثناءات والبنود خارج النطاق. تبقى المعاملة معلّقة ما دام هناك بند لم يُحسم.') + '</p>' +
    rows.map(section).join('') +
    '<div class="iq-actions"><button id="iq-run" type="submit">' + t('Review supplier file','راجع ملف المورّد') + '</button></div>' +
    '<p class="iq-error" role="alert" id="iq-error"></p></form>' +
    '<p role="status" id="iq-status"></p><section class="iq-results" id="iq-result" hidden tabindex="-1">' +
    '<h2 id="iq-outcome"></h2><p id="iq-counts"></p><div id="iq-register"></div>' +
    '<p id="iq-limits">' + t('This checklist records your findings. It does not verify documents, approve exceptions, activate suppliers or change payments. Route the proposal through your authorised review process.',
    'تسجّل القائمة نتائج مراجعتك فقط. لا تتحقق من المستندات ولا تعتمد الاستثناءات أو تفعّل المورّد أو تغيّر الدفعات. أحِل المقترح إلى مسار المراجعة المعتمد.') + '</p>' +
    '<div class="iq-actions"><button type="button" id="iq-save">' + t('Download review (.txt)','تنزيل المراجعة (\u200e.txt)') + '</button></div></section>';
  const form = root.querySelector('form');
  let demo = false, report = '';
  const inputValid = key => val(key) && !/[\u2028-\u202e\u2066-\u2069]/.test(val(key));
  const iso = key => {
    const s = val(key).replace(/[٠-٩۰-۹]/g, ch => String(ch.charCodeAt(0) & 15));
    if (!/^\d{4}-\d{2}-\d{2}$/.test(s) || s < '1900-01-01') return '';
    const ms = Date.parse(s + 'T00:00:00Z');
    return Number.isFinite(ms) && new Date(ms).toISOString().slice(0,10) === s ? s : '';
  };
  function invalidate() {
    report = '';
    by('save').disabled = by('result').hidden = true;
    by('status').textContent = by('error').textContent = '';
    form.querySelectorAll('[aria-invalid]').forEach(n => n.removeAttribute('aria-invalid'));
    by('demo').hidden = !demo;
    by('rule-field').hidden = by('rule').disabled = val('validity') !== 'verified';
    by('expires-field').hidden = by('expires').disabled = by('rule').disabled || val('rule') !== 'dated';
    by('example').disabled = demo || [...form.querySelectorAll('input,select')].some(el =>
      el.tagName === 'SELECT' ? el.selectedIndex > 0 : Boolean(el.value));
  }
  form.addEventListener('input',invalidate);
  form.addEventListener('change',invalidate);
  by('example').addEventListener('click', () => {
    const data = {
      alias:'SUP-B', scope:t('Repairs · Unit B','أعمال الصيانة · الوحدة ب'), policy:'PROC-04 v3', asof:'2028-02-29',
      owner:t('Procurement lead','مسؤول المشتريات'),
      identity:'verified','identity-source':'REG-04 v2','identity-note':t('Identity matched','الهوية مطابقة'),
      service:'verified','service-source':'SOW-22','service-note':t('Facilities','المرافق'),
      bank:'pending','bank-role':t('Treasury','الخزينة'),'bank-note':t('Independent check outstanding','التحقق المستقل معلّق'),
      validity:'verified','validity-source':'CERT-7',rule:'dated',expires:'2028-02-28',
      other:'exception','other-source':'PROC-04 §5','other-role':t('Policy owner','مسؤول السياسة'),
      'other-note':t('Alternative insurance evidence submitted','قُدّم إثبات بديل للتأمين')
    };
    for (const [key,v] of Object.entries(data)) by(key).value = v;
    demo = true;
    invalidate();
  });
  by('clear').addEventListener('click', () => {
    form.reset();
    demo = false;
    invalidate();
    by('alias').focus();
  });
  by('save').addEventListener('click', () => {
    if (!report) return;
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob(['\ufeff',report], {type:'text/plain;charset=utf-8'}));
    a.download = (demo ? 'example-' : '') + 'ss-sphere-onboarding-' + (ar ? 'ar' : 'en') + '.txt';
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href),60000);
  });
  form.addEventListener('submit',e => {
    e.preventDefault();
    invalidate();
    for (const key of Object.keys(labels)) {
      if (inputValid(key) && (key !== 'asof' || iso('asof'))) continue;
      by('error').textContent = labels[key] + ' — ' + (key === 'asof'
        ? t('Enter a valid date from 1900 to 9999.', 'أدخل تاريخًا صحيحًا من عام ١٩٠٠ إلى عام ٩٩٩٩.')
        : t('Enter a short, clear reference.', 'أدخل مرجعًا قصيرًا وواضحًا.'));
      by(key).setAttribute('aria-invalid','true');
      by(key).focus();
      return;
    }
    const counts = {verified:0, hold:0, exception:0, outside:0};
    let firstHold, firstException;
    const log = [];
    by('register').replaceChildren();
    for (const [key,title] of rows) {
      const finding = val(key);
      const source = inputValid(key + '-source') ? val(key + '-source') : '';
      const note = inputValid(key + '-note') ? val(key + '-note') : '';
      const owner = inputValid(key + '-role') ? val(key + '-role') : val('owner');
      let status = 'hold', detail = '', action = '';
      if (finding === 'conflict') {
        action = t('Resolve the conflict and document a new check.', 'احسم التعارض ووثّق التحقق مجددًا.');
      } else if (finding === 'pending') {
        action = key === 'bank'
          ? t('Complete independent payment verification.', 'استكمل التحقق المستقل من بيانات الدفع.')
          : t('Obtain the evidence and verify it.', 'استكمل الإثبات وتحقق منه.');
      } else if (!source) {
        action = t('Add the source reference before relying on this finding.', 'حدّد مرجع المصدر قبل اعتماد هذه النتيجة.');
      } else if (finding === 'exception' || finding === 'outside') {
        if (!note) action = t('Record the reason and relevant policy clause.', 'سجّل المبرر وبند السياسة المنطبق.');
        else {
          status = finding;
          action = finding === 'exception' ? t('Refer to the authorised reviewer. The exception remains open.', 'أحِل الطلب إلى صاحب الصلاحية. الاستثناء لم يُحسم بعد.')
            : t('Confirm the exclusion in the review.', 'راجع مبرر الاستبعاد.');
        }
      } else if (key === 'validity') {
        const expiry = iso('expires');
        if (val('rule') === 'open') {
          status = 'verified';
          detail = t('No expiry stated', 'دون تاريخ انتهاء');
        } else if (!val('rule') || !expiry) {
          action = t('Document the validity rule and any expiry date.', 'وثّق قاعدة السريان وتاريخ الانتهاء إن وُجد.');
        } else {
          detail = t('Earliest expiry','أقرب تاريخ انتهاء') + ' · ' + expiry;
          if (expiry < iso('asof')) action = t('Expired. Obtain current evidence.', 'انتهى السريان. اطلب إثباتًا ساريًا.');
          else if (expiry === iso('asof')) action = t('Expires on the review date. Confirm the cut-off and coverage.', 'ينتهي في يوم المراجعة. تحقق من ساعة الانتهاء وفترة التغطية.');
          else status = 'verified';
        }
      } else if (finding === 'verified') {
        status = 'verified';
      }
      counts[status]++;
      if (status === 'hold' && !firstHold) firstHold = by(key);
      if (status === 'exception' && !firstException) firstException = by(key);
      const state = status === 'hold' ? t('Hold','تعليق') : statusText[status];
      const heading = title + ' — ' + state;
      const parts = [
        t('Owner','المسؤول') + ' · ' + owner,
        t('Source','المصدر') + ' · ' + (source || t('Missing','غير متاح')),
        t('Reported finding','النتيجة المسجلة') + ' · ' + statusText[finding],
        detail, note ? t('Note','ملاحظة') + ' · ' + note : '', action
      ].filter(Boolean);
      const card = document.createElement('div');
      card.className = 'iq-panel';
      const caption = document.createElement('h3');
      caption.textContent = heading;
      card.append(caption);
      for (const text of parts) {
        const line = document.createElement('p');
        line.textContent = text;
        card.append(line);
      }
      by('register').append(card);
      log.push(heading,...parts,'');
    }
    const outcome = counts.hold ? t('Resolve the holds before proceeding','عالج أسباب التعليق قبل المتابعة') :
      counts.exception ? t('Exception review required','تلزم مراجعة الاستثناءات') :
        t('Ready for authorised review','الملف جاهز للمراجعة من صاحب الصلاحية');
    by('outcome').textContent = outcome;
    const totals = [
      [t('Verified','تم التحقق'),counts.verified], [t('On hold','معلّق'),counts.hold],
      [t('Open exceptions','استثناءات مفتوحة'),counts.exception], [t('Outside scope','خارج النطاق'),counts.outside]
    ].map(([k,n]) => k + ' ' + n).join(' · ');
    by('counts').textContent = totals;
    report = [
      t('SS Sphere | Supplier intake review','SS Sphere | مراجعة تسجيل المورّد'),
      demo ? t('Fictional example','مثال افتراضي') : '',
      ...Object.entries(labels).map(([k,v]) => v + ' — ' + (k === 'asof' ? iso(k) : val(k))),
      '',outcome,totals,'',...log,by('limits').textContent,''
    ].join('\r\n');
    if (firstHold || firstException) {
      ssStudioNext(firstHold || firstException,
        firstHold ? t('Review the first hold', 'راجع أول بند معلّق') : t('Review the first exception', 'راجع أول استثناء'),
        t('Check the evidence with the responsible team. Refer exceptions to the authorised reviewer.',
          'راجع الأدلة مع الفريق المسؤول وأحِل الاستثناءات إلى صاحب الصلاحية.'));
    } else {
      ssStudioNext('fieldnotes/supplier-risk/', t('Test supply continuity', 'اختبر استمرارية التوريد'),
        t('Use a worked example to check whether a backup supplier relies on the same stock.',
          'تحقّق من اعتماد المورّد البديل على المخزون نفسه من خلال مثال تطبيقي.'));
    }
    by('result').hidden = by('save').disabled = false;
    by('status').textContent = outcome + '. ' + totals;
    by('result').focus();
  });
  invalidate();
})();
