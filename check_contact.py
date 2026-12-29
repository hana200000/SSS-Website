"""Local contact tests. Intercept every POST and block all other outbound traffic."""
import json
import re
from urllib.parse import parse_qsl, unquote

from playwright.sync_api import expect
from check_journeys import main


def check(browser, origin, ar, width, height):
    mobile = width < 1000
    lang, other = ("ar", "en") if ar else ("en", "ar")
    prefix = "/ar/" if ar else "/"
    ctx = browser.new_context(viewport={"width": width, "height": height}, has_touch=mobile,
                              is_mobile=mobile and browser.browser_type.name != "firefox",
                              locale="ar-SA" if ar else "en-US", service_workers="block",
                              reduced_motion="reduce")
    page = ctx.new_page()
    if width == 390:
        page.clock.install()
    # Do not modify the operating system clipboard during a regression test.
    page.add_init_script("""Object.defineProperty(navigator,'clipboard',{
        value:{writeText:async text=>{window.copiedInquiry=text;}}});""")
    page.set_default_timeout(6000)
    loc = page.locator
    send, feedback = loc("#send-inquiry"), loc("#feedback")
    errors, posts = [], []
    marker = "ContactTestZX"
    page.on("pageerror", lambda e: errors.append(str(e)))

    def switch_language():
        control=loc("header .language")
        if not control.is_visible():
            loc("header .w-lang summary").click()
        control.click()

    def intercept(route):
        req = route.request
        if marker in unquote(req.url):
            errors.append("Visitor data in URL")
            return route.abort()
        if req.method == "GET" and req.url.startswith(origin + "/"):
            return route.continue_()
        if req.method == "POST" and req.url == "https://formsubmit.co/ajax/abdulmajeed@ss-sphere.com":
            body = req.post_data or ""
            payload = json.loads(body) if body.startswith("{") else dict(parse_qsl(body))
            posts.append(payload)
            if len(posts) == 1:
                # Reentrant submission while the original request is unresolved.
                assert send.is_disabled()
                assert loc("#inquiry").get_attribute("aria-busy") == "true"
                assert ("دقيقة" if ar else "minute") in feedback.inner_text()
                loc("#inquiry").evaluate("form => form.requestSubmit()")
                return route.abort()
            if len(posts) == 2:
                result = {"success": "false"}
            elif len(posts) == 3:
                result = {"success": "true", "message": "This form needs activation."}
            else:
                if width==390:
                    # A real delivery took about 105 s. Simulate that delay
                    # while a successful response is still in flight.
                    page.clock.fast_forward(105000)
                    assert send.is_disabled()
                    assert loc('#inquiry').get_attribute('aria-busy')=='true'
                result = {"success": "true"}
            return route.fulfill(json=result, headers={"Access-Control-Allow-Origin": origin})
        errors.append(f"Unexpected {req.method} to {req.url}")
        route.abort()

    ctx.route("**/*", intercept)
    if width in (390, 1440):
        # Only a system-provided prompt may be translated or removed.
        page.goto(origin + prefix + "contact/?topic=publications&book=4")
        expect(send).to_be_enabled()
        titles = {"en": "Procurement Unveiled", "ar": "المشتريات من المفاهيم الأساسية"}
        expect(loc("#message")).to_have_value(re.compile(titles[lang]))
        switch_language()
        expect(loc("html")).to_have_attribute("lang", other)
        expect(loc("#message")).to_have_value(re.compile(titles[other]))
        assert "?" not in page.url
        loc("#subject").select_option("training")
        expect(loc("#message")).to_have_value("")
        loc("#subject").select_option("publications")
        expect(loc("#message")).to_have_value(re.compile(titles[other]))
        edited = loc("#message").input_value() + marker
        loc("#message").fill(edited)
        switch_language()
        expect(loc("html")).to_have_attribute("lang", lang)
        loc("#subject").select_option("training")
        expect(loc("#message")).to_have_value(edited)
        loc("#subject").select_option("publications")
        loc("#message").fill("")
        switch_language()
        expect(loc("html")).to_have_attribute("lang", other)
        expect(loc("#message")).to_have_value("")
        assert not posts and not errors, (posts, errors)
    page.goto(origin + prefix + "contact/")
    expect(loc('#inquiry a[href^="mailto:"]')).to_have_count(0)
    if mobile:
        expect(loc('.inquiry-direct')).to_be_visible()
        expect(loc('.inquiry-direct')).to_have_attribute('href','mailto:abdulmajeed@ss-sphere.com')
    expect(send).to_be_enabled()
    expect(loc(".email-guide")).to_be_hidden()
    click = send.tap if mobile else send.click
    click()
    expect(loc("#fullname")).to_be_focused()
    expect(loc('#inquiry [aria-invalid="true"]')).to_have_count(4)
    expect(loc('#inquiry-errors a')).to_have_count(4)
    loc('#inquiry-errors a[href="#message"]').click()
    expect(loc('#message')).to_be_focused()
    for mark in ['\u200f','\u200b','\u2060','\u0640','\u0651']:
        loc('#fullname').fill(mark)
        loc('#message').fill(mark)
        expect(loc('#inquiry-errors a')).to_have_count(4)
        assert not posts
    loc('#message').fill('A' * 1500)
    expect(loc('#message-count')).to_have_attribute("data-remaining", "0")
    expect(loc('#inquiry-errors a')).to_have_count(3)
    values = {
        "fullname": "زائر تجريبي" if ar else "Sample visitor",
        "email": "test+sample@example.invalid",
        "subject": "training",
        "org": "" if width == 320 else "Training & QA",
        "message": ("أودّ مناقشة تدريب الفريق. " if ar else "Please discuss team training. ")
                   + marker + "\nA&B <example> + 5%",
    }
    for field, value in values.items():
        control = loc("#" + field)
        if field == "subject":
            control.select_option(value)
        else:
            control.fill(value)

    def preserved():
        for field, value in values.items():
            expect(loc("#" + field)).to_have_value(value)
        expect(loc("#inquiry-errors")).to_be_hidden()
        expect(loc("#message-count")).to_have_attribute("data-remaining",str(1500-len(values["message"])))
        assert not errors, errors
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    for language in [other, lang]:
        switch_language()
        expect(loc("html")).to_have_attribute("lang", language)
        expect(loc("html")).to_have_attribute("dir", "rtl" if language == "ar" else "ltr")
        preserved()
        assert not posts
    assert send.bounding_box()["height"] >= 44
    for attempt, state in enumerate(["error", "error", "error", "success"], 1):
        click()
        expect(feedback).to_have_attribute("data-state", state)
        expect(feedback).to_be_visible()
        assert bool(re.search("[ء-ي]", feedback.inner_text())) == ar
        assert len(posts) == attempt and not errors, (posts, errors)
        payload = posts[-1]
        assert payload["name"] == values["fullname"] and payload["email"] == values["email"]
        assert payload.get("organization", "") == values["org"] and payload["topic"]
        assert payload["message"].replace("\r\n", "\n") == values["message"]
        assert "_cc" not in payload and "_autoresponse" not in payload
        assert marker not in page.evaluate("JSON.stringify([location.href, history.state, localStorage, sessionStorage])")
        if state == "error":
            expect(loc('#feedback a')).to_have_attribute("href", "mailto:abdulmajeed@ss-sphere.com")
            loc('#feedback .copy-inquiry').click()
            assert page.evaluate('window.copiedInquiry')==values['message']
            preserved()
            expect(send).to_be_enabled()
    expect(loc('#feedback a')).to_have_count(0)
    expect(loc('#message-count')).to_have_attribute("data-remaining", "1500")
    for field in ("fullname", "email", "org", "message"):
        expect(loc("#" + field)).to_have_value("")
    assert page.url == origin + prefix + "contact/"
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    ctx.close()
    print("PASS", browser.browser_type.name, lang, width, height, flush=True)


