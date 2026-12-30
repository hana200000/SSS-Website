"""Shared decision prompts for Word and the reader. No network, no private data."""
from pathlib import Path
from operating_data import STEPS
from decision_records import RECORDS
import exercise_library
STAGE={v['key']:v for v in STEPS}
ROOT=Path(__file__).parent
def read(name,size):
    raw=(ROOT/name).read_text('utf-8')
    out={}
    for i,b in enumerate(raw.strip().split('\n\n')):
        header,*lines=b.splitlines()
        m,key,link=header.split()
        assert key not in out and m=='@' and link in STAGE and len(lines)==size,(key,len(lines))
        pairs=[tuple(x.split(' | ')) for x in lines]
        assert all(len(v)==2 and v[0] and v[1] for v in pairs)
        out[key]=dict(key=key,stage=link,items=pairs,i=i+1)
    return out
PACKS=read('workshop-prompts.txt',9)
assert len(PACKS)==24
def pack(code,ar):
    p=PACKS[code]
    values=[pair[ar] for pair in p['items']]
    return dict(stage=p['stage'],prompts=values[:6],gate=values[6],question=values[7],answer=values[8],i=p['i'])

QUICK=read('worksheet-checks.txt',2)
assert len(QUICK)==19
def quick(key,ar):
    p=QUICK[key]
    return dict(stage=p['stage'],gate=p['items'][0][ar],answer=p['items'][1][ar],i=p['i'])

from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from hashlib import sha256
from io import BytesIO
from html import escape
import re,json
MODELS=read('sheet-challenges.txt',2)
assert len(MODELS)==6 and not set(MODELS)&set(QUICK)
def brief(key,ar):
    if key in QUICK:return quick(key,ar)
    p=MODELS[key]
    return dict(stage=p['stage'],gate=p['items'][0][ar],answer=p['items'][1][ar])
FOLDER=ROOT/'desk-files'
def hash_file(path):return sha256(path.read_bytes()).hexdigest()
def files():
    return sorted(FOLDER.glob('*/*.docx'))
def fingerprint():
    entries={str(p.relative_to(FOLDER).as_posix()):hash_file(p) for p in files()}
    assert len(entries)==124
    for name in ('workshop-prompts.txt','worksheet-checks.txt','sheet-challenges.txt'):
        # The exercise text is read as UTF-8, with platform line endings normalized.
        entries[name]=sha256((ROOT/name).read_text('utf8').encode('utf8')).hexdigest()
    return entries
def install(stage):
    scope=stage/'assets'
    match=json.loads((FOLDER/'index.json').read_text('utf8'))
    if fingerprint()!=match:raise ValueError('Unexpected worksheet revision')
    for p in files():
        f=scope/p.relative_to(FOLDER)
        if not f.is_file():raise ValueError(str(f))
        f.write_bytes(p.read_bytes())
    for lang in ('en','ar'):
        d=scope/'playbooks'
        path=d/f'SS-Sphere-Playbooks-{lang}.zip'
        with ZipFile(path) as original:names=original.namelist()
        data=BytesIO()
        seen=set()
        with ZipFile(data,'w') as z:
            for n in names:
                key=re.fullmatch(r'\d+-([\w-]+)-'+lang+r'\.docx',n)[1]
                assert key in PACKS and key not in seen
                seen.add(key)
                info=ZipInfo(n,(2026,12,29,0,0,0));info.create_system=3;info.external_attr=0o644<<16
                z.writestr(info,(d/(key+'-'+lang+'.docx')).read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=9)
        assert seen==set(PACKS)
        path.write_bytes(data.getvalue())
        exercise_library.install(scope,lang,brief,set(QUICK)|set(MODELS))

def workshop_filename(key,lang):
    return f'Workshop-WS{PACKS[key]["i"]:02}-{key}-{lang}.docx'

def distinct_downloads(raw):
    """Keep workshop files distinct from sourcing documents with the same short title."""
    if '/assets/playbooks/' not in raw:return raw
    def rename(m):
        link,key,lang=m[0],m[1],m[2]
        if key not in PACKS or not re.search(r'\sdownload(?=[\s=>])',link):
            raise ValueError('Unexpected workshop link '+key)
        attr=' download="'+workshop_filename(key,lang)+'"'
        return re.sub(r'\sdownload(?:="[^"]*")?(?=[\s>])',attr,link,count=1)
    return re.sub(r'<a\b[^>]*href="/assets/playbooks/([\w-]+)-(ar|en)\.docx"[^>]*>',rename,raw)

