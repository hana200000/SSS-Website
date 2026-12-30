"""The print controls should isolate exactly one check, then restore the desk."""
from check_journeys import main
from playwright.sync_api import expect

def run(browser,origin):
    for prefix in ('/','/ar/'):
        errors=[]
        c=browser.new_context(service_workers='block',reduced_motion='reduce',viewport={'width':390,'height':824})
        c.route('**/*',lambda r:r.continue_() if r.request.method=='GET' and r.request.url.startswith(origin+'/') else r.abort())
        p=c.new_page()
        p.add_init_script("window.print=()=>window.calls=(window.calls||0)+1")
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.set_default_timeout(8000)
        p.goto(origin+prefix+'desk/')
        l=p.locator
        l('#reorder summary').click()
        l('#packs summary').click()
        l('#dk-e1').fill('FictionalEvidence612')
        buttons={
            'kpi':('dk-metricprint','dk-b'),
            'calculate':('dk-shareprint','dk-amounts'),
            'packs':('qt-packs-print','qt-need'),
            'reorder':('qt-reorder-print','qt-daily')
        }
        calls=0
        for i in range(2):
            if i:
                path=origin+('/' if prefix=='/ar/' else '/ar/')+'desk/'
                # Simulate an edit made before the other language's markup arrives.
                pending=[]
                p.route(path,lambda r:pending.append(r),times=1)
                with p.expect_request(path):l('header .w-lang > summary').click();l('header a.language').click()
                for _ in range(40):
                    if pending:break
                    p.wait_for_timeout(25)
                assert len(pending)==1
                l('#dk-b').fill('975310')
                pending[0].continue_()
                expect(p).to_have_url(path)
                expect(l('html')).to_have_attribute('lang','ar' if prefix=='/' else 'en')
                expect(l('#dk-b')).to_have_value('975310')
            for k,(button,input_id) in buttons.items():
                trigger=l('#'+button)
                field=l('#'+input_id)
                value=field.input_value()
                field.fill('')
                expect(trigger).to_be_disabled()
                field.fill(value)
                expect(trigger).to_be_enabled()
                trigger.click()
                calls+=1
                assert p.evaluate('window.calls')==calls
                expect(l('main')).to_have_attribute('data-dk-print',k)
                p.emulate_media(media='print')
                visible=p.evaluate("""()=>['kpi','calculate','packs','reorder','technology','buying','saudi'].filter(k=>document.getElementById(k).getBoundingClientRect().height>1)""")
                assert visible==[k],(k,visible)
                expect(l('#dk-e1')).to_be_hidden()
                expect(trigger).to_be_hidden()
                p.emulate_media(media='screen')
                p.evaluate("window.dispatchEvent(new Event('afterprint'))")
                assert l('main').get_attribute('data-dk-print') is None
                expect(l('#dk-e1')).to_have_value('FictionalEvidence612')
                expect(l('#packs input').first).to_be_visible()
                expect(l('#reorder input').first).to_be_visible()
        l('#dk-amounts').fill('100\n25\n26\n27\n28\n29\n30')
        expect(l('#dk-rank-note')).to_be_visible()
        draft=l('#dk-amounts').input_value()
        p.once('dialog',lambda d:d.dismiss())
        l('#dk-share-reset').click()
        expect(l('#dk-amounts')).to_have_value(draft)
        expect(l('#dk-rank-note')).to_be_visible()
        p.once('dialog',lambda d:d.accept())
        l('#dk-share-reset').click()
        expect(l('#dk-rank-note')).to_be_hidden()
        assert not errors,errors
        print('PASS',browser.browser_type.name,prefix,calls,'isolated print calls, invalid input, return, handoff and rank scope',flush=True)
        c.close()

if __name__=='__main__':main(run)
