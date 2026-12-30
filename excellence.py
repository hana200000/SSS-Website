"""Local-first procurement scorecard and decision library. All visitor data stays in the browser."""
from pathlib import Path
from hashlib import sha256
from html import escape,unescape
import re
import json
import dashboard_views as boards
from static_assets import fingerprint

SRC = Path(__file__).parent / "features" / "excellence"
HOST = 'https://ss-sphere.com'
PAGES = {
    'dashboard': (('Procurement dashboards', 'لوحات أداء المشتريات'),
        ('Explore eight procurement dashboards for spend, suppliers, contracts, competition, value, local content and workforce capacity. Try sample orders or a local CSV.',
         'استكشف ثماني لوحات للمشتريات والإنفاق والمورّدين والعقود والمنافسة والقيمة والمحتوى المحلي والقوى العاملة. جرّب المثال أو ملفًا محليًا.')),
    'excellence': (('Procurement excellence library', 'مكتبة التميّز في المشتريات'),
        ('Find a decision guide, explore worked sourcing examples and build a team action plan with editable procurement playbooks.',
         'اختر دليلًا للقرار، واستكشف أمثلة تطبيقية للتوريد، وابنِ خطة عمل لفريقك باستخدام نماذج مشتريات قابلة للتعديل.'))
}
SHAPES = {
 'competition':'M3 21h18M5 21V11h5v10m0 0V4h5v17m0-6h5v6M5 6h1m12 3h1',
 'people':'M10 12a4 4 0 1 0 0-8 4 4 0 1 0 0 8M3 21a7 7 0 1 1 14 0m-1-16a4 4 0 0 1 0 7m2 3q4 1 4 6',
 'grid':'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
 'book':'M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14',
 'down':'M12 3v12m-5-5 5 5 5-5M3 15v5h18v-5',
 'up':'M12 16V3m-5 5 5-5 5 5M3 15v5h18v-5',
 'chart':'M3 3v17h18M7 15v-5m6 5V4m6 11V8',
 'compass':'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0M16 8l-2.5 5.5L8 16l2.5-5.5z',
 'contract':'M5 3h10l4 4v14H5zM14 3v5h5M8 11h8m-8 4 2.5 2.5L15 13',
 'truck':'M2 17V5h12v12H9m5-10h4l4 6v4h-2m-6 0h2M2 17h3m4 0a2 2 0 1 1-4 0 2 2 0 0 1 4 0m11 0a2 2 0 1 1-4 0 2 2 0 0 1 4 0M14 13h8',
 'lens':'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0m-2 5 6 6',
 'shield':'M12 2 3 6v5q0 7 9 11 9-4 9-11V6zM8 12l3 3 5-6',
 'clock':'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0M12 6v6l4 2',
 'price':'M3 16l5-5 4 4 9-10m-8 0h8v8M3 21h18',
 'pin':'M6 21V3h12v18l-6-5z',
 'next':'M3 12h18m-7-7 7 7-7 7',
 'tune':'M3 7h5m4 0h9M3 17h9m4 0h5M12 7a2 2 0 1 1-4 0 2 2 0 0 1 4 0m4 10a2 2 0 1 1-4 0 2 2 0 0 1 4 0'
}
def ic(key):
    return f'<svg class="ux-i ux-{key}" aria-hidden="true" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="{SHAPES[key]}"/></svg>'

