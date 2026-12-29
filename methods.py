"""Server-rendered, bilingual guides with optional, in-browser calculation."""
from html import escape as e
from pathlib import Path
import csv,hashlib,io,json,re
from methods_data import HUB,PRINCIPLES,MODELS,KEYS,META,PR,K,A,H,N,I,S,info_for,model
from method_principles import STEPS,SECTORS
ROOT=Path(__file__).parent
TITLE=('Procurement toolkit','أدوات المشتريات')
PUBLISHED='2026-12-29'
SHARES={}
BOOKS={}
SAMPLES={}
BLANKS={}
def info(lang,key):
    meta=info_for(key)
    ar=int(lang=='ar')
    return dict(title=meta['title'][ar],description=meta['desc'][ar],sources=[url for _,url in meta['refs']])
def index(rows,ar):
    for key in KEYS:
        m=info_for(key)
        rows.append([('/ar/' if ar else '/')+key+'/',TITLE[ar],m['title'][ar],m['tags']+' '+m['short'][ar]+'\n'+m['desc'][ar],'document' if key==PRINCIPLES else 'tool'])
def asset(stage,name,content):
    f=Path(name)
    uri=f'/assets/v/{f.stem}-{hashlib.sha256(content).hexdigest()[:18]}{f.suffix}'
    (stage/uri[1:]).write_bytes(content)
    return uri
def install(stage):
    for lang in ('en','ar'):
        name=f'procurement-analysis-{lang}.xlsx'
        BOOKS[lang]=asset(stage,name,(ROOT/'models'/name).read_bytes())
        for key in KEYS:
            slug=key.split('/')[-1]
            filename=f'method-{lang}-{slug}.jpg'
            SHARES[lang,key]=asset(stage,filename,(ROOT/'cards'/filename).read_bytes())
            if key==PRINCIPLES:continue
            data=model(slug,lang)
            out=io.StringIO(newline='')
            writer=csv.writer(out)
            writer.writerow([c[0] for c in data['cols']])
            BLANKS[lang,slug]=asset(stage,f'{slug}-blank.csv',out.getvalue().encode('utf-8-sig'))
            writer.writerows(data['rows'])
            SAMPLES[lang,slug]=asset(stage,f'{slug}-{lang}.csv',out.getvalue().encode('utf-8-sig'))
def mini(slug):
    # One small diagram per method, shared with the original social cards.
    body=''
    if slug==K:
        for n,(x,y,col) in enumerate([(7,6,'#6edccd'),(84,6,'#cafa70'),(7,51,'#83bde8'),(84,51,'#ffc671')]):
            body+=f'<rect x="{x}" y="{y}" rx="6" width="69" height="39" fill="{col}" opacity=".15"/>'
            for a,b,r in [[(19,15,6),(47,25,9)],[(17,26,5),(40,16,11)],[(25,19,5)],[(40,20,7)]][n]:
                body+=f'<circle cx="{x+a}" cy="{y+b}" r="{r}" fill="{col}"/>'
    elif slug==A:
        for n,h in enumerate([33,25,19,13,10,7]):
            body+=f'<rect x="{9+n*25}" y="{86-h*1.6}" width="16" height="{h*1.6}" rx="3" fill="{["#70e1ce","#70e1ce","#70e1ce","#a6cefa","#a6cefa","#ffc671"][n]}"/>'
        pts=[(17,68),(42,45),(67,30),(92,21),(117,15),(142,10)]
        body+='<polyline fill="none" stroke="#d7ff88" stroke-width="3" points="'+' '.join(f'{a},{b}' for a,b in pts)+'"/>'+''.join(f'<circle cx="{a}" cy="{b}" r="3.5" fill="#d7ff88"/>' for a,b in pts)
    elif slug==H:
        for n,x in enumerate([14,47,80,113,146]):
            c='#c4f881' if n<2 else '#7fdfd4'
            body+=f'<path d="M{x} 70 Q{x} 45 {31 if n<2 else x} 29" fill="none" stroke="{c}" stroke-width="2.8"/><circle cx="{x}" cy="73" r="8" fill="{c}"/>'
        for x in (31,80,113,146):body+=f'<circle cx="{x}" cy="22" r="{13 if x==31 else 8}" fill="{"#c4f881" if x==31 else "#7fdfd4"}"/>'
    elif slug==N:
        body='<path d="M54 9h53v78H54z" fill="#c4f881" opacity=".25"/><path d="M54 6v84M107 6v84" stroke="#c4f881" stroke-width="2" stroke-dasharray="4 4"/><path d="M12 33h95M54 64h94" stroke="#76dcd1" stroke-width="14" stroke-linecap="round"/><g fill="#d6fc83"><circle cx="107" cy="33" r="9"/><circle cx="54" cy="64" r="9"/></g>'
    elif slug==I:
        body='<path d="M10 79H150M10 56h140M10 33h140" stroke="#caebf0" opacity=".25"/><polyline fill="none" stroke="#73ddcd" stroke-width="4" points="10 74 48 49 82 55 115 25 150 12"/><path d="M10 33H150" stroke="#ffc671" stroke-width="3" stroke-dasharray="5 5"/><circle cx="115" cy="25" r="7" fill="#cafa70"/><circle cx="150" cy="12" r="7" fill="#cafa70"/>'
    else:
        for r,p,c in [(39,84,'#cafa70'),(27,65,'#7fdfd4'),(15,72,'#8fc8fd')]:
            body+=f'<circle cx="80" cy="48" r="{r}" fill="none" stroke="{c}" opacity=".18" stroke-width="8"/><circle cx="80" cy="48" r="{r}" fill="none" transform="rotate(-90 80 48)" pathLength="100" stroke="{c}" stroke-linecap="round" stroke-width="8" stroke-dasharray="{p} 100"/>'
    return f'<svg viewBox="0 0 160 96" class="mx-art" aria-hidden="true" width="160" height="96">{body}</svg>'
