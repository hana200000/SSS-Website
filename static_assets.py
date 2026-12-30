"""Cache exact versions of public JS and CSS. Keep HTML and data revalidatable."""
from functools import lru_cache
from pathlib import Path
from hashlib import sha256
from features import choice, excel
import executive
import re
from delivery import styles, typography_hints, family_names

SCRIPT = re.compile(r'<script (?:defer )?src="/assets/([\w./-]+\.js)"(?: defer)?></script>')
STYLESHEET = re.compile(r'<link rel="stylesheet" href="/assets/([\w.-]+\.css)"(?: media="print")?>')
# Relative URLs originally resolved inside /assets/. Moving CSS one level
# deeper must not move fonts, illustrations or any SVG background.
RELATIVE_URL = re.compile(r"""url\((['"]?)(?=[a-zA-Z0-9_-]+[./])""")
SHARED = ('front.js', 'site.js', 'experience.js', 'saved.js')
PAIRED = ('paired/bridge.js',) + tuple('paired/'+part for part in SHARED)
CONTACT = ('paired/contact-bridge.js','paired/front.js','paired/contact.js',
           'paired/experience.js','paired/saved.js')


def fingerprint(root, name, data, ext):
    """Use the bytes served to visitors as the cache identity."""
    output = root/'assets/v'
    output.mkdir(exist_ok=True)
    digest = sha256(data).hexdigest()[:20]
    path = output / f'{name}-{digest}.{ext}'
    path.write_bytes(data)
    return '/assets/v/'+path.name


def apply(root):
    assets = root/'assets'
    # The homepage CSS is already inline with fixed content hashes. Keep it and
    # its policy as built. Other routes reuse one of the existing versioned sheets.
    css = (Path(__file__).parent/'features/menu-space.css').read_text(encoding='utf-8')
    compact = re.sub(r'/\*.*?\*/','',css,flags=re.S)
    menu = re.sub(r'\s*([{};])\s*', r'\1', compact).strip().encode('utf-8')
    # Render the short closing banner before a direct jump to the footer.
    # Its deferred height can otherwise put a focused link behind the sticky header.
    home = menu + b'\n' + b'@media screen and (max-width:52em){body[data-page=""] main#main>.close9 {content-visibility:visible}}'
    menu_href = fingerprint(root,'menu-space',home,'css')
    early = f'<link rel="stylesheet" href="{menu_href}" media="screen">'

    @lru_cache(maxsize=None)
    def sheet(name):
        data = (assets/name).read_bytes()
        if name.startswith(('base-','brand-')):
            # Use the exact local faces and fallback coverage already tested on
            # the homepage. The studio and comparison pages already have them.
            data = styles(data)
        else:
            data = family_names(data)
        if b'sphere-header' in data:
            data += b'\n' + menu
        data = RELATIVE_URL.sub(r'url(\1/assets/',data.decode()).encode()
        return fingerprint(root,name[:-4].split('-')[0],data,'css')

    @lru_cache(maxsize=None)
    def script(parts):
        data = b'\n;\n'.join((assets/part).read_bytes() for part in parts)
        # The existing Studio header group and the ordinary header have
        # identical bytes. A shared URL lets the next page reuse the download.
        base = parts[0].split('/')[-1].split('.')[0].split('-')[0]
        name = 'tools' if parts==SHARED else base
        src = fingerprint(root,name,data,'js')
        return f'<script src="{src}" defer></script>'

    def page(source):
        plain = '/assets/base-' in source
        if plain:
            source = re.sub(r'(<link rel="preload" as="font"[^>]+/identity/)Noto-Sans-Arabic-(Bold|Regular).woff2',
                            r'\1Sphere-Arabic-\2-v1.woff2',source)
        source = STYLESHEET.sub(lambda m:m[0].replace('/assets/'+m[1],sheet(m[1])),source)
        matches = list(SCRIPT.finditer(source))
        names = tuple(m[1] for m in matches)
        start = next((g for g in (SHARED,PAIRED,CONTACT) if names[:len(g)]==g),())
        if plain and not start:
            raise ValueError('Unrecognized header script order '+str(names))
        # Bundle adjacent deferred scripts only, in archive order. Local
        # handlers remain separate and are never pulled onto unrelated pages.
        if start:
            region = source[matches[0].start():matches[len(start)-1].end()]
            if SCRIPT.sub('',region).strip():
                raise ValueError('Unexpected markup inside header script group')
            source = source.replace(region,'<!--shared-scripts-->',1)
        source = SCRIPT.sub(lambda m:script((m[1],)),source)
        if start:
            source = source.replace('<!--shared-scripts-->',script(start),1)
        return source

    cv=executive.prepare(root,fingerprint)
    books=excel.prepare(root,fingerprint)
    choices=choice.enlarged(root,fingerprint)
    for path in root.rglob('*.html'):
        updated = page(path.read_text(encoding='utf-8'))
        route=path.parent.relative_to(root).as_posix().removeprefix('ar/')
        if route in excel.PAGES:
            updated=excel.controls(updated,route,path.relative_to(root).parts[0]=='ar',books)
        if route in choice.PAGES:
            updated=updated.replace('</head>',choices+'</head>',1)
        if path in (root/'index.html',root/'ar/index.html'):
            if updated.count('</head>') != 1 or 'sphere-header' not in updated:
                raise ValueError('Expected the home navigation styles')
            updated=updated.replace('</head>',early+'</head>',1)
        updated = executive.enhance(updated,path.relative_to(root),cv)
        updated = typography_hints(updated,path.relative_to(root))
        path.write_text(updated,encoding='utf-8',newline='\n')
    with (root/'_headers').open('a',encoding='utf-8',newline='\n') as f:
        f.write('\n/assets/v/*\n  Cache-Control: public, max-age=31536000, immutable\n')
