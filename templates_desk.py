"""Find a procurement document by business decision. The blank originals remain ordinary links."""
import re,json,hashlib
from html import escape as e,unescape
import continuum as cx
import tender_kit as tender
import practice_catalogue as catalogue
from continuum import ROOT,ASSETS,RECORDS,BEGIN,CLAUSES,STEPS,PAGES,FORMS,FORM_CATEGORIES,FORM_GROUP,POLICY_TITLE
from procurement_kit import kitname
from functools import lru_cache
PAGES_LABEL=[
 ('Who is covered and who can commit the organisation','نطاق التطبيق وصلاحية الالتزام'),
 ('Authority bands, exceptions and emergency route','حدود التفويض والاستثناءات والطوارئ'),
 ('Specification, competition route and release checks','المواصفات وأسلوب التوريد وضوابط الطرح'),
 ('Custody, evaluation, award and challenges','حفظ العروض والتقييم والترسية والاعتراضات'),
 ('Signature, obligations, access and orders','التوقيع والالتزامات والدخول وأوامر الشراء'),
 ('Acceptance, disputes, payment and performance','القبول والاعتراضات والسداد والأداء'),
 ('Amendments, notice dates, handover and closure','التعديلات والإشعارات والتسليم والإقفال'),
 ('Data, AI permissions and independent review','البيانات وصلاحيات الوكيل والرقابة المستقلة'),
 ('Review calendar and escalation for all 17 steps','تقويم المراجعة والتصعيد للخطوات السبع عشرة')]
EXTRA={
 'policy':'approval matrix governance delegation procedures procurement policy manual SOP D O A الصلاحيات اعتماد الحوكمة لائحة دليل السياسة المشتريات التفويض نموذج جاهز',
 'need':'intake business case request make buy reuse PR طلب شراء احتياج بدائل',
 'funding':'budget maximum value spend التفويض ميزانية السقف الارتباط',
 'scope':'SoW statement of work specifications مواصفات نطاق العمل',
 'route':'category strategy market analysis segmentation tender selection استراتيجية الفئة السوق',
 'qualify':'PQQ capability prequalification registration تأهيل مسبق موردين',
 'pack':'RFP RFQ ITT bid solicitation طلب عرض أسعار كراسة شروط طرح',
 'tender':'Q&A tender log clarifications opening bid receipt portal منافسة إيضاحات استلام',
 'evaluate':'comparison TCO bid evaluation scoring break even sensitivity التقييم تقييم ترجيح تكلفة مقارنة العروض الأسعار تعادل',
 'award':'award memo recommendation notification approval محضر ترسية',
 'contract':'agreement contract obligations CLM milestones العقد العقود التعاقد شروط',
 'mobilise':'onboarding supplier setup activation بدء التشغيل تفعيل الموردين',
 'order':'purchase order PO call off ceiling أمر شراء اوامر توريد',
 'receive':'goods receipt GRN NCR delivery inspection الاستلام عدم المطابقة',
 'pay':'3 way match three-way invoice dispute AP VAT الفاتورة الفواتير فاتورة اعتراض الدفعات مطابقة ثلاثية',
 'performance':'KPI performance supplier scorecard CAPA إدارة الأداء إجراء تصحيحي',
 'change':'claims inflation indexation variation change order تضخم مطالبة تعديل أمر تغيير الأسعار',
 'exit':'renewal notice handover termination transition close out فسخ تسليم إنهاء عقد تجديد',
 'inventory':'stock cover stockout supply chain reorder MRP safety stock سلاسل الإمداد مستودع مخزون قطع غيار',
 'continuity':'recovery playbook redundancy resilience disruption BCP RTO استمرارية التعافي انقطاع',
 'exception':'emergency single source direct purchase waiver استثناء طارئ شراء مباشر مصدر وحيد',
 'integrity':'beneficiary bank details fraud master data bank verification احتيال بنكي تغيير المستفيد',
 'service':'service contract service level agreement SLA KPI clock مستوى الخدمة مؤشرات اتفاقية مدة الاستجابة',
 'technology':'proof of concept POC vendor lock-in data migration research trial ERP تجربة تقنية نقل البيانات',
 'cyber':'cybersecurity third-party access permissions security data leak الأمن السيبراني أمن المعلومات تسريب',
 'logistics':'shipment custody Incoterms transportation logistics traceability supply chain سلاسل الإمداد نقل شحنة تتبع',
 'quality':'quality containment sorting return corrective action quarantine inspection الجودة فحص عزل',
 'viability':'liquidity finance distress cash risk financial due diligence تقييم الملاءة سيولة نقد مخاطر مالية',
 'responsible':'ESG sustainability human rights ethics supplier labour due diligence الاستدامة أخلاقيات حقوق العاملين',
 'agent':'AI agent LLM prompt tools access controls model audit الذكاء الاصطناعي وكيل صلاحيات اعتماد أدوات',
}
ISSUE_FILES=[
 ('pr','Purchase requisition · PR','طلب شراء','PR'),
 ('scope','Statement of work · SOW','نطاق العمل','SOW'),
 ('rfq','Request for quotation · RFQ','طلب عرض سعر','RFQ'),
 ('rfp','Request for proposals · RFP','طلب تقديم عروض','RFP'),
 ('bid','Bid comparison · Excel','مقارنة العروض في إكسل','bid'),
 ('award','Award recommendation','توصية الترسية','award memo'),
 ('performance','Supplier scorecard · Excel','تقييم المورّد في إكسل','supplier KPI'),
 ('savings','Savings analysis · Excel','تحليل الوفورات في إكسل','cost savings'),
 ('jobs','Job descriptions','الأوصاف الوظيفية','HR وظائف')
]
assert list(EXTRA)==['policy',*RECORDS]
@lru_cache(maxsize=64)
def digest(k,lang):
    return hashlib.sha256((FORMS/f'{k}-{lang}.docx').read_bytes()).hexdigest()
