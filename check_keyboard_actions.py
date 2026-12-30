"""Regression check for a keyboard-only path across the bilingual workspaces.

Use the same local server and content policy as check_journeys.py. Never follow
an outbound link. A successful check requires the actual first Tab to reach
the primary form from a selected stage. Programmatic focus would mask a skip.
"""
from pathlib import Path
from playwright.sync_api import expect

from check_journeys import main


def check(browser, origin, ar, width):
    language = "ar" if ar else "en"
    prefix = "/ar/" if ar else "/"
    base = origin + prefix
    errors = []
    with browser.new_context(viewport={"width": width, "height": 844},
                             locale="ar-SA" if ar else "en-GB",
                             reduced_motion="reduce", service_workers="block",
                             accept_downloads=True) as context:

        def local_get(route):
            request = route.request
            if request.method == "GET" and request.url.startswith(origin + "/"):
                route.continue_()
            else:
                errors.append("Unexpected request")
                route.abort()

        context.route("**/*", local_get)
        page = context.new_page()
        page.set_default_timeout(12000)
        page.on("pageerror", lambda error: errors.append(str(error)))
        find = page.locator

        def tab_to(target, limit=1):
            for _ in range(limit):
                page.keyboard.press("Tab")
                if target.evaluate("a => a === document.activeElement"):
                    break
            expect(target).to_be_focused()
            expect(target).to_be_in_viewport()

        # Both arriving from outside and reloading an existing link must work.
        page.goto(base + "procurement-journey/#sx-pay-resources")
        payment = find("#sx-pay-resources")
        action = payment.locator("a").first
        for reload in (False, True):
            if reload:
                page.reload()
            expect(payment.locator("h3")).to_be_focused()
            tab_to(action)
            assert action.get_attribute("href") == f"/assets/records/pay-{language}.docx"

        with page.expect_download() as event:
            page.keyboard.press("Enter")
        invoice = event.value
        assert invoice.failure() is None
        assert invoice.suggested_filename.startswith("R14-")
        record = Path(invoice.path()).read_bytes()
        assert record[:2] == b"PK"

        # Native focus can expose only a sliver of the second or final link.
        # A partial intersection is insufficient for a keyboard user.
        page.goto(base + "procurement-journey/")
        page.evaluate("() => document.fonts.ready")
        title = find("#case-amounts > summary")
        title.focus()
        title.press("Enter")
        expect(find("#case-amounts")).to_have_attribute("open", "")
        seen = find("#case-amounts a[data-cash]")
        expect(seen).to_have_count(5)
        for i in range(5):
            item = seen.nth(i)
            tab_to(item)
            expect(item).to_be_in_viewport(ratio=0.99)
            assert item.evaluate("""a => {
              const r = a.getBoundingClientRect()
              const top = document.querySelector("body > header").getBoundingClientRect().bottom
              return r.top >= Math.max(0, top) && a.contains(
                document.elementFromPoint(r.left + r.width/2, r.top + r.height/2))
            }"""), (language, width, i)
        page.keyboard.press("Enter")
        expect(find("#sx-exit-example > summary")).to_be_focused()

        page.goto(base + "templates/")
        search = find("#sx-search")
        search.fill("R١٤")
        search.press("Enter")
        expect(find("#record-pay h2")).to_be_focused()
        tab_to(find("#record-pay .sx-get"), limit=4)
        with page.expect_download() as event:
            page.keyboard.press("Enter")
        assert event.value.failure() is None
        assert Path(event.value.path()).read_bytes() == record

        page.goto(base + "adviser/")
        query = find("#ls-query")
        query.fill("تجديد العقد" if ar else "renew a contract")
        query.press("Enter")
        expect(find("#ls-response")).to_be_focused()
        recommendation = find("#ls-list a").first
        tab_to(recommendation, limit=3)
        assert recommendation.get_attribute("href") == prefix + "fieldnotes/renewal/"
        page.keyboard.press("Enter")
        page.wait_for_url(base + "fieldnotes/renewal/")
        expect(find("main h1")).to_be_visible()
        if width == 390:
            # Recreate a landscape visitor whose rating choices sit on the
            # last visible line. WebKit can focus the wrapped answer offscreen.
            page.set_viewport_size({"width": 720, "height": 388})
            page.goto(base + "procurement-maturity/#organisation")
            page.evaluate("() => document.fonts.ready")
            expect(find("#organisation")).to_be_visible()
            choices = find('input[name="answer0"]')
            expect(choices).to_have_count(6)
            choices.first.focus()
            page.keyboard.press("Space")
            expect(choices.first).to_be_checked()
            page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
            choices.first.evaluate("""a => window.scrollBy({
                top: a.getBoundingClientRect().bottom - document.documentElement.clientHeight + 1,
                behavior: 'instant'
            })""")
            assert choices.last.evaluate("n => n.getBoundingClientRect().top > document.documentElement.clientHeight")
            for key, sequence in (("ArrowDown", range(1, 6)), ("ArrowUp", range(4, -1, -1))):
                for position in sequence:
                    page.keyboard.press(key)
                    current = choices.nth(position)
                    expect(current).to_be_focused()
                    expect(current).to_be_checked()
                    expect(current).to_be_in_viewport(ratio=0.99)
                    assert current.evaluate("""a => {
                        const r = a.getBoundingClientRect();
                        const visible = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
                        const ring = getComputedStyle(a.nextElementSibling);
                        return visible === a && ring.outlineStyle !== 'none' && parseFloat(ring.outlineWidth) >= 2;
                    }""")
            expect(find("#op-count")).to_have_text("1")
            print("PASS wrapped maturity answer", language, flush=True)
        assert not errors, errors[:2]
        print("PASS keyboard actions", language, width, flush=True)


def suite(browser, origin):
    for ar in (False, True):
        for width in (390, 1360):
            check(browser, origin, ar, width)


if __name__ == "__main__":
    main(suite)
