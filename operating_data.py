"""Original bilingual operating examples. Codes are stable across languages and exports."""
JOURNEY = "procurement-journey"
MATURITY = "procurement-maturity"
KEYS = (JOURNEY, MATURITY)


def pairs(data):
    rows = [tuple(a.strip() for a in line.split('|')) for line in data.strip().splitlines()]
    if not all(len(r) == 2 and all(r) for r in rows):
        raise ValueError(data[:80])
    return rows


ROLES = dict(zip("USBFTHGEDCLVRPMAXK", pairs("""
Request owner|صاحب الطلب
Business sponsor|راعي المشروع
Buyer|المشتري
Finance partner|مسؤول المالية
Technical lead|المسؤول الفني
Procurement lead|مدير المشتريات
Compliance lead|مسؤول الالتزام
Evaluation panel|لجنة التقييم
Delegated approver|صاحب الصلاحية
Contract manager|مدير العقد
Legal counsel|المستشار القانوني
Supplier|المورّد
Receiving officer|مسؤول الاستلام
Accounts payable|الحسابات الدائنة
Supplier master data|مسؤول سجل المورّدين
Payment authoriser|معتمد الصرف
Risk or security lead|مسؤول المخاطر أو الأمن
Local content lead|مسؤول المحتوى المحلي
"""), strict=True))
PHASES = pairs("""
Plan|التخطيط
Compete|المنافسة
Award & order|الترسية والطلب
Receive & pay|الاستلام والسداد
Improve & close|التحسين والإقفال
""")
DOCS = dict(zip("strategy category annual-plan market business-case stakeholders raci rfi pqq rfq rfp scope technical commercial negotiation diligence scorecard contract risk change dashboard savings policy procedure".split(), pairs("""
Sourcing strategy|استراتيجية التوريد
Category plan|خطة الفئة
Annual plan|الخطة السنوية
Market analysis|تحليل السوق
Business case|مبررات الشراء
Stakeholder map|خريطة أصحاب المصلحة
RACI matrix|مصفوفة المسؤوليات
Request for information|طلب معلومات
Prequalification|التأهيل المسبق
Request for quotation|طلب تسعير
Request for proposals|طلب تقديم عروض
Statement of work|نطاق العمل
Technical evaluation|التقييم الفني
Commercial comparison|المقارنة المالية
Negotiation plan|خطة التفاوض
Due diligence|العناية الواجبة
Supplier scorecard|بطاقة أداء المورّد
Contract register|سجل العقود
Risk register|سجل المخاطر
Change request|طلب تغيير
KPI register|سجل المؤشرات
Savings tracker|سجل الوفورات
Procurement policy|سياسة المشتريات
Purchasing procedure|إجراءات الشراء
"""), strict=True))

STEPS = []


def stage(key, days, documents, tool, assignments, content):
    (title, decision, start, finish, rule, alert, kpi, case, a, b, c, fa, fb, fc,
     private, public, nonprofit, action) = pairs(content)
    roles = [tuple(v.split('.')) for v in assignments.split()]
    for row in roles:
        if len(row) != 4 or len(row[0]) != 1 or len(row[1]) != 1 or len(set(''.join(row))) != len(''.join(row)) or not set(''.join(row)) <= ROLES.keys():
            raise ValueError((key, row))
    assert len(roles) == 3 and all(x in DOCS for x in documents.split())
    STEPS.append(dict(key=key, days=days, docs=documents.split(), tool=tool, roles=roles, title=title,
                      decision=decision, start=start, finish=finish, rule=rule, alert=alert, kpi=kpi,
                      case=case, tasks=[a,b,c], fields=[fa,fb,fc], sectors=[private,public,nonprofit], action=action))


