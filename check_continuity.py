"""Test the actual bilingual supply guide worksheets and their static fallbacks."""
from check_journeys import main,expect
from urllib.parse import urlsplit
import re

TABLE=str.maketrans('٠١٢٣٤٥٦٧٨٩٬٫','0123456789,.')
ROUTES=('guides/continuity/','guides/supply-risk/')


def audit(browser,host):
    engine=browser.browser_type.name
    for prefix in ('/','/ar/'):
        ar=prefix=='/ar/'
        for route in ROUTES:
            transit=route==ROUTES[0]
            ctx=browser.new_context(service_workers='block',reduced_motion='reduce',has_touch=True,
                                    locale='ar-SA' if ar else 'en-US')
            unexpected=[]
            def scope(r):
                if r.request.url.startswith(host+'/') and r.request.method=='GET' and '987993' not in r.request.url:
                    r.continue_()
                else:
                    unexpected.append(urlsplit(r.request.url).path)
                    r.abort()
            ctx.route('**/*',scope)
            p=ctx.new_page()
            p.set_default_timeout(10000)
            p.on('pageerror',lambda e:unexpected.append(str(e)))
            p.add_init_script("""window.prints=[];window.print=()=>{
                const doc=document.getElementById('cp-paper');
                prints.push(doc?[doc.lang,doc.dir,doc.textContent]:[]);
                window.dispatchEvent(new Event('afterprint'));
            }""")
            l=p.locator
            at=lambda k:l('#cp-'+k)
            panel=l('#supply-check')
            def check(key,expected):
                a=panel.locator('[data-cp-out="'+key+'"]')
                expect(a).to_be_visible()
                actual=re.sub(r'[^0-9./]','',a.inner_text().translate(TABLE).replace(' of ','/').replace(' من أصل ','/'))
                assert actual==str(expected),(engine,prefix,route,key,expected,actual)
            def snapshot():
                return p.evaluate('JSON.stringify([localStorage,sessionStorage,location.href])')
            def intact():
                failures=p.evaluate("""async()=>{
                  await document.fonts.ready;
                  await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
                  const a=[...document.querySelectorAll('#supply-check :is(p,label,dd,dt,h2,h3,button),.byline a')]
                    .filter(n=>n.clientWidth&&n.scrollWidth>n.clientWidth+3).map(n=>n.id||n.textContent);
                  if(document.documentElement.scrollWidth>innerWidth+1)a.push('horizontal');
                  return a;
                }""")
                assert not failures,(engine,prefix,route,wh,failures)
            for w,h,scale in [(320,640,100),(390,844,100),(844,390,100),(1280,820,100),(320,720,200)]:
                wh=(w,h,scale)
                p.set_viewport_size({'width':w,'height':h})
                p.goto(host+prefix+route)
                p.evaluate("v=>document.documentElement.style.fontSize=v+'%'",scale)
                expect(at('work')).to_be_visible()
                expect(at('fallback')).to_be_hidden()
                l('.cp-jump').tap()
                expect(p).to_have_url(host+prefix+route+'#supply-check')
                expect(panel).to_have_attribute('lang','ar'if ar else'en')
                for field in panel.locator('input').all():
                    expect(field).to_have_accessible_name(re.compile('.+'))
                if w<=844:
                    expect(at('quick')).to_be_visible()
                    if scale==100:
                        expect(at('quick')).to_be_in_viewport(ratio=1)
                    quick=at('glance').inner_text().translate(TABLE).replace(',','')
                    assert ('240' in quick and '4800.00' in quick) if transit else ('150' in quick and '15' in quick)
                    at('quick').tap()
                    expect(at('summary')).to_be_focused()
                initial=snapshot()
                first_field='stock'if transit else 'a'
                check('total',560 if transit else 350)
                check('lost',240 if transit else 150)
                intact()
                if transit:
                    check('move',240);check('partial','4800.00');check('all','12000.00')
                    check('extra','7200.00');check('first',9);check('residual',0)
                    at('fast').fill('۱۰')
                    check('move',160);check('early',80);check('residual',80)
                    at('order').fill('١٠٠')
                    at('fixed').fill('٠٫٠١')
                    check('move',100);check('late',60);check('residual',140);check('partial','2000.01')
                    at('fast').fill('١٤')
                    check('move',0);check('partial','0.00');check('residual',240)
                    at('fast').fill('٠');at('order').fill('240');at('stock').fill('560')
                    check('move',0);check('partial','0.00')
                    at('premium').fill('0.009')
                    expect(at('premium')).to_have_attribute('aria-invalid','true')
                    expect(at('print')).to_be_disabled()
                    expect(panel.locator('[data-cp-out]')).to_have_count(0)
                    at('premium').fill('20.00')
                    at('stock').fill('320')
                    check('partial','4800.01')
                else:
                    check('onlyA','120/350');check('onlyB','80/350');check('both','200/350')
                    check('neither','0/350');check('full',20)
                    at('shared').fill('٨١')
                    expect(at('print')).to_be_disabled()
                    expect(at('shared')).to_have_attribute('aria-invalid','true')
                    expect(panel.locator('[data-cp-out]')).to_have_count(0)
                    at('shared').fill('٨٠')
                    check('hidden',80);check('lost',230);check('both','120/350')
                    at('shared').fill('١');check('stock',199);check('lost',151)
                at('daily').fill('٠')
                expect(at('glance').locator('bdi')).to_have_count(0)
                at('quick'if at('quick').is_visible()else'review').press('Enter')
                expect(at('daily')).to_be_focused()
                expect(at('error-daily')).to_be_visible()
                expect(at('print')).to_be_disabled()
                intact()
                at('daily').fill('٩٨٧٩٩٣')
                at('review').press('Enter')
                expect(at('summary')).to_be_focused()
                check('total',987993*(14 if transit else 35))
                assert '٩٨٧٩٩٣' not in snapshot()and '987993'not in snapshot()
                at('edit').press('Enter')
                expect(at(first_field)).to_be_focused()
                at('switch').press('Enter')
                expect(panel).to_have_attribute('lang','en'if ar else'ar')
                expect(panel).to_have_attribute('dir','ltr'if ar else'rtl')
                expect(at('daily')).to_have_value('٩٨٧٩٩٣')
                check('total',987993*(14 if transit else 35))
                intact()
                at('print').press('Enter')
                a=p.evaluate('prints')
                assert len(a)==1 and a[0][0]==('en' if ar else'ar') and '987993'in a[0][2].translate(TABLE).replace(',','')
                assert not p.evaluate("document.body.classList.contains('cp-printing')")
                at('switch').press('Enter')
                expect(panel).to_have_attribute('lang','ar'if ar else'en')
                p.once('dialog',lambda d:d.dismiss())
                at('reset').click()
                expect(at('daily')).to_have_value('٩٨٧٩٩٣')
                p.once('dialog',lambda d:d.accept())
                at('reset').click()
                check('lost',240 if transit else 150)
                expect(at(first_field)).to_be_focused()
                l('.byline button[data-print]').click()
                assert p.evaluate('prints.at(-1).length')==0
                assert initial==snapshot(),(engine,prefix,route,wh,'changed URL or storage')
                assert not unexpected,unexpected
                print('PASS',engine,prefix+route,wh,'timing, changes, two print paths, switch, focus and privacy',flush=True)
            ctx.close()
            for active in (False,True):
                page=browser.new_page(java_script_enabled=active,service_workers='block',viewport={'width':320,'height':600})
                def block(r):
                    if r.request.url.startswith(host+'/')and r.request.method=='GET'and '/continuity-'not in r.request.url:
                        r.continue_()
                    else:r.abort()
                page.route('**/*',block)
                page.goto(host+prefix+route+'#supply-check')
                expect(page.locator('#cp-work')).to_be_hidden()
                expect(page.locator('#cp-fallback')).to_be_visible()
                expect(page.locator('article aside.practical')).to_be_visible()
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                page.close()
            print('PASS',engine,prefix+route,'with unavailable or disabled scripts',flush=True)


if __name__=='__main__':
    main(audit)