def revise(stage,raw,lang,page,route,svg,styles):
    ar=lang=='ar'
    t=lambda a,b:b if ar else a
    expected= set(QUICK)|set(MODELS) if page=='workbooks' else set(PACKS)
    used=set()
    def row(m):
        text=m[0]
        id=re.search(r'\bid="([^"]+)"',text)
        if not id:return text
        k=id[1].removeprefix('play-') if page=='playbooks' else id[1]
        if k not in expected:return text
        assert k not in used
        used.add(k)
        info=brief(k,ar) if page=='workbooks' else pack(k,ar)
        step=info['stage']
        url=route(lang,'procurement-journey')+'#'+step
        ref=route(lang,'templates')+('#policy' if k=='policy' else '#record-'+step)
        if k=='policy':
            if page=='workbooks':
                text=text.replace(t('Blank form','نموذج فارغ'),t('One-page outline','مخطط من صفحة')).replace(t('Worked example','مثال مكتمل'),t('Filled outline','مخطط مكتمل'))
            elif page=='playbooks':
                text=text.replace(t('Download Word file','تنزيل ملف وورد'),t('Policy exercise · 2 pages','تمرين السياسة · صفحتان'))
            else:
                text=text.replace(t('Editable template','نموذج قابل للتعديل'),t('Policy exercise · 2 pages','تمرين السياسة · صفحتان'))
            link=f'<a class="dk-policy-route" href="{ref}">{svg("note",17)}{t("Full policy template · 9 pages","نموذج السياسة الكامل · 9 صفحات")}{svg("arrow",16)}</a>'
            text=text.replace('</p>','</p>'+link,1)
        next_form=''
        if k!='policy':
            title=t('Open record','افتح السجل')+' <bdi>'+RECORDS[step]['code']+'</bdi>'
            next_form=f'<a href="{ref}">{title}{svg("arrow",16)}</a>'
        links=f'<div class="dk-path"><a href="{url}">{escape(STAGE[step]["title"][ar])}{svg("arrow",16)}</a>{next_form}</div>'
        gate=escape(info['gate'])
        example=escape(info['answer'])
        if page=='workbooks':
            html=f'''<details class="dk-prompt"><summary>{svg('eye',18)}{t("Check the example","راجع المثال")}{svg('down',16)}</summary>
            <div class="dk-text"><strong>{gate}</strong><p>{example}</p>{links}</div></details>'''
            assert '<div class="v3-files">' in text
            return text.replace('<div class="v3-files">',html+'<div class="v3-files">')
        assert '</dl>' in text
        challenge=escape(info['question'])
        html=f'''<div class="dk-text"><strong>{challenge}</strong><p>{example}</p>
            <div class="dk-review">{svg('eye',17)}<span>{gate}</span></div>{links}</div>'''
        return text.replace('</dl>','</dl>'+html,1)
    text=re.sub(r'<article\b[^>]*>.*?</article>',row,raw,flags=re.S)
    assert used==expected,(page,lang,expected-used)
    if page=='playbooks':
        size=(stage/'assets/playbooks'/f'SS-Sphere-Playbooks-{lang}.zip').stat().st_size
        old='ZIP · 1.2 MB'
        assert old in text
        text=text.replace(old,'ZIP · %.1f MB'%(size/1e6))
        lead=t('Work through 24 decisions. Each Word file pairs a fillable worksheet with a case from one of 14 industries and a change that tests the recommendation.',
               'تدرّب على 24 قرارًا. يجمع كل ملف وورد ورقة عمل قابلة للتعبئة وحالة من 14 قطاعًا وتغيّرًا يختبر صحة التوصية.')
        text,n=re.subn(r'(<h1>[^<]+</h1>\s*<p class="lead">)[^<]+',lambda m:m[1]+lead,text,count=1)
        assert n
    if page=='workbooks':
        lead=t('Start with a blank Word or Excel file. Check your approach against a separate worked example and a question about the decision. Each case is fictional.',
               'ابدأ بملف وورد أو إكسل فارغ. قارن طريقتك بمثال مستقل وسؤال يختبر القرار. جميع الحالات افتراضية.')
        text,n=re.subn(r'(<h1>[^<]+</h1>\s*<p>)[^<]+',lambda m:m[1]+lead,text,count=1)
        assert n
        uri=f'/assets/workbooks/SS-Sphere-Exercises-{lang}.zip'
        size=(stage/uri[1:]).stat().st_size/1e6
        name=t('Download all 25 pairs','نزّل مجموعات التمارين الـ25')
        line=t('Extract the ZIP and open','فك ضغط الملف وافتح')
        bundle=f'''<div class="dk-group"><a href="{uri}" download>{svg("download",18)}<span>{name}</span><bdi>ZIP · {size:.1f} MB</bdi></a><small>{line} <bdi>Start-{lang}.html</bdi></small></div>'''
        assert text.count(lead+'</p>')==1
        text=text.replace(lead+'</p>',lead+'</p>'+bundle)
    return text.replace('</head>',styles['desk_notes.css']+'</head>',1)
if __name__=='__main__':
    (FOLDER/'index.json').write_text(json.dumps(fingerprint(),indent=2)+'\n',encoding='utf8',newline='\n')
