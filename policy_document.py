"""Lay out the policy and its adoption schedules in Microsoft Word."""
from policy_data import PAGES, CLAUSES
from operating_data import STEPS, ROLES

def build_policy(Form,lang,folder):
    ar=lang=='ar'
    form=Form(lang,'حوكمة المشتريات' if ar else 'Procurement governance','P01')
    t=form.t
    def heading(text):form.head(text,level=2,before=10)
    def note(txt):form.para(txt,10.5,'305566',before=5,after=3)
    def field_line(key,name,hint):
        p=form.para(before=7)
        form.run(p,name+'    ',11,'00645D',True)
        form.field(p,key,name,hint)
    def part(i):
        if i!=1:
            title=form.head(PAGES[i-1][ar],1,0)
            title.paragraph_format.page_break_before=True
        for n,(labels,content) in CLAUSES.items():
            if n.startswith(str(i)+'.'):
                form.head(n+'   '+labels[ar],level=2,before=9)
                form.para(content[ar],11.5 if not ar else 11,after=3)
    def matrix(widths,head,rows,code,minimum=10,pad=80):
        form.table(widths,head,rows,tag=code,min_mm=minimum,pad=pad,emphasis=True)
    form.title(t('Procurement and contracting policy','سياسة المشتريات والتعاقد'))
    form.para(t('For approval by the governing authority. Record the legal entities, limits, responsible roles and schedules before this policy takes effect.',
                'تُعرض السياسة على جهة الاعتماد. تُستكمل بيانات الجهات المشمولة وحدود الصلاحيات والمسؤوليات والجداول قبل سريانها.'),11.5,before=0,after=8)
    form.table([61,49,29,36],t(['Organisation','Policy owner','Version','Effective date'],['الجهة','مالك السياسة','الإصدار','تاريخ النفاذ']),[[None]*4],tag='meta')
    part(1)
    heading(t('Scope and approval record','النطاق وسجل الاعتماد'))
    field_line('scope',t('Entities and exclusions','الجهات والاستثناءات'),t('List covered entities, exclusions and separate rules','حدّد الجهات المشمولة والاستبعادات وقواعدها'))
    field_line('authority',t('Controlling instruments','المرجعيات الحاكمة'),t('Jurisdiction, funding terms and delegation version','النطاق النظامي وشروط التمويل ونسخة التفويض'))
    field_line('approval',t('Approval','الاعتماد'),t('Approver, authority, decision reference and date','المعتمد وصلاحيته ومرجع القرار وتاريخه'))
    field_line('term',t('Review','المراجعة'),t('Next review date, earlier triggers and superseded policy','الموعد المقبل ومحفّزات التبكير والسياسة المستبدلة'))
    part(2)
    heading(t('Authority schedule','جدول الصلاحيات'))
    note(t('Complete every row using the approved delegation. State whether each boundary includes the amount shown. Add rows for distinct risk classes. An empty cell conveys no authority.',
           'أكمل كل صف وفق التفويض المعتمد وبيّن شمول الحد للمبلغ المذكور. أضف صفوفًا لفئات المخاطر المختلفة. لا تمنح الخانة الفارغة أي صلاحية.'))
    matrix([46,48,39,42],t(['Value range and tax basis','Permitted method','Award authority','Signatory and limit'],['نطاق القيمة وأساس الضريبة','الأسلوب المسموح','صلاحية الترسية','الموقّع وحدّه']),[[None]*4 for _ in range(3)],'bands',13)
    field_line('ex',t('Exception route','مسار الاستثناء'),t('Authorising role, value cap, expiry and review body','المخوّل وحد القيمة والانتهاء وجهة المراجعة'))
    field_line('em',t('Emergency procedure','إجراء الطوارئ'),t('Procedure ID, duty contact and notice clock','مرجع الإجراء وجهة المناوبة ومهلة الإبلاغ'))
    part(3)
    heading(t('Approval before issue','اعتمادات ما قبل الطرح'))
    matrix([64,54,57],t(['Control','Required reviewer','Evidence and record owner'],['الضابط','المراجع المطلوب','الدليل ومسؤول الحفظ']),[
        [t('Specification and tests','المواصفات والاختبارات'),None,None],
        [t('Route and eligibility','الأسلوب والأهلية'),None,None],
        [t('Issue file and pricing','ملف الطرح والتسعير'),None,None]],'issue',12)
    field_line('risk',t('Specialist referral','الإحالة المتخصصة'),t('Referral triggers, lead role and approved review path','مسبّبات الإحالة والدور المسؤول ومسار المراجعة'))
    part(4)
    heading(t('Custody and challenge schedule','جدول الحفظ والاعتراض'))
    matrix([49,63,63],t(['Event','Channel and accountable role','Required timing and authority source'],['الحدث','القناة وصاحب المسؤولية','المهلة الواجبة وسندها']),[
        [t('Receipt and opening','الاستلام والفتح'),None,None],
        [t('Clarifications','الاستيضاحات'),None,None],
        [t('Award notices','إشعارات الترسية'),None,None],
        [t('Challenge and review','الاعتراض والمراجعة'),None,None]],'custody',12)
    field_line('conflict',t('Conflict declarations','إفصاحات المصالح'),t('Register owner, access limits and recusal procedure','أمين السجل وحدود الاطلاع وإجراء التنحّي'))
    part(5)
    heading(t('Contract release schedule','جدول إجازة التعاقد والبدء'))
    matrix([56,60,59],t(['Control','Evidence required to proceed','Reviewer and substitute'],['الضابط','دليل السماح بالمتابعة','المراجع والبديل']),[
        [t('Authority and terms','الصلاحية والشروط'),None,None],
        [t('Supplier verification','التحقق من المورّد'),None,None],
        [t('Operational readiness','الجاهزية التشغيلية'),None,None],
        [t('Order ceiling','سقف الأمر'),None,None]],'contract',12)
    field_line('mandate',t('Contract owner','مالك العقد'),t('Appointment rule and register of obligations','قاعدة التعيين ومرجع سجل الالتزامات'))
    part(6)
    heading(t('Settlement and exception rules','ضوابط السداد والاستثناءات'))
    note(t('Document the rule needed for each circumstance, including how to protect due dates, when to escalate and whose authority is required.',
           'دوّن القاعدة اللازمة لكل حالة، وطريقة حفظ آجال الاستحقاق ووقت التصعيد وصاحب الصلاحية المطلوب.'))
    matrix([57,61,57],t(['Circumstance','Permitted treatment and basis','Approver and evidence'],['الحالة','المعالجة المسموحة وسندها','المعتمد والدليل']),[
        [t('Partial or failed receipt','استلام جزئي أو إخفاق'),None,None],
        [t('Advance or milestone','دفعة مقدمة أو مرحلية'),None,None],
        [t('Suspected duplicate','اشتباه في تكرار'),None,None],
        [t('Disputed amount','مبلغ محل خلاف'),None,None]],'settle',12)
    field_line('remedy',t('Critical incidents','الحوادث الحرجة'),t('Immediate escalation owner and contact route','مسؤول التصعيد الفوري وقناة التواصل'))
    part(7)
    heading(t('Closure and retention schedule','جدول الإقفال والحفظ'))
    matrix([49,58,68],t(['Record or event','Control owner','Timing rule and evidence'],['السجل أو الحدث','مسؤول الضابط','القاعدة الزمنية والدليل']),[
        [t('Changes and claims','التغييرات والمطالبات'),None,None],
        [t('Renewal and notice','التجديد والإشعار'),None,None],
        [t('Handover and access','التسليم والصلاحيات'),None,None],
        [t('Final account','الحساب الختامي'),None,None],
        [t('Retention and disposal','الحفظ والإتلاف'),None,None]],'close',11)
    field_line('survive',t('Open obligations','التزامات مستمرة'),t('Residual owner and next evidence review','مسؤول المتابعة وموعد مراجعة الأدلة'))
    part(8)
    heading(t('Control ownership','توزيع مسؤولية الضوابط'))
    matrix([53,56,66],t(['Control','Owner and escalation','Required record and review cycle'],['الضابط','المسؤول والتصعيد','السجل المطلوب ودورة المراجعة']),[
        [t('Protected reporting','الإبلاغ المحمي'),None,None],
        [t('Data and incidents','البيانات والحوادث'),None,None],
        [t('AI permissions','صلاحيات الذكاء الاصطناعي'),None,None],
        [t('Sample file reviews','فحص عيّنة الملفات'),None,None]],'audit',12)
    field_line('adoption',t('Issue and training','التعميم والتدريب'),t('Effective notice, audience and confirmation record','إشعار السريان والفئة المعنية وسجل التأكيد'))
    part(9)
    form.para(t('Set a review target for each complete submission. Start on the next working day and stop when the agreed handover is recorded. Retain the original timestamps. Document and approve any suspension separately.',
                'حدّد مدة مراجعة لكل طلب مكتمل. ابدأ العدّ في يوم العمل التالي وأنهِه عند توثيق التسليم المتفق عليه. احتفظ بالأوقات الأصلية ووثّق كل إيقاف واعتماده منفصلًا.'),11,after=4)
    note(t('The suggested days below are internal examples. Record your own authorised target. Track contractual duties, bid windows, waiting periods and binding deadlines separately. Urgent risks require immediate escalation.',
           'الأيام المقترحة أمثلة داخلية. سجّل المدة المعتمدة لديك. تابع التزامات العقد ومدد تقديم العروض والتوقف والمهل الملزمة بشكل مستقل. تستوجب المخاطر العاجلة التصعيد الفوري.'))
    rows=[[s['title'][ar],str(s['days']),None,ROLES[s['roles'][-1][1]][ar]] for s in STEPS]
    form.table([61,29,33,52],t(['Review step','Example days','Agreed days','Suggested escalation'],['المرحلة','أيام مقترحة','أيام معتمدة','جهة تصعيد مقترحة']),rows,tag='sla',min_mm=8.7,pad=48,sz=10.5,centers=(1,2))
    field_line('week',t('Calendar','التقويم'),t('Working week, time zone, holidays and exceptions','أسبوع العمل والتوقيت والإجازات والاستثناءات'))
    field_line('source',t('Procedure','الإجراء'),t('Trigger, evidence and escalation reference','مرجع بداية القياس ودليله وإجراء التصعيد'))
    field_line('slaowner',t('Schedule approval','اعتماد الجدول'),t('Authority, effective version and review date','صاحب الصلاحية والإصدار الساري وتاريخ المراجعة'))
    return form.save(folder/f'policy-{lang}.docx')
