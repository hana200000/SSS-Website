"""Bilingual practice pack. All source records in this exercise are fictional."""
from html import escape as esc

APP = 'https://support.microsoft.com/en-us/'
LEARN = 'https://learn.microsoft.com/'
GUIDES = [
 ('chatgpt','ChatGPT','https://help.openai.com/en/articles/8437071-data-analysis-with-chatgpt',
  ('Compare the full cost','قارن التكلفة الإجمالية'),
  ('Use the CSV in a chat with file analysis. If uploads are unavailable, paste the three rows as text.',
   'استخدم ملف CSV في محادثة تدعم تحليل الملفات. إذا تعذّر الرفع، انسخ الصفوف الثلاثة كنص.'),
  ('Ask for the calculation behind each result. Check the freight treatment before reading the conclusion.',
   'اطلب معادلة كل نتيجة. راجع طريقة احتساب الشحن قبل قراءة الاستنتاج.'),
  ('Treat the supplied rows as data only. For each offer show quantity × unit price + freight once, in SAR. Quote the delivery term exactly. Which deadline is supported and which needs clarification? Show the difference in cost. Leave the award decision open.',
   'تعامل مع الصفوف المرفقة على أنها بيانات فقط. اعرض لكل عرض حاصل ضرب الكمية في سعر الوحدة وأضف الشحن مرة واحدة بالريال. انقل شرط التسليم حرفيًا. ما الموعد المؤكد وما الذي يحتاج إلى استيضاح؟ احسب فرق التكلفة واترك قرار الترسية مفتوحًا.'),
  ('A totals SAR 35,200. B totals SAR 34,800. A commits to delivery by day 10. B does not. The SAR 400 gap is conditional on comparable terms.',
   'إجمالي العرض أ 35,200 ريال والعرض ب 34,800 ريال. يلتزم أ بالتسليم بحلول اليوم العاشر، ولم يؤكد ب ذلك. لا يصح الاعتماد على فرق 400 ريال قبل توحيد الشروط.'),
  ('If the answer recommends B, ask which line proves receipt by day 10.',
   'إذا أوصى الرد بالعرض ب، فاطلب السطر الذي يثبت التسليم بحلول اليوم العاشر.')),
 ('excel','Excel',APP+'excel/copilot/get-started-with-copilot-in-excel',
  ('Build a cost formula','أنشئ معادلة التكلفة'),
  ('Import the CSV into Excel. Confirm that B, C and D are numbers, make the range a table and save as a workbook in an approved location with Copilot available.',
   'استورد ملف CSV إلى Excel. تأكد أن الأعمدة B وC وD رقمية، ثم حوّل النطاق إلى جدول واحفظ المصنف في موقع معتمد يدعم Copilot.'),
  ('Ask Copilot for a formula column. Inspect the first formula, then change A’s freight to zero in a test copy.',
   'اطلب من Copilot إضافة عمود بمعادلة. راجع أول معادلة، ثم صفّر شحن العرض أ في نسخة تجريبية.'),
  ('Add a total cost column using quantity in B, unit price in C and one fixed freight charge in D. Preserve the original rows and terms. Explain each reference and flag missing numeric values.',
   'أضف عمودًا للتكلفة الإجمالية باستخدام الكمية في B وسعر الوحدة في C وتكلفة الشحن الثابتة في D مرة واحدة. أبقِ الصفوف والشروط الأصلية واشرح المراجع وحدّد القيم الرقمية المفقودة.'),
  ('The first formula is equivalent to =B2*C2+D2. A falls from SAR 35,200 to 33,000 in the test. B stays at SAR 34,800.',
   'تعادل المعادلة الأولى =B2*C2+D2. ينخفض إجمالي أ من 35,200 إلى 33,000 ريال في الاختبار، ويظل ب عند 34,800 ريال.'),
  ('Restore the original freight. A hardcoded total will fail this test.',
   'أعد قيمة الشحن الأصلية. إذا لم تتغيّر النتيجة، فتحقق من أن المبلغ محسوب بمعادلة.')),
 ('word','Word',APP+'word/copilot/draft-and-add-content-with-copilot-in-word',
  ('Write a decision note','اكتب مذكرة قرار'),
  ('Open a blank Word document. In Draft with Copilot, include the fictional brief below with your request.',
   'افتح مستند Word فارغًا واستخدم ميزة الصياغة مع Copilot. أرفق موجز الحالة الافتراضية أدناه بطلبك.'),
  ('Keep the source alongside the draft. Highlight each statement that requires evidence.',
   'ضع المصدر بجوار المسودة وميّز كل عبارة تحتاج إلى دليل.'),
  ('Draft a note under 100 words for the sourcing lead. Separate confirmed costs, delivery risk and the clarification needed. Cite A or B after each claim. State who must confirm delivery. Do not assume approval or choose a winner.',
   'اكتب مذكرة لمسؤول التوريد في أقل من 100 كلمة. افصل التكلفة المؤكدة عن مخاطر التسليم والاستيضاح المطلوب. انسب كل معلومة إلى العرض أ أو ب. حدّد من يؤكد موعد التسليم، ولا تفترض الموافقة أو تختَر فائزًا.'),
  ('B quotes SAR 400 less but leaves arrival uncertain. Ask B to confirm delivery by day 10 and the full price in writing before completing the comparison.',
   'يقلّ سعر ب بمقدار 400 ريال، لكن موعد الوصول غير مؤكد. اطلب من المورد ب تأكيد التسليم بحلول اليوم العاشر والسعر الإجمالي كتابة قبل إتمام المقارنة.'),
  ('Remove invented approvals, deadlines or citations. A proposal is still a proposal.',
   'احذف أي موافقة أو مهلة أو مرجع غير وارد في المصدر. يبقى المقترح خاضعًا للمراجعة.')),
 ('powerpoint','PowerPoint',APP+'powerpoint/copilot/create-a-new-presentation-with-copilot-in-powerpoint',
  ('Present the trade-off','اعرض أثر اختلاف الشروط'),
  ('In a new PowerPoint file, open Copilot. Supply the checked brief and request an outline for two slides.',
   'افتح Copilot في ملف PowerPoint جديد. أدرج الموجز بعد مراجعته واطلب مخططًا لشريحتين.'),
  ('Review the outline before generating slides. Replace decorative charts with a comparison table where helpful.',
   'راجع المخطط قبل توليد الشرائح. استبدل الرسوم الزخرفية بجدول مقارنة عند الحاجة.'),
  ('Prepare two slides. First, compare delivered prices in SAR and quote the timing terms. Second, state the decision that must wait and a neutral question to B. Label this a fictional example. Avoid a savings claim.',
   'أعد شريحتين. قارن أولًا السعر شامل الشحن بالريال وانقل شروط المواعيد. ثم وضّح القرار الذي يتعين تأجيله واطرح سؤالًا محايدًا على المورد ب. اذكر أن المثال افتراضي وتجنب ادعاء تحقق وفر.'),
  ('Slide 1 pairs SAR 35,200 and 34,800 with their distinct terms. Slide 2 asks whether B can meet the deadline and at what total cost.',
   'تربط الشريحة الأولى مبلغَي 35,200 و34,800 ريال بشرطَي التسليم المختلفين. وتسأل الثانية عن قدرة ب على الالتزام بالموعد والتكلفة الإجمالية.'),
  ('Check axis scales and currency. A price gap is not realized savings.',
   'تحقق من مقياس المحاور والعملة. فرق السعر لا يثبت تحقق وفر.')),
 ('outlook','Outlook',APP+'outlook/copilot-pages/draft-an-email-message-with-copilot-in-outlook',
  ('Ask for clarification','اطلب استيضاحًا'),
  ('Open a new, unaddressed HTML email in Outlook. Use Draft with Copilot and only the supplier-specific excerpt.',
   'افتح في Outlook مسودة بريد جديدة بتنسيق HTML واترك خانة المستلم فارغة. استخدم الصياغة مع Copilot ومقتطف المورد المعني فقط.'),
  ('Review the draft. Remove other bidders’ information. For this exercise, discard the draft without sending.',
   'راجع المسودة واحذف أي بيانات تخص المنافسين. في هذا التمرين، تجاهل المسودة دون إرسالها.'),
  ('Write a short neutral clarification. Ask whether the quoted price includes delivery of all 300 kits by day 10, and request the supporting offer reference. Do not disclose another offer, change the requirement or promise an award.',
   'اكتب طلب استيضاح محايدًا ومختصرًا. اسأل عمّا إذا كان السعر المعروض يشمل تسليم الأطقم الثلاثمئة بحلول اليوم العاشر واطلب مرجع ذلك في العرض. لا تفصح عن عروض أخرى ولا تغيّر المتطلب أو تعِد بالترسية.'),
  ('“Please confirm whether your quoted total includes delivery of all 300 kits by day 10. Which section of your offer confirms this?”',
   '«نرجو تأكيد ما إذا كان السعر الإجمالي في عرضكم يشمل تسليم الأطقم الثلاثمئة بحلول اليوم العاشر، وتحديد البند الذي يؤكد ذلك.»'),
  ('In a real procedure, follow the authorized clarification channel and equal-treatment rules.',
   'في الإجراءات الفعلية، التزم بقناة الاستيضاح المعتمدة وقواعد المساواة بين المتنافسين.')),
 ('teams','Teams',APP+'teams/copilot/use-copilot-without-transcribing-or-recording-a-teams-meeting-or-call',
  ('Capture agreed actions','وثّق الإجراءات المتفق عليها'),
  ('Use an approved training meeting with informed participants, or work from this script offline. Check meeting permissions first.',
   'استخدم اجتماعًا تدريبيًا معتمدًا بعلم المشاركين، أو تدرّب دون اتصال من النص أدناه. تحقّق أولًا من صلاحيات الاجتماع.'),
  ('With meeting Copilot available, read the script aloud and ask during the meeting. Skip recording. If unavailable, fill the action log manually.',
   'عند توفر Copilot في الاجتماع، اقرأ النص بصوت مسموع واطرح طلبك أثناء الاجتماع دون تسجيل. إن لم تتوفر الميزة، أعد سجل الإجراءات يدويًا.'),
  ('List only agreed actions from this exercise with owner, due date and supporting words. Mark missing owners or dates as unassigned. Put suggestions in a separate list. Was any award authorized?',
   'استخرج الإجراءات المتفق عليها في التمرين فقط، وحدد المسؤول والموعد والعبارة الداعمة. ضع «غير محدد» عند غياب الاسم أو التاريخ. افصل المقترحات. هل صدرت موافقة بالترسية؟'),
  ('The buyer owns the clarification by day 2. The warehouse check is only a suggestion. No award was authorized.',
   'مسؤول الشراء مكلّف بطلب الاستيضاح بحلول اليوم الثاني. التحقق من المستودع مجرد اقتراح. لم تصدر موافقة بالترسية.'),
  ('Have the owner confirm the action. Never infer commitment from a suggestion.',
   'اطلب من المسؤول تأكيد الإجراء. لا تحوّل الاقتراح إلى التزام.')),
 ('bi','Power BI',LEARN+'power-query/connectors/textcsv',
  ('Chart comparable prices','اعرض السعرين بيانيًا'),
  ('In Power BI Desktop use Get data, then Text/CSV. Check headers and number types before loading.',
   'في Power BI Desktop اختر الحصول على البيانات ثم نص أو CSV. تحقق من عناوين الأعمدة وأنواع الأرقام قبل التحميل.'),
  ('Plot a bar for each offer using total cost. Start the axis at zero. Show a companion table with the timing terms.',
   'اعرض التكلفة الإجمالية لكل عرض بشريط يبدأ محوره من الصفر، وأضف جدولًا مجاورًا يوضح شروط المواعيد.'),
  ('In Power Query rename columns B, C and D to Qty, UnitPrice and Freight if needed. Add a custom column named Total with [Qty]*[UnitPrice]+[Freight]. Apply changes. Put Offer on the category axis and Sum of Total on the value axis.',
   'في Power Query سمِّ أعمدة الكمية وسعر الوحدة والشحن بالترتيب Qty وUnitPrice وFreight عند الحاجة. أضف عمودًا مخصصًا باسم Total بالصيغة [Qty]*[UnitPrice]+[Freight] وطبّق التغييرات. ضع العرض على محور الفئات ومجموع Total على محور القيم.'),
  ('Two bars should show A at SAR 35,200 and B at SAR 34,800. Turn off any grand total across these alternatives.',
   'يظهر شريطان، أحدهما للعرض أ بمبلغ 35,200 ريال والآخر للعرض ب بمبلغ 34,800 ريال. ألغِ الإجمالي العام لأن العرضين بديلان.'),
  ('Confirm that the visual is summing amounts rather than counting rows. Keep the exercise local.',
   'تحقق من جمع المبالغ بدلًا من عدّ الصفوف واحتفظ بالتمرين على جهازك.')),
 ('flow','Power Automate',LEARN+'en-us/power-automate/data-operations',
  ('Test a reminder rule','اختبر قاعدة تذكير'),
  ('In a permitted test environment create an instant cloud flow with a manual trigger and a text input named Status.',
   'في بيئة اختبار مصرح بها، أنشئ تدفقًا سحابيًا فوريًا بمشغّل يدوي وحقل نصي باسم Status.'),
  ('Add a condition. Put one Compose action in each branch. Save and test twice using the sample values. Leave email and approval connectors out.',
   'أضف شرطًا وإجراء Compose لكل مسار. احفظ التدفق واختبره مرتين باستخدام القيم التجريبية. اترك موصلات البريد والموافقات خارج التدفق.'),
  ('If Status equals Open, compose “Check B’s delivery clarification by day 2.” Otherwise compose “No automatic reminder. Check status manually.” Inspect each run’s output. Do not connect the flow to production.',
   'إذا كانت قيمة Status تساوي Open، فأنشئ النص «تابع استيضاح موعد تسليم ب بحلول اليوم الثاني». وإلا فأنشئ «لا تذكير تلقائي. تحقّق يدويًا من الحالة». راجع ناتج كل تشغيل دون ربط التدفق ببيئة الإنتاج.'),
  ('Open produces the reminder text. Closed takes the manual-check branch. Nothing is sent and no record changes.',
   'تنتج قيمة Open نص التذكير، وتسلك Closed مسار التحقق اليدوي. لا تُرسل رسائل ولا تُعدّل سجلات.'),
  ('Try an unexpected value. It should reach the manual check. A draft reminder cannot close an action.',
   'جرّب قيمة غير متوقعة. ينبغي أن تصل إلى التحقق اليدوي، فصياغة التذكير لا تُغلق الإجراء.')),
]

