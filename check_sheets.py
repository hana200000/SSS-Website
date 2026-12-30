"""Verify the compiled standalone sheets and the six in the offline kit, offline."""
from zipfile import ZipFile
from io import BytesIO
from xml.etree import ElementTree as ET
from hashlib import sha256
from pathlib import Path
from collections import Counter
import json,re,sys
import spreadsheets

def scrub(xml, addresses):
    for key in addresses:
        pattern=rb'<x:c r="'+key.encode('ascii')+rb'"(?:[^>]*/\s*>|[^>]*>.*?</x:c>)'
        xml,count=re.subn(pattern,b'',xml,flags=re.S)
        assert count==1,key
    return xml

def presentation(file, model, payload, layout):
    assert layout['input']==sha256(model).hexdigest()
    assert layout['output']==sha256(payload).hexdigest()
    def unpack(b):
        with ZipFile(BytesIO(b)) as z:
            assert not z.testzip()
            for part in z.namelist():
                assert not re.search('externalLinks|vbaProject|connection|embeddings|oleObject|activex',part,re.I)
                if part.endswith('.rels'):
                    assert b'External' not in z.read(part)
            return ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
    baseline=unpack(model)
    final=unpack(payload)
    def formulas(sh):
        return {c.get('r'):c.findtext('{*}f') for c in sh.findall('.//{*}c') if c.find('{*}f') is not None}
    def controls(sh):
        return sorted((a.get('sqref'),a.get('type'),a.get('operator'),[c.text for c in a]) for a in sh.findall('.//{*}dataValidation'))
    calculated=formulas(final)
    original=formulas(baseline)
    assert len(calculated)==layout['formulas'] and len(original)>=6
    assert all(calculated.get(k)==fo for k,fo in original.items())
    assert all(fo.startswith('IFERROR(') for k,fo in original.items() if 10<=int(k[1:])<=17 and k not in ('C15','C17'))
    assert set(calculated)-set(original) in (set(),{'D18','H18'})
    assert not final.findall('.//{*}c[@t="e"]')
    assert controls(baseline)==controls(final) and len(controls(final))==layout['rules']
    rtl=final.find('.//{*}sheetView').get('rightToLeft') in ('true','1')
    assert rtl==layout['rtl']==('-ar-' in file)
    assert len(final.findall('.//{*}conditionalFormatting'))==layout['cf']>=1
    print_settings=final.find('{*}pageSetup')
    assert print_settings.get('paperSize')=='9' and print_settings.get('fitToHeight')==print_settings.get('fitToWidth')=='1'
    assert all(final.find('.//{*}c[@r="'+key+'"]') is not None for key in ('B27','B28','C30','E30','H30'))


def model_layout(root):
    """Check the printed range, recurring headings and direction on the delivered model files."""
    formulas = 0
    controls = 0
    views = 0
    for family, titles in [('analysis', [0, 7, 7, 7, 7, 7, 7]), ('handover', [5, 5, 5, 0])]:
        for lang in ('en', 'ar'):
            stub = f'procurement-{family}-{lang}'
            original = Path(__file__).resolve().parent / 'models' / (stub + '.xlsx')
            payload = original.read_bytes()
            uri = 'assets/v/' + stub + '-' + sha256(payload).hexdigest()[:18] + '.xlsx'
            assert payload == (root / uri).read_bytes()
            page = root / ('ar' if lang == 'ar' else '') / 'templates' / 'index.html'
            assert '/' + uri in page.read_text(encoding='utf-8')
            with ZipFile(BytesIO(payload)) as model:
                assert not model.testzip()
                for member in model.namelist():
                    assert not re.search(r'externalLinks|vbaProject|connection|embeddings|oleObject|activex', member, re.I)
                    if member.endswith('.rels'):
                        assert b'External' not in model.read(member)
                workbook = ET.fromstring(model.read('xl/workbook.xml'))
                tabs = [n.get('name') for n in workbook.findall('.//{*}sheet')]
                assert len(tabs) == len(titles)
                names = {(int(x.get('localSheetId')), x.get('name')): x.text
                         for x in workbook.findall('.//{*}definedName') if x.get('name', '').startswith('_xlnm.Print_')}
                for i, title in enumerate(titles):
                    sheet = ET.fromstring(model.read(f'xl/worksheets/sheet{i+1}.xml'))
                    view = sheet.find('.//{*}sheetView')
                    assert (view.get('rightToLeft') in ('true', '1')) == (lang == 'ar')
                    setup = sheet.find('{*}pageSetup')
                    sizing = sheet.find('.//{*}pageSetUpPr')
                    assert sizing is not None and setup is not None, (stub, tabs[i], 'Missing print setup')
                    assert sizing.get('fitToPage') == '1', (stub, tabs[i], 'Incorrect scaling')
                    assert (setup.get('paperSize'), setup.get('orientation'), setup.get('fitToWidth')) == ('9', 'landscape', '1')
                    assert setup.get('fitToHeight') == ('1' if family == 'analysis' or not i else '0')
                    assert '&P' in sheet.findtext('.//{*}oddFooter')
                    prefix = "'" + tabs[i].replace("'", "''") + "'!"
                    area = names[i, '_xlnm.Print_Area']
                    assert area.startswith(prefix + '$A$1:$')
                    end = re.fullmatch(r'\$A\$1:\$([A-Z])\$([0-9]+)', area[len(prefix):])
                    assert end is not None
                    if title:
                        assert names[i, '_xlnm.Print_Titles'] == prefix + '$%d:$%d' % (title, title)
                    if family == 'handover' and i == 1:
                        # Each stage owns exactly three consecutive responsibility rows.
                        breaks = [int(x.get('id')) for x in sheet.findall('.//{*}rowBreaks/{*}brk')]
                        assert breaks == list(range(11, 54, 6))
                    for cell in sheet.findall('.//{*}c'):
                        assert cell.get('t') != 'e'
                        if cell.find('{*}f') is not None or cell.findtext('{*}v'):
                            pos = re.fullmatch(r'([A-Z])(\d+)', cell.get('r'))
                            assert pos[1] <= end[1] and int(pos[2]) <= int(end[2]), (uri, i, pos[0])
                    formulas += len(sheet.findall('.//{*}f'))
                    controls += len(sheet.findall('.//{*}dataValidation'))
                    views += 1
    assert (views, formulas, controls) == (22, 1836, 78)
    print('PASS 4 analysis and handover models, 22 print ranges, 1,836 formulas and 78 validation rules')


