"""Shared presentation for the purchasing case, evidence and policy library."""
from pathlib import Path
from html import escape as e
from decision_records import RECORDS,BEGIN
from operating_data import STEPS,PHASES,JOURNEY,MATURITY
from policy_data import CLAUSES,PAGES
from procurement_kit import FORMS,BUNDLE,kitname,case_table
ROOT=Path(__file__).resolve().parent
AGENT='procurement-agent'
TESTS='procurement-decisions'
ASSETS={}
PACKS={}
SIZES={}
# Numbered checkpoints in a single case, with a visible outcome between adjacent stages.
PASSED=[
('Business sponsor confirms all three sites need maintenance. The spare stays at A.','يؤكد راعي المشروع حاجة المواقع الثلاثة إلى الصيانة وتبقى المضخة الاحتياطية في أ.'),
('Finance reserves SAR 60,000 for year one. The authority check covers the possible SAR 180,000.','تحجز المالية 60,000 ريال للسنة الأولى ويشمل فحص الصلاحية كامل القيمة المحتملة البالغة 180,000 ريال.'),
('The technical team agrees how to prove arrival, restoration and a completed planned visit.','يعتمد الفريق الفني أدلة الحضور واستعادة التشغيل وإنجاز الزيارة الدورية.'),
('The buyer selects a two-stage competition and records the shared depot risk.','يختار المشتري منافسة من مرحلتين ويوثّق خطر الاعتماد على مستودع مشترك.'),
('The assessor locates roster R3 in the original file. A and B may both tender.','يعثر المقيّم على جدول المناوبة R3 في الملف الأصلي فيتأهل أ وب لتقديم العرض.'),
('The owner releases pack 3 with one pricing basket and a single definition of a call-out.','يجيز المسؤول طرح الإصدار 3 بسلة تسعير واحدة وتعريف موحّد للاستدعاء.'),
('Both bidders receive the same answer. The opening officer releases the bids after closing.','يتلقى المتنافسان الإجابة نفسها ويتيح مسؤول الفتح العرضين بعد الإقفال.'),
('Finance reproduces the totals. The panel recommends B on the published basis.','تتحقق المالية من الإجماليات وتوصي اللجنة بالمورّد ب وفق الأساس المعلن.'),
('The requested reduction is refused. Legal confirms B’s original offer stands. The delegate clears notice.','يُرفض تقليص التغطية وتؤكد الشؤون القانونية سريان عرض ب الأصلي ويأذن صاحب الصلاحية بالإبلاغ.'),
('Both versions use the fault log as the start. The authorised parties sign version C4.','تبدأ المهلة في النسختين من تسجيل العطل ويوقّع المخوّلون الإصدار C4.'),
('The manager clears C only after verifying the R3 dispatch drills, the second escort test and V7.','يجيز المدير العمل في ج بعد التحقق من اختبارات الإرسال للجدول R3 ونجاح تجربة المرافق البديل وسجل V7.'),
('The supplier acknowledges three lines. The buyer records SAR 48,000 remaining under the annual ceiling.','يؤكد المورّد البنود الثلاثة ويوثّق المشتري بقاء 48,000 ريال من السقف السنوي.'),
('A and B pass. The inspector records C as pending under defect N3.','تُقبل زيارتا أ وب ويعلّق الفاحص قبول زيارة ج بموجب بلاغ الخلل N3.'),
('Finance checks the supported portion. The SAR 4,000 dispute remains open. The next incident is a separate emergency.','تراجع المالية الجزء المؤيّد وتبقى مطالبة 4,000 ريال مفتوحة. البلاغ الطارئ التالي واقعة مستقلة.'),
('Keep R3 in force. Test the proposed R4 at night and get approval before switching.','يستمر العمل بالجدول R3. اختبر الجدول المقترح R4 ليلًا واحصل على الموافقة قبل تغييره.'),
('The buyer holds the increase pending review. The signed order stays at its original rate.','يعلّق المشتري الزيادة لحين المراجعة ويبقى الأمر الموقّع بسعره الأصلي.'),
('Reassess demand before the notice deadline. The disputed balance and the R4 test remain assigned.','تُراجع الحاجة قبل مهلة الإشعار وتبقى مسؤولية الرصيد المعترض عليه واختبار R4 محددة.')]
assert len(PASSED)==len(BEGIN)
POLICY_TITLE=('Procurement and contracting policy','سياسة المشتريات والتعاقد')
BASIC_LINKS=[
 (JOURNEY,'compass','Journey','الرحلة'),
 ('templates','bid','Templates','النماذج'),
 (TESTS,'fork','Decision tests','اختبارات القرار'),
 (AGENT,'chat','AI walkthrough','محاكاة الوكيل'),
 ('dashboard','chart','Dashboards','لوحات الأداء'),
 (MATURITY,'check','Maturity','النضج')]
