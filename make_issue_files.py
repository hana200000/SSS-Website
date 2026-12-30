"""Offline authoring for the P17 private-sector example. No authoring dependencies at site build time."""
from make_decision_files import Form,BASE,TEAL,MUTED,INK,NAVY
import re,sys,hashlib,json

FOLDER=BASE/'issue-files'

class Pack(Form):
    def __init__(self,lang,code,caption):
        self.code=code.lower()
        label='P17     /     '+code.upper()+'     /     '+caption.split(' | ')[int(lang=='ar')]
        super().__init__(lang,label,code.upper())
        self.n=0
    def local(self,s):
        if not isinstance(s,str) or ' | ' not in s:return s
        assert s.count(' | ')==1
        return s.split(' | ')[int(self.ar)]
    def line(self,title):return self.head(self.local(title),2,10)
    def page(self,title):
        self.n+=1
        v=self.local(title)
        if self.n==1:return self.title(v)
        p=self.head(v,1,0)
        p.paragraph_format.page_break_before=True
        return p
    def detail(self,s,sz=11):
        self.para(self.local(s),sz,INK,False,before=4,after=1)
    def key(self,s):
        self.para(self.local(s),11,TEAL,True,before=5,after=4,bond=True)
    def ask(self,tag,title,hint,opts=None):
        def build(p,r,c):
            self.field(p,tag,self.local(title),self.local(hint),[self.local(x) for x in opts] if opts else None)
        return build
    def grid(self,tag,widths,titles,rows,h=11,sz=10.5,pad=94,cen=()):
        titles=[self.local(x) for x in titles]
        new=[]
        for i,row in enumerate(rows):
            out=[]
            for j,v in enumerate(row):
                code=tag+str(i+1)+'x'+str(j)
                if isinstance(v,str) and v.startswith('$'):
                    z=v[1:].split('~')
                    v=self.ask(code,titles[j]+' · '+str(i+1),z[0],z[1:] or None)
                out.append(self.local(v))
            new.append(out)
        self.table(widths,titles,new,tag=tag,min_mm=h,sz=sz,pad=pad,emphasis=True,centers=cen)
    def note(self,s):
        self.para(self.local(s),10.5,MUTED,False,before=6)
    def bottom(self,s):
        self.para(self.local(s),11,TEAL,True,before=8)
    def finish(self):
        dest=FOLDER/(self.code+'-'+self.lang+'.docx')
        count=self.save(dest)
        print(dest.name,self.n,'pages',count,'fields')
        return dict(name=dest.name,pages=self.n,fields=count,sha256=hashlib.sha256(dest.read_bytes()).hexdigest())

