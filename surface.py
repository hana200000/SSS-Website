"""Task-first entry points, shared by both languages."""
from pathlib import Path
from features.directory import directory
import re

HERE = Path(__file__).parent
PATHS = {
    'home': 'M2 11 12 3l10 8M5 9v12h5v-7h4v7h5V9',
    'team': 'M15 20a6 6 0 0 0-12 0m9-13a3 3 0 1 1-6 0 3 3 0 0 1 6 0Zm4-3a3 3 0 0 1 0 6m0 4q5 .5 5 6',
    'compare': 'M3 19h18M6 15V9m6 6V4m6 11v-4',
    'split': 'M4 4v3a5 5 0 0 0 5 5h6a5 5 0 0 0 5-5V4M12 20v-8M1 7l3-3 3 3m10 0 3-3 3 3',
    'plan': 'M7 4H4v17h16V4h-3M8 3h8v4H8zM8 11l1.5 1.5L12 10m2 1h2m-8 6 1.5 1.5L12 16m2 1h2',
    'file': 'M14 2H5v20h14V7l-5-5v5h5M9 11h6m-6 4h6m-6 4h3',
    'calc': 'M5 2h14a1 1 0 0 1 1 1v18a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V3a1 1 0 0 1 1-1ZM8 6h8m-8 5h.2m3.8 0h.2m3.8 0h.2M8 15h.2m3.8 0h.2m3.8 0h.2M8 19h.2m3.8 0h.2m3.8 0h.2',
    'prompt': 'M15 14H9l-6 5V3h17v6M7 7h8m-8 3h4m7 2 1.3 3.7L23 17l-3.7 1.3L18 22l-1.3-3.7L13 17l3.7-1.3Z',
    'next': 'M4 12h16m-7-7 7 7-7 7',
    'jump': 'M6 18 18 6M6 6h12v12',
    'down': 'M5 11l7 7 7-7M12 18V4',
    'lock': 'M6 10h12a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1v-9a1 1 0 0 1 1-1Zm2 0V7a4 4 0 0 1 8 0v3m-4 5v2',
    'search': 'M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0Zm-2 5 6 6',
}


def icon(key, size=24):
    return (f'<svg aria-hidden="true" class="sf-{key}" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.65"><path d="{PATHS[key]}"/></svg>')


def section(s, start, end, new):
    """Keep stable anchors. Fail the build when the upstream page changes."""
    if s.count(start) != 1:
        raise ValueError('Missing or repeated anchor '+start)
    a = s.index(start)
    b = s.index(end, a + len(start))
    return s[:a] + new + s[b:]


def landing(s, prefix, ar):
    t = lambda a,b: b if ar else a
    tasks = (
        ('plan', 'brief/', 'Plan a purchase', 'خطّط للشراء', 'Scope & evidence', 'النطاق والأدلة'),
        ('split', 'allocation/', 'Split an award', 'تجزئة الترسية', 'Capacity & delivery', 'الطاقة والتسليم'),
        ('file', 'templates/', 'Find a template', 'تصفّح النماذج', 'Word & Excel', 'وورد وإكسل'),
        ('calc', 'toolkit/', 'Choose a tool', 'اختر أداة', 'Cost, risk & planning', 'التكلفة والمخاطر والتخطيط'),
    )
    links = ''.join(f'<a href="{prefix}{href}">{icon(k,26)}<span>{t(en,arabic)}<small>{t(de,da)}</small></span>{icon("jump",17)}</a>'
                    for k,href,en,arabic,de,da in tasks)
    body = f'''<section id="harbor" class="sf-hero" aria-labelledby="v3-question">
      <picture aria-hidden="true"><source media="(max-width: 64em)" srcset="/assets/vessel-sm.webp"><img src="/assets/vessel.webp" alt="" width="1983" height="793" fetchpriority="high"></picture>
      <div class="sf-stage wrap">
        <p class="sf-label">{t('Procurement &amp; strategic sourcing','المشتريات والتوريد الاستراتيجي')}</p>
        <h1 id="v3-question">{t('Which offer','أيّ العرضين')} <em>{t('costs less?','أقلّ تكلفة؟')}</em></h1>
        <p class="sf-deck">{t('Weigh total cost, quality and supply risk. Download an editable Word memo that explains your choice.','وازن بين التكلفة الإجمالية والجودة ومخاطر التوريد، ثم حمّل مذكرة تشرح قرارك بصيغة وورد قابلة للتعديل.')}</p>
        <div class="launch13"><a href="{prefix}decision/">{t('Compare offers','قارن العروض')}{icon("next",21)}</a><a href="{prefix}contact/?topic=advisory">{t('Discuss a decision','ناقش قرارك معي')}</a></div>
        <div class="pilot9"><a href="#compare">{icon("down",18)}{t('Try a worked example','جرّب مثالًا عمليًا')}</a></div>
      </div>
    </section><nav id="quick-start" class="sf-tasks" aria-label="{t('Choose a task','اختر مهمة')}"><div class="wrap">{links}</div></nav>'''
    s = section(s, '<section id="harbor"', '<div class="story8">', body)
    s = section(s,'<h2 id="question">','</h2>', '<h2 id="question">'+t('When does delivery change the result?', 'متى تغيّر رسوم التوصيل نتيجة المقارنة؟'))
    # Use the same responsive source for the second view of the vessel.
    # This avoids a duplicate on a large desktop or a high-density phone.
    vessel=re.escape('<figure><img src="/assets/vessel.webp" srcset="/assets/vessel-sm.webp 1024w, /assets/vessel.webp 1983w" sizes="(max-width:767px) 100vw, 60vw"')+r'[^>]*>'
    s,count=re.subn(vessel,'<figure><picture><source media="(max-width: 64em)" srcset="/assets/vessel-sm.webp"><img src="/assets/vessel.webp" alt="" width="1983" height="793" loading="lazy"></picture>',s)
    if count!=1:raise ValueError('Expected the second vessel image')
    # The entry links already cover templates and the two-offer comparison.
    for mark,slug,title,subtitle in (
        ('building','ai',t('AI prompts','أوامر الذكاء الاصطناعي'),t('24 worked tasks','٢٤ مهمة تطبيقية')),
        ('vessel','audit',t('Audit a payment','دقّق دفعة'),t('Evidence register','سجل الأدلة'))):
        pattern=r'<a href="[^"]+" class="tool9 see-'+mark+r'"[^>]*>.*?</a>'
        s,count=re.subn(pattern,f'<a href="{prefix}{slug}/" class="tool9 see-{mark}"><span>{title}</span><small>{subtitle}</small></a>',s)
        if count!=1:raise ValueError('Expected home task '+mark)
    # CSS backgrounds used to download on entry even when several screens away.
    # Keep subsequent content and its links visible without any scripts.
    s=s.replace('class="sp-invite" id="explore"','class="sp-invite" id="explore" data-sf-later')
    for cls in ('shelf7','close9'):
        mark=f'<section class="{cls}">' if cls=='shelf7' else f'<div class="{cls}">'
        if s.count(mark)!=1:
            raise ValueError('Unexpected deferred illustration '+cls)
        s=s.replace(mark,mark[:-1]+' data-sf-later>')
    s=section(s,'<div class="sphere9" data-harbor-glass>', '<img class="glass10"',
              '<div class="sphere9" data-harbor-glass data-sf-later>')
    return s


