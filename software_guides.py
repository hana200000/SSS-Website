"""Original editorial comparisons, emitted as static pages with a local demo worksheet."""
import json,re,hashlib
from pathlib import Path
from html import escape as e
from comparison_content import ARTICLES

ROOT=Path(__file__).resolve().parent
HUB='compare-software'
PUBLISHED='2026-12-29'
KEYS=[HUB]+[HUB+'/'+k for k in ARTICLES]
TITLE=('Procurement software comparisons','مقارنة أنظمة المشتريات')
DECK=('Choose a buying decision. Compare platforms, test a real exception and ask each supplier for the same evidence.',
      'حدّد القرار الذي تعمل عليه. قارن الأنظمة واختبر حالة استثنائية واطلب من كل مورّد الأدلة نفسها.')
TOPICS=[('AI for procurement','الذكاء الاصطناعي للمشتريات','spark'),('ERP purchasing','المشتريات في أنظمة تخطيط الموارد','grid'),('Sourcing and contracts','التوريد والعقود','bid')]
KEYWORDS=['best AI tools for procurement artificial intelligence agent intake orchestration automation procurement ai tools أفضل أدوات الذكاء الاصطناعي للمشتريات أتمتة المشتريات',
'best ERP systems for procurement ERP purchasing software S4HANA Oracle Fusion Dynamics 365 Odoo أفضل أنظمة تخطيط موارد المنشأة للمشتريات أوراكل ساب',
'Penny vs Sirion vs SAP Ariba sourcing CLM contract lifecycle management bidding e-tendering مقارنة بين بيني وسيريون وساب أريبا إدارة العقود والمنافسات']
MARKS={}
SHARES={}
def install(stage):
    def asset(file):
        data=file.read_bytes()
        link=f'/assets/v/{file.stem}-{hashlib.sha256(data).hexdigest()[:18]}{file.suffix}'
        (stage/link[1:]).write_bytes(data)
        return link
    for key in ['odoo','sirion','zip']:
        MARKS[key]=asset(ROOT/'vendor-marks'/('mark-'+key+'.svg'))
    MARKS['rossum']=asset(ROOT/'vendor-marks'/'mark-rossum.png')
    for lang in ('en','ar'):
        for key in KEYS:
            name='software-'+lang+'-'+key.split('/')[-1]+'.jpg'
            SHARES[lang,key]=asset(ROOT/'cards'/name)
def info(lang,key):
    if key==HUB:
        return dict(title=TITLE[lang=='ar'],description=DECK[lang=='ar'])
    return ARTICLES[key.split('/')[1]][lang]
def index(rows,ar):
    lang='ar' if ar else 'en'
    for i,key in enumerate(KEYS):
        item=info(lang,key)
        terms=KEYWORDS[i-1] if i else 'software comparisons procurement software procurement technology procurement platforms برامج المشتريات منصات المشتريات مقارنة البرامج'
        terms+=' '+' '.join(r[1] for r in item.get('rows',[]))
        rows.append([('/ar/' if ar else '/')+key+'/',TITLE[ar],item['title'],terms+'\n'+item['description'],'document'])
def mark(brand,svg):
    if brand in MARKS:
        return f'<span class="sg-logo sg-{brand}"><img src="{MARKS[brand]}" width="108" height="54" alt=""></span>'
    icon=dict(sap='grid',oracle='chart',penny='bid',coupa='money',ivalua='compass',microsoft='case').get(brand,'globe')
    return '<span class="sg-icon">'+svg(icon,24)+'</span>'

def systems(lang,route,svg):
    ar=lang=='ar'
    systems=[('sap','SAP'),('oracle','Oracle SCM'),('coupa','Coupa'),('penny','Penny'),('sirion','Sirion')]
    li=''.join(f'<li>{mark(k,svg)}<bdi lang="en">{name}</bdi></li>' for k,name in systems)
    label='أنظمة عملت عليها' if ar else 'Systems experience'
    return f'''<div class="cv-platforms sg-systems"><strong>{label}</strong>
    <ul>{li}</ul><a href="{route(lang,HUB)}">{TITLE[ar]} {svg('arrow',17)}</a></div>'''

def tiles(lang,route,svg,omit=''):
    ar=lang=='ar'
    items=''
    for i,key in enumerate(KEYS[1:]):
        if key==omit:continue
        title=info(lang,key)['title']
        tag=TOPICS[i]
        items+=f'''<a href="{route(lang,key)}" class="sg-tile"><span>{svg(tag[-1],23)}{tag[ar]}</span>
        <strong>{e(title)}</strong>{svg('arrow',22)}</a>'''
    return '<div class="sg-tiles">'+items+'</div>'

def feature(lang,route,svg):
    import research
    ar=lang=='ar'
    return f'''<section class="w-max sg-feature"><div class="w-heading"><div>
    <small>{'دليل اختيار الأنظمة' if ar else 'Buying guides'}</small>
    <h2>{'أيّ نظام يناسب احتياجك؟' if ar else 'Which system fits your team?'}</h2></div>
    <a href="{route(lang,HUB)}">{TITLE[ar]} {svg("arrow",18)}</a></div>
    {tiles(lang,route,svg)}{research.brief(lang,route,svg)}</section>'''

