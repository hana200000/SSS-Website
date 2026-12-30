"""Hold the picture replacement during a resize. Its aspect ratio must never resize the header."""
from check_journeys import main
from playwright.sync_api import expect
from pathlib import Path
from urllib.parse import urlsplit

def run(browser,origin):
    all_checks=[]
    routes=['','wording/', 'toolkit/','guides/scorecards/','library/']
    for lang,prefix in [('en','/'),('ar','/ar/')]:
        for page in routes:
            for small,wide in [(320,390),(390,320)]:
                c=browser.new_context(reduced_motion='reduce',viewport={'width':small,'height':844},service_workers='block')
                prior='Globe'if small<=359 else'Header'
                current='Globe'if wide<=359 else'Header'
                pending=[];urls=[];errors=[]
                def guard(route):
                    r=route.request
                    if not r.url.startswith(origin+'/') or r.method!='GET':
                        errors.append('Unexpected request');route.abort()
                    else:
                        if '/identity/SS-Sphere-'in r.url:urls.append(Path(urlsplit(r.url).path).name)
                        route.continue_()
                c.route('**/*',guard)
                p=c.new_page();p.set_default_timeout(5500)
                p.on('pageerror',lambda e:errors.append(str(e)))
                assert p.goto(origin+prefix+page).ok
                pic=p.locator('header .mark8 img')
                expect(pic).to_be_visible()
                # Even the unstyled HTML should fit the smaller test viewport.
                assert pic.evaluate("""img=>{
                    const source=img.parentElement.querySelector('source');
                    return [source,img].every(n=>{
                      const w=Number(n.getAttribute('width')),h=Number(n.getAttribute('height'));
                      const ratio=n===img?1516/472:1;
                      return h>0&&w>0&&w<=280&&Math.abs(w/h-ratio)<.02;
                    });
                }""")
                p.evaluate('document.fonts.ready')
                read="""async el=>{await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
                  const m=el.getBoundingClientRect(),h=document.querySelector('header').getBoundingClientRect();
                  return [h.height,m.width,m.height,document.documentElement.scrollWidth<=innerWidth+1,el.currentSrc.split('/').pop()]}"""
                a=pic.evaluate(read)
                initial=list(urls)
                # Guide illustrations may already have loaded the same globe. Use a
                # distinct request for that source so even WebKit's image cache
                # exercises the delayed swap. The bytes and media query are unchanged.
                fresh=current=='Globe' and any(x.endswith('Globe.svg') for x in initial)
                suffix='?swap=header' if fresh else ''
                if fresh:
                    pic.evaluate("""a=>{const src=a.parentElement.querySelector('source');
                        src.srcset=src.srcset+'?swap=header'}""")
                def hold(route):pending.append(route)
                match=lambda u:u.endswith('/identity/SS-Sphere-'+current+'.svg'+suffix)
                p.route(match,hold)
                p.set_viewport_size({'width':wide,'height':844})
                for _ in range(40):
                    if pending:break
                    p.wait_for_timeout(50)
                before=pic.evaluate(read)
                for route in pending:route.continue_()
                p.unroute(match,hold)
                p.wait_for_function("name=>{const e=document.querySelector('header .mark8 img');return e.complete&&e.naturalWidth&&e.currentSrc.endsWith(name)}",arg=current+'.svg'+suffix)
                after=pic.evaluate(read)
                bad=[]
                for key,x,w in [('first',a,small),('pending',before,wide),('complete',after,wide)]:
                    ideal=x[1]*(1 if w<=359 else 472/1516)
                    if abs(x[2]-ideal)>1 or x[0]>86 or not x[3]:bad.append(key)
                if abs(before[0]-after[0])>1:bad.append('jump')
                # The homepage and library also paint the globe on illustrated guide tiles.
                # Count that explicit CSS request, without allowing a wrong header preload.
                preloads=p.locator('link[rel="preload"][as="image"][href*="/identity/"]').evaluate_all(
                    "links=>links.filter(a=>matchMedia(a.media).matches).map(a=>a.href.split('/').pop())")
                if any(x.endswith(prior+'.svg') for x in preloads):bad.append('unused-preload')
                if any(x.endswith(current+'.svg')for x in initial):
                    if current!='Globe' or not p.locator('.sg-tiles .sg-tile').first.evaluate(
                        "a=>getComputedStyle(a,'::before').backgroundImage.includes('SS-Sphere-Globe.svg')"):
                        bad.append('unreferenced-variant')
                if not a[-1].endswith(prior+'.svg'):bad.append('initial-image')
                if errors:bad.append('page-error')
                print('FAIL'if bad else'PASS',browser.browser_type.name,lang,page or 'home',small,wide,len(pending),
                  [round(i[0],2)for i in (a,before,after)],initial,bad,flush=True)
                all_checks.append((bad,len(pending)))
                c.close()
    assert all(held for _,held in all_checks),'Did not exercise a delayed image swap'
    assert not any(bad for bad,_ in all_checks),'Incorrect dimensions or preload'
    print('PASS',browser.browser_type.name,len(all_checks),'bidirectional header swaps with the replacement image held',flush=True)