def install(stage):
    from methods import asset
    tender.install(stage)
    for path in sorted((ROOT/'document-previews').glob('*.webp')):
        name='word-'+path.name
        ASSETS[name]=asset(stage,name,path.read_bytes())
def image(k,lang,i=1):
    return ASSETS['word-'+k+'-'+lang+('' if i==1 else '-'+str(i))+'.webp']
def thumbnail(k,lang):
    return ASSETS.get('word-thumb-'+k+'-'+lang+'.webp') or image(k,lang)
def ident(k):return 'policy' if k=='policy' else 'record-'+k
def title(k,ar):return POLICY_TITLE[ar] if k=='policy' else RECORDS[k]['title'][ar]
def code(k):return 'P01' if k=='policy' else RECORDS[k]['code']
def section(k,ar):
    if k=='policy':return ('Governance','الحوكمة')[ar]
    return FORM_CATEGORIES[FORM_GROUP[k]][ar]
def words(k,ar):
    extra='' if k=='policy' else ' '.join([RECORDS[k]['principle'][ar],*(val[0][ar] for val in RECORDS[k]['fields'])])
    return ' '.join([code(k),title(k,not ar),section(k,ar),extra,EXTRA[k]])
def index(rows,ar):
    tender.index(rows,ar)
    catalogue.index(rows,ar)
    for k in EXTRA:
        rows.append([('/ar/' if ar else '/')+'templates/#'+ident(k), ('Policy and forms','السياسة والنماذج')[ar], title(k,ar),words(k,ar),'template'])
def preview(k,lang,svg):
    ar=lang=='ar';t=lambda a,b:b if ar else a
    path=image(k,lang)
    hint=t('Preview the Word file','عاين ملف وورد')
    caption=f'{hint} · {title(k,ar)}'
    pages=' '.join(image(k,lang,i) for i in range(1,10)) if k=='policy' else path
    return f'''<button type="button" class="sx-preview sx-js" data-pages="{pages}" aria-haspopup="dialog" aria-label="{e(caption)}">
      <img alt="" src="{thumbnail(k,lang)}" loading="lazy" width="810" height="1146"><span>{svg('zoom',17)}{hint}</span></button>'''
