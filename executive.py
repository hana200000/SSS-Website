"""Executive biography and downloadable CV. Keep professional history separate from current standing."""
from pathlib import Path
from urllib.parse import quote
from html import escape
from hashlib import sha256
import json,re
HERE=Path(__file__).resolve().parent
NAME=('Abdulmajeed Al Sheraim','عبدالمجيد آل شريم')
INBOX='abdulmajeed@ss-sphere.com'
NETWORK='https://www.linkedin.com/in/abdulmajeed-alsheraim/'
JOURNAL='https://www.linkedin.com/newsletters/saudi-procurement-brief-6996120341525749761'
AUTHOR='https://www.linkedin.com/posts/abdulmajeed-alsheraim_activity-7454818310371737600-5fMd'
WORLDCC='https://info.worldcc.com/iea-emea-region'
PLEDGE='https://www.youtube.com/watch?v=uutdfoeMrfc'
PROCURIST='https://www.theprocurist.co/p/ai-procurements-pricing-problem-why'
PANEL='https://www.spp.earth/event/spp-regulatory-policy-landscape-in-uae-and-ksa-its-impact-on-sustainability/'
HOME='https://ss-sphere.com'
CERTS=(
 ('FIDIC','FIDIC Certified Contract Manager','مدير عقود معتمد من فيديك','FIDIC Credentialing'),
 ('CCMAP','Contract & Commercial Management Advanced Practitioner','ممارس متقدم في إدارة العقود والشؤون التجارية','World Commerce & Contracting'),
 ('MCIPS','Professional membership in procurement and supply','العضوية المهنية في المشتريات والتوريد','Chartered Institute of Procurement & Supply'),
 ('CIPP','Certified International Procurement Professional','محترف دولي معتمد في المشتريات','Association of Certified Procurement & Operations Professionals'),
 ('CSCP','Certified Supply Chain Professional','محترف معتمد في سلاسل الإمداد','APICS'),
 ('PMP','Project Management Professional','محترف إدارة المشاريع','Project Management Institute'),
 ('P3O','Portfolio, Programme and Project Offices','مكاتب إدارة المحافظ والبرامج والمشاريع','AXELOS'),
 ('CBAP','Certified Business Analysis Professional','محترف معتمد في تحليل الأعمال','International Institute of Business Analysis'),
 ('CCMP','Certified Change Management Professional','محترف معتمد في إدارة التغيير','Association of Change Management Professionals'),
 ('ICBB','Lean Six Sigma Black Belt','الحزام الأسود في لين ستة سيغما','The Council for Six Sigma Certification'),
)
# Optional counts represent distinct people, not visits, registrations or workshop seats.
COMBINED='100+'
def pdfname(ar):
    return 'Abdulmajeed-Al-Sheraim-Executive-CV-'+('AR' if ar else 'EN')+'.pdf'
def letter(ar):
    return 'mailto:'+INBOX+'?subject='+quote(('Executive search | Procurement leadership','فرصة قيادية في المشتريات')[ar],safe='')
def icon(k):
    shapes={
    'download':'M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5',
    'mail':'M3 5h18v14H3z M3 6l9 7 9-7',
    'arrow':'M4 12h16m-7-7 7 7-7 7',
    'outside':'M10 5H5v14h14v-5M10 14 20 4m-7 0h7v7',
    'globe':'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M3 12h18M12 3c-5 4-5 14 0 18 5-4 5-14 0-18',
    'location':'M12 21s7-6 7-12a7 7 0 1 0-14 0c0 6 7 12 7 12M14.5 9a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0',
    'brief':'M3 7h18v13H3zM8 7V4h8v3M3 11q9 5 18 0M12 12v4',
    'finance':'M4 20h16M5 17v-4m6 4v-6m6 6V9M4 9l6-4 4 2 6-5m-4 0h4v4',
    'people':'M12 8a4 4 0 1 1-8 0 4 4 0 1 1 8 0M2 20v-1a6 5 0 0 1 12 0v1M16 5a3 3 0 0 1 0 6m0 3q6 0 6 6',
    'credential':'M19 9a7 7 0 1 1-14 0 7 7 0 1 1 14 0M9 9l2 2 4-4m-8 7-1 8 6-3 6 3-1-8',
    'award':'M7 3h10v5q0 6-5 7-5-1-5-7zM7 5H3q0 7 6 7m8-7h4q0 7-6 7m-3 3v6m-5 0h10',
    'book':'M12 6C9 4 6 4 2 4v14q6 0 10 2 4-2 10-2V4c-4 0-7 0-10 2v14',
    'data':'M4 5h16v14H4zM8 9h8v6H8zM9 2v3m6-3v3m-6 14v3m6-3v3M1 9h3m-3 6h3m16-6h3m-3 6h3',
    'speech':'M4 4h16v12H9l-5 5z M8 8h8m-8 4h5',
    'sector':'M2 21h20M5 18V9m5 9V9m4 9V9m5 9V9M2 7l10-5 10 5z',
    'clock':'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M12 6v6l4 2',
    'plus':'M4 12h16M12 4v16'}
    return f'<svg class="cv-icon i-{k}" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="{shapes[k]}"/></svg>'
