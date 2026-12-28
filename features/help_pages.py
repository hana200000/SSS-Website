"""Keep the named recipient, reporting route and alternate formats easy to find."""


def contact_identity(html, ar, replace):
    root = '/ar/' if ar else '/'
    def t(en, arabic):
        return arabic if ar else en
    previous = t('For advisory, share the decision and your deadline. For an event, include the date, audience and preferred language.',
                 'للاستشارة، اذكر القرار المطلوب وموعده. وللفعاليات، حدّد التاريخ والجمهور واللغة المفضّلة.')
    prompt = t('Choose a topic to see what to include in your message.',
               'اختر الموضوع لتعرف ما يُفضّل ذكره في رسالتك.')
    html = replace(html, previous, prompt)
    old = t('For a direct inquiry, use my professional email or LinkedIn.',
            'للتواصل المباشر استخدم بريدي المهني أو راسلني على لينكدإن.')
    html = replace(html, old, t('You can also reach me without using this form.',
                                'يمكنك أيضًا التواصل معي مباشرةً دون تعبئة النموذج.'))
    title = t('Before paid work begins', 'قبل بدء أي عمل مدفوع')
    terms = t('We agree on the scope, timing and fees. A short description of the decision is enough for a first conversation.',
              'نتفق على نطاق العمل والمدة والأتعاب. يكفي في البداية وصف موجز للقرار المطلوب.')
    profile = t('My work in procurement', 'خبرتي في المشتريات')
    extra = f'''<div class="inquiry-terms"><h3>{title}</h3><p>{terms}</p>
 <a class="textlink" href="{root}about/">{profile}</a></div>'''
    return replace(html, '</aside>', extra+'</aside>')


def accessibility(folder, ar, replace):
    page = folder/'accessibility'/'index.html'
    html = page.read_text(encoding='utf-8')
    root = '/ar/' if ar else '/'
    def t(en, arabic):
        return arabic if ar else en
    parts = []
    def section(title, text):
        parts.append(f'<section><h2>{title}</h2><p>{text}</p></section>')
    def link(path, en, arabic):
        return f'<a class="textlink" href="{root}{path}">{t(en, arabic)}</a>'
    section(t('Zoom and language', 'التكبير واللغة'),
        t('Use your browser’s zoom to enlarge text. On a narrow screen, some tables scroll sideways. Use the language link to switch pages. Save any work you need before leaving a tool.',
          'استخدم التكبير في المتصفّح لزيادة حجم النص. في الشاشات الضيقة يمكنك تمرير بعض الجداول أفقيًا. استخدم رابط اللغة للانتقال إلى الصفحة المقابلة. احفظ ما تحتاج إليه قبل مغادرة الأداة.'))
    formulas = link('calculators/', 'calculations and formulas', 'الحسابات والمعادلات')
    examples = link('cases/', 'case studies', 'دراسات الحالة')
    section(t('Alternatives to downloads', 'بدائل لتنزيل الملفات'),
        t(f'You can read {formulas} and {examples} on the web. Interactive tools need JavaScript to update results. If a form or worksheet is hard to use, email me with the page or file name and the format you need.',
          f'يمكنك قراءة {formulas} و{examples} مباشرةً في المتصفّح. تحتاج الأدوات التفاعلية إلى جافاسكربت لتحديث النتائج. إذا واجهت صعوبة في نموذج أو ورقة عمل، فأرسل لي اسم الصفحة أو الملف والصيغة المناسبة لك.'))
    section(t('What to expect', 'ما الذي قد يختلف؟'),
        t('WCAG 2.2 Level AA guides our checks. We have not verified every combination of browser and assistive technology. The reading order of PDFs and the layout of Word and Excel files can vary by app. External resources may require an account.',
          'نسترشد في الاختبارات بإرشادات إتاحة محتوى الويب <bdi>WCAG 2.2</bdi> من المستوى <bdi>AA</bdi>. لم نختبر جميع المتصفّحات مع كل التقنيات المساعدة. قد يختلف ترتيب القراءة في ملفات <bdi>PDF</bdi> وتنسيق ملفات وورد وإكسل حسب التطبيق. وقد تحتاج إلى حساب لفتح بعض المصادر الخارجية.'))
    start=html.index('<section><h2>'+t('Navigation','التنقّل'))
    stop=html.index('</div><aside>',start)
    keep=html[start:html.index('</section>',start)+len('</section>')]
    # The language instruction now accompanies zoom and safe exit.
    keep=replace(keep,t(' The language switch opens the corresponding page.', ' ينقلك زرّ اللغة إلى الصفحة المقابلة.'),'')
    html=replace(html,html[start:stop],keep+''.join(parts))
    title=t('Report a barrier','الإبلاغ عن عائق')
    old=t('Share the page address and what you were trying to do.', 'أرسل عنوان الصفحة والمهمة التي تعذّر إنجازها.')
    new=t('Tell me the page, the step that failed and what would help. Leave out personal records and bid details.',
          'اذكر الصفحة والخطوة التي تعذّر إكمالها وما الذي يساعدك. تجنّب ذكر البيانات الشخصية وتفاصيل العروض.')
    html=replace(html,f'<h2>{title}</h2><p>{old}</p>',f'<h2 id="report">{title}</h2><p>{new}</p>')
    action=f'<a href="{root}contact/?topic=privacy" class="btn" >'
    html=replace(html,action+t('Get in touch','تواصل معي')+'</a>',
                 action+t('Report a problem','أبلغ عن مشكلة')+'</a>')
    page.write_text(html,encoding='utf-8',newline='\n')