def enrich(data,lang,key,site,route):
    ar=lang=='ar'
    url=site+route(lang,key)
    page=data['@graph'][2]
    crumbs=[(('الرئيسية' if ar else 'Home'),site+route(lang)),(TITLE[ar],site+route(lang,HUB)),(info_for(key)['short'][ar],url)]
    data['@graph'].append({'@type':'BreadcrumbList','@id':url+'#crumbs','itemListElement':[{'@type':'ListItem','position':j+1,'name':label,'item':link} for j,(label,link) in enumerate(crumbs)]})
    if key!=PRINCIPLES:
        page['hasPart']={'@type':'WebApplication','@id':url+'#analysis','name':page['headline'],'description':page['description'],'url':url+'#analysis','applicationCategory':'BusinessApplication','operatingSystem':'Any','browserRequirements':'JavaScript','inLanguage':lang,'offers':{'@type':'Offer','price':'0','priceCurrency':'SAR'},'author':page['author']}
    else:
        page['articleSection']=[row[2][ar] for row in STEPS]
def link(lang,route,path):
    main,_,part=path.partition('#')
    return route(lang,main)+('#'+part if part else '')
def intro(lang,key,route,svg,person):
    ar=lang=='ar'
    t=lambda en,ab:ab if ar else en
    m=info_for(key)
    crumbs=f'''<nav aria-label="{t('Breadcrumb','مسار الصفحة')}"><a href="{route(lang)}">{t('Home','الرئيسية')}</a>{svg('arrow',14)}<a href="{route(lang,HUB)}">{TITLE[ar]}</a></nav>'''
    what=m['title'][ar]
    by=f'<a rel="author" href="{route(lang,"about")}">{svg("person",17)}{person}</a>'
    head=f'<div class="mx-heading"><div>{crumbs}{by}</div><h1>{e(what)}</h1><p>{e(m["desc"][ar])}</p></div>'
    return f'<div class="mx-stationery"><img src="/assets/identity/SS-Sphere-Header.svg" width="130" height="40" alt="Strategic Sourcing Sphere"><span>{person} · <bdi dir="ltr">ss-sphere.com{route(lang,key)}</bdi></span></div>'+head
def tail(lang,key,route,svg,person):
    ar=lang=='ar'
    t=lambda en,ab:ab if ar else en
    m=info_for(key)
    links=''.join(f'<a href="{e(url)}" lang="en" dir="ltr">{e(title)} {svg("arrow",15)}</a>' for title,url in m['refs'])
    note=t('The examples and decision rules here are illustrative.','الأمثلة وقواعد القرار هنا للتوضيح.')
    cards=''
    if key==PRINCIPLES:related=[(HUB,TITLE[ar]),('learn',t('Procurement lifecycle','دورة المشتريات')),('research',t('Original research','الأبحاث'))]
    else:related=[(HUB+'/'+k,META[k]['short'][ar]) for k in m['related']]+[(PRINCIPLES,PR['short'][ar])]
    for path,title in related:cards+=f'<a href="{route(lang,path)}">{e(title)}{svg("arrow",17)}</a>'
    return f'''<section class="mx-references"><h2>{t("Further reading","للتوسّع")}</h2><p>{note}</p><div>{links}</div></section>
    <section class="mx-connect"><div><h2>{t('Apply this with your team','طبّق المنهج مع فريقك')}</h2><p>{t("Ask","تواصل مع")} <a href="{route(lang,'about')}">{person}</a> {t("about a workshop or a sourcing decision. Share the question without confidential data.","حول ورشة عمل أو قرار توريد. اطرح سؤالك دون مشاركة بيانات سرّية.")}</p></div>
    <div><a class="mx-solid" href="{route(lang,'contact')}?topic=training">{svg("class",18)}{t("Request a workshop","اطلب ورشة عمل")}</a><a href="{route(lang,'contact')}?topic=consulting">{t("Discuss a decision","ناقش قرارًا")}{svg("arrow",17)}</a></div></section>
    <nav class="mx-more" aria-label="{t("Keep learning","تعلّم المزيد")}">{cards}</nav>'''
