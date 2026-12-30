"""SS Sphere's shared navigation and international pages. Build time, standard library."""
from html import escape as e, unescape
from pathlib import Path
import re, json, hashlib
from world_copy import COPY
import cost_widget
import decision_story as story
import field_lab
import software_guides as software
import research
import methods
import operating
import continuum
import templates_desk
import practice
import desk_notes,related_tasks
import edition
import risk_lens
import world_art as art
from field_copy import FIELD

ROOT = Path(__file__).resolve().parent
SITE = 'https://ss-sphere.com'
PERSON = 'Abdulmajeed Al Sheraim'
AR_PERSON = 'عبدالمجيد آل شريم'
BRAND = 'Strategic Sourcing Sphere'
LINKED = 'https://www.linkedin.com/in/abdulmajeed-alsheraim/'
X = 'https://x.com/A_AlSheraim666'
LANGS = {'en':'English','ar':'العربية','de':'Deutsch','zh-Hans':'简体中文','es':'Español','fr':'Français','pt-BR':'Português (Brasil)','hi':'हिन्दी','ja':'日本語'}
SHARED = ('','about','compare','field-guide')
def route(lang, key=''):
    return ('/' if lang=='en' else '/'+lang.lower()+'/')+(key.strip('/')+'/' if key else '')
def alt(key, languages):
    pairs=[(lang,lang) for lang in languages]+[('x-default','en')]
    return ''.join(f'<link rel="alternate" hreflang="{label}" href="{SITE+route(target,key)}">' for label,target in pairs)

def svg(name,sz=21):
    paths={
     'clock':'M12 3a9 9 0 1 1 0 18 9 9 0 1 1 0-18M12 7v5l4 2',
     'zoom':'M3 10a7 7 0 1 1 14 0 7 7 0 1 1-14 0M15 15l6 6M7 10h6m-3-3v6',
     'close':'M5 5l14 14M5 19 19 5',
     'shield':'M12 2 3 6v5c0 6 4 9 9 11 5-2 9-5 9-11V6zM8 12l3 3 5-6',
     'play':'M5 3v18l15-9Z',
     'bid':'M5 3h10l4 4v14H5zM14 3v5h5M8 11h8m-8 4 2 2 5-4',
     'book':'M12 6Q7 2 2 5v14q5-3 10 1 5-4 10-1V5q-5-3-10 1v14',
     'chart':'M3 3v18h18M8 17v-5m5 5V6m5 11V9',
     'person':'M8 8a4 4 0 1 1 8 0 4 4 0 1 1-8 0M4 21v-2a8 6 0 0 1 16 0v2',
     'globe':'M2 12a10 10 0 1 1 20 0 10 10 0 1 1-20 0M2 12h20M12 2q-8 10 0 20 8-10 0-20',
     'arrow':'M3 12h17m-6-6 6 6-6 6',
     'reset':'M3.5 11A8.6 8.6 0 1 1 6 18M3.5 5v6H10',
     'eye':'M2 12s3.8-7.2 10-7.2S22 12 22 12s-3.8 7.2-10 7.2S2 12 2 12Z M15.25 12A3.25 3.25 0 1 1 8.75 12a3.25 3.25 0 0 1 6.5 0Z',
     'download':'M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5',
     'down':'M6 9l6 6 6-6','up':'M6 15l6-6 6 6',
     'grid':'M3 3h7v7H3zm11 0h7v7h-7zM3 14h7v7H3zm11 0h7v7h-7z',
     'check':'m4 12 5 5L20 6',
     'compare':'M3 7h17l-4-4M3 17h17M3 17l4 4M3 12h9',
     'compass':'M2 12a10 10 0 1 1 20 0 10 10 0 1 1-20 0M8 16l2.5-5.5L16 8l-2.5 5.5Z',
     'spark':'M10 2Q9 11 2 12q7 1 8 10 1-9 8-10-7-1-8-10M19 2v6m-3-3h6',
     'chat':'M3 4h18v13H9l-5 4v-4H3zM7 9h10M7 13h6',
     'case':'M3 7h18v13H3zM9 7V4h6v3M3 11q9 6 18 0M12 13v3',
     'class':'M2 9l10-5 10 5-10 5zM6 12v5q6 5 12 0v-5M22 9v7',
     'note':'M4 8h10M4 13h7M4 18h6M12 19l1-4L21 7l2 2-8 9z',
     'time':'M12 3a9 9 0 1 1 0 18 9 9 0 1 1 0-18M12 7v5l4 2',
     'fork':'M5 4v13a3 3 0 1 0 2 0V9l10 6m-2-5 3 6-6 1M3 4h4',
     'money':'M3 5h18v14H3zM9 12a3 3 0 1 1 6 0 3 3 0 1 1-6 0M6 12h.2M18 12h.2'
    }
    return f'<svg class="wi wi-{name}" aria-hidden="true" width="{sz}" height="{sz}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="{paths[name]}"/></svg>'