# Six reviews, each paired with a practical editable document.
REVIEWS = [
('coverage','contract','contract','coverage contract spend leakage خارج العقود تغطية',
('Which purchases bypassed a contract?', 'Separate legitimate exceptions from repeat purchases that could use an agreement.',
 'Match the order date, item and business unit to an agreement in force. Check exceptions with the buyer.',
 'Rank recurring gaps by spend. Assign the top category to an owner with a review date.',
 'An expired agreement or an unrelated framework does not establish coverage.'),
('ما المشتريات التي تمت خارج العقود؟','ميّز الاستثناءات المبررة من المشتريات المتكررة التي يمكن ربطها بعقد.',
 'طابق تاريخ الأمر والصنف والوحدة مع عقد ساري المفعول. راجع مبررات الاستثناء مع المشتري.',
 'رتّب الفجوات المتكررة حسب الإنفاق وحدّد مسؤولًا وموعدًا لمراجعة أكبر فئة.',
 'لا يكفي وجود اتفاقية منتهية أو اتفاقية إطارية لا تشمل الصنف.')),
('value','savings','price','savings variance value baseline وفورات وفر انحراف خط الأساس',
('Can Finance sign off the variance?', 'Reconcile price, volume and scope before reporting savings.',
 'Reprice actual quantity at the agreed reference rate. Align delivery, currency and tax treatment.',
 'At SAR 110 versus SAR 100 for 80 units, the favourable variance is SAR 800. Deduct implementation costs separately and obtain Finance approval.',
 'Keep avoided increases separate. Count adverse differences and remove overlapping initiatives.'),
('هل يمكن للمالية اعتماد فرق التكلفة؟','راجع السعر والكمية والنطاق قبل الإعلان عن الوفورات.',
 'أعد تسعير الكمية الفعلية بسعر الأساس المتفق عليه. وحّد شروط التسليم والعملة والمعالجة الضريبية.',
 'إذا كان سعر الأساس 110 ريالات والسعر الفعلي 100 ريال لعدد 80 وحدة، فالفرق لصالحك 800 ريال. اخصم تكاليف التنفيذ بشكل منفصل واطلب اعتماد المالية.',
 'افصل تجنّب الزيادات عن الوفر. احتسب الفروق السلبية واستبعد تداخل المبادرات.')),
('delivery','scorecard','truck','OTIF delivery supplier reliability تسليم مورد أداء',
('Why did deliveries miss the promise?', 'Trace incomplete and late orders to evidence before escalating.',
 'Compare the full quantity accepted with the original agreed date and receipt logs. Isolate changes requested by the buyer.',
 'For 9 complete, punctual orders out of 10 assessed, report 90%. Show unassessed orders separately. Agree a corrective action and retest next month.',
 'A split shipment passes only when the full agreed quantity arrives by the due date.'),
('لماذا تعثّر التسليم؟','تحقّق من أسباب التأخر أو النقص قبل التصعيد.',
 'طابق الكمية المقبولة مع الموعد المتفق عليه وسجل الاستلام. اعزل التغييرات التي طلبها المشتري.',
 'إذا اكتمل 9 من 10 طلبات مُقيّمة في الموعد فالنسبة 90٪. أظهر الطلبات غير المقيّمة بشكل منفصل. اتفق على إجراء تصحيحي وراجع النتيجة الشهر المقبل.',
 'عند تجزئة الشحنة، لا ينجح الطلب إلا بوصول كامل الكمية في الموعد.')),
('cycle','procedure','clock','cycle time process lead time دورة الشراء مدة',
('Where do requests wait?', 'Locate bottlenecks without weakening approval controls.',
 'Sample the slowest orders. Split calendar time into intake, clarification, sourcing, approval and release.',
 'If four days of a six-day cycle were spent clarifying scope, pilot a better intake form and compare similar orders after a month.',
 'Do not restart the clock when a request changes hands. Track cancellations and open requests separately.'),
('أين تتعطّل طلبات الشراء؟','حدّد مواضع التأخير مع الحفاظ على ضوابط الاعتماد.',
 'راجع أبطأ الطلبات وقسّم المدة إلى الاستلام والاستيضاح والتوريد والموافقة وإصدار الأمر.',
 'إذا استغرق توضيح النطاق أربعة أيام من أصل ستة، فجرّب تحسين نموذج الطلب وقارن الطلبات المماثلة بعد شهر.',
 'لا تبدأ القياس من جديد عند انتقال الطلب بين الإدارات. تابع الطلبات المفتوحة والملغاة بشكل مستقل.')),
('resilience','risk','shield','concentration continuity risk supplier مخاطر استمرارية تركّز',
('Could a supplier outage stop operations?', 'Test concentration against the time needed to qualify an alternative.',
 'Consolidate related suppliers by parent. Identify critical items, usable stock and recovery time with operations.',
 'With 12 days of stock and 20 days to qualify an alternative, test an eight-day gap. Name a backup, a trigger and a decision owner.',
 'A small spend share can hide a critical single-source component.'),
('هل يوقف تعثّر مورّد واحد أعمالك؟','قارن الاعتماد على الموردين بالوقت اللازم لتأهيل بديل.',
 'اجمع الموردين التابعين للشركة الأم نفسها. اتفق مع العمليات على المواد الحرجة والمخزون المتاح ووقت التعافي.',
 'إذا كفى المخزون 12 يومًا واستغرق تأهيل البديل 20 يومًا، فاختبر فجوة 8 أيام. حدّد البديل وشرط تفعيله وصاحب القرار.',
 'قد يخفي الإنفاق المحدود مكوّنًا حرجًا له مصدر واحد.')),
('review-ai','dashboard','grid','AI artificial intelligence governance ذكاء اصطناعي حوكمة البيانات',
('Can AI help review this month’s exceptions?', 'Prepare a safe, auditable first draft for the review meeting.',
 'Use only approved systems and anonymised, aggregated figures. Remove identifiers, bids and sensitive terms. Keep calculations in the source system.',
 'Try “Group these exceptions by probable cause. Cite the row for every claim and flag missing evidence.” Check each claim against the original and record corrections.',
 'Keep awards, exclusions and supplier ratings with authorised people. A plausible explanation is still a hypothesis.'),
('كيف يساعد الذكاء الاصطناعي في مراجعة الاستثناءات؟','أعدّ مسودة قابلة للتدقيق لاجتماع مراجعة الأداء.',
 'استخدم أنظمة معتمدة وأرقامًا مجمعة مجهولة الهوية فقط. أزل المعرّفات والعروض والشروط الحساسة. احتفظ بالحسابات في النظام الأصلي.',
 'جرّب «صنّف الاستثناءات حسب السبب المحتمل. اربط كل استنتاج بصفّه وحدّد الأدلة الناقصة». تحقّق من كل استنتاج وسجّل التصحيحات.',
 'اترك قرارات الترسية والاستبعاد وتقييم الموردين للمخوّلين. التفسير المقنع يظل فرضية.'))
]
GROUPS = [
 ('review','chart','Performance reviews','مراجعة الأداء',''),
 ('plan','compass','Strategy & planning','الاستراتيجية والتخطيط','strategy category annual-plan market business-case stakeholders raci'),
 ('source','lens','Sourcing & awards','التوريد والترسية','rfi pqq rfq rfp scope technical commercial negotiation'),
 ('manage','shield','Suppliers & contracts','الموردون والعقود','diligence scorecard contract risk change'),
 ('control','contract','Governance & value','الحوكمة والقيمة','dashboard savings policy procedure')
]
def library(root,ar,prefix):
    def t(a,b): return (a,b)[ar]
    source = (root/prefix.strip('/')/'playbooks/index.html').read_text(encoding='utf8')
    bank = {}
    for article in re.findall('<article [^>]*id="play-[^"]+".*?</article>',source,re.S):
        key = re.search('id="play-([^"]+)"',article)[1]
        bank[key] = (re.search('<h2[^>]*>(.*?)</h2>',article)[1],re.search('</h2>\\s*<p>(.*?)</p>',article)[1],
                     re.search('(<dl>.*?</dl>)',article,re.S)[1],re.search('data-pb-terms="([^"]+)"',article)[1],
                     re.search('href="(/assets/playbooks/.*?docx)"',article)[1])
    assert len(bank)==24
    cards=[]
    def card(group,key,icon,terms,title,desc,body,doc,related=None):
        label=GROUPS[group][2+ar]
        more = t('Open review','عرض الدليل') if group==0 else t('View example','عرض المثال')
        link = f'<a href="#{related}">{bank[related][0]} {ic("next")}</a>' if related else ''
        cards.append(f"""<article class="ux-card" data-kind="{GROUPS[group][0]}" data-terms="{escape(GROUPS[group][2])} {GROUPS[group][3]} {terms}" id="{key}">
          <div class="ux-row"><span class="ux-cap">{ic(icon)}{label}</span><button type="button" class="ux-mark" aria-pressed="false" aria-label="{t('Add to plan','أضف للخطة')} · {title}">{ic('pin')}</button></div>
          <h2>{title}</h2><p>{desc}</p>
          <details><summary>{more}<span class="ux-sr"> · {title}</span></summary>{body}{link}</details>
          <a download href="{bank[doc][4]}" aria-label="{t('Editable template','نموذج قابل للتعديل')} DOCX · {bank[doc][0]}">{ic('down')} {t('Editable template','نموذج قابل للتعديل')} <small>DOCX</small></a></article>""")
    for *args,en,arabic in REVIEWS:
        key,doc,icon,terms=args
        a,b,*steps=(en,arabic)[ar]
        dl=''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k,v in zip(t(['Evidence','Next action','Watch for'],['الأدلة','الخطوة التالية','انتبه إلى']),steps))
        card(0,key,icon,terms,a,b,'<dl>'+dl+'</dl>',doc,doc)
    for g,(_,icon,_,_,keys) in enumerate(GROUPS[1:],1):
        for key in keys.split():
            name,desc,body,terms,_=bank[key]
            card(g,key,icon,terms,name,desc,body,key)
    assert len(cards)==30
    filters=''.join(f'<button data-group="{k[0]}" aria-pressed="false">{k[2+ar]}</button>' for k in GROUPS)
    return f"""
    <div class="ux-dark">
    <div class="ux-orbit" aria-hidden="true">{orbit()}</div>
    <div class="ux-intro"><span class="ux-cap">{ic('book')} {t('Decision guides · Worked examples','أدلة للقرار · أمثلة تطبيقية')}</span>
    <h1>{PAGES['excellence'][0][ar]}</h1>
    <p>{t('Explore 6 performance reviews and 24 worked examples. Select the bookmark on any guide to build your team’s action plan.','استكشف 6 أدلة لمراجعة الأداء و24 مثالًا تطبيقيًا. أضف الأدلة إلى خطتك باستخدام رمز الإشارة المرجعية.')}</p>
    <div class="ux-row"><a class="ux-btn" href="{prefix}dashboard/">{ic('chart')}{PAGES['dashboard'][0][ar]}</a>
    <a class="ux-light" download href="/assets/playbooks/SS-Sphere-Playbooks-{t('en','ar')}.zip">{ic('down')}{t('24 industry worksheets · ZIP','24 ورقة عمل للقطاعات · ZIP')}</a></div></div></div>
    <div class="ux-bar"><label class="ux-search">{ic('lens')}<input type="search" id="ux-q" dir="auto" autocomplete="off" aria-label="{t('Find a guide','ابحث عن دليل')}" placeholder="{t('Search guides · بحث','ابحث في الأدلة · Search')}"></label>
    <label><span class="ux-sr">{t('Learning path','مسار التعلّم')}</span><select id="ux-path"><option value="">{t('All learning paths','كل مسارات التعلّم')}</option>
    <option value="leader">{t('CPO · First 90 days','رئيس المشتريات · أول 90 يومًا')}</option>
    <option value="buyer">{t('Buyer · Plan a tender','المشتري · إعداد منافسة')}</option>
    <option value="analyst">{t('Analyst · Monthly review','المحلل · المراجعة الشهرية')}</option>
    <option value="risk">{t('Supplier · Continuity','المورّد · استمرارية الأعمال')}</option></select></label>
    <button class="ux-btn dark" id="ux-plan" aria-expanded="false" aria-controls="ux-short">{ic('pin')}{t('My plan','خطتي')} <span id="ux-count">0</span></button></div>
    <div class="ux-panel" hidden id="ux-short"></div>
    <div id="ux-groups" class="ux-row"><button data-group="" aria-pressed="true">{t('All guides','كل الأدلة')}</button>{filters}</div>
    <div class="ux-row ux-between"><p role="status" id="ux-hits"></p><button class="ux-link" id="ux-reset">{t('Clear filters','مسح عوامل التصفية')}</button></div>
    <div id="ux-bank">{''.join(cards)}</div>
    <div class="ux-row ux-links"><a href="{prefix}library/">{ic('book')} {t('Reading archive','أرشيف القراءات')}</a>
    <a href="{prefix}workbooks/">{ic('contract')} {t('Worked files','ملفات بأمثلة محلولة')}</a>
    <a href="{prefix}desk/#saudi">{ic('compass')}{t('Saudi resources','مراجع سعودية')}</a></div>"""

