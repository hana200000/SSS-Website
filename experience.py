"""Build the shared navigation and bilingual decision journeys after unpacking the published source."""
import hashlib
import json
import re
import shutil
from pathlib import Path
import guide
import decision_upgrade
import delivery

HERE = Path(__file__).resolve().parent
MAIN_NAV = re.compile(r'<nav id="nav".*?</nav>', re.S)
LINK = re.compile(r'<a href="([^"]+)"[^>]*>(.*?)</a>', re.S)
ICON = re.compile(r'<svg.*?</svg>', re.S)
ADVANCED = ('Life-cycle cost &amp; scoring', 'تكلفة دورة الحياة وتقييم العروض')
COMPARE = ('Compare offers', 'قارن العروض')
CHOOSE = ('Start by role', 'اختر حسب دورك')
MENU = (
    (('Services', 'الخدمات'), (
        ('services/consulting', ('Consulting', 'الاستشارات')),
        ('services/training', ('Training', 'التدريب')),
        ('cases', ('Case studies', 'دراسات الحالة')),
        ('services', ('All services', 'جميع الخدمات')))),
    (('Tools', 'الأدوات'), (
        ('decision', COMPARE), ('lab', ADVANCED),
        ('templates', ('Templates', 'النماذج')),
        ('toolkit', ('All tools', 'جميع الأدوات')))),
    (('Library', 'المكتبة'), (
        ('journal', ('Guides &amp; articles', 'الأدلة والمقالات')),
        ('dictionary', ('Dictionary', 'قاموس المشتريات')),
        ('hub', CHOOSE), ('library', ('All resources', 'جميع الموارد')))),
)
ARROW = ('<svg width="14" height="14" viewBox="0 0 16 16" fill="none" '
         'stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="m3 6 5 5 5-5"/></svg>')


def replace_once(source, before, after):
    if source.count(before) != 1:
        raise ValueError('Expected exactly one insertion point for '+repr(before))
    return source.replace(before, after, 1)


def nav_markup(old, prefix, route, ar):
    links = {key: val for key, val in LINK.findall(old)}
    def item(path, label, cls=''):
        url = prefix+path+'/'
        icon = ICON.search(links.get(url if path != 'lab' else prefix+'calculators/', ''))
        current = ' aria-current="page"' if route == url else ''
        if current:
            cls = (cls + ' here').strip()
        svg = icon[0] if icon and not cls.startswith('compact') else ''
        suffix = '#guide' if path == 'hub' else ''
        return f'<a href="{url}{suffix}" class="{cls}"{current}>{svg}{label[ar]}</a>'
    out = [old.split('>',1)[0]+'>']
    for title, entries in MENU:
        active = any(route.startswith(prefix+p+'/') for p,_ in entries)
        state = ' current6' if active else ''
        out.append(f'<details class="drop6{state}"><summary>{title[ar]}{ARROW}</summary><div>')
        out.extend(item(p,l) for p,l in entries)
        out.append('</div></details>')
    out.extend((item('about', ('About','نبذة عني')),
                item('contact', ('Contact','تواصل معي'), 'compact'), '</nav>'))
    return ''.join(out)


def shell(s, prefix, route, ar):
    nav = MAIN_NAV.search(s)
    if not nav:
        raise ValueError(f'Missing main navigation on {route}')
    s = s[:nav.start()]+nav_markup(nav[0],prefix,route,ar)+s[nav.end():]
    def label(match):
        url, copy = match.groups()
        if url == prefix+'lab/':
            for old in ('Compare offers', 'مقارنة العروض', 'قارن العروض'):
                if old in copy:
                    return match[0].replace(old,ADVANCED[ar])
        if url == prefix+'decision/':
            for old in ('Compare my offers','قارن عروضي','مقارنة العروض'):
                if old in copy:
                    return match[0].replace(old,COMPARE[ar])
        return match[0]
    s = LINK.sub(label, s)
    s = s.replace(f'class="lgoto" href="{prefix}lab/">{COMPARE[ar]}</a>',
                  f'class="lgoto" href="{prefix}lab/">{ADVANCED[ar]}</a>')
    before, footer = s.split('<nav id="footer-nav6"',1)
    footer = footer.replace('>Hub</a>', '>Start by role</a>').replace('>المركز</a>', '>اختر حسب دورك</a>')
    footer = footer.replace('href="'+prefix+'hub/"', 'href="'+prefix+'hub/#guide"')
    mark = f'<a href="{prefix}lab/"'
    decision = f'<a href="{prefix}decision/">' + COMPARE[ar] + '</a>'
    footer = replace_once(footer, mark, decision+mark)
    s = before + '<nav id="footer-nav6"' + footer
    s = s.replace('SS-Sphere-Color-Outlined.svg','SS-Sphere-Header.svg')
    s = s.replace('<span class="wide-text">Get in touch</span>', '<span class="wide-text">Contact</span>')
    return s


