"""Bilingual reference desk. Every example is fictional and editable in the browser."""
from html import escape
from . import quantities, saudi

METRICS = [
    # title, numerator, denominator, worked example, evidence and next step
    (('Contract coverage','الإنفاق المغطى بعقود'), ('Spend under valid contracts (SAR)','الإنفاق بموجب عقود سارية (ريال)'), ('Addressable spend (SAR)','الإنفاق القابل للتعاقد (ريال)'),720000,900000,
     ('Match purchase lines to active contracts on the order date. Inspect the largest uncovered category first.', 'اربط بنود الشراء بالعقود السارية في تاريخ كل أمر شراء. ابدأ بأعلى فئة إنفاق غير مغطاة بعقد.')),
    (('Orders issued before work began','إصدار أوامر الشراء قبل بدء العمل'), ('Orders issued before the start date','الأوامر الصادرة قبل تاريخ البدء'), ('Orders with work started','الأوامر التي بدأ تنفيذها'), 71,80,
     ('Compare order timestamps with actual start records. Report missing dates separately and investigate retrospective approvals.', 'قارن وقت إصدار الأمر بسجل بدء العمل الفعلي. احصر التواريخ المفقودة على حدة وراجع الموافقات اللاحقة.')),
    (('On-time, in-full delivery','التسليم الكامل في الموعد'), ('Lines delivered in full by the due date','البنود المستلمة كاملة في الموعد'), ('Lines due in the period','البنود المستحقة خلال الفترة'),47,50,
     ('Match receipts to the agreed schedule. Count undelivered lines due this period in the total. Show early deliveries separately if early arrival matters.', 'طابق سجلات الاستلام مع الجدول المتفق عليه. ضمّن البنود المستحقة التي لم تصل. افصل التسليم المبكر إذا كان له أثر على التشغيل.')),
    (('First-pass acceptance','القبول من المرة الأولى'), ('Lots accepted without rework','الدفعات المقبولة دون إعادة عمل'), ('Lots inspected for the first time','الدفعات التي فُحصت للمرة الأولى'),34,40,
     ('Use the first inspection of each lot. Compare rejection reasons before requesting a supplier action plan.', 'اعتمد الفحص الأول لكل دفعة. قارن أسباب الرفض قبل طلب خطة تصحيحية من المورّد.')),
    (('Overdue requisitions','طلبات الشراء المتأخرة'), ('Open requests past their due date','الطلبات المفتوحة المتجاوزة للمهلة'), ('Open requests at cutoff','الطلبات المفتوحة في تاريخ القياس'),5,20,
     ('Use a single cutoff date. Split delayed requests by approval stage and give the oldest one an owner.', 'استخدم تاريخ قياس موحدًا. صنّف الطلبات المتأخرة حسب مرحلة الموافقة وحدد مسؤولًا لأقدم طلب.')),
    (('Competitive awards by count','الترسيات عبر المنافسة بالعدد'), ('Awards with two or more valid bids','الترسيات بعرضين مستوفيين أو أكثر'), ('Awards in scope','الترسيات المشمولة بالقياس'),18,24,
     ('Check the bid register against evaluation records. Review single-bid categories. Two bids is an example definition, not a legal threshold.', 'طابق سجل العروض مع محاضر التقييم. راجع فئات العرض الوحيد. عدد العرضين هنا لأغراض القياس فقط ولا يحدد متطلبًا نظاميًا.')),
    (('Invoice match on first review','مطابقة الفواتير من أول مراجعة'), ('Invoices matched without corrections','الفواتير المطابقة دون تصحيح'), ('Invoices reviewed for the first time','الفواتير التي روجعت للمرة الأولى'),165,200,
     ('Check quantity, price and receipt against the order. Classify exceptions by cause before changing the workflow.', 'راجع الكمية والسعر والاستلام مقابل أمر الشراء. صنّف الاستثناءات حسب السبب قبل تعديل مسار العمل.')),
    (('Invoices paid on time','سداد الفواتير في موعدها'), ('Invoices settled by the due date','الفواتير المسددة في موعدها'), ('Invoices due in the period','الفواتير المستحقة في الفترة'),27,30,
     ('Check settlement dates against agreed due dates. Include unpaid invoices already due and explain any disputes.', 'قارن تواريخ التسوية بمواعيد الاستحقاق المتفق عليها. أدرج الفواتير المستحقة غير المسددة وبيّن مواضع النزاع.')),
    (('Renewal readiness','الجاهزية للتجديد'), ('Decisions recorded before notice cutoff','القرارات الموثقة قبل انتهاء مهلة الإشعار'), ('Contracts with notice cutoff in period','العقود التي تنتهي مهلة إشعارها خلال الفترة'),7,10,
     ('Read the notice clause, including automatic extensions. Flag open decisions before the next notice deadline.', 'راجع بند الإشعار بما فيه التمديد التلقائي. نبّه المعنيين إلى القرارات المعلقة قبل موعد الإشعار التالي.')),
    (('Corrective actions closed on time','إغلاق الإجراءات التصحيحية في الموعد'), ('Actions verified closed by deadline','الإجراءات التي تحقق إغلاقها في الموعد'), ('Corrective actions due','الإجراءات التصحيحية المستحقة'),12,15,
     ('Use retest evidence instead of a verbal update. Separate reopened cases and follow up on the oldest unresolved issue.', 'اعتمد دليل إعادة الفحص عند الإغلاق. افصل الحالات المعاد فتحها وتابع أقدم ملاحظة معلقة.')),
    (('Complete purchase requests','اكتمال طلبات الشراء'), ('Requests complete on first submission','الطلبات المكتملة من أول تقديم'), ('New requests received','الطلبات الجديدة المستلمة'),63,75,
     ('Use one checklist for scope, funding and approval. Identify the most frequently missing item and update the request form.', 'وحّد قائمة التحقق من النطاق والتمويل والموافقة. حدّد أكثر العناصر نقصًا وعدّل نموذج الطلب.')),
    (('Supplier review coverage','تغطية مراجعات المورّدين'), ('Suppliers reviewed as scheduled','المورّدون الذين تمت مراجعتهم في الموعد'), ('Suppliers scheduled for review','المورّدون المقرر مراجعتهم'),16,20,
     ('Compare signed review records with the supplier plan. List outstanding high-risk suppliers before reviewing the aggregate.', 'قارن المحاضر المعتمدة بخطة المراجعة. احصر المورّدين مرتفعي المخاطر الذين لم تُستكمل مراجعتهم قبل قراءة النسبة الإجمالية.'))
]
TECH = [
    ('ERP',('Requisitions and budgets','الطلبات والميزانيات'),('Can a revised request exceed its approved budget without a new check?', 'هل يتيح النظام تعديل الطلب بما يتجاوز الميزانية المعتمدة دون إعادة التحقق؟'),('Amend a test order. Inspect the approval history and budget balance.', 'عدّل أمرًا تجريبيًا وافحص سجل الموافقات ورصيد الميزانية.')),
    ('eSourcing', ('Tenders and evaluations','المنافسات والتقييم'), ('Can the team reproduce the commercial score after the tender closes?', 'هل يستطيع الفريق إعادة احتساب الدرجة التجارية بعد إغلاق المنافسة؟'), ('Export a fictional event with an amendment. Verify criteria versions and score calculations.', 'صدّر بيانات منافسة افتراضية تتضمن تعديلًا. تحقّق من نسخ المعايير وحساب الدرجات.')),
    ('CLM',('Contract management','إدارة دورة حياة العقود'), ('What happens when an amendment moves the notice date?', 'ماذا يحدث عند تغيير تاريخ الإشعار بملحق عقد؟'),('Move the date on a test contract. Verify the reminder changes and the prior version remains accessible.', 'غيّر التاريخ في عقد تجريبي. تحقق من تحديث التنبيه وإمكانية الرجوع للنسخة السابقة.')),
    ('P2P',('Ordering and payments','الشراء والسداد'),('What if the supplier invoices 40 units and only 36 arrive?', 'ماذا يحدث إذا كانت الفاتورة تخص ٤٠ وحدة ولم يصل سوى ٣٦؟'),('Run an order, receipt and invoice match. Locate the exception, its owner and resolution record.', 'طابق أمر الشراء مع الاستلام والفاتورة. تتبّع الاستثناء ومسؤوله وسجل معالجته.')),
    ('SRM',('Supplier performance','أداء المورّدين'),('How does a disputed delivery affect the monthly score?', 'كيف يؤثر الخلاف على تسليم شحنة في نتيجة الشهر؟'),('Reopen an incident. Check who can amend it and how a correction flows to the scorecard.', 'أعد فتح حالة وافحص صلاحية تعديلها وأثر التصحيح على بطاقة الأداء.')),
    ('BI',('Analytics','تحليل البيانات'),('Can you trace a percentage back to the source rows?', 'هل يمكن تتبّع النسبة إلى السجلات الأصلية؟'),('Reconcile totals to the ledger and test the date filter across month-end.', 'طابق الإجمالي مع دفتر الأستاذ وجرّب مرشح التاريخ عند نهاية الشهر.')),
    ('AI',('Document review','مراجعة المستندات بالذكاء الاصطناعي'),('Can the tool flag a difference between dispatch and delivery?', 'هل تميّز الأداة بين الإرسال والتسليم؟'),('Use paired Arabic and English clauses. Check the quoted wording, uncertainty and escalation path.', 'اختبر بندين متناظرين بالعربية والإنجليزية وراجع النص المقتبس ومواضع الشك وآلية الإحالة للمراجعة.'))
]
PILOT = [
    (('Arabic and English accuracy','دقة العربية والإنجليزية'),('Compare both languages against a human answer key. Change one obligation, one date and one delivery term. Record every miss.', 'قارن اللغتين بإجابة مرجعية أعدها مختص. غيّر التزامًا وتاريخًا وشرط تسليم، وسجّل ما أغفلته الأداة.')),
    (('Evidence and uncertainty','الأدلة وحدود الإجابة'),('Remove a page. Demand a source for each finding and verify that missing evidence stays unresolved.', 'احذف صفحة واطلب مصدرًا لكل ملاحظة. تأكد من بقاء المسائل التي تنقصها أدلة دون حسم.')),
    (('Access and retention','الصلاحيات والاحتفاظ بالبيانات'),('Have the responsible team check data locations, access boundaries, reuse, retention and deletion terms against approved policy.', 'اطلب من الفريق المختص مقارنة مواقع البيانات والصلاحيات وشروط إعادة الاستخدام والاحتفاظ والحذف بالسياسة المعتمدة.')),
    (('Human authority','صلاحية اتخاذ القرار'),('Show how a reviewer corrects an output. Verify that an attachment cannot trigger an award, message or payment.', 'اطلب عرض خطوات تصحيح المراجع للمخرجات وتحقق من أن المرفق لا يؤدي إلى ترسية أو إرسال رسالة أو سداد.')),
    (('Cost per accepted review','تكلفة المراجعة المقبولة'),('Include licenses, usage, integration, rework and reviewer time. Divide by accepted reviews and compare with the manual baseline.', 'اجمع تكلفة التراخيص والاستخدام والربط وإعادة العمل ووقت المراجع. اقسمها على عدد المراجعات المقبولة وقارن بالعمل اليدوي.')),
    (('Exit and continuity','الخروج واستمرارية العمل'),('Export test records and restore them elsewhere. Check how work continues during an outage or a model change.', 'صدّر السجلات التجريبية واستعدها في بيئة أخرى. تحقّق من استمرارية العمل عند الانقطاع أو تغيير النموذج.'))
]