def orbit():
    rings=''.join(f'<ellipse cx="190" cy="190" rx="178" ry="74" transform="rotate({n} 190 190)"/>' for n in range(0,180,12))
    return f'<svg viewBox="0 0 380 380" fill="none" stroke="#77d9c8" stroke-width="1.3">{rings}<circle cx="190" cy="190" r="53"/><circle cx="66" cy="97" r="7" fill="#fbcc83"/><circle cx="337" cy="134" r="7" fill="#fff"/></svg>'

def dashboard(ar,prefix):
    def t(a,b): return (a,b)[ar]
    filters=''.join(f'<label>{name}<select id="ux-{k}"></select></label>' for k,name in zip(['from','to','category','supplier'],t(['From','Through','Category','Supplier'],['من','إلى','الفئة','المورّد'])))
    goals=''.join(f'<label>{name}<input type="number" min="{1 if k=="days" else 0}" max="{365 if k=="days" else 100}" step="1" value="{goal}" id="ux-{k}"></label>' for k,goal,name in zip(['cover','otif','days'],[90,95,5],t(['Contract coverage %','On time in full %','Cycle days'],['التغطية بالعقود ٪','التسليم الكامل في الموعد ٪','أيام دورة الشراء'])))
    return f"""
    <div class="ux-row ux-between ux-top"><div>
    <span class="ux-cap">{ic('grid')}{t('Performance review','مراجعة الأداء')}</span> <a class="ux-author" href="{prefix}about/">{t("Abdulmajeed Al Sheraim","عبدالمجيد آل شريم")}{ic('next')}</a>
    <h1>{PAGES['dashboard'][0][ar]}</h1></div>
    <div class="ux-row"><button id="ux-load" class="ux-btn" aria-controls="ux-import" aria-expanded="false">{ic('up')}{t('Import CSV','استيراد CSV')}</button>
    <button id="ux-report" class="ux-btn dark">{ic('down')}{t('Export brief','تنزيل الملخص')}</button></div></div>
    <p class="ux-row ux-status"><strong id="ux-source">{t('Fictional data','بيانات افتراضية')}</strong><span id="ux-scope" role="status">{t("180 closed orders · SAR excluding VAT","180 أمر شراء مغلقًا · ريال سعودي قبل الضريبة")}</span><button class="ux-link" hidden id="ux-demo">{t('Clear data and use sample','مسح البيانات وعرض المثال')}</button></p>
    {boards.tabs(ar,ic)}
    <div hidden id="ux-import" class="ux-panel">
    <h2>{t('Work with your own orders','تحليل أوامر الشراء الخاصة بك')}</h2>
    <p>{t('Use anonymised, closed orders only. This page reads the file in memory. Export before reloading or leaving. Downloads may contain your data.',
    'استخدم أوامر مغلقة منزوعة الهوية فقط. تُقرأ البيانات في ذاكرة الصفحة. نزّل النتائج قبل إعادة التحميل أو المغادرة. قد تتضمن التنزيلات بياناتك.')}</p>
    <div class="ux-row"><button class="ux-link" id="ux-example">{ic('down')}{t('Example CSV','مثال CSV')}</button><button class="ux-link" id="ux-blank">{ic('down')}{t('Blank CSV','قالب CSV فارغ')}</button></div>
    <p>{t('One row per closed order. Use the exact header, comma separators, UTF-8, up to 5,000 rows and 2 MiB. Use unique order IDs. Start names and IDs with a letter or digit. Use up to 80 characters. Dates are YYYY-MM-DD, from 2000 to 2099.',
    'صف لكل أمر مغلق. استخدم العناوين نفسها وفاصلة إنجليزية وترميز UTF-8 بحد أقصى 5000 صف و2 ميبيبايت. استخدم معرّفًا فريدًا لكل أمر. ابدأ الأسماء والمعرّفات بحرف أو رقم بحد أقصى 80 محرفًا. التواريخ بصيغة YYYY-MM-DD بين 2000 و2099.')}</p>
    <ul><li><bdi>requested, released</bdi> — {t('requisition received and purchase order released.','تاريخ استلام الطلب وتاريخ إصدار أمر الشراء.')}</li>
    <li><bdi>spend_sar, baseline_sar</bdi> — {t('invoiced spend and comparable reference for the same volume. SAR before VAT, positive amounts up to 10 million each, decimal point, up to 2 decimals. Leave baseline empty if unsupported.',
    'الإنفاق المفوتر والتكلفة المرجعية للكمية نفسها بالريال قبل الضريبة. مبالغ موجبة حتى 10 ملايين لكل قيمة، بنقطة عشرية ومنزلتين كحد أقصى. اترك المرجع فارغًا إن لم يتوفر دليل.')}</li>
    <li><bdi>contract, otif</bdi> — {t('Y or N for valid contract cover and on-time, in-full delivery. Use NA only for unassessed delivery.','استخدم Y لنعم وN للا في التغطية بعقد سارٍ والتسليم الكامل في الموعد. استخدم NA للتسليم غير المُقيّم فقط.')}</li></ul>
    {boards.dictionary(ar,ic)}
    <label>{t('Select a CSV to replace the current view','اختر ملف CSV لاستبدال العرض الحالي')} <input id="ux-file" type="file" accept=".csv,text/csv"></label>
    <p role="alert" id="ux-error"></p></div>
    <div class="ux-bar">{filters}<button class="ux-btn" id="ux-reset">{t('Reset filters','إعادة ضبط الفلاتر')}</button>
    <button class="ux-btn" aria-controls="ux-goals" aria-expanded="false" id="ux-tune">{ic('tune')}{t('Targets','الأهداف')}</button></div>
    <div class="ux-panel" id="ux-goals" hidden><p>{t('Set internal review thresholds. These starting values are illustrative. Enter whole numbers.','حدّد مستهدفات المراجعة الداخلية. القيم الأولية توضيحية. أدخل أعدادًا صحيحة.')}</p>
    <div class="ux-bar">{goals}<button id="ux-apply" class="ux-btn dark">{t('Apply targets','تطبيق الأهداف')}</button></div><p role="status" id="ux-confirm"></p></div>
    {boards.controls(ar)}
    <div id="ux-result" aria-busy="true"></div>
    <div class="ux-row ux-practice"><a href="{prefix}procurement-journey/">{ic('compass')}{t('Procurement journey','رحلة المشتريات')}</a>
    <a href="{prefix}procurement-maturity/#organisation">{ic('shield')}{t('Assess your organisation','قيّم مؤسستك')}</a></div>
    <div class="ux-row ux-links"><a class="ux-btn dark" href="{prefix}excellence/">{ic('book')}{PAGES['excellence'][0][ar]}{ic('next')}</a><a href="{prefix}excellence/#dashboard">{ic('contract')}{t('KPI example & template','مثال ونموذج للمؤشرات')}</a></div>
    <details class="ux-panel" id="ux-method"><summary>{t('How the measures work','منهجية احتساب المؤشرات')}</summary>
    <ul><li>{t('Use closed orders in a single reporting scope. Spend is the sum of invoiced SAR excluding VAT, grouped by PO release month. Missing months indicate no records supplied. Supplier share uses the exact supplier label.',
    'تُستخدم أوامر مغلقة ضمن نطاق واحد. الإنفاق هو مجموع الفواتير بالريال دون الضريبة حسب شهر إصدار أمر الشراء. غياب شهر يعني عدم توفر سجلات له. تُحسب حصة المورّد وفق اسمه كما ورد.')}</li>
    <li>{t('Net variance sums reference cost minus actual spend on orders with an evidenced baseline. A positive amount is favourable. It is neither validated savings nor cost avoidance. No estimates for missing baselines.',
    'صافي الفرق مجموع التكلفة المرجعية ناقص الإنفاق الفعلي للأوامر ذات الأساس الموثّق. القيمة الموجبة لصالح المشتري، ولا تعني وفرًا معتمدًا أو تكلفة متجنّبة. لا تُقدّر القيم المفقودة.')}</li>
    <li>{t('Coverage divides spend under valid agreements by spend. It cannot establish compliance on its own. OTIF divides complete, on-time orders by assessed orders. The average cycle counts calendar days from requisition receipt to PO release, including waits. Same day equals zero.',
    'التغطية هي الإنفاق بموجب عقود سارية مقسومًا على الإنفاق، ولا تكفي لإثبات الامتثال. نسبة التسليم هي الأوامر المكتملة في الموعد من الأوامر المُقيّمة. الدورة متوسط الأيام التقويمية من استلام الطلب حتى إصدار الأمر بما فيها الانتظار. الإصدار في اليوم نفسه يساوي صفرًا.')}</li>
    <li>{t('A dash means no eligible records. Targets use unrounded values. Review queues may overlap and are never additive. Figures depend on the completeness and accuracy of your extract.',
    'تشير الشرطة إلى غياب سجلات مؤهلة. تُقارن الأهداف قبل التقريب. قد تتداخل مجموعات المراجعة فلا تُجمع. تعتمد النتائج على دقة البيانات واكتمالها.')}</li></ul>
    <p>{t('Method references','مراجع المنهجية')} · <a href="https://www.apqc.org/What-Is-Procurement-Cycle-Time">APQC</a> · <a href="https://www.oecd.org/en/publications/public-procurement-performance_0dde73f4-en.html">OECD</a> · <a href="https://www.gov.uk/government/publications/the-sourcing-and-consultancy-playbooks/the-sourcing-playbook-html">Sourcing Playbook</a> · <a href="https://www.open-contracting.org/wp-content/uploads/2024/12/OCP2024-RedFlagProcurement-1.pdf#page=41">{t('Open Contracting · competition','التعاقد المفتوح · المنافسة')}</a> · <a href="https://my.gov.sa/{'ar' if ar else 'en'}/services/2159370">{t('Local content certificate','شهادة المحتوى المحلي')}</a></p></details>
    <div id="ux-symbols" hidden>{''.join(ic(k) for k in SHAPES)}</div>"""

