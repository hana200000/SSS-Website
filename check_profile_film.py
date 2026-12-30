"""Check the profiles, agent films, resource scope and text alternatives.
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
        if key not in ("procurement-agent/index.html", "ar/procurement-agent/index.html"):
            assert "/assets/v/one-instruction-" not in source, key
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
    # Keep the two films separate. Each production video, track and poster
    # must be accounted for by an actual reference on the appropriate page.
    for lang, prefix in (("en", ""), ("ar", "ar/")):
        stem = "one-instruction-" + lang
        path = prefix + "procurement-agent/"
        source = (PUBLIC / path / "index.html").read_text("utf8")
        page = Elements(source)
        assert page.one("html")["lang"] == lang
        assert "one-instruction-" + ("ar" if lang == "en" else "en") + "-" not in source
        video = page.one("video")
        assert video["preload"] == "none" and "playsinline" in video and "autoplay" not in video
        formats = [el for el in page.all("source") if el.get("type", "").startswith("video/")]
        assert [el["type"] for el in formats] == ["video/mp4", "video/webm"]
        track = page.one("track")
        assert track["kind"] == "captions" and track["srclang"] == lang
        meta = json.loads(re.search(r'<script type="application/ld[+]json">(.*?)</script>', source, re.S)[1])
        [film] = [node for node in meta["@graph"] if node["@type"] == "VideoObject"]
        [entry] = [node for node in meta["@graph"] if node["@type"] == "WebPage"]
        assert film["@id"] == SITE + "/" + path + "#film" and film["inLanguage"] == lang
        assert entry["video"]["@id"] == film["@id"] and film["duration"] == "PT2M24S"
        assert film["contentUrl"] == SITE + formats[0]["src"] and film["transcript"].strip()
        assert film["uploadDate"] == "2026-12-30"
        assert film["name"].strip() and film["name"] == video["aria-label"]
        assert film["description"].strip() and film["encodingFormat"] == "video/mp4"
        assert len(set(film["thumbnailUrl"])) == 2
        poster, still = film["thumbnailUrl"]
        assert poster == SITE + video["poster"] and still.startswith(SITE + "/assets/v/")
        targets = {"webp": video["poster"], "jpg": still[len(SITE):], "mp4": formats[0]["src"],
                   "webm": formats[1]["src"], "vtt": track["src"]}
        for ext, url in targets.items():
            value = asset(url, stem, ext)
            assert value == (PUBLIC.parent / "story-media" / (stem + "." + ext)).read_bytes()
            if ext == "mp4":
                assert b"ftyp" in value[:20] and 0 < value.find(b"moov") < value.find(b"mdat")
                assert any(a.get("href") == url and "download" in a for a in page.all("a"))
            elif ext == "webm":
                assert value.startswith(b"\x1a\x45\xdf\xa3")
            elif ext == "webp":
                assert value[8:12] == b"WEBP" and len(value) < 65000
            elif ext == "vtt":
                title, *cues = value.decode("utf8").strip().split("\n\n")
                assert title == "WEBVTT" and len(cues) == 43
                last = 0
                for cue in cues:
                    timing, text = cue.split("\n", 1)
                    stamps = re.fullmatch(r"00:(\d\d):(\d\d\.\d{3}) --> 00:(\d\d):(\d\d\.\d{3})", timing)
                    assert stamps and text.strip()
                    start = 60 * int(stamps[1]) + float(stamps[2])
                    end = 60 * int(stamps[3]) + float(stamps[4])
                    assert last <= start < end <= 144
                    last = end
                assert last == 144
        assert len(film["hasPart"]) == 19
        last = 0
        for clip in film["hasPart"]:
            assert clip["@type"] == "Clip" and clip["name"].strip()
            assert last == clip["startOffset"] < clip["endOffset"] <= 144
            assert clip["url"] == entry["url"] + f"?t={last:g}"
            last = clip["endOffset"]
        assert last == 144
    assert len(assets) == 25
    delivered = {p.relative_to(PUBLIC).as_posix() for p in PUBLIC.rglob("*") if p.is_file()
                 and (p.name.startswith(("continuity-en-", "continuity-ar-", "profile_film-", "one-instruction-"))
                      or p.suffix.lower() in {".mp4", ".vtt", ".webm", ".mov"})}
    assert delivered == assets, sorted(delivered ^ assets)
    print(f"Verified {len(pages)} profiles, {len(CUTS)} profile cuts, {len(SUBTITLES)} subtitles, two agent films, 86 cues, 38 chapters and {len(assets)} scoped files.")


if __name__ == "__main__":
    check()