def simulation(lang):
    ar=lang=='ar'
    t=lambda a,b:b if ar else a
    blades=''.join(f'<path fill="currentColor" d="M55 48Q70 9 89 35Q77 27 63 53Z" transform="rotate({j*60} 55 55)"/>' for j in range(6))
    face=f'''<svg viewBox="0 0 110 110" aria-hidden="true" width="106" height="106"><circle cx="55" cy="55" r="50" stroke="#45757c" stroke-width="2" fill="#052936"/><circle cx="55" cy="55" r="46" stroke="#a3cbc9" stroke-width="4" fill="none" stroke-dasharray="1 7"/><g class="mp-rotor">{blades}<circle cx="55" cy="55" r="11" fill="currentColor"/><circle cx="55" cy="55" r="5" fill="#083249"/></g></svg>'''
    sliders=''
    for key,lo,n,en,ab in [('restore',1,4,'Hours to restore the line','ساعات استعادة التشغيل'),('cover',0,2,'Hours the standby pump can run','ساعات عمل المضخة الاحتياطية')]:
        sliders+=f'<label for="mp-{key}">{t(en,ab)} <bdi id="mp-{key}-n"></bdi></label><input type="range" min="{lo}" max="8" step="1" value="{n}" id="mp-{key}">'
    return f'''<section class="mp-simulation" id="mp-simulation" aria-label="{t("Test an outage","اختبر أثر التوقف")}" hidden>
      <div class="mp-reading">{face}<div aria-live="polite" aria-atomic="true"><span>{t("Potential downtime cost","تكلفة التوقّف المحتملة")}</span>
      <strong id="mp-cost"></strong><span>{t("Time without cover","وقت بلا تغطية")} · <bdi id="mp-gap"></bdi></span></div></div>
      <div class="mp-blocks" aria-hidden="true">{"<i></i>"*8}</div>
      <div class="mp-legend"><span>{t("Covered","مغطّى")}</span><span>{t("Stopped","متوقف")}</span><span>{t("Each block is 1 hour","كل وحدة ساعة")}</span></div>
      {sliders}<p id="mp-verdict"></p><button id="mp-trial" type="button">{t("Match the repair time","غطِّ وقت الإصلاح")}</button>
      </section>'''

