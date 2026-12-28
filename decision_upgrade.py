"""Upgrade the bilingual decision tool in the clean site assembled from the archives."""
from pathlib import Path


def apply(root: Path):
    js = root / "assets/decision.js"
    css = root / "assets/decision.css"
    code = js.read_text(encoding="utf-8")

    def replace(old, new):
        nonlocal code
        if code.count(old) != 1:
            raise ValueError(f"Unexpected decision.js layout at {old[:45]}")
        code = code.replace(old, new)

    def region(start, end, new):
        a = code.index(start)
        b = code.index(end, a)
        replace(code[a:b], new)

    # Carry over the reviewed tie, eligibility and rounding corrections.
    if "const costLead=" not in code:
        replace("T(k,'ر.س.')", "T(k,'ر.س')")
        replace("const lead=lower<0", "const costLead=lower<0")
        replace("lead+T('. ', ' ')+memo.decision", "lead+'. '+memo.decision")
        replace("lead+T('. ', ' ')+m.decision", "lead+'. '+m.decision")
        region("        '<p>'+T('Use up to two decimal", '      \'</div><div class="ss-out', r"""        '<p>'+T('Use up to two decimal places. Amounts are calculated in minor units. Scores round once to two decimals, with halfway values rounded up. Equal rounded scores tie.','استخدم منزلتين عشريتين كحد أقصى. تُحسب المبالغ بأصغر وحدة نقدية، وتُقرّب الدرجة النهائية إلى منزلتين عشريتين مع تقريب النصف إلى الأعلى. تساوي الدرجات بعد التقريب يعني التعادل.')+'</p>')+
""")
        region('      \'<p class="ss-handoff', '      \'<div class="ss-paper', r"""      '<p class="ss-handoff"><a href="'+esc(contact)+'">'+T('Discuss a decision','ناقش قرارك معي')+'</a><br>'+T('This link sends no figures or names. Leave confidential details out of your message.','لا يرسل هذا الرابط أي مبالغ أو أسماء. تجنّب ذكر المعلومات السرية في رسالتك.')+'</p></div></div></div>'+
""")
        region('    const byYear=', '    if(!d.same)', r"""    // A break-even price can fall between two spendable cents. Report
    // adjacent attainable prices, rather than suggesting a tie at either.
    const annualN=values[1].op*y+delta,unitN=values[1].price*q+delta;
    const annual=annualN>=0&&(values[0].op!==0||values[1].op!==0||unitN<0);
    const numerator=annual?annualN:unitN,divisor=annual?y:q;
    const item=annual?T('annual operating cost','تكلفة التشغيل السنوية'):T('unit price','سعر الوحدة');
    let pivot;
    if(numerator<0){
      pivot=T('Reducing the second offer’s operation or unit price alone cannot close the gap.','لا يكفي تعديل سعر الوحدة وحده أو تكلفة التشغيل وحدها لسد الفارق في العرض الثاني.');
    }else if(numerator%divisor){
      const below=Math.floor(numerator/divisor);
      pivot=ar
        ?'بثبات بقية التكاليف، يرجح '+labels[1]+' من حيث التكلفة عند تحديد '+item+' بمبلغ '+amount(below)+'. وعند '+amount(below+1)+' يرجح '+labels[0]+'.'
        :'Holding other costs fixed, '+labels[1]+' costs less at '+amount(below)+' per '+(annual?'year of operation':'unit')+'. At '+amount(below+1)+', '+labels[0]+' costs less.';
    }else{
      const threshold=numerator/divisor;
      pivot=T('Holding other costs fixed, ','بثبات التكاليف الأخرى، تتعادل تكلفة ')+labels[1]+(annual?T(' breaks even at an annual operating cost of ',' عند تكلفة تشغيل سنوية قدرها '):T(' breaks even at a unit price of ',' عند سعر وحدة قدره '))+amount(threshold)+(threshold>0?T('. Below that, it costs less. Above it, the first offer costs less.','. دون ذلك يكون أقل تكلفة، وفوقه يكون العرض الأول أقل تكلفة.'):T('. Any increase favors the first offer.','. أي زيادة ترجّح العرض الأول من حيث التكلفة.'));
    }
    const volumeGrid=volumes(values,t,q,s);
    const crossingNote=volumeSummary(volumeGrid,labels);
    if(crossingNote)pivot+=' '+crossingNote;
""")
        region('      if(!problems.length)scores=', '    // Derive a cost-weight', r"""      if(!problems.length)scores=t.map((cost,j)=>{
        // Decision precision v4. Integral cents, weights and ratings keep the
        // exact ratio through the final half-up rounding to one hundredth.
        const denominator=BigInt(cost)*10000n;
        const merit=BigInt(ratings[j][0]*weights[1]+ratings[j][1]*weights[2]);
        const numerator=BigInt(Math.min(...t))*BigInt(weights[0])*10000n+BigInt(cost)*merit;
        return Number((numerator+denominator/2n)/denominator)/100;
      });
    }
""")
        region('    const winner=', '    const table=', r"""    // Keep a factual cost difference distinct from the eligibility decision.
    const lead=(problems.length?T('Cost only · ','التكلفة فقط · '):'')+costLead;
    const winner=scores?(scores[0]===scores[1]?-1:scores[0]>scores[1]?0:1):lower;
    const decision=problems.length?T('Hold the decision.','أجّل القرار.'):winner<0?(scores?T('Weighted scores tie at two decimals. Follow the approved tie-break rule.','تساوت الدرجات المرجحة بعد التقريب إلى منزلتين. طبّق قاعدة حسم التعادل المعتمدة.'):T('Tie. Apply the approved tie-break rule before proceeding.','تعادل. طبّق قاعدة حسم التعادل المعتمدة قبل المتابعة.')):
      T('Review ','راجع ')+labels[winner]+(scores?T(' first on weighted merit. Verify the scoring evidence before approval.',' أولًا وفق التقييم المرجح. تحقّق من أدلة الدرجات قبل الاعتماد.'):T(' first on cost. Verify quality and supply risk before approval.',' أولًا من حيث التكلفة. تحقّق من الجودة ومخاطر التوريد قبل الاعتماد.'));
""")
        region('    const rubric=scores?', '    const check=T', r"""    const rubric=scores?T('Weights for cost, quality and resilience are ','أوزان التكلفة والجودة والمرونة على الترتيب ')+weights.map(v=>format(v/100)+T('%','٪')).join(T(', ','، '))+T('. Cost score = 100 × lower cost ÷ offer cost. Round the final score half up to two decimals.','. درجة التكلفة = ١٠٠ × أقل تكلفة ÷ تكلفة العرض. تُقرّب الدرجة النهائية إلى منزلتين مع تقريب النصف إلى الأعلى.'):T('Quality and supply risk require a separate review.','تتطلب الجودة ومخاطر التوريد مراجعة مستقلة.');
""")
    compare=(Path(__file__).parent/'models/quantity.js').read_text(encoding='utf-8')
    replace('  function compute(d){', compare+'\n  function compute(d){')
    replace('return {errors,problems,lead,pivot,driver,decision,table,',
            'return {errors,problems,lead,pivot,driver,volumes:volumeGrid,decision,table,')
    replace("const splitOpen=!!$('split')?.open;", "const splitOpen=!!$('split')?.open,volumeOpen=!!$('volume')?.open;")
    replace("line(m.driver)+line(m.pivot)+'<details", "line(m.driver)+line(m.pivot)+volumeTable(m)+'<details")
    replace("if(splitOpen)$('split').open=true;", "if(splitOpen)$('split').open=true;\n    if(volumeOpen)$('volume').open=true;")
    replace("T('Hold the decision.','أجّل القرار.'):winner<0?", """T('Hold the decision.','أجّل القرار.'):
      Math.min(...t)<=0?T('Check zero or negative totals before choosing a supplier. Verify credits, residual value and missing costs.','راجع أي مجموع صفري أو سالب قبل اختيار المورّد. تحقّق من الأرصدة الدائنة والقيمة المتبقية والتكاليف الناقصة.'):winner<0?""")
    # Exact ratio of the opposing price and non-price deltas. Derive in
    # hundredths of a percent, then round just once to match the lab.
    region('      const costDiff=','    // Keep a factual cost difference',r"""      const moneyGap=BigInt(t[1]-t[0]);
      const merit=BigInt((ratings[0][0]-ratings[1][0])*weights[1]+(ratings[0][1]-ratings[1][1])*weights[2]);
      if(moneyGap*merit<0n){
        const abs=v=>v<0n?-v:v;
        const a=abs(merit)*BigInt(Math.max(...t));
        const b=abs(moneyGap)*10000n*BigInt(weights[1]+weights[2]);
        const top=10000n*a, bottom=a+b;
        if(top>=bottom&&top<=9999n*bottom){
          const crossing=Number((top+bottom/2n)/bottom)/100;
          pivot+=T(' Keeping the quality and resilience weight ratio fixed, the unrounded scores tie near a cost weight of ',' عند تثبيت نسبة وزني الجودة والمرونة، تتعادل الدرجات قبل التقريب عند وزن للتكلفة يقارب ')+format(crossing)+T('%. A higher cost weight favors ','٪. وزيادة هذا الوزن ترجّح ')+labels[moneyGap>0n?0:1]+'.';
        }
      }
    }
""")
    # Help buyers compare delivered costs immediately. All recurring inputs
    # remain available and are disclosed automatically in the multi-year case.
    replace("T('Per shipment','تكلفة الشحنة')", "T('Delivery per shipment','توصيل الشحنة الواحدة')")
    replace("T('Reset','مسح البيانات')", "activeExample?T('Use my own figures','أدخل بياناتي'):T('Reset','مسح البيانات')")
    replace("Your figures stay in this tab. Download a memo before leaving.", "Your figures stay in this tab. Enter zero for included delivery. Check eligibility before downloading.")
    replace("تبقى بياناتك في علامة التبويب هذه. نزّل المذكرة قبل المغادرة.", "تبقى بياناتك في هذه الصفحة. أدخل صفرًا إذا شمل السعر التوصيل، وتحقّق من الأهلية قبل التنزيل.")
    region('      \'<div class="ss-layout"', "      summary('judgment'", r"""      '<div class="ss-layout"><div class="ss-inputs"><div class="ss-period ss-pair">'+input('units',T('Quantity','الكمية'),1,'numeric')+input('ships',T('Shipments','عدد الشحنات'),1,'numeric')+'</div>'+
      cols(i=>list(i+'currency',T('Currency','العملة'),currencies.map(k=>[k,k]))+
        fields().filter(([k])=>k==='price'||k==='freight').map(([k,l])=>input(i+k,l,k==='price'?'':0)).join(''))+
      summary('more',T('Recurring and other costs','التكاليف المتكررة والأخرى'),
        '<p>'+T('Enter annual operation and maintenance for the full order. The other costs apply once. Use zero for anything already included.','أدخل تكلفة التشغيل والصيانة السنوية لكامل الطلب. تُحسب البنود الأخرى مرة واحدة. أدخل صفرًا للتكاليف المشمولة في السعر.')+'</p>'+
        input('years',T('Years','عدد السنوات'),1,'numeric')+
        cols(i=>fields().filter(([k])=>k!=='price'&&k!=='freight').map(([k,l])=>input(i+k,l)).join('')))+
""")
    replace("render(d,mode==='quantity'?['ssd-more']:[])", "render(d,mode==='tco'?['ssd-more']:[])")
    replace("const d={same:true", "const d={private:true,same:true")
    replace("activeExample='';render()", "activeExample='';render({private:true})")
    replace("T('/contact/','/ar/contact/')", "T('/contact/?topic=advisory','/ar/contact/?topic=advisory')")
    # The field may be anonymous, but entered labels must be distinguishable.
    region("    const normalizeName=", "    const values=sides.map", r"""    const normalizeName=x=>x.normalize('NFKC').replace(/[\p{Default_Ignorable_Code_Point}\p{M}\p{Cc}\u0640]/gu,'').replace(/\s+/g,' ').trim().toLowerCase();
    const normalized=labels.map(normalizeName);
    for(const [i,side] of sides.entries()){
      if(!normalized[i])fail(side+'name',T('Enter a visible label or leave it blank.','أدخل اسمًا ظاهرًا أو اترك الحقل فارغًا.'));
    }
    if(normalized[0]&&normalized[0]===normalized[1])fail('Bname',T('Use distinct names or leave both blank.','أدخل اسمين مختلفين أو اترك الحقلين فارغين.'));
""")
    # Incomplete decisions must never leak through the printed page.
    replace('<div id="ssd-download"', '<details id="ssd-preview" hidden><summary>\'+T(\'Preview the Word memo\',\'معاينة مذكرة وورد\')+\'</summary><div id="ssd-memo"></div></details><div id="ssd-download"')
    replace("    $('download').textContent='';", """    $('download').textContent='';
    $('preview').hidden=true;
    $('memo').replaceChildren();""")
    replace("    return incomplete?null:memo;", """    if(!incomplete){
      $('memo').innerHTML=$('paper').innerHTML;
      $('preview').hidden=false;
    }
    return incomplete?null:memo;""")
    replace("    if(open.includes('ssd-split')", """    if(open.includes('ssd-preview')&&!$('preview').hidden)$('preview').open=true;
    if(open.includes('ssd-split')""")
    replace("  reset();\n})();", r"""  // A private quick comparison populates the five costs only, never eligibility.
  // Communication stays in the same JavaScript realm. No query, storage or POST.
  host.addEventListener('ss-quick-check', event=>{
    const values=event.detail;
    if(!Array.isArray(values)||values.length!==5||
       !values.every((value,i)=>Number.isSafeInteger(value) && value>=(i?0:1) && value<=(i?100000000:1000000)))return;
    const [units,ua,fa,ub,fb]=values;
    const price=cents=>arabicDigits((cents/100).toFixed(2));
    const d={private:true,same:false,Apass:'',Bpass:'',Acurrency:'SAR',Bcurrency:'SAR',
      units:arabicDigits(units),years:arabicDigits(1),ships:arabicDigits(1),
      Aprice:price(ua),Bprice:price(ub),Afreight:price(fa),Bfreight:price(fb)};
    dirty=true;
    render(d,['ssd-judgment']);
    $('mode').textContent=T(
      'Carried over from the cost check. One shipment, excluding VAT. Check nonrecoverable tax, scope and eligibility before preparing your memo.',
      'نُقلت الأرقام من مقارنة التكاليف لشحنة واحدة دون الضريبة. تحقّق من الضريبة غير القابلة للاسترداد والنطاق والأهلية قبل إعداد المذكرة.');
    $('units').focus();
    event.preventDefault();
  }, {once:true});
  // Import a public lesson only. Reject arbitrary values and never serialize
  // private edits or include them in language links.
  const lesson=/^#example-([1-9][0-9]{1,3})$/.exec(location.hash);
  if(lesson&&Number(lesson[1])>=50&&Number(lesson[1])<=1000){
    loadExample(Number(lesson[1]));
    history.replaceState(null,'',location.pathname);
  } else reset();
})();""")
    # Preserve a usable cost preview when mandatory checks are outstanding.
    # A price or quantity error has no result to focus. Reveal its input.
    replace("""'aria-describedby="ssd-alert"'""", "''")
    replace("    $('results').onclick=()=>{$('live').focus();$('live').scrollIntoView({block:'center'})};", """    $('results').onclick=()=>{
      if(compute(raw()).errors.length){update(true);return}
      $('live').focus({preventScroll:true});
      $('live').scrollIntoView({block:'center'});
    };""")
    replace("      if(x!==null)return x;", """      if(x!==null)return x;
      if(!d[key].trim() && (key==='Aprice'||key==='Bprice')){
        return fail(key,T('Enter a unit price for ','أدخل سعر الوحدة في ')+offer(key[0])+'.');
      }""")
    region("    all('[aria-invalid]')", "    if(validate&&issues.length)", """    const issues=[...m.errors,...m.problems], incomplete=issues.length>0;
    $('export').disabled=$('print').disabled=incomplete;
    const show=dirty||validate||!m.errors.length;
    instructions(issues,!!m.errors.length,show);
""")
    region('  function jump(id)', '  const line=',
           Path(__file__).with_name("decision_feedback.js").read_text(encoding="utf-8")+"\n")
    # Offer inputs stay in the existing memory-only language component.
    files=Path(__file__).with_name('features')
    quote_parts=[(files/f).read_text(encoding='utf8') for f in
                 ('verify-model.js','quote-pair.js','decision-pair.js')]
    replace("'<legend>'+offer(i)+'</legend>'",
            """'<legend>'+offer(i)+'<bdi class="ss-supplier-id" dir="auto" data-label="'+i+'"></bdi></legend>'""")
    replace("    const d=raw(), m=compute(d);","""    const d=raw(), m=compute(d);
    for(const tag of all('.ss-supplier-id')){
      const label=d[tag.dataset.label+'name'].trim();
      const value=label?' · '+label:'';
      if(tag.textContent!==value)tag.textContent=value;
    }""")
    marker="  function render(data={},open=[]){"
    replace(marker,'\n;\n'.join(quote_parts)+'\n'+marker)
    replace("""'<div class="ss-layout"><div class="ss-inputs"><div class="ss-period ss-pair">'""",
            """pairBadge()+'<div class="ss-layout"><div class="ss-inputs">'+
      summary('pair',importedPair?T('Original quotes and import','العرضان الأصليان والاستيراد'):T('Load two quotes','تحميل عرضين'),pairIntro())+
      '<div class="ss-period ss-pair">'""")
    replace("    $('clear').onclick=()=>replace(reset);","    initPair(replace);\n    $('clear').onclick=()=>replace(reset);")
    replace('dirty=false;activeExample=mode;', "importedPair=null;pairDraft='';dirty=false;activeExample=mode;")
    replace("function reset(){dirty=false;", "function reset(){importedPair=null;pairDraft='';dirty=false;")
    js.write_text(code, encoding="utf-8", newline="\n")
    styles = css.read_text(encoding="utf-8")
    styles += """
#decision .ss-period.ss-pair {grid-template-columns:repeat(2,minmax(0,1fr))}
#decision .ss-period.ss-pair > :last-child {grid-column:auto}
#decision #ssd-preview {margin-top:.9rem;border-color:#9fb9b9}
#decision #ssd-memo {padding:.7rem;background:#fff;border-radius:.5rem}
#decision #ssd-memo h2 {font:inherit;font-weight:bold;font-size:1.18rem;letter-spacing:normal}
#decision #ssd-memo p {color:#1d384a}
#decision :is(input, select, button, summary, #ssd-live) {scroll-margin-block:7rem}
#decision #ssd-volume table{width:100%;table-layout:fixed;border-collapse:collapse;text-align:start}
#decision #ssd-volume :is(th,td){padding:.65rem .44rem;font-size:.94rem;vertical-align:top;text-align:start;font-variant-numeric:tabular-nums;overflow-wrap:anywhere;border-bottom:1px solid #cededc}
#decision #ssd-volume th:first-child{width:26%}
#decision #ssd-volume caption{text-align:start;font-size:1rem;font-weight:700;margin-bottom:.4rem}
#decision #ssd-volume .ss-reference{background:#def2ed}
#decision #ssd-volume small{display:block;color:#00624e;font-size:.8rem;font-weight:bold;margin-top:.2rem}
#decision #ssd-volume table+ p{font-size:.9rem;line-height:1.6}
#decision .ss-check input {width:24px;height:24px}
#decision input:not([type=checkbox]), #decision select, #decision .ss-action {border-color:#526f79}
#decision :is(input,select)[aria-invalid=true] {border:2px solid #99381f}
#decision #ssd-alert a {display:inline-block;color:#62340a;text-decoration:underline;text-underline-offset:.2em;min-height:32px;line-height:1.55;padding-block:.28rem}
#decision #ssd-alert a:focus-visible {outline:3px solid #005b97;outline-offset:2px}
#decision #ssd-reason {display:block;font-weight:600;font-size:.9rem;line-height:1.55;color:#8c2f14;overflow-wrap:anywhere}
#decision .ss-field:has(#ssd-reason) {justify-content:flex-start}
@container (max-width:24rem) {
  #decision #ssd-judgment .ss-cols {grid-template-columns:minmax(0,1fr)}
}
@container (max-width:21rem) {
  #decision .ss-head {grid-template-columns:1fr}
  #decision #ssd-lang {justify-self:start}
  #decision #ssd-memo {padding:.4rem}
}
@container (max-width:17rem) {
  #decision .ss-period.ss-pair {grid-template-columns:1fr}
}
@media print {
  #decision:has(#ssd-paper:empty) .ss-desk {display:none!important}
  #decision:has(#ssd-paper:empty)::before {content:"Complete the comparison before printing."}
  #decision:lang(ar):has(#ssd-paper:empty)::before {content:"أكمل المقارنة قبل الطباعة."}
}
"""
    styles+=(files/'decision-pair.css').read_text(encoding='utf8')
    css.write_text(styles, encoding="utf-8", newline='\n')
    for route, previous, title in (("decision", "Compare my offers", "Compare offers"), ("ar/decision", "قارن عروضي", "قارن العروض")):
        path = root / route / "index.html"
        page = path.read_text(encoding="utf-8")
        page = page.replace(f"<h1>{previous}</h1>", f"<h1>{title}</h1>")
        page = page.replace("Discounted cost &amp; three bids", "Life-cycle cost &amp; scoring")
        page = page.replace("Discounted cost & three bids", "Life-cycle cost &amp; scoring")
        page = page.replace("التكلفة المخصومة وثلاثة عروض", "تكلفة دورة الحياة وتقييم العروض")
        path.write_text(page, encoding="utf-8", newline='\n')