stage("need", 2, "business-case category", "toolkit/kraljic-matrix", "U.S.TF.B B.H.UT.F U.S.BF.H", """
Define the need|تحديد الحاجة
What would fail if we bought nothing?|ما الذي سيتعطل إذا لم نشترِ شيئًا؟
A named owner reports a service gap.|يبلّغ صاحب الطلب عن فجوة محددة في الخدمة.
A demand brief records the outcome, volume range and alternative to buying.|موجز معتمد يحدد النتيجة ونطاق الكمية والبديل عن الشراء.
Check stock, reuse and existing agreements before creating demand. Aggregate related needs.|تحقّق من المخزون وإعادة الاستخدام والعقود القائمة قبل استحداث طلب. اجمع الاحتياجات المترابطة.
If the request names a brand without justification, return it to the sponsor for a functional description.|إذا حدّد الطلب علامة تجارية بلا مبرر، فأعده إلى راعي المشروع لوصف الوظيفة المطلوبة.
First-pass completeness = complete requests ÷ requests received.|اكتمال الطلبات من أول مرة = الطلبات المكتملة ÷ إجمالي الطلبات الواردة.
Three sites report pump failures. One has spare cover. The team needs uninterrupted service across all three sites.|أبلغت ثلاثة مواقع عن أعطال في المضخات. لدى أحدها بديل جاهز. المطلوب استمرار التشغيل في المواقع الثلاثة، وقد لا يلزم شراء ثلاث مضخات.
Describe the user, service outcome and cost of doing nothing.|حدّد المستفيد ونتيجة الخدمة وتكلفة عدم التدخل.
Check demand history, stock and the current contract against the forecast.|قارن سجل الطلب والمخزون والعقد الحالي بالتوقعات.
Agree a measurable outcome and document buy, reuse or defer.|اتفق على نتيجة قابلة للقياس ووثّق قرار الشراء أو إعادة الاستخدام أو التأجيل.
Service gap and beneficiary|فجوة الخدمة والمستفيد
Volume and alternatives checked|الكمية والبدائل المفحوصة
Outcome and sponsor decision|النتيجة وقرار راعي المشروع
Test the lost production assumption with Operations.|راجع فرضية فاقد الإنتاج مع التشغيل.
Match the need to the approved program and planning cycle.|اربط الحاجة بالبرنامج المعتمد ودورة التخطيط.
Confirm the intended beneficiary and eligible activity with the grant owner.|تأكّد مع مسؤول المنحة من المستفيد والنشاط المشمولين.
Classify the purchase|صنّف المشتريات
""")
stage("funding", 3, "annual-plan stakeholders raci", "brief", "U.S.TB.H F.S.BG.U B.H.FS.D", """
Confirm budget and authority|تأكيد الميزانية والصلاحيات
Who can commit funds and who must challenge the decision?|من يملك صلاحية الالتزام المالي ومن يراجع القرار باستقلالية؟
The demand brief and indicative whole-life cost are available.|يتوفر موجز الحاجة وتقدير التكلفة على مدى دورة الحياة.
An approved requisition links the budget, authority level and named review roles.|طلب شراء معتمد يربط الميزانية بمستوى الصلاحية وأدوار المراجعة.
Use total potential commitment, including options, under the applicable delegation schedule. Keep requester, approver and payer separate.|طبّق جدول الصلاحيات على إجمالي الالتزام المحتمل بما فيه الخيارات. افصل بين طالب الشراء والمعتمد ومنفّذ الصرف.
Stop if the budget is missing, the owner would approve their own request or related orders appear split. Refer to Finance and Compliance.|أوقف الطلب إذا غاب التمويل أو اعتمد الشخص طلبه بنفسه أو ظهرت تجزئة لطلبات مترابطة. أحِل الحالة إلى المالية والالتزام.
Funding lead time = calendar days from complete request to recorded funding decision.|زمن تأكيد التمويل = الأيام التقويمية من اكتمال الطلب حتى توثيق قرار التمويل.
A two-year maintenance option could increase the commitment. Finance tests the full term before routing the request.|قد يزيد خيار الصيانة لسنتين قيمة الالتزام. تراجع المالية كامل المدة قبل إحالة الطلب.
List the sites, contract term, options and likely cost range.|احصر المواقع ومدة العقد وخياراته ونطاق التكلفة المتوقعة.
Verify the budget line, tax basis and funding period with Finance.|تحقّق مع المالية من بند الميزانية وأساس الضريبة وفترة التمويل.
Check authority limits, conflicts and independent reviewers before release.|راجع حدود الصلاحيات والتعارضات واستقلالية المراجعين قبل الإحالة.
Request and term|مرجع الطلب والمدة
Budget reference and tax basis|مرجع الميزانية والأساس الضريبي
Authority and independent reviewer|الصلاحية والمراجع المستقل
Check the investment committee’s approval limits for options.|تحقّق من صلاحيات لجنة الاستثمار فيما يخص الخيارات.
Retain the appropriation reference and current delegation instrument.|احتفظ بمرجع الاعتماد المالي ووثيقة تفويض الصلاحيات السارية.
Verify funding restrictions and whether prior donor approval is needed.|تحقّق من قيود التمويل والحاجة إلى موافقة مسبقة من المانح.
Prepare a requisition brief|أعدّ موجز الطلب
""")
stage("scope", 5, "scope risk", "lab", "T.U.RC.B T.S.XB.C B.H.TF.U", """
Write acceptance criteria|صياغة معايير القبول
Could two reviewers test the same deliverable and agree on the result?|هل يستطيع مراجعان اختبار المُخرج نفسه والوصول إلى النتيجة ذاتها؟
The funded requisition identifies the user and technical owner.|يحدّد الطلب المموّل المستفيد والمسؤول الفني.
A versioned specification includes pass conditions, volumes and an acceptance owner.|مواصفات مرقّمة الإصدار تتضمن شروط الاجتياز والكميات ومسؤول القبول.
Specify outcomes, interfaces, accessibility, safety and data access. Separate mandatory tests from preferences.|حدّد النتائج ونقاط الربط وإمكانية الوصول والسلامة وصلاحيات البيانات. افصل المتطلبات الإلزامية عن التفضيلات.
Return an untestable requirement to the technical lead. Escalate exceptions affecting safety or personal data to the specialist owner.|أعد أي شرط يتعذر اختباره إلى المسؤول الفني. أحِل استثناءات السلامة أو البيانات الشخصية إلى المختص.
Test coverage = deliverables with an acceptance test ÷ deliverables in scope.|تغطية الاختبارات = المخرجات ذات اختبار قبول ÷ المخرجات المشمولة.
Replace “respond quickly” with a measured interval from a logged fault to attendance, plus a separate restoration test.|استبدل عبارة «الاستجابة السريعة» بمدة من تسجيل العطل حتى الحضور، واختبار مستقل لاستعادة التشغيل.
Describe outputs, estimated quantities, exclusions and site constraints.|حدّد المخرجات والكميات التقديرية والاستثناءات وقيود الموقع.
Define test method, tolerance, evidence and who can reject a delivery.|حدّد طريقة الاختبار وحدود التفاوت والإثبات وصاحب صلاحية الرفض.
Test the cost model against expected volumes, warranty and disposal.|اختبر نموذج التكلفة وفق الكميات المتوقعة والضمان والتخلص من الأصل.
Deliverable, unit and exclusions|المُخرج والوحدة والاستثناءات
Acceptance test and tolerance|اختبار القبول وحدود التفاوت
Life-cycle cost assumptions|افتراضات تكلفة دورة الحياة
Confirm system compatibility without locking in a supplier.|تحقّق من توافق الأنظمة مع إبقاء الخيارات مفتوحة أمام المورّدين.
Confirm specifications allow fair access and document any permitted restriction.|تأكّد من عدالة إتاحة المواصفات ووثّق أي قيد مسموح.
Ask beneficiaries to review accessibility and safeguarding requirements.|اطلب من المستفيدين مراجعة متطلبات الإتاحة والحماية.
Test life-cycle cost|اختبر تكلفة دورة الحياة
""")
stage("route", 5, "market strategy rfi", "toolkit/supplier-concentration", "B.H.TX.U B.H.KG.S B.D.HF.U", """
Choose a sourcing route|اختيار أسلوب التوريد
Can the market meet the need competitively, and which route is permitted?|هل يستطيع السوق تلبية الحاجة بتنافسية؟ وما الأسلوب المسموح؟
The specification and demand forecast are ready for market review.|المواصفات وتوقعات الطلب جاهزة لدراسة السوق.
A signed strategy explains the route, lots, constraints and market engagement log.|استراتيجية معتمدة توضح الأسلوب والحزم والقيود وسجل التواصل مع السوق.
Check frameworks, competition rules, local requirements and delegated exceptions. Record any urgency separately from the route decision.|راجع الاتفاقيات الإطارية وقواعد المنافسة والمتطلبات المحلية والاستثناءات المفوّضة. وثّق الاستعجال بمعزل عن قرار الأسلوب.
If only one viable source remains, ask Procurement and Compliance to challenge specifications and approve any exception before inviting offers.|إذا بقي مصدر مؤهل واحد، فاطلب من المشتريات والالتزام مراجعة المواصفات واعتماد أي استثناء قبل طلب العروض.
Market depth = independent capable suppliers identified for each lot.|عمق السوق = عدد المورّدين المستقلين القادرين على تنفيذ كل حزمة.
Four contractors advertise service. Two rely on the same depot. Check availability outside that depot before splitting the sites.|يعرض أربعة متعهدين الخدمة لكن اثنين يعتمدان على المستودع نفسه. تحقّق من البدائل قبل تقسيم المواقع.
Map capable sources, shared dependencies, indicative capacity and market prices.|احصر المصادر القادرة والاعتماد المشترك والطاقة التقديرية وأسعار السوق.
Compare in-house, framework and competitive routes against constraints.|قارن التنفيذ الداخلي والاتفاقية الإطارية والمنافسة في ضوء القيود.
Approve the route and record competition, lotting and fallback rationale.|اعتمد الأسلوب ووثّق مبررات المنافسة وتقسيم الحزم والبديل.
Sources and common dependencies|المصادر وأوجه الاعتماد المشترك
Routes compared and restrictions|الأساليب المقارنة والقيود
Approved route and alternative|الأسلوب المعتمد والبديل
Compare speed, total cost and switching risk with the preferred-supplier policy.|وازن بين الوقت والتكلفة الكلية ومخاطر التحوّل وسياسة المورّدين المفضلين.
For Saudi public buying, check the current rules, applicable national product list, preference mechanism and tender file.|للمشتريات الحكومية السعودية، راجع الأنظمة النافذة والقائمة الإلزامية المنطبقة وآلية التفضيل ووثائق المنافسة.
Check donor competition requirements and options for smaller qualified partners.|راجع شروط المانح للمنافسة وفرص مشاركة الشركاء الأصغر المؤهلين.
Measure concentration|قِس تركّز الإنفاق
""")
stage("qualify", 4, "pqq diligence", "sourcing-studio/supplier-check", "B.H.TG.S X.G.KB.H B.D.GT.U", """
Qualify suppliers|تأهيل المورّدين
Who meets the published entry conditions, and what remains unverified?|من يستوفي شروط المشاركة المعلنة؟ وما الذي ما زال يحتاج إلى تحقّق؟
The approved approach permits qualification and the evidence window has closed.|يسمح الأسلوب المعتمد بالتأهيل وقد انتهت مهلة تقديم الإثباتات.
A decision log records each pass, unresolved item or exclusion and its basis.|سجل قرار يوضح حالات الاجتياز والنواقص والاستبعاد وأسبابها.
Apply the same proportionate tests to comparable suppliers at the permitted point. Restrict access to sensitive records.|طبّق اختبارات متناسبة وموحّدة على المورّدين المتماثلين في المرحلة المسموحة. قيّد الوصول للسجلات الحساسة.
Refer expired evidence, conflicts or a match on a screening list for specialist review. A name match alone is inconclusive.|أحِل الوثائق المنتهية أو التعارضات أو تطابق الأسماء في قوائم الفحص إلى المختص. لا يكفي تشابه الاسم للحسم.
Evidence completion = applicants with all required checks ÷ applicants reviewed.|اكتمال الإثباتات = المتقدمون مكتمِلو الفحص ÷ المتقدمون محل المراجعة.
A bidder owns the workshop but outsources emergency visits. Ask for the subcontractor’s response coverage within the allowed process.|يمتلك المتنافس الورشة ويسند زيارات الطوارئ لطرف آخر. اطلب إثبات تغطية المتعهد الفرعي وفق الإجراءات المتاحة.
Confirm eligibility, licences, capacity and the criteria version for each lot.|تحقّق من الأهلية والتراخيص والطاقة وإصدار معايير كل حزمة.
Check ownership, conflicts, supplier dependencies and information access.|افحص الملكية وتعارض المصالح والاعتماد على أطراف أخرى وصلاحيات الوصول.
Record the outcome, missing proof and permitted clarification or review path.|سجّل النتيجة والإثبات الناقص ومسار الإيضاح أو الاعتراض المسموح.
Eligibility criteria and source|معايير الأهلية ومصدرها
Screening and mitigation|الفحوص وإجراءات الحد من المخاطر
Decision reference and open item|مرجع القرار والبند المفتوح
Scale checks to business criticality and access to systems.|اضبط مستوى الفحص وفق أهمية الخدمة وصلاحيات الأنظمة.
Where separate prequalification is not allowed, place permitted checks in the formal evaluation stage.|إن لم يُسمح بتأهيل مستقل فأدرج الفحوص المسموحة ضمن التقييم الرسمي.
Check safeguarding, field access and restrictions on sub-grantees.|افحص الحماية ودخول المواقع والقيود على المستفيدين الفرعيين من المنح.
Review supplier evidence|راجع أدلة المورّد
""")
stage("pack", 3, "rfp technical commercial", "sourcing-studio/rfp", "B.H.TC.U E.H.FG.B B.D.LK.S", """
Approve the tender pack|اعتماد وثائق المنافسة
Can every bidder price the same scope and understand how offers will be judged?|هل يستطيع كل متنافس تسعير النطاق نفسه وفهم طريقة التقييم؟
The route and technical scope are approved.|اعتُمد الأسلوب والنطاق الفني.
A controlled issue copy fixes the bid form, draft terms, deadlines and scoring method.|نسخة إصدار مضبوطة تتضمن نموذج العرض ومسوّدة الشروط والمواعيد وآلية التقييم.
Fix pass conditions, weights, evidence rules, tie handling and approval authority before seeing prices. Test arithmetic with dummy bids.|ثبّت شروط الاجتياز والأوزان وقواعد الإثبات والتعادل وصلاحيات الاعتماد قبل الاطلاع على الأسعار. اختبر الحساب بعروض تجريبية.
Block release if the schedule differs across documents or the weights fail to reconcile. Return to the pack owner.|امنع الطرح إذا اختلف الجدول بين الوثائق أو لم تتطابق الأوزان. أعدها لمسؤول الوثائق.
Pack quality = tenders released without buyer corrections ÷ tenders released.|جودة الوثائق = المنافسات المطروحة دون تصحيحات من المشتري ÷ المنافسات المطروحة.
Request separate rates for visits and emergency calls. Use the same capped parts allowance for every bidder.|اطلب أسعارًا منفصلة للزيارات الدورية والاستدعاءات الطارئة وخصّص للقطع السقف نفسه لجميع المتنافسين.
Reconcile instructions, specifications, pricing schedule and draft contract.|طابق التعليمات والمواصفات وجدول الأسعار ومسوّدة العقد.
Test the scoring method, mandatory failures and tie cases independently.|اختبر طريقة التقييم وحالات الإخفاق الإلزامي والتعادل باستقلالية.
Obtain release authority and lock the approved document versions.|احصل على صلاحية الطرح وثبّت إصدارات الوثائق المعتمدة.
Issue version and return format|إصدار الطرح وصيغة الرد
Weights, gates and tie rule|الأوزان وشروط الاجتياز وقاعدة التعادل
Release decision and deadline|قرار الطرح والموعد النهائي
Check confidentiality provisions and terms for intellectual property.|راجع أحكام السرية وشروط الملكية الفكرية.
Check mandatory forms, publication channel, local-content clauses and applicable minimum periods.|راجع النماذج الإلزامية وقناة النشر وبنود المحتوى المحلي والمدد الدنيا المنطبقة.
Include donor visibility, reporting and audit-access clauses where required.|أدرج شروط إظهار هوية المانح والتقارير وإتاحة التدقيق عند لزومها.
Build an RFP|أعدّ طلب عروض
""")
stage("tender", 1, "rfq procedure", "templates", "B.H.TG.V T.H.BG.V B.G.EH.S", """
Run the competition|إدارة المنافسة
Can the panel prove equal access and a complete, protected record of submissions?|هل يمكن للجنة إثبات تكافؤ الفرص وسلامة سجل العروض؟
The approved submission window closes. Log dispatches and questions throughout the open period.|تنتهي مهلة التقديم المعتمدة. تُسجّل المراسلات والأسئلة خلال فترة الطرح.
The authorised panel receives a sealed receipt register and the final issue history.|تتسلّم اللجنة المخوّلة سجل استلام محميًّا وسجل الإصدارات النهائي.
Use one controlled communication channel and preserve timestamps, amendments and access rights. The internal handoff target excludes the bidding period.|استخدم قناة اتصال مضبوطة واحفظ التواريخ والتعديلات وصلاحيات الوصول. يستثني هدف التسليم الداخلي مدة تقديم العروض.
Isolate late, exposed or misdirected bids. Ask the authorised officer to apply the published procedure and document the decision.|اعزل العرض المتأخر أو المكشوف أو الوارد عبر قناة خاطئة. اطلب من المسؤول المخوّل تطبيق الإجراء المعلن وتوثيق القرار.
Receipt integrity = submissions with a timestamp and access record ÷ submissions received.|سلامة الاستلام = العروض ذات التوقيت وسجل الوصول ÷ العروض المستلمة.
One bidder asks about night access. Issue the same clarification to every eligible bidder and log any deadline change.|يسأل متنافس عن الدخول ليلًا. أرسل الإيضاح نفسه لكل من يحق له المشاركة وسجّل أي تعديل للموعد.
Release the correct pack to the authorised channel and retain proof.|انشر النسخة الصحيحة عبر القناة المعتمدة واحتفظ بإثبات النشر.
Share material answers equally and record addenda and revised dates.|عمّم الإجابات المؤثرة بالتساوي وسجّل الملاحق والتواريخ المعدلة.
Reconcile receipts, opening authority and exceptions before handing over.|طابق سجل الاستلام وصلاحية الفتح والاستثناءات قبل التسليم.
Dispatch and version reference|مرجع الإرسال والإصدار
Clarification and addendum log|سجل الإيضاحات والملاحق
Receipt register and exceptions|سجل الاستلام والاستثناءات
Use a controlled portal or protected mailbox with logged access.|استخدم بوابة مضبوطة أو بريدًا محميًّا مع تسجيل الوصول.
Follow the designated platform, opening arrangements and any required extensions.|التزم بالمنصة المحددة وإجراءات فتح العروض وأي تمديدات مطلوبة.
Preserve donor-required advertising evidence and accessible submission routes.|احتفظ بإثباتات الإعلان المطلوبة من المانح ووفّر سبل تقديم ميسّرة.
Open tender templates|افتح نماذج المنافسة
""")
stage("evaluate", 5, "technical commercial", "lab", "E.H.TG.B F.H.BT.E E.D.FG.S", """
Evaluate offers|تقييم العروض
Which compliant offer best meets the criteria on a comparable cost basis?|أي عرض مستوفٍ يحقق المعايير بأفضل صورة على أساس تكلفة موحّدة؟
The opening record and eligible offers are released to the cleared panel.|يُتاح محضر الفتح والعروض المؤهلة للجنة بعد إقرار سلامة تشكيلها.
A moderated evaluation file shows eligibility, scores, assumptions and sensitivity.|ملف تقييم مُراجَع يبيّن الأهلية والدرجات والافتراضات واختبار الحساسية.
Declare conflicts before access. Apply only published criteria and the approved opening sequence. Preserve original scores and reasons for any moderation.|أفصح عن التعارضات قبل الاطلاع. طبّق المعايير وتسلسل الفتح المعتمدين فقط. احفظ الدرجات الأصلية ومبررات أي تعديل.
Hold ranking if price bases differ, mandatory proof is missing or the winner changes on a small volume shift. Return for permitted clarification or review.|علّق الترتيب إذا اختلف أساس السعر أو غاب إثبات إلزامي أو تغير الفائز مع فرق طفيف بالكمية. اطلب إيضاحًا مسموحًا أو مراجعة.
Traceable scores = scores backed by a source and rationale ÷ scores assigned.|قابلية تتبّع الدرجات = الدرجات ذات المصدر والتبرير ÷ الدرجات الممنوحة.
A lower visit rate excludes travel. Compare annual baskets at the same call-out volume and identify the point where the result flips.|سعر الزيارة الأقل يستثني التنقل. قارن التكلفة السنوية عند عدد البلاغات نفسه وحدّد متى تنعكس النتيجة.
Record individual mandatory and technical findings with document references.|سجّل نتائج الشروط الإلزامية والفنية لكل مقيّم مع مراجع الوثائق.
Normalise volumes, currency, delivery, duties and VAT treatment. Keep unsupported costs open.|وحّد الكميات والعملة والتوصيل والرسوم وأساس الضريبة. اترك أي تكلفة غير موثقة معلّقة.
Moderate differences, test sensitivities and record an independent review.|راجع فروق الدرجات واختبر الحساسية ووثّق المراجعة المستقلة.
Criteria and evidence references|المعايير ومراجع الإثبات
Cost basis and exclusions|أساس التكلفة والاستثناءات
Reviewed result and sensitivity|النتيجة بعد المراجعة والحساسية
Reconcile technical trade-offs with the approved business case.|طابق المفاضلات الفنية مع مبررات الشراء المعتمدة.
Apply the disclosed evaluation and applicable preference mechanism. Retain the official panel record.|طبّق التقييم المعلن وآلية التفضيل المنطبقة واحتفظ بمحضر اللجنة الرسمي.
Check mission outcomes and donor restrictions using only the published tests.|راجع أثر الخدمة وقيود المنحة وفق الاختبارات المعلنة فقط.
Compare evaluated bids|قارن تكلفة العروض
""")
stage("award", 3, "negotiation commercial", "sourcing-studio/negotiation", "B.H.FL.G E.H.FT.U H.D.LG.S", """
Recommend and approve award|التوصية بالترسية واعتمادها
Is the recommendation defensible and are all pre-award conditions met?|هل تستند التوصية إلى مبررات موثقة؟ وهل اكتملت شروط الترسية؟
A reviewed evaluation and list of outstanding conditions are available.|تتوفر نتائج تقييم مُراجَعة وقائمة بالشروط المعلّقة.
An authorised decision records reasons, communication steps and any waiting period.|قرار مخوّل يبيّن الأسباب وخطوات الإبلاغ وأي فترة انتظار.
Negotiate only where permitted and within an approved mandate. Separate recommendation from approval. Track any standstill or complaint separately.|لا تفاوض إلا إذا سُمح بذلك وفي حدود التفويض. افصل التوصية عن الاعتماد وتابع فترة التوقف أو التظلم بشكل مستقل.
Pause release for an unresolved complaint, unauthorised concession or approval gap. Escalate to Legal and the decision authority.|علّق الإبلاغ عند وجود تظلّم لم يُحسم أو تنازل غير مخوّل أو نقص اعتماد. أحِل الأمر إلى الشؤون القانونية وصاحب الصلاحية.
Approval exceptions = recommendations returned for missing evidence ÷ recommendations submitted.|استثناءات الاعتماد = التوصيات المعادة لنقص الأدلة ÷ التوصيات المرفوعة.
The preferred bidder asks to narrow emergency cover. Check materiality and the permitted route before agreeing to any change.|طلب المتنافس المفضّل تقليص تغطية الطوارئ. راجع جوهرية التعديل وما تسمح به الإجراءات قبل قبول أي تغيير.
Confirm permitted contact and log changes against the original offer.|تأكّد من ضوابط التواصل وسجّل التعديلات مقارنة بالعرض الأصلي.
Document the recommendation, alternatives, residual risks and dissent.|وثّق التوصية والبدائل والمخاطر المتبقية وأي رأي مخالف.
Secure independent authorisation and schedule permitted notifications.|احصل على اعتماد مستقل وجدول الإشعارات المسموحة.
Mandate or prohibition|التفويض أو منع التفاوض
Recommendation and reserve option|التوصية والخيار الاحتياطي
Approval and outstanding waiting periods|الاعتماد وفترات الانتظار المتبقية
Record every concession, its value and the reciprocal commitment.|سجّل كل تنازل وقيمته والالتزام المقابل.
Verify authority, communication requirements and any challenge period before execution.|تحقّق من الصلاحية ومتطلبات الإبلاغ ومهلة الاعتراض المنطبقة قبل التنفيذ.
Check any donor no-objection and board conflict recusal before notification.|راجع أي متطلب لعدم ممانعة المانح وتنحّي عضو المجلس عند التعارض قبل الإبلاغ.
Prepare a negotiation mandate|حضّر تفويض التفاوض
""")
stage("contract", 5, "contract risk", "wording", "C.H.BT.S L.D.CX.B C.D.FL.V", """
Secure the contract|إبرام العقد
Do the signed terms preserve the evaluated deal, remedies and exit rights?|هل تحافظ الشروط الموقّعة على العرض المقيّم والمعالجات وحقوق الخروج؟
Award conditions and any mandatory waiting periods have cleared.|استوفيت شروط الترسية وانقضت مدد الانتظار الواجبة.
Signed versions, securities and an obligations register pass to the contract owner.|يتسلّم مدير العقد النسخ الموقّعة والضمانات وسجل الالتزامات.
Verify signing authority on both sides, order of precedence, data obligations, change control and termination terms. Release work only under valid authority.|تحقّق من صلاحيات التوقيع للطرفين وأولوية الوثائق والتزامات البيانات وضبط التغيير والإنهاء. لا يُسمح بالعمل إلا بموجب صلاحية سارية.
Escalate a material departure from the award or conflicting language versions for legal and commercial review before signature.|أحِل أي انحراف جوهري عن الترسية أو اختلاف بين نسختي اللغة إلى المراجعة القانونية والتجارية قبل التوقيع.
Obligation coverage = dated obligations assigned an owner ÷ dated obligations identified.|تغطية الالتزامات = الالتزامات المؤرخة المسندة لمسؤول ÷ الالتزامات المؤرخة المحصورة.
The English signing draft now starts the clock at dispatch. Compare it with the Arabic text and the issued scope. Both signed versions must use fault logging.|تبدأ المهلة في مسودة التوقيع الإنجليزية من تحرّك الفريق. قارنها بالنص العربي والنطاق المطروح. يجب أن تبدأ المهلة في النسختين الموقّعتين من تسجيل العطل.
Reconcile price, scope, service levels and schedules against the approved offer.|طابق السعر والنطاق ومستويات الخدمة والملاحق مع العرض المعتمد.
Review deviations, liabilities, protections, language priority and exit rights.|راجع الانحرافات والمسؤوليات والضمانات وأولوية اللغة وحقوق الخروج.
Obtain signatures, register obligations and assign renewal reminders.|استكمل التوقيعات وسجّل الالتزامات وحدّد مسؤول تذكيرات التجديد.
Award-to-contract comparison|مطابقة العقد مع الترسية
Resolved deviations and controlling version|الانحرافات المعالجة والنسخة الحاكمة
Signature and obligations register|التوقيع وسجل الالتزامات
Check exposure caps, insurance and continuity protections.|تحقّق من حدود المسؤولية والتأمين وضمانات الاستمرارية.
Verify the prescribed contract form and any approvals for exceptions.|تحقّق من صيغة العقد المطلوبة واعتمادات الاستثناءات.
Carry audit rights, reporting and restrictions through to subcontractors where required.|انقل متطلبات التدقيق والتقارير والقيود إلى المتعاقدين من الباطن عند لزومها.
Compare contract wording|قارن صياغة البنود
""")
stage("mobilise", 3, "diligence raci", "sourcing-studio/onboarding", "M.G.FB.C C.S.TX.V V.C.UT.H", """
Onboard and mobilise|تسجيل المورّد وبدء التجهيز
Can the supplier start safely with verified master data and a workable mobilisation plan?|هل يستطيع المورّد البدء بأمان ببيانات معتمدة وخطة تجهيز قابلة للتنفيذ؟
The signed agreement and authorised onboarding request reach the setup team.|يتسلم فريق التسجيل العقد الموقّع وطلب التسجيل المخوّل.
The supplier record passes independent review and the mobilisation checklist has an owner.|يُراجَع سجل المورّد باستقلالية ويُحدّد مسؤول قائمة التجهيز.
Use independent verification for bank details and controlled changes. Limit access by role and expiry date.|تحقّق من البيانات البنكية والتغييرات بشكل مستقل وقيّد الصلاحيات حسب الدور وتاريخ الانتهاء.
If payment details change by email, hold the update. Use a separately verified contact channel and a second reviewer.|إذا ورد تغيير لبيانات الدفع عبر البريد فعلّق التحديث. استخدم قناة تحقق مستقلة ومراجعًا ثانيًا.
Readiness = completed mandatory mobilisation checks ÷ required checks.|الجاهزية = فحوص التجهيز الإلزامية المكتملة ÷ الفحوص المطلوبة.
The original roster R3 passes both dispatch tests. Only A and B have badges. At C, test the second escort and record the result before releasing work.|اجتاز الجدول الأصلي R3 اختباري الإرسال. التصاريح متاحة في أ وب فقط. اختبر المرافق البديل في ج ووثّق النتيجة قبل بدء العمل.
Check duplicate supplier records and independently validate setup and bank changes.|افحص تكرار سجلات المورّدين وتحقّق باستقلالية من التسجيل وتغييرات الحساب.
Assign contacts, access limits, induction, safety and recovery actions.|حدّد جهات الاتصال وحدود الدخول والتعريف بالموقع والسلامة وإجراءات التعافي.
Test the start-up plan and record any unresolved readiness issues.|اختبر خطة البدء ووثّق مسائل الجاهزية العالقة.
Verification reference only|مرجع التحقّق فقط
Access owner and expiry|مسؤول صلاحية الدخول وانتهاؤها
Readiness test and open actions|اختبار الجاهزية والإجراءات المفتوحة
Reconcile supplier records across business units before creating another account.|طابق سجلات المورّد بين الوحدات قبل إنشاء حساب إضافي.
Confirm applicable supplier registration and platform steps before activation.|تحقّق من متطلبات تسجيل المورّد وإجراءات المنصة قبل التفعيل.
Train field partners in incident reporting and beneficiary confidentiality.|درّب الشركاء الميدانيين على الإبلاغ عن الحوادث وسرية بيانات المستفيدين.
Check supplier readiness|افحص جاهزية المورّد
""")
stage("order", 2, "procedure contract", "lines", "B.H.FC.U H.D.FG.B B.C.VR.U", """
Release the purchase order|إصدار أمر الشراء
Is this order within the right agreement, funding and remaining authority?|هل يقع الأمر ضمن العقد الصحيح والتمويل والصلاحية المتبقية؟
An authorised requisition and cleared supplier are ready for ordering.|طلب مخوّل ومورّد مستوفٍ لمتطلبات إصدار الأمر.
An approved order or call-off has supplier acknowledgement and a delivery owner.|أمر شراء أو طلب تنفيذ معتمد مع تأكيد المورّد وتحديد مسؤول التسليم.
Match quantities, units, currency, tax basis, price, delivery and cumulative commitment to the contract before release.|طابق الكميات والوحدات والعملة وأساس الضريبة والسعر والتسليم والالتزام التراكمي مع العقد قبل الإصدار.
Hold duplicate, retrospective or above-ceiling orders for independent exception review.|علّق الأوامر المكررة أو اللاحقة للتنفيذ أو المتجاوزة للسقف لبحث الاستثناء باستقلالية.
Release accuracy = orders issued without correction ÷ orders released.|دقة الإصدار = الأوامر الصادرة دون تصحيح ÷ الأوامر المصدرة.
The framework prices visits per site. An order for one package could conceal triple billing. Confirm each line and ceiling.|تُسعّر الاتفاقية الزيارات لكل موقع. قد يخفي طلب حزمة واحدة فوترة ثلاثية. تحقّق من كل بند والسقف.
Build lines from agreed units and reconcile extensions, freight and tax basis.|أنشئ البنود بالوحدات المتفق عليها وراجع الإجمالي والشحن وأساس الضريبة.
Check budget reservation, contract balance and delegated release approval.|تحقّق من حجز الميزانية ورصيد العقد وصلاحية اعتماد الإصدار.
Send the controlled order and reconcile promised dates with the receiver.|أرسل الأمر المعتمد وطابق تواريخ التسليم المؤكدة مع جهة الاستلام.
Order and agreement references|مرجع الأمر والاتفاقية
Remaining ceiling and approval|السقف المتبقي والاعتماد
Acknowledgement and promised date|تأكيد المورّد والموعد المتفق عليه
Use the preferred catalogue only within its agreed scope and price rules.|استخدم الكتالوج المعتمد ضمن نطاقه وقواعد أسعاره.
Check framework call-off rules, lot scope and available commitment authority.|راجع قواعد الطلبات الإطارية ونطاق الحزمة وصلاحية الالتزام المتاحة.
Reconcile the fund code, budget period and authorised delivery location.|طابق رمز التمويل وفترة الميزانية وموقع التسليم المخوّل.
Check multiple order lines|راجع بنود الأمر
""")
stage("receive", 2, "scope procedure", "guides/continuity", "R.U.VB.C T.U.RC.P R.C.TP.B", """
Inspect and accept delivery|فحص التسليم وقبوله
What was actually received, tested and accepted for payment?|ما الذي استُلم وفُحص وقُبل فعليًا لأغراض السداد؟
Goods arrive or the supplier submits a service milestone.|تصل المواد أو يقدّم المورّد مُخرجًا مرحليًا للخدمة.
A dated receipt separates accepted, quarantined and rejected quantities or milestones.|محضر مؤرّخ يفصل المقبول والمتحفّظ عليه والمرفوض من الكميات أو المراحل.
Use independent receipt and inspection. Record actual quantities and dates, including partial delivery. Restrict acceptance to tested work.|افصل الاستلام والفحص عن الشراء. سجّل الكميات والتواريخ الفعلية بما فيها التسليم الجزئي. اقتصر في القبول على العمل المختبَر.
Quarantine unsafe or nonconforming items, document shortages and notify the contract owner before the claim window closes.|اعزل المواد غير الآمنة أو غير المطابقة ووثّق النواقص وأبلغ مدير العقد قبل انقضاء مهلة المطالبة.
First-pass acceptance = deliveries accepted without rework ÷ deliveries inspected.|القبول من أول مرة = التسليمات المقبولة دون إعادة عمل ÷ التسليمات المفحوصة.
Two of three site visits passed. Record the third as pending, preserve the failure evidence and request a retest.|اجتازت زيارتان من ثلاث الفحص. سجّل الثالثة معلّقة واحفظ إثبات الإخفاق واطلب إعادة الاختبار.
Compare order, dispatch record and actual arrival or completion.|طابق الأمر وإشعار الإرسال مع الوصول أو الإنجاز الفعلي.
Apply the agreed test and record accepted and disputed portions.|طبّق الاختبار المتفق عليه وسجّل الأجزاء المقبولة والمتنازع عليها.
Post only supported receipts and assign a corrective action with a date.|أثبت الاستلام الموثق فقط وحدّد مسؤول المعالجة وموعدها.
Delivery and arrival reference|مرجع التسليم والوصول
Accepted and disputed units|الوحدات المقبولة والمختلف عليها
Receipt and correction deadline|محضر الاستلام وموعد التصحيح
Check the impact of shortages on operations before expediting.|قيّم أثر النقص على التشغيل قبل تعجيل الشحن.
Check the required inspection authority and acceptance minutes.|تحقّق من صلاحية جهة الفحص ومحاضر القبول المطلوبة.
Confirm delivery to the intended community without recording personal details here.|تحقّق من وصول الخدمة للمستفيدين دون تدوين بيانات شخصية هنا.
Test an urgent shipment|اختبر الحاجة للشحن العاجل
""")
stage("pay", 3, "procedure policy", "invoice", "P.F.RB.C C.F.TV.P P.A.FM.B", """
Match invoices and pay|مطابقة الفواتير والسداد
What amount is supported, due and independently approved for release?|ما المبلغ المؤيّد بالمستندات والمستحق والمعتمد للصرف باستقلالية؟
A valid invoice, order and receipt reach Accounts Payable. Track first receipt and legal due dates separately.|تصل الفاتورة المستوفية والأمر والاستلام للحسابات الدائنة. تابع تاريخ الورود الأول والاستحقاق النظامي بصورة مستقلة.
A reconciled payable or documented dispute goes to the authorised payer and settlement is tracked.|يُحال المستحق المطابق أو النزاع الموثق إلى معتمد الصرف وتُتابع التسوية.
Use order, accepted receipt and invoice matching. Document permitted exceptions for services and prepayments. The internal review target never resets payment terms.|طابق الأمر والاستلام المقبول والفاتورة. وثّق استثناءات الخدمات والدفعات المقدّمة المسموحة. لا يعيد هدف المراجعة الداخلي احتساب مهلة السداد.
Refer duplicates, unexpected beneficiary changes or unexplained tax differences to Finance. Track undisputed amounts against the original due date.|أحِل التكرار أو تغيير المستفيد المفاجئ أو فروق الضريبة غير المفسّرة إلى المالية. راقب استحقاق المبالغ غير المتنازع عليها وفق الموعد الأصلي.
First-pass match = invoices clearing without correction ÷ invoices reviewed.|المطابقة من أول مرة = الفواتير المطابقة دون تعديل ÷ الفواتير المراجعة.
An invoice covers three visits at SAR 4,000 each. Two accepted visits support SAR 8,000 before tax, subject to the terms.|تشمل الفاتورة ثلاث زيارات بسعر 4,000 ريال لكل زيارة. تدعم الزيارتان المقبولتان 8,000 ريال قبل الضريبة حسب شروط العقد.
Match quantity, price, tax basis and prior invoices to accepted work.|طابق الكمية والسعر وأساس الضريبة والفواتير السابقة مع العمل المقبول.
Resolve or log exceptions, the undisputed balance and contractual due date.|عالج الفروق أو سجّلها مع الرصيد غير المتنازع عليه وموعد الاستحقاق التعاقدي.
Obtain separate payment authority and reconcile settlement to the ledger.|احصل على اعتماد صرف مستقل وطابق السداد مع دفتر الأستاذ.
Match evidence reference|مرجع إثبات المطابقة
Due amount, dispute and date|المستحق والنزاع والموعد
Payment authorisation and settlement|اعتماد الصرف والتسوية
Check payment terms and early-payment discounts against available cash.|قارن شروط الدفع وخصومات التعجيل بالسيولة المتاحة.
Use the prescribed claims channel and record the official receipt date.|استخدم قناة المطالبات المحددة وسجّل تاريخ الاستلام الرسمي.
Check allowable cost, eligible period and donor evidence requirements.|تحقّق من أهلية التكلفة والفترة ومتطلبات إثبات المانح.
Run an invoice match|طابق فاتورة
""")
stage("performance", 5, "scorecard dashboard", "toolkit/supplier-scorecard", "C.H.TU.V V.C.TX.U C.S.FB.H", """
Review supplier performance|مراجعة أداء المورّد
Where did service fall short and what action would prevent a repeat?|أين تعثّرت الخدمة وما الإجراء الذي يمنع التكرار؟
The reporting period closes and the evidence extract is available.|تنتهي فترة القياس ويتوفر مستخرج الأدلة.
An agreed scorecard records disputes, corrective owners and a retest date.|بطاقة أداء متفق عليها توثّق الاعتراضات ومسؤولي المعالجة وموعد إعادة الاختبار.
Use agreed definitions, denominators, reporting windows and remedies. Show missing observations separately and allow factual correction.|استخدم التعريفات والمقامات وفترات القياس والمعالجات المتفق عليها. أظهر البيانات المفقودة منفصلة وأتح تصحيح الوقائع.
Escalate a critical failure even when averages pass. Trigger the incident plan immediately where required.|صعّد الإخفاق الحرج ولو حققت المتوسطات الهدف. فعّل خطة الحوادث فورًا عند لزومها.
OTIF = orders on time and in full ÷ assessed orders. Report unassessed orders alongside.|التسليم الكامل في الموعد = الأوامر المكتملة في موعدها ÷ الأوامر المقيّمة. أظهر غير المقيّم بجانبها.
One of six arrivals was late. Investigate that call. Keep roster R3 active until the new proposal R4 passes a night drill and receives approval.|تأخّر الحضور في بلاغ واحد من ستة. حقّق فيه واستمر بالجدول R3 حتى يجتاز البديل المقترح R4 اختبارًا ليليًا ويحصل على الموافقة.
Reconcile service logs, agreed exclusions, complaints and invoice credits.|طابق سجلات الخدمة والاستثناءات المتفق عليها والشكاوى والإشعارات الدائنة.
Ask the supplier for cause, containment, corrective action and a proof date.|اطلب من المورّد السبب والاحتواء والتصحيح وموعد تقديم الإثبات.
Agree action owners, follow-up cadence and escalation for repeat misses.|اتفق على المسؤولين ودورية المتابعة وتصعيد تكرار الإخفاق.
Metric, target and source|المؤشر والهدف والمصدر
Cause and corrective commitment|السبب والتزام المعالجة
Review decision and retest|قرار المراجعة وإعادة الاختبار
Link service failures to operational consequences and recovery plans.|اربط تعثّر الخدمة بأثره التشغيلي وخطط التعافي.
Document service outcomes and any reporting or remedy decisions under the agreement.|وثّق نتائج الخدمة وقرارات الإبلاغ أو المعالجة وفق العقد.
Include beneficiary feedback and safeguards in the service review.|أدرج ملاحظات المستفيدين وتدابير الحماية في المراجعة.
Build a supplier scorecard|أنشئ بطاقة أداء
""")
stage("change", 3, "change risk", "toolkit/price-adjustment", "C.H.TV.U F.S.LK.C C.D.LH.V", """
Control changes and claims|ضبط التغييرات والمطالبات
Does the proposed change stay within scope, authority and value limits?|هل يقع التعديل المقترح ضمن النطاق والصلاحيات وحدود القيمة؟
A dated change request states the cause, contractual basis and impact.|يُقدّم طلب تغيير مؤرّخ يوضح السبب والأساس التعاقدي والأثر.
An approved amendment or refusal is logged and affected records are updated.|يُسجّل التعديل المعتمد أو الرفض وتُحدّث السجلات المتأثرة.
Assess cumulative changes and the original competition. Recheck authority and contract notice deadlines before instructing work.|قيّم التعديلات التراكمية وأساس المنافسة الأصلي. راجع الصلاحيات ومهل الإشعار قبل توجيه العمل.
Refer a material extension, expired index, late claim or disputed entitlement to Legal and Procurement. Preserve evidence immediately.|أحِل التمديد الجوهري أو المؤشر المنتهي أو المطالبة المتأخرة أو الاستحقاق المتنازع عليه إلى القانونية والمشتريات. احفظ الإثبات فورًا.
Amendment exposure = approved net amendments ÷ original contract value, with additions and deductions shown separately.|أثر التعديلات = صافي التعديلات المعتمدة ÷ قيمة العقد الأصلية مع إظهار الزيادات والخصومات منفصلة.
The contractor seeks a 6% increase on the full fee. The index clause covers only the labour portion. Check the reference month and cap.|طلب المتعهد زيادة 6٪ على كامل الأتعاب بينما ينطبق المؤشر على جزء العمالة فقط. راجع شهر الأساس والسقف.
Log the trigger, notice date, clause and evidence without conceding liability.|سجّل الحدث وتاريخ الإشعار والبند والإثبات دون الإقرار بالمسؤولية.
Model cost, timeline, local commitments and residual risk including earlier changes.|قدّر أثر التكلفة والمدة والالتزامات المحلية والمخاطر مع التعديلات السابقة.
Secure the decision, update the order and obligations, and notify affected parties.|استكمل القرار وحدّث الأمر والالتزامات وأبلغ الأطراف المعنية.
Request, clause and notice deadline|الطلب والبند ومهلة الإشعار
Cumulative cost and service impact|الأثر التراكمي على التكلفة والخدمة
Amendment decision and versions|قرار التعديل والإصدارات
Refresh the business case and accumulated spend against authority limits.|حدّث مبررات الشراء وراجع الإنفاق التراكمي مقابل حدود الصلاحية.
Verify variation authority and whether a new procedure is required.|تحقّق من صلاحية التعديل والحاجة إلى إجراء شراء جديد.
Check whether a budget transfer or scope change needs donor consent.|تحقّق من حاجة المناقلة المالية أو تغيير النطاق إلى موافقة المانح.
Test a price adjustment|اختبر تعديل الأسعار
""")
stage("exit", 5, "contract savings", "sourcing-studio/renewals", "C.S.BT.V F.H.UC.S C.D.LX.M", """
Renew, transfer or close|التجديد أو الانتقال أو الإقفال
Should we renew, re-compete or end the service, and what value was realised?|هل نجدّد أم نعيد الطرح أم ننهي الخدمة؟ وما القيمة التي تحققت؟
The review trigger falls due far enough before the notice deadline to allow a replacement.|يحين موعد المراجعة قبل مهلة الإشعار بوقت يكفي لتأمين بديل.
A decision and transition plan are recorded. Track residual warranties, final balances and disposal through closure.|يوثّق القرار وخطة الانتقال وتُتابع الضمانات والأرصدة النهائية والتصرّف بالأصول حتى الإقفال.
Verify options and notice dates. Reconcile final payment, asset ownership, data return or destruction, access withdrawal and retention duties.|تحقّق من الخيارات ومواعيد الإشعار. طابق الدفعة النهائية وملكية الأصول وإرجاع البيانات أو إتلافها وسحب الصلاحيات والتزامات الحفظ.
Escalate an approaching notice deadline, a handover gap or unresolved liability now. A renewal is a new decision.|صعّد اقتراب مهلة الإشعار أو فجوة الانتقال أو المسؤولية غير المحسومة فورًا. يتطلب التجديد قرارًا جديدًا.
Realisation = Finance-validated benefits ÷ approved comparable target. Keep avoidance separate.|نسبة التحقّق = المنافع المعتمدة من المالية ÷ المستهدف المقارن المعتمد. افصل تجنّب التكاليف.
The proposed night roster R4 is still untested at C. Retain proven cover. Price the transition and compare renewal with a new competition before notice is due.|لم يُختبر جدول المناوبة المقترح R4 ليلًا في ج. أبقِ التغطية المجرّبة وسعّر الانتقال وقارن التمديد بمنافسة جديدة قبل مهلة الإشعار.
Work back from the notice deadline and compare exit, extension and re-tender.|خطّط عكسيًا من مهلة الإشعار وقارن الخروج والتمديد وإعادة الطرح.
Reconcile benefits, remaining liabilities, credits and unresolved claims.|طابق المنافع والالتزامات المتبقية والأرصدة الدائنة والمطالبات المفتوحة.
Approve the path and record handover, access removal, archive and lessons for the next plan.|اعتمد المسار ووثّق التسليم وسحب الصلاحيات والأرشفة والدروس للخطة المقبلة.
Notice deadline and options|مهلة الإشعار والخيارات
Confirmed value and remaining obligations|القيمة المثبتة والالتزامات المتبقية
Decision, transition owner and archive|القرار ومسؤول الانتقال والأرشفة
Retest switching economics and the business case for continued demand.|أعد اختبار جدوى التحوّل واستمرار الحاجة.
Check renewal authority, closeout, guarantees and record-retention rules.|تحقّق من صلاحية التجديد والإقفال والضمانات وقواعد حفظ السجلات.
Reconcile unspent funding, asset transfers and final donor reports.|طابق التمويل غير المصروف وتحويل الأصول والتقارير النهائية للمانح.
Calculate a renewal deadline|احسب مهلة التجديد
""")
assert len(STEPS) == len({row['key'] for row in STEPS}) == 17


