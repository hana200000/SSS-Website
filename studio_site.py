"""Shared directory, navigation, metadata and discovery for both locales."""
from pathlib import Path
from html import escape
from importlib import import_module
import re
import json
import shutil

ROOT = Path(__file__).resolve().parent
# Headline, short positioning, secondary search terms, follow-ups and icon.
PAGES = {
 'ai': (('AI Prompt Studio','استوديو أوامر الذكاء الاصطناعي'),
        ('Choose a procurement task and adapt a prompt for ChatGPT or Copilot. Check your answer against a worked example.',
         'اختر مهمة في المشتريات وصمّم لها أمرًا يناسب ChatGPT أو Copilot. قارن النتيجة بالمثال المحلول.'),
        'AI Studio\nChatGPT\nCopilot\nAI prompts\nAI for procurement\nذكاء اصطناعي\nالذكاء الاصطناعي\nبرومبت\nأوامر\nقوالب الأوامر',
        ('practice','audit','desk'),
        'M4 3h13v10H9l-5 4V3zm4 4h5m-5 3h2m7 3 1.4 3.6L22 18l-3.6 1.4L17 23l-1.4-3.6L12 18l3.6-1.4z'),
 'practice': (('AI in procurement','تطبيقات الذكاء الاصطناعي في المشتريات'),
        ('Take one purchase from a spreadsheet to a decision. Try the bilingual contract review or practice negotiating a delivery date.',
         'تابع طلب شراء من جدول البيانات إلى القرار. قارن بين نصّين تعاقديين أو تدرّب على التفاوض بشأن موعد التسليم.'),
        'Microsoft 365\nAI playbooks\nChatGPT Copilot Excel Word PowerPoint Outlook Teams Power BI Power Automate\nكوبايلوت\nإكسل وورد باوربوينت\nتطبيقات',
        ('ai','desk','roadmap'),
        'M3 3h18v14H3zM8 21h8m-4-4v4m-2-15 6 4-6 4z'),
 'audit': (('Procurement Audit Center','مركز تدقيق المشتريات'),
        ('Trace a payment, test the evidence and turn your findings into actions. Start with a fictional case or open the review register.',
         'تتبّع دفعة وافحص الأدلة وحدّد الإجراء المناسب لكل ملاحظة. ابدأ بحالة افتراضية أو افتح سجل التدقيق.'),
        'audit assurance controls evidence findings register\nضوابط رقابة تدقيق المشتريات مراجعة ملاحظات التأكيد',
        ('roadmap','insights','ai'),
        'M13 3H3v18h9M7 8h6m-6 4h3m-3 4h2M20 13a4 4 0 1 1-8 0 4 4 0 1 1 8 0zm-1 3 3 4'),
 'roadmap': (('Procurement development plan','خطة تطوير المشتريات'),
        ('Decide where your team needs work, build a 90-day plan or choose an assignment for your next role.',
         'حدّد أولويات التطوير لفريقك، وأعدّ خطة لتسعين يومًا أو اختر تمرينًا يؤهّلك لدورك القادم.'),
        'maturity assessment\ncompetency framework CIPS\ncapability gaps\nتقييم النضج\nالتميز\nالتطوير الوظيفي\nمهارات',
        ('audit','practice','insights'),
        'M2 20h6v-5h5v-5h5V4h4M2 12l8-8m-7 0h7v7'),
 'insights': (('Procurement charts and guides','رسوم المشتريات وأدلّتها المرئية'),
        ('Choose a chart for your question, explore the numbers behind it and download a visual guide for your next meeting.',
         'اختر الرسم الأنسب لسؤالك وراجع الأرقام التي يستند إليها، ثم نزّل دليلًا مرئيًا لاجتماعك القادم.'),
        'data visualization dashboard studio\ncharts infographics\nبيانات رسوم بيانية إنفوجرافيك لوحات مؤشرات',
        ('desk','practice','roadmap'),
        'M3 3v18h18M7 17v-5m5 5V8m5 9v-7M5 8l6-5 5 3 5-4'),
 'desk': (('Procurement reference desk','مرجع المشتريات'),
        ('Check a KPI, measure supplier concentration or plan a trial before buying an AI service.',
         'راجع مؤشر أداء، أو احسب تركّز الإنفاق لدى المورّدين، أو خطّط لتجربة خدمة ذكاء اصطناعي قبل شرائها.'),
        'KPI library metrics\nSaudi procurement\ntechnology platforms procurement\nمؤشرات الأداء\nتقنيات المشتريات\nالسعودية',
        ('insights','ai','audit'),
        'M2 4q6-2 10 2 4-4 10-2v15q-6-2-10 2-4-4-10-2zM12 6v15M5 8l4 1m-4 3 4 1m6-4 4-1m-4 5 4-1')
}
MENU=(
 (('Tools','الأدوات'),(
    ('decision',('Compare offers','قارن العروض')),('lab',('Life-cycle cost &amp; scoring','تكلفة دورة الحياة وتقييم العروض')),
    ('templates',('Templates','النماذج')),('audit',('Procurement audit','تدقيق المشتريات')),('desk',('KPIs and calculators','المؤشرات والحاسبات')),('toolkit',('All tools','جميع الأدوات')))),
 (('AI Studio','الذكاء الاصطناعي'),(
    ('ai',('Prompt builder','منشئ الأوامر')),('practice',('ChatGPT and Copilot','تطبيقات ChatGPT وCopilot')),
    ('practice#clauses',('Check a bilingual clause','قارن بندًا باللغتين')),('desk#buying',('Buying AI services','شراء خدمات الذكاء الاصطناعي')))),
 (('Learn','التعلّم'),(
    ('hub',('Find a learning path','اختر مسارك')),('academy',('Procurement academy','أكاديمية المشتريات')),
    ('learn#lifecycle',('Procurement lifecycle','دورة المشتريات')),('roadmap',('Team maturity','نضج الفريق')),
    ('roadmap#careers',('Career development','التطوير المهني')),('insights',('Data visualization','عرض البيانات')))),
 (('Library','المكتبة'),(
    ('library',('All resources','جميع الموارد')),('dictionary',('Dictionary','قاموس المشتريات')),('books',('Books','الكتب')),
    ('insights#posters',('Infographics','الأدلة المرئية')),('journal',('Guides and articles','الأدلة والمقالات')),('desk#saudi',('Saudi procurement','المشتريات في السعودية')))),
 (('Advisory','الاستشارات'),(
    ('about',('About Abdulmajeed','نبذة عن عبدالمجيد')),('services/consulting',('Consulting','الاستشارات')),
    ('services/training',('Training','التدريب')),('cases',('Case studies','دراسات الحالة')),('services',('All services','جميع الخدمات')))),
)
LINKS=[
 ('ai/#prompts','Procurement prompt library','مكتبة أوامر المشتريات','prompt library'),
 ('ai/#frameworks','Five ways to write a prompt','خمسة أطر لصياغة الأوامر','RISE TAG RTF CARE BAB'),
 ('audit/#payment','Check for a duplicate payment','تحقق من تكرار السداد','duplicate invoice payment\nدفعة مكررة\nتكرار الدفع\nفاتورة مكررة'),
 ('audit/#register','Audit evidence register','سجل أدلة التدقيق','72 audit checklist\nقائمة التحقق'),
 ('audit/#cases','Saudi audit cases','حالات تدقيق سعودية','Saudi audit'),
 ('roadmap/#plan','90-day improvement plan','خطة تحسين لتسعين يومًا','90 day roadmap'),
 ('roadmap/#careers','Career development paths','مسارات التطوير المهني','competency'),
 ('desk/#kpi','KPI library','مكتبة مؤشرات الأداء','KPI\nKey performance indicators'),
 ('desk/#saudi','Saudi procurement resources','مراجع المشتريات السعودية','Etimad\nاعتماد\nالمحتوى المحلي'),
 ('desk/#buying','Buying AI services','شراء خدمات الذكاء الاصطناعي','Procurement of AI'),
 ('desk/#technology','Procurement technology map','خريطة تقنيات المشتريات','ERP\nSource to pay'),
 ('desk/#calculate','Supplier concentration calculator','حاسبة تركّز الإنفاق','spend concentration'),
 ('insights/#charts','Choose the right chart','اختر الرسم المناسب','dashboard\nPower BI'),
 ('insights/#posters','Download visual guides','تنزيل الأدلة المرئية','infographics\nإنفوجرافيك'),
 ('practice/#clauses','Compare Arabic and English requirements','قارن المتطلبات بالعربية والإنجليزية','bilingual clause\ntranslation\nترجمة'),
 ('practice/#negotiate','Negotiate a delivery date','تفاوض على موعد التسليم','negotiation simulator\nمحاكاة التفاوض')
]

