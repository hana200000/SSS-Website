  const o=(v,unit,en,ar)=>{
    const value=Number(v);
    return {value,unit,label:[en,ar],rounded:v instanceof Ratio?v.round(value!==0&&Math.abs(value)<.005?4:2):value};
  };
  const groups=[
    ['Business value','قيمة المشتريات'], ['Sourcing decisions','قرارات التوريد'],
    ['Inventory & cash','المخزون والسيولة'], ['Teams & performance','الفرق والأداء']
  ];
  const duration=(key,en,ar,v)=>f(key,en,ar,v,'days',0,3650,true);
  const money=(key,en,ar,v)=>f(key,en,ar,v,'cash',0.01);
  const advisory=['Confirm the assumptions with the people accountable for the decision.','تحقق من الافتراضات مع أصحاب القرار.'];
  const models=[
  {
    id:'value',group:0,title:pair('Procurement value','قيمة المشتريات'),
    prompt:pair('Keep a single source or pilot a second supplier? Compare a year of verified costs, then check the operational trade-offs.','هل تستمر مع مورد واحد أم تجرّب موردًا ثانيًا؟ قارن تكلفة عام كامل ثم راجع الأثر التشغيلي.'),
    fields:[
      money('base','Current annual spend','الإنفاق السنوي الحالي',1200000),
      money('new','Proposed annual spend','الإنفاق السنوي المقترح',1160000),
      f('setup','Pilot and transition costs','تكلفة التجربة والانتقال',16000),
      duration('oldDays','Current payment term','مهلة السداد الحالية',30),
      duration('newDays','Proposed payment term','مهلة السداد المقترحة',45),
      f('oldStop','Current downtime per year','التوقف السنوي الحالي',36,'hrs',0,8760),
      f('newStop','Estimated downtime per year','التوقف السنوي المتوقع',12,'hrs',0,8760),
      f('pilots','New improvements tested','التحسينات الجديدة المجرّبة',2,'n',0,1e6),
      f('co2','Verified emissions reduction','الانبعاثات المخفّضة الموثقة',6,'co2'),
      f('local','Proposed domestic spend','الإنفاق المحلي المقترح',420000)
    ],
    calc:x=> {
      if (x.local>x.new) return {error:pair('Domestic spend cannot exceed proposed annual spend.','لا يمكن أن يتجاوز الإنفاق المحلي إجمالي الإنفاق السنوي المقترح.'),key:'local'};
      const net=exact(x.base).minus(x.new).minus(x.setup);
      return {rows:[
        o(net,'cash','Year-one operating benefit','الأثر التشغيلي في السنة الأولى'),
        o(exact(x.new).times(x.newDays-x.oldDays).over(365),'cash','Cash released by term change','السيولة المحررة بتغيير مهلة السداد'),
        o(exact(x.oldStop).minus(x.newStop),'hrs','Downtime avoided','التوقف المتفادى'),
        o(x.pilots,'n','Improvements tested','التحسينات المجرّبة'),
        o(x.co2,'co2','Emissions reduced','الانبعاثات المخفّضة'),
        o(exact(x.local).times(100).over(x.new),'pct','Domestic spend share','حصة الإنفاق المحلي')
      ],note:net>0&&x.newStop<=x.oldStop?pair('Consider a limited pilot over renewal. Verify recovery times and the second supplier’s capacity before shifting volume.','ادرس تجربة محدودة بدلًا من التجديد المباشر. تحقق من مدة التعافي وقدرة المورد الثاني قبل نقل جزء من الكميات.'):pair('Retain the current option for comparison. Check whether the cost or continuity trade-off is justified before a pilot.','أبقِ الخيار الحالي ضمن المقارنة. راجع أثر التكلفة واستمرارية الإمداد قبل التجربة.')};
    },
    formula:pair('Operating benefit = current spend − proposed spend − transition. Cash change = proposed spend × term change ÷ 365. Downtime avoided = current hours − proposed hours. Domestic share = domestic spend ÷ proposed spend.','الأثر التشغيلي = الإنفاق الحالي − المقترح − تكلفة الانتقال. أثر السيولة = الإنفاق المقترح × فرق المهلة ÷ ٣٦٥. التوقف المتفادى = الساعات الحالية − المتوقعة. الحصة المحلية = الإنفاق المحلي ÷ المقترح.'),
    limits:pair('Keep volumes and scope comparable. Confirm emissions evidence and test results independently. Cash timing, avoided downtime and pilot counts are separate indicators. Domestic spend is a simple ratio with no regulatory status.','وحّد الكميات والنطاق وتحقق من أدلة خفض الانبعاثات ونتائج التجارب. افصل توقيت السيولة عن التوقف المتفادى وعدد التجارب. حصة الإنفاق المحلي نسبة وصفية لا تُستخدم لقياس الامتثال.')
  },{
    id:'savings',group:0,title:pair('Savings & cost avoidance','الوفورات وتجنّب التكاليف'),
    prompt:pair('How much was saved against the paid baseline, and how much of a documented increase was avoided?','كم وفّرت مقارنة بسعر الشراء السابق؟ وكم من الزيادة الموثقة تجنّبت؟'),
    fields:[money('base','Last paid unit price','آخر سعر مدفوع للوحدة',100),money('ask','Documented new unit quote','السعر الجديد المعروض للوحدة',115),f('paid','Actual net unit price','سعر الوحدة الفعلي الصافي',92),f('q','Units actually purchased','الوحدات المشتراة فعليًا',1000,'units')],
    calc:x=>({rows:[o(exact(x.base).minus(x.paid).times(x.q),'cash','Realized price variance','فرق السعر الفعلي'),o(exact(Math.max(x.ask,x.base,x.paid)).minus(Math.max(x.base,x.paid)).times(x.q),'cash','Increase avoided','الزيادة المتفاداة'),o(exact(x.base).minus(x.paid).times(100).over(x.base),'pct','Unit price reduction','انخفاض سعر الوحدة')],note:pair('A negative variance means spending rose. Keep avoided increases separate from realized savings.','القيمة السالبة تعني ارتفاع الإنفاق. افصل الزيادات المتفاداة عن الوفورات المحققة.')}),
    formula:pair('Realized = (last paid − actual) × units. Avoided = units × the positive excess of the quote over the higher of last paid and actual. Reduction = unit difference ÷ last paid.','الفرق الفعلي = (السعر السابق − الفعلي) × الكمية. المتفادى = الكمية × الزيادة الموجبة للعرض عن الأعلى من السعرين السابق والفعلي. نسبة الانخفاض = فرق السعر ÷ السعر السابق.'),
    limits:pair('Use like-for-like delivered prices and invoices for the same period. Validate the reference quote and finance policy.','قارن الأسعار لنطاق وتسليم وفترة متطابقة. تحقق من الفواتير والعرض المرجعي والسياسة المالية.')
  },{
    id:'roi',group:0,title:pair('Return on total cost','العائد على التكلفة الكلية'),
    prompt:pair('Does the measured benefit cover the full investment in the selected period?','هل تغطي المنفعة المقاسة كامل الاستثمار خلال الفترة المحددة؟'),
    fields:[money('setup','Initial investment','الاستثمار الأولي',100000),f('cost','Operating cost in period','تكلفة التشغيل خلال الفترة',20000),f('benefit','Gross benefit in period','إجمالي المنفعة خلال الفترة',150000)],
    calc:x=>({rows:[o(exact(x.benefit).minus(x.setup).minus(x.cost).times(100).over(exact(x.setup).plus(x.cost)),'pct','Return on total cost','العائد على التكلفة الكلية'),o(exact(x.benefit).minus(x.setup).minus(x.cost),'cash','Net benefit','صافي المنفعة'),o(exact(x.setup).plus(x.cost),'cash','Break-even gross benefit','إجمالي المنفعة عند التعادل')]}),
    formula:pair('ROI = (gross benefit − all costs) ÷ all costs × 100. Break-even benefit equals initial and operating costs combined.','العائد = (إجمالي المنفعة − جميع التكاليف) ÷ جميع التكاليف × ١٠٠. تتحقق نقطة التعادل عند تغطية الاستثمار الأولي وتكلفة التشغيل.'),
    limits:pair('Simple undiscounted return for one period. Do not count working capital released as earnings.','عائد بسيط لفترة واحدة دون خصم التدفقات النقدية. لا تُدرج السيولة المحررة ضمن الأرباح.')
  },{
    id:'shouldcost',group:1,title:pair('Should-cost estimate','تقدير التكلفة المستهدفة'),
    prompt:pair('Build a unit price from its underlying costs and compare it with a delivered quote.','قدّر سعر الوحدة من عناصر التكلفة وقارنه بعرض يشمل التسليم.'),
    fields:[f('m','Material per unit','تكلفة المواد للوحدة',46),f('h','Labor per unit','ساعات العمل للوحدة',1.5,'hrs'),f('r','Rate per hour','تكلفة ساعة العمل',20),f('oh','Overhead per unit','المصاريف غير المباشرة للوحدة',4),f('margin','Markup on production cost','الإضافة على تكلفة الإنتاج',15,'pct',0,1000),f('delivery','Delivery per unit','الشحن للوحدة',3),money('quote','Quoted unit price','سعر الوحدة المعروض',108)],
    calc:x=>{const cost=exact(x.h).times(x.r).plus(x.m).plus(x.oh),target=cost.times(exact(100).plus(x.margin)).over(100).plus(x.delivery); return {rows:[o(target,'cash','Estimated delivered price','سعر التسليم التقديري'),o(cost,'cash','Production cost per unit','تكلفة الإنتاج للوحدة'),o(exact(x.quote).minus(target),'cash','Quote above estimate','فرق العرض عن التقدير')]};},
    formula:pair('Estimate = (material + hours × hourly rate + overhead) × (1 + markup ÷ 100) + delivery. Gap = quote − estimate.','التقدير = (المواد + الساعات × تكلفة الساعة + المصاريف غير المباشرة) × (١ + الإضافة ÷ ١٠٠) + الشحن. الفرق = العرض − التقدير.'),
    limits:pair('Markup applies to production cost only. Validate yield, duty and scope before using the estimate in a negotiation.','تُحسب الإضافة على تكلفة الإنتاج فقط. تحقق من فاقد الإنتاج والرسوم والنطاق قبل التفاوض.')
  },{
    id:'makebuy',group:1,title:pair('Make or buy','التصنيع أم الشراء'),
    prompt:pair('Which operating model has the lower incremental cost at this volume?','أي نموذج يحقق تكلفة إضافية أقل عند هذه الكمية؟'),
    fields:[f('q','Annual units','عدد الوحدات السنوي',5000,'units'),f('mf','Avoidable fixed cost to make','التكلفة الثابتة القابلة للتجنب للتصنيع',75000),f('mv','Variable cost to make per unit','تكلفة التصنيع المتغيرة للوحدة',14),f('bf','Fixed sourcing costs','تكاليف الشراء الثابتة',5000),f('bv','Delivered cost to buy per unit','تكلفة شراء الوحدة وتسليمها',30)],
    calc:x=>{const m=exact(x.mv).times(x.q).plus(x.mf),b=exact(x.bv).times(x.q).plus(x.bf);
      const spread=m.minus(b),delta=exact(x.bv).minus(x.mv);
      const threshold=delta.n?exact(x.mf).minus(x.bf).over(delta):null;
      const rows=[o(spread.abs(),'cash',...(spread.n===0n?pair('Cost tie','تساوٍ في التكلفة'):spread.n<0n?pair('Cost advantage of making','ميزة تكلفة التصنيع'):pair('Cost advantage of buying','ميزة تكلفة الشراء'))),o(m,'cash','Total to make','إجمالي التصنيع'),o(b,'cash','Total to buy','إجمالي الشراء')];
      if(threshold!==null&&threshold>=0)rows.push(o(threshold,'units','Break-even volume','كمية التعادل'));
      return {rows,note:threshold!==null&&threshold>=0?pair('Test the whole unit counts on either side of the break-even point.','اختبر الكميات الصحيحة على جانبي نقطة التعادل.'):pair('There is no unique break-even point at a nonnegative volume.','لا توجد نقطة تعادل وحيدة عند كمية غير سالبة.')};},
    formula:pair('Total = avoidable fixed cost + volume × unit cost. Break-even = (fixed make − fixed buy) ÷ (unit buy − unit make).','الإجمالي = التكاليف الثابتة القابلة للتجنب + الكمية × تكلفة الوحدة. التعادل = فرق التكاليف الثابتة للتصنيع والشراء ÷ فرق سعر الوحدة للشراء والتصنيع.'),
    limits:pair('Exclude sunk costs. Check practical capacity, supplier qualification and continuity before choosing.','استبعد التكاليف الغارقة وتحقق من الطاقة المتاحة وتأهيل المورد واستمرارية الإمداد قبل الاختيار.')
  },{
    id:'eoq',group:2,title:pair('Economic order quantity','الكمية الاقتصادية للطلب'),
    prompt:pair('Balance ordering expense against the cost of carrying extra stock.','وازن بين تكلفة إصدار الطلب وتكلفة الاحتفاظ بمخزون إضافي.'),
    fields:[f('d','Annual demand','الطلب السنوي',10000,'units',1),money('s','Cost per order','تكلفة إصدار الطلب',50),money('h','Annual holding cost per unit','تكلفة الاحتفاظ السنوية للوحدة',4)],
    calc:x=>{const {best,q,annual}=lotSize(x.d,x.s,x.h);return {rows:[o(best,'units','Units per order','الكمية لكل طلب'),o(q,'units','Continuous optimum','الكمية المثلى قبل التقريب'),o(exact(x.d).over(best),'n','Orders per year on average','متوسط الطلبات السنوية'),o(annual,'cash','Ordering and holding per year','تكلفة الطلب والاحتفاظ السنوية')]};},
    formula:pair('EOQ = √(2 × demand × cost per order ÷ unit holding cost). Compare neighboring positive integers by annual cost = demand × order cost ÷ quantity + quantity × holding cost ÷ 2.','الكمية المثلى = الجذر التربيعي لـ (٢ × الطلب × تكلفة الطلب الواحد ÷ تكلفة الاحتفاظ بالوحدة). قارن العددين الصحيحين الموجبين المجاورين وفق تكلفة الطلبات السنوية مضافًا إليها تكلفة الاحتفاظ بنصف الكمية.'),
    limits:pair('Assumes steady demand, replenishment in one batch, no shortages or price breaks. Check pack sizes and storage limits.','يفترض طلبًا ثابتًا وتوريدًا دفعة واحدة دون عجز أو خصومات كمية. تحقق من أحجام العبوات وسعة التخزين.')
  },{
    id:'inventory',group:2,title:pair('Inventory carrying cost','تكلفة الاحتفاظ بالمخزون'),
    prompt:pair('How much does average stock cost to hold for a year?','كم تبلغ تكلفة الاحتفاظ بمتوسط المخزون لمدة عام؟'),
    fields:[f('q','Average on-hand inventory','متوسط المخزون المتاح',2000,'units'),f('price','Landed unit cost','تكلفة الوحدة بعد التسليم',50),f('capital','Cost of capital','تكلفة رأس المال',9,'pct'),f('loss','Damage and obsolescence','التلف والتقادم',3,'pct'),f('storage','Annual storage and insurance','التخزين والتأمين السنوي',6000)],
    calc:x=>{const v=exact(x.price).times(x.q),c=v.times(exact(x.capital).plus(x.loss)).over(100).plus(x.storage);return {rows:[o(c,'cash','Annual carrying cost','تكلفة الاحتفاظ السنوية'),o(v,'cash','Average inventory value','متوسط قيمة المخزون'),o(c.over(12),'cash','Average monthly cost','متوسط التكلفة الشهرية')]};},
    formula:pair('Average value = units × landed cost. Annual carrying cost = average value × combined annual rates ÷ 100 + storage and insurance.','متوسط القيمة = الكمية × تكلفة الوحدة بعد التسليم. التكلفة السنوية = متوسط القيمة × مجموع النسب السنوية ÷ ١٠٠ + التخزين والتأمين.'),
    limits:pair('Use representative stock levels. Keep fixed expenses separate from percentage rates to prevent double counting.','استخدم متوسطًا ممثلًا للمخزون. افصل النفقات الثابتة عن النسب لتجنب تكرار احتسابها.')
  },{
    id:'terms',group:2,title:pair('Early payment terms','شروط السداد المبكر'),
    prompt:pair('What is the net effect of taking a supplier’s early payment discount?','ما الأثر الصافي للاستفادة من خصم السداد المبكر؟'),
    fields:[money('amount','Invoice total','إجمالي الفاتورة',100000),f('discount','Early discount','خصم السداد المبكر',2,'pct',0,99.99),duration('early','Discount deadline','مهلة الخصم',10),duration('due','Normal term','مهلة السداد المعتادة',40),f('rate','Annual funding rate','تكلفة التمويل السنوية',8,'pct')],
    calc:x=>{if(x.due<=x.early)return {key:'due',error:pair('The normal term must exceed the discount deadline.','يجب أن تتجاوز مهلة السداد المعتادة مهلة الخصم.')};const d=exact(x.amount).times(x.discount).over(100),c=exact(x.amount).minus(d).times(x.rate).times(x.due-x.early).over(36500);return {rows:[o(d.minus(c),'cash','Net benefit of paying early','صافي منفعة السداد المبكر'),o(d,'cash','Invoice discount','خصم الفاتورة'),o(c,'cash','Funding cost for earlier payment','تكلفة تمويل السداد المبكر'),o(exact(x.amount).minus(d),'cash','Early payment amount','مبلغ السداد المبكر')]};},
    formula:pair('Discount = invoice × discount rate. Funding cost = discounted payment × annual funding rate × days paid early ÷ 365. Net benefit = discount − funding cost.','الخصم = الفاتورة × نسبة الخصم. تكلفة التمويل = الدفعة بعد الخصم × معدل التمويل السنوي × أيام التبكير ÷ ٣٦٥. صافي المنفعة = الخصم − تكلفة التمويل.'),
    limits:pair('Uses simple interest and assumes the invoice qualifies. Verify agreed dates, liquidity and fees.','يفترض احتسابًا بسيطًا لتكلفة التمويل واستحقاق الخصم. تحقق من المواعيد المتفق عليها والسيولة والرسوم.')
  },{
    id:'workingcapital',group:2,title:pair('Working capital','رأس المال العامل'),
    prompt:pair('Estimate the cash timing effect of changing payment terms or inventory days.','قدّر أثر تغيير مهل السداد أو أيام المخزون على السيولة.'),
    fields:[f('spend','Annual credit purchases','المشتريات الآجلة السنوية',3650000),duration('old','Current payment term','مهلة السداد الحالية',30),duration('next','Proposed payment term','مهلة السداد المقترحة',45),f('usage','Annual inventory consumption at cost','استهلاك المخزون السنوي بالتكلفة',1825000),duration('stock','Current stock coverage','تغطية المخزون الحالية',40),duration('target','Proposed stock coverage','تغطية المخزون المقترحة',35)],
    calc:x=>{const p=exact(x.spend).times(x.next-x.old).over(365),i=exact(x.usage).times(x.stock-x.target).over(365);return {rows:[o(p.plus(i),'cash','Net cash released','صافي السيولة المحررة'),o(p,'cash','From supplier terms','من شروط السداد'),o(i,'cash','From inventory change','من تغير المخزون')],note:pair('Negative figures mean additional cash is tied up. A cash release is a one-time balance change.','تشير القيمة السالبة إلى زيادة السيولة المجمّدة. تحرير السيولة يغيّر الرصيد مرة واحدة.')};},
    formula:pair('Purchases × increase in payment days ÷ 365, plus annual consumption × reduction in inventory days ÷ 365.','المشتريات × الزيادة في مهلة السداد ÷ ٣٦٥، مضافًا إليها الاستهلاك السنوي × انخفاض أيام المخزون ÷ ٣٦٥.'),
    limits:pair('Assumes steady activity. Protect supply continuity and supplier liquidity. Excludes receivables.','يفترض نشاطًا مستقرًا ويستبعد الذمم المدينة. راجع استمرارية الإمداد وسيولة المورد.')
  },{
    id:'escalation',group:1,title:pair('Price escalation','تعديل الأسعار'),
    prompt:pair('Apply the agreed index only to the eligible portion of the base price.','طبّق المؤشر المتفق عليه على الجزء المؤهل من السعر الأساسي فقط.'),
    fields:[money('base','Base price','السعر الأساسي',100000),f('share','Indexed portion','الجزء المرتبط بالمؤشر',60,'pct'),f('old','Base index','مؤشر الأساس',100,'n',0.0001,1e9,false),f('now','New index','المؤشر الجديد',110,'n',0.0001,1e9,false)],
    calc:x=>{const pct=exact(x.now).over(x.old).minus(1).times(x.share);return {rows:[o(pct.over(100).plus(1).times(x.base),'cash','Adjusted price','السعر المعدّل'),o(pct.times(x.base).over(100),'cash','Price change','التغير في السعر'),o(pct,'pct','Effective adjustment','نسبة التعديل الفعلية')]};},
    formula:pair('Adjustment = indexed share × (new index ÷ base index − 1). Multiply base price by one plus the adjustment as a fraction.','نسبة التعديل = الجزء المرتبط بالمؤشر × (المؤشر الجديد ÷ مؤشر الأساس − ١). اضرب السعر الأساسي في مجموع الواحد ونسبة التعديل العشرية.'),
    limits:pair('One index and one review period. Verify effective dates, caps, floors and contractual eligibility before use.','مؤشر واحد وفترة مراجعة واحدة. تحقق من تاريخ النفاذ والحدود العليا والدنيا وشروط الاستحقاق التعاقدية.')
  },
  {
    id:'risk',group:1,title:pair('Supplier disruption risk','مخاطر تعطل الإمداد'),
    prompt:pair('What annual exposure could a supplier continuity measure reduce?','ما مقدار الخسارة السنوية المتوقعة التي قد يحدّ منها إجراء لاستمرارية التوريد؟'),
    fields:[f('chance','Annual probability before controls','الاحتمال السنوي قبل الضوابط',20,'pct'),f('impact','Loss if the event occurs','الخسارة عند وقوع الحدث',500000),f('residual','Annual probability after controls','الاحتمال السنوي بعد الضوابط',8,'pct'),f('newImpact','Loss after controls','الخسارة بعد الضوابط',300000),f('cost','Annual cost of controls','تكلفة الضوابط السنوية',40000)],
    calc:x=>{const before=exact(x.chance).times(x.impact).over(100),after=exact(x.residual).times(x.newImpact).over(100);return {rows:[o(before.minus(after).minus(x.cost),'cash','Net expected reduction per year','صافي الانخفاض السنوي المتوقع'),o(before,'cash','Expected loss before controls','الخسارة المتوقعة قبل الضوابط'),o(after,'cash','Expected loss after controls','الخسارة المتوقعة بعد الضوابط')]};},
    formula:pair('Expected loss = probability × event impact. Net reduction = expected loss before − expected loss after − control cost.','الخسارة المتوقعة = الاحتمال × أثر الحدث. صافي الانخفاض = الخسارة المتوقعة قبل الضوابط − الخسارة المتوقعة بعدها − تكلفة الضوابط.'),
    limits:pair('Single-event estimate. Check evidence for probabilities, severe outcomes and mandatory safeguards separately.','تقدير لحدث واحد. تحقق من أدلة الاحتمالات وادرس الآثار الجسيمة والضوابط الإلزامية على حدة.')
  },{
    id:'staffing',group:3,title:pair('Staffing plan','تخطيط حجم الفريق'),
    prompt:pair('How many full-time positions would cover this workload?','كم وظيفة بدوام كامل تلزم لتغطية حجم العمل؟'),
    fields:[f('work','Annual requests','الطلبات السنوية',2400,'n'),f('hours','Work hours per request','ساعات العمل لكل طلب',5,'hrs'),f('capacity','Available hours per person per year','الساعات المتاحة للفرد سنويًا',1875,'hrs',0.01,8784),f('use','Time available for requests','نسبة الوقت المتاح للطلبات',80,'pct',0.01)],
    calc:x=>{const h=exact(x.hours).times(x.work),staff=h.times(100).over(x.capacity).over(x.use);return {rows:[o(staff.ceil(),'n','Whole positions required','الوظائف الكاملة المطلوبة'),o(staff,'n','Full-time equivalent','مكافئ الدوام الكامل'),o(h,'hrs','Annual workload','عبء العمل السنوي')]};},
    formula:pair('Annual hours = requests × hours per request. Divide by annual available hours per person × utilization rate, then round up to a whole position.','الساعات السنوية = الطلبات × ساعات الطلب. اقسم الناتج على حاصل ضرب الساعات المتاحة للفرد في نسبة الوقت المخصص للطلبات ثم قرّب للأعلى إلى وظيفة كاملة.'),
    limits:pair('Use hours net of leave. Validate peaks, service targets and skill mix. Zero workload produces zero positions in this model.','استبعد الإجازات وراجع الذروة ومستوى الخدمة وتنوع المهارات. عند غياب عبء العمل تكون النتيجة صفرًا في هذا النموذج.')
  },{
    id:'efficiency',group:3,title:pair('Process efficiency','كفاءة الإجراءات'),
    prompt:pair('How much team time would a process change release after implementation work?','كم ساعة يوفّر تغيير الإجراء بعد احتساب جهد التنفيذ؟'),
    fields:[f('n','Cases in period','المعاملات في الفترة',1200,'n'),f('before','Original time per case','الوقت السابق لكل معاملة',30,'mins',0.01),f('after','Revised time per case','الوقت الجديد لكل معاملة',18,'mins'),f('setup','Implementation effort','جهد التنفيذ',40,'hrs')],
    calc:x=>({rows:[o(exact(x.before).minus(x.after).times(x.n).over(60).minus(x.setup),'hrs','Net time released','صافي الوقت المتاح'),o(exact(x.before).minus(x.after).times(x.n).over(60),'hrs','Gross time released','إجمالي الوقت المتاح'),o(exact(x.before).minus(x.after).times(100).over(x.before),'pct','Time reduction per case','انخفاض الوقت لكل معاملة')]}),
    formula:pair('Gross hours = cases × minutes saved per case ÷ 60. Net hours = gross hours − implementation. Percentage = minutes saved ÷ original minutes × 100.','إجمالي الساعات = المعاملات × الدقائق الموفّرة للمعاملة ÷ ٦٠. الصافي = الإجمالي − ساعات التنفيذ. النسبة = الدقائق الموفّرة ÷ الوقت السابق × ١٠٠.'),
    limits:pair('Use comparable case complexity. Check error rates and rework. Released capacity does not automatically reduce payroll.','وحّد مستوى التعقيد وراجع الأخطاء وإعادة العمل. توفير الوقت لا يعني تلقائيًا خفض تكلفة الرواتب.')
  },{
    id:'evaluation',group:1,title:pair('Weighted bid evaluation','التقييم الموزون للعروض'),
    prompt:pair('Which eligible offer scores higher on comparable pricing and quality? Confirm both bids’ eligibility after changing example figures.','أي عرض مؤهل يحقق نتيجة أعلى عند مقارنة السعر والجودة؟ أكّد أهلية العرضين عند تغيير أرقام المثال.'),
    fields:[f('a','A meets all mandatory criteria','استيفاء «أ» لجميع المتطلبات الإلزامية','yes','choice'),f('b','B meets all mandatory criteria','استيفاء «ب» لجميع المتطلبات الإلزامية','yes','choice'),money('pA','A evaluated price','السعر المقيّم للعرض «أ»',100000),money('pB','B evaluated price','السعر المقيّم للعرض «ب»',110000),f('qA','A technical score','الدرجة الفنية للعرض «أ»',75,'score'),f('qB','B technical score','الدرجة الفنية للعرض «ب»',95,'score'),f('price','Price weight','وزن السعر',40,'pct'),f('quality','Quality weight','وزن الجودة',60,'pct')],
    calc:x=>{
      if(exact(x.price).plus(x.quality).minus(100).n!==0n)return {key:'quality',error:pair('Price and quality weights must total 100%.','يجب أن يكون مجموع وزني السعر والجودة ١٠٠٪.')};
      if(x.a!=='yes'||x.b!=='yes')return {key:x.a!=='yes'?'a':'b',error:pair('Comparison paused. Two eligible bids are required. Resolve the failed requirement or record the exclusion outside this comparison.','توقفت المقارنة لعدم توفر عرضين مؤهلين. عالج المتطلب غير المستوفى أو وثّق الاستبعاد خارج هذه المقارنة.')};
      const low=exact(Math.min(x.pA,x.pB));
      const score=(price,quality)=>low.times(x.price).over(price)
        .plus(exact(quality).times(x.quality).over(100)).round();
      const a=score(x.pA,x.qA),b=score(x.pB,x.qB),equal=a===b;
      return {rows:[o(Math.max(a,b),'score',...(equal?pair('Tie at displayed precision','تعادل وفق دقة العرض'):a>b?pair('A scores higher','العرض «أ» أعلى تقييمًا'):pair('B scores higher','العرض «ب» أعلى تقييمًا'))),o(a,'score','A weighted score','الدرجة الموزونة للعرض «أ»'),o(b,'score','B weighted score','الدرجة الموزونة للعرض «ب»'),o(low.times(100).over(x.pA),'score','A price score','درجة سعر العرض «أ»'),o(low.times(100).over(x.pB),'score','B price score','درجة سعر العرض «ب»')],note:pair('This is a scoring comparison only. Use the preapproved tie, review and award rules.','هذه مقارنة للدرجات فقط. التزم بقواعد التعادل والمراجعة والترسية المعتمدة مسبقًا.')};
    },
    formula:pair('Price score = lowest eligible price ÷ evaluated price × 100. Total = price score × price weight + technical score × quality weight, using weights as fractions. Round each final score once to two decimal places, with halfway values rounded up. Equal rounded scores tie.','درجة السعر = أدنى سعر مؤهل ÷ السعر المقيّم × ١٠٠. الإجمالي = درجة السعر × وزن السعر + الدرجة الفنية × وزن الجودة، مع تحويل الأوزان إلى كسور عشرية. تُقرّب الدرجة النهائية مرة واحدة إلى منزلتين عشريتين ويُقرّب النصف إلى الأعلى. تساوي الدرجات بعد التقريب يعني التعادل.'),
    limits:pair('Use the same scope, currency, tax basis and delivery terms. Both bidders must meet all mandatory requirements and minimum thresholds.','وحّد النطاق والعملة والمعالجة الضريبية وشروط التسليم. يجب استيفاء المتطلبات الإلزامية والحدود الدنيا للعرضين.')
  },{
    id:'maturity',group:3,title:pair('Procurement maturity','نضج المشتريات'),
    prompt:pair('Score each area from 0 to 4. Use 0 for absent, 1 for ad hoc, 2 for documented, 3 for consistently applied and 4 for measured and improved.','قيّم كل مجال من ٠ إلى ٤. اختر ٠ لغير المتوفر، و١ للممارسات الفردية، و٢ للموثّقة، و٣ للمطبّقة بانتظام، و٤ لما يُقاس ويُحسّن.'),
    fields:[f('strategy','Strategy and planning','الاستراتيجية والتخطيط',3,'stage'),f('policy','Governance and controls','الحوكمة والضوابط',3,'stage'),f('data','Spend data quality','جودة بيانات الإنفاق',2,'stage'),f('supplier','Supplier management','إدارة الموردين',1,'stage'),f('skills','Team capability','قدرات الفريق',2,'stage')],
    calc(x){const values=Object.values(x),low=Math.min(...values),total=values.reduce((a,b)=>a+b,0);
      const targets=this.fields.filter(v=>x[v.key]===low);
      return {rows:[o(100*total/(values.length*4),'pct','Share of maximum score','نسبة الدرجة القصوى'),o(total/values.length,'scale','Average rating','متوسط التقييم')],note:low===4?pair('Review supporting evidence and schedule the next assessment.','راجع الأدلة وحدّد موعد التقييم التالي.'):pair('Check evidence first for '+targets.map(y=>y.label[0].toLowerCase()).join(', ')+'. Assign one improvement owner.','ابدأ بمراجعة الأدلة في '+targets.map(y=>y.label[1]).join('، ')+' وحدّد مسؤولًا عن التحسين.')};},
    formula:pair('Average = sum of five scores ÷ 5. Percentage = total ÷ 20 × 100. All dimensions have equal weight.','المتوسط = مجموع الدرجات الخمس ÷ ٥. النسبة = المجموع ÷ ٢٠ × ١٠٠. تتساوى أوزان المجالات.'),
    limits:pair('An illustrative self-assessment. Cross-check responses against records and stakeholder interviews before prioritizing training.','تقييم ذاتي استرشادي. راجع السجلات وقابل أصحاب المصلحة قبل ترتيب أولويات التدريب.')
  },{
    id:'closure',group:3,title:pair('30-day closure rate','نسبة الإغلاق خلال ٣٠ يومًا'),
    prompt:pair('What share of eligible orders was closed within 30 days and stayed closed during the review period?','ما نسبة الطلبات التي أُغلقت خلال ٣٠ يومًا ولم تُفتح مجددًا في فترة المراجعة؟'),
    fields:[f('all','Eligible orders','الطلبات المشمولة',100,'n',1),f('closed','Closed within 30 days','المغلقة خلال ٣٠ يومًا',98,'n'),f('opened','Reopened from those closed','المعاد فتحها من الطلبات المغلقة',12,'n')],
    calc:x=>{
      if(x.closed>x.all)return {key:'closed',error:pair('Closed orders cannot exceed eligible orders.','لا يمكن أن تتجاوز الطلبات المغلقة عدد الطلبات المشمولة.')};
      if(x.opened>x.closed)return {key:'opened',error:pair('Reopened orders cannot exceed closed orders.','لا يمكن أن تتجاوز الطلبات المعاد فتحها عدد الطلبات المغلقة.')};
      return {rows:[o(exact(x.closed-x.opened).times(100).over(x.all),'pct','30-day closure rate','نسبة الإغلاق خلال ٣٠ يومًا'),o(x.closed-x.opened,'n','Orders that stayed closed','الطلبات التي بقيت مغلقة')]};},
    formula:pair('Rate = (closed within 30 days − reopened) ÷ eligible orders × 100.','النسبة = (المغلقة خلال ٣٠ يومًا − المعاد فتحها) ÷ الطلبات المشمولة × ١٠٠.'),
    limits:pair('Use one cohort and a complete observation window. This KPI alone cannot determine contract renewal.','استخدم مجموعة طلبات واحدة وفترة رصد مكتملة. لا يكفي هذا المؤشر وحده لاتخاذ قرار تجديد العقد.')
  }];
