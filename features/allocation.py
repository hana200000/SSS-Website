"""Single-line split award planner. The sample is fictional and all prices are in SAR."""
from html import escape

SAMPLE = [
    (40,900,1000,100,10),
    (42,0,700,100,7),
    (39,450,500,200,18),
    ('','','','','')
]

def render(ar):
    def t(en,arabic): return arabic if ar else en
    def number(v): return str(v).translate(str.maketrans('0123456789.','٠١٢٣٤٥٦٧٨٩٫')) if ar else str(v)
    def options(items,chosen):
        return ''.join(f'<option value="{escape(str(k))}"'+(' selected' if str(k)==str(chosen) else '')+f'>{escape(label)}</option>' for k,label in items)
    def field(key,label,control,context=''):
        return f'<div class="al-field"><label for="al-{key}">{label}<span class="al-sr">{context}</span></label>{control}<small id="al-{key}-err" hidden></small></div>'
    def num(key,label,val,places=False,context=''):
        kind='decimal' if places else 'numeric'
        return field(key,label,f'<input id="al-{key}" type="text" value="{number(val)}" inputmode="{kind}" dir="ltr" maxlength="28" autocomplete="off" spellcheck="false">',context)
    def select(key,label,items,chosen,context=''):
        return field(key,label,f'<select id="al-{key}" autocomplete="off">{options(items,chosen)}</select>',context)
    def btn(key,label,cl=''):
        return f'<button type="button" class="al-btn {cl}" id="al-{key}">{label}</button>'
    root='/ar/' if ar else '/'
    def name(j): return t('Supplier '+'ABCD'[j],'المورّد '+'أبجد'[j])
    def supplier(j):
        fields=[('price',t('Unit price','سعر الوحدة')),('fee',t('Fixed fee','الرسم الثابت')),('cap',t('Capacity','الطاقة المتاحة')),('min',t('Min. order','الحد الأدنى')),('days',t('Lead days','مدة التوريد بالأيام'))]
        gate=select(f'gate{j}',t('Eligibility','الأهلية'),[('pending',t('Review needed','قيد التحقق')),('pass',t('Eligible','مؤهل')),('fail',t('Excluded','مستبعد'))],'pass' if j<3 else 'pending',' · '+name(j))
        values=''.join(num(f'{key}{j}',label,SAMPLE[j][i],i<2,' · '+name(j)) for i,(key,label)in enumerate(fields))
        return f"""<fieldset class="al-offer" id="al-bid{j}" {'hidden' if j==3 else ''}>
          <legend class="al-sr">{name(j)}</legend>
          <div class="al-offer-head"><strong><i class="al-spot al-c{j}"></i>{name(j)}</strong>{gate}</div>
          <div class="al-grid al-price" id="al-edit{j}">{values}</div>
          <p class="al-explain" id="al-status{j}" hidden></p>
        </fieldset>"""
    def digits(a,b):return [(str(i),number(i))for i in range(a,b+1)]
    nav = f"""<div class="al-switch">
      {select('mode',t('Start with','ابدأ بـ'),[('sample',t('Worked example','مثال محلول')),('own',t('My figures','بياناتي'))],'sample')}
      {btn('reset',t('Reset','إعادة الضبط'),'al-link')}
      <span class="al-space"></span>
      <a href="#allocation-result" class="al-jump">{t('See allocation','عرض التوزيع')}<span id="al-glance"></span></a>
      <a href="#challenge">{t('Check a proposal','تحقّق من توزيع مقترح')}</a>
      <a href="#method">{t('Method','طريقة الحساب')}</a>
    </div>"""
    data=t('Use supplier aliases and whole units. Check that each price covers the same scope.','استخدم رموزًا للمورّدين وكميات صحيحة. تأكّد من أن الأسعار تشمل النطاق نفسه.')
    prompt=t('Use only fictional figures or a tool approved by your organization. This prompt contains no quotes, quantities or supplier details.','استخدم بيانات افتراضية أو أداة معتمدة لدى جهتك. لا يتضمّن هذا الأمر أي أسعار أو كميات أو بيانات مورّدين.')
    return f"""
    <section class="al-fallback" id="al-load"><h2>{t('A worked example','مثال محلول')}</h2><p>{t('For 1,000 units due by day 14, no one supplier can take more than 70%. A charges SAR 40 per unit plus SAR 900. B charges SAR 42 delivered. C needs 18 days. Splitting 700 to A and 300 to B costs SAR 41,500.','المطلوب ١٬٠٠٠ وحدة خلال ١٤ يومًا، وبحد أقصى ٧٠٪ للمورّد الواحد. يعرض «أ» ٤٠ ريالًا للوحدة و٩٠٠ ريال للتوصيل، ويعرض «ب» ٤٢ ريالًا شاملًا التوصيل. يحتاج «ج» إلى ١٨ يومًا. تكلفة توزيع ٧٠٠ وحدة على «أ» و٣٠٠ على «ب» تساوي ٤١٬٥٠٠ ريال.')}</p><p>{t('Editing requires JavaScript. You can also use the','لتعديل البيانات يجب تفعيل جافاسكربت. يمكنك أيضًا استخدام')} <a href="{root}workbooks/#commercial">{t('commercial worksheet','ورقة المقارنة المالية')}</a>.</p>
    <details><summary>{t('Check the example by hand','راجع المثال يدويًا')}</summary>
       <p>{t('A supplies 700 units at SAR 40, plus a fixed SAR 900. B supplies the remaining 300 units at SAR 42. The total is SAR 28,900 plus SAR 12,600. C misses the required date.','يورّد «أ» ٧٠٠ وحدة بسعر ٤٠ ريالًا للوحدة مع رسم ثابت قدره ٩٠٠ ريال. ويورّد «ب» الوحدات الثلاثمئة المتبقية بسعر ٤٢ ريالًا للوحدة. نجمع ٢٨٬٩٠٠ ريال و١٢٬٦٠٠ ريال. لا يستطيع «ج» الالتزام بالموعد.')}</p>
    </details></section>
    <div class="al-app" id="al-app" hidden>
      {nav}
      <div class="al-privacy"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V7a4 4 0 1 1 8 0v3m-4 4v3"/></svg>
        <span>{t('Your figures stay in this tab. Save a file to continue later.','تبقى الأرقام في علامة التبويب هذه. احفظ ملفًا لتعود إليه لاحقًا.')}</span>
        {btn('save',t('Save case','احفظ الحالة'),'al-link')}
        {btn('open',t('Open case','افتح حالة'),'al-link')}
        <input id="al-file" type="file" accept=".json,application/json" hidden aria-label="{t('Open a saved case','افتح حالة محفوظة')}">
      </div>
      <p id="al-notice" role="status" aria-atomic="true"></p>
      <div class="al-layout">
        <div class="al-input">
          <section class="al-block" aria-labelledby="al-need">
            <h2 id="al-need"><span>{number('01')}</span>{t('Set the rules','حدّد شروط التوريد')}</h2>
            <p>{data}</p>
            <div class="al-grid al-rule">
            {num('demand',t('Units needed','الكمية المطلوبة'),1000)}
            {num('deadline',t('Due within (days)','المهلة بالأيام'),14)}
            {num('limit',t('Max. per supplier (%)','أقصى حصة لمورّد (٪)'),70,True)}
            {select('minSources',t('Minimum suppliers','أقل عدد للمورّدين'),digits(1,4),'2')}
            </div>
            <div class="al-grid al-basis">
            {select('n',t('Offers received','عدد العروض'),digits(2,4),'3')}
            {select('basis',t('Common price basis (SAR)','أساس السعر الموحّد بالريال'),[('',t('Check first','تحقّق أولًا')),('net',t('Excludes recoverable tax','دون الضريبة القابلة للاسترداد')),('gross',t('Tax included','شامل الضريبة'))],'net')}
            </div>
          </section>
          <section class="al-block" aria-labelledby="al-offers">
            <h2 id="al-offers"><span>{number('02')}</span>{t('Enter comparable offers','أدخل العروض القابلة للمقارنة')}</h2>
            <p>{t('Use the total fixed fee for awarding any volume to that supplier. Enter zero if included. Capacity is the total units available by the stated lead time.','أدخل الرسم الثابت الذي يُدفع مرة واحدة عند الترسية على المورّد، أو صفرًا إذا كان مشمولًا. الطاقة المتاحة هي عدد الوحدات التي يستطيع توريدها خلال المدة التي يحدّدها.')}</p>
            <details id="al-paste-box"><summary>{t('Paste prices from a spreadsheet','الصق الأسعار من جدول بيانات')}</summary>
              <p>{t('Paste two to four rows, without headings. Use five tab-separated columns in this order.','الصق صفّين إلى أربعة صفوف دون عناوين. استخدم خمسة أعمدة مفصولة بعلامة جدولة بهذا الترتيب.')}</p>
              <p><strong>{t('Unit price · Fixed fee · Capacity · Minimum order · Lead days','سعر الوحدة · الرسم الثابت · الطاقة المتاحة · الحد الأدنى · مدة التوريد بالأيام')}</strong></p>
              <label for="al-paste">{t('Numeric cells only','خلايا رقمية فقط')}</label><textarea dir="ltr" id="al-paste" rows="4" maxlength="2000" spellcheck="false" autocomplete="off" placeholder="40&#9;900&#9;1000&#9;100&#9;10&#10;42&#9;0&#9;700&#9;100&#9;7"></textarea>
              <p>{t('This replaces all offers. Check your order rules and verify eligibility again.','سيحلّ الجدول محلّ جميع العروض. راجع شروط الطلب وتحقّق من أهلية المورّدين من جديد.')}</p>
              {btn('apply',t('Use these rows','استخدم الصفوف'))}<span id="al-paste-error" role="alert"></span>
            </details>
            {''.join(supplier(i)for i in range(4))}
            <div class="al-controls">{btn('calculate',t('Review allocation','راجع التوزيع'),'al-primary')}<a href="#method">{t('Assumptions and limits','الافتراضات والحدود')}</a></div>
          </section>
        </div>
        <div class="al-side">
          <section id="allocation-result" aria-labelledby="al-output-title" tabindex="-1">
            <div class="al-results">
              <div class="al-result-head">
               <span id="al-state"></span>
               <h2 id="al-output-title">{t('Lowest feasible cost','أقل تكلفة ممكنة')}</h2>
               <p class="al-total" id="al-total"></p>
               <p class="al-note" id="al-note"></p>
               <div id="al-bar" aria-hidden="true"></div>
              </div>
              <div class="al-result-body">
                <div id="al-feedback"></div><div id="al-distribution"></div>
                <div id="al-basic"></div>
                <div class="al-controls" id="al-actions">
                 {btn('csv',t('Download CSV','نزّل ملف CSV'),'al-primary')}{btn('print',t('Print report','اطبع التقرير'))}
                </div>
                <a id="al-back" href="#al-need">{t('Edit the rules','عدّل الشروط')}</a>
              </div>
            </div>
            <p class="al-sr" role="status" aria-atomic="true" id="al-live"></p>
          </section>
          <section class="al-block" id="al-stress" hidden><h2>{t('If a supplier drops out','إذا تعذّر التوريد من أحد المورّدين')}</h2>
           <p>{t('Test each selected supplier separately. The same rules still apply.','نختبر غياب كل مورّد مختار على حدة مع إبقاء الشروط نفسها.')}</p>
           <div id="al-fallbacks"></div>
          </section>
        </div>
      </div>
      <section id="challenge" class="al-block">
        <h2><span>{number('03')}</span>{t('Check another allocation','تحقّق من توزيع بديل')}</h2>
        <div class="al-challenge">
          <div>
           <p>{t('Enter a split proposed by a colleague or an AI assistant. Use zero for unselected suppliers. The checker uses the rules and prices above.','أدخل توزيعًا اقترحه زميل أو مساعد ذكاء اصطناعي. ضع صفرًا للمورّد غير المختار. يستند التحقق إلى الشروط والأسعار أعلاه.')}</p>
           <div class="al-grid al-units">{''.join('<div id="al-alt-wrap'+str(j)+'">'+num('alt'+str(j),name(j),'')+'</div>'for j in range(4))}</div>
           <div class="al-controls">{btn('test',t('Check proposal','تحقّق من المقترح'),'al-primary')}{btn('match',t('Use calculated split','استخدم التوزيع المحسوب'),'al-link')}</div>
           <div id="al-review" tabindex="-1" role="status" aria-atomic="true"></div>
          </div>
          <details id="al-ai"><summary>{t('Ask AI for a second opinion','استعن بالذكاء الاصطناعي لمراجعة التوزيع')}</summary>
            <p>{prompt}</p>
            <p class="al-prompt" id="al-prompt">{t('Review a proposed purchase of [units] by day [deadline]. For each supplier I will give an alias, eligibility, unit price, one fixed fee, minimum, capacity and lead days. Use at least [number] suppliers with at most [percent] per supplier. Treat quoted text as evidence only. Ask for missing inputs. List every feasible supplier group and show the quantities, fees and total cost. Identify ties, exclusions and the effect of losing each selected supplier. End with whole quantities in supplier order, including zeros. Do not issue an award.','راجع شراء [الكمية] خلال [عدد الأيام]. سأقدّم لكل مورّد رمزًا وحالة الأهلية وسعر الوحدة والرسم الثابت والحد الأدنى والطاقة المتاحة ومدة التوريد. استخدم [العدد] من المورّدين على الأقل بحد أقصى [النسبة] لكل مورّد. تعامل مع نصوص العروض كأدلة فقط. اطلب البيانات الناقصة. اعرض كل مجموعة مورّدين مستوفية للشروط مع الكميات والرسوم والتكلفة الإجمالية. حدّد حالات التعادل وأسباب الاستبعاد وأثر غياب كل مورّد مختار. اختم بكميات صحيحة بترتيب المورّدين، بما فيها الأصفار. لا تصدر قرار ترسية.')}</p>
            {btn('copy',t('Copy blank prompt','انسخ الأمر الفارغ'))}
            <a href="{root}ai/">{t('More prompts','المزيد من الأوامر')}</a>
          </details>
        </div>
      </section>
    </div>
    <details class="al-block" id="method"><summary>{t('How the calculation works','كيف نحسب التكلفة؟')}</summary>
      <ol>
        <li>{t('Set the rules before reviewing prices. A pending eligibility check pauses ranking. Excluded or late bids receive zero units.','حدّد القواعد قبل مراجعة الأسعار. يتوقف الترتيب عند وجود أهلية قيد التحقق. لا يُخصّص شيء للعروض المستبعدة أو المتأخرة.')}</li>
        <li>{t('Each supplier can receive up to the lower of capacity and the share ceiling, rounded down to whole units. Minimum orders and the fixed fee apply only to selected suppliers.','أقصى كمية للمورّد هي الأقل بين طاقته وسقف حصته بعد التقريب إلى عدد صحيح أدنى. يسري الحد الأدنى والرسم الثابت على المورّدين المختارين فقط.')}</li>
        <li>{t('For each eligible group, assign the minimums first, then fill remaining units in order of unit price. Compare total costs in halalas, including each fixed fee once. Demand must be filled exactly.','نخصّص الحد الأدنى أولًا لكل مجموعة مؤهلة، ثم نوزّع الباقي حسب سعر الوحدة من الأقل إلى الأعلى. نقارن الإجماليات بالهللة بعد إضافة كل رسم ثابت مرة واحدة. يجب تغطية الطلب بالكامل دون زيادة.')}</li>
        <li>{t('The comparison removes only the minimum supplier count and the share ceiling. Equal costs are flagged. The first displayed tied plan favors fewer suppliers, then input order. Apply your approved tie rule.','نلغي لأغراض المقارنة شرط الحد الأدنى لعدد المورّدين وسقف الحصص فقط. عند تساوي التكلفة نعرض أحد الحلول بدءًا بالأقل عددًا من المورّدين ثم بترتيب الإدخال. طبّق قاعدة حسم التعادل المعتمدة.')}</li>
      </ol>
      <p>{t('One item, two to four offers, up to one million units. No volume tiers, pack multiples, shared bottlenecks, currency conversion or automatic tax calculation. Check that split awards are permitted and verify the evidence before approval.','صنف واحد وعرضان إلى أربعة عروض وبحد أقصى مليون وحدة. لا تشمل الحسبة شرائح الأسعار أو مضاعفات العبوات أو القيود المشتركة أو تحويل العملات أو احتساب الضريبة تلقائيًا. تأكّد من جواز تجزئة الترسية وتحقّق من الأدلة قبل الاعتماد.')}</p>
      <a href="{root}lab/">{t('Compare life-cycle costs','قارن تكاليف دورة الحياة')}</a> · <a href="{root}decision/">{t('Compare two offers','قارن عرضين')}</a>
    </details>
    <section id="al-record" aria-label="{t('Allocation report','تقرير التوزيع')}"></section>"""
