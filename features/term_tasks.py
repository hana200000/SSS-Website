"""Pair each concept with an action available in both languages.

Key each mapping to the permanent term id AND its English heading. This
prevents a reordered export from silently pointing at a different activity.
"""
from html import escape, unescape
import re
import shutil
from pathlib import Path
from features import analysis_terms

TASKS = """Purchase requisition|templates/#pr|Open a requisition form|افتح نموذج طلب الشراء
Procurement plan|workbooks/#annual-plan|See a completed annual plan|اطّلع على مثال لخطة سنوية
Demand forecast|ai/#job-demand|Try the demand planning exercise|جرّب تمرين تخطيط الطلب
Spend analysis|spend/|Analyze a sample of purchases|حلّل عيّنة من المشتريات
Category strategy|workbooks/#category-plan|Build a category plan|أعدّ خطة لفئة مشتريات
Market research|workbooks/#market-intelligence|Document your market research|وثّق نتائج دراسة السوق
Make-or-buy analysis|calculators/#make-buy|Compare making and buying|قارن بين التنفيذ الداخلي والشراء
Lead time|desk/#reorder|See how lead time affects replenishment|اختبر أثر مهلة التوريد في نقطة إعادة الطلب
Safety stock|desk/#reorder|Test a different safety stock level|جرّب تغيير مخزون الأمان
Reorder point|desk/#reorder|Calculate the reorder point|احسب نقطة إعادة الطلب
Minimum order quantity|allocation/|Test supplier minimums on a split order|اختبر أثر الحد الأدنى لكل مورّد عند تقسيم الطلب
Unit of measure|desk/#packs|Convert packs to units|حوّل العبوات إلى وحدات
Request for information|workbooks/#rfi|See a completed RFI|اطّلع على مثال لطلب معلومات
Request for quotation|templates/#rfq|Open a quotation request|افتح نموذج طلب عرض سعر
Request for proposal|templates/#rfp|Open a request for proposal|افتح نموذج طلب تقديم عروض
Supplier prequalification|workbooks/#pqq|Review a qualification questionnaire|راجع استبيان التأهيل المسبق
Tender documents|workbooks/#rfp|See a worked example of a request for proposal|اطّلع على مثال لطلب تقديم عروض
Etimad platform|desk/#saudi|Find the official Etimad links|انتقل إلى روابط اعتماد الرسمية
Lot|workbooks/#sourcing-plan|Plan how to package the work|خطّط لتقسيم نطاق العمل إلى حزم
Bid clarification|ai/#job-clarify|Practice writing a clarification|تدرّب على صياغة استيضاح
Technical evaluation|workbooks/#technical|Score an offer against weighted criteria|قيّم عرضًا وفق معايير موزونة
Commercial evaluation|workbooks/#commercial|Compare commercial terms|قارن الشروط التجارية
Weighted score|calculators/#scoring|Change the weights and recalculate|عدّل الأوزان وأعد الحساب
Award recommendation|templates/#award|Document an award recommendation|وثّق توصية الترسية
Statement of work|templates/#scope|Draft the scope and acceptance tests|حدّد النطاق واختبارات القبول
Bill of quantities|workbooks/#rfq|Request comparable unit rates|اطلب أسعار وحدات قابلة للمقارنة
Framework agreement|workbooks/#contract-plan|Plan how to manage the agreement|أعدّ خطة لإدارة الاتفاقية
Purchase order|invoice/|Check an invoice against an order|طابق فاتورة مع أمر الشراء
Deliverable|audit/#check-B17|Trace a deliverable to acceptance evidence|راجع أدلة قبول المخرجات
Acceptance criteria|workbooks/#scope|Review a completed scope of work|راجع مثالًا لنطاق عمل مكتمل
Service level agreement|workbooks/#kpi|Define how to measure service|حدّد طريقة قياس مستوى الخدمة
Milestone|playbooks/#play-contract|Assign responsibility for contract dates|حدّد المسؤول عن متابعة مواعيد العقد
Change order|playbooks/#play-change|Assess a proposed contract change|قيّم تغييرًا مقترحًا على العقد
Fixed price|templates/#scope|Define the work covered by the price|حدّد الأعمال التي يشملها السعر
Unit rate|desk/#packs|Compare prices for different pack sizes|قارن الأسعار لأحجام عبوات مختلفة
Payment terms|calculators/#terms|Compare payment dates and discounts|قارن مواعيد السداد والخصومات
Supplier onboarding|workbooks/#due-diligence|Check supplier evidence before onboarding|راجع مستندات المورّد قبل تسجيله
Supplier master data|audit/#check-B08|Check for overlapping supplier records|تحقّق من تشابه بيانات المورّدين
Expediting|ai/#job-mobilize|Identify risks to the first delivery|حدّد ما قد يؤخّر أول تسليم
Goods receipt note|audit/#check-B16|Trace a receipt into inventory|تتبّع أثر الاستلام في المخزون
Three-way match|invoice/|Match an order, receipt and invoice|طابق أمر الشراء والاستلام والفاتورة
Supplier scorecard|toolkit/supplier-scorecard/|Test supplier performance|اختبر أداء المورّد
Key performance indicator|desk/#kpi|Choose and calculate an indicator|اختر مؤشرًا واحسبه
On-time, in-full delivery|desk/#otif|Calculate on-time, in-full delivery|احسب نسبة التسليم الكامل في الموعد
Nonconformance report|audit/#check-B18|Check the response to a delivery failure|راجع إجراء معالجة إخفاق في التوريد
Corrective action plan|templates/#performance|Assign actions for missed targets|أسند إجراءات معالجة الإخفاق في تحقيق المستهدفات
Risk register|workbooks/#risk-register|See an example risk register|اطّلع على مثال لسجل مخاطر
Contract closeout|audit/#check-B24|Check what remains after supplier exit|تحقّق مما يتبقى بعد انتهاء العلاقة مع المورّد
Total cost of ownership|calculators/#tco|Compare purchase and running costs over time|احسب تكاليف الشراء والتشغيل على مدى سنوات
Landed cost|calculators/#bids|Compare prices after adding freight|قارن الأسعار بعد إضافة تكلفة النقل
Cost baseline|templates/#savings|Check savings against a baseline|قارن الوفورات بخط الأساس
Realized savings|savings/|Reconcile savings with invoiced quantities|طابق الوفورات مع الكميات المفوترة
Cost avoidance|calculators/#savings|Separate savings from an avoided increase|افصل الوفورات عن الزيادة التي جرى تجنّبها
Should-cost estimate|calculators/#should-cost|Build a cost estimate|قدّر التكلفة من عناصرها
Value for money|decision/|Weigh cost, quality and risk|وازن بين التكلفة والجودة والمخاطر
Local content|calculators/#local-content|Estimate the documented local share|قدّر نسبة المحتوى المحلي الموثّق
Contract spend coverage|spend/|Calculate coverage with missing evidence|احسب التغطية عند نقص المستندات
Price variance|invoice/|Separate price and quantity differences|افصل فرق السعر عن فرق الكمية
Volume discount|ai/#job-discount|Test whether the discount justifies buying extra|اختبر ما إذا كان الخصم يبرّر شراء كمية إضافية
Benchmarking|insights/#viz-performance|Compare suppliers on two measures|قارن بين المورّدين وفق مؤشرين""".splitlines()


