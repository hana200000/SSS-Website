"""Compare the 15 bilingual examples with independent results, online and offline."""
from io import BytesIO
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from playwright.sync_api import expect
from check_journeys import main


# Primary results of the published examples. The three-year ROI is a
# cumulative return. TCO uses end-of-year discounting and a terminal net cost.
REFERENCE = {
    'bids': 300, 'tco': round(125000 + 24000*(1-1.08**-5)/.08 + 1000/1.08**5, 2),
    'scoring': 87, 'savings': 2800, 'roi': 50,
    'should-cost': round((45/.95 + 90*1.2)*1.12, 2), 'make-buy': 15000,
    'eoq': 632, 'carrying': 20655, 'terms': 300000, 'escalation': 516250,
    'maturity': 58.33, 'risk': 45000, 'productivity': 11.11, 'local-content': 41,
}
DIGITS = str.maketrans('٠١٢٣٤٥٦٧٨٩٫٬', '0123456789.,')


def check(browser, origin, ar, offline, folder):
    lang = 'ar' if ar else 'en'
    errors = []
    page = browser.new_page(viewport={'width':390, 'height':844}, reduced_motion='reduce',
                            locale='ar-SA' if ar else 'en-US', service_workers='block')
    page.on('pageerror', lambda e:errors.append(str(e)))
    page.set_default_timeout(8000)
    if offline:
        # Read the actual packaged HTML without relying on a working network.
        name = 'SS-Sphere-Calculators-'+lang.upper()
        packet = page.request.get(origin+'/assets/'+name+'.zip')
        assert packet.ok
        target = folder/(name+'.html')
        with ZipFile(BytesIO(packet.body())) as archive:
            assert archive.namelist()==[target.name]
            target.write_bytes(archive.read(target.name))
        url = target.as_uri()
    else:
        url = origin+('/ar/' if ar else '/')+'calculators/'

    def intercept(route):
        req = route.request
        if req.method=='GET' and (req.url==url or (not offline and req.url.startswith(origin+'/'))):
            return route.continue_()
        errors.append('Unexpected network request')
        route.abort()

    page.route('**/*',intercept)
    page.goto(url)
    loc = page.locator
    select = loc('#c13-select')
    expect(select.locator('option')).to_have_count(len(REFERENCE))
    expect(loc('#local-content a[href*="mof.gov.sa"]')).to_have_attribute(
        'href','https://www.mof.gov.sa/'+lang+'/new-tenders-procurement-low/local-content')

    confirmations = []
    allow = []
    def reply(dialog):
        confirmations.append((dialog.type,dialog.message))
        if allow and allow.pop(0):
            dialog.accept()
        else:
            dialog.dismiss()
    page.on('dialog',reply)

    def press_during_correction(example):
        # Make a real pointer press before the 180 ms recalculation can move the UI.
        # Releasing outside a button is tested separately. Never synthesize a click.
        field = example.locator('input').last
        value = field.input_value()
        field.fill('1..3')
        field.press('Enter')
        expect(field).to_have_attribute('aria-invalid','true')
        field.press('Control+a')
        target = example.locator('[data-go]')
        target.evaluate("n=>n.scrollIntoView({block:'center',behavior:'instant'})")
        bounds = target.bounding_box()
        page.mouse.move(bounds['x']+bounds['width']/2,bounds['y']+bounds['height']/2)
        page.keyboard.insert_text(value)
        page.mouse.down()
        page.wait_for_timeout(245)
        page.mouse.up()
        expect(example.locator('.c13-result h3')).to_be_focused()
        expect(example.locator('[data-export]')).to_be_enabled()

    def result(section):
        value = section.locator('.c13-numbers dd').first.inner_text().translate(DIGITS).replace(',','')
        return float(re.search(r'-?\d+(?:\.\d+)?',value)[0])

    for key, expected in REFERENCE.items():
        select.select_option(key)
        example = loc('#'+key)
        expect(example).to_be_visible()
        actual = result(example)
        assert actual==expected, (key,actual,expected)
        download = example.locator('[data-export]')
        expect(download).to_be_enabled()
        with page.expect_download() as event:
            download.click()
        memo = event.value.path().read_text(encoding='utf-8-sig')
        assert example.locator('h2').inner_text().strip() in memo and 'NaN' not in memo
        first = example.locator('input').first
        first.fill('-1')
        first.press('Enter')
        expect(first).to_have_attribute('aria-invalid','true')
        expect(download).to_be_disabled()
        reset = example.locator('[data-reset]')
        count = len(confirmations)
        reset.click()
        expect(first).to_have_value('-1')
        expect(download).to_be_disabled()
        assert len(confirmations)==count+1 and confirmations[-1][0]=='confirm'
        assert ('هذه الحاسبة' if ar else 'this calculator') in confirmations[-1][1]
        allow.append(True)
        reset.press('Enter')
        assert not allow and len(confirmations)==count+2
        expect(download).to_be_enabled()
        expect(first).to_be_focused()
        assert result(example)==expected
        reset.press('Space')
        assert len(confirmations)==count+2
        if key=='tco':
            press_during_correction(example)
            assert result(example)==expected
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert not allow and len(confirmations)==2*len(REFERENCE)
    select.select_option('bids')
    for units, difference in [('٢٠٠',300),('300',0),('۴۰۰',300)]:
        loc('#c13-bids-n').fill(units)
        loc('#c13-bids-n').press('Enter')
        assert result(loc('#bids'))==difference
    if not offline:
        loc('#c13-bids-a').fill('٣٧٫٥٠')
        loc('header .w-lang > summary').click()
        loc('header .language:visible').click()
        expect(loc('html')).to_have_attribute('lang','en' if ar else 'ar')
        expect(loc('#c13-bids-a')).to_have_value('٣٧٫٥٠')
        expect(select).to_have_value('bids')
        assert result(loc('#bids'))==1300
    assert not errors, errors
    page.close()
    print('PASS',browser.browser_type.name,lang,'ZIP' if offline else 'web',len(REFERENCE),flush=True)


def calculators(browser,origin):
    with TemporaryDirectory() as folder:
        for ar in (False,True):
            for portable in (False,True):
                check(browser, origin, ar, portable, Path(folder))


if __name__=='__main__':
    main(calculators)