def content(root,slug,ar):
    prefix = '/ar/' if ar else '/'
    body = dashboard(ar,prefix) if slug=='dashboard' else library(root,ar,prefix)
    fallback = 'فعّل جافاسكربت لاستخدام الأدوات التفاعلية.' if ar else 'Enable JavaScript to use the interactive tools.'
    return f'<div id="ux" data-view="{slug}"><div class="ux-wrap"><noscript>{fallback}</noscript>{body}</div></div>'

def page(root,slug,ar,css,js):
    prefix = '/ar/' if ar else '/'
    lang = ('en','ar')[ar]
    path = root / prefix.strip('/')
    template = (path/'toolkit/index.html').read_text(encoding='utf8')
    before,after = template.split('<main id="main" tabindex="-1">')
    after = after.split('</main>',1)[1]
    before=re.sub('<(?:script src|link rel="stylesheet" href)="/assets/v/catalogue-[^>]+>(?:</script>)?', '',before)
    head,body = before.split('</head>')
    name,desc=[v[ar] for v in PAGES[slug]]
    old = re.search('<meta property="og:image:alt" content="([^"]+)">',head)[1]
    olddesc = re.search('name="description" content="([^"]+)"',head)[1]
    head=head.replace(olddesc,desc).replace(old,name).replace('/toolkit/',f'/{slug}/')
    image=(SRC/f'{slug}-{lang}.jpg').read_bytes()
    out=root/f'assets/share/{lang}-{slug}-{sha256(image).hexdigest()[:16]}.jpg'
    out.write_bytes(image)
    head=re.sub(r'/assets/share/[^"]+\.jpg','/'+out.relative_to(root).as_posix(),head)
    head=re.sub(r'(<link rel="image_src" href=")[^"]+',lambda m:m[1]+HOST+'/'+out.relative_to(root).as_posix(),head)
    if slug=='dashboard':
        head=head.replace('"@type":"CollectionPage"', '"@type":"WebPage"')
        data=re.search(r'<script type="application/ld[+]json">(.*?)</script>',head,re.S)
        meta=json.loads(data[1])
        webpage=next(n for n in meta['@graph'] if n.get('@type')=='WebPage')
        webpage['author']={'@id':HOST+'/#person'}
        webpage['mainEntity']={'@type':'ItemList','numberOfItems':len(boards.VIEWS),
             'itemListElement':[{'@type':'ListItem','position':i,'name':row[2+ar],'url':webpage['url']+'#'+row[0]}
                  for i,row in enumerate(boards.VIEWS,1)]}
        head=head[:data.start(1)]+json.dumps(meta,ensure_ascii=False,separators=(',',':'))+head[data.end(1):]
    head+=f'<link rel="stylesheet" href="{css}"><script defer src="{js}"></script></head>'
    body=body.replace('data-page="toolkit"',f'data-page="{slug}"').replace('class="here" aria-current="page"','class=""')
    if slug=='excellence':
        body=body.replace('drop6 current6','drop6')
        i=body.rindex('<details class="drop6"',0,body.index('href="'+prefix+'library/"'))
        body=body[:i]+body[i:].replace('class="drop6"','class="drop6 current6"',1)
    text=head+body+'<main id="main" tabindex="-1">'+content(root,slug,ar)+'</main>'+after
    return text.replace('/toolkit/" class="language"',f'/{slug}/" class="language"')

