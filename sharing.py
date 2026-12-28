"""Build bilingual link metadata. Playwright is only used to refresh the previews."""

import base64
import hashlib
from html import escape, unescape
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
CARDS = HERE / 'cards'
META = re.compile(r'<meta (?:name|property)="(og:image(?::[\w_]+)?|twitter:image(?::alt)?)" content="[^"]*">')


def pages(root):
    """Read the same titles that will be published in the page head."""
    for loc in ET.parse(root/'sitemap.xml').iterfind('.//{*}loc'):
        url = urlsplit(loc.text).path
        local = root/url.strip('/')/'index.html'
        source = local.read_text(encoding='utf-8')
        title = unescape(re.search(r'<title>(.*?)</title>',source)[1]).split(' | ')[0]
        ar = url.startswith('/ar/')
        slug = (url[3:] if ar else url).strip('/')
        if not slug:
            title = 'أدوات واستشارات المشتريات' if ar else 'Procurement tools and advisory'
        key = ('ar-' if ar else 'en-') + (slug or 'home').replace('/','-')
        yield url, local, source, key, title, slug, ar


def apply(root):
    """Publish only current previews. A new or renamed page keeps the logo until refreshed."""
    if not (CARDS/'index.json').exists():
        return
    known = json.loads((CARDS/'index.json').read_text(encoding='utf-8'))
    folder = root/'assets/share'
    folder.mkdir(exist_ok=True)
    for url, local, source, key, title, slug, ar in pages(root):
        if known.get(key) != title:
            continue
        data = (CARDS/(key+'.jpg')).read_bytes()
        if not data.startswith(b'\xff\xd8') or not data.endswith(b'\xff\xd9'):
            raise ValueError('Expected JPEG preview for '+url)
        digest = hashlib.sha256(data).hexdigest()[:16]
        name = f'{key}-{digest}.jpg'
        (folder/name).write_bytes(data)
        path = 'https://ss-sphere.com/assets/share/'+name
        changes = {tag:path for tag in ['og:image','og:image:secure_url','twitter:image']}
        changes['og:image:type'] = 'image/jpeg'
        caption = signature(slug, ar)
        alternative = (caption+' · ' if caption else '')+title
        if slug=='about':
            alternative += (' · إضاءة محسّنة بمساعدة الذكاء الاصطناعي' if ar else ' · AI-assisted lighting')
        changes['og:image:alt'] = changes['twitter:image:alt'] = alternative
        found = set()

        def replace_tag(m):
            tag = m[1]
            if tag not in changes:
                return m[0]
            found.add(tag)
            return m[0].split('content="')[0]+'content="'+escape(changes[tag])+'">'

        source = META.sub(replace_tag,source)
        if found != set(changes):
            raise ValueError('Unexpected preview tags on '+url)
        local.write_text(source,encoding='utf-8',newline='\n')


def signature(slug, ar):
    """Show the person on the pages that describe his own work."""
    if slug == 'about':
        return ('Procurement leadership · Executive CV', 'قيادة المشتريات · السيرة التنفيذية')[ar]
    if slug in ('advisory','speaking','services/speaking','services/consulting','journal','highlights'):
        return ('Abdulmajeed Al Sheraim','عبدالمجيد آل شريم')[ar]
    if slug == 'cases':
        return ('Test the numbers','اختبر الأرقام')[ar]
    return ''


def topic(slug, ar):
    if slug in ('','about','contact','advisory','speaking') or slug.startswith('services'):
        group = ('Riyadh, Saudi Arabia','الرياض، المملكة العربية السعودية')
        scene, focus = ('pavilion-mobile','50% 70%') if not slug else ('riyadh','77% 50%')
    elif slug.startswith('guides/') or slug in ('cases','academy','learn','renewal-memo'):
        group = ('Decision guide','دليل اتخاذ القرار')
        scene, focus = 'vessel','72% 50%'
    elif slug in ('books','journal','highlights','library','library/linkedin','hub','reading-access','dictionary'):
        group = ('Reading room','قاعة القراءة')
        scene, focus = 'pavilion','84% 50%'
    elif slug in ('templates','playbooks','workbooks'):
        group = ('Editable files','ملفات قابلة للتعديل')
        scene, focus = 'building','81% 50%'
    elif slug in ('privacy','accessibility'):
        group = ('Using this site','استخدام الموقع')
        scene, focus = 'pavilion-mobile','50% 65%'
    elif slug in ('careers','roadmap','practice','ai','insights','assessment','staffing','audit'):
        group = ('Team development','تطوير الفريق')
        scene, focus = 'building','65% 50%'
    else:
        group = ('Buyer tools','أدوات المشتري')
        scene, focus = 'vessel','73% 50%'
    return group[ar], scene, focus