def toolkit(s,prefix,ar):
    return directory(s,prefix,ar,icon)


def apply(s, route, prefix, ar):
    if route=='toolkit':
        return toolkit(s,prefix,ar)
    if route=='calculators':
        from precision import roi_labels
        return roi_labels(s)
    if not route:
        s = landing(s,prefix,ar)
    return s

# The original archives also include rules for retired mastheads, alternate
# book lists and page-specific tools. Only omit selectors requiring one of
# these audited hooks. Never infer that a dynamic class is unused.
_OTHER_VIEWS = set("""
mast pavilion9 intro hero story6 titles9 advisor signature portrait skycopy
stage6 resources quay13 credential lead sp-entry casecard s-card5 award
short6 evidence service6 v3-intro qcard rr memo art7 ticks6 reader7 rr-banner
guide-card micro studio hero-title prose sky view-case st-control pathways13
word6 dl jacket7 band13 medal deck6 draft-actions svc-detail kit-size atlas5
termline ss-action taskgo c13 toolnav legend journey ghost6 shortcuts
st-summary homepage pre-service v3-shortcuts terms v3-by play kit-switch
v3-section dl-unit ac-title card-top path-grid intro8 desk7 pick sel5 pa-mast
drill5 pb13-controls ss-tools mast-ornament filter7 links7 practical case-big
article7 sp-row sp-field sp-off cr-table v3-ribbon project-chart portraits7
chapter7 shorts7 awardnote example6 strip7 volumes7 ocean9 review-credit
sp-cross byline guide-intro community cycle6 extra13 copy7 premise9 v3-book
v3-filter guides scene6 bust sum7 premise-title flight10 dl-suppliers
dl-breakdown ac-practice ac-scene learning13 lfoldbody abstract guide-page
orbits split-title tplgrid glints9 more13 qc-img sim-title links7 under7
switch6
""".split())

def prune_home(css, markup, root):
    """Remove only proven absent selectors. Preserve all complex selector lists."""
    actual=set(name for group in re.findall(r'(?:class|id)="([^"]+)"',markup) for name in group.split())
    # The shelf, globe and logistics illustrations insert controls on demand.
    assets=root/'assets'
    optional=['voyage.js','stack.js','harbor-glass.js','motion.js']
    for name in optional+re.findall(r'<script [^>]*src="/assets/([a-zA-Z0-9_./-]+[.]js)"',markup):
        content=(assets/name).read_text(encoding='utf8')
        actual.update(re.findall(r'[a-zA-Z_][\w-]*',content))
    unused=_OTHER_VIEWS-actual
    def keep(m):
        sel=m['selector'].strip()
        if not sel or any(ch in sel for ch in '@(\\[]'):
            return m[0]
        def needed(branch):
            return unused.isdisjoint(re.findall(r'[.#]([A-Za-z_][\w-]*)',branch))
        remaining=[part for part in sel.split(',') if needed(part)]
        if not remaining:
            return ''
        return ','.join(remaining)+'{'+m['declarations']+'}'
    text=re.sub(r'(?P<selector>[^{}]+)\{(?P<declarations>[^{}]*)\}',keep,css.decode())
    return re.sub(r'@media[^{}]*\{\s*\}', '',text).encode()