TASKS.extend(analysis_terms.rows())

def apply(root):
    if len(TASKS) != 72:
        raise ValueError('Expected 72 term activities')
    shutil.copyfile(Path(__file__).with_suffix('.css'), root/'assets/term-tasks.css')
    for prefix in ('/', '/ar/'):
        ar = prefix == '/ar/'
        f = root/prefix[1:]/'dictionary/index.html'
        seen = set()

        def attach(match):
            n = int(match[1])
            if not 1 <= n <= len(TASKS) or n in seen:
                raise ValueError('Unexpected term id '+str(n))
            seen.add(n)
            term, route, en, arabic = TASKS[n-1].split('|')
            block = match[0]
            rx = r'<bdi lang="en" dir="ltr">(.*?)</bdi>' if ar else r'<strong>(.*?)</strong>'
            if unescape(re.search(rx, block)[1]) != term:
                raise ValueError('Check task for '+term)
            action = f'<a class="term-task" href="{prefix}{route}">{escape(arabic if ar else en)}</a>'
            # Keep links outside paragraphs. The local index searches definitions and examples.
            return block.replace('</p></div></details>', '</p>'+action+'</div></details>')

        doc = re.sub(r'<details id="term-(\d+)" class="term5".*?</details>', attach,
                     analysis_terms.extend(f.read_text(encoding='utf8'),ar), flags=re.S)
        if len(seen) != len(TASKS) or doc.count('class="term-task"') != len(TASKS):
            raise ValueError('Dictionary rendering changed')
        doc = doc.replace('</head>', '<link rel="stylesheet" href="/assets/term-tasks.css"></head>', 1)
        f.write_text(doc, encoding='utf8', newline='\n')
