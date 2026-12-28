"""Bilingual sourcing workflows. Every URL is built statically, every record stays on device."""
from html import escape as e
from pathlib import Path
from static_assets import fingerprint
import re
SRC=Path(__file__).resolve().parent/'features/intelligence'
HUB='sourcing-studio'
# title, short purpose, related destination, label, icon, query phrases
DATA={
'rfp':(('RFP builder & bid evaluation','إعداد طلب تقديم العروض وتقييمها'),
 ('Draft a request for proposals, check mandatory requirements and compare documented scores against agreed weights.','جهّز طلب تقديم العروض، وتحقق من الشروط الإلزامية، وقارن الدرجات الموثقة وفق الأوزان المتفق عليها.'),
 'playbooks/#play-rfp',('Editable RFP template','نموذج طلب تقديم عروض'),
 'M6 4h12v16H6zM9 9h6M9 13h2m2 2 2 2 4-5','RFP Rfx tender bid proposal evaluation طلب تقديم مقترحات كراسة شروط تأهيل'),
'negotiation':(('Negotiation brief','مذكرة التفاوض'),
 ('Set a target, test your alternative and see what a concession would cost before meeting a supplier.','حدّد هدفك واختبر البديل واحسب تكلفة التنازل قبل الاجتماع بالمورّد.'),
 'decision',('Compare supplier offers','قارن عروض الموردين'),
 'M3 7h16l-4-4m6 14H5l4 4M7 12h10','BATNA fallback negotiate concessions counteroffer تفاوض بديل تنازل'),
'spend-review':(('Spend analysis by category','تحليل الإنفاق حسب الفئة'),
 ('Group purchases, reconcile totals and investigate repeated charges or fragmented demand using a local CSV file.','صنّف المشتريات وطابق الإجماليات وراجع احتمال تكرار البنود أو تشتت الطلب من ملف CSV محلي.'),
 'dashboard',('Performance dashboard','لوحة الأداء'),
 'M4 19h16M6 15v-4m6 4V4m6 11V8','classification category spend consolidation CSV تحليل الإنفاق تصنيف تجميع'),
'supplier-check':(('Supplier data quality','جودة بيانات الموردين'),
 ('Find missing fields, repeated identifiers and similar supplier names. Keep the original rows for review.','اكتشف الحقول الناقصة والمعرّفات المكررة وتشابه أسماء الموردين مع الاحتفاظ بالصفوف الأصلية للمراجعة.'),
 'sourcing-studio/onboarding',('Review onboarding evidence','راجع مستندات التسجيل'),
 'M15 15l5 5M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0M7 10l2 2 4-4','duplicate supplier master quality vendors duplicate تكرار سجل الموردين بيانات مكررة'),
'onboarding':(('Supplier onboarding review','مراجعة تسجيل المورد'),
 ('Trace each onboarding requirement to its evidence, owner and exception status before recommending the next step.','اربط كل متطلب للتسجيل بدليله والمسؤول عنه وحالة الاستثناء قبل اقتراح الخطوة التالية.'),
 'sourcing-studio/supplier-check',('Check supplier records','افحص سجل الموردين'),
 'M8 3h8v4H8zM6 5H4v16h16V5h-2M8 14l3 3 5-6','supplier onboarding registration exceptions holds evidence اعتماد تسجيل تأهيل استثناءات'),
'renewals':(('Contract renewal calendar','تقويم تجديد العقود'),
 ('Turn a documented notice rule into a review date and a private calendar file. Check amendments before relying on a deadline.','استخرج موعد المراجعة من شرط الإشعار الموثق ونزّل ملف تقويم خاصًا. راجع الملاحق قبل اعتماد أي موعد.'),
 'renewal-memo',('Review the maintenance case','راجع حالة الصيانة'),
 'M4 6h16v14H4zM8 3v6m8-6v6M4 11h16M8 15h3','renewals extension notice period calendar موعد تقويم مهلة تمديد تجديد العقود')
}
PAGES={HUB:(('Sourcing studio','استوديو التوريد'),
 ('Prepare a bid, review your suppliers or plan a renewal. Try six procurement tools with worked examples in English and Arabic.','جهّز طلب العروض وراجع بيانات الموردين وخطّط للتجديد. جرّب ست أدوات بأمثلة تطبيقية بالعربية والإنجليزية.'))}
PAGES.update({HUB+'/'+k:v[:2] for k,v in DATA.items()})
def icon(slug):
    return f'<svg class="iq-icon" aria-hidden="true" width="25" height="25" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="{DATA[slug][4]}"/></svg>'
def aliases(k):
    return ('sourcing studio procurement tools استوديو التوريد أدوات المشتريات' if k==HUB else DATA[k.split('/')[-1]][5])
def assets(root):
    css=(SRC/'studio.css').read_bytes()
    # Shared forms, with one deferred script per task.
    link=fingerprint(root,'sourcing-studio',css,'css')
    js={slug:fingerprint(root,'studio-'+slug,(SRC/'continuation.js').read_bytes()+b'\n'+(SRC/(slug+'.js')).read_bytes(),'js') for slug in DATA}
    return {k:f'<link rel="stylesheet" href="{link}">'+('' if k==HUB else '<script defer src="'+js[k.split('/')[-1]]+'"></script>') for k in PAGES}
