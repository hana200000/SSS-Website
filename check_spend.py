"""Local spend reconciliation, status, keyboard, privacy and recovery gates."""
from check_journeys import main,expect
from features.spend import SAMPLE,HEADER
import csv,io

def num(s):
    return s.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩٬٫٪','0123456789,.%')).replace(',','')

def check(browser,base):
    for prefix,paired in [('/','/ar/'),('/ar/','/')]:
        for width in (320,1440):
            problems=[];confirmations=[];accept=False
            c=browser.new_context(reduced_motion='reduce',viewport={'width':width,'height':820},
                locale='ar-SA' if prefix=='/ar/' else 'en-US',service_workers='block')
            private='NOVENDOR47'
            def guard(route):
                req=route.request
                if req.method=='GET' and not req.post_data and req.url.startswith(base+'/') and private not in req.url:
                    return route.continue_()
                problems.append('unexpected request')
                route.abort()
            def answer(d):
                confirmations.append(d.message)
                d.accept() if accept else d.dismiss()
            c.route('**/*',guard)
            c.add_init_script("""Object.defineProperty(navigator,'clipboard',{value:{writeText:async s=>{window.dump=s}}});
                 window.print=()=>{window.didPrint=true;window.dispatchEvent(new Event('beforeprint'));window.dispatchEvent(new Event('afterprint'))};""")
            p=c.new_page()
            p.on('dialog',answer)
            p.on('pageerror',lambda e:problems.append(str(e)))
            p.set_default_timeout(8500)
            p.goto(base+prefix+'spend/')
            l=p.locator
            el=lambda k:l('#sa-'+k)
            def fit():
                faults=p.evaluate("""async()=>{document.documentElement.getBoundingClientRect();await document.fonts.ready;
                  for(let i=0;i<4;i++)await new Promise(requestAnimationFrame);
                  let failed=[...document.querySelectorAll('main.sp [id^="sa-"] :is(button,input,summary,a),.sa-hero,.sa-panel,.sa-trans,dialog[open]')].filter(e=>{
                      if(!e.getClientRects().length)return false;
                      const r=e.getBoundingClientRect();
                      return r.left < -1 || r.right > innerWidth+1 || (e.matches('button,input,summary') && r.height<24);
                  }).map(e=>[e.id,e.tagName,e.textContent.slice(0,20)]);
                  if(document.documentElement.scrollWidth>innerWidth+1)failed.push('page');
                  return failed.slice(0,6);
                }""")
                assert not faults,(prefix,width,faults)
            def download(key):
                with p.expect_download() as got:el(key).click()
                value=got.value
                assert value.suggested_filename.endswith('.csv')
                data=value.path().read_bytes()
                assert data.startswith(b'\xef\xbb\xbf')
                return data,list(csv.reader(io.StringIO(data.decode('utf-8-sig'))))
            def upload(data):
                el('file').set_input_files(dict(name='masked.csv',mimeType='text/csv',buffer=data))
            def section():
                if not el('source').is_visible():el('edit').locator('summary').first.click()
            def category(k):
                el('categories').locator('summary').click()
                l('[data-category="'+k+'"]').click()
            def noleak():
                assert private not in p.url and not p.evaluate("""k=>JSON.stringify([history.state,localStorage,sessionStorage,
                 ...Array.from(document.links,l=>l.href)]).includes(k)""",private)
                assert not problems,problems
            expect(el('report')).to_be_visible()
            assert '1000000' in num(el('eligible').text_content())
            assert '66%' in num(el('coverage').inner_text()) and '86%' in num(el('coverage').inner_text())
            assert '190000' in num(el('summary').inner_text())
            claim='التغطية حسب الجدول' if prefix=='/ar/' else 'marked covered'
            basis='لا تفحص الأداة العقود.' if prefix=='/ar/' else 'This tool does not inspect contracts.'
            assert claim in el('label').inner_text()
            assert basis in el('coverage').inner_text()
            p.emulate_media(media='print')
            try:
                expect(el('coverage')).to_be_visible()
                assert basis in el('coverage').inner_text()
            finally:
                p.emulate_media(media='screen')
            expect(el('combine')).to_be_checked()
            assert '57%' in num(l('.sa-rank strong').first.text_content())
            assert l('#sa-meter rect').evaluate_all("els=>els.map(e=>Number(e.getAttribute('width')))")==[6600,2000,1400]
            action=l('.sa-rank').first
            action.focus()
            p.keyboard.press('Enter')
            expect(el('detail')).to_be_focused()
            expect(l('.sa-trans')).to_have_count(4)
            assert '570000' in num(el('context').inner_text())
            l('#sa-tags [data-key=U]').focus()
            p.keyboard.press('Enter')
            expect(l('.sa-trans')).to_have_count(2)
            expect(l('#sa-tags [data-key=U]')).to_be_focused()
            assert '200000' in num(el('context').inner_text())
            action=l('#sa-tags [data-key=X]')
            action.click()
            expect(l('.sa-trans')).to_have_count(1)
            el('combine').uncheck()
            assert '39%' in num(l('.sa-rank strong').first.inner_text())
            el('target').fill('101')
            expect(el('report')).to_be_hidden()
            expect(el('target')).to_have_attribute('aria-invalid','true')
            el('target').fill('٨٦٫٠١')
            assert '100' in num(el('summary').inner_text())
            el('target').fill('85')
            fit()
            category('PACK')
            assert '570000' in num(el('eligible').text_content())
            p.locator('a.language:visible').first.click()
            expect(p).to_have_url(base+paired+'spend/')
            expect(el('choice')).to_have_text('PACK')
            expect(el('combine')).not_to_be_checked()
            expect(el('target')).to_have_value('85')
            analysis_bytes,analysis=download('csv')
            assert analysis[0][1]=='PACK'
            assert analysis[9][0] in ('Eligible','داخل النطاق')
            assert int(analysis[9][1])==570000
            assert analysis[10][0]==('التغطية حسب الرموز المدخلة' if paired=='/ar/' else 'Coverage from entered codes')
            partner_basis='لا تفحص الأداة العقود.' if paired=='/ar/' else 'This tool does not inspect contracts.'
            assert any(partner_basis in cell for row in analysis for cell in row)
            assert [x[2] for x in analysis[-2:]]==['390000','180000']
            raw,allrows=download('rows')
            assert len(allrows)==10 and allrows[0]==HEADER.split('\t')
            assert [r[-1]for r in allrows[1:]]==[r.split('\t')[-1] for r in SAMPLE.splitlines()]
            section()
            upload(raw)
            expect(el('choice')).not_to_have_text('PACK')
            expect(l('.sa-trans')).to_have_count(9)
            p.locator('a.language:visible').first.click()
            expect(p).to_have_url(base+prefix+'spend/')
            # An imported file is a worksheet, even if its values match the example.
            el('new').click()
            assert confirmations and el('report').is_visible()
            accept=True
            el('new').click()
            accept=False
            expect(el('source')).to_be_focused()
            expect(el('report')).to_be_hidden()
            p.emulate_media(media='print')
            expect(l('.sa-print-wait')).to_be_visible()
            p.emulate_media(media='screen')
            el('add').click()
            expect(el('dialog')).to_be_visible()
            expect(el('cell0')).to_be_focused()
            el('commit').click()
            expect(el('cell0')).to_have_attribute('aria-invalid','true')
            for j,value in [(0,'R1'),(1,private),(2,'?'),(3,'EQUIP'),(5,'١٬٢٣٤٫٥٦')]:
                el('cell'+str(j)).fill(value)
            fit()
            el('commit').click()
            expect(el('dialog')).to_be_hidden()
            assert '1234.56' in num(el('eligible').inner_text())
            el('run').click()
            l('.sa-trans button').first.click()
            el('cell4').select_option('C')
            el('commit').click()
            assert '100%' in num(el('coverage').inner_text())
            assert claim in el('label').inner_text() and basis in el('coverage').inner_text()
            assert ('تحقق' in el('summary').inner_text() if prefix=='/ar/' else 'Check' in el('summary').inner_text())
            l('.sa-trans button').first.click()
            el('delete').click()
            assert confirmations and el('dialog').is_visible()
            p.keyboard.press('Escape')
            expect(el('dialog')).to_be_hidden()
            el('prompt').locator('summary').click()
            el('copy').click()
            assert p.evaluate('window.dump')==el('copytext').text_content()
            assert private not in p.evaluate('window.dump') and '1234' not in p.evaluate('window.dump')
            el('print').click()
            assert p.evaluate('window.didPrint')
            noleak()
            section()
            saved=el('source').input_value()
            for bad in (b'bad,columns',b'\xff\xff\xfe',b'*'*524289):
                el('file-msg').evaluate("n=>n.textContent=''")
                upload(bad)
                expect(el('file-msg')).not_to_be_empty()
                assert el('source').input_value()==saved
                expect(el('report')).to_be_visible()
            el('clear').click()
            assert el('source').input_value()==saved and len(confirmations)>=2
            el('source').fill(saved+'\nR1,B,?,EQUIP,C,1')
            expect(el('report')).to_be_hidden()
            # A language change must not turn edited text into an approved result.
            l('a.language:visible').first.click()
            expect(p).to_have_url(base+paired+'spend/')
            expect(el('report')).to_be_hidden()
            assert private in el('source').input_value()
            el('run').click()
            expect(el('alert')).to_be_focused()
            el('alert').locator('button').first.click()
            expect(el('source')).to_be_focused()
            assert el('source').evaluate("e=>e.value.slice(e.selectionStart,e.selectionEnd)")=='R1,B,?,EQUIP,C,1'
            noleak()
            accept=True
            el('source').fill('X1,G,-,OPS,X,5')
            el('run').click()
            expect(el('map-title')).to_be_focused()
            el('map-apply').click()
            assert '%' not in num(el('coverage').inner_text())
            assert 'N/A' in str(download('csv')[1])
            el('new').click()
            el('source').fill('\n'.join(f'ROW{i},S{i},-,CAT,C,{i+1}' for i in range(21)))
            el('run').click()
            expect(el('map-title')).to_be_focused()
            el('map-apply').click()
            expect(l('.sa-trans')).to_have_count(10)
            el('next-lines').click()
            el('next-lines').click()
            expect(l('.sa-trans')).to_have_count(1)
            expect(el('prev-lines')).to_be_focused()
            assert 'ROW20' in el('table').inner_text()
            el('next').click()
            second=el('ranks').inner_text()
            p.emulate_media(media='print')
            expect(l('.sa-print-wait')).to_be_hidden()
            assert 'CSV' in el('filter-note').inner_text() and '5' in num(el('filter-note').inner_text())
            p.emulate_media(media='screen')
            el('print').click()
            assert second==el('ranks').inner_text()
            for _ in range(3):el('next').click()
            expect(el('back')).to_be_focused()
            expect(l('.sa-rank')).to_have_count(1)
            l('.sa-trans button').first.click()
            el('delete').click()
            expect(el('dialog')).to_be_hidden()
            assert 'ROW20' not in el('source').input_value()
            fit()
            el('demo').click()
            expect(el('source')).to_have_value(HEADER+'\n'+SAMPLE)
            expect(el('combine')).to_be_checked()
            # The rate can round to the target while the codes still fall short by one halala.
            below='أقل من' if paired=='/ar/' else 'under'
            expect(el('target')).to_have_value('85')
            for covered,uncertain,other,low,high,gap,residual in [
                ('8499.99',None,'1500.01','<85','<85','0.01','0.01'),
                ('8500',None,'1500','85','85','0','0'),
                ('8500.01',None,'1499.99','85','85','0','0'),
                ('8499.99','0.01','1500','<85','85','0.01','0'),
                ('8450','49.99','1500.01','84.5','<85','50','0.01')]:
                rows=['R1,A,-,OPS,C,'+covered,'R2,B,-,OPS,O,'+other]
                if uncertain:rows.append('R3,D,-,OPS,U,'+uncertain)
                upload(('REF,SUPPLIER,GROUP,CATEGORY,COVER,SAR\n'+'\n'.join(rows)+'\n').encode())
                expect(l('.sa-trans')).to_have_count(len(rows))
                expect(l('.sa-trans').first).to_contain_text('R1')
                p.wait_for_function("()=>document.querySelector('#sa-source').value.includes('"+covered+"') && document.querySelector('#sa-source').value.includes('"+other+"')")
                rates=download('csv')[1]
                assert [rates[i][1] for i in (10,11,14,15)]==[low,high,gap,residual],rates[10:16]
                for key in ['label','coverage']:
                    line=num(el(key).inner_text()).lower()
                    assert (below+' 85%' in line)==('<85' in (low,high)),line
                assert (below+' 85%' in num(el('parts').inner_text()).lower())==(low=='<85')
                if '0.01' in (gap,residual):assert '0.01' in num(el('summary').inner_text())
                fit()
            el('demo').click()
            expect(el('source')).to_have_value(HEADER+'\n'+SAMPLE)
            if width==320:
                p.evaluate("document.documentElement.style.fontSize='200%'")
                fit()
            noleak()
            c.close()
            print('PASS',browser.browser_type.name,prefix,width,'ledger, target, ownership, credits, drilldown, row edits, local files, RTL, privacy, print and CSV',flush=True)
        for js in (True,False):
            c=browser.new_context(java_script_enabled=js,viewport={'width':320,'height':760},service_workers='block')
            def guarded(r):
                if '/v/sp-' in r.request.url and r.request.url.endswith('.js'):return r.abort()
                return guard(r)
            c.route('**/*',guarded)
            p=c.new_page()
            p.goto(base+prefix+'spend/')
            expect(p.locator('#sa-fallback')).to_be_visible()
            expect(p.locator('#sa-run')).to_be_disabled()
            expect(p.locator('#sa-report')).to_be_hidden()
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
            c.close()
        print('PASS',prefix,'worked example with blocked and disabled JavaScript',flush=True)


if __name__=='__main__':
    main(check)
