"""One-item savings review. The initial view follows the worked example in the scorecard guide."""

FIELDS=(
    ('base','Previous unit price','سعر الوحدة السابق','100'),
    ('price','Agreed unit price','سعر الوحدة المتفق عليه','90'),
    ('forecast','Forecast units','الكمية المتوقّعة','1000'),
    ('units','Actual units, all sources','الكمية الفعلية من جميع المصادر','800'),
    ('other','Of those, units bought outside the contract','منها وحدات مشتراة خارج العقد','0'),
    ('contract','Invoiced under the contract','قيمة الفواتير ضمن العقد','72000'),
    ('outside','Invoiced outside the contract','قيمة الفواتير خارج العقد','0'),
    ('freight','Extra freight','الشحن الإضافي','0'),
    ('setup','Setup and switching costs','تكاليف التهيئة والانتقال','2000'),
    ('ledger','Independent total from Finance','الإجمالي المستقل من الإدارة المالية','74000'),
)
STEPS=(
    ('plan','Forecast saving','الوفر المتوقع','10000.00',0,10000),
    ('volume','Quantity change','تغيّر الكمية','-2000.00',10000,8000),
    ('billing','Contract price difference','فرق الفوترة داخل العقد','0.00',8000,8000),
    ('route','Outside purchases','الشراء خارج العقد','0.00',8000,8000),
    ('extra','Extra freight','الشحن الإضافي','0.00',8000,8000),
    ('transition','Setup and switching','التهيئة والانتقال','-2000.00',8000,6000),
    ('net','Net difference','صافي الفرق','6000.00',0,6000)
)