def render(k,ar,link,cta,hero,engraving):
    t=lambda a,b:(a,b)[ar]
    base=('/','/ar/')[ar]
    name=PAGES[HUB][0][ar]
    if k==HUB:
        lead=hero(t('Six tools · English & Arabic','ست أدوات · العربية والإنجليزية'),actions=cta('#tasks',t('Choose a task','اختر مهمتك'))+link('adviser',t('Find a decision guide','ابحث عن دليل قرار')),art=engraving(4))
        groups=[('01',('Prepare a competition','الإعداد للمنافسة'),('rfp','negotiation')),('02',('Explore your data','مراجعة البيانات'),('spend-review','supplier-check')),('03',('Manage the contract lifecycle','إدارة دورة العقد'),('onboarding','renewals'))]
        rows=''
        for n,group,items in groups:
            cards=''
            for slug in items:
                a,b=DATA[slug][:2]
                cards+=f'<a class="iq-card" href="{base}{HUB}/{slug}/">{icon(slug)}<div><h3>{e(a[ar])}</h3><p>{e(b[ar])}</p></div><span aria-hidden="true">{t("↗","↖")}</span></a>'
            rows+=f'<section class="iq-lane"><div><span class="ls-tag">{n}</span><h2>{group[ar]}</h2></div>{cards}</section>'
        privacy=t('Use the examples or anonymised records. Entries stay in this tab. Save your report before leaving or switching language.','استخدم الأمثلة أو بيانات منزوعة الهوية. تبقى المدخلات في علامة التبويب الحالية. احفظ تقريرك قبل المغادرة أو تغيير اللغة.')
        return lead+f'<div class="wrap iq-catalog" id="tasks"><p class="iq-intro">{privacy}</p>{rows}</div>'
    slug=k.split('/')[-1]
    titles,descs,related,labels,_,_=DATA[slug]
    n=list(DATA).index(slug)+1
    top=link(HUB,name)+' · '+t('Tool','أداة')+f' <bdi>0{n} / 06</bdi>'
    lead=f'<section class="iq-top"><div class="wrap"><p class="ls-eyebrow">{top}</p><h1>{e(titles[ar])}</h1><p>{e(descs[ar])}</p></div></section>'
    privacy=t('Use anonymised inputs. Work stays in this tab. Export before switching language or leaving.','استخدم بيانات منزوعة الهوية. تبقى المدخلات في هذه الصفحة. نزّل النتيجة قبل المغادرة أو تبديل اللغة.')
    aid=t('Enable JavaScript to use this tool. You can still open the related resources below.','فعّل جافاسكربت لاستخدام الأداة. تظل الموارد ذات الصلة متاحة أدناه.')
    return lead+f'''<div class="wrap iq-work"><p class="iq-local">{privacy}</p><div id="iq-tool"><noscript>{aid}</noscript></div>
    <div class="ls-act">{link(related,labels[ar])}{link(HUB,t("All six tools","الأدوات الست"))}</div></div>'''

def connect(before,path,pre,ar):
    # One route into the studio without another menu column.
    heading=('Sourcing studio','استوديو التوريد')[ar]
    tag=f'<a href="{pre}{HUB}/" class="">'+icon('rfp').replace('iq-icon','ux-i')+heading+'</a>'
    before,n=re.subn('(<a href="'+pre+'brief/"[^>]*>.*?</a>)',lambda m:m[1]+tag,before,count=1)
    assert n,(path,'brief')
    if path==pre:
        paths=[(HUB,icon('rfp')+heading),
            (HUB+'/rfp',('Build an RFP','أعدّ طلب عروض')[ar]),
            (HUB+'/renewals',('Review a renewal','راجع تجديد عقد')[ar]),
            ('adviser',('Find the right tool','اختر الأداة المناسبة')[ar])]
        rail='<nav class="ds-studio" aria-label="'+('Sourcing shortcuts','مهام التوريد')[ar]+'"><div class="wrap">'
        rail+=''.join(f'<a href="{pre}{slug}/">{label}</a>' for slug,label in paths)+'</div></nav>'
        point='</nav><div class="story8">'
        assert before.count(point)==1
        before=before.replace(point,'</nav>'+rail+'<div class="story8">')
        before=before.replace('<div class="ls-act"><a class="ls-btn" href="'+pre+'fieldnotes/">','<div class="ls-act"><a class="ls-btn" href="'+pre+HUB+'/">'+heading+'</a><a href="'+pre+'fieldnotes/">')
    # Send a recruiter directly to the existing role enquiry without showing search intent elsewhere.
    if path==pre+'portfolio/':
        label=('Discuss an executive mandate','مناقشة فرصة قيادية')[ar]
        subject=('Executive%20search%20%7C%20Procurement%20leadership','%D9%81%D8%B1%D8%B5%D8%A9%20%D9%82%D9%8A%D8%A7%D8%AF%D9%8A%D8%A9%20%D9%81%D9%8A%20%D8%A7%D9%84%D9%85%D8%B4%D8%AA%D8%B1%D9%8A%D8%A7%D8%AA')[ar]
        before=before.replace(f'href="{pre}about/#mandate" class="ls-link">{label}',f'href="mailto:abdulmajeed@ss-sphere.com?subject={subject}" class="ls-link">'+('Email about a leadership role' if not ar else 'راسلني بشأن فرصة قيادية'))
    targets={'dashboard':'spend-review','renewal-memo':'renewals','decision':'rfp','invoice':'supplier-check','advisory':'negotiation','spend':'spend-review','fieldnotes/renewal':'renewals','fieldnotes/supplier-risk':'onboarding','fieldnotes/savings':'spend-review','excellence':'','toolkit':'','workbooks':'','ai':''}
    here=path[len(pre):].strip('/')
    if here in targets:
        task=targets[here]
        label=DATA[task][0][ar] if task else heading
        href=pre+HUB+'/'+(task+'/' if task else '')
        before=before.replace('</main>',f'<div class="wrap"><p><a class="textlink" href="{href}">{label}</a></p></div></main>')
    return before