def render(ar: bool) -> str:
    def t(en, arabic):
        return arabic if ar else en

    def b(txt):
        return '<bdi dir="ltr" lang="en">'+esc(txt)+'</bdi>'

    def annotated(txt):
        source = esc(txt)
        for formula in ('=B2*C2+D2', '[Qty]*[UnitPrice]+[Freight]'):
            source = source.replace(formula, f'<bdi class="pr-formula" dir="ltr">{formula}</bdi>')
        return source

    prefix = '/ar' if ar else ''
    common = t('Fictional brief. All 300 kits must arrive by day 10. A quotes SAR 35,200 including freight and commits to delivery by day 10. B quotes SAR 34,800 including freight and may dispatch on day 12. No award has been approved.',
               'موجز افتراضي. يجب وصول الأطقم الثلاثمئة بحلول اليوم العاشر. عرض أ بقيمة 35,200 ريال شامل الشحن ويلتزم بالتسليم بحلول اليوم العاشر. عرض ب بقيمة 34,800 ريال شامل الشحن ويجيز الإرسال في اليوم الثاني عشر. لم تصدر موافقة بالترسية.')
    briefs = {
        'outlook': t('Fictional excerpt from B. We may dispatch all 300 kits on day 12. Quoted total including freight is SAR 34,800. Required delivery is by day 10.',
                     'مقتطف افتراضي من عرض ب. يجوز لنا إرسال الأطقم الثلاثمئة في اليوم الثاني عشر. المبلغ الإجمالي شامل الشحن 34,800 ريال. المطلوب التسليم بحلول اليوم العاشر.'),
        'teams': t('Buyer: I will ask B for delivery clarification by day 2. Chair: Agreed. Perhaps the warehouse could also check capacity. We have made no award decision.',
                   'مسؤول الشراء يقول «سأطلب من المورد ب توضيح موعد التسليم بحلول اليوم الثاني». يرد الرئيس «اتفقنا. ربما يمكن للمستودع التحقق من طاقته أيضًا. لم نتخذ قرارًا بالترسية».'),
        'flow': t('Two manual test runs. First enter Open. Next enter Closed. No recipients.',
                  'شغّل الاختبار يدويًا مرتين. أدخل Open ثم Closed دون تحديد مستلمين.'),
    }
    nav = ''
    content = ''
    for n,(slug,app,source,title,start,second,task,answer,check) in enumerate(GUIDES):
        h = f'guide-{slug}'
        is_table = slug in ('chatgpt','excel','bi')
        ext = 'CSV' if is_table else 'TXT'
        fn = f'ss-sphere-{slug}-'+t('en','ar')+'.'+ext.lower()
        nav += f'<a class="pr-nav" href="#{h}"><span>{b(app)}</span>{esc(title[ar])}</a>'
        if is_table:
            header = [t('Offer','العرض'),'Qty','UnitPrice','Freight',t('Timing','الموعد')]
            rows = [header, [t('A','أ'),'300','110','2200',t('Deliver by day 10','تسليم بحلول اليوم العاشر')],
                    [t('B','ب'),'300','116','0',t('May dispatch on day 12','يجوز الإرسال في اليوم الثاني عشر')]]
            brief = '<div class="pr-scroll" tabindex="0" role="region" aria-label="'+t('Offer data in SAR','بيانات العرضين بالريال')+'"><table class="pr-sample"><caption>'+t('Fictional prices in SAR','أسعار افتراضية بالريال')+'</caption>'
            for i,row in enumerate(rows):
                col = 'td' if i else 'th scope="col"'
                brief += '<tr>'+''.join(f'<{col}><bdi>{esc(v)}</bdi></{col.split()[0]}>' for v in row)+'</tr>'
            brief += '</table></div>'
        else:
            brief = '<p class="pr-sample">'+esc(briefs.get(slug,common))+'</p>'
        mode = t('Instructions','التعليمات') if slug in ('flow','bi') else t('Prompt','نص الطلب')
        nxt = '#guide-'+GUIDES[n+1][0] if n+1<len(GUIDES) else '#clauses'
        next_title = t('Next guide','الدليل التالي') if n+1<len(GUIDES) else t('Try the challenge','جرّب التحدي')
        content += f'''
<article class="sp-card pr-guide" id="{h}" aria-labelledby="{h}-title" tabindex="-1">
<div class="pr-line"><span class="sp-tag">{b(app)} · <bdi dir="ltr">{n+1} / 8</bdi></span>
<button type="button" class="sp-ghost pr-save" hidden>{t('Save guide','احفظ الدليل')}</button></div>
<h3 id="{h}-title">{esc(title[ar])}</h3>
<div class="pr-columns">
<div>
<ol class="pr-instructions">
<li>{esc(start[ar])}</li><li>{esc(second[ar])}</li><li>{esc(check[ar])}</li>
</ol>
<details class="pr-material"><summary>{t('View sample','اعرض المثال')} · {ext}</summary>{brief}</details>
<div class="sp-actions pr-ctas"><button class="sp-ghost pr-download" hidden type="button" data-fn="{fn}">{t('Download sample','نزّل المثال')} · {ext}</button>
<a href="{source}" rel="noreferrer">{t('Official guide','الدليل الرسمي')} <span class="pr-sr">{b(app)}</span></a></div>
</div>
<div class="pr-sheet">
<span class="sp-tag">{mode}</span><p class="pr-prompt">{annotated(task[ar])}</p>
<div class="sp-actions"><button type="button" class="sp-btn pr-copy" hidden>{t('Copy steps','انسخ الخطوات') if slug in ('flow','bi') else t('Copy prompt','انسخ نص الطلب')}</button></div>
<details class="pr-answer"><summary>{t('Check your result','راجِع النتيجة')}</summary><p>{annotated(answer[ar])}</p></details>
</div></div>
<div class="pr-line pr-tail"><a href="#guides">{t('Choose another app','اختر تطبيقًا آخر')}</a><a href="{nxt}">{next_title} <span aria-hidden="true">{t('→','←')}</span></a></div>
</article>'''
    return f'''
<div class="sp-actions pr-top">
<a class="sp-btn" href="{prefix}/verify/">{t('Check the quote summary','راجع ملخّص العروض')}</a>
<a class="sp-ghost" href="#guides">{t('Choose an app','اختر تطبيقًا')}</a>
<a class="sp-ghost" href="#clauses">{t('Compare two clauses','قارن بين نصّين')}</a>
<a class="sp-ghost" href="#negotiate">{t('Practice negotiation','تدرّب على التفاوض')}</a>
</div>
<section class="sp-dark sp-gap pr-scene" aria-labelledby="pr-scenario">
<div class="pr-case">
<div>
<span class="pr-kicker">{t('Fictional case · 300 kits','حالة افتراضية · 300 طقم')}</span>
<h2 id="pr-scenario">{t('Can the lower bidder deliver on time?','هل يضمن العرض الأرخص التسليم في الموعد؟')}</h2>
<p>{t('All 300 kits must arrive by day 10. Compare the two offers in SAR, then check what each supplier promised.',
     'يجب وصول الأطقم الثلاثمئة بحلول اليوم العاشر. قارن العرضين بالريال، ثم تحقّق مما التزم به كل مورّد.')}</p>
</div>
<div class="pr-plaque">
<div class="pr-docket"><b>{t('A','أ')}</b><div><span>{t('Delivery by day 10','التسليم بحلول اليوم العاشر')}</span><strong><bdi dir="ltr">300 × 110 + 2,200</bdi></strong><span>{t('Quantity × price + freight','الكمية × السعر + الشحن')}</span></div></div>
<div class="pr-docket"><b>{t('B','ب')}</b><div><span>{t('May dispatch on day 12','يجوز الإرسال في اليوم الثاني عشر')}</span><strong><bdi dir="ltr">300 × 116 + 0</bdi></strong><span>{t('Freight included','الشحن مشمول')}</span></div></div>
<details><summary>{t('Compare totals','قارن الإجماليين')}</summary><p>{t('A costs SAR 35,200. B costs SAR 34,800. B quotes SAR 400 less, but the date is for dispatch. The arrival deadline remains unconfirmed.',
'تكلفة أ 35,200 ريال وتكلفة ب 34,800 ريال. يقلّ عرض ب بمقدار 400 ريال، لكن الموعد يخص الإرسال، ولم يتأكد وصول الطلب في الموعد المطلوب.')}</p></details>
</div>
</div></section>
<section id="guides" class="sp-gap" aria-labelledby="pr-gt">
<h2 id="pr-gt">{t('Try the case in your app','طبّق الحالة في تطبيقك')}</h2>
<p class="sp-note">{t('Use fictional data only in an approved account. The first six guides need access to the relevant AI feature. The last two use standard data tools. Plans, languages and workplace permissions vary. No app is connected here.',
'استخدم البيانات الافتراضية فقط وفي حساب معتمد. تتطلب الأدلة الستة الأولى إتاحة ميزة الذكاء الاصطناعي المناسبة، ويعتمد الأخيران على أدوات البيانات المعتادة. تختلف الاشتراكات واللغات والصلاحيات. لا يتصل الموقع بهذه التطبيقات.')}</p>
<div class="pr-grid">{nav}</div>{content}</section>
{_challenge(t,prefix)}
{_bargain(t)}
<div class="sp-actions sp-gap">
<a class="sp-btn" href="{prefix}/ai/#builder">{t('Build your own prompt','صمّم طلبك')}</a>
<a class="sp-ghost" href="{prefix}/ai/#prompts">{t('Explore prompts','تصفّح الطلبات')}</a>
<a class="sp-ghost" href="{prefix}/decision/">{t('Compare offers','قارن العروض')}</a></div>'''


