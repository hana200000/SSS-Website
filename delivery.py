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
    dial.write_text(group_marks(dial.read_text(encoding='utf-8')), encoding='utf-8')
    for name in FONTS:
        shutil.copyfile(HERE / name, root / 'assets/identity' / name)
    naskh = 'Sphere-Naskh-Arabic-Bold-v1.woff2'
    shutil.copyfile(HERE / naskh, root / 'assets/fonts' / naskh)
    for name in MEDIA:
        shutil.copyfile(HERE / name, root / 'assets' / name)
    # Only versioned resources receive the longer cache policy.
    with (root / '_headers').open('a', encoding='utf-8') as f:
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
    return re.sub(r'@font-face\s*\{[^}]*\}', replace, original.decode()).encode()


def home(s):
    # Prefer the compact AVIF on portrait displays. Retain both WebP fallbacks.
    mobile = '(max-aspect-ratio: 9/10)'
    old = f'<source media="{mobile}" srcset="/assets/pavilion-mobile.webp">'
    if old not in s:
        raise ValueError('Missing harbor picture')
    s = s.replace(old, f'<source media="{mobile}" type="image/avif" srcset="/assets/harbor-mobile.avif">' + old)
    s = s.replace(f'media="{mobile}" href="/assets/pavilion-mobile.webp"',
                  f'type="image/avif" media="{mobile}" href="/assets/harbor-mobile.avif"')
    # The two in-text images are decorative thumbnails. Leave the large ship scene alone.
    for image in ('building', 'vessel'):
        old = f'<img src="/assets/{image}-sm.webp" alt="" width="1024" height="410" loading="lazy">'
        new = f'<img src="/assets/{image}-detail.webp" alt="" width="420" height="168" loading="lazy" fetchpriority="low">'
        if s.count(old) != 1:
            raise ValueError('Missing thumbnail: '+image)
        s = s.replace(old, new)
    return s.replace('</title>', '</title><link rel="preload" as="image" href="/assets/identity/SS-Sphere-Header.svg">')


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
    tags += write_group(['entrance.js', 'pavilion.js'], 'harbor')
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
    header.write_text(policy.replace(marker, marker + f" 'sha256-{token}'"), encoding='utf-8')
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
    s = p.read_text()
    s = s.replace("const limit=()=>paused()", "const small=matchMedia('(max-width:52em)');\n  const limit=()=>paused()")
    s = s.replace("Math.min(2,devicePixelRatio||1)","Math.min(small.matches?1:2,devicePixelRatio||1)")
    s = s.replace('time-prev<39','time-prev<(small.matches?62:39)').replace('i<235','i<(small.matches?119:235)')
    p.write_text(s)
