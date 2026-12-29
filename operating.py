"""Public pages for the lifecycle and the dual evidence assessment."""
from html import escape as e
from pathlib import Path
import math
from operating_data import JOURNEY, MATURITY, KEYS, STEPS, PHASES
from capability_data import DOMAINS
from journey import journey
from capability import capability

ROOT = Path(__file__).resolve().parent
HUB = JOURNEY
SHARES = {}
BOOKS = {}
TITLES = {
    JOURNEY: ("Procurement journey", "رحلة المشتريات"),
    MATURITY: ("Procurement maturity review", "تقييم نضج المشتريات"),
}
DESC = {
    JOURNEY: ("Follow 17 procurement stages from demand planning to contract exit. Assign RACI roles, check approvals, set service targets and download templates.",
              "تابع 17 مرحلة من تخطيط الطلب إلى إقفال العقد. وزّع المسؤوليات، وراجع الصلاحيات، وحدّد مدد الخدمة، ونزّل النماذج."),
    MATURITY: ("Assess your procurement skills or your organisation’s maturity across eight areas. Use evidence to prioritise a 90-day improvement plan.",
               "قيّم مهاراتك في المشتريات أو نضج مؤسستك عبر ثمانية مجالات. استخدم الأدلة لترتيب أولويات خطة تطوير لمدة 90 يومًا."),
}
TAGS = {
    JOURNEY: "end to end lifecycle process map SLA RACI request policy procedures stakeholders procurement plan procure to pay source to pay governance workflow approvals responsibility matrix service level agreement المسار مراحل إجراءات دورة المشتريات مصفوفة المسؤوليات توزيع المسؤوليات مسؤوليات التوريد حوكمة الصلاحيات أصحاب المصلحة اتفاقية مستوى الخدمة",
    MATURITY: "individual assessment competence skills organisation organization benchmark CPO capability training maturity test self assessment team development مهارات فردي مؤسسي تقييم ذاتي تقييم النضج المؤسسي اختبار قدرات قياس نضج المشتريات نضج المؤسسة تطوير فريق"
}
METHODS = {
    JOURNEY: [
        ("OCDS · contracting stages", "مراحل التعاقد وفق معيار بيانات التعاقد المفتوح", "https://standard.open-contracting.org/latest/en/primer/how/"),
        ("UK Cabinet Office · Sourcing Playbook", "دليل التوريد البريطاني", "https://www.gov.uk/government/publications/the-sourcing-and-consultancy-playbooks/the-sourcing-playbook-html"),
        ("New Zealand · contract management plans", "نيوزيلندا · خطط إدارة العقود", "https://www.procurement.govt.nz/guides/guide-to-procurement/manage-the-contract/creating-a-contract-management-plan/"),
        ("World Bank · contract management", "البنك الدولي · إدارة العقود", "https://thedocs.worldbank.org/en/doc/91fb360c22051e5c09809215cb32f117-0290012024/original/Contract-Management-Practice-Procurement-Guidance-June-2024.pdf"),
        ("Saudi Arabia · local content certificate", "السعودية · شهادة المحتوى المحلي", "https://my.gov.sa/en/services/2159370")
    ],
    MATURITY: [
        ("European Commission · ProcurCompEU", "المفوضية الأوروبية · إطار كفاءات المشتريات", "https://commission.europa.eu/funding-and-tenders/tools-public-buyers/professionalisation-public-buyers/procurcompeu-european-competency-framework-public-procurement-professionals_en"),
        ("MAPS · procurement systems", "منهجية تقييم أنظمة المشتريات MAPS", "https://www.mapsinitiative.org/en/methodology.html"),
        ("OECD · procurement performance", "منظمة التعاون الاقتصادي والتنمية · أداء المشتريات", "https://www.oecd.org/en/publications/public-procurement-performance_0dde73f4-en.html")
    ]
}


def refs(lang, key):
    for en, ar, url in METHODS[key]:
        yield (ar if lang == "ar" else en, url.replace("/en/services/2159370", "/ar/services/2159370") if lang == "ar" else url)