BASIC = {
'en':dict(home='Home',language='Language',tools='Compare offers',profile='Executive CV',title='Compare delivered costs',summary='Enter two offers for the same order. Compare prices in Saudi riyals (SAR), excluding VAT. The example assumes both offers meet your requirements.',qty='Quantity',unit='Unit price (SAR)',delivery='Delivery per order (SAR)',a='Offer A',b='Offer B',cost='Total including delivery (SAR)',formula='Total = quantity × unit price + delivery',lower='Lower cost',tie='Equal cost',gap='Difference',invalid='Use a whole quantity from 1 to 1,000,000. Enter costs from 0 to 1,000,000 with up to two decimal places.',reset='Reset example',guide='At the original prices, 300 units cost SAR 12,900 from either supplier. Before awarding a contract, check delivery dates, quality and supply risks.',skip='Skip to content'),
'ar':dict(home='الرئيسية',language='اللغة',tools='قارن العروض',profile='السيرة التنفيذية',title='قارن التكلفة مع التوصيل',summary='أدخل عرضين للطلب نفسه وقارن التكلفة بالريال السعودي قبل ضريبة القيمة المضافة. نفترض في المثال أن العرضين يستوفيان الشروط.',qty='الكمية',unit='سعر الوحدة (ريال)',delivery='توصيل الطلب (ريال)',a='العرض أ',b='العرض ب',cost='الإجمالي مع التوصيل (ريال)',formula='الإجمالي = الكمية × سعر الوحدة + رسوم التوصيل',lower='الأقل تكلفة',tie='التكلفة متساوية',gap='الفرق',invalid='أدخل الكمية عددًا صحيحًا من ١ إلى ١٬٠٠٠٬٠٠٠. أدخل الأسعار من صفر إلى ١٬٠٠٠٬٠٠٠ بخانتين عشريتين على الأكثر.',reset='إعادة المثال',guide='بالأسعار الأصلية، تبلغ تكلفة ٣٠٠ وحدة ١٢٬٩٠٠ ريال في كلا العرضين. تحقّق من المواعيد والجودة ومخاطر التوريد قبل الترسية.',skip='تخطَّ إلى المحتوى')}
TEXT={**BASIC,**COPY}
def choose(lang,en,ar):return ar if lang=='ar' else en
def language(lang,key,paired=''):
    universal=key in SHARED
    items=[]
    for l,native in LANGS.items():
        if l==lang:continue
        if not universal and l not in BASIC:continue
        target=route(l,key) if universal or not paired else paired
        cl=' class="language"' if l in BASIC and lang in BASIC else ''
        items.append(f'<a{cl} href="{target}" lang="{l}" dir="{"rtl" if l=="ar" else "ltr"}" hreflang="{l}">{native}</a>')
    if not universal:
        items.append('<span>'+choose(lang,'Other languages · home','لغات أخرى · الرئيسية')+'</span>')
        items.extend(f'<a href="{route(l)}" lang="{l}" dir="ltr">{LANGS[l]}</a>' for l in LANGS if l not in BASIC)
    name=TEXT[lang]['language']
    code={'ar':'عربي','zh-Hans':'中文','pt-BR':'PT','hi':'हिन्दी','ja':'日本語'}.get(lang,lang.upper())
    return f'<details class="w-lang"><summary aria-label="{e(name)} · {code}">{svg("globe",18)}<b>{code}</b>{svg("down",14)}</summary><div>{"".join(items)}</div></details>'

GROUPS=[
 (('Procurement','المشتريات'),[
 ('compass',operating.JOURNEY,'17-stage journey','رحلة من 17 مرحلة'),('bid','templates','Policy & templates','السياسة والنماذج'),
 ('fork',practice.TESTS,'Decision tests','اختبارات القرار'),('chat',practice.AGENT,'AI walkthrough & film','محاكاة الوكيل والفيلم'),
 ('chart','dashboard','Dashboards','لوحات الأداء'),('check',operating.MATURITY,'Maturity review','تقييم النضج')]),
 (('Tools','الأدوات'),[
 ('grid','toolkit','Analysis toolkit','أدوات التحليل'),('compass','adviser','Find the right tool','اختر الأداة المناسبة'),('bid','sourcing-studio','Sourcing studio','استوديو التوريد'),('compare','compare','Quick cost check','مقارنة سريعة للتكلفة'),('note','decision','Decision memo','مذكرة القرار'),('case','sourcing-studio/rfp','Build an RFP','إعداد طلب عروض'),('spark','ai','AI prompt studio','استوديو أوامر الذكاء الاصطناعي'),('grid','explore','All tools and pages','جميع الأدوات والصفحات')]),
 (('Library','المكتبة'),[
 ('book','excellence','Excellence library','مكتبة التميّز'),('check',methods.PRINCIPLES,*methods.PR['short']),('chart',research.HUB,*research.TITLE),('compare',software.HUB,*software.TITLE),('compass','field-guide','Illustrated guide','دليل مصوّر'),('note','fieldnotes','Field notes','ملاحظات من الميدان'),('class','academy','Academy','الأكاديمية'),('grid','library','Article archive','أرشيف المقالات')]),
 (('About & services','عني وخدماتي'),[
 ('person','about','Executive CV','السيرة التنفيذية'),('case','portfolio','Leadership portfolio','ملف القيادة'),('chat','services/consulting','Advisory','الاستشارات'),('class','services/training','Training','التدريب'),('note','cases','Case studies','دراسات الحالة'),('grid','services','All services','جميع الخدمات')])
]
def header(source,lang,key,paired):
    groups=''
    for title,links in GROUPS:
        items=''
        for icon,sub,en,ar in links:
            current=' aria-current="page"' if key==sub else ''
            items+=f'<a href="{route(lang,sub)}"{current}>{svg(icon)}{e(choose(lang,en,ar))}</a>'
        groups+=f'<details class="drop6"><summary>{e(choose(lang,*title))}{svg("down",15)}</summary><div>{items}</div></details>'
    a=source.index('<nav id="nav"')
    start=source.index('>',a)+1
    end=source.index('<a ',source.rindex('</details>'))
    source=source[:start]+groups+source[end:]
    return re.sub(r'<a [^>]*class="language"[^>]*>.*?</a>',lambda _:language(lang,key,paired),source, count=1, flags=re.S)
