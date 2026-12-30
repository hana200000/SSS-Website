"""Use synthetic inputs. Never follow an outbound link or submit real inquiries."""
import argparse
import functools
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

from playwright.sync_api import sync_playwright, expect


class TestServer(ThreadingHTTPServer):
    request_queue_size = 128


class Site(SimpleHTTPRequestHandler):
    def copyfile(self, source, outputfile):
        try:
            super().copyfile(source, outputfile)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            # A quick page change can cancel a lazy image in flight.
            pass

    def log_message(self, *_):
        pass

    def end_headers(self):
        # Match the production document policy during local interaction tests.
        self.send_header("Content-Security-Policy", self.policy)
        super().end_headers()


def check(browser, origin, ar, mobile):
    ctx = browser.new_context(viewport={"width": 390 if mobile else 1440, "height": 860},
                              service_workers="block",
                              reduced_motion="reduce" if mobile else "no-preference",
                              locale="ar-SA" if ar else "en-US")
    page = ctx.new_page()
    page.set_default_timeout(6000)
    errors = []
    marker = "PrivateExampleZX"
    page.on("pageerror", lambda e: errors.append(str(e)))

    def inspect(route):
        req = route.request
        if (not req.url.startswith(origin + "/") or marker in unquote(req.url)
                or req.method != "GET" or req.post_data):
            errors.append("Unexpected request on " + urlparse(page.url).path)
            route.abort()
        else:
            route.continue_()

    ctx.route("**/*", inspect)
    root = "/ar/" if ar else "/"
    base = origin + root
    loc = page.locator

    def private():
        assert marker not in unquote(page.url)
        assert marker not in page.evaluate("JSON.stringify([sessionStorage,localStorage])")
        assert not errors, errors

    def open_nav():
        if loc("header .menu").is_visible() and not loc("#nav").is_visible():
            loc("header .menu").click()

    page.goto(base)
    expect(loc("html")).to_have_attribute("lang", "ar" if ar else "en")
    assert page.evaluate("getComputedStyle(document.body).direction") == ("rtl" if ar else "ltr")
    # Keep the guided exercise and distinguish it from the two-excerpt tool.
    legacy_menu = ['decision/', 'lab/', 'templates/', 'audit/', 'desk/', 'toolkit/', 'ai/',
                   'practice/', 'practice/#clauses', 'desk/#buying', 'hub/#guide', 'academy/',
                   'learn/#lifecycle', 'roadmap/', 'roadmap/#careers', 'insights/', 'library/',
                   'dictionary/', 'books/', 'insights/#posters', 'journal/', 'desk/#saudi',
                   'about/', 'services/consulting/', 'services/training/', 'cases/', 'services/']
    groups = [
        ('17-stage journey','رحلة من 17 مرحلة','procurement-journey templates procurement-decisions procurement-agent dashboard procurement-maturity'),
        ('Analysis toolkit','أدوات التحليل','toolkit adviser sourcing-studio compare decision sourcing-studio/rfp ai explore'),
        ('Excellence library','مكتبة التميّز','excellence procurement-principles research compare-software field-guide fieldnotes academy library'),
        ('Executive CV','السيرة التنفيذية','about portfolio services/consulting services/training cases services')]
    expect(loc('#nav details')).to_have_count(4)
    open_nav()
    for index,(en,arabic,paths) in enumerate(groups):
        details=loc('#nav details').nth(index)
        details.locator('summary').press('Enter')
        links = details.locator('a')
        assert links.evaluate_all("arr=>arr.map(a=>a.getAttribute('href'))")==[root+s+'/' for s in paths.split()]
        expect(links.first).to_have_accessible_name(arabic if ar else en)
        for link in links.all():
            expect(link).to_be_visible()
            assert link.inner_text().strip()
        details.locator('summary').press('Enter')
    if loc("header .menu").is_visible() and loc("#nav").is_visible():
        loc("header .menu").click()
    expect(loc("#ds-begin")).to_have_attribute("href", root+"procurement-journey/")
    expect(loc("#ds-edit")).to_have_js_property("href", base+"compare/#example-200")
    expect(loc("#quick-start a").first).to_have_attribute("href", root+"templates/")
    expect(loc('#risk-radar, #exposure, .ds-radar')).to_have_count(0)
    # Open the compact comparison first. The detailed example must follow the same units.
    loc('#quick-cost [data-units="300"]').click()
    loc('.ds-advanced > summary').click()
    expect(loc("#quantity")).to_have_value("300")
    loc('[data-q="400"]').click()
    expect(loc("#quantity")).to_have_value("400")
    loc("#continue-example").click()
    expect(page).to_have_url(base+"decision/")
    digits = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
    assert loc("#ssd-units").input_value().translate(digits) == "400"
    assert "300" in loc("#ssd-live").inner_text().translate(digits)
    expect(loc("#ssd-export")).to_be_enabled()
    loc("header .w-lang > summary").click()
    loc("header .language:visible").click()
    expect(loc("html")).to_have_attribute("lang", "en" if ar else "ar")
    assert loc("#ssd-units").input_value().translate(digits) == "400"
    page.goto(base)
    open_nav()
    loc("#nav summary").nth(1).click()
    loc('#nav a[href="'+root+'decision/"]').click()
    expect(page).to_have_url(base+"decision/")
    expect(loc('#footer-nav6 a[href="'+root+'decision/"]')).to_have_count(1)
    # Check readiness independently of the mobile menu's collapsed state.
    expect(loc("#saved-open")).to_have_js_property("hidden", False)
    if not loc("#saved-open").is_visible():
        open_nav()
    loc("#saved-open").click()
    loc(".sv-current").click()
    expect(loc(".sv-list a").first).to_have_attribute("href", root+"decision/")
    page.keyboard.press("Escape")
    expect(loc("#saved-panel")).to_be_hidden()
    page.goto(base)
    loc("#find-open").click()
    loc("#find5").fill("قارن العروض" if ar else "Compare offers")
    expect(loc('#find-list a[href="'+root+'decision/"]').first).to_be_visible()
    page.keyboard.press("Escape")
    expect(loc("#find5")).to_have_value("")
    page.keyboard.press("Escape")
    expect(loc("#finder5")).to_be_hidden()
    open_nav()
    loc("#nav summary").nth(1).click()
    loc('#nav a[href="'+root+'explore/"]').click()
    expect(page).to_have_url(base+"explore/")
    # The expanded directory still works after a filter with no matches.
    directory = loc('#w-filter')
    directory.fill('xyzzyzx')
    expect(loc('.w-groups li:visible')).to_have_count(0)
    directory.press('Escape')
    expect(directory).to_have_value('')
    for details in loc('.w-groups details').all():
        if details.get_attribute('open') is None:
            details.locator('summary').press('Enter')
    expect(loc('.w-groups li:visible')).to_have_count(98)
    expect(loc('main a:visible')).to_have_count(99)
    # Secondary routes moved from the header into the browsable directory.
    for path in legacy_menu+['brief/','allocation/','verify/','wording/','lines/','dashboard/','excellence/','sourcing-studio/']:
        slug=path.split('#')[0]
        old=loc('main a[href="'+root+slug+'"]')
        expect(old).to_have_count(1)
        expect(old).to_be_visible()
    loc('main a[href="'+root+'hub/"]').click()
    expect(page).to_have_url(base+'hub/')
    loc("#guide-role").select_option(index=1)
    loc("#guide-query").fill(("هل نجدد العقد؟ " if ar else "Should we renew the contract? ")+marker)
    loc("#guide-query").press("Enter")
    expect(loc("#guide-task")).to_have_value("renew")
    expect(loc('#guide-result a[href="'+root+'renewal-memo/"]')).to_be_visible()
    private()
    loc("#guide-query").fill("xyzzyzx")
    loc("#guide-find").click()
    expect(loc("#guide-help")).to_be_visible()
    page.goto(base)
    # Confirm that both the immediate hero and the deferred illustrations work under CSP.
    expect(loc("#harbor .ds-reel")).to_be_visible()
    expect(loc("header .brand")).to_be_visible()
    expect(loc("#quick-start a")).to_have_count(4)
    assert loc('#quick-start a').evaluate_all('arr=>arr.map(e=>e.getAttribute("href"))')==[root+path+'/' for path in ('templates','dashboard','excellence','toolkit')]
    frames=loc('#harbor .ds-photo')
    expect(frames).to_have_count(3)
    for i,name in enumerate(('voyage','assembly','sunrise')):
        button=loc('#harbor [data-scene]').nth(i)
        button.click()
        expect(button).to_have_attribute("aria-pressed","true")
        frame=frames.nth(i)
        page.wait_for_function('(i)=>{const e=document.querySelectorAll("#harbor .ds-photo")[i];return e.complete && e.naturalWidth>0}',arg=i)
        src=frame.evaluate('img=>img.currentSrc')
        assert '/assets/v/'+name+'-' in src and src.endswith('.webp'), src
    expect(loc('main a[href="'+root+'practice/#clauses"]')).to_have_count(1)
    loc('#gx-check > summary').click()
    expect(loc('.gx-result a')).to_have_attribute('href',root+'procurement-journey/#mobilise')
    private()
    loc('main a[href="'+root+'contact/?topic=leadership"]').click()
    expect(loc("#subject")).to_have_value("leadership")
    page.goto(base)
    open_nav()
    loc('#nav summary').nth(3).click()
    loc('#nav a[href="'+root+'services/consulting/"]').click()
    loc('main a[href="'+root+'contact/?topic=consulting"]').first.click()
    expect(loc("#subject")).to_have_value("consulting")
    loc("#fullname").fill("اختبار تجريبي" if ar else "Synthetic test")
    loc("#email").fill("invalid")
    loc("#message").fill(("أرغب في مراجعة قرار التجديد. " if ar else "Review the renewal decision. ")+marker)
    loc("#send-inquiry").click()
    expect(loc("#email")).to_be_focused()
    expect(loc("#err-email")).to_be_visible()
    loc("#email").fill("test@example.invalid")
    expect(loc("#err-email")).to_have_count(0)
    assert marker in loc("#message").input_value()
    private()
    ctx.close()
    print("PASS", browser.browser_type.name, root, "mobile" if mobile else "desktop", flush=True)


