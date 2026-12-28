"""Keep the document title, social cards and WebPage data aligned in both languages."""
from html import escape
import json
import re

# Only describe actions on the destination page. Never put a visitor's
# comparison, search terms or selected topic into sharing metadata.
PAGES = {
    'renewal-memo': (
        ('Contract renewal memo and planning worksheet',
         'Test a notice deadline, handover and switching costs. Read a worked procurement decision, download a scenario or take a blank worksheet to a review.'),
        ('مذكرة تجديد العقد وأداة تخطيط القرار',
         'اختبر مهلة الإشعار ومدة الانتقال وتكلفة تغيير المورّد. اقرأ مثالًا لقرار تجديد عقد ونزّل السيناريو أو ورقة عمل فارغة للمراجعة.')),
    'decision': (
        ('Bid comparison calculator and Excel template',
         'Compare two quotes including delivery and recurring costs. Check eligibility, download a Word memo or open the Excel bid template. Figures stay in your browser.'),
        ('مقارنة عروض الأسعار ونموذج إكسل',
         'قارن بين عرضَي سعر مع احتساب التوصيل والتكاليف المتكرّرة. تحقّق من الأهلية، ونزّل مذكرة وورد أو افتح نموذج مقارنة العروض في إكسل. تبقى أرقامك في المتصفّح.')),
    'templates': (
        ('Procurement templates for Word and Excel',
         'Preview and download procurement templates in English and Arabic, from a purchase requisition and RFQ to a bid comparison and supplier scorecard.'),
        ('نماذج المشتريات بصيغتَي وورد وإكسل',
         'عاين نماذج المشتريات ونزّلها بالعربية والإنجليزية، من طلب الشراء وطلب عرض السعر إلى مقارنة العروض وتقييم أداء المورّدين.')),
    'library': (
        ('Procurement library in English and Arabic',
         'Search for procurement templates, tools, articles and definitions in English or Arabic. Filter the archive by topic and original language.'),
        ('مكتبة المشتريات بالعربية والإنجليزية',
         'ابحث عن نماذج المشتريات وأدواتها ومقالاتها ومصطلحاتها بالعربية أو الإنجليزية. تصفّح الأرشيف حسب الموضوع ولغة النشر الأصلية.')),
    'contact': (
        ('Contact Abdulmajeed Al Sheraim',
         'Ask Abdulmajeed Al Sheraim about procurement consulting, team training, speaking or publications. Send a message in English or Arabic.'),
        ('تواصل مع عبدالمجيد آل شريم',
         'تواصل مع عبدالمجيد آل شريم بشأن استشارات المشتريات أو تدريب الفرق أو المشاركة في الفعاليات أو الإصدارات. اكتب بالعربية أو الإنجليزية.')),
    'ai': (
        ('AI prompts for procurement',
         'Adapt procurement prompts for ChatGPT or Copilot. Try worked examples for sourcing, supplier evaluation, negotiation and contract management.'),
        ('أوامر الذكاء الاصطناعي للمشتريات',
         'خصّص أوامر المشتريات لاستخدامها في ChatGPT أو Copilot. جرّب أمثلة محلولة لاختيار المورّدين وتقييمهم والتفاوض وإدارة العقود.')),
    'workbench': (
        ('Procurement calculators for cost, risk and performance',
         'Compare procurement costs, risks and supplier performance. Test assumptions, export your results or preview the Excel savings template.'),
        ('حاسبات المشتريات للتكلفة والمخاطر والأداء',
         'قارن التكلفة والمخاطر وأداء المورّدين. اختبر افتراضات الشراء، ونزّل نتائجك أو عاين نموذج إكسل لتحليل الوفورات والتكلفة.')),
}


def update(source, path, name, description):
    title = name + ' | SS Sphere'

    def set_content(pattern, value, expected):
        replaced, count = re.subn(pattern, lambda m:m[1]+escape(value)+m[2],source)
        if count != expected:
            raise ValueError('Unexpected metadata for '+path+' near '+pattern[:35])
        return replaced

    source = set_content(r'(<title>)[^<]*(</title>)',title,1)
    source = set_content(r'(<meta (?:property="og:title"|name="twitter:title") content=")[^"]*(")',title,2)
    source = set_content(r'(<meta (?:property="og:description"|name="(?:twitter:)?description") content=")[^"]*(")',
                         description,3)
    edits = 0

    def schema(m):
        nonlocal edits
        data = json.loads(m[2])
        for row in data.get('@graph',[data]):
            if row.get('url') == 'https://ss-sphere.com'+path:
                row.update(name=name,description=description)
                edits += 1
        return m[1]+json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')+m[3]

    result = re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)',schema,source,flags=re.S)
    if edits!=1:
        raise ValueError('Unexpected WebPage node for '+path)
    return result


