"""A small offline index and the same 25 file pairs as the online workbook collection."""
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from html import escape,unescape
import re,base64,hashlib
from operating_data import STEPS
ORG={step['key']:step['title'] for step in STEPS}
ROOT=Path(__file__).resolve().parent

CSS='''
*{box-sizing:border-box}body{margin:0 auto;padding:0 clamp(.9rem,4vw,3rem) 3rem;max-width:74rem;color:#0c3041;font:1rem/1.6 Arial,sans-serif;background:#f6faf9}
:lang(ar) body{font-family:Tahoma,Arial,sans-serif;line-height:1.9}
header{padding:1.4rem 0;display:flex;justify-content:space-between;gap:1rem;align-items:center;flex-wrap:wrap}
header img{width:10.3rem;height:auto}strong,summary{font-weight:bold}header span,article small{font-weight:bold;color:#056354}
h1{line-height:1.18;font-size:clamp(1.8rem,4.8vw,3.2rem);margin:0 0 .75rem}
h2{font-size:1.4rem;line-height:1.42;margin:0}p{margin:0}a{color:#03584e;font-weight:bold;text-underline-offset:.18em}
header+div{background:#093549;color:#fff;border-radius:1rem;padding:clamp(1.3rem,3vw,2.5rem);border-bottom:4px solid #9fde72}
header+div p{max-width:60rem}
nav{display:flex;gap:.55rem;flex-wrap:wrap;margin:1.25rem 0}
nav a{padding:.37rem .8rem;background:#e0f0e9;border-radius:.4rem}
article{background:white;border:1px solid #cae2db;padding:1.25rem;border-radius:.85rem;margin-block:1rem;display:grid;gap:.65rem;scroll-margin:1rem;break-inside:avoid}
article:target{border-color:#026758;box-shadow:0 0 0 2px #026758}
article>div{display:flex;gap:.8rem;align-items:center;flex-wrap:wrap}
article>div a{padding:.5rem .95rem;border:1px solid #007063;border-radius:.5rem}
article>div a:first-child{color:white;background:#006559}
summary{color:#006559;cursor:pointer}details{border-top:1px solid #d8e9e3;padding-top:.7rem}
details p{padding:.75rem 0}a:focus-visible,summary:focus-visible{outline:3px solid #1268c7;outline-offset:4px}
article small{display:block}
article>a{justify-self:start;font-size:.94rem}bdi{unicode-bidi:isolate}
@media print{header+div{color:inherit;background:#fff;padding:0 0 1rem}nav,article>a{display:none}article{padding:.5rem;border:0;border-bottom:1px solid}article>div a:first-child{color:inherit;background:none}}
'''
def document(lang,identity,items,brief):
    ar=lang=='ar'
    t=lambda a,b:b if ar else a
    parts=[];links=[];files={}
    for n,(key,raw) in enumerate(items,1):
        data=brief(key,ar)
        title=t('Procurement policy outline','مخطط سياسة المشتريات') if key=='policy' else unescape(re.sub('<[^>]*>','',raw)).strip()
        label=escape(title)
        code=t('Exercise','تمرين')+' '+str(n).zfill(2)
        group=str(n).zfill(2)+'-'+key
        ext='xlsx' if (ROOT/'downloads/sheets'/f'{key}-{lang}-blank.xlsx').exists() else 'docx'
        for variant in ('blank','example'):
            name=f'{key}-{lang}-{variant}.{ext}'
            files[f'{group}/{name}']=name
        links.append(f'<a href="#{key}">{label}</a>')
        href=f'{group}/{key}-{lang}-'
        parts.append(f'''<article id="{key}"><small>{code} &nbsp; / &nbsp; {escape(ORG[data["stage"]][ar])} &nbsp; · &nbsp; <bdi>{ext.upper()}</bdi></small>
<h2>{label}</h2><p>{escape(data["gate"])}</p><div>
<a href="{href}blank.{ext}" aria-label="{t('Blank file','نموذج فارغ')} · {label}">{t('Blank file','نموذج فارغ')}</a>
<a href="{href}example.{ext}" aria-label="{t('Worked example','مثال مكتمل')} · {label}">{t('Worked example','مثال مكتمل')}</a></div>
<details><summary>{t('Check your reasoning','راجع منطق القرار')}</summary><p>{escape(data['answer'])}</p></details>
<a href="#top">{t('Back to all exercises','كل التمارين')}</a></article>''')
    title=t('25 procurement exercises','25 تمرينًا في المشتريات')
    how=t('Open the blank file and make your decision. Compare it with the worked example, then check your reasoning. All cases are fictional. The policy exercise is an outline for discussion.',
      'افتح النموذج الفارغ واتخذ قرارك، ثم قارنه بالمثال المكتمل وراجع منطق القرار. جميع الحالات افتراضية. يقدّم تمرين السياسة مخططًا للنقاش.')
    logo=base64.b64encode(identity.read_bytes()).decode('ascii')
    css_hash=base64.b64encode(hashlib.sha256(CSS.encode()).digest()).decode('ascii')
    page=f'''<!doctype html><html lang="{lang}" dir="{t('ltr','rtl')}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'sha256-{css_hash}'; base-uri 'none'; form-action 'none'"><title>{title} | SS Sphere</title><style>{CSS}</style></head>
<body><header id="top"><img src="data:image/svg+xml;base64,{logo}" alt="Strategic Sourcing Sphere"><span>{t('Abdulmajeed Al Sheraim','عبدالمجيد آل شريم')}</span></header>
<div><h1>{title}</h1><p>{how}</p></div><nav aria-label="{title}">{''.join(links)}</nav><main>{''.join(parts)}</main></body></html>'''
    return page.encode('utf-8'),files
def install(assets,lang,brief,keys):
    with ZipFile(ROOT/'ss-pages.zip') as z:
        html=z.read(('ar/' if lang=='ar' else '')+'workbooks/index.html').decode()
    rows=re.findall(r'<article class="v3-book" id="([\w-]+)"[^>]*><small>.*?</small><h2>(.*?)</h2>',html,re.S)
    assert len(rows)==len(keys)==25 and set(k for k,_ in rows)==keys
    page,files=document(lang,assets/'identity/SS-Sphere-Header.svg',rows,brief)
    assert len(files)==len(set(files.values()))==50
    d=assets/'workbooks'
    buf=BytesIO()
    with ZipFile(buf,'w') as z:
        for path in [f'Start-{lang}.html',*files]:
            sig=ZipInfo(path,(2026,12,29,0,0,0));sig.create_system=3;sig.external_attr=0o644<<16
            data=(d/files[path]).read_bytes() if path in files else page
            if path.endswith('.xlsx'):
                assert data==(ROOT/'downloads/sheets'/files[path]).read_bytes()
            z.writestr(sig,data,compress_type=ZIP_DEFLATED,compresslevel=9)
    (d/f'SS-Sphere-Exercises-{lang}.zip').write_bytes(buf.getvalue())
