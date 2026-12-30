"""One choice of next action where several previous navigation strips compete."""
from html import escape,unescape
import re
# Editorial choice of the three most relevant existing destinations. No new routes.
PRIORITIES={
 'toolkit':'sourcing-studio learn services',
 'templates':'brief workbooks reading-access/#templates',
 'careers':'roadmap/#careers practice playbooks',
 'lab':'decision calculators workbooks',
 'staffing':'workbooks workbench contact/?topic=advisory',
 'advisory':'sourcing-studio/negotiation industries value',
 'cases':'fieldnotes decision workbooks',
 'dictionary':'procurement-principles toolkit reading-access',
 'books':'reading-access learn audit',
 'services':'decision workbooks workbench',
 'academy':'procurement-principles practice audit/#cases',
 'assessment':'roadmap desk/#kpi procurement-index',
 'hub':'decision workbooks desk',
 'calculators':'* workbench decision',
 'playbooks':'templates workbooks practice',
 'value':'decision workbench industries',
 'industries':'playbooks desk/#buying desk/#technology',
 'decision':'workbooks workbench sourcing-studio/rfp',
 'workbooks':'playbooks sourcing-studio audit/#register',
 'spend':'sourcing-studio/spend-review toolkit/abc-xyz-analysis toolkit/supplier-concentration',
 'invoice':'sourcing-studio/supplier-check toolkit/price-adjustment toolkit',
 'dashboard':'sourcing-studio/spend-review toolkit/supplier-concentration toolkit/supplier-scorecard',
 'excellence':'procurement-principles fieldnotes sourcing-studio',
}
LABELS={
 'reading-access/#templates':('Read 9 core templates online','اقرأ 9 نماذج أساسية على الموقع'),
 'workbooks':('Blank forms & examples','نماذج وأمثلة مكتملة'),
 'templates':('Policy & tender documents','السياسة ووثائق المنافسة'),
 'decision':('Compare offers','مقارنة العروض'),
 'playbooks':('Industry playbooks','تطبيقات قطاعية'),
 'workbench':('Cost & risk tools','أدوات التكلفة والمخاطر'),
 'practice':('AI exercises','تمارين الذكاء الاصطناعي'),
 'sourcing-studio':('Sourcing studio','استوديو التوريد'),
 'sourcing-studio/spend-review':('Review category spend','راجع إنفاق الفئات'),
 'toolkit/supplier-concentration':('Supplier concentration','تركّز الموردين'),
 'toolkit/supplier-scorecard':('Supplier scorecard','بطاقة أداء المورّد'),
 'contact/?topic=advisory':('Discuss a decision','ناقش قرارًا معي'),
 '*':('Offline calculators · ZIP','حاسبات دون اتصال · ZIP')
}
ICONS={
 'reading-access':'book','toolkit':'compass','sourcing-studio':'fork','templates':'note','workbooks':'class','workbench':'money',
 'decision':'compare','playbooks':'book','practice':'spark','contact':'chat','roadmap':'fork',
 'calculators':'chart','brief':'note','audit':'shield','industries':'case','value':'money','desk':'grid',
 'procurement-principles':'book','procurement-index':'chart',
 'learn':'class','services':'person','*':'download','fieldnotes':'book','toolkit/abc-xyz-analysis':'chart',
 'toolkit/supplier-scorecard':'shield','toolkit/supplier-concentration':'chart','sourcing-studio/spend-review':'money'}
STRIP=re.compile(
 r'<aside class="more13">(?:(?!</aside>).)*</aside>|'
 r'<div class="v3-ribbon">(?:(?!<div|</div>).)*</div>|'
 r'<nav class="(?:sp-cross|mx-trail w-max)"[^>]*>(?:(?!</nav>).)*</nav>|'
 r'<div class="wrap"><p><a class="textlink" href="[^"]+">[^<]+</a></p></div>',re.S)
LINK=re.compile(r'<a\b(?P<attrs>[^>]*)>(?P<label>.*?)</a>',re.S)
def arrange(text,key,lang,svg,css):
    ar=lang=='ar'
    def t(a,b):return b if ar else a
    prefix='/ar/' if ar else '/'
    if key=='reading-access':
        line=t('Read the nine core forms and spreadsheets below. Figures reflect the saved examples. Download a file to change the inputs.',
               'اقرأ النماذج والجداول التسعة الأساسية أدناه. الأرقام للأمثلة المحفوظة. نزّل الملف لتغيير المدخلات.')
        target=t('Open the policy, tender pack and stage forms','افتح السياسة ووثائق المنافسة ونماذج المراحل')
        text,n=re.subn(r'(<h2 id="template-title">[^<]+</h2><p>)[^<]+</p>',lambda m:m[1]+line+' <a href="'+prefix+'templates/">'+target+'</a></p>',text,count=1)
        assert n==1
        return text
    if key not in PRIORITIES:return text
    items={};removed=[]
    def take(m):
        block=m[0]
        matches=list(LINK.finditer(block))
        assert matches and not re.search(r'<(?:button|input|form|h[1-6]|article|script|details)\b|\bid="',block),(lang,key,block[:130])
        for a in matches:
            url=unescape(re.search(r'\bhref="([^"]+)"',a['attrs'])[1])
            download=bool(re.search(r'\bdownload\b',a['attrs']))
            assert url.startswith('/assets/' if download else prefix),(lang,key,url)
            if url==prefix+key+'/':continue
            slug='*' if download else url[len(prefix):].rstrip('/')
            raw=unescape(re.sub('<[^>]+>','',a['label'])).strip()
            line=LABELS[slug][ar] if slug in LABELS else raw
            assert line and (slug not in items or items[slug][0]==url)
            items[slug]=(url,line,download)
        removed.append(block)
        return ''
    head,main=text.split('<main ',1)
    main,tail=main.split('</main>',1)
    main=STRIP.sub(take,main)
    first=PRIORITIES[key].split()
    if not set(first)<=set(items):
        raise ValueError((key,lang,first,list(items)))
    others=[s for s in items if s not in first]
    # A link already in the preceding contextual next step stays visible there.
    others=[s for s in others if 'href="'+escape(items[s][0])+'"' not in main or items[s][2]]
    def anchor(k,card=False):
        uri,line,download=items[k]
        attr=' download' if download else ''
        icon=ICONS.get(k,ICONS.get(k.split('/')[0],'compass'))
        lead=f'<span>{svg(icon,21)}</span>' if card else ''
        return f'<a href="{escape(uri)}" tabindex="0"{attr}>{lead}<b>{escape(line)}</b>{svg("arrow",17)}</a>'
    label=t('Related tools and resources','أدوات وموارد ذات صلة')
    main_links=''.join(anchor(k,True) for k in first)
    extra=''
    if others:
        title=t('More resources','موارد أخرى')
        extra=f'''<details><summary>{title} <span>({len(others)})</span>{svg('down',17)}</summary>
<div>{''.join(anchor(k) for k in others)}</div></details>'''
    follow=f'''<nav class="rs-links w-max" aria-label="{label}"><div>{main_links}</div>{extra}</nav>'''
    assert all('href="'+escape(url)+'"' in follow+main for url,_,_ in items.values())
    head=head.replace('</head>',css+'</head>',1)
    return head+'<main '+main+follow+'</main>'+tail