def render(root, dest, only):
    """Screenshot the local HTML template with its real fonts at the Open Graph size."""
    from functools import lru_cache
    from playwright.sync_api import sync_playwright

    dest.mkdir(parents=True,exist_ok=True)

    @lru_cache(maxsize=None)
    def asset(name, mime='font/woff2'):
        b64 = base64.b64encode((root/'assets'/name).read_bytes()).decode('ascii')
        return f'data:{mime};base64,{b64}'

    template = (HERE/'share_card.html').read_text(encoding='utf-8')
    template = template.replace('SANS',asset('identity/DM-Sans-Bold.woff2'))
    template = template.replace('DISPLAY',asset('fonts/Fraunces_400Regular.woff2'))
    template = template.replace('ARABIC',asset('identity/Noto-Sans-Arabic-Bold.woff2'))
    template = template.replace('BRAND',asset('identity/SS-Sphere-Header.svg','image/svg+xml'))
    index = {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={'width':1200,'height':630},device_scale_factor=1)
        page.route('**/*',lambda r:r.abort())
        for url, _, _, key, title, slug, ar in pages(root):
            if only and key not in only:
                continue
            label, scene, focus = topic(slug, ar)
            label = signature(slug, ar) or label
            s = template.replace('EN_LANG','ar' if ar else 'en').replace('TEXT_DIR','rtl' if ar else 'ltr')
            s = s.replace('SHARE_TITLE',escape(title)).replace('SHARE_TYPE',label)
            s = s.replace('FOCUS_POINT',focus).replace('SCENE',asset(scene+'.webp','image/webp'))
            if slug=='about':
                # Use the same disclosed, unmodified headshot as the profile.
                disclosure='إضاءة محسّنة بمساعدة الذكاء الاصطناعي' if ar else 'AI-assisted lighting'
                css='''aside{overflow:hidden;background:linear-gradient(148deg,#176260,#081e40 78%)}
aside img{opacity:.27}aside:after{display:none}
.face{position:absolute;bottom:0;left:50%;transform:translateX(-50%);height:95%;width:auto;opacity:1;border-radius:0}
.lighting{position:absolute;bottom:16px;inset-inline-end:20px;font:700 15px/1.55 Sphere,Arabic,sans-serif;
background:#081e40e8;color:white;padding:5px 10px;border-radius:4px}'''
                s=s.replace('</style>',css+'</style>').replace('</aside>', '<img class="face" src="'+
                    asset('portrait.webp','image/webp')+'" alt=""><span class="lighting">'+disclosure+'</span></aside>')
            page.set_content(s)
            size = page.evaluate("""async () => {
               const h=document.querySelector('h1'),copy=h.parentElement;
               h.getBoundingClientRect();
               await document.fonts.ready;
               await Promise.all([...document.images].map(i => i.decode()));
               if([...document.fonts].some(f=>f.status==='error'))throw Error('Font did not load');
               let size=parseInt(getComputedStyle(h).fontSize);
               while ((copy.scrollHeight>copy.clientHeight+1 || h.scrollWidth>h.clientWidth+1 ||
                      h.offsetHeight>parseFloat(getComputedStyle(h).lineHeight)*3+2) && size>41) {
                   h.style.fontSize=(--size)+'px';
               }
               const box=h.getBoundingClientRect();
               if (copy.scrollHeight>copy.clientHeight+1 || box.top<160 || box.bottom>486 ||
                   h.scrollWidth>h.clientWidth+1 || document.body.scrollWidth>1200 ||
                   document.body.scrollHeight>630)throw Error('Text overflow');
               return size;
            }""")
            page.screenshot(path=dest/(key+'.jpg'),type='jpeg',quality=91)
            index[key] = title
            print(key, size,flush=True)
        browser.close()
    if not only:
        (dest/'index.json').write_text(json.dumps(index,ensure_ascii=False,sort_keys=True,indent=2)+'\n',
                                       encoding='utf-8',newline='\n')


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--out',type=Path,default=CARDS)
    parser.add_argument('--only',nargs='+')
    args = parser.parse_args()
    render(args.root,args.out,args.only)
