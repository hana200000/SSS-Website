"""Optional evidence review alongside the shared-stock case. Never loaded by the homepage."""
def integrate(raw,lang,route,svg,assets):
    ar=lang=='ar'
    t=lambda en,arabic:arabic if ar else en
    rows=[
        ('Continuity','الاستمرارية',3,'Prove the two routes can release stock independently.','تحقّق من إمكانية صرف مخزون كل مسار باستقلال عن الآخر.'),
        ('Quality','الجودة',1,'Agree an acceptance test and who witnesses it.','اتفق على اختبار القبول ومن يشهد عليه.'),
        ('Capacity','الطاقة',2,'Check available crew or line slots against your peak week.','طابق الفِرق أو فترات الإنتاج المتاحة مع أسبوع الذروة.'),
        ('Delivery','التسليم',4,'Compare the first usable delivery date with the last day of cover.','قارن تاريخ أول تسليم صالح للاستخدام بآخر يوم تغطية.')]
    controls=''.join(f'<label for="lens-{i}"><span>{t(en,arabic)}</span><bdi aria-hidden="true">{v}</bdi></label><input type="range" min="0" max="4" step="1" id="lens-{i}" value="{v}" aria-describedby="lens-key" data-action="{t(a,b)}">' for i,(en,arabic,v,a,b) in enumerate(rows))
    # Mirror horizontal axes and labels together for RTL readers.
    rings=''.join(f'<polygon points="100,{100-k} {100+k},100 100,{100+k} {100-k},100"/>' for k in range(20,81,20))
    chart=''.join(f'<span>{t(en,arname)}</span>' for en,arname,*_ in rows)
    sid='risk-radar'
    body=f'''<section class="rl-review" id="{sid}" aria-labelledby="rl-title">
    <h2 id="rl-title">{t('Supplier risk radar','رادار مخاطر المورّد')}</h2>
    <p id="lens-key">{t('Use the sample ratings or set your own. Zero means low concern and four means high concern. These judgements help you choose the next check. They do not measure the probability of failure.',
        'جرّب التقديرات الافتراضية أو عدّلها. الصفر يعني قلقًا منخفضًا والأربعة تعني قلقًا مرتفعًا. تساعدك التقديرات على اختيار الفحص التالي ولا تقيس احتمال الإخفاق.')}</p>
    <div class="rl-active" hidden>
    <div class="rl-graph" aria-hidden="true">{chart}<svg viewBox="0 0 200 200" fill="none" stroke="#62908e">{rings}<path d="M20 100H180M100 20V180"/><polygon id="rl-area" fill="#1ca487" fill-opacity=".3" stroke="#00604a" stroke-width="3"/></svg></div>
    <div class="rl-sliders">{controls}<button type="button">{svg('reset',17)}{t('Reset ratings','استعادة المثال')}</button></div>
    <p role="status" aria-atomic="true"></p></div>
    <noscript><p>{t('Give each factor a score from zero to four. Check the evidence for every factor tied for the highest score.', 'قيّم كل عامل من صفر إلى أربعة وافحص أدلة جميع العوامل التي تتساوى عند أعلى درجة.')}</p><ul>{''.join(f'<li><b>{t(en,arabic)}</b> · {t(a,b)}</li>' for en,arabic,v,a,b in rows)}</ul></noscript>
    <a href="{route(lang,'templates')}#record-continuity">{t('Document the continuity test','وثّق اختبار الاستمرارية')}{svg("arrow",17)}</a></section>'''
    marker='<h2 id="check">'
    assert raw.count(marker)==1
    return raw.replace(marker,body+marker).replace('</head>',assets['risk_lens.css']+'</head>',1).replace('</body>',assets['risk_lens.js']+'</body>',1)
