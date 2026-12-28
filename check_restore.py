"""Verify local-only audit copies, replacement confirmation, long filenames and failure states."""
from check_journeys import main
from playwright.sync_api import expect
from urllib.parse import urlsplit,unquote
import json

def history_examples(p,site,ar):
    # Browsers restore different subsets of form values. Check what is
    # actually in the fields against what the visitor can act on.
    import csv,io,re
    loc=p.locator
    def read(selector):
        s=loc(selector).inner_text().translate(str.maketrans('٠١٢٣٤٥٦٧٨٩٬٫','0123456789,.'))
        return re.findall(r'\d+(?:\.\d+)?',s.replace(',',''))
    def back(slug):
        here=site+slug+'/'
        p.goto(site+'about/')
        p.go_back(wait_until='commit')
        p.wait_for_url(here,wait_until='commit')
        expect(loc('main [data-sp-pending]')).to_have_count(0)
        p.evaluate("""async()=>{await document.fonts.ready;await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));}""")
        assert p.url==here
    p.set_default_timeout(12000)
    p.goto(site+'audit/')
    loc('#au-refund').select_option('1')
    assert read('#au-balance')==['48000']
    back('audit')
    expect(loc('#au-refund')).to_be_enabled()
    expected={'0':'18000','1':'48000'}[loc('#au-refund').input_value()]
    assert read('#au-balance')==[expected]
    p.goto(site+'desk/')
    loc('#dk-amounts').fill('300\n700')
    loc('#dk-picker').select_option(index=1)
    loc('#dk-a').fill('30')
    loc('#dk-b').fill('60')
    assert read('#dk-percent')==['50']
    back('desk')
    expect(loc('#dk-amounts')).to_be_enabled()
    values=list(map(int,loc('#dk-amounts').input_value().split()))
    top=100*max(values)//sum(values)
    assert read('#dk-total')==list(map(str,[top,sum(values),len(values)]))
    numerator,denominator=[int(loc('#dk-'+k).input_value())for k in 'ab']
    assert abs(float(read('#dk-percent')[0])-100*numerator/denominator)<=.01
    title=loc('#dk-picker').evaluate('n=>n.selectedOptions[0].textContent.trim()')
    assert title==loc('#dk-name').text_content().strip()
    with p.expect_download()as ev:loc('#dk-metriccsv').click()
    table=list(csv.reader(io.StringIO(ev.value.path().read_text('utf-8-sig'))))
    assert table[1][:3]==[title,str(numerator),str(denominator)]
    p.goto(site+'savings/')
    loc('#sc-base').fill('١١٠'if ar else '110')
    loc('#sc-scope').check()
    back('savings')
    expect(loc('#sc-base')).to_be_enabled()
    if loc('#sc-scope').is_checked():
        assert loc('#sc-base').input_value()in ('110','١١٠')
    p.goto(site+'lines/')
    loc('#bl-limit1').check()
    assert float(read('#bl-total')[0])==3050
    back('lines')
    expect(loc('#bl-limit1')).to_be_enabled()
    maximum=int(loc('[name="bl-limit"]:checked').input_value())
    assert float(read('#bl-total')[0])==(3050 if maximum==1 else 2990)
    p.goto(site+'allocation/')
    loc('#al-gate0').select_option('pending')
    expect(loc('#al-save')).to_be_disabled()
    back('allocation')
    expect(loc('#al-save')).to_be_disabled()
    expect(loc('#al-actions')).to_be_hidden()
    assert loc('#al-gate0').input_value()=='pending'
    print('PASS history','ar'if ar else'en','refund, supplier shares, KPI, exported title, scope, supplier count and eligibility',flush=True)

def suite(browser,origin):
    for prefix in ['/','/ar/']:
        ar=prefix=='/ar/'
        name=('نسخة-تدقيق-تجريبية-' if ar else 'sample-audit-')+'SyntheticQ45-'+'0123456789'*9+'.json'
        c=browser.new_context(reduced_motion='reduce',service_workers='block',accept_downloads=True)
        errors=[]
        def guard(r):
            if (r.request.method!='GET' or r.request.post_data or not r.request.url.startswith(origin+'/')
                or 'SyntheticQ45' in unquote(r.request.url)):
                errors.append(urlsplit(r.request.url).path)
                return r.abort()
            return r.continue_()
        c.route('**/*',guard)
        p=c.new_page()
        p.set_default_timeout(5400)
        p.on('pageerror',lambda e:errors.append(str(e)))
        l=p.locator
        p.goto(origin+prefix+'audit/')
        def read():
            with p.expect_download() as ev:l('#au-json').click()
            return json.loads(ev.value.path().read_text(encoding='utf-8-sig'))
        empty=read()
        saved=json.loads(json.dumps(empty))
        saved['data']['B21'][:3]=['2','E21','SyntheticQ45']
        def choose(n,raw):
            with p.expect_file_chooser() as fc:l('#au-choose').press('Enter')
            fc.value.set_files({'name':n,'mimeType':'application/json','buffer':raw})
            expect(l('#au-name')).to_have_text(n)
            expect(l('#au-loaded')).to_have_text('')
        l('.au-restore summary').press('Enter')
        expect(l('#au-choose')).to_be_visible()
        expect(l('#au-file')).to_be_hidden()
        choose(name,json.dumps(saved).encode())
        for w in [320,390,768,1280]:
            for zoom in [100,200]:
                p.set_viewport_size({'width':w,'height':740})
                assert p.evaluate("""async zoom=>{
                  document.documentElement.style.fontSize=zoom+'%'; await document.fonts.ready;
                  await new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(done))));
                  const x=document.querySelector('#au-name'),box=x.getBoundingClientRect();
                  const limit=document.documentElement.clientWidth;
                  return document.documentElement.scrollWidth<=limit+1&&box.width>0&&box.right<=limit+1&&box.left>=-1&&x.scrollWidth<=x.clientWidth+1
                }""",zoom),(w,zoom)
        p.evaluate("document.documentElement.style.fontSize=''")
        l('#au-load').click()
        expect(l('#au-progress')).to_have_js_property('value',1)
        assert read()==saved
        for filename,raw in [('invalid.json',b'{"records"'),('blank.json',b'{}'),('large.json',b' '*1000001),
                             ('type.json',json.dumps({**saved,'data':{**saved['data'],'B21':['2']}}).encode())]:
            choose(filename,raw)
            l('#au-load').click()
            expect(l('#au-loaded')).to_contain_text('بقيت' if ar else 'kept')
            assert read()==saved
        choose('empty.json',json.dumps(empty).encode())
        for accept in [False,True]:
            answered=[]
            def process(dialog):
                answered.append(dialog.type)
                dialog.accept() if accept else dialog.dismiss()
            p.once('dialog',process)
            l('#au-load').click()
            expect(l('#au-progress')).to_have_js_property('value',0 if accept else 1)
            assert read()==(empty if accept else saved)
            assert answered==['confirm']
        assert 'SyntheticQ45' not in p.evaluate('JSON.stringify([location.href,history.state,sessionStorage,localStorage])')
        history_examples(p,origin+prefix,ar)
        assert not errors,errors
        print('PASS',browser.browser_type.name,prefix,'8 layouts, long filename, restore, four invalid copies, cancel and replace',flush=True)
        c.close()
if __name__=='__main__':main(suite)
