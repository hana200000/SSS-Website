"""A matching spend total cannot establish the meaning of a column."""
from check_journeys import main,expect
from urllib.parse import unquote
from pathlib import Path
import os

EN='REF\tSUPPLIER\tGROUP\tCATEGORY\tCOVER\tSAR'
AR='رمز الصف\tالمورّد\tالمجموعة الأم\tالفئة\tالتغطية\tالمبلغ بالريال'
DATA=['R1\tKZ8\tNORTH\tPACK\tC\t400','R2\tB\tNORTH\tPACK\tU\t300','R3\tD\tSOUTH\tOPS\tO\t300']
TRANS=str.maketrans('٠١٢٣٤٥٦٧٨٩٫٬٪','0123456789.,%')
def swapped(header=''):
    source=([header] if header else [])+DATA
    return '\r\n'.join('\t'.join(r.split('\t')[k]for k in [0,3,2,1,4,5])for r in source)
def run(browser,base):
    engine=browser.browser_type.name
    for prefix in ['/','/ar/']:
        for w,h in [(320,728),(1280,800)]:
            ctx=browser.new_context(viewport={'width':w,'height':h},service_workers='block',reduced_motion='reduce',locale='ar-SA'if prefix=='/ar/'else'en-GB')
            errors=[];dialogs=[];accept=True
            def guard(r):
                req=r.request
                if req.method!='GET'or not req.url.startswith(base+'/')or req.post_data or 'KZ8'in unquote(req.url)or any('KZ8'in v for v in req.headers.values()):
                    errors.append('request');r.abort()
                else:r.continue_()
            ctx.route('**/*',guard)
            p=ctx.new_page();p.set_default_timeout(12500)
            p.on('pageerror',lambda x:errors.append(str(x)))
            def reply(d):
                dialogs.append(d.message)
                d.accept()if accept else d.dismiss()
            p.on('dialog',reply)
            l=p.locator
            e=lambda k:l('#sa-'+k)
            hit=lambda k:e(k).press('Enter')
            def open_edit():
                if not e('edit').evaluate('e=>e.open'):e('edit').locator(':scope>summary').press('Enter')
            def upload(s):
                open_edit()
                with p.expect_file_chooser()as chosen:hit('file-btn')
                chosen.value.set_files({'name':'example.tsv','mimeType':'text/tab-separated-values','buffer':s.encode('utf-8-sig')})
            def clean():
                assert p.evaluate("!JSON.stringify([location.href,history.state,localStorage,sessionStorage,document.cookie,Array.from(document.links,a=>a.href)]).includes('KZ8')")
                assert not errors,errors
            def fit():
                assert p.evaluate("""()=>document.documentElement.scrollWidth<=innerWidth+1 &&
                [...document.querySelectorAll('#sa-mapping,#sa-mapping *')].every(n=>{
                 const r=n.getBoundingClientRect();
                 return !r.height || (r.left>=-1 && r.right<=innerWidth+1 && (!n.clientWidth || n.scrollWidth<=n.clientWidth+2));
                })"""),(engine,prefix,w)
            def enlarged():
                p.evaluate("document.documentElement.style.fontSize='200%'")
                p.wait_for_timeout(185)
                fit()
                p.evaluate("document.documentElement.style.fontSize=''")
                p.wait_for_timeout(150)
            def capture(key):
                p.wait_for_timeout(135)
                position=e('map-title').evaluate("""n=>{
                  const a=n.getBoundingClientRect(),b=document.querySelector('header').getBoundingClientRect();
                  return [a.top,a.bottom,Math.max(0,b.bottom),innerHeight];
                }""")
                assert position[0]>=position[2]-2 and position[1]<=position[3],position
                if not os.environ.get('SS_COLUMN_QA'):return
                dest=Path(os.environ['SS_COLUMN_QA'])
                dest.mkdir(exist_ok=True,parents=True)
                p.screenshot(path=dest/f"{key}-{engine}-{'ar'if prefix=='/ar/'else'en'}-{w}.png")
                if engine=='chromium'and os.environ.get('SS_AXE'):
                    import json
                    p.evaluate(Path(os.environ['SS_AXE']).read_text(encoding='utf8'))
                    issues=p.evaluate("""async()=>{const r=await axe.run(document.querySelector('#sa-mapping'),{runOnly:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']});return r.violations.map(v=>v.id)}""")
                    assert not issues,issues
            def results():
                expect(e('report')).to_be_visible()
                assert e('source').input_value().splitlines()[0]==EN
                assert [t.split('\t')[1]for t in e('source').input_value().splitlines()[1:]]==['KZ8','B','D']
                assert '1000' in e('eligible').inner_text().translate(TRANS).replace(',','')
                e('combine').check()
                assert '70%'in l('.sa-rank strong').first.inner_text().translate(TRANS)
                e('combine').uncheck()
                assert '40%'in l('.sa-rank strong').first.inner_text().translate(TRANS)
                clean()
            p.goto(base+prefix+'spend/')
            expect(e('report')).to_be_visible()
            previous=e('source').input_value()
            upload(swapped(AR))
            expect(e('map-title')).to_be_focused()
            expect(e('map-fields').locator('select')).to_have_count(0)
            expect(e('examples-1')).to_contain_text('KZ8')
            expect(e('examples-3')).to_contain_text('PACK')
            assert e('source').input_value()==previous
            fit();clean();capture('headers');enlarged()
            hit('map-cancel')
            expect(e('file-btn')).to_be_focused()
            assert not e('map-fields').text_content()and e('source').input_value()==previous
            upload(swapped(EN))
            expect(e('map-title')).to_be_focused()
            hit('map-apply')
            results()
            open_edit()
            e('source').fill(swapped())
            hit('run')
            expect(e('report')).to_be_hidden()
            expect(e('map-title')).to_be_focused()
            expect(e('examples-1')).to_contain_text('PACK')
            fit();capture('assign');enlarged()
            e('column-1').select_option(index=3)
            expect(e('map-apply')).to_be_disabled()
            expect(e('column-3')).to_have_attribute('aria-invalid','true')
            e('column-3').select_option(index=1)
            expect(e('examples-1')).to_contain_text('KZ8')
            expect(e('examples-3')).to_contain_text('PACK')
            expect(e('map-apply')).to_be_enabled()
            fit();hit('map-apply')
            results()
            with p.expect_download()as file:e('rows').click()
            body=file.value.path().read_bytes().decode('utf-8-sig')
            assert 'R1,KZ8,NORTH,PACK,C,400'in body.replace('"','')
            saved=e('source').input_value()
            # File confirmation is separate from accepting the proposed order.
            accept=False
            upload(swapped().replace('400','900'))
            expect(e('map-title')).to_be_focused()
            hit('map-apply')
            assert dialogs and saved==e('source').input_value()
            hit('map-cancel')
            assert saved==e('source').input_value()
            # A later edit invalidates both a staged preview and an unfinished read.
            upload(swapped(AR))
            expect(e('map-title')).to_be_focused()
            e('source').fill(swapped())
            expect(e('mapping')).to_be_hidden()
            assert not e('map-fields').text_content()
            hit('add')
            expect(e('mapping')).to_be_visible()
            expect(e('dialog')).to_be_hidden()
            hit('map-cancel')
            expect(e('source')).to_be_focused()
            p.evaluate("""()=>{const read=File.prototype.arrayBuffer;
              File.prototype.arrayBuffer=function(){return new Promise(resolve=>{window.releaseRead=()=>{File.prototype.arrayBuffer=read;resolve(read.call(this))}})} }""")
            upload(swapped(AR))
            expect(e('source')).not_to_be_empty()
            for _ in range(50):
                if p.evaluate("typeof window.releaseRead==='function'"):break
                p.wait_for_timeout(50)
            current=EN+'\nZZ\tS\t-\tX\tC\t50'
            e('source').fill(current)
            p.evaluate('window.releaseRead()')
            p.wait_for_timeout(300)
            expect(e('mapping')).to_be_hidden()
            expect(e('source')).to_have_value(current)
            hit('run')
            expect(e('report')).to_be_visible()
            open_edit()
            e('source').fill(swapped(AR))
            hit('run')
            expect(e('mapping')).to_be_visible()
            clean()
            l('header .w-lang > summary').click();l('header a.language').first.click()
            expect(p).to_have_url(base+('/' if prefix=='/ar/'else'/ar/')+'spend/')
            expect(l('html')).to_have_attribute('lang','en'if prefix=='/ar/'else'ar')
            expect(e('report')).to_be_hidden()
            expect(e('mapping')).to_be_visible()
            expect(e('examples-1')).to_contain_text('KZ8')
            assert e('source').input_value().splitlines()==swapped(AR).splitlines()
            hit('run')
            expect(e('map-title')).to_be_focused()
            expect(e('map-apply')).to_be_enabled()
            hit('map-apply')
            if not e('report').is_visible():
                print('Post-switch state',engine,p.url,dialogs,errors,e('map-status').text_content(),e('source').input_value()[:190],p.evaluate('document.activeElement.id'),flush=True)
            results()
            open_edit()
            e('source').fill(swapped())
            hit('run')
            e('column-1').select_option(index=3)
            expect(e('map-apply')).to_be_disabled()
            l('header .w-lang > summary').click();l('header a.language').first.click()
            expect(p).to_have_url(base+prefix+'spend/')
            expect(e('mapping')).to_be_visible()
            expect(e('column-1')).to_have_value('4')
            expect(e('column-3')).to_have_value('4')
            expect(e('map-apply')).to_be_disabled()
            expect(e('report')).to_be_hidden()
            e('column-3').select_option(index=1)
            expect(e('map-apply')).to_be_enabled()
            hit('map-apply')
            results()
            previous=e('source').input_value()
            upload(swapped().replace('400','89684.12'))
            expect(e('mapping')).to_be_visible()
            l('header .w-lang > summary').click();l('header a.language').first.click()
            expect(p).to_have_url(base+('/' if prefix=='/ar/'else'/ar/')+'spend/')
            expect(e('mapping')).to_be_hidden()
            expect(e('file-msg')).not_to_be_empty()
            expect(e('source')).to_have_value(previous)
            assert '89684'not in l('main').text_content()
            clean()
            ctx.close()
            print('PASS',engine,prefix,w,'40% supplier vs 70% group, Arabic and English headings, duplicate selection, stale input, download and language review',flush=True)
if __name__=='__main__':main(run)