# Keep the speaker, the event and the award recipient distinct. The biography,
# talk topics and event booking pages serve different reader needs.
PRACTICE_PAGES = {
    'about': (
        ('Abdulmajeed Al Sheraim | Procurement Leader & Executive CV',
         'Explore Abdulmajeed Al Sheraim’s executive CV, from Saudi Aramco to strategic sourcing, contract governance, AI procurement and team development in Riyadh.'),
        ('عبدالمجيد آل شريم | قيادة المشتريات والسيرة التنفيذية',
         'استعرض السيرة التنفيذية لعبدالمجيد آل شريم، وخبرته من أرامكو السعودية إلى التوريد الاستراتيجي وحوكمة العقود وشراء خدمات الذكاء الاصطناعي وتطوير الكفاءات.')),
    'advisory': (
        ('Advisory for procurement leaders | Abdulmajeed Al Sheraim',
         'Use a worked example to test savings, delivery risk and renewal options. Explore strategic sourcing advisory with Abdulmajeed Al Sheraim in Riyadh.'),
        ('استشارات لقادة المشتريات | عبدالمجيد آل شريم',
         'اختبر الوفورات ومخاطر التوريد وقرار تجديد العقد في مثال عملي، وتعرّف على استشارات عبدالمجيد آل شريم لقادة المشتريات في السعودية.')),
    'speaking': (
        ('Procurement talks and workshops | Abdulmajeed Al Sheraim',
         'Watch Abdulmajeed Al Sheraim discuss sustainable procurement in the Gulf. Explore his Arabic and English workshops on renewal decisions and supplier risk.'),
        ('محاضرات وورش عمل في المشتريات | عبدالمجيد آل شريم',
         'شاهد مشاركة عبدالمجيد آل شريم في نقاش حول المشتريات المستدامة في الخليج، واستعرض ورش العمل بالعربية والإنجليزية في تجديد العقود ومخاطر التوريد.')),
    'services/speaking': (
        ('Procurement speaker in Saudi Arabia | Abdulmajeed Al Sheraim',
         'Invite Riyadh-based procurement speaker Abdulmajeed Al Sheraim to a conference or leadership forum. Discuss an Arabic or English keynote, panel or live case.'),
        ('متحدث في مؤتمرات المشتريات بالسعودية | عبدالمجيد آل شريم',
         'ادعُ عبدالمجيد آل شريم إلى مؤتمر أو ملتقى قيادي. حدّد موضوع المحاضرة أو الجلسة الحوارية ولغتها، واختر مع المتحدث حالة عملية يناقشها الحضور.')),
    'services/consulting': (
        ('Procurement consulting in Riyadh | Abdulmajeed Al Sheraim',
         'Review bids with procurement consultant Abdulmajeed Al Sheraim. Test a cost assumption and prepare a supplier recommendation your approval committee can check.'),
        ('استشارات المشتريات في الرياض | عبدالمجيد آل شريم',
         'راجع عروض المورّدين مع مستشار المشتريات عبدالمجيد آل شريم. اختبر افتراضات التكلفة وأعدّ توصية واضحة يمكن للجنة الاعتماد التحقّق منها.')),
    'cases': (
        ('Procurement case studies | Contract changes and supplier performance',
         'Recalculate a supplier’s service record, test the cost of a second delivery and read WorldCC’s account of contract changes on a Saudi infrastructure project.'),
        ('دراسات حالة في المشتريات | أداء المورّدين وتغييرات العقود',
         'أعد حساب أداء مورّد واختبر أثر شحنة إضافية في اختيار العرض، ثم اقرأ حالة نشرتها WorldCC عن إدارة التغييرات في عقد لمشروع بنية تحتية سعودي.')),
    'journal': (
        ('Saudi Procurement Brief and articles | Abdulmajeed Al Sheraim',
         'Read Abdulmajeed Al Sheraim’s selected procurement articles and newsletter issues. Find a question to discuss with your team in Arabic or English.'),
        ('مقالات ونشرة في المشتريات | عبدالمجيد آل شريم',
         'تصفّح مختارات من مقالات عبدالمجيد آل شريم وأعداد نشرة Saudi Procurement Brief بالعربية والإنجليزية، مع سؤال للنقاش لكل مقال.')),
    'highlights': (
        ('Procurement discussions on LinkedIn | Abdulmajeed Al Sheraim',
         'Explore six discussions from Abdulmajeed Al Sheraim’s Arabic posts, including where procurement should report and how teams choose business tools.'),
        ('نقاشات في المشتريات على لينكدإن | عبدالمجيد آل شريم',
         'اطّلع على ستة نقاشات من منشورات عبدالمجيد آل شريم بالعربية، منها موقع المشتريات في الهيكل التنظيمي وكيف تختار فرق العمل أدواتها.')),
}