def footer(source,lang):
    groups=[(('Decide','اتخذ قرارك'),[operating.JOURNEY,'compare','templates','dashboard','decision']),
            (('Learn','تعلّم'),['excellence',practice.AGENT,practice.TESTS,'academy','explore']),
            (('Work with me','تعاون معي'),['about','portfolio','services','fieldnotes','contact'])]
    labels={sub:(en,ar) for _,links in GROUPS for _,sub,en,ar in links}
    labels['contact']=('Contact','تواصل معي')
    lists=''
    for title,links in groups:
        items=''.join(f'<a href="{route(lang,sub)}">{e(choose(lang,*labels[sub]))}</a>' for sub in links)
        lists+=f'<div><strong>{choose(lang,*title)}</strong>{items}</div>'
    return re.sub(r'(<nav id="footer-nav6"[^>]*>).*?</nav>',lambda m:m[1]+lists+'</nav>',source,flags=re.S,count=1)


def hero(lang):
    return story.harbor(lang,route,svg,choose(lang,PERSON,AR_PERSON))

def shortcuts(lang):
    t=lambda a,b:choose(lang,a,b)
    data=[('brief','templates','Templates','النماذج','Policy & tenders','السياسة والمنافسات'),
          ('chart','dashboard','Dashboards','لوحات الأداء','Spend & teams','الإنفاق والفرق'),
          ('book','excellence','Excellence library','مكتبة التميّز','30 playbooks','30 دليلًا عمليًا'),
          ('compass','toolkit','Analysis tools','أدوات التحليل','ABC & Kraljic','ABC وكرالجيك')]
    result=f'<nav id="quick-start" class="w-dock w-max" aria-label="{t("Quick links","روابط سريعة")}">'
    for ico,path,en,ar,sub,sub_ar in data:
        result+=f'<a href="{route(lang,path)}">{art.badge(ico)}<span><b>{e(t(en,ar))}</b><small>{e(t(sub,sub_ar))}</small></span>{svg("arrow",17)}</a>'
    return result+'</nav>'

def homepage(lang,original):
    t=lambda a,b:choose(lang,a,b)
    # Keep pricing, keyboard, original query URLs, example handoff and the split-shipment exercise.
    example=original[original.index('<div class="story8">'):original.index('<div class="ds-lessons">')]
    questions=original[original.index('<div class="ds-lessons">'):original.index('<section class="choices9"')]
    compare=t('Change prices and delivery fees','عدّل الأسعار ورسوم التوصيل')
    example=example.replace('<a class="link8" href=',f'<a class="link8" id="edit-example" href="{route(lang,"compare")}">{compare}</a><a class="link8" href=',1)
    example=re.sub(r'(<a [^>]*id="continue-example"[^>]*>).*?</a>',lambda m:m[1]+t("Prepare a decision memo","أعدّ مذكرة القرار")+'</a>',example,count=1)
    example=f'<details class="ds-advanced"><summary class="w-outline">{svg("chart")}{t("Explore 50 to 1,000 units and prepare a memo","جرّب من ٥٠ إلى ١٬٠٠٠ وحدة وأعدّ مذكرة قرار")}{svg("down")}</summary>{example}</details>'
    topics=[('renewal','What can a 98% service score hide?','ماذا تخفي نسبة أداء تبلغ ٩٨٪؟','Contract renewal','تجديد العقود'),
      ('savings','Which savings will Finance recognise?','ما الوفورات التي تعتمدها الإدارة المالية؟','Measuring value','قياس القيمة'),
      ('supplier-risk','Do two suppliers share one risk?','هل يتعرّض المورّدان للخطر نفسه؟','Supplier risk','مخاطر التوريد')]
    notes=''
    for i,(sub,en,ar,tag,tagar) in enumerate(topics):
        notes+=f'<a href="{route(lang,"fieldnotes/"+sub)}"><div>{art.feature(i)}</div><small>{t(tag,tagar)}</small><h3>{t(en,ar)} {svg("arrow")}</h3></a>'
    name=t(PERSON,AR_PERSON)
    return hero(lang)+shortcuts(lang)+story.sample(lang,route,svg)+example+practice.gate_home(lang,route,svg)+operating.feature(lang,route,svg)+software.feature(lang,route,svg)+field_lab.render(lang,route,svg)+f'''
    <section id="tools" class="w-learn w-max"><div class="w-heading"><div><small>{t("Field notes","من واقع التجربة")}</small>
    <h2>{t("Three decisions worth a closer look","ثلاثة قرارات تستحق التمعّن")}</h2></div>
    <a href="{route(lang,"field-guide")}">{t("Illustrated guide","دليل مصوّر")} {svg("arrow",18)}</a></div>
    <div class="w-cards">{notes}</div>
    <details class="w-extra"><summary id="sp-question">{svg('spark')}{t('Practice two more decisions','تدرّب على قرارين آخرين')}{svg("down")}</summary>{questions}</details></section>
    <section id="leadership" class="w-me"><div class="w-max"><figure><img loading="lazy" alt="{name}" src="/assets/portrait-sm.webp" width="580" height="725"></figure>
    <div><small>{t('Procurement leadership · Riyadh','قيادة المشتريات · الرياض')}</small>
    <h2>{name}</h2><p>{t('I started in contracting at Saudi Aramco in 2012. Today I advise public and private organisations on sourcing, negotiations and supplier performance.','بدأت مسيرتي في العقود لدى أرامكو السعودية عام ٢٠١٢. واليوم أقدّم المشورة للجهات الحكومية والشركات في التوريد والتفاوض وإدارة أداء المورّدين.')}</p>
    <div class="w-actions"><a class="w-cta" href="{route(lang,'portfolio')}">{t('Leadership portfolio','ملف القيادة')}{svg("arrow")}</a>
    <a class="w-inline" href="{route(lang,'about')}">{t('Executive CV','السيرة التنفيذية')}</a>
    <a class="w-inline" href="{route(lang,'contact')}?topic=leadership">{t('Discuss a leadership role','ناقش فرصة قيادية')}</a></div></div></div></section>'''

