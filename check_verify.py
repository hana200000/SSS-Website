"""Verify source/draft comparison, delivery gates, local privacy and keyboard workflows."""
from check_journeys import main
from playwright.sync_api import expect
import csv, io, re

TRANS=str.maketrans('٠١٢٣٤٥٦٧٨٩٫٬','0123456789.,')
def run(browser,base):
    for prefix in ('/','/ar/'):
        ar=prefix=='/ar/'
        for w in (320,1440):
            c=browser.new_context(reduced_motion='reduce',viewport={'width':w,'height':810},locale='ar-SA' if ar else 'en-US',service_workers='block')
            marker='PRIVATE730018'
            errors=[];dialogs=[];okay=True
            def guard(route):
                r=route.request
                if not r.url.startswith(base+'/') or r.method!='GET' or r.post_data or marker in r.url:
                    errors.append(r.url[:105]);return route.abort()
                return route.continue_()
            def answer(d):
                dialogs.append(d.message)
                d.accept() if okay else d.dismiss()
            c.route('**/*',guard)
            # Test a copy action without writing to the system clipboard.
            c.add_init_script("""Object.defineProperty(navigator,'clipboard',{value:{writeText:async s=>{window.qaCopy=s;}}});""")
            p=c.new_page();p.set_default_timeout(7500)
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('dialog',answer)
            p.goto(base+prefix+'verify/')
            l=p.locator;e=lambda key:l('#vr-'+key)
            def numbers():return [int(v.translate(TRANS)) for v in l('#vr-metrics strong').all_text_contents()]
            def export():
                with p.expect_download() as dl:e('export').click()
                return list(csv.reader(io.StringIO(dl.value.path().read_bytes().decode('utf-8-sig'))))
            def fits():
                assert p.evaluate('''()=>document.documentElement.scrollWidth<=innerWidth+1&&
                    [...document.querySelectorAll('.vr-issue,.vr-entry summary,.vr-entry a,.vr-tint button,.vr-panel label,.vr-form input,dialog[open]')].every(n=>{
                      if(!n.getClientRects().length)return true;
                      const r=n.getBoundingClientRect();return r.left>=-1&&r.right<=innerWidth+1
                    })'''),(prefix,w)
            def open_setup():
                if not e('setup').evaluate('d=>d.open'):e('setup').locator('summary').press('Enter')
            def fill_row(values):
                for j,v in enumerate(values):
                    cell=e('cell'+str(j))
                    if j==6:cell.select_option(v)
                    else:cell.fill(v)
            expect(e('report')).to_be_visible()
            assert numbers()==[3,0,1,1],numbers()
            expect(l('.vr-entry')).to_have_count(2)
            expect(l('.vr-issue')).to_have_count(4)
            text=e('findings').inner_text().translate(TRANS)
            assert all(x in text for x in ['QA-P2','QB-P3','35,200','37,400','10','12'])
            fits()
            rows=export()
            assert len(rows)==18 and any(r[2:4]==['35200.00','37400.00'] and r[6]=='35200.00' for r in rows)
            assert any(r[2:4]==['MAY_SHIP','ARRIVE_BY'] for r in rows)
            e('repair').click()
            assert numbers()==[0,0,0,1]
            expect(l('.vr-message')).to_have_count(1)
            e('demo').click();assert numbers()==[3,0,1,1]
            e('new').click()
            expect(e('due')).to_be_focused();e('due').fill('١٠')
            e('add-source').click()
            expect(e('dialog')).to_be_visible()
            expect(e('cell0')).to_be_focused()
            p.keyboard.press('Escape');expect(e('dialog')).to_be_hidden()
            expect(e('source')).to_have_value('')
            e('add-source').press('Enter')
            case=[marker,'A','٣٠٠','١١٠','۲٬۲۰۰','٣٥٢٠٠','ARRIVE_BY','10']
            fill_row(case)
            e('cell2').fill('1.5')
            e('commit').click();expect(e('cell2')).to_be_focused()
            expect(e('cell2')).to_have_attribute('aria-invalid','true')
            e('cell2').fill('٣٠٠');fits();e('commit').click()
            expect(e('dialog')).to_be_hidden()
            assert marker in e('source').input_value()
            assert e('draft').input_value()==''
            e('add-draft').click()
            fill_row(case);e('commit').click()
            expect(e('title')).to_be_focused()
            assert numbers()==[0,0,0,0]
            assert marker in e('findings').inner_text()
            l('.vr-entry summary').first.press('Enter')
            expect(l('.vr-fact')).to_have_count(7)
            fits()
            l('.vr-edit button').last.click();e('cell5').fill('35199.99');e('commit').click()
            assert numbers()==[1,0,1,0]
            rows=export()
            assert any(r[3]=='35199.99' and r[6]=='35200.00' for r in rows)
            e('prompt').locator('summary').click();e('copy').click()
            copied=p.evaluate('qaCopy')
            assert marker not in copied and 'MAY_SHIP' in copied and 'UNIT_SAR' in copied
            assert not p.evaluate('m=>JSON.stringify([localStorage,sessionStorage,history.state,location.href]).includes(m)',marker)
            assert marker not in p.url
            if browser.browser_type.name=='chromium':
                p.emulate_media(media='print')
                expect(e('report')).to_be_visible()
                expect(e('setup')).to_be_hidden()
                expect(e('copytext')).to_be_hidden()
                p.emulate_media(media='screen')
            l('header .w-lang > summary').click();l('header a.language').click()
            expect(p).to_have_url(base+('/' if ar else '/ar/')+'verify/')
            expect(e('source')).to_have_value(re.compile(marker))
            assert numbers()==[1,0,1,0]
            open_setup()
            draft=e('draft').input_value()
            source=e('source').input_value()
            e('draft').fill(draft+'\n'+draft)
            expect(e('report')).to_be_hidden()
            expect(e('export')).to_be_disabled()
            e('check').click()
            expect(e('error')).to_be_focused()
            for node in ('check','reset','error'):
                assert e(node).evaluate("""n=>{
                    const r=n.getBoundingClientRect(),h=document.querySelector('header').getBoundingClientRect();
                    return r.top>=h.bottom-1 && r.top+24<=innerHeight;
                }"""), (node,prefix,w)
            e('error').locator('button').first.click()
            expect(e('draft')).to_be_focused()
            e('draft').fill('X\tA\t300\t=2+2\t0\t4\tARRIVE_BY\t1')
            e('check').click();expect(e('error')).to_be_visible()
            e('draft').fill(draft.replace(marker,'UNKNOWN'));e('check').click()
            assert numbers()==[0,2,1,0]
            expect(l('.vr-entry')).to_have_count(2)
            e('draft').fill(source);e('due').fill('۰')
            e('check').click()
            expect(e('due')).to_have_attribute('aria-invalid','true')
            e('due').fill('?' if ar else '؟');e('check').click()
            assert numbers()==[0,0,0,1]
            assert ('المهلة غير محدّدة' if not ar else 'Deadline unknown') in e('rules').inner_text()
            rows=export()
            assert all(r[7]=='?' for r in rows[1:-1]) and rows[7][4]
            e('draft').fill(draft);e('check').click();assert numbers()==[1,0,1,1]
            e('draft').fill(source)
            e('due').fill('9');e('check').click();assert numbers()==[0,0,0,1]
            e('draft').fill(source.replace('35200.00','?'));e('check').click()
            assert numbers()==[1,0,0,1]
            okay=False;e('new').click();expect(e('source')).to_have_value(source)
            okay=True
            e('reset').click();assert numbers()==[3,0,1,1]
            l('.vr-edit button').first.click();e('delete').click()
            assert numbers()==[2,1,1,1],numbers()
            e('new').click()
            assert all(e(k).input_value()=='' for k in ('source','draft','due'))
            assert not errors,errors
            c.close()
            print('PASS',browser.browser_type.name,prefix,w,'example, mobile row editor, CSV, Arabic digits, exact cents, reassessment, handoff, confirmation and no disclosure',flush=True)
        for js in (True,False):
            c=browser.new_context(java_script_enabled=js)
            if js:c.route('**/*',lambda r:r.abort() if r.request.resource_type=='script' else r.continue_())
            p=c.new_page();p.goto(base+prefix+'verify/')
            expect(p.locator('#vr-fallback a')).to_be_visible()
            expect(p.locator('#vr-new')).to_be_disabled()
            expect(p.locator('#vr-check')).to_be_disabled()
            expect(p.locator('#vr-report')).to_be_hidden()
            c.close()
        print('PASS',prefix,'manual check under denied and disabled scripts',flush=True)
if __name__=='__main__':main(run)
