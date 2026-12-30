"""Index the training files beside the decision forms, with one source for every worked case."""
from functools import lru_cache
from html import escape as e,unescape
from zipfile import ZipFile
import re
import desk_notes as notes
from legacy_inputs import workshop

WORKBOOKS={
    'analysis':(
        ('Procurement analysis workbook','مصنف تحليل المشتريات'),
        ('Compare six views of the same purchase. Try the Kraljic matrix, ABC and XYZ, ownership concentration, negotiation limits, indexation and supplier performance.',
         'حلّل عملية الشراء من ست زوايا. جرّب مصفوفة كرالجيك وتحليل ABC وXYZ وتركّز الملكية وحدود التفاوض وتعديل الأسعار وأداء المورّد.'),
        ('Two suppliers have different names but the same owner. How should that change your view of dependency?',
         'لمورّدين اسمان مختلفان ومالك واحد. كيف يغيّر ذلك تقديرك لمخاطر الاعتماد عليهما؟'),
        ('On the Concentration sheet, compare the supplier and owner results. Verify ownership first. A common owner can hide dependency even when spending appears diversified. Remove the sample inputs and keep one reporting period.',
         'في ورقة Concentration، قارن نتيجة المورّدين بنتيجة المُلّاك بعد التحقق من الملكية. تفرّق الإنفاق بين المورّدين قد يخفي الاعتماد على مالك واحد. احذف بيانات المثال واستخدم فترة واحدة.'),
        ('ABC XYZ Kraljic HHI indices negotiation spend inventory scorecard risk موردين مخزون مخاطر تفاوض إنفاق كراليجك كرالجيك مؤشرات أداء',
        'toolkit')),
    'handover':(
        ('Procurement handover and SLA tracker','سجل تسليم مراحل المشتريات ومتابعة المهل'),
        ('Set a review date, agree the working week and assign owners. Follow 17 stages from the first request to closure with a responsibility matrix and control checks.',
         'حدّد تاريخ المراجعة وأيام العمل والمسؤولين. تابع المراحل السبع عشرة من الطلب حتى الإقفال باستخدام مصفوفة المسؤوليات والضوابط.'),
        ('The internal deadline has passed and the decision reference is missing. Can the next owner proceed?',
         'انقضت مهلة المراجعة الداخلية ولا يوجد مرجع للقرار. هل ينتقل العمل إلى المسؤول التالي؟'),
        ('Escalate the delay and obtain a recorded decision. Keep the handover on hold until the required evidence is present. The internal target never overrides approval limits or supplier notice periods.',
         'صعّد التأخير واطلب قرارًا موثّقًا. علّق التسليم حتى تكتمل الأدلة المطلوبة. لا تُلغي المهلة الداخلية حدود الصلاحية أو مُهل إشعار المورّدين.'),
        ('SLA RACI workflow roles holiday weekend governance approval matrix timeline cycle time service level agreement مسؤوليات حوكمة ضوابط أدوار المدة الإجازات الصلاحيات مستوى الخدمة',
        'procurement-journey'))
}
GROUPS={
    'models':('Analysis & handover','التحليل والتسليم'),
    'exercises':('Blank file & example','نموذج ومثال مكتمل'),
    'workshops':('Industry workshops','ورش القطاعات')
}
def identifier(kind,key):
    return {'models':'book','exercises':'practice','workshops':'workshop'}[kind]+'-'+key
def index(rows,ar):
    # The full workbook and workshop pages are already in the global index.
    for k,(name,lead,_,_,(tags,*_)) in WORKBOOKS.items():
        rows.append([('/ar/' if ar else '/')+'templates/#book-'+k,GROUPS['models'][ar],name[ar],
                     ' '.join([name[not ar],lead[ar],tags,'Excel XLSX إكسل']),'template'])