def widget(lang):
    c=TEXT[lang]
    return f'''<div class="w-max w-calcul"><div class="w-pagehead"><a href="{route(lang)}">{svg('globe',17)} {c['home']}</a>
    <h1>{e(c['title'])}</h1><p>{e(c['summary'])}</p></div>
    {cost_widget.render(lang,c)}
    <p class="w-tip">{svg('compass',24)}<span>{e(c["guide"])}</span></p></div>'''

CATEGORIES=[
 ('grid','Analyse and learn','حلّل وتعلّم',' '.join([*operating.KEYS,*practice.KEYS,methods.HUB,*methods.KEYS])),
 ('chart','Read research','اقرأ الأبحاث',' '.join(research.KEYS)),
 ('grid','Compare software','قارن الأنظمة',' '.join(software.KEYS)),
 ('bid','Plan and source','خطّط واطرح المنافسة','adviser brief sourcing-studio sourcing-studio/rfp sourcing-studio/negotiation sourcing-studio/renewals sourcing-studio/supplier-check sourcing-studio/onboarding templates playbooks renewal-memo'),
 ('compare','Compare and award','قارن العروض واتخذ القرار','compare decision lines allocation lab workbench calculators wording verify ai practice'),
 ('chart','Check spend and performance','راجع الإنفاق والأداء','dashboard sourcing-studio/spend-review procurement-index assessment savings spend value desk audit invoice staffing workbooks'),
 ('book','Find a guide','ابحث عن دليل','excellence field-guide library dictionary books fieldnotes fieldnotes/renewal fieldnotes/savings fieldnotes/supplier-risk insights journal library/linkedin highlights gcc industries reading-access guides/continuity guides/scorecards guides/supply-risk'),
 ('class','Develop skills','طوّر مهاراتك','hub academy learn roadmap careers'),
 ('person','Meet Abdulmajeed','تعرّف على عبدالمجيد','about portfolio cases speaking advisory services services/consulting services/training services/recruitment services/speaking services/volunteering services/philanthropy services/entrepreneurship services/partnerships contact privacy accessibility')
]
def directory(lang,pages):
    t=lambda a,b:choose(lang,a,b)
    labels={sub:t(en,ar) for _,links in GROUPS for _,sub,en,ar in links}
    labels.update({'guides/continuity':t('Expediting delayed orders','تسريع الطلبات المتأخرة'),'guides/scorecards':t('Measuring actual savings','قياس الوفورات الفعلية'),'guides/supply-risk':t('Backup supplier capacity','قدرة المورّد البديل'),'learn':t('Procurement lifecycle','دورة المشتريات'),'compare':TEXT[lang]['title'],'sourcing-studio/rfp':t('Build an RFP','أعدّ طلب عروض'),'sourcing-studio/renewals':t('Review a renewal','راجع التجديد'),'sourcing-studio/supplier-check':t('Check a supplier','تحقّق من مورّد'),'sourcing-studio/onboarding':t('Onboard a supplier','تأهيل مورّد'),'sourcing-studio/negotiation':t('Plan a negotiation','خطّط للتفاوض'),'sourcing-studio/spend-review':t('Review spend','حلّل الإنفاق')})
    cards=''
    paths={k for k in pages if k not in ('','explore')} | {'compare','field-guide'}
    for icon,n,ar,keys in CATEGORIES+[('grid','More resources','موارد أخرى',' '.join(sorted(paths-{p for *_,row in CATEGORIES for p in row.split()})))]:
        items=[]
        for k in keys.split():
            if k not in paths:continue
            paths.remove(k)
            label=labels.get(k) or pages.get(k)
            items.append(f'<li><a href="{route(lang,k)}">{e(label)} {svg("arrow",17)}</a></li>')
        if not items:continue
        more=''
        if len(items)>3:
            label=e(t(n,ar))
            more=f'<details><summary>{t("Show more","عرض المزيد")}<span class="w-sr"> · {label}</span>{svg("down",18)}</summary><ul>{"".join(items[3:])}</ul></details>'
        cards+=f'<section><h2>{svg(icon,26)}{e(t(n,ar))}</h2><ul>{"".join(items[:3])}</ul>{more}</section>'
    assert not paths
    return f'''<div class="w-max w-dir"><div class="w-pagehead"><h1>{t('What do you need to do?','ما المهمة التي تريد إنجازها؟')}</h1>
    <p>{t('Choose a task below or','اختر مهمتك أو')} <a href="{route(lang,'adviser')}">{t('let the decision guide help you choose','استعن بدليل القرار')}</a>.</p>
    <div class="w-filter" hidden><label for="w-filter">{t("Filter this directory","ابحث في الدليل")}</label>
    <input type="search" id="w-filter" dir="auto" autocomplete="off" placeholder="{t('Try risk, spend or RFP','جرّب مخاطر أو إنفاق أو عروض')}">
    <p role="status" data-count="{t('Results','النتائج')}" data-zero="{t('No matches. Try a shorter phrase or clear the filter.','لم نجد نتائج. جرّب عبارة أقصر أو امسح البحث.')}"></p></div></div>
    <div class="w-groups">{cards}</div></div>'''


