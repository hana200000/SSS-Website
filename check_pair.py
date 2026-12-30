"""Two-file boundary tests. Reject changed or incomplete inputs before touching a comparison."""
from check_journeys import main
from playwright.sync_api import expect
from urllib.parse import unquote
from zipfile import ZipFile

DIGITS=str.maketrans('٠١٢٣٤٥٦٧٨٩٫٬','0123456789.,')
FIRST='MR738A\tEAST14\t20\t100.01\t1.21\t2001.41\tARRIVE_BY\t9'
SECOND='MR738B\tWEST5\t20\t100.09\t0\t2001.80\tARRIVE_BY\t8'
SOURCE=FIRST+'\n'+SECOND
SENTINEL='MR738A'
def run(browser,origin):
    for prefix in ['/','/ar/']:
        other='/ar/' if prefix=='/' else '/'
        for w in [320,1440]:
            errors=[];dialogs=[];accept=True
            c=browser.new_context(reduced_motion='reduce',viewport={'width':w,'height':778},service_workers='block')
            def guard(r):
                req=r.request
                if (req.method!='GET' or req.post_data or not req.url.startswith(origin+'/') or
                    any(key in unquote(req.url) for key in [SENTINEL,'EAST14','WEST5','100.01'])):
                    errors.append(req.method+' '+req.url[:80])
                    return r.abort()
                return r.continue_()
            c.route('**/*',guard)
            p=c.new_page()
            p.set_default_timeout(8500)
            p.on('pageerror',lambda e:errors.append(str(e)[:140]))
            def reply(d):
                dialogs.append(d.message)
                d.accept() if accept else d.dismiss()
            p.on('dialog',reply)
            l=p.locator;v=lambda k:l('#vr-'+k);d=lambda k:l('#ssd-'+k)
            def read(k):return d(k).input_value().translate(DIGITS)
            def expand(e):
                if not e.evaluate("e=>e.open"):e.locator(':scope > summary').press('Enter')
            def clean():
                text=p.evaluate("""()=>JSON.stringify([location.href,history.state,localStorage,sessionStorage,document.cookie,
                    ...Array.from(document.querySelectorAll('a'),a=>a.href)])""")
                for key in [SENTINEL,'EAST14','WEST5','100.01']:assert key not in text
                assert not errors,errors
            def download():
                with p.expect_download() as file:v('pair-save').click()
                assert file.value.suggested_filename=='SS-Sphere-comparison.tsv'
                data=file.value.path().read_bytes()
                assert data.startswith(b'\xef\xbb\xbf')
                lines=data.decode('utf-8-sig').splitlines()
                assert len(lines)==3 and all(len(s.split('\t'))==10 for s in lines)
                return data
            def supply(data):
                with p.expect_file_chooser() as handle:d('pick-pair').click()
                handle.value.set_files({'name':'test.tsv','mimeType':'text/tab-separated-values','buffer':data})
            def fit():
                p.evaluate('async()=>{await document.fonts.ready;for(let i=0;i<4;i++)await new Promise(requestAnimationFrame)}')
                assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                bad=p.evaluate("""()=>[...document.querySelectorAll('#vr-pair button,#vr-pair a,#ssd-pair button,#ssd-pair summary,#ssd-pair p,.ss-file-offer')].filter(e=>{
                   const a=e.getBoundingClientRect();return a.height&&(a.left< -1||a.right>innerWidth+1||e.scrollWidth>e.clientWidth+2);
                }).map(e=>e.id||e.className)""")
                assert not bad,(prefix,w,bad)
            p.goto(origin+prefix+'verify/')
            expand(v('pair'))
            expect(v('pair-save')).to_be_hidden()
            v('repair').click()
            expand(v('pair'))
            expect(v('pair-save')).to_be_hidden()
            v('pair-sample').click()
            expect(v('pair-save')).to_be_enabled()
            sample=download()
            assert b'EXAMPLE' in sample
            fit()
            expand(v('setup'))
            v('source').fill(SOURCE);v('draft').fill(SECOND+'\n'+FIRST)
            v('due').fill('٩')
            expect(v('pair-save')).to_be_disabled()
            v('check').click()
            expand(v('pair'))
            data=download()
            assert b'ENTERED' in data and data.index(b'EAST14')<data.index(b'WEST5')
            clean()
            source_page=p
            with c.expect_page() as opened:v('pair-open').click()
            p=opened.value
            p.set_default_timeout(8500)
            p.on('dialog',reply)
            p.on('pageerror',lambda e:errors.append(str(e)[:140]))
            l=p.locator
            assert source_page.locator('#vr-source').input_value()==SOURCE
            expect(p).to_have_url(origin+prefix+'decision/#decision')
            d('Aprice').fill('82')
            expand(d('pair'))
            # Failure must preserve the buyer's existing comparison.
            for invalid in [data.replace(b'2001.41',b'2001.42'),data.replace(b'ARRIVE_BY',b'SHIP_BY'),
                            b'',b'\xff',b'0'*2049,data.replace(b'EAST14',b'=HYPERLINK()')]:
                supply(invalid)
                expect(d('pair-status')).to_have_attribute('data-issue','true')
                expect(d('pair-preview')).to_be_hidden()
                assert read('Aprice')=='82'
            # The Excel path accepts only the same ten columns and two rows.
            pasted=data.decode('utf-8-sig').replace('\r\n','\n')
            d('pair-paste').fill(pasted.replace('2001.41','2201.41'))
            d('read-pair').click()
            expect(d('pair-preview')).to_be_hidden()
            expect(d('pair-paste')).to_have_attribute('aria-invalid','true')
            assert read('Aprice')=='82'
            d('pair-paste').fill(pasted)
            d('read-pair').click()
            expect(d('pair-rows')).to_contain_text(SENTINEL)
            assert read('Aprice')=='82'
            d('pair-paste').fill(pasted+'extra')
            expect(d('pair-preview')).to_be_hidden()
            d('pair-paste').fill(pasted)
            d('read-pair').click()
            d('cancel-pair').click()
            expect(d('pair-paste')).to_be_focused()
            clean()
            supply(sample)
            expect(d('pair-preview')).to_be_visible()
            expect(d('pair-paste')).to_be_empty()
            expect(d('pair-rows')).to_contain_text('DEMO-X1')
            d('cancel-pair').click()
            expect(d('pick-pair')).to_be_focused()
            assert read('Aprice')=='82'
            supply(data)
            expect(d('pair-rows')).to_contain_text(SENTINEL)
            d('Aprice').fill('80')
            expect(d('pair-preview')).to_be_hidden()
            expect(d('pair-rows')).to_be_empty()
            # Cancel an in-flight read by editing a price.
            p.evaluate("""()=>{const original=File.prototype.arrayBuffer;
             File.prototype.arrayBuffer=function(){
               File.prototype.arrayBuffer=original;
               return new Promise((res,rej)=>window.finishRead=()=>original.call(this).then(res,rej))
             }}""")
            supply(data)
            p.wait_for_function("typeof window.finishRead==='function'")
            d('Aprice').fill('76')
            p.evaluate("()=>window.finishRead()")
            expect(d('pair-preview')).to_be_hidden()
            assert read('Aprice')=='76'
            supply(data)
            expect(d('pair-rows')).to_contain_text('WEST5')
            fit();clean()
            if w==320:
                p.evaluate("document.documentElement.style.fontSize='200%'")
                fit()
                p.evaluate("document.documentElement.style.fontSize=''")
            accept=False
            d('apply-pair').click()
            assert dialogs and read('Aprice')=='76'
            accept=True
            d('apply-pair').click()
            expect(d('units')).to_be_focused()
            assert [read(k)for k in ['units','ships','Aprice','Bprice','Afreight','Bfreight']]==['20','1','100.01','100.09','1.21','0.00']
            assert [read(k)for k in ['Aname','Bname','Acurrency','Bcurrency','Apass','Bpass']]==['EAST14','WEST5','SAR','SAR','','']
            for side,code in [('A','EAST14'),('B','WEST5')]:
                heads=l('legend bdi[data-label="'+side+'"]')
                expect(heads).to_have_count(5)
                assert all(code in row for row in heads.all_text_contents())
            assert not d('same').is_checked() and not d('weighted').is_checked() and d('private').is_checked()
            expect(d('export')).to_be_disabled()
            expect(d('print')).to_be_disabled()
            expect(d('paper')).to_be_empty()
            assert '0.39' in d('live').text_content().translate(DIGITS)
            clean();fit()
            l('header .w-lang > summary').click();l('header a.language').click()
            expect(l('html')).to_have_attribute('lang','ar' if prefix=='/' else 'en')
            expect(d('pair-intro')).to_be_visible()
            assert read('Aprice')=='100.01' and read('Aname')=='EAST14'
            expand(d('pair'))
            expect(d('pair')).to_contain_text(SENTINEL)
            expect(d('pair-preview')).to_be_hidden()
            d('same').check()
            d('Apass').select_option('yes');d('Bpass').select_option('no')
            expect(d('export')).to_be_disabled()
            d('Bpass').select_option('yes')
            expect(d('export')).to_be_enabled()
            with p.expect_download() as outcome:d('export').click()
            with ZipFile(outcome.value.path()) as word:
                body=word.read('word/document.xml').decode('utf8')
                assert '0.39' in body.translate(DIGITS)
                assert not any(code in body for code in (SENTINEL,'MR738B','EAST14','WEST5'))
            clean()
            d('clear').click()
            expect(d('pair-intro')).to_have_count(0)
            assert SENTINEL not in l('#decision').text_content() and not read('Aprice')
            expand(d('pair'))
            copied=sample.decode('utf-8-sig').strip().replace('\r\n','\n')
            d('pair-paste').fill(copied)
            d('read-pair').click()
            l('header .w-lang > summary').click();l('header a.language').click()
            expect(l('html')).to_have_attribute('lang','en' if prefix=='/' else 'ar')
            expect(d('pair-paste')).to_have_value(copied)
            expect(d('pair-preview')).to_be_hidden()
            d('read-pair').click()
            d('apply-pair').click()
            expect(d('pair-paste')).to_have_value('')
            expect(d('mode')).not_to_be_empty()
            expect(d('export')).to_be_disabled()
            assert read('units')=='240'
            d('demo').click()
            assert not d('pair-intro').count() and read('units')=='200'
            clean()
            c.close()
            print('PASS',browser.browser_type.name,prefix,w,'firm terms, 6 file failures, Excel paste and stale read, consent, language, privacy, anonymized DOCX and examples',flush=True)


if __name__=='__main__':main(run)