def principles(lang,route,svg):
    ar=lang=='ar'
    t=lambda en,ab:ab if ar else en
    bands=[(t("Plan","خطّط"),0,3),(t("Source","اطرح وقيّم"),3,7),(t("Deliver","نفّذ وراجع"),7,10)]
    jumps=''.join(f'<a href="#phase-{a}"><bdi>{a+1:02}–{z:02}</bdi>{label}{svg("down",16)}</a>' for label,a,z in bands)
    body=f'''<div class="mp-story"><div>{svg('globe',34)}<h2>{t("A SAR 20 seal. A production line at risk.","حلقة إحكام بـ20 ريالًا. وخط إنتاج معرّض للتوقف.")}</h2>
    <p>{t("Fitting a replacement takes four hours. A standby pump covers two. At SAR 30,000 per stopped hour, the gap could cost SAR 60,000. How much standby time would protect the line?","تستغرق إعادة التشغيل بعد استبدال الحلقة أربع ساعات. تعمل المضخة الاحتياطية ساعتين. إذا كلّفت ساعة التوقف 30 ألف ريال فقد تبلغ تكلفة الفجوة 60 ألف ريال. كم ساعة تشغيل احتياطي تحمي الخط؟")}</p>
    <small>{t("Illustrative exposure only. Multiply uncovered hours by the hourly loss. No restart cost is assumed.","تقدير افتراضي للتعرّض للخسارة. اضرب ساعات التوقف غير المغطاة في تكلفة الساعة. لا يشمل المثال تكلفة إعادة التشغيل.")}</small>
    <nav aria-label="{t("Purchase stages","مراحل الشراء")}">{jumps}</nav>
    <button id="mp-print" type="button" hidden>{svg("note",18)}{t("Print workshop worksheet","اطبع ورقة عمل الورشة")}</button></div>{simulation(lang)}</div>'''
    def practice(a):
        prompt={
            0:(t("Longest acceptable outage","أقصى مدة مقبولة للتوقف"),t("Who confirms it, and how?","من يؤكّدها؟ وبأي دليل؟")),
            3:(t("Supplier claim to test","ادّعاء المورّد المطلوب اختباره"),t("Evidence needed before award","الدليل المطلوب قبل الترسية")),
            7:(t("Performance measure and target","مؤشر الأداء والمستهدف"),t("Owner and first review date","المسؤول وتاريخ أول مراجعة"))
        }[a]
        return '<div class="mp-paper">'+''.join(f'<div><b>{p}</b><i></i><i></i></div>'for p in prompt)+'</div>'
    for label,a,z in bands:
        body+=f'<section class="mp-phase" id="phase-{a}"><h2>{label}</h2><div>'
        for j in range(a,z):
            icon,dst,title,desc,record,action=STEPS[j]
            body+=f'''<section class="mp-step" id="principle-{j+1}"><bdi>{j+1:02}</bdi><div><h3>{e(title[ar])}</h3><p>{e(desc[ar])}</p>
            <p class="mp-record"><strong>{t("Keep on file","احفظ في الملف")}</strong>{e(record[ar])}</p><a href="{link(lang,route,dst)}">{svg(icon,19)}{e(action[ar])}{svg("arrow",16)}</a></div></section>'''
        body+='</div></section>'
        if a!=7:body+=practice(a)
    body+=f'<section class="mp-context"><h2>{t("What changes by sector?","ما الذي يختلف حسب القطاع؟")}</h2><div>'
    destinations=[(route(lang,'desk')+'#saudi',t('Check Saudi procurement rules','راجع مراجع المنافسات السعودية')),
                  (route(lang,'calculators')+'#tco',t('Compare lifecycle costs','قارن تكاليف دورة الحياة')),
                  (route(lang,'services/philanthropy'),t('Explore nonprofit support','تعرّف على دعم القطاع غير الربحي'))]
    for (title,desc),(href,topic) in zip(SECTORS,destinations):
        body+=f'<section><h3>{title[ar]}</h3><p>{desc[ar]}</p><a href="{href}">{topic} {svg("arrow",15)}</a></section>'
    body+=f'''</div></section>{practice(7)}<section class="mp-quiz"><h2>{t("Make the call","ما قرارك؟")}</h2>
    <p>{t("The backup bidder is 8% cheaper. It uses the same plant as the incumbent. What would you do before calling it a backup?","يقل سعر المورّد البديل 8% لكنه يستخدم مصنع المورّد الحالي نفسه. ماذا تفعل قبل اعتباره بديلًا جاهزًا؟")}</p>'''
    for q,resp in [
        (t('Split the volume immediately','أقسّم الكمية فورًا'),t('There may be commercial benefits, but a shutdown at the shared plant could stop both suppliers. Identify the common point of failure first.','قد توجد فائدة تجارية، لكن تعطل المصنع المشترك قد يوقف المورّدين معًا. حدّد نقطة التعطّل المشتركة أولًا.')),
        (t('Test a separate route under outage conditions','أختبر مسارًا مستقلًا عند توقف المصنع'),t('The strongest test. Ask for stock location, a tested alternative plant, available capacity and proof of delivery within the tolerable interruption. Record any gap.','هذا أقوى اختبار. تحقّق من مكان المخزون ووجود مصنع بديل مجرّب والطاقة المتاحة ودليل التسليم خلال مدة التوقف المقبولة. وثّق أي فجوة.')),
        (t('Count the discount as realised savings','أسجّل الخصم وفرًا محقّقًا'),t('A cheaper offer is still a proposal. Reconcile actual deliveries, transition costs and invoices before reporting realised savings.','السعر الأقل ما زال عرضًا. طابق التسليم الفعلي وتكاليف الانتقال والفواتير قبل تسجيل الوفر المحقّق.'))]:
        body+=f'<details name="decision"><summary>{q}{svg("down",18)}</summary><p>{resp}</p></details>'
    return body+'</section>'

def toolkit_book(lang,svg):
    return f'<a class="mx-book" href="{BOOKS[lang]}" download="ss-sphere-procurement-{lang}.xlsx">{svg("download",18)}{"نماذج Excel الستة" if lang=="ar" else "All six Excel templates"}</a>'
def worksheet(spec,lang):
    """The example stays readable and printable if scripts are unavailable."""
    heading='البيانات الافتراضية' if lang=='ar' else 'Example inputs'
    columns=''.join(f'<th scope="col">{e(title)}</th>' for _,title,_ in spec['cols'])
    rows=''
    for row in spec['rows']:
        cells=''.join(f'<td><bdi>{e(str(value))}</bdi></td>' for value in row[1:])
        rows+=f'<tr><th scope="row"><bdi>{e(str(row[0]))}</bdi></th>{cells}</tr>'
    return f'''<div id="mx-worksheet"><div class="mx-scroll" tabindex="0" role="region" aria-label="{heading}"><table><caption>{heading}</caption><thead><tr>{columns}</tr></thead><tbody>{rows}</tbody></table></div></div>'''

