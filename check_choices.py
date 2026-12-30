"""Long native selections should remain legible and operable when a line wraps."""
from check_journeys import main
from playwright.sync_api import expect

FIELDS={'hub':['#guide-role','#guide-task'],'careers':['#cr-reference'],'ai':['#ai-job','#ai-tool'],'desk':['#dk-picker'],
        'roadmap':['#rm-area','#rm-role'],'playbooks':['[data-pb-filter]'],'value':['#sv13-choice']}

def run(browser,origin):
    for prefix in ('/','/ar/'):
        errors=[]
        c=browser.new_context(service_workers='block',viewport={'width':320,'height':740},reduced_motion='reduce')
        def guard(r):
            if not r.request.url.startswith(origin+'/') or r.request.method!='GET':
                errors.append(r.request.method)
                return r.abort()
            return r.continue_()
        c.route('**/*',guard)
        p=c.new_page()
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.set_default_timeout(7000)
        loc=p.locator
        checked=0
        def verify(s):
            nonlocal checked
            expect(s).to_be_visible()
            state=s.evaluate("""el=>{
              const name=el.selectedOptions[0]?.label||'';
              const label=el.closest('.fit-choice').querySelector('.fit-label');
              const a=label.getBoundingClientRect(), b=el.getBoundingClientRect();
              const style=getComputedStyle(label);
              return {name,text:label.innerText,copy:label.getAttribute('aria-hidden'),
                x:a.left,r:a.right,width:b.width,h:b.height,viewport:innerWidth,
                same:Math.abs(a.height-b.height)<1.6&&Math.abs(a.width-b.width)<1.6,
                valid:label.scrollWidth<=label.clientWidth+1&&a.height>=44&&style.visibility==='visible',
                region:Math.floor(a.height/parseFloat(style.lineHeight))};
            }""")
            assert (state['name']and state['name']==state['text'] and state['copy']=='true' and state['same'] and
                    state['valid']and state['x']>=-1 and state['r']<=state['viewport']+1),(prefix,p.url,state)
            checked+=1
        for route,selectors in FIELDS.items():
            p.set_viewport_size({'width':320,'height':740})
            p.goto(origin+prefix+route+'/')
            if route=='playbooks' and loc('#pb13-toggle').is_visible():loc('#pb13-toggle').click()
            for sel in selectors:
                for s in loc(sel).all():
                    if not s.is_visible():s.wait_for(state='visible')
                    expect(s).to_be_enabled()
                    verify(s)
                    total=s.locator('option').count()
                    for i in range(total):
                        s.select_option(index=i)
                        verify(s)
                    s.focus()
                    s.press('Home')
                    s.press('End')
                    verify(s)
                    box=s.locator('..')
                    assert box.evaluate("e=>e.matches(':focus-within') && getComputedStyle(e.querySelector('.fit-label')).outlineStyle!=='none'")
                    p.evaluate("document.documentElement.style.fontSize='200%'")
                    verify(s)
                    p.evaluate("document.documentElement.style.fontSize=''")
                    s.select_option(index=0)
            if route=='playbooks':
                loc('[data-pb-filter="sector"]').select_option(index=2)
                loc('#pb13-reset').click()
                for s in loc('[data-pb-filter]').all():verify(s)
            if route=='desk':
                p.goto(origin+prefix+'desk/#kpi')
                p.goto(origin+prefix+'desk/#otif')
                expect(loc('#dk-picker')).to_have_value('2')
                verify(loc('#dk-picker'))
                loc('#dk-a').fill('29')
                loc('header .w-lang > summary').click();loc('header a.language').click()
                expect(loc('html')).to_have_attribute('lang','en' if prefix=='/ar/' else 'ar')
                expect(p).to_have_url(origin+('/' if prefix=='/ar/' else '/ar/')+'desk/#otif')
                expect(loc('#dk-a')).to_have_value('29')
                verify(loc('#dk-picker'))
            if route=='ai':
                p.goto(origin+prefix+'ai/#job-discount')
                expect(loc('#ai-job')).to_have_value('job-discount')
                verify(loc('#ai-job'))
            if route=='roadmap':
                loc('#rm-example').click()
                expect(loc('#rm-area')).to_have_value(loc('#rm-area option').nth(1).get_attribute('value') or loc('#rm-area option').nth(1).text_content())
                verify(loc('#rm-area'))
            if route=='careers':
                loc('#job-director summary').click()
                loc('#job-director .cr-ref-select').click()
                expect(loc('#cr-reference')).to_have_value('director')
                verify(loc('#cr-reference'))
            if browser.browser_type.name=='chromium':
                p.emulate_media(forced_colors='active')
                for s in loc('.fit-choice select:visible').all():verify(s)
                p.emulate_media(forced_colors='none')
            assert not errors,errors
            print('PASS',browser.browser_type.name,prefix,route,checked,'cumulative native picker states',flush=True)
        c.close()


if __name__=='__main__':main(run)
