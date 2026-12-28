"""Shared directory, navigation, metadata and discovery for both locales."""
from pathlib import Path
from html import escape
from importlib import import_module
import re
import json
import shutil

ROOT = Path(__file__).resolve().parent
# Headline, short positioning, secondary search terms, follow-ups and icon.
PAGES = {
 'brief': (('Plan a purchase','خطّط للشراء'),
        ('Turn a request into a sourcing brief. Agree on the scope, find gaps in the evidence and take an editable Word draft to your team.',
         'حوّل الطلب إلى موجز للتوريد. اتفق على النطاق، وحدّد الأدلة الناقصة، وشارك فريقك مسودة وورد قابلة للتعديل.'),
        'procurement intake purchasing request requirements acceptance sourcing plan brief RFQ RFI RFP\nتخطيط الشراء طلب شراء موجز التوريد تحديد الاحتياج معيار القبول',
        ('allocation','audit','ai'),
        'M7 4H4v17h16V4h-3M8 3h8v4H8zM8 11l1.5 1.5L12 10m2 1h2m-8 6 1.5 1.5L12 16m2 1h2'),
 'allocation': (('Split award planner','تخطيط تجزئة الترسية'),
        ('Split one order across up to four suppliers. Check capacity, delivery dates and the cost of keeping a second source.',
         'وزّع طلبًا واحدًا على ما يصل إلى أربعة مورّدين. تحقّق من الطاقة المتاحة ومواعيد التوريد وتكلفة الاعتماد على أكثر من مورّد.'),
        'allocation split award dual sourcing quantity capacity constraint backup continuity MOQ\nتوزيع الكميات تجزئة الترسية تقسيم الطلب سقف الحصة تنويع الموردين مصدر بديل',
        ('desk','audit','ai'),
        'M3 4h6v5H3zM15 3h6v5h-6zM15 16h6v5h-6zM9 6.5h3v12h3M12 5.5h3'),
 'lines': (('Compare multiple items','قارن عروضًا متعددة البنود'),
        ('Choose one supplier for each line. See when lower unit prices outweigh the cost of another delivery.',
         'اختر مورّدًا واحدًا لكل بند. تعرّف على الحالات التي يعوّض فيها فرق السعر تكلفة شحنة إضافية.'),
        'multi item quotes multi line RFQ lot award line items bid matrix award scenarios whole lines item level per supplier fees price schedule\nمقارنة عروض أسعار جدول كميات الترسية حسب البند عدة أصناف عروض متعددة البنود رسوم التوصيل مصفوفة الأسعار\nbid matrix\nline items\naward by item\nwhole lot\nindividual items\nitem price matrix\nsupplier response sheet\nجدول رد المورد\nجدول الكميات\nترسية البنود',
        ('allocation','verify','brief'),
        'M3 4h18v16H3zM3 9h18M9 9v11M15 9v11M3 14.5h18'),
 'savings': (('Reconcile savings','طابق الوفورات'),
        ('Trace one item from the forecast to the invoices. Separate changes in quantity, price and cost, then compare with Finance.',
         'تتبّع وفر صنف واحد من التقدير إلى الفواتير. افصل أثر الكمية والسعر والتكاليف ثم طابق النتيجة مع الإدارة المالية.'),
        'actual net savings procurement reconciliation forecast invoice price change benefits realization leakage unit price baseline comparison outside purchases delivery switching fees\nمطابقة وفر المشتريات الفعلي بعد الفواتير والتكاليف أثر الكمية تغير السعر الوفر المحقق الإدارة المالية\nrealized savings\nrealised savings\nreconcile savings\nsavings reconciliation\nnet savings\nsavings leakage\nsavings tracking\nforecast vs actual\nactual savings\nالوفر الفعلي\nالوفورات المحققة\nمطابقة الوفورات\nفرق الفواتير\nتحقق من الوفورات\nتتبّع الوفورات\nصافي الوفر',
        ('invoice','spend','verify'),
        'M3 4h5v4H3zM8 8h5v4H8zM13 12h5v3h-5zM18 15h3v5h-3zM3 20h18M4 16l2 1.8 4-4'),
 'spend': (('Analyze spend','حلّل الإنفاق'),
        ('Trace contract coverage and supplier concentration to individual rows. Test what changes when related suppliers share a parent.',
         'تتبّع تغطية العقود وتركّز الإنفاق حتى مستوى كل صف. اختبر أثر جمع المورّدين التابعين لمجموعة واحدة.'),
        'spend analysis spend analytics contract coverage off contract supplier consolidation group parent categories CSV credits\nتحليل الإنفاق تحليل المصروفات تغطية العقود مشتريات خارج العقود تجميع الموردين تصنيف الإنفاق الشركات التابعة\ncategory spend\nspend by category\nإنفاق الفئة\nالإنفاق حسب الفئة\nspend pareto\npareto analysis\nباريتو الإنفاق\nتحليل باريتو\nspend analysis\ncontract coverage\nالإنفاق خارج العقود\nتركيز الإنفاق حسب المجموعة\nparent company concentration',
        ('desk','allocation','insights'),
        'M3 4v16h18M7 6h8M7 11h13M7 16h5'),
 'wording': (('Compare bilingual clauses','قارن بندًا بالعربية والإنجليزية'),
        ('Spot changes in obligations, dates and amounts in Arabic and English.',
         'حدّد الفروق في الالتزامات والمواعيد والمبالغ.'),
        'bilingual procurement clause review English Arabic contract terms obligation delivery dates translated wording language terminology consistency\nمقارنة البنود العربية والإنجليزية مراجعة ترجمة العقود اختلاف الصياغة الالتزامات المدد الكميات التسليم\nclause comparison\nbilingual clauses\ntranslation check\ntranslation review\ncompare wording\ncompare clauses\ncheck translation\nمقارنة النصوص\nتدقيق الترجمة\nمراجعة ترجمة\nقارن الصياغة\nاختلاف النصين\nمقارنة بند',
        ('practice','verify','ai'),
        'M3 3h12v9H8l-4 3v-3H3zM6 9l2-4 2 4M6.8 7.6h2.4M18 9h3v10h-2v2l-3-2H9v-4m4 1h4m-2-2h1'),
 'verify': (('Check a quote summary','راجع ملخّص العروض'),
        ('Compare an AI draft with your own records. Check references, amounts and delivery promises before using a summary to make a decision.',
         'قارن مسودة الذكاء الاصطناعي بسجلّك. تحقّق من المراجع والمبالغ والتزامات التسليم قبل الاستناد إلى الملخّص في القرار.'),
        'AI check quotes accuracy verify AI output verification summary citations audit assurance extraction supplier prices freight arithmetic spreadsheet compare terms references hallucinations\nتدقيق عروض أسعار مراجعة ملخص التحقق من مخرجات الذكاء الاصطناعي استخراج الشحن مطابقة الأدلة\nverify AI output\ncheck AI answer\ncheck AI response\nتدقيق المخرجات\nفحص الإجابة\nمراجعة عروض الأسعار',
        ('ai','practice','audit'),
        'M14 3H4v18h8m6-12V7l-4-4v5h4M7 12l1.5 1.5L11 11m4 5a3 3 0 1 0 6 0 3 3 0 1 0-6 0m5 2.5L22 21'),
 'ai': (('AI Prompt Studio','استوديو أوامر الذكاء الاصطناعي'),
        ('Choose a procurement task and adapt a prompt for ChatGPT or Copilot. Check your answer against a worked example.',
         'اختر مهمة في المشتريات وصمّم لها أمرًا يناسب ChatGPT أو Copilot. قارن النتيجة بالمثال المحلول.'),
        'AI Studio\nChatGPT\nCopilot\nAI prompts\nAI for procurement\nذكاء اصطناعي\nالذكاء الاصطناعي\nبرومبت\nأوامر\nقوالب الأوامر',
        ('verify','practice','audit'),
        'M4 3h13v10H9l-5 4V3zm4 4h5m-5 3h2m7 3 1.4 3.6L22 18l-3.6 1.4L17 23l-1.4-3.6L12 18l3.6-1.4z'),
 'practice': (('AI in procurement','تطبيقات الذكاء الاصطناعي في المشتريات'),
        ('Take one purchase from a spreadsheet to a decision. Try the bilingual contract review or practice negotiating a delivery date.',
         'تابع طلب شراء من جدول البيانات إلى القرار. قارن بين نصّين تعاقديين أو تدرّب على التفاوض بشأن موعد التسليم.'),
        'Microsoft 365\nAI playbooks\nChatGPT Copilot Excel Word PowerPoint Outlook Teams Power BI Power Automate\nكوبايلوت\nإكسل وورد باوربوينت\nتطبيقات',
        ('ai','desk','roadmap'),
        'M3 3h18v14H3zM8 21h8m-4-4v4m-2-15 6 4-6 4z'),
 'invoice': (('Match an invoice','طابق فاتورة'),
        ('Compare one invoice line with the order and accepted quantities. Account for returns and earlier bills, then trace each difference.',
         'طابق بندًا من الفاتورة مع أمر الشراء والكمية المقبولة. خذ المرتجعات والفواتير السابقة في الحسبان ثم تتبّع كل فرق.'),
        'invoice matching\nthree way match\n3 way matching\nthree-way match purchase order receipt invoice reconciliation billed quantity price variance GRN accounts payable unit price goods received credit note returned units partial returns rate difference PO quantity exception\nمطابقة الفاتورة\nمطابقة الفواتير\nالمطابقة الثلاثية\nفاتورة أمر شراء استلام مرتجعات الكمية المستلمة محاسبة الموردين الحسابات الدائنة\nمطابقة الفاتورة وأمر الشراء ومحضر الاستلام\nوحدات مرتجعة فرق سعر الوحدة فروق الكمية رصيد الاستلام إشعار دائن',
        ('audit','desk','spend'),
        'M5 3h14v18l-3-2-4 2-4-2-3 2zM8 7h8m-8 4h3m1 3 2 2 3-4'),
 'audit': (('Procurement Audit Center','مركز تدقيق المشتريات'),
        ('Trace a payment, test the evidence and turn your findings into actions. Start with a fictional case or open the review register.',
         'تتبّع دفعة وافحص الأدلة وحدّد الإجراء المناسب لكل ملاحظة. ابدأ بحالة افتراضية أو افتح سجل التدقيق.'),
        'audit assurance controls evidence findings register\nضوابط رقابة تدقيق المشتريات مراجعة ملاحظات التأكيد',
        ('invoice','roadmap','insights'),
        'M13 3H3v18h9M7 8h6m-6 4h3m-3 4h2M20 13a4 4 0 1 1-8 0 4 4 0 1 1 8 0zm-1 3 3 4'),
 'roadmap': (('Procurement development plan','خطة تطوير المشتريات'),
        ('Decide where your team needs work, build a 90-day plan or choose an assignment for your next role.',
         'حدّد أولويات التطوير لفريقك، وأعدّ خطة لتسعين يومًا أو اختر تمرينًا يؤهّلك لدورك القادم.'),
        'maturity assessment\ncompetency framework CIPS\ncapability gaps\nتقييم النضج\nالتميز\nالتطوير الوظيفي\nمهارات',
        ('audit','practice','insights'),
        'M2 20h6v-5h5v-5h5V4h4M2 12l8-8m-7 0h7v7'),
 'insights': (('Procurement charts and guides','رسوم المشتريات وأدلّتها المرئية'),
        ('Choose a chart for your question, explore the numbers behind it and download a visual guide for your next meeting.',
         'اختر الرسم الأنسب لسؤالك وراجع الأرقام التي يستند إليها، ثم نزّل دليلًا مرئيًا لاجتماعك القادم.'),
        'data visualization dashboard studio\ncharts infographics\nبيانات رسوم بيانية إنفوجرافيك لوحات مؤشرات',
        ('desk','practice','roadmap'),
        'M3 3v18h18M7 17v-5m5 5V8m5 9v-7M5 8l6-5 5 3 5-4'),
 'desk': (('Procurement reference desk','مرجع المشتريات'),
        ('Check performance, supplier concentration, pack prices and stock levels. Plan a trial before buying AI.',
         'راجع الأداء وتركّز الإنفاق وأسعار العبوات ومستويات المخزون. خطّط لتجربة خدمة الذكاء الاصطناعي قبل شرائها.'),
        'KPI library metrics\nSaudi procurement\ntechnology platforms procurement\nمؤشرات الأداء\nتقنيات المشتريات\nالسعودية',
        ('spend','insights','audit'),
        'M2 4q6-2 10 2 4-4 10-2v15q-6-2-10 2-4-4-10-2zM12 6v15M5 8l4 1m-4 3 4 1m6-4 4-1m-4 5 4-1')
}
MENU=(
 (('Tools','الأدوات'),(
    ('brief',('Plan a purchase','خطّط للشراء')),
    ('decision',('Compare two offers','قارن عرضين')),
    ('lines',('Compare multiple items','قارن عروضًا متعددة البنود')),
    ('allocation',('Split one item across suppliers','وزّع كمية صنف بين المورّدين')),
    ('lab',('Life-cycle cost &amp; scoring','تكلفة دورة الحياة وتقييم العروض')),
    ('templates',('Templates','النماذج')),('audit',('Procurement audit','تدقيق المشتريات')),('desk',('KPIs and calculators','المؤشرات والحاسبات')),('toolkit',('All tools','جميع الأدوات')))),
 (('AI Studio','الذكاء الاصطناعي'),(
    ('ai',('Prompt builder','منشئ الأوامر')),('verify',('Check a quote summary','راجع ملخّص العروض')),
    ('wording',('Compare bilingual clauses','قارن بندًا باللغتين')),
    ('practice',('ChatGPT and Copilot','تطبيقات ChatGPT وCopilot')),
    ('practice#clauses',('Practise on a sample clause','تدرّب على بند تجريبي')),('desk#buying',('Buying AI services','شراء خدمات الذكاء الاصطناعي')))),
 (('Learn','التعلّم'),(
    ('hub',('Find a learning path','اختر مسارك')),('academy',('Procurement academy','أكاديمية المشتريات')),
    ('learn#lifecycle',('Procurement lifecycle','دورة المشتريات')),('roadmap',('Team maturity','نضج الفريق')),
    ('roadmap#careers',('Career development','التطوير المهني')),('insights',('Data visualization','عرض البيانات')))),
 (('Library','المكتبة'),(
    ('library',('All resources','جميع الموارد')),('dictionary',('Dictionary','قاموس المشتريات')),('books',('Books','الكتب')),
    ('insights#posters',('Infographics','الأدلة المرئية')),('journal',('Guides and articles','الأدلة والمقالات')),('desk#saudi',('Saudi procurement','المشتريات في السعودية')))),
 (('Advisory','الاستشارات'),(
    ('about',('About Abdulmajeed','نبذة عن عبدالمجيد')),('services/consulting',('Consulting','الاستشارات')),
    ('services/training',('Training','التدريب')),('cases',('Case studies','دراسات الحالة')),('services',('All services','جميع الخدمات')))),
)
LINKS=[
 ('ai/#prompts','Procurement prompt library','مكتبة أوامر المشتريات','prompt library'),
 ('ai/#frameworks','Five ways to write a prompt','خمسة أطر لصياغة الأوامر','RISE TAG RTF CARE BAB'),
 ('audit/#payment','Check for a duplicate payment','تحقق من تكرار السداد','duplicate invoice payment\nدفعة مكررة\nتكرار الدفع\nفاتورة مكررة'),
 ('audit/#register','Audit evidence register','سجل أدلة التدقيق','72 audit checklist\nقائمة التحقق'),
 ('audit/#cases','Saudi audit cases','حالات تدقيق سعودية','Saudi audit'),
 ('roadmap/#plan','90-day improvement plan','خطة تحسين لتسعين يومًا','90 day roadmap'),
 ('roadmap/#careers','Career development paths','مسارات التطوير المهني','competency'),
 ('desk/#packs','Compare pack sizes','قارن أحجام العبوات','pack size calculator\nunit conversion\nunit of measure\nprice per pack\nunit price comparison\ndifferent pack sizes\nUOM\nتحويل الوحدات\nمقارنة العبوات\nأحجام العبوات\nسعر العبوة\nتكلفة الوحدة'),
 ('desk/#reorder','Reorder point calculator','حاسبة نقطة إعادة الطلب','reorder point\nsafety stock\nROP\nstock replenishment\ninventory position\ndemand during lead time\nنقطة إعادة الطلب\nمخزون الأمان\nتجديد المخزون\nرصيد المخزون'),
 ('desk/#otif','On-time, in-full delivery calculator','حاسبة التسليم الكامل في الموعد','OTIF\non time in full\nنسبة التسليم في الموعد وبالكامل\nالتسليم الكامل في الموعد'),
 ('desk/#kpi','KPI library','مكتبة مؤشرات الأداء','KPI\nKey performance indicators'),
 ('desk/#saudi','Saudi procurement resources','مراجع المشتريات السعودية','Etimad\nاعتماد\nالمحتوى المحلي'),
 ('desk/#buying','Buying AI services','شراء خدمات الذكاء الاصطناعي','Procurement of AI'),
 ('desk/#technology','Procurement technology map','خريطة تقنيات المشتريات','ERP\nSource to pay'),
 ('desk/#calculate','Supplier concentration calculator','حاسبة تركّز الإنفاق',
  'spend concentration\nsupplier concentration\nتركّز الموردين\nتركّز الإنفاق لدى الموردين'),
 ('insights/#charts','Choose the right chart','اختر الرسم المناسب','dashboard\nPower BI'),
 ('insights/#posters','Download visual guides','تنزيل الأدلة المرئية','infographics\nإنفوجرافيك'),
 ('practice/#clauses','Compare Arabic and English requirements','قارن المتطلبات بالعربية والإنجليزية','bilingual clause\ntranslation\nترجمة\nlanguage challenge\nتحدي الصياغة'),
 ('practice/#negotiate','Negotiate a delivery date','تفاوض على موعد التسليم','negotiation simulator\nمحاكاة التفاوض')
]