def form_signal(k,lang,svg):
    ar=lang=='ar';t=lambda a,b:b if ar else a
    edit=t("Prepare a policy draft","أعدّ مسودة السياسة") if k=='policy' else t("Fill in a draft","عبّئ مسودة")
    return f'<button type="button" class="sx-edit sx-js" data-draft="{k}" aria-haspopup="dialog">{svg("note",18)}{edit}</button>'
def editor_template(k,lang):
    ar=lang=='ar';t=lambda a,b:b if ar else a
    def field(name,label,hint='',maxi=72,big=False,mode=False):
        tag='textarea' if big else 'input'
        attrs=' rows="3"' if big else (' inputmode="numeric"' if mode else ' type="text"')
        hint=f'<small>{e(hint)}</small>' if hint else ''
        return f'<label><span>{e(label)}</span>{hint}<{tag}{attrs} autocomplete="off" spellcheck="false" data-tag="{name}" maxlength="{maxi}"{"></textarea>" if big else ">"} </label>'
    def label(text):return f'<h3>{text}</h3>'
    if k=='policy':
        fields=label(t('Who will use it?','على من تُطبّق؟'))+'<div class="sx-duo">'
        fields+=field('meta1x0',t('Organisation or alias','الجهة أو رمزها'),maxi=42)
        fields+=field('meta1x1',t('Policy owner by role','مالك السياسة بصفته الوظيفية'),maxi=40)
        fields+=field('meta1x2',t('Draft version','نسخة المسودة'),maxi=14)
        fields+=field('term',t('Review cycle','دورية المراجعة'),maxi=64)+'</div>'
        fields+=field('scope',t('Entities and exclusions','الجهات والاستثناءات'),t('Specify units, funders and exceptions.','حدّد الوحدات وجهات التمويل وحالات الاستثناء.'),150,True)
        fields+=field('authority',t('Controlling rules','المرجعيات الحاكمة'),t('Jurisdiction, funding conditions and delegation reference.','النطاق النظامي وشروط التمويل ومرجع التفويض.'),135,True)
        fields+=label(t('Review calendar','تقويم المراجعة'))
        fields+=field('week',t('Working days and time zone','أيام العمل والمنطقة الزمنية'),t('Include a reference for holidays.','أضف مرجع الإجازات.'),76)
        fields+=field('source',t('Escalation procedure','إجراء التصعيد'),t('Reference the trigger, evidence and escalation path.','اذكر مرجع نقطة البدء والدليل ومسار التصعيد.'),95)
        fields+='<details><summary>'+t('Propose targets for the 17 stages','اقترح مددًا للمراحل السبع عشرة')+'</summary><p>'+t('Whole working days, 1 to 365. Leave a value blank if undecided. These internal targets need separate approval.','أيام عمل صحيحة من 1 إلى 365. اترك المدة فارغة إذا لم تُحسم. تتطلب الأهداف الداخلية اعتمادًا منفصلًا.')+'</p><div class="sx-duo">'
        for i,s in enumerate(STEPS,1):
            fields+=field('sla'+str(i)+'x2',str(i).zfill(2)+' · '+s['title'][ar],maxi=3,mode=True)
        fields+='</div></details><p class="sx-disclose">'+t('The approval record, spending limits and effective date stay blank. Confirm them through your governing body.','يظل سجل الاعتماد وحدود الصرف وتاريخ النفاذ فارغة لاعتمادها من صاحب الصلاحية.')+'</p>'
        return fields
    r=RECORDS[k]
    fields=label(t('Identify the request','عرّف الطلب'))+'<div class="sx-duo">'
    for i,l in enumerate([t('Reference','المرجع'),t('Owner role','دور المسؤول'),t('Version','الإصدار'),t('Review date','تاريخ المراجعة')]):
        fields+=field(f'id1x{i}',l,maxi=(50,42,14,26)[i])
    fields+='</div>'+label(t('Evidence for the decision','أدلة القرار'))
    for i,(name,instruction,sample) in enumerate(r['fields'],1):fields+=field(f'note{i}',name[ar],instruction[ar],280,True)
    fields+=label(r['label'][ar])
    for i,_ in enumerate(r['ledger'],1):
        fields+='<fieldset><legend>'+t('Line ','البند ')+str(i)+'</legend><div class="sx-duo">'
        for j,col in enumerate(r['columns']):fields+=field(f'line{i}x{j}',col[ar])
        fields+='</div></fieldset>'
    fields+=label(t('Decision and follow-up','القرار والمتابعة'))
    opts=t(['Open','Return for correction','Hold and escalate','Ready for handover'],['مفتوح','إعادة للتصحيح','تعليق وتصعيد','جاهز للتسليم'])
    fields+='<label>'+t('Review status','حالة المراجعة')+'<select data-tag="status"><option value="">'+t('Choose a status','اختر الحالة')+'</option>'+''.join('<option>'+opt+'</option>' for opt in opts)+'</select></label>'
    fields+=field('next1x1',t('Reason and next action','السبب والإجراء التالي'),maxi=240,big=True)
    fields+=field('next1x2',t('Owner and due date','المسؤول والموعد'),maxi=65)
    fields+='<div class="sx-duo">'+field('reviewer',t('Reviewer role','دور المراجع'),maxi=43)+field('act',t('Decision reference and date','مرجع القرار والتاريخ'),maxi=55)+'</div>'
    return fields