def workbench(lang,slug,route,svg):
    ar=lang=='ar'
    t=lambda en,ab:ab if ar else en
    m=META[slug]; spec=model(slug,lang)
    schema=e(json.dumps(spec,ensure_ascii=False,separators=(',',':')),quote=True)
    xl=toolkit_book(lang,svg)
    sample=f'<a href="{SAMPLES[lang,slug]}" download="{slug}-{lang}.csv">{svg("download",16)}{t("Filled CSV","مثال CSV")}</a>'
    blank=f'<a href="{BLANKS[lang,slug]}" download="{slug}-blank.csv">{svg("download",16)}{t("Blank CSV","نموذج CSV فارغ")}</a>'
    settings=''
    if spec['settings']:
        settings=f'<details class="mx-assume"><summary>{t("Change assumptions","تعديل الافتراضات")}{svg("down",16)}</summary><div id="mx-options"></div></details>'
    add='' if slug==N else f'<button type="button" id="mx-add">＋ {t("Add row","إضافة صف")}</button>'
    sheet=['Kraljic','ABC XYZ','Concentration','Negotiation','Indices','Scorecard'][spec['key']]
    columns=''.join(f'<li><code dir="ltr">{k}</code> {label}</li>' for k,label,_ in spec['cols'])
    limit=t("One row only","صف واحد فقط") if slug==N else t("Up to 250 rows","حتى 250 صفًا")
    reset=t('Reset example','استعادة المثال')
    return f'''<section class="mx-work" id="analysis" data-model="{schema}" aria-label="{e(m["short"][ar])}">
    <div class="mx-bar">{xl}{sample}<a href="#method">{svg("book",18)}{t("How it works","طريقة الحساب")}</a><a href="#mx-inputs" class="mx-edit">{svg("note",17)}{t("Edit data","عدّل البيانات")}</a></div>
    <noscript><p>{t("The calculator needs JavaScript. Follow the worked example below or open the Excel workbook on the","تحتاج الحاسبة إلى جافاسكربت. راجع المثال أدناه أو افتح ملف Excel على ورقة")} <bdi>{sheet}</bdi>{t(" sheet."," .")}</p></noscript>
    {worksheet(spec,lang)}<div class="mx-panels" hidden>
      <section class="mx-inputs" id="mx-inputs" aria-labelledby="mx-input-title">
        <div class="mx-ident"><h2 id="mx-input-title">{t("Your inputs","بياناتك")}</h2><span id="mx-mode"></span></div>
        <div class="mx-inputbar"><button id="mx-reset" type="button">{reset}</button><button type="button" id="mx-clear">{t("Start blank","ابدأ من الصفر")}</button>
        <button id="mx-import" type="button" aria-expanded="false" aria-controls="mx-files">{t("Import CSV","استيراد CSV")}{svg("down",14)}</button></div>
        <div id="mx-files" hidden><p>{limit} · {t("CSV, UTF-8, up to 500 KB. Keep these column names in order. Use codes for sensitive names.","ملف CSV بترميز UTF-8 حتى 500 كيلوبايت. حافظ على ترتيب أسماء الأعمدة. استخدم رموزًا بدلًا من الأسماء الحساسة.")}</p>
        <ul>{columns}</ul>{blank}<label>{t("Choose a CSV file","اختر ملف CSV")}<input type="file" id="mx-upload" accept="text/csv,.csv"></label>
        <div role="alert" id="mx-file-error"></div></div>
        <a class="mx-jump" href="#mx-view" tabindex="0">{t("Skip inputs and view results","تخطَّ إدخال البيانات واعرض النتائج")}</a>
        <div id="mx-history" hidden><button type="button" id="mx-undo">{t("Undo replacement","تراجع عن الاستبدال")}</button></div>
        {settings}<div id="mx-fields"></div>
        <div class="mx-inputbar">{add}<button type="button" id="mx-save">{t("Save rows as CSV","حفظ الصفوف CSV")}</button></div>
        <p class="mx-note">{t("Use anonymous data. Calculations run in this tab. Export results to keep your settings and inputs.","استخدم بيانات بلا أسماء. يجري الحساب في هذا التبويب. صدّر النتائج للاحتفاظ بالإعدادات والمدخلات.")}</p>
        <a class="mx-view" href="#mx-view">{t("View results","عرض النتائج")}{svg("up",15)}</a>
      </section>
      <section class="mx-view" id="mx-view" tabindex="-1" aria-labelledby="mx-question">
        <div class="mx-top"><h2 id="mx-question">{e(m["ask"][ar])}</h2><span class="mx-live" id="mx-live"></span></div>
        <div id="mx-output"></div><div id="mx-error" role="alert"></div>
        <div id="mx-alternative"></div><div id="mx-comparison"></div>
        <button type="button" id="mx-change">{svg("compare",18)}<span>{e(m["tryit"][ar])}</span>{svg("arrow",17)}</button>
        <div class="mx-resultbar"><button id="mx-pin" type="button">{t("Pin for comparison","ثبّت النتيجة للمقارنة")}</button>
          <a href="#mx-results">{t("See the numbers","تفاصيل النتائج")}{svg("down",16)}</a></div>
      </section>
    </div><p id="mx-speak" role="status" class="mx-hidden"></p>
    <section id="mx-results" hidden aria-labelledby="mx-rtitle"><div class="mx-resultbar"><h2 id="mx-rtitle">{t("Results","النتائج")}</h2>
      <button id="mx-export" type="button">{svg("download",17)}{t("Export results","تصدير النتائج")}</button>
      <button id="mx-print" type="button">{svg("note",17)}{t("Print or PDF","طباعة أو PDF")}</button></div>
      <div id="mx-record"></div><div id="mx-table"></div><div id="mx-next"></div><div class="mx-print-inputs"></div>
    </section></section>'''