def render(ar):
    t=lambda en,arabic:arabic if ar else en
    path='/ar/' if ar else '/'
    digits=lambda value:str(value).translate(str.maketrans('0123456789.,','٠١٢٣٤٥٦٧٨٩٫٬')) if ar else str(value)
    money=lambda value:f'<bdi dir="ltr">{digits(format(value,",.2f"))}</bdi> '+t('SAR','ريال') if ar else f'SAR <bdi dir="ltr">{value:,.2f}</bdi>'
    def button(k,en,arabic,style='sp-ghost'):
        return f'<button type="button" class="{style}" id="sc-{k}">{t(en,arabic)}</button>'
    def field(i):
        k,en,arabic,value=FIELDS[i]
        q=k in ('units','other','forecast')
        unit=t('units','وحدة') if q else t('SAR','ريال')
        return f'''<div class="sc-field">
           <label for="sc-{k}">{t(en,arabic)}</label>
           <div><input id="sc-{k}" type="text" dir="ltr" autocomplete="off" spellcheck="false"
             inputmode="{'numeric' if q else 'decimal'}" value="{digits(value)}"
             aria-describedby="sc-unit-{k} sc-err-{k}{' sc-ledger-note' if k=='ledger' else ''}">
             <span id="sc-unit-{k}">{unit}</span></div>
           <bdi class="sc-paper-value" dir="ltr" id="sc-paper-{k}">{digits(format(int(value),"," if q else ",.2f"))}</bdi>
           <p class="sc-error" id="sc-err-{k}"></p>
        </div>'''
    def row(item):
        k,en,arabic,value,left,right=item
        sign='−' if value.startswith('-') else ''
        shown=digits(f'{abs(float(value)):,.2f}')
        x=20+min(left,right)*.096
        width=abs(left-right)*.096
        style='total' if k in ('plan','net') else 'minus' if sign else 'flat'
        return f'''<li id="sc-step-{k}" data-tone="{style}">
          <span>{t(en,arabic)}</span>
          <svg viewBox="0 0 1000 36" preserveAspectRatio="none" aria-hidden="true" focusable="false">
             <line x1="20" x2="20" y1="0" y2="36" class="sc-axis"></line>
             <rect x="{x:g}" y="6" width="{width:g}" height="24" rx="3"></rect>
             <line x1="{20+right*.096:g}" x2="{20+right*.096:g}" y1="2" y2="34" class="sc-cap"></line>
          </svg>
          <bdi dir="ltr">{sign}{shown}</bdi>
        </li>'''
    def heading(i,en,arabic):
        return f'<legend><span aria-hidden="true">{digits(i)}</span>{t(en,arabic)}</legend>'

    return f'''
      <p class="sc-paper-title">{t("Savings review · SAR before VAT · One item and one period","مطابقة الوفورات · ريال قبل الضريبة · صنف واحد وفترة واحدة")}</p>
      <div id="sc-launch" class="sc-controls">
        {button('new','Use my figures','أدخل أرقامي','sp-btn')}
        {button('mixed','Try a billing gap','جرّب فرقًا في الفوترة')}
        {button('reset','Original example','المثال الأصلي','sc-link')}
        <a href="#reconciliation">{t("See the calculation","اعرض الحساب")}</a>
      </div>
      <div class="sc-overview" id="sc-overview" tabindex="-1">
        <div>
         <span id="sc-mode">{t('Worked example','مثال تطبيقي')}</span>
         <h2 id="sc-headline">{t("Estimated net saving","صافي الوفر التقديري")}</h2>
         <strong id="sc-net">{money(6000)}</strong>
        </div>
        <div>
          <p id="sc-gap">{t("SAR 4,000.00 below the gross forecast.","أقل من التقدير الإجمالي بمقدار ٤٬٠٠٠٫٠٠ ريال.")}</p>
          <p id="sc-result">{t("The totals agree. Confirm the scope and quantities against the source records.",
            "الإجماليان متطابقان. تأكّد من تطابق النطاق والكميات مع المستندات الأصلية.")}</p>
        </div>
      </div>
      <div class="sc-guide" id="sc-help">
        <p>{t("Use one comparable item and one period. Enter amounts in SAR before VAT, net of returns and credits. Figures stay in this tab.",
           "قارن صنفًا واحدًا للفترة نفسها. أدخل صافي المبالغ بالريال قبل الضريبة بعد حسم المرتجعات والإشعارات الدائنة. تبقى الأرقام في علامة التبويب هذه.")}</p>
        <p id="sc-fallback">{t("JavaScript runs the interactive check. You can still follow the example and calculation below.",
           "يحتاج الحساب التفاعلي إلى جافاسكربت. يمكنك تتبّع المثال وطريقة الحساب أدناه.")}</p>
      </div>
      <div class="sc-layout">
        <section class="sc-inputs" aria-label="{t('Source figures','الأرقام المصدرية')}">
          <textarea hidden id="sc-source" autocomplete="off" aria-label="{t("Example identifier","رمز المثال")}">example</textarea>
          <fieldset id="sc-award" tabindex="-1">
           {heading(1,'At award','عند الترسية')}
           <p>{t('Match the specification, unit and normal delivery terms. Keep any avoided price increase separate.',
                 'وحّد المواصفات والوحدة وشروط التسليم المعتادة. افصل الزيادة السعرية المتجنّبة.')}</p>
           <div class="sc-pair">{field(0)}{field(1)}</div>{field(2)}
          </fieldset>
          <fieldset>
           {heading(2,'Purchases in the period','مشتريات الفترة')}
           <p>{t("Classify every unit first. If any purchase is still unverified, leave the scope unchecked.",
                 "صنّف كل الكميات أولًا. إذا لم تتحقّق من أي عملية شراء، فاترك خانة تأكيد النطاق فارغة.")}</p>
           {field(3)}{field(4)}
           <p id="sc-covered">{t("Units under contract · 800","عدد الوحدات ضمن العقد · ٨٠٠")}</p>
           {field(5)}{field(6)}
          </fieldset>
          <fieldset>
            {heading(3,'Additional costs','التكاليف الإضافية')}
            <p>{t("Include only costs for this period that are absent from the two invoice totals. Enter 0 for none.",
                  "أضف فقط تكاليف الفترة غير المشمولة في إجمالي الفواتير أعلاه. أدخل صفرًا عند عدم وجود تكلفة.")}</p>
            {field(7)}{field(8)}
          </fieldset>
          <fieldset id="sc-control">
            {heading(4,'Independent check','المطابقة المستقلة')}
            <p id="sc-ledger-note">{t("Compare with a separate ledger total for the same purchases and extra costs. Leave blank if unavailable.",
                      "استخدم إجماليًا مستقلًا من السجل المالي للمشتريات نفسها والتكاليف الإضافية. اتركه فارغًا إذا لم يتوفر.")}</p>
            {field(9)}
            <label class="sc-scope"><input type="checkbox" id="sc-scope" autocomplete="off">
             <span>{t("I checked the baseline, period, quantities, costs and contract status against the records.",
              "راجعت أساس المقارنة والفترة والكميات والتكاليف وحالة التعاقد بالرجوع إلى المستندات.")}</span></label>
            <p class="sc-small">{t("Changing any figure clears this check.","يُلغي تغيير أي رقم هذا التأكيد.")}</p>
          </fieldset>
          {button('review','Review the difference','راجع الفرق','sp-btn')}
          <div role="status" id="sc-notice" aria-atomic="true"></div>
        </section>
        <section id="reconciliation" aria-labelledby="sc-title">
          <div class="sc-chart">
            <h2 id="sc-title" tabindex="-1">{t("From forecast to invoices","من التوقّع إلى الفواتير")}</h2>
            <p id="sc-caption">{t("SAR before VAT. Positive changes add to the saving. Negative changes reduce it.",
              "بالريال قبل الضريبة. تزيد القيم الموجبة الوفر وتخفضه القيم السالبة.")}</p>
            <ol role="list" id="sc-bars" aria-describedby="sc-caption">{''.join(map(row,STEPS))}</ol>
            <div id="sc-wait" hidden>
             <p>{t("Complete the highlighted fields to compare the totals.","أكمل الحقول المحددة لمقارنة الإجماليين.")}</p>
             {button("correct","Go to first issue","انتقل إلى أول خطأ","sc-link")}
            </div>
            <div id="sc-checks">
              <h3>{t("Check the total","طابق الإجمالي")}</h3>
              <dl>
                <dt>{t("Actual units at the previous price","الكمية الفعلية بالسعر السابق")}</dt><dd id="sc-prior">{money(80000)}</dd>
                <dt>{t("Invoices and extra costs","الفواتير والتكاليف الإضافية")}</dt><dd id="sc-recorded">{money(74000)}</dd>
                <dt>{t("Finance total","الإجمالي من الإدارة المالية")}</dt><dd id="sc-total">{money(74000)}</dd>
                <dt>{t("Difference from Finance","الفرق عن الإجمالي المالي")}</dt><dd id="sc-delta">{money(0)}</dd>
              </dl>
              <p id="sc-check">{t("The totals agree. Confirm the scope and quantities against the source records.",
                "الإجماليان متطابقان. تأكّد من تطابق النطاق والكميات مع المستندات الأصلية.")}</p>
              <h3>{t("Next review","ما الذي يستحق المراجعة؟")}</h3>
              <ul id="sc-next">
                <li>{t("Actual demand was lower than planned. A drop in volume is not a price saving.",
                      "الكمية الفعلية دون المتوقّع. انخفاض الكمية لا يُعدّ وفرًا في السعر.")}</li>
                <li>{t("Confirm the fees belong to this period and were included only once.",
                      "تحقّق من أن الرسوم تخص الفترة نفسها وأنها احتُسبت مرة واحدة.")}</li>
              </ul>
              <p class="sc-small" id="sc-policy">{t("These are estimates. Ask Finance to validate the basis and confirm any amount for reporting.",
                 "الأرقام تقديرية. راجع أسس الاحتساب مع الإدارة المالية قبل اعتماد أي مبلغ في التقارير.")}</p>
              <div class="sc-controls">{button('csv','Download CSV','نزّل ملف CSV','sp-btn')}{button('print','Print review','اطبع المراجعة')}</div>
              <a class="sc-edit" href="#sc-award">{t("Edit figures","عدّل الأرقام")}</a>
            </div>
          </div>
          <details class="sc-guide" id="sc-method">
            <summary>{t("How the figures reconcile","كيف تتطابق الأرقام؟")}</summary>
            <p>{t("The gross forecast is the previous unit price less the agreed price, multiplied by planned units. Apply the same price difference to the change in units to isolate the volume effect.",
             "التقدير الإجمالي هو فرق السعر السابق والمتفق عليه مضروبًا في الكمية المتوقعة. نضرب فرق السعر نفسه في تغيّر الكمية لعزل أثرها.")}</p>
            <p>{t("For each group of purchases, compare its actual units at the agreed price with its invoice total. Then deduct extra freight and setup costs. The agreed rate is a reference for outside purchases. It may not have been available to them.",
             "لكل مجموعة مشتريات نطرح إجمالي الفواتير من قيمة الكمية الفعلية بالسعر المتفق عليه. ثم نخصم الشحن الإضافي وتكاليف الانتقال. سعر العقد مرجع للمقارنة وقد لا ينطبق على المشتريات الخارجية.")}</p>
            <p>{t("The same result must equal actual units at the prior price less all entered costs. The Finance gap equals those costs minus the independent total. A match cannot establish completeness or approval.",
             "يجب أن تساوي النتيجة قيمة الكمية الفعلية بالسعر السابق مطروحًا منها جميع التكاليف المدخلة. فرق المطابقة هو التكاليف المدخلة ناقص الإجمالي المالي المستقل. لا يثبت التطابق اكتمال السجلات أو اعتمادها.")}</p>
            <p>{t("Enter up to one million whole units and SAR 1 million per unit. Cost totals may reach SAR 1 trillion each and the independent total SAR 4 trillion. Use up to two decimal places. Net credits that make a total negative need separate review.",
             "الحد الأعلى مليون وحدة صحيحة ومليون ريال للوحدة. يصل كل إجمالي تكلفة إلى تريليون ريال والإجمالي المستقل إلى أربعة تريليونات، بمنزلتين عشريتين كحد أقصى. راجع أي صافي دائن ينتج عنه مبلغ سالب على حدة.")}</p>
            <a href="{path}guides/scorecards/">{t("Read the original example","اقرأ المثال الأصلي")}</a> ·
            <a href="{path}workbench/#tools-savings">{t("Calculate avoided increases separately","احسب الزيادات المتجنّبة على حدة")}</a>
          </details>
        </section>
      </div>
    '''