def editor_source(k,lang,svg):
    return f'<template data-editor="{k}">{editor_template(k,lang)}</template>'
def policy(lang,route,svg):
    ar=lang=='ar';t=lambda a,b:b if ar else a
    parts=''
    for n,labels in enumerate(PAGES_LABEL,1):
        clauses=''
        for number,(name,body) in CLAUSES.items():
            if int(number.split('.')[0])!=n:continue
            xref=''.join(f'<a href="#{ident(k)}"><bdi>{r["code"]}</bdi> · {e(r["title"][ar])}</a>' for k,r in RECORDS.items() if r['clause']==number)
            clauses+=f'''<section id="clause-{number.replace('.','-')}" class="sx-provision">
            <h4 tabindex="-1"><bdi>{number}</bdi> · {e(name[ar])}</h4><p>{e(body[ar])}</p>
            {'<div class="sx-links">'+xref+'</div>' if xref else ''}</section>'''
        if n==9:
            clauses='<p>'+t('Set an approved target for a complete submission. Treat the next working day as day one. Keep required notices, bid periods and supplier response promises on their own clocks.',
                                'حدّد هدفًا معتمدًا للطلب المكتمل. احسب يوم العمل التالي يومًا أول وافصل عنه مُهل الإشعار والتقديم والتزامات استجابة المورّد.')+'</p>'
            clauses+='<ol class="sx-days">'+''.join(f'<li><a href="{route(lang,cx.JOURNEY)}#{s["key"]}">{e(s["title"][ar])}</a><b>{s["days"]}</b></li>' for s in STEPS)+'</ol>'
            clauses+='<p>'+t('The figures are example working days. Use the SLA branch in the journey to test weekends and excluded dates.',
                              'المدد أمثلة بأيام العمل. افتح فرع المدة في الرحلة لاختبار أيام العطلة والإجازات المحددة.')+'</p>'
        parts+=f'<details class="sx-volume" id="policy-part-{n}"><summary><bdi>{n:02}</bdi><span>{e(labels[ar])}</span>{svg("down",18)}</summary><div>{clauses}</div></details>'
    return f'''<div class="sx-about"><p class="sx-caption">{t("9 pages · 25 clauses · 17 review targets","9 صفحات · 25 بندًا · 17 مدة مراجعة")}</p>
    <h2 tabindex="-1">{POLICY_TITLE[ar]}</h2>
    <p>{t('Decide who can buy, who checks the evidence and when to stop. Adapt the rules to your organisation, funding and applicable law before adoption.',
          'حدّد من يملك صلاحية الشراء ومن يراجع الأدلة ومتى تتوقّف. عدّل البنود وفق صلاحيات الجهة وشروط تمويلها والأنظمة السارية قبل الاعتماد.')}</p></div>
    <div class="sx-paper">{preview('policy',lang,svg)}<div class="sx-actions">{cx.doc_link("policy",lang,svg,t("Download the policy","نزّل السياسة"))}
    {form_signal('policy',lang,svg)}<p>{t('Word keeps the authority matrix and escalation schedule editable. No limits or approvals are assumed.',
    'يتضمن ملف وورد مصفوفة صلاحيات وجدول تصعيد قابلين للتعديل. تُترك الحدود المالية والاعتمادات لتحدّدها الجهة.')}</p></div></div>
    {editor_source('policy',lang,svg)}
    <h3>{t('Read a section','اقرأ أحد الأقسام')}</h3><div class="sx-chapters">{parts}</div>
    <div class="sx-next"><a href="#record-need">{t("Apply the policy to a request","طبّق السياسة على طلب")}{svg("arrow",17)}</a></div>'''
