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

  const numbers = [1, 2, 3];
  const line = (id, label, n) => field(id, label, n, 'inputmode="numeric"');
  const methods = t(
    'Rate each criterion from 1 to 5. 1 falls short, 2 partly meets, 3 meets, 4 exceeds and 5 substantially exceeds expectations. Each contribution equals the weight times the rating divided by 5.',
    'قيّم كل معيار من 1 إلى 5. تعني 1 أقل من المطلوب، و2 استيفاء جزئي، و3 استيفاء كامل، و4 تجاوز المطلوب، و5 تجاوز المطلوب بدرجة كبيرة. نقاط المعيار تساوي الوزن مضروبًا في التقييم ومقسومًا على 5.');
  const limits = t(
    'Use only when this two-offer method and its 1–5 scale match your approved process. Set criteria before seeing bids. Follow the published rules for missing evidence, ties and exclusions.',
    'استخدم هذه المقارنة بين عرضين فقط إذا وافقت منهجيتك المعتمدة ومقياسك من 1 إلى 5. حدّد المعايير قبل الاطلاع على العروض وطبّق القواعد المنشورة للتعادل والاستبعاد ونقص الأدلة.');
  const decision = t(
    'Internal working draft. Confirm scope, timing, eligibility and scoring with the authorised team before any issue or decision.',
    'مسودة عمل داخلية. تحقّق مع الفريق المخوّل من النطاق والمواعيد والأهلية والتقييم قبل أي طرح أو قرار.');
  const gateName = n => t('Requirement ', 'الشرط ') + n;
  const name = n => t('Criterion ', 'المعيار ') + n;
  const offer = id => t('Offer ', 'العرض ') + id.toUpperCase();
  const choices = [
    ['', t('Select a finding', 'اختر النتيجة')],
    ['pass', t('Pass', 'مستوفٍ')], ['fail', t('Fail', 'غير مستوفٍ')],
    ['pending', t('Needs verification', 'يحتاج إلى تحقق')]
  ];
  const proposal = id => {
    const title = offer(id);
    const status = [1, 2].map(i => {
      const label = title + ' · ' + gateName(i);
      return pair('<div><label for="' + id + 'g' + i + '">' + label +
        '</label><select id="' + id + 'g' + i + '">' +
        choices.map(([v, s]) => '<option value="' + v + '">' + s + '</option>').join('') +
        '</select></div>', field(id + 'e' + i, label + t(' · proof or gap', ' · الدليل أو النقص')));
    }).join('');
    const ratings = numbers.map(i => pair(
      line(id + 's' + i, title + ' · ' + name(i) + t(' · rating', ' · التقييم'), 2),
      field(id + 'r' + i, title + t(' · supporting reference ', ' · مرجع التقييم ') + i))).join('');
    return panel(title,
      field(id + 'id', t('Anonymous offer code ', 'رمز العرض دون اسم المورّد ') + id.toUpperCase(), 30) + status +
      '<p id="' + id + 'note" role="status"></p><div id="' + id + 'ratings" hidden>' + ratings + '</div>');
  };
  root.innerHTML = header +
    panel(t('1. Define the request', '١. حدّد طلب العروض'),
      '<p>' + limits + '</p>' +
      '<p class="iq-note">' + t(
        'Changing scope clears both offers’ assessments. Changing an offer code clears that offer. Recheck any requirement or criterion you edit. Download the current record before revising it.',
        'تغيير النطاق يمسح تقييم العرضين، وتغيير رمز العرض يمسح تقييمه وحده. أعد فحص أي شرط أو معيار تعدّله. نزّل المحضر الحالي قبل التعديل.') + '</p>' +
      area('rfp-scope', t('Scope, deliverables and acceptance test', 'النطاق والمخرجات واختبار القبول')) +
      pair(field('rfp-owner', t('Evaluator and approval roles', 'أدوار التقييم والاعتماد')),
        field('rfp-budget', t('Internal budget approval or waiver reference', 'مرجع اعتماد الميزانية أو الاستثناء الداخلي'))) +
      area('rfp-date', t('Response deadline, time zone and submission method', 'موعد تسلّم العروض والمنطقة الزمنية وطريقة التقديم')) +
      '<p role="status" class="iq-note" id="rfp-reset-note"></p>' +
      '<h3>' + t('Mandatory requirements', 'الشروط الإلزامية') + '</h3>' +
      pair(field('gate1', gateName(1)), field('gate2', gateName(2))) +
      '<p role="status" class="iq-note" id="rfp-gate-note"></p>') +
    panel(t('2. Agree the scorecard', '٢. حدّد بطاقة التقييم'),
      '<p>' + methods + '</p>' + numbers.map(i => pair(
        field('criterion' + i, name(i)), line('w' + i, t('Weight ', 'الوزن ') + i + ' (%)', 3))).join('') +
      '<p role="status" class="iq-note" id="rfp-score-note"></p>' +
      '<p id="rfp-total" aria-live="polite"></p>' +
      '<div id="rfp-reweight" hidden><label for="rfp-approved"><input type="checkbox" value="" id="rfp-approved"> ' +
        t('I checked that the revised weights are authorised and the ratings still apply.',
          'تحققت من اعتماد الأوزان المعدّلة وصلاحية التقييمات الحالية.') + '</label></div>' +
      field('rfp-reason', t('Approval rationale if a weight exceeds 50% (otherwise optional)', 'مبرر الاعتماد عند تجاوز وزن أي معيار 50٪ (اختياري خلاف ذلك)')) +
      '<p>' + t('Prepare the request before entering offers. The draft includes internal review notes. Keep them private.',
        'جهّز الطلب قبل إدخال العروض. تتضمن المسودة ملاحظات مراجعة داخلية فاحتفظ بها سرية.') + '</p>' +
      btn('rfp-draft', t('Prepare internal RFP draft', 'إعداد مسودة طلب العروض الداخلية'))) +
    panel(t('3. Check the responses', '٣. تحقّق من الردود'),
      '<p>' + t('Record each finding with a document reference or explain the gap. Ratings appear only after both requirements pass. A pending finding prevents a final comparison.',
      'دوّن مرجع كل نتيجة أو وضّح النقص. لا تظهر التقييمات إلا بعد استيفاء الشرطين. تتوقف المقارنة النهائية عند وجود نتيجة قيد التحقق.') + '</p>') +
    proposal('a') + proposal('b') +
    end(t('Compare offers', 'قارن العرضين'), btn('rfp-repeat', t('Review draft only', 'مراجعة المسودة فقط')));

  function update() {
    const raw = numbers.map(i => digits(text('w' + i)));
    $('rfp-total').textContent = raw.every(x => /^\d+$/.test(x))
      ? t('Total weight ', 'مجموع الأوزان ') + raw.reduce((a, s) => a + Number(s), 0) + '% / 100%'
      : t('Enter three whole percentages totalling 100%.', 'أدخل ثلاثة أوزان بنسب صحيحة مجموعها 100٪.');
    for (const id of ['a', 'b']) {
      const statuses = [text(id + 'g1'), text(id + 'g2')];
      const ok = statuses.every(s => s === 'pass');
      $(id + 'ratings').hidden = !ok;
      $(id + 'note').textContent = ok ? t('Eligible for scoring.', 'مؤهل للتقييم.') :
        statuses.includes('fail') ? t('Excluded from scoring.', 'مستبعد من التقييم.') :
          t('Confirm both requirements before scoring.', 'تحقّق من الشرطين قبل التقييم.');
    }
  }
  // A report belongs to one set of terms. Never attach old evidence to a new question.
  const fields = [...root.querySelectorAll('input:not([type=checkbox]),textarea,select')];
  const previous = new Map();
  const changes = new Set();
  const revisionNotes = [];
  const ids = ['a','b'];
  const clearPair = (id, suffixes, i) => {
    for (const col of suffixes) $(id + col + i).value = '';
  };
  const clearRatings = id => numbers.forEach(i => clearPair(id, 'sr', i));
  const clearOffer = id => {
    for (const i of [1, 2]) clearPair(id, 'ge', i);
    clearRatings(id);
  };
  const remember = () => fields.forEach(el => previous.set(el.id, el.value));
  const evidence = id => fields.some(el => el.id.startsWith(id) && /^[ab][gers]\d$/.test(el.id) && el.value.trim());
  const notice = (id, text) => { $(id).textContent = text; };
  function restart() {
    changes.clear();
    revisionNotes.length = 0;
    $('rfp-reweight').hidden = true;
    $('rfp-approved').checked = false;
    for (const k of ['reset','gate','score']) notice('rfp-' + k + '-note', '');
    remember();
    update();
  }
  function revise(e) {
    const el = e.target, id = el.id;
    const prior = previous.get(id);
    // Some browsers fire input and change for the same edit.
    if (prior === undefined || prior === el.value) return;
    const affected = ids.filter(evidence);
    if (revisionNotes.length) changes.add(el.labels[0].textContent);
    if (id === 'rfp-scope' && affected.length) {
      ids.forEach(clearOffer);
      notice('rfp-reset-note', t('Scope changed. Recheck eligibility and scoring for both offers.',
        'تغيّر النطاق. أعد فحص أهلية العرضين وتقييمهما.'));
    } else if (/^[ab]id$/.test(id) && evidence(id[0])) {
      clearOffer(id[0]);
      notice('rfp-reset-note', offer(id[0]) + t(' · Code changed. Recheck this offer’s findings, ratings and references.',
        ' · تغيّر الرمز. أعد فحص نتائج هذا العرض وتقييماته ومراجعه.'));
    } else if (/^gate[12]$/.test(id) && affected.length) {
      ids.forEach(k => clearPair(k, 'ge', id.at(-1)));
      notice('rfp-gate-note', t('Requirement changed. Re-enter the finding and proof for both offers before scoring.',
        'تغيّر شرط إلزامي. أعد إدخال النتيجة والدليل للعرضين قبل التقييم.'));
    } else if (/^criterion[123]$/.test(id) && affected.length) {
      ids.forEach(k => clearPair(k, 'sr', id.at(-1)));
      notice('rfp-score-note', t('Criterion changed. Re-enter its ratings and references for eligible offers.',
        'تغيّر معيار التقييم. أعد إدخال درجاته ومراجعه للعروض المؤهلة.'));
    } else if (/^w[123]$/.test(id) && affected.length) {
      $('rfp-reweight').hidden = false;
      $('rfp-approved').checked = false;
      $('rfp-reason').value = '';
    } else if (/^[ab]g[12]$/.test(id) && prior) {
      // Revising an existing finding cancels this offer’s scoring, even after restoring a pass.
      clearRatings(id[0]);
      $(id[0] + 'e' + id[2]).value = '';
    }
    remember();
    update();
  }
  root.addEventListener('input', revise);
  root.addEventListener('change', revise);
  function recordRevision() {
    if (!revisionNotes.length || changes.size) {
      const number = revisionNotes.length + 1;
      const note = changes.size ? t('Changed fields', 'الحقول المعدّلة') + ' · ' +
        [...changes].join(t(', ', '، ')) : t('Initial evaluation', 'التقييم الأول');
      revisionNotes.push(t('Version ', 'الإصدار ') + number + ' · ' + note +
        (!$('rfp-reweight').hidden ? t(' · Revised weights confirmed', ' · تم تأكيد الأوزان المعدّلة') : ''));
      changes.clear();
    }
    $('rfp-reweight').hidden = true;
    $('rfp-approved').checked = false;
    for (const k of ['reset','gate','score']) notice('rfp-' + k + '-note', '');
    return [t('Evaluation history on this page', 'سجل التقييم في هذه الصفحة'), ...revisionNotes];
  }
  function integer(id, max) {
    const str = digits(text(id));
    if (!/^\d+$/.test(str) || Number(str) < 1 || Number(str) > max)
      fail(id, t('Enter an integer from 1 to ', 'أدخل عددًا صحيحًا من 1 إلى ') + max + '.');
    return Number(str);
  }
  function definition() {
    const scope = required('rfp-scope'), team = required('rfp-owner'), budget = required('rfp-budget'), date = required('rfp-date');
    const gates = [required('gate1'), required('gate2')];
    if (key(gates[0]) === key(gates[1])) fail('gate2', t('Enter a different requirement.', 'أدخل شرطًا مختلفًا.'));
    const criteria = [], weights = [];
    for (const i of numbers) {
      const criterion = required('criterion' + i);
      if ([...criteria, ...gates].some(x => key(x) === key(criterion)))
        fail('criterion' + i, t('Use a distinct scored criterion.', 'استخدم معيار تقييم مستقلًا.'));
      criteria.push(criterion);
      weights.push(integer('w' + i, 100));
    }
    if (weights.reduce((a,b) => a+b) !== 100)
      fail('w3', t('Weights must total exactly 100%.', 'يجب أن يكون مجموع الأوزان 100٪ بالضبط.'));
    const note = weights.some(w => w > 50) || text('rfp-reason') ? required('rfp-reason') : '';
    const sections = [
      [t('Scope and acceptance', 'النطاق والقبول'), scope],
      [t('Response instructions', 'تعليمات الرد'), date,
        t('Reference the evidence for each requirement and criterion. Identify exceptions, assumptions and the full cost on a comparable basis.',
          'أشر إلى الأدلة لكل شرط ومعيار وبيّن الاستثناءات والافتراضات والتكلفة الإجمالية على أساس موحد.')],
      [t('Mandatory requirements', 'الشروط الإلزامية'), ...gates.map((x,i) => gateName(i + 1) + ' · ' + x)],
      [t('Scoring method', 'منهج التقييم'), methods, ...criteria.map((c,i) => name(i + 1) + ' · ' + c + ' · ' + weights[i] + '%')],
      [t('Internal only', 'للاستخدام الداخلي فقط'), team, budget, ...(note ? [note] : []), decision]
    ];
    return {gates, criteria, weights, sections};
  }
  function draft() {
    const plan = definition();
    show(t('Request for proposals', 'طلب تقديم عروض'), limits, plan.sections);
    ssStudioNext($('aid'), t('Review the first offer', 'راجع العرض الأول'),
      t('Once responses arrive, check the evidence for each mandatory requirement before scoring.',
        'عند استلام العروض، تحقّق من أدلة استيفاء كل شرط إلزامي قبل احتساب الدرجات.'));
  }
  function evaluate() {
    const plan = definition();
    if (!$('rfp-reweight').hidden && !$('rfp-approved').checked)
      fail('rfp-approved', t('Confirm or correct the revised weights before comparing.',
        'أكّد الأوزان المعدّلة أو صححها قبل المقارنة.'));
    const offers = ['a', 'b'].map(id => {
      const code = required(id + 'id');
      if (id === 'b' && key(code) === key(text('aid'))) fail('bid', t('Use a different code.', 'استخدم رمزًا مختلفًا.'));
      const findings = [], proof = [];
      for (const i of [1, 2]) {
        const v = required(id + 'g' + i);
        findings.push(v);
        proof.push(plan.gates[i - 1] + ' · ' + choices.find(x => x[0] === v)[1] + ' · ' + required(id + 'e' + i));
      }
      const failGate = findings.includes('fail');
      const pending = !failGate && findings.includes('pending');
      let points = 0;
      if (!failGate && !pending) {
        for (const i of numbers) {
          const score = integer(id + 's' + i, 5);
          const scaled = score * plan.weights[i - 1];
          points += scaled;
          proof.push(plan.criteria[i - 1] + ' · ' + score + '/5 × ' + plan.weights[i - 1] + '% → ' + (scaled / 5).toFixed(1) + ' · ' + required(id + 'r' + i));
        }
      }
      const result = failGate ? t('Excluded', 'مستبعد') : pending ? t('On hold', 'قيد التحقق') : (points / 5).toFixed(1) + ' / 100';
      return {code, pending, eligible: !failGate && !pending, points, lines: [offer(id) + ' · ' + code + ' · ' + result, ...proof]};
    });
    const ranked = offers.filter(o => o.eligible).sort((a,b) => b.points - a.points);
    let summary;
    if (offers.some(o => o.pending)) summary = t('Comparison on hold. Resolve all pending evidence first.', 'المقارنة معلّقة. تحقّق من الأدلة الناقصة أولًا.');
    else if (!ranked.length) summary = t('Neither offer meets both requirements.', 'لم يستوفِ أي من العرضين الشرطين معًا.');
    else if (ranked.length === 1) summary = t('Only one eligible offer. Review competition and value before proceeding.', 'عرض مؤهل واحد فقط. راجع المنافسة والقيمة قبل المتابعة.');
    else if (ranked[0].points === ranked[1].points) summary = t('Tie. Follow the published tie procedure. No automatic preference.', 'تعادل. طبّق آلية حسم التعادل المنشورة دون ترجيح تلقائي.');
    else summary = t('Higher weighted score for ', 'أعلى نتيجة مرجّحة للعرض ') + ranked[0].code + ' · ' + (ranked[0].points / 5).toFixed(1) +
      '/100. ' + t('Margin in points ', 'فارق النقاط ') + ((ranked[0].points - ranked[1].points) / 5).toFixed(1) +
      '. ' + t('A score alone cannot authorise an award.', 'لا تكفي النتيجة لاعتماد الترسية.');
    show(t('Evaluation record', 'محضر التقييم'), summary, [recordRevision(), ...offers.map(o => o.lines), ...plan.sections]);
    if (ranked.length < 2) {
      const gates = ['ag1', 'ag2', 'bg1', 'bg2'];
      const first = gates.find(id => text(id) === 'pending') || gates.find(id => text(id) === 'fail');
      ssStudioNext($(first), t('Review the finding', 'راجع نتيجة الفحص'),
        t('Check the supporting reference and follow the published rules for exclusions and missing evidence.',
          'راجع مرجع الإثبات وطبّق القواعد المنشورة للاستبعاد ونقص الأدلة.'));
    } else if (ranked[0].points === ranked[1].points) {
      ssStudioNext($('as1'), t('Review the tied scores', 'راجع الدرجات المتعادلة'),
        t('Check the record against the published tie procedure. Keep the agreed weights.',
          'راجع المحضر وفق آلية حسم التعادل المنشورة مع إبقاء الأوزان المعتمدة.'));
    } else {
      ssStudioNext('sourcing-studio/negotiation/', t('Prepare a negotiation brief', 'أعدّ مذكرة التفاوض'),
        t('Only prepare for negotiations if the tender rules permit them and you have the authority.',
          'لا تبدأ التحضير للتفاوض إلا إذا سمحت به شروط المنافسة وكان لديك التفويض اللازم.'));
    }
  }
  const sample = {
    'rfp-scope': t('Maintain ten lifts for one year. Check service logs monthly against agreed uptime.', 'صيانة عشرة مصاعد لسنة. راجع سجلات الخدمة شهريًا مقابل نسبة الجاهزية المتفق عليها.'),
    'rfp-owner': t('Facilities and Finance assess. Procurement director reviews.', 'تقيّم المرافق والمالية ويراجع مدير المشتريات.'),
    'rfp-budget': t('Training approval B-17', 'اعتماد تدريبي B-17'),
    'rfp-date': t('Simulation • 30 June 2027 at 14:00 Riyadh time through the tender portal.', 'محاكاة • 30 يونيو 2027 الساعة 14:00 بتوقيت الرياض عبر بوابة المنافسة.'),
    gate1:t('Valid maintenance permit', 'ترخيص صيانة ساري المفعول'), gate2:t('24-hour response cover', 'تغطية الاستجابة على مدار الساعة'),
    criterion1:t('Service method','منهجية الخدمة'), criterion2:t('Total cost','التكلفة الإجمالية'), criterion3:t('Transition plan','خطة الانتقال'),
    w1:40,w2:35,w3:25,aid:'A-01',bid:'B-02',
    ag1:'pass',ag2:'pass',bg1:'pass',bg2:'pass',ae1:'A §1',ae2:'A §2',be1:'B §1',be2:'B §2',
    as1:5,as2:3,as3:4,bs1:4,bs2:4,bs3:3,
    ar1:'A §3',ar2:'A §4',ar3:'A §5',br1:'B §3',br2:'B §4',br3:'B §5'
  };
  const run = wire('rfp', sample, evaluate, restart);
  $('iq-example').addEventListener('click', () => { remember(); update(); });
  $('rfp-draft').addEventListener('click', () => run(draft));
  $('rfp-repeat').addEventListener('click', () => run(draft));
  restart();
})();
