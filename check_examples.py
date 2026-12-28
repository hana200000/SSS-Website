"""Every service question, both languages, keyboard and linked decision aids."""
from check_journeys import main
from playwright.sync_api import expect
from urllib.parse import urlsplit
from features.examples import EXAMPLES
from decimal import Decimal
import re

def run(browser,base):
    routes={'advisory':'allocation/','consulting':'brief/','training':'lab/#evaluation','entrepreneurship':'calculators/#carrying',
            'recruitment':'staffing/','partnerships':'workbooks/#savings','speaking':'renewal-memo/','philanthropy':'allocation/','volunteering':'toolkit/#compare'}
    assert len(EXAMPLES)==len(routes)==9
    expected={'consulting':[100000,int(Decimal('0.08')*100000),6000,int(Decimal('0.08')*100000-6000)],
              'training':[90-60,20,100,6], 'speaking':[98-12,12,98],'entrepreneurship':[20000,10,20000//10],
              'volunteering':[100,12,100*12,10,150,100*10+150,100*10+2*150]}
    def numbers(s):
        s=s.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩٬','0123456789,'))
        s=s.replace('الثلاثين نقطة','30 نقطة').replace('ست نقاط من مئة','6 نقاط من 100').replace('six points','6 points')
        return set(int(i) for i in re.findall(r'\d+',s.replace(',','')))
    for prefix in ('/','/ar/'):
        for js in (True,False):
            c=browser.new_context(reduced_motion='reduce',service_workers='block',java_script_enabled=js)
            p=c.new_page();p.set_default_timeout(6500);errors=[]
            def guard(route):
                r=route.request
                if not r.url.startswith(base+'/') or r.method!='GET':
                    errors.append(urlsplit(r.url).path)
                    return route.abort()
                return route.continue_()
            c.route('**/*',guard)
            p.on('pageerror',lambda e:errors.append(str(e)))
            l=p.locator
            for slug in EXAMPLES:
                name=slug.split('/')[-1]
                target=routes[name]
                p.set_viewport_size({'width':390,'height':844})
                p.goto(base+prefix+slug+'/')
                summary=l('main .sf-case summary')
                expect(summary).to_be_visible()
                assert len(l('main .sf-case').all())==1
                link=l('main .sf-case a')
                expect(link).to_be_hidden()
                summary.press('Enter')
                expect(link).to_be_visible()
                assert link.get_attribute('href')==prefix+target
                if name in expected:
                    actual=numbers(l('main .sf-case').inner_text())
                    assert set(expected[name])<=actual,(name,expected[name],actual)
                    if name=='training':assert ('ست نقاط' if prefix=='/ar/' else 'six points')in l('main .sf-case').inner_text()
                for width,scale in ([(320,100),(390,200),(844,100),(1440,100)] if js else [(390,100)]):
                    p.set_viewport_size({'width':width,'height':840})
                    if js:p.evaluate('''async n=>{document.documentElement.style.fontSize=n+'%';await document.fonts.ready;
                      for(let i=0;i<4;i++)await new Promise(done=>requestAnimationFrame(done));}''',scale)
                    assert p.evaluate('''()=>document.documentElement.scrollWidth<=innerWidth+1 &&
                     [...document.querySelectorAll('.sf-case summary,.sf-case a,.sf-case h3,.sf-case p')].every(a=>{
                      const r=a.getBoundingClientRect();return r.left>=-1&&r.right<=innerWidth+1&&r.height>20
                     })'''),(slug,width,scale)
                summary.press('Space');expect(link).to_be_hidden()
                actions=l('main a[href="'+prefix+'contact/?topic='+name+'"]')
                assert actions.count()>=1,(slug,'contact')
                if js:
                    for opened in (False,True):
                        state=p.evaluate("""opened=>{
                          const ex=document.querySelector('details.sf-case');
                          ex.open=opened;
                          dispatchEvent(new Event('beforeprint'));
                          dispatchEvent(new Event('beforeprint'));
                          const visible=ex.open;
                          dispatchEvent(new Event('afterprint'));
                          return [visible,ex.open];
                        }""",opened)
                        assert state==[True,opened],(state,slug)
                    l('details.sf-case').evaluate("e=>e.open=false")
                    summary.press('Enter')
                    link.click()
                    expect(p).to_have_url(base+prefix+target)
                    if '#' in target:
                        expect(l('#'+target.split('#')[-1])).to_be_visible()
                    p.goto(base+prefix+slug+'/')
                    actions.first.click()
                    # The legacy advisory URL resolves to the consulting subject.
                    expect(l('#subject')).to_have_value('consulting' if name=='advisory' else name)
                    assert p.url==base+prefix+'contact/?topic='+name
                assert not errors,errors
            c.close()
            print('PASS',prefix,'all 9 decisions, numbers, layout, 9 tools and 9 contact topics' if js else '9 no-script answers',flush=True)
if __name__=='__main__':main(run)