def icon(key):
    return '<svg aria-hidden="true" viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round"><path d="'+PAGES[key][4]+'"/></svg>'

def index(rows,ar):
    prefix='/ar/' if ar else '/'
    for k,(title,deck,keywords,*_) in PAGES.items():
        rows.append([prefix+k+'/',('Interactive tools','أدوات تفاعلية')[ar],title[ar],'\n'.join((*title,*deck,keywords)),'tool'])
    for slug, en, arabic, terms in [
        ('compare','Compare delivered costs','قارن التكلفة مع التوصيل','Shipping freight unit price total cost comparator رسوم الشحن تكلفة التوصيل سعر الوحدة حاسبة التوصيل'),
        ('field-guide','Three checks before you sign','ثلاث مراجعات قبل التوقيع','Illustrated field guide contract renewal net savings stock coverage دليل مصور تجديد العقود صافي الوفورات مخاطر الموردين'),
        ('explore','Procurement directory','دليل المشتريات','All tools and pages browse by task directory sitemap قائمة جميع الأدوات والصفحات خريطة الموقع')]:
        rows.append([prefix+slug+'/',('Interactive tools','أدوات تفاعلية')[ar],(en,arabic)[ar],'\n'.join((en,arabic,terms)),'tool'])
    from features.continuity import CARDS as stock_tools
    for path,_,en,arabic,_,_,terms in stock_tools:
        rows.append([prefix+path,('Interactive tools','أدوات تفاعلية')[ar],(en,arabic)[ar],'\n'.join((en,arabic,terms)),'tool'])
    from features.practice import GUIDES
    tutorials=[(f'practice/#guide-{g[0]}',g[3][0]+' · '+g[1], g[3][1]+' · '+g[1],g[1]) for g in GUIDES]
    for path,en,arabic,terms in LINKS+tutorials:
        page=path.split('/')[0]
        rows.append([prefix+path,PAGES[page][0][ar],(en,arabic)[ar],'\n'.join((en,arabic,terms)),'tool'])
    from features.ai import jobs
    for en,arabic in zip(jobs(),jobs(True)):
        rows.append([prefix+'ai/#job-'+en[0],PAGES['ai'][0][ar],(en,arabic)[ar][3],'\n'.join((en[3],arabic[3],en[1],'prompt ChatGPT Copilot أمر')),'tool'])
    rows[0][-1].update(count=len(rows),date='2026-12-26')

