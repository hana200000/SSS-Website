"""Add the approved 23-second case to the nine executive profiles only."""
import hashlib
import json
import re
from html import escape
from pathlib import Path

from profile_case_copy import CASES, SUBTITLES, LABELS

ROOT = Path(__file__).resolve().parent
SITE = "https://ss-sphere.com"
CUTS = ("en", "ar")
PUBLISHED = "2026-12-29"
PLAY = ('<svg aria-hidden="true" focusable="false" width="20" height="20" '
        'viewBox="0 0 24 24" fill="currentColor"><path d="M6 3.8a1 1 0 011.5-.86l13 8.2a1 1 0 010 1.72l-13 8.2a1 1 0 01-1.5-.86z"/></svg>')
CAPTIONS = (
    ("00:00:00.500", "00:00:04.480"),
    ("00:00:05.100", "00:00:11.380"),
    ("00:00:11.630", "00:00:14.250"),
    ("00:00:14.250", "00:00:17.440"),
    ("00:00:18.220", "00:00:22.950"),
)


def static(root, name, data):
    file = Path(name)
    digest = hashlib.sha256(data).hexdigest()[:18]
    dest = f"assets/v/{file.stem}-{digest}{file.suffix}"
    (root / dest).write_bytes(data)
    return "/" + dest


def subtitles(lang):
    lines = SUBTITLES[lang]
    if len(CAPTIONS) != len(lines):
        raise ValueError(lang)
    body = ["WEBVTT\n"]
    for (start, end), line in zip(CAPTIONS, lines):
        body.append(f"{start} --> {end}\n{escape(line)}\n")
    return "\n".join(body).encode("utf8")