REVIEW_AGENDA = (
    """<section id="leadership-review" tabindex="-1"><h2>Would you renew a contract with 98% on-time completion?</h2>
<p>Give the procurement committee 15 minutes to test one maintenance contract. Ask for a vote before showing the costs. All figures are fictional.</p>
<h3>First 5 minutes · Operations</h3>
<p><strong>Did the repair last?</strong> Of 100 orders due in July, 98 closed on time. Twelve of those 98 reopened within 30 days. Only 86 of 100 passed both tests. Give each order the full 30 days, then check the repair log for repeat faults, duplicates and new requests. <a class="textlink" href="/cases/#worksheet">Check the 86% result</a></p>
<h3>Next 5 minutes · Finance</h3>
<p><strong>What would switching cost?</strong> Keeping the current terms costs SAR 1,200,000 for 12 months. The negotiation target is SAR 1,140,000. A replacement supplier would charge SAR 1,080,000 plus SAR 90,000 for handover, or SAR 1,170,000 in all. The scope is the same and all figures exclude VAT.</p>
<p>Switching saves SAR 30,000 against today’s terms but costs SAR 30,000 more than the negotiation target. The two options tie at SAR 60,000 for handover. Ask finance to check that estimate and procurement to confirm whether the supplier accepts the target.</p>
<h3>Final 5 minutes · Procurement</h3>
<p><strong>Would you still renew?</strong> Vote again. Record what changed your mind. A lower price alone cannot settle a performance question. Assign a person and deadline to check the repairs, the handover and the last date for giving notice.</p>
<p><strong>A possible recommendation.</strong> Negotiate toward SAR 1,140,000 with a signed plan to prevent repeat faults. Reconsider switching if terms change and uninterrupted service is feasible. Check the contract and required approvals before acting.</p>
<p><a class="textlink" href="/renewal-memo/">Test different costs in the decision memo</a> · <a class="textlink" href="/speaking/">Discuss the case in a workshop</a></p></section>""",
    """<section id="leadership-review" tabindex="-1"><h2>هل تجدّد عقدًا أُنجزت فيه ٩٨٪ من الأعمال في الموعد؟</h2>
<p>خصّص ١٥ دقيقة من اجتماع لجنة المشتريات لمراجعة عقد صيانة. اطلب من الأعضاء التصويت قبل عرض التكاليف. جميع الأرقام افتراضية.</p>
<h3>الدقائق الخمس الأولى · التشغيل</h3>
<p><strong>هل عولج العطل فعلًا؟</strong> من أصل ١٠٠ أمر عمل استحقّ في يوليو، أُغلق ٩٨ في الموعد، ثم أُعيد فتح ١٢ منها خلال ٣٠ يومًا. حقّق ٨٦ أمرًا من أصل ١٠٠ الشرطين معًا. انتظر اكتمال مهلة المتابعة لكل أمر، ثم راجع سجلّ الصيانة لتمييز الأعطال المتكرّرة عن البلاغات المكرّرة والطلبات الجديدة. <a class="textlink" href="/ar/cases/#worksheet">تحقّق من نتيجة ٨٦٪</a></p>
<h3>الدقائق الخمس التالية · المالية</h3>
<p><strong>كم يكلّف تغيير المورّد؟</strong> تبلغ تكلفة التجديد بالشروط الحالية ١٬٢٠٠٬٠٠٠ ريال لمدة ١٢ شهرًا. نستهدف بالتفاوض ١٬١٤٠٬٠٠٠ ريال. أمّا المورّد البديل فتبلغ تكلفة خدمته ١٬٠٨٠٬٠٠٠ ريال تضاف إليها ٩٠٬٠٠٠ ريال للانتقال، فيصبح الإجمالي ١٬١٧٠٬٠٠٠ ريال. النطاق واحد، وجميع المبالغ لا تشمل ضريبة القيمة المضافة.</p>
<p>يوفّر الانتقال ٣٠٬٠٠٠ ريال مقارنة بالشروط الحالية، لكنه يزيد ٣٠٬٠٠٠ ريال على السعر المستهدف بالتفاوض. ويتساوى الخياران إذا بلغت تكلفة الانتقال ٦٠٬٠٠٠ ريال. اطلب من المالية مراجعة تقديرها، ومن المشتريات التحقّق من قبول المورّد بالسعر المستهدف.</p>
<h3>الدقائق الخمس الأخيرة · المشتريات</h3>
<p><strong>هل ما زلت تؤيّد التجديد؟</strong> أعد التصويت وسجّل ما غيّر رأي الأعضاء. لا يحسم انخفاض السعر وحده مسألة الأداء. حدّد من يراجع الإصلاحات وخطة الانتقال والموعد الأخير للإشعار، ومتى تنتهي كل مراجعة.</p>
<p><strong>توصية محتملة.</strong> نتفاوض للوصول إلى ١٬١٤٠٬٠٠٠ ريال مع خطة موقّعة لمنع تكرار الأعطال. نعيد النظر في الانتقال إذا تغيّرت الشروط وأمكن استمرار الخدمة دون انقطاع. نراجع العقد والموافقات المطلوبة قبل التنفيذ.</p>
<p><a class="textlink" href="/ar/renewal-memo/">جرّب تكاليف أخرى في مذكرة القرار</a> · <a class="textlink" href="/ar/speaking/">ناقش الحالة في ورشة عمل</a></p></section>""",
)


