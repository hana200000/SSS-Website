"""Verify all service invitations, landing examples and inquiry topics with GETs on localhost."""
from check_journeys import main
from playwright.sync_api import expect
from resources import SERVICE_EXAMPLES

def run(browser,origin):
    for pref in ['/','/ar/']:
        errors=[]
        context=browser.new_context(reduced_motion='reduce',service_workers='block')
        def guard(r):
            if r.request.method=='GET' and r.request.url.startswith(origin+'/') and not r.request.post_data:
                return r.continue_()
            errors.append('unexpected request')
            r.abort()
        context.route('**/*',guard)
        page=context.new_page()
        page.on('pageerror',lambda e:errors.append(str(e)[:128]))
        page.set_default_timeout(9500)
        def go(u):
            page.goto(origin+u)
            page.evaluate('async()=>{await document.fonts.ready;await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))}')
        l=page.locator
        for key,dest in {'consulting':'renewal-memo/',**{k:v[0] for k,v in SERVICE_EXAMPLES.items()}}.items():
            path=pref+'services/'+key+'/'
            go(path)
            invite=l('main .review-actions a').first
            demo=l('main .review-actions a').last
            expect(l('main .review-actions a')).to_have_count(2)
            expect(invite).to_have_attribute('href',pref+'contact/?topic='+key)
            expect(demo).to_have_attribute('href',pref+dest)
            for w,h in [(1440,900),(844,390),(390,844),(320,568)]:
                page.set_viewport_size({'width':w,'height':h})
                issue=l('.review-actions a').evaluate_all("""async nodes=>{
                    await document.fonts.ready;
                    await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
                    return nodes.map(e=>{
                        const b=e.getBoundingClientRect();
                        return b.height>=44&&b.left>=-1&&b.right<=innerWidth+1&&
                           b.bottom<=innerHeight+1&&e.contains(document.elementFromPoint((b.left+b.right)/2,(b.top+b.bottom)/2))?null:[e.textContent,b.left,b.right,b.top,b.bottom];
                    }).filter(Boolean);
                }""")
                assert not issue,(path,w,issue)
            demo.press('Enter')
            expect(page).to_have_url(origin+pref+dest)
            target='#'+dest.split('#')[1]if '#'in dest else 'main h1'
            expect(l(target).first).to_be_visible()
            go(path)
            invite.press('Enter')
            expect(page).to_have_url(origin+pref+'contact/?topic='+key)
            expect(l('#subject')).to_have_value(key)
            assert not errors,errors
            print('PASS',pref,key,'four sizes, example and contact topic',flush=True)
        context.close()
if __name__=='__main__':main(run)
