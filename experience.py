"""Build the shared navigation and bilingual decision journeys after unpacking the published source."""
import hashlib
import json
import re
import shutil
from pathlib import Path
import guide
import catalog
import search_build
import decision_upgrade
import precision
import delivery
import entry_states
import surface
import studio_site
from features import renewal, continuity
import frontdoor
import static_assets

HERE = Path(__file__).resolve().parent
MAIN_NAV = re.compile(r'<nav id="nav".*?</nav>', re.S)
LINK = re.compile(r'<a href="([^"]+)"[^>]*>(.*?)</a>', re.S)
ICON = re.compile(r'<svg.*?</svg>', re.S)
ADVANCED = ('Life-cycle cost &amp; scoring', 'تكلفة دورة الحياة وتقييم العروض')
COMPARE = ('Compare offers', 'قارن العروض')
CHOOSE = ('Start by role', 'اختر حسب دورك')
MENU = studio_site.MENU
ARROW = ('<svg width="14" height="14" viewBox="0 0 16 16" fill="none" '
         'stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="m3 6 5 5 5-5"/></svg>')


def replace_once(source, before, after):
    if source.count(before) != 1:
        raise ValueError('Expected exactly one insertion point for '+repr(before))
    return source.replace(before, after, 1)


def nav_markup(old, prefix, route, ar):
    links = {key: val for key, val in LINK.findall(old)}
    def item(path, label, cls=''):
        path, _, fragment = path.partition('#')
        url = prefix+path+'/'
        icon = ICON.search(links.get(url if path != 'lab' else prefix+'calculators/', ''))
        current = ' aria-current="page"' if route == url and not fragment else ''
        if current:
            cls = (cls + ' here').strip()
        svg = icon[0] if icon and not cls.startswith('compact') else ''
        suffix = '#guide' if path == 'hub' else ('#'+fragment if fragment else '')
        return f'<a href="{url}{suffix}" class="{cls}"{current}>{svg}{label[ar]}</a>'
    out = [old.split('>',1)[0]+'>']
    for title, entries in MENU:
        active = any(route.startswith(prefix+p+'/') for p,_ in entries)
        state = ' current6' if active else ''
        out.append(f'<details class="drop6{state}"><summary>{title[ar]}{ARROW}</summary><div>')
        out.extend(item(p,l) for p,l in entries)
        out.append('</div></details>')
    out.extend((item('contact', ('Contact','تواصل معي'), 'compact'), '</nav>'))
    return ''.join(out)


def shell(s, prefix, route, ar):
    # Mixed-language search is common in procurement. Let the first strong
    # character set the caret direction, including on translated pages.
    s = re.sub(r'<input\b(?![^>]*\bdir=)(?=[^>]*\btype="search")',
               '<input dir="auto"',s)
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
    # Size the fallback for the unstyled page. The CSS still owns the responsive layout.
    s = s.replace('<img width="1516" height="472" src="/assets/identity/SS-Sphere-Header.svg"',
                  '<img width="180" height="56" src="/assets/identity/SS-Sphere-Header.svg"')
    globe = '<source media="(max-width: 359px)" srcset="/assets/identity/SS-Sphere-Globe.svg"'
    s = s.replace(globe,globe+' width="46" height="46"')
    s = s.replace('<span class="wide-text">Get in touch</span>', '<span class="wide-text">Contact</span>')
    return s


def home(s,prefix,ar):
    title = 'Abdulmajeed Al Sheraim | Strategic Sourcing Sphere'
    if ar:
        s = replace_once(s, 'data-ans="tie">متساويان</button>', 'data-ans="tie">تعادل</button>')
    else:
        s = s.replace(title, 'Procurement tools and advisory | Abdulmajeed Al Sheraim')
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
    old, new = (('Browse templates','View playbooks'), ('تصفّح النماذج','نماذج تطبيقية'))[ar]
    dest = f'href="{prefix}playbooks/">'
    s = replace_once(s, dest+old, dest+new)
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
            if r[0] == prefix+'renewal-memo/':
                r[2] = ('Contract renewal memo and planner','مذكرة وخطة تجديد العقد')[ar]
                r[3] += '\nnotice deadline\ncontract notice\nrenewal window\ncontract renewal calculator\nswitching cost\nsupplier handover\ntransition cost\nمهلة الإشعار\nموعد الإشعار\nتاريخ الإشعار\nحاسبة تجديد العقد\nتكلفة تغيير المورد\nتكلفة الانتقال\nخطة تجديد العقد'
            if r[0] == prefix+'decision/':
                r[3] += '\nمذكرة توصية\nWord memo\nمذكرة وورد'
        studio_site.index(rows,ar)
        catalog.index(root,rows,ar)
    compiled = [search_build.pack(rows, lang) for rows, lang in zip(data, ('en','ar'))]
    new = hashlib.sha256(json.dumps([data,compiled],sort_keys=True).encode()).hexdigest()[:16]
    urls = []
    summaries = []
    for prefix,p,rows,(index,text) in zip(("/", "/ar/"),files,data,compiled):
        rows[0][-1]['version'] = new
        index[0][-1]['version'] = new
        catalog.publish(root, prefix, old, rows[0][-1])
        p.write_text(json.dumps(rows,ensure_ascii=False,separators=(',',':')),encoding='utf-8', newline='\n')
        packed = json.dumps(index,ensure_ascii=False,separators=(',',':')).encode()
        urls.append(static_assets.fingerprint(root,p.stem,packed,'json'))
        # Both languages reference the original articles in the same order.
        # Content addressing shares the download when the lists are identical.
        blob = json.dumps({'version':new,'text':text},ensure_ascii=False,separators=(',',':')).encode()
        summaries.append(static_assets.fingerprint(root,'archive-text',blob,'json'))
    for folder in (root/'assets',root/'assets/paired'):
        f = folder/'front.js'
        js = replace_once(f.read_text(encoding='utf-8'),old,new)
        # Each language gets the exact immutable data corresponding to this
        # script. The in-page stamp still detects mixed or partial releases.
        js = replace_once(js,"'/assets/finder-'+t('en','ar')+'.json'",f"t('{urls[0]}','{urls[1]}')")
        js = replace_once(js,",cache:'no-cache'",'')
        js = search_build.runtime(js)
        f.write_text(js,encoding='utf-8', newline='\n')
    return summaries


