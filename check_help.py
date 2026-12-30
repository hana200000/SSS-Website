"""Verify help, alternative formats and the reporting route without sending anything."""
from check_journeys import main
from playwright.sync_api import expect

def run(b,origin):
    for pref in ['/','/ar/']:
        rtl=pref=='/ar/'
        name='عبدالمجيد آل شريم' if rtl else 'Abdulmajeed Al Sheraim'
        other='/' if rtl else '/ar/'
        for w,js in [(320,True),(1440,True),(320,False)]:
            errors=[]
            c=b.new_context(viewport={'width':w,'height':700},service_workers='block',reduced_motion='reduce',java_script_enabled=js)
            def guard(r):
                if not r.request.url.startswith(origin+'/') or r.request.method!='GET':
                    errors.append((r.request.method,r.request.url[:75]))
                    return r.abort()
                return r.continue_()
            c.route('**/*',guard)
            p=c.new_page()
            p.set_default_timeout(7500)
            p.on('pageerror',lambda err:errors.append(str(err)[:150]))
            l=p.locator
            p.goto(origin+pref+'accessibility/')
            expect(l('#report')).to_be_visible()
            expect(l('main')).to_contain_text('WCAG 2.2')
            for route in ('cases/','calculators/'):
                expect(l('main a[href="'+pref+route+'"]')).to_be_visible()
            report=l('main a[href="'+pref+'contact/?topic=privacy"]')
            expect(report).to_be_visible()
            report.press('Enter')
            expect(l('main h1+p')).to_contain_text(name)
            expect(l('main aside a[href^="mailto:"]')).to_be_visible()
            expect(l('main aside a[href="'+pref+'about/"]')).to_be_visible()
            if js:
                expect(l('#subject')).to_have_value('privacy')
                expect(l('#brief')).to_contain_text('صفحة' if rtl else 'page')
                initial=l('#brief').inner_text()
                l('#message').fill('PrivateBarrier4701')
                l('header .w-lang > summary').click();l('header .language').click()
                expect(l('html')).to_have_attribute('lang','en' if rtl else 'ar')
                expect(l('#subject')).to_have_value('privacy')
                expect(l('#message')).to_have_value('PrivateBarrier4701')
                assert initial!=l('#brief').inner_text()
                assert p.evaluate("""()=>!JSON.stringify([localStorage,sessionStorage,location.href,history.state]).includes('PrivateBarrier4701')""")
                p.goto(origin+pref+'contact/?topic=other')
                tips=set()
                for opt in l('#subject option').all():
                    l('#subject').select_option(opt.get_attribute('value'))
                    tips.add(l('#brief').inner_text())
                assert len(tips)==l('#subject option').count()==13 and '' not in tips,tips
                assert {o.get_attribute('value') for o in l('#subject option').all()}==set(
                    'consulting training leadership recruitment speaking volunteering philanthropy entrepreneurship partnerships publications privacy other'.split())|{''}
                p.goto(origin+pref+'contact/?topic=advisory')
                expect(l('#subject')).to_have_value('consulting')
                expect(l('#message')).to_have_value('')
                l('#subject').select_option('privacy')
                assert l('#brief').inner_text()==initial
                assert l('#message').input_value()==''
            else:expect(l('#send-inquiry')).not_to_be_enabled()
            l('main aside a[href="'+pref+'about/"]').click()
            expect(l('main h1')).to_have_text(name)
            assert not errors,errors
            c.close()
            print('PASS',b.browser_type.name,pref,w,'JS' if js else 'no JS','named contact and reporting route',flush=True)
if __name__=='__main__':main(run)