def text(s):return unescape(re.sub(r'<[^>]*>','',s)).strip()
@lru_cache(maxsize=2)
def cases(lang):
    ar=lang=='ar'
    catalogs={}
    with ZipFile(notes.ROOT/'ss-pages.zip') as bundle:
        for section,css,kind,keys in [
          ('workbooks','v3-book','exercises',set(notes.QUICK)|set(notes.MODELS)),
          ('playbooks','pb13-entry','workshops',set(notes.PACKS))]:
            data=bundle.read(('ar/' if ar else '')+section+'/index.html').decode('utf8')
            entries=[]
            for markup in re.findall(r'<article\b[^>]*>.*?</article>',data,re.S):
                if f'class="{css}"' not in markup:continue
                key=re.search(r'\bid="([\w-]+)"',markup)[1].removeprefix('play-')
                hint=notes.pack(key,ar) if kind=='workshops' else notes.brief(key,ar)
                title,desc=map(text,re.search(r'<h2\b[^>]*>(.*?)</h2>\s*<p>(.*?)</p>',markup,re.S).groups())
                if key=='policy':
                    title=(('One-page policy outline','مخطط سياسة من صفحة واحدة') if kind=='exercises'
                           else ('Policy review workshop','ورشة مراجعة السياسة'))[ar]
                hrefs=re.findall(r'href="(/assets/(?:workbooks|playbooks)/[^"]+\.(?:docx|xlsx))"',markup)
                if kind=='workshops':
                    code=f'WS{hint["i"]:02}'
                    sector=text(re.search(r'</span>[^<]*?·\s*([^<]+)<span class="pb13-hidden">',markup)[1])
                    assert hrefs==[f'/assets/playbooks/{key}-{lang}.docx']
                else:
                    word=key in notes.QUICK
                    code=('Q' if word else 'XL')+str((notes.QUICK if word else notes.MODELS)[key]['i']).zfill(2)
                    sector=''
                    ext='docx' if word else 'xlsx'
                    assert hrefs==[f'/assets/workbooks/{key}-{lang}-{v}.{ext}' for v in ('blank','example')]
                entries.append((key,code,title,desc,hrefs,sector))
            assert set(x[0] for x in entries)==keys and len(entries)==len(keys)
            catalogs[kind]=entries
    return catalogs
# Present the evidence needed to answer the challenge without revealing the answer.
# Row numbers refer to the same original case table used to build each Word file.
FACTS={
    'annual-plan':(3,4),'business-case':(1,2),'category':(1,2),'change':(0,1,2),
    'commercial':(0,1,2),'contract':(1,3),'dashboard':(0,3),'diligence':(0,3),
    'market':(0,2),'negotiation':(0,1,3),'policy':(0,3),'pqq':(0,1),
    'procedure':(0,1),'raci':(0,2,3),'rfi':(1,3),'rfp':(3,4),'rfq':(0,),
    'risk':(0,1),'savings':(0,1),'scope':(0,3),'scorecard':(1,3,4),
    'stakeholders':(0,2),'strategy':(0,1),'technical':(2,3)
}
assert FACTS.keys()==notes.PACKS.keys()
def evidence(key,lang):
    case=workshop(key,lang)[3]
    values=[case[i][1] for i in FACTS[key]]
    if key=='savings':
        values.append(('Transition cost SAR 700 once. A rejected quote was SAR 53 per unit.',
                       'تُدفع تكلفة انتقال قدرها ٧٠٠ ريال مرة واحدة. سعر الوحدة في عرض مرفوض ٥٣ ريالًا.')[lang=='ar'])
    if key=='rfp':
        values.append(('The routing trial passed. Backup was only partially demonstrated.',
                       'نجحت تجربة المسارات ولم يُثبت المورّد سوى جزء من الخطة البديلة.')[lang=='ar'])
    return ' '.join(values)

def rows(lang):
    import operating,methods
    ar=lang=='ar'
    for i,(key,(title,lead,test,answer,(tags,page))) in enumerate(WORKBOOKS.items(),1):
        path=(methods.BOOKS if key=='analysis' else operating.BOOKS)[lang]
        yield dict(key=key,kind='models',code=f'WB{i}',name=title[ar],desc=lead[ar],hrefs=[path],
              label=('Six analyses','ستة تحليلات')[ar] if key=='analysis' else ('17 stages','17 مرحلة')[ar],
              tags=tags,gate=test[ar],answer=answer[ar],page=page,slug='',case='')
    for kind,group in cases(lang).items():
        translated={a[0]:a for a in cases('en' if ar else 'ar')[kind]}
        workshop=kind=='workshops'
        for key,code,title,desc,hrefs,sector in group:
            hints=notes.pack(key,ar) if workshop else notes.brief(key,ar)
            stage=hints['stage']
            other=translated[key]
            yield dict(key=key,kind=kind,code=code,name=title,desc=desc,hrefs=hrefs,
                label=sector if workshop else notes.STAGE[stage]['title'][ar],
                tags=' '.join([key,other[2],other[5],sector,notes.STAGE[stage]['title'][ar]]),
                stage=stage,gate=hints['gate'],answer=hints['answer'],case=hints.get('question',''),
                page='playbooks' if workshop else 'workbooks',slug=('#play-' if workshop else '#')+key)
