"""Exercise bilingual decisions and inspect exported OOXML with synthetic prices.

Run against a locally served build using Python Playwright and Chromium.
Pass --chromium to use a specific executable and --output to retain samples.
"""
import argparse
import io
import tempfile
import zipfile
from pathlib import Path
from urllib.parse import urlparse
from xml.etree import ElementTree as ET
from playwright.sync_api import sync_playwright

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def normalize(text):
    return text.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩٬٫", "0123456789,."))


def read_memo(path, ar, qty):
    with zipfile.ZipFile(io.BytesIO(path.read_bytes())) as archive:
        assert not archive.testzip()
        docs = {n: ET.fromstring(archive.read(n)) for n in archive.namelist()}
        assert all(el.get("TargetMode") != "External" for d in docs.values() for el in d.iter())
        doc = docs["word/document.xml"]
        assert bool(list(doc.iter(W+"bidiVisual"))) == ar
        assert bool(list(doc.iter(W+"rtl"))) == ar
        assert not list(doc.iter(W+"documentProtection"))
        text = normalize(" ".join(doc.itertext()))
        assert "RedactionTest" not in text
        assert ("مثال توضيحي" if ar else "Illustration only") in text
        assert ("مذكرة تقييم العروض" if ar else "Offer decision memo") in text
        assert str(qty) in text
        totals = list(doc.iter(W+"tr"))[9]
        cells = [normalize("".join(c.itertext())) for c in totals.iter(W+"tc")][1:]
        assert cells == [f"{40 * qty + 900:,}", f"{43 * qty:,}"], cells
        expected = (("العرض ب أقل تكلفة", "التكلفة الإجمالية متساوية", "العرض أ أقل تكلفة") if ar
                    else ("Offer B costs less", "Equal total cost", "Offer A costs less"))
        assert expected[qty // 100 - 2] in text


def assert_clean_decision_url(current, origin, ar):
    """A random local server port can contain the sample quantity 351."""
    target = origin.rstrip("/") + ("/decision/" if ar else "/ar/decision/")
    assert current == target
    assert "351" not in current[len(origin.rstrip("/")):]
    assert "RedactionTest" not in current


def run(url, executable, out):
    errors, traffic, samples = [], [], 0
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=executable, args=["--disable-gpu"])
        page = browser.new_page(accept_downloads=True)
        page.set_default_timeout(5000)
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("request", lambda req: traffic.append((req.url, req.method, req.post_data)))
        button = page.locator("#ssd-export")
        for ar in (False, True):
            base = url.rstrip("/") + ("/ar/" if ar else "/") + "decision/"
            for width, q in ((320, 200), (390, 300), (1280, 400)):
                page.set_viewport_size({"width": width, "height": 840})
                page.goto("about:blank")
                page.goto(base + "#example-" + str(q))
                assert normalize(page.input_value("#ssd-units")) == str(q)
                assert normalize(page.input_value("#ssd-Afreight")) == "900"
                assert button.is_enabled()
                page.locator("#ssd-names summary").click()
                page.fill("#ssd-Aname", "RedactionTest")
                page.locator("#ssd-preview summary").click()
                assert "RedactionTest" not in page.inner_text("#ssd-memo")
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                with page.expect_download() as download:
                    button.click()
                path = out / f"{'ar' if ar else 'en'}-{q}.docx"
                download.value.save_as(path)
                read_memo(path, ar, q)
                samples += 1
            page.fill("#ssd-units", "351")
            page.locator("#ssd-lang").click()
            page.wait_for_function("lang => document.documentElement.lang === lang", arg="en" if ar else "ar")
            assert normalize(page.input_value("#ssd-units")) == "351"
            assert page.input_value("#ssd-Aname") == "RedactionTest"
            assert_clean_decision_url(page.url, url, ar)
            assert page.evaluate('!JSON.stringify([localStorage, sessionStorage]).includes("RedactionTest")')
            page.locator("#ssd-judgment summary").click()
            page.select_option("#ssd-Apass", "no")
            assert button.is_disabled() and page.locator("#ssd-preview").is_hidden()
            assert ("Hold the decision" if ar else "أجّل القرار") in page.inner_text("#ssd-live")
            page.select_option("#ssd-Apass", "yes")
            page.select_option("#ssd-Bcurrency", "USD")
            assert button.is_disabled()
            page.select_option("#ssd-Bcurrency", "SAR")
            page.fill("#ssd-units", "300")
            page.check("#ssd-weighted")
            for field in ("Aquality", "Arisk", "Bquality", "Brisk"):
                page.fill("#ssd-" + field, "80")
            assert button.is_enabled()
            assert ("Weighted scores tie" if ar else "تساوت الدرجات") in page.inner_text("#ssd-live")
            page.fill("#ssd-costW", "61")
            assert button.is_disabled()
            for invalid in ("49", "1001", "50&private=1", "0.5"):
                page.goto("about:blank")
                page.goto(base+"#example-"+invalid)
                assert page.input_value("#ssd-Aprice") == "" and button.is_disabled()
        browser.close()
    assert not errors, errors
    assert all("RedactionTest" not in u and method == "GET" and not body and
               urlparse(u).netloc == urlparse(url).netloc for u, method, body in traffic), traffic
    print(f"Passed {samples} DOCX downloads, EN/AR, 320/390/1280 px, memo totals, RTL, ties, eligibility, currencies, redaction, handoff and invalid lessons.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("url", help="Local URL of the assembled website")
    parser.add_argument("--chromium", default=None)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        output = args.output or Path(temp)
        output.mkdir(exist_ok=True, parents=True)
        run(args.url, args.chromium, output)
