"""Examples are fictional, with direct links to the existing working tools."""
def render(lang, route, svg):
    def t(en,ar):return ar if lang=='ar' else en
    def jump(key,en,ar):
        return f'<a href="{route(lang,key)}">{t(en,ar)}{svg("arrow",17)}</a>'
    def scale(key,label,low,high,step,v):
        return f'<div class="ds-scale"><label for="ds-{key}">{label}</label><bdi id="ds-value-{key}">{v}</bdi><input type="range" id="ds-{key}" min="{low}" max="{high}" step="{step}" value="{v}" disabled></div>'
    def panel(kind,icon,name,question,desc,control,plot,nextstep):
        initial = (t('The minimum order costs SAR 800 more. Counter at 1,041 pieces or fewer.','يزيد الحد الأدنى تكلفة الطلب بمقدار ٨٠٠ ريال. اقترح ١٬٠٤١ قطعة أو أقل.') if kind=='trade' else t('The net saving is SAR 6,000 after setup. Check the actual invoices.','صافي الوفر بعد التأسيس ٦٬٠٠٠ ريال. طابق الفواتير الفعلية.'))
        return f'''<details class="ds-case" name="practice-case" id="{kind}"><summary>{svg(icon,25)}<span>{name}</span>{svg("down",18)}</summary>
        <div class="ds-practice"><div><h3>{question}</h3><p>{desc}</p>{control}</div>
        <div class="ds-plot">{plot}<p class="ds-reading" role="status" aria-atomic="true">{initial}</p>{nextstep}</div></div></details>'''
    stages=[('grid','brief','Define the need','حدّد الاحتياج'),('bid','sourcing-studio/rfp','Evaluate bids','قيّم العروض'),('note','decision','Record the decision','وثّق القرار'),('chart','dashboard','Track results','تابع الأداء')]
    path=''.join(f'<li><a href="{route(lang,dst)}">{svg(icon,24)}{t(en,ar)}</a></li>' for icon,dst,en,ar in stages)
    def bar(k,text):
        v={'baseprice':100000,'newprice':100800,'gross':9000,'setupfee':-3000,'netprice':6000}[k]
        value=f'{v:,}'+t(' SAR',' ريال')
        if lang=='ar':value=value.translate(str.maketrans('0123456789,','٠١٢٣٤٥٦٧٨٩٬'))
        return f'<div class="ds-lab-line"><span>{text}</span><bdi id="{k}-amt">{value}</bdi></div><div class="ds-lab-bar"><span id="{k}-bar"></span></div>'
    negotiation=panel('trade','chat',t('Negotiation simulator','محاكاة التفاوض'),t('Is a 4% discount worth a larger order?','هل يستحق خصم ٤٪ طلب كمية أكبر؟'),
        t('You need 1,000 pieces at SAR 100 each. A supplier offers SAR 96 if you accept a minimum order. Assume no value for surplus and identical terms, excluding VAT.','تحتاج إلى ١٬٠٠٠ قطعة بسعر ١٠٠ ريال للقطعة. يعرض المورّد ٩٦ ريالًا مقابل حد أدنى للطلب. نفترض تساوي الشروط وعدم وجود قيمة للفائض، قبل الضريبة.'),
        scale('volume',t('Minimum order','الحد الأدنى للطلب'),1000,1250,1,1050),
        bar('baseprice',t('Current order','الطلب الحالي'))+bar('newprice',t('Counteroffer','العرض المقابل')),
        jump('sourcing-studio/negotiation','Build a negotiation brief','أعدّ خطة تفاوض'))
    net=panel('bridge','money',t('Savings waterfall','تحليل صافي الوفر'),t('How much of the saving survives?','كم يبقى من الوفر؟'),
        t('For 900 units, the price falls from SAR 120 to SAR 110. Adjust the one-time setup fee to see the net effect for the period, excluding VAT.','انخفض سعر الوحدة من ١٢٠ إلى ١١٠ ريالات لطلبية من ٩٠٠ وحدة. عدّل رسوم التأسيس لمرة واحدة لترى صافي الأثر خلال الفترة، قبل الضريبة.'),
        scale('setup',t('Setup fee (SAR)','رسوم التأسيس (ريال)'),0,12000,100,3000),
        bar('gross',t('Gross saving','إجمالي الوفر'))+bar('setupfee',t('Setup fee','رسوم التأسيس'))+bar('netprice',t('Net effect','صافي الأثر')),
        jump('savings','Reconcile actual savings','طابق الوفورات الفعلية'))
    return f'''<section class="ds-lab w-max" aria-labelledby="ds-lab-heading">
    <ol class="ds-stages" aria-label="{t('Sourcing steps','خطوات التوريد')}">{path}</ol>
    <div class="ds-lab-head"><h2 id="ds-lab-heading">{t("Try a procurement decision","جرّب قرارًا شرائيًا")}</h2>{jump('procurement-maturity','Assess your team’s maturity','قيّم نضج فريقك')}</div>
    <p class="ds-intro">{t('Test a volume discount and a setup fee with sample figures.','اختبر خصم الكمية ورسوم التأسيس بأرقام افتراضية.')}</p>
    {negotiation}{net}
    </section>'''
