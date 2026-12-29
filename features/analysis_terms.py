"""Permanent dictionary entries 61–72, each tied to a bilingual worked example."""
from html import escape
import re
from methods_data import HUB,K,A,H,N,I

# stage, abbreviation, term, explanation, example, tool and action
TERMS=[
('plan','',('Kraljic matrix','مصفوفة كرالجيك'),
 ('A way to choose a sourcing approach by looking at the effect on the business and the difficulty of securing supply.','أسلوب لاختيار استراتيجية الشراء وفق أثر الفئة في الأعمال وصعوبة تأمين توريدها.'),
 ('A low-cost seal may be strategic if its absence stops production and no substitute arrives in time.','قد تكون حلقة إحكام منخفضة التكلفة استراتيجية إذا كان غيابها يوقف الإنتاج ولا يصل بديلها في الوقت المناسب.'),
 K,('Map six categories','صنّف ست فئات')),
('plan','',('Bottleneck item','صنف يمثّل عنق زجاجة'),
 ('A purchase with high supply risk but relatively limited business impact in the assessed situation.','صنف ترتفع مخاطر توريده بينما يبقى أثره في الأعمال محدودًا نسبيًا في الحالة محل التقييم.'),
 ('An old calibration kit is difficult to source, but the laboratory can reschedule the test for a week.','يصعب تأمين طقم معايرة قديم، لكن المختبر يستطيع تأجيل الاختبار أسبوعًا.'),
 K,('Change the supply risk score','عدّل تقييم مخاطر التوريد')),
('plan','ABC',('ABC inventory analysis','تحليل قيمة المخزون'),
 ('A classification that groups items by their contribution to total consumption value. A covers the largest share.','تصنيف يجمع الأصناف بحسب مساهمتها في إجمالي قيمة الاستهلاك. تشمل الفئة A الحصة الأكبر.'),
 ('Using 600 filters at SAR 120 each accounts for SAR 72,000 of consumption.','يمثّل استهلاك 600 مرشّح بسعر 120 ريالًا للوحدة ما قيمته 72 ألف ريال.'),
 A,('Rank items by value','رتّب الأصناف بالقيمة')),
('plan','XYZ',('XYZ demand analysis','تحليل تذبذب الطلب'),
 ('A way to group items by how much demand varies relative to its average. X is steadier than Z.','تصنيف للأصناف بحسب تفاوت الطلب قياسًا بمتوسطه. الطلب على أصناف X أكثر استقرارًا من أصناف Z.'),
 ('A stable monthly order of 20 hoses behaves differently from an occasional order for 120.','يختلف طلب 20 خرطومًا كل شهر عن طلب 120 خرطومًا دفعة واحدة على فترات متباعدة.'),
 A,('Test a demand spike','اختبر قفزة في الطلب')),
('plan','CV',('Coefficient of variation','معامل الاختلاف'),
 ('The standard deviation divided by the mean, often expressed as a percentage. It is undefined when the mean is zero.','الانحراف المعياري مقسومًا على المتوسط، ويُعبّر عنه غالبًا بنسبة مئوية. لا يُعرّف عندما يكون المتوسط صفرًا.'),
 ('A standard deviation of 15 units and a mean of 100 give 15%. Check whether a stockout distorted the history.','إذا كان الانحراف المعياري 15 وحدة والمتوسط 100 فالمعامل 15%. افحص أي نفاد سابق قد يشوّه البيانات.'),
 A,('Compare six periods','قارن ست فترات')),
('source','HHI',('Herfindahl–Hirschman index','مؤشر هيرفندال هيرشمان'),
 ('A concentration measure. In a buyer’s portfolio it is the sum of squared supplier shares in percentage points, with 10,000 for a single supplier.','مقياس للتركّز. في محفظة المشتري يُحسب بجمع مربعات حصص المورّدين المئوية، ويبلغ 10,000 عند الاعتماد على مورّد واحد.'),
 ('For a 60% and 40% split the index is 3,600 plus 1,600, or 5,200.','عند توزيع الإنفاق بنسبة 60% و40% يصبح المؤشر مجموع 3,600 و1,600 أي 5,200.'),
 H,('Calculate portfolio concentration','احسب تركّز المحفظة')),
('source','',('Common ownership','الملكية المشتركة'),
 ('Two suppliers may be controlled by the same parent. Consolidating their spend reveals a dependency that separate vendor codes can hide.','قد يخضع مورّدان لسيطرة الجهة المالكة نفسها. يكشف جمع إنفاقهما عن اعتماد قد تخفيه رموز المورّدين المنفصلة.'),
 ('Two companies receive 40% and 25% of orders by value. Their common owner accounts for 65%.','تحصل شركتان على 40% و25% من قيمة الطلبات. تبلغ حصة مالكهما المشترك 65%.'),
 H,('Compare suppliers and owners','قارن بين المورّدين والمُلّاك')),
('source','BATNA',('Best alternative to a negotiated agreement','أفضل بديل لاتفاق تفاوضي'),
 ('The best feasible course of action if the current negotiation ends without agreement.','أفضل مسار متاح للتنفيذ إذا انتهى التفاوض الحالي دون اتفاق.'),
 ('A second quote is useful only after capacity, transition costs and the required delivery date are checked.','يصبح العرض البديل عمليًا بعد فحص الطاقة وتكلفة الانتقال والقدرة على الالتزام بموعد التسليم.'),
 N,('Cost the alternative','احسب تكلفة البديل')),
('source','',('Reservation price','حدّ القبول السعري'),
 ('The price limit beyond which a party prefers its best alternative, assuming comparable terms.','حدّ السعر الذي يفضّل الطرف بعد تجاوزه اللجوء إلى أفضل بديل متاح عند تكافؤ الشروط.'),
 ('A buyer with a SAR 52,000 alternative and SAR 1,500 of proposed fees can pay at most SAR 50.50 each for 1,000 units.','إذا كانت تكلفة البديل 52 ألف ريال ورسوم العرض 1,500 ريال، فسقف الشراء لألف وحدة هو 50.50 ريال للوحدة.'),
 N,('Find the buyer’s ceiling','احسب سقف المشتري')),
('source','ZOPA',('Zone of possible agreement','نطاق الاتفاق الممكن'),
 ('The overlap between the terms each side could accept. Its size is uncertain when the other party’s limit is unknown.','منطقة التداخل بين الشروط التي يستطيع كل طرف قبولها. يظل اتساعها غير مؤكد عند غياب حدّ الطرف الآخر.'),
 ('With a buyer ceiling of SAR 50.50 and an assumed supplier minimum of SAR 49, the possible range spans SAR 1.50 per unit.','إذا كان سقف المشتري 50.50 ريال والحد الأدنى المفترض للمورّد 49 ريالًا، فاتساع النطاق المحتمل 1.50 ريال للوحدة.'),
 N,('Test the assumed minimum','اختبر الحد الأدنى المفترض')),
('contract','',('Price indexation','ربط السعر بالمؤشرات'),
 ('A contract mechanism that links part of a payment to movements in agreed reference indices.','آلية تعاقدية تربط جزءًا من الدفعة بالتغير في مؤشرات مرجعية متفق عليها.'),
 ('If steel represents half the price, a 12% increase in the steel index adds six percentage points before other changes.','إذا مثّل الفولاذ نصف السعر، أضاف ارتفاع مؤشره 12% ست نقاط مئوية قبل بقية التغيرات.'),
 I,('Build an index basket','كوّن سلة مؤشرات')),
('contract','',('Price adjustment cap','سقف تعديل السعر'),
 ('A contractual limit on a price movement for a specified basis and period. Check whether decreases follow the same rule.','حدّ تعاقدي لتغيّر السعر على أساس محدّد ولفترة معيّنة. تحقّق من قاعدة الانخفاض أيضًا.'),
 ('A one-period 8% cap limits a SAR 1 million base payment to SAR 1.08 million when the basket rises by 24%.','عندما ترتفع السلة 24%، يحصر سقف الزيادة البالغ 8% دفعة المليون في 1.08 مليون ريال خلال فترة واحدة.'),
 I,('Check a capped increase','تحقّق من الزيادة بعد تطبيق السقف'))]

