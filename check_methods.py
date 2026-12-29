"""Run after build_site.py. No external modules, browser or network calls."""
from pathlib import Path
from html.parser import HTMLParser
from xml.etree import ElementTree as ET
import csv, hashlib, io, json, zipfile, re
import methods_data as data
ROOT=Path(__file__).resolve().parent/'ss-public'
HOST='https://ss-sphere.com'
class Page(HTMLParser):
    def __init__(self,path):
        super().__init__()
        source=(ROOT/path.strip('/')/'index.html').read_text('utf8')
        self.nodes=[]
        self.feed(source)
        self.graph=json.loads(re.search(r'<script type="application/ld[+]json">(.*?)</script>',source,re.S)[1])['@graph']
    def handle_starttag(self,tag,attrs):
        self.nodes.append((tag,dict(attrs)))
    def tags(self,tag):
        return [n for t,n in self.nodes if t==tag]
    def urls(self):
        return [n.get('href') for n in self.tags('a')]
def content(href):
    assert re.fullmatch('/assets/v/[a-z0-9_-]+-[0-9a-f]{18}[.][a-z]+',href),href
    payload=(ROOT/href[1:]).read_bytes()
    assert hashlib.sha256(payload).hexdigest()[:18] in href,href
    return payload

def main():
    urls=[p.text for p in ET.parse(ROOT/'sitemap.xml').iterfind('./{*}url/{*}loc')]
    assert len(urls)==len(set(urls))
    for lang in ['en','ar']:
        prefix='/' if lang=='en' else '/ar/'
        other='/ar/' if lang=='en' else '/'
        home=Page(prefix)
        hub=Page(prefix+'toolkit/')
        assert prefix+'toolkit/' in home.urls() and prefix+'explore/' in hub.urls()
        assert prefix+'procurement-principles/' in hub.urls()
        dictionary=Page(prefix+'dictionary/')
        assert len([d for d in dictionary.tags('details') if d.get('class')=='term5'])==72
        assert all(prefix+key+'/' in dictionary.urls() for key in data.KEYS[:-1])
        assert len([x for x in hub.tags('article') if x.get('data-sk-group')=='analysis'])==7
        wire=next(z['href'] for z in hub.tags('a') if z.get('download','').endswith('.xlsx'))
        payload=content(wire)
        with zipfile.ZipFile(io.BytesIO(payload)) as book:
            assert not book.testzip() and not any('vba' in k.lower() or 'externallinks' in k.lower() for k in book.namelist())
            sheets=sorted(k for k in book.namelist() if re.fullmatch('xl/worksheets/sheet[0-9]+[.]xml',k))
            assert len(sheets)==7
            for i,k in enumerate(sheets):
                node=ET.fromstring(book.read(k))
                cells={c.get('r'):c for c in node.iterfind('.//{*}c')}
                assert not [n for n,c in cells.items() if c.get('t')=='e'],k
                if i:
                    result=cells['E5']
                    assert result.find('{*}f') is not None
                    assert abs(float(result.find('{*}v').text)-[0,3,147000,4750,50.50,1050000,1][i])<1e-5,k
        for key in data.KEYS:
            path=prefix+key+'/'
            assert path in hub.urls() and HOST+path in urls,path
            page=Page(path)
            assert page.tags('html')[0]['lang']==lang
            assert len(page.tags('h1'))==1
            assert sorted(n.get('hreflang')for n in page.tags('link')if n.get('rel')=='alternate')==['ar','en','x-default']
            assert other+key+'/' in page.urls()
            assert len([x for x in page.tags('link') if x.get('rel')=='preload' and x.get('as')=='font'])>=2
            assert any(z.get('rel')=='author' and z['href']==prefix+'about/' for z in page.tags('a'))
            assert all(prefix+'contact/?topic='+topic in page.urls() for topic in ('training','consulting'))
            article=next(z for z in page.graph if z['@type']=='Article')
            assert article['inLanguage']==lang and article['citation'] and article['author']['@id']==HOST+'/#person'
            assert any(z['@type']=='BreadcrumbList' and z['itemListElement'][-1]['item']==HOST+path for z in page.graph)
            assert content(article['image'][len(HOST):]).startswith(b'\xff\xd8')
            transfer=[a for a in page.tags('a') if 'language' in a.get('class','').split() and a.get('href')==other+key+'/']
            assert len(transfer)>=2 and all(a.get('hreflang')==('ar' if lang=='en' else 'en') for a in transfer)
            modules=[tag['src'] for tag in page.tags('script') if tag.get('src')]
            assert modules==[tag['src'] for tag in Page(other+key+'/').tags('script') if tag.get('src')]
            bundle=content(modules[-1]).decode('utf8')
            assert 'function transferLanguage(' in bundle and 'sessionStorage' not in bundle and 'localStorage' not in bundle
            jumps=[a for a in page.tags('a') if 'mx-jump' in a.get('class','').split()]
            if key==data.PRINCIPLES:
                assert not jumps
                assert len([x for x in page.tags('section') if 'mp-step' in x.get('class','')])==10
                assert len([x for x in page.tags('input') if x.get('type')=='range'])>=2
                assert len([x for x in page.tags('div') if x.get('class')=='mp-paper'])==3
                assert any(x.get('id')=='mp-print' for x in page.tags('button'))
                continue
            # At entry and after import, bypass all fields, including a 250-row grid.
            assert len(jumps)==2 and 'mx-direct' in jumps[0]['class'].split()
            assert all(a.get('href')=='#mx-view' and a.get('tabindex')=='0' for a in jumps)
            assert any(a.get('id')=='mx-view' and a.get('tabindex')=='-1' for a in page.tags('section'))
            slug=key.split('/')[-1]
            assert article['hasPart']['@type']=='WebApplication' and wire in page.urls()
            spec=next(x['data-model']for x in page.tags('section')if x.get('id')=='analysis')
            assert json.loads(spec)==data.model(slug,lang)
            assert any(node.get('id')=='mx-worksheet' for node in page.tags('div'))
            expected=[[z[0] for z in json.loads(spec)['cols']]]+[[str(v)for v in row] for row in json.loads(spec)['rows']]
            for name in [slug+'-blank.csv',slug+'-'+lang+'.csv']:
                csv_bytes=content(next(z['href'] for z in page.tags('a') if z.get('download')==name))
                assert csv_bytes.startswith(b'\xef\xbb\xbf')
                assert list(csv.reader(io.StringIO(csv_bytes.decode('utf-8-sig'))))==(expected[:1] if 'blank' in name else expected)
    print('PASS 14 bilingual pages and social cards, 2 calculated workbooks, 24 template links, authors, alternates and navigation')
if __name__=='__main__':main()
