"""Small, testable examples tied to the actual service questions. No lead capture."""
from html import escape
import re

# Relative path, action, conclusion, explanation. Keep the figures aligned with
# each existing service question and keep the assumptions visible in both languages.
EXAMPLES={
 'advisory':(
    'allocation/',('Test a split order','اختبر توزيع طلب'),
    ('Two contracts can still share a single point of failure.','قد يتوقّف عقدان بسبب تعطّل مصدر واحد.'),
    ('If both suppliers draw from one plant, a plant outage can stop both. Check the origin first. Then test how many units the remaining source could deliver on time if the other stopped.',
     'إذا اعتمد المورّدان على مصنع واحد فقد يتوقّف توريدهما معًا عند تعطّله. تحقّق من المنشأ أولًا، ثم اختبر كم وحدة يمكن لأحدهما توريدها في الموعد إذا تعثّر الآخر.')),
 'services/consulting':(
    'brief/',('Prepare a sourcing brief','أعدّ موجز التوريد'),
    ('An 8% saving sets a limit on the cost of switching.','متى تستهلك تكلفة الانتقال كامل الوفر البالغ ٨٪؟'),
    ('For a comparable SAR 100,000 contract, the saving is SAR 8,000. A SAR 6,000 handover leaves SAR 2,000 before downtime. Check what runs in parallel during the three months and which service levels must still hold.',
     'إذا بلغت قيمة العقد ١٠٠٬٠٠٠ ريال على أساس موحّد، فالفرق ٨٬٠٠٠ ريال. إذا كلّف الانتقال ٦٬٠٠٠ ريال بقي ٢٬٠٠٠ ريال قبل احتساب التوقف. حدّد ما سيعمل بالتوازي خلال الأشهر الثلاثة، وما يجب الحفاظ عليه من مستويات الخدمة.')),
 'services/training':(
    'lab/#evaluation',('Try weighted scoring','جرّب التقييم بالأوزان'),
    ('Ask what earned the extra 30 points.','ما الدليل الذي يبرّر فرق الثلاثين نقطة؟'),
    ('Give each evaluator the same scoring guide and ask them to point to a passage in the offer. If the criterion carries 20% of the total, the gap moves the overall score by six points out of 100. Resolve the evidence gap before agreeing a score.',
     'اطلب من كل مقيّم تطبيق الدليل نفسه وتحديد النص الذي استند إليه في العرض. إذا كان وزن المعيار ٢٠٪ فأثر الاختلاف ست نقاط من مئة في النتيجة النهائية. راجع سبب الاختلاف في الأدلة قبل اعتماد الدرجة.')),
 'services/entrepreneurship':(
    'calculators/#carrying',('Estimate holding costs','قدّر تكلفة الاحتفاظ بالمخزون'),
    ('Price the remaining stock if sales are slow.','احسب تكلفة المخزون المتبقي عند تباطؤ المبيعات.'),
    ('On a SAR 20,000 order, a 10% discount saves SAR 2,000. Estimate storage, financing and the loss on stock you might have to clear. Compare those costs with the saving and ask for a smaller first delivery.',
     'لطلب قيمته ٢٠٬٠٠٠ ريال، يوفّر خصم ١٠٪ مبلغ ٢٬٠٠٠ ريال. قدّر التخزين والتمويل والخسارة المحتملة من تصفية المخزون. قارنها بالوفر واسأل عن إمكانية استلام دفعة أولى أصغر.')),
 'services/recruitment':(
    'staffing/',('Estimate staffing from workload','قدّر الاحتياج الوظيفي من حجم العمل'),
    ('Find the queue before defining a new role.','حدّد موضع التأخير قبل استحداث وظيفة.'),
    ('Take ten late orders. Separate time waiting for approval, supplier dispatch, receipt and inspection. If most days disappear at inspection, test inspection capacity first. A small sample identifies a question to investigate.',
     'اختر عشرة طلبات متأخرة. افصل مدة انتظار الموافقة والشحن والاستلام والفحص. إذا كان معظم التأخير في الفحص، فتحقّق من طاقة فريق الفحص أولًا. تساعدك العينة الصغيرة في تحديد ما يستحق البحث.')),
 'services/partnerships':(
    'workbooks/#savings',('Review the savings register','راجع سجل الوفورات'),
    ('Start by agreeing on the baseline.','ابدأ بالاتفاق على خط الأساس.'),
    ('Set one period, adjust for comparable volume and separate avoided increases from reductions in paid cost. In a first study, document the calculation and compare anonymized aggregates only after checking permissions.',
     'وحّد فترة القياس وعدّل الكميات لتصبح قابلة للمقارنة، وافصل الزيادة المتجنّبة عن الانخفاض الفعلي في المبالغ المدفوعة. في الدراسة الأولية، وثّق طريقة الحساب وقارن مجاميع مجهولة الهوية بعد التحقّق من الصلاحيات.')),
 'services/speaking':(
    'renewal-memo/',('Read the renewal example','اقرأ مثال التجديد'),
    ('Only 86 jobs closed on time and stayed closed.','أُغلقت ٨٦ مهمة في موعدها دون إعادة فتحها.'),
    ('Subtract the 12 reopened jobs from the 98 on-time closures. Keep both measures and define how long a repair must hold. Check the reason for each reopening and the effect on the customer before discussing renewal.',
     'اطرح المهام الـ١٢ التي أُعيد فتحها من الـ٩٨ التي أُغلقت في موعدها. احتفظ بالمؤشرين وحدّد المدة التي يجب أن يصمد فيها الإصلاح. راجع سبب كل إعادة فتح وأثره على المستفيد قبل مناقشة التجديد.')),
 'services/philanthropy':(
    'allocation/',('Test capacity and delivery dates','اختبر الطاقة المتاحة ومواعيد التوريد'),
    ('Count complete kits at each site by the first day.','احسب عدد الحقائب المكتملة في كل موقع قبل بدء الدراسة.'),
    ('Set the minimum quantity and deadline for each school. Check capacity before price. If a split is allowed, check that the same stock or vehicle has not been promised to two locations. The planner tests one order at a time.',
     'حدّد الحد الأدنى والموعد لكل مدرسة، وتحقّق من الطاقة المتاحة قبل مقارنة الأسعار. إذا جاز توزيع الطلب فتأكّد من عدم تخصيص المخزون أو المركبة نفسها لموقعين في الوقت نفسه. تختبر الأداة طلبًا واحدًا في كل مرة.')),
 'services/volunteering':(
    'toolkit/#compare',('Try the delivery example','جرّب مثال التوصيل'),
    ('Compare delivered totals at the same quantity.','قارن إجمالي التكلفة بعد التوصيل للكمية نفسها.'),
    ('For 100 units, SAR 12 delivered costs SAR 1,200. A price of SAR 10 plus SAR 150 per trip totals SAR 1,150 in one trip or SAR 1,300 in two. The number of trips changes the choice.',
     'ثمن ١٠٠ وحدة بسعر ١٢ ريالًا شامل التوصيل هو ١٬٢٠٠ ريال. بسعر ١٠ ريالات للوحدة و١٥٠ ريالًا للرحلة يصبح الإجمالي ١٬١٥٠ ريالًا برحلة واحدة أو ١٬٣٠٠ ريال برحلتين. يغيّر عدد الرحلات نتيجة المقارنة.'))
}

def add(s,slug,prefix,ar):
    if slug not in EXAMPLES:return s
    route,action,headline,detail=EXAMPLES[slug]
    label=('How to test this','كيف تختبر ذلك؟')[ar]
    piece=f'''<details class="sf-case"><summary>{label}</summary>
        <div><h3>{escape(headline[ar])}</h3><p>{escape(detail[ar])}</p>
        <a class="textlink" href="{prefix}{route}">{escape(action[ar])}</a></div></details>'''
    if slug=='advisory':
        pattern=r'(<a href="'+re.escape(prefix)+r'guides/supply-risk/"[^>]*>[^<]+</a></p>)(</section>)'
    else:
        pattern=r'(<div class="wrap range svc-detail"><article>.*?</p>)(\s*(?:<a [^>]*>.*?</a>)?</article>)'
    s,n=re.subn(pattern,lambda m:m[1]+piece+m[2],s,flags=re.S)
    if n!=1:raise ValueError('Service example placement '+slug+' '+str(n))
    return s.replace('</head>','<link rel="stylesheet" href="/assets/examples.css"></head>')
