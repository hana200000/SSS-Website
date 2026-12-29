"""Static labels, navigation and data dictionary shared by search and the scorecards."""

VIEWS = [
 ('procurement','grid','Procurement','المشتريات','PO cycle distribution, service levels and exceptions','توزيع مدة إصدار الأوامر ومستوى الخدمة والاستثناءات'),
 ('suppliers','truck','Suppliers','المورّدون','On-time delivery, unassessed orders and supplier dependence','التسليم في الموعد والأوامر غير المقيّمة والاعتماد على المورّد'),
 ('spend','chart','Spend','الإنفاق','Pareto analysis, monthly movement and concentration','تحليل باريتو والتغيّر الشهري وتركّز الإنفاق'),
 ('competition','competition','Competition','المنافسة','Bidders per event, single responses and direct awards','المتنافسون لكل عملية والعروض الوحيدة والترسية المباشرة'),
 ('contracts','contract','Contracts','العقود','Contract coverage, notices and uncovered spend','التغطية بالعقود ومواعيد الإشعار والإنفاق خارج العقود'),
 ('value','price','Value','القيمة','Reference cost, adverse variance and missing baselines','التكلفة المرجعية والفروق السلبية والأساس المفقود'),
 ('local','pin','Local content','المحتوى المحلي','Saudi local contribution evidence and eligibility','أدلة المساهمة المحلية السعودية ونطاق الإنفاق المؤهل'),
 ('people','people','Workforce','القوى العاملة','Manpower, workload, buyer capacity, monthly FTE and hours','الكوادر وعبء العمل وطاقة المشترين وساعات العمل ومكافئ الدوام الكامل'),
]


def index(rows, ar):
    for key,_,en,arabic,hint,tip in VIEWS[1:]:
        rows.append([('/ar/' if ar else '/')+'dashboard/#'+key,
                     'لوحات الأداء' if ar else 'Dashboards',
                     'لوحة '+('المورّدين' if key=='suppliers' else arabic) if ar else en+' dashboard',
                     ' '.join((en,arabic,hint,tip,{'people':'الطاقة الاستيعابية أعباء العمل manpower dashboard','suppliers':'الموردين أداء الموردين supplier dashboard'}.get(key,''))), 'tool'])


def tabs(ar, ic):
    t=lambda a,b:b if ar else a
    anchors=''.join(f'<a id="{key}" data-view-link="{key}" href="#{key}">{ic(icon)}<span>{t(en,arabic)}</span></a>' for key,icon,en,arabic,_,__ in VIEWS)
    return f'''<nav id="ux-views" aria-label="{t("Dashboard views","لوحات الأداء")}">{anchors}</nav>'''


def controls(ar):
    def t(a,b):return b if ar else a
    def n(key,title,value,minval,maxval,step=1):
        return f'<label>{title}<input type="number" id="ux-{key}" value="{value}" min="{minval}" max="{maxval}" step="{step}"></label>'
    def group(block,title,names):
        return f'<label>{title}<select id="ux-{block}">'+''.join(f'<option value="{value}">{label}</option>' for value,label in names)+'</select></label>'
    cat=('cat',t("Category","الفئة"))
    sup=('sup',t("Supplier","المورّد"))
    month=('m',t("Release month","شهر الإصدار"))
    owner=('owner',t('Buyer alias','رمز المشتري'))
    return f'''<div class="ux-bar ux-options" id="ux-options" hidden>
        <div data-options="suppliers" hidden>{n('minimum',t('Minimum assessed orders','الحد الأدنى للأوامر المقيّمة'),5,1,5000)}</div>
        <div data-options="spend" hidden>{group('split',t("Group spend by","تجميع الإنفاق حسب"),[cat,sup,month])}</div>
        <div data-options="contracts" hidden>
         <label>{t("Review date","تاريخ المراجعة")}<input type="date" id="ux-asof" min="2000-01-01" max="2099-12-31"></label>
         {n('notice',t("Notice look-ahead in days","مدة رصد الإشعار بالأيام"),90,0,730)}</div>
        <div data-options="value" hidden>{group('vgroup',t("Compare by","المقارنة حسب"),[cat,sup,month])}</div>
        <div data-options="local" hidden>{group('lgroup',t("Review by","المراجعة حسب"),[sup,cat,month])}
         {n('ambition',t("Illustrative target %","هدف افتراضي ٪"),40,0,100)}</div>
        <div data-options="people" hidden>{group('pgroup',t("Show by","العرض حسب"),[owner,month,cat])}
         {n('capacity',t('Productive hours per FTE per month','الساعات الإنتاجية لموظف متفرّغ في الشهر'),115,1,744,0.01)}
         {n('team',t('Allocated FTE','المتاح بمكافئ الدوام الكامل'),2,0.01,10000,0.01)}</div>
        <p id="ux-option-error" role="alert"></p>
    </div>'''


