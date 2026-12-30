"""Local, progressive delivery for the bilingual homepage and comparison page."""
import base64
import hashlib
from pathlib import Path
import re
import shutil

HERE = Path(__file__).resolve().parent
FONTS = ('Sphere-Arabic-Bold-v1.woff2', 'Sphere-Arabic-Regular-v1.woff2',
         'Sphere-Latin-Bold-v1.woff2', 'Sphere-Latin-Regular-v1.woff2')
MEDIA = ('harbor-mobile.avif', 'building-detail.webp', 'vessel-detail.webp')


def prepare(root):
    dial = root / 'assets/harbor.js'
    dial.write_text(group_marks(dial.read_text(encoding='utf-8')), encoding='utf-8', newline='\n')
    for name in FONTS:
        shutil.copyfile(HERE / name, root / 'assets/identity' / name)
    naskh = 'Sphere-Naskh-Arabic-Bold-v1.woff2'
    shutil.copyfile(HERE / naskh, root / 'assets/fonts' / naskh)
    for name in MEDIA:
        shutil.copyfile(HERE / name, root / 'assets' / name)
    # Only versioned resources receive the longer cache policy.
    with (root / '_headers').open('a', encoding='utf-8', newline='\n') as f:
        for name in FONTS:
            f.write(f'\n/assets/identity/{name}\n  Cache-Control: public, max-age=31536000, immutable\n')


def styles(original):
    """Serve common Arabic and Latin text in the same typeface, keeping original faces for other glyphs."""
    faces = []
    for name in ('arabic-faces.css', 'latin-faces.css'):
        faces.extend((HERE / name).read_text(encoding='utf-8').splitlines())

    def replace(match):
        face = match[0]
        if 'fonts/NotoNaskhArabic-Bold.woff2' in face:
            rules = [line for line in faces if 'font-family:NN;' in line]
            if len(rules) != 2:
                raise ValueError('Missing Naskh coverage')
            return '\n'.join(rules)
        if 'identity/DM-Sans-' in face:
            alias = 'DM' if 'font-family:DM;' in face else "'DM Sans'"
        elif 'identity/Noto-Sans-Arabic-' in face:
            alias = 'NA' if 'font-family:NA;' in face else "'Noto Sans Arabic'"
        else:
            return face
        weight = 700 if '-Bold.' in face else 400
        rules = [line for line in faces if f'font-family:{alias};' in line and f'font-weight:{weight};' in line]
        if len(rules) != 2:
            raise ValueError('Missing font coverage for '+alias)
        return '\n'.join(rules)
    rendered = re.sub(r'@font-face\s*\{[^}]*\}', replace, original.decode())
    # A brief fallback window gives Firefox time for a busy navigation.
    # Avoid a text reflow if the network remains slow for several seconds.
    return family_names(rendered.replace('font-display:swap','font-display:fallback').encode())


def family_names(data):
    """Keep all unicode ranges while using one family per typeface in the shell."""
    css = data.decode('utf8')
    css = re.sub(r'''@font-face\s*\{[^}]*font-family:\s*['"](?:DM Sans|Noto Sans Arabic)['"][^}]*\}''','',css)
    for name, alias in [('DM Sans', 'DM'), ('Noto Sans Arabic', 'NA')]:
        for quote in ('"', "'"):
            css = css.replace(quote + name + quote, alias)
        css = css.replace(alias+','+alias+',', alias+',')
    return css.encode('utf8')


def typography_hints(source,path):
    """Preload the text faces actually used by each primary page."""
    key = path.as_posix()
    if not key.endswith('index.html') or 'noindex' in source.partition('</head>')[0]:
        return source
    ar = key.startswith('ar/')
    route = key.removesuffix('index.html').removeprefix('ar/').strip('/')
    lang = 'Arabic' if ar else 'Latin'
    files = [f'identity/Sphere-{lang}-{weight}-v1.woff2' for weight in ('Bold','Regular')]
    # These tools use only the sans-serif family for the page titles.
    sans = {'calculators','industries','learn','reading-access','value'}
    if ar:
        if route not in sans | {'decision','hub','toolkit','workbench','workbooks'}:
            files.append('fonts/Sphere-Naskh-Arabic-Bold-v1.woff2')
    elif route not in sans:
        files.append('fonts/Fraunces_400Regular.woff2')
    head = source.partition('</head>')[0]
    active = set(re.findall(r'<link[^>]*as="font"[^>]*href="/assets/([^"]+)"',head))
    hints = ''.join(f'<link rel="preload" as="font" crossorigin type="font/woff2" href="/assets/{name}">'
                    for name in files if name not in active)
    return source.replace('</title>','</title>'+hints,1)