def method(lang,slug,route,svg):
    ar=lang=='ar'
    t=lambda en,ab:ab if ar else en
    m=META[slug]
    steps=''.join(f'<li><span>{j:02}</span><p>{text[ar]}</p></li>' for j,text in enumerate(m['steps'],1))
    nextkey,en,ab=m['next']
    extra=''
    if slug==K:
        names=[(('Leverage','قوة تفاوضية'),('High impact, low risk. Compare qualified offers and set a credible switching plan.','أثر مرتفع ومخاطر منخفضة. قارن العروض المؤهلة وحدّد خطة انتقال واقعية.')),
              (('Strategic','استراتيجية'),('High on both axes. Agree recovery plans and test capacity together.','أثر ومخاطر مرتفعان. اتفق على خطط التعافي واختبر الطاقة مع المورّد.')),
              (('Bottleneck','عنق زجاجة'),('Low impact, high risk. Secure a buffer or qualify a substitute.','أثر منخفض ومخاطر مرتفعة. أمّن مخزونًا احتياطيًا أو أهّل بديلًا.')),
              (('Routine','روتينية'),('Low on both axes. Standardise orders and reduce handling.','أثر ومخاطر منخفضان. وحّد الطلبات وخفّض جهد المعالجة.'))]
        extra='<dl class="mx-defs">'+''.join(f'<div><dt>{n[ar]}</dt><dd>{d[ar]}</dd></div>' for n,d in names)+'</dl>'
    if slug==A:
        extra=f'''<dl class="mx-defs"><div><dt>{t("ABC · consumption value","ABC · قيمة الاستهلاك")}</dt><dd>{t("A takes the first share of value, B the next and C the remainder. Value is unit price times units used.","تضم A الحصة الأولى من القيمة، ثم B ثم البقية في C. القيمة حاصل ضرب سعر الوحدة في الكمية المستهلكة.")}</dd></div>
        <div><dt>{t("XYZ · demand variation","XYZ · تذبذب الطلب")}</dt><dd>{t("X has the lowest relative variation, Z the highest. Check stockouts before treating a pattern as true demand.","تذبذب X النسبي هو الأقل وZ هو الأعلى. راجع فترات نفاد المخزون قبل اعتماد النمط بوصفه طلبًا فعليًا.")}</dd></div></dl>'''
    return f'''<section id="method" class="mx-method"><div><h2>{t("How it works","طريقة الحساب")}</h2><ol>{steps}</ol></div>
    <div class="mx-case"><h2>{t("Worked example","مثال محلول")}</h2><p>{e(m["example"][ar])}</p>
    <h3>{t("Before you act","قبل اتخاذ القرار")}</h3><p>{e(m["evidence"][ar])}</p>
    <a href="{link(lang,route,nextkey)}">{e(t(en,ab))}{svg("arrow",18)}</a></div>{extra}</section>'''
def page(lang,key,route,svg,person):
    slug=key.split('/')[-1]
    body=principles(lang,route,svg) if key==PRINCIPLES else workbench(lang,slug,route,svg)+method(lang,slug,route,svg)
    jump=''
    if key!=PRINCIPLES:
        label='انتقل إلى نتيجة التحليل' if lang=='ar' else 'Skip to analysis results'
        jump=f'<a class="mx-jump mx-direct" href="#mx-view" tabindex="0">{label}</a>'
    return f'<article class="mx w-max">{jump}{intro(lang,key,route,svg,person)}{body}{tail(lang,key,route,svg,person)}</article>'

