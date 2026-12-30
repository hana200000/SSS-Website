"""Exercise all six bilingual tools locally with fictional records only.

Usage: python3 check_studio.py ss-public [--engines chromium firefox webkit]
Install the same Playwright browsers as for check_journeys.py. External requests
are blocked. Exported files are examined in memory or in Playwright's temporary
download directory. No vendor accounts or AI services participate in this test.
"""
import argparse
import csv
import functools
import io
import json
import re
import threading
from pathlib import Path
from urllib.parse import unquote

from playwright.sync_api import expect, sync_playwright
from check_journeys import Site, TestServer


def check(browser, origin, ar, mobile):
    lang, other = ('ar', 'en') if ar else ('en', 'ar')
    prefix, alternate = ('/ar/', '/') if ar else ('/', '/ar/')
    direction = 'rtl' if ar else 'ltr'
    width = 390 if mobile else 1440
    note, owner = 'SyntheticNoteZX', 'SyntheticOwnerZX'
    errors = []
    ctx = browser.new_context(viewport={'width': width, 'height': 860},
                              locale='ar-SA' if ar else 'en-US', has_touch=mobile,
                              accept_downloads=True, service_workers='block',
                              reduced_motion='reduce' if mobile else 'no-preference')
    page = ctx.new_page()
    page.set_default_timeout(7500)
    page.on('pageerror', lambda e: errors.append(str(e)))
    loc = page.locator
    print('Testing', browser.browser_type.name, lang, width, flush=True)

    def inspect(route):
        request = route.request
        if (request.method != 'GET' or request.post_data or not request.url.startswith(origin + '/')
                or any(token in unquote(request.url) for token in (note, owner))):
            errors.append('Unexpected request on ' + page.url)
            route.abort()
        else:
            route.continue_()

    ctx.route('**/*', inspect)
    page.on('response', lambda response: errors.append(f'{response.status} {response.url}')
            if response.status >= 400 else None)

    def verify():
        assert not errors, errors
        # The roadmap alone intentionally keeps its draft within this tab.
        storage = page.evaluate('JSON.stringify([localStorage,sessionStorage])')
        assert note not in storage
        assert owner not in page.evaluate('JSON.stringify(localStorage)')
        assert not any(token in unquote(page.url) for token in (note, owner))
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), page.url

    def next_tool(slug, selector=None, anchor=''):
        verify()
        path = prefix + slug + '/'
        loc(selector or f'.sp-tail a[href="{path}"]').click()
        expect(page).to_have_url(origin + path + anchor)
        expect(loc('main.sp-' + slug)).to_be_visible()
        expect(loc('html')).to_have_attribute('lang', lang)
        assert page.evaluate('getComputedStyle(document.body).direction') == direction
        # The initial worked examples are independently checked with the final
        # script held back in check_startup. This journey also needs activation.
        expect(loc('main [data-sp-pending]')).to_have_count(0)

    def switch(target, url, settings=''):
        verify()
        loc('header .w-lang > summary').click()
        link = loc('header a.language:visible')
        expect(link).to_have_js_property('href', origin + url + settings)
        link.click()
        expect(page).to_have_url(origin + url)
        expect(loc('html')).to_have_attribute('lang', target)
        expect(loc('main [data-sp-pending]')).to_have_count(0)

    def download(selector, extension='csv'):
        with page.expect_download() as result:
            loc(selector).click()
        file = result.value
        assert file.suggested_filename.lower().endswith('.' + extension)
        raw = file.path().read_bytes()
        assert raw and not file.failure(), selector
        text = raw.decode('utf-8-sig')
        if extension == 'csv':
            rows = list(csv.reader(io.StringIO(text)))
            assert rows and len(rows[0]) > 1 and all(len(row) == len(rows[0]) for row in rows)
            return rows
        return text

    def amount(selector):
        # Arabic locale formatting includes localized digits and grouping symbols.
        value = re.sub(r'[^0-9٠-٩]', '', loc(selector).text_content())
        return int(value) if value else None

    page.goto(origin + prefix)
    if not loc('#nav').is_visible():
        loc('header .menu').click()
    studio_link = f'#nav a[href="{prefix}ai/"]'
    if not loc(studio_link).is_visible():
        loc('#nav details').filter(has=loc(f'a[href="{prefix}ai/"]')).locator('summary').click()
    next_tool('ai', studio_link)
    expect(loc('.ai-task')).to_have_count(24)
    expect(loc('.ai-task:visible')).to_have_count(6)
    loc('#ai-stage').select_option('2')
    expect(loc('.ai-task:visible')).to_have_count(3)
    loc('#ai-search').fill('job-clauses')
    expect(loc('.ai-task:visible')).to_have_count(1)
    loc('#job-clauses button').click()
    expect(loc('#ai-job')).to_have_value('job-clauses')
    loc('#ai-tool').select_option('office')
    if not loc('#ai-language').is_visible():
        loc('#ai-more-settings summary').click()
    loc('#ai-language').select_option('both')
    loc('#ai-audience').select_option('audit')
    loc('#ai-format').select_option('steps')
    expect(loc('#ai-frame')).to_have_text('RISE')
    prompt = download('#ai-export', 'txt')
    assert '300 kits' in prompt and '٣٠٠ طقم' in prompt and 'Copilot' in prompt
    assert ('لا تبحث' if ar else 'Do not search') in prompt
    workbook = download('#ai-workbook')
    assert len(workbook) == 25 and {r[2] for r in workbook[1:]} == {'RTF','TAG','RISE','BAB','CARE'}
    loc('#ai-save').click()
    loc('#ai-input').select_option('blank')
    settings = '?tool=office&input=blank&audience=audit&format=steps&language=both'
    for target, base in [(other, alternate), (lang, prefix)]:
        switch(target, base + 'ai/#job-clauses', settings)
        for key, value in [('job','job-clauses'), ('tool','office'), ('input','blank'),
                           ('audience','audit'), ('format','steps'), ('language','both')]:
            expect(loc('#ai-' + key)).to_have_value(value)
        expect(loc('#ai-text')).to_contain_text('لا تبحث' if target == 'ar' else 'Do not search')
    loc('#ai-input').select_option('case')
    next_tool('practice', '#ai-follow', '#clauses')

    loc('#pr-check').click()
    expect(loc('.pr-reason p')).to_be_visible()
    loc('#pr-retry').click()
    for index in (0, 2, 3):
        loc('.pr-test input').nth(index).check()
    loc('#pr-check').click()
    expect(loc('.pr-status')).to_contain_text('صحيح' if ar else 'Exactly')
    loc('a.pr-nav[href="#guide-excel"]').click()
    rows = download('#guide-excel .pr-download')
    assert [int(b)*int(c)+int(d) for _, b, c, d, _ in rows[1:]] == [35200, 34800]
    loc('#guide-excel .pr-save').click()
    switch(other, alternate + 'practice/#guide-excel')
    expect(loc('#guide-excel')).to_be_visible()
    switch(lang, prefix + 'practice/#guide-excel')
    loc('.pr-turn button').nth(1).click()
    expect(loc('.pr-turn').nth(1)).to_contain_text('35,300')
    loc('.pr-turn button').nth(2).click()
    assert '35,100' in download('.pr-export', 'txt')
    loc('.pr-clear').click()
    expect(loc('.pr-turn').first).to_be_visible()
    next_tool('desk')

    assert amount('#dk-percent') == 80
    loc('#dk-b').fill('0')
    expect(loc('#dk-metriccsv')).to_be_disabled()
    loc('#dk-a').fill('٢٥٠٫٥٠' if ar else '250.50')
    loc('#dk-b').fill('١٬٠٠٢' if ar else '1,002')
    assert download('#dk-metriccsv')[1][1:4] == ['250.5', '1002', '25']
    loc('#dk-amounts').fill('٣٠٠\n٧٠٠' if ar else '300\n700')
    assert [row[1:] for row in download('#dk-sharecsv')[1:]] == [['700','70'],['300','30']]
    loc('#dk-s0').select_option('3')
    expect(loc('#dk-pilotcsv')).to_be_disabled()
    loc('#dk-e0').fill('=' + note)
    assert download('#dk-pilotcsv')[1][-1] == "'=" + note
    next_tool('audit')

    assert [amount('#au-'+k) for k in ('paid','owed','excess','returned','balance')] == [
        96000, 48000, 48000, 30000, 18000]
    loc('#au-refund').select_option('1')
    assert amount('#au-balance') == 48000
    loc('#au-refund').select_option('2')
    assert amount('#au-balance') == 0
    loc('#au-bank').select_option('1')
    expect(loc('#au-refund-block')).to_be_hidden()
    assert amount('#au-excess') == 0
    loc('#au-bank').select_option('2')
    assert amount('#au-balance') is None
    loc('#au-bank').select_option('0')
    loc('#au-refund').select_option('0')
    if not loc('#au-note').is_visible():
        loc('.au-actions summary').first.click()
    loc('#au-owner').fill(note)
    assert note in download('#au-note','txt')
    expect(loc('[data-check]')).to_have_count(72)
    loc('#au-query').fill('B٢١' if ar else 'B21')
    loc('#check-B21').click()
    loc('#au-result').select_option('2')
    loc('#au-ref').fill('Demo-21')
    expect(loc('#au-progress')).to_have_js_property('value', 0)
    loc('#au-test').fill(note)
    expect(loc('#au-progress')).to_have_js_property('value', 1)
    loc('#au-close').click()
    rows = download('#au-csv')
    assert len(rows) == 73 and next(r for r in rows if r[0]=='B21')[4:6] == ['Demo-21', note]
    data = download('#au-json', 'json')
    assert json.loads(data)['data']['B21'][:3] == ['2', 'Demo-21', note]
    assert note in download('#au-report','txt')
    verify()
    page.reload()
    expect(loc('#au-progress')).to_have_js_property('value', 0)
    if not loc('#au-load').is_visible():
        loc('.au-restore summary').click()
    loc('#au-file').set_input_files({'name':'exercise.json', 'mimeType':'application/json',
                                     'buffer':data.encode('utf-8')})
    loc('#au-load').click()
    expect(loc('#au-progress')).to_have_js_property('value', 1)
    next_tool('roadmap')

    expect(loc('.rm-row')).to_have_count(8)
    expect(loc('.rm-path')).to_have_count(6)
    loc('#rm-example').click()
    expect(loc('#rm-now-1')).to_have_value('2')
    loc('#rm-goal-1').select_option('5')
    loc('#rm-owner').fill(owner)
    loc('#rm-role').select_option('5')
    expect(loc('#rm-path-5')).to_be_visible()
    plan = download('#rm-export')
    assert len(plan) == 9 and plan[2][2:4] == ['2','5'] and plan[2][5] == owner
    switch(other, alternate + 'roadmap/')
    expect(loc('#rm-owner')).to_have_value(owner)
    expect(loc('#rm-goal-1')).to_have_value('5')
    expect(loc('#rm-path-5')).to_be_visible()
    switch(lang, prefix + 'roadmap/')
    loc('#rm-clear').click()
    loc('#rm-no').click()
    expect(loc('#rm-owner')).to_have_value(owner)
    loc('#rm-clear').click()
    loc('#rm-yes').click()
    expect(loc('#rm-now-1')).to_have_value('')
    assert owner not in page.evaluate('JSON.stringify(sessionStorage)')
    next_tool('insights')

    expect(loc('.is-show')).to_have_count(8)
    expect(loc('[data-ix=poster]')).to_have_count(12)
    loc('#is-back').click()
    expect(loc('#is-pick')).to_have_value('viz-performance')
    loc('#is-next').click()
    expect(loc('#is-pick')).to_have_value('viz-spend')
    loc('#is-pick').select_option('viz-coverage')
    assert download('#viz-coverage [data-ix=csv]')[1] == ['720000', '900000', '85']
    poster = download('#poster-cycle [data-ix=poster]', 'html')
    assert f'lang="{lang}" dir="{direction}"' in poster and '<svg' in poster and '<script' not in poster
    switch(other, alternate + 'insights/#viz-coverage')
    expect(loc('#viz-coverage')).to_be_visible()
    switch(lang, prefix + 'insights/#viz-coverage')
    # The translated HTML can be visible before its deferred script runs.
    # Establish that the saved list is ready before choosing a menu layout.
    expect(loc('#saved-open')).to_have_js_property('hidden', False)
    if not loc('#saved-open').is_visible():
        loc('header .menu').click()
    loc('#saved-open').click()
    expect(loc('.sv-list a')).to_have_count(2)
    loc(f'.sv-list a[href="{prefix}ai/#job-clauses"]').click()
    expect(loc('#ai-job')).to_have_value('job-clauses')
    verify()
    ctx.close()
    print('PASS', browser.browser_type.name, lang, width, flush=True)