# An alternate path is a navigation aid, never an approval or a way of
# automatically marking an intervening control complete.
RETURNS = {
    'need': ('route','If an existing agreement might cover the need, check entitlement and remaining value before progressing. A reuse decision can close the request with a recorded reason.',
             'إذا احتمل أن تغطي اتفاقية حالية الحاجة، افحص حق الاستخدام والرصيد قبل المتابعة. عند إعادة الاستخدام يمكن إغلاق الطلب مع توثيق السبب.'),
    'funding': ('need','If the budget cannot support the full commitment, revisit volume, timing or the alternative to buying. Never split demand to change the authority level.',
                'إذا لم تكفِ الميزانية للالتزام الكامل، أعد النظر في الحجم أو التوقيت أو البدائل. لا تقسّم الطلب لتغيير مستوى الصلاحية.'),
    'scope': ('need','If no one can test the proposed service level, return to the user and agree a measurable outcome.',
              'إذا تعذّر اختبار مستوى الخدمة المقترح فارجع للمستفيد واتفق معه على نتيجة قابلة للقياس.'),
    'route': ('contract','Using a framework? Verify the buyer, scope, ceiling, term and any required competition in its rules. For any exception record the legal or policy basis, alternatives, price test and independent approval first.',
              'هل ستستخدم اتفاقية إطارية؟ ثبّت الجهة والنطاق والسقف والمدة وأي منافسة تفرضها شروطها. وثّق للاستثناء سنده النظامي أو مستند السياسة والبدائل واختبار السعر والاعتماد المستقل أولًا.'),
    'qualify': ('route','If only one provider qualifies, test whether the criteria are proportionate and inspect credible supply alternatives before deciding how to proceed.',
                'إذا تأهّل مورّد واحد فقط، راجع تناسب الاشتراطات وبدائل التوريد الحقيقية قبل تحديد المسار.'),
    'pack': ('scope','A dry run with two fictional offers should produce a reproducible ranking. Resolve ambiguities before publication.',
             'جرّب التقييم بعرضين افتراضيين. إذا تعذّر تكرار الترتيب نفسه فعالج الغموض قبل الطرح.'),
    'tender': ('pack','For a material change, pause and have the authorised owner decide whether to amend, extend, cancel or reissue. Log the same notice to all affected bidders.',
               'عند تغيير جوهري، توقّف واعرض على صاحب الصلاحية قرار التعديل أو التمديد أو الإلغاء أو إعادة الطرح. سجّل الإشعار الموحّد للمتنافسين المعنيين.'),
    'evaluate': ('tender','If no compliant offer remains, record the reasons and obtain a decision on next steps. Do not relax the published criteria after opening.',
                 'إذا لم يبقَ عرض مستوفٍ، وثّق الأسباب واحصل على قرار بالمسار التالي. لا تخفّف المعايير المعلنة بعد الفتح.'),
    'award': ('evaluate','When a challenge or conflict emerges, freeze the affected decision. Preserve the original scores and route the issue to an independent reviewer.',
              'عند اعتراض أو تعارض مصالح أوقف القرار المتأثر، واحفظ الدرجات الأصلية وأحل الموضوع إلى مراجع مستقل.'),
    'contract': ('award','For differences between approval and final draft, obtain a materiality decision before signature and repeat any affected approval.',
                 'عند اختلاف المسودة النهائية عن الاعتماد، حدّد جوهرية الفرق قبل التوقيع وأعد الاعتمادات المتأثرة.'),
    'mobilise': ('contract','If a readiness condition fails, record who can authorise a workaround and for how long. Withhold access until the condition is resolved.',
                 'إذا تعذّر استيفاء شرط للجاهزية، وثّق صاحب صلاحية الحل البديل ومدّته. علّق الوصول حتى معالجة الشرط.'),
    'order': ('funding','An exhausted ceiling or changed quantity requires a fresh authority and funding check before a commitment.',
              'نفاد السقف أو تغيّر الكمية يستلزم مراجعة جديدة للصلاحيات والتمويل قبل الالتزام.'),
    'receive': ('performance','For a rejected line, document the defect, agree a remedy and retest. Keep accepted items separate from disputed ones.',
                'للبند المرفوض وثّق الخلل واتفق على المعالجة وأعد الاختبار. افصل البنود المقبولة عمّا هو محل خلاف.'),
    'pay': ('receive','If quantity or price does not match, route the disputed amount back to the receiver or buyer. Protect undisputed payment dates.',
            'عند اختلاف الكمية أو السعر أعد المبلغ المختلف عليه إلى مسؤول الاستلام أو المشتري. حافظ على مواعيد المستحقات غير المتنازع عليها.'),
    'performance': ('change','If the cause is outside the agreed scope, assess a formal change. Otherwise set an owner and a date to retest the remedy.',
                    'إذا كان السبب خارج النطاق المتفق عليه، ادرس طلب تغيير رسمي. وإلا فحدّد المسؤول وموعد إعادة اختبار المعالجة.'),
    'change': ('route','If a proposed change alters the competed requirement materially, reassess the sourcing route before agreeing. No change needed? Continue monitoring the existing agreement.',
               'إذا غيّر المقترح المتطلب المطروح جوهريًا فأعد تقييم مسار الشراء قبل الموافقة. إن لم يلزم تغيير فواصل متابعة العقد القائم.'),
    'exit': ('need','If demand continues, start the next planning cycle early enough for a safe transition. Carry actual volumes and performance into the new brief.',
             'إذا استمر الطلب فابدأ التخطيط للدورة التالية مبكرًا بما يضمن انتقالًا آمنًا. انقل الكميات والأداء الفعلي إلى الموجز الجديد.'),
}
assert set(RETURNS) == {s["key"] for s in STEPS} and all(v[0] in RETURNS for v in RETURNS.values())