def short_screen(page,route):
    """At double text the full Arabic AI practice label occupies three lines."""
    page.set_viewport_size(dict(width=568,height=320))
    page.evaluate("()=>{document.documentElement.style.fontSize='200%';scrollTo(0,0)}")
    # With scripting disabled the page timer used by wait_for_function
    # may not fire. Poll the same condition from the browser driver.
    for _ in range(100):
        if page.evaluate('document.fonts.status')=='loaded':break
        page.wait_for_timeout(100)
    assert page.evaluate('document.fonts.status')=='loaded'
    page.wait_for_timeout(150)
    nav=page.locator('body > header #nav')
    assert nav.locator('details[open]').count()==0
    target=nav.locator('a[href$="/procurement-agent/"]')
    assert target.count()==1
    group=target.locator('xpath=ancestor::details[1]')
    summary=group.locator(':scope > summary')
    summary.focus()
    page.keyboard.press('Enter')
    expect(group).to_have_attribute('open','')
    check="""e=>{
      const r=e.getBoundingClientRect();
      const point=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);
      return document.activeElement===e&&e.matches(':focus-visible')&&e.contains(point)&&
        r.top>=-1&&r.bottom<=innerHeight+1&&r.left>=-1&&r.right<=innerWidth+1;
    }"""
    reached=False
    for a in group.locator('a[href]').all():
        if page.context.browser.browser_type.name=='webkit':a.focus()
        else:page.keyboard.press('Tab')
        expect(a).to_be_focused()
        if a.get_attribute('href').endswith('/procurement-agent/'):
            if not a.evaluate(check):page.wait_for_timeout(180)
            assert a.evaluate(check),(route,a.bounding_box())
            reached=True
            break
    assert reached
    summary.focus()
    page.keyboard.press('Enter')
    expect(group).not_to_have_attribute('open','')

