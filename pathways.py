"""Make differences between related tools visible before anyone enters figures."""
from pathlib import Path
from html import escape, unescape
import json, re, shutil
from surface import icon

HERE=Path(__file__).parent
BASE='https://ss-sphere.com'
FAMILIES=(
 ('Compare methods','طرق المقارنة',(
  ('decision','Compare two offers','مقارنة عرضين','Undiscounted cost, quality and supply risk. Download a Word memo.','التكلفة دون خصم التدفقات النقدية والجودة ومخاطر التوريد، مع مذكرة وورد.'),
  ('lab','Life-cycle cost & scoring','تكلفة دورة الحياة والتقييم','Discount future costs for two or three offers. Test price, quality and service weights.','احسب القيمة الحالية لتكاليف عرضين أو ثلاثة واختبر أوزان السعر والجودة والخدمة.'),
  ('lines','Compare multiple items','مقارنة بنود متعددة','Assign each item to one supplier. Compare plans including one-time fees.','اختر مورّدًا واحدًا لكل بند وقارن الخطط بعد إضافة الرسوم التي تُدفع مرة واحدة.'),
  ('allocation','Split an award','تجزئة الترسية','Allocate one order across two to four suppliers. Check delivery, capacity and minimum orders.','وزّع طلبًا واحدًا على مورّدين إلى أربعة وراجع التسليم والطاقة والحد الأدنى للطلب.'),
 )),
 ('Calculation options','خيارات الحساب',(
  ('calculators','15 quick calculations','١٥ حاسبة سريعة','Work through one formula or take the worksheets offline. ROI uses the initial investment.','طبّق معادلة أو حمّل الحاسبات للعمل دون اتصال. يُحسب العائد على الاستثمار الأولي.'),
  ('workbench','16 calculation models','١٦ نموذجًا للحساب','Export results in Excel or CSV. ROI uses the full cost of the period.','صدّر النتائج بصيغة إكسل أو CSV. يُحسب العائد على التكلفة الكلية للفترة.'),
  ('savings','Reconcile savings','مطابقة الوفورات','Explain the gap between the forecast and actual invoices for one item.','فسّر الفرق بين التقدير وقيمة الفواتير الفعلية لصنف واحد.'),
  ('spend','Analyze spend','تحليل الإنفاق','Reconcile rows, contract coverage and supplier groups for one period.','طابق الصفوف وتغطية العقود ومجموعات المورّدين لفترة واحدة.'),
  ('desk','Indicators and concentration','المؤشرات وتركّز الإنفاق','Check a KPI or measure how much spend depends on your largest suppliers.','راجع مؤشر أداء أو قِس مدى اعتماد الإنفاق على أكبر المورّدين.'),
 )),
 ('Document options','خيارات المستندات',(
  ('brief','Plan a purchase','خطّط للشراء','Check the need and market, then draft a sourcing brief in Word.','راجع الاحتياج والسوق ثم أعدّ موجز التوريد في وورد.'),
  ('templates','Everyday templates','النماذج الأساسية','Nine template sets in English and Arabic, including Word forms, Excel tools and job descriptions.','تسع مجموعات بالعربية والإنجليزية، تشمل نماذج وورد وأدوات إكسل وأوصافًا وظيفية.'),
  ('workbooks','Blank files and examples','نماذج فارغة وأمثلة مكتملة','Choose from 25 documents. Compare a blank copy with a completed example.','اختر من ٢٥ مستندًا وقارن النسخة الفارغة بمثال مكتمل.'),
  ('playbooks','Industry playbooks','أدلّة القطاعات','Adapt 24 editable Word worksheets with examples across 14 industries.','خصّص ٢٤ ورقة عمل من وورد بأمثلة من ١٤ قطاعًا.'),
 )),
 ('Team tools','أدوات الفريق',(
  ('assessment','Assess maturity','قيّم النضج','Check twelve practices against recent evidence and identify gaps.','راجع ١٢ ممارسة استنادًا إلى أدلة حديثة وحدّد الفجوات.'),
  ('roadmap','Plan 90 days','خطّط لتسعين يومًا','Document your baseline and choose the next improvements.','وثّق وضعك الحالي واختر التحسينات التالية.'),
  ('staffing','Estimate staffing','قدّر حجم الفريق','Translate workload, demand and time into staffing needs.','حوّل حجم العمل والطلب والوقت إلى احتياجات وظيفية.'),
  ('careers','Explore roles and pay','استكشف الوظائف والرواتب','Compare roles, practise interview questions and review Saudi salary references.','قارن الأدوار وتدرّب على أسئلة المقابلات وراجع مراجع الرواتب في السعودية.'),
 )),
 ('AI and review','الذكاء الاصطناعي والمراجعة',(
  ('ai','Write a prompt','صِغ طلبًا','Set the task and evidence for an approved AI tool. Review the result yourself.','حدّد المهمة والأدلة لأداة ذكاء اصطناعي معتمدة وراجع النتيجة بنفسك.'),
  ('practice','Practise with a case','تدرّب على حالة','Follow one fictional purchase through several applications.','تتبّع عملية شراء افتراضية في عدة تطبيقات.'),
  ('wording','Compare bilingual clauses','قارن بندًا باللغتين','Find words and figures to check in the Arabic and English versions.','حدّد العبارات والأرقام التي تحتاج إلى مراجعة في النسختين العربية والإنجليزية.'),
  ('verify','Check a quote summary','راجع ملخّص العروض','Compare a structured draft against independently entered records.','قارن المسودة المنظّمة بسجلّ مستقلّ للعروض.'),
 )),
 ('Payment controls','ضوابط السداد',(
  ('invoice','Match an invoice','طابق فاتورة','Compare one order line, the accepted quantity and the invoice.','طابق بندًا من أمر الشراء مع الكمية المقبولة والفاتورة.'),
  ('audit','Investigate a payment','راجع دفعة مالية','Trace a possible duplicate and record the audit evidence.','تتبّع احتمال تكرار السداد ووثّق أدلة التدقيق.'),
 )),
)
STUDIO={'savings','wording','lines','invoice','spend','verify','brief','allocation','desk','ai','practice','roadmap','audit'}
HANDOFF={
    'allocation':('How much is a second source worth?', 'كم تستحق الاستعانة بمورّد ثانٍ؟',
                  'Check the cost of your split against the disruption it could prevent.', 'قارن التكلفة الإضافية للتجزئة بالخسائر التي قد تتفاداها.',
                  'workbench/#tools-risk','Estimate disruption risk','قدّر مخاطر التعطّل','consulting'),
    'workbench':('Need a decision memo?', 'تحتاج إلى مذكرة قرار؟',
                  'Compare two offers, document your assumptions and keep an editable record.', 'قارن عرضين ووثّق افتراضاتك واحتفظ بنسخة قابلة للتعديل.',
                  'decision/','Compare two offers','قارن عرضين','consulting'),
    'workbooks':('Ready to review the award?', 'هل أنت جاهز لمراجعة الترسية؟',
                  'Check cost, eligibility and weighted scores before writing the recommendation.', 'تحقّق من التكلفة والأهلية والدرجات المرجّحة قبل إعداد التوصية.',
                  'decision/','Check the offers','راجع العروض','consulting'),
    'ai':('How will you check the answer?', 'كيف ستتحقّق من الإجابة؟',
           'Try two versions of a delivery clause and identify what the supplier actually promised.', 'قارن صيغتين لبند تسليم وحدّد ما التزم به المورّد فعلًا.',
           'practice/#clauses','Compare clauses','قارن البنود','training'),
    'audit':('What evidence is missing?', 'ما الأدلة الناقصة؟',
              'Record the issue, who will verify it and the date for review.', 'سجّل الملاحظة ومن سيتحقّق منها وموعد المراجعة.',
              'workbooks/#risk-register','Open the risk register','افتح سجل المخاطر','consulting'),
    'roadmap':('Can the team deliver the plan?', 'هل يستطيع الفريق تنفيذ الخطة؟',
                'Test the workload against available hours before committing to dates.', 'قارن حجم العمل بالساعات المتاحة قبل الالتزام بالمواعيد.',
                'staffing/','Estimate staffing','قدّر حجم الفريق','training')
}


