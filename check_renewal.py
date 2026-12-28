"""Exercise the bilingual renewal exercise independently of the printable memo."""
from check_journeys import main,expect
from urllib.parse import unquote
import csv,io,re

def clean(text):
    return text.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩٬٫','0123456789,.')).replace(',','')

def run(browser,base):
    for prefix,paired in [('/','/ar/'),('/ar/','/')]:
        route='renewal-memo/'
        for w in (320,1440):
            problems=[];questions=[];accept=False;broken=False
            c=browser.new_context(viewport={'width':w,'height':830},reduced_motion='reduce',service_workers='block')
            def guard(r):
                req=r.request
                if broken and req.url==base+paired+route:return r.abort()
                if req.method=='GET' and req.url.startswith(base+'/') and not req.post_data and '2345678' not in unquote(req.url):
                    return r.continue_()
                problems.append('unexpected request')
                r.abort()
            def answer(d):
                questions.append(d.type)
                d.accept() if accept else d.dismiss()
            c.route('**/*',guard)
            c.add_init_script('window.print=()=>window.rehearsal=true')
            p=c.new_page()
            l=p.locator
            p.set_default_timeout(8300)
            p.on('pageerror',lambda err:problems.append(str(err)))
            p.on('dialog',answer)
            p.goto(base+prefix+route)
            rn=lambda k:l('#rn-'+k)
            def view():
                assert p.evaluate("""async()=>{
                  const r=document.documentElement;r.getBoundingClientRect();
                  await document.fonts.ready;for(let i=0;i<4;i++)await new Promise(requestAnimationFrame);
                  const items=[...document.querySelectorAll('#renewal :is(input,button,summary,dd,strong),.byline a')];
                  return r.scrollWidth<=r.clientWidth+1&&items.every(el=>{
                    const box=el.getBoundingClientRect();return !box.width||
                      box.left>=-1&&box.right<=r.clientWidth+1&&(!el.matches('button,summary,input')||box.height>=24)
                  })
                }"""),(prefix,w)
            def report():
                with p.expect_download() as d:rn('export').click()
                assert d.value.suggested_filename.endswith('.csv')
                data=d.value.path().read_bytes()
                assert data.startswith(b'\xef\xbb\xbf')
                rows=list(csv.reader(io.StringIO(data.decode('utf-8-sig'))))
                assert all(not re.search(r'^\s*[=@+\-]',s) for row in rows for s in row)
                return [s for row in rows for s in row]
            expect(rn('tools')).to_be_visible()
            with p.expect_download() as blank:l('a.rn-paper').click()
            assert blank.value.suggested_filename==('renewal-ar.pdf' if prefix=='/ar/' else 'renewal-en.pdf')
            assert blank.value.path().read_bytes().startswith(b'%PDF-')
            l('main a.rn-link').press('Enter')
            expect(p).to_have_url(base+prefix+route+'#renewal')
            assert '26' in clean(rn('clock-lead').inner_text())
            assert '30000' in clean(rn('cost-lead').inner_text())
            view()
            data=report()
            for item in ['2027-09-12','2027-09-26','2027-10-03','2028-01-01','60000.00','30000.00','1170000.00']:
                assert item in data,item
            rn('calendar').locator('summary').press('Enter')
            rn('switch').fill('٩٨')
            assert '25' in clean(rn('clock-lead').inner_text()) and '1' in clean(rn('clock-note').inner_text())
            rn('review').fill('-3')
            expect(rn('clock-steps')).to_be_hidden()
            expect(rn('cost-steps')).to_be_visible()
            assert '2027-09-26' not in report()
            l('[data-rn=clock]').press('Enter')
            expect(rn('review')).to_be_focused()
            rn('review').fill('1')
            rn('notice').fill('2028-03-01')
            rn('start').fill('2029-01-01')
            rn('delivery').fill('1')
            rn('planned').fill('')
            assert '2028-02-29' in report()
            rn('budget').locator('summary').click()
            rn('move').fill('٦٠٬٠٠٠٫٠٠')
            assert '0.00' in report()
            rn('move').fill('59999.99')
            assert '0.01' in report()
            rn('move').fill('999,99')
            expect(rn('cost-steps')).to_be_hidden()
            assert '1140000.00' not in report()
            rn('renew').fill('2345678.09')
            rn('move').fill('30000')
            view()
            assert '2345678.09' in report()
            if w==320:
                broken=True
                l('a.language:visible').first.click()
                expect(l('#lang-retry')).to_be_visible()
                expect(rn('renew')).to_have_value('2345678.09')
                broken=False
            l('a.language:visible').first.click()
            expect(p).to_have_url(base+paired+route+'#renewal')
            expect(rn('renew')).to_have_value('2345678.09')
            expect(rn('planned')).to_have_value('')
            assert '2028-02-29' in report()
            assert '2345678' not in p.evaluate('JSON.stringify([location.href,history.state,localStorage,sessionStorage])')
            view()
            l('[data-rn=cost]').click()
            expect(rn('cost-title')).to_be_focused()
            rn('sample').click()
            expect(rn('renew')).to_have_value('2345678.09')
            accept=True
            rn('empty').click()
            assert questions==['confirm','confirm']
            expect(rn('notice')).to_be_focused()
            expect(rn('export')).to_be_disabled()
            expect(rn('clock-steps')).to_be_hidden()
            expect(rn('cost-steps')).to_be_hidden()
            l('[data-rn=clock]').click()
            expect(rn('notice')).to_have_attribute('aria-invalid','true')
            expect(rn('notice')).to_be_focused()
            rn('sample').click()
            assert '30000' in clean(rn('cost-lead').inner_text()) and '26' in clean(rn('clock-lead').inner_text())
            l('main [data-print]').click()
            assert p.evaluate('window.rehearsal===true')
            p.emulate_media(media='print')
            expect(l('#renewal')).to_be_hidden()
            expect(l('article.memo .options')).to_be_visible()
            p.emulate_media(media='screen')
            if w==320:
                for k in ('budget','calendar'):rn(k).locator('summary').click()
                p.evaluate("document.documentElement.style.fontSize='200%'")
                view()
            assert not problems,problems
            c.close()
            print('PASS',browser.browser_type.name,prefix,w,'dates, price, partial export, language, clear, print, privacy',flush=True)
        for js in (True,False):
            c=browser.new_context(viewport={'width':320,'height':820},java_script_enabled=js,service_workers='block')
            def partial(r):
                if '/v/renewal-' in r.request.url and r.request.url.endswith('.js'):return r.abort()
                return guard(r)
            c.route('**/*',partial)
            p=c.new_page()
            p.goto(base+prefix+route)
            expect(p.locator('#rn-fallback')).to_be_visible()
            expect(p.locator('a.rn-paper')).to_be_visible()
            expect(p.locator('#rn-tools')).to_be_hidden()
            expect(p.locator('#rn-export')).to_be_disabled()
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
            c.close()
        print('PASS',prefix,'readable memo and calculation when the feature script is blocked or JS disabled',flush=True)

if __name__=='__main__':main(run)
