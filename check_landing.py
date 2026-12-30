"""Full range of the public lesson. Test scenes as well as motion and navigation."""
from playwright.sync_api import expect
from check_journeys import main
from urllib.parse import urlsplit

RANGE=r"""() => {
 const issues=[], $=id=>document.getElementById(id), q=$('quantity');
 const number=id=>Number($(id).textContent.replace(/[٠-٩]/g,c=>String(c.charCodeAt(0)-1632)).replace(/[^\d]/g,''));
 for(let n=50;n<=1000;n++){
   q.value=n;q.dispatchEvent(new Event('input',{bubbles:true}));
   const a=40*n+900,b=43*n;
   if(number('costA')!==a || number('costB')!==b ||
      number('quantityText')!==n || number('gap')!==(n===300?a:Math.abs(a-b)) ||
      $('continue-example').hash!=='#example-'+n ||
      !q.getAttribute('aria-valuetext'))issues.push(n);
 }
 return issues;
}"""

def landing(browser,origin):
    for root in ('/','/ar/'):
        for w,h in [(390,844),(1440,900)]:
            ctx=browser.new_context(viewport=dict(width=w,height=h),reduced_motion='reduce' if w<500 else 'no-preference',service_workers='block')
            errors=[];resources=[]
            def handle(r):
                if not r.request.url.startswith(origin+'/') or r.request.method!='GET':
                    errors.append(r.request.url)
                    return r.abort()
                resources.append(urlsplit(r.request.url).path)
                r.continue_()
            ctx.route('**/*',handle)
            p=ctx.new_page()
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.set_default_timeout(8500)
            l=p.locator
            home=origin+root
            p.goto(home)
            p.evaluate('document.fonts.ready')
            expect(l('#harbor h1')).to_be_visible()
            expect(l('header .brand')).to_be_visible()
            expect(l('#quick-start a')).to_have_count(4)
            expect(l('#ds-begin')).to_have_attribute('href',root+'procurement-journey/')
            assert l('#quick-start a').evaluate_all('els=>els.every(e=>e.getBoundingClientRect().bottom<=innerHeight+1)')
            expect(l('main [id*="risk-radar"],main [href*="#risk-radar"]')).to_have_count(0)
            lead=l('#harbor .ds-voyage')
            lead.evaluate('a=>a.decode()')
            assert lead.evaluate("""async a=>{const src=new Image();src.src=a.currentSrc;await src.decode();
                return src.naturalWidth>=Math.min(720,innerWidth)&&a.getBoundingClientRect().height>150}""")
            assert not any(x.endswith(('pavilion-mobile.webp','pavilion.webp','harbor-mobile.avif','crystal-sea.webp'))for x in resources)
            player=l('#ds-play')
            for i in (1,2,0):
                l(f'#harbor [data-scene="{i}"]').click()
                expect(l(f'#harbor [data-scene="{i}"]')).to_have_attribute('aria-pressed','true')
                expect(l('#harbor [data-scene][aria-pressed=true]')).to_have_count(1)
                expect(player).to_have_attribute('aria-label',player.get_attribute('data-play'))
            player.click()
            expect(player).to_have_attribute('aria-label',player.get_attribute('data-pause'))
            player.click()
            expect(player).to_have_attribute('aria-label',player.get_attribute('data-play'))
            l('.ds-advanced > summary').press('Enter')
            expect(l('.ds-advanced[open]')).to_have_count(1)
            expect(l('#quantity')).to_be_enabled()
            assert p.evaluate(RANGE)==[]
            l('#quantity').focus()
            l('#quantity').press('Home')
            expect(l('#quantity')).to_have_value('50')
            l('#quantity').press('End')
            expect(l('#quantity')).to_have_value('1000')
            l('[data-q="300"]').click()
            expect(l('#quantity')).to_have_value('300')
            expect(l('[data-q="300"]')).to_have_attribute('aria-pressed','true')
            if w>500:
                p.evaluate("document.getElementById('compare').scrollIntoView({behavior:'instant'})")
                p.wait_for_timeout(380)
                point=l('svg.dial').evaluate("""e=>{
                 const m=e.getScreenCTM(),a=65*Math.PI/180;
                 const q=new DOMPoint(240+204*Math.sin(a),240-204*Math.cos(a)).matrixTransform(m);
                 return [q.x,q.y];
                }""")
                p.mouse.click(*point)
                expect(l('#quantity')).to_have_value('400')
            l('.w-extra > summary').press('Enter')
            expect(l('#academy')).to_be_visible()
            l('#academy').scroll_into_view_if_needed()
            for key in ('A','tie','B'):
                button=l('[data-ans="'+key+'"]')
                button.click()
                expect(button).to_have_attribute('aria-pressed','true')
                assert '600' in l('#answer').inner_text().translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789'))
            l('#gate img').scroll_into_view_if_needed()
            pgate=l('#gate img')
            p.wait_for_function("()=>{const i=document.querySelector('#gate img');return i.complete&&i.naturalWidth>0}")
            assert pgate.evaluate('async el=>{await el.decode();return el.naturalWidth>0}')
            expect(l('main .op-ways a')).to_have_count(3)
            l('#leadership img').scroll_into_view_if_needed()
            p.wait_for_function("()=>{const i=document.querySelector('#leadership img');return i.complete&&i.naturalWidth>0}")
            assert l('#leadership img').evaluate('async el=>{await el.decode();return el.naturalWidth>0}')
            p.evaluate("window.scrollTo({top:0,behavior:'instant'})")
            l('header .w-lang > summary').click();l('header a.language').click()
            expect(l('html')).to_have_attribute('lang','ar' if root=='/' else 'en')
            expect(l('[data-ans="B"]')).to_have_attribute('aria-pressed','true')
            expect(l('#quantity')).to_have_value('400' if w>500 else '300')
            p.goto(home+'#tools')
            expect(l('#tools')).to_be_visible()
            p.goto(home+'toolkit/#compare')
            expect(l('#quantity')).to_be_enabled()
            assert p.evaluate(RANGE)==[]
            # A native history return used to keep Offer B and a 200-unit
            # handoff while the slider said 1,000 and Offer A cost less.
            l('#quantity').press('Home')
            l('#quantity').press('End')
            expect(l('#quantity')).to_have_value('1000')
            p.goto(home+'about/')
            p.go_back()
            expect(l('#quantity')).to_be_enabled()
            n=int(l('#quantity').input_value())
            assert n in (200,1000)
            numeric=str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789')
            def visible_number(key):
                text=l('#'+key).inner_text().translate(numeric)
                return int(''.join(c for c in text if c.isdigit()))
            assert visible_number('costA')==n*40+900
            assert visible_number('costB')==n*43
            assert visible_number('quantityText')==n
            assert visible_number('gap')==abs(900-n*3)
            assert l('#continue-example').get_attribute('href').endswith('#example-'+str(n))
            l('#continue-example').click()
            expect(l('#ssd-units')).to_be_enabled()
            assert int(l('#ssd-units').input_value().translate(numeric).replace(',','').replace('٬',''))==n
            assert not errors,errors
            print('PASS',root,w,'951 quantities per page, preset and keyboard, loaded and linked scenes, teaching bridge',flush=True)
            ctx.close()
        c=browser.new_context(java_script_enabled=False,viewport={'width':360,'height':720})
        c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(origin+'/') else r.abort())
        p=c.new_page();p.goto(origin+root)
        expect(p.locator('#quick-start a')).to_have_count(4)
        expect(p.locator('#ds-begin')).to_be_visible()
        p.locator('.ds-advanced > summary').press('Enter')
        expect(p.locator('#quantity')).to_be_disabled()
        expect(p.locator('#continue-example')).to_be_visible()
        c.close()
        print('PASS',root,'static fallback',flush=True)


if __name__=='__main__':main(landing)
