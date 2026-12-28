"""Regression checks for revised RFP evidence, coverage, OTIF, cycle and count labels."""
from datetime import date, timedelta
from pathlib import Path
from playwright.sync_api import expect
from check_journeys import main

HEADER = "order_id,requested,released,category,supplier,spend_sar,baseline_sar,contract,otif"


def audit(browser, origin):
    for ar in [False, True]:
        lang = 'ar' if ar else 'en'
        base = origin + ('/ar/' if ar else '/')
        ctx = browser.new_context(viewport={'width': 390, 'height': 844},
                                  service_workers='block', reduced_motion='reduce',
                                  accept_downloads=True)
        errors = []

        def guard(route):
            r = route.request
            if r.method == 'GET' and r.url.startswith(origin + '/') and not r.post_data:
                route.continue_()
            else:
                errors.append('unexpected request')
                route.abort()

        ctx.route('**/*', guard)
        p = ctx.new_page()
        p.set_default_timeout(6000)
        p.on('pageerror', lambda exc: errors.append(str(exc)))
        loc = p.locator

        def click(name):
            loc('#' + name).click()

        def fill(name, value):
            loc('#' + name).fill(str(value))

        def download(name):
            with p.expect_download() as event:
                click(name)
            return Path(event.value.path()).read_text(encoding='utf-8-sig')

        def overflow():
            p.evaluate('document.fonts.ready')
            for w in (320, 390, 768, 1440):
                p.set_viewport_size({'width': w, 'height': 880})
                assert p.evaluate('document.documentElement.scrollWidth <= innerWidth+1'), (lang, w)

        def stale():
            assert loc('#iq-save').is_disabled() and loc('#iq-result').is_hidden()

        def blocked():
            stale()
            click('iq-run')
            stale()
            assert loc('#iq-warning').inner_text()

        def values(ids, expected):
            actual = [loc('#' + k).input_value() for k in ids.split()]
            assert actual == expected, (ids, actual, expected)

        def submit():
            click('iq-run')
            assert loc('#iq-save').is_enabled(), loc('#iq-warning').inner_text()
            return download('iq-save')

        p.goto(base + 'sourcing-studio/rfp/')
        click('iq-example')
        initial = submit()
        assert '81.0' in initial and '75.0' in initial and 'A §1' in initial
        fill('gate1', 'تأمين إلكتروني' if ar else 'Cyber insurance')
        fill('criterion1', 'كفاءة الطاقة' if ar else 'Energy efficiency')
        values('ag1 ae1 bg1 be1 as1 ar1 bs1 br1', [''] * 8)
        values('ag2 bg2 as2 br3', ['pass', 'pass', '3', 'B §5'])
        blocked()
        for k in 'ab':
            loc('#' + k + 'g1').select_option('pass')
            fill(k + 'e1', k + ' revised permit')
        blocked()
        for k in 'ab':
            fill(k + 's1', 3)
            fill(k + 'r1', k + ' revised method')
        revised = submit()
        assert 'A §1' not in revised and 'A §3' not in revised and 'B §3' not in revised
        assert 'A §2' in revised and 'B §5' in revised and 'a revised method' in revised
        assert ('الإصدار 2' if ar else 'Version 2') in revised
        assert ('الشرط 1' if ar else 'Requirement 1') in revised
        assert submit() == revised
        fill('w1', 20)
        fill('w2', 55)
        fill('rfp-reason', 'QA')
        blocked()
        expect(loc('#rfp-approved')).to_be_focused()
        loc('#rfp-approved').check()
        weighted = submit()
        assert ('الإصدار 3' if ar else 'Version 3') in weighted
        assert '55%' in weighted and 'a revised method' in weighted
        overflow()
        fill('aid', 'C-03')
        values('ag1 ag2 ae1 ae2 as1 ar1 ar2 ar3', [''] * 8)
        values('bg1 bg2 bs2 br3', ['pass', 'pass', '4', 'B §5'])
        blocked()
        click('iq-example')
        loc('#ag2').select_option('pending')
        values('ae2 as1 ar1 as3 ar3', [''] * 5)
        fill('ae2', 'Verify cover')
        pending = submit()
        assert ('معلّقة' if ar else 'on hold') in pending and 'A §5' not in pending
        loc('#ag2').select_option('pass')
        blocked()
        click('iq-example')
        fill('rfp-scope', 'New contract')
        values('ag1 ae1 bs1 br1 ag2 bg2 as2 br3', [''] * 8)
        blocked()
        click('iq-clear')
        assert not loc('#rfp-scope').input_value()
        click('iq-example')
        assert submit() == initial
        print(lang, 'RFP revisions, eligibility, weights, prior references, hold and reset passed', flush=True)

        p.goto(base + 'dashboard/')

        def upload(rows):
            if loc('#ux-import').is_hidden():
                click('ux-load')
            body = '\n'.join([HEADER] + rows)
            loc('#ux-file').set_input_files({'name': 'synthetic.csv', 'mimeType': 'text/csv',
                                             'buffer': body.encode('utf-8')})
            expect(loc('#ux-import')).to_be_hidden()

        def row(i, days, cost='1.00', cover='Y', otif='Y'):
            release = date(2026, 1, 1) + timedelta(days=days)
            return f'PO-{i},2026-01-01,{release},IT,Supplier {i},{cost},,{cover},{otif}'

        for amount, expected in [(89999, '89.999%'), (90000, '90.0%'), (90001, '90.001%')]:
            upload([row(1, 5, f'{amount/100:.2f}'), row(2, 5, f'{(100000-amount)/100:.2f}', 'N')])
            kpi = loc('.ux-kpi').nth(2)
            assert kpi.locator('strong').inner_text() == expected
            assert kpi.locator('small.warn').count() == int(amount < 90000)
            memo = download('ux-report')
            assert expected in memo
            if ar:
                assert 'الحد الأدنى 90%' in memo and 'الحد الأقصى 5 أيام' in memo
                assert '2 من 2' in memo
            if amount == 89999:
                assert '0.01' in memo and '0.01' in kpi.inner_text()
                overflow()
        # Exact half-way rounding can hide a missed 90% threshold.
        upload([row(1, 5, '899.50'), row(2, 5, '100.50', 'N')])
        assert '89.950%' in loc('.ux-kpi').nth(2).inner_text()
        # More than three decimals must still distinguish the side of the threshold.
        upload([row(1, 5, '8999.99'), row(2, 5, '1000.01', 'N')])
        assert '< 90%' in loc('.ux-kpi').nth(2).inner_text()
        # 949 / 999 = 94.995%, mean cycle just above five days.
        upload([row(i, 6 if i == 1 else 5, otif='Y' if i < 950 else 'N') for i in range(1, 1000)])
        for i, label in [(3, '94.995%'), (4, '5.001')]:
            kpi = loc('.ux-kpi').nth(i)
            assert label in kpi.inner_text() and kpi.locator('small.warn').count()
        if ar:
            assert '949 من 999' in loc('.ux-kpi').nth(3).inner_text()
        print(lang, 'coverage 89.95, 89.999, 90, 90.001, 89.9999 and OTIF/cycle edges passed', flush=True)
        for n, (orders, suppliers, days) in {
            1: ('أمر شراء مغلق واحد', 'مورّد واحد', '1.0 يوم'),
            2: ('أمرا شراء مغلقان', 'مورّدان', 'يومان'),
            3: ('3 أوامر شراء مغلقة', '3 مورّدين', '3.0 أيام'),
            11: ('11 أمر شراء مغلقًا', '11 مورّدًا', '11.0 يومًا'),
            100: ('100 أمر شراء مغلق', '100 مورّد', '100.0 يوم')
        }.items():
            upload([row(i, n, cover='N') for i in range(n)])
            memo = download('ux-report')
            if ar:
                for word in [orders, suppliers, days]:
                    assert word in memo, (word, memo[:480])
            else:
                assert f'{n} closed order' in memo and f'{n} supplier' in memo
            assert len(download_by_selector(p, '[data-do="export"]').splitlines()) == n + 1
        upload([row(1, 0), row(2, 0).replace(',IT,', ',Travel,')])
        assert '0.0' in loc('.ux-kpi').nth(4).inner_text()
        loc('#ux-category').select_option('IT')
        loc('#ux-supplier').select_option('Supplier 2')
        assert loc('#ux-report').is_disabled()
        assert ('لا توجد أوامر' if ar else '0 closed orders') in loc('#ux-scope').inner_text()
        print(lang, 'zero, singular, dual, 3, 11, 100 and CSV exports passed', flush=True)
        ctx.close()
        assert not errors, errors


def download_by_selector(page, selector):
    with page.expect_download() as event:
        page.locator(selector).click()
    return Path(event.value.path()).read_text(encoding='utf-8-sig')


if __name__ == '__main__':
    main(audit)