def listings(lang):
    return [(identifier(z['kind'],z['key']),z['name']) for z in rows(lang)]
def render(lang,route,svg):
    ar=lang=='ar';t=lambda a,b:b if ar else a
    links=[];cards=[]
    for z in rows(lang):
        key,kind,title=z['key'],z['kind'],e(z['name'])
        code=z['code']
        files=z['hrefs']
        ext=files[0].split('.')[-1]
        word=ext=='docx'
        block=identifier(kind,key)
        if kind=='models':
            workbook='procurement-'+key+'-'+lang+'.xlsx'
            captions=[t('Download workbook','نزّل المصنف')]
            action=t('Explore the methods','استكشف طرق التحليل') if key=='analysis' else t('Open the journey','افتح الرحلة')
            label=GROUPS[kind][ar]
        elif kind=='exercises':
            captions=[t('Blank file','نموذج فارغ'),t('Worked example','مثال مكتمل')]
            action=t('Open the exercise','افتح التمرين')
            label=t('Exercise','تمرين')
        else:
            captions=[t('Workshop file','ملف الورشة')]
            action=t('Read the full case','اقرأ الحالة كاملة')
            label=t('Workshop','ورشة')
        suffix=t('Word','وورد') if word else t('Excel','إكسل')
        terms=e(' '.join((z['tags'],label)))
        detail=e(z['label']) if kind=='workshops' else label
        links.append(f'<a class="sx-opt" href="#{block}" data-kind="{kind}" data-words="{terms}"><bdi>{code}</bdi><span>{title}<small>{detail} · {suffix}</small></span></a>')
        downloads=[]
        assert len(captions)==len(files)
        for caption,uri in zip(captions,files):
            filename=workbook if kind=='models' else uri.split('/')[-1]
            if kind=='workshops':filename=notes.workshop_filename(key,lang)
            downloads.append(f'<a href="{uri}" download="{filename}" aria-label="{caption} {ext.upper()} · {title}">{caption} <bdi>{ext.upper()}</bdi></a>')
        case=''
        if kind=='workshops':
            case=f'<p>{e(evidence(key,lang))}</p><p class="sx-change">{e(z["case"])}</p>'
        if 'stage' in z:
            dest='policy' if key=='policy' else 'record-'+z['stage']
            prompt=t('Full policy','السياسة الكاملة') if key=='policy' else t('Stage form','نموذج المرحلة')
            form=f'<a href="#{dest}">{prompt}</a>'
            scenario=(t('Workshop · fictional case','الورشة · حالة افتراضية') if kind=='workshops' else
                      t('Open the worked example to check the figures','افتح المثال المكتمل للتحقق من البيانات'))
        else:
            form=''
            scenario=t('Excel · Replace the example inputs before use','إكسل · استبدل بيانات المثال قبل الاستخدام')
        cards.append(f'''<article id="{block}" class="sx-detail sx-resource">
 <div class="sx-about"><p class="sx-caption"><bdi>{code}</bdi> · {label} · {e(z["label"])}</p>
 <h2 tabindex="-1">{title}</h2><p>{e(z["desc"])}</p></div>
 <div class="sx-choice">{''.join(downloads)}</div>
 <div class="sx-check"><small>{scenario}</small>{case}<h3>{e(z["gate"])}</h3>
 <details><summary>{t("Check your reasoning","راجع منطق القرار")}</summary><p>{e(z["answer"])}</p></details></div>
 <div class="sx-links"><a href="{route(lang,z['page'])+z['slug']}">{action}</a>{form}</div>
 </article>''')
    assert len(cards)==51
    return ''.join(links),''.join(cards)
