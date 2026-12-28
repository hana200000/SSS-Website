"""An editable what-if exercise below the unchanged fictional decision memo."""
from pathlib import Path
from html import escape
import shutil
HERE=Path(__file__).resolve().parent

def prepare(root):
    assets=root/'assets'
    bridge=assets/'paired/bridge.js'
    text=bridge.read_text(encoding='utf8')
    gate='|cases|decision|workbench)'
    assert text.count(gate)==1
    bridge.write_text(text.replace(gate,'|cases|renewal-memo|decision|workbench)'),encoding='utf8',newline='\n')
    shutil.copyfile(HERE/'renewal.css',assets/'renewal-plan.css')
    body=b'\n;\n'.join((HERE/file).read_bytes() for file in ('calendar.js','renewal-model.js','renewal.js'))
    (assets/'renewal-plan.js').write_bytes(b"(()=>{\n'use strict';\n"+body+b'\n})();\n')

def render(ar):
    def t(en,ara):return ara if ar else en
    def field(key,kind,label,arabic,value):
        spec={'date':'type="date" min="0001-01-01" max="9999-12-31"',
              'days':'type="text" inputmode="numeric" maxlength="6"',
              'sar':'type="text" inputmode="decimal" maxlength="26"'}[kind]
        required='' if key=='planned' else ' aria-required="true"'
        return f'''<div class="rn-field">
        <label for="rn-{key}">{escape(t(label,arabic))}</label>
        <input {spec} id="rn-{key}" value="{value}" dir="ltr" autocomplete="off" spellcheck="false" aria-describedby="rn-err-{key}"{required} disabled>
        <span class="rn-error" id="rn-err-{key}"></span></div>'''
    def line(key,en,ara):
        return f'<div><dt>{t(en,ara)}</dt><dd id="rn-{key}"></dd></div>'
    def answer(k,en,ara,lines):
        return f'''<section class="rn-result" aria-labelledby="rn-{k}-title">
          <h3 id="rn-{k}-title">{t(en,ara)}</h3>
          <strong id="rn-{k}-lead"></strong>
          <p id="rn-{k}-note"></p>
          <dl id="rn-{k}-steps">{lines}</dl></section>'''
    dates=line('begin','Start review by','ابدأ المراجعة بحلول')+line('send','Latest approval for notice','آخر موعد للاعتماد قبل الإشعار')+line('appoint','Latest approval for handover','آخر موعد للاعتماد قبل الانتقال')
    price=line('incumbent','Renewal','التجديد')+line('alternative','Switch including transition','التغيير شاملًا الانتقال')+line('ceiling','Break-even transition cost','تكلفة الانتقال عند التعادل')
    return f'''
<section class="wrap rn-plan" id="renewal" aria-labelledby="rn-title">
 <div class="rn-brow">
  <h2 id="rn-title">{t('Test a renewal decision','اختبر قرار التجديد')}</h2>
  <span id="rn-mode" hidden></span>
 </div>
 <p class="rn-intro">{t('Work back from the notice and handover dates. Compare one year of service on the same scope, excluding VAT.',
     'احسب مواعيد المراجعة والقرار من تاريخَي الإشعار والانتقال. قارن تكلفة سنة خدمة بالنطاق نفسه دون ضريبة القيمة المضافة.')}</p>
 <p id="rn-fallback">{t('In the example, allow four days to deliver notice by 30 September 2027. A decision by 26 September leaves 14 days for review from 12 September. A 90-day handover for 1 January 2028 permits a decision by 3 October, so notice sets the earlier limit. Enable JavaScript to try other amounts and dates.',
     'في المثال، خصّص أربعة أيام لإيصال الإشعار بحلول ٣٠ سبتمبر ٢٠٢٧. يتطلب القرار بحلول ٢٦ سبتمبر بدء المراجعة قبلها بـ١٤ يومًا في ١٢ سبتمبر. وتسمح مدة الانتقال البالغة ٩٠ يومًا لبدء الخدمة في ١ يناير ٢٠٢٨ بقرار حتى ٣ أكتوبر، فيكون موعد الإشعار هو القيد الأسبق. فعّل جافاسكربت لتجربة مبالغ وتواريخ مختلفة.')}</p>
 <div id="rn-tools" hidden>
  <div class="rn-controls">
  <details id="rn-calendar">
   <summary>{t('Adjust dates and lead times','عدّل التواريخ والمدد')}</summary>
   <div class="rn-body">
    <p id="rn-basis">{t('Enter the confirmed deadline for receipt of notice. Subtract the delivery allowance and, separately, the time to change supplier from the service start. The earlier decision date governs. Subtract the internal review time once.',
         'أدخل آخر موعد مؤكّد لاستلام الإشعار. اطرح منه مهلة الإيصال، واطرح مدة تغيير المورّد من تاريخ بدء الخدمة. خذ الموعد الأسبق للقرار واطرح منه مدة المراجعة الداخلية مرة واحدة.')}</p>
    <p id="rn-format">{t('Use Gregorian dates and calendar days, from 0 to 3,650. Check cut-off times, delivery method, holidays and approvals with the contract owner.',
         'استخدم التواريخ الميلادية والأيام التقويمية من صفر إلى ٣٬٦٥٠. تحقّق مع مالك العقد من الساعات المحددة ووسيلة الإيصال والعطلات والموافقات.')}</p>
    <div class="rn-fields">
      {field('notice','date','Notice must arrive by','آخر موعد لاستلام الإشعار','2027-09-30')}
      {field('delivery','days','Notice delivery (days)','مهلة إيصال الإشعار بالأيام','4')}
      {field('start','date','New service starts','بداية الخدمة الجديدة','2028-01-01')}
      {field('switch','days','Changeover from decision (days)','مدة الانتقال من القرار بالأيام','90')}
      {field('review','days','Internal review (days)','المراجعة الداخلية بالأيام','14')}
      {field('planned','date','Proposed decision (optional)','تاريخ القرار المقترح (اختياري)','2027-09-26')}
    </div>
    <button class="rn-check" type="button" data-rn="clock" disabled>{t('Review timeline','راجع الجدول الزمني')}</button>
   </div>
  </details>
  <details id="rn-budget">
   <summary>{t('Adjust costs in SAR','عدّل التكاليف بالريال')}</summary>
   <div class="rn-body">
    <p id="rn-money-basis">{t('Include comparable costs for 12 months. Enter transition costs separately, including overlap and setup. Compare service quality and continuity before choosing.',
        'أدخل تكاليف قابلة للمقارنة لمدة ١٢ شهرًا. افصل تكاليف الانتقال، ومنها تداخل الخدمتين والتهيئة. راجع جودة الخدمة واستمراريتها قبل الاختيار.')}</p>
    <div class="rn-fields rn-money">
      {field('renew','sar','Renewal total','إجمالي التجديد','1140000')}
      {field('base','sar','Alternative service','تكلفة الخدمة البديلة','1080000')}
      {field('move','sar','One-time transition','الانتقال لمرة واحدة','90000')}
    </div>
    <button type="button" class="rn-check" data-rn="cost" disabled>{t('Review costs','راجع التكاليف')}</button>
   </div>
  </details>
    <button type="button" id="rn-empty" disabled>{t('Start blank','ابدأ بنموذج فارغ')}</button>
    <button type="button" id="rn-sample" disabled>{t('Restore example','استرجع المثال')}</button>
  </div>
  <div class="rn-outcomes">
    {answer('clock','Plan to decide by','خطّط لاتخاذ القرار بحلول',dates)}
    {answer('cost','Cost difference','فرق التكلفة',price)}
  </div>
  <div id="rn-live" class="rn-live" role="status" aria-atomic="true"></div>
  <div class="rn-foot">
   <button id="rn-export" type="button" disabled>{t('Download scenario (CSV)','نزّل السيناريو (CSV)')}</button>
   <p id="rn-ready"></p>
  </div>
  <p id="rn-limits">{t('For planning only. Confirm the signed terms and service coverage. Entries stay on this page. The file is unencrypted. No notice or reminder is sent.',
     'للتخطيط فقط. راجع الشروط الموقّعة واستمرارية الخدمة. تبقى المدخلات في هذه الصفحة. الملف غير مشفّر. لن يُرسل أي إشعار أو تذكير.')}</p>
 </div>
 <a class="rn-paper textlink" href="/assets/renewal-{'ar' if ar else 'en'}.pdf" download>{t('Download the blank renewal worksheet (PDF, one page)','نزّل ورقة تقييم التجديد الفارغة (PDF، صفحة واحدة)')}</a>
</section>'''

def apply(s,ar):
    def change(old,new):
        nonlocal s
        if s.count(old)!=1:raise ValueError('Unexpected renewal template by '+old[:55])
        s=s.replace(old,new)
    for name in ['front','site','experience','saved']:
        change(f'src="/assets/{name}.js"',f'src="/assets/paired/{name}.js"')
    front='<script src="/assets/paired/front.js" defer></script>'
    change(front,'<script src="/assets/paired/bridge.js" defer></script>'+front)
    change('</head>', '<link rel="stylesheet" href="/assets/renewal-plan.css"><script defer src="/assets/renewal-plan.js"></script></head>')
    label='جرّب تواريخ وتكاليف أخرى' if ar else 'Test dates and costs'
    anchor='<button class="plain print js"'
    change(anchor,'<a class="textlink rn-link" href="#renewal">'+label+'</a>'+anchor)
    change('طباعة الصفحة' if ar else 'Print this page','اطبع المذكرة' if ar else 'Print memo')
    anchor='</article><section class="wrap closing">'
    change(anchor,'</article>'+render(ar)+'<section class="wrap closing">')
    return s