def record(k,lang,route,svg):
    ar=lang=='ar';t=lambda a,b:b if ar else a
    r=RECORDS[k];clause=r['clause'];stage=next(s for s in STEPS if s['key']==r['stage'])
    items=list(EXTRA);idx=items.index(k)
    adjacent=''.join(f'<a href="#{ident(j)}"><bdi>{code(j)}</bdi> · {e(title(j,ar))}</a>' for j in r['related'])
    target=route(lang, cx.JOURNEY)+'#'+r['stage']
    nextk=items[(idx+1)%len(items)]
    case=t("Three-site maintenance case · fictional amounts in SAR before tax.","صيانة ثلاثة مواقع · حالة افتراضية، والمبالغ بالريال قبل الضريبة.") if k in BEGIN else t("Separate exercise with fictional inputs. Amounts in SAR before tax.","تمرين مستقل ببيانات افتراضية، والمبالغ بالريال قبل الضريبة.")
    return f'''<div class="sx-about"><p class="sx-caption"><bdi>{code(k)}</bdi> · {section(k,ar)}</p>
    <h2 tabindex="-1">{e(title(k,ar))}</h2><p>{e(r["principle"][ar])}</p></div>
    <div class="sx-paper">{preview(k,lang,svg)}<div class="sx-actions">{cx.doc_link(k,lang,svg,t('Blank Word form','نموذج وورد فارغ'))}
    {form_signal(k,lang,svg)}<p>{t('Prepared by','يعدّه')} · {e(r['responsible'][ar])}<br>{t('Evidence check','مراجعة الأدلة')} · {e(r['reviewer'][ar])}</p></div></div>
    {editor_source(k,lang,svg)}
    <div class="sx-steps"><a href="{target}">{svg('compass',19)}{e(stage['title'][ar])}</a><a href="#clause-{clause.replace('.','-')}">{svg('book',18)}{t("Policy clause","بند السياسة")} <bdi>{clause}</bdi></a></div>
    {tender.entry(k,lang,route,svg,True)}
    <h3>{t("Completed example","مثال مكتمل")}</h3><p class="sx-hint">{case}</p>
    {cx.case_block(k,lang,route,svg)}
    {cx.test_links(k,lang,route,svg,True)}
    <h4>{t("Related forms","نماذج ذات صلة")}</h4><div class="sx-links">{adjacent}</div>
    <div class="sx-next"><a href="#{ident(nextk)}">{t("Next","التالي")} · {e(title(nextk,ar))}{svg("arrow",18)}</a></div>'''

