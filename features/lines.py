"""Bilingual, local comparison of whole line items and once-per-supplier costs."""
from html import escape

EXAMPLE = """item\tunit\tqty\tA\tB\tC
fees\t-\t-\t60\t0\t180
K1\tea\t100\t10\t11\t12
K2\tea\t50\t22\t19\t18
K3\tea\t20\t49\t50\t48"""


def initial_quotes(ar):
    """Print the reviewed example without waiting for any script."""
    def t(en, arabic):
        return arabic if ar else en

    def digits(value):
        return str(value).translate(str.maketrans('0123456789.,', '٠١٢٣٤٥٦٧٨٩٫٬')) if ar else str(value)

    def row(prices, winner=None):
        out = ''
        for i, (k, price) in enumerate(zip('ABC', prices, strict=True)):
            chosen = ' bl-win' if i == winner else ''
            status = ('<span class="bl-mark">' + t('Selected', 'المختار') + '</span>') if chosen else ''
            out += (f'<div class="bl-value{chosen}"><span class="bl-key">{k}</span>'
                    f'<bdi>{digits(price + ".00")}</bdi>{status}</div>')
        return out

    table = [r.split('\t') for r in EXAMPLE.splitlines()]
    out = (f'<div class="bl-row bl-columns" aria-hidden="true"><span>{t("Item and quantity","البند والكمية")}</span>'
           '<bdi>A</bdi><bdi>B</bdi><bdi>C</bdi>'
           f'<span>{t("Line total","إجمالي البند")}</span></div>'
           f'<div class="bl-row bl-fixed"><strong>{t("Fixed fees","الرسوم الثابتة")}</strong>'
           + row(table[1][3:]) + f'<span class="bl-fixedend">{t("Per supplier","لكل مورّد")}</span></div>'
           '<ol class="bl-items" role="list">')
    for (ref, unit, qty, *rates), slot in zip(table[2:], (0, 1, 0), strict=True):
        amount = digits(format(int(qty)*int(rates[slot]), ',.2f'))
        out += (f'<li class="bl-row"><div class="bl-item"><button type="button" class="bl-edit">'
                f'<bdi>{ref}</bdi><span>{t("Edit","تعديل")}</span></button>'
                f'<div class="bl-sub"><bdi>{digits(qty)}</bdi> <bdi>{t(unit,"وحدة")}</bdi></div></div>'
                + row(rates,slot) + f'<div class="bl-extended"><bdi>{amount}</bdi>'
                f'<div class="bl-sub">{t("Supplier","المورّد")} <bdi>{"ABC"[slot]}</bdi></div></div></li>')
    return out+'</ol>'


