/* Prices are compared in integer halalas after line-level rounding.
   No HTML, storage, network, dates or random values in this module. */
const decisionMath=(()=>{
 function parse(s,lo,hi,digits){
   s=String(s).trim().replace(/[٠-٩۰-۹]/g,n=>String(n.charCodeAt(0)&15)).replace(/٫/g,'.').replace(/٬/g,',');
   if(!/^(?:[0-9]+|[1-9][0-9]{0,2}(?:,[0-9]{3})+)(?:\.[0-9]+)?$/.test(s))return null;
   s=s.replaceAll(',','');
   if((s.split('.')[1]?.length||0)>+digits||s.length>20||!Number.isFinite(+s)||+s<+lo||+s>+hi)return null;
   return +s;
 }
 function compute(key,v,ar=false){
   const t=(x,y)=>ar?y:x;
   const [a,b,c,d,k]=v;
   const n=(x,p=2)=>new Intl.NumberFormat('en-US',{maximumFractionDigits:p,useGrouping:true}).format(x);
   const m=x=>ar?n(x/100)+' ريال':'SAR '+n(x/100);
   const pct=x=>n(x)+'%';
   const amount=(x,en,single,dual,few,many,other)=>!ar?n(x)+' '+en+(x===1?'':'s'):x===1?single:x===2?dual:n(x)+' '+(x%100>=3&&x%100<=10?few:x%100>=11?many:other);
   const units=x=>amount(x,'unit','وحدة واحدة','وحدتان','وحدات','وحدة','وحدة');
   const hours=x=>n(x)+t(' h',' ساعة');
   const mins=x=>n(x)+t(' min',' دقيقة');
   const days=x=>amount(x,'day','يوم واحد','يومان','أيام','يومًا','يوم');
   const cents=x=>Math.round(x*100);
   const round=(num,den)=>{
     const neg=num<0n;
     const raw=((neg?-num:num)*2n+den)/(den*2n);
     if(raw>BigInt(Number.MAX_SAFE_INTEGER))throw RangeError('result');
     return Number(neg?-raw:raw);
   };
   const ok=(level,title,explain,rows,formula='')=>({level,title,explain,rows,formula});
   const bar=(label,value,f=n,tone='')=>[label,value,f(value),tone];
   const invalid=(index,en,ab)=>({invalid:index,reason:t(en,ab)});
   const signed=(x,f)=>x<0?'−'+f(-x):x>0?'+'+f(x):f(0);
   const outstanding=(qs,good,hold)=>{
     const missing=qs.filter((q,i)=>!v[i]);
     return ok(missing.length?'stop':'review',missing.length?hold:good,missing.length?
        t('Resolve these checks first. ','احسم هذه الفحوص أولًا. ')+missing.join(t(' · ',' · ')):
        t('Pass the evidence to the authorised reviewer. This check grants no permission.','أحِل الأدلة إلى المراجع المخوّل. هذا الفحص لا يمنح أي صلاحية.'),
        [bar(t('Confirmed','المؤكّد'),qs.length-missing.length),bar(t('Outstanding','المعلّق'),missing.length,n,'alert')],(qs.length-missing.length)+' / '+qs.length);
   };
   switch(key){
    case 'stock':{
      if(b+c>a)return invalid(2,'Holds and reservations exceed the physical count.','المعزول والمحجوز يتجاوزان الجرد الفعلي.');
      const now=a-b-c,req=7*d,available=now+k,before=Math.max(3*d-now,0),lack=Math.max(before,req-available,0);
      const day=d===0?0:before?Math.floor(now/d)+1:lack?Math.floor(available/d)+1:0;
      return ok(lack?'stop':'review',lack?t(lack===1?'1 extra unit needed':n(lack)+' extra units needed','الكميّة الإضافية اللازمة · '+units(lack)):t('Seven days covered','تغطية الأيام السبعة'),
        !lack?t('No shortfall in this fixed-demand case. Check expiry and demand peaks.','لا يوجد عجز في حالة الطلب الثابت. افحص الصلاحية وذروة الطلب.'):
        t('First shortfall on day '+day+'. ','يبدأ العجز في اليوم '+day+'. ')+(before?t(n(before)+' of the extra units must arrive before day four.','يلزم وصول '+n(before)+' من الوحدات الإضافية قبل اليوم الرابع.'):t('Bring forward confirmed stock before then.','قدّم موعد الوارد المؤكد ليسبق ذلك اليوم.')),
        [bar(t('Usable now','المتاح الآن'),now,units),bar(t('Including day four','مع وارد اليوم الرابع'),available,units),bar(t('Seven days of demand','طلب سبعة أيام'),req,units,'compare')],
        'max(0, '+n(3*d)+' − '+n(now)+', '+n(req)+' − '+n(available)+') = '+n(lack));
    }
    case 'options':{
      const base=cents(a),total=base+b*cents(c),limit=cents(d),gap=limit-total;
      return ok(gap<0?'stop':'review',t('Possible commitment ','الالتزام المحتمل ')+m(total),gap<0?t('Exceeds the tested authority by ','يتجاوز التفويض المفترض بمقدار ')+m(-gap):t('Within the assumed band. Verify the actual delegation, tax basis and budget.','ضمن الحد المفترض. تحقّق من التفويض الفعلي وأساس الضريبة والميزانية.'),
        [bar(t('Base term','المدة الأساسية'),base,m),bar(t('With all options','مع جميع الخيارات'),total,m),bar(t('Delegation','التفويض'),limit,m,'compare')],n(a)+' + '+n(b)+' × '+n(c)+' = '+n(total/100));
    }
    case 'currency':{
      const local=cents(d),extra=cents(c);
      const landed=round(BigInt(cents(a))*BigInt(Math.round(b*10000)),10000n)+extra;
      const diff=landed-local,point=(local-extra)/cents(a);
      const title=diff>0?t('Domestic offer leads by ','يتقدّم العرض المحلي بمقدار ')+m(diff):diff<0?t('Import leads by ','يتقدّم المستورد بمقدار ')+m(-diff):t('Equal delivered cost','تساوت التكلفة شاملة التوصيل');
      const note=point>0?t('Break-even rate before rounding ≈ ','سعر التعادل قبل التقريب ≈ ')+(point<.0000005?'< 0.000001':n(point,6))+t(' SAR per EUR.',' ريال لليورو.'):t('The fixed local charges already equal or exceed the domestic bid. No positive rate breaks even.','المصاريف المحلية الثابتة وحدها تساوي العرض المحلي أو تتجاوزه. لا يوجد سعر تعادل موجب.');
      return ok('compare',title,note,[bar(t('Import','الاستيراد'),landed,m),bar(t('Local','المحلي'),local,m,'compare')],n(a)+' × '+n(b,4)+' + '+n(c)+' ≈ '+n(landed/100));
    }
    case 'export':{
      if(b>a)return invalid(1,'Verified unique tickets cannot exceed source tickets.','لا يمكن أن يتجاوز عدد البلاغات الفريدة المتحقق منها عدد بلاغات المصدر.');
      if(c>b)return invalid(2,'Count at most one correctly linked attachment per verified ticket.','احسب مرفقًا واحدًا على الأكثر لكل بلاغ تم التحقق منه.');
      const complete=a===c&&!!d;
      return ok(complete?'review':'stop',complete?t('Restore evidence complete','اكتملت أدلة الاستعادة'):t('Keep the pilot restricted','أبقِ التجربة مقيّدة'),
        t('Unverified tickets ','بلاغات غير مؤكدة ')+n(a-b)+t(' · unverified attachments ',' · مرفقات غير مؤكدة ')+n(a-c)+(d?'':t(' · independent restore still pending',' · الاستعادة المستقلة معلّقة')),
        [bar(t('Expected','المطلوب'),a),bar(t('Tickets','البلاغات'),b),bar(t('Attachments','المرفقات'),c)],n(c)+' / '+n(a)+' ≈ '+pct(c/a*100));
    }
    case 'recovery':{
      const cover=Math.round(a*10),chain=[b,c,d].reduce((s,x)=>s+Math.round(10*x),0),gap=cover-chain;
      return ok(gap<0||!k?'stop':'review',gap<0?t('Exposed for ','فجوة قدرها ')+hours(-gap/10):gap>0?t('Time in hand ','هامش زمني ')+hours(gap/10):t('No time in reserve','لا يوجد هامش زمني'),
        k?t('The separate route was tested. Confirm the same capacity is reserved under peak load.','اختُبر المسار المستقل. أكّد حجز السعة نفسها وقت الذروة.'):t('An untested route is still a common point of failure until independence is proven.','لم تثبت استقلالية المسار. قد يبقى الاعتماد على المصدر نفسه.'),
        [bar(t('Fallback','الاستمرار'),a,hours),bar(t('Recovery','التعافي'),chain/10,hours,'compare')],n(b)+' + '+n(c)+' + '+n(d)+' = '+n(chain/10));
    }
    case 'liquidity':{
      const pool=cents(a)+cents(b),base=cents(c),need=base+cents(d),gap=pool-need;
      return ok(gap<0?'stop':'review',gap<0?t('Stressed funding gap ','عجز التمويل عند التأخير ')+m(-gap):t('Remaining liquidity ','السيولة المتبقية ')+m(gap),
        t('Before the delay, the cash balance after early costs is ','قبل التأخير يبلغ الرصيد بعد التكاليف المبكرة ')+signed(pool-base,m)+t('. Verify dates and access to the funds.','. تحقّق من التواريخ وإمكانية استخدام الأموال.'),
        [bar(t('Available','المتاح'),pool,m),bar(t('Base need','الحاجة الأساسية'),base,m,'compare'),bar(t('With delay','مع التأخير'),need,m,'alert')],n(a)+' + '+n(b)+' − '+n(c)+' − '+n(d)+' = '+n(gap/100));
    }
    case 'welfare':{
      const need=a*b,short=Math.max(0,need-c);
      return ok(short||!d?'stop':'review',short?t('Missing assignments · ','تكليفات ناقصة · ')+n(short):t('Enough slots in total','العدد الإجمالي كافٍ'),
       d?t('Verify each night separately. Confirm outcomes with affected people through the protected process.','تحقّق من كل ليلة على حدة وأكّد النتيجة مع المعنيين عبر القناة المحمية.'):t('Independent follow-up is open. Extra slots alone cannot close a worker concern.','لم تكتمل المتابعة المستقلة. لا تكفي زيادة التكليفات لإقفال بلاغ العاملين.'),
       [bar(t('Required','المطلوب'),need),bar(t('Verified','المثبت'),c,n,'compare')],n(a)+' × '+n(b)+' = '+n(need));
    }
    case 'permissions':return outstanding([t('Identity or scope','الهوية أو النطاق'),t('Opening record','محضر الفتح'),t('Draft-only request','قصر الطلب على مسودة'),t('Enforced denials','فاعلية المنع')],t('Draft for human review','مسودة للمراجعة البشرية'),t('Block the request','امنع الطلب'));
    case 'custody':{
      if(c>b||b>0&&c===b)return invalid(2,'A repeat needs an original delivery.','يتطلب التكرار وجود تسليم أصلي.');
      const unique=b-c;
      if(unique>a)return invalid(1,'More distinct IDs than eligible firms. Check the recipient list.','المعرّفات الفريدة أكثر من المؤهلين. راجع قائمة المستلمين.');
      return ok(d&&unique===a?'review':'stop',unique<a?t('Missing confirmations · ','تأكيدات ناقصة · ')+n(a-unique):t('Counts agree','الأعداد متطابقة'),
        !d?t('Keep submissions sealed. Confirm the exact version and recipient IDs.','أبقِ العروض مغلقة. تحقّق من رقم الإصدار ومعرّفات المستلمين.'):unique<a?t('Escalate unequal delivery to the tender officer.','أحِل تفاوت التسليم إلى مسؤول المنافسة.'):t('Send the reconciliation for review. The official opening rule still applies.','أحِل المطابقة للمراجعة. تبقى قاعدة الفتح الرسمي سارية.'),
        [bar(t('Eligible','المؤهلون'),a),bar(t('Unique receipts','استلامات فريدة'),unique),bar(t('Repeats','التكرار'),c,n,'compare')],n(b)+' − '+n(c)+' = '+n(unique));
    }
    case 'offers':{
      const A=43200+2000*a,B=48000+800*a,gap=A-B;
      return ok('compare',gap===0?t('The offers tie','العرضان متساويان'):((gap>0?t('B costs ','تقل تكلفة ب بمقدار '):t('A costs ','تقل تكلفة أ بمقدار '))+m(Math.abs(gap)*100)+t(' less','')),
       a===6?t('This is the published basket. Confirm technical and commercial compliance before ranking.','هذه السلة المعلنة. تحقّق من المطابقة الفنية والتجارية قبل الترتيب.'):t('Sensitivity only. The published comparison remains six calls, where B costs SAR 2,400 less.','اختبار حساسية فقط. تبقى المقارنة المعلنة عند ستة استدعاءات وتقل فيها تكلفة ب بمقدار 2,400 ريال.'),
       [bar(t('A · travel added','أ · النقل إضافي'),A*100,m),bar(t('B · travel included','ب · النقل مشمول'),B*100,m,'compare')],
       'A = 43,200 + '+n(a)+' × 2,000 · B = 48,000 + '+n(a)+' × 800');
    }
    case 'award':{
      const fee=cents(a),discount=round(BigInt(fee)*BigInt(cents(b)),10000n);
      return ok(c&&d?'review':'stop',t('Apparent difference ','الفرق الظاهري ')+m(discount),
        !c?t('Coverage has changed. Keep the revision outside the comparison.','تغيّرت التغطية. أبقِ التعديل خارج المقارنة.'):!d?t('Coverage matches, but the process is unconfirmed. Preserve the original.','التغطية متطابقة لكن الإجراء لم يُحسم. احتفظ بالأصل.'):t('Return both versions for an authorised review. No savings are booked.','أحِل الإصدارين للمراجعة المخوّلة. لم يُسجّل أي وفر.'),
        [bar(t('Original','الأصلي'),fee,m),bar(t('Proposed','المقترح'),fee-discount,m,'compare')],n(a)+' × '+pct(b)+' ≈ '+n(discount/100));
    }
    case 'start':{
      if(a>b)return invalid(1,'For this case, arrival cannot precede dispatch.','في هذه الحالة لا يمكن أن يسبق الحضور الإرسال.');
      if(b>c)return invalid(2,'For this case, restart follows attendance.','تتبع إعادة التشغيل الحضور في هذه الحالة.');
      const event=(x,goal)=>x<=goal?t('met','ضمن المهلة'):mins(x-goal)+t(' late',' تأخير');
      return ok(b>120||c>480?'stop':'review',t('Arrival · ','الحضور · ')+event(b,120),t('Restart · ','التشغيل · ')+event(c,480)+t('. Counting from dispatch would show ','. القياس من الإرسال يظهر ')+mins(b-a)+t(' for arrival.',' للحضور.'),
      [bar(t('From log','من التسجيل'),b,mins),bar(t('From dispatch','من الإرسال'),b-a,mins,'compare'),bar(t('Arrival target','حد الحضور'),120,mins,'neutral')],n(b)+' − '+n(a)+' = '+n(b-a)+' · '+n(c)+' / 480');
    }

    case 'access':return outstanding([t('Fictional data','بيانات افتراضية'),t('Named read-only role','دور محدد للقراءة فقط'),t('Proof of denial','إثبات المنع'),t('Revocation','إلغاء الصلاحية')],t('Restricted pilot ready for review','التجربة المقيّدة جاهزة للمراجعة'),t('Keep access closed','أبقِ الوصول مغلقًا'));
    case 'release':{
      const cap=cents(a),before=cents(b),request=c*cents(d),room=cap-before-request,dup=room-request;
      return ok(room<0||!k?'stop':'review',room<0?t('Over the cap by ','تجاوز السقف بمقدار ')+m(-room):t('After one order · ','المتبقي بعد أمر واحد · ')+m(room),
       (k?t('Order found. Reuse its record and do not resubmit. ','وُجد الأمر. استخدم سجله ولا تكرّر الإرسال. '):t('Status unknown. Hold the retry. ','حالة الأمر مجهولة. علّق إعادة الإرسال. '))+t('Balance after a duplicate · ','الرصيد بعد التكرار · ')+signed(dup,m),
       [bar(t('Cap','السقف'),cap,m),bar(t('Used once','المرتبط بأمر واحد'),before+request,m),bar(t('If duplicated','عند التكرار'),before+2*request,m,'alert')],n(a)+' − '+n(b)+' − '+n(c)+' × '+n(d)+' = '+n(room/100));
    }
    case 'shipment':{
      const sent=a*b,got=c*b,gap=sent-got;
      return ok(gap?'stop':'review',gap>0?t('Missing · ','عجز · ')+units(gap):gap<0?t('Unexpected surplus · ','زيادة غير متوقعة · ')+units(-gap):t('Carton counts reconcile','تطابق عدد الصناديق'),
        gap?t('Trace the last signed handover. Preserve the claim deadline.','حدّد آخر عملية تسليم موقّعة وحافظ على مهلة المطالبة.'):t('Verify condition, lot and custody before acceptance.','تحقّق من الحالة والتشغيلة والحيازة قبل القبول.'),
        [bar(t('Sent','المشحون'),sent,units),bar(t('Received','المستلم'),got,units,'compare')],n(a)+' × '+n(b)+' − '+n(c)+' × '+n(b)+' = '+n(gap));
    }
    case 'defects':{
      if(b>a)return invalid(1,'Inspected pieces cannot exceed the receipt.','لا يجوز أن يتجاوز المفحوص المستلم.');
      if(c>b)return invalid(2,'Failures cannot exceed the inspected count.','لا يجوز أن يتجاوز المرفوض عدد المفحوص.');
      const good=b-c,pending=a-b;
      return ok(pending||c?'stop':'review',t('Conforming · ','المطابق · ')+n(good)+t(' of ',' من ')+n(a),
        t('Uninspected · ','غير المفحوص · ')+n(pending)+t(' · failed · ',' · المرفوض · ')+n(c)+t('. Quality authorisation is still required.','. يبقى إذن مسؤول الجودة لازمًا.'),
        [bar(t('Conforming','المطابق'),good),bar(t('Failed','المرفوض'),c,n,'alert'),bar(t('Uninspected','غير المفحوص'),pending,n,'compare')],n(good)+' + '+n(c)+' + '+n(pending)+' = '+n(a));
    }
    case 'invoice':{
      const price=cents(d),support=Math.min(a,b,c)*price,claim=c*price,due=claim-support;
      return ok(due||b>a?'stop':'review',t('Supported for review · ','المؤيّد للمراجعة · ')+m(support),
       t('Unmatched · ','غير المطابق · ')+m(due)+(b>a?t('. Recorded acceptance exceeds the order. Investigate the difference.','. القبول المسجّل يتجاوز الأمر. تحقّق من الفرق.'):t('. Match exact line IDs and previous payments. No payment is released.','. طابق معرّفات البنود والدفعات السابقة. لم تُصرف أي دفعة.')),
       [bar(t('Claimed','المطالبة'),claim,m),bar(t('Supported','المؤيّد'),support,m),bar(t('Unmatched','غير المطابق'),due,m,'alert')],n(Math.min(a,b,c))+' × '+n(d)+' = '+n(support/100));
    }
    case 'fraud':return outstanding([t('Trusted contact','قناة موثوقة'),t('Independent confirmation','تأكيد مستقل'),t('Separate reviewer','مراجع مستقل'),t('Invoice and hold status','الفاتورة وحالة التعليق')],t('Evidence ready for Finance','الأدلة جاهزة للمالية'),t('Maintain the payment hold','أبقِ الدفع معلّقًا'));
    case 'service':{
      if(b+c>a)return invalid(2,'Hits plus unknowns exceed eligible events.','مجموع النجاحات والمجهول يتجاوز البلاغات المشمولة.');
      const floor=100*b/a,ceiling=100*(b+c)/a;
      return ok(c||b<a?'stop':'review',c?t('Possible range · ','النطاق المحتمل · ')+pct(floor)+' – '+pct(ceiling):t('Confirmed on time · ','في الموعد · ')+pct(floor),
        t('Confirmed misses · ','الإخفاق المؤكّد · ')+n(a-b-c)+t(' · missing evidence · ',' · نقص الأدلة · ')+n(c)+t('. One event changes the rate by ≈ ','. يغيّر بلاغ واحد النسبة بنحو ')+n(100/a,5)+t(a===100?' percentage point.':' percentage points.',' نقطة مئوية.'),
        [bar(t('On time','في الموعد'),b),bar(t('Missed','متأخر'),a-b-c,n,'alert'),bar(t('Unknown','غير محسوم'),c,n,'compare')],n(b)+' / '+n(a)+' ≈ '+pct(floor)+(c?' · '+n(b+c)+' / '+n(a)+' ≈ '+pct(ceiling):''));
    }
    case 'index':{
      const start=cents(a),weight=cents(b),base=cents(c),end=cents(d);
      if(BigInt(start)*BigInt(end)>BigInt(Number.MAX_SAFE_INTEGER)*BigInt(base))return invalid(3,'Result exceeds safe currency precision. Check the base, series and input scale.','تتجاوز النتيجة دقة احتساب العملة. تحقّق من الأساس والسلسلة ووحدة الإدخال.');
      const change=round(BigInt(start)*BigInt(weight)*BigInt(end-base),10000n*BigInt(base));
      const whole=round(BigInt(start)*BigInt(end-base),BigInt(base)),after=start+change;
      return ok('compare',t('Eligible change · ','تغيّر الحصة المشمولة · ')+signed(change,m),
        t('New rate before limits · ','السعر الجديد قبل الحدود · ')+m(after)+t('. Applying the index to everything would change the rate by ','. لو طُبّق المؤشر على كامل السعر لتغيّر بمقدار ')+signed(whole,m)+'.',
        [bar(t('Original fee','السعر الأصلي'),start,m),bar(t('Weighted','بعد الترجيح'),after,m),bar(t('If applied to all','تطبيق كامل'),start+whole,m,'compare')],
        n(a)+' × '+pct(b)+' × ('+n(d)+' / '+n(c)+' − 1) ≈ '+n(change/100));
    }
    case 'exit':{
      const required=b+c+d,margin=a-required;
      return ok(margin<=0?'stop':'review',margin<0?t('Short by ','العجز · ')+days(-margin):margin>0?t('Time in reserve · ','هامش زمني · ')+days(margin):t('No margin remains','لا يوجد هامش زمني'),
       margin<=0?t('Escalate now. Check the contractual time of receipt and contingency route.','صعّد الآن. راجع توقيت الاستلام التعاقدي والمسار الاحتياطي.'):t('Check the actual receipt deadline. Assign open claims and handover actions.','تحقّق من موعد الاستلام الفعلي وحدّد مسؤولي المطالبات المفتوحة والتسليم.'),
       [bar(t('Available','المتاح'),a,days),bar(t('Required','اللازم'),required,days,'compare')],n(a)+' − ('+n(b)+' + '+n(c)+' + '+n(d)+') = '+n(margin));
    }
    default:throw RangeError('scenario');
   }
 }
 return {parse,compute};
})();