def dialogs(lang,svg):
    t=lambda a,b:b if lang=='ar' else a
    close=t("Close","إغلاق")
    return f'''<dialog id="sx-document" aria-labelledby="sx-filetitle">
       <div class="sx-dialogbar"><h2 id="sx-filetitle"></h2><button type="button" data-leave autofocus>{svg("close",17)}{close}</button></div>
       <div class="sx-views"><div class="sx-controls"><button type="button" id="sx-back">{t("Previous","السابق")}</button><span role="status" id="sx-num"></span><button type="button" id="sx-ahead">{t("Next","التالي")}</button><button type="button" id="sx-enlarge" aria-pressed="false">{svg('zoom',16)}{t("Zoom","تكبير")}</button></div>
       <div class="sx-scroll" tabindex="0" role="region" aria-label="{t("Page preview","معاينة الصفحة")}"><img alt="" width="810" height="1146" id="sx-page-img"><div class="sx-await" hidden><span>{t("Loading page…","جارٍ تحميل الصفحة…")}</span><button id="sx-retry-page" type="button" hidden>{t("Retry preview","أعِد تحميل المعاينة")}</button></div></div></div>
       <div id="sx-drafting"><div class="sx-scroll">
         <p class="sx-disclose">{t('This draft stays in this tab. Use aliases and reference codes. Keep sensitive data in your approved system. Download before leaving or reloading. Switching English and Arabic here keeps your entries in their original language.',
              'المسودة خاصة بهذا التبويب. استخدم مسميات وظيفية ورموزًا للرجوع إلى الملفات واترك البيانات الحساسة في النظام المعتمد. نزّل المسودة قبل المغادرة أو تحديث الصفحة. تبقى مدخلاتك بلغتها الأصلية عند التبديل بين العربية والإنجليزية هنا.')}</p>
         <div id="sx-entry"></div>
       </div></div>
       <p id="sx-notice" role="status"></p>
       <div class="sx-dialogend"><button class="sx-js" type="button" id="sx-write">{svg('download',17)}{t("Download draft in Word","نزّل المسودة بصيغة وورد")}</button>
        <button type="button" id="sx-wipe">{t("Clear this draft","امسح هذه المسودة")}</button><span id="sx-empty-link"></span>
        <div hidden id="sx-wipe-question"><b>{t("Clear these entries?","هل تمسح هذه المدخلات؟")}</b>
         <button type="button" id="sx-keep">{t("Keep editing","متابعة التحرير")}</button>
         <button type="button" id="sx-erase">{t("Clear entries","امسح المدخلات")}</button></div>
       </div></dialog>'''
def chooser(lang,route,svg):
    ar=lang=='ar';t=lambda a,b:b if ar else a
    links='';forms=''
    for k in EXTRA:
        category=FORM_GROUP.get(k,'policy')
        links+=f'<a class="sx-opt" data-kind="{category}" data-words="{e(words(k,ar))}" href="#{ident(k)}"><bdi>{code(k)}</bdi><span>{e(title(k,ar))}</span></a>'
        body=policy(lang,route,svg) if k=='policy' else record(k,lang,route,svg)
        forms+=f'<article class="sx-detail" id="{ident(k)}" data-code="{code(k)}" data-sha="{digest(k,lang)}">{body}</article>'
    links+=tender.options(ar)
    forms+=tender.page(lang,route,svg,image)
    links+='<div class="sx-issue-list">'
    for i,(key,en,ab,other) in enumerate(ISSUE_FILES,1):
        links+=f'<a class="sx-opt" data-kind="issue" data-words="{e(en+" "+ab+" "+other)}" href="#{key}"><bdi>{i:02}</bdi><span>{e(t(en,ab))}</span></a>'
    links+='</div>'
    more,details=catalogue.render(lang,route,svg)
    links+=more
    forms+=details
    other=''.join(f'<option value="{k}">{e(v[ar])}</option>' for k,v in catalogue.GROUPS.items())
    groups=''.join(f'<option value="{k}">{e(v[ar])}</option>' for k,v in FORM_CATEGORIES.items())
    return f'''<section class="sx-catalogue w-max" aria-label="{t("Document finder","مستكشف النماذج")}">
    <div class="sx-finder" id="find-file"><h2>{t("Find a document","ابحث عن مستند")}</h2>
    <div class="sx-filters sx-js">
      <label><span>{t("Search by task or document","ابحث بالمهمة أو المستند")}</span><input id="sx-search" aria-controls="sx-results" aria-describedby="sx-keys" autocomplete="off" maxlength="100" dir="auto" type="search" placeholder="{t('Try SLA, RFQ, invoice…','مثلاً فاتورة أو عقد أو SLA')}"></label>
      <label><span>{t("Show","اعرض")}</span><select id="sx-family"><option value="">{t("All documents","جميع المستندات")}</option>
        <optgroup label="{t('By purpose','حسب الغرض')}"><option value="policy">{t("Policy","السياسة")}</option>{groups}<option value="tender">{t("Three-site tender","منافسة المواقع الثلاثة")}</option><option value="issue">{t("Sourcing files & spreadsheets","ملفات الطرح وجداول إكسل")}</option>{other}</optgroup>
        <optgroup label="{t("By file type","حسب نوع الملف")}"><option value="word">{t("Word files","ملفات وورد")}</option><option value="excel">{t("Excel workbooks","مصنفات إكسل")}</option></optgroup></select></label>
    </div>
    <div class="sx-matches sx-js"><span id="sx-matches" role="status"></span><button id="sx-unfilter" type="button">{t("Reset filters","إلغاء التصفية")}</button></div>
    <button class="sx-js" id="sx-browse" aria-controls="sx-results" type="button" aria-expanded="false">{t("Browse the list","تصفّح القائمة")}{svg('down',18)}</button>
    <span class="sx-reader sx-js" id="sx-keys">{t('Use the up and down arrows to browse. Enter opens a result. Escape returns to search.', 'تنقّل بالسهمين لأعلى ولأسفل وافتح النتيجة بمفتاح الإدخال وارجع للبحث بمفتاح الهروب.')}</span>
    <a class="sx-reader sx-skip-list" href="#open-document">{t('Skip the results list','تخطّ قائمة النتائج')}</a>
    <nav id="sx-results" aria-label="{t('Document list','قائمة المستندات')}">{links}</nav>
    <p id="sx-no-matches" hidden>{t('Try a broader word or reset the filters.','جرّب كلمة أعمّ أو ألغِ التصفية.')}</p></div>
    <div class="sx-showcase" id="open-document" tabindex="-1">{forms}
      <a href="#find-file" class="sx-cue sx-top-link">{svg("up",16)}{t("Find another document","ابحث عن مستند آخر")}</a>
    </div>
    </section>'''

