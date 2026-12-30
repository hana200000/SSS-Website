"""Bilingual offline casebook. No network, scripts or external references required."""
from pathlib import Path
from html import escape as esc
from io import BytesIO
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from base64 import b64encode
import re
from policy_data import CLAUSES
import money_path
from decision_records import RECORDS, BEGIN, ROOT
from operating_data import STEPS, ROLES

FORMS=ROOT/'record-files'
CASE='procurement-casebook'
BUNDLE='procurement-policy-and-forms'
# Stable names on site. Readable names with matching document identifiers in the downloaded pack.
STEMS = {
 'policy':'Procurement-and-contracting-policy','need':'Need-and-reuse','funding':'Commitment-and-authority',
 'scope':'Scope-and-acceptance','route':'Route-and-dependencies','qualify':'Supplier-qualification',
 'pack':'Tender-release','tender':'Clarifications-and-receipt','evaluate':'Comparable-cost','award':'Award-and-conditions',
 'contract':'Contract-and-obligations','mobilise':'Site-readiness','order':'PO-and-ceiling','receive':'Receipt-and-defects',
 'pay':'Invoice-and-dispute','performance':'Service-failure','change':'Change-and-price','exit':'Renewal-and-exit',
 'inventory':'Stock-and-replenishment','continuity':'Supply-interruption','exception':'Exception-request',
 'integrity':'Supplier-data-change','service':'SLA-schedule','technology':'Technology-trial','cyber':'Third-party-access',
 'logistics':'Chain-of-custody','quality':'Lot-quarantine','viability':'Financial-resilience','responsible':'Responsible-sourcing',
 'agent':'AI-agent-permissions'
}
assert list(STEMS)[1:]==list(RECORDS)
def kitname(k,lang):
    code='P01' if k=='policy' else RECORDS[k]['code']
    return f'{code}-{STEMS[k]}-{lang}.docx'