def home(s):
    # Preload exactly the source selected by the static <picture> in surface.landing.
    for old, new in [
        ('type="image/webp" media="(aspect-ratio > 9/10)" href="/assets/pavilion.webp"',
         'type="image/webp" media="(min-width: 64.01em)" href="/assets/vessel.webp"'),
        ('media="(max-aspect-ratio: 9/10)" href="/assets/pavilion-mobile.webp"',
         'type="image/webp" media="(max-width: 64em)" href="/assets/vessel-sm.webp"')
    ]:
        if s.count(old) != 1:
            raise ValueError('Unexpected hero hint')
        s=s.replace(old,new)
    mark = ('<link rel="preload" as="image" media="(max-width: 359px)" href="/assets/identity/SS-Sphere-Globe.svg">'
            '<link rel="preload" as="image" media="(min-width: 359.001px)" href="/assets/identity/SS-Sphere-Header.svg">')
    return s.replace('</title>', '</title>'+mark)


def prioritize(s, page, ar):
    """Match discovery hints to the files painted above the fold."""
    preload = '<link rel="preload" as="image" type="image/webp" href="/assets/vessel-sm.webp">'
    if preload in s:
        wide = preload.replace('href=', 'media="(min-width: 36.001em)" href=')
        small = preload.replace('href=', 'media="(max-width: 36em)" href=').replace('vessel-sm','vessel-detail')
        s = s.replace(preload,small + wide)
    if page == 'about':
        # A circular frame inset from the edges. The image is 4:5 and
        # the mobile frame leaves 40px at its foot for the caption.
        s = s.replace('sizes="(max-width:767px) 90vw, 40vw"',
                      'fetchpriority="high" sizes="(max-width: 767px) min(calc(80vw - 32px), 340px), min(40vw, 480px)"')
    if page == 'services':
        s = s.replace('class="ports" src=', 'class="ports" fetchpriority="high" src=')
    if ar and page in ('workbench','decision') and 'as="font"' not in s:
        hints = ''.join(f'<link rel="preload" as="font" crossorigin type="font/woff2" '
                        f'href="/assets/identity/Sphere-Arabic-{w}-v1.woff2">' for w in ('Bold','Regular'))
        s = s.replace('</title>', '</title>'+hints, 1)
    return s


def page_rules(css, markup, root):
    """Eliminate rules requiring classes specific to unrelated pages.

    Keep grouped selectors, negations, attribute selectors, generated classes,
    keyframes and all rules whose context cannot be determined. Selectors
    referencing the dynamic dialogs and tool components are always retained.
    """
    inputs = [markup]
    for script in re.findall(r'<script [^>]*src="/assets/([a-z0-9/-]+\.js)"', markup):
        inputs.append((root / 'assets' / script).read_text(encoding='utf-8'))
    tokens = set(re.findall(r'[a-zA-Z_][\w-]*', ' '.join(inputs)))
    keep = ('sv-', 'ss-', 'find-', 'ssd-', 'ic-', 'nav-', 'js', 'is-')

    def rule(m):
        selector = m['selector'].strip()
        if any(c in selector for c in ',@(!['):
            return m[0]
        names = re.findall(r'[.#]([A-Za-z_][\w-]*)', selector)
        if any(n not in tokens and not n.startswith(keep) for n in names):
            return ''
        return m[0]

    css = re.sub(r'/\*.*?\*/', '', css.decode(), flags=re.S)
    css = re.sub(r'(?P<selector>[^{}]+)\{[^{}]*\}', rule, css)
    css = re.sub(r'@media[^{}]*\{\s*\}', '', css)
    css = re.sub(r'\s*([{};])\s*', r'\1', css)
    return css.encode()


def scripts(s, root):
    """Keep core controls immediately available. Load independent optional modules on approach."""
    tag = re.compile(r'<script (?:defer )?src="/assets/([a-z0-9/-]+\.js)"(?: defer)?></script>')
    scripts = tag.findall(s)
    optional = {'voyage.js','harbor-glass.js','stack.js'}
    if not optional.issubset(scripts) or len(scripts) != 10:
        raise ValueError('Unexpected homepage scripts')
    def write_group(sources, suffix):
        parts = [(root / 'assets' / f).read_bytes() for f in sources]
        if suffix == 'navigation':
            parts.append((HERE / 'after-fold.js').read_bytes())
        bundle = b'\n;\n'.join(parts)
        name = suffix + '-' + hashlib.sha256(bundle).hexdigest()[:12] + '.js'
        (root/'assets'/name).write_bytes(bundle)
        return f'<script src="/assets/{name}" defer></script>'
    scene = {'entrance.js', 'pavilion.js', 'harbor.js'}
    if not scene.issubset(scripts):
        raise ValueError('Missing interactive scripts')
    navigation = [f for f in scripts if f not in optional | scene]
    tags = write_group(navigation, 'navigation')
    tags += write_group(['harbor.js'], 'comparison')
    tags += write_group(['motion.js'], 'harbor')
    return tag.sub('', s).replace('</body>', tags+'</body>')