def dashboard_js():
    def script(path):
        return path.read_bytes().replace(b'\r\n',b'\n')
    shell=script(SRC/'dashboard.js')
    assert shell.count(b'// @analytics')==shell.count(b'// @locale')==1
    return shell.replace(b'// @locale',script(SRC.parents[1]/'method_locale.js')).replace(
        b'// @analytics',script(SRC/'analytics.js')+b'\n'+script(SRC/'plots.js')).replace(b'// @extended',script(SRC/'extended.js'))


def apply(root):
    css=fingerprint(root,'excellence',(SRC/'workspace.css').read_bytes(),'css')
    sitemap=root/'sitemap.xml'
    xml=sitemap.read_text(encoding='utf8')
    for slug in PAGES:
        js=fingerprint(root,slug,dashboard_js() if slug=='dashboard' else (SRC/(slug+'.js')).read_bytes(),'js')
        for ar,prefix in enumerate(('/','/ar/')):
            path=root/prefix.strip('/')/slug
            path.mkdir()
            s=page(root,slug,ar,css,js)
            (path/'index.html').write_bytes(s.encode())
            xml=xml.replace('</urlset>',f'<url><loc>{HOST}{prefix}{slug}/</loc></url>\n</urlset>')
    sitemap.write_bytes(xml.encode())
    for path in root.rglob('index.html'):
        s=path.read_text(encoding='utf8')
        ar=int(path.relative_to(root).parts[0]=='ar')
        prefix=('/','/ar/')[ar]
        start=s.index('<nav id="nav"')
        end=s.index('</nav>',start)
        nav=s[start:end]
        for slug,target in [('dashboard','toolkit'),('excellence','library')]:
            token=f'<a href="{prefix}{target}/"'
            assert nav.count(token)==1,path
            attrs='class="here" aria-current="page"' if path.parent.name==slug else 'class=""'
            nav=nav.replace(token,f'<a href="{prefix}{slug}/" {attrs}>{PAGES[slug][0][ar]}</a>'+token)
        s=s[:start]+nav+s[end:]
        if path.parent in (root/prefix.strip('/')/'toolkit',root/prefix.strip('/')/'library',root/prefix.strip('/')):
            links=''.join(f'<a href="{prefix}{k}/">{ic(i)}{PAGES[k][0][ar]}{ic("next")}</a>' for k,i in [('dashboard','chart'),('excellence','book')])
            block=f'<div class="ux-launch">{links}</div>'
            pos=s.index('<section class="choices9" id="tools">') if path.parent==root/prefix.strip('/') else s.index('<main id="main" tabindex="-1">')+len('<main id="main" tabindex="-1">')
            s=s[:pos]+block+s[pos:]
            s=s.replace('</head>',f'<link rel="stylesheet" href="{css}"></head>',1)
        path.write_bytes(s.encode())
