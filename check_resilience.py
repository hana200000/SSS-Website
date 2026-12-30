"""Verify static fallbacks and direction changes for bilingual text searches."""

from playwright.sync_api import expect
from check_journeys import main


# Visible content and the script-dependent control that should be absent.
FALLBACKS = {
    'library': ('#list article a', '#search'),
    'library/linkedin': ('.rr-item a', '.rr-fields'),
    'academy': ('.ac-case h2', '.ac-paths'),
    'hub': ('.guide-basic a', '.guide-grid'),
    'staffing': ('#sp-method', '#sp-form'),
    'careers': ('.cr-role', '#cr-controls'),
    'playbooks': ('.pb13-entry a[href$=".docx"]', '.pb13-tools'),
    'value': ('.sv13-nav a', '.sv13-compact'),
    'industries': ('.sv13-prose h2', '.sv13-filters'),
    'calculators': ('#bids', '.c13-picker'),
    'dictionary': ('.terms-grid', '.termline'),
    'contact': ('main a[href^="mailto:"]:visible', '#inquiry'),
    'decision': ('main .tool-start a:last-child', '#decision .ss-box'),
    'workbench': ('main .tool-start a:last-child', '#tools .st-shell'),
}

QUERIES = {'library':'search', 'playbooks':'pb13-search', 'ai':'ai-search', 'audit':'au-query'}


def check(browser, origin):
    for scripted in (False, True):
        ctx = browser.new_context(java_script_enabled=scripted, reduced_motion='reduce',
                                  viewport={'width':360, 'height':800}, service_workers='block')
        page = ctx.new_page()
        errors = []
        page.set_default_timeout(7000)
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.route('**/*', lambda r: r.continue_() if r.request.method=='GET'
                   and r.request.url.startswith(origin+'/') else r.abort())
        for prefix in ('/', '/ar/'):
            if not scripted:
                for route, (usable, hidden) in FALLBACKS.items():
                    page.goto(origin+prefix+route+'/')
                    expect(page.locator(usable).first).to_be_visible()
                    expect(page.locator(hidden).first).to_be_hidden()
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'), page.url
                    if route in ('decision','workbench'):
                        expect(page.locator(usable).first).to_have_attribute('href', prefix+'templates/')
                    if route == 'playbooks':
                        # The example links live in a disclosure. The native file must work with it closed.
                        expect(page.locator(usable)).to_have_count(24)
                        for entry in page.locator('.pb13-entry').all():
                            expect(entry.locator('a[href$=".docx"]')).to_be_visible()
                            if entry.get_attribute('id') == 'play-policy':
                                expect(entry.locator(f'a[href="{prefix}templates/#policy"]')).to_be_visible()
                            entry.locator('summary').click()
                            for dest in ('procurement-journey/', 'templates/'):
                                link = entry.locator(f'a[href^="{prefix}{dest}#"]')
                                expect(link).to_be_visible()
                            entry.locator('summary').click()
                    if route == 'library':
                        page.locator('#archive-rest summary').click()
                        expect(page.locator('#archive-rest a').last).to_be_visible()
            else:
                for route, name in QUERIES.items():
                    page.goto(origin+prefix+route+'/')
                    box = page.locator('#'+name)
                    for term, direction in [('RFP 2026 طلب','ltr'), ('طلب RFP 2026','rtl')]:
                        box.fill(term)
                        expect(box).to_have_value(term)
                        expect(box).to_have_css('direction',direction)
                        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'), page.url
            assert not errors, errors
            print('PASS', browser.browser_type.name, prefix,
                  'bidirectional search' if scripted else '14 static alternatives', flush=True)
        ctx.close()


if __name__ == '__main__':
    main(check)
