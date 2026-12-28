"""Check CPO and author routes without contacting third parties or sending data."""
import json
from playwright.sync_api import expect
from check_journeys import main
from executive import WORLDCC, PROCURIST
from leadership import FIELD_DATES

def test(browser, origin):
    ctx = browser.new_context(service_workers="block", reduced_motion="reduce", accept_downloads=True)
    errors = []

    def local_get_only(r):
        if (r.request.url.startswith(origin + "/") and r.request.method == "GET"
                and "Local_Test_Only" not in r.request.url):
            return r.continue_()
        errors.append("Unexpected request")
        r.abort()

    ctx.route("**/*", local_get_only)
    p = ctx.new_page()
    p.on("pageerror", lambda error: errors.append(str(error)[:80]))
    p.on("response", lambda r: errors.append(str(r.status)) if r.status >= 400 else None)
    p.set_default_timeout(5000)
    loc = p.locator
    views = 0
    for lang, pre in (("en", "/"), ("ar", "/ar/")):
        role = "Chief Procurement Officer" if lang == "en" else "رئاسة المشتريات"
        for width in (320, 390, 768, 1440):
            p.set_viewport_size({"width":width, "height":844})
            for route in ["about", "portfolio", "journal", "contact", "fieldnotes", *("fieldnotes/"+slug for slug in FIELD_DATES)]:
                p.goto(origin + pre + route + "/")
                p.evaluate("document.fonts.ready")
                assert p.evaluate("document.documentElement.scrollWidth <= innerWidth+1"), (lang, width, route)
                views += 1
                if route == "about":
                    expect(loc(".cv-intro")).to_contain_text(role)
                    for url in (WORLDCC, PROCURIST):
                        expect(loc('.cv-intro a[href="'+url+'"]')).to_be_visible()
                    assert loc(".cv-milestones time").all_inner_texts()==["2012","2022","2023","2025"]
                    with p.expect_download() as saved:
                        loc(".cv-intro a[download]").click()
                    assert saved.value.path().read_bytes()[:5]==b"%PDF-"
                if route == "portfolio":
                    expect(loc("#worldcc a[href='"+WORLDCC+"']")).to_be_visible()
                if route == "journal":
                    assert loc("article.issue7").count() == 83
                    assert loc('article.issue7:has(.links7 a[href^="/"])').count() >= 40
                    assert loc('article.issue7 .links7 a[href^="/"]').evaluate_all(
                        '(ls, base) => ls.every(a => a.pathname.startsWith(base) && (base === "/ar/" || !(a.pathname.startsWith("/ar/"))))', pre)
                if route.startswith("fieldnotes/"):
                    expect(loc('article a[href="'+pre+'about/"]')).to_be_visible()
                    published = loc("article time").get_attribute("datetime")
                    graph = json.loads(loc('script[type="application/ld+json"]').first.text_content())["@graph"]
                    article = next(item for item in graph if item["@type"] == "Article")
                    assert article["datePublished"] == published == FIELD_DATES[route.split("/")[1]]
                    assert article["author"]["@id"] == "https://ss-sphere.com/#person"
                if route in ("about", "portfolio"):
                    loc('main a[href="'+pre+'contact/?topic=leadership"]').first.click()
                    expect(loc("#subject")).to_have_value("leadership")
                    expect(loc("#brief")).to_contain_text("reporting line" if lang == "en" else "الارتباط التنظيمي")
                    direct = loc(".inquiry-direct" if width <= 960 else "main aside .email-address")
                    expect(direct).to_be_visible()
                    expect(direct).to_have_attribute("href", "mailto:abdulmajeed@ss-sphere.com")
                    loc("#message").fill("Local_Test_Only")
                    loc("header .w-lang summary").click()
                    loc("header .w-lang a.language").click()
                    expect(loc("html")).to_have_attribute("lang", "ar" if lang == "en" else "en")
                    expect(loc("#subject")).to_have_value("leadership")
                    expect(loc("#message")).to_have_value("Local_Test_Only")
                    expect(loc("#brief")).to_contain_text("reporting line" if lang == "ar" else "الارتباط التنظيمي")
                    loc("#subject").select_option("recruitment")
                    expect(loc("#brief")).to_contain_text("team" if lang == "ar" else "فريقك")
    ctx.close()
    assert not errors, errors
    print(f"{views} profile, portfolio, contact, journal and field note views passed", flush=True)

if __name__=="__main__":
    main(test)
