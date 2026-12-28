"""Final presentation layer. Keep the original decision controls, evidence and filenames."""
from pathlib import Path
import re
from html import escape
from static_assets import fingerprint
from excellence import ic
import profile_links

ROOT=Path(__file__).parent/'features'
def once(s,token,value):
    if s.count(token)!=1:raise ValueError(token[:80])
    return s.replace(token,value,1)

def segment(s,start,end):
    i=s.index(start)
    return s[i:s.index(end,i)]

def home(s,ar):
    def t(a,b):return (a,b)[ar]
    base=t('/','/ar/')
    # The portrait is already on the page. Make the executive page reachable from the introduction.
    lead=segment(s,'<p class="sf-label">','<div class="launch13">')
    label=t('Executive CV','السيرة التنفيذية')
    name=t('Abdulmajeed Al Sheraim','عبدالمجيد آل شريم')
    title=t('Procurement tools <em>&amp; advisory</em>','أدوات واستشارات <em>المشتريات</em>')
    description=t('Compare supplier offers, track spend and turn your recommendation into an editable Word memo.',
                  'قارن عروض المورّدين، وتابع الإنفاق، وحمّل توصية الترسية في ملف وورد قابل للتعديل.')
    person=f'<a class="ds-person" href="{base}about/"><span>{name}</span><span>{label}{ic("next")}</span></a>'
    s=once(s,lead,f'{person}<h1 id="v3-question">{title}</h1><p class="sf-deck">{description}</p>')
    # Fine cartographic lines on the image echo the brand's meridians.
    mesh="""<svg class="ds-route" aria-hidden="true" viewBox="0 0 700 560" fill="none" preserveAspectRatio="xMidYMid slice">
    <g stroke="#bbebe3" stroke-width="1" opacity=".36"><circle cx="388" cy="292" r="222" stroke-dasharray="1 7" stroke-width="3"/>
    <circle cx="388" cy="292" r="212"/><circle cx="388" cy="292" r="331" opacity=".7"/>
    <path d="M388 94V48m0 444v44M190 292h-47m442 0h46"/></g>
    <path d="M51 565 Q185 461 349 329T727 -6" stroke="#f0ffeb" stroke-dasharray="4 8" opacity=".52"/>
    <g fill="#c5f99b"><circle cx="162" cy="478" r="4"/><circle cx="565" cy="175" r="4"/></g>
    <g stroke="#d1ffb8"><circle cx="162" cy="478" r="10"/><circle cx="565" cy="175" r="10"/></g>
    </svg>"""
    s=once(s,'<div class="sf-stage wrap">',mesh+'<div class="sf-stage wrap">')
    quick=segment(s,'<nav id="quick-start"','<div class="story8">')
    links=re.findall(r'<a href="[^"]+">.*?</a>',quick,re.S)
    assert len(links)==4
    q=quick
    for index,key,icon,label,note in [(1,'dashboard','chart',t('Dashboard','لوحة الأداء'),t('Spend & suppliers','الإنفاق والمورّدون')),
       (2,'excellence','book',t('Excellence library','مكتبة التميّز'),t('Guides & templates','الأدلة والنماذج'))]:
        arrow=re.search(r'<svg [^>]*class="sf-jump".*?</svg>',links[index],re.S)[0]
        q=once(q,links[index],f'<a href="{base}{key}/">{ic(icon)}<span>{label}<small>{note}</small></span>{arrow}</a>')
    q=q.replace(t('Choose a tool','اختر أداة'),t('All tools','جميع الأدوات'))
    s=once(s,quick,q)
    launch=segment(s,'<div class="ux-launch">','<section class="choices9"')
    s=once(s,launch,'')
    s=once(s,'<section class="sp-invite"','<div class="ds-lessons"><section class="sp-invite"')
    s=once(s,'<section class="choices9"','</div><section class="choices9"')
    # Pair the two lower editorial features and keep their existing deep links and carousel.
    s=once(s,'<section class="shelf8 wrap">','<div class="ds-reading"><section class="shelf8 wrap">')
    s=once(s,'<section class="dispatch">','</div><section class="dispatch">')
    choices=segment(s,'<section class="choices9"','<section class="sp-index"')
    more=''.join(f'<a class="tool9" href="{base}{slug}/"><span>{title}</span><small>{tag}</small></a>'
        for slug,title,tag in [('allocation',t('Split an award','توزيع الترسية'),t('Capacity & delivery','القدرة والتسليم')),
                                ('templates',t('Templates','النماذج'),t('Word &amp; Excel','وورد وإكسل'))])
    # Make the original topic finder part of the same directory.
    s=once(s,choices,choices.replace('</nav>',more+'</nav>'))
    # Keep the language transition and the comparison ID. Link the owner photo with its description.
    s=once(s,'<section class="profile8"><div class="wrap"><figure>','<section id="leadership" class="profile8"><div class="wrap"><figure>')
    s=once(s,'<h2>'+name+'</h2>',f'<h2><a href="{base}about/">{name}</a></h2>')
    # A native disclosure keeps long recommendations reachable by keyboard and without JavaScript.
    chooser=segment(s,'<section class="sp-index"', '<div class="ds-reading">')
    intro=segment(chooser,'<div><h2 id="sp-question">','<div class="sp-directory">')
    ask=t('Find a tool by question','اختر أداة حسب سؤالك')
    byrole=t('Find a tool by role','اختر أداة حسب دورك')
    top=f'<div class="ds-decision"><details><summary id="sp-question">{ic("lens")}{ask}</summary>'
    chooser_new=chooser.replace(intro,top).replace('</div></div></section>',f'</div></details><a href="{base}hub/#guide">{ic("compass")}{byrole}</a></div></div></section>')
    assert chooser_new.count('</details>')==1
    s=once(s,chooser,chooser_new)
    # Lead with the advisor before editorial collections.
    bio=segment(s,'<section id="leadership"', '<div class="close9"')
    s=once(s,bio,'')
    s=once(s,'<div class="ds-reading">',bio+'<div class="ds-reading">')
    return s