def dictionary(ar,ic):
    def t(a,b):return b if ar else a
    return f'''<div class="ux-row">
    <button class="ux-btn dark" id="ux-full-example">{ic('down')}{t('All dashboards · example','جميع اللوحات · مثال')}</button>
    <button class="ux-btn" id="ux-full-blank">{ic('down')}{t('Extended template','النموذج الموسّع')}</button></div>
    <p>{t('The original nine columns work on their own. Add the following groups with the extended template. Keep the column order. Leave unavailable fields empty.','تعمل الأعمدة التسعة الأصلية وحدها. أضف المجموعات التالية بالنموذج الموسّع وحافظ على ترتيب الأعمدة. اترك الحقول غير المتاحة فارغة.')}</p>
    <details class="ux-fields"><summary>{t('Extended columns and examples','الأعمدة الإضافية مع أمثلة')}</summary>
    <ul><li><bdi>agreement_id, notice_by</bdi> — {t('agreement alias and contractual notice deadline. Use only on covered orders. One supplier and one deadline per agreement. Use separate aliases for lots with different suppliers or terms. Example A04, 2027-03-15.','رمز العقد وآخر يوم للإشعار المنصوص عليه. للأوامر المغطاة فقط. مورّد واحد وموعد واحد لكل عقد. افصل رموز البنود عند اختلاف المورّدين أو الشروط. مثال A04 و2027-03-15.')}</li>
    <li><bdi>owner, effort_hours</bdi> — {t('buyer alias and actual effort for this order, 0–10,000 hours with up to two decimals. Use aliases only. Example B02, 8.50.','رمز المشتري وجهد الأمر الفعلي من صفر إلى 10,000 ساعة بمنزلتين كحد أقصى. استخدم رموزًا فقط. مثال B02 و8.50.')}</li>
    <li><bdi>local_scope, eligible_sar, verified_local_sar</bdi> — {t('Y for an in-scope order with a positive eligible amount no greater than spend. Enter only the documented contribution to that amount. A documented zero is 0. Leave missing evidence blank. Use N for excluded, NA or blank for unclassified and leave both amounts empty. Example Y, 1000, 250.','Y للأمر المشمول مع مبلغ مؤهل موجب لا يتجاوز الإنفاق. اكتب المساهمة الموثّقة في هذا المبلغ فقط. الصفر المثبت يكتب 0 ويُترك غياب الدليل فارغًا. استخدم N للمستبعد وNA أو فراغًا لغير المصنّف مع ترك المبلغين فارغين. مثال Y و1000 و250.')}</li>
    <li><bdi>event_id, method, bidders, qualified</bdi> — {t('one alias per awarded event or lot, repeated consistently across its orders. For OPEN or SELECTIVE enter distinct bidders and distinct qualifying bidders, both 1–10,000, or leave both counts empty. For DIRECT or CALLOFF leave both counts empty. Omit all four if unknown. Example S09, OPEN, 5, 3.','رمز لكل منافسة أو بند تمت ترسيته، مع تكرار القيم نفسها لأوامره. في OPEN أو SELECTIVE سجّل عدد المتنافسين المختلفين وعدد المؤهّلين من 1 إلى 10,000 أو اترك العددين فارغين. في DIRECT أو CALLOFF اترك العددين فارغين. اترك الحقول الأربعة فارغة عند الجهل بالبيانات. مثال S09 وOPEN و5 و3.')}</li></ul>
    <p>{t('Use a consistent currency, period and scope. Do not include personal details, bids, bank information or documents.','وحّد العملة والفترة والنطاق. تجنّب البيانات الشخصية والعروض والمعلومات البنكية والمستندات.')}</p></details>'''
