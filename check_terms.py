"""Open every term. Verify same-language labels, hyperlinks and real deep-link destinations."""
from check_journeys import main
from features.term_tasks import TASKS
from playwright.sync_api import expect
from urllib.parse import urlsplit


def run(browser,origin):
    for prefix in ('/', '/ar/'):
        ar=prefix=='/ar/'
        errors=[]
        def protect(r):
            if r.request.method!='GET' or not r.request.url.startswith(origin+'/'):
                errors.append(r.request.method+' '+urlsplit(r.request.url).path)
                return r.abort()
            return r.continue_()

        for js,width in ((False,320),(True,320),(True,1366)):
            ctx=browser.new_context(viewport={'width':width,'height':790},java_script_enabled=js,
                                    reduced_motion='reduce',service_workers='block')
            ctx.route('**/*',protect)
            p=ctx.new_page()
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.set_default_timeout(8000)
            loc=p.locator
            p.goto(origin+prefix+'dictionary/')
            rows=loc('details.term5')
            expect(rows).to_have_count(72)
            expect(loc('a.term-task')).to_have_count(72)
            got=rows.evaluate_all("""rows=>rows.map(e=>{
              const s=e.querySelector('summary'),a=e.querySelector('a.term-task');
              e.open=true;
              const r=a.getBoundingClientRect();
              const v=[e.id,a.getAttribute('href'),a.textContent,r.height,r.left,r.right,
                       !!a.closest('p'),e.querySelectorAll('p').length,e.scrollWidth-e.clientWidth];
              e.open=false;
              return v;
            })""")
            routes=[]
            for i,(task,rec) in enumerate(zip(TASKS,got),1):
                name,path,en,arabic=task.split('|')
                id,href,text,h,left,right,in_p,count,overflow=rec
                assert id=='term-'+str(i) and href==prefix+path and text==(arabic if ar else en),(name,rec)
                assert not in_p and count>=2 and h>=43 and left>=-1 and right<=width+1 and overflow<=2,(width,rec)
                routes.append(href)
            # Use keyboard and real navigation for a purchase-to-payment action.
            if js:
                loc('#term-41 summary').press('Enter')
                action=loc('#term-41 .term-task')
                expect(action).to_be_visible()
                action.press('Enter')
                expect(p).to_have_url(origin+prefix+'invoice/')
                expect(loc('#iv-review')).to_be_visible()
                p.goto(origin+prefix+'dictionary/#term-44')
                expect(loc('#term-44 .term-task')).to_be_visible()
                loc('#term-44 .term-task').click()
                expect(p).to_have_url(origin+prefix+'desk/#otif')
                expect(loc('#dk-picker')).to_have_value('2')
                expect(loc('#dk-percent')).to_contain_text('٩٤' if ar else '94')
            if js and width==320:
                for path in routes:
                    url=origin+path
                    p.goto(url)
                    slug=urlsplit(url).fragment
                    target=loc('#'+slug) if slug else loc('main h1')
                    # Job links open the prompt editor even when the source card is paged out.
                    if slug.startswith('job-'):target=loc('#ai-job')
                    try:
                        expect(target).to_be_visible(timeout=4000)
                        expect(loc('html')).to_have_attribute('lang','ar' if ar else 'en')
                        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                        if slug and 'calculators/' in path:expect(loc('#c13-select')).to_have_value(slug)
                        if slug in ('reorder','packs'):expect(loc('#'+slug+' input').first).to_be_enabled()
                        if slug.startswith('job-'):expect(target).to_have_value(slug)
                        if slug=='otif':expect(loc('#dk-picker')).to_have_value('2')
                        if slug and 'insights/' in path:expect(loc('#is-pick')).to_have_value(slug)
                    except Exception as e:
                        errors.append((path,str(e)[:160]))
            assert not errors,errors
            ctx.close()
            print('PASS',browser.browser_type.name,prefix,width,'scripts',js,len(routes),'actions',len(routes) if js and width==320 else 0,'deep links',flush=True)


if __name__=='__main__':main(run)
