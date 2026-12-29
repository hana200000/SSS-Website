"""Behaviour and control prompts for the two evidence reviews. No vendor assessment text."""
from operating_data import pairs, STEPS

DOMAINS = pairs("""
Strategy and demand|الاستراتيجية والطلب
Governance and integrity|الحوكمة والنزاهة
Market and competition|السوق والمنافسة
Evaluation and value|التقييم والقيمة
Contracts and payment|العقود والسداد
Suppliers and resilience|المورّدون والاستمرارية
Local impact and sustainability|الأثر المحلي والاستدامة
People, data and technology|الأفراد والبيانات والتقنية
""")
LEVELS = [pairs("""
I do not use this practice|لا أطبّق هذه الممارسة
I can do this with guidance|أنفّذها بتوجيه
I do this independently on routine work|أنفّذها باستقلالية في الأعمال المعتادة
I handle exceptions and test the outcome|أعالج الاستثناءات وأختبر النتيجة
I coach others and verify sustained improvement|أدرّب الآخرين وأتحقّق من استمرار التحسّن
"""),pairs("""
No working control is in place|لا توجد آلية مطبّقة
The practice depends on particular people|تعتمد الممارسة على أفراد بعينهم
A documented approach is used on routine cases|تُطبّق آلية موثّقة على الحالات المعتادة
Owners measure exceptions and retest fixes|يقيس المسؤولون الاستثناءات ويعيدون اختبار المعالجة
Independent review shows sustained improvement|تثبت مراجعة مستقلة استمرار التحسّن
""")]
ITEMS = []


def item(step, tool, safeguard, raw):
    i, ie, ia, o, oe, oa, jump = pairs(raw)
    assert step in [s['key'] for s in STEPS]
    ITEMS.append(dict(step=step, tool=tool, safeguard=safeguard, prompts=[i,o], proof=[ie,oe], actions=[ia,oa], jump=jump))