def bundle_styles(root, s):
    # All styles live in assets/. Keep the cascade and relative URLs intact.
    pattern = re.compile(r'<link rel="stylesheet" href="/assets/([a-z0-9.-]+\.css)">')
    styles = pattern.findall(s)
    if not styles or styles[-1] != 'refine.css':
        raise ValueError('Unexpected page styles')
    bundle = b'\n'.join((root/'assets'/f).read_bytes() for f in styles)
    if 'class="sf-hero"' in s:
        bundle += b'\n'+(HERE/'features/landing.css').read_bytes()
    bundle = delivery.styles(delivery.page_rules(bundle,s,root))
    if 'class="sf-hero"' in s:
        bundle = surface.prune_home(bundle,s,root)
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
    delivery.portable(root)
    decision_upgrade.apply(root)
    precision.apply(root)
    renewal.prepare(root)
    studio_site.prepare(root)
    from features import choice, reading
    choice.prepare(root)
    reading_steps = reading.prepare(root)
    studio_site.build(root)
    summaries = finder(root)
    catalog.prepare(root, summaries)
    for folder in (root/'assets',root/'assets/paired'):
        app=folder/'site.js'
        js=app.read_text(encoding='utf-8')
        if folder.name!='paired':
            # Include the service answer in hard copies. Restore the original
            # disclosure state on return, even if users cancel the print dialog.
            js+="""
(()=>{
  const example=document.querySelector('main details.sf-case');
  if(!example)return;
  let wasOpen=null;
  addEventListener('beforeprint',()=>{
    if(wasOpen===null)wasOpen=example.open;
    example.open=true;
  });
  addEventListener('afterprint',()=>{
    if(wasOpen!==null)example.open=wasOpen;
    wasOpen=null;
  });
})();
"""
        # The first menu item is now a disclosure. Its children are hidden when closed.
        js=js.replace("nav.querySelector('a')", "nav.querySelector('summary, a')")
        # Switching layouts changes the row's own height. Do the write in
        # the next frame, outside ResizeObserver delivery. A language change
        # may have replaced the observed header before the frame executes.
        js=replace_once(js, 'ResizeObserver,place)' if folder.name=='paired' else 'ResizeObserver(place)',
                        ('ResizeObserver,' if folder.name=='paired' else 'ResizeObserver(')+'queueLayout)')
        js=replace_once(js, '  let mobile;', '''  let mobile, layoutFrame;
  function queueLayout() {
    if (!layoutFrame) layoutFrame=requestAnimationFrame(() => {
      layoutFrame=0;
      if (row.isConnected) place();
    });
  }''')
        app.write_text(js,encoding='utf-8', newline='\n')
    for name in ('motion.js','catalogue.js','catalogue.css','examples.css','print-tools.css'):
        shutil.copyfile(HERE/'features'/name,root/'assets'/name)
    with (root/'assets/examples.css').open('a',encoding='utf-8',newline='\n') as handle:
        handle.write('\n'+(HERE/'features/print-review.css').read_text(encoding='utf-8'))
    # Only the two book pages use this optional script. Keep the controls
    # readable over every crop of the photograph, in either direction.
    shelf=root/'assets/stack.js'
    carousel=shelf.read_text(encoding='utf-8')
    for old,new in (
        ("controls.className='turn10';","""controls.className='turn10';
  Object.assign(controls.style, {
    backgroundColor:'#08283be6', border:'1px solid #ffffff54', borderRadius:'999px',
    inlineSize:'fit-content', maxInlineSize:'100%', padding:'5px', marginInline:'auto',
    gap:'clamp(6px, 2vw, 14px)'
  });"""),
        ("count.dir='ltr';","""count.dir=ar?'rtl':'ltr';
  Object.assign(count.style, {letterSpacing:'normal', minInlineSize:'0',
    paddingInline:'6px', fontWeight:'700', whiteSpace:'nowrap'});"""),
        ("const format=new Intl.NumberFormat(ar?'ar-SA-u-nu-arab':'en',{minimumIntegerDigits:2});",
         "const format=new Intl.NumberFormat(ar?'ar-SA-u-nu-arab':'en');"),
        ("count.textContent=format.format(index+1)+' / '+format.format(n);",
         "count.textContent=format.format(index+1)+(ar?' من ':' of ')+format.format(n);"),
        ("title.textContent=books[index].getAttribute('aria-label');",
         "title.textContent=count.textContent+' · '+books[index].getAttribute('aria-label');")):
        carousel=replace_once(carousel,old,new)
    shelf.write_text(carousel,encoding='utf-8',newline='\n')
    # Preserve the responsive sources when the lesson moves its picture into
    # the camera. Both the original and reflected sea use the hero's resource.
    voyage=root/'assets/voyage.js'
    animation=voyage.read_text(encoding='utf-8')
    for old,new in (
        ('const openSea=photo.cloneNode(false);','const plate=photo.closest("picture")||photo;\n  const reflection=plate.cloneNode(true);\n  const openSea=reflection.querySelector("img")||reflection;'),
        ('stage.append(openSea,camera);','stage.append(reflection,camera);'),
        ('camera.append(photo,canvas);','camera.append(plate,canvas);'),
        ('target.prepend(photo);','target.prepend(plate);')):
        animation=replace_once(animation,old,new)
    voyage.write_text(animation,encoding='utf-8',newline='\n')
    harbor = root/'assets/harbor.js'
    s = replace_once(harbor.read_text(encoding='utf-8'), "$('quantityText').textContent=u;",
                     "if($('continue-example')) $('continue-example').hash='example-'+q;\n if($('edit-example')) $('edit-example').hash='example-'+q;\n $('quantityText').textContent=u;")
    harbor.write_text(s,encoding='utf-8', newline='\n')
    entry_states.prepare(root)
    continuity.install(root)
    css = '\n'.join((HERE/name).read_text(encoding='utf-8')
                    for name in ('common.css','reflow.css','features/frame.css'))
    with (root/'assets/refine.css').open('a',encoding='utf-8', newline='\n') as f:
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
        s=frontdoor.connect(s,prefix,route,ar)
        if route == prefix+'library/':
            s=catalog.layout(s,ar)
        local=route[len(prefix):].rstrip('/')
        s=entry_states.layout(s,local,prefix,ar,root)
        # Keep a natural line break in the visible address. Copying the link
        # or its label still yields the original address in both directions.
        if local in ('contact','privacy','accessibility'):
            s=replace_once(s, 'class="textlink" >abdulmajeed@ss-sphere.com</a>',
                           'class="textlink email-address" dir="ltr"><bdi dir="ltr">abdulmajeed@<wbr>ss-sphere.com</bdi></a>')
        if not ar and local=='industries':
            s=replace_once(s, '<span>Telecommunications</span>', '<span>Telecom</span>')
        if not ar and local=='playbooks':
            s=replace_once(s, 'View example · Telecommunications<span', 'View example · Telecom<span')
        if not ar and local=='learn':
            s=replace_once(s, '<summary>Challenge a recommendation</summary>', '<summary>Challenge an award memo</summary>')
        s=surface.apply(s,local,prefix,ar)
        if local.startswith(("library/d-", "library/i-")):
            s=reading.apply(s,local.split("/")[-1],reading_steps,prefix,ar)
        if local=='about':
            # Keep the full name readable when tools extract the heading as plain text.
            first='عبدالمجيد' if ar else 'Abdulmajeed'
            part=f'<h1><span>{first}</span>'
            s=replace_once(s,part+'<br>',part+' <br>')
        if local in ('academy','about','calculators','workbench'):
            s=replace_once(s,'</head>','<link rel="stylesheet" href="/assets/print-tools.css" media="print"></head>')
        if local in continuity.GUIDES:
            s=continuity.apply(s,local,ar)
        if local=='renewal-memo':
            s=renewal.apply(s,ar)
            s=replace_once(s,'</head>','<link rel="stylesheet" href="/assets/examples.css" media="print"></head>')
        if route[len(prefix):].rstrip('/') in studio_site.PAGES:
            s=studio_site.streamline(s,root)
        if route in (prefix,prefix+'decision/'):
            s=bundle_styles(root,s)
            s=s.replace('<link rel="preload" as="font" crossorigin type="font/woff2" href="/assets/identity/Noto-Sans-Arabic-Bold.woff2">','')
            if route == prefix+'decision/':
                s=bundle_scripts(root,s)
            else:
                s=delivery.scripts(delivery.inline_home_styles(root,s),root)
        s=delivery.prioritize(s,route[len(prefix):].rstrip('/'),ar)
        path.write_text(s,encoding='utf-8', newline='\n')
    # Only the archive pages use this sheet directly. Keep these loading
    # states out of the already compiled homepage, comparison and studio CSS.
    with (root/'assets/refine.css').open('a',encoding='utf-8',newline='\n') as f:
        for name in ('loading.css','features/action_labels.css'):
            f.write('\n'+(HERE/name).read_text(encoding='utf-8'))