def icon(key):
    return '<svg aria-hidden="true" viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round"><path d="'+PAGES[key][4]+'"/></svg>'

def index(rows,ar):
    prefix='/ar/' if ar else '/'
    for k,(title,deck,keywords,*_) in PAGES.items():
        rows.append([prefix+k+'/',('Interactive tools','أدوات تفاعلية')[ar],title[ar],'\n'.join((*title,*deck,keywords)),'tool'])
    from features.practice import GUIDES
    tutorials=[(f'practice/#guide-{g[0]}',g[3][0]+' · '+g[1], g[3][1]+' · '+g[1],g[1]) for g in GUIDES]
    for path,en,arabic,terms in LINKS+tutorials:
        page=path.split('/')[0]
        rows.append([prefix+path,PAGES[page][0][ar],(en,arabic)[ar],'\n'.join((en,arabic,terms)),'tool'])
    from features.ai import jobs
    for en,arabic in zip(jobs(),jobs(True)):
        rows.append([prefix+'ai/#job-'+en[0],PAGES['ai'][0][ar],(en,arabic)[ar][3],'\n'.join((en[3],arabic[3],en[1],'prompt ChatGPT Copilot أمر')),'tool'])
    rows[0][-1].update(count=len(rows),date='2026-12-21')

def prepare(root):
    assets=root/'assets'
    for name in ('sphere.css','sphere.js'):
        shutil.copyfile(ROOT/name,assets/name)
    for slug in PAGES:
        for ext in ('css','js'):
            name=f'{slug}.{ext}'
            shutil.copyfile(ROOT/'features'/name,assets/('sp-'+name))
    for folder in (assets,assets/'paired'):
        script=folder/'saved.js'
        js=script.read_text()
        extra=''.join(f"    '/{slug}/': /^[a-z][a-z0-9-]*$/,\n" for slug in PAGES)
        js=js.replace('const sections = {','const sections = {\n'+extra)
        js=js.replace('function toggle(path,remove) {',"""if(document.querySelector('main.sp')){
    window.ssBookmark=(id,name)=>{
      const path=page+(id?'#'+id:'');
      if(!valid(path) || (id&&!document.getElementById(id)))return false;
      names.set(path,String(name||pageTitle).slice(0,160));
      toggle(path);return saved.has(path);
    };
  }
  function toggle(path,remove) {""")
        js=js.replace("panel.append(bar,current,note,empty,list,status);","""const resume=create('a','sv-academy');
  resume.href=prefix+'/academy/';
  panel.append(bar,current,note,empty,list,resume,status);""")
        js=js.replace("note.textContent=privacy();","""note.textContent=privacy();
    let completed=0;
    try{
      const record=JSON.parse(sessionStorage.getItem('ss-sphere:academy:1'));
      if(Array.isArray(record) && record.length===10)
        completed=record.slice(1).filter(k=>Number.isInteger(k)&&k>=3&&k<=5).length;
    }catch{}
    resume.textContent=completed?t('Academy · '+completed+' of 9 reviewed in this tab','الأكاديمية · راجعت '+number(completed)+' من ٩ في هذه التبويبة'):t('Academy · Practice a decision','الأكاديمية · تدرّب على اتخاذ قرار');""")
        script.write_text(js)
        script=folder/'front.js'
        script.write_text(script.read_text().replace("['decision/','services/consulting/','workbooks/','workbench/','hub/','learn/','dictionary/','contact/']","['decision/','ai/','audit/','templates/','roadmap/','insights/','hub/','contact/']"))
    redir=root/'_redirects'
    redir.write_text(re.sub(r'^/(ar/)?insights/ .*?\n','',redir.read_text(),flags=re.M))