def bdi(value):
    return '<bdi dir="ltr">'+escape(value)+'</bdi>'
def link(url,words,kind='',before='',after='',lang=''):
    tags=''
    if url.startswith('https://'):tags=' rel="external noreferrer"'
    if url.endswith('.pdf'):tags+=' download type="application/pdf"'
    if url.endswith('.txt'):tags+=' download type="text/plain"'
    if lang:tags+=' lang="'+lang+'" hreflang="'+lang+'"'
    if kind:tags+=' class="'+kind+'"'
    return '<a href="'+escape(url,quote=True)+'"'+tags+'>'+ (icon(before)if before else '')+'<span>'+words+'</span>'+(icon(after)if after else '')+'</a>'
def scope(ar):
    return '/ar/'if ar else'/'


def roles(ar):
    # Role dates refer to employment or practice, not the measurement periods for savings.
    t=lambda en,arabic:arabic if ar else en
    return (
        (t('Feb 2022 – present','فبراير 2022 حتى الآن'),t('Riyadh','الرياض'),
         t('Managing Director & Principal Consultant','المدير العام والمستشار الرئيسي'),
         t('Strategic Sourcing Sphere','Strategic Sourcing Sphere'),
         (t('I advise government bodies, state-owned companies and private businesses on procurement strategy, operating models and commercial decisions.',
            'أقدّم المشورة للجهات الحكومية والشركات المملوكة للدولة ومنشآت القطاع الخاص في استراتيجيات المشتريات ونماذج التشغيل والقرارات التجارية.'),
          t('My work ranges from setting purchasing authority and supplier criteria to renegotiating contract terms and reviewing performance after award.',
            'يشمل عملي تحديد صلاحيات الشراء ومعايير اختيار الموردين والتفاوض على شروط العقود ومراجعة الأداء بعد الترسية.'))),
        (t('Oct 2012 – Jan 2022','أكتوبر 2012 إلى يناير 2022'),t('Dhahran','الظهران'),
         t('Contract Lead','مسؤول أول عن العقود'),t('Saudi Aramco','أرامكو السعودية'),
         (t('I managed procurement and contract portfolios exceeding SAR 50 million, negotiated terms and assessed supplier risk.',
            'أدرت محافظ مشتريات وعقود تجاوزت قيمتها 50 مليون ريال، وتفاوضت على الشروط وقيّمت مخاطر الموردين.'),
          t('I worked with operating teams on contract delivery, supplier development and opportunities to localize supply.',
            'عملت مع فرق التشغيل على متابعة تنفيذ العقود وتطوير الموردين وتحديد فرص توطين سلاسل الإمداد.'))),
    )
def sectors(ar):
    t=lambda en,arabic:arabic if ar else en
    return (
     (t('Energy & drilling','الطاقة والحفر'),t('Rig logistics, supplier consolidation and contract restructuring.','لوجستيات منصات الحفر وترشيد قاعدة الموردين وإعادة هيكلة العقود.')),
     (t('Healthcare & pharmacy','الصحة والصيدلة'),t('Procurement roadmaps and purchasing structures for healthcare organizations.','إعداد خطط تطوير المشتريات وهياكل الشراء للمنشآت الصحية.')),
     (t('Transport & rail','النقل والسكك الحديدية'),t('Cost analysis and early identification of supplier risks.','تحليل التكلفة ورصد مخاطر الموردين مبكرًا.')),
     (t('Construction & real estate','الإنشاءات والعقار'),t('Contract governance, project buying and change control.','حوكمة العقود ومشتريات المشاريع وضبط أوامر التغيير.')),
     (t('Education','التعليم'),t('Connecting sourcing priorities to the value of education services.','ربط أولويات التوريد بالقيمة المتحققة من الخدمات التعليمية.')),
     (t('Technology & AI','التقنية والذكاء الاصطناعي'),t('Supplier diversification, software pricing and the cost of adoption.','تنويع الموردين وتسعير البرمجيات وتكلفة التبنّي.')),
     (t('Waste & environment','النفايات والبيئة'),t('Purchasing policies and sustainability criteria for sourcing decisions.','سياسات الشراء ومعايير الاستدامة في قرارات التوريد.')),
     (t('Public administration','الإدارة العامة'),t('Indirect spend policy, approval limits and accountability.','سياسات الإنفاق غير المباشر وحدود الصلاحيات والمساءلة.')),
    )
