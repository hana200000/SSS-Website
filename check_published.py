"""Read-only production smoke test against the local release, using the standard library."""
from pathlib import Path
import re
import sys
from urllib.error import URLError
from urllib.request import Request, urlopen


SITE = 'https://ss-sphere.com'
OUTPUT = Path(__file__).resolve().parent / 'ss-public'


def release_files(root):
    yield '/sitemap.xml', (root / 'sitemap.xml').read_bytes()
    for locale in ('de','es','fr','hi','ja','pt-br','zh-hans'):
        yield '/'+locale+'/', (root/locale/'index.html').read_bytes()
    for lang, prefix in (('en', '/'), ('ar', '/ar/')):
        for slug in ('', 'procurement-journey/', 'dashboard/', 'procurement-maturity/',
                     'procurement-decisions/', 'procurement-agent/', 'templates/',
                     'workbooks/', 'playbooks/', 'excellence/', 'fieldnotes/supplier-risk/'):
            path = prefix + slug
            data = (root / path.lstrip('/') / 'index.html').read_bytes()
            if slug=='' and re.search(rb'risk_lens|id="(?:risk-radar|exposure)"|ds-radar',data):
                raise ValueError(f'Unexpected homepage module at {path}')
            yield path, data
            if slug=='templates/':
                for kind,key,ext in [('records','policy','docx'),('tenders','e3','xlsx'),('templates','rfq','docx')]:
                    uri=f'/assets/{kind}/{key}-{lang}.{ext}'
                    if uri.encode() not in data:
                        raise ValueError(f'Expected {key} on {path}')
                    yield uri,(root/uri.lstrip('/')).read_bytes()
            if slug=='procurement-agent/':
                # Keep the initial smoke test light. Playback and seeking have separate media checks.
                for ext in ('webp','jpg','vtt'):
                    pattern=rf'/assets/v/one-instruction-{lang}-[0-9a-f]+\.{ext}'
                    media=set(re.findall(pattern,data.decode('utf-8')))
                    if len(media)!=1:
                        raise ValueError(f'Unexpected {ext} references at {path}')
                    uri=media.pop()
                    yield uri,(root/uri.lstrip('/')).read_bytes()
            if slug == 'procurement-journey/':
                pattern = r'href="(/assets/v/procurement-handover-' + lang + r'-[0-9a-f]+\.xlsx)"'
                books = set(re.findall(pattern, data.decode('utf-8')))
                if len(books) != 1:
                    raise ValueError(f'Expected one {lang} handover workbook in the local build')
                book = books.pop()
                yield book, (root / book.lstrip('/')).read_bytes()


def fetch(url, size):
    request = Request(url, headers={'User-Agent': 'SS Sphere release check', 'Accept-Encoding': 'identity'})
    with urlopen(request, timeout=20) as response:
        if response.geturl() != url or response.status != 200:
            raise ValueError('Unexpected status or redirect')
        return response.read(size + 1)


def check(root=OUTPUT, read=fetch):
    count = 0
    for path, expected in release_files(root):
        if not expected:
            raise ValueError(f'Empty local file for {path}')
        if read(SITE + path, len(expected)) != expected:
            raise ValueError(f'Production differs from this build at {path}')
        count += 1
    return count


if __name__ == '__main__':
    try:
        total = check()
    except (URLError, OSError, ValueError) as error:
        sys.exit(f'Release unverified. {error}. Check the production deployment and its log before retrying.')
    print(f'Production matches all {total} sampled pages and files at {SITE}.')