def build(root):
    urls=[]
    for ar in (False,True):
        prefix='/ar/' if ar else '/'
        base=(root/prefix[1:]/'academy/index.html').read_text(encoding='utf8')
        for slug,(titles,descs,_,others,_) in PAGES.items():
            route=prefix+slug+'/'
            urls.append('<url><loc>https://ss-sphere.com'+route+'</loc></url>')
            d=root/route[1:]
            d.mkdir(exist_ok=True)
            s=base.replace('/academy/', '/'+slug+'/').replace('data-page="academy"',f'data-page="{slug}"')
            title,desc=titles[ar],descs[ar]
            full=title+' | Strategic Sourcing Sphere'
            heading=re.search('<title>(.*?)</title>',s)[1]
            old_desc=re.search('<meta name="description" content="(.*?)"',s)[1]
            s=s.replace(heading,escape(full)).replace(old_desc,escape(desc))
            def schema(m):
                obj=json.loads(m[1])
                page=obj['@graph'][-1]
                assert page['@type']=='WebPage'
                page.update(name=title,description=desc)
                return '<script type="application/ld+json">'+json.dumps(obj,ensure_ascii=False)+'</script>'
            s=re.sub(r'<script type="application/ld\+json">(.*?)</script>',schema,s)
            s=s.replace('<link rel="stylesheet" href="/assets/academy.css"><script src="/assets/academy.js" defer></script>','')
            s=s.replace('</head>',f'<link rel="stylesheet" href="/assets/sphere.css"><link rel="stylesheet" href="/assets/sp-{slug}.css"><script defer src="/assets/sphere.js"></script><script defer src="/assets/sp-{slug}.js"></script></head>')
            links=''.join(f'<a class="sp-card" href="{prefix}{k}/">{icon(k)}{PAGES[k][0][ar]}</a>' for k in others)
            crumb=('Home','الرئيسية')[ar]
            related=('Explore related tools','أدوات ذات صلة')[ar]
            body=import_module('features.'+slug).render(ar)
            top=f"""<main id="main" tabindex="-1" class="sp sp-{slug}"><div class="sp-width">
             <div class="sp-head"><div class="sp-stamp">{icon(slug)}</div><div>
              <div class="sp-breadcrumb"><a href="{prefix}">{crumb}</a><span aria-hidden="true">/</span><a href="{prefix}hub/#guide">{('Find a tool','اختر أداة')[ar]}</a></div>
              <h1>{title}</h1><p class="sp-description">{desc}</p>
             </div></div>{body}
             <section class="sp-tail"><h2>{related}</h2><div class="sp-grid sp-three">{links}</div></section>
             <div role="status" id="sp-status" aria-atomic="true"></div></div></main>"""
            original=re.search(r'<main .*?</main>',s,re.S)[0]
            s=s.replace(original,top)
            # Keep links to the Academy in the original shared header and footer.
            original_nav=base[base.index('<header>'):base.index('</header>')+9]
            s=s[:s.index('<header>')]+original_nav+s[s.index('</header>')+9:]
            s=s[:s.index('<footer>')]+base[base.index('<footer>'):]
            s=re.sub(r'href="(/(?:ar/)?)academy/" class="language"',rf'href="\1{slug}/" class="language"',s)
            (d/'index.html').write_text(s,encoding='utf8')
    f=root/'sitemap.xml'
    f.write_text(f.read_text().replace('</urlset>','\n'.join(urls)+'\n</urlset>'))