def commercial_cases(ar):
    # Keep the profile, interview prompts and both CV formats aligned.
    t=lambda en,arabic:arabic if ar else en
    return (
        (t('Negotiation','التفاوض'),t('Supplier terms','شروط التوريد'),
         t('I renegotiated supplier terms across advisory assignments.',
           'أعدت التفاوض على شروط التوريد في عدد من المشاريع الاستشارية.'),
         t('Which terms changed, and what would the same volumes have cost under the previous terms?',
           'ما الشروط التي تغيّرت؟ وكم كانت ستكلّف الكميات نفسها بالشروط السابقة؟')),
        (t('Drilling operations','عمليات الحفر'),t('Logistics contracts','عقود الخدمات اللوجستية'),
         t('I analyzed spend for a drilling operation, consolidated suppliers and restructured logistics contracts.',
           'حلّلت إنفاق إحدى عمليات الحفر، وقلّصت عدد المورّدين وأعدت هيكلة عقود الخدمات اللوجستية.'),
         t('How would you check that fewer suppliers could still meet delivery schedules?',
           'كيف تتحقق من قدرة عدد أقل من المورّدين على الالتزام بمواعيد التسليم؟')),
        (t('Cost avoidance','تجنّب التكاليف'),t('Before signing','قبل توقيع العقد'),
         t('I challenged proposed costs before committing to them. I distinguish avoided costs from reductions in actual spending.',
           'تفاوضت على التكاليف المقترحة قبل الالتزام بها. وأفصل بين التكاليف المتجنّبة وخفض الإنفاق الفعلي.'),
         t('Which proposal sets the baseline, and how would Finance classify the difference?',
           'ما العرض الذي اعتمدته أساسًا للمقارنة؟ وكيف يصنّف الفريق المالي الفرق؟')),
    )
def decisions(ar):
    t=lambda en,arabic:arabic if ar else en
    return (
      (t('Government','القطاع الحكومي'),t('Can we defend this award?','هل يمكننا تبرير الترسية؟'),
       t('I would trace a sample of awards from the approved need to the evaluation and signed terms. The first report would show where the record no longer explains the decision.',
         'أراجع عينة من المنافسات بدءًا من الاحتياج المعتمد، مرورًا بالتقييم، وصولًا إلى العقد الموقّع. ويوضّح تقريري الأول أين يغيب مبرّر القرار من الملف.')),
      (t('Private enterprise','القطاع الخاص'),t('Which savings reached the business?','أي الوفورات انعكس على نتائج الشركة؟'),
       t('I would sit with finance and operations, reconcile purchased volumes and invoices to the agreed baseline, and isolate changes caused by demand, quality or price.',
         'أطابق مع المالية والتشغيل الكميات المشتراة والفواتير مع خط الأساس المتفق عليه، وأفصل أثر تغيّر الطلب أو الجودة عن أثر السعر.')),
      (t('Nonprofits','القطاع غير الربحي'),t('What can we protect on a tighter budget?','كيف نحافظ على الخدمة بميزانية أقل؟'),
       t('I would ask the programme owner which service cannot stop, map its supplier dependencies and compare the cost of a backup with the effect of an interruption on beneficiaries.',
         'أحدّد مع مسؤول البرنامج الخدمة التي لا تحتمل التوقف، وأرسم سلسلة مورديها وأقارن تكلفة البديل بأثر انقطاع الخدمة على المستفيدين.')),
    )
def education(ar):
    return (('بكالوريوس اللغويات التطبيقية','جامعة الملك فيصل'),('شهادة مشارك في إدارة العقود','جامعة جورج واشنطن')) if ar else (
        ('BA in Applied Linguistics','King Faisal University'),('Contract Administration Associate','The George Washington University'))


