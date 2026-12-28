from html import escape
import re
from features.toolkit import TOOLS, SHEETS, MODELS


def directory(s,prefix,ar,icon):
    t=lambda a,b:b if ar else a
    def n(i):
        return str(i).translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩')) if ar else str(i)
    stages={
      'featured': ('Start here','ابدأ هنا'),
      'offers': ('Sourcing','التوريد'),
      'money': ('Calculations','الحسابات'),
      'files': ('Documents','المستندات'),
      'controls': ('Controls','الرقابة'),
      'team': ('Team','الفريق'),
      'all': ('All','الكل')
    }
    filters=''.join(f'<button type="button" data-filter="{key}" aria-pressed="false">{t(*title)}</button>' for key,title in stages.items())
    def item(path,stage,en,arabic,de,da,tags):
        terms=escape(' '.join((t(arabic,en),t(da,de),tags)),quote=True)
        sign={'offers':'compare','money':'calc','files':'file','controls':'lock','team':'team'}[stage]
        sign={'brief/':'plan','allocation/':'split','ai/':'prompt'}.get(path,sign)
        title=escape(t(en,arabic))
        return f'''<article class="sk-option" data-sk-group="{stage}" data-terms="{terms}">
        <a class="qcard" href="{prefix}{path}"><span class="sk-type">{icon(sign,21)}{t(*stages[stage])}{icon("next",20)}</span>
        <h3>{title}</h3><p>{escape(t(de,da))}</p></a></article>'''
    items=''.join(item(*values) for values in TOOLS)
    def group(prefix_path,rows,title):
        links=''
        for slug,en,arabic,tags in rows:
            terms=escape(t(arabic,en)+' '+tags,quote=True)
            links+=f'<li data-sk-group="money" data-math="1" data-terms="{terms}"><a href="{prefix}{prefix_path}{slug}">{t(en,arabic)}{icon("next",17)}</a></li>'
        return f'<section data-formulas><h3>{title}</h3><ul>{links}</ul></section>'
    heading=t('Procurement toolkit','أدوات المشتريات')
    intro=t('Plan a purchase, compare offers or find a calculator.','خطّط للشراء أو قارن العروض أو ابحث عن حاسبة.')
    total=len(SHEETS)+len(MODELS)
    body=f'''<section id="sk-directory" aria-labelledby="sk-title">
     <div class="sk-head"><div class="sk-width">
     <nav aria-label="{t("Breadcrumb","مسار التصفّح")}"><a href="{prefix}">{t("Home","الرئيسية")}</a><span aria-hidden="true">/</span>{heading}</nav>
     <div class="sk-lead"><div><h1 id="sk-title">{heading}</h1><p>{intro}</p></div>
     <a href="#compare">{t('Try a delivery cost example','جرّب مثالًا على تكلفة التوصيل')}{icon("down",19)}</a></div>
     <fieldset id="sk-controls" disabled aria-label="{t('Filter the tool directory','تصفية دليل الأدوات')}">
      <div class="sk-search" role="search" aria-label="{t("Find a tool","ابحث عن أداة")}">
       <label for="sk-query"><span id="sk-static">{t("Browse the list below. Search needs JavaScript.","تصفّح القائمة أدناه. يتطلّب البحث جافاسكربت.")}</span><span id="sk-live" hidden>{t("Search in English or Arabic","ابحث بالعربية أو بالإنجليزية")}</span></label>
       <div class="sk-box">{icon("search",24)}<input maxlength="100" id="sk-query" dir="auto" type="search" autocomplete="off" spellcheck="false" aria-controls="sk-results" placeholder="{t('RFP, EOQ, ROI','عرض، تكلفة، مخاطر')}">
       <button id="sk-clear" type="button">{t("Reset","إعادة ضبط")}</button></div>
      </div>
      <div class="sk-row" role="group" aria-label="{t("Filter by task","التصفية حسب المهمة")}">{filters}</div>
     </fieldset>
     </div></div>
     <div class="sk-width" id="sk-results">
      <div class="sk-intro"><h2 id="sk-count" aria-live="polite" aria-atomic="true">{t("Tools by task","الأدوات حسب المهمة")}</h2>
      <a href="{prefix}hub/#guide">{t("Find a tool by role","اختر أداة حسب دورك")}{icon("next",17)}</a></div>
      <div id="sk-empty" hidden><p>{t('No matches. Try a shorter phrase or clear the filters.','لا توجد نتائج. جرّب عبارة أقصر أو امسح عوامل التصفية.')}</p>
        <button type="button" id="sk-retry">{t("Start over","ابدأ من جديد")}</button></div>
      <div id="sk-cards">{items}</div>
      <details id="sk-formulas"><summary>{t("Go straight to a calculation","انتقل مباشرة إلى حاسبة")} <span id="sk-subtotal">{n(total)}</span></summary>
       <div>{group('calculators/#',SHEETS,t('Worksheets with offline versions','حاسبات تعمل أيضًا دون اتصال'))}
        {group('workbench/#tools-',MODELS,t('Models with exportable results','نماذج تتيح تصدير النتائج'))}</div>
      </details>
      <button type="button" id="sk-show" hidden>{t('See all tools and calculations','عرض جميع الأدوات والحاسبات')}{icon("down",18)}</button>
     </div></section>'''
    # Retain the paired example, anchored learning paths and full ZIP.
    start=s.index('<div class="story8"><section id="compare"')
    finish=s.index('<nav class="toolnav"',start)
    story=s[start:finish]
    story,count=re.subn(r'<h1 id="question">([^<]+)</h1>',r'<h2 id="question">\1</h2>',story)
    assert count==1
    paths=s[s.index('<section class="journeys">',finish):s.index('<aside class="more13"',finish)]
    end=s.index('</main>',finish)
    more=f'''<aside class="more13"><div class="wrap">
    <a href="{prefix}hub/">{t('Knowledge hub','مركز المعرفة')}</a>
    <a href="{prefix}learn/">{t('Practice and learning','التدريب والتعلّم')}</a>
    <a href="{prefix}services/">{t('Advisory services','الخدمات الاستشارية')}</a>
    </div></aside>'''
    s=s[:start]+body+'<div class="wrap kit-shell">'+paths+story+more+s[end:]
    s=re.sub(r'<link rel="preload" as="image" [^>]*href="/assets/vessel-(?:sm|detail)\.webp">','',s)
    return s.replace('</head>','<link rel="stylesheet" href="/assets/catalogue.css"><script defer src="/assets/catalogue.js"></script></head>')
