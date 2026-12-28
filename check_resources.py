"""Check every bilingual template link, dialog and file in an assembled site."""
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import expect
from check_journeys import main


def resources(browser, origin):
    for prefix in ('/', '/ar/'):
        for w in (320, 1280):
            context = browser.new_context(viewport={'width': w, 'height': 780}, accept_downloads=True,
                                          reduced_motion='reduce', service_workers='block')
            errors = []

            def local(route):
                if route.request.url.startswith(origin+'/') and route.request.method=='GET':
                    return route.continue_()
                errors.append('Unexpected external request')
                route.abort()

            context.route('**/*',local)
            page = context.new_page()
            page.set_default_timeout(8000)
            page.on('pageerror',lambda err:errors.append(str(err)))
            loc = page.locator
            page.goto(origin+prefix+'templates/')
            cards = loc('article.tpl')
            expect(cards).to_have_count(9)
            dialog = loc('#file-preview6')
            for card in cards.all():
                links = card.locator('.file-link')
                expect(links).to_have_count(2)
                for link in links.all():
                    # Visible speech commands work unchanged in the accessible name.
                    label = ' '.join(link.inner_text().split())
                    assert link.get_attribute('aria-label').startswith(label),label
                preview = card.locator('.view-pdf6')
                preview.focus()
                page.keyboard.press('Enter')
                expect(dialog).to_be_visible()
                expect(dialog.locator('button')).to_be_focused()
                expect(dialog.locator('h2')).to_have_text(card.locator('h2').inner_text())
                expect(dialog.locator('.pdf6')).to_have_attribute('href',origin+preview.get_attribute('href'))
                dialog.locator('img').evaluate('img => img.decode()')
                assert dialog.locator('img').is_visible()
                primary = links.first.get_attribute('href')
                expect(dialog.locator('.download6')).to_have_attribute('href',origin+primary)
                assert dialog.evaluate('n=>n.scrollWidth<=n.clientWidth+1')
                with page.expect_download() as capture:
                    dialog.locator('.download6').click()
                download = capture.value
                assert download.suggested_filename == Path(primary).name
                assert download.path().read_bytes()[:2] == b'PK'
                page.keyboard.press('Escape')
                expect(dialog).to_be_hidden()
                expect(preview).to_be_focused()
            for button in loc('.phase button').all():
                button.click()
                assert loc('article.tpl:visible').count()
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            assert not errors,errors
            context.close()
            print('PASS templates',browser.browser_type.name,prefix,w,flush=True)
    page = browser.new_page(java_script_enabled=False, viewport={'width':320,'height':568})
    page.goto(origin+'/404.html')
    assert {urlsplit(href).path for href in page.locator('main a').evaluate_all('a=>a.map(x=>x.href)')} == {
        '/', '/ar/', '/library/', '/ar/library/'}
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    for prefix in ('/', '/ar/'):
        page.goto(origin+prefix+'templates/')
        for a in page.locator('article.tpl a.view-pdf6').all():
            assert a.is_visible() and a.get_attribute('href').endswith('.pdf')
    page.close()
    print('PASS 404 and no-JS templates',browser.browser_type.name,flush=True)


if __name__ == '__main__':
    main(resources)
