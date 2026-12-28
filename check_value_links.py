"""Each of the twelve value examples must come into view, including a delayed initial visit."""
from check_journeys import main,expect

MEASURE="""key=>{
 const box=e=>e.getBoundingClientRect();
 const page=document.getElementById(key),title=page.querySelector('h2');
 const top=Math.max(0,box(document.querySelector('header')).bottom);
 const article=box(page),heading=box(title);
 return {y:Math.round(article.top),title:Math.round(heading.top),
         bottom:Math.round(heading.bottom),top:Math.round(top),height:innerHeight,
         scroll:Math.round(scrollY),hash:location.hash,shown:[...document.querySelectorAll('.sv13-case:not([hidden])')].map(n=>n.id)};
}"""
def run(browser,origin):
    engine=browser.browser_type.name
    problems=[]
    ctx=browser.new_context(reduced_motion='reduce',service_workers='block',viewport={'width':390,'height':844})
    def local(r):
        if r.request.method=='GET'and r.request.url.startswith(origin+'/'):r.continue_()
        else:problems.append('unexpected request');r.abort()
    ctx.route('**/*',local)
    p=ctx.new_page();l=p.locator
    p.set_default_timeout(15000)
    p.on('pageerror',lambda err:problems.append(str(err)[:120]))
    pick=l('#sv13-choice')
    def check(key,action):
        expect(pick).to_have_value(key)
        expect(l('#'+key+' h2')).to_be_visible()
        def correct(d):
            return d['shown']==[key]and d['hash']=='#'+key and d['title']>=d['top']-2 and d['title']<min(0.59*d['height'],d['top']+210)
        for ms in [70,155,260]:
            p.wait_for_timeout(ms)
            row=p.evaluate(MEASURE,key)
            if correct(row):return
        print('REVIEW',engine,action,p.url,row,flush=True)
        problems.append((action,p.url,row))
    try:
        for prefix in ['/','/ar/']:
            url=origin+prefix+'value/'
            p.set_viewport_size({'width':390,'height':844})
            p.goto(url)
            ids=l('.sv13-case').evaluate_all("es=>es.map(e=>e.id)")
            assert len(set(ids))==len(ids)==12
            for key in ids:
                p.goto('about:blank')
                p.goto(url+'#'+key)
                check(key,'direct')
            print('Fresh',engine,prefix,len(ids),flush=True)
            for w,h in [(320,720),(844,390),(1280,800)]:
                p.set_viewport_size({'width':w,'height':h})
                for key in ids:
                    p.evaluate("id=>{scrollTo({top:0,behavior:'instant'});location.hash=id}",key)
                    check(key,'switch '+str(w))
                if pick.is_visible():
                    pick.scroll_into_view_if_needed()
                    pick.select_option(ids[3])
                    expect(pick).to_be_in_viewport()
                    expect(l('#'+ids[3])).to_be_visible()
                print('Switched',engine,prefix,w,len(ids),flush=True)
            p.set_viewport_size({'width':390,'height':844})
            p.goto('about:blank')
            hold=[];seen=False
            def pause(r):
                nonlocal seen
                if not seen and r.request.resource_type=='image'and 'SS-Sphere-'in r.request.url:
                    seen=True;hold.append(r)
                else:r.fallback()
            p.route('**/*',pause)
            try:
                p.goto(url+'#transformation',wait_until='domcontentloaded')
                check('transformation','delayed image')
                assert len(hold)==1 and p.evaluate("document.readyState!=='complete'")
                p.keyboard.press('End')
                for _ in range(50):
                    if p.evaluate('scrollY>1300'):break
                    p.wait_for_timeout(50)
                p.wait_for_timeout(250)
                before=p.evaluate('scrollY')
                assert before>1300,before
                hold[0].continue_()
                hold.clear()
                p.wait_for_load_state()
                p.wait_for_timeout(400)
                after=p.evaluate('scrollY')
                if after<before-120:problems.append(('overrode user scroll',before,after))
                print('Late image',engine,prefix,before,after,flush=True)
            finally:
                for r in hold:r.continue_()
                p.unroute('**/*',pause)
    finally:ctx.close()
    assert not problems,(len(problems),problems[:4])
    print('PASS',engine,'24 fresh value examples, 72 task changes and two deliberate scrolls',flush=True)
if __name__=='__main__':main(run)