def page(lang,key,route,svg,person):
    import research
    ar=lang=='ar'
    t=lambda en,arabic:arabic if ar else en
    home=route(lang)
    hub=route(lang,HUB)
    item=info(lang,key)
    start=t('Home','الرئيسية')
    path=t('You are here','مسار الصفحة')
    by=f'<a rel="author" href="{route(lang,"about")}">{e(person)}</a>'
    date=t('29 December 2026','٢٩ ديسمبر ٢٠٢٦')
    crumb=f'<a href="{home}">{start}</a>'
    if key!=HUB:crumb+=f' {svg("arrow",15)} <a href="{hub}">{TITLE[ar]}</a>'
    lead=f'''<div class="sg-cover"><div class="w-max"><nav aria-label="{path}">{crumb}</nav>
    <h1>{e(item["title"])}</h1><p>{e(item.get('answer',item['description']))}</p>
    <div class="sg-by">{by}<span aria-hidden="true">·</span><time datetime="{PUBLISHED}">{date}</time></div>
    <img class="sg-orb" src="/assets/identity/SS-Sphere-Globe.svg" alt="" width="464" height="464"></div></div>'''
    disclaimer=t('Product claims come from the linked vendor pages. The tests are proposed buying exercises. No live product benchmark or vendor endorsement is implied.',
                  'تستند أوصاف المنتجات إلى صفحات المورّدين المشار إليها. الاختبارات مقترحة للمفاضلة، ولا تعني أننا اختبرنا الأنظمة فعليًا أو أن المورّدين يزكّون الموقع.')
    end=f'''<div class="sg-foot"><span>{svg("bid",25)} {t("Ready to request evidence?","هل أنت مستعد لطلب الأدلة؟")}</span>
    <a href="{route(lang,'sourcing-studio/rfp')}">{t("Build an RFP","أعدّ طلب عروض")} {svg("arrow",18)}</a></div>'''
    if key==HUB:
        return f'''<div class="sg-guide">{lead}<div class="w-max sg-body"><h2>{t('What are you buying?','ما الذي تنوي شراءه؟')}</h2>
        {tiles(lang,route,svg)}{research.brief(lang,route,svg,research.AI)}<section class="sg-focus"><h2>{t('One test for every shortlist','اختبار واحد لجميع المرشحين')}</h2>
        <p>{t('Choose an approved order. Ask the supplier to change the quantity after approval, show who must approve it again and export the original and revised records. Use fictional data. Give each supplier the same time and the same exception.','اختر أمر شراء معتمدًا. اطلب من المورّد تغيير الكمية بعد الاعتماد، وتحديد من يجب أن يعيد الموافقة، وتصدير السجلّين الأصلي والمعدّل. استخدم بيانات افتراضية، وامنح كل مورّد الوقت نفسه والحالة نفسها.')}</p></section>
        <p class="sg-source">{disclaimer}</p>{end}</div></div>'''

    related=research.brief(lang,route,svg,research.AI) if key.endswith('/ai-procurement-tools') else ''
    cards=''
    columns=item['columns']
    for k,product,fit,proof,source in item['rows']:
        assert source.startswith('https://')
        cards+=f'''<section class="sg-row">
        <div>{mark('rossum' if product=='Coupa + Rossum' else k,svg)}<h3><bdi>{e(product)}</bdi></h3>
        <a href="{e(source)}">{t('Product source','صفحة المنتج')} {svg('arrow',15)}</a></div>
        <div><b>{e(columns[1])}</b><p>{e(fit)}</p></div><div><b>{e(columns[2])}</b><p>{e(proof)}</p></div></section>'''
    options=''.join(f'<option>{e(row[1])}</option>' for row in item['rows'])
    checks=''.join(f'<label><input type="checkbox"><span>{e(step)}</span></label>' for step in item['steps'])
    questions=''.join(f'<details><summary>{e(question)}{svg("down",18)}</summary><p>{e(answer)}</p></details>' for question,answer in item['faq'])
    return f'''<article class="sg-guide">{lead}<div class="w-max sg-body">
    {related}<section class="sg-method"><h2>{t('How to compare','أساس المقارنة')}</h2><p>{e(item['method'])}</p>
    <a href="#demo">{t('Jump to the demo checklist','انتقل إلى قائمة اختبار العرض')} {svg("down",17)}</a></section>
    <h2>{t('Where each product fits','متى يناسبك كل منتج؟')}</h2>
    <p class="sg-source">{disclaimer}</p>
    <div class="sg-rows">{cards}</div>
    <section class="sg-focus"><h2>{e(item['case_title'])}</h2><p>{e(item['case'])}</p></section>
    <section class="sg-work" id="demo"><h2>{t('Test a supplier demo','اختبر العرض العملي للمورّد')}</h2>
    <p>{t('Check a step only after you see the evidence. Each product keeps its own list on this page until you reload. Print a copy for your evaluation file.',
    'ضع علامة عند كل خطوة بعد الاطلاع على الدليل. لكل منتج قائمة مستقلة تبقى حتى تعيد تحميل الصفحة. اطبع نسخة لملف التقييم.')}</p>
    <div class="sg-bar" hidden><label>{t('Product','المنتج')} <select dir="auto">{options}</select></label>
    <output aria-live="polite" data-complete="{t('Checks complete','خطوات مكتملة')}"></output></div>
    <div class="sg-checks">{checks}</div>
    <div class="sg-actions" hidden><button type="button" data-sheet>{t('Print checklist','اطبع القائمة')}</button>
    <button type="button" data-clear>{t('Reset this product','امسح اختيارات هذا المنتج')}</button></div></section>
    <section class="sg-faq"><h2>{t('Questions buyers ask','أسئلة فرق المشتريات')}</h2>{questions}</section>
    <h2>{t('Related comparisons','مقارنات ذات صلة')}</h2>{tiles(lang,route,svg,key)}{end}</div></article>'''