item('need','brief',False,"""
Do I challenge quantities and agree the business outcome before asking for a quote?|هل أراجع مبررات الكميات وأتفق على النتيجة قبل طلب التسعير؟
A request you changed after checking stock or user demand.|طلب عدّلته بعد فحص المخزون أو حاجة المستفيد.
Rework one request using a demand range and a no-purchase alternative.|أعد صياغة طلب واحد بنطاق كميات وبديل عن الشراء.
Do budget owners and Procurement review a shared demand plan before requests arrive?|هل يراجع أصحاب الميزانيات والمشتريات خطة طلب مشتركة قبل ورود الطلبات؟
Compare the last planning cycle with three approved requisitions.|قارن آخر دورة تخطيط بثلاثة طلبات معتمدة.
Reconcile the next quarter’s requests with Finance and name owners for unplanned demand.|طابق طلبات الربع المقبل مع المالية وعيّن مسؤولين للطلب غير المخطط.
Plan a purchase|خطط لعملية شراء
""")
item('route','toolkit/kraljic-matrix',False,"""
Can I justify a category strategy using supply exposure and business impact?|هل أستطيع تبرير استراتيجية الفئة بناءً على مخاطر التوريد وأثرها على الأعمال؟
A category decision with alternatives and one assumption that could reverse it.|قرار فئة يتضمن البدائل وافتراضًا قد يغيّر القرار.
Classify three categories. Test whether a different risk estimate changes the strategy.|صنّف ثلاث فئات واختبر أثر تغيير تقدير المخاطر على الاستراتيجية.
Does each material category have a funded strategy and a trigger for review?|هل لكل فئة مؤثرة استراتيجية مموّلة ومحفّز محدد للمراجعة؟
A spend map, named owners and category reviews tied to current risks.|خريطة إنفاق ومسؤولون محددون ومراجعات مرتبطة بالمخاطر الراهنة.
Assign owners to the highest-exposure categories and schedule a strategy challenge.|عيّن مسؤولين للفئات الأعلى تعرضًا ونظّم مراجعة نقدية للاستراتيجية.
Map category risk|ارسم خريطة مخاطر الفئات
""")
item('funding','assessment',True,"""
Do I recognise split requests, conflicts and decisions outside my authority?|هل أميّز تجزئة الطلبات وتعارض المصالح وتجاوز الصلاحيات؟
A documented referral or a reviewed simulation of an approval conflict.|إحالة موثّقة أو محاكاة مُراجعة لتعارض في الاعتماد.
Trace a related set of requests to its cumulative approval limit with a supervisor.|تتبّع مع المشرف حد اعتماد مجموعة مترابطة من الطلبات على أساس قيمتها التراكمية.
Are requester, approver, vendor setup and payment rights independently controlled?|هل توجد ضوابط مستقلة تفصل الطلب والاعتماد وتسجيل المورّد والصرف؟
Role extracts, conflict declarations and an independently reviewed exception log.|مستخرجات الصلاحيات وإفصاحات التعارض وسجل استثناءات مُراجع باستقلالية.
Sample high-risk orders. Resolve incompatible access and retest approvals with Compliance.|افحص عيّنة أوامر عالية المخاطر وعالج تداخل الصلاحيات وأعد اختبار الاعتمادات مع الالتزام.
Check recent records|افحص السجلات الأخيرة
""")
item('tender','sourcing-studio/rfp',True,"""
Can I give bidders equivalent information and protect submissions until authorised opening?|هل أستطيع ضمان تكافؤ المعلومات وحماية العروض حتى الفتح المخوّل؟
An addendum distribution log and an opening record.|سجل توزيع ملحق ومحضر فتح العروض.
Rehearse a late clarification and document which bidders receive what and when.|حاكِ إيضاحًا متأخرًا ووثّق المعلومات المرسلة لكل متنافس وتوقيتها.
Can the team reconstruct every release, amendment and opening decision?|هل يستطيع الفريق إعادة تتبّع كل إصدار وتعديل وقرار فتح؟
A time-stamped tender history with access permissions and exception dispositions.|سجل زمني للمنافسة مع صلاحيات الوصول وقرارات الاستثناءات.
Test one closed competition end to end and fix missing access or amendment evidence.|اختبر منافسة مغلقة من بدايتها لنهايتها واستكمل أدلة الوصول أو التعديل الناقصة.
Prepare a controlled RFP|اضبط وثائق الطرح
""")
item('scope','templates',False,"""
Can I turn a vague requirement into measurable acceptance tests?|هل أحوّل المتطلب غير المحدد إلى اختبارات قبول قابلة للقياس؟
A scope with a test method, tolerance and acceptance owner.|نطاق يحدّد طريقة الاختبار وحدود التفاوت ومسؤول القبول.
Write tests for three deliverables and ask the receiver to apply them independently.|اكتب اختبارات لثلاثة مخرجات واطلب تطبيقها باستقلالية من المستلم.
Do end users, operations and technical owners approve testable requirements before issue?|هل يعتمد المستفيدون والتشغيل والمختصون متطلبات قابلة للاختبار قبل الطرح؟
Signed scope versions compared with inspection and rejection records.|نسخ معتمدة من النطاق تقارَن بسجلات الفحص والرفض.
Pilot a scope review with a future receiver and check the first acceptance record.|جرّب مراجعة النطاق مع المستلم المرتقب وافحص أول محضر قبول.
Find a scope template|اعثر على نموذج النطاق
""")
item('qualify','sourcing-studio/supplier-check',False,"""
Can I distinguish real supplier alternatives from multiple bids sharing a single dependency?|هل أميّز البدائل الحقيقية عن عروض متعددة تعتمد على مصدر واحد؟
A market map covering ownership, capacity and subcontractors.|خريطة سوق تشمل الملكية والطاقة والمتعهدين الفرعيين.
Check two shortlisted suppliers for a common critical facility or subcontractor.|افحص وجود منشأة أو مقاول حرج مشترك بين مورّدين مرشحين.
Does market research influence route, lot design and proportionate entry conditions?|هل تؤثر دراسة السوق في الأسلوب وتقسيم الحزم وتناسب شروط الدخول؟
A competition plan showing how market evidence changed the design.|خطة منافسة تبيّن أثر أدلة السوق على تصميمها.
Review low-response tenders and test one change to lot size or entry conditions.|راجع المنافسات قليلة الاستجابة واختبر تغييرًا واحدًا في حجم الحزمة أو شروط الدخول.
Review a supplier|راجع مورّدًا
""")
item('evaluate','lab',False,"""
Can I compare offers on a common cost basis and explain what changes the winner?|هل أقارن العروض على أساس تكلفة موحّد وأشرح متى تتغيّر النتيجة؟
A bid model showing assumptions, missing items and a sensitivity test.|نموذج يبيّن الافتراضات والنواقص واختبار الحساسية.
Reprice two offers at low and high volumes and record the switching point.|أعد تسعير عرضين عند كميات منخفضة ومرتفعة ووثّق نقطة التحوّل.
Are evaluation criteria fixed before release and scores traceable to evidence?|هل تُثبّت معايير التقييم قبل الطرح ويمكن تتبّع الدرجات إلى أدلتها؟
Published criteria, signed individual scores and moderated revisions.|معايير معلنة ودرجات فردية موقّعة وتعديلات مسببة.
Reperform one evaluation using the issued criteria and resolve any unexplained variance.|أعد تنفيذ تقييم وفق المعايير المطروحة وعالج أي فرق غير مبرّر.
Test bid scoring|اختبر تقييم العروض
""")
item('exit','savings',False,"""
Can I separate a negotiated price movement from an evidenced financial benefit?|هل أميّز فرق السعر التفاوضي عن منفعة مالية مثبتة؟
One baseline reconciled to comparable volumes and invoices.|أساس مقارنة مطابق لكميات وفواتير متماثلة.
Reconcile one benefit to invoices and ask Finance to challenge the comparison.|طابق منفعة واحدة بالفواتير واطلب من المالية مراجعة أساس المقارنة.
Does Finance validate realised benefits separately from cost avoidance and forecast value?|هل تتحقق المالية من المنافع الفعلية بمعزل عن تجنّب التكلفة والقيمة المتوقعة؟
A dated reconciliation of approved baselines to paid volumes and costs.|مطابقة مؤرخة بين أسس المقارنة المعتمدة والكميات والتكاليف المسددة.
Publish a common benefit definition internally and reconcile a sample of claims to the ledger.|وحّد تعريف المنافع داخليًّا وطابق عيّنة مطالبات مع دفتر الأستاذ.
Reconcile savings|طابق الوفورات
""")
item('contract','wording',False,"""
Can I spot a mismatch between an award recommendation and the final contract?|هل أكتشف الاختلاف بين توصية الترسية والعقد النهائي؟
A version comparison covering scope, price, language and notices.|مقارنة نسخ تشمل النطاق والسعر واللغة والإشعارات.
Trace one offer through the signed terms and record the owner of every deviation.|تتبّع عرضًا حتى الشروط الموقّعة وسجّل مسؤول كل انحراف.
Does each significant contract have an active obligations register and tested exit plan?|هل لكل عقد مهم سجل التزامات فعّال وخطة خروج مختبَرة؟
Named owners, renewal alerts and a handover exercise for a material contract.|مسؤولون محدّدون وتنبيهات تجديد وتمرين انتقال لعقد مؤثر.
Rehearse the earliest notice deadline and test handover of assets, access and records.|حاكِ أقرب مهلة إشعار واختبر نقل الأصول والصلاحيات والسجلات.
Check contract wording|راجع نص العقد
""")
item('pay','invoice',True,"""
Can I identify unmatched quantities, repeated invoices and unverified payment changes?|هل أكتشف فروق الكميات والفواتير المكررة وتعديلات الدفع غير المتحقَّق منها؟
An exception traced from invoice to order, acceptance and settlement.|استثناء تتبّعته من الفاتورة إلى الأمر والقبول والتسوية.
Work through a partial delivery and duplicate bill with Accounts Payable.|راجع تسليمًا جزئيًّا وفاتورة مكررة مع الحسابات الدائنة.
Does payment release require independent checks of receipt, invoice and beneficiary changes?|هل يتطلب الصرف فحصًا مستقلاً للاستلام والفاتورة وتغييرات المستفيد؟
Matched documents and independently verified change references, without bank data.|مستندات متطابقة ومراجع تحقق مستقلة للتغييرات دون بيانات بنكية.
Retest a payment sample including an exception and a master-data change with Finance.|أعد اختبار عيّنة مدفوعات تشمل استثناء وتغييرًا في السجل الأساسي مع المالية.
Match an invoice|طابق فاتورة
""")
item('performance','toolkit/supplier-scorecard',False,"""
Can I lead a review that converts missed performance into a verified corrective action?|هل أدير مراجعة تحوّل تعثّر الأداء إلى إجراء تصحيحي يُتحقّق منه؟
A service failure with cause, owner, due date and retest result.|إخفاق خدمة موثّق بالسبب والمسؤول والموعد ونتيجة إعادة الاختبار.
Run a review on one missed delivery and verify that the remedy actually worked.|راجع حالة تأخر تسليم وتحقّق من فاعلية المعالجة.
Do critical suppliers receive risk-based reviews with follow-up on overdue remedies?|هل تُراجع الجهات المورّدة الحرجة حسب المخاطر مع متابعة المعالجات المتأخرة؟
Review calendar, issue ageing and evidence of retesting.|تقويم مراجعات وأعمار المسائل المفتوحة وإثبات إعادة الاختبار.
Schedule the next critical review around unresolved issues and assign retests.|ركّز المراجعة الحرجة القادمة على المسائل المفتوحة وأسند اختبارات المتابعة.
Build a scorecard|أعدّ بطاقة أداء
""")
item('route','procurement-principles#mp-simulation',False,"""
Can I test whether a backup source restores supply before cover runs out?|هل أستطيع اختبار قدرة المورّد البديل على التوريد قبل نفاد التغطية؟
A disruption scenario comparing stock cover with time to recover.|سيناريو اضطراب يقارن مدة تغطية المخزون بزمن التعافي.
Test an outage against stock, alternate capacity and recovery time.|اختبر انقطاعًا وفق المخزون والطاقة البديلة ووقت التعافي.
Are continuity plans exercised against shared suppliers, logistics and technology failures?|هل تُختبَر خطط الاستمرارية أمام تعطل مصادر التوريد والنقل والتقنية المشتركة؟
Simulation record, observed recovery time and corrected dependency map.|سجل محاكاة وزمن تعافٍ مرصود وخريطة اعتماد محدّثة.
Run a joint disruption test and close one dependency exposed by the exercise.|نفّذ اختبار تعطّل مشتركًا وعالج نقطة اعتماد كشفها التمرين.
Test downtime|اختبر أثر التوقّف
""")
item('pack','dashboard#local',False,"""
Can I distinguish a supplier’s location from evidenced local contribution?|هل أميّز موقع المورّد عن مساهمة محلية مثبتة؟
A review of eligibility, supporting evidence and the reporting basis.|مراجعة للأهلية والإثبات وأساس التقرير.
Check one report line and explain the denominator and missing evidence.|افحص بندًا من التقرير واشرح المقام والأدلة الناقصة.
Are applicable local or community commitments tracked against evidence and verified independently?|هل تُتابع الالتزامات المحلية أو المجتمعية المنطبقة بالأدلة والتحقّق المستقل؟
Contract commitments linked to evidence, due dates and responsible owners.|التزامات عقد مرتبطة بالأدلة والمواعيد والمسؤولين.
Reconcile one local impact report and isolate unsupported spend before reporting.|طابق تقرير أثر محلي وافصل الإنفاق غير المدعوم قبل رفعه.
Review local evidence|راجع الإثبات المحلي
""")
item('scope','toolkit/kraljic-matrix',False,"""
Can I turn a material environmental or social risk into a verifiable requirement?|هل أحوّل خطرًا بيئيًا أو اجتماعيًا مؤثرًا إلى شرط قابل للتحقق؟
A specification with a documented test and proportionate supplier evidence.|مواصفة باختبار موثّق ودليل متناسب من المورّد.
Add a measurable waste, safety or labour criterion to a practice scope.|أضف معيارًا قابلاً للقياس للنفايات أو السلامة أو العمل إلى نطاق تجريبي.
Are environmental, labour and end-of-life risks assigned controls through delivery and disposal?|هل تُحدّد ضوابط لمخاطر البيئة والعمل ونهاية العمر حتى التسليم والتخلص؟
A risk assessment tied to tender conditions and follow-up records.|تقييم مخاطر مرتبط بشروط المنافسة وسجلات المتابعة.
Select one material category and verify a social or environmental control after award.|اختر فئة مؤثرة وتحقّق من تطبيق ضابط اجتماعي أو بيئي بعد الترسية.
Prioritise categories|رتّب أولويات الفئات
""")
item('evaluate','research/ai-bid-review-test',True,"""
Can I use approved digital tools without exposing bids or accepting unsupported outputs?|هل أستخدم أدوات رقمية معتمدة دون كشف العروض أو قبول نتائج بلا سند؟
A redacted exercise with a source check and a corrected error.|تمرين منزوع الهوية مع تحقّق من المصدر وخطأ تم تصحيحه.
Use a fictional bid to test an extraction, then check each field against the source.|اختبر الاستخراج بعرض افتراضي ثم طابق كل حقل بمصدره.
Do data owners control access, approved AI uses, retention and human review of decisions?|هل يضبط مالكو البيانات الوصول واستخدامات الذكاء الاصطناعي والحفظ والمراجعة البشرية للقرارات؟
Approved use cases, access reviews, exception records and human sign-off.|حالات استخدام معتمدة ومراجعات وصول وسجل استثناءات واعتماد بشري.
Map a digital workflow and verify permissions, deletion rules and one independent human check.|ارسم مسارًا رقميًّا وتحقّق من الصلاحيات وقواعد الحذف وفحص بشري مستقل.
Test a fictional bid|اختبر عرضًا افتراضيًا
""")
item('performance','staffing',False,"""
Can I plan my workload and show how feedback changed my next decision?|هل أخطّط لعبء عملي وأوضح كيف غيّرت الملاحظات قراري التالي؟
A workload plan and a reviewed task improved after feedback.|خطة عبء عمل ومهمة مُراجَعة تحسّنت بعد الملاحظات.
Compare planned and actual effort on three cases and agree one coached assignment.|قارن الجهد المخطط والفعلي لثلاث حالات واتفق على مهمة بتوجيه مختص.
Do leaders review workload, skills, succession and improvement outcomes together?|هل تراجع القيادة عبء العمل والمهارات والإحلال ونتائج التحسين معًا؟
Capacity assumptions, skills matrix, cover plans and measured outcomes.|افتراضات الطاقة ومصفوفة مهارات وخطط تغطية ونتائج مقاسة.
Model a peak month and assign a backup to an uncovered critical responsibility.|حاكِ شهر الذروة وعيّن بديلًا لمسؤولية حرجة بلا تغطية.
Model team capacity|قدّر طاقة الفريق
""")
assert len(ITEMS) == len(DOMAINS)*2 == 16