def info(lang, key):
    ar = lang == "ar"
    return dict(title=TITLES[key][ar], description=DESC[key][ar], sources=[url for _, url in refs(lang,key)])


def index(rows, ar):
    for key in KEYS:
        rows.append([('/ar/' if ar else '/') + key + '/', ("أدوات المشتريات" if ar else "Procurement toolkit"),
                     TITLES[key][ar], TAGS[key] + "\n" + DESC[key][ar], "tool"])


def install(stage):
    from methods import asset
    for lang in ("en","ar"):
        name=f'procurement-handover-{lang}.xlsx'
        BOOKS[lang]=asset(stage,name,(ROOT/'models'/name).read_bytes())
    for key in KEYS:
        for lang in ("en", "ar"):
            name = f"{key}-{lang}.jpg"
            SHARES[lang,key] = asset(stage, name, (ROOT/'cards'/name).read_bytes())


def enrich(data, lang, key, site, route):
    graph = data["@graph"]
    url = site + route(lang, key)
    page = graph[-1]
    page.update({"@type":"WebPage", "citation":info(lang,key)["sources"], "breadcrumb":{"@id":url+"#crumbs"}})
    crumbs = [(site+route(lang),"الرئيسية" if lang=="ar" else "Home"),
              (site+route(lang,"toolkit"),"أدوات المشتريات" if lang=="ar" else "Procurement toolkit"),
              (url,TITLES[key][lang=="ar"])]
    graph.append({"@type":"BreadcrumbList","@id":url+"#crumbs","itemListElement":[
        {"@type":"ListItem","position":i,"name":name,"item":link} for i,(link,name) in enumerate(crumbs,1)]})
    items = [(s["key"],s["title"]) for s in STEPS] if key==JOURNEY else [(f"area-{k}",s) for k,s in enumerate(DOMAINS,1)]
    page["mainEntity"]={"@type":"ItemList","numberOfItems":len(items),"itemListElement":[
        {"@type":"ListItem","position":i,"name":label[lang=="ar"],"url":url+'#'+slug} for i,(slug,label) in enumerate(items,1)]}


def diagram(number):
    """Orbital progress indicator. The number and action are also visible in text."""
    circles=[]
    for i in range(number):
        a = math.tau * i/number - math.pi/2
        x, y = 112 + 94*math.cos(a),112 + 94*math.sin(a)
        circles.append(f'<circle class="op-node" cx="{x:.2f}" cy="{y:.2f}" r="5.7"/>')
    return f'''<svg viewBox="0 0 224 224" aria-hidden="true" class="op-orbit" width="216" height="216">
    <g class="op-globe" stroke="currentColor" stroke-width="1.2" fill="none" transform="rotate(-24 112 112)">
    <circle cx="112" cy="112" r="75"/><ellipse cx="112" cy="112" rx="38" ry="75"/>
    <ellipse cx="112" cy="112" rx="75" ry="25"/><path d="M42 88Q112 51 182 88M42 136Q112 173 182 136"/>
    </g><circle cx="112" cy="112" r="94" fill="none" stroke="#589493" stroke-width="2"/>
    <circle class="op-arc" cx="112" cy="112" r="105" fill="none" stroke="#a8d959" stroke-width="2" stroke-dasharray="212 448"/>
    {''.join(circles)}</svg>'''