def localized(lang,key):
    c=TEXT[lang]
    if key=="field-guide":return field_guide(lang)
    if not key:return hero(lang)+story.sample(lang,route,svg)+f'''<div class="w-max w-localcards">
    <a href="{route(lang,'compare')}">{art.badge('chart')}<h2>{e(c['title'])}</h2><p>{e(c['toolIntro'])}</p>{svg('arrow')}</a>
    <a href="{route(lang,'field-guide')}">{art.badge('book')}<h2>{e(FIELD[lang]['title'])}</h2><p>{e(FIELD[lang]['intro'])}</p>{svg('arrow')}</a>
    <a href="{route(lang,'about')}">{art.badge('brief')}<h2>{e(c['profile'])}</h2><p>{e(c['profileIntro'])}</p>{svg('arrow')}</a></div>'''
    if key=='compare':return widget(lang)
    text=story.COPY[lang].split('|')
    return f'''<article class="w-max w-about"><div class="w-person"><figure><img alt="{PERSON}" src="/assets/portrait-sm.webp" width="580" height="725"></figure>
    <div><small>{e(c['profile'])}</small><h1>{PERSON}</h1><strong>{e(c['role'])} · {BRAND}</strong><p>{e(c['bio'])}</p>
    <div class="w-actions"><a class="w-cta" href="mailto:abdulmajeed@ss-sphere.com">{e(c['contact'])} {svg('arrow')}</a><a href="{LINKED}" class="w-inline">LinkedIn</a><a class="w-inline" href="{X}">X</a></div></div></div>
    <nav class="ds-evidence"><a href="/portfolio/" hreflang="en">{e(text[20])} · EN</a><a href="/ar/portfolio/" hreflang="ar">{e(text[20])} · AR</a><a href="https://info.worldcc.com/iea-emea-region" hreflang="en">{e(text[22])} · WorldCC 2025 (EN)</a><a href="/contact/?topic=leadership" hreflang="en">{e(text[21])} · EN</a><a href="/ar/contact/?topic=leadership" hreflang="ar">{e(text[21])} · AR</a></nav>
    <dl><div><dt>{e(c['since'])}</dt><dd>2012</dd></div><div><dt>{e(c['people'])}</dt><dd>100+</dd></div></dl>
    <h2>{e(c['experience'])}</h2><p>{e(c['career'])}</p>
    <h2>{e(c['focus'])}</h2><p>{e(c['focusText'])}</p>
    <div class="w-cv"><strong>{e(c['cv'])}</strong><a hreflang="en" href="/assets/cv/Abdulmajeed-Al-Sheraim-Executive-CV-EN.pdf" lang="en">English · PDF</a>
    <a hreflang="ar" href="/assets/cv/Abdulmajeed-Al-Sheraim-Executive-CV-AR.pdf" lang="ar" dir="rtl">العربية · PDF</a></div></article>'''

def intl_shell(lang,key,body):
    from international_links import destinations
    c=TEXT[lang]
    logo=f'<a class="w-brand" href="{route(lang)}"><img alt="{BRAND}" width="180" height="56" src="/assets/identity/SS-Sphere-Header.svg"></a>'
    nav=''.join(f'<a href="{route(lang,target)}"'+(' aria-current="page"' if key==target else '')+'>'+e(c[label])+'</a>' for target,label in [('','home'),('compare','tools'),('about','profile')])
    more=destinations(lang,route,svg)
    return f'''<body class="w-local"><a class="w-skip" href="#main">{e(c['skip'])}</a><header><div class="w-max">{logo}<nav>{nav}</nav>{language(lang,key)}</div></header>
    <main id="main" tabindex="-1">{body}</main><footer><div class="w-max"><h2>{e(c['more'])}</h2><p>{e(c['langs'])}</p>{more}
    <div class="w-sign">© 2026 {BRAND} · <a href="{route(lang,'about')}">{PERSON}</a></div></div></footer>'''