def journeys(browser, origin):
    for ar in (False, True):
        for mobile in (True, False):
            check(browser, origin, ar, mobile)
    for root in ["/", "/ar/"]:
        page = browser.new_page(java_script_enabled=False)
        page.goto(origin+root+"hub/#guide")
        expect(page.locator(".guide-basic a").first).to_be_visible()
        page.close()


def run(args, suite=journeys):
    Site.policy = next(s.split(": ", 1)[1] for s in (args.root / "_headers").read_text().splitlines()
                       if s.strip().startswith("Content-Security-Policy:"))
    with TestServer(("127.0.0.1", 0), functools.partial(Site, directory=args.root)) as http:
        threading.Thread(target=http.serve_forever, daemon=True).start()
        origin = f"http://127.0.0.1:{http.server_port}"
        try:
            with sync_playwright() as pw:
                for name in args.engines:
                    engine = getattr(pw, name)
                    executable = args.chromium if name == "chromium" and args.chromium else None
                    browser = engine.launch(executable_path=executable)
                    try:
                        print(name, browser.version, flush=True)
                        suite(browser, origin)
                    finally:
                        browser.close()
        finally:
            http.shutdown()


def main(suite):
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path, help="Built public directory")
    parser.add_argument("--chromium", help="Override local Chromium executable")
    parser.add_argument("--engines", nargs="+", default=["chromium", "firefox", "webkit"],
                        choices=["chromium", "firefox", "webkit"])
    run(parser.parse_args(), suite)


if __name__ == "__main__":
    main(journeys)
