"""Use synthetic inputs. Never follow an outbound link or submit real inquiries."""
import argparse
import functools
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

from playwright.sync_api import sync_playwright, expect


class Site(SimpleHTTPRequestHandler):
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
    expect(loc("#nav details a")).to_have_count(27)
    expect(loc(".launch13 a").first).to_have_attribute("href", root+"decision/")
    loc(".pilot9 a").click()
    # Wait for the animated anchor transition to settle before selecting a quantity.
    page.wait_for_function("""() => {
      const top = document.querySelector('#compare').getBoundingClientRect().top;
      const stable = Math.abs(window.lastCompareTop - top) < 0.1;
      window.lastCompareTop = top;
      return top < innerHeight * 0.45 && stable;
    }""")
    loc('[data-q="400"]').click()
    expect(loc("#quantity")).to_have_value("400")
    loc("#continue-example").click()
    expect(page).to_have_url(base+"decision/")
    digits = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
    assert loc("#ssd-units").input_value().translate(digits) == "400"
    assert "300" in loc("#ssd-live").inner_text().translate(digits)
    expect(loc("#ssd-export")).to_be_enabled()
    loc("header .language").click()
    expect(loc("html")).to_have_attribute("lang", "en" if ar else "ar")
    assert loc("#ssd-units").input_value().translate(digits) == "400"
    page.goto(base)
    open_nav()
    loc("#nav summary").first.click()
    loc('#nav a[href="'+root+'decision/"]').click()
    expect(page).to_have_url(base+"decision/")
    expect(loc('#footer-nav6 a[href="'+root+'decision/"]')).to_have_count(1)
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
    loc("#nav summary").nth(2).click()
    loc('#nav a[href="'+root+'hub/#guide"]').click()
    expect(page).to_have_url(base+"hub/#guide")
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
    assert loc('img[src="/assets/pavilion.webp"]').evaluate("img => img.complete && img.naturalWidth > 0")
    loc("[data-harbor-glass]").scroll_into_view_if_needed()
    expect(loc("[data-harbor-glass] canvas.glass10")).to_have_count(1)
    loc("#academy .wrap > figure").scroll_into_view_if_needed()
    if mobile:
        expect(loc("#academy .voyage10")).to_have_count(0)
    else:
        expect(loc("#academy .voyage10")).to_have_count(1)
    loc(".bookcase10").scroll_into_view_if_needed()
    expect(loc(".turn10 button")).to_have_count(2)
    loc(".turn10 button").last.click()
    expect(loc(".bookcase10 .spine7").nth(1)).to_have_attribute("data-layer", "0")
    private()
    page.goto(base)
    loc(".launch13 a").last.click()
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
    with ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Site, directory=args.root)) as http:
        threading.Thread(target=http.serve_forever, daemon=True).start()
        origin = f"http://127.0.0.1:{http.server_port}"
        with sync_playwright() as pw:
            for name in args.engines:
                engine = getattr(pw, name)
                executable = args.chromium if name == "chromium" and args.chromium else engine.executable_path
                browser = engine.launch(executable_path=executable)
                print(name, browser.version, flush=True)
                suite(browser, origin)
                browser.close()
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