def new_doc(lang,key,assets,template='',labels=None):
    c=TEXT[lang]
    ar=lang=='ar'
    editor=practice if key in practice.KEYS else operating if key in operating.KEYS else methods if key in methods.KEYS else research if key in research.KEYS else software
    editorial=key in editor.KEYS
    if editorial:
        entry=editor.info(lang,key)
        title,description=entry['title'],entry['description']
    else:title,description={'':(c.get('hero'),c.get('intro')),'about':(c['profile'],c.get('profileIntro')),
            'field-guide':(FIELD[lang]['title'],FIELD[lang]['intro']),'compare':(c['title'],c['summary']),'explore':(choose(lang,'Procurement directory','دليل المشتريات'),choose(lang,'Find procurement tools, templates, training and advice by task.','تصفّح أدوات المشتريات والنماذج والتدريب والاستشارات حسب المهمة.'))}[key]
    title=title+' | '+(AR_PERSON if ar else PERSON)
    url=SITE+route(lang,key)
    graph={'@type':'ProfilePage' if key=='about' else 'WebPage','@id':url+'#page','url':url,'name':title,'description':description,'inLanguage':lang,'isPartOf':{'@id':SITE+'/#website'},'author':{'@id':SITE+'/#person'}}
    if not editorial:
        image=SITE+edition.ART[lang,key]
        graph['image']=image
    if editor in (operating,practice):
        image=SITE+editor.SHARES[lang,key]
        graph.update(image=image,publisher={'@id':SITE+'/#website'})
    elif editorial:
        image=SITE+editor.SHARES[lang,key]
        graph.update({'@type':('CollectionPage' if key==editor.HUB else 'Article'),
                      'headline':entry['title'],'image':image,'datePublished':editor.PUBLISHED,
                      'mainEntityOfPage':url,'publisher':{'@id':SITE+'/#website'}})
        if key!=editor.HUB:
            citations=entry['sources'] if editor is methods else ([url for _,url in research.sources(lang,key.split('/')[-1])] if editor is research else [r[4] for r in entry['rows']])
            if citations:graph['citation']=citations
            graph['dateModified']=editor.PUBLISHED
    if key=='field-guide':graph.update({'@type':'Article','headline':FIELD[lang]['title']})
    if key=='about':graph['mainEntity']={'@id':SITE+'/#person'}
    data={'@context':'https://schema.org','@graph':[
        {'@type':'WebSite','@id':SITE+'/#website','name':BRAND,'url':SITE+'/','inLanguage':list(LANGS)},
        {'@type':'Person','@id':SITE+'/#person','name':PERSON,'alternateName':AR_PERSON,'url':SITE+'/about/','sameAs':[LINKED,X],'image':SITE+'/assets/portrait-sm.webp','knowsLanguage':['ar','en']},graph]}
    if editor in (operating,practice):editor.enrich(data,lang,key,SITE,route)
    if editor is methods:methods.enrich(data,lang,key,SITE,route)
    organization=edition.organization(SITE,BRAND)
    graph['publisher']={'@id':organization['@id']}
    data['@graph'][0]['publisher']={'@id':organization['@id']}
    data['@graph'].append(organization)
    altlinks=alt(key,LANGS if key in SHARED else BASIC)
    head=f'''<!doctype html><html lang="{lang}" dir="{"rtl" if ar else "ltr"}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>{e(title)}</title><meta name="description" content="{e(description)}"><link rel="canonical" href="{url}">{altlinks}
    <meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(description)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{image}">
    <meta property="og:type" content="website"><meta name="twitter:card" content="summary_large_image"><link rel="icon" href="/assets/identity/favicon.svg">
    <script type="application/ld+json">{json.dumps(data,ensure_ascii=False)}</script>'''
    if (editorial and editor not in (operating,practice) and key!=editor.HUB) or key=='field-guide':
        head=head.replace('property="og:type" content="website"','property="og:type" content="article"')
    head+=f'<meta name="author" content="{AR_PERSON if ar else PERSON}">'
    head+=edition.meta(lang,key,LANGS if key in SHARED else BASIC,BRAND,title,description,image)
    if lang in BASIC:
        head+=''.join(re.findall(r'<link rel="preload"[^>]*as="font"[^>]*>',template))
        head+=''.join(re.findall(r'<link rel="stylesheet"[^>]*>',template))
        body=template.split('</head>',1)[1].split('<main ',1)[0]
        body=body.replace('data-page="portfolio"',f'data-page="{key}"').replace(route(lang,'portfolio'),route(lang,key)).replace(route('en' if ar else 'ar','portfolio'),route('en' if ar else 'ar',key))
        body+=f'<main id="main" tabindex="-1">{editor.page(lang,key,route,svg,AR_PERSON if ar else PERSON) if editorial else widget(lang) if key=="compare" else field_guide(lang) if key=="field-guide" else directory(lang,labels)}</main>'
        body+=template[template.index('<footer>'):template.index('</footer>')+9]
        body=body.replace(f' href="{route("en" if ar else "ar","portfolio")}" class="language"',f' href="{route("en" if ar else "ar",key)}" class="language"')
        body+=re.search(r'<script src="/assets/v/tools-[^>]+></script>',template)[0]
        if editor not in (operating,practice):body=body.replace(' aria-current="page"','')
    else:body=intl_shell(lang,key,localized(lang,key))
    if key=='compare':
        head+=assets['cost_widget.css']
        body+=assets['cost_widget.js']
    return head+'</head>'+body+'</body></html>'