def change_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError('Review source near '+old[:64])
    return text.replace(old, new, 1)


def profile_copy(text, route, ar):
    """Pair the identity used in the page head with useful links in the main text."""
    prefix = '/ar/' if ar else '/'
    t = lambda en, arabic: arabic if ar else en
    name = t('Abdulmajeed Al Sheraim', 'عبدالمجيد آل شريم')

    def link(path, en, arabic):
        return f'<a class="textlink" href="{prefix}{path}">{t(en,arabic)}</a>'

    def heading(old, new):
        return change_once(text, f'<h1>{old}</h1>', f'<h1>{new}</h1>')

    def after_title(label, extra):
        old = f'<h2>{label}</h2>'
        return change_once(text, old, old+extra)

    if route in ('advisory', 'speaking', 'journal', 'highlights'):
        old = {'journal': name, 'highlights': t('Writing and community', 'الكتابة والمجتمع')}.get(
            route,'Strategic Sourcing Sphere')
        byline = f'<a href="{prefix}about/"><u>{name}</u></a>'
        text = change_once(text, f'<p class="kicker">{old}</p><h1>',
                           f'<p class="kicker">{byline}</p><h1>')

    if route == 'about':
        text = change_once(text,
            f'<a href="{prefix}services/speaking/" class="textlink" >'+t('Speaking','المحاضرات')+'</a>',
            link('speaking/','Talks and recordings','المحاضرات والتسجيلات'))
        proof = t('Writing for Saudi practitioners','الكتابة للممارسين في السعودية')
        text = change_once(text, f'</section><section><h2>{proof}</h2>',
            '</section><section><h2>'+proof+'</h2><p>'+
            link('journal/','Browse selected articles','تصفّح المقالات المختارة')+'</p>')
        label = t('How I approach a review','كيف أراجع أداء العقد؟')
        anchor = t('Teaching through decisions','التدريب بالممارسة')
        if text.index(label) >= text.index(anchor):
            raise ValueError('Check profile section order')
        text = change_once(text, f'</p></section><section><h2>{anchor}</h2>',
            ' '+link('advisory/#leadership-review','See a 15-minute review agenda',
                      'اطّلع على جدول مراجعة في ١٥ دقيقة')+f'</p></section><section><h2>{anchor}</h2>')

    elif route == 'advisory':
        text = heading(t('Strategic procurement advisory','استشارات المشتريات الاستراتيجية'),
                       t('Advisory for procurement leaders','استشارات لقادة المشتريات'))
        marker = '<div class="wrap two prose range"><div>'
        text = change_once(text, marker, marker+REVIEW_AGENDA[ar])

    elif route == 'speaking':
        text = heading(t('Speaking and workshops','المحاضرات وورش العمل'),
                       t('Procurement talks and workshops','محاضرات وورش عمل في المشتريات'))
        intro = t('Talks and working sessions for procurement teams, leadership groups and conference audiences, in Arabic or English.',
                  'محاضرات وجلسات تطبيقية لفرق المشتريات والقيادات وجمهور المؤتمرات، بالعربية أو الإنجليزية.')
        pitch = t('Would you renew a contract if 98% of jobs closed on time? See what changes when the audience learns how many jobs reopened. Sessions in Arabic and English.',
                  'هل تجدّد العقد إذا أُغلق ٩٨٪ من طلبات الصيانة في الموعد؟ شاهد كيف يتغيّر القرار حين يعرف الحضور عدد الطلبات التي أُعيد فتحها. الجلسات بالعربية والإنجليزية.')
        text = change_once(text, f'<p class="lead">{intro}</p>', f'<p class="lead">{pitch}</p>')
        title = t('The renewal committee','لجنة التجديد')
        text = change_once(text, f'</p></section><section><h2>{title}</h2>',
            ' '+link('cases/#worksheet','Test the numbers','اختبر الأرقام')+
            f'</p></section><section><h2>{title}</h2>')
        text = after_title(t('For event organizers','لمنظّمي الفعاليات'),
            '<p>'+link('services/speaking/','Plan a keynote or panel',
                       'خطّط لمحاضرة أو جلسة حوارية')+'</p>')

    elif route == 'services/speaking':
        text = heading(t('Keynotes and panels','المحاضرات والجلسات الحوارية'),
                       t('Procurement keynotes and panels','المحاضرات والجلسات الحوارية في المشتريات'))
        note = (t('Your speaker, ', 'متحدث الجلسة ')+link('about/',name,name)+
                t(', is based in Riyadh and presents in Arabic and English.',
                  ' من الرياض، ويقدّم المحاضرات بالعربية والإنجليزية.'))
        text = after_title(t('When this helps','متى تفيدك هذه الخدمة؟'), '<p>'+note+'</p>')

    elif route == 'services/consulting':
        label = t('What we can produce','ما الذي يمكننا إعداده معًا؟')
        text = change_once(text, f'<h2>{label}</h2>',
            '<p>'+link('advisory/#leadership-review','See the questions a renewal committee can ask',
                       'اطّلع على أسئلة تساعد لجنة تجديد العقد')+f'</p><h2>{label}</h2>')

    elif route == 'cases':
        label = t('A maintenance example you can recalculate, followed by a published infrastructure case.',
                  'مثال في خدمات الصيانة يمكنك تغيير أرقامه، تليه حالة منشورة من قطاع البنية التحتية.')
        intro = t('Test a maintenance renewal and a delivery quote, then see how a Saudi infrastructure project handled contract changes.',
                  'اختبر قرار تجديد عقد صيانة وأثر رسوم التوصيل في مقارنة عروض الأسعار، ثم اطّلع على حالة إدارة تغييرات العقد في مشروع بنية تحتية سعودي.')
        text = change_once(text, f'<p class="lead">{label}</p>', f'<p class="lead">{intro}</p>')
        heading_text = t('Review a supplier decision','مراجعة قرار بشأن مورّد')
        text = change_once(text, '<section class="wrap closing"><div><h2>'+heading_text+'</h2>',
            '<section class="wrap range"><h2>'+t('Discuss the renewal with your team',
                'ناقش قرار التجديد مع فريقك')+'</h2><p>'+
            t('Use the ', 'استخدم ')+link('advisory/#leadership-review','15-minute agenda','جدول المراجعة في ١٥ دقيقة')+
            t(' for a committee review or explore ', ' للتحضير لاجتماع اللجنة، أو اطّلع على ')+
            link('speaking/','workshop topics','موضوعات ورش العمل')+t(' with ', ' مع ')+
            link('about/',name,name)+'.</p></section><section class="wrap closing"><div><h2>'+heading_text+'</h2>')

    return text