def menu_labels(browser, origin):
    """The wordmark, four labels and every destination must fit at the text-size boundary."""
    seen=counts=native=0
    failures=[]
    for route in ('/ar/contact/', '/contact/', '/ar/', '/'):
        for mode in ('ready','missing','off'):
            ctx=browser.new_context(viewport=dict(width=1057,height=800),service_workers='block',
                                    java_script_enabled=mode!='off',reduced_motion='reduce')
            blocked=[]
            def guard(route):
                r=route.request
                if r.method!='GET' or not r.url.startswith(origin+'/'):
                    failures.append((r.method,'outside'))
                    return route.abort()
                if mode=='missing' and r.resource_type=='script':
                    blocked.append(r.url)
                    return route.abort()
                return route.continue_()
            ctx.route('**/*',guard)
            page=ctx.new_page()
            page.set_default_timeout(20000)
            page.on('pageerror',lambda e:failures.append(str(e)[:120]))
            try:
                page.goto(origin+route,wait_until='load')
                cases=[(1057,100),(1152,100),(1280,125),(1440,115)] if mode=='ready' else [(1280,200)]
                for width,scale in cases:
                    page.set_viewport_size(dict(width=width,height=800))
                    page.evaluate("x=>document.documentElement.style.fontSize=x+'%'",scale)
                    page.wait_for_timeout(230)
                    page.wait_for_function("()=>document.fonts.status==='loaded'",polling=80)
                    state=page.evaluate("""() => {
                     const q=s=>document.querySelector(s),root=document.documentElement;
                     const visible=e=>e&&e.getBoundingClientRect().width>0&&getComputedStyle(e).visibility==='visible';
                     const elements=[...q('#nav').querySelectorAll('details>summary')].filter(visible);
                     const labels=elements.map(e=>{
                       const t=[...e.childNodes].find(t=>t.nodeType===3&&t.textContent.trim());
                       if(!t)return false;
                       const r=new Range();r.selectNodeContents(t);
                       const ys=Array.from(r.getClientRects()).filter(x=>x.width>=1).map(x=>x.y);
                       const b=e.getBoundingClientRect(),hit=document.elementFromPoint(b.x+b.width/2,b.y+b.height/2);
                       return !!ys.length&&Math.max(...ys)-Math.min(...ys)<1&&b.height>=43.9&&b.width>=24&&
                         e.contains(hit)&&b.x>=-1&&b.right<=innerWidth+1;
                     });
                     const reach=['.brand','.w-lang > summary','.actions .btn.small','#nav > a.compact','button.menu'].map(
                       s=>!!visible(q('header '+s)));
                     return {size:parseFloat(getComputedStyle(root).fontSize),labels,reach,
                       ready:root.classList.contains('nav-ready'),over:root.scrollWidth-root.clientWidth,
                       destinations:q('#nav').querySelectorAll('a[href]').length};
                    }""")
                    assert abs(state['size']-scale*.16)<.2 and state['over']<=1 and state['destinations']==29,state
                    assert state['ready']==(mode=='ready')and bool(blocked)==(mode=='missing')
                    logo,language,cta,contact,toggle=state['reach']
                    assert logo and language and (cta or contact),state
                    if toggle:
                        assert mode=='ready' and not state['labels'],state
                    else:
                        assert state['labels']==[True]*4,(route,mode,width,scale,state)
                        counts+=4
                    seen+=1
                if mode=='off':
                    for width,scale in ((320,100),(320,150),(320,200),(390,100),(390,200),(768,200)):
                        page.set_viewport_size(dict(width=width,height=844))
                        page.evaluate("s=>document.documentElement.style.fontSize=s+'%'",scale)
                        page.wait_for_timeout(120)
                        page.wait_for_function("()=>document.fonts.status==='loaded'",polling=90)
                        mobile=page.evaluate(r"""() => {
                          const h=document.documentElement,n=document.querySelector('#nav');
                          const d=[...n.querySelectorAll('details')];
                          d.forEach(e=>e.open=true);
                          const links=[...n.querySelectorAll('summary,a[href]')],words=[],bad=[];
                          for(const el of links){
                            const b=el.getBoundingClientRect();
                            if(!b.width||b.height<24||b.left< -1||b.right>innerWidth+1||el.scrollWidth>el.clientWidth+1)
                              bad.push(el.textContent.trim());
                            const w=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);
                            let t;
                            while(t=w.nextNode()){
                              if(t.parentElement.closest('svg'))continue;
                              for(const m of t.textContent.matchAll(/[\p{L}\p{N}\p{M}]+/gu)){
                                const r=new Range();
                                r.setStart(t,m.index);r.setEnd(t,m.index+m[0].length);
                                const y=[...r.getClientRects()].filter(x=>x.width>=1).map(x=>x.y);
                                if(y.length){
                                  words.push(m[0]);
                                  if(Math.max(...y)-Math.min(...y)>1)bad.push(m[0]);
                                }
                              }
                            }
                          }
                          const a=d[0].getBoundingClientRect(),b=d[1].getBoundingClientRect();
                          const aligned=Math.abs(a.left-b.left)<1||Math.abs(a.top-b.top)<1;
                          const report={links:links.length,words:words.length,bad,aligned,nav:n.scrollWidth-n.clientWidth,
                                        over:h.scrollWidth-h.clientWidth};
                          d.forEach(e=>e.open=false);
                          return report;
                        }""")
                        assert mobile['links']==33 and mobile['words']>=33,mobile
                        assert mobile['aligned'] and mobile['nav']<=1,(route,width,scale,mobile)
                        assert not mobile['bad'] and mobile['over']<=1,(route,width,scale,mobile)
                        native+=1
                if mode!='ready':
                    summary=page.locator('#nav summary').first
                    summary.focus();page.keyboard.press('Enter')
                    expect(page.locator('#nav details[open]')).to_have_count(1)
                    end=page.locator('#nav details').first.locator('a').last
                    end.focus();expect(end).to_be_focused()
                    assert end.evaluate("""e=>{const r=e.getBoundingClientRect();
                        return e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))}""")
                    if mode=='off':
                        summary.focus()
                        page.keyboard.press('Enter')
                        short_screen(page,route)
            finally:
                ctx.close()
    assert not failures,failures
    assert native==24
    print('PASS',browser.browser_type.name,seen,'header layouts,',counts,'labels, both native menu states and',native,'phone layouts, 4 landscape checks',flush=True)


def complete(browser,origin):
    run(browser,origin)
    menu_labels(browser,origin)


if __name__=='__main__':main(complete)
