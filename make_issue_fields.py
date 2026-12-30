"""Local Word authoring step. Preserve the reviewed text and design of the sourcing kit.
The static build only verifies the original and revised checksums.
"""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from io import BytesIO
from hashlib import sha256
from copy import deepcopy
from lxml import etree as X
import re,json

ROOT=Path(__file__).resolve().parent
OUTPUT=ROOT/'downloads'/'issue'
COUNT={'pr':37,'rfq':35,'rfp':68,'scope':39,'award':40,'jobs':108}
NS='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
W='{'+NS+'}'
XSPACE='{http://www.w3.org/XML/1998/namespace}space'
def element(parent,tag,val=None,**args):
    item=X.SubElement(parent,W+tag)
    if val is not None:item.set(W+'val',str(val))
    for name,value in args.items():item.set(W+name,str(value))
    return item
def xml(x):return X.tostring(x,encoding='UTF-8',xml_declaration=True,standalone=True)
def visible(x):return ''.join(s.text or '' for s in x.iter(W+'t'))
def chopped(run,text):
    part=deepcopy(run)
    value=part.find(W+'t')
    value.text=text
    if text!=text.strip():value.set(XSPACE,'preserve')
    return part
def alias(key,number,hint,ar,run):
    cell=next(run.iterancestors(W+'tc'),None)
    prefix=''
    if cell is not None:
        row=cell.getparent()
        col=row.findall(W+'tc').index(cell)
        table=row.getparent()
        first=visible(row.find(W+'tc')).strip()
        headers=table.find(W+'tr').findall(W+'tc')
        if col and '[' not in first:prefix=first
        elif col<len(headers):prefix=visible(headers[col]).strip()
    prefix=prefix.strip(' .؟?')
    short=hint[1:-1].split('،' if ar else ',')[0].strip()
    heading=prefix or short
    if heading and short and short.lower() not in heading.lower():heading+=' · '+short
    return f'{number:02}  '+heading[:52].rstrip()
def revision(raw,key,lang):
    ar=lang=='ar';title=key.upper()
    with ZipFile(BytesIO(raw)) as src:
        files={n:src.read(n) for n in src.namelist()}
    doc=X.fromstring(files['word/document.xml'])
    old=visible(doc)
    assert old.count('[')==old.count(']')==COUNT[key]
    assert not doc.findall('.//'+W+'sdt') and 'word/glossary/document.xml' not in files
    glossary=X.Element(W+'glossaryDocument',nsmap={'w':NS})
    parts=element(glossary,'docParts')
    tokens={}
    n=0
    for text in list(doc.iter(W+'t')):
        original=text.text or ''
        if '[' not in original:continue
        run=text.getparent()
        assert run.tag==W+'r' and len(run.findall(W+'t'))==1
        assert all(c.tag in {W+'t',W+'rPr'} for c in run)
        pieces=re.split(r'(\[[^\]]+\])',original)
        assert ''.join(pieces)==original
        for idx,hint in enumerate(pieces):
            if not hint:continue
            if idx%2==0:
                run.addprevious(chopped(run,hint))
                continue
            n+=1
            name=alias(key,n,hint,ar,run)
            identity=(hint,X.tostring(run.find(W+'rPr')))
            if identity not in tokens:
                label=tokens[identity]=f'SpherePrompt{len(tokens)+1}'
                entry=element(parts,'docPart')
                info=element(entry,'docPartPr')
                element(info,'name',label)
                cat=element(info,'category')
                element(cat,'name','General')
                element(cat,'gallery','default')
                element(element(info,'types'),'type','placeholder')
                element(element(info,'behaviors'),'behavior','content')
                para=element(element(entry,'docPartBody'),'p')
                if ar:element(element(para,'pPr'),'bidi')
                para.append(chopped(run,hint))
            box=X.Element(W+'sdt')
            prop=element(box,'sdtPr')
            element(prop,'alias',name)
            element(prop,'tag',f'{title}.entry{n:03}')
            element(prop,'id',45000+n)
            element(element(prop,'placeholder'),'docPart',tokens[identity])
            element(prop,'showingPlcHdr')
            element(prop,'text',multiLine='1')
            element(box,'sdtContent').append(chopped(run,hint))
            run.addprevious(box)
        run.getparent().remove(run)
    assert n==COUNT[key] and visible(doc)==old
    files['word/document.xml']=xml(doc)
    files['word/glossary/document.xml']=xml(glossary)
    rels=X.fromstring(files['word/_rels/document.xml.rels'])
    assert all('glossary' not in el.get('Type') for el in rels)
    X.SubElement(rels,rels[0].tag,Id='rIdSphereGlossary',Target='glossary/document.xml',Type='http://schemas.openxmlformats.org/officeDocument/2006/relationships/glossaryDocument')
    files['word/_rels/document.xml.rels']=xml(rels)
    types=X.fromstring(files['[Content_Types].xml'])
    X.SubElement(types,types.find('{*}Override').tag,PartName='/word/glossary/document.xml',ContentType='application/vnd.openxmlformats-officedocument.wordprocessingml.document.glossary+xml')
    files['[Content_Types].xml']=xml(types)
    meta=X.fromstring(files['docProps/core.xml'])
    meta.find('{*}modified').text='2026-12-29T00:00:00Z'
    meta.find('{*}revision').text='2'
    files['docProps/core.xml']=xml(meta)
    out=BytesIO()
    with ZipFile(out,'w') as target:
        for filename,data in files.items():
            item=ZipInfo(filename,(2026,12,29,0,0,0))
            item.create_system=3;item.external_attr=0o644<<16
            target.writestr(item,data,compress_type=ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()
def main():
    OUTPUT.mkdir(exist_ok=True)
    hashes={}
    with ZipFile(ROOT/'ss-pages.zip') as bundle:
        for key,count in COUNT.items():
            for lang in ('en','ar'):
                name=f'{key}-{lang}.docx'
                data=bundle.read('assets/templates/'+name)
                ready=revision(data,key,lang)
                hashes[name]=dict(input=sha256(data).hexdigest(),output=sha256(ready).hexdigest(),fields=count)
                (OUTPUT/name).write_bytes(ready)
                print(name,count,len(ready))
    (OUTPUT/'index.json').write_text(json.dumps(hashes,sort_keys=True,indent=2)+'\n',encoding='utf8',newline='\n')
if __name__=='__main__':main()
