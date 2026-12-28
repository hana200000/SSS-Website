"""Static, bilingual leadership collection. All visitor inputs stay in the browser."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from html import escape as e, unescape
import json, re, math
import intelligence as studio
from executive import WORLDCC, PROCURIST
from static_assets import fingerprint

SRC=Path(__file__).resolve().parent/'features'/'leadership'
SITE='https://ss-sphere.com'
AUTHOR=('Abdulmajeed Al Sheraim','عبدالمجيد آل شريم')
NOTES=json.loads((SRC/'fieldnotes.json').read_text(encoding='utf8'))
# First publication of the six articles verified against the public responses for
# b01fb38 on 28 December 2026. Keep genuine editorial dates independent of builds.
FIELD_DATES={'renewal':'2026-12-28','savings':'2026-12-28','supplier-risk':'2026-12-28'}
NEWS='https://www.linkedin.com/newsletters/saudi-procurement-brief-6996120341525749761'
LINKEDIN='https://www.linkedin.com/in/abdulmajeed-alsheraim/'
X='https://x.com/A_AlSheraim666'
PAGES={
'fieldnotes':(('Procurement field notes','من واقع المشتريات'),
 ('Three procurement decisions, explained by Abdulmajeed Al Sheraim. Work through a contract renewal, a savings claim and a supplier outage.','يشرح عبدالمجيد آل شريم كيف يراجع قرار تجديد عقد، ويتحقق من الوفورات، ويختبر قدرة مورد بديل على ضمان التوريد.')),
'portfolio':(('Abdulmajeed Al Sheraim | Procurement leadership','عبدالمجيد آل شريم | قيادة المشتريات'),
 ('Explore my work in contract negotiation, supplier strategy and developing people, with an executive CV in Arabic and English.','اطّلع على تجربتي في التفاوض على العقود واستراتيجيات التوريد وتطوير الكفاءات، وحمّل سيرتي التنفيذية بالعربية أو الإنجليزية.')),
'procurement-index':(('Procurement Excellence Index','مؤشر التميّز في المشتريات'),
 ('Score six practices against your own records. Compare two months and take a focused improvement plan to your team.','قيّم ست ممارسات بالاستناد إلى سجلاتك، وقارن نتائج شهرين، وحدّد مع فريقك أولويات التحسين.')),
'gcc':(('Gulf public procurement guide','دليل المشتريات الحكومية الخليجية'),
 ('Start a bid review in one of the six GCC states. Find the official portal and identify what to check before investing time in a bid.','ابدأ بمراجعة المنافسة في إحدى دول مجلس التعاون الخليجي الست. افتح البوابة الرسمية وحدّد ما يلزم التحقق منه قبل إعداد العرض.')),
'adviser':(('Procurement decision guide','دليل قرارات المشتريات'),
 ('Describe the problem in a few words. Find a first check, a question for your team and a relevant procurement tool.','صِف المسألة بكلمات قليلة لتجد نقطة بداية وسؤالًا تطرحه على فريقك وأداة تناسب قرارك.'))}
for note in NOTES:
    PAGES['fieldnotes/'+note['slug']]=tuple(tuple(note[l][k] for l in ('en','ar')) for k in ('title','description'))
LABELS=[('Field notes','من واقع المشتريات'),('CPO portfolio','ملف القيادة التنفيذية'),('Excellence Index','مؤشر التميّز'),('Gulf guide','الدليل الخليجي'),('Decision guide','دليل القرار')]
PAGES.update(studio.PAGES)

def catalog(prefix,ar):
    for i,(k,(tt,dd)) in enumerate(PAGES.items()):
        istool=k in ('adviser','procurement-index')
        istool=istool or k in studio.PAGES
        group=(('Interactive tools','أدوات تفاعلية') if istool else LABELS[0])[ar]
        words=[*tt,*dd,*(LABELS[i] if i<5 else ()),*AUTHOR]
        if k in studio.PAGES:words.append(studio.aliases(k))
        if k=='portfolio':words.append('Chief Procurement Officer CPO executive search headhunter رئيس تنفيذي للمشتريات')
        if k=='gcc':words.append('GCC tenders Saudi UAE Oman Qatar Kuwait Bahrain Etimad الخليج اعتماد عُمان الكويت السعودية البحرين قطر الإمارات')
        yield [prefix+k+'/', group,tt[ar],'\n'.join(words),'tool' if istool else 'article']

def engraving(i):
    """Small original landscape marks, made of paths and concentric contours."""
    x,y=[(240,81),(200,85),(277,65),(145,78),(190,50),(105,65),(235,56),(287,76)][i]
    paths=''
    for n in range(20):
        a=round(105+33*math.sin(i+n/8)+n*6)
        b=round(205+82*math.cos(i+n/12)+n*4)
        c=round(39+33*math.sin(1.5*i+n/6)+n*8)
        paths+=f'<path d="M-5 {a} C114 {b} 241 {c} 413 {a+46}"/>'
    return f'''<svg class="ls-art ls-art{i}" viewBox="0 0 400 238" aria-hidden="true" focusable="false" fill="none">
    <circle cx="{x}" cy="{y}" r="95" stroke="currentColor" opacity=".24"/>
    <circle cx="{x}" cy="{y}" r="65" stroke="currentColor" opacity=".52"/>
    <circle cx="{x}" cy="{y}" r="35" fill="var(--ls-sun,#e9c472)"/>
    <g stroke="currentColor" stroke-width="1.25">{paths}</g>
    <path stroke="white" stroke-width="2" d="M30 29h16m-8-8v16M354 205h16m-8-8v16"/></svg>'''

def render(k,ar):
    lang=('en','ar')[ar]
    base=('/','/ar/')[ar]
    def t(a,b):return (a,b)[ar]
    title,desc=(e(pair[ar]) for pair in PAGES[k])
    name=AUTHOR[ar]
    idx=list(PAGES).index(k)
    def link(path,label,cls='ls-link',download=False):
        external=path.startswith('https:')
        href=path if external or path.startswith(('/','#')) else base+path+('' if '#' in path else '/')
        attrs=(' rel="external noreferrer"' if external else '')+(' download' if download else '')
        return f'<a href="{e(href)}" class="{cls}"{attrs}>{e(label)}</a>'
    def cta(path,label):return link(path,label,'ls-btn')
    def nav():
        return '<nav class="ls-nav wrap" aria-label="'+t('Procurement resources','موارد المشتريات')+'">'+''.join(('<span aria-current="page">'+label[ar]+'</span>') if key==k else link(key,label[ar]) for key,label in zip(PAGES,LABELS))+'</nav>'
    def item(n):
        note=NOTES[n]
        a=note[lang]
        return f'''<a class="ls-card" href="{base}fieldnotes/{note['slug']}/"><div>{engraving(n+5)}</div>
        <span class="ls-tag">{t('FIELD NOTE','مقال')} · 0{n+1}</span><h3>{e(a['title'])}</h3>
        <p>{e(a['description'])}</p><b>{t('Read the note','اقرأ المقال')} {t('→','←')}</b></a>'''
    def hero(overline,heading=title,description=desc,actions='',art=None):
        media=art if art is not None else engraving(idx)
        return f'''<section class="ls-hero ls-h{idx}"><div class="wrap ls-lead"><div><p class="ls-eyebrow">{overline}</p>
        <h1>{heading}</h1><p class="ls-dek">{description}</p><div class="ls-act">{actions}</div></div>{media}</div></section>'''
    def callout(title,body,actions):
        return f'<div class="ls-inset"><h2>{title}</h2><p>{body}</p><div class="ls-act">{actions}</div></div>'
    def panel(s,cls=''):
        return '<div class="wrap ls-body '+cls+'">'+s+'</div>'
    if k in studio.PAGES:
        body=studio.render(k,ar,link,cta,hero,engraving)
    elif k=='fieldnotes':
        intro=hero(link('about',name)+' · '+t('Strategy & practice','الاستراتيجية والتطبيق'),description=t(
          'Would you renew a contract if 98% of repairs closed on time? Find out how twelve reopened orders change the decision.',
          'هل تجدّد عقدًا إذا أُغلقت ٩٨٪ من أوامر الصيانة في موعدها؟ انظر كيف تؤثر إعادة فتح ١٢ أمرًا في قرارك.'),
          actions=cta('fieldnotes/renewal',t('Read the opening note','اقرأ المقال الأول'))+link('about',t('About the author','عن الكاتب')))
        first=callout(t('Bring a question to your next review','سؤال لاجتماعك المقبل'),t('Find a decision guide or run a monthly check using evidence from your own team.','اختر دليلًا لقرار محدد أو قيّم ممارسات فريقك شهريًا بالرجوع إلى سجلاته.'),cta('adviser',LABELS[4][ar])+link('procurement-index',LABELS[2][ar])+link('gcc',LABELS[3][ar]))
        community=callout(t('Keep reading','تابع القراءة'),t('I write Saudi Procurement Brief in English. For Arabic and English sessions, explore the talks and volunteer mentoring programme.','أكتب نشرة Saudi Procurement Brief بالإنجليزية. ويمكنك متابعة اللقاءات وبرنامج الإرشاد التطوعي بالعربية والإنجليزية.'),link(NEWS,t('Newsletter on LinkedIn','النشرة على لينكدإن'))+link(X,t('Follow on X','تابعني على إكس'))+link('speaking',t('Talks','اللقاءات'))+link('services/volunteering',t('Mentoring','الإرشاد')))
        body=intro+panel('<h2>'+t('Decisions in practice','قرارات من واقع العمل')+'</h2><div class="ls-grid">'+''.join(map(item,range(3)))+'</div><div class="ls-pair">'+first+community+'</div>')
    elif k.startswith('fieldnotes/'):
        n=idx-5
        a=NOTES[n][lang]
        intro=hero(link('fieldnotes',LABELS[0][ar])+f' · 0{n+1}',actions=link('about',name)+link('#check',t('Go to checklist','انتقل إلى قائمة المراجعة')))
        published=FIELD_DATES[NOTES[n]['slug']]
        date_label=t('Published 28 December 2026','نُشر في ٢٨ ديسمبر ٢٠٢٦')
        date=f'<time class="ls-published" datetime="{published}">{date_label}</time>'
        paragraphs=''.join('<h2>'+e(x['heading'])+'</h2><p>'+e(x['body'])+'</p>' for x in a['sections'])
        example=a['example']
        box='<aside class="ls-inset"><span class="ls-tag">'+t('Worked example · fictional figures','مثال توضيحي بأرقام افتراضية')+'</span><h2>'+e(example['heading'])+'</h2><p>'+e(example['body'])+'</p></aside>'
        checklist='<h2 id="check">'+t('Before the next meeting','قبل الاجتماع المقبل')+'</h2><ul>'+''.join('<li>'+e(c)+'</li>' for c in a['checklist'])+'</ul>'
        end=callout(t('Try it on a decision','طبّق الفكرة على قرارك'),e(a['takeaway']),cta(a['tool'].strip('/'),a['tool_label'])+link('fieldnotes/'+NOTES[(n+1)%3]['slug'],t('Next article','المقال التالي')))
        end=end.replace('</div></div>',link('field-guide/#'+NOTES[n]['slug'],t('See the illustrated example','شاهد المثال المصوّر'))+'</div></div>')
        body='<article>'+intro+panel(date+'<p class="ls-open">'+e(a['intro'])+'</p>'+paragraphs+box+checklist+end,'ls-copy')+'</article>'
    elif k=='procurement-index':
        body=hero(t('SS Sphere · Team self-assessment','SS Sphere · تقييم ذاتي للفريق'),actions=link('assessment',t('Explore the full maturity assessment','التقييم التفصيلي للنضج'))+link('dashboard',t('Performance dashboard','لوحة الأداء')))+panel((SRC/f'index_{lang}.html').read_text(encoding='utf8'))
    elif k=='gcc':
        countries=json.loads((SRC/'gcc.json').read_text(encoding='utf8'))
        links=''
        regions=''
        for country in countries:
            c=country[lang]
            anchor='market-'+country['code'].lower()
            links+=link('#'+anchor,c['name'],'ls-chip')
            rows=''.join('<dt>'+label+'</dt><dd>'+e(c[key])+'</dd>' for key,label in [('step',t('First step','الخطوة الأولى')),('caution',t('Check the scope','تحقق من النطاق')),('watch',t('Before submission','قبل التقديم'))])
            sources=''.join(link(q['url'],q['label']) for q in c['links'])
            regions+=f'<section class="ls-market" id="{anchor}" tabindex="-1"><div><h2>{e(c["name"])}</h2><p>{e(c["scope"])}</p><div class="ls-act">{sources}</div></div><div><dl>{rows}</dl>{link("#markets",t("All markets","كل الدول"))}</div></section>'
        notice=t('Reference guide · December 2026. Check current tender documents, amendments and buyer instructions. Eligibility and portal coverage vary by entity.','دليل مرجعي · ديسمبر ٢٠٢٦. راجع أحدث وثائق المنافسة وتعديلاتها وتعليمات الجهة. تختلف شروط الأهلية ونطاق البوابات باختلاف الجهة.')
        body=hero(t('GCC · Bid preparation','دول مجلس التعاون · إعداد العروض'))+panel('<div id="markets" class="ls-act">'+links+'</div><p>'+notice+'</p>'+regions)
    elif k=='portfolio':
        pdf='/assets/cv/Abdulmajeed-Al-Sheraim-Executive-CV-'+lang.upper()+'.pdf'
        actions=link(pdf,t('Download CV · PDF','تنزيل السيرة · PDF'),'ls-btn',True)+link(base+'contact/?topic=leadership',t('Discuss a leadership role','مناقشة فرصة قيادية'))+link('about/#mandate',t('Discuss an executive mandate','مناقشة فرصة قيادية'))
        photo=f'<figure><img fetchpriority="high" src="/assets/portrait-sm.webp" width="580" height="725" alt="{name}"><figcaption>{t("AI-assisted lighting","إضاءة محسّنة بمساعدة الذكاء الاصطناعي")}</figcaption></figure>'
        intro=hero(t('CPO portfolio · Riyadh, Saudi Arabia','ملف القيادة التنفيذية للمشتريات · الرياض، السعودية'),name,t(
          'Managing Director & Principal Consultant at Strategic Sourcing Sphere. I started in contracting at Saudi Aramco in 2012. I now advise public and private organisations on sourcing, supplier risk and contract performance.',
          'المدير العام والمستشار الرئيسي في Strategic Sourcing Sphere. بدأت مسيرتي في العقود بأرامكو السعودية عام ٢٠١٢. واليوم أقدّم المشورة للجهات الحكومية والخاصة في التوريد ومخاطر الموردين وأداء العقود.'),actions,photo)
        case_title=t('Keeping a Saudi infrastructure project on track','الحفاظ على مسار مشروع بنية تحتية في السعودية')
        evidence=[
            (t('Mandate','نطاق العمل'),t('Protect the agreed schedule and budget as supply disruptions and regulatory changes put pressure on the contract.',
                 'حماية الجدول الزمني والميزانية المتفق عليهما في ظلّ اضطرابات التوريد وتغيّر المتطلبات التنظيمية.')),
            (t('Action','الإجراء'),t('Strategic Sourcing Sphere adapted the terms, coordinated contract changes and addressed disputes as they arose.',
                 'عدّلت مؤسسة Strategic Sourcing Sphere بنود العقد، ونسّقت التغييرات وعالجت الخلافات فور ظهورها.')),
            (t('Result','النتيجة'),t('WorldCC reports that the contract met its intended outcomes within the agreed time and cost limits.',
                 'بحسب WorldCC، تحقّقت أهداف العقد ضمن حدود الوقت والتكلفة المتفق عليها.')),
        ]
        steps=''.join(f'<li><strong>{label}</strong><p>{text}</p></li>' for label,text in evidence)
        records=(
          '<section class="ls-case" id="worldcc"><p class="ls-tag">'+t('Company case · WorldCC EMEA winner, 2025','تجربة المؤسسة · جائزة WorldCC الإقليمية لعام ٢٠٢٥')+'</p>'
          '<h2>'+case_title+'</h2><ol class="ls-evidence" role="list">'+steps+'</ol>'
          '<div class="ls-act">'+link(WORLDCC,t('WorldCC’s account of the company award','تقرير WorldCC عن جائزة المؤسسة'))+
          link('cases',t('Explore a change-control question','كيف تراجع طلب تغيير؟'))+'</div></section>')
        records+='<h2>'+t('How I approach a commercial decision','كيف أتخذ قرارًا تجاريًا؟')+'</h2>'
        cases=[
          (t('Drilling logistics','لوجستيات الحفر'),t('Fewer suppliers, dependable deliveries','موردون أقل وتسليم موثوق'),
            t('After reviewing spend on a drilling operation, I brought work together under fewer suppliers and restructured the logistics contracts.',
              'بعد مراجعة الإنفاق في إحدى عمليات الحفر، جمعت الأعمال لدى عدد أقل من المورّدين وأعدت هيكلة عقود الخدمات اللوجستية.'),
            t('The test I use for consolidation is whether a disruption at one depot could stop every supplier. Check the backup route and ask who controls the stock.',
              'عند دمج الأعمال، أختبر ما إذا كان تعطّل مستودع واحد سيوقف جميع المورّدين. أراجع المسار البديل وأتحقّق ممّن يملك حق التصرف في المخزون.'),
            'fieldnotes/supplier-risk',t('Check for shared stock','تحقّق من المخزون المشترك')),
          (t('Advisory work','العمل الاستشاري'),t('Changing a price or changing a cost?','هل تغيّر السعر أم التكلفة؟'),
            t('In supplier negotiations, I return to the quantities the buyer actually needs. A discount can disappear when delivery, setup or minimum orders change.',
              'في مفاوضات التوريد أعود إلى الكميات التي يحتاج إليها المشتري فعلًا. فقد يختفي أثر الخصم إذا تغيّرت تكلفة التوصيل أو التهيئة أو الحد الأدنى للطلب.'),
            t('For Finance, I separate an increase we prevented from a reduction we can trace to invoices. The worked example below uses fictional figures.',
              'أفصل عند المراجعة مع المالية بين زيادة تجنّبناها وانخفاض نثبته بالفواتير. وأشرح ذلك في المثال أدناه بأرقام افتراضية.'),
            'fieldnotes/savings',t('Review a savings calculation','راجع حساب الوفورات'))]
        for label,title,work,lesson,destination,cta_text in cases:
            records+=f'<section class="ls-market"><div><span class="ls-tag">{label}</span><h3>{title}</h3></div><div><p>{work}</p><p>{lesson}</p>{link(destination,cta_text)}</div></section>'
        practice=[
          (t('Portfolio & authority','المحافظ والصلاحيات'),t('As Contract Lead at Saudi Aramco, I managed procurement and contract portfolios worth over SAR 50 million. In advisory work I help define purchasing authority and supplier criteria.','بصفتي مسؤولًا عن العقود في أرامكو السعودية، أدرت محافظ مشتريات وعقود تجاوزت قيمتها ٥٠ مليون ريال. وفي العمل الاستشاري أساعد الجهات على تحديد صلاحيات الشراء ومعايير اختيار الموردين.'),link('about/#industries',t('Industries and procurement systems','القطاعات وأنظمة المشتريات'))),
          (t('100+ trained or mentored','١٠٠ مستفيد على الأقل'),t('Across training and mentoring I count each person once. One colleague I managed described how individual guidance helped her move from legal work into procurement.','أحسب كل مستفيد مرة واحدة في التدريب والإرشاد معًا. وذكرت زميلة كانت تعمل تحت إدارتي كيف ساعدها الإرشاد الفردي في الانتقال من العمل القانوني إلى المشتريات.'),link(LINKEDIN,t('Recommendations on LinkedIn','التوصيات على لينكدإن'))+link('services/volunteering',t('Volunteer mentoring','الإرشاد التطوعي'))),
          (t('AI & commercial strategy','الذكاء الاصطناعي والتعاقد'),t('When a vendor quotes a unit price, I test the economics of higher usage, failed requests and exit. In Arabic correspondence, I defined the use case for Khitabik, developed by Cycls.','أختبر أثر زيادة الاستخدام وإعادة المحاولات وتكلفة الخروج عند تسعير خدمات الذكاء الاصطناعي. وحددت حالة استخدام المراسلات العربية لمساعد خطابك الذي طورته سايكلز.'),link('about/#work',t('AI projects and published analysis','المشروعات والتحليل المنشور'))+link(PROCURIST,t('My perspective in The Procurist','رأيي في The Procurist'))),
          (t('Professional recognition','التقدير المهني'),t('Strategic Sourcing Sphere won WorldCC’s 2025 EMEA award for Post-Award Contract Excellence. The award recognises the organisation.','فازت Strategic Sourcing Sphere بجائزة WorldCC للتميّز في إدارة العقود بعد الترسية لعام ٢٠٢٥ على مستوى أوروبا والشرق الأوسط وأفريقيا. وهي جائزة للمنشأة.'),link('https://info.worldcc.com/iea-emea-region',t('WorldCC results','نتائج WorldCC'))+link('about/#credentials',t('Qualifications and credentials','المؤهلات والشهادات')))]
        more='<div class="ls-pair">'+''.join(callout(*row) for row in practice)+'</div>'
        speak=callout(t('Speaking & published work','المشاركات والمؤلفات'),t('I write in English and Arabic and have published two reference works. For an event, choose a talk and send the audience, language and proposed date.','أكتب بالعربية والإنجليزية ونشرت مرجعين. لتنظيم لقاء، اختر الموضوع وحدد الجمهور واللغة والموعد المقترح.'),link('/assets/cv/Speaker-'+lang.upper()+'.pdf',t('Speaker sheet · PDF','بطاقة المتحدث · PDF'),'ls-btn',True)+link('speaking',t('Talks and recordings','اللقاءات والتسجيلات'))+link('books',t('Books','الكتب'))+link('about',t('Full career history','السيرة الكاملة')))
        body=intro+panel(records+more+speak)
    else:
        intro=hero(t('English & Arabic · On-device search','العربية والإنجليزية · بحث على جهازك'))
        cases=json.loads((studio.SRC/'routes.json').read_text(encoding='utf8'))
        routecards=''
        for entry in cases:
            label,body,q,action=entry[lang]
            routecards+=f'<section class="ls-answer" data-keys="{e(entry["terms"])}"><h3>{e(label)}</h3><p>{e(body)}</p><p><strong>{e(q)}</strong></p>'+link(entry['url'],action)+'</section>'
        body=intro+panel(f'''<form id="ls-match" role="search" hidden><label for="ls-query">{t("What are you deciding?","ما القرار الذي تدرسه؟")}</label>
        <div><input id="ls-query" type="search" dir="auto" autocomplete="off" spellcheck="false" maxlength="250" placeholder="{t("e.g. Should we renew our supplier contract?","مثلًا، هل نجدد عقد المورد؟")}">
        <button type="submit" class="ls-btn">{t("Find a check","ابحث عن خطوة")}</button>
        <button type="reset">{t("Show all","عرض الكل")}</button></div>
        <p>{t("Use general terms only. This page matches keywords in English and Arabic on your device. It does not send the question to an AI service or make a purchasing decision.","استخدم كلمات عامة فقط. تطابق الصفحة الكلمات العربية والإنجليزية على جهازك، ولا ترسل سؤالك إلى خدمة ذكاء اصطناعي أو تتخذ قرار الشراء.")}</p></form>
        <h2 id="ls-response" role="status" aria-live="polite">{t("All decision checks","كل خطوات المراجعة")}</h2><div id="ls-list" class="ls-grid">{routecards}</div>'''+
        callout(t('Take the question to AI','جهّز سؤالك للذكاء الاصطناعي'),t('Prepare a prompt using fictional or approved material. Verify any response against your own documents.','جهّز أمرًا باستخدام بيانات افتراضية أو مصرح بها، وراجع الرد بالرجوع إلى مستنداتك.'),cta('ai',t('Open AI Prompt Studio','افتح استوديو الأوامر'))))
    return '<div class="ls">'+body+nav()+'</div>'

# Use stable story IDs rather than position or keywords so that bilingual versions
# open the same task. Leave unrelated commentary without a forced procurement link.
JOURNAL_ACTIONS=(
    ('603429897bf7 756541da908b 7b2b87938d67','guides/continuity/','Test supply continuity','اختبر استمرارية التوريد'),
    ('be1d8947c117 e7e9ec4928d0 09108132f2c2 866d26c369d0','fieldnotes/supplier-risk/','Check for shared inventory','تحقّق من المخزون المشترك'),
    ('20849edfdbc6 799386afbf6b 7df332b13d39 39f73dacf39a eb84f3e86868','procurement-index/','Assess team practices','قيّم ممارسات الفريق'),
    ('382b4594bbd1 98d055080645 c0a86e3d6aa3 a31d7dd20670 fa703a399359','industries/','Compare sourcing by industry','قارن التوريد حسب القطاع'),
    ('bfa10c916255 56a1454585df 2b5ad577ccc4 941cdefc1652','about/#people','Explore sustainable procurement work','تعرّف على أعمال المشتريات المستدامة'),
    ('73a7efc97bab 9b1518e5674e 01c0b998af67 088f072537ec 31323283485c','careers/','Plan your next role','خطط لخطوتك المهنية'),
    ('29485ee6e611 b8451976a3b1 6ffb376b0d8b','dashboard/','Explore performance measures','استعرض مؤشرات الأداء'),
    ('065e058850f3 3276801c72d8','audit/','Review payment controls','راجع ضوابط الدفع'),
    ('34be2c9a22b4 a450b690ecfe','guides/scorecards/','Build a supplier scorecard','صمّم بطاقة تقييم المورّد'),
    ('3d8935a40ad5 f7e45e683c0c b0f6ea71e5b2 f4da03b00caa 5532957ca417 31dfc6037539','desk/#saudi','Check Saudi procurement resources','راجع مصادر المشتريات السعودية'),
    ('be7070f1566e 4c7ff3f48a72 2270f2199937','value/','Review the business value','راجع القيمة المتحققة'),
    ('1ff90b8af498 83775f2834ea d8358457623e','sourcing-studio/supplier-check/','Review supplier evidence','راجع أدلة المورّد'),
    ('d92d408cfd99','workbooks/','Open the editable workbooks','افتح ملفات العمل القابلة للتعديل'),
    ('218e8acf3a8f 407cc834ce07','ai/','Try a procurement prompt','جرّب أمرًا للمشتريات'),
    ('08498ac85398 ac0ca6f09d53','sourcing-studio/renewals/','Review contract dates','راجع مواعيد العقد'),
    ('6f3666a6798d 66215970c19c 23c494523c44 be867b3cc750','brief/','Draft a sourcing plan','أعدّ خطة توريد'),
    ('e76c546b4e84','fieldnotes/savings/','Check a savings claim','تحقّق من الوفورات'),
    ('8c60a9b8c027','sourcing-studio/negotiation/','Plan a negotiation','حضّر للمفاوضات'),
    ('0c25154a8a1a','invoice/','Match an invoice','طابق فاتورة'),
)
def journal_actions(html,pre,ar):
    paths={}
    for ids,route,en,arabic in JOURNAL_ACTIONS:
        for identifier in ids.split():
            if identifier in paths:
                raise ValueError('Duplicate journal route '+identifier)
            paths[identifier]=(route,arabic if ar else en)
    def attach(m):
        identifier=m[1]
        if identifier not in paths:return m[0]
        route,label=paths.pop(identifier)
        return m[0]+f'<a href="{pre}{route}" class="textlink">{e(label)}</a>'
    html=re.sub(r'<article id="story-([a-f0-9]+)"[^>]*>(?:(?!</article>).)*?<div class="links7">',attach,html,flags=re.S)
    if paths:raise ValueError('Unlinked journal stories '+str(list(paths)))
    return html

def apply(root):
    assets=studio.assets(root)
    css=fingerprint(root,'leadership',(SRC/'leadership.css').read_bytes(),'css')
    forms={k:fingerprint(root,'leader-'+k,(SRC/(k+'.js')).read_bytes(),'js') for k in ['index','adviser']}
    ix=fingerprint(root,'leader-index',(SRC/'index.css').read_bytes(),'css')
    sitemap=root/'sitemap.xml'
    additions=[]
    for ar,lang in enumerate(('en','ar')):
        pre=('/','/ar/')[ar]
        opp=('/ar/','/')[ar]
        d=root/pre.strip('/')
        source=(d/'excellence/index.html').read_text(encoding='utf8')
        speaker='Speaker-'+lang.upper()+'.pdf'
        with ZipFile(SRC/'speaker-sheets.zip') as sheets:
            (root/'assets/cv'/speaker).write_bytes(sheets.read(speaker))
        for k,(tt,dd) in PAGES.items():
            url=SITE+pre+k+'/'
            base=k.replace('/','-')
            src=studio.SRC if k in studio.PAGES else SRC
            card=(src/f'{base}-{lang}.jpg').read_bytes()
            asset=f'assets/share/{lang}-{base}-{sha256(card).hexdigest()[:16]}.jpg'
            (root/asset).write_bytes(card)
            head,rest=source.split('</head>')
            old=e(unescape(re.search('<meta property="og:image:alt" content="([^"]+)"',head)[1]))
            olddesc=re.search('<meta name="description" content="([^"]+)"',head)[1]
            ld=re.search('<script type="application/ld\\+json">(.+?)</script>',head)[1]
            data=json.loads(ld)
            page=next(x for x in data['@graph'] if x['@type']=='CollectionPage')
            page.update(name=tt[ar],description=dd[ar],url=url)
            page['breadcrumb']['@id']=url+'#breadcrumb'
            page['@type']='CollectionPage' if k=='fieldnotes' else 'WebPage'
            if k==studio.HUB: page['@type']='CollectionPage'
            elif k in studio.PAGES:
                page['mainEntity']={'@type':'WebApplication','name':tt[ar],'url':url,'inLanguage':lang,'operatingSystem':'Any','applicationCategory':'BusinessApplication','description':dd[ar]}
            if k=='portfolio': page['about']={'@id':SITE+'/#person'}
            if k.startswith('fieldnotes/'):
                page.update({'@type':'Article','datePublished':FIELD_DATES[k.split('/')[1]],'headline':tt[ar],'image':SITE+'/'+asset,'author':{'@id':SITE+'/#person'},'publisher':{'@id':SITE+'/#sphere'}})
                head=head.replace('property="og:type" content="website"','property="og:type" content="article"')
            crumbs=data['@graph'][-1]
            crumbs['@id']=url+'#breadcrumb'
            crumbs['itemListElement'][-1].update(name=tt[ar],item=url)
            head=head.replace(ld,'__LEADERSHIP_GRAPH__').replace(old,e(tt[ar])).replace(olddesc,e(dd[ar])).replace('/excellence/','/'+k+'/')
            head=re.sub('assets/share/[^"]+\\.jpg',asset,head)
            head=head.replace('__LEADERSHIP_GRAPH__',json.dumps(data,ensure_ascii=False,separators=(',',':')))
            head=re.sub('<link rel="stylesheet" href="/assets/v/(?:excellence|sphere-directories)-[^"]+">|<script defer src="/assets/v/excellence-[^"]+"></script>','',head)
            head+=f'<link rel="stylesheet" href="{css}">'
            if k in studio.PAGES:head+=assets[k]
            if k=='procurement-index':head+=f'<link rel="stylesheet" href="{ix}"><script defer src="{forms["index"]}"></script>'
            if k=='adviser':head+=f'<script defer src="{forms["adviser"]}"></script>'
            rest=rest.replace('data-page="excellence"',f'data-page="{base}"').replace(' class="here" aria-current="page"','')
            rest=rest.replace(f'{opp}excellence/" class="language"',f'{opp}{k}/" class="language"')
            # The original shell highlights the library. Other sections have separate destinations.
            rest=rest.replace('class="drop6 current6"','class="drop6"')
            group=4 if k=='portfolio' else 0 if k in ('adviser','procurement-index') or k in studio.PAGES else 2
            dropdowns=list(re.finditer('<details class="drop6">',rest.split('</header>')[0]))
            at=dropdowns[group].start()
            rest=rest[:at]+rest[at:].replace('<details class="drop6">','<details class="drop6 current6">',1)
            before,after=rest.split('</main>')
            after=re.sub(r'(<div class="wrap print-id">.*?<bdi>).*?(</bdi>)',lambda m:m[1]+url+m[2],after)
            html=head+'</head>'+before.split('<main ')[0]+'<main id="main" tabindex="-1">'+render(k,ar)+'</main>'+after
            out=d/k/'index.html'
            out.parent.mkdir(parents=True,exist_ok=True)
            assert not out.exists()
            out.write_bytes(html.encode())
            additions.append(f'<url><loc>{url}</loc></url>\n')
    sitemap.write_bytes(sitemap.read_text(encoding='utf8').replace('</urlset>',''.join(additions)+'</urlset>').encode())
    for file in root.rglob('index.html'):
        s=file.read_text(encoding='utf8')
        path='/'+file.relative_to(root).as_posix()[:-10]
        ar=path.startswith('/ar/')
        pre='/ar/' if ar else '/'
        def a(i):return '<a href="'+pre+list(PAGES)[i]+'/">'+LABELS[i][ar]+'</a>'
        if '<nav id="footer-nav6"' not in s: continue
        before,foot=s.split('<nav id="footer-nav6"')
        for anchor,ids in (('about',[1]),('dashboard',[2,4]),('learn',[0,3])):
            pattern=f'(<a href="{pre}{anchor}/"[^>]*>[^<]+</a>)'
            foot,n=re.subn(pattern,lambda m:m[1]+''.join(a(i) for i in ids),foot,count=1)
            assert n==1,(file,anchor)
        if path==pre:
            pos='<section class="dispatch">'
            assert pos in before
            t=('New in the library','جديد المكتبة')[ar]
            heading=('Evaluate bids, prepare negotiations and plan renewals.','قيّم العروض واستعدّ للتفاوض وخطّط لتجديد العقود.')[ar]
            read=('Read procurement field notes','اقرأ «من واقع المشتريات»')[ar]
            before=before.replace('</head>',f'<link rel="stylesheet" href="{css}"></head>')
            before=before.replace(pos,f'<section class="ls ls-entry"><div class="wrap"><div><span class="ls-tag">{t}</span><h2>{heading}</h2></div><div class="ls-act"><a class="ls-btn" href="{pre}fieldnotes/">{read}</a>{a(1)}{a(2)}{a(3)}{a(4)}</div></div></section>'+pos)
        if path==pre+'journal/':
            before=journal_actions(before,pre,ar)
        if path==pre+'about/':
            marker='<section id="impact"'
            target=re.search(r'<section [^>]*id="impact"',before)
            assert target
            pos=target.start()
            before=before[:pos]+f'<div class="wrap"><a class="textlink" href="{pre}portfolio/">'+('View my leadership portfolio and project case','ملف القيادة وتجربة المؤسسة في إدارة العقود')[ar]+'</a></div>'+before[pos:]
        destinations={'speaking':1,'assessment':2,'dashboard':2,'excellence':0,'cases':0,'ai':4,'services/volunteering':1,'library':3}
        route=path[len(pre):].strip('/')
        if route in destinations:
            i=destinations[route]
            more=a(i).replace('<a href','<a class="textlink" href')
            if route=='speaking':
                more+=' · <a class="textlink" download href="/assets/cv/Speaker-'+('AR' if ar else 'EN')+'.pdf">'+('بطاقة المتحدث · PDF' if ar else 'Speaker sheet · PDF')+'</a>'
            before=before.replace('</main>','<div class="wrap"><p>'+more+'</p></div></main>')
        before=studio.connect(before,path,pre,ar)
        file.write_bytes((before+'<nav id="footer-nav6"'+foot).encode())
