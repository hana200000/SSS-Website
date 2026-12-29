"""Check the built profiles, resource scope and the silent film's text alternatives.
Run with Python 3 after build_site.py. Uses the standard library and no network.
"""
from hashlib import sha256
from html import unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from profile_case_copy import CASES, LABELS, SUBTITLES
from profile_film import CAPTIONS, CUTS, SITE, subtitles


PUBLIC = Path(__file__).resolve().parent / "ss-public"


class Elements(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.tags = []
        self.feed(html)

    def handle_starttag(self, name, attrs):
        self.tags.append((name, dict(attrs)))

    def all(self, name=None, cls=None):
        return [a for t, a in self.tags if (name is None or name == t)
                and (not cls or cls in a.get("class", "").split())]

    def one(self, name=None, cls=None):
        [node] = self.all(name, cls)
        return node


def check():
    assert set(CASES) == set(LABELS) and len(CASES) == 9
    assert set(CASES) - set(CUTS) == set(SUBTITLES)
    links = {}
    for lang in CASES:
        prefix = "" if lang == "en" else lang.lower() + "/"
        links[prefix + "about/index.html"] = lang
    pages = set()
    assets = set()

    def asset(url, stem, ext):
        assert re.fullmatch(r"/assets/v/" + re.escape(stem) + r"-[0-9a-f]{18}\." + ext, url), url
        data = (PUBLIC / url[1:]).read_bytes()
        assert sha256(data).hexdigest()[:18] in url
        assets.add(url[1:])
        return data

    for path in PUBLIC.rglob("*.html"):
        source = path.read_text("utf8")
        key = path.relative_to(PUBLIC).as_posix()
        if key not in links:
            assert not re.search(r"/assets/v/(?:continuity-[a-z]{2}(?:-[a-z]+)?-|profile_film-)", source), key
            continue
        pages.add(key)
        lang = links[key]
        cut = lang if lang in CUTS else "en"
        page = Elements(source)
        assert page.one("html")["lang"] == lang
        ids = [a["id"] for a in page.all() if a.get("id")]
        assert len(ids) == len(set(ids)) and {"film", "case-video", "pf-title"} <= set(ids)
        assert page.one("a", "pf-watch")["href"] == "#film"
        video = page.one("video")
        assert video["id"] == "case-video" and video["preload"] == "none"
        assert "playsinline" in video and not {"src", "loop", "autoplay"} & video.keys()
        assert not re.search(r"<video\b[^>]*>.*?<source\b", source.split("</video>")[0], re.S)
        assert page.one("a", "pf-start")["href"] == page.one("a", "pf-file")["href"] == video["data-mp4"]
        assert "hidden" in page.one("div", "pf-controls")
        assert page.one("button", "pf-toggle")["aria-label"] == LABELS[lang].play
        assert page.one("input", "pf-seek")["max"] == "23"
        assert len(CASES[lang].cues) == 4
        for line in CASES[lang].cues:
            assert "<span>" + line + "</span>" in unescape(source)
        stem = "continuity-" + cut
        for ext, field in (("webp", "poster"), ("webm", "data-webm"), ("mp4", "data-mp4")):
            data = asset(video[field], stem, ext)
            assert data == (PUBLIC.parent / "profile-media" / (stem + "." + ext)).read_bytes()
            if ext == "mp4":
                assert b"ftyp" in data[:20] and 0 < data.find(b"moov") < data.find(b"mdat")
            elif ext == "webp":
                assert data[8:12] == b"WEBP" and len(data) < 65000
            else:
                assert data[:4] == b"\x1a\x45\xdf\xa3"
        if lang in SUBTITLES:
            track = page.one("track")
            assert track["kind"] == "subtitles" and track["srclang"] == lang
            assert asset(track["src"], "continuity-" + lang.lower(), "vtt") == subtitles(lang)
            assert page.one("button", "pf-cc")["aria-pressed"] == "true"
            stamps = [(float(n["data-start"]), float(n["data-end"])) for n in page.all("span") if "data-start" in n]
            assert len(stamps) == len(CAPTIONS) == len(SUBTITLES[lang])
            last = 0
            for start, end in stamps:
                assert last <= start < end <= 23
                last = end
        else:
            assert not page.all("track") and not page.all("button", "pf-cc")
            assert page.one("a", "pf-portfolio")["href"] == ("/ar/" if cut == "ar" else "/") + "portfolio/"
        target = urlsplit(page.one("a", "pf-try")["href"])
        assert target.path == ("/ar/" if cut == "ar" else "/") + "procurement-principles/"
        assert target.fragment == "mp-simulation"
        assert 'id="mp-simulation"' in (PUBLIC / target.path[1:] / "index.html").read_text("utf8")
        for tag, attr, ext in (("script", "src", "js"), ("link", "href", "css")):
            [url] = [n[attr] for n in page.all(tag) if "/profile_film-" in n.get(attr, "")]
            asset(url, "profile_film", ext)
        graph = json.loads(re.search(r'<script type="application/ld[+]json">(.*?)</script>', source, re.S)[1])["@graph"]
        [profile] = [node for node in graph if node["@type"] == "ProfilePage"]
        canonical = SITE + "/" + key.removesuffix("index.html")
        assert profile["url"] == canonical and profile["mainEntity"]["@id"] == SITE + "/#person"
        film = profile["video"]
        assert film["@type"] == "VideoObject" and film["duration"] == "PT23S"
        assert film["inLanguage"] == cut and film["name"] == CASES[lang].title
        assert film["@id"] == canonical + "#case-video" and film["creator"] == profile["mainEntity"]
        assert film["contentUrl"] == SITE + video["data-mp4"]
        assert film["thumbnailUrl"] == SITE + video["poster"]
        assert film["transcript"] == " ".join(CASES[cut].cues)
    assert pages == links.keys() and len(assets) == 15
    delivered = {p.relative_to(PUBLIC).as_posix() for p in PUBLIC.rglob("*") if p.is_file()
                 and (p.name.startswith(("continuity-en-", "continuity-ar-", "profile_film-"))
                      or p.suffix.lower() in {".mp4", ".vtt", ".webm", ".mov"})}
    assert delivered == assets, sorted(delivered ^ assets)
    print(f"Verified {len(pages)} profiles, {len(CUTS)} cuts, {len(SUBTITLES)} subtitle tracks and {len(assets)} scoped files.")


if __name__ == "__main__":
    check()
