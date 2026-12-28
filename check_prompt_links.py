"""Reach the selected prompt through each job URL. A late load must respect a user who has moved on."""
from check_journeys import main,expect

BOUNDS="""async held => {
    // WebKit may defer document.fonts.ready while an image remains pending.
    if (!held) await Promise.race([document.fonts.ready,new Promise(resolve=>setTimeout(resolve,1800))]);
    await Promise.race([(async()=>{for(let i=0;i<5;i++)await new Promise(requestAnimationFrame);})(),
      new Promise(resolve=>setTimeout(resolve,800))]);
    const t = id=>document.getElementById(id);
    const h = document.querySelector('header').getBoundingClientRect();
    const box=t('builder').getBoundingClientRect();
    const card=t(t('ai-job').value);
    const margin=n=>parseFloat(getComputedStyle(n).scrollMarginTop)||0;
    return {active:t('ai-job').value,header:Math.max(0,Math.round(h.bottom)),y:Math.round(box.top),
      native:card.getClientRects().length ? Math.round(card.getBoundingClientRect().top-margin(card)-box.top+margin(t('builder'))) : null};
}"""

def audit(browser,origin):
    engine=browser.browser_type.name
    failures=[]
    ctx=browser.new_context(service_workers='block',reduced_motion='reduce',viewport={'width':390,'height':844})
    try:
        def guard(r):
            if r.request.method=='GET'and r.request.url.startswith(origin+'/'):r.continue_()
            else:r.abort();failures.append('unexpected request')
        ctx.route('**/*',guard)
        p=ctx.new_page()
        p.set_default_timeout(12000)
        p.on('pageerror',lambda err:failures.append(str(err)[:110]))
        l=p.locator
        def check(job,label):
            expect(l('#ai-job')).to_have_value(job)
            def ok(r):
                return r['active']==job and -2<=r['y']-r['header']<=64 and (r['native']is None or abs(r['native'])<=2)
            row=p.evaluate(BOUNDS,label=='held load')
            if not ok(row):
                p.wait_for_timeout(280)
                row=p.evaluate(BOUNDS,label=='held load')
            if not ok(row):
                print('REVIEW',engine,prefix,label,job,row,flush=True)
                failures.append((prefix,label,job,row))
        for prefix in ['/','/ar/']:
            url=origin+prefix+'ai/'
            p.set_viewport_size({'width':390,'height':844})
            p.goto(url)
            jobs=l('#ai-job option').evaluate_all("nodes=>nodes.map(n=>n.value)")
            assert len(set(jobs))==len(jobs)==24
            for job in jobs:
                p.goto('about:blank')
                p.goto(url+'#'+job)
                check(job,'new document')
            print('Visited',prefix,'24 fresh bookmarks',flush=True)
            for w,h in ((320,720),(844,390),(1280,800)):
                p.set_viewport_size({'width':w,'height':h})
                for job in jobs:
                    p.evaluate("key=>{scrollTo({top:0,behavior:'instant'});location.hash=key}",job)
                    check(job,'switch '+str(w))
                print('Switched',prefix,w,len(jobs),'tasks',flush=True)
            # A link to an example should not overpower a later deliberate scroll.
            p.set_viewport_size({'width':390,'height':844})
            p.goto('about:blank')
            hold=[]
            held=False
            def keep(r):
                nonlocal held
                if r.request.resource_type=='image'and not held and 'SS-Sphere-'in r.request.url:
                    held=True
                    hold.append(r)
                else:r.fallback()
            p.route('**/*',keep)
            try:
                p.goto(url+'#job-demand',wait_until='domcontentloaded')
                print('Delaying header image',prefix,flush=True)
                check('job-demand','held load')
                assert len(hold)==1,'Expected the header image to load'
                assert p.evaluate("document.readyState!=='complete'")
                p.keyboard.press('End')
                for _ in range(50):
                    if p.evaluate('scrollY')>2000:break
                    p.wait_for_timeout(50)
                assert p.evaluate('scrollY')>2000,(engine,prefix,'not scrolled')
                p.wait_for_timeout(250)
                before=p.evaluate("scrollY")
                hold[0].continue_()
                hold.clear()
                p.wait_for_load_state('load')
                p.wait_for_timeout(350)
                after=p.evaluate("scrollY")
                if after<before-150:failures.append(('manual scroll',prefix,before,after))
            finally:
                for r in hold:r.continue_()
                p.unroute('**/*',keep)
            print('Checked',engine,prefix,len(jobs),'fresh,',len(jobs)*3,'switched, late-load scroll',before,after,flush=True)
    finally:
        ctx.close()
    assert not failures,(len(failures),failures[:6])
    print('PASS',engine,'48 fresh job links, 144 changes and two manual scrolls',flush=True)

if __name__=='__main__':main(audit)