CHOICE='$Select | اختر~Yes | نعم~No | لا'
MEET='$Select | اختر~Comply | ألتزم~Deviation | تحفّظ~Unable | لا أستطيع'
def instructions(lang):
    b=Pack(lang,'I3','Tender instructions | تعليمات المنافسة')
    b.page('Three-site pump maintenance | صيانة المضخات في ثلاثة مواقع')
    b.key('Invitation to prequalified firms   /   Technical return on pages 3 and 4 | دعوة للمنشآت المجتازة للتأهيل المسبق. يُستكمل العرض الفني في الصفحتين 3 و4.')
    b.detail('One provider will cover planned visits and 24-hour response at all three sites. The initial term is one year. The buyer may exercise one further two-year option under C3. This invitation creates no order or guaranteed volume. | يغطي مقدم خدمة واحد الزيارات المجدولة والاستجابة للطوارئ على مدار الساعة في المواقع الثلاثة. مدة العقد الأساسية سنة، وللمشتري خيار تمديد واحد لسنتين وفق C3. لا تضمن الدعوة حجم أعمال ولا تعد أمر شراء.')
    b.line('Event details for the buyer to complete | بيانات يحددها المشتري قبل الطرح')
    b.grid('event',[57,118],['Event P17 · version 3 | المنافسة P17، النسخة 3','Approved particulars | البيانات المعتمدة'],[
        ['Issuing entity | الجهة الطارحة','$Legal name and event reference | الاسم النظامي ومرجع المنافسة'],
        ['Secure submissions | تقديم العروض','$Portal and event path · separate technical and price areas | المنصة ومسار العرضين الفني والمالي المنفصلين'],
        ['Q&A and access support | الأسئلة والدعم','$Event inbox and independent outage support channel | بريد المنافسة وقناة بديلة لدعم الأعطال'],
        ['Language and file limits | اللغة وحدود الملفات','$Accepted languages, formats and maximum size | اللغات والصيغ والحجم الأقصى'],
        ['Rules and review route | القواعد والتظلّم','$Governing procedure, challenge channel and time limit | الإجراء الحاكم وقناة التظلّم والمهلة']])
    b.line('Use the portal clock in Riyadh time | المواعيد بحسب ساعة المنصة بتوقيت الرياض')
    b.grid('dates',[56,58,61],['Milestone | المحطة','Date and time | اليوم والوقت','What counts | ما يُعتد به'],[
        ['Release | فتح المنافسة',None,'Access to I3, S3, P3 and C3 | إتاحة I3 وS3 وP3 وC3'],
        ['Questions close | آخر موعد للأسئلة',None,'Receipt in event inbox | وصول السؤال عبر المنصة'],
        ['Final shared reply | آخر رد مشترك',None,'Check latest addendum | راجع آخر ملحق'],
        ['Submission closes | إغلاق التقديم',None,'Both receipts before close | إيصالان قبل الإغلاق'],
        ['Offer valid through | نهاية سريان العرض',None,'Same date for both parts | التاريخ ذاته للجزأين']],h=11)
    b.bottom('Private-sector model for adaptation. Complete the event terms, attachments and local review before issue. | نموذج للقطاع الخاص يتطلب استكمال الشروط والملاحق والمراجعة المحلية قبل الطرح.')
    b.page('How the buyer will decide | كيف يقارن المشتري العروض')
    b.key('One offer per invited entity. Quote for the full scope without alternatives. | لكل جهة مدعوّة عرض واحد يغطي النطاق كاملًا دون بدائل.')
    b.line('1   /   Keep prices separate | 1   /   فصل الأسعار')
    b.detail('Submit the signed technical return and its evidence in the technical area. Put all rates, totals and financial terms in P3 in the price area. Save both receipts. Replace or withdraw only through the portal before close. The last complete valid submission governs. | أودع الرد الفني الموقّع وأدلته في المسار الفني. ضع جميع الأسعار والإجماليات والشروط المالية في P3 بالمسار المالي. احتفظ بالإيصالين. يقتصر السحب والاستبدال على المنصة قبل الإغلاق، ويُعتد بآخر عرض كامل وصالح.')
    b.detail('Report outages to support before the deadline. Do not send bids there. A dated notice to all firms governs any extension. Late offers stay sealed pending a recorded ruling under the event rules. | أبلغ الدعم بالعطل قبل الإغلاق دون إرسال العرض إليه. يُبلّغ الجميع بأي تمديد بإشعار مؤرّخ. يبقى العرض المتأخر مختومًا حتى يُبت في أمره وفق القواعد ويُوثّق القرار.')
    b.detail('Ask through the event inbox. We share anonymised answers with all invited bidders. Only numbered addenda can amend requirements. Acknowledge each revision in the technical return. | تُرسل الأسئلة عبر المنصة ونشارك الإجابات مع جميع المدعوين دون كشف هوية السائل. لا تتغير المتطلبات إلا بملحق مرقّم. أكّد تسلّم كل نسخة في العرض الفني.')
    b.line('2   /   Pass every mandatory test | 2   /   اجتياز الشروط الإلزامية')
    b.detail('We check invitation, timely receipt, authority, declarations and validity, then test T1 to T5 on page 3. We open prices only for firms that pass. A clarification may point to timely evidence. It cannot add missing capability, change a rate or cure a material departure. | نتحقق من الدعوة وموعد الاستلام والتفويض والإقرارات والسريان، ثم نفحص الشروط من T1 إلى T5 في الصفحة 3. نفتح أسعار المجتازين فقط. يقتصر الإيضاح على دليل قُدّم في موعده، ولا يضيف قدرة ناقصة أو يغيّر سعرًا أو يعالج مخالفة جوهرية.')
    b.line('3   /   Compare the same basket in SAR before tax | 3   /   المقارنة بسلة موحّدة بالريال قبل الضريبة')
    b.grid('basis',[45,73,57],['Component | العنصر','Basis | أساس المقارنة','Treatment | المعالجة'],[
        ['Planned visits | الزيارات','12 × one visit rate including travel | 12 × سعر الزيارة شامل التنقل','Count four per site | أربع لكل موقع'],
        ['Emergency calls | الطوارئ','6 × (call rate + separate travel) | 6 × (سعر البلاغ + التنقل المنفصل)','Included travel adds zero | لا يضاف شيء للتنقل المشمول'],
        ['Parts and tax | القطع والضريبة','One shared parts allowance and separate tax | مخصص موحّد للقطع وضريبة مستقلة','Exclude both from ranking | خارج المفاضلة السعرية']],h=11)
    b.detail('We recompute line totals from unit rates. Missing, inconsistent or conditional rates go to documented review before ranking. We never fill a blank with zero or invite a new price. | نعيد حساب الإجماليات من أسعار الوحدات. يُحال السعر الناقص أو المتعارض أو المشروط للمراجعة الموثّقة قبل الترتيب. لا نعدّ الفراغ صفرًا ولا نطلب سعرًا بديلًا.')
    b.detail('The lowest compliant total ranks first. For an exact tie use the lower all-in emergency rate, then a witnessed draw under the published rules below. No award follows automatically. | يتصدر أقل عرض مستوفٍ من حيث الإجمالي. عند التساوي تُفضّل كلفة البلاغ الأقل شاملة التنقل، ثم تُجرى قرعة موثقة بحضور شهود وفق الإجراء المنشور أدناه. لا تعني النتيجة ترسية تلقائية.')
    b.grid('draw',[52,123],['Final tie procedure | آلية التعادل النهائي','Complete before release | تُحدّد قبل الطرح'],[
        ['Witnessed draw | القرعة الموثّقة','$Authority, notice, witnesses, method and record access | السند والإخطار والشهود والطريقة والاطلاع على المحضر']],h=12)
    b.page('Technical return   /   Required evidence | العرض الفني   /   الأدلة الإلزامية')
    b.key('Supplier completes both return pages. Keep these pages free of prices. | يستكمل المورد صفحتَي الرد دون أي أسعار.')
    b.grid('idtech',[54,61,60],['Bidder legal name | اسم مقدم العرض','Registration and country | التسجيل والدولة','Offer reference · date | مرجع العرض وتاريخه'],[[None,None,None]],h=10)
    b.line('Commitment and proof | الالتزام والدليل')
    b.detail('Cite a file, page and fact for every test. Redact personal numbers and access codes. Disclose changes since qualification. | أشر لكل شرط إلى المرفق والصفحة وموضع الدليل. لا تكفي عبارة «ألتزم». أرفق سجلات مناوبة منقّحة دون أرقام شخصية أو رموز دخول. اذكر أي تغيير منذ التأهيل.')
    b.grid('test',[17,78,31,49],['Test | الرمز','All of the following | المتطلب الإلزامي','Response | الموقف','File, page and fact | الملف والصفحة والدليل'],[
        ['T1','Cover A, B and C at all hours. Show night shifts and named subcontractors by legal entity. | تغطية المواقع الثلاثة في كل الأوقات مع مناوبات الليل والأسماء النظامية للمقاولين من الباطن.',MEET,None],
        ['T2','Accept both clocks from logging. Show a sample trace with arrival and witnessed restoration. | قبول المؤقتين من تسجيل البلاغ وتقديم مثال يبيّن الوصول واستعادة التشغيل بحضور الشاهد.',MEET,None],
        ['T3','Provide the planned visit, safe work and witnessed restart procedure against S3. | إرفاق آلية الزيارة والعمل الآمن واختبار إعادة التشغيل بحضور الشاهد وفق S3.',MEET,None],
        ['T4','Show a viable backup if the main depot or night escort fails. State how you will test it. | إثبات بديل فعلي عند تعطل المستودع أو المرافقة الليلية وبيان طريقة اختباره.',MEET,None],
        ['T5','Accept the mandatory scope and C3 duties. List any qualifications on page 4. | قبول النطاق الإلزامي وواجبات C3 وتدوين أي تحفظ في الصفحة 4.',MEET,None]],h=16,sz=10.5,pad=72)
    b.line('Coverage since prequalification | التغطية منذ التأهيل')
    b.grid('sub',[57,59,59],['Provider and duty | المنشأة والمهمة','Sites and shifts | المواقع والمناوبات','Changes and evidence | التغييرات والدليل'],[[None,None,None],[None,None,None]],h=10,pad=65)
    b.note('Identify shared depots and common dispatch providers here. Attach continuation rows with the bid reference. | اذكر المستودعات المشتركة ومقدمي خدمات التوجيه المشتركين هنا. أرفق أي صفوف إضافية بمرجع العرض.')
    b.page('Technical return   /   Declarations | العرض الفني   /   الإقرارات')
    b.key('Use the same legal entity and offer reference in both parts. | استخدم الاسم النظامي ومرجع العرض نفسيهما في الجزأين.')
    b.grid('decref',[88,87],['Legal entity and offer reference | اسم المنشأة ومرجع العرض','Authorised contact and business channel | المفوّض وقناة التواصل الرسمية'],[[None,None]],h=10)
    b.line('Confirm the record | تأكيد الإقرارات')
    b.grid('declare',[93,27,55],['Declaration | الإقرار','Confirm | تأكيد','Evidence or explanation | الدليل أو التوضيح'],[
        ['I can bind the bidder for the stated validity period. | لدي تفويض بإلزام المنشأة طوال سريان العرض.',CHOICE,None],
        ['I have reviewed all four schedules and every addendum. List their revisions. | راجعت الوثائق الأربع وكل ملحق صادر. أدرج أرقام النسخ.',CHOICE,None],
        ['We bid independently and disclosed conflicts, related parties and inducements. | أعددنا العرض باستقلالية وأفصحنا عن أي تعارض أو أطراف ذات صلة أو حوافز.',CHOICE,None],
        ['We accept responsibility for subcontractors and can prove all approvals. | نتحمل مسؤولية مقاولي الباطن ويمكننا إثبات جميع الموافقات المطلوبة.',CHOICE,None]],h=13,pad=63)
    b.line('Exceptions and integrity disclosures | التحفظات وإفصاحات النزاهة')
    b.detail('List S3 or C3 departures and effects, or write “None”. For sensitive disclosures use the secure channel and cite only the reference here. | سجّل كل تحفّظ على S3 أو C3 وأثره. اكتب «لا يوجد» عند انتفاء التحفظ. استخدم القناة الآمنة المحددة للإفصاحات الحساسة ودوّن هنا مرجع الإفصاح فقط.')
    b.grid('exception',[40,77,58],['Clause or topic | البند أو الموضوع','Departure or reference | التحفظ أو المرجع','Operational effect | الأثر التشغيلي'],[[None,None,None],[None,None,None]],h=10,pad=72)
    b.line('Authorised attestation | إقرار المفوّض')
    b.detail('To the best of my knowledge this return is complete and accurate. I will promptly disclose any material change through the stated channel. | أقرّ باكتمال الرد ودقته حسب علمي، وألتزم بالإبلاغ الفوري عن أي تغيير جوهري عبر القناة المحددة.')
    b.grid('sign',[64,62,49],['Name and capacity | الاسم والصفة','Signature or e-sign reference | التوقيع أو مرجعه الإلكتروني','Date and time | التاريخ والوقت'],[[None,None,None]],h=11)
    return b.finish()

