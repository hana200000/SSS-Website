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
    page.set_default_timeout(6000)
    loc = page.locator
    send, feedback = loc("#send-inquiry"), loc("#feedback")
    errors, posts = [], []
    marker = "ContactTestZX"
    page.on("pageerror", lambda e: errors.append(str(e)))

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
                loc("#inquiry").evaluate("form => form.requestSubmit()")
                return route.abort()
            if len(posts) == 2:
                result = {"success": "false"}
            elif len(posts) == 3:
                result = {"success": "true", "message": "This form needs activation."}
            else:
                result = {"success": "true"}
            return route.fulfill(json=result, headers={"Access-Control-Allow-Origin": origin})
        errors.append(f"Unexpected {req.method} to {req.url}")
        route.abort()

    ctx.route("**/*", intercept)
    page.goto(origin + prefix + "contact/")
    expect(loc('#inquiry a[href^="mailto:"]')).to_have_count(0)
    expect(send).to_be_enabled()
    click = send.tap if mobile else send.click
    click()
    expect(loc("#fullname")).to_be_focused()
    expect(loc('#inquiry [aria-invalid="true"]')).to_have_count(4)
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
        assert not errors, errors
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    for language in [other, lang]:
        loc("header .language").click()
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
            preserved()
            expect(send).to_be_enabled()
    for field in ("fullname", "email", "org", "message"):
        expect(loc("#" + field)).to_have_value("")
    assert page.url == origin + prefix + "contact/"
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    ctx.close()
    print("PASS", browser.browser_type.name, lang, width, height, flush=True)


def contacts(browser, origin):
    for ar in (False, True):
        for width, height in [(320, 568), (390, 844), (844, 390), (1440, 900)]:
            check(browser, origin, ar, width, height)


if __name__ == "__main__":
    main(contacts)
