"""Interactive checks for the savings waterfall, English–Arabic handoff and exports."""
from check_journeys import main
from playwright.sync_api import expect
from decimal import Decimal
from urllib.parse import unquote
from zipfile import ZipFile
import csv,io
from xml.etree import ElementTree as Xml

DIGITS=str.maketrans('٠١٢٣٤٥٦٧٨٩٫٬−','0123456789.,-')
MARKER='456370'
STEPS=['plan','volume','billing','route','extra','transition','net']
KEYS=['base','price','forecast','units','other','contract','outside','freight','setup','ledger']

def after_rotation(browser,base):
    """Committing a field must leave the first press on the export action."""
    for path,ar in [('/savings/',False),('/ar/savings/',True)]:
        upright={'width':390,'height':664}
        ctx=browser.new_context(locale='ar-SA'if ar else'en-US',viewport=upright,
            is_mobile=browser.browser_type.name!='firefox',device_scale_factor=3,
            has_touch=True,reduced_motion='reduce',service_workers='block',accept_downloads=True)
        problems=[]
        def guard(hit):
            req=hit.request
            if req.url.startswith(base+'/')and req.method=='GET'and not req.post_data:return hit.continue_()
            problems.append('Unexpected request')
            return hit.abort()
        ctx.route('**/*',guard)
        page=ctx.new_page()
        page.on('pageerror',lambda ex:problems.append(str(ex)))
        page.set_default_timeout(18000)
        get=lambda name:page.locator('#sc-'+name)
        def ready():
            page.evaluate("""async()=>{await document.fonts.ready;
                for(let i=0;i<3;i++)await new Promise(next=>requestAnimationFrame(next))}""")
        try:
            response=page.goto(base+path,timeout=40000)
            assert response.status==200
            get('mixed').tap()
            cost=get('setup')
            status=get('notice')
            cost.tap()
            cost.fill('١٩٩٩٫٩٩'if ar else'1999.99')
            ready()
            short=get('net').text_content()
            assert '3000.01'in short.translate(DIGITS).replace(',','')
            page.set_viewport_size({'width':750,'height':342});ready()
            page.set_viewport_size(upright);ready()
            btn=get('csv')
            btn.evaluate('e=>e.scrollIntoView({block:"center",behavior:"instant"})')
            ready()
            expect(btn).to_be_enabled()
            expect(cost).to_be_focused()
            page.evaluate("""()=>{
                const target=document.getElementById('sc-csv')
                window.actionSteps=[]
                for(const event of ['pointerdown','mousedown','mouseup','click'])
                    document.addEventListener(event,e=>{
                      if(e.target.closest('button')===target&&e.isTrusted)
                         window.actionSteps.push([event,target.getBoundingClientRect().top])
                    },true)
            }""")
            with page.expect_download()as event:btn.tap()
            seen=page.evaluate('window.actionSteps')
            assert 'pointerdown'in [i for i,_ in seen]and [i for i,_ in seen].count('click')==1,seen
            ys=[y for _,y in seen]
            assert max(ys)-min(ys)<1,seen
            data=list(csv.reader(io.StringIO(event.value.path().read_text(encoding='utf-8-sig'))))
            assert [row[2]for row in data if len(row)>2 and row[2]in ('3000.01','76999.99')]==['3000.01','76999.99']
            assert status.get_attribute('role')=='status'and status.get_attribute('aria-busy')!='true'
            assert short in status.text_content()
            get('scope').check()
            cost.fill('٠٫٠١'if ar else'0.01')
            assert not get('scope').is_checked()
            warning='أكّد النطاق'if ar else'Reconfirm the scope'
            assert warning in status.text_content()
            cost.press('Tab')
            assert status.get_attribute('aria-busy')!='true'and warning in status.text_content()
            cost.fill('-1')
            cost.press('Tab')
            expect(btn).to_be_disabled()
            assert status.get_attribute('aria-busy')!='true'and short not in status.text_content()
            assert not problems,problems
            print('PASS',browser.browser_type.name,path,'rotation, first tap, two CSV amounts, scope, invalid edit',flush=True)
        finally:ctx.close()

