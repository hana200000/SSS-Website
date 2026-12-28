"""SS Sphere prompt workshop. Each record carries a reproducible case and a human check."""
from html import escape as esc

STAGES = (
    ('Define the need','تحديد الاحتياج'),
    ('Test the market','استطلاع السوق'),
    ('Set the rules','وضع المعايير'),
    ('Invite offers','طلب العروض'),
    ('Evaluate','تقييم العروض'),
    ('Negotiate','التفاوض'),
    ('Award and mobilize','الترسية وبدء التنفيذ'),
    ('Receive and review','الاستلام والمراجعة'),
)
FRAMES = {
 'RTF': ('Role · Task · Format','الدور · المهمة · صيغة المخرج',
         'Set the reviewer’s role and specify what to return.','حدّد دور المراجع وما تنتظره منه.'),
 'TAG': ('Task · Action · Goal','المهمة · الإجراء · الهدف',
         'Tie the action to a result you can measure.','اربط الإجراء بنتيجة يمكن قياسها.'),
 'BAB': ('Before · After · Bridge','الوضع الحالي · المنشود · خطوات التغيير',
         'Explain the gap and ask for a practical way across it.','صف الفجوة واطلب خطوات عملية لسدّها.'),
 'CARE': ('Context · Action · Result · Example','السياق · الإجراء · النتيجة · المثال',
          'Give a concrete example to guide a decision.','استخدم مثالًا محددًا لتوضيح القرار المطلوب.'),
 'RISE': ('Role · Input · Steps · Outcome','الدور · المدخلات · الخطوات · النتيجة',
          'Make each step in a calculation or review traceable.','وضّح كل خطوة في الحساب أو المراجعة حتى يسهل تتبّعها.'),
}
# Key, framework, title, fictional record, instruction, expected check, then the Arabic equivalents.
DATA = """
scope|RISE
Clarify a scope of work
Supply 1,200 kits to one warehouse. Send 300 by day 10 and the rest by day 20. Operations will inspect them.
Quote each deliverable, deadline, test and owner. Draft five neutral questions that would let suppliers price the same requirement.
900 kits remain after the first shipment. Dispatch dates do not establish arrival deadlines. Ask what constitutes acceptance.
وضّح نطاق العمل
توريد ١٬٢٠٠ طقم لمستودع واحد. تُرسل ٣٠٠ منها بحلول اليوم العاشر والبقية بحلول اليوم العشرين. يفحصها فريق التشغيل.
استشهد بالنص لكل مُخرج وموعد واختبار ومسؤول. صغ خمسة أسئلة محايدة تُمكّن المورّدين من تسعير المتطلب نفسه.
يتبقّى ٩٠٠ طقم بعد الشحنة الأولى. مواعيد الإرسال لا تحدّد موعد الوصول. اسأل عن شروط القبول.

request|RTF
Check a purchase request
PR-01 requests 20 devices at SAR 950 each. The budget line is blank. Delivery is requested “soon.”
Calculate the subtotal. List blockers, who could resolve each one and which records would support release. Do not invent approvals.
SAR 19,000 before unlisted costs. Confirm funding and the actual delivery window before progressing.
راجع طلب شراء
الطلب ٠١ لشراء ٢٠ جهازًا بسعر ٩٥٠ ريالًا للجهاز. خانة الميزانية فارغة والتسليم مطلوب «قريبًا».
احسب الإجمالي الأولي وحدّد كل عائق ومن يمكنه معالجته والمستند المطلوب. لا تفترض أي موافقة.
الإجمالي ١٩٬٠٠٠ ريال قبل التكاليف غير المذكورة. تحقّق من التمويل وفترة التسليم الفعلية قبل المتابعة.

demand|BAB
Consolidate demand
East needs 60 cartons in May. West needs 40 in July. A price break starts at 100 cartons per shipment.
Compare staggered orders with one shipment. Aim to secure the price break without missing May demand. Identify the break-even condition.
A single shipment meets the threshold. Compare savings against storage and transfers for 40 cartons. Two call-offs may not qualify.
اجمع الاحتياجات
يحتاج فرع الشرق ٦٠ صندوقًا في مايو وفرع الغرب ٤٠ في يوليو. يبدأ الخصم من ١٠٠ صندوق للشحنة الواحدة.
قارن الطلبات المتفرقة بشحنة واحدة للحصول على الخصم دون تأخير احتياج مايو. حدّد شرط التعادل.
تبلغ الشحنة الواحدة حد الخصم. قارن الوفر بتكلفة تخزين ونقل ٤٠ صندوقًا. قد لا ينطبق الخصم على دفعتين.

rfi|RTF
Draft a request for information
A new site needs support 24 hours a day. Two vendors say they have “local coverage.” No response times are available.
Write four comparable RFI questions on staffing, response, escalation and evidence. Distinguish remote help from on-site arrival.
Ask for measured arrival times by shift and location. The phrase “local coverage” proves neither staffing nor arrival time.
اكتب طلب معلومات
يحتاج موقع جديد إلى دعم على مدار الساعة. يذكر مورّدان أن لديهما «تغطية محلية» دون تحديد أزمنة الاستجابة.
اكتب أربعة أسئلة قابلة للمقارنة عن الطاقم والاستجابة والتصعيد والأدلة. ميّز بين الدعم عن بُعد والوصول إلى الموقع.
اطلب أوقات الوصول الفعلية حسب الوردية والموقع. عبارة «تغطية محلية» لا تُثبت توافر الطاقم أو زمن الوصول.

capacity|RISE
Test available capacity
A makes 800 units a week and has committed 650. B makes 500 and has committed 200. Demand is 400 per week.
Show available capacity, single-source shortfalls and the combined buffer. Identify evidence needed before relying on the estimates.
A has 150 free and B has 300. Together they have 50 spare. Verify commitments, dates and whether capacity can be split.
اختبر الطاقة المتاحة
ينتج أ ٨٠٠ وحدة أسبوعيًا والتزاماته ٦٥٠. ينتج ب ٥٠٠ والتزاماته ٢٠٠. الطلب الأسبوعي ٤٠٠ وحدة.
احسب الطاقة المتاحة والعجز لدى كل مورّد والفائض المشترك. حدّد أدلة التحقق قبل الاعتماد على التقديرات.
المتاح لدى أ ١٥٠ ولدى ب ٣٠٠ وحدة. الفائض المشترك ٥٠ وحدة. تحقّق من الالتزامات والتواريخ وإمكانية توزيع الطلب.

risk|CARE
Map a shared supply risk
A and B assemble at different sites but both depend on Plant Z for the same chip. C has not disclosed its chip source.
Map dependencies. Recommend one check for each supplier and a response to a Plant Z shutdown. Use a short outage as a test case.
A and B share a critical dependency. C is unknown. Request proof of an independent source and qualification lead time.
ارسم خريطة مخاطر التوريد
يختلف موقعا تجميع أ وب لكنهما يعتمدان على مصنع ز للشريحة نفسها. لم يفصح ج عن مصدر الشريحة.
حدّد تبعيات التوريد وفحصًا لكل مورّد وخطة للتعامل مع توقف مصنع ز. استخدم توقفًا قصيرًا لاختبار الخطة.
يشترك أ وب في مصدر حرج. مصدر ج غير معلوم. اطلب ما يثبت استقلال المصدر ومدة تأهيل البديل.

weights|RISE
Validate evaluation weights
The draft RFP assigns technical quality 45%, service 25% and price 35%. A mandatory safety test has no pass threshold.
Check the sum and flag unclear rules. Draft questions to settle before issue. Do not normalize the weights yourself.
The weights total 105%. A reviewer must confirm corrected weights and define the safety threshold before publication.
راجع أوزان التقييم
تمنح مسودة المنافسة الجودة الفنية ٤٥٪ والخدمة ٢٥٪ والسعر ٣٥٪. لا يوجد حدّ اجتياز لاختبار السلامة الإلزامي.
تحقّق من المجموع وغموض القواعد. صغ أسئلة تُحسم قبل الطرح. لا تعدّل الأوزان من تلقاء نفسك.
مجموع الأوزان ١٠٥٪. يجب أن يعتمد المراجع الأوزان المصحّحة ويحدّد حدّ اجتياز السلامة قبل الطرح.

clauses|RISE
Compare bilingual requirements
“The supplier must deliver 300 kits by day 10.” «يجوز للمورّد إرسال ٣٠٠ طقم في اليوم الثاني عشر».
Quote both versions for obligation, activity, quantity, unit and deadline. Request clarification without selecting a governing text.
Three differences matter. Must becomes may, delivery becomes dispatch, and by day 10 becomes on day 12. Both say 300 kits.
قارن المتطلبات باللغتين
«يجوز للمورّد إرسال ٣٠٠ طقم في اليوم الثاني عشر». “The supplier must deliver 300 kits by day 10.”
اقتبس من النصين ما يتعلّق بالإلزام والإجراء والكمية والوحدة والموعد. اطلب إيضاحًا دون ترجيح إحدى اللغتين.
ثلاثة اختلافات جوهرية. أصبح الإلزام جوازًا والتسليم إرسالًا وتغيّر الموعد من حدّ أقصى في اليوم العاشر إلى اليوم الثاني عشر. اتفقت الكمية والوحدة.

content|RTF
Check local content evidence
A fictional tender requires an origin record for each line. Line A includes one. Line B says “local” without a document.
Build an evidence checklist against only this tender rule. List what needs validation and who should confirm current official requirements.
A needs authenticity and scope checks. B has a claim without evidence. The exercise cannot establish Saudi regulatory compliance.
راجع إثباتات المحتوى المحلي
تشترط منافسة افتراضية وثيقة منشأ لكل بند. أُرفقت وثيقة للبند أ ووُصف البند ب بأنه «محلي» دون وثيقة.
أنشئ قائمة تحقّق بناءً على هذا الشرط فقط. حدّد ما يلزم فحصه ومن يُراجع المتطلبات الرسمية السارية.
تحقّق من صحة وثيقة أ ونطاقها. لا يوجد إثبات لوصف ب. لا يثبت هذا المثال الامتثال للأنظمة السعودية.

rfq|RTF
Prepare a quotation sheet
Buy 100 tables for site A and 50 for site B. Delivery must be priced separately for each site. Tax treatment is unspecified.
Draft an RFQ pricing schedule with units, quantities, delivery rows and subtotals. Flag assumptions to clarify before issue.
Use two product rows and two delivery rows. Ask for tax basis and validity. Do not multiply a fixed delivery fee by the quantity.
أعدّ جدول طلب عرض سعر
المطلوب ١٠٠ طاولة للموقع أ و٥٠ للموقع ب مع تسعير التوصيل لكل موقع على حدة. المعالجة الضريبية غير مذكورة.
أعدّ جدول تسعير للوحدات والكميات والتوصيل والإجماليات الفرعية. حدّد ما يلزم توضيحه قبل الطرح.
خصّص صفّين للمنتج وصفّين للتوصيل. اسأل عن أساس الضريبة وصلاحية العرض. لا تضرب رسم التوصيل الثابت في عدد الطاولات.

clarify|TAG
Draft a bidder clarification
The invitation lists installation as optional. The pricing sheet marks it mandatory. One bidder asks which applies.
Draft a neutral clarification for review and a distribution checklist. Aim for equal information without exposing who asked.
Request one authorized interpretation, align both documents, review deadline impacts and retain the shared notice.
صغ إيضاحًا للمتنافسين
تصف الدعوة التركيب بأنه اختياري بينما يعدّه جدول الأسعار إلزاميًا. طلب أحد المتنافسين توضيحًا.
اكتب مسودة إيضاح محايد وقائمة تحقق لتوزيعه بما يضمن تكافؤ المعلومات دون كشف السائل.
اطلب تفسيرًا معتمدًا ووافق بين الوثيقتين وراجع أثر التغيير على الموعد واحتفظ بالإشعار الموحّد.

ai-buy|CARE
Evaluate an AI supplier
A demo extracts 18 of 20 Arabic clauses correctly. Two errors change payment dates. No English sample was tested.
Design a repeatable acceptance test for both languages. Separate critical errors from accuracy and specify what evidence to retain.
90% accuracy on this sample masks two critical errors. Test unseen cases, define thresholds in advance and retain human review.
قيّم مورّدًا لحلول الذكاء الاصطناعي
استخرج العرض التجريبي ١٨ بندًا عربيًا من أصل ٢٠ بصورة صحيحة. غيّر الخطآن مواعيد الدفع. لم تُختبر عيّنة إنجليزية.
صمّم اختبار قبول قابلًا للتكرار باللغتين. افصل الأخطاء الحرجة عن الدقة وحدّد أدلة التحقق الواجب حفظها.
دقة العيّنة ٩٠٪ رغم وجود خطأين حرجين. اختبر حالات جديدة وحدّد الحدود مسبقًا وأبقِ المراجعة البشرية.

compare|RISE
Check the delivered cost
1,200 kits. A charges SAR 48 per kit plus SAR 7,200 per shipment. B charges SAR 52 delivered per kit.
Show the formula and total for each offer with one shipment, then two. Keep quantity fixed. Explain which cost changes and why.
A totals SAR 64,800 then SAR 72,000. B stays at SAR 62,400. The freight fee applies per shipment.
تحقّق من تكلفة التوريد
الكمية ١٬٢٠٠ طقم. عرض أ ٤٨ ريالًا للطقم و٧٬٢٠٠ ريال لكل شحنة. عرض ب ٥٢ ريالًا للطقم شاملة التوصيل.
اعرض معادلة كل عرض وإجماليه لشحنة واحدة ثم لشحنتين مع ثبات الكمية. فسّر أي تكلفة تغيّرت ولماذا.
إجمالي أ ٦٤٬٨٠٠ ثم ٧٢٬٠٠٠ ريال. يبقى إجمالي ب ٦٢٬٤٠٠ ريال. يُحتسب رسم الشحن لكل شحنة.

tco|RISE
Compare three-year ownership costs
A costs SAR 45,000 plus SAR 4,000 per year. B costs SAR 51,000 plus SAR 1,500 per year. Use three full years and no discounting.
Calculate each three-year total and the difference. Identify missing cost categories and test a two-year term.
A totals SAR 57,000 and B totals SAR 55,500. At two years A costs SAR 53,000 and B costs SAR 54,000. The time horizon matters.
قارن التكلفة الكلية للملكية
سعر أ ٤٥٬٠٠٠ ريال مع ٤٬٠٠٠ سنويًا. سعر ب ٥١٬٠٠٠ مع ١٬٥٠٠ سنويًا. المدة ثلاث سنوات كاملة دون خصم التدفقات.
احسب إجمالي ثلاث سنوات لكل عرض والفرق بينهما. حدّد التكاليف الناقصة واختبر مدة سنتين.
إجمالي أ ٥٧٬٠٠٠ وب ٥٥٬٥٠٠ ريال. لسنتين يبلغ أ ٥٣٬٠٠٠ وب ٥٤٬٠٠٠ ريال. تؤثّر مدة المقارنة في النتيجة.

compliance|RTF
Review bid compliance
The RFP requires 24 months of coverage. A offers 24 months for parts and 12 for labor. B says “standard warranty.”
Map each statement to the requirement. Distinguish confirmed coverage, possible exceptions and missing evidence. Do not reject a bidder.
The RFP must clarify whether coverage includes labor. A has a potential gap. B has not established a term.
راجع مطابقة العروض
المطلوب تغطية ٢٤ شهرًا. يعرض أ ٢٤ شهرًا للقطع و١٢ لأجور العمل. يذكر ب «الضمان المعتاد».
قابل كل عبارة بالشرط. ميّز بين المؤكّد والاستثناء المحتمل والدليل المفقود دون استبعاد أي متنافس.
يلزم توضيح شمول التغطية لأجور العمل. قد توجد فجوة لدى أ ولم يثبت ب مدة الضمان.

negotiation|CARE
Practice a negotiation
A fictional supplier has one truck available this week. The buyer needs 80 cartons now and 120 next month.
Play the supplier. Ask one question at a time. Make a conditional offer, then after my reply summarize exchanges and evidence still needed.
A useful trade could link a later shipment to a lower freight fee. No concession counts until both sides confirm it.
تدرّب على التفاوض
لدى مورّد افتراضي شاحنة واحدة هذا الأسبوع. يحتاج المشتري إلى ٨٠ صندوقًا الآن و١٢٠ الشهر المقبل.
تقمّص دور المورّد واطرح سؤالًا واحدًا في كل مرة. قدّم عرضًا مشروطًا ثم لخّص بعد ردّي التنازلات المتبادلة والأدلة المطلوبة.
قد يُربط تأخير شحنة بتخفيض رسم الشحن. لا يُعدّ أي تنازل متفقًا عليه حتى يؤكّده الطرفان.

discount|RISE
Check a volume discount
Need 900 units at SAR 20 each. A supplier offers SAR 18.50 on all units if 1,000 are ordered. The extra 100 have no planned use.
Compare total cash outlays and the additional stock. Draft a counterproposal that avoids surplus.
900 cost SAR 18,000. 1,000 cost SAR 18,500. The discount increases cash outlay by SAR 500 before holding costs.
اختبر خصم الكمية
الاحتياج ٩٠٠ وحدة بسعر ٢٠ ريالًا للوحدة. يعرض المورّد ١٨٫٥٠ ريالًا لكل وحدة عند طلب ١٬٠٠٠. لا استخدام مخطّطًا للفائض.
قارن إجمالي المدفوعات والمخزون الإضافي. اقترح عرضًا مضادًا يجنّبنا الفائض.
تكلف ٩٠٠ وحدة ١٨٬٠٠٠ ريال وتكلف ١٬٠٠٠ وحدة ١٨٬٥٠٠ ريال. يزيد الإنفاق ٥٠٠ ريال قبل تكلفة التخزين.

terms|TAG
Prepare a payment discussion
A supplier requests 40% upfront on a SAR 200,000 order. The original proposal required payment after delivery.
Quantify the advance. Draft three questions on milestones, safeguards and approval to limit exposure without committing funds.
The advance would be SAR 80,000. Ask what is delivered before release, what happens on delay and who must approve.
حضّر نقاشًا حول الدفعات
طلب المورّد دفعة مقدّمة ٤٠٪ من طلب بقيمة ٢٠٠٬٠٠٠ ريال. نصّ العرض الأصلي على الدفع بعد التسليم.
احسب المقدّم. صغ ثلاثة أسئلة عن مراحل الإنجاز والضمانات والموافقة للحدّ من المخاطر دون الالتزام بالدفع.
تبلغ الدفعة ٨٠٬٠٠٠ ريال. اسأل عمّا يُسلّم قبل الصرف وإجراءات التأخّر وصاحب صلاحية الاعتماد.

award|RISE
Challenge an award recommendation
“Choose A at SAR 48 per kit over B at SAR 52 delivered for 1,200 kits. Freight for A is pending. We expect a discount.”
Separate claims from evidence. Calculate the total freight at which the offers tie without a discount. Request missing records.
The tie is SAR 4,800 in freight. More than that reverses the price ranking. The discount is unconfirmed.
اختبر متانة توصية الترسية
«نوصي بأ بسعر ٤٨ ريالًا للطقم مقابل ب بسعر ٥٢ ريالًا شاملة التوصيل لكمية ١٬٢٠٠ طقم. شحن أ غير محدّد ونتوقّع خصمًا».
افصل الادعاءات عن الأدلة. احسب إجمالي الشحن الذي يتساوى عنده العرضان دون خصم. اطلب السجلات الناقصة.
يتساوى العرضان عند شحن بقيمة ٤٬٨٠٠ ريال. إذا زاد المبلغ انعكس الترتيب السعري. الخصم غير مؤكّد.

mobilize|TAG
Plan the first delivery
Launch is on day 14. Site passes take five full days after names are approved. Names were submitted on day 10 but remain unapproved.
Work backward from launch. Identify dependencies and draft an escalation to secure a feasible revised plan without bypassing access controls.
Even approval on day 10 would miss day 14. Ask for an authorized contingency and confirmation of actual dates.
خطّط للتسليم الأول
بدء التشغيل في اليوم ١٤. إصدار التصاريح يستغرق خمسة أيام كاملة بعد اعتماد الأسماء. رُفعت الأسماء في اليوم ١٠ ولم تُعتمد.
خطّط عكسيًا من تاريخ التشغيل. حدّد المتطلبات المترابطة وصغ طلب تصعيد لتعديل الخطة دون تجاوز ضوابط الدخول.
حتى لو اعتُمدت الأسماء في اليوم ١٠ فلن تجهز التصاريح بحلول اليوم ١٤. اطلب بديلًا معتمدًا وتأكيد المواعيد الفعلية.

renewal|RTF
Check a renewal window
The service term ends in 75 calendar days. The notice clause calls for 60 calendar days before expiry. The service method is missing.
Calculate the indicative time left, state counting assumptions and list facts counsel should verify before issuing a notice.
The nominal margin is 15 days. Confirm exact dates, effective receipt, service method and authority. Do not issue a notice.
تحقّق من مهلة التجديد
تنتهي الخدمة بعد ٧٥ يومًا تقويميًا. يشترط البند إشعارًا قبل الانتهاء بـ٦٠ يومًا تقويميًا. طريقة التبليغ غير مذكورة.
احسب المهلة التقريبية ووضّح افتراضات العدّ وما ينبغي للمختص القانوني التحقّق منه قبل الإشعار.
الهامش المبدئي ١٥ يومًا. تأكّد من التواريخ ونفاذ الاستلام وطريقة التبليغ والصلاحية. لا ترسل إشعارًا.

audit|RISE
Investigate a duplicate payment
One obligation of SAR 48,000. Both transfers of SAR 48,000 settled. A refund of SAR 30,000 cleared.
Reconcile the obligation, settled amount, excess, verified recovery and outstanding amount. Retest if the refund is only promised.
SAR 96,000 settled. SAR 48,000 excess. SAR 18,000 remains outstanding, or SAR 48,000 if only promised. Do not infer fraud.
افحص دفعة مكررة
التزام واحد بمبلغ ٤٨٬٠٠٠ ريال. نُفّذت حوالتان كلّ منهما ٤٨٬٠٠٠ ريال. ثبت استرداد ٣٠٬٠٠٠ ريال.
طابق الالتزام بالمبالغ المسدّدة والزائدة والمستردّة والمتبقية. أعد الحساب إذا كان الاسترداد مجرّد وعد.
سُدّد ٩٦٬٠٠٠ ريال. الزيادة ٤٨٬٠٠٠ ريال. المتبقي ١٨٬٠٠٠ ريال أو ٤٨٬٠٠٠ إن كان الاسترداد وعدًا فقط. لا تستنتج وجود احتيال.

kpi|RISE
Define an on-time acceptance KPI
Two lots were due by noon. Lot A had 90 units accepted at 11 am. Lot B had 10 units rejected at 10 am and accepted at 2 pm.
Define on-time acceptance by lot and by unit. Show numerators and denominators, treatment of rejections and the cutoff.
One of two lots met the cutoff, or 50%. 90 of 100 units met it, or 90%. Count acceptance time, not first arrival.
عرّف مؤشر القبول في الموعد
الموعد النهائي لدفعتين هو الظهر. قُبلت ٩٠ وحدة في الدفعة أ الساعة ١١ صباحًا. رُفضت ١٠ وحدات في ب الساعة ١٠ وقُبلت الساعة ٢ ظهرًا.
عرّف القبول في الموعد حسب الدفعة وحسب الوحدة. بيّن البسط والمقام ومعالجة المرفوضات ووقت الإقفال.
قُبلت دفعة من اثنتين في الموعد، أي ٥٠٪. وقُبلت ٩٠ وحدة من ١٠٠ في الموعد، أي ٩٠٪. العبرة بوقت القبول لا الوصول.

improve|BAB
Recover supplier performance
Last month 15 of 20 deliveries arrived on time. Next month the target is at least 90% across 20 deliveries. Delay causes are unverified.
Quantify the gap. Build a 30-day recovery plan with milestones, proposed owners, evidence and a retest. Do not assign blame.
The rate is 75%. At least 18 of 20 must be on time, three more than before. Request timestamps before assigning causes.
حسّن أداء المورّد
وصلت ١٥ شحنة من ٢٠ في الموعد الشهر الماضي. الهدف للشهر المقبل ٩٠٪ على الأقل من ٢٠ شحنة. أسباب التأخير غير مؤكّدة.
احسب الفجوة وضع خطة تصحيح لمدة ٣٠ يومًا تشمل مراحل ومسؤولين مقترحين وأدلة وإعادة فحص دون إلقاء اللوم.
النسبة ٧٥٪. يجب وصول ١٨ شحنة على الأقل في الموعد، بزيادة ثلاث شحنات. اطلب سجلات التوقيت قبل تحديد الأسباب.
"""

