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
    pages = FOLDER / 'sheets'
    layouts = json.loads((pages / 'layout.json').read_text(encoding='utf-8'))
    if {p for p in plan if p.startswith('workbooks/')} != {'workbooks/'+p for p in layouts}:
        raise ValueError('Worksheet layout inventory mismatch')
    for relative, rules in plan.items():
        previous = assets / relative
        revision = FOLDER / relative
        if (sha256(previous.read_bytes()).hexdigest() != rules['input']
            or sha256(revision.read_bytes()).hexdigest() != rules['output']):
            raise ValueError('Recheck the workbook revision for ' + relative)
        if relative.startswith('templates/'):
            replacements[previous.name] = (previous.read_bytes(), revision.read_bytes())
        if relative.startswith('workbooks/'):
            # The styled A4 edition keeps each input and calculation at the same address.
            expected = layouts[previous.name]
            revision = pages / previous.name
            if (rules['output'] != expected['input'] or
                    sha256(revision.read_bytes()).hexdigest() != expected['output']):
                raise ValueError('Recheck worksheet formulas and pagination for ' + relative)
        previous.write_bytes(revision.read_bytes())
    # The same archive contains twelve editable Word sourcing documents.
    # Verify all source bytes before substituting their fillable versions.
    docs = FOLDER / 'issue'
    doc_plan = json.loads((docs / 'index.json').read_text(encoding='utf-8'))
    if {p.name for p in (assets/'templates').glob('*.docx')} != set(doc_plan):
        raise ValueError('Check the list of sourcing documents')
    for name, rules in doc_plan.items():
        previous = assets / 'templates' / name
        old = previous.read_bytes()
        updated = (docs/name).read_bytes()
        if (sha256(old).hexdigest()!=rules['input'] or sha256(updated).hexdigest()!=rules['output']):
            raise ValueError('Recheck sourcing controls for ' + name)
        with ZipFile(BytesIO(updated)) as ready:
            if ready.read('word/document.xml').count(b'<w:sdt>')!=rules['fields']:
                raise ValueError('Missing Word fields for '+name)
        replacements[name] = (old,updated)
        previous.write_bytes(updated)
    bundle = assets / 'templates/SS-Sphere-Procurement-Kit.zip'
    with ZipFile(BytesIO(bundle.read_bytes())) as original, ZipFile(bundle,'w') as kit:
        for item in original.infolist():
            name = Path(item.filename).name
            payload = original.read(item)
            if name in replacements:
                expected, updated = replacements.pop(name)
                if payload != expected:
                    raise ValueError('Bundled file differs from original ' + name)
                payload = updated
            kit.writestr(item, payload)
    if replacements:
        raise ValueError('Missing files in the bundled templates')
