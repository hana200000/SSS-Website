"""Check shared result links in both script modes and chart selection after fragment changes."""
from check_journeys import main,expect

TOOLS=(('lines/','bl-skip','bl-results','bl-plans','bl-fallback'),
       ('invoice/','iv-skip','iv-review','iv-details','iv-static'))

def inspect(browser,base):
    problems=[]
    engine=browser.browser_type.name
    for active in (True,False):
        ctx=browser.new_context(reduced_motion='reduce',java_script_enabled=active,service_workers='block')
        try:
            def scoped(r):
                if r.request.method=='GET'and r.request.url.startswith(base+'/'):r.continue_()
                else:problems.append('Unexpected request');r.abort()
            ctx.route('**/*',scoped)
            p=ctx.new_page()
            p.on('pageerror',lambda err:problems.append(str(err)[:140]))
            p.set_default_timeout(14000)
            l=p.locator
            def placed(anchor):
                expect(anchor).to_be_visible()
                def bounds():
                    b=anchor.bounding_box()
                    h=l('header').first.bounding_box()
                    return round(b['y']),max(0,round(h['height']+h['y']))
                y,header=bounds()
                if y<header-3 or y>header+100:
                    p.wait_for_timeout(275)
                    y,header=bounds()
                assert header-3<=y<=header+100,(p.url,active,width,height,y,header)
            for lang in ('/','/ar/'):
                views=[(390,844),(844,390),(1280,800)]
                if not active:views.extend([(1056,760),(1057,760),(1280,464),(1280,465)])
                for width,height in views:
                    p.set_viewport_size({'width':width,'height':height})
                    for route,skip,anchor,live,offline in TOOLS:
                        url=base+lang+route
                        p.goto(url)
                        jump=l('#'+skip)
                        expect(jump).to_have_attribute('href','#'+anchor)
                        for copy in (False,True):
                            if copy:
                                p.goto('about:blank')
                                p.goto(url+'#'+anchor)
                            else:
                                jump.press('Enter')
                            expect(p).to_have_url(url+'#'+anchor)
                            expect(l('#'+(live if active else offline))).to_be_visible()
                            expect(l('#'+(offline if active else live))).to_be_hidden()
                            placed(l('#'+anchor))
                    if active:
                        p.goto(base+lang+'insights/')
                        pick=l('#is-pick')
                        panels=l('.is-show').evaluate_all('els=>els.map(el=>el.id)')
                        assert len(panels)==8
                        for name in panels:
                            p.evaluate("v=>{scrollTo({top:0,behavior:'instant'});location.hash=v}",name)
                            expect(pick).to_have_value(name)
                            placed(l('#'+name))
                        # A selection by the chart picker must not scroll it out of reach.
                        pick.scroll_into_view_if_needed()
                        pick.select_option(panels[1])
                        expect(pick).to_be_in_viewport()
                    print('PASS',engine,lang,width,'script'if active else'fallback','invoice and items, Enter and bookmark',flush=True)
        finally:
            ctx.close()
    assert not problems,problems[:4]

if __name__=='__main__':main(inspect)
