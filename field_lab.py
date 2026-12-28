"""Examples are fictional, with direct links to the existing working tools."""
def render(lang, route, svg):
    def t(en,ar):return ar if lang=='ar' else en
    def jump(key,en,ar):
        return f'<a href="{route(lang,key)}">{t(en,ar)}{svg("arrow",17)}</a>'
    def scale(key,label,low,high,step,v):
        return f'<div class="ds-scale"><label for="ds-{key}">{label}</label><bdi id="ds-value-{key}">{v}</bdi><input type="range" id="ds-{key}" min="{low}" max="{high}" step="{step}" value="{v}" disabled></div>'
    def panel(kind,icon,name,question,desc,control,plot,nextstep):
        return f'''<details class="ds-case" name="practice-case" id="{kind}"><summary>{svg(icon,25)}<span>{name}</span>{svg("down",18)}</summary>
        <div class="ds-practice"><div><h3>{question}</h3><p>{desc}</p>{control}</div>
        <div class="ds-plot">{plot}<p class="ds-reading" role="status" aria-atomic="true"></p>{nextstep}</div></div></details>'''
    stages=[('grid','brief','Define the need','حدّد الاحتياج'),('bid','sourcing-studio/rfp','Evaluate bids','قيّم العروض'),('note','decision','Record the decision','وثّق القرار'),('chart','dashboard','Track results','تابع الأداء')]
    path=''.join(f'<li><a href="{route(lang,dst)}">{svg(icon,24)}{t(en,ar)}</a></li>' for icon,dst,en,ar in stages)
    exposure=[('Continuity','استمرارية التوريد'),('Quality','الجودة'),('Capacity','الطاقة الإنتاجية'),('Delivery','التسليم')]
    controls=''.join(scale('exp'+str(i),t(*pair),0,4,1,v) for i,(pair,v) in enumerate(zip(exposure,[3,1,2,4])))
    rings=''.join(f'<polygon points="100,{100-k} {100+k},100 100,{100+k} {100-k},100"/>' for k in range(20,81,20))
    radar=f'''<div class="ds-radar" aria-hidden="true"><span>{t(*exposure[0])}</span><span>{t(*exposure[1])}</span><span>{t(*exposure[2])}</span><span>{t(*exposure[3])}</span><svg viewBox="0 0 200 200" fill="none" stroke="#62908e">{rings}<path d="M20 100H180M100 20V180"/><polygon id="ds-polygon" points="100,40 120,100 100,140 20,100" fill="#1ca487" fill-opacity=".3" stroke="#00604a" stroke-width="3"/></svg></div>'''
    risk=panel('exposure','compass',t('Supplier risk radar','رادار مخاطر المورّد'),t('What needs a contingency plan?','ما الخطر الذي يستدعي خطة بديلة؟'),
        t('Rate each exposure from 0 (low) to 4 (high). Distance from the centre shows concern. These are your judgments, not measured probabilities.','قيّم كل خطر من ٠ (منخفض) إلى ٤ (مرتفع). يشير الابتعاد عن المركز إلى زيادة الخطر. هذه تقديراتك الشخصية وليست احتمالات مقاسة.'),
        controls,radar,jump('fieldnotes/supplier-risk','Check shared dependencies','تحقّق من مصادر الخطر المشتركة'))
    def bar(k,text):
        return f'<div class="ds-lab-line"><span>{text}</span><bdi id="{k}-amt"></bdi></div><div class="ds-lab-bar"><span id="{k}-bar"></span></div>'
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
    <div class="ds-lab-head"><h2 id="ds-lab-heading">{t("Try a procurement decision","جرّب قرارًا شرائيًا")}</h2>{jump('assessment','Assess your team’s maturity','قيّم نضج فريقك')}</div>
    <p class="ds-intro">{t('Explore three examples with sample figures. No sign-in or supplier data needed.','استكشف ثلاثة أمثلة بأرقام افتراضية دون تسجيل أو إدخال بيانات مورّدين.')}</p>
    {risk}{negotiation}{net}
    </section>'''