def streamline(s,root):
    """Share only the global navigation scripts and subset font families. Preserve local styles."""
    import delivery, hashlib
    assets=root/'assets'
    styles=re.compile(r'<link rel="stylesheet" href="/assets/([a-zA-Z0-9.-]+\.css)">')
    parts=styles.findall(s)
    assert len(parts)==5, parts
    base=b'\n'.join((assets/p).read_bytes() for p in parts[:3])
    # Shared archive rules are pruned against the actual page. Keep all interactive element CSS.
    base=delivery.styles(delivery.page_rules(base,s,root))
    css=base+b'\n'+b'\n'.join((assets/p).read_bytes() for p in parts[3:])
    sheet='sheet-'+hashlib.sha256(css).hexdigest()[:12]+'.css'
    (assets/sheet).write_bytes(css)
    s=styles.sub('',s)
    s=re.sub(r'(<link rel="preload" as="font"[^>]+/identity/)Noto-Sans-Arabic-(Bold|Regular).woff2',r'\1Sphere-Arabic-\2-v1.woff2',s)
    entry='<link rel="stylesheet" href="/assets/'+sheet+'">'
    if '<html lang="en"' in s:
        fonts=['identity/Sphere-Latin-Bold-v1.woff2','identity/Sphere-Latin-Regular-v1.woff2','fonts/Fraunces_400Regular.woff2']
        entry+=''.join(f'<link rel="preload" as="font" type="font/woff2" crossorigin href="/assets/{font}">' for font in fonts)
    script=re.compile(r'<script src="/assets/([a-zA-Z]+\.js)" defer></script>')
    sources=script.findall(s)
    assert len(sources)==4, sources
    js=b'\n;\n'.join((assets/p).read_bytes() for p in sources)
    name='tools-'+hashlib.sha256(js).hexdigest()[:12]+'.js'
    (assets/name).write_bytes(js)
    s=script.sub('',s)
    return s.replace('<title>',entry+'<script defer src="/assets/'+name+'"></script><title>')
