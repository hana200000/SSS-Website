"""Pack and replenishment exercises in both languages. All test figures are synthetic."""
from check_journeys import main
from playwright.sync_api import expect
import csv, io, re

TRANS=str.maketrans('٠١٢٣٤٥٦٧٨٩٫٬−','0123456789.,-')

def run(browser,origin):
    for ar in (False,True):
        prefix='/ar/' if ar else '/'
        other='/' if ar else '/ar/'
        start=origin+prefix+'desk/'
        marker='594213.07'
        errors=[]
        def guard(route):
            req=route.request
            if req.method!='GET' or not req.url.startswith(origin+'/') or req.post_data or marker in req.url:
                errors.append((req.method,req.url[:94]));route.abort()
            else:route.continue_()
        for width in (320,768,1440):
            c=browser.new_context(reduced_motion='reduce',service_workers='block',viewport={'width':width,'height':820})
            c.route('**/*',guard)
            p=c.new_page()
            p.set_default_timeout(7500)
            p.on('pageerror',lambda e:errors.append(str(e)[:150]))
            l=p.locator
            def field(key):return l('#qt-'+key)
            def value(key):
                return field(key).text_content().translate(TRANS).replace(',','').strip().split()[0]
            def assert_fits():
                p.evaluate("""async()=>{await document.fonts.ready;for(let i=0;i<4;i++)await new Promise(requestAnimationFrame)}""")
                assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),width
                bad=p.evaluate("""()=>[...document.querySelectorAll('.qt[open] :is(input,label,legend,dt,dd,summary,p,h3,button,a)')].filter(e=>{
                  const r=e.getBoundingClientRect();
                  return !!r.height && (r.left< -1||r.right>innerWidth+1||
                    (!e.matches('input')&&e.scrollWidth>e.clientWidth+2));
                }).map(n=>[n.id,n.tagName,n.className,n.offsetWidth,n.scrollWidth])""")
                assert not bad,(ar,width,bad)
            def export(mode):
                with p.expect_download() as down:field(mode+'-csv').click()
                raw=down.value.path().read_bytes()
                assert raw.startswith(b'\xef\xbb\xbf')
                rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig'))))
                assert all(len(row)==2 for row in rows)
                assert all(not re.match('^[=+@]',val) for row in rows for val in row)
                return rows
            p.goto(start+'#packs')
            expect(field('need')).to_be_visible()
            assert [value(k) for k in ['countA','unitsA','extraA','totalA','countB','unitsB','extraB','totalB']]==['5','120','23','610','10','100','3','540']
            rows=export('packs')
            assert [r[1] for r in rows[9:18]]==['5','120','23','610.00','10','100','3','540.00','70.00'],rows
            assert_fits()
            field('sizeA').fill('٠')
            field('feeB').fill('')
            expect(field('packs-csv')).to_be_disabled()
            expect(field('packs-rows')).to_be_hidden()
            assert value('totalA')=='—'
            for k in ('sizeA','feeB'):
                expect(field(k)).to_have_attribute('aria-invalid','true')
                expect(field(k+'-err')).to_be_visible()
            field('sizeA').fill('٢٤')
            field('feeB').fill('٩٠')
            expect(field('packs-result')).to_contain_text('متساو' if ar else 'equal')
            field('feeB').fill('٩٠٫٠١')
            expect(field('packs-result')).to_contain_text('A')
            assert export('packs')[17][1]=='0.01'
            field('need').fill('1,000,000')
            field('sizeA').fill('1')
            field('priceA').fill('1000000')
            field('feeA').fill('۱۰۰۰۰۰۰')
            assert value('totalA')=='1000001000000'
            assert_fits()
            field('priceA').fill(marker)
            l('header .w-lang > summary').click();l('header a.language').click()
            expect(p).to_have_url(origin+other+'desk/#packs')
            expect(field('priceA')).to_have_value(marker)
            expect(field('need')).to_have_value('1,000,000')
            expect(field('packs-rows')).to_be_visible()
            assert marker not in p.evaluate('JSON.stringify([location.href,history.state,sessionStorage,localStorage])')
            l('footer a.language').click()
            expect(p).to_have_url(start+'#packs')
            p.once('dialog',lambda d:d.dismiss())
            field('packs-reset').click()
            expect(field('priceA')).to_have_value(marker)
            expect(field('need')).to_have_value('1,000,000')
            p.once('dialog',lambda d:d.accept())
            field('packs-reset').click()
            expect(field('need')).to_be_focused()
            assert value('totalA')=='610'
            p.goto(start+'#reorder')
            expect(field('daily')).to_be_visible()
            assert [value(k) for k in ('demand','threshold','position','margin')]==['87.5','108','105','-3']
            snap=export('reorder')
            assert [r[1] for r in snap[8:12]]==['87.50','108','105','-3'],snap
            signal=field('reorder-result').text_content()
            field('stock').fill('۸۳')
            assert signal==field('reorder-result').text_content() and value('margin')=='0'
            field('stock').fill('84')
            assert signal!=field('reorder-result').text_content() and value('margin')=='+1'
            field('backlog').fill('1,000,000')
            assert value('position')=='-999881'
            field('daily').fill('1.001')
            expect(field('reorder-csv')).to_be_disabled()
            expect(field('reorder-rows')).to_be_hidden()
            field('daily').fill('٠٫٠١')
            field('days').fill('2')
            assert value('threshold')=='21'
            p.evaluate("document.documentElement.style.fontSize='200%'")
            assert_fits()
            p.evaluate("document.documentElement.style.fontSize=''")
            l('header .w-lang > summary').click();l('header a.language').click()
            expect(p).to_have_url(origin+other+'desk/#reorder')
            expect(field('daily')).to_have_value('٠٫٠١')
            expect(field('reorder-rows')).to_be_visible()
            assert value('threshold')=='21'
            p.once('dialog',lambda d:d.dismiss())
            field('reorder-reset').click()
            expect(field('daily')).to_have_value('٠٫٠١')
            assert value('threshold')=='21'
            p.once('dialog',lambda d:d.accept())
            field('reorder-reset').click()
            assert value('threshold')=='108'
            # The language bridge intentionally remembers open disclosures.
            expect(l('#packs')).to_have_attribute('open','')
            l('#packs summary').click()
            expect(field('packs-rows')).to_be_hidden()
            if browser.browser_type.name=='chromium':
                p.emulate_media(media='print')
                expect(field('reorder-rows')).to_be_visible()
                expect(field('reorder-reset')).to_be_hidden()
                expect(l('#packs')).to_be_hidden()
            assert not errors,errors
            c.close()
            print('PASS',browser.browser_type.name,prefix,width,'packs, lead time, surplus, tie, negative stock, CSV, validation, zoom, language, privacy',flush=True)
        c=browser.new_context(java_script_enabled=False,service_workers='block',viewport={'width':320,'height':700})
        c.route('**/*',guard)
        p=c.new_page()
        p.goto(start)
        for mode in ('packs','reorder'):
            p.locator('#'+mode+' summary').click()
            expect(p.locator('#qt-'+mode+'-rows')).to_be_visible()
            expect(p.locator('#qt-'+mode+'-csv')).to_be_disabled()
            expect(p.locator('#'+mode+' input').first).to_be_disabled()
        c.close()
        print('PASS',browser.browser_type.name,prefix,'static examples',flush=True)


if __name__=='__main__':main(run)