def profile(ar,portrait,printer):
    t=lambda en,arabic:arabic if ar else en
    base=scope(ar)
    def local(slug,en,arabic,arrow=True):
        return link(base+slug,t(en,arabic),'cv-link','',('arrow' if arrow else ''))
    def external(url,en,arabic):
        return link(url,t(en,arabic),'cv-link','','outside')
    def label(key,words):
        return '<p class="cv-label">'+icon(key)+words+'</p>'
    def heading(code,key,over,title):
        return f'<div class="cv-heading">{label(key,over)}<h2 id="{code}-title">{title}</h2></div>'
    def button(href,text,symbol,style=''):
        return link(href,text,'cv-btn'+(' '+style if style else ''),symbol)
    def section(key,name=''):
        return f'<section class="cv-section {name}" id="{key}" tabindex="-1" aria-labelledby="{key}-title"><div class="cv-wrap">'
    def number(value,name,key):
        return '<li>'+icon(key)+'<div><strong>'+value+'</strong><span>'+name+'</span></div></li>'
    pdf='/assets/cv/'+pdfname(ar)
    download=button(pdf,t('Download CV · PDF','تنزيل السيرة · PDF'),'download','fill')
    contact=button(base+'contact/?topic=leadership',t('Discuss a role','مناقشة فرصة قيادية'),'mail')
    out=[]
    add=out.append
    add('<div class="cv"><section class="cv-mast" id="advisor" aria-labelledby="cv-name"><div class="cv-wrap cv-top"><div class="cv-intro">')
    add(label('brief',t('Executive CV · Procurement leadership','السيرة التنفيذية · قيادة المشتريات')))
    add('<h1 id="cv-name">'+t('<span>Abdulmajeed</span> <span>Al Sheraim</span>','<span>عبدالمجيد</span> <span>آل شريم</span>')+'</h1>')
    add('<p class="cv-position">'+t('Managing Director &amp; Principal Consultant','المدير العام والمستشار الرئيسي')+'<br><bdi lang="en">Strategic Sourcing Sphere</bdi></p>')
    add('<p class="cv-summary">'+t('I help leaders choose suppliers, negotiate contracts and check results after award. I welcome conversations about Chief Procurement Officer (CPO) and wider transformation roles.',
         'أساعد القيادات على اختيار المورّدين والتفاوض على العقود وتقييم النتائج بعد الترسية. وأرحّب بمناقشة فرص رئاسة المشتريات <bdi>(CPO)</bdi> وقيادة التحوّل.')+'</p>')
    add('<div class="cv-action">'+download+contact+'</div>')
    add('<div class="cv-evidence">'+link(WORLDCC,t('WorldCC · Company award','جائزة المؤسسة من <bdi>WorldCC</bdi>'),'cv-link','award','outside')+
        link(PROCURIST,t('The Procurist · AI pricing','تسعير الذكاء الاصطناعي في <bdi>The Procurist</bdi>'),'cv-link','speech','outside')+'</div>')
    add('<div class="cv-meta"><span>'+icon('location')+t('Riyadh, Saudi Arabia','الرياض، السعودية')+'</span><span>'+icon('globe')+t('Arabic &amp; English','العربية والإنجليزية')+'</span>'+external(NETWORK,'LinkedIn','لينكدإن')+'</div></div>')
    add('<figure class="cv-portrait"><div class="cv-photo"><svg class="cv-orbit" viewBox="0 0 500 530" fill="none" stroke="currentColor" stroke-width="1" aria-hidden="true" focusable="false"><g transform="rotate(-22 250 290)">')
    add(''.join(f'<ellipse cx="250" cy="290" rx="{radius}" ry="222"/>' for radius in [222,209,166,103,35]))
    add(''.join(f'<path d="M{a} {y} Q250 {z} {500-a} {y}"/>' for a,y,z in [(28,290,382),(60,176,226),(60,404,452),(100,127,151)]))
    add('<path stroke="#cfaa67" stroke-width="3" d="M28 290a222 222 0 0 1 222-222"/><circle cx="250" cy="68" r="6" fill="#eacb96" stroke="none"/></g></svg>')
    add(portrait+'</div><figcaption>'+t('AI-assisted lighting','إضاءة محسّنة بمساعدة الذكاء الاصطناعي')+'</figcaption></figure></div></section>')
    add('<div class="cv-ribbon"><ul class="cv-wrap" role="list">')
    add(number(bdi('2012'),t('Started in procurement','بداية العمل في المشتريات'),'clock'))
    add(number(t(bdi('SAR 50m+'),bdi('50+')+' مليون ريال'),t('Portfolio value managed','قيمة المحافظ التي أدرتها'),'brief'))
    add(number(bdi(COMBINED),t('People trained or mentored','مستفيد من التدريب والإرشاد'),'people'))
    add(number(bdi('2'),t('Published reference works','مراجع منشورة'),'book'))
    add('</ul></div>')
    groups=[('impact','Negotiations','المفاوضات'),('experience','Experience','الخبرة'),('industries','Industries','القطاعات'),('work','AI & practice','الذكاء الاصطناعي'),('people','People','تطوير الكفاءات'),('credentials','Credentials','المؤهلات'),('mandate','Executive search','الفرص القيادية')]
    add('<nav class="cv-index" aria-label="'+t('Executive CV sections','أقسام السيرة التنفيذية')+'"><div class="cv-wrap">'+''.join('<a href="#'+s+'">'+t(en,ar_)+'</a>' for s,en,ar_ in groups)+'</div></nav>')
    add(section('impact'))
    add(heading('impact','finance',t('Commercial decisions','قرارات تجارية'),t('How I negotiate with suppliers','كيف أتفاوض مع المورّدين')))
    add('<div class="cv-numbers">')
    for _,title,body,_ in commercial_cases(ar):
        add('<div class="cv-outcome"><h3>'+title+'</h3><p>'+body+'</p></div>')
    add('</div><p class="cv-basis">'+t('To check a savings claim, compare the same quantities and scope under the old and new terms. Then reconcile the difference with invoices and transition costs.',
        'للتحقق من الوفورات، قارن تكلفة الكميات نفسها وبنطاق العمل نفسه وفق الشروط القديمة والجديدة، ثم راجع الفرق في ضوء الفواتير وتكاليف الانتقال.')+'</p>')
    add('</div></section>')
    add(section('experience','cv-pale'))
    milestones=(
        ('2012','brief','#experience-title',t('Contract Lead at Saudi Aramco','مسؤول أول عن العقود في أرامكو السعودية')),
        ('2022','sector','#advisor',t('Leading Strategic Sourcing Sphere','قيادة مؤسسة Strategic Sourcing Sphere')),
        ('2023','book','books/',t('Published Procurement Unveiled','نشر كتاب Procurement Unveiled')),
        ('2025','award','portfolio/#worldcc',t('WorldCC recognised SS Sphere','جائزة WorldCC للمؤسسة')),
    )
    add('<ol class="cv-milestones" role="list" aria-label="'+t('Career milestones','محطات مهنية')+'">')
    for year,key,dest,caption in milestones:
        href=dest if dest.startswith('#') else base+dest
        add('<li><a href="'+href+'">'+icon(key)+'<time datetime="'+year+'">'+year+'</time><span>'+caption+'</span></a></li>')
    add('</ol>')
    add('<div class="cv-split"><div>'+heading('experience','brief',t('Experience','المسيرة المهنية'),t('From operations to executive advice','من إدارة العقود إلى تقديم المشورة للقيادات')))
    add('<p>'+t('I started in Dhahran in 2012. Today, I work from Riyadh on strategic sourcing, contract governance, local content and supplier performance.',
            'بدأت مسيرتي في الظهران عام 2012. وأعمل اليوم من الرياض على التوريد الاستراتيجي وحوكمة العقود والمحتوى المحلي وأداء الموردين.')+'</p>')
    add(local('advisory/#leadership-review','See a 15-minute review agenda','اطّلع على جدول مراجعة في ١٥ دقيقة')+'</div><ol class="cv-history" role="list">')
    for period,city,role,org,details in roles(ar):
        add('<li><p class="cv-dates">'+period+' · '+city+'</p><h3>'+escape(role)+'</h3><p class="cv-org"><bdi>'+org+'</bdi></p>')
        add(''.join('<p>'+a+'</p>'for a in details)+'</li>')
    add('</ol></div></div></section>')
    add(section('industries'))
    add(heading('industries','sector',t('Industry experience','الخبرة القطاعية'),t('Where I’ve worked','مجالات عملي')))
    add('<dl class="cv-industries">')
    for title,desc in sectors(ar):
        add('<div><dt>'+escape(title)+'</dt><dd>'+desc+'</dd></div>')
    add('</dl><p class="cv-platforms"><strong>'+t('Systems experience','أنظمة عملت عليها')+'</strong> <bdi lang="en">SAP · Oracle SCM · Coupa · Penny · Sirion</bdi></p></div></section>')
    add(section('work','cv-dark'))
    add(heading('work','data',t('AI and procurement','الذكاء الاصطناعي والمشتريات'),t('What happens when use doubles?','ماذا لو تضاعف الاستخدام؟')))
    add('<div class="cv-feature"><div class="cv-case"><p>'+t('A low price per request can hide an expensive contract. Before buying an AI service I model adoption, the cost of retries and the price of leaving the supplier.',
        'قد تخفي التكلفة المنخفضة للطلب الواحد عقدًا باهظًا. قبل شراء خدمة ذكاء اصطناعي، أقدّر حجم التبنّي وتكلفة إعادة المحاولة وتكلفة الانتقال إلى مورد آخر.')+'</p>')
    add(external(PROCURIST,'My perspective in The Procurist','رأيي في تسعير الذكاء الاصطناعي في The Procurist')+'</div><div class="cv-proofs">')
    add('<div><h3>'+t('Khitabik · Arabic correspondence','خطابك · المراسلات الإدارية')+'</h3><p>'+t('I defined the correspondence use case and introduced Khitabik. Cycls developed the assistant using Groq. The sender reviews the draft and owns the final wording.',
        'حدّدت احتياج المستخدمين للمراسلات الإدارية وقدّمت «خطابك». طوّرت سايكلز المساعد باستخدام تقنية Groq، ويراجع المرسل المسودة ويعتمد الصياغة النهائية.')+'</p></div>')
    add('<div><h3>'+t('Mandatory products in Saudi Arabia','القائمة الإلزامية للمنتجات الوطنية')+'</h3><p>'+t('I designed a bilingual way to search a defined product list by description or code. A buyer still checks the current official list before acting.',
        'صمّمت طريقة للبحث بالعربية والإنجليزية في نسخة محددة من قائمة المنتجات بالوصف أو الرمز. ويرجع المشتري إلى القائمة الرسمية السارية قبل اتخاذ القرار.')+'</p></div>')
    add('</div></div></div></section>')


    add(section('people'))
    add(heading('people','people',t('Developing people','بناء القدرات'),t('From a workshop to a working decision','من ورشة العمل إلى القرار')))
    add('<div class="cv-split"><div class="cv-reach"><strong>'+bdi(COMBINED)+'</strong><p>'+t('individuals trained or mentored across both activities, counting each person once.',
         'شخص درّبتهم أو قدّمت لهم إرشادًا مهنيًا، مع احتساب كل شخص مرة واحدة حتى لو شارك في النشاطين.')+'</p></div>')
    add('<div class="cv-learning"><h3>'+t('Practising the hard calls','التدرّب على القرارات الصعبة')+'</h3><p>'+t('I ask participants to choose a supplier and explain why. Then I change a delivery assumption. The second decision usually tells us more than the first.',
         'أطلب من المشاركين اختيار مورد وشرح السبب، ثم أغيّر أحد افتراضات التسليم. وغالبًا ما يكشف النقاش حول القرار الثاني أكثر مما يكشفه الأول.')+'</p>')
    add('<div class="cv-links">'+local('#compare','Try the example','جرّب المثال')+local('services/training/','Workshops','ورش العمل')+'</div>')
    add('<h3>'+t('Moving into procurement','الانتقال إلى المشتريات')+'</h3><p>'+t('One colleague I managed moved from legal work into procurement. In her public recommendation, she describes how individual guidance helped her take on the new responsibilities.',
         'انتقلت زميلة عملت تحت إشرافي من المجال القانوني إلى المشتريات. وفي توصيتها المنشورة على لينكدإن تشرح كيف ساعدها الإرشاد الفردي في تولّي مسؤولياتها الجديدة.')+'</p>')
    add('<div class="cv-links">'+local('services/volunteering/','Volunteer mentoring','الإرشاد المهني التطوعي')+external(NETWORK,'Read recommendations on LinkedIn','التوصيات على لينكدإن')+'</div></div></div>')
    add('<div class="cv-columns"><div>'+label('book',t('Writing','المؤلفات'))+'<h3>'+t('Two published references','مرجعان منشوران')+'</h3>')
    add('<p>'+t('I published an Arabic dictionary of contracts, procurement and supply chains in 2022, followed by <cite>Procurement Unveiled</cite> in 2023.',
           'نشرت «قاموس العقود والمشتريات وسلاسل الإمداد» عام 2022، ثم كتاب <cite lang="en">Procurement Unveiled</cite> عام 2023.')+'</p>')
    add('<div class="cv-links">'+local('books/','Books &amp; guides','الكتب والأدلة')+local('journal/','Browse selected articles','تصفّح المقالات المختارة')+'</div></div>')
    add('<div>'+label('speech',t('Professional readership','القرّاء'))+'<h3>'+bdi('24,000+')+' '+t('newsletter subscribers','مشترك في النشرة')+'</h3>')
    add('<p>'+t('My Saudi Procurement Brief on LinkedIn had over 24,000 subscribers in August 2026. I write about questions such as how to spot two bidders relying on one production line.',
           'تجاوز عدد المشتركين في نشرتي <bdi lang="en">Saudi Procurement Brief</bdi> على لينكدإن 24 ألفًا في أغسطس 2026. أتناول فيها أسئلة مثل كيفية اكتشاف اعتماد متنافسين على خط إنتاج واحد.')+'</p>')
    add('<div class="cv-links">'+external(JOURNAL,'Read the newsletter','اقرأ النشرة')+external(AUTHOR,'Author record','سجلّ الكاتب')+'</div></div></div>')
    add('<div class="cv-columns"><div>'+label('globe',t('Professional service','المشاركة المهنية'))+'<h3>'+t('Sustainable Procurement Pledge','مبادرة المشتريات المستدامة')+'</h3>')
    add('<p>'+t('As an ambassador I helped translate core materials into Arabic. I also joined the October 2025 panel on sustainable procurement in Saudi Arabia and the UAE.',
              'بصفتي سفيرًا لمبادرة <bdi lang="en">Sustainable Procurement Pledge</bdi>، ساهمت في ترجمة مواد أساسية إلى العربية وشاركت في جلسة عن المشتريات المستدامة في السعودية والإمارات في أكتوبر 2025.')+'</p>')
    add('<div class="cv-links">'+external(PLEDGE,'Watch the interview','شاهد المقابلة')+external(PANEL,'Panel agenda','برنامج الجلسة')+local('speaking/','Talks and recordings','المحاضرات والتسجيلات')+'</div></div>')
    add('<div>'+label('award',t('Organization award','تكريم المؤسسة'))+'<h3>'+t('WorldCC EMEA winner · 2025','جائزة WorldCC الإقليمية · 2025')+'</h3>')
    add('<p>'+t('Strategic Sourcing Sphere won the regional award for Post-Award Contract Excellence. WorldCC also highly commended its entries in sustainability and technology.',
         'فازت <bdi lang="en">Strategic Sourcing Sphere</bdi> بجائزة التميّز في إدارة العقود بعد الترسية في أوروبا والشرق الأوسط وأفريقيا. ونالت مشاركتا المؤسسة في الاستدامة والتقنية إشادة خاصة من WorldCC.')+'</p>'+external(WORLDCC,'See the WorldCC results','نتائج جوائز WorldCC')+'</div></div></div></section>')
    add(section('credentials','cv-pale'))
    add(heading('credentials','credential',t('Qualifications','المؤهلات'),t('Education and professional record','التعليم والسجل المهني')))
    add('<div class="cv-schools">')
    for award,school in education(ar):
        add('<div><h3>'+award+'</h3><p>'+school+'</p></div>')
    add('</div><h3 class="cv-list-title">'+t('Credentials and membership history','سجل الشهادات والعضوية المهنية')+'</h3>')
    add('<ul role="list" class="cv-certs">')
    for short,en,arabic,issuer in CERTS:
        add('<li><bdi dir="ltr" lang="en">'+short+'</bdi><div><strong>'+escape(t(en,arabic))+'</strong><span lang="en" dir="ltr">'+escape(issuer)+'</span></div></li>')
    add('</ul><div class="cv-links">'+external(NETWORK,'View my professional record','استعرض سجلي المهني')+'</div></div></section>')
    add(section('mandate'))
    add('<div class="cv-split"><div>'+heading('mandate','brief',t('Executive search','البحث عن القيادات'),t('Chief Procurement Officer and wider leadership roles','رئاسة المشتريات والقيادة التنفيذية')))
    add('<p>'+t('For Chief Procurement Officer (CPO), supply chain and transformation searches in Saudi Arabia or abroad, I’m available for a confidential conversation.',
          'أرحّب بمحادثة خاصة حول رئاسة المشتريات (CPO) وقيادة سلاسل الإمداد والتحوّل المؤسسي في السعودية وخارجها.')+'</p>')
    add('<p>'+t('In your first message, please share the mandate, reporting line and location. Leave out confidential details.',
          'يكفي في التواصل الأول توضيح نطاق المسؤولية والارتباط التنظيمي ومقر العمل، مع تجنّب أي معلومات سرّية.')+'</p>')
    add('<div class="cv-action">'+download+contact+'</div>')
    add('<div class="cv-links">'+link(letter(ar),bdi(INBOX),'cv-link')+local('portfolio/','Leadership portfolio','ملف القيادة')+'</div>')
    add('<div class="cv-links cv-print">'+link(pdf.replace('.pdf','.txt'),t('Plain-text CV · TXT','السيرة بصيغة نصية · TXT'),'cv-link','download')+printer+local('services/','Explore services','استعرض الخدمات')+'</div></div>')
    add('<div class="cv-questions"><h3>'+t('My first 90 days','أول 90 يومًا')+'</h3>')
    for group,question,answer in decisions(ar):
        add('<details class="cv-q"><summary><span><small>'+group+'</small>'+question+'</span>'+icon('plus')+'</summary><p>'+answer+'</p></details>')
    add('<div class="cv-links">'+local('services/philanthropy/','Pro bono nonprofit support','دعم تطوعي للقطاع غير الربحي')+local('contact/?topic=advisory','Discuss advisory work','ناقش مشروعًا استشاريًا')+'</div></div></div>')
    add('</div></section></div>')
    return ''.join(out)