def render(ar):
    def t(en, arabic):
        return arabic if ar else en

    def num(v):
        return str(v).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')) if ar else str(v)

    def button(key, label, kind='sp-ghost', props=''):
        return f'<button type="button" class="{kind}" id="bl-{key}" {props}>{label}</button>'

    def field(key, label, mode='text', props=''):
        direction = 'auto' if mode == 'text' else 'ltr'
        return (f'<label for="bl-{key}">{label}</label><input type="text" autocomplete="off" '
                f'inputmode="{mode}" dir="{direction}" id="bl-{key}" spellcheck="false" {props}>')

    def fee(i, letter):
        label = t('One-time fee', 'رسم لمرة واحدة') + f' <bdi>{letter}</bdi>'
        return f'<div id="bl-charge{i}">{field("fee"+str(i), label, "decimal")}</div>'

    def rate(i, letter):
        label = t('Unit price', 'سعر الوحدة') + f' <bdi>{letter}</bdi>'
        return (f'<div class="bl-offer" id="bl-offer{i}"><div>{field("rate"+str(i),label,"decimal")}</div>'
                f'<label class="bl-check"><input type="checkbox" id="bl-out{i}">'
                f'<span>{t("No valid bid","لا عرض مستوفٍ")} <bdi>{letter}</bdi></span></label></div>')

    base = '/ar/' if ar else '/'
    configure = t('Suppliers and fees', 'المورّدون والرسوم')
    add = t('Add item', 'إضافة بند')
    cancel = t('Cancel', 'إلغاء')
    commit = t('Apply changes', 'تطبيق التعديلات')
    opts = ''.join(f'<option value="{i}">{num(i)}</option>' for i in range(2, 7))
    hidden = ' hidden'
    limits = ''.join(f'<label id="bl-limitbox{i}"{hidden if i > 3 else ""}><input type="radio" name="bl-limit" id="bl-limit{i}" '
                     f'value="{i}"'+(' checked' if i == 2 else '')+f'><span>{num(i)}</span></label>' for i in range(1,7))
    work = t('Why the lowest rates can cost more', 'متى تزيد التكلفة رغم انخفاض أسعار الوحدات؟')
    example = t('In this three-item example, A quotes the lowest rate on K1. C quotes the lowest rates on K2 and K3. Together they charge SAR 240 in fees, bringing the total to SAR 3,100.',
                'في هذا المثال، يقدّم المورّد A أقل سعر للبند K1 ويقدّم المورّد C أقل سعر للبندين K2 وK3. مجموع رسومهما ٢٤٠ ريالًا، فتبلغ التكلفة ٣٬١٠٠ ريال.')
    explanation = t('Buying K1 and K3 from A and K2 from B costs SAR 2,930 for goods and SAR 60 for fees. The total is SAR 2,990. Buying all three from B would cost SAR 3,050.',
                    'شراء البندين K1 وK3 من A والبند K2 من B يكلّف ٢٬٩٣٠ ريالًا للبضائع و٦٠ ريالًا للرسوم، بإجمالي ٢٬٩٩٠ ريالًا. شراء البنود الثلاثة من B وحده يكلّف ٣٬٠٥٠ ريالًا.')
    how = t('How the comparison works', 'طريقة المقارنة')
    return f'''
      <div id="bl-app">
        <textarea hidden id="bl-data" autocomplete="off" aria-label="{t("Active matrix","جدول الأسعار الحالي")}">{escape(EXAMPLE)}</textarea>
        <input type="hidden" id="bl-kind" value="example"><input type="hidden" id="bl-importing" value="false"><input type="hidden" id="bl-replying" value="false">
        <div class="bl-top">
          <div><strong id="bl-context">{t("Worked example","مثال تطبيقي")}</strong><span id="bl-size">{t("3 items · 3 suppliers","عدد البنود ٣ · عدد المورّدين ٣")}</span></div>
          <div class="bl-actions">
            {button('reset',t('Restore example','استعادة المثال'),'bl-link','hidden')}
            {button('load',t('Load prices','استيراد الأسعار'),'sp-ghost','aria-controls="bl-import" aria-expanded="false"')}
            {button('new',t('New comparison','مقارنة جديدة'),'sp-btn','aria-haspopup="dialog"')}
          </div>
        </div>
        <section id="bl-import" class="sp-card" hidden>
          <h2>{t('Bring prices from a spreadsheet','استيراد الأسعار من جدول بيانات')}</h2>
          <p id="bl-format">{t('Copy the sample layout into your spreadsheet. Keep the two header rows and use supplier codes A to F in order. Enter x for each unavailable offer. Use a decimal point and no thousands separators.',
                 'انسخ ترتيب المثال إلى جدولك. احتفظ بأول صفّين واستخدم رموز المورّدين من A إلى F بالترتيب. اكتب x لكل عرض غير متاح. استخدم الفاصلة العشرية دون فواصل الآلاف.')}</p>
          <div class="bl-actions">
            {button('examplefile',t('Download sample (TSV)','تنزيل المثال (TSV)'))}
            {button('copy',t('Copy sample table','نسخ جدول المثال'),'bl-link')}
          </div>
          <label for="bl-file">{t('Read a local tab-separated file (TSV)','قراءة ملف محلي مفصول بعلامات الجدولة (TSV)')}</label>
          <input id="bl-file" type="file" accept=".tsv,.txt,text/tab-separated-values,text/plain">
          <label for="bl-paste">{t('Or paste the Excel cells, including both header rows','أو الصق خلايا Excel مع أول صفّين')}</label>
          <textarea id="bl-paste" dir="ltr" rows="5" spellcheck="false" autocapitalize="off" autocomplete="off" aria-describedby="bl-format bl-importerror"></textarea>
          <p id="bl-importerror" role="alert" class="bl-error"></p>
          <div class="bl-actions">{button('apply',t('Use this table','استخدام الجدول'),'sp-btn')}{button('dismiss',cancel,'bl-link')}</div>
        </section>
        <section id="bl-reply" class="sp-card" hidden>
           <div class="bl-head"><h2 id="bl-replytitle" tabindex="-1">{t("One supplier’s prices","أسعار مورّد واحد")}</h2>
             {button('back',t('Return to comparison','العودة إلى المقارنة'),'bl-link')}</div>
           <p>{t("Prepare a separate sheet for each supplier. Use a different reference code for each request and revision. Keep a record of who received each code.",
              "جهّز جدولًا منفصلًا لكل مورّد. استخدم مرجعًا مختلفًا لكل طلب ولكل نسخة معدّلة، ودوّن لمن خُصّص كل مرجع.")}</p>
           <div class="bl-replyfields">
             <div>{field("ref",t("Reference code","الرمز المرجعي"),"text",'placeholder="RFQ-17" aria-describedby="bl-refinfo"')}</div>
             <div><label for="bl-destination">{t("Supplier to update","المورّد المراد تحديثه")}</label>
             <select id="bl-destination"><option value="">{t("Choose","اختر")}</option>{''.join(f'<option value="{k}">{k}</option>' for k in "ABCDEF")}</select></div>
           </div>
           <p id="bl-refinfo" class="bl-hint">{t("Start with a letter. Keep codes anonymous. The supplier letter is for your use here only.",
             "ابدأ بحرف واستخدم رموزًا لا تكشف الهوية. حرف المورّد لا يُضاف إلى ملف الطلب.")}</p>
           <div class="bl-actions">{button('blank',t('Download blank response (TSV)','تنزيل جدول ردّ فارغ (TSV)'),'sp-btn')}</div>
           <p id="bl-referror" class="bl-error" role="alert"></p>
           <p>{t("The file contains only the reference, item codes, units, quantities and empty price fields. Review these before sharing. Nothing is sent from this page.",
              "يتضمّن الملف المرجع ورموز البنود والوحدات والكميات وخانات فارغة للأسعار فقط. راجعها قبل المشاركة. لا تُرسل الصفحة أي ملف.")}</p>
           <details id="bl-letter"><summary>{t("Instructions for the supplier","تعليمات للمورّد")}</summary>
             <p id="bl-instructions">{t("Complete only the last column. On the fees row, enter a single fixed charge, or 0 if included. For each item, enter the delivered unit price in SAR before VAT, or x if unavailable. Use up to four decimal places for rates and two for fees, without thousands separators. Keep the reference, codes, units and quantities unchanged. Return the completed sheet as Excel or TSV.",
             "أكمل العمود الأخير فقط. اكتب في صف fees الرسم الثابت لمرة واحدة، أو صفرًا إن كان مشمولًا. لكل بند، اكتب سعر الوحدة بالريال شاملًا التوصيل وقبل الضريبة، أو x عند عدم توفره. استخدم أربع منازل عشرية كحد أقصى لسعر الوحدة ومنزلتين للرسوم، بلا فواصل للآلاف. اترك المرجع والرموز والوحدات والكميات كما هي وأعد الجدول المكتمل بصيغة Excel أو TSV.")}</p>
             {button('copyinstructions',t('Copy instructions','نسخ التعليمات'),'bl-link')}
           </details>
           <h3>{t("Check a response","راجع ردّ المورّد")}</h3>
           <p>{t("Check the sender and the reference against your records. Matching the cells cannot establish who made the offer.",
                 "طابق هوية المرسل والمرجع مع سجلاتك. تطابق الخلايا لا يثبت هوية صاحب العرض.")}</p>
           <label for="bl-replyfile">{t("Read a response file (TSV)","قراءة ملف الردّ (TSV)")}</label>
           <input id="bl-replyfile" type="file" accept=".tsv,.txt,text/tab-separated-values,text/plain">
           <label for="bl-replytext">{t("Or paste all rows from Excel, including the header","أو الصق جميع الصفوف من Excel بما فيها العناوين")}</label>
           <textarea id="bl-replytext" dir="ltr" spellcheck="false" rows="5" autocomplete="off" autocapitalize="off" aria-describedby="bl-responseerror"></textarea>
           <p id="bl-responseerror" class="bl-error" role="alert"></p>
           <div class="bl-actions">{button('preview',t('Preview changes','معاينة التعديلات'))}</div>
           <div id="bl-review" hidden>
             <h3 id="bl-reviewtitle" tabindex="-1"></h3>
             <div id="bl-changes" role="region" tabindex="0" aria-labelledby="bl-reviewtitle"></div>
             <p>{t('Applying this response replaces only the chosen column and clears the eligibility check. Review all offers again.',
               'يستبدل تطبيق الردّ العمود المحدّد فقط ويمسح تأكيد التأهيل. راجع جميع العروض من جديد.')}</p>
             <div class="bl-actions">{button('accept',t('Apply to this supplier','تطبيق على هذا المورّد'),'sp-btn')}{button('reject',cancel,'bl-link')}</div>
           </div>
        </section>
        <p id="bl-announce" role="status" aria-atomic="true"></p>
        <div id="bl-work">
          <div class="bl-settings">
            <fieldset id="bl-cap"><legend>{t('Maximum suppliers','الحد الأعلى لعدد المورّدين')}</legend><div>{limits}</div></fieldset>
            <p>{t('Delivered prices in SAR, before VAT. Each line goes to one supplier. Fees apply once per supplier used.',
                  'الأسعار بالريال شاملة التوصيل وقبل ضريبة القيمة المضافة. لكل بند مورّد واحد. تُحسب رسوم كل مورّد مرة واحدة إذا أسندت إليه بندًا.')}</p>
          </div>
          <label id="bl-approval" class="bl-check" hidden><input id="bl-ready" type="checkbox" autocomplete="off">
            <span>{t('I checked eligibility, delivery and the common price basis. Each quoted line can be awarded separately.',
              'راجعت التأهيل والتسليم ووحّدت أساس الأسعار، ويمكن إسناد كل بند بشكل مستقل.')}</span></label>
          <div id="bl-outcome" tabindex="-1">
            <div id="bl-totals" class="bl-totals">
              <div><span>{t("Total before VAT","الإجمالي قبل الضريبة")}</span><strong id="bl-total">{t("2,990.00 SAR","٢٬٩٩٠٫٠٠ ريال")}</strong></div>
              <div><span>{t("Items and fees","قيمة البنود والرسوم")}</span><strong id="bl-breakdown"><bdi>{t("2,930.00 + 60.00","٢٬٩٣٠٫٠٠ + ٦٠٫٠٠")}</bdi></strong></div>
              <div><span>{t("Against one supplier","مقارنة بمورّد واحد")}</span><strong id="bl-gap">{t("60.00 SAR less","٦٠٫٠٠ ريال أقل")}</strong></div>
            </div>
            <div class="bl-state" id="bl-message" hidden></div>
          </div>
          <div id="bl-zero" class="bl-note" hidden>{t('A line rounds to zero. Check that it is included. Use x if there is no eligible price.',
                    'قيمة أحد البنود تساوي صفرًا بعد التقريب. تأكّد من شمول البند واستخدم x إن لم يتوفر سعر مستوفٍ.')}</div>
          <div class="bl-nav">
             <a href="#bl-quotes">{t("Edit prices","تعديل الأسعار")} ↓</a>
             {button("single",t("Single supplier sheet","جدول مورّد واحد"),"bl-link",'aria-controls="bl-reply" aria-expanded="false"')}
             <a href="#bl-results" id="bl-skip">{t("Compare plans","مقارنة الخطط")} ↓</a>
             <a href="#bl-how">{t("Method","المنهجية")}</a>
          </div>
          <section class="sp-card bl-sheet" id="bl-quotes">
            <div class="bl-head"><h2 tabindex="-1" id="bl-prices">{t("Unit prices","أسعار الوحدات")}</h2>
              <div class="bl-actions">
                {button("config",configure,"bl-link",'aria-haspopup="dialog"')}
                {button("add",add,"sp-ghost",'aria-haspopup="dialog"')}
              </div>
            </div>
            <p class="bl-hint" id="bl-matrixnote">{t("SAR per unit · Edit an item by selecting its code. The line total excludes one-time fees.","السعر بالريال للوحدة. اختر رمز البند لتعديله. إجمالي البند لا يشمل الرسوم الثابتة.")}</p>
            <div id="bl-matrix" data-count="3">{initial_quotes(ar)}</div><div id="bl-hardcopy"></div>
            <div id="bl-ties" class="bl-note" hidden></div>
            <div class="bl-actions bl-downloads">
              {button("save",t("Save prices (TSV)","حفظ الأسعار (TSV)"),"bl-link")}
              <span>{t("Use item codes only. This page processes your prices locally.","استخدم رموز البنود فقط. تُعالَج الأسعار محليًا في الصفحة.")}</span>
            </div>
          </section>
          <div id="bl-results">
            <section id="bl-fallback" class="sp-card">
              <h2>{work}</h2><p>{example}</p><p>{explanation}</p>
              <p>{t("Check the prices above, or use the worksheet if every supplier quoted the full order. Editing prices here requires JavaScript.",
                     "راجع الأسعار أعلاه، أو استخدم الجدول إذا سعّر كل مورّد الطلب كاملًا. يتطلّب تعديل الأسعار هنا تفعيل جافاسكربت.")}</p>
              <a href="{base}templates/#bid">{t("Bid comparison spreadsheet", "جدول مقارنة العروض")}</a>
            </section>
            <section class="sp-card bl-plans" id="bl-plans" hidden>
              <div class="bl-head"><h2>{t('Compare plans','مقارنة الخطط')}</h2>
                <a href="#bl-cap">{t('Change supplier limit','تغيير حدّ المورّدين')} ↑</a></div>
              <div id="bl-options"></div>
              <p id="bl-impact"></p>
              <div id="bl-share"></div>
              <details id="bl-outages"><summary>{t('What if a supplier withdraws?', 'ماذا لو انسحب أحد المورّدين؟')}</summary>
                <p>{t("Recalculate all lines under the same supplier limit. Check capacity and validity again before using an alternative.",
                     "نعيد حساب جميع البنود بنفس الحدّ لعدد المورّدين. راجع الطاقة المتاحة وسريان العرض قبل استخدام البديل.")}</p>
                <div id="bl-backups"></div>
              </details>
              <div class="bl-actions">
                {button("csv",t("Download comparison (CSV)","تنزيل المقارنة (CSV)"),"sp-btn")}
                {button("print",t("Print review","طباعة المراجعة"))}
              </div>
            </section>
          </div>
        </div>
      </div>
      <details id="bl-how" class="bl-how">
        <summary>{how}</summary>
        <p>{t('Use 2 to 6 suppliers and up to 100 items. Check a common unit, location, currency and delivery date for each line. Set aside bids with quantity breaks, minimum spends, bundle discounts or shared capacity limits.',
              'استخدم من مورّدين إلى ستة مورّدين وحتى ١٠٠ بند. وحّد وحدة القياس والموقع والعملة وتاريخ التسليم لكل بند. استبعد العروض المرتبطة بشرائح كميات أو حد أدنى للإنفاق أو خصومات مجمّعة أو طاقة مشتركة.')}</p>
        <p>{t('Multiply quantity by the unit price and round each line to the nearest halala, rounding halves up. Add the fixed fee once for each supplier used. The comparison keeps the least cost for every possible supplier set as it adds each item.',
              'نضرب الكمية في سعر الوحدة ونقرّب قيمة كل بند لأقرب هللة، ونرفع نصف الهللة إلى هللة. نضيف الرسم الثابت مرة واحدة لكل مورّد مستخدم. نحتفظ بأقل تكلفة لكل مجموعة ممكنة من المورّدين عند إضافة كل بند.')}</p>
        <p>{t('If costs tie, the example uses fewer suppliers first, then the earliest letter sequence in item order. Review every tie against your agreed criteria. The result is a planning aid and requires separate approval.',
              'إذا تساوت التكلفة نعرض مثالًا بأقل عدد من المورّدين ثم حسب ترتيب حروفهم وفق تسلسل البنود. راجع حالات التعادل وفق المعايير المتفق عليها. النتيجة للتخطيط وتتطلب اعتمادًا منفصلًا.')}</p>
        <h3>{work}</h3><p>{example}</p>
        <div class="bl-example" role="region" tabindex="0" aria-label="{t('Sample prices','أسعار المثال')}"><pre dir="ltr">{escape(EXAMPLE)}</pre></div>
        <p>{explanation}</p>
        <p>{t('The price file contains rates, quantities, units and fees. Reconfirm the limit and eligibility after import. The comparison CSV also records the calculation and alternatives.',
           'يشمل ملف الأسعار الكميات والوحدات والأسعار والرسوم. أعد تأكيد الحدّ والتأهيل بعد الاستيراد. يشمل ملف المقارنة أيضًا الحسابات والبدائل.')}</p>
        <a href="{base}allocation/">{t("Need to divide one quantity between suppliers?", "تحتاج إلى تقسيم كمية واحدة بين مورّدين؟")}</a>
      </details>
      <dialog id="bl-settings" aria-labelledby="bl-feetitle" class="bl-dialog">
        <form id="bl-feeform" novalidate>
          <h2 id="bl-feetitle">{configure}</h2>
          <p>{t("Enter a single fee in SAR for using each supplier. Enter 0 if included. Use anonymous codes in the same order for every item.",
            "أدخل رسمًا واحدًا بالريال لكل مورّد واكتب صفرًا إذا كان مشمولًا. استخدم الرموز نفسها وبالترتيب ذاته لكل بند.")}</p>
          <label for="bl-count">{t("Number of suppliers","عدد المورّدين")}</label>
          <select id="bl-count">{opts}</select>
          <div class="bl-fees">{''.join(fee(i,k) for i,k in enumerate("ABCDEF"))}</div>
          <p id="bl-reduce" hidden class="bl-note"></p>
          <p id="bl-feeerror" role="alert" class="bl-error" tabindex="-1"></p>
          <div class="bl-actions"><button type="submit" class="sp-btn" id="bl-confirmfees">{commit}</button>{button('feesclose',cancel,'bl-link')}</div>
        </form>
      </dialog>
      <dialog id="bl-editor" aria-labelledby="bl-edittitle" class="bl-dialog">
        <form id="bl-lineform" novalidate>
          <h2 id="bl-edittitle">{add}</h2>
          <div class="bl-identity">
           <div>{field('code',t('Item code','رمز البند'))}</div><div>{field('unit',t('Unit','الوحدة'))}</div>
           <div>{field('qty',t('Quantity','الكمية'),'numeric')}</div>
          </div>
          <p class="bl-hint">{t('Start codes and units with a letter. Enter SAR per unit, before VAT. Mark any unavailable or non-compliant quote.',
            'ابدأ رمز البند والوحدة بحرف. أدخل سعر الوحدة بالريال قبل الضريبة. حدّد العروض غير المتاحة أو غير المستوفية.')}</p>
          {''.join(rate(i,k) for i,k in enumerate("ABCDEF"))}
          <p id="bl-lineerror" class="bl-error" tabindex="-1" role="alert"></p>
          <div class="bl-actions"><button type="submit" class="sp-btn" id="bl-confirmline">{commit}</button>
            {button("lineclose",cancel,'bl-link')}{button("remove",t("Remove item","حذف البند"),"bl-link bl-remove")}</div>
        </form>
      </dialog>'''