def once(s,rx,new,required=True):
    s,count=re.subn(rx,lambda m:new,s,flags=re.S)
    if count>1 or (required and count!=1):
        raise ValueError('Check pathway markup '+rx[:50]+' ('+str(count)+')')
    return s


def breadcrumb(s,route,prefix,name):
    """Keep a single, visible hierarchy in the navigation and WebPage graph."""
    ar=prefix=='/ar/'
    steps=[('الرئيسية' if ar else 'Home',prefix),('أدوات المشتريات' if ar else 'Procurement toolkit',prefix+'toolkit/')]
    if route!='toolkit':steps.append((name,prefix+route+'/'))
    dest=BASE+steps[-1][1]
    trail={'@type':'BreadcrumbList','@id':dest+'#breadcrumb','itemListElement':[
        {'@type':'ListItem','position':i,'name':text,'item':BASE+link} for i,(text,link) in enumerate(steps,1)]}
    def update(m):
        data=json.loads(m[2])
        nodes=data.get('@graph',[data])
        nodes=[n for n in nodes if n.get('@type')!='BreadcrumbList']
        ctx=data.get('@context','https://schema.org')
        for obj in nodes:
            obj.pop('@context',None)
            if obj.get('url')==dest:
                obj['breadcrumb']={'@id':trail['@id']}
        nodes.append(trail)
        return m[1]+json.dumps({'@context':ctx,'@graph':nodes},ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')+m[3]
    s,count=re.subn(r'(<script type="application/ld\+json">)(.*?)(</script>)',update,s,flags=re.S)
    if count!=1:raise ValueError('Missing or repeated structured data on '+route)
    return s


def switch(s,route,prefix,family):
    ar=prefix=='/ar/'
    t=lambda e,a:a if ar else e
    en,arabic,options=family
    choices=''
    for path,left,right,detail,detail_ar in options:
        label=escape(t(left,right))
        interior=f'<strong>{label}</strong><span>{escape(t(detail,detail_ar))}</span>'
        if path==route:
            choices+=f'<div aria-current="page">{interior}<b>{t("Current tool","الأداة الحالية")}</b></div>'
        else:
            choices+=f'<a href="{prefix}{path}/">{interior}{icon("next",18)}</a>'
    chooser=f'''<nav class="sf-methods" aria-label="{t("Choose a related tool","اختر أداة ذات صلة")}"><div>
    <div class="sp-breadcrumb"><a href="{prefix}" aria-label="{t("Home","الرئيسية")}">{icon("home",20)}</a><span aria-hidden="true">/</span><a href="{prefix}toolkit/">{t("Toolkit","الأدوات")}</a></div>
    <details><summary>{t(en,arabic)}</summary><div class="sf-alternatives">{choices}</div></details>
    </div></nav>'''
    s=once(s,r'<nav class="toolnav".*?</nav>', '',route in ('lab','templates','careers','staffing','assessment'))
    if route in STUDIO:
        s=once(s,r'<div class="sp-breadcrumb">.*?</div>','')
    if route=='calculators':
        s=once(s,r'<a href="'+prefix+r'toolkit/">[^<]*</a>(?=<h1>)','')
    if route in ('decision','workbench','workbooks'):
        s=once(s,r'<div class="v3-kicker">[^<]*</div>(?=<h1>)','')
    # Explain the calculation basis directly beside its true H1.
    if route=='decision':
        s=once(s,r'<h1>[^<]+</h1><p>[^<]*</p>', '<h1>'+t('Compare two offers','قارن عرضين')+'</h1><p>'+
          t('Compare total costs without discounting. Add weighted scores and download an editable Word memo.','قارن التكلفة الإجمالية دون خصم التدفقات النقدية. أضف درجات مرجّحة وحمّل مذكرة وورد قابلة للتعديل.')+'</p>')
    elif route=='lab':
        s=once(s,r'<h1>[^<]+</h1>\s*<p class="lead">[^<]*</p>', '<h1>'+t('Life-cycle cost and bid scoring','تكلفة دورة الحياة وتقييم العروض')+'</h1><p class="lead">'+
          t('Compare two or three suppliers. Discount future costs, then test whether quality and service change the result.','قارن بين مورّدين أو ثلاثة. احسب القيمة الحالية للتكاليف المستقبلية ثم اختبر أثر الجودة والخدمة في النتيجة.')+'</p>')
    elif route=='workbooks':
        s=once(s,r'<h1>[^<]+</h1>', '<h1>'+t('Templates with worked examples','نماذج مع أمثلة مكتملة')+'</h1>')
    # Keep a route to the blank workbook when the live tool replaces its
    # startup panel. The preview lets readers pick English or Arabic.
    if route in ('decision','workbench'):
        if route=='decision':
            host,key='decision','bid'
            link=t('Preview the Excel bid comparison template',
                   'عاين نموذج مقارنة عروض الأسعار في إكسل')
        else:
            host,key='tools','savings'
            link=t('Preview the Excel savings template',
                   'عاين نموذج تحليل الوفورات والتكلفة في إكسل')
        marker=f'</p></div><div id="{host}">'
        path=prefix+'templates/#'+key
        s=once(s,re.escape(marker),
               f'</p><p><a class="textlink" href="{path}">{link}</a>'+marker)
    if route in HANDOFF:
        en,ara,le,la,url,ce,ca,topic=HANDOFF[route]
        prompt=t('Discuss a workshop','ناقش ورشة عمل') if topic=='training' else t('Discuss a decision','ناقش قرارًا')
        next_step=f'''<section class="sf-next-task" aria-labelledby="sf-reason">
        <div><h2 id="sf-reason">{escape(t(en,ara))}</h2><p>{escape(t(le,la))}</p>
        <a href="{prefix}{url}">{t(ce,ca)} {icon("next",18)}</a></div>
        <div><a href="{prefix}contact/?topic={topic}">{prompt} {icon("next",18)}</a>
        <p>{t("The link opens a blank message. Your entries stay on this page.","يفتح الرابط رسالة فارغة. تبقى مدخلاتك في هذه الصفحة.")}</p></div></section>'''
        if '<section class="sp-tail">' in s:
            s=s.replace('<section class="sp-tail">',next_step+'<section class="sp-tail">',1)
        else:s=s.replace('</main>',next_step+'</main>',1)
    main=re.search(r'<main id="main"[^>]*>',s)[0]
    s=s.replace(main,main+chooser,1)
    s=s.replace('</head>','<link rel="stylesheet" href="/assets/pathways.css"></head>',1)
    return s


def apply(root):
    from features import term_tasks
    term_tasks.apply(root)
    shutil.copyfile(HERE/'features/pathways.css',root/'assets/pathways.css')
    by_page={item[0]:family for family in FAMILIES for item in family[2]}
    for prefix in ['/','/ar/']:
        for route in (*by_page,'toolkit'):
            f=root/prefix[1:]/route/'index.html'
            s=f.read_text(encoding='utf8')
            if route!='toolkit':
                s=switch(s,route,prefix,by_page[route])
            heading=re.search(r'<h1[^>]*>(.*?)</h1>',s,re.S)[1]
            s=breadcrumb(s,route,prefix,unescape(re.sub('<[^>]+>','',heading)).strip())
            f.write_text(s,encoding='utf8',newline='\n')
