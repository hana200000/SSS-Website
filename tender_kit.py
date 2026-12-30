"""A private-sector tender example. Only the explicitly enumerated files enter each package."""
from pathlib import Path
from html import escape as e
from hashlib import sha256
import json
from procurement_kit import zipped
ROOT=Path(__file__).resolve().parent
SOURCES=ROOT/'issue-files'
PACKS={}
INVITE=('i3','s3','p3','c3')
INTERNAL=('b0','e3')
KINDS={'supplier':INVITE,'buyer':INTERNAL}
KEYS=INVITE+INTERNAL
LABEL=('Three-site maintenance tender','منافسة صيانة ثلاثة مواقع')
NAMES={
 'i3':('Tender instructions and return','تعليمات المنافسة والرد الفني'),
 's3':('Scope, service levels and acceptance','نطاق الخدمة ومؤشراتها والقبول'),
 'p3':('Supplier price schedule','جدول أسعار المورد'),
 'c3':('Draft service contract','مسودة عقد الخدمة'),
 'b0':('Buyer’s release checklist','قائمة التحقق قبل الطرح'),
 'e3':('Two-bid evaluation in Excel','تقييم عرضين في إكسل')}
LINES={
 'i3':('Specify the deadline, separate files and tie rule. Collect five mandatory responses and signed declarations.','حدّد المهلة وفصل الملفات وقاعدة التعادل. اجمع الردود على خمسة شروط إلزامية والإقرارات الموقّعة.'),
 's3':('Define both emergency clocks. Record gate entry, witnessed restart, defects and retests.','حدّد مهلتَي الطوارئ وسجّل وقت الوصول واختبار إعادة التشغيل بحضور الشاهد والعيوب وإعادة الاختبار.'),
 'p3':('Price twelve visits and six calls. Count travel once. Show parts and tax separately.','سعّر 12 زيارة وستة بلاغات. احتسب التنقل مرة واحدة وافصل القطع والضريبة.'),
 'c3':('Reconcile the two languages on response times, price reviews and option notices. Complete the risk schedules.','طابق نصَّي العقد في مهل الاستجابة ومراجعة الأسعار وإشعارات التمديد واستكمل ملاحق المخاطر.'),
 'b0':('Test every document before issue. Log changes and receipts. Page 3 contains the sample prices for E3.','اختبر المستندات قبل الطرح وسجّل التعديلات والإيصالات. في الصفحة 3 أسعار التطبيق على E3.'),
 'e3':('Preview the worked example. The download starts blank and holds the ranking until evidence and prices reconcile.','عاين المثال المحلول. يبدأ الملف المنزّل فارغًا، ويُعلَّق الترتيب إلى أن تكتمل الأدلة وتتطابق الأسعار.')}
STEMS={'i3':'Instructions-and-technical-return','s3':'Service-specification','p3':'Pricing-return','c3':'Draft-service-agreement','b0':'Internal-release-check','e3':'Bid-evaluation'}
TERMS={'i3':'ITT RFP invitation RFQ response نزاهة شروط طرح إقرار تقديم',
 's3':'SLA KPI SOW inspection 120 480 statement of work نطاق الاستلام اختبار مستوى الخدمة',
 'p3':'rates BOQ travel tax parts price أسعار تسعير قطع ضريبة تنقل',
 'c3':'terms liability renewal agreement clauses indexation notices اتفاقية مسؤولية تجديد تأمين نزاع',
 'b0':'QA permissions change questions addendum توثيق إيضاح استلام تمرين',
 'e3':'bid comparison cost scoring supplier evaluation calculator worksheet xlsx أسعار مقارنة عروض إكسل حساسية تكلفة'}
PAGES={'i3':4,'s3':3,'p3':2,'c3':5,'b0':3,'e3':3}
DIRECTIONS={'scope':'s3','route':'b0','qualify':'i3','pack':None,'tender':'b0','evaluate':'e3','award':'e3','contract':'c3','mobilise':'s3','order':'p3','receive':'s3','pay':'c3','performance':'s3','change':'c3','exit':'c3','service':'s3','integrity':'i3','quality':'s3'}
def ending(k):return 'xlsx' if k=='e3' else 'docx'
def filename(k,lang):return f'{k.upper()}-{STEMS[k]}-{lang}.{ending(k)}'
def raw(k,lang):return f'{k}-{lang}.{ending(k)}'
def groupname(g,lang):return f'P17-{g}-{lang}.zip'
def folder(g,lang):return {filename(k,lang):(SOURCES/raw(k,lang)).read_bytes() for k in KINDS[g]}
def install(stage):
    out=stage/'assets'/'tenders'
    out.mkdir(parents=True,exist_ok=True)
    read=lambda n:json.loads((SOURCES/(n+'.json')).read_text('utf8'))
    check={**read('docs'),**read('books')}
    assert set(check)=={raw(k,l) for k in KEYS for l in ('en','ar')}
    for lang in ('en','ar'):
        for key in KEYS:
            name=raw(key,lang)
            body=(SOURCES/name).read_bytes()
            assert check[name]['sha256']==sha256(body).hexdigest(),name
            if key!='e3':assert check[name]['pages']==PAGES[key]
            (out/name).write_bytes(body)
        for g in KINDS:
            name=groupname(g,lang)
            archive=zipped(folder(g,lang))
            (out/name).write_bytes(archive)
            PACKS[g,lang]=len(archive)

def search(k,ar):return ' '.join(('P17 tender pump service maintenance competition مناقصة منافسة مضخات صيانة',k,TERMS[k],*NAMES[k],LINES[k][ar]))
def index(rows,ar):
    url=('/ar/' if ar else '/')+'templates/#tender-'
    rows.append([url+'pack',('Tender pack','حزمة المنافسة')[ar],LABEL[ar],'P17 RFQ ITT RFP bid supplier submission rates contract كراسة طرح صيانة إكسل','template'])
    for k in KEYS:rows.append([url+k,LABEL[ar],k.upper()+' · '+NAMES[k][ar],search(k,ar),'template'])

