"""Add an optional, local stock check to the two published field guides."""
from pathlib import Path
from html import escape

HERE = Path(__file__).resolve().parent
GUIDES = {'guides/continuity': 'transit', 'guides/supply-risk': 'plant'}


# Share direct destinations and the bilingual terms across the two finders.
CARDS=(
    ('guides/continuity/#supply-check','money','Expedite a delayed shipment','عجّل شحنة متأخرة',
     'Work out how many units can arrive in time and compare extra freight.',
     'احسب الكمية التي يمكن أن تصل في وقتها وقارن تكلفة الشحن الإضافية.',
     'expedite shipment\nexpedite quantity\nexpedited freight\nexpress shipment\ndelayed shipment\nshortage calculator\npartial shipment\nshipment delay\nurgent freight\nshipping surcharge\nتعجيل الشحنة\nتعجيل الطلب\nكمية الشحن العاجل\nالشحن السريع\nتأخر الشحنة\nشحنة متأخرة\nحاسبة العجز\nشحن جزئي'),
    ('guides/supply-risk/#supply-check','money','Test backup stock coverage','اختبر كفاية المخزون الاحتياطي',
     'Remove double-counted units and check how long each reserve can cover demand.',
     'استبعد الكميات المكررة وتحقّق من مدة تغطية كل مخزون للاحتياج.',
     'shared inventory\nshared stock\noverlapping stock\nstock coverage\ndays of supply\nsame factory\nbackup supplier\nshared plant\nreserved units\nreserve coverage\nمخزون مشترك\nالمخزون المحجوز\nمصنع واحد\nالمورد البديل\nالمورد الاحتياطي\nكفاية المخزون\nتغطية المخزون\nمخزون مكرر'),
)


def install(root):
    assets = root/'assets'
    models = [HERE/'continuity-model.js', HERE/'continuity.js']
    (assets/'continuity.js').write_bytes(b'\n;\n'.join(p.read_bytes() for p in models))
    (assets/'continuity.css').write_bytes((HERE/'continuity.css').read_bytes())


