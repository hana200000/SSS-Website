"""Cost sensitivities, supported limits, credit language and redaction."""
from check_journeys import main
from playwright.sync_api import expect
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import re
digits=str.maketrans('٠١٢٣٤٥٦٧٨٩٫٬','0123456789.,')

def test(browser,origin):
    for root in ('/','/ar/'):
        ar=root=='/ar/'
        for width in (320,1280):
            c=browser.new_context(viewport={'width':width,'height':870},reduced_motion='reduce',service_workers='block')
            errors=[];probe='PrivateOffer523'
            def guard(r):
                if r.request.method=='GET' and r.request.url.startswith(origin+'/') and probe not in r.request.url:
                    return r.continue_()
                errors.append('Unexpected request')
                r.abort()
            c.route('**/*',guard)
            p=c.new_page();p.set_default_timeout(6000)
            p.on('pageerror',lambda x:errors.append(str(x)))
            p.goto(origin+root+'decision/#example-200')
            l=lambda key:p.locator('#ssd-'+key)
            def fill(**fields):
                for key,v in fields.items():l(key).fill(str(v))
            def expand(key):
                if not l(key).evaluate('x=>x.open'):l(key).locator('summary').click()
            def rows():
                expand('volume')
                return [[float(t.translate(digits).replace(',','').replace('\u061c','')) for t in row]
                    for row in l('volume').locator('tbody tr').evaluate_all("rs=>rs.map(r=>[...r.querySelectorAll('bdi')].map(x=>x.textContent))")]
            expect(l('export')).to_be_enabled()
            assert rows()==[[200,8900,8600],[299,12860,12857],[300,12900,12900],[301,12940,12943]]
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
            fill(Afreight='900.01')
            assert rows()==[[200,8900.01,8600],[300,12900.01,12900],[301,12940.01,12943]]
            fill(units=1,Afreight=0,Bfreight=101,Aprice='100000000000',Bprice='99999999999.99')
            assert all(x[0]<=10000 for x in rows())
            assert '10100' not in l('detail').inner_text().translate(digits).replace(',','')
            fill(Aprice='99.99',Bprice=100,Bfreight=0)
            expand('judgment');l('weighted').check()
            fill(costW=50,qualityW=50,riskW=0,Aquality=0,Bquality='0.31',Arisk=0,Brisk=0)
            expect(l('export')).to_be_enabled()
            assert '96.88' in l('detail').inner_text().translate(digits)
            expand('names')
            fill(Aname=probe)
            l('private').check()
            with p.expect_download() as pending:l('export').click()
            with ZipFile(pending.value.path()) as z:
                assert z.testzip() is None
                xml=z.read('word/document.xml').decode()
                assert probe not in xml
                assert '96.88' in ''.join(ET.fromstring(xml).itertext()).translate(digits)
            l('weighted').uncheck()
            expand('more');fill(Aresidual='101')
            assert ('راجع أي مجموع صفري' if ar else 'Check zero or negative totals') in l('live').inner_text()
            l('weighted').check()
            expect(l('export')).to_be_disabled()
            fill(Aresidual=0)
            expect(l('export')).to_be_enabled()
            assert not errors,errors
            c.close()
            print('PASS',root,width,'volume, threshold, gross cap, redacted DOCX, credit check',flush=True)
if __name__=='__main__':main(test)
