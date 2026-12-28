"""Guided sourcing intake. No transmission or backend is required."""
from html import escape


def render(ar):
    t=lambda en,arabic: arabic if ar else en
    prefix='/ar/' if ar else '/'
    def options(rows):
        return ''.join(f'<option value="{key}">{escape(t(en,arabic))}</option>' for key,en,arabic in rows)
    def number(n):
        return str(n).translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩')) if ar else str(n)
    def toggle(n,en,arabic):
        return f'<summary><span class="br-step" aria-hidden="true">{number(n)}</span><strong>{t(en,arabic)}</strong><span class="br-icon" aria-hidden="true"></span></summary>'
    def nextstep(n,en,arabic):
        return f'<button type="button" class="sp-btn br-next" data-br-next="{n}">{t(en,arabic)}</button>'
    def choose(key,en,arabic,vals,hint=None):
        desc=f'<span class="br-hint" id="br-{key}-hint">{t(*hint)}</span>' if hint else ''
        extra=f' aria-describedby="br-{key}-hint"' if hint else ''
        return f'<label for="br-{key}">{t(en,arabic)}</label>{desc}<select id="br-{key}"{extra}>{options(vals)}</select>'
    initial_checks = {'need', 'money', 'method'}
    def evidence(key,en,arabic,team,role):
        hidden = '' if key in initial_checks else ' hidden'
        return f'''<label class="br-proof" data-track="{key}"{hidden}><input type="checkbox" id="br-{key}" autocomplete="off"><span>
        <strong>{t(en,arabic)}</strong><span class="br-who">{t(team,role)}</span></span></label>'''
    kind=choose('kind','What is the request for?','ما نوع الطلب؟',[
        ('','Choose a type','اختر نوع الطلب'),('goods','New goods','شراء سلع جديدة'),
        ('service','New service or project','خدمة أو مشروع جديد'),('renew','Contract renewal','تجديد عقد')])
    scope=choose('scope','Could two suppliers price the same scope?','هل يستطيع مورّدان تسعير النطاق نفسه؟',[
        ('','Choose an answer','اختر إجابة'),('defined','Yes, the scope is clear','نعم، النطاق واضح'),
        ('open','No, we need more detail','لا، نحتاج لتفاصيل أكثر')])
    supply=choose('supply','How many suppliers could meet the need?','كم مورّدًا يستطيع تلبية الاحتياج؟',[
        ('','Choose an answer','اختر إجابة'),('unknown','Market not yet checked','لم نتحقّق من السوق'),
        ('one','One appears capable','مورّد واحد مبدئيًا'),
        ('several','Two or more likely','مورّدان أو أكثر مبدئيًا')],
        ('Count only sources that can meet the requirement and timing.','احتسب فقط من يستطيع تلبية المتطلبات في الموعد المحدد.'))
    tags=[
        ('critical','An interruption would stop a key service.','انقطاع التوريد سيوقف خدمة أساسية.'),
        ('access','A supplier would access systems or personal data.','سيطّلع المورّد على أنظمة أو بيانات شخصية.'),
        ('recurring','Operating costs continue after the purchase.','توجد تكاليف تشغيل بعد الشراء.')]
    toggles=''.join(f'<label class="br-flag"><input id="br-{key}" type="checkbox"><span>{t(en,arabic)}</span></label>' for key,en,arabic in tags)
    checks=[
        ('need','Confirm the need and acceptance test.','تأكيد الاحتياج ومعيار القبول.','Request owner','صاحب الطلب'),
        ('money','Confirm the funding source and approval route.','التحقّق من مصدر التمويل ومسار الموافقة.','Budget owner','مسؤول الميزانية'),
        ('method','Check the market evidence and the permitted sourcing method.','مراجعة أدلة السوق وأسلوب التوريد المسموح به.','Procurement','المشتريات'),
        ('expiry','Check the notice clause, expiry date and exit obligations.','مراجعة بند الإشعار وتاريخ الانتهاء والتزامات الخروج.','Contract owner','مسؤول العقد'),
        ('sole','Test substitute sources and document the basis for any exception.','دراسة المصادر البديلة وتوثيق مبررات أي استثناء.','Independent reviewer','مراجع مستقل'),
        ('backup','Verify fallback capacity, shared dependencies and recovery time.','التحقّق من طاقة البديل والاعتماد على مصادر مشتركة وزمن التعافي.','Operations','التشغيل'),
        ('data','Review access, retention, deletion and incident handling.','مراجعة صلاحيات الوصول والحفظ والحذف ومعالجة الحوادث.','Privacy and security','الخصوصية وأمن المعلومات'),
        ('cost','Agree on a common cost horizon and end-of-term assumptions.','توحيد فترة مقارنة التكلفة وافتراضات نهاية العقد.','Finance','المالية')]
    checklist=''.join(evidence(*item) for item in checks)
    initial_evidence=''.join(f'<li><strong>{t(team,role)}</strong> — {t(en,arabic)}</li>'
                             for key,en,arabic,team,role in checks if key in initial_checks)
    return f'''
<section class="br-tools" aria-label="{t('Draft actions','خيارات المسودة')}">
 <div><button type="button" id="br-example" class="sp-ghost">{t('Try a worked example','جرّب مثالًا محلولًا')}</button>
 <button type="button" id="br-clear" class="br-link">{t('Start over','البدء من جديد')}</button></div>
 <a href="#br-summary" class="br-link">{t('Review the brief','راجع الموجز')}<span aria-hidden="true"> ↓</span></a>
</section>
<p class="br-notice">{t('Use a general description. Leave out names, prices and confidential terms. Save a working copy before leaving.','صِف الاحتياج بعبارات عامة دون أسماء أو أسعار أو شروط سرّية. احفظ نسخة عمل قبل المغادرة.')}</p>
<input id="br-sample" type="text" value="" hidden aria-hidden="true" autocomplete="off">
<div class="br-layout">
  <div class="br-fields" id="br-fields">
    <details open id="br-part-1">
      {toggle(1,'Define the need','حدّد الاحتياج')}
      <div class="br-inside">
      {kind}
      <label for="br-goal">{t('What outcome do you need?','ما النتيجة المطلوبة؟')}</label>
      <span class="br-hint" id="br-goal-hint">{t('Describe what should change or be delivered.','صِف ما سيتغيّر أو ما تريد استلامه.')}</span>
      <textarea rows="2" dir="auto" id="br-goal" maxlength="180" aria-describedby="br-goal-hint" placeholder="{t('Replace filters at three sites before summer.','استبدال فلاتر ثلاثة مواقع قبل الصيف.')}"></textarea>
      <label for="br-test">{t('How will you accept the work?','كيف ستتحقّق من استيفاء المطلوب؟')}</label>
      <textarea rows="2" dir="auto" id="br-test" maxlength="180" placeholder="{t('Check models, quantities and packaging.','فحص الطراز والكمية وسلامة التغليف في كل موقع.')}"></textarea>
      <label for="br-days">{t('Days until the next decision','الأيام المتبقية حتى القرار التالي')}</label>
      <span class="br-hint" id="br-hint">{t('Optional. Use 0 for today, or leave blank if unknown.','اختياري. أدخل ٠ إذا كان القرار اليوم، أو اترك الحقل فارغًا إذا لم يتحدد الموعد.')}</span>
      <input id="br-days" type="text" inputmode="numeric" dir="ltr" maxlength="8" aria-describedby="br-hint br-error">
      <p id="br-error" role="alert" hidden></p>
      {nextstep(2,'Check the market','راجع وضع السوق')}
      </div>
    </details>
    <details id="br-part-2">
      {toggle(2,'Check the market and risks','راجع السوق والمخاطر')}
      <div class="br-inside">
       {scope}{supply}
       <fieldset><legend>{t('Which conditions apply?','ما الحالات التي تنطبق على طلبك؟')}</legend>{toggles}</fieldset>
       {nextstep(3,'Review the evidence','راجع الأدلة')}
      </div>
    </details>
    <details id="br-part-3">
      {toggle(3,'Identify the missing evidence','حدّد الأدلة الناقصة')}
      <div class="br-inside">
        <p>{t('Tick a check only if the named role has verified it. Editing the request clears confirmations so the team can check it again.','ضع علامة فقط بعد أن يراجع المسؤول الدليل. عند تعديل الطلب تُمسح علامات التحقّق لتُراجع الأدلة من جديد.')}</p>
        <div id="br-checks">{checklist}</div>
        {nextstep(4,'Review the brief','راجع الموجز')}
      </div>
    </details>
    <div class="br-files">
      <h2>{t('Continue later','أكمل لاحقًا')}</h2>
      <p>{t('The draft stays in this tab. A JSON copy contains your text and is unencrypted. Store it safely. Reopen it here to verify the evidence again.','تبقى المسودة في علامة التبويب هذه. تحتوي نسخة JSON على نصّك وهي غير مشفّرة. احفظها بأمان وافتحها هنا لمراجعة الأدلة من جديد.')}</p>
      <div class="sp-actions"><button type="button" class="sp-ghost" id="br-save">{t('Save working copy','احفظ نسخة عمل')}</button>
      <button type="button" class="br-link" id="br-open">{t('Open a copy','افتح نسخة')}</button></div>
      <input type="file" hidden id="br-file" accept=".json,application/json" aria-label="{t('Select a saved brief','اختر موجزًا محفوظًا')}">
      <div id="br-file-note" class="br-notice" role="status"></div>
    </div>
  </div>
  <section id="br-summary" class="br-sheet" aria-labelledby="br-title">
    <div class="br-strip"><span>{t('Sourcing brief','موجز التوريد')}</span><strong id="br-state">{t('Draft','مسودة')}</strong></div>
    <div class="br-body">
      <h2 id="br-title" tabindex="-1">{t('Where to start','من أين تبدأ؟')}</h2>
      <p id="br-why">{t('Begin with the outcome, the acceptance test and the date of the next decision.','ابدأ بالنتيجة المطلوبة ومعيار القبول وموعد القرار التالي.')}</p>
      <div id="br-signal" role="status" aria-atomic="true">{t('0 of 3 checks marked complete','المراجعات المؤكّدة — ٠ من ٣')}</div>
      <progress id="br-bar" value="0" max="3" aria-label="{t('Evidence checks','التحقّق من الأدلة')}"></progress>
      <dl id="br-snapshot"></dl>
      <div id="br-gaps"><h3>{t('Evidence still needed','الأدلة المطلوبة')}</h3><ul>{initial_evidence}</ul></div>
      <div class="br-foot">
        <p>{t('This draft does not authorize a purchase, an exception or a supplier award.','لا يجيز هذا الموجز الشراء أو الاستثناء أو الترسية.')}</p>
        <div class="sp-actions">
         <button type="button" class="sp-btn" id="br-word">{t('Download Word draft','نزّل مسودة وورد')}</button>
         <button type="button" class="br-link" id="br-print">{t('Print','اطبع')}</button>
        </div>
        <div id="br-download-note" role="status"></div>
      </div>
    </div>
  </section>
</div>
<div id="br-fallback"><p>{t('The interactive draft needs JavaScript. You can also use the editable scope template.','تحتاج المسودة التفاعلية إلى جافاسكربت. يمكنك كذلك استخدام نموذج نطاق العمل.')}</p><a href="{prefix}templates/#scope">{t('Open the scope template','افتح نموذج نطاق العمل')}</a></div>
<section class="br-next-tools"><h2>{t('Follow up with the team','تابع مع الفريق')}</h2>
 <div id="br-route"><a href="{prefix}workbooks/#rfi">{t('Explore the market with an RFI','استطلع السوق بطلب معلومات')}</a>
 <a href="{prefix}templates/#scope">{t('Define the scope','حدّد النطاق')}</a></div>
</section>
<details class="br-method"><summary>{t('How the suggested route works','كيف نحدّد الخطوة المقترحة؟')}</summary>
 <p>{t('Review notice terms first for a renewal. For a new need, clarify the scope before screening potential sources. When supply is uncertain, start with market research. Test any claim that only one supplier can deliver.','في التجديد، راجع شروط الإشعار أولًا. للاحتياج الجديد، وضّح النطاق قبل حصر المورّدين. ابدأ باستطلاع السوق إذا لم تتّضح البدائل. اختبر أي ادعاء بأن التنفيذ محصور بمورّد واحد.')}</p>
 <p>{t('For comparable goods, prepare a request for quotation. For services with different delivery methods, prepare a request for proposal. Use your organization’s rules for thresholds, approvals and the final method.','للسلع القابلة للمقارنة، أعدّ طلب عرض سعر. وللخدمات التي تختلف طرق تنفيذها، أعدّ طلب تقديم عروض. ارجع إلى قواعد جهتك بشأن الحدود المالية والموافقات والأسلوب النهائي.')}</p>
 <a href="{prefix}contact/?topic=consulting">{t('Discuss a sourcing decision','ناقش قرار التوريد')}</a>
</details>'''