def scope(lang):
    b=Pack(lang,'S3','Service specification | مواصفات الخدمة')
    b.page('What the service must deliver | نتائج الخدمة المطلوبة')
    b.key('Maintain circulation across three sites. Keep one tested spare at A available for authorised use. | استمرارية تدوير المياه في ثلاثة مواقع مع إبقاء مضخة احتياطية مجرّبة في الموقع أ للاستخدام المصرّح به.')
    b.detail('The buyer’s workshop order covers workshop repairs only. This scope covers field diagnosis, planned maintenance, emergency attendance and restoration. Include labour, normal tools, testing and reports in the relevant P3 rate. | يقتصر أمر الورشة الحالي على الإصلاح داخلها. يشمل هذا النطاق التشخيص الميداني والصيانة المجدولة والاستجابة الطارئة واستعادة التشغيل. يشمل سعر P3 المعني العمالة والأدوات المعتادة والاختبار والتقارير.')
    b.line('Site register to complete before release | سجل المواقع ويُستكمل قبل الطرح')
    b.grid('sites',[24,50,49,52],['Site | الموقع','Asset register, count and duty | سجل الأصول والعدد والتشغيل','Location zone and access window | منطقة الموقع وفترة الدخول','Acceptance limits and source | حدود القبول ومرجعها'],[
        ['A | أ',None,None,None],['B | ب',None,None,None],['C | ج',None,None,None]],h=17)
    b.note('Attach anonymised data sheets and rated operating limits. Give all invited firms the same access to restricted details through an approved channel. Keep gate codes and personal numbers out of the bid. | أرفق المواصفات المنقّحة وحدود التشغيل المعتمدة. أتح المعلومات المقيّدة للمدعوين بالتساوي عبر قناة معتمدة. لا تُدرج رموز الدخول أو الأرقام الشخصية في العروض.')
    b.line('Service units and boundaries | وحدات الخدمة وحدودها')
    b.grid('units',[42,80,53],['Unit | الوحدة','Included | المشمول','Boundary | الحد الفاصل'],[
        ['Site visit | زيارة موقع','All listed assets at one site, four visits per site per year, normally quarterly. | كل الأصول المدرجة في الموقع. أربع زيارات سنويًا لكل موقع، بواقع زيارة كل ربع سنة عادةً.','One accepted report per site. Travel included. | تقرير مقبول لكل موقع، والتنقل مشمول.'],
        ['Emergency | حالة طارئة','One logged incident at one site, any shift, through restoration and report. | بلاغ مسجّل في موقع واحد في أي مناوبة حتى استعادة التشغيل والتقرير.','Return trips for the same fault stay on one ticket. | زيارات المتابعة للعطل نفسه ضمن البلاغ ذاته.'],
        ['Parts | قطع الغيار','Use the approved spare or obtain written parts authority first. | استخدام الاحتياطي المعتمد أو الحصول مسبقًا على إذن خطي للقطع.','Workshop overhaul and capital replacement excluded. | لا يشمل العمرة داخل الورشة ولا الإحلال الرأسمالي.']],h=18)
    b.bottom('Do not bill an emergency call for correcting a failed visit. Stop unsafe work and escalate immediately. | لا يُحتسب تصحيح الزيارة غير المقبولة بلاغ طوارئ. يُوقف العمل غير الآمن ويُصعّد فورًا.')
    b.page('Two independent service clocks | مؤقتان مستقلان لقياس الخدمة')
    b.key('Both start when the service desk logs a priority loss of circulation. Dispatch time never resets either clock. | يبدأ المؤقتان حين يسجّل مكتب الخدمة بلاغًا ذا أولوية عن توقف التدوير. لا يغيّر وقت التوجيه بداية أيٍّ منهما.')
    b.grid('metrics',[40,35,56,44],['Measure | المؤشر','Limit | الحد','Recorded end | نهاية القياس','Evidence | الدليل'],[
        ['Attendance | الوصول','≤ 120 min | 120 دقيقة فأقل','Qualified team arrives at agreed entry point. | وصول فريق مؤهّل إلى نقطة الدخول المتفق عليها.','Entry log and ticket | سجل الدخول والبلاغ'],
        ['Restoration | الاستعادة','≤ 480 min | 480 دقيقة فأقل','Witness confirms stable service within agreed limits. | الشاهد يؤكد استقرار الخدمة ضمن الحدود المتفق عليها.','Test trace and sign-off | نتيجة الاختبار والاعتماد']],h=20)
    b.detail('Coverage runs 24 hours every day. Use elapsed minutes in Riyadh time, including dates across midnight. Retain source timestamps and amendments. Missing times require investigation. A timely restart cannot erase a late arrival. | التغطية على مدار الساعة كل يوم. تُحسب الدقائق المنقضية بتوقيت الرياض ويُسجّل التاريخ عند عبور منتصف الليل. تُحفظ الأوقات الأصلية وتعديلاتها. يُحقق في الوقت المفقود، ولا تمحو سرعة الاستعادة تأخر الوصول.')
    b.line('When a gate is closed at night | عند تعذّر الدخول ليلًا')
    b.detail('The buyer provides an escort at every site. The supplier alerts the service desk from the agreed entry point. If the duty escort does not answer, the desk activates the independent backup and logs both attempts. Never bypass a gate or permit. | يوفّر المشتري مرافقًا في كل موقع. يبلغ المورد مكتب الخدمة من نقطة الدخول المحددة. عند تعذّر التواصل مع المناوب يفعّل المكتب البديل المستقل ويسجّل المحاولتين. لا يجوز تجاوز البوابة أو متطلبات التصريح.')
    b.detail('Record the gross elapsed time. Refer claimed buyer delays, force majeure or safety stops to the contract manager with evidence. Only a written decision under C3 can change the remedy. Keep the original performance record. | يُسجل الزمن الإجمالي. تُرفع مطالبات تأخّر المشتري أو القوة القاهرة أو التوقف للسلامة لمدير العقد بالأدلة. لا يتغير الجزاء إلا بقرار خطي وفق C3 مع حفظ سجل الأداء الأصلي.')
    b.line('Incident trace   /   one copy per event | سجل الحالة   /   نسخة لكل بلاغ')
    b.grid('clock',[49,42,39,45],['Ticket, site and cause | البلاغ والموقع والسبب','Logged · date/time | التسجيل وتاريخه','Dispatch | التوجيه','Source or fallback log | المصدر أو السجل البديل'],[[None,None,None,None]],h=14)
    b.grid('ended',[47,45,34,49],['End point | نقطة النهاية','Date and time | التاريخ والوقت','Minutes | الدقائق','Result and proof | النتيجة والدليل'],[
        ['Attendance | الوصول',None,None,None],['Restoration | الاستعادة',None,None,None]],h=12)
    b.note('If the system is offline, use the numbered duty log, preserve the original time and reconcile when restored. | عند تعطل النظام يُستخدم سجل المناوبة المرقّم ويُحفظ وقت التسجيل الأصلي وتُطابق البيانات بعد عودة النظام.')
    b.page('From fieldwork to acceptance | من التنفيذ الميداني إلى القبول')
    b.key('The supplier records performance. The buyer’s technical witness verifies it. Only the authorised receiver posts acceptance. | يوثّق المورد التنفيذ ويتحقق منه الشاهد الفني لدى المشتري. يسجّل القبول مسؤول الاستلام المفوّض وحده.')
    b.line('Before the first visit | قبل الزيارة الأولى')
    b.detail('Confirm current qualifications, the approved safe system of work, permit and stop authority, isolation responsibilities, recovery plan and site contacts. Pass a night dispatch test including the alternate escort and backup dispatch path at each site. Hold any site that fails. | تحقق من المؤهلات السارية ونظام العمل الآمن والتصاريح وصلاحية الإيقاف ومسؤوليات العزل وخطة التعافي وقنوات المواقع. اختبر الاستجابة الليلية والمرافق البديل ومسار التوجيه الاحتياطي بكل موقع. علّق بدء الخدمة في الموقع الذي لم يجتز الاختبار.')
    b.line('Visit report   /   submit by the next working day | محضر الزيارة   /   يُسلّم بحلول يوم العمل التالي')
    b.grid('job',[60,52,63],['Order, line and site | الأمر والبند والموقع','Visit time and team | وقت الزيارة والفريق','Permit and equipment IDs | التصريح ومعرّفات المعدات'],[[None,None,None]],h=13)
    b.grid('visit',[67,54,54],['Evidence to attach | الدليل المطلوب','Reference and reading | المرجع والقراءة','Observer and finding | الشاهد والنتيجة'],[
        ['Before-work condition and approved limits | حالة الأصل قبل العمل والحدود المعتمدة',None,None],
        ['Tasks, authorised parts and serial numbers | الأعمال والقطع المعتمدة وأرقامها',None,None],
        ['Restart readings, duration and stability | قراءات إعادة التشغيل والمدة والاستقرار',None,None],
        ['Safe handback, waste and open risks | التسليم الآمن والمخلفات والمخاطر القائمة',None,None]],h=14)
    b.line('Decision by order line | قرار الاستلام لكل بند')
    b.detail('Accept only if evidence is complete and the witnessed restart meets every site limit. If it fails, open a defect, state interim cover and set a retest. Attendance or silence alone gives no acceptance. | لا يُقبل البند إلا باكتمال الإثبات واجتياز اختبار التشغيل بحضور الشاهد ضمن كل الحدود. عند الإخفاق يُفتح محضر عيب ويُحدّد البديل المؤقت وموعد إعادة الاختبار. الحضور وحده أو عدم الرد لا يعنيان القبول.')
    b.grid('result',[54,63,58],['Receiver decision | قرار المستلم','Witness, time and evidence | الشاهد والوقت والدليل','Receiver and receipt ID | المستلم ومرجع الاستلام'],[
        ['$Choose status | اختر الحالة~Accepted | مقبول~Pending retest | بانتظار إعادة الاختبار~Rejected | مرفوض',None,None]],h=14)
    b.grid('repair',[56,60,59],['Defect and interim cover | العيب والتغطية المؤقتة','Owner and retest due | المسؤول وموعد الإعادة','Retest result and sign-off | النتيجة والاعتماد'],[[None,None,None]],h=14)
    return b.finish()