def describe_practice(source, route, ar):
    """Update one WebPage and keep the Person and Service nodes distinct."""
    path = ('/ar/' if ar else '/')+route+'/'
    target = 'https://ss-sphere.com'+path
    title, summary = PRACTICE_PAGES[route][ar]
    label = title.split(' | ',1)[0]
    def meta(regex, value, n):
        updated, count = re.subn(regex, lambda m:m[1]+escape(value,quote=True)+m[2],source)
        if count != n:
            raise ValueError('Unexpected head in '+path+' near '+regex[:42])
        return updated

    source = meta(r'(<title>)[^<]*(</title>)',title,1)
    source = meta(r'(<meta (?:property="og:title"|name="twitter:title") content=")[^"]*(")',title,2)
    source = meta(r'(<meta (?:property="og:description"|name="(?:twitter:)?description") content=")[^"]*(")',summary,3)
    text = profile_copy(source,route,ar)
    person_id = 'https://ss-sphere.com/#person'
    ref = {'@id':person_id}
    page_types = {'CollectionPage','ProfilePage','WebPage'}
    def metadata(match):
        graph = json.loads(match[2])
        nodes = graph['@graph']
        person, = [n for n in nodes if n.get('@id')==person_id and n.get('@type')=='Person']
        page, = [n for n in nodes if n.get('url')==target and n.get('@type') in page_types]
        if person['url'] != 'https://ss-sphere.com'+('/ar/' if ar else '/')+'about/':
            raise ValueError('Unexpected profile link on '+path)
        page.update(name=label,description=summary)
        if route == 'about':
            if page.get('mainEntity')!=ref or page['@type']!='ProfilePage':
                raise ValueError('Missing profile on '+path)
            # Reuse the credited portrait visible on the profile itself.
            disclosure = ('إضاءة محسّنة بمساعدة الذكاء الاصطناعي' if ar
                          else 'AI-assisted lighting')
            if 'src="/assets/portrait.webp"' not in text or disclosure not in text:
                raise ValueError('Recheck portrait and caption on '+path)
            person.update(image={'@type':'ImageObject',
                                 'contentUrl':'https://ss-sphere.com/assets/portrait.webp',
                                 'url':'https://ss-sphere.com/assets/portrait.webp',
                                 'caption':person['name']+' · '+disclosure,
                                 'width':1096,'height':1370},
                          jobTitle='مستشار رئيسي في المشتريات' if ar else 'Principal Consultant',
                          workLocation={'@type':'Place','name':'الرياض، السعودية' if ar else 'Riyadh, Saudi Arabia'})
        elif route.startswith('services/'):
            service = page['mainEntity']
            if service.get('provider')!=ref or service['@type']!='Service':
                raise ValueError('Unexpected service provider on '+path)
            if route.endswith('/speaking'):
                service['name'] = ('المحاضرات والجلسات الحوارية في المشتريات' if ar
                                   else 'Procurement keynotes and panels')
        else:
            # A link to a practitioner does not assign authorship of the cited
            # infrastructure case, event programme or newsletter excerpts.
            page['mentions'] = ref
        return match[1]+json.dumps(graph,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')+match[3]
    output, n = re.subn(r'(<script type="application/ld\+json">)(.*?)(</script>)',metadata,text,flags=re.S)
    if n != 1:
        raise ValueError('Missing structured data for '+path)
    return output



def apply(root):
    for route, copy in PAGES.items():
        for prefix, (title, description) in zip(('/', '/ar/'),copy):
            url = prefix+route+'/'
            path = root/url[1:]/'index.html'
            result = update(path.read_text(encoding='utf-8'),url,title,description)
            path.write_text(result,encoding='utf-8',newline='\n')
    for route in PRACTICE_PAGES:
        for ar, prefix in [(False,''),(True,'ar/')]:
            path = root/prefix/route/'index.html'
            result = describe_practice(path.read_text(encoding='utf8'),route,ar)
            path.write_text(result,encoding='utf8',newline='\n')