FORM_CATEGORIES={
 'plan':('Need & planning','الاحتياج والتخطيط',BEGIN[:4]+('inventory','continuity','exception')),
 'compete':('Competition & award','المنافسة والترسية',BEGIN[4:9]+('viability','responsible')),
 'contracts':('Contract & service','العقود والخدمة',('contract','mobilise','service','performance','change','exit')),
 'supply':('Supply & payment','التوريد والسداد',('order','receive','pay','integrity','logistics','quality')),
 'data':('Technology & AI','التقنية والذكاء الاصطناعي',('technology','cyber','agent'))
}
assert sorted(k for group in FORM_CATEGORIES.values() for k in group[2])==sorted(RECORDS)
FORM_GROUP={k:cat for cat,g in FORM_CATEGORIES.items() for k in g[2]}
def size(bytes,ar):
    num=max(1,(bytes+500)//1000) if bytes<1000000 else f'{((bytes+50000)//100000)/10:.1f}'
    unit=('ك.ب' if ar else 'KB') if bytes<1000000 else ('م.ب' if ar else 'MB')
    return f'<bdi>{num} {unit}</bdi>'

def install(stage):
    from methods import asset
    import procurement_kit
    procurement_kit.install(stage/'assets')
    for path in sorted((ROOT/'story-media').glob('*')):
        if path.is_file() and path.suffix in ('.webp','.vtt','.jpg','.mp4','.webm'):
            ASSETS[path.name]=asset(stage,path.name,path.read_bytes())
            SIZES[path.name]=path.stat().st_size
    for lang in ('en','ar'):
        p=stage/'assets'/'records'/f'{BUNDLE}-{lang}.zip'
        PACKS[lang]=(f'/assets/records/{p.name}',p.stat().st_size)
    for n in ('pump-1224.webp','service-1224.webp','pump-624.webp','service-624.webp'):
        assert n in ASSETS,n

def rownav(lang,key,route,svg):
    ar=lang=='ar'
    label='أدوات تطبيقية' if ar else 'Procurement practice'
    items=''.join('<a href="'+route(lang,path)+'"'+(' aria-current="page"' if key==path else '')+'>'+svg(icon,17)+'<span>'+e(ab if ar else en)+'</span></a>' for path,icon,en,ab in BASIC_LINKS)
    return f'<nav class="sx-nav" aria-label="{label}">{items}</nav>'

def doc_url(k,lang):
    return '/assets/records/'+k+'-'+lang+'.docx'

def doc_link(k,lang,svg,label='',cls=''):
    ar=lang=='ar'
    title=POLICY_TITLE[ar] if k=='policy' else RECORDS[k]['title'][ar]
    filename=f'{k}-{lang}.docx'
    first=label or title
    extra=f'<span class="sx-reader"> · {e(title)}</span>' if label and label!=title else ''
    return f'<a class="sx-get {cls}" href="{doc_url(k,lang)}" download="{kitname(k,lang)}">{svg("download",18)}<span>{e(first)}</span><small><bdi dir="ltr">DOCX</bdi> · {size((FORMS/filename).stat().st_size,ar)}</small>{extra}</a>'

def bundle(lang,svg,short=False):
    ar=lang=='ar'
    path,n=PACKS[lang]
    label='نزّل المجموعة الكاملة' if ar else 'Download the whole kit'
    if short:label='نزّل السياسة والنماذج' if ar else 'Get policy and forms'
    return f'<a class="sx-get sx-whole" href="{path}" download="SS-Sphere-{BUNDLE}-{lang}.zip">{svg("download",20)}<span>{label}</span><small><bdi>ZIP</bdi> · {size(n,ar)}</small></a>'

def hero_model(lang,svg):
    ar=lang=='ar';t=lambda a,b:b if ar else a
    alt=t('Model of the water pump used at the three sites','نموذج مضخة المياه المستخدمة في المواقع الثلاثة')
    views=[ASSETS[f'{key}-{w}.webp'] for key in ('pump','service') for w in (624,1224)]
    extra=ASSETS.get('pump-reveal.webp','')
    return f'''<div class="sx-object" data-view="whole">
    <div class="sx-scope" aria-hidden="true"><svg viewBox="0 0 640 355" fill="none" stroke="currentColor">
     <g transform="rotate(-16 329 175)"><ellipse cx="329" cy="175" rx="307" ry="108"/><ellipse cx="329" cy="175" rx="307" ry="108" stroke-dasharray="3 60" stroke-width="6"/>
     <ellipse cx="330" cy="175" rx="174" ry="163" stroke-dasharray="2 4"/><ellipse cx="330" cy="175" rx="114" ry="163"/>
     <circle cx="22" cy="175" r="4" fill="#b4ee87"/><circle cx="636" cy="175" r="4" fill="#b4ee87"/></g>
     <path d="M35 115v125M600 132v90M32 127h6m-6 100h6m559-70h6m-6 39h6" stroke-dasharray="2 3"/>
    </svg></div>
    <img width="1224" height="716" fetchpriority="high" alt="{alt}" src="{views[1]}" srcset="{views[0]} 624w, {views[1]} 1224w" sizes="(max-width: 760px) 94vw, (max-width: 1320px) 45vw, 560px" data-frames="{' '.join(views)}" data-reel="{extra}">
    <span class="sx-scene-tag"><i></i>{t('Case study','حالة تطبيقية')}</span>
    <button class="op-only sx-explode" type="button" aria-pressed="false">{svg('compare',17)}<span>{t('See inside','اعرض المكوّنات')}</span></button>
    <p class="sx-insight" aria-live="polite" role="status"></p></div>'''

def journey_intro(lang,route,svg,person,title):
    ar=lang=='ar';t=lambda a,b:b if ar else a
    return f'''<div class="op-title sx-intro">
    <div class="sx-brief">
    <p class="sx-eyebrow">{t('17 decisions · One contract','17 قرارًا · عقد واحد')}</p>
    <h1>{e(title)}</h1>
    <p>{t('Three sites report pump failures. Follow one maintenance contract from the first request to renewal.',
    'تعطّلت المضخات في ثلاثة مواقع. تتبّع عقد صيانة واحدًا من أول طلب حتى قرار التجديد.')}</p>
    <div class="sx-start"><a class="sx-go" href="#need">{t('Start the journey','ابدأ الرحلة')}{svg('arrow',18)}</a><a class="sx-text" href="{route(lang,'templates')}#policy">{svg('book',18)}{t('Policy & templates','السياسة والنماذج')}</a></div>
    <div class="sx-owner"><a class="op-by" href="{route(lang,'about')}">{e(person)}{svg("arrow",13)}</a><a class="op-by op-file-jump op-only" href="#op-files">{svg("download",15)}{t("Save or resume","حفظ أو استئناف")}</a></div></div>
    {hero_model(lang,svg)}</div>'''

def branch_graph(s,lang,svg):
    ar=lang=='ar';t=lambda a,b:b if ar else a
    k=s['key'];clause=RECORDS[k]['clause']
    def button(key,ico,en,ab):
        con='sx-clock' if key=='clock' else f'sx-{k}-{key}'
        return f'<button type="button" data-open="{key}" aria-controls="{con}" aria-pressed="false"><i>{svg(ico,20)}</i><span>{e(t(en,ab))}</span></button>'
    keys=(('do','check','Procedure','الإجراء'),('raci','person','People · RACI','الأدوار'),('clock','time','SLA','المدة'),('control','book','Policy','السياسة'),('resources','download','Templates','النماذج'),('example','case','Case','المثال'))
    btns=''.join(button(*p) for p in keys)
    return f'''<div class="sx-branches op-only" role="group" aria-label="{t('Explore this step','استكشف الخطوة')}">
    <span class="sx-root" aria-hidden="true"></span><div class="sx-switch">{btns}</div></div>
    <div class="sx-slot"></div>'''

def case_block(k,lang,route,svg,level=4):
    ar=lang=='ar';t=lambda a,b:b if ar else a
    r=RECORDS[k]
    title=e(r['label'][ar])
    lines=''.join(f'<div><dt>{e(head[ar])}</dt><dd>{e(example[ar])}</dd></div>' for head,prompt,example in r['fields'])
    checks=t('Review the evidence','راجع الأدلة')
    return f'''<div class="sx-case">
    <h{level}>{checks}</h{level}><dl class="sx-evidence">{lines}</dl>
    {case_table(r,ar)}
    <div class="sx-verdict"><b>{t("Decision","القرار")}</b><p>{e(r['result'][ar])}</p></div>
    </div>'''

def show_work(s,i,lang,route,svg):
    from money_path import back_link
    ar=lang=='ar';t=lambda a,b:b if ar else a
    k=s['key']
    return f'''<p>{e(s['case'][ar])}</p>
    <small>{t('Fictional case. Amounts in SAR before tax.','حالة افتراضية والمبالغ بالريال قبل الضريبة.')}</small>
    {case_block(k,lang,route,svg)}
    {back_link(lang,k)}
    <h4>{t('What happens next','الخطوة التالية')}</h4><p>{e(PASSED[i][ar])}</p>
    <a class="sx-cue" target="_blank" rel="noopener" href="{route(lang,AGENT)}#{k}">{svg("chat",19)}{t('Try this step with the agent','جرّب الخطوة مع الوكيل')}{svg('arrow',15)}</a>'''

def test_links(key,lang,route,svg,by_form=False):
    from practice_cases import LINKS,LABS
    row=([slug for slug,d in LABS.items() if d['form']==key] if by_form else LINKS[key])
    if not row:return ''
    ar=lang=='ar';head='اختبر قرارك' if ar else 'Test your decision'
    items=''.join(f'<a href="{route(lang,TESTS)}#{item}" target="_blank" rel="noopener">{e(LABS[item]["title"][ar])}{svg("arrow",15)}</a>' for item in row)
    return f'<div class="sx-checks"><b>{svg("fork",17)}{head}</b>{items}</div>'

def policy_excerpt(k,lang,route,svg):
    ar=lang=='ar';t=lambda a,b:b if ar else a
    n=RECORDS[k]['clause'];title,body=CLAUSES[n]
    return f'''<div class="sx-clause">
    <h4><bdi dir="ltr">{n}</bdi> · {e(title[ar])}</h4><p>{e(body[ar])}</p>
    <a class="sx-cue" href="{route(lang,'templates')}#clause-{n.replace('.','-')}" target="_blank" rel="noopener">{t('Read the policy and adapt the limits','اقرأ السياسة وخصّص الصلاحيات')}{svg('arrow',14)}</a>
    </div>{test_links(k,lang,route,svg)}'''

def main_forms(k,lang,route,svg):
    ar=lang=='ar';t=lambda a,b:b if ar else a
    r=RECORDS[k]
    forms=[j for j,item in RECORDS.items() if j not in BEGIN and item['stage']==k]
    helpers=list(dict.fromkeys(forms+r['related']))
    links=''.join(f'<a class="sx-other" href="{route(lang,"templates")}#record-{dest}" target="_blank" rel="noopener"><bdi>{RECORDS[dest]["code"]}</bdi> {e(RECORDS[dest]["title"][ar])}{svg("arrow",15)}</a>' for dest in helpers)
    from tender_kit import entry as tender_entry
    links=tender_entry(k,lang,route,svg)+links
    return f'''<div class="sx-primary">
    {doc_link(k,lang,svg)}
    <a href="{route(lang,'templates')}#record-{k}" class="sx-cue" target="_blank" rel="noopener">{t('View a completed example','اطّلع على مثال مكتمل')}{svg('arrow',15)}</a>
    <p>{t('Prepare','إعداد')} · {e(r['responsible'][ar])}<br>{t('Evidence check','مراجعة الأدلة')} · {e(r['reviewer'][ar])}</p></div>
    <div class="sx-others">{links}</div>'''