def check_email_guide(browser, origin, ar):
    """A failed script request differs from choosing to turn scripting off."""
    path = ("/ar/" if ar else "/") + "contact/?topic=training"
    for enabled in (True, False):
        ctx = browser.new_context(viewport={"width": 390, "height": 844}, java_script_enabled=enabled,
                                  locale="ar-SA" if ar else "en-US", service_workers="block",
                                  reduced_motion="reduce")
        blocked, unexpected = [], []

        def offline(route):
            req = route.request
            if req.method != "GET" or not req.url.startswith(origin + "/"):
                unexpected.append(req.method)
                return route.abort()
            if req.resource_type == "script":
                blocked.append(req.url)
                return route.abort()
            return route.continue_()

        ctx.route("**/*", offline)
        try:
            page = ctx.new_page()
            assert page.goto(origin + path).status == 200
            loc = page.locator
            direct = loc(".inquiry-direct")
            guide = loc(".email-guide")
            expect(direct).to_be_visible()
            expect(direct).to_have_attribute("href", "mailto:abdulmajeed@ss-sphere.com")
            expect(loc("main aside .email-address")).to_be_visible()
            expect(loc("#inquiry")).to_be_hidden()
            expect(loc("#send-inquiry")).to_be_disabled()
            expect(guide.locator("input,textarea,button,a,[tabindex]")).to_have_count(0)
            if enabled:
                assert blocked
                expect(guide).to_be_visible()
                expect(guide.locator("li")).to_have_count(3)
                expect(guide.locator("h2")).to_have_text("ماذا أكتب في رسالتي؟" if ar else "What to include in your email")
                for size in (100, 200):
                    if size == 200:
                        page.evaluate("() => { document.documentElement.style.fontSize = '200%' }")
                    facts = page.evaluate("""() => {
                        const rect = s => document.querySelector(s).getBoundingClientRect();
                        const gap = rect('.email-guide').top - rect('.contact h1+p').bottom;
                        return [gap, document.documentElement.scrollWidth - document.documentElement.clientWidth];
                    }""")
                    assert 0 <= facts[0] <= 48 and facts[1] <= 1, (ar, size, facts)
            else:
                expect(guide).to_be_hidden()
                expect(loc(".contact aside noscript p")).to_be_visible()
            assert not unexpected
        finally:
            ctx.close()
    print("PASS", browser.browser_type.name, "ar" if ar else "en", "email guide and no-script contact", flush=True)


def contacts(browser, origin):
    for ar in (False, True):
        check_email_guide(browser, origin, ar)
        for width, height in [(320, 568), (390, 844), (844, 390), (1440, 900)]:
            check(browser, origin, ar, width, height)


if __name__ == "__main__":
    main(contacts)
