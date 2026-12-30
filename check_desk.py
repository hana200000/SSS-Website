"""In-memory English/Arabic round trips on the reference desk."""
import csv
from urllib.parse import unquote, urlsplit
from playwright.sync_api import expect
from check_journeys import main


def source_log(page, lang, marker):
    links = page.locator('#saudi article a')
    expect(links).to_have_count(9)
    with page.expect_download() as download:
        page.locator('#dk-sourcecsv').click()
    assert download.value.suggested_filename.endswith('-Saudi-Sources-' + lang.upper() + '.csv')
    with download.value.path().open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.reader(f))
    assert len(rows)==10 and all(len(r)==10 for r in rows), [len(r) for r in rows]
    assert marker not in str(rows)
    assert all(row[5:]==['']*5 for row in rows[1:]), 'Never assume reviewer decisions'
    assert [r[2] for r in rows[1:]] == links.evaluate_all('ns=>ns.map(n=>n.href)')
    assert [r[2] for r in rows[1:5]] == ['https://www.uqn.gov.sa/decisions-and-regulations/'+n
        for n in ('4001762','4001760','4002572','4002573')]
    assert [r[3] for r in rows[1:]] == ['2026-09-04']*2 + ['2026-12-04']*2 + ['']*5
    assert all(r[4] for r in rows[1:5]) and all(not r[4] for r in rows[5:])
    assert '١٠١' in rows[1][4] if lang=='ar' else '101' in rows[1][4]
    for link in links.all()[:4]:
        assert link.get_attribute('hreflang') == 'ar'
        link.click(trial=True)


def check(browser, origin, ar, width):
    ctx = browser.new_context(viewport={'width': width, 'height': 790}, reduced_motion='reduce', service_workers='block')
    page = ctx.new_page()
    errors = []
    marker = 'LocalOnlyZX'
    page.on('pageerror',lambda e:errors.append(str(e)))
    def protect(route):
        req = route.request
        if req.method!='GET' or req.post_data or marker in unquote(req.url) or not req.url.startswith(origin+'/'):
            errors.append('Unexpected request to '+urlsplit(req.url).netloc)
            return route.abort()
        return route.continue_()
    ctx.route('**/*',protect)
    page.set_default_timeout(8000)
    lang = 'ar' if ar else 'en'
    other = 'en' if ar else 'ar'
    def url(language):
        return origin + ('/ar/' if language=='ar' else '/') + 'desk/#calculate'
    loc = page.locator
    page.goto(url(lang))
    loc('#dk-a').fill('43210.25')
    loc('#dk-b').fill('50000')
    loc('#dk-picker').select_option(index=2)
    loc('#dk-a').fill('٧٥')
    loc('#dk-b').fill('100')
    loc('#dk-amounts').fill('25\n٧٥')
    loc('#dk-s0').select_option('3')
    for invisible in ['\u200e',' \u200b ','\u0640','\u0651','\u2060']:
        loc('#dk-e0').fill(invisible)
        expect(loc('#dk-pilotcsv')).to_be_disabled()
        expect(loc('#dk-e0')).to_have_attribute('aria-invalid','true')
    loc('#dk-e0').fill(marker)
    for target,selector in [(other,'header'),(lang,'footer')]:
        if selector=='header':loc('header .w-lang > summary').click()
        loc(selector+' a.language').click()
        expect(page).to_have_url(url(target))
        expect(loc('html')).to_have_attribute('lang',target)
        expect(loc('#dk-e0')).to_have_value(marker)
        expect(loc('#dk-amounts')).to_have_value('25\n٧٥')
        assert loc('#dk-picker').evaluate('el=>el.selectedIndex')==2
        expect(loc('#dk-a')).to_have_value('٧٥')
        expect(loc('#dk-b')).to_have_value('100')
        expect(loc('#dk-s0')).to_have_value('3')
        for selector in ('#dk-percent','#dk-total'):
            expect(loc(selector)).to_contain_text('٧٥' if target=='ar' else '75')
        expect(loc('#dk-pilotcsv')).to_be_enabled()
        source_log(page, target, marker)
        assert marker not in page.evaluate('JSON.stringify([localStorage,sessionStorage,history.state,location.href])')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    loc('#dk-b').fill('0')
    expect(loc('#dk-metriccsv')).to_be_disabled()
    loc('#dk-picker').select_option(index=0)
    expect(loc('#dk-a')).to_have_value('43210.25')
    expect(loc('#dk-b')).to_have_value('50000')
    loc('#dk-picker').select_option(index=2)
    expect(loc('#dk-b')).to_have_value('0')
    prompts=[]
    def respond(dialog):
        prompts.append(dialog.type)
        if len(prompts)==1:dialog.dismiss()
        else:dialog.accept()
    page.on('dialog',respond)
    loc('#dk-reset').click()
    expect(loc('#dk-b')).to_have_value('0')
    expect(loc('#dk-metriccsv')).to_be_disabled()
    loc('#dk-reset').click()
    expect(loc('#dk-metriccsv')).to_be_enabled()
    loc('#dk-reset').click()
    assert prompts==['confirm','confirm']
    page.remove_listener('dialog',respond)
    loc('#dk-picker').select_option(index=0)
    expect(loc('#dk-a')).to_have_value('43210.25')
    expect(loc('#dk-b')).to_have_value('50000')
    loc('#dk-picker').select_option(index=2)
    expect(loc('#dk-a')).to_have_value('47')
    expect(loc('#dk-b')).to_have_value('50')
    loc('#find-open').click()
    loc('#find5').fill('RFP')
    expect(loc('#find-list a').first).to_be_visible()
    assert not errors, errors
    ctx.close()
    print('PASS',browser.browser_type.name,lang,width,'state and 9 references per language',flush=True)


def suite(browser,origin):
    for ar in (False,True):
        for width in (360,1280):
            check(browser,origin,ar,width)


if __name__ == '__main__':
    main(suite)
