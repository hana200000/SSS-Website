"""Exercise every Excel action with a keyboard and compare the actual raw and typed files."""
from check_journeys import main
from features.excel import PAGES
from playwright.sync_api import expect
from io import StringIO
from zipfile import ZipFile
from xml.etree import ElementTree as Xml
from datetime import date
from decimal import Decimal
import csv,re

def inspect(file,raw,ar,key):
    name=raw.suggested_filename
    assert file.suggested_filename==name[:-4]+'.xlsx',key
    text=raw.path().read_bytes().decode('utf-8-sig')
    grid=list(csv.reader(StringIO(text,newline=''),delimiter='\t'if name.endswith('.tsv')else',',strict=True))
    with ZipFile(file.path())as z:
        assert z.testzip()is None
        members={'[Content_Types].xml','_rels/.rels','xl/_rels/workbook.xml.rels','xl/workbook.xml','xl/styles.xml','xl/worksheets/sheet1.xml'}
        assert set(z.namelist())==members
        docs={k:Xml.fromstring(z.read(k))for k in members}
    for doc in docs.values():
        assert not any(item.attrib.get('TargetMode')=='External'or item.tag.endswith(('}f','}hyperlink','}externalLink'))for item in doc.iter()),key
    sheet=docs['xl/worksheets/sheet1.xml']
    assert (sheet.find('.//{*}sheetView').get('rightToLeft')=='1')==ar
    assert not sheet.findall('.//*[@hidden="1"]')
    assert sheet.find('.//{*}pageSetup').get('fitToWidth')=='1'
    rows=sheet.findall('.//{*}sheetData/{*}row')
    assert len(rows)==len(grid),(key,len(rows),len(grid))
    actual={}
    for i,row in enumerate(grid):
        for j,value in enumerate(row):
            ref=chr(65+j)+str(i+1)
            cell=rows[i].find('./{*}c[@r="'+ref+'"]')
            if re.match(r"^'[\s\x00-\x1f]*[+=@＝＋＠－-]",value):value=value[1:]
            if cell is None:
                assert not value,(key,ref,value)
                continue
            if cell.get('t')=='inlineStr':
                result=cell.find('.//{*}t').text or ''
                assert result==value,(key,ref,value,result)
                if re.fullmatch(r'-?(?:0|[1-9]\d*)(?:\.\d+)?',value):
                    assert len(value.replace('.','').replace('-','').strip('0'))>15,(key,ref,'number expected',value)
            else:
                result=cell.find('{*}v').text
                if re.fullmatch(r'\d{4}-\d\d-\d\d',value):
                    assert (date.fromisoformat(value)-date(1899,12,30)).days==int(result),(key,ref)
                else:assert Decimal(value)==Decimal(result),(key,ref)
            actual[ref]=result
    if key=='dk-pilotcsv':
        assert [actual['D'+str(i)]for i in range(2,8)]==['+RFQ-17','@Phase','The "North", team','مرجع "أ", مرحلة ١','001237','MAR-01']
    if key=='bl-blank':
        assert list(grid[0])==['item','unit','qty','unit_price_SAR_exVAT']
        assert len(rows)==6 and all(len(r)==4 and not r[-1]for r in grid[2:])
        assert all(actual.get(k,'')==v for k,v in [('A2','reference'),('B2','MAR-01'),('A3','fees')])
    return sum(map(len,grid))

