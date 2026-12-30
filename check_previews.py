"""Race two local document previews. Never request a supplier or send test data."""
from hashlib import sha256
from urllib.parse import urlsplit

from playwright.sync_api import expect
from check_journeys import main


def check(browser, origin, language, width):
    arabic = language == 'ar'
    context = browser.new_context(viewport={"width": width, "height": 850},
                                  service_workers="block", reduced_motion="reduce")
    page = context.new_page()
    page.set_default_timeout(14000)
    errors, paused, requests = [], [], []
    page.on("pageerror", lambda error: errors.append(str(error)))

    def local_only(route):
        req = route.request
        if req.method == "GET" and req.url.startswith(origin + "/"):
            route.continue_()
        else:
            errors.append((req.method, req.url))
            route.abort()

    def delay(route):
        req = route.request
        assert req.method == "GET" and req.url.startswith(origin + "/assets/")
        requests.append(req.url)
        if len(requests) in (1, 4):
            paused.append(route)
        elif len(requests) == 2:
            route.fulfill(status=200, content_type="image/webp", body=b"corrupt preview")
        else:
            route.continue_()

    context.route("**/*", local_only)
    page.goto(origin + ("/ar/" if arabic else "/") + "templates/#tender-pack")
    loc = page.locator
    loc(".sx-ready").wait_for()
    reader = loc(".sx-views .sx-scroll")
    image = loc("#sx-page-img")
    retry = loc("#sx-retry-page")

    def start(code):
        el = loc("#tender-" + code + " button")
        el.click()
        expect(loc("#sx-document")).to_be_visible()
        return el.get_attribute("data-pages").split()

    def close():
        page.keyboard.press("Escape")
        loc("#sx-document").wait_for(state="hidden")

    def match(path):
        expect(reader).to_have_attribute("aria-busy", "false")
        expect(image).to_be_visible()
        assert image.evaluate("""async (e,path) => {
            await e.decode();
            return e.complete && e.naturalWidth > 0 && new URL(e.currentSrc).pathname === path
                && Math.abs(e.naturalWidth / e.naturalHeight - e.width / e.height) < .025;
        }""", path)
        expect(retry).to_be_hidden()
        expect(loc("#sx-notice")).to_be_empty()

    def busy():
        expect(reader).to_have_attribute("aria-busy", "true")
        expect(image).to_be_hidden()
        expect(loc(".sx-await span")).to_be_visible()
        assert image.evaluate("e=>!e.currentSrc||e.currentSrc===e.src")

    try:
        for number, src in enumerate(start("b0")):
            if number:
                loc("#sx-ahead").click()
            match(src)
        close()

        pattern = origin + "/assets/v/word-e3-" + language + "-*.webp*"
        page.route(pattern, delay)
        workbook = start("e3")
        busy()
        assert len(paused) == 1
        expect(image).to_have_attribute("src", workbook[0])
        expect(image).to_have_attribute("width", "1390")

        # Recover from corruption while the previous page is still downloading.
        loc("#sx-ahead").click()
        expect(retry).to_be_visible()
        assert ("تعذّرت" if arabic else "unavailable") in loc("#sx-notice").inner_text()
        expect(image).to_be_hidden()
        original = loc("#sx-empty-link a")
        with page.expect_download() as event:
            original.click()
        asset = urlsplit(original.get_attribute("href")).path
        assert asset.startswith("/assets/") and asset.endswith(".xlsx")
        reference = page.request.get(origin + asset, max_redirects=0)
        assert reference.status == 200
        assert sha256(event.value.path().read_bytes()).digest() == sha256(reference.body()).digest()
        retry.press("Enter")
        match(workbook[1])
        assert len(requests) == 3 and urlsplit(requests[2]).query == 'preview=1'
        expect(reader).to_be_focused()
        paused[0].continue_()
        page.wait_for_load_state("networkidle")
        match(workbook[1])

        # A delayed spreadsheet must never overwrite a later Word preview.
        loc("#sx-ahead").click()
        busy()
        assert len(paused) == 2
        close()
        other = start("i3")
        match(other[0])
        paused[1].continue_()
        page.wait_for_load_state("networkidle")
        match(other[0])
        close()
        page.unroute(pattern, delay)
        pages = start("e3")
        match(pages[0])
        for number in (1, 2, 1, 0, 1, 0):
            current = pages.index(urlsplit(image.get_attribute("src")).path)
            loc("#sx-ahead" if number > current else "#sx-back").click()
            match(pages[number])
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        close()
        assert not errors, errors
        print("PASS", browser.browser_type.name, language, width,
              "two delayed requests, corruption, original, retry, six reversals", flush=True)
    finally:
        context.close()


def previews(browser, origin):
    for language in ("en", "ar"):
        for width in (360, 1260):
            check(browser, origin, language, width)


if __name__ == "__main__":
    main(previews)
