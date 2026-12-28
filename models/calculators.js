  const cents = n => Math.round(n * 100);
  const MAX = 1e13;
  function calculate(id, values, ar=false) {
    const T = (en,arabic) => ar ? arabic : en;
    const rows = [];
    let note = '';
    const put = (en,arabic,v,unit='money',digits=2) => {
      const row={label:T(en,arabic),v:Number(v),unit,digits};
      if(v instanceof Ratio)row.display=v.round(digits);
      rows.push(row);
    };
    const error = (fields,en,arabic) => ({fields,message:T(en,arabic)});
    const gap = (a,b,costs,labels) => {
      const delta = cents(a)-cents(b);
      put('Cost difference','فرق التكلفة',Math.abs(delta)/100);
      put(...costs[0],a);
      put(...costs[1],b);
      note = delta === 0 ? T('The totals are equal.','التكلفتان متساويتان.') : T(...labels[delta<0?0:1]);
    };
    if (Object.values(values).some(v => typeof v!=='number' || !Number.isFinite(v) || v<0))
      return error([],'Check every input.','تحقّق من جميع القيم.');
    switch(id) {
      case 'bids': {
        const {n,trips,a,af,b,bf}=values;
        if(trips>n) return error(['trips'],'Shipments cannot exceed the number of units.','لا يمكن أن يتجاوز عدد الشحنات عدد الوحدات.');
        const totalA=(cents(a)*n+cents(af)*trips)/100, totalB=(cents(b)*n+cents(bf)*trips)/100;
        gap(totalA,totalB,[['Offer A','العرض أ'],['Offer B','العرض ب']],
          [['Offer A costs less.','العرض أ أقل تكلفة.'],['Offer B costs less.','العرض ب أقل تكلفة.']]);
        break;
      }
      case 'tco': {
        const {buy,run,rate,years,end,sale}=values;
        const {total,running,final}=present(buy,run,exact(end).minus(sale),years,rate);
        put('Present cost','التكلفة الحالية',total);
        put('Present operating cost','القيمة الحالية للتشغيل',running);
        put('Present net disposal cost','القيمة الحالية لصافي التخلص',final);
        put('Total before discounting','الإجمالي قبل الخصم',exact(run).times(years).plus(buy).plus(end).minus(sale));
        if(total<0)note=T('Resale exceeds all other costs in present terms. Check the residual value.','تتجاوز القيمة الحالية للبيع مجموع التكاليف الأخرى. راجع القيمة المتبقية.');
        break;
      }
      case 'scoring': {
        const {q,wq,p,wp,s,ws}=values;
        if(cents(wq)+cents(wp)+cents(ws)!==10000) return error(['wq','wp','ws'],'Adjust the three weights to total 100%.','عدّل الأوزان الثلاثة ليكون مجموعها ١٠٠٪.');
        put('Score out of 100','النتيجة من ١٠٠',exact(q).times(wq).plus(exact(p).times(wp)).plus(exact(s).times(ws)).over(100),'points');
        put('Quality contribution','مساهمة الجودة',exact(q).times(wq).over(100),'points');
        put('Price contribution','مساهمة السعر',exact(p).times(wp).over(100),'points');
        put('Service contribution','مساهمة الخدمة',exact(s).times(ws).over(100),'points');
        break;
      }
      case 'savings': {
        const {n,old,ask,paid,fees}=values;
        const realized=exact(old).minus(paid).times(n);
        put('Net savings against prior price','صافي الوفر مقارنة بالسعر السابق',realized.minus(fees));
        put('Before implementation cost','قبل تكلفة التنفيذ',realized);
        put('Separate avoided increase','الزيادة المتجنّبة بصورة مستقلة',Math.max(0,cents(ask)-Math.max(cents(old),cents(paid)))*n/100);
        if(ask<old)note=T('The proposal is below the old price. No increase is attributed to avoidance.','السعر المقترح أقل من السابق، فلا توجد زيادة متجنّبة.');
        break;
      }
      case 'roi': {
        const {initial,benefit,cost,years}=values;
        const annual=exact(benefit).minus(cost),net=annual.times(years).minus(initial);
        put('Return on initial investment','العائد على الاستثمار الأولي',net.times(100).over(initial),'pct');
        put('Net benefit over the period','صافي المنفعة للفترة',net);
        put('Annual benefit after running cost','المنفعة السنوية بعد مصروف التشغيل',annual);
        if(annual>0) put('Estimated payback','مدة الاسترداد المقدّرة',exact(initial).over(annual),'years',3);
        if(net<0) note=T('The investment does not pay back within this period.','لا يُسترد الاستثمار خلال هذه الفترة.');
        break;
      }
      case 'should-cost': {
        const {material,loss,hours,wage,overhead,markup}=values;
        const gross=exact(material).times(100).over(exact(100).minus(loss));
        const labor=exact(hours).times(wage).times(exact(100).plus(overhead)).over(100);
        const direct=gross.plus(labor);
        put('Indicative unit price','سعر الوحدة التقديري',direct.times(exact(100).plus(markup)).over(100));
        put('Material including scrap','المواد شاملة الهدر',gross);
        put('Labor plus overhead','العمل والتكاليف غير المباشرة',labor);
        put('Markup amount','مبلغ الربح المضاف',direct.times(markup).over(100));
        break;
      }
      case 'make-buy': {
        const {n,make,fixed,opp,buy,switch:transition}=values;
        const internal=(cents(make)*n+cents(fixed)+cents(opp))/100;
        const external=(cents(buy)*n+cents(transition))/100;
        gap(internal,external,[['Make','التصنيع'],['Buy','الشراء']],
          [['Making costs less.','التصنيع أقل تكلفة.'],['Buying costs less.','الشراء أقل تكلفة.']]);
        break;
      }
      case 'eoq': {
        const {d,fee,carry}=values;
        const {q,best,annual}=lotSize(d,fee,carry);
        put('Units per order','وحدات لكل طلبية',best,'units',0);
        put('Theoretical EOQ','الكمية الاقتصادية النظرية',q,'units');
        put('Average orders per year','متوسط الطلبيات سنويًا',exact(d).over(best),'orders',4);
        put('Annual ordering and holding cost','تكلفة الطلب والاحتفاظ سنويًا',annual);
        if(best>d) note=T('This lot exceeds one year of demand. Check storage and planning horizon.','تتجاوز الطلبية احتياج السنة. راجع التخزين وأفق التخطيط.');
        break;
      }
      case 'carrying': {
        const {qty,price,cap,space,obsol}=values;
        const rate=exact(cap).plus(space).plus(obsol),stock=exact(qty).times(price);
        put('Annual carrying cost','تكلفة الاحتفاظ السنوية',stock.times(rate).over(100));
        put('Average inventory value','متوسط قيمة المخزون',stock);
        put('Total annual rate','إجمالي النسبة السنوية',rate,'pct');
        put('Annual cost per unit','التكلفة السنوية للوحدة',exact(price).times(rate).over(100));
        break;
      }
      case 'terms': {
        const {spend,before,after,rate,fee}=values;
        const cash=exact(spend).times(after-before).over(365);
        put('Working capital released','السيولة المتاحة من رأس المال العامل',cash);
        put('Change in days','تغيّر الأجل بالأيام',after-before,'days',0);
        put('Annual financing effect','أثر التمويل السنوي',cash.times(rate).over(100));
        put('Net annual benefit','صافي المنفعة السنوية',cash.times(rate).over(100).minus(fee));
        break;
      }
      case 'escalation': {
        const {base,share,start,end}=values;
        const relative=exact(end).over(start).minus(1);
        put('Adjusted payment','الدفعة المعدّلة',relative.times(share).over(100).plus(1).times(base));
        put('Index movement','تغيّر المؤشر',relative.times(100),'pct',4);
        put('Applied movement','التغيّر المطبّق',relative.times(share),'pct',4);
        put('Adjustment amount','قيمة التعديل',relative.times(share).times(base).over(100));
        break;
      }
      case 'maturity': {
        const keys=['plan','govern','market','award','manage','data'];
        const levels=keys.map(k=>values[k]);
        const total=levels.reduce((a,b)=>a+b,0), weakest=Math.min(...levels);
        put('Readiness','الجاهزية',total/24*100,'pct');
        put('Evidence points out of 24','نقاط الأدلة من ٢٤',total,'points',0);
        put('Lowest rating out of 4','أدنى تقييم من ٤',weakest,'points',0);
        const domains=[['Demand planning','تخطيط الطلب'],['Approval controls','ضوابط الاعتماد'],['Market analysis','تحليل السوق'],['Award documentation','توثيق الترسية'],['Contract follow-up','متابعة العقود'],['Data quality','جودة البيانات']];
        note=weakest===4?T('All areas are at the top of this scale. Validate the evidence independently.','جميع المجالات عند أعلى درجة. راجع الأدلة مراجعة مستقلة.'):
          T('Review first · ','راجع أولًا · ')+domains.filter((d,i)=>levels[i]===weakest).map(d=>T(...d)).join(T(', ','، '));
        break;
      }
      case 'risk': {
        const {p,loss,r,res,cost}=values;
        const before=exact(p).times(loss).over(100),after=exact(r).times(res).over(100);
        const reduction=before.minus(after).minus(cost);
        put('Net reduction in annual exposure','صافي انخفاض التعرض السنوي',reduction);
        put('Expected annual loss before','الخسارة السنوية المتوقعة قبل الإجراء',before);
        put('Expected annual loss after','الخسارة السنوية المتوقعة بعد الإجراء',after);
        put('Residual loss plus control cost','الخسارة المتوقعة المتبقية وتكلفة الإجراء',after.plus(cost));
        if(reduction.round()<0)note=T('Expected cost increases. Check whether the control is still required.','ترتفع التكلفة المتوقعة. تحقّق من مدى إلزامية الإجراء.');
        break;
      }
      case 'productivity': {
        const {a,ah,b,bh}=values;
        put('Change in output per hour','تغيّر الإنتاجية بالساعة',exact(b).times(ah).over(a).over(bh).minus(1).times(100),'pct');
        put('Previous transactions per hour','المعاملات في الساعة سابقًا',exact(a).over(ah),'rate',4);
        put('Current transactions per hour','المعاملات في الساعة حاليًا',exact(b).over(bh),'rate',4);
        put('Hours released at current volume','الساعات المتاحة عند الحجم الحالي',exact(b).times(ah).over(a).minus(bh),'hours');
        note=T('Hours released compare the time needed at the previous rate with actual hours now. Negative means extra hours.','الساعات المتاحة هي الوقت اللازم بالمعدل السابق مطروحًا منه الوقت الفعلي الحالي. القيمة السالبة تعني ساعات إضافية.');
        break;
      }
      case 'local-content': {
        const {total,local,unknown,target}=values;
        if(cents(local)+cents(unknown)>cents(total))return error(['local','unknown'],'Documented and pending amounts together exceed total spending.','يتجاوز مجموع المبلغ الموثّق والمعلّق إجمالي الإنفاق.');
        const gapToTarget=exact(total).times(target).over(100).minus(local);
        put('Documented share of spending','النسبة الموثقة من الإنفاق',exact(local).times(100).over(total),'pct');
        put('Gap to your target at fixed spend','الفجوة إلى هدفك مع ثبات الإنفاق',gapToTarget>0?gapToTarget:0);
        put('Share awaiting evidence','نسبة الإنفاق قيد التوثيق',exact(unknown).times(100).over(total),'pct');
        note=T('Planning only. Verify the classification and supporting evidence with the applicable authority.','للتخطيط فقط. تحقّق من التصنيف والأدلة وفق متطلبات الجهة المعنية.');
        break;
      }
      default: return error([],'Choose a calculator.','اختر حاسبة.');
    }
    if(rows.some(r=>!Number.isFinite(r.v)||Math.abs(r.v)>MAX))return error([],
      'Check the inputs. This example cannot display values above 10 trillion accurately.',
      'راجع المدخلات. لا يعرض هذا المثال قيمًا تتجاوز عشرة تريليونات بدقة.');
    return {rows,note};
  }
