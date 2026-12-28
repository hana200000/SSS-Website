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

def check(root):
    plan=json.loads((spreadsheets.FOLDER/'manifest.json').read_text(encoding='utf-8'))
    summary=Counter()
    assets=root/'assets'
    target='xl/worksheets/sheet1.xml'
    with ZipFile(spreadsheets.FOLDER.parent/'ss-pages.zip') as release:
        for file,rules in plan.items():
            name='assets/'+file
            old=release.read(name)
            new=(root/name).read_bytes()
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
                summary.update({'workbooks':1,'rtl':int(rtl),'formulas':len(sheet.findall('.//{*}f')),
                    'validations':rules['validations'],'conditional_formats':rules['conditional_formats']})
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
    print('PASS',json.dumps(summary,sort_keys=True))

if __name__=='__main__':check(Path(sys.argv[1]))