def head(lang,route,svg):
    ar=lang=='ar';t=lambda a,b:b if ar else a
    docs=''.join(f'<img alt="" width="392" height="554" fetchpriority="high" src="{thumbnail(k,lang)}" loading="eager">' for k in ['evaluate','service','policy'])
    return f'''<div class="sx sx-desk" id="sx-templates">
    <div class="sx-brow"><div class="w-max">{cx.rownav(lang,"templates",route,svg)}
      <div class="sx-filehero">
       <div><p class="sx-eyebrow">{t("Policy · Contracts · Supply","السياسة · العقود · الإمداد")}</p>
       <h1>{t("Procurement templates","نماذج المشتريات")}</h1>
       <p>{t("Start with the policy and 29 decision forms, or search 121 Word and Excel files for a tender, an analysis or a workshop.",
        "ابدأ بالسياسة و29 نموذج قرار، أو ابحث في 121 ملف وورد وإكسل لإعداد منافسة أو إجراء تحليل أو تنظيم ورشة.")}</p>
       <div class="sx-start">{cx.bundle(lang,svg,short=True)}<a class="sx-text" href="#find-file">{t("Find a file","ابحث عن ملف")}{svg("down",17)}</a></div>
       <small>{t("This kit contains 30 Word files and a casebook in English. Switch language for Arabic.","تضم الحزمة 30 ملف وورد ودليلًا تطبيقيًا بالعربية. بدّل اللغة للنسخة الإنجليزية.")}</small></div>
       <a class="sx-fan" aria-label="{t("Open the policy template","افتح قالب السياسة")}" href="#policy">{docs}</a>
      </div></div></div>
    <nav class="sx-direct w-max" aria-label="{t("Template collections","مجموعات النماذج")}">
    <a href="#policy">{svg("book",20)}{t("Policy","السياسة")}</a><a href="#record-need">{svg("fork",20)}{t("Stage forms","نماذج المراحل")}</a>
    <a href="#tender-pack">{svg("case",20)}{t("Tender pack","حزمة المنافسة")}</a>
    <a href="#issue-files">{svg("bid",20)}{t("RFQ, RFP & Excel","ملفات الطرح وإكسل")}</a>
    <a href="{route(lang,'workbooks')}">{svg("class",20)}{t("Training examples","تمارين تطبيقية")}</a>
    <a href="{route(lang,'playbooks')}">{svg("case",20)}{t("Industry worksheets","أوراق القطاعات")}</a></nav>
    {chooser(lang,route,svg)}
    {dialogs(lang,svg)}
    <div class="w-max sx-issue" id="issue-files"><p class="sx-caption">{t("Separate bilingual download","مجموعة مستقلة باللغتين")}</p>
    <h2>{t("Sourcing documents and spreadsheets","مستندات الطرح وجداول إكسل")}</h2>
    <p>{t("Use these nine sets to request prices, compare offers, monitor performance or define a role. Check the specifications and approval limits before issue.",
     "استخدم المجموعات التسع لطلب الأسعار أو مقارنة العروض أو متابعة الأداء أو تحديد مهام وظيفة. راجع المواصفات والصلاحيات قبل الإصدار.")}</p></div></div>'''

