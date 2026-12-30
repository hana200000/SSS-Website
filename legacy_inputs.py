"""Read the site's original SS Sphere training examples for the local Word editor."""
from io import BytesIO
from zipfile import ZipFile
from pathlib import Path
from xml.etree import ElementTree as E
from functools import lru_cache
import re
root=Path(__file__).parent
w='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
def source(folder,name):
    with ZipFile(root/'ss-pages.zip') as original:
        with ZipFile(BytesIO(original.read('assets/'+folder+'/'+name+'.docx'))) as doc:
            n=E.fromstring(doc.read('word/document.xml')).find(w+'body')
    def txt(p):return ''.join(t.text or '' for t in p.iter(w+'t')).strip()
    pars=[txt(p) for p in n.findall(w+'p') if txt(p)]
    tabs=[[[txt(c) for c in r.findall(w+'tc')] for r in tb.findall(w+'tr')] for tb in n.findall(w+'tbl')]
    return pars,tabs

@lru_cache(None)
def workshop(k,lang):
    ps,ts=source('playbooks',k+'-'+lang)
    assert len(ts)==3 and len(ts[1])==len(ts[2])==7
    assert [r[0] for r in ts[1][1:]]==[r[0] for r in ts[2][1:]]
    return (ps[1],ps[2],ps[8].replace('technology and ai','technology and AI'),ts[2][1:])
@lru_cache(None)
def worksheet(k,lang):
    ps,ts=source('workbooks',k+'-'+lang+'-example')
    assert len(ts)==1 and len(ts[0])==9,(k,lang)
    return (ps[1],ps[2],ts[0][0],ts[0][1:])

def keys(d):
    with ZipFile(root/'ss-pages.zip') as original:
        return sorted(p.split('/')[-1].split('-en')[0] for p in original.namelist() if p.startswith('assets/'+d+'/') and p.endswith(('-en.docx','-en-example.docx')))
if __name__=='__main__':
    for k in keys('playbooks'):
        for l in ['en','ar']:workshop(k,l)
    for k in keys('workbooks'):
        for l in ['en','ar']:worksheet(k,l)