def navigation(text,ar,home):
    """Reword only the two links in the common menu and footer, plus the home link."""
    t=lambda en,arabic:arabic if ar else en
    path=scope(ar)+'about/'
    old=(t('About Abdulmajeed','نبذة عن عبدالمجيد'),t('About','نبذة عني'))
    new=(t('Abdulmajeed’s CV','سيرة عبدالمجيد'),t('Executive CV','السيرة التنفيذية'))
    for before,after in zip(old,new):
        regex='(<a href="'+path+r'" class="(?:here)?"[^>]*>)'+before+'(</a>)'
        text,n=re.subn(regex,lambda v:v[1]+after+v[2],text)
        if n!=1:raise ValueError('Unexpected profile navigation '+path+' '+str(n))
    if home:
        before=f'<a href="{path}" class="textlink" >'+t('About me','نبذة عني')+'</a>'
        if text.count(before)!=1:raise ValueError('Unexpected home profile link')
        text=text.replace(before,f'<a href="{path}" class="textlink" >'+t('View my executive CV','استعرض سيرتي التنفيذية')+'</a>')
    return text

def enhance(text,path,style):
    if path.name!='index.html':return text
    ar=path.parts[0]=='ar'
    local=path.as_posix().removeprefix('ar/')
    text=navigation(text,ar,local=='index.html')
    if local!='about/index.html':return text
    if text.count('<main id="main" tabindex="-1">')!=1 or text.count('</main>')!=1:
        raise ValueError('Recheck profile boundaries')
    head,body=text.split('<main id="main" tabindex="-1">')
    prior,tail=body.split('</main>')
    portrait,=re.findall(r'<img src="/assets/portrait\.webp" [^>]+>',prior)
    portrait,changed=re.subn(r'sizes="[^"]*"', 'sizes="(max-width: 47.99em) 19rem, (max-width: 68em) 39vw, 27rem"',portrait)
    if changed!=1:raise ValueError('Missing responsive portrait')
    printer,=re.findall(r'<button class="plain print js"[^>]*data-print>.*?</button>',prior,re.S)
    rendered=profile(ar,portrait,printer)
    def extend(match):
        data=json.loads(match[2])
        person,=[n for n in data['@graph']if n['@type']=='Person']
        page,=[n for n in data['@graph']if n['@type']=='ProfilePage']
        org,=[n for n in data['@graph']if n['@type']=='Organization']
        if person['@id']!=HOME+'/#person' or person['name']!=NAME[ar] or person['@id']!=page['mainEntity']['@id']:
            raise ValueError('Profile identity is inconsistent')
        if org['@id']!=HOME+'/#sphere' or org['name']!='Strategic Sourcing Sphere':raise ValueError('Organization reference mismatch')
        person['jobTitle']=roles(ar)[0][2]
        person['worksFor']={'@id':org['@id']}
        person['alumniOf']={'@type':'CollegeOrUniversity','name':education(ar)[0][1]}
        person['knowsAbout']=(['المشتريات','إدارة العقود','التوريد الاستراتيجي','المحتوى المحلي','أداء الموردين','شراء خدمات الذكاء الاصطناعي'] if ar else
                              ['Procurement','Contract management','Strategic sourcing','Local content','Supplier performance','AI procurement'])
        return match[1]+json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')+match[3]
    head,changed=re.subn(r'(<script type="application/ld\+json">)(.*?)(</script>)',extend,head,flags=re.S)
    if changed!=1:raise ValueError('Unexpected profile graph')
    if head.count('</head>')!=1:raise ValueError('Missing head')
    head=head.replace('</head>',f'<link rel="stylesheet" href="{style}"></head>')
    return head+'<main id="main" tabindex="-1">'+rendered+'</main>'+tail

