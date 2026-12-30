"""Verify line reconciliation without an ERP connection, account identifiers or submissions."""
from check_journeys import main
from playwright.sync_api import expect
from features.invoice import EXAMPLE
import csv, io, re

TRANS=str.maketrans('٠١٢٣٤٥٦٧٨٩٫٬−','0123456789.,-')
def run(browser,origin):
    for ar in [False, True]:
        prefix='/ar/' if ar else '/'
        peer='/' if ar else '/ar/'
        url=origin+prefix+'invoice/'
        marker='286313.42'
        errors=[]
        def guard(route):
            req=route.request
            if req.method!='GET' or not req.url.startswith(origin+'/') or req.post_data or marker in req.url:
                errors.append(('request',req.url[:96]));route.abort()
            else:route.continue_()
        for width in [320,1440]:
            accepted=True
            messages=[]
            c=browser.new_context(service_workers='block',reduced_motion='reduce',viewport={'width':width,'height':795},locale='ar-SA' if ar else 'en-GB')
            c.route('**/*',guard)
            c.add_init_script("Object.defineProperty(window,'print',{value:()=>window.printTest=(window.printTest||0)+1});")
            p=c.new_page()
            def on_dialog(d):
                messages.append(d.message)
                d.accept() if accepted else d.dismiss()
            p.on('dialog',on_dialog);p.on('pageerror',lambda e:errors.append(str(e)[:140]))
            p.set_default_timeout(8000)
            l=p.locator;e=lambda key:l('#iv-'+key)
            def text(k):return e(k).text_content().translate(TRANS)
            def num(k):
                x=text(k).replace(',','')
                return None if x=='—' else x.split()[0]
            def fits():
                # Allow the navigation ResizeObserver to respond to the zoom change.
                p.evaluate("""async()=>{await document.fonts.ready;
                  for(let k=0;k<4;k++)await new Promise(requestAnimationFrame)}""")
                assert p.evaluate("""()=>document.documentElement.scrollWidth<=innerWidth+1"""),(ar,width,'page overflow')
                bad=p.evaluate("""()=>[...document.querySelectorAll('.iv-field,.iv-list>div,.iv-lead,.iv-totals>div,.iv-totals>div dt,.iv-totals>div dd,#iv-review button,main input,main select,.iv-actions button,.iv-toolbar button')].filter(e=>{
                  if(!e.offsetHeight)return false;
                  const r=e.getBoundingClientRect();
                  return r.width<2||r.left< -1||r.right>innerWidth+1||(!e.matches('select,input')&&e.scrollWidth>e.clientWidth+2);
                }).map(n=>[n.id,n.className,n.offsetWidth,n.scrollWidth])""")
                assert not bad,(ar,width,bad)
            def read_csv():
                with p.expect_download() as result:e('csv').click()
                raw=result.value.path().read_bytes()
                assert raw.startswith(b'\xef\xbb\xbf')
                report=list(csv.reader(io.StringIO(raw.decode('utf-8-sig'))))
                assert all(len(row)==5 for row in report)
                assert not any(re.match(r'^\s*[-+@=]',cell)for row in report for cell in row)
                assert bool(re.search('[ء-ي]',report[0][0]))==(p.locator('html').get_attribute('lang')=='ar')
                return report
            def totals():
                return [num(k) for k in ('total','basis','net','acceptedNet','orderedLeft','receivedLeft','historical','matched','over','qtyGap','priceGap','mathGap','actual')]
            def fill(**changes):
                for k,v in changes.items():
                    if k=='duplicate':e(k).select_option(v)
                    else:e(k).fill(v)
            p.goto(url)
            initial=['3750','2880','+870','34','30','24','0','24','6','+720','+150','0','3750']
            expect(e('review')).to_be_visible()
            expect(e('details')).to_be_visible()
            expect(e('static')).to_be_hidden()
            assert totals()==initial,totals()
            expect(e('flags').locator('li')).to_have_count(2)
            fits()
            data=read_csv()
            assert [r[4] for r in data[17:23]]==['2880.00','720.00','150.00','0.00','3750.00','870.00'],data[17:23]
            e('print').click();assert p.evaluate('window.printTest')==1
            if browser.browser_type.name=='chromium':
                p.emulate_media(media='print')
                expect(e('review')).to_be_visible()
                expect(e('print-data')).to_be_visible()
                expect(e('print-data').locator('dd')).to_have_count(8)
                expect(e('demo')).to_be_hidden()
                p.emulate_media(media='screen')
            fill(returned='٣٧')
            expect(e('returned')).to_have_attribute('aria-invalid','true')
            expect(e('warning-returned')).to_be_visible()
            expect(e('review')).to_be_hidden()
            for k in ['print','csv']:expect(e(k)).to_be_disabled()
            assert num('basis') is None
            e('check').click();expect(e('returned')).to_be_focused()
            for k,v in [('ordered','0'),('accepted','0.1'),('rate','1.123'),('prior','\u200f٢'),('billed','001,230'),('stated','=4+4'),('agreed','1000001')]:
                fill(**{k:v})
                expect(e(k)).to_have_attribute('aria-invalid','true')
                expect(e('csv')).to_be_disabled()
                fill(**{k:EXAMPLE[k]})
            fill(returned='۲',stated='٣٬٧٥٠٫٠١')
            assert num('mathGap')=='+0.01' and num('net')=='+870.01'
            fill(returned='?',rate='١٢٠',stated='٣٦٠٠')
            assert num('net') is None and num('mathGap')=='0' and num('actual')=='3600'
            assert read_csv()[17][4] in ('Unknown','غير معلوم')
            fill(returned='2',rate='96',stated='2,880')
            assert num('net')=='0' and num('priceGap')=='-720'
            expect(e('flags').locator('li')).to_have_count(2)
            exported=read_csv()
            assert exported[19][3] in ('Subtract','نقص') and exported[19][4]=='720.00'
            fill(billed='24',rate='120')
            assert num('net')=='0' and num('over')=='0'
            ready=e('result').inner_text()
            fill(duplicate='possible')
            assert e('result').inner_text()!=ready
            expect(e('flags').locator('li')).to_have_count(1)
            fill(duplicate='unknown')
            assert e('result').inner_text()!=ready
            fill(prior='42',billed='3',stated='360')
            assert num('historical')=='8' and num('over')=='3' and num('matched')=='0'
            fill(prior='10',stated=marker)
            e('check').press('Enter');expect(e('review-title')).to_be_focused()
            assert not p.evaluate('v=>JSON.stringify([localStorage,sessionStorage,location.href,history.state]).includes(v)',marker)
            l('header .w-lang > summary').click();l('header a.language').click()
            expect(p).to_have_url(origin+peer+'invoice/')
            expect(e('stated')).to_have_value(marker)
            expect(e('duplicate')).to_have_value('unknown')
            assert num('net')=='+285953.42'
            assert read_csv()[9][4]==marker
            accepted=False
            e('demo').click()
            expect(e('stated')).to_have_value(marker)
            assert len(messages)==1
            accepted=True
            e('clear').click();expect(e('ordered')).to_be_focused()
            assert all(e(k).input_value()==''for k in EXAMPLE if k!='duplicate')
            expect(e('duplicate')).to_have_value('unknown')
            expect(e('review')).to_be_hidden()
            expect(e('csv')).to_be_disabled()
            e('check').click();expect(e('ordered')).to_be_focused()
            fill(ordered='1000000',accepted='1000000',returned='0',prior='0',billed='1000000',
                 rate='1000000',agreed='1000000',stated='1000000000000',duplicate='checked')
            assert num('basis')=='1000000000000'
            fits()
            if width==320:
                p.evaluate("document.documentElement.style.fontSize='200%'")
                fits()
            e('demo').click()
            assert totals()==initial
            e('new').click();expect(e('ordered')).to_be_focused()
            assert e('stated').input_value()==''
            assert not errors,errors
            c.close()
            print('PASS',browser.browser_type.name,prefix,width,'quantities, limits, offsets, Arabic decimals, duplicate status, partial figures, CSV, print, handoff and privacy',flush=True)
        for mode in ['denied','disabled','slow']:
            c=browser.new_context(java_script_enabled=mode!='disabled',service_workers='block',viewport={'width':320,'height':750})
            c.route('**/*',guard)
            pending=[]
            if mode=='denied':c.route('**/assets/v/sp-*.js',lambda r:r.abort())
            if mode=='slow':c.route('**/assets/v/sp-*.js',lambda r:pending.append(r))
            p=c.new_page()
            p.goto(url,wait_until='commit' if mode=='slow' else 'load')
            l=p.locator
            expect(e('static')).to_be_visible()
            expect(e('csv')).to_be_disabled()
            # The #iv-review anchor wraps both the manual fallback and the live result.
            # When scripts cannot run, expose only the hand calculation inside that anchor.
            expect(e('review')).to_be_visible()
            expect(e('review').locator('#iv-static')).to_be_visible()
            expect(e('details')).to_have_count(1)
            expect(e('details')).to_be_hidden()
            expect(e('review-title')).to_be_hidden()
            expect(e('print')).to_be_disabled()
            assert totals()[:3]==['3750','2880','+870']
            expect(e('static').locator('a')).to_have_attribute('href',prefix+'audit/#check-B19')
            if mode=='slow':
                assert len(pending)==1
                pending[0].continue_();p.wait_for_load_state('load')
                expect(e('review')).to_be_visible();expect(e('csv')).to_be_enabled()
                expect(e('details')).to_be_visible();expect(e('review-title')).to_be_visible()
                expect(e('static')).to_be_hidden();expect(e('print')).to_be_enabled()
                assert totals()[:3]==['3750','2880','+870']
            c.close()
        print('PASS',browser.browser_type.name,prefix,'blocked, disabled and delayed activation',flush=True)
if __name__=='__main__':main(run)
