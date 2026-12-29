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
    for lang, prefix in (('en', '/'), ('ar', '/ar/')):
        for slug in ('', 'procurement-journey/', 'dashboard/', 'procurement-maturity/'):
            path = prefix + slug
            data = (root / path.lstrip('/') / 'index.html').read_bytes()
            yield path, data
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