# Keep the linked chart at the final reading position even when its
# interactive module is delayed or missing. Reuse the ordinary navigation
# bundle already shared by these pages.
CHART_LINK=r"""(() => {
  'use strict';
  // A fragment can arrive while the picker is still waiting for its script.
  // Keep every chart readable and the requested one in the same position
  // that it will occupy when the other seven become hidden.
  if (!location.hash.startsWith('#viz-')) return;
  const chart = document.getElementById(location.hash.slice(1));
  if (!chart?.matches('.sp-insights #charts > article.is-show')) return;
  const first = chart.parentNode.querySelector('article.is-show');
  if (first !== chart) first.before(chart);
  // Some engines keep the pre-layout scroll offset until the load event.
  // Align once when guidance appears. A reader who has started using the
  // page should be left where they chose to read.
  const actions = ['pointerdown', 'touchstart', 'wheel', 'keydown'];
  function done() {
    watch.disconnect();
    for (const event of actions) window.removeEventListener(event, done, true);
  }
  const watch = new MutationObserver(() => {
    if (!chart.querySelector('[data-sp-pending]')) return done();
    if (!chart.querySelector('#sp-on-hold')) return;
    done();
    if (location.hash === '#' + chart.id && document.activeElement === document.body)
      chart.scrollIntoView({block:'start', behavior:'instant'});
  });
  watch.observe(chart, {subtree:true, childList:true, attributes:true, attributeFilter:['data-sp-pending']});
  for (const type of actions) window.addEventListener(type, done, {capture:true, passive:true});
})();""".encode('utf-8')

