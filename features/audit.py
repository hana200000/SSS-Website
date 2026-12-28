"""Original exercises aligned by ID with the supplied Procurement Audit & Assurance guides."""
from html import escape

# Stable codes shared by the two editions. Planning p8–9, fieldwork p16–17, reporting p28–29.
CHECKS = """Confirm the mandate and access to people, records and sites.|تحقق من سند التكليف وصلاحية مقابلة الموظفين وفحص السجلات والمواقع.
Disclose actual, potential or perceived threats to objectivity promptly.|أفصح فورًا عن أي تهديد فعلي أو محتمل أو ظاهري للموضوعية.
Reassign reviews of areas the auditor managed in the last 12 months.|أسند مراجعة الأنشطة التي أدارها المدقق خلال آخر ١٢ شهرًا إلى مدقق آخر.
State the questions to answer and the decisions they support.|حدّد أسئلة المهمة والقرارات التي ستدعمها الإجابات.
Set the period, entities, locations, systems and categories.|حدّد الفترة والجهات والمواقع والأنظمة وفئات المشتريات.
Justify exclusions and verify the remaining scope can answer the questions.|برّر الاستبعادات وتأكد من كفاية النطاق المتبقي للإجابة عن الأسئلة.
Identify applicable laws, contract terms and policy versions in force at the time.|حدّد الأنظمة وبنود العقود ونسخ السياسات التي سرت خلال الفترة.
Check approval limits, sourcing thresholds and allowed exceptions.|راجع صلاحيات الاعتماد والحدود المالية لطرق الشراء والاستثناءات المسموح بها.
Assess each topical requirement and explain any exclusion.|وثّق مدى انطباق كل متطلب موضوعي وعلّل استبعاده إن لزم.
Follow one purchase from request to settlement with the process owners.|تتبّع مع مسؤولي العملية معاملة شراء من الطلب حتى التسوية.
Review complaints, prior findings, spending patterns and control changes.|راجع الشكاوى والملاحظات السابقة وأنماط الإنفاق والتغييرات في الضوابط.
Rank risks, including fraud, by likelihood and impact. Review control design.|رتّب المخاطر، ومنها الاحتيال، حسب الاحتمال والأثر وقيّم تصميم الضوابط.
Request linked vendor, tender, order, receipt, invoice and settlement data.|اطلب سجلات مترابطة للموردين والمنافسات والأوامر والاستلام والفواتير والسداد.
Set deadlines, access rights, retention periods and holds on disposal.|حدّد المهل وصلاحيات الوصول ومدد الحفظ وأوامر وقف الإتلاف.
Plan evidence preservation and confidential escalation of suspected fraud.|حدّد آلية حفظ الأدلة والإبلاغ السري عن شبهات الاحتيال.
Define the population, test unit, date filters and control totals.|حدّد مجتمع الفحص ووحدته والفترة الزمنية وإجماليات المطابقة.
Plan checks for omissions, duplicates and unmatched items before sampling.|خطّط لكشف السجلات الناقصة والمكررة وغير المتطابقة قبل اختيار العينة.
Justify sample size and selection, tolerable error and limits on projection.|برّر حجم العينة وطريقة اختيارها وحدّ الخطأ المقبول وحدود تعميم النتائج.
Map risks to controls, criteria, tests and evidence required.|اربط كل خطر بضابط ومعيار واختبار ودليل مطلوب.
Assign the team and reviewers. Confirm time, expertise and tools.|كلّف المدققين والمراجعين وتحقق من توافر الوقت والخبرة والأدوات.
Define exceptions, when to widen testing and how to escalate.|عرّف الاستثناءات ومتى يتسع نطاق الاختبار وكيف تُرفع المسائل.
Discuss limits and communicate objectives, scope, timing and changes.|ناقش القيود وأبلغ المعنيين بالأهداف والنطاق والتوقيت وأي تغييرات.
Refer unresolved scope restrictions to the chief audit executive for escalation to the board.|ارفع قيود النطاق العالقة إلى الرئيس التنفيذي للتدقيق لعرضها على المجلس.
Obtain audit leadership approval before testing and submit changes promptly.|احصل على اعتماد الرئيس التنفيذي للتدقيق قبل الاختبار واعرض التعديلات عليه فورًا.
Reconcile counts and amounts to independent records before sampling.|طابق الأعداد والمبالغ مع سجلات مستقلة قبل اختيار العينة.
Compare system roles with actual approvals, overrides and access changes.|قارن صلاحيات النظام بالاعتمادات الفعلية والتجاوزات وتغييرات الوصول.
Test incompatible duties, self-approvals and compensating reviews.|افحص تعارض المهام والاعتماد الذاتي والمراجعات التعويضية.
Trace requests to a need, budget and timely authorization.|اربط كل طلب باحتياج موثق وميزانية واعتماد في وقته.
Group related orders to test possible splitting near approval limits.|اجمع الأوامر المترابطة وافحص احتمال تجزئتها قرب حدود الاعتماد.
Verify grounds and approvals for direct and emergency awards.|تحقق من مسوغات الشراء المباشر والطارئ واعتماداتهما.
Verify supplier identity, qualifications, ownership and required sanctions checks.|تحقق من هوية المورد وتأهيله وملكيته وفحوص قوائم العقوبات المطلوبة.
Investigate shared tax IDs, accounts or contact details across suppliers.|افحص اشتراك موردين في رقم ضريبي أو حساب أو بيانات اتصال.
Confirm account ownership and independent calls to previously verified contacts.|تحقق من ملكية الحساب والاتصال المستقل بجهة سبق التحقق منها.
Review evaluator disclosures, recusals and conflict handling.|راجع إفصاحات المقيّمين وحالات التنحي ومعالجة تعارض المصالح.
Test equal access to information and confidentiality before bid opening.|اختبر تكافؤ إتاحة المعلومات وسرية العروض قبل فتحها.
Recompute scores using the original criteria. Verify judgments and award reasons.|أعد احتساب الدرجات بالمعايير المعتمدة قبل الفتح وتحقق من مبررات التقييم والترسية.
Match signed terms to the award and check authority before work started.|طابق شروط العقد الموقّع مع الترسية وتحقق من التفويض قبل بدء العمل.
Combine changes and reassess total value, scope, duration and authority.|اجمع التغييرات وأعد تقييم القيمة والنطاق والمدة والصلاحية.
Identify off-contract spend, expired terms and unsupported renewals.|حدّد الإنفاق خارج العقود والشروط المنتهية والتجديدات دون مسوّغ.
Physically check goods and trace receipts into stock movements.|عاين السلع فعليًا وتتبّع الاستلام في حركات المخزون.
Inspect service outputs and confirm milestones with the end user.|افحص مخرجات الخدمات وأكّد إنجاز المراحل مع المستفيد النهائي.
Trace returns, delays and failures to remedies or approved waivers.|تتبّع المرتجعات والتأخر والإخفاقات حتى المعالجة أو الإعفاء المعتمد.
Check the order, acceptance and invoice match, alternatives and overrides.|افحص مطابقة أمر الشراء والقبول والفاتورة والبدائل المعتمدة والتجاوزات.
Recalculate rates, quantities, taxes, credits and net payable.|أعد احتساب الأسعار والكميات والضرائب والإشعارات الدائنة وصافي المستحق.
Verify the beneficiary and check duplicate invoices, settlements and reversals.|تحقق من المستفيد وافحص تكرار الفواتير والتسويات والقيود العكسية.
At cutoff, trace receipts to liabilities or payments and payments to delivery.|عند إقفال الفترة، اربط الاستلام بالالتزامات أو المدفوعات والمدفوعات بالتسليم.
Reconcile advances, retentions, guarantees, claims and final account.|طابق الدفعات المقدمة والمبالغ المحتجزة والضمانات والمطالبات والحساب الختامي.
Check supplier exit, revoked access, returned data and surviving obligations.|راجع إنهاء علاقة المورد وإلغاء صلاحياته وإعادة البيانات والالتزامات المستمرة.
Reconcile completed tests to the approved program and explain gaps.|طابق الاختبارات المنجزة مع البرنامج المعتمد وفسّر الفجوات.
Resolve conflicting evidence or explain the limits it places on conclusions.|عالج تعارض الأدلة أو بيّن أثره في حدود الاستنتاج.
Complete supervisory review and link each result to a workpaper.|استكمل المراجعة الإشرافية واربط كل نتيجة بورقة عمل.
Compare the condition to the criterion with evidence references.|قارن الوضع الفعلي بالمعيار المنطبق وأحِل إلى الأدلة.
Investigate causes with management and separate exposure from loss.|ابحث الأسباب مع الإدارة وميّز التعرّض المالي عن الخسارة المحققة.
Prioritize findings by likelihood and impact using the approved method.|رتّب الملاحظات حسب الاحتمال والأثر وفق المنهجية المعتمدة.
Validate facts with managers and record unresolved disagreements.|تحقق من الوقائع مع المسؤولين وسجّل أوجه الخلاف العالقة.
Check that proposed actions address causes and remaining risk.|تحقق من معالجة الإجراءات المقترحة للأسباب والمخاطر المتبقية.
Assign an accountable owner and due date to each action.|حدّد مسؤولًا وتاريخ استحقاق لكل إجراء متفق عليه.
Answer each objective within the scope and limits of the evidence.|قدّم استنتاجًا لكل هدف ضمن حدود النطاق والأدلة.
Conclude on governance, risk management and control effectiveness.|قيّم فاعلية الحوكمة وإدارة المخاطر والضوابط.
Explain scope limits, unmet standards, reasons and effects.|اشرح قيود النطاق والمعايير غير المستوفاة والأسباب والآثار.
Report scope, objectives, priorities, significance, conclusions, actions, owners and dates.|اعرض النطاق والأهداف والملاحظات بحسب الأولوية وأهميتها والاستنتاجات والإجراءات والمسؤولين والتواريخ.
Acknowledge progress and check the report for accuracy and clarity.|اذكر التقدم المحرز وراجع دقة التقرير ووضوحه.
Secure chief audit executive approval before authorized distribution.|احصل على موافقة الرئيس التنفيذي للتدقيق قبل التوزيع على المخوّلين.
Track actions and request dated proof of implementation from owners.|تابع الإجراءات واطلب من المسؤولين أدلة تنفيذ مؤرخة.
Verify implementation and tailor retesting to the risk.|تحقق من التنفيذ وحدّد نطاق إعادة الاختبار بحسب الخطر.
Record evidence and residual risk. Keep ineffective actions open.|وثّق الأدلة والخطر المتبقي وأبقِ الإجراءات غير الفعالة مفتوحة.
Document delays and discuss them with the chief audit executive.|وثّق أسباب التأخير وناقشها مع الرئيس التنفيذي للتدقيق.
Verify who accepted residual risk and their authority to do so.|تحقق من هوية من قبل الخطر المتبقي وصلاحيته لذلك.
Check that audit leadership escalated excessive risk to management and, if unresolved, the board.|تحقق من رفع الرئيس التنفيذي للتدقيق الخطر المتجاوز للحد المقبول إلى الإدارة العليا ثم المجلس إن بقي دون حل.
Distinguish verified remediation from authorized risk acceptance.|ميّز المعالجة التي جرى التحقق منها عن قبول الخطر من صاحب الصلاحية.
Secure the file and check holds before scheduled disposal.|أمّن الملف وراجع أوامر وقف الإتلاف قبل موعد الإتلاف.
Use recurring issues to inform future risk assessments and audits.|استفد من المسائل المتكررة في تقييم المخاطر ومهام التدقيق اللاحقة.""".splitlines()
assert len(CHECKS) == 72