def pricing(lang):
    b=Pack(lang,'P3','Financial return | العرض المالي')
    b.page('Price the same service at all sites | تسعير موحّد للمواقع الثلاثة')
    b.key('Supplier return   /   Upload both pages to the price area only. | نموذج المورد   /   تُرفع الصفحتان في المسار المالي فقط.')
    b.grid('priceid',[62,60,53],['Legal entity | اسم المنشأة النظامي','Offer reference and date | مرجع العرض وتاريخه','Valid through | ساري حتى'],[[None,None,None]],h=12)
    b.line('1   /   Unit rates in Saudi riyals before tax | 1   /   أسعار الوحدات بالريال السعودي قبل الضريبة')
    b.detail('Use one positive rate per visit and per call across all shifts. Quote up to two decimal places. Include labour, response, normal tools, testing, reporting and overhead. No separate minimum fee or night premium. | أدخل سعرًا موجبًا لكل زيارة ولكل بلاغ يسري في جميع المناوبات، بحد أقصى منزلتين عشريتين. يشمل السعر العمالة والاستجابة والأدوات المعتادة والاختبار والتقارير والمصاريف العامة بلا حد أدنى مستقل أو بدل ليلي.')
    b.grid('rates',[20,68,41,46],['Line | البند','Unit | الوحدة','SAR per unit | ريال للوحدة','Reference or note | المرجع أو الملاحظة'],[
        ['V','One site visit including travel | زيارة موقع شاملة التنقل',None,None],
        ['C','One incident through restoration | بلاغ واحد حتى الاستعادة',None,None],
        ['T','Travel once per incident | التنقل مرة لكل بلاغ',None,'$Select | اختر~Included | مشمول~Separate | منفصل']],h=13)
    b.detail('For T, choose “Included” and enter 0 if travel is in C. Otherwise choose “Separate” and enter a positive amount. Do not leave T empty. Include repeat trips for that incident in the same price. | في البند T اختر «مشمول» وأدخل صفرًا إن كان التنقل ضمن C، أو اختر «منفصل» وأدخل مبلغًا موجبًا. لا تتركه فارغًا. يشمل السعر تكرار الرحلة للبلاغ نفسه.')
    b.line('2   /   Evaluated total | 2   /   الإجمالي الخاضع للمفاضلة')
    b.grid('total',[48,73,54],['Calculation | الاحتساب','Quantity and rate | الكمية والسعر','SAR before tax | ريال قبل الضريبة'],[
        ['Planned | المجدول','12 visits × V | 12 زيارة × V',None],
        ['One emergency | البلاغ الواحد','C + T | مجموع C وT',None],
        ['All emergencies | كل البلاغات','6 calls × (C + T) | 6 بلاغات × مجموع C وT',None],
        ['Basket | السلة','Planned + all emergencies | المجدول وكل البلاغات',None]],h=11)
    b.bottom('Show the full total. Do not add the one-call subtotal twice. The quantities compare bids and do not guarantee orders. | أظهر الإجمالي كاملًا. لا تضف سعر البلاغ الواحد مرة أخرى. الكميات للمقارنة ولا تضمن أوامر شراء.')
    b.page('Costs outside the ranking | التكاليف خارج المفاضلة')
    b.key('The buyer completes the first row before issue. The supplier completes the rest. | يستكمل المشتري الصف الأول قبل الطرح ويستكمل المورد باقي الحقول.')
    b.grid('cap',[46,51,78],['Common allowance | مخصص موحّد','Annual cap before tax | السقف السنوي قبل الضريبة','Authority before use | الموافقة المسبقة'],[
        ['Replacement parts | قطع الغيار','$SAR amount | المبلغ بالريال','$Approver role and order route | صفة المفوّض ومسار الأمر']],h=13)
    b.detail('This is a shared ceiling for all sites. Only approved, used and evidenced parts qualify at documented net cost without markup. Return unused stock as directed, credit rebates and disclose related-party supply. Unused allowance is never invoiced. | السقف موحّد للمواقع كافة. لا تُستحق إلا القطع المعتمدة والمستخدمة والمثبتة بصافي التكلفة الموثّقة دون هامش. تُعاد القطع غير المستخدمة حسب التوجيه وتُخصم الحسومات ويُكشف أي توريد من طرف ذي صلة. لا يُفوتر الرصيد غير المستخدم.')
    b.line('3   /   Tax reconciliation for the comparison basket | 3   /   مطابقة ضريبة سلة المقارنة')
    b.detail('Repeat the pre-tax basket from page 1. Give the applicable tax basis and any supporting reference. Show split treatments on an attachment. The buyer will verify the tax position separately. | انقل سلة الصفحة الأولى قبل الضريبة. بيّن أساس المعالجة الضريبية ومرجعها. أرفق تفصيلًا عند اختلاف المعاملة، ويتحقق المشتري منها على حدة.')
    b.grid('tax',[46,45,38,46],['Basket before tax | السلة قبل الضريبة','Basis and rate | الأساس والنسبة','Tax amount | الضريبة','Total with tax | شامل الضريبة'],[[None,None,None,None]],h=15)
    b.line('4   /   Price commitment | 4   /   الالتزام المالي')
    b.detail('We accept the parts mechanism and pricing units above. We have disclosed all qualifications in the technical return without stating prices there. Any future review follows clause 10 of C3. No adjustment applies to existing orders. | نقبل آلية القطع ووحدات التسعير أعلاه. أفصحنا عن التحفظات في الرد الفني دون ذكر الأسعار فيه. تخضع أي مراجعة لاحقة للبند 10 من C3 ولا تعدّل الأوامر القائمة.')
    b.grid('pricecert',[56,61,58],['Offer reference | مرجع العرض','Tax evidence reference | مرجع الإثبات الضريبي','Financial attachments | المرفقات المالية'],[[None,None,None]],h=12)
    b.grid('pricesign',[55,65,55],['Name and capacity | الاسم والصفة','Signature or e-sign reference | التوقيع أو مرجعه','Date and time | التاريخ والوقت'],[[None,None,None]],h=14)
    b.note('Check the signed legal name, validity date, travel selection and both receipts against I3. Do not include bank instructions in the bid. | طابق الاسم النظامي والسريان وخيار التنقل والإيصالين مع I3. لا ترفق تعليمات مصرفية بالعرض.')
    return b.finish()

