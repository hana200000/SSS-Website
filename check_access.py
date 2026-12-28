"""Test visible and accessible row labels, keyboard modal behavior and zoom."""
from check_journeys import main,expect
import re

def check(browser,origin):
    for locale in ('en','ar'):
        prefix='/ar/' if locale=='ar' else '/'
        ctx=browser.new_context(viewport={'width':320,'height':640},reduced_motion='reduce',service_workers='block')
        ctx.route('**/*',lambda r:r.continue_() if r.request.method=='GET' and r.request.url.startswith(origin+'/') else r.abort())
        p=ctx.new_page()
        issues=[]
        p.on('pageerror',lambda e:issues.append(str(e)))
        p.set_default_timeout(6500)
        l=p.locator
        for route,code,opener,close,fields in [('spend','sa','.sa-trans button','close',6),('verify','vr','.vr-edit button','exit',8)]:
            p.goto(origin+prefix+route+'/')
            at=lambda key:l('#'+code+'-'+key)
            button=l(opener).first
            dialog=at('dialog')
            # Each edit button keeps its visible label in its accessible name.
            for b in l(opener).all():
                expect(b).to_have_accessible_name(re.compile(re.escape(b.inner_text().strip())))
            rounds=[(320,100,'none'),(320,200,'none'),(1280,100,'none')]
            if browser.browser_type.name=='chromium':rounds.append((390,100,'active'))
            for w,level,forced in rounds:
                p.set_viewport_size({'width':w,'height':680})
                if browser.browser_type.name=='chromium':p.emulate_media(forced_colors=forced)
                p.evaluate("""async n=>{
                  document.documentElement.style.fontSize=n+'%';
                  document.body.getBoundingClientRect();
                  await document.fonts.ready;for(let i=0;i<4;i++)await new Promise(requestAnimationFrame)
                }""",level)
                button.focus()
                p.keyboard.press('Enter')
                expect(dialog).to_be_visible()
                expect(dialog).to_have_accessible_name(re.compile(r'.+'))
                expect(at('cell0')).to_be_focused()
                # The visible cross is a graphical symbol, so the control has an explicit name.
                expect(at(close)).to_have_accessible_name(re.compile('أغلق|إغلاق' if locale=='ar' else 'Close'))
                for j in range(fields):
                    el=at('cell'+str(j))
                    assert el.count()==1
                    label=el.evaluate("e=>e.labels[0].innerText.trim()")
                    expect(el).to_have_accessible_name(re.compile(re.escape(label)))
                for key in ['commit','delete','cancel']:
                    if at(key).is_visible():
                        expect(at(key)).to_have_accessible_name(at(key).inner_text().strip())
                targets=dialog.evaluate("""e=>[...e.querySelectorAll('button,input,select')].filter(n=>n.offsetHeight&&!n.disabled&&
                  getComputedStyle(n).visibility==='visible').map(n=>n.id)""")
                assert at('cell0').evaluate("""e=>{
                    const b=e.getBoundingClientRect(),q=e.closest('dialog').getBoundingClientRect();
                    return b.top>q.top&&b.bottom<q.bottom&&document.elementFromPoint(b.x+b.width/2,b.y+b.height/2)===e;
                }"""),(locale,route,w,level,'first field outside dialog')
                # The close control comes before the initial field in document order.
                # Check that reverse Tab reaches it, then go forward through every action.
                p.keyboard.press('Shift+Tab')
                expect(at(close)).to_be_focused()
                seen=set()
                outside=[]
                for i in range(2*len(targets)+4):
                    live=p.evaluate("""async()=>{await new Promise(requestAnimationFrame);
                       const a=document.activeElement;
                       if(!a.id||a===document.body)return null;
                       const b=a.getBoundingClientRect();
                       const within=a.closest('dialog[open]');
                       const parent=within?.getBoundingClientRect();
                       const y=Math.min(b.bottom-1,Math.max(b.top+1,(b.bottom+b.top)/2));
                       const x=Math.min(b.right-1,Math.max(b.left+1,(b.right+b.left)/2));
                       const hit=document.elementFromPoint(x,y);
                       return [a.id,!!within,!!(hit&&(hit===a||a.contains(hit))),b.left>=-1&&b.right<=innerWidth+1,
                         [Math.round(b.left),Math.round(b.top),Math.round(b.right),Math.round(b.bottom)]]
                    }""")
                    if live:
                        seen.add(live[0])
                        if not all(live[1:4]):outside.append(live)
                    if set(targets)<=seen:break
                    p.keyboard.press('Tab')
                assert not outside,(route,locale,w,level,'obscured control',outside[:4])
                assert set(targets)<=seen,(locale,route,'unreached',set(targets)-seen)
                expect(at(close)).to_be_visible()
                expect(l('#'+targets[-1])).to_be_focused()
                p.keyboard.press('Tab')
                expect(at(close)).to_be_focused()
                p.keyboard.press('Shift+Tab')
                expect(l('#'+targets[-1])).to_be_focused()
                if code=='vr':
                    chosen=at('cell6').input_value()
                    for opt in at('cell6').locator('option').all():
                        at('cell6').select_option(opt.get_attribute('value'))
                        expect(at('term-info')).to_have_text(opt.get_attribute('data-detail'))
                        assert at('term-info').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
                        assert at('cell6').evaluate('e=>parseFloat(getComputedStyle(e).paddingInlineEnd)>=34')
                    at('cell6').select_option(chosen)
                err=at('row-error' if code=='sa' else 'cell-error')
                for ix in [0,5]:
                    cell=at('cell'+str(ix))
                    old=cell.input_value()
                    cell.fill('!')
                    at('commit').click()
                    expect(cell).to_be_focused()
                    expect(cell).to_have_attribute('aria-invalid','true')
                    assert err.get_attribute('id') in cell.get_attribute('aria-describedby').split()
                    assert cell.evaluate("""e=>{
                      const m=e.nextElementSibling.getBoundingClientRect(),r=e.getBoundingClientRect(),
                        d=e.closest('dialog').getBoundingClientRect();
                      return r.top>d.top&&r.bottom<d.bottom&&m.top>=r.bottom-1&&m.top+30<d.bottom&&m.width>0
                    }"""),(locale,route,w,level,ix,'error placement')
                    cell.fill(old)
                    expect(err).to_be_hidden()
                    assert cell.get_attribute('aria-invalid') is None
                p.keyboard.press('Escape')
                expect(dialog).to_be_hidden()
                expect(button).to_be_focused()
                button.press('Enter')
                at(close).press('Enter')
                expect(dialog).to_be_hidden()
                expect(button).to_be_focused()
                assert p.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
            print('PASS',browser.browser_type.name,locale,route,len(rounds),'layouts, keyboard reach and return, labels, non-obscured focus',flush=True)
        assert not issues,issues
        ctx.close()

if __name__=='__main__':main(check)