CASES = [
('B16 B19 B22','Nine tablets missing?|هل فُقدت تسعة أجهزة لوحية؟',
'Of 60 tablets received at SAR 1,800 each, 51 remain on site. A second branch confirms six serial numbers. What exposure remains?|استُلم ٦٠ جهازًا بسعر ١٬٨٠٠ ريال للجهاز. وجدت ٥١ في الموقع وأكّد فرع آخر استلام ستة بأرقامها التسلسلية. ما المبلغ قيد التحقق؟',
'Three units × SAR 1,800 = SAR 5,400 unresolved. Reconcile repairs, transfers and returns at the same cutoff. Retest transfer recording even if all units turn up.|تبقى ثلاثة أجهزة بقيمة ٥٬٤٠٠ ريال قيد التحقق. طابق سجلات الإصلاح والنقل والمرتجعات في التاريخ نفسه. أعد اختبار تسجيل النقل حتى لو عُثر على الأجهزة كلها.'),
('A15 B07 B21','Refund to a third party|طلب رد مبلغ لطرف ثالث',
'A nonprofit receives an unexplained transfer. The sender asks for repayment to another company. Where does the evidence belong?|تلقّت جهة غير ربحية حوالة مجهولة السبب، وطلب المرسل ردها إلى شركة أخرى. أين تُحفظ الأدلة؟',
'Preserve originals in restricted storage. Refer immediately through the authorized confidential channel without tipping off the sender or delaying required reporting. Keep case details out of the general register.|احفظ الأصول في مكان مقيّد الوصول. أحِل الأمر فورًا عبر القناة السرية المختصة دون تنبيه المرسل أو تأخير أي إبلاغ واجب. أبقِ تفاصيل الحالة خارج السجل العام.'),
('B10 B11 B12','A score changed overnight|درجة تغيّرت ليلًا',
'A hospital evaluator raises one score. A complaint alleges a conflict. Does an unchanged winner settle the issue?|رفع مقيّم في مستشفى درجة أحد العروض. وردت شكوى بشأن تعارض مصالح. هل يحسم بقاء الفائز نفسه المسألة؟',
'Preserve both versions, approval history and locked criteria. Recalculate rankings. Review disclosures separately and refer the allegation independently, even if the ranking holds.|احفظ النسختين وسجل الاعتمادات والمعايير المعتمدة. أعد احتساب الترتيب وراجع الإفصاحات على حدة وأحِل الادعاء لمراجعة مستقلة حتى لو لم يتغير الترتيب.'),
('B05 B11 B12','Three bids, one error|ثلاثة عروض وخطأ واحد',
'Three contractors make the same unusual error in facilities bids. Which file do you check first?|تكرّر خطأ غير معتاد في ثلاثة عروض لخدمات المرافق. أي ملف تفحص أولًا؟',
'Test the buyer’s original formulas. Preserve bids and compare independent price schedules across like scopes. Similarity alone cannot establish collusion. Refer persistent indicators confidentially.|اختبر صيغ ملف المشتري الأصلي. احفظ العروض وقارن جداول الأسعار المستقلة لنطاقات متشابهة. التشابه وحده لا يثبت التواطؤ. أحِل المؤشرات المستمرة بسرية.'),
('A16 A18 B09 C17','A callback with no record|اتصال تحقق بلا سجل',
'Two supplier lists overlap. A selected file has no callback log before payment. What can you conclude?|تداخلت قائمتان للموردين. لا يتضمن أحد الملفات المختارة سجلًا لاتصال التحقق قبل السداد. ماذا تستنتج؟',
'Reconcile the full population, remove overlap and sample the remainder. A missing log leaves the call unverified. Test the documentation rule separately and retest later changes.|طابق مجتمع الفحص كاملًا واستبعد التكرار واختر عينة من الباقي. غياب السجل يترك وقوع الاتصال دون إثبات. افحص شرط التوثيق على حدة وأعد اختبار التغييرات اللاحقة.')]


