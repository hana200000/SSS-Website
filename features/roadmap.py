"""Two distinct paths: an evidence-led team plan and individual development."""
from html import escape


def render(ar: bool) -> str:
    def t(en, arabic):
        return arabic if ar else en

    def n(num):
        return str(num).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')) if ar else str(num)

    base = '/ar/' if ar else '/'
    # Name, owner, baseline, intervention, verification, evidence, template.
    areas = [
        (t('Strategic sourcing','التوريد الاستراتيجي'), t('Sourcing lead','مسؤول التوريد'),
         t('Review three recent awards. Which costs affected the decision?','راجع ثلاث ترسيات حديثة. ما التكاليف التي أثّرت في القرار؟'),
         t('Pilot a total-cost comparison on one tender. Record exclusions.','جرّب مقارنة التكلفة الكلية في منافسة واحدة ووثّق الاستبعادات.'),
         t('Have a second buyer reproduce the recommendation from the bids.','اطلب من مشترٍ آخر إعادة التقييم من واقع العروض ومقارنة التوصيتين.'),
         t('Approved sourcing plan and cost comparison','خطة توريد معتمدة ومقارنة التكاليف'),'sourcing-plan'),
        (t('Category management','إدارة الفئات الشرائية'), t('Category manager','مدير الفئة'),
         t('Reconcile one category’s annual spend to the ledger.','طابق الإنفاق السنوي لفئة واحدة مع دفتر الأستاذ.'),
         t('Validate demand and test an alternative source with the business.','تحقق من الطلب واختبر مصدرًا بديلًا مع الجهة المستفيدة.'),
         t('Revisit concentration and cost assumptions with the category owner.','راجع افتراضات تركّز الإنفاق والتكلفة مع مسؤول الفئة.'),
         t('Category plan with a dated demand forecast','خطة للفئة تتضمن توقعات طلب مؤرخة'),'category-plan'),
        (t('Supplier relationships','علاقات المورّدين'), t('Contract manager','مدير العقد'),
         t('Check the last quarter’s late deliveries against agreed dates.','قارن التوريدات المتأخرة في الربع الماضي بالمواعيد المتفق عليها.'),
         t('Agree on one corrective action with the supplier and set a due date.','اتفق مع المورّد على إجراء تصحيحي وحدّد موعد تنفيذه.'),
         t('Compare the next delivery cycle with the baseline and verify closure.','قارن دورة التسليم التالية بخط الأساس وتحقق من إقفال الإجراء.'),
         t('Delivery log and signed review minutes','سجل التسليم ومحضر مراجعة موقّع'),'scorecard'),
        (t('Policy and process compliance','الالتزام بالسياسات والإجراءات'), t('Governance lead','مسؤول الحوكمة'),
         t('Trace three orders to the authority in effect on the approval date.','راجع صلاحيات اعتماد ثلاثة أوامر شراء وفق ما كان ساريًا وقت الاعتماد.'),
         t('Pilot an approval check before issuing new orders.','جرّب التحقق من الاعتماد قبل إصدار أوامر الشراء الجديدة.'),
         t('Retest three new orders and assign unresolved exceptions.','أعد فحص ثلاثة أوامر جديدة وحدّد مسؤولًا لكل استثناء قائم.'),
         t('Approval trail and exception log','سجل الاعتمادات والاستثناءات'),'procedure'),
        (t('Technology and digitalization','التقنية والرقمنة'), t('Systems lead','مسؤول الأنظمة'),
         t('Map a manual handoff and count re-entry errors in ten records.','حدّد خطوة لنقل البيانات يدويًا واحصر أخطاء إعادة الإدخال في عشرة سجلات.'),
         t('Test field validation on fictitious data with a manual fallback.','اختبر التحقق من الحقول ببيانات افتراضية مع توفير بديل يدوي.'),
         t('Compare errors in ten new records and review all overrides.','قارن الأخطاء في عشرة سجلات جديدة وراجع كل حالات تجاوز التحقق.'),
         t('Test results and approved override rules','نتائج الاختبار وقواعد التجاوز المعتمدة'),'kpi'),
        (t('People and organization','الكفاءات والتنظيم'), t('Team manager','مدير الفريق'),
         t('Map decision rights for one sourcing event and identify gaps.','حدّد صلاحيات القرار في عملية توريد واحدة وارصد الفجوات.'),
         t('Pair two buyers to practice a handover with a named deputy.','كلّف اثنين من فريق الشراء بتجربة تسليم المهام مع تحديد البديل.'),
         t('Ask the deputy to run the handover and record missed steps.','اطلب من البديل تنفيذ التسليم ووثّق الخطوات التي أغفلها.'),
         t('Responsibility matrix and observed handover','مصفوفة المسؤوليات وسجل متابعة التسليم'),'raci'),
        (t('Sustainability','الاستدامة'), t('Sustainability lead','مسؤول الاستدامة'),
         t('Check which packaging claims have independently verifiable evidence.','حدّد ادعاءات المورّدين حول التغليف التي يمكن التحقق منها بشكل مستقل.'),
         t('Define a measurable packaging requirement for a future purchase.','حدّد متطلبًا قابلًا للقياس للتغليف في عملية شراء مقبلة.'),
         t('Test a sample against the requirement and document exceptions.','افحص عينة مقابل المتطلب ووثّق الاستثناءات.'),
         t('Specification and sample inspection report','المواصفة وتقرير فحص العينة'),'scope'),
        (t('Risk management','إدارة المخاطر'), t('Risk owner','مسؤول الخطر'),
         t('Map a single-source dependency and the longest tolerable outage.','حدّد موضع الاعتماد على مصدر وحيد وأقصى مدة انقطاع مقبولة.'),
         t('Rehearse a supply interruption with the operations team.','نفّذ مع فريق العمليات تمرينًا يحاكي انقطاع التوريد.'),
         t('Compare recovery time with the limit and retest corrective steps.','قارن زمن التعافي بالحد المقبول وأعد اختبار الإجراءات التصحيحية.'),
         t('Contingency plan and timed exercise record','خطة الطوارئ وسجل توقيت التمرين'),'risk-register'),
    ]
    levels = [
        t('Initial. Work depends on individual judgment.','أولي. يعتمد العمل على اجتهاد الأفراد.'),
        t('Developing. Some teams repeat the same steps.','نامٍ. تكرّر بعض الفرق الخطوات نفسها.'),
        t('Defined. Teams follow a documented method.','محدّد. تتّبع الفرق منهجًا موثّقًا.'),
        t('Managed. Owners track performance and resolve exceptions.','مُدار. يتابع المسؤولون الأداء ويعالجون الاستثناءات.'),
        t('Optimized. Retests show sustained improvement.','محسّن. تثبت المراجعات المتكررة استمرار التحسن.'),
    ]
    now, goal = t('Current','الحالي'), t('Target','المستهدف')
    options = '<option value="">—</option>' + ''.join(f'<option value="{i}">{n(i)}</option>' for i in range(1,6))
    rows = []
    for i, (name,owner,start,pilot,check,proof,form) in enumerate(areas):
        data = ' '.join(f'data-{key}="{escape(value)}"' for key,value in
                        zip(('name','owner','start','pilot','check','proof','form'),areas[i]))
        dots = ''.join(f'<span>{n(j)}</span>' for j in range(1,6))
        rows.append(f'''<div class="rm-row" {data}>
            <div class="rm-name"><strong>{name}</strong><span class="sp-note" id="rm-evidence-{i}">{proof}</span></div>
            <div class="rm-scale" aria-hidden="true">{dots}</div>
            <label><span>{now}</span><select id="rm-now-{i}" aria-describedby="rm-evidence-{i}" aria-label="{now} · {name}">{options}</select></label>
            <label><span>{goal}</span><select id="rm-goal-{i}" aria-label="{goal} · {name}">{options}</select></label>
            <a href="#plan" aria-label="{t('Plan','خطّة')} · {name}">{t('Plan','خطّة')}</a>
            </div>''')
    priority = ''.join(f'<option value="{i}">{area[0]}</option>' for i,area in enumerate(areas))
    phases = ''.join(f'''<label><span class="sp-tag">{t('Day','اليوم')} {n(days)}</span>
                    <strong>{label}</strong><textarea dir="auto" rows="5" maxlength="450" id="rm-{k}"></textarea></label>'''
                     for days, label, k in [(30,t('Establish a baseline','حدّد خط الأساس'),'start'),
                                             (60,t('Try one change','جرّب تغييرًا واحدًا'),'pilot'),
                                             (90,t('Check the result','تحقّق من النتيجة'),'check')])
    careers = [
        (t('Procurement officer','مسؤول مشتريات'), t('Write a clear request for quotation','اكتب طلب عرض سعر واضحًا'),
         t('Specify quantity, delivery and acceptance for 300 kits. Give each bidder the same information.','حدّد الكمية والتسليم والقبول لطلب ٣٠٠ طقم. زوّد كل المتنافسين بالمعلومات نفسها.'),
         t('Could two suppliers price this without guessing what “delivered” means?','هل يستطيع مورّدان تقديم سعر دون افتراض معنى «التسليم»؟'),
         t('Clear communication and fair competition','وضوح التواصل وعدالة المنافسة'),'rfq','practice/#clauses',t('Compare bilingual terms','قارن المتطلبات باللغتين')),
        (t('Buyer','أخصائي مشتريات'), t('Defend a bid comparison','برّر نتيجة مقارنة العروض'),
         t('Normalize two quotes for freight and volume. Record when your recommendation would change.','وحّد أساس المقارنة بين عرضين من حيث الشحن والكمية وحدّد متى تتغير التوصية.'),
         t('Can a colleague reproduce every adjustment using only your references?','هل يستطيع زميلك إعادة احتساب كل تعديل من المراجع وحدها؟'),
         t('Commercial reasoning and traceability','التحليل التجاري وإمكانية التحقّق'),'commercial','decision/',t('Compare offers','قارن العروض')),
        (t('Category manager','مدير فئة شرائية'), t('Build a category strategy','أعدّ استراتيجية لفئة شرائية'),
         t('Compare a single award and a split award. Model demand shifts and the cost of disruption.','قارن الترسية على مورّد واحد بتجزئة الترسية. اختبر تغيّر الطلب وتكلفة الانقطاع.'),
         t('Which assumption makes the second source worth its premium?','ما الافتراض الذي يبرر دفع تكلفة إضافية للمصدر الثاني؟'),
         t('Spend analysis and supply resilience','تحليل الإنفاق واستمرارية الإمداد'),'category-plan','playbooks/#play-market',t('Explore the market','حلّل السوق')),
        (t('Procurement manager','مدير مشتريات'), t('Recover supplier performance','حسّن أداء مورّد متعثر'),
         t('Trace a delivery miss to evidence. Agree on a corrective action, owner and retest.','استند إلى السجلات لتحديد سبب التأخير واتفق على الإجراء التصحيحي والمسؤول عنه وموعد إعادة الفحص.'),
         t('Have you distinguished supplier delays from late approvals on your side?','هل ميّزت بين تأخير المورّد وتأخّر الاعتمادات من جانبك؟'),
         t('Performance management and collaboration','إدارة الأداء والتعاون'),'scorecard','playbooks/#play-scorecard',t('Review supplier measures','راجع مؤشرات المورّد')),
        (t('Head of procurement','رئيس إدارة المشتريات'), t('Lead a change across teams','قُد تغييرًا بين الفرق'),
         t('Select one gap above. Assign a sponsor and a process owner, then agree on evidence of progress.','اختر فجوة من التقييم أعلاه. حدّد راعيًا للمبادرة ومسؤولًا عن الإجراء واتفق على ما يثبت التقدم.'),
         t('Will the control still work when the lead buyer is away?','هل يستمر تطبيق الضابط عند غياب مسؤول الشراء الرئيسي؟'),
         t('Governance and team development','الحوكمة وتطوير الفريق'),'raci','roadmap/#assessment',t('Assess the team','قيّم الفريق')),
        (t('Chief procurement officer','الرئيس التنفيذي للمشتريات'), t('Present a board decision','اعرض قرارًا على مجلس الإدارة'),
         t('Write a one-page investment case comparing automation with the current process. Include residual risks.','اكتب مبررات الاستثمار في صفحة واحدة. قارن الأتمتة بالإجراء الحالي وبيّن المخاطر المتبقية.'),
         t('Which forecast would reverse your recommendation, and who validates it?','ما التوقع الذي قد يعكس توصيتك؟ ومن يتحقق منه؟'),
         t('Strategic influence and value realization','التأثير الاستراتيجي وتحقيق القيمة'),'business-case','calculators/#roi',t('Test investment returns','اختبر عائد الاستثمار')),
    ]
    role_options = ''.join(f'<option value="{i}">{job[0]}</option>' for i,job in enumerate(careers))
    paths = ''.join(f'''<article id="rm-path-{i}" class="rm-path">
          <p class="sp-tag">{role} · {skill}</p><h3>{title}</h3><p class="rm-task">{task}</p>
          <p class="rm-ask"><strong>{t('Ask a reviewer','اسأل المراجع')}</strong> <span>{challenge}</span></p>
          <div class="sp-actions"><a class="sp-btn" href="{base}workbooks/#{book}">{t('Open the template','افتح النموذج')}</a>
          <a class="sp-ghost" href="{base}{url}">{caption}</a>
          <button class="sp-ghost rm-copy" hidden>{t('Copy AI prompt','انسخ طلب المراجعة بالذكاء الاصطناعي')}</button></div></article>'''
                    for i,(role,title,task,challenge,skill,book,url,caption) in enumerate(careers))
    return f'''
    <div class="sp-actions rm-jumps">
      <a class="sp-btn" href="#assessment">{t('Assess my team','قيّم فريقي')}</a>
      <a class="sp-ghost" href="#careers">{t('Build my skills','طوّر مهاراتي')}</a>
    </div>
    <section class="sp-gap" id="assessment" aria-labelledby="rm-title">
      <h2 id="rm-title">{t('Where should the team start?','من أين يبدأ الفريق؟')}</h2>
      <p>{t('Use the eight areas below to plan improvements. For a first impression, try the','استخدم المحاور الثمانية أدناه لتخطيط التحسين. لتكوين انطباع أولي، جرّب')}
      <a href="{base}calculators/#maturity">{t('six-part quick scan','التقييم السريع لستة محاور')}</a>
      {t('or test actual records with the','أو افحص سجلات فعلية عبر')}
      <a href="{base}assessment/">{t('12-question evidence review','مراجعة الأدلة في ١٢ سؤالًا')}</a>.
      {t('Each method uses a different scale. Keep results separate.','لكل طريقة مقياسها الخاص. احتفظ بنتائج كل منها على حدة.')}</p>
      <noscript>{t('Enable JavaScript for charts, custom plans and downloads.','فعّل جافاسكربت لعرض الرسوم وتخصيص الخطط وتنزيلها.')}</noscript>
      <div class="sp-card rm-box">
        <div class="rm-head"><h3>{t('Your maturity profile','مستوى نضج المشتريات')}</h3>
          <div class="sp-actions"><button type="button" class="sp-ghost" id="rm-example">{t('Try an example','جرّب مثالًا')}</button>
          <button type="button" class="sp-ghost" id="rm-clear">{t('Clear plan','مسح الخطة')}</button></div></div>
        <div id="rm-confirm" class="sp-actions" hidden><strong>{t('Clear all eight areas and your edits?','هل تمسح المحاور الثمانية وتعديلاتك؟')}</strong>
          <button class="sp-btn" id="rm-yes">{t('Clear all','امسح الكل')}</button><button class="sp-ghost" id="rm-no">{t('Cancel','إلغاء')}</button></div>
        <p>{t('Choose one team and review period. Set the current level using the records shown, then choose a realistic target. Leave a dash when evidence is missing.','حدّد فريقًا واحدًا وفترة مراجعة واحدة. استند إلى السجلات الموضّحة لتحديد المستوى الحالي ثم اختر هدفًا واقعيًا. اترك الشرطة عند غياب الأدلة.')}</p>
        <details><summary>{t('What do levels 1 to 5 mean?','ما دلالة المستويات من ١ إلى ٥؟')}</summary>
        <ol>{''.join(f'<li>{s}</li>' for s in levels)}</ol>
        <p class="sp-note">{t('This SS Sphere planning aid does not compare you with peers or certify performance.','هذه الأداة من إس إس سفير للتخطيط فقط ولا تمنح شهادة أداء أو مقارنة مع جهات أخرى.')}</p></details>
        <div class="rm-summary" role="status"><strong id="rm-status">{t('Review the eight areas below. Any saved ratings appear when the worksheet is ready.','راجع المجالات الثمانية أدناه. تظهر التقييمات المحفوظة عند جاهزية ورقة العمل.')}</strong><span id="rm-sample" hidden>{t('Fictional example','مثال افتراضي')}</span></div>
        <div class="rm-legend"><span>{now}</span><span>{goal}</span></div>
        {''.join(rows)}
        <p id="rm-privacy" class="sp-note">{t('This tab remembers your plan across languages. Use role titles and sample data only. Clear the plan on shared devices.','تحتفظ علامة التبويب هذه بالخطة عند تبديل اللغة. استخدم مسميات وظيفية وبيانات تجريبية فقط. امسح الخطة على الأجهزة المشتركة.')}</p>
      </div>
    </section>
    <section id="plan" class="sp-card sp-gap" aria-labelledby="rm-plan-title">
      <p class="sp-tag">{t('Improvement plan','خطة التحسين')}</p>
      <h2 id="rm-plan-title">{t('One priority for the next 90 days','أولوية واحدة للتسعين يومًا المقبلة')}</h2>
      <p>{t('Choose a priority based on impact and capacity. Edit the suggested milestones for any area, then export all eight together.','اختر الأولوية بحسب الأثر والقدرة على التنفيذ. عدّل الخطوات المقترحة لأي محور ثم صدّر المحاور الثمانية معًا.')}</p>
      <div class="sp-grid sp-three">
        <label>{t('Priority area','المحور ذو الأولوية')}<select id="rm-area">{priority}</select></label>
        <label>{t('Responsible role','المسؤول عن التنفيذ')}<textarea id="rm-owner" rows="2" maxlength="80" dir="auto"></textarea></label>
        <label>{t('Review date','تاريخ المراجعة')}<input type="date" id="rm-date"></label></div>
      <p id="rm-delta" role="status"></p>
      <div class="sp-grid sp-three rm-steps">{phases}</div>
      <label>{t('Evidence to review','أدلة المراجعة')}<textarea id="rm-proof" dir="auto" rows="2" maxlength="180"></textarea></label>
      <div class="sp-actions sp-gap"><button class="sp-btn" id="rm-export">{t('Download the plan (CSV)','نزّل الخطة (CSV)')}</button>
      <a id="rm-template" class="sp-ghost" href="{base}workbooks/#sourcing-plan">{t('Open related template','افتح النموذج المرتبط')}</a></div>
      <p class="sp-note">{t('Based on the','بناءً على')} <a href="{base}library/d-bda9edf05446ae58/">{t('Procurement Maturity Matrix','مصفوفة نضج المشتريات')}</a>
      {t('(pp. 5–10). A 90-day review tests improvement. Reassess before changing a level.','(ص ٥–١٠). افحص التحسّن بعد ٩٠ يومًا وأعد التقييم قبل تغيير المستوى.')}</p>
    </section>
    <section id="careers" class="sp-card sp-gap" aria-labelledby="rm-career-title">
      <p class="sp-tag">{t('Individual development','التطوير المهني')}</p>
      <h2 id="rm-career-title">{t('What skill will you demonstrate?','ما المهارة التي تريد إثباتها؟')}</h2>
      <p>{t('Choose a role, build a sample for your portfolio and ask a colleague to challenge it. Use fictional records.','اختر دورًا وظيفيًا وأنشئ نموذجًا لملف أعمالك واطلب من زميل مراجعة مبرراتك. استخدم سجلات افتراضية.')}</p>
      <label>{t('Career goal','هدفك المهني')}<select id="rm-role">{role_options}</select></label>
      <div aria-live="polite">{paths}</div>
      <div class="sp-actions sp-gap"><a href="{base}careers/#roles">{t('Explore 12 role profiles','استكشف ١٢ وصفًا وظيفيًا')}</a>
      <a href="{base}ai/#prompts">{t('Browse AI prompts','تصفّح أوامر الذكاء الاصطناعي')}</a>
      <a href="{base}learn/#career">{t('More practice tasks','تمارين مهنية إضافية')}</a></div>
      <p class="sp-note">{t('SS Sphere exercises informed by CIPS, The Global Standard (2025), pp. 7–11. These are independent exercises. They do not establish qualification eligibility.','تمارين من إس إس سفير تسترشد بالمعيار العالمي لمعهد CIPS (٢٠٢٥، ص ٧–١١). لا تمثّل تقييمًا من المعهد ولا تحدّد أهلية الحصول على مؤهلاته.')}</p>
    </section>'''