def home(s,prefix,ar):
    def tr(en,arabic):
        return arabic if ar else en
    title = 'Abdulmajeed Al Sheraim | Strategic Sourcing Sphere'
    if not ar:
        s = s.replace(title, 'Procurement tools and advisory | Abdulmajeed Al Sheraim')
    s = s.replace('أيّ العروض أقل تكلفة فعلًا؟', 'أيّ العرضين أقل تكلفة فعلًا؟')
    deck = tr('Compare supplier offers privately and download an editable Word memo.',
              'قارن عروض المورّدين بخصوصية وحمّل مذكرة توصية قابلة للتعديل بصيغة وورد.')
    s = re.sub(r'<p class="v3-deck">.*?</p>', '<p class="v3-deck">'+deck+'</p>', s, count=1)
    ribbon = [(prefix+'hub/#guide',tr('Find the right tool','اختر الأداة المناسبة')),
              (prefix+'templates/',tr('Get a template','حمّل نموذجًا')),
              (prefix+'renewal-memo/',tr('See a sample memo','اطّلع على مذكرة نموذجية'))]
    s = re.sub(r'<div class="v3-ribbon">.*?</div>', '<div class="v3-ribbon">'+
               ''.join(f'<a href="{u}">{name}</a>' for u,name in ribbon)+'</div>',s,count=1)
    # Move the advisor and evidence next to the comparison. Keep books and learning resources available.
    return advisor(s,prefix,ar)


def continuation(s,prefix,ar):
    def tr(en,arabic):
        return arabic if ar else en
    # The regular link still works with no script. Only a sample quantity may enter the fragment.
    follow = tr('Continue with this example','تابع باستخدام هذا المثال')
    old = f'<a class="link8" href="{prefix}lab/#cost">'
    s = replace_once(s,old,f'<a class="btn next-example" id="continue-example" href="{prefix}decision/">{follow}</a>'+old)
    s = s.replace('Turn the dial or move the slider to change the order quantity.',
                  'Change the quantity to see when the cheaper offer changes.')
    s = s.replace('أدر القرص أو حرّك شريط التمرير لتغيير الكمية المطلوبة.',
                  'غيّر الكمية لترى متى يتغيّر العرض الأقل تكلفة.')
    return s