def enhance(s,key,ar):
    def t(a,b):return (a,b)[ar]
    base=t('/','/ar/')
    # Place each resource invitation after its page title. Remove the redundant full-width launcher.
    if key in ('library','toolkit'):
        token='<div class="ux-launch">'
        band=segment(s,token,'</div>')+'</div>'
        s=once(s,band,'')
        band=band.replace('Procurement dashboard','Dashboard').replace('Procurement excellence library','Excellence library').replace('لوحة أداء المشتريات','لوحة الأداء').replace('مكتبة التميّز في المشتريات','مكتبة التميّز')
        if key=='toolkit':
            anchor='<fieldset id="sk-controls"' if '<fieldset id="sk-controls"' in s else re.search(r'<fieldset[^>]*id="sk-controls"[^>]*>',s)[0]
            s=once(s,anchor,band+anchor)
        else:
            anchor=re.search(r'<section class="wrap library"[^>]*>',s)[0]
            s=once(s,anchor,anchor+band)
    return s

def apply(root):
    core=fingerprint(root,'sphere-navigation',(ROOT/'design-core.css').read_bytes(),'css')
    landing=fingerprint(root,'sphere-landing',(ROOT/'design-home.css').read_bytes(),'css')
    inner=fingerprint(root,'sphere-directories',(ROOT/'design-pages.css').read_bytes(),'css')
    for f in root.rglob('index.html'):
        s=f.read_text(encoding='utf8')
        path=f.relative_to(root).parts[:-1]
        ar=int(bool(path and path[0]=='ar'))
        key='/'.join(path[ar:])
        sheets=[core]
        if not key:
            s=home(s,ar)
            sheets.append(landing)
        elif key in ('library','toolkit','about','excellence','dashboard','contact','services','decision','playbooks','academy','ai','spend'):
            s=enhance(s,key,ar)
            sheets.append(inner)
        nav=segment(s,'<nav id="nav"','</nav>')
        # One icon per menu entry. Use the same visual weight for old and new links.
        palette=['contract','price','grid','tune','chart','book','shield','chart','chart','grid',
                 'grid','contract','book','compass','contract','shield',
                 'compass','book','price','chart','compass','chart',
                 'book','grid','book','book','chart','contract','compass',
                 'contract','compass','book','chart','grid']
        items=re.findall(r'<a [^>]+>.*?</a>',nav,re.S)
        assert len(items)==35,(f,len(items))
        updated=nav
        for idx,x in enumerate(items[:-1]):
            y=re.sub(r'<svg\b[^>]*>.*?</svg>', '',x,flags=re.S)
            y=y.replace('>', '>'+ic(palette[idx]),1)
            updated=once(updated,x,y)
        s=once(s,nav,updated)
        foot=s.find('<nav id="footer-nav6"')
        if foot>=0:
            prefix=('/','/ar/')[ar]
            add=''.join(f'<a href="{prefix}{slug}/">{name[ar]}</a>' for slug,name in [
             ('dashboard',('Performance dashboard','لوحة الأداء')),('excellence',('Excellence library','مكتبة التميّز'))])
            j=s.find('</strong>',s.find('</strong>',foot)+9)
            if j>foot:s=s[:j+9]+add+s[j+9:]
        if '<div class="wrap end">' in s:
            up=('Back to top','العودة للأعلى')[ar]
            s=once(s,'<div class="wrap end">',f'<div class="wrap end"><a href="#main" class="ds-up">{up} ↑</a>')
        links=''.join(f'<link rel="stylesheet" href="{url}">'for url in sheets)
        s=once(s,'</head>',links+'</head>')
        f.write_bytes(profile_links.render(s,key,ar).encode('utf-8'))