def contract(lang):
    b=Pack(lang,'C3','Draft service agreement | مسودة عقد الخدمة')
    b.page('Pump service agreement | عقد خدمات صيانة المضخات')
    b.key('Private-sector working draft   /   Adapt, obtain local legal review and complete all schedules before use. | مسودة عمل للقطاع الخاص. يلزم تكييفها ومراجعتها قانونيًا محليًا واستكمال ملاحقها قبل الاستخدام.')
    b.line('1   /   Parties and authority | 1   /   الطرفان والصلاحية')
    b.grid('parties',[37,69,69],['Particulars | البيان','Buyer | المشتري','Supplier | المورد'],[
        ['Legal entity | الاسم النظامي',None,None],
        ['Registration | القيد',None,None],
        ['Legal address | العنوان الرسمي',None,None],
        ['Authority record | سند التفويض',None,None]],h=11)
    b.detail('The supplier will provide field maintenance and emergency restoration at the three S3 sites. The buyer will provide site access and pay for accepted work under authorised orders. Only the officers identified in the authority schedule may bind either party. | يقدّم المورد الصيانة الميدانية وخدمة الاستعادة الطارئة في مواقع S3 الثلاثة. يتيح المشتري الدخول ويدفع قيمة الأعمال المقبولة بموجب أوامر معتمدة. يقتصر إلزام كل طرف على المفوّضين في جدول الصلاحيات.')
    b.line('2   /   Effective date and term | 2   /   النفاذ والمدة')
    b.detail('The initial term is one calendar year. A single further two-year option requires a timely written exercise notice under clause 12, confirmed authority and funding. There is no automatic renewal. | المدة الأساسية سنة ميلادية. يتطلب خيار التمديد لمرة واحدة لسنتين إشعارًا خطيًا في موعده وفق البند 12 مع ثبوت الصلاحية والتمويل. لا يتجدد العقد تلقائيًا.')
    b.grid('term',[55,59,61],['Effective date | تاريخ النفاذ','Initial term | المدة الأساسية','Option dates if exercised | تواريخ التمديد عند تفعيله'],[
        ['$Date and conditions | التاريخ والشروط','$1 Jan to 31 Dec · year | من 1 يناير إلى 31 ديسمبر، السنة','$From and through | من تاريخ وإلى تاريخ']],h=13)
    b.line('3   /   Priority and bilingual control | 3   /   ترتيب الوثائق وضبط اللغتين')
    b.detail('Mandatory law applies. Resolve inconsistencies in this order, subject to that law. A later signed amendment controls only what it expressly changes. An order cannot vary this agreement. Refer unresolved conflicts before performing affected work. | تسري الأحكام النظامية الآمرة. مع مراعاتها تُحل التعارضات بالترتيب أدناه. لا يَسري التعديل الموقّع اللاحق إلا على ما غيّره صراحةً. لا يعدّل أمر الشراء العقد. تُرفع التعارضات القائمة قبل تنفيذ العمل المتأثر.')
    b.grid('priority',[67,59,49],['Order of priority | ترتيب الأولوية','Signed revision register | سجل النسخ الموقّعة','Governing language | اللغة الحاكمة'],[
        ['Agreement, S3, P3, accepted technical offer | العقد ثم S3 ثم P3 ثم العرض الفني المقبول','$References and dates | المراجع والتواريخ','$Language | حدّد اللغة']],h=13)
    b.page('Orders and service obligations | الأوامر والتزامات الخدمة')
    b.line('4   /   Authorised work only | 4   /   العمل المصرّح به')
    b.detail('An officer issues each order against available funds and the signed ceiling. Each order gives site, asset, quantity, rate, limit, acceptance test and named receiver. Before go-live, agree how the duty officer releases a capped order at the time of logging. Ensure continuous authority and backup. Escalate any shortfall immediately. | يصدر المفوّض كل أمر ضمن التمويل والسقف الموقّع ويحدّد فيه الموقع والأصل والكمية والسعر والحد واختبار القبول والمستلم. قبل التشغيل يتفق الطرفان على آلية إصدار المناوب أمرًا بسقف محدد عند تسجيل البلاغ. تُضمن استمرارية التفويض والبديل ويُصعّد أي نقص فورًا.')
    b.grid('limits',[61,56,58],['Annual limit · SAR pre-tax | السقف السنوي قبل الضريبة','Parts within limit | مخصص القطع ضمن السقف','Emergency instruction | تفويض الطوارئ'],[
        ['$Amount including parts | المبلغ بالريال شامل القطع','$Amount per P3 | المبلغ حسب P3','$Officer, limit and backup | المناوب والسقف والبديل']],h=13)
    b.line('5   /   Access, safety and workforce | 5   /   الدخول والسلامة والكوادر')
    b.detail('The buyer supplies the site information, permits under its control and both escort routes. The supplier provides qualified personnel, a tested independent dispatch alternative and approved work procedures. Both parties stop unsafe work and escalate. Authorised personnel control restart. | يوفّر المشتري بيانات الموقع والتصاريح الواقعة ضمن صلاحياته ومساري المرافقة. يوفّر المورد كوادر مؤهلة وبديل توجيه مستقلًا مجرّبًا وإجراءات معتمدة. يوقف الطرفان العمل غير الآمن ويصعّدان الأمر. لا يأذن بإعادة التشغيل إلا المختصّ المفوّض.')
    b.line('6   /   Subcontractors and continuity | 6   /   مقاولو الباطن واستمرارية الخدمة')
    b.detail('Obtain written approval before subcontracting or replacing a critical provider. The supplier remains responsible for performance, data and safety. Disclose shared dispatch dependencies. Demonstrate alternate cover before mobilisation and after each material change. | تُشترط الموافقة الخطية قبل التعاقد من الباطن أو استبدال مقدم خدمة حرج. يبقى المورد مسؤولًا عن الأداء والبيانات والسلامة ويفصح عن موارد التوجيه المشتركة. يُثبت البديل قبل بدء الخدمة وبعد كل تغيير جوهري.')
    b.line('7   /   Independent emergency deadlines | 7   /   مهلتان مستقلتان للطوارئ')
    b.key('Both clocks start when the service desk logs the priority incident in Riyadh time. | يبدأ احتساب المهلتين عند تسجيل مكتب الخدمة للبلاغ ذي الأولوية بتوقيت الرياض.')
    b.detail('Attend the S3 entry point within 120 minutes and restore witnessed stable service within 480 minutes. The limits apply at all hours. Dispatch, access delays and repeat trips do not reset either clock. Record each result separately under S3 and refer relief claims under clause 11. | يصل الفريق إلى نقطة الدخول المحددة في S3 خلال 120 دقيقة ويستعيد استقرار الخدمة بحضور الشاهد خلال 480 دقيقة. تسري المهلتان دائمًا ولا يعاد احتسابهما عند التوجيه أو تأخر الدخول أو تعدد الرحلات. توثّق النتيجتان منفصلتين وفق S3 وتُدرس طلبات الإعفاء وفق البند 11.')
    b.page('Acceptance, payment and changes | القبول والسداد والتعديلات')
    b.line('8   /   Evidence and defects | 8   /   الإثبات والعيوب')
    b.detail('Provide the S3 report by the next working day. The receiver records each line as accepted, pending retest or rejected with reasons. Notify defects under clause 12. Correct supplier defects without extra charge and repeat the witnessed test. Silence does not waive a defect. | يُسلّم محضر S3 بحلول يوم العمل التالي. يسجّل المستلم لكل بند القبول أو انتظار الإعادة أو الرفض مع السبب. تُبلّغ العيوب وفق البند 12. يعالج المورد العيوب المنسوبة إليه دون مقابل إضافي ويعيد الاختبار بحضور الشاهد. لا يُعد السكوت تنازلًا عن العيب.')
    b.grid('defect',[56,58,61],['Review period | مهلة الفحص','Correction and retest | المعالجة والإعادة','Warranty and escalation | الضمان والتصعيد'],[
        ['$Days and starting event | الأيام وبدء المهلة','$Limit by severity | المهلة بحسب الخطورة','$Period, scope and contact | المدة والنطاق والجهة']],h=12)
    b.line('9   /   Price and payment | 9   /   السعر والسداد')
    b.detail('Use the signed P3 rates in SAR. Count travel once. Order parts within the common cap at evidenced net cost. State applicable taxes separately. Each invoice identifies order lines, accepted quantities, prior claims and tax evidence. The buyer explains disputed lines promptly. Preserve original due dates and release undisputed sums separately only as permitted. | تسري أسعار P3 الموقّعة بالريال ويُحتسب التنقل مرة واحدة. تُطلب القطع ضمن السقف بصافي التكلفة المثبتة. تُفصل الضرائب وتُبيّن الفاتورة بنود الأمر والكميات المقبولة والمطالبات السابقة والإثبات الضريبي. يوضّح المشتري البنود المتنازع عليها فورًا ويحفظ مواعيد الاستحقاق الأصلية ويفصل سداد غير المتنازع عليه حين يُسمح بذلك.')
    b.grid('invoice',[59,57,59],['Receipt and due date rule | الاستلام وبدء الاستحقاق','Dispute deadline | مهلة الاعتراض','Partial payment | السداد الجزئي'],[
        ['$Channel, trigger and days | القناة والشرط والأيام','$Time and correction path | المهلة ومسار التصحيح','$Conditions or restriction | الشروط أو القيود']],h=13)
    b.line('10   /   Prospective rate review | 10   /   مراجعة الأسعار المستقبلية')
    b.detail('Only planned visits qualify. Multiply the base visit rate by 40% of the change in the agreed index, measured as review value divided by base value minus one. Apply the agreed floor and cap to that percentage change in the rate. Add the resulting signed adjustment to the base rate. Round once to two decimals. | تخص المراجعة الزيارات المجدولة فقط. اقسم قراءة المراجعة على قراءة الأساس واطرح واحدًا، ثم خذ 40٪ من الناتج. طبّق الحدين على نسبة تغير السعر. اضرب النسبة في سعر الزيارة الأساسي وأضف الفرق الموجب أو السالب إليه. قرّب مرة واحدة إلى منزلتين.')
    b.grid('index',[63,58,54],['Index, series and months | المؤشر والسلسلة والشهران','Review and fallback | الموعد والبديل','Floor and cap | الحدان الأدنى والأعلى'],[
        ['$Publisher, base and review | الناشر والأساس والمراجعة','$Window, revisions and rebasing | المهلة والتنقيح وتغيير الأساس','$Rate limits and evidence | حدود التغيّر والدليل']],h=13)
    b.note('Hold changes until both parties sign and funding is confirmed. Existing orders stay at their original rates. An unavailable or inconsistent series requires agreement before use. | يُعلّق التعديل إلى توقيع الطرفين وتأكيد التمويل. تبقى الأوامر القائمة بأسعارها. يلزم الاتفاق قبل استخدام سلسلة بديلة أو غير متسقة.')
    b.page('Remedies, notices and safeguards | المعالجة والإشعارات والضوابط')
    b.line('11   /   Remedies and relief | 11   /   المعالجة والإعفاء')
    b.detail('Send the incident log and proposed finding to the other party for factual correction. Preserve gross times. Record a reasoned decision on each missed limit. Apply only the agreed remedy after review and avoid double recovery for the same loss. | يُرسل سجل البلاغ والنتيجة المقترحة للطرف الآخر لتصحيح الوقائع. تُحفظ الأزمنة الإجمالية ويصدر قرار مسبّب بشأن كل تجاوز. يقتصر الجزاء على المتفق عليه بعد المراجعة دون تعويض مزدوج عن الخسارة ذاتها.')
    b.detail('For buyer delay, unsafe conditions or a defined event beyond control, promptly notify the cause, affected obligation, mitigation, evidence and expected recovery. Relief is limited to the proven effect under the signed schedule. Continue unaffected duties. | عند تأخر المشتري أو خطر السلامة أو وقوع حدث محدد خارج السيطرة، يُبلّغ فورًا بالسبب والالتزام المتأثر والتخفيف والدليل وموعد التعافي. يقتصر الإعفاء على الأثر المثبت وفق الملحق الموقّع وتستمر الالتزامات الأخرى.')
    b.grid('remedy',[46,67,62],['Event | الحالة','Measure and response | القياس والإجراء','Limit and escalation | الحد والتصعيد'],[
        ['Late attendance | تأخر الوصول',None,None],
        ['Late restoration | تأخر الاستعادة',None,None],
        ['Relief claim | طلب الإعفاء','$Events, notice and reviewer | الحالات والإبلاغ والمراجع','$Long-stop and exit | المهلة القصوى والخروج']],h=12)
    b.line('12   /   Option and formal notices | 12   /   التمديد والإشعارات الرسمية')
    b.detail('Serve notices through the channels below. Keep proof of receipt in Riyadh time. For an initial term ending 31 December, the supplier must receive the buyer’s option or non-renewal notice by 30 September of that year. If receipt is uncertain, escalate immediately. Silence does not exercise the option. | تُرسل الإشعارات عبر القنوات أدناه ويُحفظ دليل الاستلام بتوقيت الرياض. إذا انتهت المدة الأساسية في 31 ديسمبر، وجب أن يتسلم المورد إشعار المشتري بالتمديد أو عدم التجديد بحلول 30 سبتمبر من العام نفسه. يُصعّد الشك في الاستلام فورًا، ولا يفعّل السكوت الخيار.')
    b.grid('notice',[57,58,60],['Buyer notice channel | قناة المشتري','Supplier notice channel | قناة المورد','Receipt and fallback | إثبات الاستلام والبديل'],[
        ['$Address and authorised role | العنوان وصفة المفوّض','$Address and authorised role | العنوان وصفة المفوّض','$Cut-off, holidays and failure | الساعة والعطلات والتعذر']],h=14)
    b.line('13   /   Records, confidentiality and access | 13   /   السجلات والسرية والصلاحيات')
    b.detail('Limit information and access to approved uses and personnel. Protect service logs and allow scoped audit. Report incidents through the agreed channel, preserve evidence and revoke access on exit. No onward transfer or use in external AI services without written permission and required safeguards. | تُقصر البيانات والصلاحيات على الأغراض والأشخاص المعتمدين، وتُحمى السجلات ويتاح التدقيق المحدد. تُبلّغ الحوادث عبر القناة المتفق عليها ويُحفظ الدليل ويُلغى الدخول عند الخروج. يُمنع النقل للغير أو الاستخدام في خدمات ذكاء اصطناعي خارجية دون إذن خطي وضوابط لازمة.')
    b.grid('data',[62,56,57],['Data and IP schedule | ملحق البيانات والملكية','Incident route and time | مسار البلاغ ومهلته','Retention and deletion | الاحتفاظ والحذف'],[[None,None,None]],h=12)
    b.page('Liability, handover and execution | المسؤولية والتسليم والتوقيع')
    b.line('14   /   Liability and insurance | 14   /   المسؤولية والتأمين')
    b.detail('Attach the approved risk schedule allocating third-party claims, property damage, loss of service and indemnity defence. State exclusions, exceptions and required cover explicitly. Keep insurance evidence current. | يُرفق ملحق المخاطر المعتمد لتوزيع مسؤولية مطالبات الغير وأضرار الممتلكات وتوقف الخدمة والدفاع في مطالبات التعويض. تُحدّد الاستثناءات وحدود انطباقها والتغطية صراحةً، وتُحدّث إثباتات التأمين.')
    b.grid('liability',[58,57,60],['Liability and exclusions | المسؤولية والاستثناءات','Insurance limits and dates | حدود التأمين وتواريخه','Signed annex and owner | الملحق ومسؤوله'],[[None,None,None]],h=13)
    b.line('15   /   Change and exit | 15   /   التعديل والخروج')
    b.detail('Either party may submit a change with cost, risk, continuity and time effects. Only an authorised written amendment changes duties. Use the signed exit schedule for termination grounds, cure rights, transition support and final account. | للطرفين اقتراح تعديل يبيّن أثره المالي والزمني ومخاطره وأثره على الاستمرارية. لا تتغير الالتزامات إلا بتعديل خطي معتمد. يحكم ملحق الخروج الموقّع أسباب الإنهاء وحقوق المعالجة ودعم الانتقال والتسوية النهائية.')
    b.detail('Transfer logs, spares, permits and open defects. Test replacement coverage before withdrawing the rota. Assign outstanding disputes and surviving confidentiality, data and audit duties. | تُسلّم السجلات والقطع والتصاريح والعيوب المفتوحة. تُختبر التغطية البديلة قبل سحب المناوبة. تُحدّد مسؤولية النزاعات والالتزامات المستمرة بشأن السرية والبيانات والتدقيق.')
    b.grid('exit',[59,57,59],['Grounds, notice and cure | الأسباب والإشعار والمعالجة','Transition scope and cost | نطاق الانتقال وتكلفته','Surviving obligations | الالتزامات المستمرة'],[[None,None,None]],h=13)
    b.line('16   /   Disputes and execution | 16   /   النزاعات والتوقيع')
    b.detail('Continue undisputed obligations while escalating. Each signatory confirms authority and receipt of every final schedule. Record the same signed revision in both languages. | تستمر الالتزامات غير المتنازع عليها أثناء التصعيد. يؤكد كل موقّع صلاحيته وتسلمه الملاحق النهائية. تُسجّل النسخة الموقّعة ذاتها باللغتين.')
    b.grid('law',[55,55,65],['Governing law | النظام الحاكم','Escalation and time limit | التصعيد والمهلة','Forum and process | جهة الفصل وإجراءاتها'],[[None,None,None]],h=11)
    b.grid('auth',[31,48,48,48],['Party | الطرف','Name and title | الاسم والصفة','Signature and date | التوقيع والتاريخ','Signed set ID | مرجع النسخة'],[
        ['Buyer | المشتري',None,None,None],['Supplier | المورد',None,None,None]],h=11)
    return b.finish()

