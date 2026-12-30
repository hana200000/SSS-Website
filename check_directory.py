"""Verify bilingual discovery and every calculation deep link without third-party traffic."""
from playwright.sync_api import expect
from urllib.parse import urlsplit
from check_journeys import main
from features.toolkit import SHEETS, MODELS
COUNTS=dict(offers=11,money=11,files=8,analysis=7,controls=9,team=6)
assert sum(COUNTS.values())==52


def run(browser, origin):
    for root in ('/','/ar/'):
        errors=[]
        marker='NotForStorage639'
        url=origin+root+'toolkit/'
        c=browser.new_context(reduced_motion='reduce',service_workers='block')
        def handle(r):
            if r.request.method!='GET' or not r.request.url.startswith(origin+'/') or marker in r.request.url:
                errors.append(r.request.url[:110])
                return r.abort()
            r.continue_()
        c.route('**/*',handle)
        p=c.new_page()
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.set_default_timeout(5000)
        l=p.locator
        for w in (320,390,768,1440):
            p.set_viewport_size({'width':w, 'height':844})
            p.goto(url)
            q=l('#sk-query')
            expect(q).to_be_visible()
            expect(l('#sk-cards article:visible')).to_have_count(6)
            assert l('h1').count()==1 and l('#question').evaluate('n=>n.tagName')=='H2'
            l('#sk-show').click()
            expect(l('#sk-cards article:visible')).to_have_count(sum(COUNTS.values()))
            expect(l('[data-filter=all]')).to_have_attribute('aria-pressed','true')
            for word,dst in (('رَأْسُ المَال العَامِل','workbench/#tools-workingcapital'),('EOQ','calculators/#eoq'),
                             ('RFP','templates/'),('تجزئة','allocation/'),('bid matrix','lines/'),('جدول الكميات','lines/'),('ROI','calculators/#roi'),('الاستثمار الأولي','calculators/#roi'),
                             ('delayed shipment','guides/continuity/#supply-check'),('تعجيل الشحنة','guides/continuity/#supply-check'),
                             ('shared inventory','guides/supply-risk/#supply-check'),('كفاية المخزون','guides/supply-risk/#supply-check'),
                             ('ROP','desk/#reorder'),('مخزون الأمان','desk/#reorder'),('UOM','desk/#packs'),('سعر العبوة','desk/#packs'),
                             ('bilingual clauses','wording/'),('مراجعة الترجمة','wording/'),('realized savings','savings/'),('صافي الوفر','savings/'),('three way','invoice/'),('المطابقة الثلاثية','invoice/'),('spend analysis','spend/'),('تحليل الإنفاق','spend/'),('AI verification','verify/'),('تدقيق المخرجات','verify/'),('intake','brief/'),('تخطيط الشراء','brief/'),('supplier split','allocation/'),('٩٠ يوم','roadmap/'),('30','workbench/#tools-closure')):
                q.fill(word)
                expect(l('#sk-results a[href="'+root+dst+'"]').first).to_be_visible()
                assert p.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
            q.press('Enter')
            expect(l('a[href="'+root+'workbench/#tools-closure"]').first).to_be_focused()
            q.fill('ROI')
            expect(l('#sk-formulas li:visible')).to_have_count(2)
            l('[data-filter=team]').click()
            expect(l('#sk-empty')).to_be_visible()
            l('#sk-retry').click()
            expect(q).to_be_focused()
            q.fill(marker)
            expect(l('#sk-empty')).to_be_visible()
            assert marker not in p.url and not p.evaluate('(m)=>JSON.stringify([localStorage,sessionStorage,history.state]).includes(m)',marker)
            q.press('Escape')
            expect(q).to_have_value('')
            for k in COUNTS:
                l('[data-filter='+k+']').click()
                expect(l('#sk-cards article:visible')).to_have_count(COUNTS[k])
            l('#sk-clear').click()
            expect(l('#sk-cards article:visible')).to_have_count(6)
            expect(l('#quantity')).to_be_enabled()
            l('[data-q="400"]').click()
            expect(l('#continue-example')).to_have_js_property('href',origin+root+'decision/#example-400')
            assert not errors, errors
            print('PASS',root,w,'bilingual terms, filters, privacy, transfer',flush=True)
        targets=l('#sk-formulas li a').evaluate_all('els=>els.map(el=>el.href)')
        assert len(targets)==31 and len(set(targets))==31
        for dest in targets:
            p.goto(dest)
            path=urlsplit(dest)
            if 'calculators/' in path.path:
                v=path.fragment
                expect(l('#c13-select')).to_have_value(v)
                expect(l('#c13-title-'+v)).to_be_visible()
            else:
                v=path.fragment.removeprefix('tools-')
                expect(l('#st-picker')).to_have_value(v)
                expect(l('#st-title')).to_be_visible()
        assert not errors,errors
        c.close()
        for js in (False,True):
            c=browser.new_context(java_script_enabled=js,viewport={'width':360,'height':812})
            c.route('**/*',lambda r:r.continue_() if '/catalogue-' not in r.request.url and r.request.url.startswith(origin+'/') else r.abort())
            p=c.new_page()
            p.goto(url)
            expect(p.locator('#sk-query')).to_be_disabled()
            expect(p.locator('#sk-static')).to_be_visible()
            expect(p.locator('#sk-live')).to_be_hidden()
            expect(p.locator('#sk-cards article:visible')).to_have_count(sum(COUNTS.values()))
            p.locator('#sk-formulas summary').click()
            expect(p.locator('#sk-formulas li:visible')).to_have_count(31)
            c.close()
        print('PASS',root,f'{len(SHEETS)+len(MODELS)} direct calculations, {sum(COUNTS.values())+len(SHEETS)+len(MODELS)} static links, blocked-script recovery',flush=True)


if __name__=='__main__':main(run)
