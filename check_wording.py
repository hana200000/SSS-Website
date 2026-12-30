"""Bilingual excerpts, unchanged source phrases, safe questions and local-only entry."""
from check_journeys import main
from playwright.sync_api import expect
from urllib.parse import unquote
from features.wording import EXAMPLE

MARK='RANDOM730066'
A='The buyer shall not deliver 50 boxes within 2 business days for SAR 40408. '+MARK+'.'
B='يجوز للمورّد إرسال ٥٠ صندوقًا خلال يومين تقويميين مقابل ٤٠٤٠٨ ريال سعودي.'

def run(browser,base):
    for prefix,ar in (('/',False),('/ar/',True)):
        for width in (320,1366):
            ctx=browser.new_context(viewport={'width':width,'height':800},service_workers='block',reduced_motion='reduce',
                                    locale='ar-SA' if ar else 'en-US')
            errors=[];answers=[];warnings=[]
            def guard(r):
                req=r.request
                if (req.method!='GET' or req.post_data or not req.url.startswith(base+'/') or MARK in unquote(req.url)
                    or '40408' in unquote(req.url) or any(MARK in v for v in req.headers.values())):
                    errors.append(req.method+' '+req.url[:60]);return r.abort()
                return r.continue_()
            def response(d):
                if not answers:errors.append('Unexpected confirmation')
                warnings.append(d.message);d.accept() if answers and answers.pop(0) else d.dismiss()
            ctx.route('**/*',guard)
            # Leave the real clipboard unchanged.
            ctx.add_init_script("""Object.defineProperty(navigator,'clipboard',{value:{writeText: async value=>{window.lastText=value;}}});""")
            p=ctx.new_page();p.set_default_timeout(8000)
            p.on('pageerror',lambda e:errors.append(str(e)));p.on('dialog',response)
            p.on('console',lambda msg: errors.append('Input in console') if MARK in msg.text else None)
            url=base+prefix+'wording/'
            assert p.goto(url).ok
            l=p.locator;el=lambda k:l('#wd-'+k)
            def click(k):el(k).press('Enter')
            def state(key):return l('.wd-row[data-key="'+key+'"]')
            def fit():
                assert p.evaluate("""()=>document.documentElement.scrollWidth<=innerWidth+1 &&
                 [...document.querySelectorAll('main .wd-row,main textarea,main .wd-actions button,.wd-source li,#wd-questions li')].every(e=>{
                    if(!e.getClientRects().length)return true;
                    const r=e.getBoundingClientRect();
                    return r.left>=-1 && r.right<=innerWidth+1 && (e.tagName==='TEXTAREA'||e.scrollWidth<=e.clientWidth+2);
                 })"""),(width,p.url)
            def privacy():
                assert not p.evaluate('m=>JSON.stringify([localStorage,sessionStorage,history.state,location.href,document.cookie]).includes(m)',MARK)
                assert not errors,errors
            def switch(other):
                l('header .w-lang > summary').click();l('header a.language').click()
                expect(p).to_have_url(base+('/ar/' if other else '/')+'wording/')
                expect(l('html')).to_have_attribute('lang','ar' if other else 'en')
                privacy()
            def download():
                with p.expect_download() as d:click('save')
                assert d.value.suggested_filename=='SS-Sphere-wording-'+('AR' if ar else 'EN')+'.txt'
                return d.value.path().read_bytes().decode('utf-8-sig').strip()
            expect(el('fallback')).to_be_hidden()
            expect(el('results')).to_be_hidden()
            expect(el('en')).to_have_value(EXAMPLE[0])
            expect(el('ar')).to_have_value(EXAMPLE[1])
            assert [el(k).get_attribute('dir') for k in ('en','ar')]==['ltr','rtl']
            if width==320:
                for size in (320,390,412):
                    p.set_viewport_size({'width':size,'height':844})
                    assert el('check').evaluate('e=>e.getBoundingClientRect().bottom<=innerHeight'),(prefix,size)
                    assert l('.wd-field textarea').evaluate_all('nodes=>nodes.every(e=>e.scrollHeight<=e.clientHeight+1)')
                p.set_viewport_size({'width':320,'height':800})
            fit();click('check')
            expect(el('result')).to_be_focused()
            expect(l('.wd-row')).to_have_count(5)
            assert l('.wd-row').evaluate_all('rows=>rows.map(e=>[e.dataset.key,e.dataset.result])')==[
                ['duty','different'],['event','different'],['deadline','different'],['party','similar'],['quantity','similar']]
            assert state('deadline').locator('mark').all_text_contents()==['by day 10','في اليوم الثاني عشر']
            assert state('event').locator('mark').all_text_contents()==['deliver','إرسال']
            expect(el('questions').locator('li')).to_have_count(5)
            assert el('result').evaluate("e=>e.getBoundingClientRect().top>=document.querySelector('header').getBoundingClientRect().bottom-1")
            el('context').check()
            expect(state('duty').locator('li').first).to_contain_text('supplier must deliver')
            fit()
            click('back');expect(el('ar' if ar else 'en')).to_be_focused()
            click('clear');expect(el('en')).to_be_focused()
            expect(el('en')).to_have_value('')
            expect(el('results')).to_be_hidden()
            click('check')
            expect(el('en')).to_be_focused()
            expect(el('ar')).to_have_attribute('aria-invalid','true')
            el('en').fill('يجب')
            el('ar').fill('Arabic')
            click('check')
            expect(el('en')).to_have_attribute('aria-invalid','true')
            expect(el('ar')).to_have_attribute('aria-invalid','true')
            el('en').fill('X'*1201);el('ar').fill('نص\u202e')
            click('check')
            expect(el('en')).to_be_focused()
            expect(el('error-en')).not_to_be_empty()
            expect(el('error-ar')).not_to_be_empty()
            el('en').fill(A);el('ar').fill(B);click('check')
            for k in ('duty','event','party','period'):expect(state(k)).to_have_attribute('data-result','different')
            for k in ('quantity','amount'):expect(state(k)).to_have_attribute('data-result','similar')
            expect(state('other')).to_have_attribute('data-result','missing')
            expect(el('questions').locator('li')).to_have_count(7)
            fit();privacy()
            el('context').check()
            switch(not ar);expect(el('en')).to_have_value(A);expect(el('ar')).to_have_value(B)
            expect(el('results')).to_be_visible()
            expect(el('context')).to_be_checked()
            expect(state('amount')).to_contain_text(MARK)
            switch(ar)
            click('copy');copied=p.evaluate('window.lastText')
            assert copied==download() and len(copied.splitlines())==9
            assert not any(s in copied for s in (MARK,'40408','٤٠٤٠٨','SAR','٥٠','buyer','boxes','المورّد'))
            p.emulate_media(media='print')
            expect(el('questions')).to_be_visible()
            expect(el('en')).to_be_hidden();expect(el('list')).to_be_hidden()
            p.emulate_media(media='screen')
            el('ar').fill('مجرد نص قصير.')
            expect(el('results')).to_be_hidden()
            expect(el('list')).to_be_empty()
            expect(el('notice')).not_to_be_empty()
            switch(not ar);expect(el('results')).to_be_hidden()
            switch(ar)
            click('check')
            expect(l('.wd-row[data-result="missing"]')).to_have_count(7)
            answers.append(False);click('reset')
            expect(el('en')).to_have_value(A)
            answers.append(True);click('reset')
            expect(el('en')).to_have_value(EXAMPLE[0]);expect(el('ar')).to_have_value(EXAMPLE[1])
            expect(el('results')).to_be_hidden()
            assert not answers and len(warnings)==2
            el('en').fill('Request details.');el('ar').fill('تفاصيل الطلب.');click('check')
            expect(l('.wd-row')).to_have_count(0)
            expect(el('result')).not_to_be_empty()
            expect(el('questions').locator('li')).to_have_count(2)
            el('en').fill('pay <em> '+MARK+' </em> ١٠٠ SAR')
            el('ar').fill('دفع ١٠٠ ريال');click('check')
            el('context').check()
            assert l('#wd-results em').count()==0
            expect(el('list')).to_contain_text('<em>')
            expect(l('.wd-row[data-result=similar]')).to_have_count(2)
            el('en').fill('Terms '+'A'*970+' 2 kg '+('within 3 hours '*12))
            el('ar').fill('شروط '+'ك'*970+' ٢ كجم '+('خلال ٣ ساعات '*12))
            click('check')
            expect(state('period')).to_have_attribute('data-result','check')
            expect(state('period').locator('mark')).to_have_count(12)
            fit();privacy()
            if width==320:
                p.evaluate("document.documentElement.style.fontSize='200%'")
                fit()
            p.goto(base+prefix+'practice/#clauses')
            link=l('#clauses a[href$="/wording/"]')
            expect(link).to_have_attribute('href',prefix+'wording/')
            link.press('Enter')
            expect(p).to_have_url(url)
            expect(el('en')).to_have_value(EXAMPLE[0])
            privacy();ctx.close()
            print('PASS',browser.browser_type.name,prefix,width,'wording, context, edits, privacy, language, print and TXT',flush=True)
        for enabled in (True,False):
            ctx=browser.new_context(java_script_enabled=enabled)
            if enabled:ctx.route('**/*',lambda r:r.abort() if r.request.resource_type=='script' else r.continue_())
            p=ctx.new_page();p.goto(base+prefix+'wording/')
            expect(p.locator('#wd-fallback')).to_be_visible()
            expect(p.locator('#wd-check')).to_be_disabled()
            expect(p.locator('#wd-en')).to_have_value(EXAMPLE[0])
            expect(p.locator('#wd-results')).to_be_hidden()
            p.locator('#wd-scope summary').click()
            expect(p.locator('#wd-scope a')).to_be_visible()
            ctx.close()
        print('PASS',browser.browser_type.name,prefix,'readable with blocked and disabled scripts',flush=True)

if __name__=='__main__':main(run)