def page(lang,key,route,svg,person):
    ar = lang == 'ar'
    t = lambda en,arabic: arabic if ar else en
    j = key == JOURNEY
    summary = t('Follow a purchase from the first request to the final handover. At each step, find who decides, which evidence to keep and when to escalate.',
                'تتبّع عملية الشراء من أول طلب حتى التسليم النهائي. اعرف في كل خطوة من يقرّر، وما الإثبات المطلوب، ومتى تصعّد.') if j else t(
                'Review your own practice or assess a team. Use 16 questions to build an evidence-based plan for the next 90 days.',
                'راجع ممارستك أو قيّم فريقك. أجب عن 16 سؤالًا لبناء خطة مبنية على الأدلة للتسعين يومًا المقبلة.')
    label = t('Steps reviewed','خطوات مراجَعة') if j else t('Practices rated','ممارسات مقيّمة')
    total = len(STEPS) if j else 16
    where = (JOURNEY,MATURITY,'dashboard')
    links = ''.join(f'<a href="{route(lang,path)}"'+(' aria-current="page"' if key==path else '')+f'>{svg(ico,18)}{title}</a>' for path,ico,title in zip(
        where,['compass','check','chart'],[t('Journey','الرحلة'), t('Maturity','النضج'), t('Dashboards','لوحات الأداء')]))
    ref = ''.join(f'<li><a href="{e(url)}" hreflang="{lang if "my.gov.sa" in url else "en"}">{e(name)}{svg("arrow",16)}</a></li>' for name,url in refs(lang,key))
    small = t('An adaptable operating example. Confirm applicable law, delegation, funding terms and deadlines with the authorised owner. Internal targets cannot replace them.',
        'مثال تشغيلي قابل للتكييف. ثبّت مع صاحب الصلاحية الأنظمة والتفويض وشروط التمويل والمُهل المنطبقة، فهي مقدّمة على الأهداف الداخلية.') if j else t(
        'An original self-review. The frameworks below informed the topics. The scale is specific to this tool and carries no certification or external percentile.',
        'تقييم ذاتي مستقل تسترشد محاوره بالمراجع أدناه. المقياس خاص بهذه الأداة ولا يمنح شهادة أو ترتيبًا مقارنة بجهات أخرى.')
    body = journey(lang,route,svg,BOOKS[lang]) if j else capability(lang,route,svg)
    return f'''<article class="op" id="op-{'journey' if j else 'maturity'}">
    <div class="op-top"><div class="w-max op-in">
      <nav class="op-nav" aria-label="{t('Procurement tools','أدوات المشتريات')}">{links}</nav>
      <div class="op-title"><div><h1>{TITLES[key][ar]}</h1><p>{summary}</p>
      <a class="op-by" href="{route(lang,'about')}">{person}{svg("arrow",15)}</a> <a class="op-by op-file-jump op-only" href="#op-files">{svg("download",15)}{t("Save or resume","حفظ أو استئناف")}</a></div>
      <div class="op-meter" aria-hidden="true">{diagram(total)}
      <div><b dir="ltr"><span id="op-count">0</span><small> / {total}</small></b><span>{label}</span></div></div></div></div></div>
    <div class="w-max op-content">
    <noscript><p>{t('Read the steps below or print this page. Enable JavaScript for calculations and file exports.', 'اقرأ التفاصيل أدناه أو اطبع الصفحة. فعّل جافاسكربت للحساب وتصدير الملفات.')}</p></noscript>
    {body}
    <section id="op-files" class="op-files op-only"><h2>{t("Save your work","احفظ عملك")}</h2>
    <p>{t("This tool works in this page’s memory. Save a local file before leaving or reloading. Use anonymous references. Your file includes your answers.","تعمل الأداة في ذاكرة هذه الصفحة. احفظ ملفًا محليًا قبل المغادرة أو التحديث. استخدم مراجع مجهولة الهوية. يشمل الملف إجاباتك.")}</p>
    <div class="op-actions">
    <button type="button" id="op-save">{svg("download",18)}{t("Save progress","حفظ التقدم")}</button>
    <button type="button" id="op-open">{t("Resume from file","استئناف من ملف")}</button>
    <input type="file" id="op-file" hidden accept=".json,application/json">
    <button type="button" id="op-reset">{t("Clear entries","مسح المدخلات")}</button>
    </div><p role="status" id="op-message"></p>
    <div id="op-confirm" hidden><strong tabindex="-1"></strong><div class="op-actions"><button type="button" id="op-back">{t("Keep working","متابعة العمل")}</button>
    <button type="button" id="op-replace">{t("Confirm replacement","تأكيد الاستبدال")}</button></div></div>
    </section>
    <section class="op-end"><div><h2>{t("Apply this with your team","طبّق ذلك مع فريقك")}</h2><p>{small}</p>
    <a class="op-btn" href="{route(lang,'contact')}">{svg("chat",18)}{t("Ask Abdulmajeed","تواصل مع عبدالمجيد")}</a></div>
    <div><h2>{t("Method references","مراجع المنهجية")}</h2><ul>{ref}</ul></div></section>
    </div></article>'''


