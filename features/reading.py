"""Give each archive item a paired, topic-specific exercise independent of its external source."""
from html import escape, unescape
from pathlib import Path
import re

HERE = Path(__file__).parent
# Distinct public records share artwork. Neither a filename nor the artwork
# alone establishes the version or identity of a linked document.
SHARED = (
    ('d-26fb6694690bcbed', 'd-43defe422686eb84',
     (('software selection', 'اختيار البرامج'), ('manual steps', 'الخطوات اليدوية'))),
    ('d-8b78bb5cca6952bf', 'd-e0911193d944ab8a',
     (('file A', 'الملف أ'), ('file B', 'الملف ب'))),
)


def rows(name):
    result = {}
    for row in (HERE / ('reading_' + name + '.tsv')).read_text(encoding='utf8').splitlines():
        key, code, en, ar = row.split('|')
        if key in result or not all(s and s == s.strip() for s in (key, code, en, ar)):
            raise ValueError(row)
        result[key] = (code, (en, ar))
    return result


def index():
    links, paths = rows('links'), rows('paths')
    if set(links) != {code for code, _ in paths.values()}:
        raise ValueError('A reading link is unused or missing')
    for path, _ in links.values():
        if not re.fullmatch(r'[a-z-]+/(?:#[a-z0-9-]+)?', path):
            raise ValueError(path)
    for slug, (_, (en, ar)) in paths.items():
        if not (re.fullmatch('[di]-[a-f0-9]{16}', slug) and en.endswith('?') and ar.endswith('؟')):
            raise ValueError(slug)
    for lang in (0, 1):
        if len({question[lang] for _, question in paths.values()}) != len(paths):
            raise ValueError('Duplicate reading prompt')
    for first, second, _ in SHARED:
        if not {first, second} <= paths.keys():
            raise ValueError('Check related guides')
    return {slug: (questions, *links[code]) for slug, (code, questions) in paths.items()}


def prepare(root):
    steps = index()
    for lang in ('', 'ar'):
        entries = {p.parent.name for p in (root / lang / 'library').glob('[di]-*/index.html')}
        if entries != steps.keys():
            raise ValueError(f'Unmatched reading pages ({lang or "en"}): {entries ^ steps.keys()}')
    (root / 'assets/reading-step.css').write_bytes((HERE / 'reading.css').read_bytes())
    return steps


def companion(slug, prefix, ar):
    for left, right, labels in SHARED:
        if slug in (left, right):
            other = int(slug == left)
            label = labels[other][ar]
            dest = prefix + 'library/' + (left, right)[other] + '/'
            line = ('Another listing shares this cover.', 'يظهر الغلاف نفسه في صفحة أخرى.')[ar]
            see = (f'See the other listing ({label})', f'اطّلع على الصفحة الأخرى ({label})')[ar]
            return f'<p class="related-reading">{line} <a href="{dest}">{see}</a></p>'
    return ''


def arabic_terms(markup):
    """Give mixed-script terms their own pronunciation and word order."""
    latin = re.compile(r'[A-Za-z][A-Za-z0-9]*(?:(?: & |[ /-])[A-Za-z0-9]+)*')

    def paragraph(match):
        text = unescape(match[2])
        start, pieces = 0, [match[1]]
        for term in latin.finditer(text):
            pieces.extend((escape(text[start:term.start()]),
                           '<bdi lang="en" dir="ltr">' + escape(term[0]) + '</bdi>'))
            start = term.end()
        return ''.join(pieces) + escape(text[start:]) + '</p>'

    return re.sub(r'(<p class="abstract" lang="ar">|<div lang="ar" dir="rtl"><h2>[^<]+</h2><p>)([^<]*)</p>',
                  paragraph, markup)


def apply(s, slug, steps, prefix, ar):
    question, path, label = steps[slug]
    heading = ('Put it to work', 'طبّق الفكرة')[ar]
    direction = 'M19 12H5m6-6-6 6 6 6' if ar else 'M5 12h14m-6-6 6 6-6 6'
    aside = (
        '<aside class="reading-action" aria-labelledby="apply-idea">'
        f'<h2 id="apply-idea">{heading}</h2><p>{escape(question[ar])}</p>'
        f'<a class="textlink" href="{prefix + path}">{escape(label[ar])}'
        f'<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" '
        f'stroke="currentColor" stroke-width="2"><path d="{direction}"/></svg></a></aside>'
    )
    start = '<section class="wrap range entry">'
    end = '</section></main>'
    if s.count(start) != 1 or s.count(end) != 1 or s.count('<div class="mast">') != 1:
        raise ValueError(f'Check archive markup: {slug}')
    before, body = s.split(start)
    body, after = body.split(end)
    body = arabic_terms(body)
    # Preserve the original excerpt, language, source, date and any cautions.
    # Keep the site's question visibly separate from that source.
    before = before.replace('</head>', '<link rel="stylesheet" href="/assets/reading-step.css"></head>')
    before = before.replace('<div class="mast">', '<div class="mast read-mast">')
    cover = ''
    if body.startswith('<img '):
        thumb, body = body.split('>', 1)
        cover = thumb.replace(' loading="lazy"', '') + '>'
    return (before + '<div class="wrap range reading-layout"><section class="entry">' + cover
            + '<div class="reading-source">' + body + companion(slug, prefix, ar)
            + '</div></section>' + aside + '</div></main>' + after)