# Ship the status message with the first existing tool bundle, independent of
# the scripts whose absence it reports. No extra request or inline script.
START_NOTICE=r"""(()=>{
  'use strict';
  // This bundle runs before the shared helper and the individual tool.
  const main=document.querySelector('main.sp');
  if(!main||!main.querySelector('[data-sp-pending]'))return;
  const head=main.querySelector('.sp-head'),live=main.querySelector('#sp-status');
  if(!head)return;
  const ar=document.documentElement.lang==='ar';
  let notice,watch;
  function locate(){
    if(!notice)return;
    const id=location.hash.slice(1);
    const group=(id&&document.getElementById(id))||null;
    const section=group?.closest('section,article,details');
    let target=head;
    if(section&&main.contains(section)&&section.querySelector('[data-sp-pending]')){
      target=section.querySelector(':scope > :is(.dk-head,summary,h2,h3)')||head;
    }
    if(target.nextElementSibling!==notice)target.after(notice);
  }
  function check(){
    if(!main.isConnected||!main.querySelector('[data-sp-pending]')){
      if(notice){
        if(live&&live.textContent===notice.textContent)live.textContent='';
        notice.remove();
        notice=null;
        watch.disconnect();
        window.removeEventListener('hashchange',locate);
      }
      return;
    }
    if(notice)return;
    notice=document.createElement('p');
    notice.className='sp-card';
    notice.id='sp-on-hold';
    const lead=document.createElement('strong');
    lead.textContent=ar?'الأداة غير جاهزة بعد.':'The tool isn’t ready yet.';
    notice.append(lead,ar
      ?' يمكنك مواصلة القراءة. إذا بقيت الأزرار معطّلة، تحقّق من اتصالك وأعد تحميل الصفحة.'
      :' You can keep reading. If the controls stay disabled, check your connection and reload this page.');
    locate();
    if(live)live.textContent=notice.textContent;
    watch=new MutationObserver(check);
    watch.observe(main,{subtree:true,attributes:true,attributeFilter:['data-sp-pending']});
    window.addEventListener('hashchange',locate);
  }
  const timer=setTimeout(check,5000);
  document.addEventListener('DOMContentLoaded',()=>{
    clearTimeout(timer);
    if(notice||main.querySelector('[data-sp-pending]'))setTimeout(check,0);
  },{once:true});
})();""".encode('utf-8')