def release(lang):
    b=Pack(lang,'B0','Buyer use only | للمشتري فقط')
    b.page('Release authority   /   P17 | إذن طرح المنافسة P17')
    b.key('Internal control sheet. Exclude this file and the E3 workbook from all supplier packages. | سجل رقابي داخلي. استبعد هذا الملف ومصنف E3 من أي حزمة موجهة للموردين.')
    b.detail('This is a fictional private competition after prequalification. Replace the scenario, confirm the procurement route and use the templates required by your organisation and jurisdiction. Do not use these drafts as official government forms. | هذه منافسة افتراضية في القطاع الخاص بعد التأهيل المسبق. استبدل الحالة وتحقق من مسار الشراء واستخدم النماذج المعتمدة لدى جهتك وفي نطاق اختصاصها. لا تستخدم هذه المسودات كنماذج حكومية رسمية.')
    b.line('Start with the decision | القرار أولًا')
    b.grid('basis',[55,62,58],['Need and owner | الحاجة وصاحبها','Route and authority | المسار والصلاحية','Funding and options | التمويل والخيارات'],[
        ['$Reference and outcome | المرجع والنتيجة المطلوبة','$Approval and policy clause | الموافقة وبند السياسة','$Total potential, tax and year one | القيمة الكاملة والضريبة والسنة الأولى']],h=15)
    b.line('Minimum checks before an invitation | الحد الأدنى للفحص قبل الدعوة')
    b.grid('release',[36,83,56],['File and owner | الملف والمسؤول','What the owner must demonstrate | ما يثبته المسؤول','Proof, sign-off and date | الإثبات والاعتماد والتاريخ'],[
        ['I3 · Buyer | I3 المشتري','Complete calendar, portal, draw legality and procedure, sealed access and challenge route. | المواعيد والمنصة ومشروعية القرعة وإجراؤها وسرية العروض ومسار التظلّم.',None],
        ['S3 · Technical | S3 الفني','Attach comparable site data, safety limits, fault priority, night escort and a witnessed test. | تكافؤ بيانات المواقع وحدود السلامة والأولوية والمرافقة الليلية والاختبار بحضور الشاهد.',None],
        ['P3 · Finance | P3 المالية','Set parts cap, verify travel and taxes, simulate a tie and reject blank travel in E3. | تحديد مخصص القطع وفحص التنقل والضريبة والتعادل ورفض خانة التنقل الفارغة في E3.',None],
        ['C3 · Legal | C3 القانونية','Complete and attach local terms, remedies, insurance, data, index rules and exit annexes. | استكمال وإرفاق الشروط المحلية والمعالجة والتأمين والبيانات والمؤشر وملاحق الخروج.',None],
        ['Both texts | اللغتان','Verify 7, 10 and 12 against S3, P3 and the notice calendar. Record controlling language. | مطابقة 7 و10 و12 مع S3 وP3 وتقويم الإشعارات وتحديد اللغة الحاكمة.',None]],h=19,sz=10.5,pad=76)
    b.grid('decision',[52,63,60],['Decision | القرار','Reason and open owner | السبب ومسؤول المعالجة','Approver and time | المفوّض والوقت'],[
        ['$Select | اختر~Hold | تعليق~Return | إعادة~Release | طرح',None,None]],h=12)
    b.bottom('Hold release if any mandatory field, approval or referenced annex is missing. A template download never authorises issue. | يُعلّق الطرح عند نقص أي حقل إلزامي أو موافقة أو ملحق مشار إليه. تنزيل النموذج لا يُعد إذنًا بالطرح.')
    b.page('Run a sealed event | إدارة منافسة بعروض مختومة')
    b.key('Use a second reviewer to inspect the actual release files, attachments, permissions and instructions from a supplier view. | يراجع شخص ثانٍ الملفات الفعلية والمرفقات والصلاحيات والتعليمات كما تظهر للمورد.')
    b.line('Version and distribution log | سجل النسخ والتوزيع')
    b.grid('service',[45,41,44,45],['File and version | الملف والنسخة','File fingerprint | بصمة الملف','Approved by | الاعتماد','Receipt log | سجل الاستلام'],[
        ['I3',None,None,None],['S3',None,None,None],['P3',None,None,None],['C3',None,None,None]],h=10)
    b.note('Remove internal comments and hidden content. Confirm recipients against the cleared list. Store access logs separately from bids. Record the checksum of each final file after conversion. | احذف الملاحظات الداخلية والمحتوى المخفي. طابق المدعوين بالقائمة المعتمدة. افصل سجلات الدخول عن العروض. وثّق بصمة كل ملف نهائي بعد تحويله.')
    b.line('Question and addendum control | ضبط الاستفسار والملحق')
    b.detail('Separate explanation from a change to scope or scoring. Share the approved answer equally, preserve the original and record whether to extend, reissue or stop. Never disclose a bidder’s identity or solution. | ميّز التفسير عن تعديل النطاق أو التقييم. وزّع الرد المعتمد بالتساوي واحفظ الأصل وسجّل قرار التمديد أو إعادة الطرح أو الإيقاف. لا تكشف هوية المتنافس أو حلّه.')
    b.grid('answer',[42,48,43,42],['Question and clause | السؤال والبند','Answer or change | الرد أو التغيير','Decision and date | القرار والتاريخ','All receipts | كل الإيصالات'],[[None,None,None,None],[None,None,None,None]],h=12)
    b.line('Closing and authorised opening | الإغلاق وفتح العروض')
    b.grid('show',[58,58,59],['Close time and timezone | وقت الإغلاق والنطاق','Receipt and exception log | الإيصالات والاستثناءات','Witness and custody | الشاهد والعهدة'],[[None,None,None]],h=13)
    b.grid('open',[56,62,57],['Panel and conflicts | اللجنة والتعارضات','Technical opening log | محضر الفتح الفني','Price release authority | إذن فتح المالي'],[[None,None,None]],h=14)
    b.note('Record recusals before access. Reconcile invited, withdrawn, received and late files. Keep prices sealed until the technical pass list is signed. | وثّق التنحي قبل الإتاحة. طابق الدعوات والانسحابات والمستلم والمتأخر. تُحفظ الأسعار مختومة حتى اعتماد قائمة المجتازين فنيًا.')
    b.page('Rehearse a difficult decision | تمرين على قرار صعب')
    b.key('Training example only. Keep these sample prices and the internal ceiling out of supplier documents. | تمرين فقط. لا تنقل الأسعار الافتراضية والسقف الداخلي إلى وثائق الموردين.')
    b.line('Independent check   /   SAR before tax | تحقق مستقل بالريال قبل الضريبة')
    b.grid('sample',[68,54,53],['Published mix | أساس المفاضلة','A | أ','B | ب'],[
        ['12 visits | 12 زيارة','12 × 3,600 = 43,200 | 12 × 3,600 = 43,200','12 × 4,000 = 48,000 | 12 × 4,000 = 48,000'],
        ['One call with travel | بلاغ شامل التنقل','1,300 + 700 = 2,000 | 1,300 + 700 = 2,000','800 incl. travel | 800 شامل التنقل'],
        ['12 visits and 6 calls | 12 زيارة و6 بلاغات','55,200','52,800'],
        ['Plus a 4,000 parts reserve | مع مخصص قطع 4,000','59,200','56,800'],
        ['Balance to 60,000 | المتبقي من 60,000','800','3,200']],h=9,cen=(1,2))
    b.note('The 4,000 reserve is an illustrative assumption for this exercise. Parts stay outside the ranking. The three-year potential is 180,000, but year one alone is funded. The option is inactive. | المخصص 4,000 افتراض للتمرين فقط. تُستبعد القطع من الترتيب. القيمة المحتملة لثلاث سنوات 180,000، والتمويل للسنة الأولى وحدها. لم يُفعّل التمديد.')
    b.line('Inject four faults before trusting the process | اختبر أربعة أخطاء قبل الاعتماد')
    b.grid('dry',[55,76,44],['Try this | الاختبار','Expected control | الضابط المتوقع','Result and owner | النتيجة والمسؤول'],[
        ['Clear A travel | امسح تنقّل أ','Hold both ranks. A blank is never zero. | يُعلّق الترتيب. الخانة الفارغة لا تعني صفرًا.',None],
        ['Test four calls | جرّب 4 بلاغات','Both total 51,200. Apply the published lower call rate only in a real tie. | كلاهما 51,200. لا تُفعّل قاعدة كلفة البلاغ إلا عند التعادل الفعلي.',None],
        ['Remove night cover | احذف التغطية الليلية','Refer the departure. Do not silently accept or reprice it. | ارفع المخالفة دون قبول ضمني أو إعادة تسعير.',None],
        ['Start at dispatch | ابدأ من التوجيه','Stop signature. Correct clause 7 in both texts and reapprove. | أوقف التوقيع وصحح البند 7 باللغتين وأعد الاعتماد.',None]],h=16,pad=75)
    b.bottom('At two calls A is cheaper by SAR 2,400. At six B is cheaper by SAR 2,400. Sensitivity never changes the published mix. | عند بلاغين تقل كلفة أ بمقدار 2,400 ريال. عند ستة تقل كلفة ب بالمقدار نفسه. لا يغيّر اختبار الحساسية السلة المنشورة.')
    return b.finish()

if __name__=='__main__':
    FOLDER.mkdir(exist_ok=True)
    files={}
    for l in ('en','ar'):
        for f in (instructions,scope,pricing,contract,release):
            item=f(l)
            files[item['name']]=item
    (FOLDER/'docs.json').write_text(json.dumps(files,sort_keys=True,indent=1)+'\n','utf8')