def render(ar):
    tr = lambda pair: escape(pair.split('|')[ar])
    root = '/ar' if ar else ''
    digits = str.maketrans('0123456789ABC','٠١٢٣٤٥٦٧٨٩أبج') if ar else {}
    def identifier(idx):
        return 'ABC'[idx//24]+str(idx%24+1).zfill(2)
    codes = [identifier(i) for i in range(len(CHECKS))]
    def display(code):
        return (f'<bdi dir="ltr">{code}</bdi>' +
                (f' <bdi dir="rtl">{code.translate(digits)}</bdi>' if ar else ''))

    # Derive the static illustration from the same opening evidence as the
    # exercise. Never paint a full recovery bar while the controls are pending.
    due, transfers, recovered = 48000, 2, 30000
    paid = due * transfers
    excess = paid - due
    balance = excess - recovered
    amounts = dict(owed=due, paid=paid, returned=recovered, excess=excess, balance=balance)
    recovered_pct = 100 * recovered / excess
    if recovered_pct != 62.5:
        raise ValueError('Review the recovery rail and percentage labels')
    def formatted(n):
        printed = f'{n:,}'
        return printed.translate(digits).replace(',', '٬').replace('.', '٫') if ar else printed
    def money(n):
        return formatted(n) + ' ريال' if ar else 'SAR ' + formatted(n)
    shares = (formatted(recovered_pct) + '٪ مسترد · ' + formatted(100-recovered_pct) + '٪ متبقٍ'
              if ar else formatted(recovered_pct) + '% recovered · ' + formatted(100-recovered_pct) + '% open')
    opening = tr('0 / 72 documented · 0 exceptions · 0 inconclusive · 0 excluded|٠ / ٧٢ موثّق · ٠ استثناء · ٠ بأدلة غير كافية · ٠ مستبعد')

    def options(items):
        return ''.join(f'<option value="{i}">{tr(item)}</option>' for i,item in enumerate(items))

    def field(name, label, extra='', area=False, role=None):
        elem = (f'<textarea id="au-{name}" rows="2" maxlength="700" dir="auto"></textarea>' if area
                else f'<input id="au-{name}" {extra} maxlength="72">')
        if role is not None:
            elem=f'<textarea id="au-{name}" rows="2" maxlength="72" dir="auto">{tr(role)}</textarea>'
        return f'<div><label for="au-{name}">{tr(label)}</label>{elem}</div>'

    nav = ['payment','register','cases']
    sections = ['Payment exercise|تمرين السداد','Evidence register|سجل الأدلة','Five cases|خمس حالات']
    short_sections = ['Payment|الدفعة','Register|السجل','Cases|الحالات']
    headings = ['Planning|التخطيط','Fieldwork|العمل الميداني','Reporting and follow-up|التقرير والمتابعة']
    outcomes = ['To review|قيد المراجعة','Supported|مؤيد بالأدلة','Exception|استثناء','Inconclusive|أدلة غير كافية','Excluded|مستبعد']
    jump = ''.join(f'<a href="#{anchor}"><span class="au-long"><bdi>0{n+1}</bdi> {tr(label)}</span><span class="au-short">{tr(short_sections[n])}</span></a>'
                   for n,(anchor,label) in enumerate(zip(nav,sections)))
    rows = []
    for idx,line in enumerate(CHECKS):
        code = codes[idx]
        rows.append(f'''<div class="au-row" data-check="{code}" data-stage="{idx//24}">
<button type="button" class="au-toggle" id="check-{code}" aria-expanded="false" aria-controls="au-editor">
<span class="au-code">{display(code)}</span>
<span class="au-label">{tr(line)}</span><span class="au-pill">{tr(outcomes[0])}</span>
<span class="au-symbol" aria-hidden="true"></span></button></div>''')
    examples = []
    for n,(refs,title,question,insight) in enumerate(CASES,1):
        links=' '.join(f'<a href="#check-{code}">{display(code)}</a>' for code in refs.split())
        examples.append(f'''<article class="sp-card">
<span class="sp-tag">{tr('Case|حالة')} {str(n).translate(digits)}</span><h3>{tr(title)}</h3>
<p>{tr(question)}</p><details><summary>{tr('Review the reasoning|راجع التحليل')}</summary>
<p>{tr(insight)}</p><div class="sp-actions">{tr('Open a check|افتح بندًا')} {links}</div></details></article>''')

    return f'''
<nav class="au-jump" aria-label="{tr('Audit sections|أقسام التدقيق')}">{jump}</nav>
<noscript><p>{tr('The example uses the starting figures. Enable JavaScript to change the evidence or edit the register. You can still read the case studies.|يعرض المثال الأرقام الابتدائية. فعّل جافاسكربت لتغيير الأدلة أو تعديل السجل. يمكنك قراءة دراسات الحالة مباشرة.')}</p></noscript>
<section id="payment" class="sp-gap au-payment sp-card" aria-labelledby="au-p-head">
<div class="au-task">
<div class="sp-tag">{tr('Fictional exercise|تمرين افتراضي')} · {display('B21')}</div>
<h2 id="au-p-head">{tr('Was this invoice paid twice?|هل سُدّدت هذه الفاتورة مرتين؟')}</h2>
<p>{tr('One approved invoice for SAR 48,000. Two payment instructions for the full amount. Change the bank evidence and follow the money.|فاتورة معتمدة بقيمة ٤٨٬٠٠٠ ريال، وأمرا دفع بكامل المبلغ. غيّر ما يثبته كشف الحساب وتتبّع حركة الأموال.')}</p>
<label for="au-bank">{tr('Bank evidence|دليل التسوية البنكية')}</label>
<select id="au-bank">{options(['Both transfers settled|تمت تسوية الحوالتين','One reversal verified|عُكست إحدى الحوالتين','Settlement unverified|لم تتأكد التسوية بعد'])}</select>
<div id="au-refund-block">
<label for="au-refund">{tr('Recovery evidence|دليل الاسترداد')}</label>
<select id="au-refund">{options(['SAR 30,000 verified|تأكد استرداد ٣٠٬٠٠٠ ريال','SAR 30,000 promised|وعد برد ٣٠٬٠٠٠ ريال','Full refund verified|تأكد الاسترداد كاملًا'])}</select></div>
</div>
<div class="sp-dark au-result" role="status" aria-atomic="true">
<span class="au-eyebrow">{tr('Outstanding recovery|المتبقي للتحصيل')}</span>
<strong id="au-balance">{money(balance)}</strong>
<dl>{''.join(f'<div><dt>{tr(label)}</dt><dd id="au-{key}">{money(amounts[key])}</dd></div>' for key,label in [('paid','Settled|المسدّد فعليًا'),('owed','Obligation|المستحق الأصلي'),('excess','Overpayment|المبلغ الزائد'),('returned','Verified refund|المسترد المثبت')])}</dl>
<div id="au-recovery"><div class="au-rail" aria-hidden="true"><span id="au-fill" class="au-partial"></span></div><div id="au-percent">{shares}</div></div>
<p id="au-lesson">{tr('The percentages use the excess payment. The open balance is exposure. Establish any loss separately.|أساس النسب هو المبلغ الزائد. الرصيد المتبقي تعرّض مالي، وإثبات الخسارة يتطلب تقييمًا مستقلًا.')}</p>
</div></section>
<details class="au-actions sp-card"><summary>{tr('Draft the finding and assign follow-up|صُغ الملاحظة وحدّد مسؤوليات المتابعة')}</summary>
<p class="sp-note">{tr('Exercise only. Use role names. Recovery and control retesting can finish on different dates. Changes to the evidence update the draft.|للتدريب فقط. استخدم مسميات الأدوار. قد يختلف تاريخ التحصيل عن تاريخ إعادة الاختبار. تتغير المسودة عند تعديل الأدلة.')}</p>
<div class="sp-grid">
{field('finance','Recovery owner|مسؤول الاسترداد', role='Finance|المالية')}
{field('due','Recovery due date|موعد الاسترداد','type="date"')}
{field('owner','Control owner|مسؤول الضابط', role='Accounts payable|الحسابات الدائنة')}
{field('retest','Retest date|تاريخ إعادة الاختبار','type="date"')}</div>
<label for="au-finding">{tr('Finding for review|مسودة الملاحظة للمراجعة')}</label>
<textarea id="au-finding" rows="6" readonly></textarea>
<div class="sp-actions">
<button class="sp-btn" id="au-note">{tr('Download draft|نزّل المسودة')}</button>
<button class="sp-ghost" id="au-prompt">{tr('Copy AI review prompt|انسخ طلب المراجعة بالذكاء الاصطناعي')}</button>
<a href="#check-B21">{tr('Open check B21|افتح البند ب٢١')}</a></div>
<p class="sp-note">{tr('The prompt includes the fictional evidence only. Nothing is sent to an AI service.|يقتصر الطلب على الأدلة الافتراضية. لا يرسل الموقع أي بيانات إلى خدمات الذكاء الاصطناعي.')}</p>
</details>

<section id="register" class="sp-gap sp-card" aria-labelledby="au-r-head">
<div class="sp-tag">{tr('72 checks · 3 stages|٧٢ بندًا · ٣ مراحل')}</div>
<h2 id="au-r-head">{tr('Evidence register|سجل الأدلة')}</h2>
<p>{tr('Open any check to record the procedure and result. Add a workpaper reference, or explain an exclusion. A documented test can still reveal an exception.|افتح بندًا لتوثيق الإجراء ونتيجته. أضف مرجع ورقة العمل أو برّر الاستبعاد. توثيق الاختبار لا يعني اجتيازه.')}</p>
<p class="au-warning">{tr('Use only reference codes and role titles. Leave out personal, bank and confidential information. Entries stay on this page. Download a working copy before leaving or switching languages. Files are unencrypted.|استخدم رموز المراجع والمسميات الوظيفية فقط. تجنّب البيانات الشخصية والمصرفية والسرية. تبقى المدخلات في الصفحة. نزّل نسخة عمل قبل المغادرة أو تغيير اللغة. الملفات غير مشفّرة.')}</p>
<div class="sp-actions">
<button id="au-csv" class="sp-btn">{tr('Export register (CSV)|تصدير السجل (CSV)')}</button>
<button id="au-json" class="sp-ghost">{tr('Save working copy|حفظ نسخة عمل')}</button>
<button id="au-report" class="sp-ghost">{tr('Download review summary|تنزيل ملخص المراجعة')}</button></div>
<details class="au-restore"><summary>{tr('Resume from a working copy|استئناف العمل من نسخة محفوظة')}</summary>
<label for="au-file">{tr('Choose a JSON working copy to open on this device. This replaces the current register.|اختر نسخة عمل بصيغة JSON لفتحها على هذا الجهاز واستبدال السجل الحالي بها.')}</label>
<input type="file" accept=".json,application/json" id="au-file">
<div class="au-pick" id="au-picker" hidden>
<button type="button" class="sp-ghost" id="au-choose" aria-describedby="au-name">{tr('Choose JSON file|اختر ملف JSON')}</button>
<bdi id="au-name" role="status" dir="auto">{tr('No file selected|لم تختر ملفًا')}</bdi>
</div>
<button class="sp-ghost" id="au-load">{tr('Load copy|فتح النسخة')}</button>
<span id="au-loaded" role="status"></span>
</details>
<div class="au-progress"><strong id="au-summary">{opening}</strong>
<progress id="au-progress" value="0" max="72" aria-label="{tr('Documented checks|البنود الموثقة')}"></progress></div>
<div class="au-filters">
<div><label for="au-stage">{tr('Stage|المرحلة')}</label><select id="au-stage">{options(headings)}<option value="all">{tr('All stages|كل المراحل')}</option></select></div>
<div><label for="au-filter">{tr('Result|النتيجة')}</label><select id="au-filter"><option value="all">{tr('All results|جميع النتائج')}</option>{options(outcomes)}<option value="todo">{tr('Incomplete|غير مكتمل')}</option></select></div>
<div><label for="au-query">{tr('Search checks|البحث في البنود')}</label><input type="search" id="au-query" placeholder="{tr('All stages, e.g. B09|كل المراحل، مثل ب٠٩')}" maxlength="70"></div>
</div>
<div class="au-tools"><span id="au-count" role="status">{tr('All stages · |كل المراحل · ')}{formatted(len(CHECKS))}{tr(' checks| بندًا')}</span>
<button id="au-all" class="sp-ghost">{tr('Show all|عرض الكل')}</button></div>
<div id="au-rows">{''.join(rows)}</div>
<div id="au-editor" hidden>
<div class="sp-grid">
<div><label for="au-result">{tr('Result|النتيجة')}</label><select id="au-result">{options(outcomes)}</select></div>
{field('ref','Workpaper reference|مرجع ورقة العمل','dir="auto" placeholder="WP-17"')}
</div>
{field('test','Procedure and result, or exclusion reason|الإجراء والنتيجة أو مبرر الاستبعاد',area=True)}
<details id="au-follow"><summary>{tr('Action and retest|الإجراء وإعادة الاختبار')}</summary>
{field('action','Action and evidence to request|الإجراء والأدلة المطلوبة',area=True)}
<div class="au-filters">
{field('who','Accountable role|المسؤول','dir="auto"')}
{field('when','Due date|تاريخ الاستحقاق','type="date"')}
{field('later','Retest date|تاريخ إعادة الاختبار','type="date"')}
</div></details>
<div class="sp-actions"><button id="au-close" class="sp-btn">{tr('Done|تم')}</button>
<span id="au-state" role="status"></span></div>
</div>
<p class="sp-note">{tr('Check IDs follow Procurement Audit & Assurance, Saudi edition, pp. 8–9, 16–17 and 28–29. The register is separate from the book. The summary is a draft for professional review.|تتبع الرموز ترتيب دليل تدقيق المشتريات ومهام التأكيد، النسخة السعودية، ص ٨–٩ و١٦–١٧ و٢٨–٢٩. السجل مستقل عن الكتاب. الملخص مسودة للمراجعة المهنية.')}</p>
</section>

<section id="cases" class="sp-gap" aria-labelledby="au-c-head">
<div class="sp-tag">{tr('Saudi casebook · Practice|تطبيقات سعودية · تدريب')}</div>
<h2 id="au-c-head">{tr('What would you check first?|بماذا تبدأ الفحص؟')}</h2>
<p>{tr('Five fictional cases from the audit guide, pages 36–40. Decide before revealing the analysis. For live issues, follow your mandate and current reporting requirements.|خمس حالات افتراضية من دليل التدقيق، ص ٣٦–٤٠. حدّد خطوتك قبل كشف التحليل. في الحالات الفعلية التزم بصلاحياتك ومتطلبات الإبلاغ السارية.')}</p>
<div class="sp-grid au-cases">{''.join(examples)}
<article class="sp-dark"><h3>{tr('From one case to a stronger process|من مراجعة حالة إلى تحسين الإجراء')}</h3>
<p>{tr('Check how your team records acceptance before payment, then assign an improvement with a date and owner.|اختبر كيف يوثّق فريقك القبول قبل السداد ثم حدّد إجراء تحسين ومسؤولًا وموعدًا.')}</p>
<div class="sp-actions"><a class="sp-ghost" href="{root}/assessment/#pa-list">{tr('Assess the evidence|قيّم الأدلة')}</a>
<a class="sp-ghost" href="{root}/roadmap/">{tr('Build a roadmap|ضع خطة تحسين')}</a></div></article>
</div></section>'''