# Collections which previously had their own navigation but no toolkit search entry.
OTHER=[
 ('offers','sourcing-studio/rfp','bid','Build an RFP','أعدّ طلب عروض','Set scope, questions and evaluation weights.','حدّد النطاق والأسئلة وأوزان التقييم.'),
 ('offers','sourcing-studio/negotiation','compare','Plan a negotiation','خطّط للتفاوض','Prepare a target, limits and possible trades.','حدّد الهدف والحدود وما يمكن مبادلته.'),
 ('offers','sourcing-studio/renewals','note','Check a renewal','راجع التجديد','Work back from the contract notice deadline.','احسب المهل انطلاقًا من موعد إشعار العقد.'),
 ('controls','sourcing-studio/supplier-check','case','Check a supplier','افحص المورّد','Record supplier evidence and unresolved risks.','وثّق أدلة المورّد والمخاطر المتبقية.'),
 ('controls','sourcing-studio/onboarding','person','Onboard a supplier','تأهيل مورّد','Track readiness for the first order.','تابع جاهزية المورّد لأول طلب.'),
 ('money','sourcing-studio/spend-review','chart','Review spend','راجع الإنفاق','Look for opportunities in a spend file.','استكشف فرص التحسين في ملف الإنفاق.'),
 ('money','dashboard','chart','Spend dashboard','لوحة الإنفاق','Explore spend, suppliers and categories.','تصفّح الإنفاق والمورّدين والفئات.'),
 ('files','research','book','Procurement research','أبحاث المشتريات','Read Saudi data, cases and methods.','اقرأ تحليلات سعودية وحالات تطبيقية.'),
 ('files','compare-software','grid','Compare platforms','قارن المنصات','Compare procurement software, ERP and AI tools.','قارن أنظمة المشتريات وERP وأدوات الذكاء الاصطناعي.'),
 ('offers','compare','money','Compare delivered cost','قارن تكلفة التوريد','See when the delivery fee changes the winner.','اختبر أثر رسوم التوصيل في اختيار العرض.')]
def update_hub(text,lang,route,svg):
    ar=lang=='ar'; t=lambda en,ab:ab if ar else en
    group=t('Analysis','التحليل')
    old_title=re.search(r'<title>(.+?)</title>',text)[1]
    old_desc=re.search(r'<meta name="description" content="([^"]+)"',text)[1]
    meta_title=t("Procurement tools, calculators and Excel templates","أدوات المشتريات وحاسباتها ونماذج Excel")+" | Strategic Sourcing Sphere"
    description=t("Try a Kraljic matrix, ABC and XYZ inventory analysis, supplier scorecard and more. Edit worked examples and download procurement templates in Excel or CSV.",
                  "جرّب مصفوفة كرالجيك وتحليل المخزون ABC وXYZ وبطاقة أداء المورّد. عدّل الأمثلة المحلولة وحمّل نماذج المشتريات بصيغة Excel أو CSV.")
    text=text.replace(old_title,meta_title).replace(old_desc,description)
    ld=re.search(r'<script type="application/ld\+json">(.*?)</script>',text,re.S)
    if ld:
        graph=json.loads(ld[1])
        hub=next(g for g in graph['@graph'] if g.get('@type')=='CollectionPage')
        hub['description']=description
        hub['hasPart']=[{'@type':'WebPage','name':info_for(item)['short'][ar],'url':'https://ss-sphere.com'+route(lang,item)} for item in KEYS]
        text=text[:ld.start(1)]+json.dumps(graph,separators=(',',':'),ensure_ascii=False)+text[ld.end(1):]
    cards=[]
    def add(k,path,icon,label,title,desc,words,art=''):
        cards.append(f'''<article class="sk-option{" mx-feature" if art else ""}" data-sk-group="{k}" data-terms="{e(words)}"><a class="qcard" href="{route(lang,path)}"><span class="sk-type">{svg(icon,19)}{label}{svg("arrow",17)}</span>{art}<h3>{e(title)}</h3><p>{e(desc)}</p></a></article>''')
    for slug in MODELS:
        m=META[slug]
        add('analysis',HUB+'/'+slug,m['icon'],group,m['short'][ar],m['ask'][ar],m['tags']+' '+' '.join(m['short']+m['ask']),mini(slug))
    add('analysis',PRINCIPLES,'book',t('Guide','دليل'),PR['short'][ar],PR['desc'][ar],PR['tags'])
    for k,path,icon,en,ab,d,da in OTHER:
        label={'offers':t('Sourcing','التوريد'),'controls':t('Checks','التحقّق'),'money':t('Analysis','التحليل'),'files':t('Guides','الأدلة')}[k]
        add(k,path,icon,label,t(en,ab),t(d,da),' '.join([en,ab,d,da]))
    browse=f'<nav class="mx-finder" aria-label="{t("Other ways to search","طرق بحث أخرى")}"><a href="{route(lang,"adviser")}">{svg("compass",18)}{t("Help me choose","ساعدني في الاختيار")}</a><a href="{route(lang,"explore")}">{svg("grid",18)}{t("Browse all pages","تصفّح جميع الصفحات")}</a></nav>'
    text,n=re.subn(r'(<button type="button" id="sk-show"[^>]*>.*?</button>)',lambda m:m[1]+browse,text,count=1,flags=re.S)
    assert n==1
    marker='<div id="sk-cards">'
    assert text.count(marker)==1
    lead,rest=text.split(marker)
    part,after=rest.split('<details id="sk-formulas"',1) if '<details id="sk-formulas"' in rest else (rest,'')
    intro=t("Find a tool, try a worked example or start with a template.","ابحث عن أداة أو جرّب مثالًا محلولًا أو ابدأ بنموذج.")
    lead=re.sub(r'(<h1 id="sk-title">.+?</h1><p>).*?(</p>)',lambda v:v[1]+intro+v[2],lead,count=1)
    lead=re.sub(r'(<input [^>]*id="sk-query"[^>]*placeholder=")[^"]*"',lambda v:v[1]+t("Try ABC, Kraljic, RFP or savings","جرّب ABC أو كرالجيك أو التفاوض أو الوفر")+'"',lead,count=1)
    ref='<button type="button" data-filter="offers"'
    assert ref in lead
    lead=lead.replace(ref,'<button type="button" data-filter="analysis" aria-pressed="false">'+group+'</button>'+ref,1)
    lead=lead.replace('<div class="ux-launch">',f'<div class="ux-launch"><a href="{route(lang,PRINCIPLES)}">{svg("book",19)}{PR["short"][ar]}{svg("arrow",16)}</a>'+toolkit_book(lang,svg),1)
    end=part.rfind('</article>')+len('</article>')
    return lead+marker+''.join(cards[:3])+part[:end]+''.join(cards[3:])+part[end:]+(('<details id="sk-formulas"'+after) if after else '')

