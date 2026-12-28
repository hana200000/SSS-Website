"""Exercise every paired reading card and follow each distinct in-site task in the local preview."""
from urllib.parse import urlsplit
from check_journeys import main
from features.reading import index, SHARED


def run(browser, origin):
    rows = index()
    checked = 0
    for ar, prefix in enumerate(('/', '/ar/')):
        seen, sources, errors = set(), set(), []
        c = browser.new_context(reduced_motion='reduce', service_workers='block')
        def only_local(route):
            if route.request.url.startswith(origin + '/') and route.request.method == 'GET':
                return route.continue_()
            errors.append('Request left the preview')
            return route.abort()
        c.route('**/*', only_local)
        p = c.new_page()
        p.set_default_timeout(8000)
        p.on('pageerror', lambda exc: errors.append(str(exc)))
        p.on('response', lambda r: errors.append(str(r.status) + r.url) if r.status >= 400 else None)
        for n, (slug, (questions, path, labels)) in enumerate(rows.items()):
            w = [320, 390, 768, 1440][n % 4]
            p.set_viewport_size({'width': w, 'height': 844})
            url = origin + prefix + 'library/' + slug + '/'
            assert p.goto(url).ok, url
            button = p.locator('.reading-action a')
            assert button.inner_text().strip() == labels[ar], (slug, labels)
            assert p.locator('.reading-action p').inner_text() == questions[ar], slug
            assert button.get_attribute('href') == prefix + path, slug
            source = p.locator('main .buttons a[rel~="external"]')
            loc = urlsplit(source.get_attribute('href'))
            assert loc.scheme == 'https' and loc.hostname == (
                'drive.google.com' if slug.startswith('d-') else 'www.linkedin.com'), (slug, loc.hostname)
            assert 'noreferrer' in source.get_attribute('rel').split()
            assert p.locator('main .buttons a[href="' + prefix + 'library/"]').count() == 1
            sources.add(loc.path)
            for first, second, _ in SHARED:
                if slug in (first, second):
                    other = first if slug == second else second
                    assert p.locator('.related-reading a').get_attribute('href') == prefix + 'library/' + other + '/'
            details = p.locator('.reading-source details')
            if details.count():
                toggle = details.locator('summary')
                toggle.press('Enter')
                assert details.locator('div').is_visible(), slug
                assert p.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+1'), slug
                toggle.press('Enter')
                assert not details.locator('div').is_visible()
            for item in (source, button):
                # Check the target without sending the reader to any external service.
                item.evaluate("n=>n.scrollIntoView({block:'center',behavior:'instant'})")
                item.click(trial=True)
                assert item.evaluate('n=>n.getBoundingClientRect().height>=24'), slug
            assert p.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+1'), (slug, w)
            if path not in seen:
                button.press('Enter')
                p.wait_for_url(origin + prefix + path)
                p.wait_for_load_state('load')
                dest = urlsplit(path)
                if dest.fragment:
                    if dest.fragment.startswith('job-'):
                        assert p.locator('#ai-job').input_value() == dest.fragment
                        target = p.locator('#builder')
                    else:
                        target = p.locator('#' + dest.fragment)
                else:
                    target = p.locator('main h1')
                target.first.wait_for(state='visible')
                assert p.locator('html').get_attribute('lang') == ('en','ar')[ar]
                seen.add(path)
            assert not errors, (slug, errors[:3])
            checked += 1
            if checked % 80 == 0:
                print(browser.browser_type.name, checked, 'reading pages', flush=True)
        assert len(sources) == len(rows), (len(sources), len(rows))
        print('PASS', browser.browser_type.name, prefix, len(rows), 'reading steps', len(seen),
              'different tasks followed', len(sources), 'unique external paths', flush=True)
        c.close()

    # A reader arriving through a shared link can still use the card without scripts.
    for ar, prefix in enumerate(('/', '/ar/')):
        p = browser.new_page(java_script_enabled=False, viewport={'width': 320, 'height': 640})
        for slug in (next(iter(rows)), next(k for k in rows if k.startswith('i-'))):
            assert p.goto(origin + prefix + 'library/' + slug + '/').ok
            assert p.locator('.reading-action a').is_visible()
            assert p.locator('.buttons a[rel~="external"]').is_visible()
        p.close()
    print('PASS', browser.browser_type.name, 'static pages + reading tasks', checked, flush=True)


if __name__ == '__main__':
    main(run)