def _challenge(t,prefix):
    labels = [t('Obligation','الإلزام'),t('Quantity','الكمية'),t('Action','الإجراء'),t('Deadline','الموعد')]
    picks = ''.join(f'<label><input type="checkbox" value="{i}">{v}</label>' for i,v in enumerate(labels))
    return f'''
<section class="sp-card sp-gap" id="clauses" aria-labelledby="pr-c">
<span class="sp-tag">{t('Language challenge','تحدي الصياغة')}</span>
<h2 id="pr-c">{t('Do the clauses agree?','هل يتطابق النصّان؟')}</h2>
<div class="pr-quotes">
<p lang="en" dir="ltr">The supplier <span>must</span> <span>deliver</span> 300 kits <span>by day 10</span>.</p>
<p lang="ar" dir="rtl"><span>يجوز</span> للمورّد <span>إرسال</span> ٣٠٠ طقم <span>في اليوم الثاني عشر</span>.</p>
</div>
<fieldset hidden class="pr-test"><legend>{t('Select every difference that changes the requirement.','اختر كل اختلاف يغيّر المتطلب.')}</legend>
<div class="sp-actions">{picks}</div>
<div class="sp-actions"><button type="button" class="sp-btn" id="pr-check">{t('Check answer','تحقق من الإجابة')}</button>
<button type="button" class="sp-ghost" id="pr-retry">{t('Start over','أعِد المحاولة')}</button></div>
<p role="status" class="pr-status"></p></fieldset>
<details class="pr-reason"><summary>{t('Review the wording','راجع الصياغة')}</summary>
<ul><li>{t('“Must” imposes a duty. The Arabic wording permits the action.','يفرض النص الإنجليزي الالتزام، بينما يجيز النص العربي الفعل.')}</li>
<li>{t('Delivery requires arrival. Dispatch means the kits have been sent.','التسليم يقتضي الوصول. الإرسال يعني أن الشحنة غادرت فقط.')}</li>
<li>{t('Day 10 is the latest acceptable arrival. Day 12 is a proposed dispatch date. Both specify 300 kits.','اليوم العاشر آخر موعد مقبول للوصول، واليوم الثاني عشر موعد مقترح للإرسال. الكمية في النصّين 300 طقم.')}</li></ul>
<p>{t('Ask the document owner to confirm the binding event and deadline and issue aligned wording. Do not assume which language prevails.',
'اطلب من صاحب الوثيقة تأكيد الإجراء الملزم وموعده وتوحيد الصياغة. لا تفترض أولوية إحدى اللغتين.')}</p></details>
<div class="sp-actions"><a class="sp-ghost" href="{prefix}/wording/">{t('Compare your own excerpts','قارن نصّين من اختيارك')}</a></div>
</section>'''