def integrate(text,lang,route,svg,assets):
    ar=lang=='ar';t=lambda a,b:b if ar else a
    start=text.index('<nav class="sf-methods"')
    end=text.index('<div class="wrap kit-shell">',start)
    text=text[:start]+head(lang,route,svg)+text[end:]
    # Replace the obsolete masthead's image hints with the actual document cover.
    text=re.sub(r'<link [^>]*href="/assets/vessel-(?:sm|detail)\.webp"[^>]*>','',text)
    text=text.replace('</head>',f'<link rel="preload" as="image" type="image/webp" href="{thumbnail("policy",lang)}"></head>',1)
    # Keep the original file collection, previews and links. Distinguish it from the policy kit.
    text=text.replace('Download all 18 files','Download these 18 files').replace('نزّل الملفات الـ١٨','نزّل هذه الملفات الـ١٨')
    old=re.search(r'<meta name="description" content="([^"]*)"',text)
    description=t('Download a procurement policy, 29 decision forms and a worked tender pack. Preview supplier instructions, contract terms and an Excel bid comparison.',
            'نزّل سياسة مشتريات و29 نموذج قرار وحزمة منافسة تطبيقية. عاين تعليمات المورد ومواصفات الخدمة ومسودة العقد ومصنف إكسل لتقييم العروض.')
    if old:text=text.replace(old[1],e(description))
    target='https://ss-sphere.com'+route(lang,'templates')
    def add_list(match):
        data=json.loads(match[1])
        for page in data.get('@graph',[]):
            if page.get('@type')!='CollectionPage' or page.get('url')!=target:continue
            page['description']=description
            page['author']={'@id':'https://ss-sphere.com/#person'}
            page['mainEntity']={'@type':'ItemList','numberOfItems':len(EXTRA),'itemListElement':[
                {'@type':'ListItem','name':title(k,ar),'position':i,'url':target+'#'+ident(k)} for i,k in enumerate(EXTRA,1)]}
            listing=page['mainEntity']
            for k in tender.KEYS:
                listing['numberOfItems']+=1
                listing['itemListElement'].append({'@type':'ListItem','name':tender.NAMES[k][ar],'position':listing['numberOfItems'],'url':target+'#tender-'+k})
            for anchor,name in ([(k,t(en,ab)) for k,en,ab,_ in ISSUE_FILES]+catalogue.listings(lang)):
                listing['numberOfItems']+=1
                listing['itemListElement'].append({'@type':'ListItem','name':name,'position':listing['numberOfItems'],'url':target+'#'+anchor})
            assert listing['numberOfItems']==96
        return '<script type="application/ld+json">'+json.dumps(data,separators=(',',':'),ensure_ascii=False)+'</script>'
    text=re.sub(r'<script type="application/ld\+json">(.*?)</script>',add_list,text,flags=re.S)
    return text.replace('</head>',assets['continuum.css']+assets['templates_desk.css']+'</head>',1).replace('</body>',assets['templates_desk.js']+'</body>',1)