def advisor(s,prefix,ar):
    def tr(en,arabic):
        return arabic if ar else en
    profile = re.search(r'<section class="profile8">.*?</section>',s,re.S)[0]
    s = replace_once(s,profile,'')
    award = tr('Strategic Sourcing Sphere won the 2025 WorldCC EMEA award for Post-Award Contract Excellence.',
               'فازت <bdi>Strategic Sourcing Sphere</bdi> بجائزة التميّز في إدارة العقود بعد الترسية لعام ٢٠٢٥ من <bdi>WorldCC</bdi> عن منطقة أوروبا والشرق الأوسط وأفريقيا.')
    story = tr('Would you renew the contract?', 'هل تجدّد العقد؟')
    basis = tr('Of 100 work orders, 98 closed on time. But 12 of those reopened within 30 days. See how that changes the renewal decision.',
               'أُغلق ٩٨ أمر عمل من أصل ١٠٠ في الموعد، لكن أُعيد فتح ١٢ منها خلال ٣٠ يومًا. كيف يؤثّر ذلك في قرار التجديد؟')
    example = tr('Fictional example', 'مثال افتراضي')
    read = tr('Read the sample memo','اقرأ مذكرة التوصية')
    verify = tr('View the WorldCC award','اطّلع على الجائزة')
    proof = f"""<div class="review-proof">
      <div class="memo-proof"><span>{example}</span><h3>{story}</h3><p>{basis}</p>
      <a class="textlink" href="{prefix}renewal-memo/">{read}</a></div>
      <p class="award-proof">{award} <a class="textlink" href="https://info.worldcc.com/iea-emea-region" rel="external noreferrer">{verify}</a></p>
    </div>"""
    profile = replace_once(profile,'<div class="buttons">',proof+'<div class="buttons">')
    s = replace_once(s,'<div class="story8"><section id="academy"',profile+'<div class="story8"><section id="academy"')
    return s


def hub(s,prefix,ar):
    before = '<section class="pathways13 wrap">'
    s = replace_once(s,before,guide.render(ar)+before)
    s = replace_once(s,'</head>','<link rel="stylesheet" href="/assets/guide.css"><script defer src="/assets/guide.js"></script></head>')
    s = s.replace('href="'+prefix+'calculators/">Open calculators', 'href="#guide">Find the right tool')
    s = s.replace('href="'+prefix+'calculators/">افتح الحاسبات', 'href="#guide">اختر الأداة المناسبة')
    return s