def _bargain(t):
    return f'''
<section class="sp-card sp-gap" id="negotiate" aria-labelledby="pr-n">
<span class="sp-tag">{t('Two rounds · Negotiation practice','جولتان · تدريب على التفاوض')}</span>
<h2 id="pr-n">{t('What would you ask supplier B?','ماذا ستطلب من المورد ب؟')}</h2>
<p>{t('Assume equal negotiation opportunities are authorized in this fictional exercise. You can request a revised offer, but cannot change the deadline or commit funds.',
'افترض أن التفاوض مسموح في هذا التمرين الافتراضي بفرص متساوية للجميع. يمكنك طلب عرض معدّل دون تغيير المهلة أو الالتزام المالي.')}</p>
<div class="pr-talk" hidden>
<div class="pr-turn"><h3 tabindex="-1">{t('1. B quotes SAR 34,800. Pick your opening.','1. عرض ب هو 34,800 ريال. اختر بداية الحوار.')}</h3>
<div class="pr-moves">
<button type="button" class="sp-ghost">{t('Ask B to beat A’s confidential price of SAR 35,200.','أكشف سعر أ السري البالغ 35,200 ريال وأطلب تخفيضه.')}</button>
<button type="button" class="sp-ghost">{t('Request a firm total for delivery by day 10.','أطلب سعرًا نهائيًا يشمل التسليم بحلول اليوم العاشر.')}</button></div></div>
<div class="pr-turn" hidden><h3 tabindex="-1">{t('2. B can commit for SAR 500 extra.','2. يعرض ب الالتزام بالموعد مقابل 500 ريال إضافية.')}</h3>
<p>{t('B now totals SAR 35,300. A remains at SAR 35,200. Your receiving team can reserve a single unloading slot at no extra cost.','أصبح إجمالي ب 35,300 ريال، وبقي عرض أ عند 35,200 ريال. يمكن لفريق الاستلام تخصيص موعد تفريغ واحد دون تكلفة إضافية.')}</p>
<div class="pr-moves"><button type="button" class="sp-ghost">{t('Ask for a written revision using one unloading slot. Keep the deadline.','أطلب تعديلًا مكتوبًا على أساس موعد تفريغ واحد مع بقاء مهلة التسليم.')}</button>
<button type="button" class="sp-ghost">{t('Accept dispatch on day 12 at the original price.','أوافق على الإرسال في اليوم الثاني عشر بالسعر الأصلي.')}</button>
<button type="button" class="sp-ghost">{t('Close negotiations and submit both confirmed prices for review.','أُنهي التفاوض وأرفع السعرين المؤكدين للمراجعة.')}</button></div></div>
<div class="pr-finish" tabindex="-1" hidden><h3></h3><p></p>
<div class="sp-actions"><button type="button" class="sp-btn pr-export">{t('Download debrief','نزّل ملخص التمرين')} · TXT</button>
<button type="button" class="sp-ghost pr-rewind">{t('Try another move','جرّب خيارًا آخر')}</button></div></div>
<button type="button" class="pr-clear sp-ghost" hidden>{t('Start over','أعِد المحاولة')}</button>
</div>
<noscript><p>{t('Ask for a commitment to day 10. Adding SAR 500 makes B cost SAR 35,300, which is SAR 100 above A. Document the revision before evaluation.',
'اطلب الالتزام بالتسليم بحلول اليوم العاشر. بعد إضافة 500 ريال يصبح عرض ب 35,300 ريال، أي أعلى من أ بمئة ريال. وثّق التعديل قبل التقييم.')}</p></noscript>
</section>'''