def apply(stage):
    story.install(stage)
    software.install(stage)
    research.install(stage)
    methods.install(stage)
    operating.install(stage)
    continuum.install(stage)
    templates_desk.install(stage)
    practice.install(stage)
    desk_notes.install(stage)
    edition.install(stage,methods.asset,LANGS,SHARED)
    assets={}
    for name in ['world.css','world.js','related_tasks.css','decision_story.css','decision_story.js','cost_widget.css','cost_widget.js','research.css','research.js','methods.css','methods_hub.css','analysis_math.js','methods.js','continuity_case.js','operating.css','journey.js','maturity.js','continuum.css','templates_desk.css','templates_desk.js','practice.css','practice_tests.css','practice_tests.js','practice_agent.css','practice_agent.js','desk_notes.css','risk_lens.js','risk_lens.css']:
        data=(ROOT/name).read_bytes().replace(b'\r\n',b'\n')
        if name=='operating.css':
            common=(ROOT/'money_path.css').read_text(encoding='utf8')
            data+=b'\n'+common.replace('.ct-flow','#main #op-journey .ct-flow').encode('utf8')
        if name=='templates_desk.js':
            data=(ROOT/'local_word.js').read_bytes().replace(b'\r\n',b'\n')+b'\n'+data
        if name=='practice_tests.js':
            data=(ROOT/'practice_math.js').read_bytes().replace(b'\r\n',b'\n')+b'\n'+data
        if name in ('journey.js','maturity.js'):
            data=(ROOT/'operating_shared.js').read_bytes().replace(b'\r\n',b'\n')+b'\n'+data
        if name in ('methods.js','continuity_case.js','journey.js','maturity.js','practice_tests.js','practice_agent.js','templates_desk.js'):
            locale=(ROOT/'method_locale.js').read_bytes().replace(b'\r\n',b'\n')
            data=b"(()=>{'use strict';\n"+locale+b'\n'+data+b'\n})();\n'
        if name=='world.js':
            data+=b'\n'+(ROOT/'keyboard_view.js').read_bytes().replace(b'\r\n',b'\n')
        if name=='world.css':
            # The seven short editions do not load the core brand sheets.
            # Regular pages declare these faces once in their main stylesheet.
            rules=[]
            for file,alias in [('latin-faces.css','DM'),('arabic-faces.css','NA')]:
                original=(ROOT/file).read_text(encoding='utf8')
                faces=re.findall(r'@font-face\{font-family:'+alias+r';[^}]+\}',original)
                assert len(faces)==4
                rules.extend(faces)
            rules.append("@font-face{font-family:Fraunces;font-weight:400;font-style:normal;font-display:swap;src:url(/assets/fonts/Fraunces_400Regular.woff2) format('woff2')}")
            rules.append((ROOT/'international_links.css').read_text(encoding='utf8'))
            intl=('\n'.join(rules)+'\n').encode()
            url='/assets/v/intl-faces-'+hashlib.sha256(intl).hexdigest()[:18]+'.css'
            (stage/url[1:]).write_bytes(intl)
            assets['intl-faces']=f'<link rel="stylesheet" href="{url}">'
        if name in ('world.css','world.js'):
            data+=b'\n'+(ROOT/('sphere_ui'+Path(name).suffix)).read_bytes().replace(b'\r\n',b'\n')+b'\n'
        path=Path(name)
        fingerprint=hashlib.sha256(data).hexdigest()[:18]
        url=f'/assets/v/{path.stem}-{fingerprint}{path.suffix}'
        (stage/url[1:]).write_bytes(data)
        assets[name]=f'<link rel="stylesheet" href="{url}">' if name.endswith('.css') else f'<script src="{url}" defer></script>'
    read=lambda p: p.read_bytes().decode('utf8')
    sitemap=stage/'sitemap.xml'
    xml=read(sitemap)
    urls=re.findall('<loc>'+re.escape(SITE)+'(/[^<]*)</loc>',xml)
    pages={'en':{},'ar':{}}
    for url in urls:
        lang='ar' if url.startswith('/ar/') else 'en'
        key=url[len(route(lang)):].strip('/')
        html=read(stage/url.strip('/')/'index.html')
        match=re.search(r'<h1\b[^>]*>(.*?)</h1>',html,flags=re.S)
        name=' '.join(unescape(re.sub(r'<[^>]+>',' ',match[1])).split())
        pages[lang][key]=name
    for lang in BASIC:
        for editor in (software,research,methods,operating,practice):
            pages[lang].update({key:editor.info(lang,key)['title'] for key in editor.KEYS})
    new=[]
    for lang in LANGS:
        for key in (('compare','explore','field-guide',*software.KEYS,*research.KEYS,*methods.KEYS,*operating.KEYS,*practice.KEYS) if lang in BASIC else SHARED):
            add=route(lang,key)
            path=stage/add[1:]/'index.html'
            assert not path.exists(),add
            path.parent.mkdir(exist_ok=True,parents=True)
            tpl=read(stage/route(lang,'portfolio')[1:]/'index.html') if lang in BASIC else ''
            path.write_bytes(new_doc(lang,key,assets,tpl,pages.get(lang)).encode('utf8'))
            new.append(add)
    for path in stage.rglob('*.html'):
        text=read(path)
        if '<header>' not in text:continue
        lang=re.search(r'<html lang="([^"]+)"',text)[1]
        key=('/'+path.parent.relative_to(stage).as_posix().strip('./')+'/')[len(route(lang)):].strip('/')
        if lang in BASIC:
            old=re.search(r'<header>.*?</header>',text,re.S)[0]
            other=re.search(r'<a href="([^"]*)" class="language"',old)[1]
            text=text.replace(old,header(old,lang,key,other))
            text=re.sub(r'<footer>.*?</footer>',lambda m:footer(m[0],lang),text,flags=re.S,count=1)
            if key=='about':
                text,count=re.subn(r'<p class="cv-platforms">.*?</p>',lambda _:software.systems(lang,route,svg),text,flags=re.S,count=1)
                assert count==1
            if key in ('about','cases','excellence'):
                text=text.replace('</main>','<div class="w-max">'+research.brief(lang,route,svg)+'</div></main>',1)
            if key in ('library','ai','fieldnotes'):
                text=text.replace('</main>',software.feature(lang,route,svg)+'</main>',1)
            if key in ('','about'):
                text=re.sub(r'<link rel="alternate" hreflang="[^"]+" href="[^"]+">','',text)
                text=text.replace('</head>',alt(key,LANGS)+'</head>')
            if not key:
                text=re.sub(r'(<main [^>]+>).*?</main>',lambda m:m[1]+homepage(lang,text)+'</main>',text,flags=re.S,count=1)
            text=text.replace('"inLanguage": ["en", "ar"]','"inLanguage": '+json.dumps(list(LANGS)))
        typography='' if lang in BASIC else assets['intl-faces']
        text=text.replace('</head>',typography+assets['world.css']+'</head>',1).replace('</body>',assets['world.js']+'</body>',1)
        if lang in BASIC:text=methods.integrate(text,lang,key,route,svg,assets)
        if lang in BASIC:text=operating.integrate(text,lang,key,route,svg,assets)
        if lang in BASIC and key in operating.KEYS:text=text.replace('</head>',assets['continuum.css']+'</head>',1)
        if key=='templates' and lang in BASIC:text=templates_desk.integrate(text,lang,route,svg,assets)
        if lang in BASIC:text=practice.integrate(text,lang,key,route,svg,assets)
        if lang in BASIC and key=="fieldnotes/supplier-risk":text=risk_lens.integrate(text,lang,route,svg,assets)
        if lang in BASIC and key in ("workbooks","playbooks","excellence"):text=desk_notes.revise(stage,text,lang,key,route,svg,assets)
        if lang in BASIC:
            text=desk_notes.distinct_downloads(text)
            text=related_tasks.arrange(text,key,lang,svg,assets['related_tasks.css'])
        if key in research.KEYS:
            text=text.replace('</head>',assets['research.css']+'</head>',1)
            if key.split('/')[-1] in (research.VOL,research.RENT,research.TEST):
                text=text.replace('</body>',assets['research.js']+'</body>',1)
        if not key:
            text=re.sub(r'<link [^>]*href="/assets/vessel(?:-sm)?\.webp"[^>]*>','',text)
            sizes=', '.join(f'{story.FILES[f"voyage-{w}.webp"]} {w}w' for w in story.SIZES)
            preload=f'<link rel="preload" as="image" imagesrcset="{sizes}" imagesizes="100vw" fetchpriority="high">'
            text=re.sub(r'<meta name="viewport"[^>]*>',lambda m:m[0]+preload,text,count=1)
            text=text.replace('</head>',assets['decision_story.css']+'</head>',1).replace('</body>',assets['decision_story.js']+'</body>',1)
        path.write_bytes(text.encode('utf8'))
    additions=''.join(f'<url><loc>{SITE}{p}</loc></url>\n' for p in new)
    sitemap.write_bytes(xml.replace('</urlset>',additions+'</urlset>').encode('utf8'))