def finder(root):
    files = [root/f'assets/finder-{lang}.json' for lang in ('en','ar')]
    data = [json.loads(p.read_text(encoding='utf-8')) for p in files]
    old = data[0][0][-1]['version']
    for ar,rows in enumerate(data):
        prefix = '/ar/' if ar else '/'
        for r in rows:
            if r[0] == prefix+'hub/':
                r[2] = ('Find a tool or a learning path','اختر أداة أو مسارًا تعليميًا')[ar]
                r[3] += '\nFind a tool\nProcurement assistant\nStart by role\nLearning paths\nAsk a question\nمساعد المشتريات\nالمسارات التعليمية\nاختر حسب دورك\nاختر الأداة المناسبة'
            if r[0] == prefix+'lab/':
                r[2] = ADVANCED[ar].replace('&amp;', '&')
            if r[0] == prefix+'decision/':
                r[3] += '\nمذكرة توصية\nWord memo\nمذكرة وورد'
    new = hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()[:16]
    for p,rows in zip(files,data):
        rows[0][-1]['version'] = new
        p.write_text(json.dumps(rows,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    for folder in (root/'assets',root/'assets/paired'):
        f = folder/'front.js'
        f.write_text(replace_once(f.read_text(encoding='utf-8'),old,new),encoding='utf-8')


def bundle_styles(root, s):
    # All styles live in assets/. Keep the cascade and relative URLs intact.
    pattern = re.compile(r'<link rel="stylesheet" href="/assets/([a-z0-9.-]+\.css)">')
    styles = pattern.findall(s)
    if not styles or styles[-1] != 'refine.css':
        raise ValueError('Unexpected page styles')
    bundle = b'\n'.join((root/'assets'/f).read_bytes() for f in styles)
    bundle = delivery.styles(delivery.page_rules(bundle,s,root))
    name = 'page-'+hashlib.sha256(bundle).hexdigest()[:12]+'.css'
    (root/'assets'/name).write_bytes(bundle)
    s = pattern.sub('',s)
    return replace_once(s,'<title>',f'<link rel="stylesheet" href="/assets/{name}"><title>')


def bundle_scripts(root, s):
    # Preserve the archive's deferred execution order, including the language bridge.
    tag = re.compile(r'<script (?:defer )?src="/assets/([a-z0-9/-]+\.js)"(?: defer)?></script>')
    scripts = tag.findall(s)
    if len(scripts) != 6:
        raise ValueError('Missing page scripts')
    bundle = b'\n;\n'.join((root/'assets'/f).read_bytes() for f in scripts)
    name = 'page-'+hashlib.sha256(bundle).hexdigest()[:12]+'.js'
    (root/'assets'/name).write_bytes(bundle)
    s = tag.sub('',s).replace('loading="lazy"', 'loading="lazy" fetchpriority="low"')
    return replace_once(s,'</head>',f'<script src="/assets/{name}" defer></script></head>')


def apply(root: Path):
    for file in ('guide.js','guide.css'):
        shutil.copyfile(HERE/file,root/'assets'/file)
    delivery.prepare(root)
    decision_upgrade.apply(root)
    finder(root)
    for folder in (root/'assets',root/'assets/paired'):
        app=folder/'site.js'
        js=app.read_text(encoding='utf-8')
        # The first menu item is now a disclosure. Its children are hidden when closed.
        js=js.replace("nav.querySelector('a')", "nav.querySelector('summary, a')")
        app.write_text(js,encoding='utf-8')
    # Keep the brand in place on first paint on narrow screens. It still docks on scroll.
    entry = root/'assets/entrance.js'
    entry.write_text(replace_once(entry.read_text(encoding='utf-8'),
        'let intro=!navigator.connection', "const compactView=matchMedia('(max-width:52em)').matches;\n  let intro=!compactView&&!navigator.connection"),encoding='utf-8')
    harbor = root/'assets/harbor.js'
    s = replace_once(harbor.read_text(encoding='utf-8'), "$('quantityText').textContent=u;",
                     "if($('continue-example')) $('continue-example').hash='example-'+q;\n $('quantityText').textContent=u;")
    harbor.write_text(s,encoding='utf-8')
    css = (HERE/'common.css').read_text(encoding='utf-8')
    with (root/'assets/refine.css').open('a',encoding='utf-8') as f:
        f.write('\n'+css)
    for path in root.rglob('*.html'):
        if path == root/'404.html':
            continue
        route = '/'+path.relative_to(root).as_posix().removesuffix('index.html')
        ar=route.startswith('/ar/')
        prefix='/ar/' if ar else '/'
        s = shell(path.read_text(encoding='utf-8'),prefix,route,ar)
        if route in (prefix, prefix+'toolkit/'):
            s=continuation(s,prefix,ar)
        if route == prefix+'privacy/':
            title = ('<h2>Browsing and external services</h2>', '<h2>التصفّح والخدمات الخارجية</h2>')[ar]
            disclosure = ('<h2>Procurement assistant</h2><p>The tool finder matches questions to our published guides in your browser. It does not transmit or save your questions. It remembers only the selected role and topic in this tab, when session storage is available. Closing the tab clears those selections.</p>',
                          '<h2>مساعد المشتريات</h2><p>يطابق المساعد سؤالك مع أدلّتنا المنشورة داخل المتصفّح، من دون إرسال السؤال أو حفظه. إذا كان تخزين الجلسة متاحًا، يتذكّر المساعد الدور والموضوع المحدّدين فقط في علامة التبويب هذه. تُمسح الاختيارات عند إغلاقها.</p>')[ar]
            s=replace_once(s,title,disclosure+'</section><section>'+title)
        if route == prefix:
            s=delivery.home(home(s,prefix,ar))
            if ar:
                s=replace_once(s,'<link rel="preload" as="font" crossorigin type="font/woff2" href="/assets/identity/Noto-Sans-Arabic-Regular.woff2">','')
            s=s.replace('rel="preload" as="image"', 'rel="preload" as="image" fetchpriority="high"')
        elif route == prefix+'hub/':
            s=hub(s,prefix,ar)
        if route in (prefix,prefix+'decision/'):
            s=bundle_styles(root,s)
            s=s.replace('<link rel="preload" as="font" crossorigin type="font/woff2" href="/assets/identity/Noto-Sans-Arabic-Bold.woff2">','')
            if route == prefix+'decision/':
                s=bundle_scripts(root,s)
            else:
                s=delivery.scripts(delivery.inline_home_styles(root,s),root)
        path.write_text(s,encoding='utf-8')