def run(browser,origin):
    for pref in ('/','/ar/'):
        ar=pref!='/'
        errors=[]
        c=browser.new_context(viewport={'width':320,'height':740},service_workers='block',accept_downloads=True,reduced_motion='reduce')
        def guard(r):
            if r.request.url.startswith(origin+'/')and r.request.method=='GET' and not r.request.post_data:return r.continue_()
            errors.append(r.request.method)
            r.abort()
        c.route('**/*',guard)
        p=c.new_page()
        p.on('pageerror',lambda e:errors.append(str(e)[:140]))
        p.set_default_timeout(7500)
        l=p.locator
        def accessible(button):
            # Open each ancestor disclosure through its summary.
            for node in button.locator('xpath=ancestor::details').all():
                if not node.evaluate('e=>e.open'):node.locator(':scope > summary').press('Enter')
            expect(button).to_be_visible()
            expect(button).to_be_enabled()
        def exercise(key):
            x=l('[data-sheet="'+key+'"]')
            if key.startswith('insights-'):l('#is-pick').select_option(x.evaluate("e=>e.closest('article').id"))
            if key.startswith('practice-'):
                frag=x.evaluate("e=>e.closest('.pr-guide').id")
                l('.pr-nav[href="#'+frag+'"]').click()
            if key=='bl-examplefile':l('#bl-load').click()
            if key=='bl-blank':
                l('#bl-single').click()
                l('#bl-ref').fill('MAR-01')
            if key=='vr-pair-save':
                accessible(l('#vr-pair-sample'))
                l('#vr-pair-sample').click()
            print('CHECK',pref,key,flush=True)
            accessible(x)
            raw=x.locator('xpath=preceding-sibling::button')
            assert raw.count()==1
            accessible(raw)
            for width,scale in ((1440,'100%'),(320,'200%'),(320,'100%')):
                p.set_viewport_size({'width':width,'height':740})
                p.evaluate('n=>document.documentElement.style.fontSize=n',scale)
                issues=x.evaluate("""async e=>{
                  await document.fonts.ready;
                  await new Promise(d=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(d))));
                  const rect=[e,e.previousElementSibling].map(x=>x.getBoundingClientRect());
                  return rect.map(r=>r.left>=-1&&r.right<=innerWidth+1&&r.width>=40&&r.height>=40?null:[r.x,r.y,r.width,r.height]).filter(Boolean);
                }""")
                assert not issues,(pref,key,width,scale,issues)
            with p.expect_download()as prior:raw.press('Enter')
            with p.expect_download()as new:x.press('Enter')
            n=inspect(new.value,prior.value,ar,key)
            if key=='bl-examplefile':l('#bl-dismiss').click()
            if key=='bl-blank':l('#bl-back').click()
            return n
        total=0
        counts=0
        for slug,configured in PAGES.items():
            p.goto(origin+pref+slug+'/')
            ids=configured.split()
            if slug=='workbench':
                ids=['st-'+k for k in l('#st-picker option').evaluate_all("a=>a.map(e=>e.value)")]
                assert len(ids)==16
            if slug=='assessment':
                expect(l('[data-sheet="pa-save"]')).to_be_disabled()
                l('#pa-a0').select_option('0')
            if slug=='desk':
                l('#dk-s0').select_option('3')
                expect(l('[data-sheet="dk-pilotcsv"]')).to_be_disabled()
                for i,v in enumerate(['+RFQ-17','@Phase','The "North", team','مرجع "أ", مرحلة ١','001237','MAR-01']):
                    l('#dk-s'+str(i)).select_option('3')
                    l('#dk-e'+str(i)).fill(v)
            if slug=='roadmap':l('#rm-example').click()
            if slug=='verify':
                accessible(l('#vr-check'))
                l('#vr-check').click()
            for key in ids:
                if slug=='workbench':l('#st-picker').select_option(key[3:])
                total+=exercise(key)
                counts+=1
                assert not errors,errors
        assert counts==53
        print('PASS',browser.browser_type.name,pref,counts,'format pairs',total,'cells and three layouts',flush=True)
        c.close()
    # A blocked optional script must leave CSV output working.
    c=browser.new_context(service_workers='block')
    p=c.new_page()
    c.route('**/*',lambda r:r.continue_()if r.request.method=='GET'and r.request.url.startswith(origin+'/')and '/v/excel-'not in r.request.url else r.abort())
    p.goto(origin+'/invoice/')
    expect(p.locator('[data-sheet="iv-csv"]')).to_be_disabled()
    with p.expect_download()as result:p.locator('#iv-csv').click()
    assert result.value.suggested_filename.endswith('.csv')
    c.close()
if __name__=='__main__':main(run)
