"""Method choice, visible breadcrumbs and topic-only internal handoffs."""
from check_journeys import main
from playwright.sync_api import expect
from pathways import FAMILIES, HANDOFF
from urllib.parse import urlsplit
import json

def pathways(browser,origin):
    for prefix in ('/','/ar/'):
        errors=[];sentinel='Private46211'
        for js in (True,False):
            c=browser.new_context(reduced_motion='reduce',java_script_enabled=js,service_workers='block')
            def route(r):
                if r.request.method!='GET' or not r.request.url.startswith(origin+'/') or sentinel in r.request.url:
                    errors.append(('request',urlsplit(r.request.url).path))
                    return r.abort()
                return r.continue_()
            c.route('**/*',route)
            p=c.new_page()
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.set_default_timeout(5500)
            l=p.locator
            for _,__,group in FAMILIES:
                for slug,*rest in group:
                    url=origin+prefix+slug+'/'
                    p.set_viewport_size({'width':390,'height':844})
                    p.goto(url)
                    links=l('.sf-alternatives a').evaluate_all("e=>e.map(a=>a.getAttribute('href'))")
                    if slug!='templates':assert links==[prefix+x[0]+'/' for x in group if x[0]!=slug]
                    data=json.loads(l('script[type="application/ld+json"]').text_content())['@graph']
                    crumbs=[x for x in data if x.get('@type')=='BreadcrumbList']
                    assert len(crumbs)==1
                    assert [v['item'] for v in crumbs[0]['itemListElement']]==['https://ss-sphere.com'+prefix+path for path in ('','toolkit/',slug+'/')]
                    assert crumbs[0]['itemListElement'][-1]['name']==l('main h1').inner_text().strip()
                    if slug=='templates':
                        # All three siblings are now direct links, available without JavaScript.
                        expected={prefix+x[0]+'/' for x in group if x[0]!=slug}
                        direct=l('main .rs-links a, main .sx-direct a')
                        assert expected=={prefix+s+'/' for s in ('brief','workbooks','playbooks')}
                        assert expected<=set(direct.evaluate_all("els=>els.map(a=>a.getAttribute('href'))"))
                        for w,z in ([(390,100),(320,200),(768,200),(1280,100)] if js else [(390,None)]):
                            p.set_viewport_size({'width':w,'height':844})
                            if z:p.evaluate("z=>document.documentElement.style.fontSize=z+'%'",z)
                            p.evaluate('document.fonts.ready')
                            for to in sorted(expected):
                                el=l('main .rs-links a[href="'+to+'"],main .sx-direct a[href="'+to+'"]').first
                                expect(el).to_be_visible()
                                assert el.evaluate("a=>{const r=a.getBoundingClientRect();return r.width>=24&&r.height>=24&&r.x>=-1&&r.right<=innerWidth+1}"),(to,w,z)
                        if js:
                            el=l('main .rs-links a[href="'+prefix+'contact/?topic=advisory"]')
                            disclosure=el.locator('xpath=ancestor::details[1]')
                            if disclosure.count() and not el.is_visible():disclosure.locator(':scope > summary').press('Enter')
                            el.press('Enter')
                            expect(l('#subject')).to_have_value('consulting')
                            for k in ['message','fullname','email']:expect(l('#'+k)).to_have_value('')
                        print('checked',prefix+slug,'direct templates and guidance',flush=True)
                        continue
                    button=l('nav.sf-methods summary')
                    button.press('Enter')
                    expect(l('.sf-alternatives a').first).to_be_visible()
                    for w,z in ([(390,100),(320,200),(768,200),(1280,100)] if js else [(390,None)]):
                        p.set_viewport_size({'width':w,'height':844})
                        if z:
                            p.evaluate("""async z=>{
                               document.documentElement.style.fontSize=z+'%';
                               await document.fonts.ready;
                               await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
                            }""",z)
                        defects=p.evaluate("""()=>{
                         const nav=document.querySelector('.sf-methods');
                         const summary=nav.querySelector('summary').getBoundingClientRect();
                         const issues=[];
                         for(const x of nav.querySelectorAll('a,summary,[aria-current=page]')){
                           const r=x.getBoundingClientRect();
                           if(!r.height||r.left< -1||r.right>document.documentElement.clientWidth+1)issues.push(['edge',x.tagName,Math.round(r.right)]);
                           if(x.tagName==='A'&&Math.min(summary.bottom,r.bottom)-Math.max(summary.top,r.top)>1&&Math.min(summary.right,r.right)-Math.max(summary.left,r.left)>2)issues.push(['overlap',x.textContent.slice(0,24)]);
                         }
                         return issues;
                        }""")
                        if defects:errors.append((slug,w,z,defects))
                    button.press('Enter')
                    expect(l('.sf-alternatives a').first).to_be_hidden()
                    if js and slug in HANDOFF:
                        if slug=='allocation':l('#al-units').fill('46211') if l('#al-units').count() else l('#al-price0').fill('46211')
                        if slug=='workbench':l('#st-base').fill('46211')
                        if slug=='roadmap':l('#rm-owner').fill(sentinel)
                        a=l('.sf-next-task a').last
                        topic=HANDOFF[slug][-1]
                        expect(a).to_have_attribute('href',prefix+'contact/?topic='+topic)
                        a.click()
                        expect(p).to_have_url(origin+prefix+'contact/?topic='+topic)
                        expect(l('#subject')).to_have_value(topic)
                        for k in ['message','fullname','email']:expect(l('#'+k)).to_have_value('')
                    print('checked',prefix+slug,'JS' if js else 'static',flush=True)
            c.close()
            assert not errors,errors
            n=sum(len(group)for _,_,group in FAMILIES)
            print('PASS',prefix,f'{n} method menus, {n} breadcrumb paths', f'{len(HANDOFF)} topic handoffs' if js else 'no-script fallback',flush=True)
if __name__=='__main__':main(pathways)
