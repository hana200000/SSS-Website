"""Exercise the catalog, including a genuine missing index, without leaving loopback."""
from urllib.parse import urlsplit, unquote
from playwright.sync_api import expect
from check_journeys import main


def check(browser, origin, ar, width):
    prefix = '/ar/' if ar else '/'
    language = 'ar' if ar else 'en'
    other = '/' if ar else '/ar/'
    context = browser.new_context(viewport={'width':width, 'height':840}, reduced_motion='reduce',
                                  locale='ar-SA' if ar else 'en-US', service_workers='block')
    page = context.new_page()
    page.set_default_timeout(8000)
    errors, requests = [], []
    page.on('pageerror',lambda exc: errors.append(str(exc)))
    blocked = False

    def intercept(route):
        req = route.request
        if req.method != 'GET' or not req.url.startswith(origin+'/') or 'LocalOnlyZX' in unquote(req.url):
            errors.append('Unexpected request')
            return route.abort()
        if '/finder-' in req.url and urlsplit(req.url).path.endswith('.json'):
            requests.append(req.url)
            if blocked:
                return route.abort()
        route.continue_()

    context.route('**/*',intercept)
    loc = page.locator
    url = origin + prefix + 'library/'
    # Mismatched HTML and script versions cannot be repaired by another
    # request for the same index. Keep static navigation available.
    def stale(route):
        response = route.fetch()
        body = response.text()
        assert body.count('data-catalog="') == 1
        route.fulfill(response=response,body=body.replace('data-catalog="','data-catalog="stale-'))
    page.route(url,stale,times=1)
    page.goto(url)
    expect(loc('#search')).to_be_disabled()
    expect(loc('#library-direct a')).to_be_visible()
    expect(loc('#more')).to_be_hidden()
    expect(loc('#list article')).to_have_count(12)
    loc('#archive-rest summary').click()
    expect(loc('#archive-rest a').last).to_be_visible()
    assert not requests and not errors
    page.goto(url)
    search = loc('#search')
    expect(loc('#list article')).to_have_count(12)
    assert not requests, 'Keep the full catalog off the first paint'
    loc('#more').focus()
    page.keyboard.press('Enter')
    expect(loc('#list article')).to_have_count(24)
    expect(loc('#list article h2 a').nth(12)).to_be_focused()
    expect(loc('#feedstatus')).to_be_hidden()
    assert len(requests) == 1
    assert page.evaluate("document.querySelector('[data-catalog]').dataset.catalog === SSFinder.revision")
    loc('#kind').select_option('template')
    search.fill('RFP')
    expect(loc('#lib-hits a').first).to_have_attribute('href',prefix+'templates/#rfp')
    expect(loc('#lib-hits a[href="'+prefix+'workbooks/#rfp"]')).to_have_count(1)
    expect(loc('#lib-hits a[href="'+prefix+'playbooks/#play-rfp"]')).to_have_count(1)
    groups = loc('#lib-hits a span').all_text_contents()
    assert len(groups)==len(set(groups)), groups
    assert not loc('#list article').count()
    assert len(requests) == 1
    loc('header .w-lang > summary').click();loc('header .language').click()
    expect(search).to_have_value('RFP')
    expect(loc('#kind')).to_have_value('template')
    expect(loc('#lib-hits a').first).to_have_attribute('href',other+'templates/#rfp')
    loc('#clear').click()
    expect(search).to_be_focused()
    expect(loc('#list article')).to_have_count(12)
    # Visitors describe a type or format as well as the subject. Both search
    # languages should find the same local files and tools in either interface.
    for phrase, path in [
        ('RFI template','workbooks/#rfi'),
        ('risk register Excel','workbooks/#risk-register'),
        ('سجل المخاطر إكسل','workbooks/#risk-register'),
        ('نموذج خطة التفاوض وورد','workbooks/#negotiation'),
        ('EOQ calculator','calculators/#eoq'),
        ('حاسبة التكلفة الإجمالية للملكية','calculators/#tco'),
        ('تركز الموردين','desk/#calculate'),
    ]:
        search.fill(phrase)
        expect(loc('#lib-hits a[href="'+other+path+'"]')).to_be_visible()
    loc('#clear').click()
    loc('#kind').select_option('insight')
    loc('#topic').select_option('Procurement')
    loc('#language').select_option('ar')
    expect(loc('#list article').first).to_be_visible()
    assert loc('#list article').evaluate_all("nodes=>nodes.every(n=>n.dataset.topic==='Procurement'&&n.dataset.language==='ar')")
    search.fill('LocalOnlyZX')
    expect(loc('#none')).to_be_visible()
    loc('#clear').click()
    assert not urlsplit(page.url).fragment
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    blocked = True
    page.goto(url)
    loc('#more').click()
    expect(loc('#feedstatus button')).to_be_focused()
    expect(loc('#list')).to_be_visible()
    expect(loc('#more')).to_be_hidden()
    page.goto(url+'#q=RFP')
    expect(loc('#feedstatus button')).to_be_visible()
    expect(loc('#list')).to_be_hidden()
    expect(loc('#archive-rest summary')).to_be_visible()
    blocked = False
    loc('#feedstatus button').click()
    expect(loc('#lib-hits a').first).to_be_visible()
    expect(loc('#feedstatus')).to_be_hidden()
    page.goto(origin+prefix+'workbooks/')
    for phrase,key in [('RFI template','rfi'), ('risk register Excel','risk-register'),
                       ('نموذج خطة التفاوض وورد','negotiation'), ('R.A.C.I. template','raci')]:
        loc('#kit-filter').fill(phrase)
        expect(loc('article#'+key)).to_be_visible()
    loc('#kit-filter').fill('risk register docx')
    expect(loc('article#risk-register')).to_be_hidden()
    loc('#kit-reset').click()
    expect(loc('article.v3-book:visible')).to_have_count(25)
    assert not errors, errors
    context.close()
    print('PASS', browser.browser_type.name, language, width, flush=True)


def libraries(browser,origin):
    for ar in (False,True):
        for width in (320,390,1280):
            check(browser,origin,ar,width)


if __name__ == '__main__':
    main(libraries)