def apply(source, page, ar):
    kind = GUIDES[page]
    transit = kind=='transit'
    lang, direction = ('ar','rtl') if ar else ('en','ltr')

    def text(en, arabic):
        return arabic if ar else en

    def pair(en, arabic):
        alt = en if ar else arabic
        return f'<span data-cp-alt="{escape(alt)}">{escape(text(en,arabic))}</span>'

    def field(key, en, arabic, value, cash=False):
        shown = str(value)
        if ar:
            shown = shown.translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩'))
        return f'''<div class="cp-field">
          <label for="cp-{key}">{pair(en,arabic)}</label>
          <input id="cp-{key}" data-cp-key="{key}" type="text" autocomplete="off"
             inputmode="{'decimal' if cash else 'numeric'}" dir="ltr" spellcheck="false"
             aria-describedby="cp-error-{key}" value="{shown}" required>
          <span id="cp-error-{key}" class="cp-error" hidden></span></div>'''

    fields = [field('stock','Usable units now','الوحدات المتاحة الآن',320)] if transit else [
        field('a','Units reserved through A','المحجوز لدى المورّد أ',120),
        field('b','Units reserved through B','المحجوز لدى المورّد ب',80),
        field('shared','Units counted in both figures','وحدات محسوبة في الرقمين',0)]
    fields.append(field('daily','Units needed each day','الاحتياج اليومي بالوحدات',40 if transit else 10))
    if transit:
        fields.extend([
            field('days','Days until normal stock is usable','أيام حتى إتاحة الشحنة العادية',14),
            field('fast','Days until express stock is usable','أيام حتى إتاحة الشحنة العاجلة',4),
            field('order','Order units available to expedite','وحدات الطلب القابلة للتعجيل',600),
            field('premium','Extra SAR per express unit','رسم التعجيل للوحدة بالريال',20,True),
            field('fixed','Extra fee per express shipment, SAR','رسم إضافي للشحنة العاجلة بالريال',0,True)])
    else:
        fields.append(field('days','Days until a replacement is usable','أيام حتى يصبح البديل متاحًا',35))

    jump = text('Calculate the shortfall','احسب العجز') if transit else text('Test stock coverage','اختبر كفاية المخزون')
    title = pair('How much should arrive early?', 'ما الكمية التي نحتاجها مبكرًا؟') if transit else pair(
        'How long will the reserve last?', 'كم يومًا يكفي المخزون المحجوز؟')
    note = pair('In this example, up to 600 units can travel by express in four days with no fixed fee. Change those assumptions to match your quote.',
                'يفترض المثال إمكان تعجيل ٦٠٠ وحدة كحد أقصى في أربعة أيام دون رسم ثابت. عدّل الأرقام وفق عرض الشحن.') if transit else pair(
        'Count only stock you can use now. If both suppliers reported the same units, enter that overlap once. The example assumes two distinct reserves.',
        'احسب المتاح للاستخدام الآن فقط. إذا أبلغ المورّدان عن الوحدات ذاتها فأدخل الكمية المشتركة مرة واحدة. يفترض المثال مخزونين منفصلين.')
    basis = pair('Use whole units and constant daily demand. Three days means stock is usable at the start of day four, after inspection.',
                 'أدخل وحدات صحيحة واحتياجًا يوميًا ثابتًا. تعني مهلة ثلاثة أيام أن المخزون متاح في بداية اليوم الرابع بعد الفحص.')
    rule = pair('One early shipment, no other receipts. Missed demand cannot be recovered later. Costs are extra freight in SAR before VAT. Check the next delivery, booking cutoff and cost of delay separately.',
                'شحنة عاجلة واحدة دون واردات أخرى. لا يُعوّض الطلب الفائت لاحقًا. التكلفة هي الشحن الإضافي بالريال قبل ضريبة القيمة المضافة. راجع التوريد التالي وآخر موعد للحجز وتكلفة التأخر على حدة.') if transit else pair(
        'No replenishment before the replacement. Shared units remain accessible through either route alone. Check actual ownership, site access and transport before relying on either reserve.',
        'لا توريد إضافيًا قبل وصول البديل. يُفترض أن الوحدات المشتركة متاحة عبر أيّ من المسارين منفردًا. تحقّق من الملكية وإمكان الوصول والنقل قبل الاعتماد على أيّ من المخزونين.')
    manual = text('Multiply daily demand by the days until the shipment is usable. Subtract available stock. Only demand still ahead when express stock arrives can be protected.',
                  'اضرب الاحتياج اليومي في الأيام حتى إتاحة الشحنة واطرح المتاح. لا يمكن تلبية الطلب الذي فات قبل وصول الشحنة العاجلة.') if transit else text(
        'Add both reserves and subtract any units counted twice. Compare the result with daily demand multiplied by the days until the replacement is usable.',
        'اجمع المخزونين واطرح الوحدات المحتسبة مرتين، ثم قارن الناتج بالاحتياج اليومي مضروبًا في الأيام حتى إتاحة البديل.')

    section = f'''<section id="supply-check" class="cp" lang="{lang}" dir="{direction}" tabindex="-1"
            data-cp-mode="{kind}" aria-labelledby="cp-heading">
      <div class="cp-top">
        <p class="cp-tag">{pair("Stock check","فحص المخزون")}</p>
        <button id="cp-switch" class="cp-link" type="button" hidden></button>
      </div>
      <h2 id="cp-heading">{title}</h2>
      <p id="cp-fallback">{escape(manual)} {text("Enable JavaScript to test other figures.","فعّل جافاسكربت لتجربة أرقام أخرى.")}</p>
      <div id="cp-work" hidden>
        <button id="cp-quick" type="button" aria-controls="cp-summary">
          <span id="cp-glance"></span><span id="cp-link"></span>
        </button>
        <p class="cp-basis">{basis}</p>
        <div class="cp-layout">
          <div class="cp-controls">
            <p id="cp-example">{note}</p>
            <div class="cp-fields">{''.join(fields)}</div>
            <div class="cp-actions">
              <button class="btn" id="cp-review" type="button">{pair("Review result","راجع النتيجة")}</button>
              <button class="cp-link" type="button" id="cp-reset">{pair("Restore example","استعد المثال")}</button>
            </div>
            <p class="cp-info">{pair("Your figures stay on this page. Use the language switch at the top of this check to keep them.",
                                      "تبقى أرقامك في هذه الصفحة. استخدم زر اللغة أعلى الحاسبة للاحتفاظ بها.")}</p>
          </div>
          <div class="cp-summary" id="cp-summary" tabindex="-1">
            <p id="cp-origin" class="cp-source"></p>
            <div id="cp-results"></div>
            <div class="cp-actions">
              <button type="button" id="cp-print" class="btn">{pair("Print this check","اطبع هذا الفحص")}</button>
              <button type="button" class="cp-link" id="cp-edit">{pair("Edit figures","عدّل الأرقام")}</button>
            </div>
          </div>
        </div>
        <p id="cp-basis" class="cp-info">{rule}</p>
        <div id="cp-live" role="status" aria-atomic="true"></div>
      </div>
    </section>'''
    inserts = [
        ('</head>','<link rel="stylesheet" href="/assets/continuity.css"><script src="/assets/continuity.js" defer></script></head>'),
        ('<button class="plain print js"',f'<a class="textlink cp-jump" href="#supply-check">{jump}</a><button class="plain print js"'),
        ('<nav class="further"',section+'\n<nav class="further"')]
    for original, replacement in inserts:
        if source.count(original)!=1:
            raise ValueError('Expected guide structure '+page+' '+original)
        source=source.replace(original,replacement)
    return source
