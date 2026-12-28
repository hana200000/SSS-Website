"""Small, self-contained stock checks inside the reference desk."""
from html import escape


def render(ar):
    def t(en, arabic):
        return arabic if ar else en

    def number(n):
        return n.translate(str.maketrans('0123456789.', '٠١٢٣٤٥٦٧٨٩٫')) if ar else n

    def field(key,label,value,decimal=False):
        return (f'<div class="qt-field"><label for="qt-{key}">{escape(label)}</label>'
                f'<input id="qt-{key}" value="{value}" inputmode="{"decimal" if decimal else "numeric"}" '
                f'dir="ltr" autocomplete="off" maxlength="22" aria-describedby="qt-{key}-err">'
                f'<span id="qt-{key}-err" class="qt-error"></span></div>')

    def offer(key,size,price,fee):
        name=t('Offer '+key, 'العرض '+key)
        return (f'<fieldset><legend>{name}</legend>'+
                field('size'+key,t('Units per pack','عدد الوحدات في العبوة'),size)+
                field('price'+key,t('Price per pack (SAR)','سعر العبوة (ريال)'),price,True)+
                field('fee'+key,t('Delivery per order (SAR)','توصيل الطلب (ريال)'),fee,True)+'</fieldset>')

    def row(label,key,value,money=False):
        unit=t(' SAR',' ريال') if money else ''
        return f'<div><dt>{label}</dt><dd id="qt-{key}"><bdi dir="ltr">{number(value)}</bdi>{unit}</dd></div>'

    def receipt(key,count,units,extra,price):
        return (f'<div class="qt-receipt"><h3>{t("Offer ","العرض ")+key}</h3><dl>'+
                row(t('Packs','العبوات'),'count'+key,count)+
                row(t('Units supplied','الوحدات المورّدة'),'units'+key,units)+
                row(t('Surplus units','الوحدات الزائدة'),'extra'+key,extra)+
                row(t('Total','الإجمالي'),'total'+key,price,True)+'</dl></div>')

    def controls(key,name,reset):
        print_button=t('Print pack comparison','طباعة مقارنة العبوات') if key=='packs' else t('Print stock check','طباعة حساب المخزون')
        return (f'<div class="sp-actions"><button type="button" class="sp-btn" id="qt-{key}-csv">{name} (CSV)</button>'
                f'<button type="button" class="sp-ghost" id="qt-{key}-print">{print_button}</button>'
                f'<button type="button" class="sp-ghost" id="qt-{key}-reset">{reset}</button></div>')

    base='/ar/' if ar else '/'
    return f'''<details id="packs" class="qt">
      <summary>{t("Compare prices for different pack sizes","قارن الأسعار لأحجام عبوات مختلفة")}</summary>
      <p id="qt-packs-basis">{t(
        "Use the same item and base unit. Buy whole packs, add one delivery fee and give surplus units no resale value. Enter prices in SAR before VAT. Check minimum orders and storage separately.",
        "استخدم الصنف ووحدة القياس نفسيهما. تُشترى عبوات كاملة وتُضاف أجرة توصيل واحدة، دون احتساب عائد لبيع الفائض. أدخل الأسعار بالريال قبل ضريبة القيمة المضافة. راجع الحد الأدنى للطلب والتخزين بشكل مستقل.")}</p>
      <div class="sp-grid qt-grid">
        <div>
          {field("need",t("Units required","الوحدات المطلوبة"),"97")}
          <div class="qt-offers">{offer("A","24","120","10")}{offer("B","10","52","20")}</div>
        </div>
        <div class="qt-sheet">
          <div role="status" aria-atomic="true">
            <p id="qt-packs-type" class="qt-tag">{t("Worked example","مثال محلول")}</p>
            <h3 id="qt-packs-result">{t("B costs SAR 70 less","تكلفة العرض B أقل بمقدار ٧٠ ر.س.")}</h3>
          </div>
          <div id="qt-packs-rows">{receipt('A','5','120','23','610')}{receipt('B','10','100','3','540')}</div>
        </div>
      </div>
      {controls('packs',t('Download pack costs','تنزيل تكلفة العبوات'),t('Reset offers','استعادة العرضين'))}
      <div class="dk-links"><a href="{base}allocation/">{t("Test minimum order quantities","اختبر الحد الأدنى لكميات الطلب")}</a></div>
    </details>
    <details id="reorder" class="qt">
      <summary>{t("Calculate a reorder point","احسب نقطة إعادة الطلب")}</summary>
      <p id="qt-reorder-basis">{t(
        "Assume steady daily use. Round demand during lead time up to whole units and add approved safety stock. Review replenishment at or below that point. This check does not set an order quantity or guarantee availability.",
        "افترض استهلاكًا يوميًا ثابتًا. قرّب الطلب خلال مهلة التوريد إلى العدد الصحيح الأعلى وأضف مخزون الأمان المعتمد. راجع الحاجة إلى التوريد عند بلوغ هذه النقطة أو النزول دونها. لا يحدّد الحساب كمية الطلب ولا يضمن التوافر.")}</p>
      <div class="sp-grid qt-grid">
        <div class="qt-offers">
          <fieldset><legend>{t("Demand","الطلب")}</legend>
            {field('daily',t("Average units per day","متوسط الوحدات يوميًا"),"12.5",True)}
            {field('days',t("Lead time in days","مهلة التوريد بالأيام"),"7")}
            {field('buffer',t("Safety stock in units","مخزون الأمان بالوحدات"),"20")}
          </fieldset>
          <fieldset><legend>{t("Supply","الإمداد")}</legend>
            {field('stock',t("Usable units on hand","الوحدات الصالحة المتاحة"),"80")}
            {field('due',t("Units confirmed within lead time","الوحدات المؤكّد وصولها خلال المهلة"),"35")}
            {field('backlog',t("Unfilled commitments in units","الالتزامات غير الملبّاة بالوحدات"),"10")}
          </fieldset>
        </div>
        <div class="qt-sheet">
          <div role="status" aria-atomic="true">
            <p id="qt-reorder-type" class="qt-tag">{t("Worked example","مثال محلول")}</p>
            <h3 id="qt-reorder-result">{t("Review replenishment now","راجع الحاجة إلى التوريد الآن")}</h3>
          </div>
          <dl id="qt-reorder-rows">
            {row(t("Demand during lead time","الطلب خلال المهلة"),'demand','87.5')}
            {row(t("Reorder point","نقطة إعادة الطلب"),'threshold','108')}
            {row(t("Inventory position","رصيد المخزون بعد الالتزامات"),'position','105')}
            {row(t("Units above (+) or below (−)","الفرق عن نقطة إعادة الطلب"),'margin','−3')}
          </dl>
          <p class="sp-note" id="qt-method">{t(
            "Add confirmed receipts to usable stock, then subtract unfilled commitments once. Exclude quarantined items. Check receipt dates for shortages before arrivals.",
            "أضف الوارد المؤكّد إلى المخزون الصالح ثم اطرح الالتزامات غير الملبّاة مرة واحدة فقط. استبعد المخزون المحجوز للفحص. راجع مواعيد الوصول تحسّبًا لنفاد المخزون قبلها.")}</p>
        </div>
      </div>
      {controls('reorder',t('Download stock check','تنزيل حساب المخزون'),t('Reset stock example','استعادة مثال المخزون'))}
      <div class="dk-links"><a href="{base}calculators/#eoq">{t("Estimate an economic order quantity","قدّر كمية الطلب الاقتصادية")}</a>
      <a href="{base}calculators/#carrying">{t("Estimate holding costs","قدّر تكلفة الاحتفاظ بالمخزون")}</a></div>
    </details>'''
