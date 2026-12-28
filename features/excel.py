"""Add a typed workbook beside a plain file without changing the interchange schema.

Each page supplies the SAME validated rows to the two writers. No data is read back
from the page by the workbook code. The supplier request has its own allowlist.
"""
from html import escape
from pathlib import Path
import re

HERE = Path(__file__).parent
PAGES = {
    'lines': 'bl-save bl-examplefile bl-csv bl-blank',
    'desk': 'dk-metriccsv dk-sharecsv qt-packs-csv qt-reorder-csv dk-pilotcsv dk-sourcecsv',
    'spend': 'sa-sample sa-rows sa-csv',
    'verify': 'vr-export vr-pair-save',
    'invoice': 'iv-csv',
    'savings': 'sc-csv',
    'allocation': 'al-csv',
    'renewal-memo': 'rn-export',
    'audit': 'au-csv',
    'roadmap': 'rm-export',
    'lab': 'dl-cost-csv dl-score-csv',
    'staffing': 'sp-export',
    'assessment': 'pa-save',
    'ai':'ai-workbook',
    'workbench':'',  # Sixteen calculators render actions with their selected model.
    'insights': ' '.join('insights-'+str(i) for i in range(1,9)),
    'practice': ' '.join('practice-'+str(i) for i in range(1,4))
}
BUTTON = re.compile(r'<button\b([^>]*)>(.*?)</button>',re.S)

def once(s,old,new):
    if s.count(old)!=1:
        raise ValueError('Workbook entry point changed '+old[:70])
    return s.replace(old,new)

def legacy(assets):
    # Keep the packaged applications' CSV code intact. Pass the pre-serialization
    # table to the workbook writer only on a separate, explicit Excel action.
    path=assets/'tools.js'
    js=once(path.read_text(encoding='utf8'),'function csv(){','function writeResults(sheet){')
    js=once(js,'    // User inputs reach the CSV',
            "    if(sheet)return sheet('SS-Sphere-'+model.id+'-'+(arabic?'ar':'en')+'.csv',rows);\n    // User inputs reach the CSV")
    js=once(js,"    summary.append(state,output,action('download',tr('Download results · CSV','تنزيل النتائج · CSV'),csv),contact);",
            """    const exports=txt('div');
    exports.className='ss-export';
    const raw=action('download',tr('Download results · CSV','تنزيل النتائج · CSV'),()=>writeResults());
    const excel=txt('button',null,'Excel');
    excel.type='button';excel.className='ss-xlsx';excel.disabled=true;
    excel.dataset.sheet='st-'+model.id;
    excel.setAttribute('aria-label',tr('Excel · Download results (.xlsx)','Excel · تنزيل النتائج (.xlsx)'));
    exports.append(raw,excel);
    window.SphereBooks?.attach(raw,writeResults);
    summary.append(state,output,exports,contact);""")
    path.write_text(js,encoding='utf-8',newline='\n')
    for part in ('assess','lab','staffing'):
        path=assets/'paired'/(part+'.js')
        js=path.read_text(encoding='utf8')
        filename=re.search(r'a\.download=([^;]+);',js)[1]
        rows='rows'
        if part=='assess':
            js=once(js,'function download(){','function download(sheet){')
            hook="$('save').addEventListener('click',download);"
            js=once(js,hook,"$('save').addEventListener('click',()=>download());\n  window.SphereBooks?.attach($('save'),download);")
        if part=='lab':
            js=once(js,'function save(key) {','function save(key,sheet) {')
            hook="$(key+'-csv').addEventListener('click',()=>save(key));"
            js=once(js,hook,hook+"\n    window.SphereBooks?.attach($(key+'-csv'),sheet=>save(key,sheet));")
        if part=='staffing':
            js=once(js,"$('export').addEventListener('click',()=>{","function exportStaffing(sheet){")
            hook="  });\n  document.querySelectorAll('a.language')"
            js=once(js,hook,"  }\n  $('export').addEventListener('click',()=>exportStaffing());\n  window.SphereBooks?.attach($('export'),exportStaffing);\n  document.querySelectorAll('a.language')")
            rows="exportRows.map(r=>r.map(x=>typeof x==='number'?Number(x.toFixed(10)):x))"
        csv='    const csv='+('exportRows' if part=='staffing' else 'rows')+'.map('
        js=once(js,csv,f'    if(sheet)return sheet({filename},{rows});\n'+csv)
        path.write_text(js,encoding='utf-8',newline='\n')

def prepare(root,fingerprint):
    legacy(root/'assets')
    decision=(root/'assets/decision.js').read_text(encoding='utf8')
    pack=decision[decision.index('  function zip(parts){'):decision.index('  function docx(m){')]
    pack=once(pack,'wordprocessingml.document','spreadsheetml.sheet')
    source=once((HERE/'excel.js').read_text(encoding='utf8'),'// INSERT ZIP',pack)
    js=fingerprint(root,'excel',source.encode('utf-8'),'js')
    css=fingerprint(root,'excel',(HERE/'excel.css').read_bytes(),'css')
    return f'<link rel="stylesheet" href="{css}"><script src="{js}" defer></script>'

def controls(s,route,ar,tags):
    expected=set(PAGES[route].split())
    found=set()
    def pair(m):
        attrs,label=m.groups()
        a=re.search(r'\bid="([^"]+)"',attrs)
        key=a[1] if a else ''
        if (route=='insights' and 'data-ix="csv"' in attrs or
            route=='practice' and re.search(r'data-fn="[^"]+\.csv"',attrs)):
            key=route+'-'+str(len(found)+1)
        if key not in expected:return m[0]
        if key in found:raise ValueError('Repeated spreadsheet control '+key)
        found.add(key)
        plain=re.sub(r'\s+', ' ',re.sub('<[^>]+>',' ',label)).strip()
        plain=re.sub(r'[\s(·]*[CT]SV[\s)]*',' ',plain,flags=re.I).strip()
        title=escape('Excel · '+plain+' (.xlsx)')
        return ('<span class="ss-export">'+m[0]+
                f'<button type="button" class="ss-xlsx" data-sheet="{key}" aria-label="{title}" disabled>'
                '<bdi dir="ltr">Excel</bdi></button></span>')
    s=BUTTON.sub(pair,s)
    if found!=expected:raise ValueError((route,ar,expected-found))
    # Defer in document order. A blocked optional writer leaves raw exports working.
    first=re.search(r'<script src="/assets/v/[^"]+\.js" defer></script>',s)
    if not first:raise ValueError('Missing deferred scripts '+route)
    return s[:first.start()]+tags+s[first.start():]