def check(root):
    plan=json.loads((spreadsheets.FOLDER/'manifest.json').read_text(encoding='utf-8'))
    layouts=json.loads((spreadsheets.FOLDER/'sheets/layout.json').read_text(encoding='utf-8'))
    assert len(layouts)==24
    summary=Counter()
    assets=root/'assets'
    target='xl/worksheets/sheet1.xml'
    with ZipFile(spreadsheets.FOLDER.parent/'ss-pages.zip') as release:
        for file,rules in plan.items():
            name='assets/'+file
            old=release.read(name)
            new=(root/name).read_bytes()
            if file.startswith('workbooks/'):
                model=(spreadsheets.FOLDER/file).read_bytes()
                layout=layouts[Path(file).name]
                presentation(file,model,new,layout)
                new=model
                summary['a4_worksheets']+=1
            assert sha256(old).hexdigest()==rules['input'],name
            assert sha256(new).hexdigest()==rules['output'],name
            with ZipFile(BytesIO(old)) as source,ZipFile(BytesIO(new)) as built:
                assert not built.testzip() and source.namelist()==built.namelist()
                for part in built.namelist():
                    if part!=target:
                        assert source.read(part)==built.read(part)
                    assert not re.search('externalLinks|vbaProject|connection|embeddings|oleObject',part,re.I)
                    if part.endswith('.rels'):
                        assert b'External' not in built.read(part)
                src=source.read(target)
                tab=built.read(target)
                assert scrub(src,rules['cells'])==scrub(tab,rules['cells']),name
                sheet=ET.fromstring(tab)
                assert sheet.find('{*}pageSetup') is not None
                assert not sheet.findall('.//{*}c[@t="e"]')
                rtl=sheet.find('.//{*}sheetView').get('rightToLeft') in ('true','1')
                assert rtl==('-ar' in name)
                assert len(sheet.findall('.//{*}dataValidation'))==rules['validations']
                assert len(sheet.findall('.//{*}conditionalFormatting'))==rules['conditional_formats']
                assert all(0<len(x.text)<8000 and '#REF!' not in x.text for x in sheet.findall('.//{*}f'))
                if '/bid-' in name:
                    assert 'ROUND(' in sheet.findtext('.//{*}c[@r="C29"]/{*}f')
                    assert 'COUNTIF' not in sheet.findtext('.//{*}c[@r="D16"]/{*}f')
                    assert 'COUNTA' in sheet.findtext('.//{*}c[@r="D16"]/{*}f')
                fn=len(sheet.findall('.//{*}f'))
                cf=rules['conditional_formats']
                if file.startswith('workbooks/'):
                    fn,cf=layout['formulas'],layout['cf']
                summary.update({'workbooks':1,'rtl':int(rtl),'formulas':fn,
                    'validations':rules['validations'],'conditional_formats':cf})
    track=set()
    with ZipFile(assets/'templates/SS-Sphere-Procurement-Kit.zip') as kit:
        assert not kit.testzip()
        for item in kit.namelist():
            f=assets/'templates'/Path(item).name
            assert f.read_bytes()==kit.read(item),item
            assert f not in track
            track.add(f)
            summary['kit']+=1
            if item.endswith('.xlsx'):summary['kit_workbooks']+=1
    assert track=={f for f in (assets/'templates').iterdir() if f.suffix in {'.docx','.xlsx'}}
    for lang,prefix in [('en',''),('ar','ar')]:
        for slug,key in [('decision','bid'),('workbench','savings')]:
            content=(root/prefix/slug/'index.html').read_text(encoding='utf-8')
            target=f'assets/templates/{key}-{lang}.xlsx'
            size=str(round((root/target).stat().st_size/1000))
            if lang=='ar':size=size.translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩'))
            assert target in content and f'XLSX · {size} KB' in content
    model_layout(root)
    print('PASS',json.dumps(summary,sort_keys=True))

if __name__=='__main__':check(Path(sys.argv[1]))