def inline_home_styles(root, s):
    """Send this page's unique CSS at once. Trust only its exact bytes, via CSP."""
    pattern = re.compile(r'<link rel="stylesheet" href="/assets/(page-[a-f0-9]+\.css)">')
    name, = pattern.findall(s)
    css = (root / 'assets' / name).read_text(encoding='utf-8')
    css = re.sub(r'''url\((['"]?)(?![/\s'"])''', r'url(\1/assets/', css)
    if '</style' in css.lower():
        raise ValueError('Invalid style content')
    token = base64.b64encode(hashlib.sha256(css.encode()).digest()).decode('ascii')
    header = root / '_headers'
    policy = header.read_text(encoding='utf-8')
    marker = "style-src 'self'"
    if policy.count(marker) != 1:
        raise ValueError('Expected a single site style policy')
    header.write_text(policy.replace(marker, marker + f" 'sha256-{token}'"), encoding='utf-8', newline='\n')
    s = pattern.sub('', s)
    if '<html lang="ar"' in s:
        hints = ''.join(f'<link rel="preload" as="font" crossorigin type="font/woff2" href="/assets/identity/{name}">'
                        for name in FONTS if name.startswith('Sphere-Arabic-'))
        s = s.replace('</title>', '</title>'+hints)
    return s.replace('</head>', '<style>'+css+'</style></head>')


def group_marks(source):
    """Keep the same 202 tick positions and labels with five compound SVG paths."""
    def change(start, end, value):
        nonlocal source
        if source.count(start) != 1 or source.count(end) != 1:
            raise ValueError('Unexpected comparison dial source')
        a = source.index(start)
        b = source.index(end, a)
        source = source[:a] + value + source[b:]

    change(' for(let i=0;i<=100;i++){', ' for(let r of [132,127,122])', '''
 const scaleTicks = ['', '', ''];
 for(let i=0;i<=100;i++){
  const a=-130+i*2.6, level=i%25===0?2:i%5===0?1:0;
  scaleTicks[level]+='M'+polar(a,213).join(' ')+' L'+polar(a,[220,227,232][level]).join(' ');
  if(level===2){
   const [x,y]=polar(a,161);
   s+='<text x="'+x+'" y="'+(y+5)+'">'+fmt([50,200,300,400,1000][i/25])+'</text>';
  }
 }
 scaleTicks.forEach((d,level)=>{
  s+='<path fill="none" d="'+d+'" stroke="'+['#D8E2E8','#506580','#092957'][level]+'" stroke-width="'+(level===2?2:1.25)+'"/>';
 });
''')
    change(" let ticks='';", ' const c=Math.sin(130*Math.PI/180)', '''
 const haloTicks=['',''];
 for(let i=-50;i<=50;i++){
  const a=i*2.6*Math.PI/180,x=Math.sin(a),y=-Math.cos(a),level=i%5===0?1:0,r=level?315:309;
  haloTicks[level]+='M'+x*304+' '+y*304+' L'+x*r+' '+y*r;
 }
 const ticks=haloTicks.map((d,level)=>
  '<path fill="none" stroke="white" opacity="'+(level ? .78 : .4)+'" stroke-width="'+(level?1.6:1)+'" d="'+d+'"/>'
 ).join('');
''')
    return source


def portable(root):
    """Spend less drawing work on small touch screens, without changing navigation."""
    p = root/'assets/pavilion.js'
    s = p.read_text(encoding='utf-8')
    s = s.replace("const limit=()=>paused()", "const small=matchMedia('(max-width:52em)');\n  const limit=()=>paused()")
    s = s.replace("Math.min(2,devicePixelRatio||1)","Math.min(small.matches?1:2,devicePixelRatio||1)")
    s = s.replace('time-prev<39','time-prev<(small.matches?62:39)').replace('i<235','i<(small.matches?119:235)')
    p.write_text(s, encoding='utf-8', newline='\n')