def jobs(ar=False):
    for i, block in enumerate(DATA.strip().split('\n\n')):
        row = block.splitlines()
        slug, frame = row[0].split('|')
        assert len(row) == 9 and frame in FRAMES
        yield (slug, frame, i // 3, *(row[5:] if ar else row[1:5]))


def render(ar: bool) -> str:
    t = lambda en, arabic: arabic if ar else en
    n = lambda i: str(i).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')) if ar else str(i)
    base = '/ar' if ar else ''
    options, filters, cards, frames = [], [], [], []
    limit = len(STAGES) * 3
    def field(name, label, values):
        items = ''.join(f'<option value="{key}">{esc(val)}</option>' for key, val in values)
        return f'<div><label for="ai-{name}">{label}</label><select id="ai-{name}">{items}</select></div>'
    for slug, frame, stage, label, case, action, check in jobs(ar):
        group = STAGES[stage][ar]
        if len(cards)%3 == 0:
            options.append(f'<optgroup label="{group}">')
            filters.append((stage,group))
        options.append(f'<option value="job-{slug}">{esc(label)}</option>')
        if len(cards)%3 == 2:
            options.append('</optgroup>')
        cards.append(f'''
          <article id="job-{slug}" class="ai-task" data-frame="{frame}" data-stage="{stage}">
            <div class="ai-brow"><span>{n(stage+1)} · {group}</span><bdi>{frame}</bdi></div>
            <h3>{esc(label)}</h3>
            <p class="ai-case">{esc(case)}</p>
            <p class="ai-action">{esc(action)}</p>
            <details><summary>{t('Check the result','راجع النتيجة')}</summary><p class="ai-check">{esc(check)}</p></details>
            <button type="button" class="sp-ghost ai-select" aria-label="{t('Use this task ·','اختر هذه المهمة ·')} {esc(label)}" hidden>{t('Use this task','اختر هذه المهمة')}
            <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 12H20 M13 5l7 7-7 7"/></svg></button>
          </article>''')
    assert len(cards)==limit
    for frame, row in FRAMES.items():
        frames.append(f'''<div id="frame-{frame.lower()}"><bdi>{frame}</bdi><div><strong>{row[ar]}</strong>
             <p class="sp-note">{row[2+ar]}</p></div></div>''')
    return f'''
      <div class="ai-skip sp-actions">
        <a href="#prompts">{t("Explore all 24 tasks","تصفّح المهام الـ٢٤")}</a>
        <a href="{base}/verify/">{t("Check a quote summary","راجع ملخّص العروض")}</a>
        <a href="#frameworks">{t("Five prompt frameworks","خمسة أطر لصياغة الأوامر")}</a>
        <a href="{base}/practice/">{t("ChatGPT and Copilot tutorials","تطبيقات عملية على ChatGPT وCopilot")}</a>
      </div>
      <noscript><p>{t("Enable JavaScript to customize a prompt. All exercises and answer checks are available below.","فعّل جافاسكربت لتخصيص الأمر. جميع التمارين وإجاباتها متاحة أدناه.")}</p></noscript>
      <section id="builder" class="ai-work" hidden aria-labelledby="ai-head">
        <div class="ai-editor">
          <h2 id="ai-head" tabindex="-1">{t("Build a prompt","صمّم أمرًا")}</h2>
          <p class="sp-note">{t("Try a fictional case, then compare the answer with the check below. No uploads or AI connection.","جرّب حالة افتراضية ثم قارن الإجابة بالمثال أدناه. لا رفع للملفات ولا اتصال بأدوات الذكاء الاصطناعي.")}</p>
          <div class="ai-fields">
            <div class="ai-full"><label for="ai-job">{t("What would you like to do?","ما المهمة التي تريد إنجازها؟")}</label>
            <select id="ai-job">{''.join(options)}</select></div>
            {field("tool",t("Assistant","المساعد"), [("chat","ChatGPT"),("office","Microsoft 365 Copilot")])}
            {field("input",t("Source","المصدر"), [("case",t("Practice case","حالة افتراضية")),("blank",t("Blank template","قالب فارغ"))])}
            <details class="ai-full" id="ai-more-settings"><summary>{t("Audience, format and language","الجمهور والمخرج ولغة الإجابة")}</summary>
            <div class="ai-fields">
            {field("audience",t("Audience","الجمهور"), [('buyer',t("Buyer","مسؤول المشتريات")),('manager',t("Team lead","قائد الفريق")),('board',t("Executive","الإدارة التنفيذية")),('audit',t("Auditor","المدقّق"))])}
            {field("format",t("Deliverable","المخرج"), [('table',t("Review table","جدول مراجعة")),('brief',t("Decision brief","موجز قرار")),('steps',t("Checklist","قائمة تحقّق")),('mail',t("Draft email","مسودة بريد"))])}
            <div class="ai-full">{field("language",t("Response language","لغة الإجابة"),[("ar","العربية"),("en","English"),("both","العربية + English")] if ar else [("en","English"),("ar","العربية"),("both","English + العربية")])}</div>
            </div></details>
          </div>
          <p class="ai-privacy">{t("Only copy fictional material into an approved tool. Keep real bids, names and internal documents private.","انسخ بيانات افتراضية فقط إلى أداة معتمدة. لا تشارك عروضًا حقيقية أو أسماء أو وثائق داخلية.")}</p>
        </div>
        <section class="ai-result" aria-labelledby="ai-output">
          <div>
            <div class="ai-row"><span class="sp-tag">{t("Your prompt","الأمر الجاهز")}</span><a href="#frameworks" id="ai-frame" dir="ltr"></a></div>
            <h3 id="ai-output"></h3>
            <p id="ai-text" tabindex="0" dir="auto"></p>
          </div>
          <div class="ai-result-actions">
            <div class="sp-actions">
              <button type="button" class="sp-btn" id="ai-copy">{t("Copy prompt","انسخ الأمر")}</button>
              <button type="button" class="sp-ghost" id="ai-export">{t("Download .txt","نزّل ملفًا نصيًا")}</button>
              <button type="button" class="sp-ghost" id="ai-save">{t("Save task","احفظ المهمة")}</button>
            </div>
            <p id="ai-hint" class="sp-note"></p>
          </div>
        </section>
      </section>
      <aside class="ai-key" hidden>
        <div><h3 id="ai-keytitle">{t("Check the answer","تحقّق من الإجابة")}</h3><p id="ai-answer"></p></div>
        <a id="ai-follow" href="{base}/practice/">{t("Practice the steps","جرّب الخطوات")}</a>
      </aside>
      <section id="prompts" aria-labelledby="ai-list-title">
        <h2 id="ai-list-title">{t("Find a procurement task","ابحث عن مهمة في المشتريات")}</h2>
        <div class="ai-filters" hidden>
          <div><label for="ai-search">{t("Search the examples","ابحث في الأمثلة")}</label>
            <input id="ai-search" type="search" placeholder="{t('Freight, KPI, warranty…','الشحن، الضمان، مؤشر الأداء…')}" autocomplete="off" maxlength="100"></div>
          {field("stage",t("Procurement stage","مرحلة الشراء"),[('all',t('All stages','كل المراحل'))]+filters)}
          <button type="button" class="sp-ghost" id="ai-reset">{t('Reset filters','مسح عوامل التصفية')}</button>
        </div>
        <p id="ai-count" class="sp-note" role="status">{n(limit)} {t("tasks","مهمة")}</p>
        <button id="ai-workbook" type="button" class="sp-ghost" hidden>{t("Download all 24 practice cases and checks (.csv)","نزّل الحالات الـ٢٤ مع إجاباتها المرجعية (CSV)")}</button>
        <div class="ai-list">{''.join(cards)}</div>
      </section>
      <section id="frameworks" class="sp-gap sp-card" aria-labelledby="ai-fw-title">
        <h2 id="ai-fw-title">{t("Why these prompts work","كيف نصوغ الأمر؟")}</h2>
        <p>{t("Each task uses one of five structures. Match the structure to the decision you need to make.","تستخدم كل مهمة إطارًا من خمسة أطر. اختر ما يناسب القرار الذي تريد اتخاذه.")}</p>
        <div class="ai-frames">{''.join(frames)}</div>
        <a href="#builder" class="ai-back" hidden>{t("Back to the prompt builder","العودة إلى تصميم الأمر")}</a>
      </section>
      <aside class="ai-skip sp-actions">
        <a href="{base}/practice/#clauses">{t("Try the bilingual clause challenge","جرّب مقارنة البنود باللغتين")}</a>
        <a href="{base}/audit/#payment">{t("Investigate a payment","افحص دفعة")}</a>
        <a href="{base}/learn/#prompts">{t("Six quick prompts","ستة أوامر سريعة")}</a>
      </aside>'''