def metadata(document, url, media, copy, cut):
    """Keep the person as mainEntity and describe the case as supporting material."""
    prefix = '<script type="application/ld+json">'
    before, sep, rest = document.partition(prefix)
    raw, closer, after = rest.partition("</script>")
    graph = json.loads(raw)
    page, = [node for node in graph["@graph"] if node["@type"] == "ProfilePage"]
    if page["url"] != url or page["mainEntity"]["@id"] != SITE + "/#person":
        raise ValueError("Profile identity changed")
    page["video"] = {
        "@type": "VideoObject",
        "@id": url + "#case-video",
        "name": copy.title,
        "description": copy.brief,
        "thumbnailUrl": SITE + media["webp"],
        "contentUrl": SITE + media["mp4"],
        "uploadDate": PUBLISHED,
        "duration": "PT23S",
        "inLanguage": cut,
        "creator": page["mainEntity"],
        "transcript": " ".join(CASES[cut].cues),
    }
    data = json.dumps(graph, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    return before + sep + data + closer + after


def section(lang, native, cut, media, route, icon, track, portfolio):
    c = CASES[lang]
    duration = '<bdi dir="ltr">0:23</bdi>'
    action = (f'<a class="pf-watch" href="#film" aria-controls="case-video">'
              f'<span>{PLAY}</span>{escape(c.watch)} {duration}</a>')
    transcript = "".join(
        f'<li><bdi dir="ltr">{stamp}</bdi><span>{escape(line)}</span></li>'
        for stamp, line in zip(("0:00", "0:05", "0:12", "0:18"), c.cues))
    labels = LABELS[lang]
    subtitles = ""
    toggle = ""
    track_tag = ""
    if track:
        cues = "".join(
            f'<span data-start="{float(start[6:])}" data-end="{float(end[6:])}">{escape(line)}</span>'
            for (start, end), line in zip(CAPTIONS, SUBTITLES[lang]))
        subtitles = f'<div class="pf-captions" aria-hidden="true" hidden>{cues}</div>'
        toggle = f'<button type="button" class="pf-cc" aria-pressed="true" aria-label="CC · {labels.cc}" title="{labels.cc}">CC</button>'
        track_tag = f'<track kind="subtitles" label="{native}" srclang="{lang}" src="{track}">'
    case = route(cut, "procurement-principles") + "#mp-simulation"
    block = f'''<section class="pf" id="film" tabindex="-1" aria-labelledby="pf-title">
    <div class="pf-layout">
      <div class="pf-copy">
        <p id="pf-label">{icon("case",19)}{escape(c.label)}</p>
        <h2 id="pf-title">{escape(c.title)}</h2>
        <p class="pf-intro">{escape(c.brief)}</p>
      </div>
      <div class="pf-screen">
        <div class="pf-player" role="group" aria-labelledby="pf-title">
          <div class="pf-frame">
            <video id="case-video" playsinline preload="none" width="1280" height="720"
              poster="{media['webp']}" data-webm="{media['webm']}" data-mp4="{media['mp4']}"
              aria-labelledby="pf-title" aria-describedby="pf-label" tabindex="-1">
              {track_tag}
            </video>
            <a class="pf-start" href="{media['mp4']}" type="video/mp4" aria-controls="case-video" aria-label="{escape(c.watch)} · 0:23">
              <span>{PLAY}</span>{duration}
            </a>
            <span class="pf-wait" role="status" hidden>{labels.waiting}</span>
          </div>
          {subtitles}
          <div class="pf-controls" dir="ltr" hidden>
            <button type="button" class="pf-toggle" aria-controls="case-video" aria-label="{labels.play}"
                    data-pause="{labels.pause}" data-play="{labels.play}" data-replay="{labels.replay}">
              {PLAY}<svg aria-hidden="true" viewBox="0 0 24 24" width="20" height="20" fill="currentColor"><path d="M5 4h5v16H5zm9 0h5v16h-5z"/></svg>
            </button>
            <input class="pf-seek" aria-label="{labels.position}" aria-valuetext="0:00 / 0:23" type="range" min="0" max="23" step="1" value="0">
            <span class="pf-time" aria-hidden="true">0:00 / 0:23</span>
            {toggle}
            <button type="button" class="pf-full" aria-label="{labels.expand}" data-enter="{labels.expand}" data-leave="{labels.shrink}" hidden>
              <svg aria-hidden="true" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.2">
                <path d="M3 10V4h6m6 0h6v6m0 4v6h-6m-6 0H3v-6"/>
                <path d="M9 4v6H3m18 0h-6V4m0 16v-6h6M3 14h6v6"/>
              </svg>
            </button>
          </div>
        </div>
        <p class="pf-failure" role="status" hidden>{escape(c.unavailable)}</p>
        <div class="pf-options">
          <details class="pf-text">
            <summary>{icon("book",17)}{escape(c.text)}{icon("down",16)}</summary>
            <ol role="list">{transcript}</ol>
          </details>
          <a class="pf-file" href="{media['mp4']}" type="video/mp4">{escape(c.open_file)} {icon("arrow",15)}</a>
        </div>
      </div>
      <div class="pf-links">
        <a class="pf-try" href="{case}" hreflang="{cut}">{icon("chart",19)}{escape(c.try_it)} {icon("arrow",18)}</a>
        {portfolio}
      </div>
    </div>
    </section>'''
    return action, block


def install(stage, languages, route, icon):
    if set(CASES) != set(languages) or set(LABELS) != set(languages) or set(SUBTITLES) != set(languages) - set(CUTS):
        raise ValueError("Each profile needs local film copy")
    assets = {}
    for cut in CUTS:
        media = {}
        for ext in ("mp4", "webm", "webp"):
            item = ROOT / "profile-media" / f"continuity-{cut}.{ext}"
            media[ext] = static(stage, item.name, item.read_bytes())
        assets[cut] = media
    def asset(name):
        return static(stage, name, (ROOT / name).read_bytes().replace(b"\r\n", b"\n"))
    css, js = asset("profile_film.css"), asset("profile_film.js")
    for lang, native in languages.items():
        path = route(lang, "about")
        file = stage / path.lstrip("/") / "index.html"
        document = file.read_bytes().decode("utf8")
        cut = lang if lang in CUTS else "en"
        media = assets[cut]
        sub = static(stage, f"continuity-{lang.lower()}.vtt", subtitles(lang)) if lang in SUBTITLES else ""
        portfolio = ""
        if lang in CUTS:
            old = (f'<div class="wrap"><a class="textlink" href="{route(lang, "portfolio")}">'
                   + ("View my leadership portfolio and project case" if lang == "en" else "ملف القيادة وتجربة المؤسسة في إدارة العقود")
                   + "</a></div>")
            title = "Leadership portfolio" if lang == "en" else "ملف القيادة"
            portfolio = f'<a class="pf-portfolio" href="{route(lang, "portfolio")}">{title} {icon("arrow",16)}</a>'
        watch, block = section(lang, native, cut, media, route, icon, sub, portfolio)
        if lang in CUTS:
            if document.count(old) != 1:
                raise ValueError("Expected exactly one portfolio introduction")
            document = document.replace(old, block, 1)
            target = '<div class="cv-action">'
        else:
            # Put the case after the introductory facts, before the career timeline.
            content, marker, rest = document.partition("</dl>")
            if 'class="w-person"' not in content or not marker:
                raise ValueError("Profile facts were not found")
            document = content + marker + block + rest
            target = '<div class="w-actions">'
        start = document.index(target) + len(target)
        end = document.index("</div>", start)
        document = document[:end] + watch + document[end:]
        document = metadata(document, SITE + path, media, CASES[lang], cut)
        document = document.replace("</head>", f'<link rel="stylesheet" href="{css}"></head>', 1)
        document = document.replace("</body>", f'<script src="{js}" defer></script></body>', 1)
        file.write_bytes(document.encode("utf8"))