def prepare(root):
    assets=root/'assets'
    for name in ('sphere.css','sphere.js'):
        shutil.copyfile(ROOT/name,assets/name)
    for slug in PAGES:
        for ext in ('css','js'):
            name=f'{slug}.{ext}'
            shutil.copyfile(ROOT/'features'/name,assets/('sp-'+name))
    for slug in ('roadmap','audit'):
        feature=assets/f'sp-{slug}.js'
        feature.write_bytes(b"(()=>{\n'use strict';\n"+(ROOT/'features/calendar.js').read_bytes()+b'\n;\n'+feature.read_bytes()+b'\n})();\n')
    desk=assets/'sp-desk.js'
    parts=[(ROOT/'features'/name).read_bytes() for name in ('quantities-model.js','quantities.js')]
    desk.write_bytes(b"(()=>{\n'use strict';\n"+b'\n;\n'.join(parts+[desk.read_bytes()])+b'\n})();\n')
    for slug in ('invoice','wording','savings'):
        feature=assets/f'sp-{slug}.js'
        feature.write_bytes(b"(()=>{\n'use strict';\n"+(ROOT/f'features/{slug}-model.js').read_bytes()+b'\n;\n'+feature.read_bytes()+b'\n})();\n')
    planner=assets/'sp-allocation.js'
    planner.write_bytes((ROOT/'features/allocation-model.js').read_bytes()+b'\n;\n'+planner.read_bytes())
    for slug in ('spend','verify','lines'):
        feature=assets/f'sp-{slug}.js'
        parts=[(ROOT/'features'/name).read_bytes() for name in (slug+'-model.js','row-panel.js')]
        body=feature.read_bytes()
        if slug=='verify':
            marker=b'// INSERT COMPARISON TRANSFER'
            if body.count(marker)!=1:raise ValueError('Missing comparison transfer')
            parts.append((ROOT/'features/quote-pair.js').read_bytes())
            body=body.replace(marker,(ROOT/'features/verify-pair.js').read_bytes())
        feature.write_bytes(b"(()=>{\n'use strict';\n"+b'\n;\n'.join(parts+[body])+b'\n})();\n')
    # Reuse the same small uncompressed OOXML packer as the two-offer memo.
    decision=(assets/'decision.js').read_text(encoding='utf-8')
    pack=decision[decision.index('  function zip(parts){'):decision.index('  function docx(m){')]
    brief=assets/'sp-brief.js'
    body=[(ROOT/'features/brief-model.js').read_text(encoding='utf-8'),pack,
          (ROOT/'features/brief-word.js').read_text(encoding='utf-8'),brief.read_text(encoding='utf-8')]
    brief.write_text("(()=>{\n'use strict';\n"+'\n;\n'.join(body)+'\n})();\n', encoding='utf-8',newline='\n')
    # Even when a deferred dependency fails, the examples and page links work.
    # Do not run an initializer that could enable actions without its helpers.
    for slug in PAGES:
        module=assets/f'sp-{slug}.js'
        module.write_bytes(b'if(window.Sphere){\n'+module.read_bytes()+b'\n}\n')
    for folder in (assets,assets/'paired'):
        script=folder/'saved.js'
        js=script.read_text(encoding='utf-8')
        extra=''.join(f"    '/{slug}/': /^[a-z][a-z0-9-]*$/,\n" for slug in PAGES)
        js=js.replace('const sections = {','const sections = {\n'+extra)
        js=js.replace('function toggle(path,remove) {',"""if(document.querySelector('main.sp')){
    window.ssBookmark=(id,name)=>{
      const path=page+(id?'#'+id:'');
      if(!valid(path) || (id&&!document.getElementById(id)))return false;
      names.set(path,String(name||pageTitle).slice(0,160));
      toggle(path);return saved.has(path);
    };
  }
  function toggle(path,remove) {""")
        js=js.replace("panel.append(bar,current,note,empty,list,status);","""const resume=create('a','sv-academy');
  resume.href=prefix+'/academy/';
  panel.append(bar,current,note,empty,list,resume,status);""")
        js=js.replace("note.textContent=privacy();","""note.textContent=privacy();
    let completed=0;
    try{
      const record=JSON.parse(sessionStorage.getItem('ss-sphere:academy:1'));
      if(Array.isArray(record) && record.length===10)
        completed=record.slice(1).filter(k=>Number.isInteger(k)&&k>=3&&k<=5).length;
    }catch{}
    resume.textContent=completed?t('Academy · '+completed+' of 9 reviewed in this tab','الأكاديمية · راجعت '+number(completed)+' من ٩ في هذه التبويبة'):t('Academy · Practice a decision','الأكاديمية · تدرّب على اتخاذ قرار');""")
        script.write_text(js, encoding='utf-8', newline='\n')
        script=folder/'front.js'
        script.write_text(script.read_text(encoding='utf-8').replace("['decision/','services/consulting/','workbooks/','workbench/','hub/','learn/','dictionary/','contact/']","['decision/','ai/','audit/','templates/','roadmap/','insights/','hub/','contact/']"), encoding='utf-8', newline='\n')
    redir=root/'_redirects'
    redir.write_text(re.sub(r'^/(ar/)?insights/ .*?\n','',redir.read_text(encoding='utf-8'),flags=re.M), encoding='utf-8', newline='\n')

