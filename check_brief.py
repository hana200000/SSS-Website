"""Intake journey under production CSP, Word structure, no outbound payload, language transfer."""
import json, os, re, urllib.request, zipfile, io
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
from playwright.sync_api import expect
from check_journeys import main

W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
def docx(blob,ar,needle,count):
    with zipfile.ZipFile(io.BytesIO(blob))as z:
        assert z.testzip() is None
        assert set(z.namelist())=={'[Content_Types].xml','_rels/.rels','word/_rels/document.xml.rels','word/styles.xml','word/document.xml'}
        for k in z.namelist():ET.fromstring(z.read(k))
        root=ET.fromstring(z.read('word/document.xml'))
        assert not root.findall('.//'+W+'hyperlink') and not root.findall('.//'+W+'instrText')
        assert len(root.findall('.//'+W+'tr'))==count+1
        assert ''.join(root.itertext()).find(needle)!=-1
        assert all((p.find(W+'pPr/'+W+'bidi') is not None)==ar for p in root.iter(W+'p'))
        assert bool(root.findall('.//'+W+'bidiVisual'))==ar
def run(browser,base):
    links=set()
    for ar in (False,True):
        root='/ar/' if ar else '/'
        other='/' if ar else '/ar/'
        for w in (320,1440):
            c=browser.new_context(locale='ar-SA' if ar else 'en-US', viewport={'width':w,'height':808}, reduced_motion='reduce',service_workers='block')
            p=c.new_page();p.set_default_timeout(6000)
            errors=[];dialogs=[];accept=True
            marker='PRIVATE37658'
            p.on('pageerror',lambda e:errors.append(str(e)))
            def answer(d):
                dialogs.append(d.message);d.accept() if accept else d.dismiss()
            p.on('dialog',answer)
            def guard(route):
                r=route.request
                if r.method!='GET' or r.post_data or marker in r.url or not r.url.startswith(base+'/'):
                    errors.append(r.url[:130]);return route.abort()
                return route.continue_()
            c.route('**/*',guard)
            l=p.locator;e=lambda k:l('#br-'+k)
            def click(k):e(k).click()
            def export(k):
                with p.expect_download()as dl:click(k)
                return dl.value.path().read_bytes()
            def step(i):
                details=e('part-'+str(i))
                if not details.evaluate('x=>x.open'):details.locator('summary').click()
            def advance(i):
                l('[data-br-next="'+str(i)+'"]').click()
                expect(e('part-'+str(i)).locator('summary') if i<4 else e('title')).to_be_focused()
            def fits():
                assert p.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
            def observe(path):
                targets=e('route').locator('a').evaluate_all('a=>a.map(x=>x.getAttribute("href"))')
                assert root+path in targets and all(t.startswith(root) for t in targets),targets
                links.update(targets);fits()
            p.goto(base+root+'brief/')
            expect(e('kind')).to_be_enabled()
            assert e('save').is_disabled() and e('word').is_disabled() and e('print').is_disabled()
            assert e('fallback').is_hidden()
            observe('templates/#scope')
            click('example');expect(e('sample')).to_have_value('yes')
            observe('templates/#rfq');observe('allocation/')
            doc=export('word')
            docx(doc,ar,'٤٠٠' if ar else '400',4)
            if w==1440 and os.getenv('BRIEF_PROOF'):
                out=Path(os.environ['BRIEF_PROOF']);out.mkdir(parents=True,exist_ok=True)
                (out/('brief-'+('AR' if ar else 'EN')+'.docx')).write_bytes(doc)
            l('header .w-lang > summary').click();l('header .language').click()
            expect(p).to_have_url(base+other+'brief/')
            expect(e('goal')).to_have_value(re.compile('400' if ar else '٤٠٠'))
            l('header .w-lang > summary').click();l('header .language').click();expect(p).to_have_url(base+root+'brief/')
            expect(e('sample')).to_have_value('yes')
            e('days').fill('1.2')
            expect(e('days')).to_have_attribute('aria-invalid','true')
            assert e('word').is_disabled() and e('save').is_disabled()
            l('[data-br-next="2"]').click()
            expect(e('days')).to_be_focused()
            e('days').fill('۳٬۶۵۰')
            expect(e('save')).to_be_enabled()
            e('days').fill('٠')
            expect(e('snapshot')).to_contain_text('اليوم' if ar else 'Today')
            value=marker+' <img src=x onerror=BAD()> & " ٣٧٥ "'
            e('goal').fill(value)
            assert e('snapshot').locator('img').count()==0
            advance(2)
            e('scope').select_option('open');observe('templates/#scope')
            e('scope').select_option('defined');e('supply').select_option('unknown');observe('workbooks/#rfi')
            e('supply').select_option('one');observe('workbooks/#risk-register')
            e('access').check();e('recurring').check()
            observe('audit/#register');observe('lab/#cost');observe('guides/continuity/')
            advance(3)
            expect(l('.br-proof:visible')).to_have_count(7)
            e('need').check();e('backup').check()
            step(1);e('kind').select_option('renew');observe('renewal-memo/')
            assert not e('need').is_checked() and not e('backup').is_checked()
            step(3);expect(l('.br-proof:visible')).to_have_count(8)
            for k in ('need','money','method','expiry','sole','backup','data','cost'):e(k).check()
            advance(4);expect(e('state')).to_have_text('للمراجعة' if ar else 'For review')
            doc=export('word');docx(doc,ar,value,8)
            if w==1440 and os.getenv('BRIEF_PROOF'):
                (out/('all-'+('AR' if ar else 'EN')+'.docx')).write_bytes(doc)
            saved=export('save')
            data=json.loads(saved)
            assert set(data)=={'fields','version'} and data['fields']['goal']==value
            assert set(data['fields'])=={'kind','goal','test','days','scope','supply','critical','access','recurring'}
            if browser.browser_type.name=='chromium':
                p.emulate_media(media='print')
                expect(e('gaps').locator('.br-print-only').first).to_be_visible()
                expect(e('fields')).to_be_hidden()
                expect(e('snapshot')).to_be_visible()
                p.emulate_media(media='screen')
            l('header .w-lang > summary').click();l('header .language').click();expect(p).to_have_url(base+other+'brief/')
            expect(e('goal')).to_have_value(value);expect(e('data')).to_be_checked()
            assert not p.evaluate('m=>JSON.stringify([localStorage,sessionStorage,history.state,location.href]).includes(m)',marker)
            step(1);e('kind').select_option('service')
            step(2);e('supply').select_option('several')
            assert other+'workbooks/#rfp' in e('route').locator('a').evaluate_all('a=>a.map(x=>x.getAttribute("href"))')
            step(1);e('goal').fill('x'*180);fits()
            def load(content):
                e('file').set_input_files({'name':'copy.json','mimeType':'application/json','buffer':content})
            for bad in (b'{',b'a'*16385,b'\xff',saved.replace(b'"renew"',b'"invalid"'),saved.replace(b'"fields": {',b'"fields": {"need":true,')):
                e('test').fill('Validated')
                load(bad)
                expect(e('file-note')).to_contain_text('Select' if ar else 'اختر')
                expect(e('goal')).to_have_value('x'*180)
                e('test').fill('Check')
            accept=False;click('clear');expect(e('goal')).to_have_value('x'*180)
            with p.expect_event('dialog'):load(saved)
            expect(e('goal')).to_have_value('x'*180)
            accept=True
            with p.expect_file_chooser()as fc:click('open')
            fc.value.set_files({'name':'copy.json','mimeType':'application/json','buffer':saved})
            expect(e('goal')).to_have_value(value)
            expect(e('file-note')).to_contain_text('restored' if ar else 'استُعيد')
            for k in ('need','money','method','expiry','sole','backup','data','cost'):assert not e(k).is_checked()
            assert len(dialogs)==3,dialogs
            click('clear')
            expect(e('kind')).to_have_value('')
            expect(e('word')).to_be_disabled()
            assert not errors,errors
            c.close()
            print('PASS',browser.browser_type.name,root,w,'6 routes, 8 checks, EN/AR switches, JSON, DOCX, bad files, no traffic',flush=True)
        for js in (False,True):
            c=browser.new_context(java_script_enabled=js)
            p=c.new_page()
            if js:c.route('**/*',lambda r:r.abort() if r.request.resource_type=='script' else r.continue_())
            p.goto(base+root+'brief/')
            expect(p.locator('#br-fallback a')).to_be_visible()
            expect(p.locator('#br-example')).to_be_disabled()
            expect(p.locator('#br-goal')).to_be_disabled()
            c.close()
    for path in sorted(links):
        endpoint=urlsplit(path)
        with urllib.request.urlopen(base+endpoint.path,timeout=5) as resp:
            assert resp.status==200
            if endpoint.fragment:assert 'id="'+endpoint.fragment+'"' in resp.read().decode('utf8'),path
    print('PASS',len(links),'live follow-ups, no-script and denied-script recovery',flush=True)
if __name__=='__main__':main(run)