def run(browser,base):
    after_rotation(browser,base)
    for prefix,ar in (('/',False),('/ar/',True)):
        for width in (320,1366):
            context=browser.new_context(locale='ar-SA'if ar else'en-US',service_workers='block',reduced_motion='reduce',
                                        viewport={'width':width,'height':760})
            errors=[];answers=[]
            def guard(r):
                req=r.request
                if not req.url.startswith(base+'/') or req.method!='GET' or req.post_data or MARKER in unquote(req.url):
                    errors.append(req.url[:120]);return r.abort()
                return r.continue_()
            def answer(d):
                if not answers:errors.append('Unrequested dialog')
                d.accept()if answers and answers.pop(0)else d.dismiss()
            context.route('**/*',guard)
            context.add_init_script('window.print=()=>{window.didPrint=(window.didPrint||0)+1}')
            p=context.new_page()
            p.on('dialog',answer)
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('console',lambda msg: errors.append('Input in console')if MARKER in msg.text else None)
            p.set_default_timeout(7600)
            l=p.locator
            e=lambda key:l('#sc-'+key)
            change=lambda k,v:e(k).fill(str(v))
            click=lambda k:e(k).press('Enter')
            xlsx=l('[data-sheet="sc-csv"]')
            def state(status):
                expect(l('main.sp-savings')).to_have_attribute('data-state',status)
            def privacy():
                assert not p.evaluate('m=>JSON.stringify([localStorage,sessionStorage,history.state,location.href,document.cookie]).includes(m)',MARKER)
                assert not errors,errors
            def switch(alt):
                l('header .w-lang > summary').click();l('header a.language').click()
                expect(p).to_have_url(base+('/ar/' if alt else '/')+'savings/')
                expect(l('html')).to_have_attribute('lang','ar' if alt else 'en')
                privacy()
            def get(button):
                with p.expect_download()as d:button.press('Enter')
                assert not d.value.failure()
                return d.value
            def export():
                d=get(e('csv'))
                assert d.suggested_filename=='SS-Sphere-Savings-review-'+('AR'if ar else'EN')+'.csv'
                return list(csv.reader(io.StringIO(d.path().read_text(encoding='utf-8-sig'))))
            def number(key):
                text=e(key).inner_text().translate(DIGITS)
                return Decimal(text.replace('SAR','').replace('ريال','').replace(',','').strip())
            def steps(values):
                shown=[Decimal(v.translate(DIGITS).replace(',',''))for v in l('#sc-bars bdi').all_text_contents()]
                assert shown==[Decimal(str(v))for v in values] and sum(shown[:-1])==shown[-1],shown
                assert number('net')==abs(shown[-1])
                assert number('recorded')==number('prior')-shown[-1]
                bars=l('#sc-bars rect').evaluate_all('a=>a.map(n=>[+n.getAttribute("x"),+n.getAttribute("width")])')
                assert len(bars)==7 and all(0<=x<=x+w<=1000 for x,w in bars),bars
            def fit():
                cut=p.evaluate("""()=>[...document.querySelectorAll(
                    'main.sp-savings :is(input:not([hidden]),label,legend,.sc-controls button,li,dl,dt,dd,.sc-overview,.sc-field>div,svg,.sc-chart bdi)')].filter(n=>{
                    if(!n.getClientRects().length)return false;
                    const r=n.getBoundingClientRect();return r.left<-1||r.right>innerWidth+1||
                      n.matches('legend,.sc-controls button,li,dl,dd,dt,label')&&n.clientWidth&&n.scrollWidth>n.clientWidth+2
                }).map(n=>[n.id||n.localName,n.clientWidth,n.scrollWidth])""")
                assert not cut and p.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(width,ar,cut)
            assert p.goto(base+prefix+'guides/scorecards/').ok
            l('aside.practical a[href$="/savings/"]').press('Enter')
            expect(p).to_have_url(base+prefix+'savings/')
            expect(e('fallback')).to_be_hidden()
            state('scope')
            steps([10000,-2000,0,0,0,-2000,6000])
            assert number('delta')==0
            fit()
            exported=export()
            assert len(exported)==28 and exported[19][2]=='6000' and exported[23][2]=='0'
            assert exported[13][2]=='10000' and exported[14][2]=='-2000'
            assert e('result').inner_text()==exported[24][1]
            click('mixed')
            state('gap')
            steps([10000,-2000,-1400,-1300,-300,-2000,3000])
            assert number('recorded')==77000 and number('delta')==300
            e('scope').check();state('gap')
            change('ledger','٧٧٬٠٠٠٫٠١');state('gap')
            expect(e('scope')).not_to_be_checked()
            assert number('delta')==Decimal('-.01')
            change('ledger','77000')
            state('scope')
            e('scope').check()
            state('matched')
            expect(e('scope')).to_be_checked()
            switch(not ar);state('matched')
            expect(e('scope')).to_be_checked()
            steps([10000,-2000,-1400,-1300,-300,-2000,3000])
            switch(ar)
            change('ledger','')
            state('unmatched')
            report=export()
            assert report[11][2]==report[23][2]==''
            assert report[19][2]=='3000'
            change('setup','۱٬۹۹۹٫۹۹')
            steps([10000,-2000,-1400,-1300,-300,-1999.99,3000.01])
            change('ledger','76999.99')
            state('scope')
            e('scope').check();state('matched')
            with ZipFile(get(xlsx).path()) as z:
                cells=Xml.fromstring(z.read('xl/worksheets/sheet1.xml'))
                assert Decimal(cells.find(".//{*}c[@r='C20']/{*}v").text)==Decimal('3000.01')
                assert not cells.findall('.//{*}f')
            change('other','801')
            state('invalid')
            expect(e('scope')).not_to_be_checked()
            expect(e('scope')).to_be_disabled()
            expect(e('csv')).to_be_disabled()
            expect(xlsx).to_be_disabled()
            expect(e('bars')).to_be_hidden()
            expect(e('net')).to_be_hidden()
            click('review')
            expect(e('other')).to_be_focused()
            expect(e('other')).to_have_attribute('aria-invalid','true')
            change('other',0);click('correct');expect(e('outside')).to_be_focused()
            change('other',800);click('review');expect(e('contract')).to_be_focused()
            change('other',100);change('base','0.001');click('review');expect(e('base')).to_be_focused()
            change('base',MARKER);change('outside','1000000000000.01')
            state('invalid');switch(not ar);state('invalid')
            expect(e('base')).to_have_value(MARKER)
            switch(ar)
            answers.append(False);click('new');expect(e('base')).to_have_value(MARKER)
            answers.append(True);click('new')
            expect(e('base')).to_be_focused();assert all(e(k).input_value()=='' for k in KEYS)
            click('review');expect(e('base')).to_be_focused()
            for key,value in zip(KEYS,[10,10,0,0,0,0,0,0,77,77]):
                change(key,value)
            state('scope');steps([0,0,0,0,0,-77,-77])
            expect(l('main.sp-savings')).to_have_attribute('data-rise','')
            change('setup','0');change('ledger','0')
            steps([0]*7)
            for key,value in zip(KEYS,[1000000,1000000,1000000,1000000,1,10**12,10**12,10**12,10**12,4*10**12]):
                change(key,value)
            e('scope').check();state('matched')
            steps([0,0,-1000000,-999999000000,-10**12,-10**12,-3*10**12])
            fit()
            click('review')
            expect(e('title')).to_be_focused()
            assert e('title').evaluate("n=>n.getBoundingClientRect().top>=document.querySelector('header').getBoundingClientRect().bottom-1")
            click('print');assert p.evaluate('window.didPrint')==1
            p.emulate_media(media='print')
            expect(e('bars')).to_be_visible()
            expect(e('csv')).to_be_hidden()
            expect(e('net')).to_be_visible()
            p.emulate_media(media='screen')
            for w in (320,390,768,1280):
                p.set_viewport_size({'width':w,'height':780})
                p.evaluate("document.documentElement.style.fontSize='200%'")
                fit()
            answers.append(True);click('reset')
            expect(e('overview')).to_be_focused()
            state('scope')
            steps([10000,-2000,0,0,0,-2000,6000])
            assert not answers
            privacy();context.close()
            print('PASS',browser.browser_type.name,prefix,width,'waterfall, Finance, edit, mismatch, extremes, return, print, CSV, Excel',flush=True)
        for js in (True,False):
            c=browser.new_context(java_script_enabled=js)
            if js:c.route('**/*',lambda r:r.abort()if r.request.resource_type=='script'else r.continue_())
            p=c.new_page();p.goto(base+prefix+'savings/')
            expect(p.locator('#sc-fallback')).to_be_visible()
            expect(p.locator('#sc-review')).to_be_disabled()
            expect(p.locator('#sc-net')).to_be_visible()
            expect(p.locator('#sc-bars rect')).to_have_count(7)
            p.locator('#sc-method summary').click()
            expect(p.locator('#sc-method a').first).to_be_visible()
            c.close()
        print('PASS',browser.browser_type.name,prefix,'savings under blocked and disabled scripts',flush=True)

if __name__=='__main__':main(run)