PATHS={'learn':(K,A,N),'excellence':(PRINCIPLES,K,A),'adviser':tuple(MODELS),'dashboard':(H,A,S),'templates':(K,A,S),'desk':(A,S,K),'workbooks':(K,N,S),'spend':(H,A),'calculators':(A,I,N),'insights':(A,H,K),'academy':(PRINCIPLES,A,K),'assessment':(PRINCIPLES,S),'sourcing-studio/negotiation':(N,), 'sourcing-studio/supplier-check':(H,S),'sourcing-studio/spend-review':(H,A),'allocation':(H,K),'guides/supply-risk':(H,K),'invoice':(I,), 'dictionary':(PRINCIPLES,K,A)}
def integrate(text,lang,key,route,svg,assets):
    ar=lang=='ar';t=lambda a,b:b if ar else a
    if key==HUB:text=update_hub(text,lang,route,svg)
    elif key=='adviser':
        anchor=re.search(r'<div [^>]*id="ls-list"[^>]*>',text)[0]
        items=''
        for slug,m in META.items():
            tags=m['tags']
            items+=f'''<section class="ls-answer" data-keys="{e(tags)}"><h3>{m["short"][ar]}</h3><p>{e(m["desc"][ar])}</p><p><strong>{e(m["ask"][ar])}</strong></p><a class="ls-link" href="{route(lang,HUB+"/"+slug)}">{t("Try the example","جرّب المثال")}</a></section>'''
        start=text.index(anchor)+len(anchor)
        last=text.index('</div>',start)
        text=text[:last]+items+text[last:]
    elif key in PATHS:
        links=''
        for slug in PATHS[key]:
            dst=PRINCIPLES if slug==PRINCIPLES else HUB+'/'+slug
            m=info_for(dst)
            links+=f'<a href="{route(lang,dst)}">{svg(m.get("icon","book"),18)}{m["short"][ar]}</a>'
        descriptor=t('Related examples','أمثلة ذات صلة')
        bar=f'<nav class="mx-trail w-max" aria-label="{descriptor}"><a href="{route(lang,HUB)}">{t("Procurement toolkit","أدوات المشتريات")}{svg("arrow",15)}</a>{links}</nav>'
        if key=='learn':
            text=text.replace('<div class="lfolds">',bar+'<div class="lfolds">',1) if text.index('<div class="lfolds">')>text.index('id="methods"') else re.sub(r'(<section [^>]*id="methods".*?<div class="lfolds">)',lambda v:v[1].replace('<div class="lfolds">',bar+'<div class="lfolds">'),text,count=1,flags=re.S)
        else:text=text.replace('</main>',bar+'</main>',1)
    if key==HUB or key in PATHS and key!='adviser':
        text=text.replace('</head>',assets['methods_hub.css']+'</head>',1)
    if key in KEYS:
        text=text.replace('</head>',assets['methods.css']+'</head>',1)
    if key==PRINCIPLES:
        text=text.replace('</body>',assets['continuity_case.js']+'</body>',1)
    if key in KEYS and key!=PRINCIPLES:
        text=text.replace('</body>',assets['analysis_math.js']+assets['methods.js']+'</body>',1)
    return text