def zipped(parts):
    out=BytesIO()
    with ZipFile(out,'w',compression=ZIP_DEFLATED) as package:
        for key, data in parts.items():
            info=ZipInfo(key,(2026,12,29,0,0,0))
            info.create_system=3
            info.external_attr=0o644<<16
            package.writestr(info,data,compress_type=ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()

def case_table(record,ar,style=''):
    def row(tag,cells):
        return '<tr>'+''.join(
            '<th scope="col">'+esc(v[ar])+'</th>' if tag=='th' else
            ('<th scope="row">' if j==0 else '<td>') + '<bdi dir="'+('ltr' if re.match(r'^[\d., ×+%–\-\/]+$',v[ar]) else 'auto')+'">'+esc(v[ar])+'</bdi>'+ ('</th>' if j==0 else '</td>')
            for j,v in enumerate(cells))+'</tr>'
    return '<table class="case-lines '+style+'"><caption>'+esc(record['label'][ar])+'</caption><thead>'+row('th',record['columns'])+'</thead><tbody>'+''.join(
        row('td',values) for values in record['ledger'])+'</tbody></table>'

def readme(lang):
    ar=lang=='ar';t=lambda a,b:b if ar else a
    name=t('One purchase, three sites','عملية شراء واحدة وثلاثة مواقع')
    contents='';chapters=''
    header=t('Procurement and contracting policy','سياسة المشتريات والتعاقد')
    command=t('Open the Word form','افتح نموذج وورد')
    note=t('Use the template only after adapting it to your applicable rules, funding, delegation and review calendar. The internal review time starts on the next working day after a complete submission. Keep bid windows, binding deadlines and the supplier’s service clock separate.',
           'كيّف القالب وفق الأنظمة السارية وشروط التمويل والتفويض والتقويم المعتمد. تبدأ المراجعة الداخلية في يوم العمل التالي لاكتمال الطلب. افصلها عن مهلة التقديم والمواعيد الملزمة ومستوى خدمة المورّد.')
    for i,(k,r) in enumerate(RECORDS.items()):
        code='<bdi dir="ltr">'+r['code']+'</bdi>'
        heading=esc(r['title'][ar])
        if i in (0,17):
            label=t('Follow the case','تتبّع الحالة') if i==0 else t('Run a separate risk test','اختبر خطرًا إضافيًا')
            contents+=f'<h3>{label}</h3>'
        contents+=f'<a class="row" href="#{k}">{code}<span>{heading}</span></a>'
        line=lambda label,text:f'<div><dt>{esc(label)}</dt><dd>{esc(text)}</dd></div>'
        examples=''.join(line(title[ar],value[ar]) for title,_,value in r['fields'])
        clause=r['clause'];ct,cb=CLAUSES[clause]
        roles=line(t('Prepare the evidence','إعداد الأدلة'),r['responsible'][ar])+line(t('Check the evidence','مراجعة الأدلة'),r['reviewer'][ar])
        step=next(s for s in STEPS if s['key']==r['stage'])
        cross=''.join(f'<a href="#{key}">{esc(RECORDS[key]["title"][ar])}</a>' for key in r['related'])
        timing=''
        if i<17:
            hours=t('1 working day' if step['days']==1 else f'{step["days"]} working days', {1:'يوم عمل واحد',2:'يوما عمل'}.get(step['days'],f'{step["days"]} أيام عمل'))
            timing='<h3>'+t('From request to handover','من البداية إلى التسليم')+'</h3><dl class="short">'+line(t('Start','البداية'),step['start'][ar])+line(t('Internal target','مدة مقترحة'),hours)+line(t('Handover','التسليم'),step['finish'][ar])+'</dl>'
            timing+='<p class="escalate"><strong>'+t('When to intervene','متى تتدخّل')+'</strong> '+esc(step['alert'][ar])+'</p>'
        else:
            cross='<a href="#'+r['stage']+'">'+esc(step['title'][ar])+'</a>'+cross
        go=t('Next record','السجل التالي')
        after='<a href="#'+list(RECORDS)[i+1]+'">'+go+'</a>' if i<len(RECORDS)-1 else ''
        chapters+=f'''<article id="{k}">
        <p class="tag">{code} &nbsp; {t('Worked example','مثال تطبيقي')}</p>
        <h2>{heading}</h2><p class="principle">{esc(r["principle"][ar])}</p>
        <dl class="short">{roles}</dl>
        <dl>{examples}</dl>{case_table(r,ar)}
        <p class="callout"><strong>{t('Decision','القرار')}</strong> {esc(r["result"][ar])}</p>
        {timing}
        <details><summary>{t('Policy clause','بند السياسة')} <bdi dir="ltr">{clause}</bdi> · {esc(ct[ar])}</summary><p>{esc(cb[ar])}</p>
        <a href="{kitname("policy",lang)}">{header}</a></details>
        <div class="foot"><a class="cta" href="{kitname(k,lang)}" aria-label="{command} · {heading}">{command}</a>{after}
        <a href="#start">{t('Index','الفهرس')}</a></div>
        <div class="related">{cross}</div></article>'''
    logo=b64encode((FORMS/'sphere.png').read_bytes()).decode('ascii')
    story=t('A manufacturer needs pump maintenance across three sites. Follow one decision at a time, from checking the spare to planning the handover.',
            'تحتاج منشأة صناعية إلى صيانة المضخات في ثلاثة مواقع. تتبّع قرارات الشراء من فحص المضخة الاحتياطية إلى تسليم الأعمال.')
    use=t('Extract the whole folder first. Open a record below to see the evidence, calculation and example decision. Use its Word form to document your own work. Keep sensitive material in the approved system.',
          'فكّ ضغط المجلد كاملًا. اختر سجلًا للاطلاع على الأدلة والحسابات والقرار في المثال. استخدم نموذج وورد لتوثيق عملك واحتفظ بالبيانات الحساسة في النظام المعتمد.')
    limit=t('Illustrative case. Amounts in SAR before tax. A and B denote suppliers in the competition. Sites A, B and C identify locations. R3 is the tested roster. R4 is a later proposal. The disputed planned visit and the emergency call are separate events.',
          'الحالة افتراضية والمبالغ بالريال قبل الضريبة. يرمز أ وب للمورّدين في المنافسة، وأ وب وج للمواقع عند التنفيذ. الجدول R3 مجرّب، أما R4 فمقترح لاحق. الزيارة الدورية محل الاعتراض مستقلة عن البلاغ الطارئ.')
    disclaimer=t('R01 to R17 follow the purchase. S01 to S12 are separate exercises. Use them when the risk arises. The suggested reviewers check the evidence. Your approved delegation determines who can act.',
          'تتبع السجلات من R01 إلى R17 عملية الشراء. النماذج من S01 إلى S12 تمارين مستقلة تُستخدم بحسب الخطر. يفحص المراجع المقترح الدليل وتحدّد مصفوفة التفويض المعتمدة صاحب القرار.')
    return f'''<!doctype html><html lang="{lang}" dir="{t('ltr','rtl')}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>{name} · SS Sphere</title>
<style>{(ROOT/'money_path.css').read_text(encoding='utf8')}
{BOOKCSS}</style></head><body>
<header><img alt="Strategic Sourcing Sphere" src="data:image/png;base64,{logo}" width="142"><b>{t('Abdulmajeed Al Sheraim','عبدالمجيد آل شريم')}</b></header>
<main><section class="intro"><div><p class="tag">{t('Procurement casebook','دليل تطبيقي للمشتريات')}</p><h1>{name}</h1><p>{story}</p><a class="ct-index" href="#start">{t("Index of all 29 records","فهرس السجلات الـ29")}</a></div><p>{use}</p></section>
<section class="policy"><h2><bdi dir="ltr">P01</bdi> · {header}</h2><p>{note}</p>
<a href="{kitname("policy",lang)}" class="cta">{t('Open the 9-page policy template','افتح قالب السياسة من تسع صفحات')}</a></section>
<aside>{limit}</aside>
<section class="ct-brief"><h2>{money_path.headline(ar)}</h2>{money_path.trail(lang)}</section>
<section class="index" id="start"><h2>{t('Choose a decision','اختر القرار')}</h2><p>{disclaimer}</p>{contents}</section>
{chapters}</main></body></html>'''.encode('utf8')

def files(lang):
    pack={f'00-{CASE}-{lang}.html':readme(lang)}
    for k in STEMS:
        pack[kitname(k,lang)]=(FORMS/f'{k}-{lang}.docx').read_bytes()
    return pack

def install(assets):
    folder=assets/'records'
    folder.mkdir(exist_ok=True)
    for lang in ['en','ar']:
        parts=files(lang)
        for k in STEMS:
            (folder/f'{k}-{lang}.docx').write_bytes(parts[kitname(k,lang)])
        (folder/f'{BUNDLE}-{lang}.zip').write_bytes(zipped(parts))

BOOKCSS="""
*{box-sizing:border-box}body{margin:0;background:#f3f8f6;color:#0b3046;font:17px/1.56 'Segoe UI',Arial,sans-serif}
:lang(ar){font-family:Tahoma,Arial,sans-serif;line-height:1.85}
a{color:#00665e;text-underline-offset:.23em;text-decoration-thickness:1.2px}a:hover{color:#144b91}
:is(a,summary):focus-visible{outline:3px solid #0769bc;outline-offset:4px}
main,header{width:min(94%,910px);margin-inline:auto}
header,.intro,.foot,.related{display:flex;justify-content:space-between;gap:1rem;align-items:center}
header{padding:1.3em 0;font-size:.9em}header img{height:auto;width:140px;max-width:45%}
section,article,aside{background:white;padding:clamp(1em,3.7vw,2.24em);border-radius:20px;margin-bottom:1.3em;border:1px solid #cbdfdb}
.tag{letter-spacing:.05em;text-transform:uppercase;font-weight:700;font-size:.85em;color:#00685f;margin:0 0 .55em}
html[dir=rtl] .tag{letter-spacing:0}
.intro{background:#092f43;color:white;align-items:end;border:0}.intro .tag{color:#bffd90}.intro>p{max-width:38%;border-inline-start:1px solid #55808d;padding-inline-start:1.15em;color:#e8f7f8;font-size:.95em}
h1,h2,h3{line-height:1.18;text-wrap:balance;margin:0 0 .45em}h1{font-size:clamp(1.93em,4.2vw,2.9em)}
:lang(ar):is(h1,h2,h3){line-height:1.45}
h3{margin-top:1em;font-size:1.075em}.intro p:last-child{margin-bottom:0}p{margin:.57em 0 .85em}
.policy{border-inline-start:.4em solid #007769}.index p{color:#375360}
.cta{display:inline-block;color:white;border-radius:8px;background:#006960;padding:.72em 1.12em;text-decoration:none;font-weight:650}.cta:hover{color:white;background:#0b3046}
.row{display:flex;gap:1em;text-decoration:none;align-items:baseline;border-block-start:1px solid #d5e3e1;padding:.67em .35em;font-weight:600}
.row bdi{font:650 .93em ui-monospace,Consolas,monospace;color:#435c66}.row:hover{background:#f0f8fa;text-decoration:underline}
article:target,.index:target{outline:2px solid #008272;outline-offset:2px}article,.index{scroll-margin-block-start:1.1em}
.principle{font-size:1.09em;color:#2d5364}.callout,aside{background:#e2f6ed;padding:1em 1.2em;border-radius:10px}
.escalate{border-inline-start:.24em solid #a85d09;padding-inline-start:1em}
strong{display:block}dl{margin:1em 0}dl div{border-bottom:1px solid #d5e3e1;display:grid;grid-template-columns:26% 1fr;padding:.63em 0;column-gap:.5em}
dt,caption{font-weight:650}dd{margin:0}.short{display:flex;gap:1em;font-size:.94em}.short div{flex:1;border:none;display:block;color:#265066;padding:.22em 0}
.short dt{color:#00695e}caption{text-align:start;margin-bottom:.4em}
table{table-layout:fixed;width:100%;font-size:.94em;border-collapse:collapse;margin-bottom:1.15em}
td,th{padding:.5em;text-align:start;border-bottom:1px solid #bcd6d2;overflow-wrap:anywhere}thead{background:#0b3046;color:white}
tbody th{background:#edf6f6}summary{font-weight:650;color:#006960;cursor:pointer;min-height:2.4em;padding-block:.35em}
details,.foot{border-top:1px solid #cddfdb;padding-block:.9em}.foot,.related{justify-content:start;flex-wrap:wrap}.related{font-size:.95em}
@media(max-width:650px){body{font-size:16px}.intro,.short,dl div{display:block}.intro>p{max-width:none;margin-top:1em;border-inline-start:0;border-block-start:1px solid #528694;padding-block-start:1em;padding-inline-start:0}h2{font-size:1.37em}
table{font-size:.91em}tr{display:grid;grid-template-columns:repeat(4,minmax(0,1fr))}th,td{padding:.52em .24em;line-height:1.38}header b{text-align:end}}
a.ct-index{display:inline-flex;color:#c6f69a;min-height:44px;align-items:center;font-weight:700}
a.ct-index:focus-visible{outline-color:#c6f69a}
a.ct-index:hover{color:white}
.ct-brief{padding-block:1.4em .65em}
.ct-flow .ct-amount bdi{line-height:1.2}
@media print{
.ct-index,.intro .ct-index{display:none}
.ct-brief{margin:.7em 0 0;padding-block:2.3mm;border:0}
.ct-brief h2{margin:0 0 .31em;font-size:14pt}
.ct-flow{font-size:9.75pt}
.ct-flow>p{margin:.28em 0 .48em}
.ct-flow ol>li>a{padding:.47em .5em;column-gap:.77em;grid-template-columns:2.7em 9.2em minmax(0,1fr) max-content;break-inside:avoid}
.ct-flow .ct-amount bdi{font-size:1.19em}
.ct-flow .ct-amount strong{font-size:.94em}
.ct-flow .ct-show svg{display:none}
.ct-flow .ct-amount{gap:.05em}
.ct-flow .ct-reason{line-height:1.37}
.ct-flow .ct-reason:lang(ar){line-height:1.52}
.ct-flow li .ct-icon{background:white!important}
aside{margin-bottom:.4em}
.intro,.policy{margin-bottom:.65em}
}
@media print{body{background:white;font-size:10pt}article{break-before:page}main{width:100%}section,article{padding:2mm;border:0}
:target{outline:none!important}.foot,.related,details{display:none}.intro,thead,.intro>p,.intro .tag,.cta{background:white;color:#0b3046}
.row{padding:.21em;line-height:1.32;break-inside:avoid}.index{break-before:page}.index h3{margin-block:.46em}dl div{padding:.4em 0}tr,dl div,.callout{break-inside:avoid}.index p{margin-bottom:.4em}.index .row :is(span,bdi){line-height:1.21}.index p{line-height:1.4}.index .row{padding-block:.225em}article h2{font-size:16pt}article h2+.principle{font-size:11pt}article .tag{display:block}article::after{display:block;content:"ss-sphere.com/templates";direction:ltr;border-top:1px solid #a1c0be;padding-block-start:2mm;font-size:9.5pt;color:#315160}}
"""
