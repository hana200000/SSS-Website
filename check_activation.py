"""Verify that a late or missing tool script leaves useful, honest static pages."""
from playwright.sync_api import expect
from check_journeys import main

# Route, final tool script, native control, fallback destination / selector.
CASES = [
    ('', 'comparison', '#quantity', '#continue-example'),
    ('toolkit', 'harbor', '#quantity', '#continue-example'),
    ('calculators', 'calc13', '#c13-bids-n', '#bids h2'),
    ('lab', 'lab', '#dl-count', '#readiness input'),
    ('library', 'library', '#search', '#archive-rest summary'),
    ('workbooks', 'workbooks', '#kit-filter', '.v3-book a[download]'),
    ('journal', 'desk', '#q7', '.issue7 a'),
    ('books', 'desk', '#q7', '.volume7 a'),
    ('workbench', 'tools', '#tools .st-shell', '.tool-start a[download]'),
    ('decision', 'page', '#decision .ss-box', '.tool-start a[download]'),
    ('staffing', 'staffing', '#sp-form', '#staffing-direct a[href="#sp-method"]'),
    ('hub', 'guide', '.guide-grid', '.guide-basic a'),
]


def check(browser, origin):
    for prefix in ('/', '/ar/'):
        for mode in ('delayed', 'failed'):
            ctx = browser.new_context(viewport={'width':390, 'height':844},
                                      reduced_motion='reduce', service_workers='block')
            ctx.route('**/*', lambda r: r.continue_() if r.request.method == 'GET'
                      and r.request.url.startswith(origin + '/') else r.abort())
            errors = []
            page = ctx.new_page()
            page.set_default_timeout(8000)
            page.on('pageerror', lambda e: errors.append(str(e)))
            loc = page.locator
            # Searching needs both the shared finder and the page script.
            scenarios = CASES + [('library', 'tools', '#search', '#archive-rest summary')]
            for slug, script, target, fallback in scenarios:
                pending = []
                glob = '**/assets/v/' + script + '-*.js'

                def pause(route):
                    pending.append(route)
                    if mode == 'failed':
                        route.abort()

                page.route(glob, pause)
                url = origin + prefix + (slug+'/' if slug else '')
                page.goto(url, wait_until='commit' if mode=='delayed' else 'load')
                expect(loc('main h1').first).to_be_visible()
                # HTML can appear before a slower stylesheet or header resize
                # callback. FontFaceSet completion can itself depend on the
                # script we intentionally pause. Check the rendered layout.
                page.wait_for_function("""()=>
                  [...document.querySelectorAll('link[rel=stylesheet]')].every(link=>link.sheet)
                  && !!document.querySelector('footer')""")
                page.evaluate("""async()=>{
                  document.body.getBoundingClientRect();
                  for(let i=0;i<4;i++)await new Promise(r=>requestAnimationFrame(r));
                }""")
                if not slug:
                    expect(loc('#quick-cost')).to_be_visible()
                    loc('.ds-advanced > summary').press('Enter')
                    expect(loc('.ds-advanced')).to_have_js_property('open',True)
                expect(loc(fallback).first).to_be_visible()
                assert len(pending)==1, (url,script,len(pending))
                if slug in ('', 'toolkit'):
                    expect(loc('#quantity')).to_be_disabled()
                    assert not loc('main button:is([data-ans],[data-q]):enabled').count()
                elif slug == 'calculators':
                    assert loc('.c13-case input[readonly]').count() == 75
                    expect(loc('.c13-static')).to_be_visible()
                elif slug in ('lab', 'library', 'workbooks', 'journal', 'books'):
                    expect(loc(target)).to_be_disabled()
                    if slug == 'lab':
                        assert loc('form[inert]').count() == 2
                    if slug=='library':
                        expect(loc('a[href="#archive-rest"]')).to_be_visible()
                else:
                    expect(loc(target)).to_be_hidden()
                    if slug in ('workbench', 'decision'):
                        name='bid' if slug=='decision' else 'savings'
                        lang='ar' if prefix=='/ar/' else 'en'
                        primary=loc(fallback).first
                        expect(primary).to_have_attribute('href',f'/assets/templates/{name}-{lang}.xlsx')
                        expect(loc('.tool-start a').last).to_have_attribute('href',prefix+'templates/')
                        assert primary.bounding_box()['y']<844
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'), url
                if mode == 'delayed':
                    pending[0].continue_()
                    page.wait_for_load_state('load')
                    expect(loc(target)).to_be_visible()
                    expect(loc(target)).to_be_enabled()
                    expect(loc('main [data-wait],main form[inert],main .tool-start')).to_have_count(0)
                    if slug in ('', 'toolkit'):
                        loc('button[data-q="400"]').click()
                        expect(loc('#quantity')).to_have_value('400')
                    elif slug=='calculators':
                        expect(loc(target)).to_be_editable()
                        expect(loc('.c13-static')).to_be_hidden()
                    elif slug in ('hub','staffing'):
                        expect(loc(fallback).first).to_be_hidden()
                    elif slug=='library':
                        expect(loc('a[href="#archive-rest"]')).to_be_hidden()
                        loc('#search').fill('RFP')
                        expect(loc('#lib-hits a').first).to_be_visible()
                elif slug=='library':
                    loc(fallback).click()
                    expect(loc('#archive-rest a').last).to_be_visible()
                assert not errors, (url,errors)
                page.unroute(glob,pause)
            ctx.close()
            print('PASS',browser.browser_type.name,prefix,mode,len(scenarios),'tool scripts',flush=True)


if __name__ == '__main__':
    main(check)
