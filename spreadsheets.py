"""Install reviewed bilingual workbook revisions, including copies in the offline kit."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
import json

FOLDER = Path(__file__).resolve().with_name('downloads')

def apply(root):
    assets = root / 'assets'
    plan = json.loads((FOLDER / 'manifest.json').read_text(encoding='utf-8'))
    sheets = {p.relative_to(assets).as_posix() for p in assets.rglob('*.xlsx')}
    if sheets != set(plan):
        raise ValueError('Check workbook revisions against the current download list')
    replacements = {}
    for relative, rules in plan.items():
        previous = assets / relative
        revision = FOLDER / relative
        if (sha256(previous.read_bytes()).hexdigest() != rules['input']
            or sha256(revision.read_bytes()).hexdigest() != rules['output']):
            raise ValueError('Recheck the workbook revision for ' + relative)
        if relative.startswith('templates/'):
            replacements[previous.name] = (previous.read_bytes(), revision.read_bytes())
        previous.write_bytes(revision.read_bytes())
    bundle = assets / 'templates/SS-Sphere-Procurement-Kit.zip'
    with ZipFile(BytesIO(bundle.read_bytes())) as original, ZipFile(bundle,'w') as kit:
        for item in original.infolist():
            name = Path(item.filename).name
            payload = original.read(item)
            if name in replacements:
                expected, updated = replacements.pop(name)
                if payload != expected:
                    raise ValueError('Bundled worksheet differs from original ' + name)
                payload = updated
            kit.writestr(item, payload)
    if replacements:
        raise ValueError('Missing files in the bundled templates')