def linked_chart(browser, origin, ar, mobile):
    """Check the section in the viewport before clicks scroll it into view."""
    lang = 'ar' if ar else 'en'
    prefix = '/ar/' if ar else '/'
    width = 390 if mobile else 1440
    ctx = browser.new_context(viewport={'width': width, 'height': 860},
                              locale='ar-SA' if ar else 'en-US', has_touch=mobile,
                              accept_downloads=True, service_workers='block',
                              reduced_motion='reduce' if mobile else 'no-preference')
    pending, blocked, unexpected = [], [], []
    stage = 'pause'
    slug = '#viz-coverage'
    ids = ['viz-' + x for x in ('spend', 'cycle', 'stages', 'pareto', 'coverage', 'risk', 'savings', 'performance')]

    def respond(route):
        req = route.request
        if not req.url.startswith(origin + '/') or req.method != 'GET' or req.post_data:
            unexpected.append(req.method)
            return route.abort()
        if req.url.startswith(origin + '/assets/v/sp-') and req.url.endswith('.js'):
            if stage == 'pause':
                pending.append(route)
                return
            if stage == 'drop':
                blocked.append(req.url)
                return route.abort('failed')
        route.continue_()

    ctx.route('**/*', respond)
    page = ctx.new_page()
    loc = page.locator
    page.on('pageerror', lambda e: unexpected.append(str(e)))
    page.set_default_timeout(15000)

    def seen(selector):
        return loc(selector).evaluate("""node => {
            const r = node.getBoundingClientRect();
            const header = document.querySelector('header').getBoundingClientRect();
            return r.height > 0 && r.y >= Math.max(0, header.bottom) - 1 &&
                r.bottom <= innerHeight + 1 && r.left >= -1 && r.right <= innerWidth + 1;
        }""")

    def waiting():
        expect(loc('#sp-on-hold')).to_be_visible(timeout=18000)
        page.wait_for_timeout(350)
        assert page.url.endswith(slug)
        shown = loc('.is-show:visible').evaluate_all('nodes => nodes.map(n => n.id)')
        assert shown[0] == 'viz-coverage' and sorted(shown) == sorted(ids)
        assert seen('#viz-coverage h3.is-question') and seen('#sp-on-hold')
        assert loc('#is-pick').is_disabled() and loc('#viz-coverage [data-ix=csv]').is_disabled()
        assert not unexpected

    def ready():
        page.wait_for_load_state('load')
        expect(loc('#sp-on-hold')).to_have_count(0)
        expect(loc('#is-pick')).to_have_value('viz-coverage')
        page.wait_for_timeout(520)
        assert seen('#viz-coverage h3.is-question') and page.url.endswith(slug)
        expect(loc('.is-show:visible')).to_have_count(1)
        assert loc('#is-pick option').evaluate_all('items => items.map(x => x.value)') == ids
        assert loc('#viz-coverage [data-ix=csv]').is_enabled()
        assert not unexpected

    try:
        page.goto(origin + prefix + 'insights/' + slug, wait_until='commit')
        waiting()
        assert len(pending) == 1
        stage = 'resume'
        pending.pop().continue_()
        ready()
        stage = 'drop'
        page.reload(wait_until='commit')
        waiting()
        assert len(blocked) == 1
        stage = 'reload'
        page.reload(wait_until='commit')
        ready()
        for direction in ['next', 'back']:
            delta = 1 if direction == 'next' else -1
            for n in range(1, 9):
                name = ids[(4 + n * delta) % len(ids)]
                loc('#is-' + direction).click()
                expect(loc('#is-pick')).to_have_value(name)
                expect(loc('#' + name)).to_be_visible()
                assert page.url.endswith('#' + name)
        assert not pending and not unexpected
        print('PASS linked chart', browser.browser_type.name, lang, width, flush=True)
    finally:
        ctx.close()


def run(args):
    Site.policy = next(line.split(': ',1)[1] for line in (args.root/'_headers').read_text().splitlines()
                       if line.strip().startswith('Content-Security-Policy:'))
    with TestServer(('127.0.0.1', 0), functools.partial(Site, directory=args.root)) as http:
        threading.Thread(target=http.serve_forever, daemon=True).start()
        origin = f'http://127.0.0.1:{http.server_port}'
        with sync_playwright() as pw:
            for name in args.engines:
                engine = getattr(pw, name)
                executable = args.chromium if name == 'chromium' and args.chromium else None
                browser = engine.launch(executable_path=executable)
                print(name, browser.version, flush=True)
                for ar in (False, True):
                    for mobile in (True, False):
                        check(browser, origin, ar, mobile)
                        linked_chart(browser, origin, ar, mobile)
                browser.close()
        http.shutdown()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('root', type=Path, help='Built public directory')
    parser.add_argument('--chromium', help='Override local Chromium executable')
    parser.add_argument('--engines', nargs='+', default=['chromium','firefox','webkit'],
                        choices=['chromium','firefox','webkit'])
    run(parser.parse_args())