def build(root):
    urls=[]
    for ar in (False,True):
        prefix='/ar/' if ar else '/'
        base=(root/prefix[1:]/'academy/index.html').read_text(encoding='utf8')
        for slug,(titles,descs,_,others,_) in PAGES.items():
            route=prefix+slug+'/'
            urls.append('<url><loc>https://ss-sphere.com'+route+'</loc></url>')
            d=root/route[1:]
            d.mkdir(exist_ok=True)
            s=base.replace('/academy/', '/'+slug+'/').replace('data-page="academy"',f'data-page="{slug}"')
            title,desc=titles[ar],descs[ar]
            full=title+' | Strategic Sourcing Sphere'
            heading=re.search('<title>(.*?)</title>',s)[1]
            old_desc=re.search('<meta name="description" content="(.*?)"',s)[1]
            s=s.replace(heading,escape(full)).replace(old_desc,escape(desc))
            def schema(m):
                obj=json.loads(m[1])
                page=obj['@graph'][-1]
                assert page['@type']=='WebPage'
                page.update(name=title,description=desc)
                return '<script type="application/ld+json">'+json.dumps(obj,ensure_ascii=False)+'</script>'
            s=re.sub(r'<script type="application/ld\+json">(.*?)</script>',schema,s)
            s=s.replace('<link rel="stylesheet" href="/assets/academy.css"><script src="/assets/academy.js" defer></script>','')
            s=s.replace('</head>',f'<link rel="stylesheet" href="/assets/sphere.css"><link rel="stylesheet" href="/assets/sp-{slug}.css"><script defer src="/assets/sphere.js"></script><script defer src="/assets/sp-{slug}.js"></script></head>')
            links=''.join(f'<a class="sp-card" href="{prefix}{k}/">{icon(k)}{PAGES[k][0][ar]}</a>' for k in others)
            crumb=('Home','الرئيسية')[ar]
            related=('Explore related tools','أدوات ذات صلة')[ar]
            body=import_module('features.'+slug).render(ar)
            # Do not accept edits or button presses before the deferred
            # module restores drafts and attaches its handlers. Static links
            # and disclosures remain usable even if the script never loads.
            body=re.sub(r'<(button|input|select|textarea)\b(?![^>]*\bdisabled\b)',
                        r'<\1 disabled data-sp-pending',body)
            top=f"""<main id="main" tabindex="-1" class="sp sp-{slug}"><div class="sp-width">
             <div class="sp-head"><div class="sp-stamp">{icon(slug)}</div><div>
              <div class="sp-breadcrumb"><a href="{prefix}">{crumb}</a><span aria-hidden="true">/</span><a href="{prefix}hub/#guide">{('Find a tool','اختر أداة')[ar]}</a></div>
              <h1>{title}</h1><p class="sp-description">{desc}</p>
             </div></div>{body}
             <section class="sp-tail"><h2>{related}</h2><div class="sp-grid sp-three">{links}</div></section>
             <div role="status" id="sp-status" aria-atomic="true"></div></div></main>"""
            original=re.search(r'<main .*?</main>',s,re.S)[0]
            s=s.replace(original,top)
            # Keep links to the Academy in the original shared header and footer.
            original_nav=base[base.index('<header>'):base.index('</header>')+9]
            s=s[:s.index('<header>')]+original_nav+s[s.index('</header>')+9:]
            s=s[:s.index('<footer>')]+base[base.index('<footer>'):]
            s=re.sub(r'href="(/(?:ar/)?)academy/" class="language"',rf'href="\1{slug}/" class="language"',s)
            (d/'index.html').write_text(s,encoding='utf8', newline='\n')
    f=root/'sitemap.xml'
    f.write_text(f.read_text(encoding='utf-8').replace('</urlset>','\n'.join(urls)+'\n</urlset>'), encoding='utf-8', newline='\n')