def field_guide(lang):
    g=FIELD[lang]
    rows=''
    for i,(topic,number,scenario,test) in enumerate(g['cards']):
        slug=['renewal','savings','supplier-risk'][i]
        dst='fieldnotes/'+slug
        if lang in BASIC:
            links=f'<a class="w-inline" href="{route(lang,dst)}">{choose(lang,"Read the full example","اقرأ المثال الكامل")} {svg("arrow",17)}</a>'
        else:
            links=f'<div class="w-source"><span>{e(g["sources"])}</span><a lang="en" dir="ltr" hreflang="en" href="{route("en",dst)}" id="field-{slug}-en" aria-labelledby="field-{slug} field-{slug}-en">English</a><a lang="ar" dir="rtl" hreflang="ar" href="{route("ar",dst)}" id="field-{slug}-ar" aria-labelledby="field-{slug} field-{slug}-ar">العربية</a></div>'
        rows+=f'''<section class="w-case" id="{slug}"><div class="w-graphic"><bdi>{("٨٦ من ١٠٠" if lang=="ar" else "86 / 100") if i==0 else e(number)}</bdi>{art.diagram(i,lang)}{story.guide(lang,i)}</div>
        <div><h2 id="field-{slug}">{e(topic)}</h2><p>{e(scenario)}</p>
        <p><b>{e(g['test'])}</b> {e(test)}</p>{links}</div></section>'''
    return f'''<article class="w-max w-guide">
    <div class="w-pagehead"><a href="{route(lang)}">{svg("globe",17)}{TEXT[lang]["home"]}</a><h1>{e(g['title'])}</h1>
    <p>{e(g['intro'])}</p>
    <a class="w-guideby" rel="author" href="{route(lang,'about')}"><img alt="" width="38" height="38" src="/assets/portrait-sm.webp">{choose(lang,PERSON,AR_PERSON)} {svg("arrow",18)}</a></div>
    {rows}<a class="w-cta" href="{route(lang,'compare')}">{e(TEXT[lang]['tools'])} {svg('arrow')}</a></article>'''