def prepare(root,fingerprint):
    css=(HERE/'features/executive.css').read_text(encoding='utf8')
    folder=root/'assets/cv'
    folder.mkdir(exist_ok=False)
    from zipfile import ZipFile
    expected=[pdfname(ar).replace('.pdf',ext) for ar in (False,True)for ext in ('.pdf','.txt')]
    with ZipFile(HERE/'downloads/executive-cv.zip') as archive:
        if archive.namelist()!=expected:raise ValueError('Unexpected files in bundled CV')
        for name in expected:
            if archive.getinfo(name).file_size>1500000:raise ValueError('Recheck the CV size')
            data=archive.read(name)
            if name.endswith('.pdf'):
                if not data.startswith(b'%PDF-') or not data.rstrip().endswith(b'%%EOF'):
                    raise ValueError('Invalid executive CV '+name)
            else:
                plain=data.decode('utf8')
                if not plain.startswith(NAME['-AR.'in name])or cv_missing(plain):raise ValueError('Inconsistent CV text '+name)
            (folder/name).write_bytes(data)
    return fingerprint(root,'executive',compact(css),'css')

def cv_missing(text):
    return INBOX not in text or NETWORK not in text or any(code+' | 'not in text for code,*rest in CERTS)

def compact(css):
    css=re.sub(r'/\*.*?\*/','',css,flags=re.S)
    return re.sub(r'\s*([{};])\s*',r'\1',css).strip().encode('utf8')