def streamline(s,root):
    """Share only the global navigation scripts and subset font families. Preserve local styles."""
    import delivery, hashlib
    assets=root/'assets'
    styles=re.compile(r'<link rel="stylesheet" href="/assets/([a-zA-Z0-9.-]+\.css)">')
    parts=styles.findall(s)
    assert len(parts)==5, parts
    base=b'\n'.join((assets/p).read_bytes() for p in parts[:3])
    # Shared archive rules are pruned against the actual page. Keep all interactive element CSS.
    base=delivery.styles(delivery.page_rules(base,s,root))
    css=base+b'\n'+b'\n'.join((assets/p).read_bytes() for p in parts[3:])
    sheet='sheet-'+hashlib.sha256(css).hexdigest()[:12]+'.css'
    (assets/sheet).write_bytes(css)
    s=styles.sub('',s)
    s=re.sub(r'(<link rel="preload" as="font"[^>]+/identity/)Noto-Sans-Arabic-(Bold|Regular).woff2',r'\1Sphere-Arabic-\2-v1.woff2',s)
    entry='<link rel="stylesheet" href="/assets/'+sheet+'">'
    if '<html lang="en"' in s:
        fonts=['identity/Sphere-Latin-Bold-v1.woff2','identity/Sphere-Latin-Regular-v1.woff2','fonts/Fraunces_400Regular.woff2']
        entry+=''.join(f'<link rel="preload" as="font" type="font/woff2" crossorigin href="/assets/{font}">' for font in fonts)
    script=re.compile(r'<script src="/assets/([a-zA-Z]+\.js)" defer></script>')
    sources=script.findall(s)
    assert len(sources)==4, sources
    lead=b''
    if any(f'data-page="{slug}"' in s for slug in ('desk','allocation','brief','verify','spend','invoice','lines','wording','savings')):
        # Use the same memory-only language transition as the other calculators.
        # Other studio pages keep their normal page navigation.
        paired = assets / 'paired'
        bridge = (paired / 'bridge.js').read_text(encoding='utf-8')
        if bridge.count('|decision|workbench)') != 1:
            raise ValueError('Unexpected language bridge')
        bridge = bridge.replace('|decision|workbench)', '|decision|desk|allocation|brief|verify|spend|invoice|lines|wording|savings|workbench)')
        js = b'\n;\n'.join([bridge.encode()] + [(paired/p).read_bytes() for p in sources])
    else:
        js=b'\n;\n'.join((assets/p).read_bytes() for p in sources)
        lead=b'\n;\n'+CHART_LINK+b'\n'
    js+=b'\n;\n'+START_NOTICE+b'\n'+lead
    name='tools-'+hashlib.sha256(js).hexdigest()[:12]+'.js'
    (assets/name).write_bytes(js)
    s=script.sub('',s)
    return s.replace('<title>',entry+'<script defer src="/assets/'+name+'"></script><title>')
