"""An English–Arabic wording check for short, non-confidential excerpts."""
from html import escape

EXAMPLE=('The supplier must deliver 300 kits by day 10.', 'يجوز للمورّد إرسال ٣٠٠ طقم في اليوم الثاني عشر.')


def render(ar):
    t=lambda en,arabic:arabic if ar else en
    prefix='/ar/' if ar else '/'

    def field(key,title,lang,direction,value):
        return f'''<div class="wd-field">
          <div class="wd-label"><label for="wd-{key}">{title}</label>
            <span id="wd-length-{key}">{t(str(len(value))+' / 1,200',str(len(value)).translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩'))+' من ١٬٢٠٠')}</span></div>
          <textarea id="wd-{key}" dir="{direction}" lang="{lang}" rows="2" translate="no"
              aria-describedby="wd-limit wd-length-{key} wd-error-{key}" spellcheck="false" autocapitalize="off"
              autocomplete="off" autocorrect="off">{escape(value)}</textarea>
          <p id="wd-error-{key}" class="wd-error"></p>
        </div>'''

    return f'''
    <section class="wd-panel" aria-labelledby="wd-title">
      <div class="wd-heading">
        <h2 id="wd-title">{t("Example clause","بند تجريبي")}</h2>
        <button type="button" id="wd-clear" class="wd-link">{t("Clear both","امسح النصّين")}</button>
      </div>
      <p id="wd-limit">{t("Remove names and sensitive details. Text stays in this tab.",
                          "أزل الأسماء والبيانات الحساسة. يبقى النص في علامة التبويب هذه.")}</p>
      <div class="wd-columns">
       {field('en',t("English","النص الإنجليزي"),'en','ltr',EXAMPLE[0])}
       {field('ar',t("Arabic","النص العربي"),'ar','rtl',EXAMPLE[1])}
      </div>
      <input type="checkbox" id="wd-checked" hidden autocomplete="off" aria-label="{t('Reviewed input','تمت مراجعة المدخلات')}">
      <div class="wd-actions">
        <button type="button" class="sp-btn" id="wd-check">{t("Compare wording","قارن الصياغتين")}</button>
        <button type="button" class="wd-link" id="wd-reset" hidden>{t("Load the example","حمّل المثال")}</button>
      </div>
      <div id="wd-notice" role="status" aria-atomic="true"></div>
      <div id="wd-fallback">
        <p>{t("The example changes an obligation to permission, delivery to dispatch, and day 10 to day 12. To check other wording here, enable JavaScript.",
              "تحوّل الالتزام في المثال إلى إذن، والتسليم إلى إرسال، واليوم العاشر إلى اليوم الثاني عشر. فعّل جافاسكربت لمقارنة نصوص أخرى.")}</p>
      </div>
    </section>
    <section id="wd-results" aria-labelledby="wd-result" hidden>
      <div class="wd-heading">
        <h2 id="wd-result" tabindex="-1"></h2>
        <button type="button" id="wd-back" class="wd-link">{t("Edit excerpts","عدّل النصّين")}</button>
      </div>
      <p id="wd-summary"></p>
      <label class="wd-switch" hidden id="wd-switch"><input type="checkbox" id="wd-context"><span>{t("Show surrounding words","أظهر الكلمات المحيطة")}</span></label>
      <div id="wd-list"></div>
      <section class="wd-next" aria-labelledby="wd-next">
        <h3 id="wd-next">{t("Questions for the reviewer","أسئلة للمراجع")}</h3>
        <p>{t("Share just the questions. Your excerpts and figures stay out of the file and clipboard.",
              "شارك الأسئلة فقط. لا تتضمن النسخة المنسوخة أو الملف أي نص أو رقم أدخلته.")}</p>
        <ol id="wd-questions"></ol>
        <div class="wd-actions">
          <button type="button" class="sp-btn" id="wd-copy">{t("Copy questions","انسخ الأسئلة")}</button>
          <button type="button" class="sp-ghost" id="wd-save">{t("Save questions (.txt)","احفظ الأسئلة (TXT)")}</button>
        </div>
      </section>
    </section>
    <aside class="wd-limit">
      <h2>{t("What still needs a human check","ما الذي يحتاج إلى مراجعتك؟")}</h2>
      <p>{t("These rules spot common terms and figures. They cannot translate a clause, verify legal meaning or decide which language governs.",
            "ترصد القواعد بعض الألفاظ والأرقام الشائعة. ولا تترجم البند أو تتحقّق من معناه القانوني أو تحدّد اللغة المعتمدة عند الاختلاف.")}</p>
      <details id="wd-scope">
        <summary>{t("What the rules look for","ما الذي تبحث عنه الأداة؟")}</summary>
        <ul>
        <li>{t("Common buyer and supplier terms, obligations, permissions and actions such as dispatch, delivery, receipt, acceptance and payment.",
               "ألفاظ شائعة للمشتري والمورّد والإلزام والإذن، وأفعال مثل الشحن والتسليم والاستلام والقبول والسداد.")}</li>
        <li>{t("Day numbers, periods, common units, percentages and amounts labeled SAR, USD or EUR. Check dates, currency symbols, separators and any amount written in words yourself.",
               "أرقام الأيام والمدد وبعض وحدات القياس والنسب والمبالغ بالريال السعودي والدولار الأمريكي واليورو. راجع بنفسك التواريخ ورموز العملات والفواصل والمبالغ المكتوبة بالحروف.")}</li>
        <li>{t("One clause at a time. Repeated terms, conditions and unlabeled figures need context. Similar words may belong to different parties or refer to different events. Missing matches may be a gap in the rules.",
               "قارن بندًا واحدًا في كل مرة. راجع سياق الألفاظ المكرّرة والشروط والأرقام بلا وحدات. قد تخص الألفاظ المتشابهة أطرافًا أو أحداثًا مختلفة، وقد تفوت الأداة عبارة موجودة في النص.")}</li>
        <li>{t("Read both originals in full, including defined terms, exceptions, amendments and attachments. Ask an authorized bilingual reviewer to resolve any uncertainty before relying on either version.",
               "اقرأ الأصلين كاملين بما فيهما التعريفات والاستثناءات والتعديلات والمرفقات. أحِل أي غموض إلى مراجع مختص باللغتين قبل الاعتماد على أي نسخة.")}</li>
        </ul>
        <a href="{prefix}practice/#clauses">{t("Try the guided exercise","جرّب التمرين الإرشادي")}</a>
      </details>
    </aside>'''