def feature(lang,route,svg):
    t=lambda a,b:b if lang=='ar' else a
    links=''
    for path,icon,name,subtitle in [
        (JOURNEY,'compass',t("Follow a purchase","تتبّع عملية شراء"),t("17 steps, roles and templates","17 خطوة مع الأدوار والنماذج")),
        ('dashboard','chart',t("Review performance","راجع الأداء"),t("Eight dashboards, one set of orders","ثماني لوحات لمجموعة طلبات واحدة")),
        (MATURITY,'check',t("Assess maturity","قيّم النضج"),t("A 90-day plan for you or your team","خطة 90 يومًا لك أو لفريقك"))
    ]:
        links+=f'<a href="{route(lang,path)}"><i>{svg(icon,26)}</i><span><strong>{name}</strong><small>{subtitle}</small></span>{svg("arrow",18)}</a>'
    return f'''<nav class="op-ways w-max" aria-label="{t("Procurement practice","تطبيق المشتريات")}">{links}</nav>'''


def integrate(text,lang,key,route,svg,assets):
    t=lambda a,b:b if lang=='ar' else a
    if key in KEYS:
        js='journey.js' if key==JOURNEY else 'maturity.js'
        text=text.replace('</head>',assets['operating.css']+'</head>',1)
        text=text.replace('</body>',assets[js]+'</body>',1)
    if key=='toolkit':
        anchor='<div class="ux-launch">'
        extra=''.join(f'<a href="{route(lang,k)}">{svg(ico,19)}{t(*TITLES[k])}{svg("arrow",16)}</a>' for k,ico in zip(KEYS,['compass','check']))
        assert anchor in text
        text=text.replace(anchor,anchor+extra,1)
    related={
        'assessment': ('<nav class="sp-cross"', t("Prefer a full review?","تفضّل تقييمًا شاملًا؟"),
                       [(MATURITY+'#individual',t('Assess my skills','قيّم مهاراتي')),(MATURITY+'#organisation',t('Assess my organisation','قيّم مؤسستي'))]),
        'staffing': ('<div class="wrap sp-plan">', t("Check workload assumptions","اختبر فرضيات عبء العمل"),
                     [('dashboard#people',t('Capacity by buyer','الطاقة حسب المشتري')),(JOURNEY+'#need',t('Who owns each step?','من يتولّى كل خطوة؟'))]),
        'learn': ('<div class="wrap lwrap">', t("Put this into practice","طبّق ما تعلّمت"),
                  [(JOURNEY,t(*TITLES[JOURNEY])),(MATURITY+'#individual',t('Assess my skills','قيّم مهاراتي'))]),
        'excellence': ('<div class="ux-bar">',t("Work with these templates","طبّق هذه النماذج"),
                       [(JOURNEY,t(*TITLES[JOURNEY])),(MATURITY+'#organisation',t('Assess my organisation','قيّم مؤسستي'))])
    }
    if key in related:
        mark,head,dest=related[key]
        buttons=''.join(f'<a href="{route(lang,k.partition("#")[0])}{("#"+k.partition("#")[2]) if "#" in k else ""}">{name}{svg("arrow",16)}</a>' for k,name in dest)
        bar=f'<nav class="op-related w-max" aria-label="{head}"><b>{head}</b>{buttons}</nav>'
        if mark not in text: raise ValueError((key,lang,mark))
        text=text.replace(mark,bar+mark,1)
    return text
