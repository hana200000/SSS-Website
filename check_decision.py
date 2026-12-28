"""Exercise missing fields, cost previews, checks, and weighted scoring locally."""
from playwright.sync_api import expect
from check_journeys import main


def scenarios(browser, origin):
    for ar in (False, True):
        lang = 'ar' if ar else 'en'
        for width in (320, 390, 1280):
            errors = []
            page = browser.new_page(viewport={'width': width, 'height': 780},
                                    locale='ar-SA' if ar else 'en-US', reduced_motion='reduce')
            page.set_default_timeout(6000)
            page.on('pageerror', lambda error: errors.append(str(error)))

            def intercept(route):
                request = route.request
                if request.method == 'GET' and request.url.startswith(origin+'/'):
                    return route.continue_()
                errors.append('Unexpected external request or submission')
                route.abort()

            page.route('**/*', intercept)
            page.goto(origin + ('/ar/' if ar else '/') + 'decision/')

            def field(key):
                return page.locator('#ssd-' + key)

            def check_focus(key):
                expect(field(key)).to_be_focused()
                expect(field(key)).to_have_attribute('aria-invalid', 'true')
                assert field(key).evaluate("""e => e.getAttribute('aria-describedby').split(' ').every(
                  i => document.getElementById(i)?.textContent && i !== 'ssd-alert')""")
                expect(field('reason')).to_be_visible()
                expect(field(key)).to_be_in_viewport()

            if field('results').is_visible():
                field('results').click()
                check_focus('Aprice')
                expect(field('alert').locator('a')).to_have_count(2)
            field('units').fill('٢٠٠' if ar else '200')
            field('Aprice').fill('٤٠' if ar else '40')
            field('Afreight').fill('٩٠٠' if ar else '900')
            if field('results').is_visible():
                field('results').click()
            else:
                field('alert').locator('a[href="#ssd-Bprice"]').click()
            check_focus('Bprice')
            field('Bprice').fill('٤٣' if ar else '43')
            expect(field('export')).to_be_disabled()
            if field('results').is_visible():
                field('results').click()
                expect(field('live')).to_be_focused()
            digits = str.maketrans('٠١٢٣٤٥٦٧٨٩٬', '0123456789,')
            totals = field('live').inner_text().translate(digits)
            assert all(v in totals for v in ('8,900', '8,600', '300')), totals
            expect(field('reason')).to_have_count(0)
            field('alert').locator('a[href="#ssd-Bpass"]').click()
            check_focus('Bpass')
            field('Bpass').select_option('yes')
            field('same').check()
            field('Apass').select_option('no')
            expect(field('export')).to_be_disabled()
            field('Apass').select_option('yes')
            expect(field('export')).to_be_enabled()

            for key, invalid, corrected in [('Bcurrency', 'USD', 'SAR'), ('ships','201','1'),
                                            ('units','1.1','200'), ('Aprice','-5','40'),
                                            ('Bprice','2.325','43')]:
                change = field(key).select_option if key.endswith('currency') else field(key).fill
                change(invalid)
                expect(field('export')).to_be_disabled()
                field('verify').click()
                check_focus(key)
                change(corrected)
                expect(field('export')).to_be_enabled()
            field('names').locator('summary').click()
            for label in ['\u061c','\u2060','ـ','\u0651','\ufe0f','\u200e']:
                for key in ['Aname','Bname']:
                    field(key).fill(label)
                    expect(field('export')).to_be_disabled()
                    expect(field(key)).to_have_attribute('aria-invalid','true')
                    field(key).fill('')
            field('Aname').fill('توريد')
            field('Bname').fill('تـو\u2060ريد')
            expect(field('export')).to_be_disabled()
            field('verify').click()
            check_focus('Bname')
            field('Bname').fill('الشرق')
            expect(field('export')).to_be_enabled()
            field('names').locator('summary').click()
            field('weighted').check()
            for key in ('Aquality', 'Arisk', 'Bquality', 'Brisk'):
                field(key).fill('80')
            expect(field('export')).to_be_enabled()
            weight = field('costW').input_value()
            field('costW').fill('101')
            # A single field can violate both its range and the total weight.
            expect(field('alert').locator('a[href="#ssd-costW"]')).to_have_count(2)
            field('judgment').locator('summary').click()
            field('verify').click()
            check_focus('costW')
            assert len(field('costW').get_attribute('aria-describedby').split()) == 2
            field('costW').fill(weight)
            expect(field('export')).to_be_enabled()
            # A formatting correction does not change quote terms. An edited
            # real price invalidates the affected review and the scope check.
            field('Aprice').fill('٤٠٫٠٠')
            expect(field('export')).to_be_enabled()
            field('Aprice').fill('45')
            expect(field('same')).not_to_be_checked()
            expect(field('Apass')).to_have_value('')
            expect(field('Bpass')).to_have_value('yes')
            expect(field('export')).to_be_disabled()
            expect(field('print')).to_be_disabled()
            expect(field('preview')).to_be_hidden()
            assert field('mode').inner_text().strip()
            field('same').check()
            field('Apass').select_option('yes')
            expect(field('export')).to_be_disabled()
            expect(field('scoresChecked')).not_to_be_checked()
            field('scoresChecked').check()
            expect(field('export')).to_be_enabled()
            field('names').locator('summary').click()
            field('private').uncheck()
            field('Bname').fill('شركة بديلة')
            expect(field('private')).to_be_checked()
            expect(field('same')).not_to_be_checked()
            expect(field('Apass')).to_have_value('yes')
            expect(field('Bpass')).to_have_value('')
            expect(field('export')).to_be_disabled()
            expect(field('print')).to_be_disabled()
            expect(field('preview')).to_be_hidden()
            field('same').check()
            field('Bpass').select_option('yes')
            expect(field('scoresChecked')).not_to_be_checked()
            expect(field('export')).to_be_disabled()
            field('weighted').uncheck()
            expect(field('export')).to_be_enabled()
            field('weighted').check()
            expect(field('export')).to_be_disabled()
            field('scoresChecked').check()
            expect(field('export')).to_be_enabled()
            assert 'شركة بديلة' not in field('memo').text_content()
            field('units').fill('201')
            expect(field('same')).not_to_be_checked()
            expect(field('Apass')).to_have_value('')
            expect(field('Bpass')).to_have_value('')
            expect(field('export')).to_be_disabled()
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            assert not errors, errors
            page.close()
            print('PASS', browser.browser_type.name, lang, width, flush=True)


if __name__ == '__main__':
    main(scenarios)