def render(ar):
    def t(en,arabic):
        return arabic if ar else en
    lang = t('en','ar')
    base=t('/','/ar/')
    areas=[
        ('kpi',t('Performance indicators','مؤشرات الأداء')),
        ('calculate',t('Supplier concentration','تركّز الإنفاق')),
        ('quantities',t('Pack sizes and stock levels','أحجام العبوات ومستويات المخزون')),
        ('technology',t('Technology map','خريطة التقنية')),
        ('buying',t('Buying AI','شراء حلول الذكاء الاصطناعي')),
        ('saudi',t('Saudi resources','مراجع سعودية'))
    ]
    def heading(i,desc):
        anchor,name=areas[i]
        metric = ' id="otif"' if anchor=='kpi' else ''
        return f'<section id="{anchor}" class="dk-part"><div class="dk-head"><span aria-hidden="true">0{i+1}</span><h2{metric}>{name}</h2></div><p class="dk-desc">{desc}</p>'
    def button(id,label,secondary=False):
        return f'<button type="button" class="sp-{"ghost" if secondary else "btn"}" id="dk-{id}">{label}</button>'
    def link(path, label):
        return f'<a href="{base}{path}">{label}</a>'
    labels=t(('KPIs','Supplier share','Quantities','Technology','Buying AI','Saudi resources'),('المؤشرات','حصص المورّدين','الكميات','التقنية','شراء حلول الذكاء الاصطناعي','مراجع سعودية'))
    nav=''.join(f'<a href="#{i}">{label}</a>' for (i,_),label in zip(areas,labels))
    html=f'<nav class="dk-index" aria-label="{t("On this page","في هذه الصفحة")}">{nav}</nav>'
    html+=f'<noscript>{t("Enable JavaScript for calculations and downloads.","فعّل جافاسكربت للحساب والتنزيل.")}</noscript>'
    html+=heading(0,t('Each KPI keeps its inputs until you reload. Count each record once for the same period and scope.', 'يحتفظ كل مؤشر بمدخلاته حتى تعيد تحميل الصفحة. احتسب كل سجل مرة واحدة ضمن الفترة والنطاق نفسيهما.'))
    opts=''.join(f'<option value="{i}" data-a="{escape(t(*a))}" data-b="{escape(t(*b))}" data-n="{n}" data-d="{d}" data-tip="{escape(t(*tip))}">{t(*title)}</option>' for i,(title,a,b,n,d,tip) in enumerate(METRICS))
    init,first,second,n,d,tip=METRICS[0]
    html+=f'''<div class="sp-grid dk-kpis">
      <div class="sp-card">
       <label for="dk-picker" class="dk-label">{t("Indicator","المؤشر")} <bdi id="dk-inline" dir="ltr" aria-hidden="true"></bdi></label><select id="dk-picker">{opts}</select>
       <label for="dk-a" id="dk-al">{t(*first)}</label><input id="dk-a" value="{n}" inputmode="decimal" dir="ltr" maxlength="23" aria-describedby="dk-message">
       <label for="dk-b" id="dk-bl">{t(*second)}</label><input id="dk-b" value="{d}" inputmode="decimal" dir="ltr" maxlength="23" aria-describedby="dk-message">
       <div class="sp-actions">{button("metriccsv",t("Download KPI (CSV)","تنزيل المؤشر (CSV)"))}{button("metricprint",t("Print KPI","طباعة المؤشر"),True)}{button("reset",t("Reset this KPI","إعادة ضبط هذا المؤشر"),True)}</div>
      </div>
      <div class="sp-dark dk-kpiresult">
       <div class="dk-gauge">
        <svg viewBox="0 0 230 130" aria-hidden="true"><path d="M 15 115 A 100 100 0 0 1 215 115" pathLength="100" stroke="#425d80"/><path id="dk-arc" d="M 15 115 A 100 100 0 0 1 215 115" pathLength="100" stroke="#91e5d1" stroke-dasharray="80 100"/></svg>
        <bdi id="dk-percent" dir="ltr">80%</bdi>
       </div>
       <div role="status" aria-atomic="true"><strong id="dk-name">{t(*init)}</strong><span id="dk-message" dir="auto">720,000 ÷ 900,000 × 100 = 80%</span></div>
       <p id="dk-tip">{t(*tip)}</p>
      </div>
      </div>
      <div class="dk-links">{link('invoice/',t('Check one invoice line','تحقّق من بند فاتورة'))}{link('insights/#charts',t('Choose a chart','اختر الرسم المناسب'))}{link('playbooks/#play-dashboard',t('Build a KPI dashboard','صمّم لوحة المؤشرات'))}</div></section>'''
    # One set of example amounts supplies the input and the read-only chart.
    example = (420000, 260000, 120000, 100000, 100000)
    starting_amounts = '\n'.join(map(str, example))
    total = sum(example)
    def local_number(value):
        printed = f'{value:,}'
        return printed.translate(str.maketrans('0123456789,', '٠١٢٣٤٥٦٧٨٩٬')) if ar else printed
    def portion(value):
        share, rest = divmod(value * 100, total)
        if rest:
            raise ValueError('Update the static supplier chart for fractional shares')
        return share
    def share_text(n):
        return local_number(n) + t('%', '٪')
    def bar(row, amount):
        n = portion(amount)
        title = t('Supplier ', 'المورّد ') + local_number(row)
        return (f'<div><div><span>{title}</span><bdi dir="ltr">{share_text(n)}</bdi></div>'
                f'<progress aria-hidden="true" max="100" value="{n}"></progress></div>')
    ranks = ''.join(bar(i, amount) for i, amount in
                    sorted(enumerate(example, 1), key=lambda p: -p[1]))
    first_share = share_text(portion(max(example)))
    amount_label = t('Total of SAR ', 'إجمالي الإنفاق ') + local_number(total)
    number_label = t(' · Supplier count ', ' ريال · عدد المورّدين ') + local_number(len(example))

    html+=heading(1,t('What share of spend goes to your largest supplier? Enter one amount per supplier in SAR. Combine related entities if you want to assess common ownership.', 'ما حصة أكبر مورّد من الإنفاق؟ أدخل مبلغًا واحدًا بالريال لكل مورّد. اجمع مبالغ الشركات التابعة للمالك نفسه إذا كنت تقيس التركّز على مستوى المجموعة.'))
    html+=f'''<div class="sp-grid"><div class="sp-card">
        <label for="dk-amounts">{t('Supplier amounts, one per line','مبالغ المورّدين، مبلغ في كل سطر')}</label>
        <textarea id="dk-amounts" rows="5" inputmode="text" dir="ltr" maxlength="4000" spellcheck="false" aria-describedby="dk-err">{starting_amounts}</textarea>
        <p class="sp-note">{t('Use up to 100 suppliers and two decimal places. Leave out names and confidential figures.', 'أدخل حتى ١٠٠ مورّد بمنزلتين عشريتين كحد أقصى. لا تدرج أسماء أو أرقامًا سرية.')}</p>
        <div class="sp-actions">{button("sharecsv",t('Download shares (CSV)','تنزيل الحصص (CSV)'))}{button("shareprint",t("Print summary","طباعة الملخّص"),True)}{button("share-reset",t('Reset amounts','استعادة المبالغ'),True)}</div></div>
        <div class="sp-card dk-shares">
         <p class="dk-rank-note" id="dk-rank-note" hidden>{t("The chart shows the five largest shares and combines the rest. Supplier numbers refer to the input order.", "يعرض الرسم أكبر خمس حصص ويجمع البقية. تشير أرقام المورّدين إلى ترتيب إدخالهم.")}</p>
         <div role="status" aria-atomic="true"><span id="dk-err"></span><div id="dk-total"><strong>{t('Largest share ', 'أكبر حصة ')}<bdi dir="ltr">{first_share}</bdi></strong><p>{amount_label}{number_label}</p></div></div>
         <div id="dk-ranks">{ranks}</div>
         <details><summary>{t("How to read this","كيف تقرأ النتيجة؟")}</summary><p>{t("Share equals supplier spend divided by total spend. Check whether another qualified supplier could cover the same demand. A high share alone cannot establish supply risk.", "الحصة هي إنفاق المورّد مقسومًا على الإجمالي. تحقّق من قدرة مورّد آخر مؤهل على تغطية الاحتياج ذاته. لا تكفي الحصة المرتفعة وحدها لتحديد مخاطر التوريد.")}</p></details>
        </div></div>
        <div class="dk-links">{link('spend/',t("Analyze spend by group and contract","حلّل الإنفاق حسب المجموعة والعقد"))}{link('calculators/#roi',t("Return on investment","العائد على الاستثمار"))}{link('calculators/#terms',t("Payment terms","شروط السداد"))}{link('calculators/#risk',t('Supplier risk','مخاطر المورّد'))}{link('calculators/#tco',t("Cost of ownership","تكلفة التملّك"))}</div></section>'''
    html+=heading(2,t('Compare two packs for one requirement or check when to review stock. Use the examples or enter your own figures.', 'قارن بين حجمين من العبوات لتلبية احتياج واحد، أو حدّد متى تراجع مستوى المخزون. استخدم المثالين أو أدخل أرقامك.'))
    html+=quantities.render(ar)+'</section>'
    html+=heading(3,t('Choose the process that needs attention. Ask each provider to run the same demonstration on fictional records.', 'اختر العملية التي تحتاج إلى تحسين. اطلب من كل مزوّد تنفيذ الاختبار نفسه على سجلات افتراضية.'))
    html+='<div class="dk-map">'
    for code,process,test,case in TECH:
        html+=f'<details><summary><bdi lang="en" dir="ltr">{code}</bdi> {t(*process)}</summary><p><strong>{t(*test)}</strong></p><p>{t(*case)}</p></details>'
    html+='</div></section>'
    html+=heading(4,t('Review one provider at a time against the same pilot. Mark a check verified only after a reviewer confirms its evidence. Export your work before leaving the page.', 'قيّم كل مزوّد على حدة بالتجربة نفسها. اختر «تم التحقّق» بعد مراجعة الدليل فقط. نزّل عملك قبل مغادرة الصفحة.'))
    states=['<option value="'+str(i)+'">'+s+'</option>' for i,s in enumerate([t('Pending','قيد المراجعة'),t('Evidence missing','الدليل مفقود'),t('Gap found','توجد فجوة'),t('Verified','تم التحقّق')])]
    rows=''
    for idx,(title,case) in enumerate(PILOT):
        rows+=f'''<div class="dk-check"><div><h3>{t(*title)}</h3><p>{t(*case)}</p></div>
         <div><label for="dk-s{idx}">{t("Status","الحالة")}<span class="dk-sr"> {t(*title)}</span></label><select id="dk-s{idx}">{''.join(states)}</select>
         <label for="dk-e{idx}">{t("Evidence reference","مرجع الدليل")}<span class="dk-sr"> {t(*title)}</span></label><input id="dk-e{idx}" maxlength="90" autocomplete="off" dir="auto" placeholder="{t('e.g. Test 04','مثال، اختبار ٠٤')}"></div></div>'''
    html+=f'''<div class="sp-card dk-review"><div class="dk-intro"><div class="sp-tag">{t('Pilot review','مراجعة التجربة')}</div>
       <div id="dk-progress" role="status">{t('Verified with evidence 0 of 6','فحوص موثّقة بالدليل ٠ من ٦')}</div></div>
       <p class="sp-note">{t("Enter reference codes only. Keep sensitive details in your approved system. Completing these checks does not authorize an award.", "أدخل الرموز المرجعية فقط، واحتفظ بالتفاصيل الحساسة في نظامك المعتمد. إكمال الفحوص لا يمنح صلاحية الترسية.")}</p>
       {rows}
       <p id="dk-verify" role="status">{t('Resolve gaps with the provider and retest before any recommendation.','عالج الفجوات مع المزوّد وأعد الاختبار قبل تقديم أي توصية.')}</p><div class="sp-actions">{button('pilotcsv',t('Download review (CSV)','تنزيل المراجعة (CSV)'))}{link('practice/#clauses',t('Try the bilingual test','جرّب اختبار اللغتين'))}</div>
       </div></section>'''
    html+=heading(5,t('Confirm which rules apply to the entity, funding and procurement date. For a private purchase, also check the contract and internal policy. Keep a dated copy of the source you rely on.', 'تحقّق مما ينطبق على الجهة والتمويل وتاريخ الشراء. وفي القطاع الخاص راجع أيضًا العقد والسياسة الداخلية. احتفظ بنسخة مؤرخة من المرجع المعتمد.'))
    html+=saudi.gazette(ar)
    sources=[
        (t('Ministry of Finance','وزارة المالية'),t('Read the announcement on the new implementing regulations. Confirm the effective date and any transition provisions before applying them.', 'اطّلع على إعلان اعتماد اللائحة التنفيذية الجديدة. تحقّق من تاريخ النفاذ والأحكام الانتقالية قبل التطبيق.'),t('Procurement regulations announcement','إعلان اعتماد اللائحة التنفيذية'),f'https://www.mof.gov.sa/{lang}/w/minister-of-finance-approves-the-implementing-regulations-of-the-government-tenders-and-procurement-law'),
        (t('Etimad','اعتماد'),t('Look up the tender reference, deadlines and updates on the official platform. The portal may require a browser check or sign-in.', 'راجع رقم المنافسة والمواعيد والتحديثات على المنصة الرسمية. قد تتطلب المنصة تحققًا من المتصفّح أو تسجيل الدخول.'),t('Browse tenders','تصفّح المنافسات'),'https://tenders.etimad.sa/Tender/AllTendersForVisitor'),
        (t('Local content','المحتوى المحلي'),t('For a product on the Mandatory List, distinguish a manufacturer registration from a project exception. Verify the list version against the tender.', 'بالنسبة للمنتج المدرج في القائمة الإلزامية، فرّق بين تسجيل المصنع واستثناء منتج لمشروع محدد. طابق إصدار القائمة مع وثائق المنافسة.'),t('Registration service (EN)','خدمة التسجيل (بالإنجليزية)'),'https://my.gov.sa/en/services/2159426'),
        (t('ZATCA','هيئة الزكاة والضريبة والجمارك'),t('Check the official e-invoicing guidance with your finance team before defining supplier invoice acceptance tests.', 'راجع إرشادات الفوترة الإلكترونية الرسمية مع فريق المالية قبل تحديد اختبارات قبول فواتير المورّدين.'),t('E-invoicing resources','مراجع الفوترة الإلكترونية'),f'https://zatca.gov.sa/{lang}/E-Invoicing/Pages/default.aspx')
    ]
    html+='<div class="sp-grid">'
    for idx,(title,body,label,url) in enumerate(sources):
        extra='<a href="https://my.gov.sa/ar/services/2209593" hreflang="ar">'+t('Exception service (AR)','خدمة الاستثناء (بالعربية)')+'</a>' if idx==2 else ''
        html+=f'<article class="sp-card"><h3>{title}</h3><p>{body}</p><div class="dk-links"><a href="{url}">{label}</a>{extra}</div></article>'
    html+=f'''</div><div class="dk-links">{button("sourcecsv",t("Download source log (CSV)","تنزيل سجل المراجع (CSV)"),True)}{link('calculators/#local-content',t('Local content example','مثال المحتوى المحلي'))}</div>
    <p class="sp-note">{t('Gazette texts checked 26 December 2026. Record your own verification date and the version you rely on in the source log.', 'رُوجعت نصوص أم القرى في ٢٦ ديسمبر ٢٠٢٦. دوّن تاريخ تحقّقك والنسخة المعتمدة لديك في سجل المراجع.')}</p></section>'''
    return html
