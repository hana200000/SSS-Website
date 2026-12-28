/* Only a matching pair with firm, on-time arrivals can leave the checker as
   comparison inputs. The full review CSV stays available for unresolved cases. */
const pairKit=createQuotePair(M);
const pairExample='DEMO-X1\tEAST\t240\t41.25\t360\t10260\tARRIVE_BY\t8\nDEMO-Y2\tWEST\t240\t42.50\t0\t10200\tARRIVE_BY\t9';
function preparePair(report){
  const pair=pairKit.fromReview(report,mode()!=='custom');
  const reasons={
    review:t('Resolve every discrepancy before moving prices to the comparison. Keep the review CSV to follow up.',
             'عالج كل اختلاف قبل نقل الأسعار إلى المقارنة. احتفظ بملف المراجعة للمتابعة.'),
    count:t('A comparison needs exactly two source rows and two matching draft rows. Keep a complete review of every offer.',
            'تحتاج المقارنة إلى صفّين في المصدر وصفّين مطابقين في المسودة. احتفظ بمراجعة كاملة لجميع العروض.'),
    due:t('Confirm the required arrival day first.','حدّد موعد الوصول المطلوب أولًا.'),
    distinct:t('Use a different supplier code and reference for each offer.','استخدم رمز مورّد ومرجعًا مختلفين لكل عرض.'),
    numbers:t('Confirm the quantity, unit price, freight and total for each offer.',
              'تحقّق من الكمية وسعر الوحدة والشحن والإجمالي في كل عرض.'),
    math:t('Resolve the difference in the quoted total.','عالج فرق الإجمالي المذكور في العرض.'),
    quantity:t('Both suppliers must quote for the same quantity.','يجب أن يغطي العرضان الكمية نفسها.'),
    arrival:t('Obtain firm arrival commitments by the deadline for both offers. A dispatch date alone is insufficient.',
              'اطلب من المورّدين التزامًا بالوصول ضمن المهلة. لا يكفي تحديد موعد الإرسال.')
  };
  txt('pair-status',pair.error?(reasons[pair.error]||reasons.review):
    t('Each row agrees with its source. Confirm the records were checked independently. Save the inputs and select the file in Compare offers.',
      'يتطابق كل صفّ مع مصدره. تأكّد من مراجعة السجلّين بشكل مستقل. احفظ المدخلات واختر الملف في أداة «قارن العروض».'));
  show('pair-save',!pair.error);
  show('pair-open',!pair.error);
  show('pair-sample',!!pair.error);
  show('pair-note',!pair.error);
  el('pair-save').disabled=!!pair.error;
}
click('pair-sample',()=>{
  if(!replaceOK())return;
  el('source').value=pairExample;
  el('draft').value=pairExample;
  el('due').value='10';
  el('setup').open=false;
  check(false);
  el('pair-save').focus({preventScroll:true});
  el('pair').scrollIntoView({block:'center',behavior:'instant'});
});
S.pair(el('pair-save'),write=>{
  if(!active)return;
  const fresh=M.reconcile(...values()), ready=pairKit.fromReview(fresh,mode()!=='custom');
  const last=pairKit.fromReview(active,mode()!=='custom');
  if(ready.error||ready.text!==last.text){changed();return;}
  write('SS-Sphere-comparison.tsv',ready.text);
  txt('pair-status',t('Choose Load two quotes in Compare offers. Check the supplier codes and prices before applying the file.',
      'اختر «تحميل عرضين» في صفحة «قارن العروض». راجع رمزي المورّدين والأسعار قبل تطبيق الملف.'));
},(name,text)=>S.download(name,'\ufeff'+text,'text/tab-separated-values;charset=utf-8'));