def rows():
    return ['|'.join([title[0],HUB+'/'+tool+'/',*action]) for _,_,title,_,_,tool,action in TERMS]

def extend(doc,ar):
    before='٦٠ مصطلحًا' if ar else '60 procurement terms'
    after='٧٢ مصطلحًا' if ar else '72 procurement terms'
    assert before in doc and len(TERMS)==12
    doc=doc.replace(before,after)
    last=re.search(r'<details id="term-60" class="term5".*?</details>',doc,re.S)
    icon=re.search(r'<svg .*?</svg>',last[0],re.S)[0]
    suffix=''
    other='lang="en" dir="ltr"' if ar else 'lang="ar" dir="rtl"'
    ex='مثال' if ar else 'Example'
    for j,(stage,abbr,title,desc,example,_,_) in enumerate(TERMS,61):
        short=f' <bdi class="term-ab" dir="ltr" lang="en">{abbr}</bdi>' if abbr else ''
        suffix+=f'''<details id="term-{j}" class="term5" data-stage="{stage}"><summary><span><strong>{escape(title[ar])}</strong>{short}
        <bdi {other}>{escape(title[not ar])}</bdi></span>{icon}</summary><div><p>{escape(desc[ar])}</p><p><b>{ex}</b> · {escape(example[ar])}</p></div></details>'''
    return doc[:last.end()]+suffix+doc[last.end():]
