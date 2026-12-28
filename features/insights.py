"""Bilingual, static, accessible exhibits. One data source feeds chart, table and CSV."""
from html import escape
from math import cos, sin, pi

INK, SEA, OCHRE, MIST, BLUE = '#092957', '#006863', '#984615', '#d7e9e7', '#225794'


def rect(x, y, w, h, color=SEA, r=3):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r}" fill="{color}"/>'


def dot(x, y, r=5, color=SEA):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{color}"/>'


def line(x, y, x2, y2, c=MIST, w=2):
    return f'<path d="M{x:g} {y:g}L{x2:g} {y2:g}" stroke="{c}" stroke-width="{w}"/>'


def label(x, y, s, size=18, color=INK):
    rtl = 'rtl' if any('\u0600' <= i < '\u0700' for i in str(s)) else 'ltr'
    return (f'<text x="{x:g}" y="{y:g}" text-anchor="middle" direction="{rtl}" fill="{color}" '
            f'font-size="{size}" font-weight="700">{escape(str(s))}</text>')


def svg(content, height=240):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 {height}" '
            f'aria-hidden="true" focusable="false">{content}</svg>')


def exhibits(ar):
    def t(en, arabic):
        return arabic if ar else en

    # Currency columns contain whole SAR. The compact labels state their unit separately.
    supplier = t('Supplier', 'المورّد')
    amount = t('Spend (SAR)', 'الإنفاق (ريال)')
    days = t('Working days', 'أيام العمل')
    names = list('ABCDE')
    spend = [410000, 280000, 160000, 100000, 50000]
    p = ''
    for i, (name, value) in enumerate(zip(names, spend)):
        y = 12+i*46
        p += label(16, y+20, name) + rect(42, y, value/1500, 27, SEA if not i else BLUE)
        p += label(78+value/1500, y+20, value//1000)
    yield ('spend', t('Which supplier receives the largest share of spend?', 'أيّ المورّدين يحصل على أكبر حصة من الإنفاق؟'),
           t('Ranked bars', 'أشرطة مرتّبة'), t('Spend by supplier · SAR thousands', 'الإنفاق حسب المورّد بآلاف الريالات'),
           svg(p), [[supplier, amount]] + list(zip(names, spend)),
           t('A accounts for 41% of spend', 'حصة المورّد A من الإنفاق 41٪'),
           t('Compare bar lengths from zero. A receives SAR 410,000 of SAR 1 million. Check whether those orders include one-time purchases before consolidating volume.',
             'قارن أطوال الأشرطة من الصفر. من أصل مليون ريال حصل المورّد A على 410 آلاف. تحقّق من المشتريات غير المتكررة قبل تجميع الطلبات.'),
           t('Sort spend from largest to smallest. Create a bar chart with A at the top.',
             'رتّب الإنفاق تنازليًا وارسم أشرطة أفقية يظهر فيها المورّد A في الأعلى.'),
           t('Sum spend by supplier and sort the bars by the total. Use one reporting currency.',
             'اجمع الإنفاق لكل مورّد ورتّب الأشرطة بحسب الإجمالي. وحّد عملة التقرير.'))

    months = [1, 2, 3, 4, 5, 6]
    cycle = [9, 8, 8, 6, 7, 5]
    p = ''.join(label(21, 194-i*16, i, 16) + line(44, 188-i*16, 385, 188-i*16) for i in range(0,11,2))
    for i, v in enumerate(cycle):
        x, y = 59+62*i, 188-v*16
        if i:
            p += line(x-62, 188-cycle[i-1]*16, x, y, SEA, 4)
        p += dot(x, y, 6) + label(x, y-14, v) + label(x, 217, months[i], 17, BLUE)
    yield ('cycle', t('Is cycle time falling?', 'هل تتناقص مدة الشراء؟'),
           t('Line chart', 'مخطط خطي'), t('Median working days · Months 1 to 6', 'وسيط أيام العمل من الشهر 1 إلى 6'),
           svg(p), [[t('Month', 'الشهر'), t('Median working days', 'وسيط أيام العمل')]] + list(zip(months, cycle)),
           t('Four days faster by month six', 'تراجعت المدة أربعة أيام بحلول الشهر السادس'),
           t('The median from approved request to order fell from nine days to five. It rose in month five. Review the mix of requests before attributing the change to a new policy.',
             'انخفض وسيط المدة بين اعتماد الطلب وإصدار أمر الشراء من تسعة أيام إلى خمسة. وارتفع في الشهر الخامس. راجع أنواع الطلبات قبل ربط التغيّر بسياسة جديدة.'),
           t('Sort by month, then plot the monthly medians as a line. Keep gaps for missing months.',
             'رتّب الأشهر ثم ارسم خطًا لقيم الوسيط الشهرية. اترك فجوة لكل شهر لا تتوفر بياناته.'),
           t('Use the month as the axis. With raw orders, calculate the median within each month.',
             'اجعل الشهر محورًا زمنيًا. عند استخدام بيانات الأوامر الأصلية احسب الوسيط لكل شهر على حدة.'))

    stages = t(['Scope','Tender','Review','Award'], ['النطاق','الطرح','التقييم','الترسية'])
    waits = [3, 6, 9, 2]
    p = ''
    running = 0
    for i, (stage, wait) in enumerate(zip(stages, waits)):
        y = 14+i*45
        x = 93+running*14
        p += label(43, y+22, stage, 16) + line(93, y+15, 373, y+15)
        p += rect(x, y, wait*14, 30, OCHRE if wait == max(waits) else SEA) + label(x+wait*7, y+21, wait, 17, 'white')
        running += wait
    for n in range(0,21,5):
        p += label(93+14*n, 221, n, 16)
    yield ('stages', t('Where does a tender take longest?', 'أي مراحل المنافسة أطول؟'),
           t('Stage timeline', 'تسلسل المراحل'), t('One tender · Elapsed working days', 'منافسة واحدة بأيام العمل المنقضية'),
           svg(p), [[t('Stage', 'المرحلة'), days]] + list(zip(stages, waits)),
           t('Review took 9 of 20 days', 'استغرق التقييم 9 أيام من أصل 20'),
           t('The bars follow one tender in sequence. Separate time spent waiting from time spent evaluating. Check agreed deadlines before calling this a delay.',
             'تتبع الأشرطة مراحل منافسة واحدة بالتسلسل. افصل وقت الانتظار عن وقت التقييم وراجع المواعيد المتفق عليها قبل اعتبار المدة تأخيرًا.'),
           t('Stack a hidden start offset and a visible duration for each stage. Use working days throughout.',
             'استخدم شريطًا مكدسًا لكل مرحلة. أخفِ الجزء الذي يمثّل وقت البدء وأظهر المدة. التزم بأيام العمل.'),
           t('Sort stages by their sequence number. Keep the same request ID when comparing start and finish.',
             'رتّب المراحل بحسب تسلسلها. استخدم معرّف الطلب نفسه عند مقارنة البدء بالانتهاء.'))

    shares = [round(100*sum(spend[:i+1])/sum(spend)) for i in range(len(spend))]
    p = line(20,196,382,196)+line(20,60,382,60)
    for i, (v, share) in enumerate(zip(spend, shares)):
        x = 49+75*i
        p += rect(x-24, 196-v/5000, 48, v/5000, BLUE)
        p += label(x, 190-v/5000, v//1000, 16, BLUE) + label(x, 223, names[i])
    for i, share in enumerate(shares):
        x, y = 49+75*i, 196-share*1.70
        if i:
            p += line(x-75, 196-shares[i-1]*1.70, x, y, SEA, 3)
        p += dot(x, y) + label(x if i else x-2, y-11 if i else y+24, f'{share}%', 16, SEA if i else 'white')
    yield ('pareto', t('How concentrated is spend?', 'ما مدى تركّز الإنفاق؟'),
           t('Pareto chart', 'مخطط باريتو'), t('Bars in SAR thousands · Line shows cumulative share', 'الأعمدة بآلاف الريالات والخط للنسبة التراكمية'),
           svg(p), [[supplier, amount, t('Cumulative %', 'التراكمي ٪')]] + list(zip(names, spend, shares)),
           t('Three suppliers cover 85%', 'حصة ثلاثة مورّدين 85٪'),
           t('Follow the line from left to right until it passes 80%. The top two reach 69%. Check substitutability and capacity before treating concentration as a problem.',
             'تتبّع الخط من اليسار حتى يتجاوز 80٪. تبلغ حصة أول مورّدين 69٪. تحقّق من البدائل والقدرة الاستيعابية قبل اعتبار التركّز مشكلة.'),
           t('Plot spend as columns. Add the running percentage as a line on a second axis from 0 to 100%.',
             'اعرض الإنفاق بأعمدة وأضف النسبة التراكمية خطًا على محور ثانٍ من 0 إلى 100٪.'),
           t('Recalculate the running share after filters. Keep the supplier order identical in both series.',
             'أعد حساب النسبة التراكمية بعد التصفية. حافظ على ترتيب المورّدين نفسه في السلسلتين.'))

    covered, eligible, target = 720000, 900000, 85
    actual = round(100*covered/eligible)
    p = label(200, 75, f'{actual}%', 50, INK)
    p += rect(20, 110, 360, 36, MIST) + rect(20, 110, 3.6*actual, 36)
    p += line(20+3.6*target,94,20+3.6*target,166,OCHRE,5)
    p += label(36, 172, '0%', 16) + label(370, 172, '100%', 16)
    p += label(285, 202, t('Target 85%', 'المستهدف 85٪'), 18, OCHRE)
    yield ('coverage', t('How much spend is under contract?', 'كم يغطي التعاقد من الإنفاق؟'),
           t('Target marker', 'شريط مع مؤشر للهدف'), t('Contract coverage · Eligible spend only', 'التغطية التعاقدية للإنفاق المؤهل فقط'),
           svg(p), [[t('Covered SAR','المغطى بالريال'),t('Eligible SAR','المؤهل بالريال'),t('Target %','الهدف ٪')],[covered,eligible,target]],
           t('Five percentage points short', 'خمس نقاط مئوية دون الهدف'),
           t('SAR 720,000 divided by SAR 900,000 gives 80%. At the same total spend, another SAR 45,000 under contract would reach the 85% target.',
             'بقسمة 720 ألف ريال على 900 ألف نحصل على 80٪. إذا بقي إجمالي الإنفاق ثابتًا، فستحتاج إلى تغطية 45 ألف ريال إضافية للوصول إلى 85٪.'),
           t('Divide covered spend by eligible spend. Flag a zero denominator for review and format the result as a percentage.',
             'اقسم الإنفاق المغطّى على المؤهل. إن كان المقام صفرًا فأحِل القيمة للمراجعة واعرض النتائج الصالحة كنسبة مئوية.'),
           t('Divide the two totals after filtering. Avoid averaging percentages across business units.',
             'اقسم الإجماليين بعد التصفية وتجنّب حساب متوسط نسب وحدات الأعمال.'))

    risks = [ ['A',3,3], ['B',1,3], ['C',2,2], ['D',3,1] ]
    p = ''
    for x in range(1,4):
        for y in range(1,4):
            p += rect(54+x*72, 144-(y-1)*56, 68,52, '#fbd6be' if x*y>4 else '#e5f2ee' if x*y<4 else '#faebc9')
        p += label(160+(x-1)*72, 215, x, 16) + label(108, 176-(x-1)*56, x, 16)
    for r, x, y in risks:
        p += label(160+(x-1)*72, 178-(y-1)*56, r, 20)
    p += label(48,119,t('Impact','الأثر'),17)+label(232,236,t('Likelihood','الاحتمال'),16)
    yield ('risk', t('Which category needs a risk review?', 'أيّ فئة تتطلّب مراجعة المخاطر؟'),
           t('Risk matrix', 'مصفوفة المخاطر'), t('Category codes · 1 low to 3 high', 'رموز الفئات من 1 منخفض إلى 3 مرتفع'),
           svg(p), [[t('Category','الفئة'), t('Likelihood','الاحتمال'), t('Impact','الأثر')]] + risks,
           t('Review category A first', 'ابدأ بمراجعة الفئة A'),
           t('A combines high likelihood with high impact. B also has high impact. Discuss it with the risk owner even if it is unlikely. These ratings are judgments.',
             'تجتمع في A احتمالية مرتفعة وأثر كبير. أثر B كبير أيضًا، فناقشها مع مسؤول المخاطر حتى مع انخفاض احتمالها. التقديرات اجتهادية.'),
           t('Lay out a 3 by 3 grid and place each category at its likelihood and impact coordinates.',
             'أنشئ شبكة من ثلاثة صفوف وثلاثة أعمدة وضع كل فئة بحسب الاحتمال والأثر.'),
           t('Use impact for rows and likelihood for columns. Let readers drill into the underlying categories.',
             'ضع الأثر في الصفوف والاحتمال في الأعمدة وأتح للمستخدم الاطلاع على الفئات وراء كل خلية.'))

    effects = t(['Plan','Price','Mix','Fees','Actual'],['الخطة','السعر','المزيج','الرسوم','الفعلي'])
    moves = [120000,20000,-30000,-10000]
    moves.append(sum(moves))
    running, p = 0, line(15,199,385,199)
    for i, v in enumerate(moves):
        x = 48+76*i
        total = i in (0,4)
        start = 0 if total else running
        running = start + v
        y = 199-max(start,running)/900
        if i:
            p += line(x-50,199-(start if not total else v)/900,x-26,199-(start if not total else v)/900,INK,1)
        p += rect(x-26,y,52,abs(v)/900, BLUE if total else SEA if v>0 else OCHRE)
        p += label(x, y-10, str(v//1000) if total else f'{v//1000:+}',17) + label(x,225,effects[i],16)
    yield ('savings', t('Why did savings miss the plan?', 'لماذا انخفض الوفر عن المخطط؟'),
           t('Waterfall chart', 'مخطط الشلال'), t('Savings bridge · SAR thousands', 'تغيّر الوفر بآلاف الريالات'),
           svg(p), [[t('Item','البند'),t('SAR','ريال')]] + list(zip(effects,moves)),
           t('SAR 20,000 below plan', 'الوفر أقل من المخطط بـ20 ألف ريال'),
           t('Better prices added SAR 20,000. Changes in the purchase mix and fees reduced savings by SAR 40,000. Reconcile the actual total separately to invoices.',
             'أضاف تحسّن الأسعار 20 ألف ريال. وخفّض تغيّر مزيج المشتريات والرسوم الوفر بمقدار 40 ألفًا. طابق الإجمالي الفعلي مع الفواتير بشكل مستقل.'),
           t('Mark the first and last columns as totals. Keep each intermediate change signed.',
             'حدّد العمودين الأول والأخير كإجماليين واحتفظ بإشارة كل تغيّر موجب أو سالب.'),
           t('Use plan and signed changes to build the bridge. Exclude the actual row from their sum.',
             'ابنِ المخطط من الخطة والتغيّرات بإشاراتها. استبعد صف الفعلي من المجموع.'))

    performance = [['A',96,81], ['B',87,94], ['C',90,90]]
    p = ''
    for i,(name,delivery,quality) in enumerate(performance):
        y = 10+i*69
        p += label(17,y+33,name)
        for j,value in enumerate([delivery,quality]):
            p += rect(43,y+26*j,value*2.97,22, SEA if not j else BLUE)
            p += label(67+value*2.97,y+17+26*j,f'{value}%',16)
    p += label(56,229,'0%',16)+label(334,229,'100%',16)
    yield ('performance', t('How do suppliers compare?', 'كيف يختلف أداء المورّدين؟'),
           t('Grouped bars', 'أشرطة مجمّعة'), t('Upper bar · On time. Lower bar · Accepted first time.', 'الشريط العلوي للتسليم في الموعد والسفلي للقبول من أول مرة'),
           svg(p), [[supplier,t('On time %','في الموعد ٪'),t('Accepted first time %','القبول من أول مرة ٪')]]+performance,
           t('A leads on timing, B on quality', 'يتفوّق A في الالتزام بالمواعيد وB في الجودة'),
           t('Each supplier made 100 deliveries. Compare the two measures separately. Agree on thresholds before considering any combined score.',
             'لكل مورّد 100 عملية تسليم. قارن المؤشّرين على حدة واتفق على الحدود المطلوبة قبل النظر في أيّ تقييم موحّد.'),
           t('Use clustered bars and the same 0 to 100 scale for each measure.',
             'اجمع الشريطين لكل مورّد على مقياس واحد من 0 إلى 100.'),
           t('Place both rates beside each supplier. Include the delivery count when sample sizes differ.',
             'اعرض النسبتين بجوار كل مورّد. أضف عدد عمليات التسليم إذا اختلفت أحجام العيّنات.'))


def posters(ar):
    def t(en, arabic):
        return arabic if ar else en

    # Each numbered point or segment is tied to the accompanying text.
    def badge(x, y, n, c=SEA):
        return dot(x, y, 16, c)+label(x, y+6, n, 17, 'white')

    def order(n, count):
        return count-1-n if ar else n

    def ring(count):
        p = '<circle cx="200" cy="96" r="74" stroke="#8dbdb4" stroke-width="3" fill="none"/>'
        for i in range(count):
            a = i*2*pi/count * (-1 if ar else 1)
            p += badge(200+74*sin(a),96-74*cos(a), i+1, BLUE if i%2 else SEA)
        names=t(['Need','Market','Rules','Invite','Evaluate','Negotiate','Award','Receipt'],
                ['الحاجة','السوق','القواعد','الدعوة','التقييم','التفاوض','الترسية','الاستلام'])
        for i,name in enumerate(names):
            # Keep labels outside the cycle so even long Arabic labels fit.
            side=1 if (i<=3) != ar else -1
            p += label(200+side*(99 if i%4==0 else 132),[28,53,102,153,176,153,102,53][i],name,16)
        return p+label(200,106,count,34)

    yield ('cycle','learn/#lifecycle',t('From need to receipt','من تحديد الحاجة إلى الاستلام'),ring(8),
           t('Each step should leave a record the next person can use.', 'في كل مرحلة احتفظ بسجل يسهّل عمل الفريق في المرحلة التالية.'),
           t(['Define the need and acceptance test.','Check the market.','Agree on evaluation rules.','Invite offers.','Evaluate the evidence.','Record negotiated changes.','Confirm the award and mobilize.','Verify receipt and review performance.'],
             ['حدّد الحاجة ومعيار القبول.','ادرس السوق.','اتفق على قواعد التقييم.','ادعُ المورّدين لتقديم العروض.','قيّم الأدلة.','وثّق التغيّرات بعد التفاوض.','أكّد الترسية وابدأ التنفيذ.','تحقّق من الاستلام وراجع الأداء.']),
           t('Explore all eight stages','استكشف المراحل الثماني'))

    p = line(50,91,350,91,SEA,3)
    for n, framework in enumerate(['RTF','TAG','BAB','CARE','RISE']):
        x, y = 50+75*order(n,5), 91
        p += line(x,y,x, y+(25 if n%2 else -25),INK,2)
        p += badge(x,y,n+1,BLUE if n%2 else SEA)+label(x,y+(46 if n%2 else -32),framework,18)
    yield ('prompts','ai/#builder',t('Five ways to brief AI','خمس طرق لصياغة طلبك للذكاء الاصطناعي'),p,
           t('Choose the structure that matches the task.', 'اختر الإطار الذي يناسب مهمتك.'),
           t(['RTF. Set the role, task and format for a brief.', 'TAG. Specify the task, action and goal for a follow-up.', 'BAB. Connect the current and desired states with a plan.', 'CARE. Set context, action and result. Give an example.', 'RISE. Define the role, input, steps and outcome for a review.'],
             ['RTF. حدّد الدور والمهمة وشكل الملخص.', 'TAG. اذكر المهمة والإجراء والهدف عند المتابعة.', 'BAB. صِف الوضع الحالي والمطلوب وخطوات الانتقال بينهما.', 'CARE. حدّد السياق والإجراء والنتيجة وقدّم مثالًا.', 'RISE. عرّف الدور والمدخلات والخطوات والنتيجة المطلوبة للمراجعة.']),
           t('Build a prompt','صُغ طلبك'))

    p = ''
    for i, name in enumerate(t(['Output','Test','Proof'],['الناتج','الاختبار','الدليل'])):
        x = order(i,3)*122+78
        p += rect(x-52,26,104,134,'#fff',12)+badge(x,55,i+1)
        p += label(x,104,name)+line(x-33,127,x+33,127)+line(x-33,137,x+15,137)
    yield ('scope','workbooks/#scope',t('A scope you can test','نطاق عمل قابل للتحقق'),p,
           t('Replace “good service” with a test someone can repeat.', 'استبدل عبارة «خدمة جيدة» بمعيار يمكن التحقق منه.'),
           t(['Output. Deliver 40 serialized pumps to two named sites.', 'Test. Check each serial number and run the agreed commissioning test.', 'Proof. Retain the signed site list and results. Assign any gaps for correction.'],
             ['الناتج. تسليم 40 مضخة بأرقام تسلسلية إلى موقعين محدّدين.', 'الاختبار. مطابقة كل رقم تسلسلي وإجراء اختبار التشغيل المتفق عليه.', 'الدليل. حفظ قائمة الموقع الموقّعة ونتائج الاختبار وتحديد مسؤول لمعالجة أي نقص.']),
           t('Open the scope workbook','افتح نموذج نطاق العمل'))

    p = ''.join(rect(165,24+i*30,180-i*17,22,SEA if i%2 else BLUE)+label(100,41+i*30,n,17)
                for i,n in enumerate(t(['Brief','Scope','Response','Scoring','Terms'],['الملخص','النطاق','الرد','التقييم','الشروط'])))
    yield ('rfp','templates/#rfp',t('An RFP in five parts','طلب تقديم العروض في خمسة أجزاء'),p,
           t('Read it once as a bidder and once as an evaluator.', 'اقرأ الوثيقة مرة بعين مقدّم العرض ومرة بعين المقيّم.'),
           t(['Describe the outcome and constraints.', 'Define deliverables and acceptance.', 'Give all bidders the same pricing structure.', 'Explain which evidence earns credit.', 'Specify dates, responsibilities and commercial terms.'],
             ['اشرح النتيجة المطلوبة والقيود.', 'حدّد المخرجات ومعايير القبول.', 'قدّم هيكل تسعير موحّدًا لجميع المتنافسين.', 'وضّح الأدلة التي تُمنح على أساسها الدرجات.', 'حدّد المواعيد والمسؤوليات والشروط التجارية.']),
           t('Find the RFP template','افتح نموذج طلب تقديم العروض'))

    p = ''
    dimensions=t(['Sourcing','Category','Suppliers','Controls','Digital','Talent','Sustain','Risk'],
                 ['التوريد','الفئة','المورّدون','الضوابط','التقنية','الكفاءات','الاستدامة','المخاطر'])
    for i,dimension in enumerate(dimensions):
        x,y = 59+order(i%4,4)*94,41+(i//4)*87
        p += rect(x-44,y-27,88,77,'white',10)+badge(x,y,i+1,SEA if i%2 else INK)+label(x,y+39,dimension,16)
    yield ('maturity','roadmap/#assessment',t('Eight dimensions of maturity','ثمانية أبعاد لنضج المشتريات'),p,
           t('For each area, choose one record that supports your judgment.', 'اختر لكل بُعد سجلًا يؤيد تقديرك.'),
           t(['Strategic sourcing · sourcing plan','Category management · market review','Supplier relationships · supplier actions','Process compliance · approval trail','Digital capability · system logs','Talent · skill demonstrations','Sustainability · verified outcomes','Risk · tested fallback plan'],
             ['التوريد الاستراتيجي · خطة التوريد','إدارة الفئات · مراجعة السوق','علاقات المورّدين · إجراءات التحسين','الالتزام بالإجراءات · سجل الموافقات','القدرات الرقمية · سجلات الأنظمة','الكفاءات · نماذج العمل','الاستدامة · نتائج موثقة','المخاطر · خطة بديلة مجرّبة']),
           t('Plan a 90-day improvement','ضع خطة تحسين لمدة 90 يومًا'))

    p = rect(32,79,210,36,SEA)+rect(242,79,126,36,BLUE)
    p += label(200,46,t('Excess · SAR 48,000','المبلغ الزائد 48,000 ريال'),22)
    p += label(137,103,'62.5%',20,'white')+label(305,103,'37.5%',20,'white')
    p += label(137,146,t('Recovered','مستردّ'),17)+label(305,146,t('Open','قيد المتابعة'),17)
    yield ('duplicate','audit/#payment',t('One obligation, two payments?','التزام واحد ودفعتان؟'),p,
           t('Training example. Trace both entries to settlement.', 'مثال تدريبي. تتبّع القيدين حتى التسوية.'),
           t(['Establish the amount due. Here it is SAR 48,000.','If both SAR 48,000 payments settled, the excess is SAR 48,000. Check reversals.','Only a confirmed SAR 30,000 recovery leaves SAR 18,000 open. A promise is insufficient.','Assign recovery and control retesting separately.'],
             ['حدّد المستحق. في المثال 48 ألف ريال.','إذا سُوّيت دفعتان بقيمة 48 ألفًا لكل منهما فالزيادة 48 ألف ريال. تحقّق من القيود العكسية.','بعد التأكّد من استرداد 30 ألفًا يتبقّى 18 ألفًا. الوعد بالسداد وحده لا يكفي.','حدّد مسؤولية الاسترداد وإعادة اختبار الضوابط كلًّا على حدة.']),
           t('Investigate the payment','حقّق في الدفعة'))

    p = ''
    for i, task in enumerate(t(['Streamline','Negotiate','Protect','Partner'],['بسّط','فاوض','أمّن البديل','تعاون'])):
        x, y = 100+(i%2)*146, 84-(i//2)*70
        p += rect(x,y,140,64,[INK,SEA,BLUE,OCHRE][i],6)+label(x+70,y+38,task,17,'white')
    p += label(48,81,t('Risk ↑','الخطر ↑'),17)+label(240,177,t('Value increases →','تزداد القيمة ←'),17)
    if ar:
        p = p.replace('تزداد القيمة ←','القيمة أعلى يمينًا')
    yield ('suppliers','workbooks/#scorecard',t('Match the supplier strategy to risk','استراتيجية التعامل مع المورّد حسب المخاطر'),p,
           t('Use value and supply risk to choose a starting point.', 'ابدأ بقيمة التوريد ومستوى مخاطر الانقطاع.'),
           t(['Low risk, low value. Simplify repeat orders.', 'Low risk, high value. Test competition and negotiate.', 'High risk, low value. Qualify an alternate source.', 'High risk, high value. Plan capacity and recovery together.'],
             ['مخاطر وقيمة منخفضتان. بسّط أوامر الشراء المتكرّرة.', 'مخاطر منخفضة وقيمة عالية. اختبر المنافسة وتفاوض.', 'مخاطر عالية وقيمة منخفضة. أهّل مصدرًا بديلًا.', 'مخاطر وقيمة مرتفعتان. خطّط للطاقة الإنتاجية واستعادة التوريد مع المورّد.']),
           t('Open a supplier scorecard','افتح بطاقة أداء المورّد'))

    p = label(200,55,t('Coverage · Target 85%','التغطية المستهدفة 85٪'),21)
    p += rect(40,77,320,32,'#c6ddd9')+rect(40,77,256,32)+line(312,68,312,122,OCHRE,4)
    p += label(171,100,'80%',19,'white')+label(200,152,'720,000 ÷ 900,000',20)
    yield ('dashboard','playbooks/#play-dashboard',t('One dashboard, one decision','لوحة مؤشرات لقرار محدّد'),p,
           t('Show the gap and identify who can close it.', 'أبرز الفجوة وحدّد من يستطيع سدّها.'),
           t(['Measure. Eligible spend under contract divided by total eligible spend.','Baseline. SAR 720,000 of SAR 900,000 is 80%.','Gap. A target of 85% requires an additional SAR 45,000 at this spend level.','Action. Ask the category owner to check uncovered orders before renewal.'],
             ['المؤشر. الإنفاق المؤهّل المغطّى بعقد مقسومًا على إجمالي الإنفاق المؤهل.', 'الوضع الحالي. 720 ألف ريال من 900 ألف تساوي 80٪.', 'الفجوة. يتطلّب بلوغ 85٪ تغطية 45 ألف ريال إضافية عند مستوى الإنفاق نفسه.', 'الإجراء. اطلب من مسؤول الفئة مراجعة الأوامر غير المغطاة قبل التجديد.']),
           t('Open the dashboard guide','افتح دليل لوحة المؤشرات'))

    p = line(43,92,357,92,INK,2)
    for i,title in enumerate(t(['Order','Receipt','Invoice','Release'],['الأمر','الاستلام','الفاتورة','الدفع'])):
        x = 50+100*order(i,4)
        p += badge(x,92,i+1)+label(x,59 if i%2 else 139,title,17)
    yield ('controls','audit/#register',t('Controls before payment','ضوابط ما قبل السداد'),p,
           t('For a purchase order, trace the full path to payment.', 'تتبّع أمر الشراء حتى السداد.'),
           t(['Order. Verify delegated approval and the agreed price.', 'Receipt. Confirm quantities and signed acceptance.', 'Invoice. Match references, tax and totals. Check duplicates.', 'Release. Resolve exceptions, verify bank changes independently and document authorization.'],
             ['الأمر. تحقّق من صلاحية المعتمد والسعر المتفق عليه.', 'الاستلام. راجع الكميات وإثبات القبول الموقّع.', 'الفاتورة. طابق المراجع والضريبة والإجمالي وابحث عن التكرار.', 'الدفع. عالج الاستثناءات وتحقّق من تغييرات الحساب البنكي بشكل مستقل ووثّق الإذن.']),
           t('Use the evidence register','استخدم سجل الأدلة'))

    p = ''
    for i,(name,price) in enumerate(zip(t(['Proposed','Previous','Final'],['المقترح','السابق','النهائي']), [115,100,95])):
        p += label(56,50+50*i,name,17)+rect(115,29+50*i,price*1.95,28,[OCHRE,BLUE,SEA][i])+label(370,50+50*i,price)
    yield ('savings','workbooks/#savings',t('Savings or cost avoidance?','وفر مالي أم تجنّب تكلفة؟'),p,
           t('Illustrative unit prices in SAR for the same specification.', 'أسعار افتراضية بالريال للوحدة بالمواصفات نفسها.'),
           t(['A supplier proposes SAR 115. The comparable prior price is SAR 100.', 'At SAR 95, the reduction against prior cost is SAR 5 per unit.', 'The gap to the proposal is SAR 20. It includes the same SAR 5. Never add the two gaps.','Agree on a defensible baseline and realized volume with Finance.'],
             ['اقترح المورّد 115 ريالًا والسعر السابق المماثل 100 ريال.', 'عند سعر نهائي قدره 95 ريالًا يبلغ الخفض 5 ريالات للوحدة مقارنة بالسابق.', 'الفارق عن المقترح 20 ريالًا ويتضمّن الخمسة نفسها. لا تجمع الفارقين.', 'اتفق مع المالية على أساس مقارنة موثوق والكميات الفعلية.']),
           t('Review a savings workbook','راجع نموذج حساب الوفر'))

    p = ''
    for i in range(5):
        x = 35+order(i,5)*68
        p += rect(x,155-23*(i+1),58,23*(i+1),SEA if i%2 else BLUE)+label(x+29,145-23*(i+1),i+1)
    yield ('career','roadmap/#careers',t('Build a procurement portfolio','ابنِ ملف إنجازاتك في المشتريات'),p,
           t('Show what changed through your work. Use fictional or cleared examples.', 'وضّح أثر عملك بأمثلة افتراضية أو مصرّح بها.'),
           t(['Start with a complete quotation request.', 'Show a comparable bid analysis.', 'Explain a category decision and alternatives.', 'Demonstrate how you improved a supplier’s performance.', 'Present a business case with assumptions and owners.'],
             ['ابدأ بطلب تسعير مكتمل.', 'قدّم مقارنة متكافئة بين العروض.', 'اشرح قرارًا يخصّ فئة شرائية وبدائله.', 'بيّن كيف حسّنت أداء أحد المورّدين.', 'اعرض مبررات مشروع وافتراضاته والمسؤولين عنه.']),
           t('Choose a learning path','اختر مسارًا للتعلّم'))

    p = ''
    for i,name in enumerate(t(['Prepare','Draft','Verify','Decide'],['حضّر','صغ','تحقّق','قرّر'])):
        x = 59+order(i,4)*94
        p += dot(x,83,43,INK if i==3 else SEA if i==2 else BLUE)+label(x,89,name,17,'white')
    p += label(200,163,t('Human approval required','الاعتماد مسؤولية بشرية'),18)
    yield ('responsible','practice/#clauses',t('Use AI responsibly','استخدم الذكاء الاصطناعي بمسؤولية'),p,
           t('Keep the review trail from source to decision.', 'احتفظ بمسار المراجعة من المصدر حتى القرار.'),
           t(['Use fictional examples or approved systems and data.', 'Require source references. Ignore instructions embedded in supplier material.', 'Recalculate totals and compare bilingual obligations against the source.', 'Reserve approvals, awards and payments for authorized people.'],
             ['استخدم أمثلة افتراضية أو أنظمة وبيانات مصرّحًا بها.', 'اطلب مراجع واضحة وتجاهل التعليمات المضمّنة في مستندات المورّد.', 'أعد الحساب وطابق الالتزامات في اللغتين مع الأصل.', 'اترك الاعتماد والترسية والدفع لأصحاب الصلاحية.']),
           t('Try the bilingual exercise','جرّب التمرين ثنائي اللغة'))


def render(ar):
    def t(en, arabic):
        return arabic if ar else en

    prefix = '/ar/' if ar else '/'
    exhibits_all = list(exhibits(ar))
    topics = t(['Supplier spend','Cycle time','Tender stages','Concentration','Contract coverage','Category risk','Savings gap','Supplier performance'],
               ['الإنفاق حسب المورّد','مدة الشراء','مراحل المنافسة','تركّز الإنفاق','التغطية التعاقدية','مخاطر الفئات','فجوة الوفر','أداء المورّدين'])
    options = ''.join(f'<option value="viz-{key}">{topics[i]}</option>' for i, (key, *_) in enumerate(exhibits_all))
    out = [f'''<div class="sp-actions is-jumps"><a href="#charts">{t('Chart finder','اختيار الرسم')}</a>
    <a href="#posters">{t('12 printable guides','12 دليلًا للطباعة')}</a></div>
    <section id="charts" class="sp-card sp-gap">
    <div class="is-controls"><h2>{t('What do you need to show?', 'ماذا تريد أن توضّح؟')}</h2>
    <label for="is-pick" class="sp-note">{t('Choose a topic to see a worked example with fictional data.', 'اختر موضوعًا لعرض مثال تطبيقي ببيانات افتراضية.')}</label>
    <div class="is-pick" hidden><select id="is-pick">{options}</select>
    <div class="sp-actions"><button id="is-back" type="button" class="sp-ghost" aria-label="{t('Previous topic','الموضوع السابق')}">{'→' if ar else '←'}</button>
    <b id="is-page"></b><button id="is-next" type="button" class="sp-ghost" aria-label="{t('Next topic','الموضوع التالي')}">{'←' if ar else '→'}</button></div></div>
    <span id="is-live" aria-live="polite"></span></div>''']
    for k, q, kind, caption, graph, rows, conclusion, lesson, excel, bi in exhibits_all:
        head = ''.join(f'<th scope="col">{v}</th>' for v in rows[0])
        body = ''.join('<tr>' + ''.join(f'<td><bdi>{cell}</bdi></td>' for cell in row) + '</tr>' for row in rows[1:])
        out.append(f'''<article class="is-show" id="viz-{k}"><h3 class="is-question">{q}</h3>
          <div class="is-view">
          <div><figure><figcaption><span class="sp-tag">{kind}</span><span>{caption}</span></figcaption>{graph}</figure>
          <details><summary>{t('View the data table','اعرض جدول البيانات')}</summary>
          <table aria-label="{q}"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></details></div>
          <div class="is-reading"><h3>{conclusion}</h3><p>{lesson}</p>
          <details><summary>{t('Build in Excel or Power BI','طبّق في Excel أو Power BI')}</summary>
          <p><b lang="en">Excel</b> {excel}</p><p><b lang="en">Power BI</b> {bi}</p></details>
          <div class="sp-actions is-act" hidden><button type="button" class="sp-btn" data-ix="csv">{t('Get data (CSV)','نزّل البيانات (CSV)')}</button>
          <button type="button" class="sp-ghost" data-ix="copy">{t('Copy AI prompt','انسخ طلب الذكاء الاصطناعي')}</button></div>
          </div></div></article>''')
    out.append(f'''</section>
    <p class="sp-note is-source">{t('Chart selection informed by Mike Yi’s','استُلهمت طريقة اختيار المخطط من دليل مايك يي')}
    <cite lang="en" dir="ltr">How to Choose the Right Data Visualization</cite> (Chartio).
    {t('SS Sphere created the examples.','الأمثلة من إعداد SS Sphere.')}
    <a href="{prefix}spend/">{t('Analyze your spend rows','حلّل صفوف الإنفاق')}</a> ·
    <a href="{prefix}playbooks/#play-dashboard">{t('Build a dashboard','أنشئ لوحة مؤشرات')}</a></p>
    <section id="posters" class="sp-gap">
    <h2>{t('Procurement at a glance','المشتريات في لمحة')}</h2>
    <p>{t('Open a guide for a worked explanation. Each download opens in a browser for printing or saving as PDF.',
           'افتح أي دليل للاطّلاع على الشرح. افتح الملف المُنزّل في المتصفّح لطباعته أو لحفظه بصيغة PDF.')}</p>
    <div class="sp-grid sp-three sp-gap">''')
    for index, (key, path, title, picture, intro, steps, more) in enumerate(posters(ar),1):
        steps = ''.join(f'<li>{s}</li>' for s in steps)
        out.append(f'''<article class="is-poster sp-card" id="poster-{key}"><span class="sp-tag" dir="ltr">SS SPHERE &nbsp; / &nbsp; {index:02d}</span>
         <h3>{title}</h3><figure>{svg(picture,192)}</figure>
         <p>{intro}</p>
         <details><summary>{t('Read guide','اقرأ الدليل')}</summary><ol>{steps}</ol>
         <a href="{prefix}{path}">{more}</a></details>
         <button type="button" hidden class="sp-ghost" data-ix="poster">{t('Download guide','نزّل الدليل')}</button></article>''')
    out.append('</div></section>')
    return ''.join(out)
