"""Unpack the public SS Sphere website with Python 3, no package installs.

The pages archive holds HTML, CSS, JS, search indexes and host configuration.
The media and publications archives supply the associated public files.
The bilingual navigation and tools are applied by experience.py after unpacking.
Run python3 build_site.py to verify locally. See TESTING.md for release checks.
The previous single-page site remains untouched in SSS-Website/.
"""
from pathlib import Path, PurePosixPath
from zipfile import ZipFile
from tempfile import TemporaryDirectory
import shutil
from experience import apply
from contact import apply as apply_contact
import resources
import metadata
import sharing
import static_assets
import pathways
import spreadsheets
import excellence
import design
import leadership
import world
import profile_film

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / 'ss-public'
ARCHIVES = ('ss-pages.zip', 'ss-media.zip', 'ss-publications.zip')
BLOCKED = {'review','matched','staged','clearance','pulse'}
required = {'index.html', 'ar/index.html', 'about/index.html', 'ar/about/index.html',
            'assets/portrait.webp', 'assets/portrait-sm.webp', 'assets/entrance.js',
            'assets/harbor-glass.js', 'assets/voyage.js', 'assets/stack.js',
            'assets/pavilion.css', 'sitemap.xml', 'robots.txt', '_headers', '_redirects'}

def assemble(folder):
    files = set()
    for bundle in ARCHIVES:
        with ZipFile(ROOT / bundle) as archive:
            for entry in archive.infolist():
                path = PurePosixPath(entry.filename)
                if path.is_absolute() or any(p.startswith('.') or p in BLOCKED for p in path.parts):
                    raise ValueError(f'Unsupported path in {bundle}: {path}')
                if entry.is_dir():
                    continue
                if path.as_posix() in files:
                    raise ValueError(f'Duplicate release file: {path}')
                dest = folder / path
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(archive.read(entry))
                files.add(path.as_posix())
    if required - files:
        raise ValueError(f'Missing files: {sorted(required - files)}')
    if 'Allow: /' not in (folder / 'robots.txt').read_text(encoding='utf-8'):
        raise ValueError('Expected public indexing policy')
    for rel in ('index.html','ar/index.html'):
        page = (folder / rel).read_text(encoding='utf-8')
        if 'name="robots" content="noindex' in page or '/review/' in page or '/assets/matched/' in page:
            raise ValueError('Preview materials cannot be published')


if __name__ == '__main__':
    with TemporaryDirectory(dir=ROOT) as temp:
        stage = Path(temp) / 'site'
        assemble(stage)
        spreadsheets.apply(stage)
        apply(stage)
        apply_contact(stage)
        resources.apply(stage)
        metadata.apply(stage)
        pathways.apply(stage)
        sharing.apply(stage)
        static_assets.apply(stage)
        excellence.apply(stage)
        design.apply(stage)
        leadership.apply(stage)
        world.apply(stage)
        profile_film.install(stage, world.LANGS, world.route, world.svg)
        if OUTPUT.exists():
            if OUTPUT.is_symlink() or not (OUTPUT / 'assets' / 'pavilion.css').exists():
                raise ValueError('Unexpected build output folder')
            shutil.rmtree(OUTPUT)
        stage.rename(OUTPUT)
        print('Prepared', sum(f.is_file() for f in OUTPUT.rglob('*')), 'public files for ss-sphere.com')
