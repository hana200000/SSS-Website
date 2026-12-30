"""Original policy wording. Numbers connect the editable policy, the examples and the journey."""
PAGES = [
    ('Purpose and accountability','الغاية والمسؤوليات'),
    ('Demand funding and exceptions','الاحتياج والتمويل والاستثناءات'),
    ('Planning the competition','التخطيط للمنافسة'),
    ('Competition and award','المنافسة والترسية'),
    ('Contract and ordering controls','ضوابط التعاقد وإصدار الأوامر'),
    ('Acceptance payment and performance','القبول والسداد والأداء'),
    ('Changes renewal and exit','التغيير والتجديد والخروج'),
    ('Information integrity and assurance','سلامة المعلومات والرقابة'),
    ('Service and escalation schedule','جدول الخدمة والتصعيد')
]
def parse(source):
    items={}
    for part in source.strip().split('\n\n'):
        num,title,body,*rest=part.splitlines()
        assert num not in items and not rest
        en,ar=title.split('|')
        a,b=body.split('|')
        items[num]=((en,ar),(a,b))
    return items

CLAUSES=parse("""
1.1
Purpose and application|الهدف ونطاق التطبيق
We buy goods, works and services to deliver a defined outcome at a defensible whole life cost. This policy applies from the first expression of demand to the end of all contract obligations. It covers staff, delegates and anyone sourcing on our behalf within the scope recorded below.|نشتري السلع والأعمال والخدمات لتحقيق نتيجة محددة بتكلفة مبرّرة على مدى دورة الحياة. تسري السياسة من ظهور الحاجة حتى الوفاء بآخر التزام تعاقدي، وتشمل الموظفين والمفوّضين وكل من ينفّذ أعمال الشراء نيابة عنا في النطاق المبيّن أدناه.

1.2
Controls that take precedence|أولوية الضوابط
Identify applicable law, funding conditions, governing instruments and binding contract terms before choosing a route. Refer any conflict to Legal and the policy owner. Suspend the affected decision until the authorised person records the resolution. This policy cannot waive a binding obligation.|حدّد الأنظمة وشروط التمويل والوثائق الحاكمة والشروط التعاقدية الملزمة قبل اختيار أسلوب الشراء. أحِل أي تعارض إلى الشؤون القانونية ومالك السياسة، وعلّق القرار المتأثر إلى أن يوثّق صاحب الصلاحية المعالجة. لا تُعفي هذه السياسة من أي التزام ملزم.

1.3
Accountability and integrity|المساءلة والنزاهة
The business sponsor owns the need and outcome. Procurement runs the sourcing process. Finance verifies funding. The contract owner manages delivery. Only a current delegate may commit the organisation. Declare actual or potential conflicts and relevant gifts before taking part and whenever circumstances change. An independent reviewer records the safeguards or replacement before the affected person participates.|يتحمّل راعي المشروع مسؤولية الحاجة والنتيجة، وتدير المشتريات عملية التوريد، وتتحقق المالية من التمويل، ويتابع مالك العقد التنفيذ. يقتصر إلزام الجهة على المفوّض الساري تفويضه. يفصح المشارك عن تعارض المصالح الفعلي أو المحتمل والهدايا ذات الصلة قبل المشاركة وعند تغيّر الظروف. يوثّق مراجع مستقل الضوابط أو الاستبدال قبل مشاركة المعني.

2.1
Demand and alternatives|الحاجة والبدائل
The request owner must define the service gap, intended users and consequence of deferral. Check usable stock, repair, reuse, internal provision, existing contracts and demand at other locations. Record volume assumptions and the reason to buy, defer, combine or stop. Reject unexplained brand restrictions and artificial splitting of related needs.|يحدّد صاحب الطلب فجوة الخدمة والمستفيدين وأثر التأجيل. يتحقق من المخزون المتاح والإصلاح وإعادة الاستخدام والتنفيذ الداخلي والعقود السارية وطلبات المواقع الأخرى. يوثّق افتراضات الكميات ومبرّر الشراء أو التأجيل أو الدمج أو الإلغاء. تُرفض القيود غير المبررة على العلامة التجارية والتجزئة المصطنعة للاحتياجات المترابطة.

2.2
Valuation and delegated authority|احتساب القيمة والتفويض
Before approaching the market, Finance records the approved funding source, valuation date, currency, tax treatment and maximum potential commitment including options and related lots. Apply the controlling valuation rule and current delegation to the whole requirement. Separate budget approval, the award decision, signing authority and the release of funds. Recheck authority when the amount, duration or scope changes.|قبل مخاطبة السوق، تثبت المالية مصدر التمويل المعتمد وتاريخ التقييم والعملة والمعالجة الضريبية والحد الأقصى للالتزام المحتمل شاملًا الخيارات والحزم المترابطة. تُطبق قاعدة التقييم الحاكمة والتفويض الساري على كامل الاحتياج. يُفصل بين اعتماد الميزانية وقرار الترسية وصلاحية التوقيع وإطلاق الدفعة. تُراجع الصلاحية عند تغيّر المبلغ أو المدة أو النطاق.

2.3
Exceptions and urgent requests|الاستثناءات والطلبات العاجلة
An exception request must identify the rule, permitted basis, alternatives, price evidence, risk, named reviewer, scope, value limit and expiry. Obtain independent written approval before commitment through the applicable route. Use the established emergency procedure for immediate protective action. Log the action, any required notices, root cause and return to competition. Urgency alone does not authorise direct award.|يحدّد طلب الاستثناء القاعدة والسند المسموح والبدائل وأدلة السعر والمخاطر والمراجع والنطاق وحد القيمة وتاريخ الانتهاء. يلزم اعتماد خطي مستقل قبل الالتزام وفق المسار المنطبق. تُتّبع إجراءات الطوارئ المعتمدة عند الحاجة إلى حماية فورية. يُسجّل الإجراء والإشعارات الواجبة والسبب الجذري وخطة العودة إلى المنافسة. لا يكفي الاستعجال وحده للإسناد المباشر.

3.1
Specification and acceptance|المواصفات والقبول
The technical owner must define the outcome, delivery unit, exclusions, interfaces and acceptance evidence. Give every mandatory requirement a measurable test, a responsible inspector and a response to failure. Assess safety, accessibility, environmental effects, information needs and transition costs in proportion to the work.|يحدّد المسؤول الفني النتيجة ووحدة التسليم والاستثناءات ونقاط الربط وأدلة القبول. لكل متطلب إلزامي اختبار قابل للقياس وفاحص مسؤول وإجراء عند الإخفاق. تُراعى السلامة وإمكانية الوصول والأثر البيئي واحتياجات المعلومات وتكاليف الانتقال بما يتناسب مع العمل.

3.2
Market and route selection|السوق واختيار أسلوب الشراء
Procurement records the permitted route and its basis, any valid framework, market capacity, common upstream dependencies and the case for dividing or combining lots. Check applicable local content, funding and eligibility conditions. Record early engagement and remedy any information advantage before opening the competition.|توثّق المشتريات أسلوب الشراء وسنده وأي اتفاقية إطارية سارية وقدرة السوق ومصادر الاعتماد المشتركة ومبرّر تقسيم الحزم أو جمعها. تتحقّق من شروط المحتوى المحلي والتمويل والأهلية المنطبقة. تسجّل التواصل المبكر وتعالج أي أفضلية معلوماتية قبل فتح المنافسة.

3.3
Qualification and responsible sourcing|التأهيل والتوريد المسؤول
Use transparent, proportionate conditions linked to delivery risk. Verify the bidding entity, critical subcontractors, capacity and required licences at the permitted stage. Refer uncertain identity matches, financial concerns, labour risks and security gaps to competent reviewers. Record the evidence and give suppliers the opportunities for clarification available under the process.|تُستخدم شروط معلنة تتناسب مع مخاطر التنفيذ. يُتحقّق من المنشأة المتنافسة ومقاولي الباطن الرئيسيين والقدرة والتراخيص اللازمة في المرحلة المسموح بها. تُحال حالات اشتباه تطابق الهوية والمخاوف المالية ومخاطر العمل والثغرات الأمنية إلى المختصين. تُوثّق الأدلة ويُتاح للمورّدين ما يجيزه الإجراء من استيضاح.

3.4
Readiness to issue|جاهزية الطرح
Obtain approval of a consistent set of instructions, specification, price schedule, contract, response deadlines and evaluation rules. Test gates, weights, formulas, treatment of missing prices and tie handling with fictional bids. Lock the authorised version and access list before issue. Changes go through the documented amendment process.|يُعتمد ملف متّسق للتعليمات والمواصفات وجدول الأسعار والعقد ومهل الرد وقواعد التقييم. تُختبر شروط الاجتياز والأوزان والمعادلات والأسعار المفقودة والتعادل بعروض افتراضية. تُثبّت النسخة المعتمدة وقائمة الصلاحيات قبل الطرح وتخضع التغييرات لإجراء التعديل الموثّق.

4.1
Communication and custody|التواصل وحفظ العروض
Use the approved channel to issue documents, log questions, share material clarifications fairly and notify affected participants of amendments. Reassess response time whenever terms change. Protect bids from early access and preserve original timestamps, delivery failures and opening permissions. Refer late or exposed submissions for an authorised decision under the stated procedure.|تُستخدم القناة المعتمدة لإصدار الوثائق وتسجيل الأسئلة وإتاحة الإيضاحات الجوهرية بإنصاف وإبلاغ المعنيين بالتعديلات. تُراجع مهلة الرد عند تغيّر الشروط. تُحمى العروض من الاطلاع المبكر وتُحفظ التوقيتات الأصلية وحالات تعذّر التسليم وصلاحيات الفتح. تُحال العروض المتأخرة أو المكشوفة إلى صاحب الصلاحية وفق الإجراء المعلن.

4.2
Evaluation and moderation|التقييم ومراجعة النتائج
Admit only cleared evaluators to the relevant files. Apply the published criteria, preserve individual assessments and explain changes made during moderation. Independently recalculate comparable costs, applying the announced volume, currency and tax basis. Use sensitivity tests to explain uncertainty. They cannot change the published ranking method after receipt.|يقتصر الوصول إلى الملفات على المقيّمين المصرّح لهم. تُطبّق المعايير المعلنة وتُحفظ التقييمات الفردية وتُعلّل تغييرات المداولة. تُعاد مطابقة التكاليف بشكل مستقل وفق الكمية والعملة والأساس الضريبي المعلن. توضّح اختبارات الحساسية أثر عدم اليقين ولا تغيّر منهج الترتيب المنشور بعد استلام العروض.

4.3
Award and challenge|الترسية والاعتراض
The panel records reasons, material reservations, dissent and conditions in its recommendation. The delegate checks authority and conflicts before recording the decision. Procurement controls notices, debriefs, complaints and any required waiting period. Appoint an independent reviewer for challenges. Refer material departures for reassessment before award or signature.|تسجّل اللجنة في توصيتها الأسباب والتحفّظات الجوهرية والآراء المخالفة والشروط. يتحقق المفوّض من الصلاحية وتعارض المصالح قبل توثيق القرار. تدير المشتريات الإشعارات وإيضاح النتائج والشكاوى وأي فترة توقف واجبة. يُعيّن مراجع مستقل للاعتراضات وتُحال التغييرات الجوهرية لإعادة التقييم قبل الترسية أو التوقيع.

5.1
Agreement and obligations|الاتفاقية والالتزامات
The contract manager reconciles the award, prices, schedules and language versions. Legal reviews applicable terms for risk allocation, notices, confidentiality, remedies, liability, disputes, termination and transition. Verify authority on both sides and all conditions for effectiveness. Record signed copies, obligations, securities, service levels, notice dates and a named owner for each.|يطابق مدير العقد قرار الترسية والأسعار والجداول والنسخ اللغوية. تراجع الشؤون القانونية أحكام توزيع المخاطر والإشعارات والسرية والمعالجات والمسؤولية والنزاعات والإنهاء والانتقال. تُفحص صلاحيات الطرفين وشروط النفاذ. تُحفظ النسخ الموقّعة وتُسجّل الالتزامات والضمانات ومستويات الخدمة ومواعيد الإشعار ومسؤول كل منها.

5.2
Activation and access|التفعيل والصلاحيات
Keep supplier creation, independent verification and payment release under separate control. Verify beneficiary changes through a trusted pre-existing channel. Record the verification reference without copying sensitive values into shared forms. Grant only time-limited access justified by the service. Test site readiness, loss of a critical dependency and removal of access before relying on the arrangement.|يُفصل بين إنشاء سجل المورّد والتحقّق المستقل وإطلاق الدفعات. تُراجع تغييرات المستفيد بقناة موثوقة سابقة للطلب. يُسجّل مرجع التحقق دون نسخ القيم الحساسة في النماذج المشتركة. يقتصر الوصول على صلاحيات مبررة ومحددة المدة. تُختبر جاهزية الموقع وفقد مورد حرج وإلغاء الصلاحيات قبل الاعتماد على الترتيب.

5.3
Orders and delivery terms|الأوامر وشروط التسليم
Check each order against the valid agreement, approved funds and remaining ceiling including prior commitments. Confirm line units, currency, tax treatment, timing, delivery point, custody and the supplier acknowledgement. Obtain release by the authorised delegate before instructions to proceed. Investigate duplicate and retrospective orders through the exception route.|يُطابق كل أمر مع الاتفاقية السارية والتمويل المعتمد والرصيد بعد الالتزامات السابقة. تُراجع وحدات البنود والعملة والمعالجة الضريبية والتوقيت ونقطة التسليم والعهدة وتأكيد المورّد. يسبق اعتماد صاحب الصلاحية أي توجيه بالمباشرة. تُحال الأوامر المكررة أو اللاحقة للتنفيذ للتحقيق وفق مسار الاستثناء.

6.1
Receipt and quality|الاستلام والجودة
The receiver records what arrived, where and when. The authorised inspector tests each deliverable against the agreed criteria. Separate accepted, quarantined, pending and rejected quantities with no overlap. Preserve evidence and notify defects before any applicable deadline. Record the corrective owner, disposition and independent retest before release.|يوثّق مسؤول الاستلام ما وصل ومكانه وتوقيته. يختبر الفاحص المخوّل كل مخرج وفق المعايير المتفق عليها. تُفصل الكميات المقبولة والمعزولة والمعلّقة والمرفوضة دون تداخل. تُحفظ الأدلة ويُبلّغ عن العيوب قبل انتهاء المهلة المنطبقة. يُسجّل مسؤول التصحيح والقرار ونتيجة إعادة الاختبار المستقلة قبل الإفراج.

6.2
Invoice and settlement|الفاتورة والتسوية
Accounts Payable records first receipt, contractual and binding due dates, and the match between order, acceptance and invoice. Check duplicates, credits, tax evidence and previously paid amounts. Log prepayment or other permitted exceptions separately. Escalate disputes promptly and route the supported balance within the applicable terms. Only an independent authorised payer may release funds. Retain settlement evidence.|تسجّل الحسابات الدائنة أول استلام والاستحقاقات التعاقدية والملزمة ومطابقة الأمر والقبول والفاتورة. تفحص التكرار والإشعارات الدائنة وأدلة الضريبة والمبالغ المسدّدة. تُسجّل الدفعات المقدمة والاستثناءات المسموحة منفصلة. يُصعّد الخلاف سريعًا ويُحال الرصيد المؤيّد وفق الشروط المنطبقة. لا تُطلق الأموال إلا بصلاحية صرف مستقلة ويُحفظ إثبات التسوية.

6.3
Supplier performance and recovery|أداء المورّد والتعافي
Agree the service definitions, evidence, exclusions and review schedule before measurement. Show missing data and each critical incident separately from averages. Allow a factual response from the supplier. Assign corrective actions and verify their effectiveness. Apply credits or other remedies only as the agreement permits, with the required approval.|تُعتمد تعريفات الخدمة والأدلة والاستثناءات وجدول المراجعة قبل القياس. يُعرض نقص البيانات والحوادث الحرجة منفصلة عن المتوسطات. يُتاح للمورّد تصحيح الوقائع. تُحدّد مسؤوليات الإجراءات التصحيحية ويُتحقّق من فاعليتها. لا تُطبّق الحسومات أو المعالجات إلا وفق العقد وبالاعتماد اللازم.

7.1
Changes and claims|التغييرات والمطالبات
Log the first notice, contractual basis, deadline, affected deliverables and options before instructing a change. Recalculate price entitlement and test cumulative effects on scope, competition, risk, funding and authority. Preserve contested rights through the agreed process. After approval, reconcile the signed amendment, order, price file and operating instructions with their effective dates.|يُسجّل أول إشعار وسنده التعاقدي والمهلة والمخرجات المتأثرة والبدائل قبل توجيه أي تغيير. يُعاد احتساب الاستحقاق السعري ويُختبر الأثر التراكمي في النطاق والمنافسة والمخاطر والتمويل والصلاحيات. تُحفظ الحقوق محل النزاع وفق الإجراء المتفق عليه. بعد الاعتماد تُطابق النسخة الموقّعة للملحق والأمر وملف الأسعار وتعليمات التشغيل وتواريخ نفاذها.

7.2
Renewal transfer and closure|التجديد والانتقال والإقفال
Work backwards from the notice deadline to allow a genuine choice. Compare extension, competition and exit using current demand, performance, cost and transition risk. Confirm the permitted route and authority before exercising an option. Reconcile the final account and verify assets, access removal, information return and continuity. Assign warranties, claims and surviving duties until discharged.|يبدأ التخطيط من آخر موعد للإشعار رجوعًا لإتاحة خيارات فعلية. يُقارن التمديد والطرح والخروج على أساس الطلب الحالي والأداء والتكلفة ومخاطر الانتقال. يُتحقّق من المسار والصلاحية قبل تفعيل الخيار. يُطابق الحساب الختامي ويُفحص تسليم الأصول وإلغاء الصلاحيات وإعادة المعلومات واستمرار الخدمة. تُسند الضمانات والمطالبات والالتزامات المستمرة إلى مسؤولين حتى انقضائها.

7.3
Records and learning|السجلات والدروس المستفادة
Maintain a traceable file from need through disposition. Preserve original submissions, versions, decisions, refusals and evidence in the approved repository. Apply the relevant retention, access and disposal schedule and suspend disposal when a preservation requirement applies. Finance validates realised benefits separately from forecasts and avoided cost. Carry unresolved actions into the next review.|يُحفظ ملف قابل للتتبّع من ظهور الحاجة حتى إنهاء الالتزامات. تُحفظ العروض الأصلية والإصدارات والقرارات وحالات الرفض والأدلة في المستودع المعتمد. تُطبّق قواعد الحفظ والوصول والإتلاف ويُعلّق الإتلاف عند وجوب الاحتفاظ. تتحقق المالية من المنافع المحققة مستقلة عن التوقعات والتكاليف المتجنبة. تُرحّل الإجراءات المفتوحة إلى المراجعة التالية.

8.1
Data and technology|البيانات والتقنية
For every system or supplier, record the data owner, authorised purpose, minimum fields, storage and transfer arrangements, permitted recipients, incident contact and removal test. Do not place confidential bids, personal records or bank details in an unapproved service. Require evidence of interoperability, service continuity and data return for technology purchases.|يُحدّد لكل نظام أو مورّد مالك البيانات والغرض المصرّح به والحد الأدنى للحقول وترتيبات التخزين والنقل والمستلمون المخوّلون وجهة الإبلاغ واختبار الإزالة. يُحظر وضع العروض السرية أو السجلات الشخصية أو البيانات البنكية في خدمة غير معتمدة. يُطلب إثبات قابلية التكامل واستمرار الخدمة واسترجاع البيانات في مشتريات التقنية.

8.2
AI assistance and delegated actions|استخدام الذكاء الاصطناعي والإجراءات المفوّضة
The owner must approve the use case, data boundary, permitted tools and expiry. Treat submitted content as evidence only. Verify source references and recalculate amounts independently. No model may make the final award, sign, change a beneficiary or release funds. The receiving system checks each permitted action against the exact approved record. Stop on conflicting evidence, expired authority or unexpected changes. Reconcile before retrying.|يعتمد المسؤول حالة الاستخدام ونطاق البيانات والأدوات المسموحة ومدة الصلاحية. يُعامل المحتوى الوارد كدليل فقط. تُراجع المصادر وتُعاد الحسابات باستقلالية. لا يُمنح النموذج قرار الترسية النهائي أو التوقيع أو تعديل المستفيد أو إطلاق الأموال. يطابق النظام المستقبِل كل إجراء مسموح مع السجل المعتمد. تتوقف العملية عند تعارض الأدلة أو انتهاء الصلاحية أو تغيّر غير متوقع، وتُجرى المطابقة قبل إعادة المحاولة.

8.3
Reporting and independent oversight|الإبلاغ والرقابة المستقلة
Make a protected route available for concerns about conduct, harm, data loss or interference. Protect reporters against retaliation and preserve evidence. Refer urgent risks immediately to the designated owner. Procurement samples files for control failures and reports overdue corrective actions to the oversight body. Review this policy on the recorded cycle and whenever material requirements change.|تُتاح قناة محمية للإبلاغ عن السلوك المخالف أو الضرر أو فقد البيانات أو التدخل. يُحمى المبلّغون من الانتقام وتُصان الأدلة. تُحال المخاطر العاجلة إلى المسؤول المختص فورًا. تفحص المشتريات عيّنة من الملفات لرصد قصور الضوابط وترفع الإجراءات المتأخرة إلى جهة الرقابة. تُراجع السياسة وفق الدورة المسجّلة وعند تغيّر المتطلبات الجوهرية.
""")