def entry(k,lang,route,svg,local=False):
    if k not in DIRECTIONS:return ''
    ar=lang=='ar'
    key=DIRECTIONS[k]
    name=LABEL[ar] if not key else NAMES[key][ar]
    target=('' if local else route(lang,'templates'))+'#tender-'+(key or 'pack')
    attrs='' if local else ' target="_blank" rel="noopener"'
    kind='sx-p17-link sx-other' if not local else 'sx-p17-link'
    return f'<a href="{target}" class="{kind}"{attrs}><bdi>{(key or "P17").upper()}</bdi> {e(name)}{svg("arrow",15)}</a>'

def options(ar):
    return ''.join(f'<a class="sx-opt" data-kind="tender" data-words="{e(search(k,ar))}" href="#tender-{k}"><bdi>{k.upper()}</bdi><span>{e(NAMES[k][ar])}</span></a>' for k in KEYS)

def page(lang,route,svg,image):
    import continuum as cx
    ar=lang=='ar';t=lambda en,ab:ab if ar else en
    def group(g,title,copy):
        name=groupname(g,lang)
        label=t('Supplier pack','حزمة المورد') if g=='supplier' else t('Buyer pack','حزمة المشتري')
        lines=''
        for k in KINDS[g]:
            pages=' '.join(image(k,lang,i) for i in range(1,PAGES[k]+1))
            desc=NAMES[k][ar]
            btn=t('See example','عاين المثال') if k=='e3' else t('Preview','معاينة')
            preview=t('Worked example · Excel','مثال محلول في إكسل') if k=='e3' else desc
            action=t('Blank Excel workbook','مصنف إكسل فارغ') if k=='e3' else t('Editable Word file','ملف وورد قابل للتعديل')
            lines+=f'''<section class="p17-doc" id="tender-{k}" data-file="{k}" aria-labelledby="p17-{k}">
              <div><h4 tabindex="-1" id="p17-{k}"><bdi>{k.upper()}</bdi> {e(desc)}</h4><p>{e(LINES[k][ar])}</p></div>
              <div class="p17-actions"><button class="sx-js" type="button" data-pages="{pages}" data-title="{e(preview)}" aria-haspopup="dialog" aria-label="{btn} · {e(desc)}">{svg('zoom',16)}{btn} <bdi>({PAGES[k]})</bdi></button>
              <a href="/assets/tenders/{raw(k,lang)}" download="{filename(k,lang)}" class="sx-get">{svg('download',16)}<bdi>{ending(k).upper()}</bdi><span class="sx-reader"> {action} · {e(desc)}</span></a></div></section>'''
        return f'''<div class="p17-side p17-{g}" id="tender-{g}">
          <div class="p17-head"><div><h3 tabindex="-1">{e(title)}</h3><p>{e(copy)}</p></div>
          <a href="/assets/tenders/{name}" class="sx-get" download="{name}">{svg("download",18)}<span>{label}</span><small><bdi>ZIP</bdi> · {cx.size(PACKS[g,lang],ar)}</small></a></div>{lines}</div>'''
    caps=t('One private-sector example, two separate downloads. Use the supplier files to request an offer and keep the evaluation inside your team.','مثال واحد للقطاع الخاص بحزمتين منفصلتين. استخدم وثائق المورد لطلب العرض واحتفظ بملفات التقييم داخل فريقك.')
    return f'''<article class="sx-detail p17" id="tender-pack" data-code="P17">
      <div class="sx-about"><p class="sx-caption"><bdi>P17</bdi> · {t("Tender pack","حزمة المنافسة")}</p><h2 tabindex="-1">{LABEL[ar]}</h2><p>{caps}</p></div>
      <nav class="p17-jump" aria-label="{t('Tender files','وثائق المنافسة')}"><a href="#tender-supplier">{t("Supplier · 4 files","المورد · 4 ملفات")}{svg('down',15)}</a><a href="#tender-buyer">{t("Buyer · 2 files","المشتري · ملفّان")}{svg('down',15)}</a></nav>
      {group('supplier',t('For suppliers','للموردين'),t('Complete the event details and annexes. Obtain local legal and technical review before release.','استكمل بيانات المنافسة والملاحق واحصل على مراجعة قانونية وفنية محلية قبل الطرح.'))}
      {group('buyer',t('For the buyer only','للمشتري فقط'),t('Keep the test prices, budget and evaluation workbook out of the invitation.','لا تُدرج أسعار التمرين أو الميزانية أو مصنف التقييم في الدعوة.'))}
      <div class="sx-steps"><a href="{route(lang,cx.JOURNEY)}#pack">{svg('fork',19)}{t('Check the release procedure','راجع إجراءات الطرح')}</a>
      <a href="{route(lang,'procurement-decisions')}#offers">{svg('bid',19)}{t('Test the six-call basket','اختبر سلة البلاغات الستة')}</a></div>
      <p class="p17-law">{t("For Saudi government tenders, check the applicable","للمنافسات الحكومية السعودية راجع")} <a href="https://www.mof.gov.sa/ar/new-tenders-procurement-low/forms">{t("Ministry of Finance forms","نماذج وزارة المالية المعتمدة")}</a>{t(" and your entity’s requirements."," ومتطلبات جهتك.")}</p>
      <a class="sx-cue" href="#record-pack">{svg("arrow",17)}{t("Open the document register","افتح سجل وثائق الطرح")}</a></article>'''
