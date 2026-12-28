"""A one-line three-way match with visible inputs, reconciliation and separate review tasks."""
from html import escape

EXAMPLE={'ordered':'40','agreed':'120','accepted':'36','returned':'2',
         'prior':'10','billed':'30','rate':'125','stated':'3750','duplicate':'checked'}

def render(ar):
    t=lambda en,arabic:arabic if ar else en
    prefix='/ar/' if ar else '/'
    def box(key, en, arabic, note='', detail=''):
        helptext=t(note,detail)
        optional=f'<span class="iv-hint" id="iv-note-{key}">{escape(helptext)}</span>' if helptext else ''
        desc=f'iv-note-{key} ' if helptext else ''
        mode='decimal' if key in ('rate','stated','agreed') else 'numeric'
        return f'''<div class="iv-field"><label for="iv-{key}">{t(en,arabic)}</label>{optional}
        <input id="iv-{key}" type="text" dir="ltr" autocomplete="off" spellcheck="false" inputmode="{mode}"
           aria-describedby="{desc}iv-warning-{key}" value="{EXAMPLE[key]}">
        <span class="iv-err" id="iv-warning-{key}"></span></div>'''
    def amount(key,en,arabic):
        return f'<div><dt>{t(en,arabic)}</dt><dd><bdi id="iv-{key}">—</bdi></dd></div>'
    return f'''
    <div class="iv-toolbar">
      <div class="sp-actions">
        <button type="button" class="sp-btn" id="iv-new">{t('Check my figures','افحص أرقامك')}</button>
        <button type="button" class="sp-ghost" id="iv-demo">{t('Reset example','استعد المثال')}</button>
      </div>
      <p class="sp-note">{t('Use anonymous figures. Your entries stay in this tab.','استخدم أرقامًا دون معرّفات. تبقى المدخلات في علامة التبويب.')}</p>
    </div>
    <section class="iv-lead" id="iv-lead" aria-labelledby="iv-result">
      <div>
        <p id="iv-source">{t('Worked example','مثال تطبيقي')}</p>
        <h2 tabindex="-1" id="iv-result">{t('Review two differences','راجع فرقين')}</h2>
        <p id="iv-story">{t('The invoice includes six units above the available receipt balance. Its unit price is SAR 5 above the order price.',
        'تشمل الفاتورة ست وحدات تتجاوز رصيد الاستلام المتاح. ويزيد سعر الوحدة خمسة ريالات عن سعر أمر الشراء.')}</p>
      </div>
      <dl class="iv-totals">
        <div><dt>{t('Invoice line','بند الفاتورة')}</dt><dd><bdi id="iv-total">{t('3,750 SAR','٣٬٧٥٠ ريال')}</bdi></dd></div>
        <div><dt>{t('Matched at order price','المطابق بسعر الأمر')}</dt><dd><bdi id="iv-basis">{t('2,880 SAR','٢٬٨٨٠ ريال')}</bdi></dd></div>
        <div><dt>{t('Net difference','صافي الفرق')}</dt><dd><bdi id="iv-net">{t('+870 SAR','+٨٧٠ ريال')}</bdi></dd></div>
      </dl>
    </section>
    <div class="iv-before">
      <p>{t('Use one purchase order line, one unit and one cutoff. Enter net SAR prices before VAT, without freight or separate charges. Leave unknowns blank. Enter zero only when confirmed.',
      'استخدم بندًا واحدًا من أمر الشراء ووحدة قياس وتاريخ قطع موحّدين. أدخل الأسعار الصافية بالريال قبل ضريبة القيمة المضافة، دون الشحن أو الرسوم المنفصلة. اترك القيم المجهولة فارغة، وأدخل الصفر فقط إذا تأكدت منه.')}</p>
      <a href="#iv-review" id="iv-skip">{t('See the calculation','اطّلع على الحساب')} ↓</a>
    </div>
    <div class="iv-docs">
      <fieldset class="iv-document"><legend><span>{t('01','١')}</span>{t('Purchase order','أمر الشراء')}</legend>
      {box('ordered','Units ordered','الكمية المطلوبة')}
      {box('agreed','Agreed unit price (SAR)','سعر الوحدة المتفق عليه (ريال)')}
      {box('prior','Units billed earlier','الكمية المفوترة سابقًا','Deduct unit credits. Exclude this invoice.','اطرح الكميات التي صدرت لها إشعارات دائنة، واستبعد الفاتورة الحالية.')}
      </fieldset>
      <fieldset class="iv-document"><legend><span>{t('02','٢')}</span>{t('Receipt','الاستلام')}</legend>
      {box('accepted','Units accepted','الكمية المقبولة','Cumulative, before returns. Exclude rejected units.','الإجمالي قبل المرتجعات، دون الوحدات المرفوضة.')}
      {box('returned','Accepted units returned','مرتجعات من الكمية المقبولة','Count returns once, even if a credit is pending.','احسب المرتجعات مرة واحدة حتى لو لم يصدر الإشعار الدائن بعد.')}
      </fieldset>
      <fieldset class="iv-document"><legend><span>{t('03','٣')}</span>{t('Current invoice','الفاتورة الحالية')}</legend>
      {box('billed','Units on this invoice','كمية الفاتورة الحالية')}
      {box('rate','Invoiced unit price (SAR)','سعر الوحدة في الفاتورة (ريال)')}
      {box('stated','Stated line amount (SAR)','قيمة البند في الفاتورة (ريال)','Copy the printed line amount as stated.','انقل قيمة البند كما وردت في الفاتورة.')}
      </fieldset>
    </div>
    <div class="iv-evidence">
     <div>
      <label for="iv-duplicate">{t('Duplicate check in your records','التحقّق من تكرار الفاتورة في سجلاتك')}</label>
      <p id="iv-dupe-help">{t('Check the supplier, invoice number and prior postings independently. This tool has no access to your systems.',
      'راجع المورّد ورقم الفاتورة والقيود السابقة بشكل مستقل. لا تصل الأداة إلى أنظمتك.')}</p>
     </div>
     <div>
      <select id="iv-duplicate" aria-describedby="iv-dupe-help iv-warning-duplicate">
       <option value="unknown">{t('Not checked','لم أتحقّق بعد')}</option>
       <option selected value="checked">{t('Checked, no match found','تحقّقت ولم أجد تكرارًا')}</option>
       <option value="possible">{t('Possible duplicate','احتمال تكرار')}</option>
      </select>
      <span class="iv-err" id="iv-warning-duplicate"></span>
     </div>
    </div>
    <div class="iv-actions sp-actions">
        <button type="button" class="sp-btn" id="iv-check">{t('Review line','راجع البند')}</button>
        <button type="button" class="sp-ghost" id="iv-csv">{t('Download review CSV','نزّل المراجعة بصيغة CSV')}</button>
        <button type="button" class="sp-ghost" id="iv-print">{t('Print review','اطبع المراجعة')}</button>
        <button type="button" class="iv-link" id="iv-clear">{t('Clear all','امسح الكل')}</button>
    </div>
    <p role="status" id="iv-message"></p>
    <div id="iv-review">
      <div id="iv-static" class="sp-card">
        <h2>{t('Check the example by hand','تحقّق من المثال يدويًا')}</h2>
        <p>{t('The buyer accepted 36 units, returned two and was billed for ten earlier. That leaves 24 of the 30 units now invoiced. The six unsupported units add SAR 720 at the order price. A SAR 5 price increase across 30 units adds SAR 150. Together the two differences explain SAR 870.',
        'قَبِل المشتري ٣٦ وحدة ثم أعاد وحدتين، وسبق أن فُوترت ١٠ وحدات. يتبقى ما يثبت ٢٤ وحدة من أصل ٣٠ في الفاتورة الجديدة. تعادل الوحدات الست الزائدة ٧٢٠ ريالًا بسعر الأمر، ويرفع فرق سعر الوحدة البالغ ٥ ريالات قيمة الوحدات الثلاثين بمقدار ١٥٠ ريالًا. يفسّر الفرقان معًا مبلغ ٨٧٠ ريالًا.')}</p>
        <p>{t('Use JavaScript to edit the figures. This exercise cannot authorize payment.','فعّل جافاسكربت لتعديل الأرقام. لا يُعد هذا التمرين إذنًا بالسداد.')}</p>
        <a href="{prefix}audit/#check-B19">{t('Review the matching control','راجع ضابط المطابقة')}</a>
      </div>
      <section id="iv-details" hidden aria-labelledby="iv-review-title">
       <div class="iv-recap"><div>
         <p id="iv-print-mode"></p>
         <h2 id="iv-review-title" tabindex="-1">{t('Line review','مراجعة البند')}</h2>
         <p id="iv-footing"></p>
       </div><strong id="iv-delta"></strong></div>
       <dl id="iv-print-data"></dl>
       <div class="iv-grid">
        <section class="iv-card">
         <h3>{t('How many units match?','كم وحدة تطابق المستندات؟')}</h3>
         <dl class="iv-list">
           {amount('acceptedNet','Accepted less returns','المقبول بعد المرتجعات')}
           {amount('orderedLeft','Order balance after prior bills','رصيد الأمر بعد الفواتير السابقة')}
           {amount('receivedLeft','Receipt balance after prior bills','رصيد الاستلام بعد الفواتير السابقة')}
           {amount('historical','Prior units above either limit','وحدات سابقة تتجاوز أحد الحدّين')}
           {amount('matched','Current units within both limits','الوحدات الحالية ضمن الحدّين')}
           {amount('over','Current units above the limit','الوحدات الحالية الزائدة')}
         </dl>
         <p class="sp-note">{t('Use the lower non-negative balance, capped at the current quantity. Prior exceptions are separate.','خذ الرصيد الأقل بما لا يقل عن الصفر ولا يزيد على كمية الفاتورة الحالية. راجع الفروق السابقة على حدة.')}</p>
        </section>
        <section class="iv-card">
         <h3>{t('What explains the difference?','ما سبب الفرق؟')}</h3>
         <dl class="iv-list">
           {amount('base','Matched units × order price','الوحدات المطابقة × سعر الأمر')}
           {amount('qtyGap','Extra units × order price','الوحدات الزائدة × سعر الأمر')}
           {amount('priceGap','Billed units × price change','وحدات الفاتورة × فرق السعر')}
           {amount('mathGap','Stated less recalculated','المذكور ناقص المحسوب')}
           {amount('actual','Recalculated invoice line','قيمة البند المحسوبة')}
           {amount('netGap','Stated less matched value','المذكور ناقص قيمة المطابق')}
         </dl>
         <p id="iv-balance" class="sp-note"></p>
        </section>
       </div>
       <div class="iv-tasks"><h3>{t('Evidence to review','أدلة للمراجعة')}</h3><ul id="iv-flags"></ul></div>
       <p id="iv-print-unit">{t('One order line, same unit and cutoff. Net SAR prices before VAT and separate charges.','بند واحد ووحدة وتاريخ قطع موحّدان. أسعار صافية بالريال قبل الضريبة ودون الرسوم المنفصلة.')}</p>
       <p id="iv-limit">{t('This exact comparison applies no tolerance. A difference can have a valid explanation. A match does not prove the documents are authentic, the invoice is unique or payment is authorized.',
       'المقارنة دقيقة بلا هامش سماح. قد يكون للفرق تفسير مقبول. ولا يثبت التطابق صحة المستندات أو عدم تكرار الفاتورة أو وجود تفويض بالسداد.')}</p>
      </section>
    </div>
    <details id="iv-method"><summary>{t('Assumptions and limits','الافتراضات والحدود')}</summary>
     <p>{t('Use whole units up to 1,000,000. Ordered and current quantities must be positive. Prices can be zero to SAR 1 million and the line amount up to SAR 1 trillion, with at most two decimal places.',
     'استخدم أعدادًا صحيحة حتى مليون وحدة. يجب أن تكون كمية الأمر وكمية الفاتورة الحالية موجبتين. يقبل السعر من صفر إلى مليون ريال، وقيمة البند حتى تريليون ريال، بمنزلتين عشريتين على الأكثر.')}</p>
     <p>{t('This assumes one unchanged unit price and comparable quantities net of posted unit credits. For partial acceptance by lot, corrections to earlier invoices, services billed by milestone, tax, freight or price-only credits, reconcile the individual records under your approved process.',
     'تفترض المقارنة سعرًا ثابتًا ووحدة قياس واحدة بعد خصم الإشعارات الدائنة الخاصة بالكميات. طابق المستندات الأصلية حسب إجراءاتكم المعتمدة عند القبول الجزئي بالدفعات، أو تصحيح فواتير سابقة، أو فوترة مراحل الخدمات، أو وجود ضريبة أو شحن أو إشعار دائن يخص السعر وحده.')}</p>
     <p>{t('Downloads are unencrypted. Check the figures against the original records before sharing a review.','الملفات المنزّلة غير مشفّرة. قارن الأرقام بالمستندات الأصلية قبل مشاركة المراجعة.')}</p>
     <a href="{prefix}audit/#check-B19">{t('See audit check B19','راجع بند التدقيق ب١٩')}</a>
    </details>'''
