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
    const unitGap=values[0].price-values[1].price;
    if(unitGap){
      const fixedGap=q*unitGap-delta,cross=fixedGap/unitGap;
      if(cross>=s&&cross<=10000000){
        const higher=labels[unitGap<0?0:1],lower=labels[unitGap<0?1:0];
        if(fixedGap%unitGap){
          const low=count(Math.floor(cross)),high=count(Math.ceil(cross));
          pivot+=ar?' إذا ثبتت التكاليف الأخرى، فإن الكمية '+low+' ترجّح '+lower+' والكمية '+high+' ترجّح '+higher+' من حيث التكلفة.'
            :' With other costs fixed, '+lower+' costs less at quantity '+low+' and '+higher+' at quantity '+high+'.';
        }else{
          const quantity=ar?(cross===1?'وحدة واحدة':cross===2?'وحدتين':count(cross)+(cross<=10?' وحدات':' وحدة')):count(cross)+(cross===1?' unit':' units');
          pivot+=T(' With other costs fixed, costs match at ',' بثبات التكاليف الأخرى تتعادل التكلفة عند ')+quantity+T('. Higher volume favors ','. زيادة الكمية ترجّح ')+higher+'.';
        }
      }
    }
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
    replace("  reset();\n})();", r"""  // Import a public lesson only. Reject arbitrary values and never serialize
  // private edits or include them in language links.
  const lesson=/^#example-([1-9][0-9]{1,3})$/.exec(location.hash);
  if(lesson&&Number(lesson[1])>=50&&Number(lesson[1])<=1000){
    loadExample(Number(lesson[1]));
    history.replaceState(null,'',location.pathname);
  } else reset();
})();""")
    js.write_text(code, encoding="utf-8")
    styles = css.read_text(encoding="utf-8")
    styles += """
#decision .ss-period.ss-pair {grid-template-columns:repeat(2,minmax(0,1fr))}
#decision .ss-period.ss-pair > :last-child {grid-column:auto}
#decision #ssd-preview {margin-top:.9rem;border-color:#9fb9b9}
#decision #ssd-memo {padding:.7rem;background:#fff;border-radius:.5rem}
#decision #ssd-memo h2 {font:inherit;font-weight:bold;font-size:1.18rem;letter-spacing:normal}
#decision #ssd-memo p {color:#1d384a}
#decision :is(input, select, button, summary, #ssd-live) {scroll-margin-block:7rem}
#decision .ss-check input {width:24px;height:24px}
#decision input:not([type=checkbox]), #decision select, #decision .ss-action {border-color:#526f79}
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
    css.write_text(styles, encoding="utf-8")
    for route, previous, title in (("decision", "Compare my offers", "Compare offers"), ("ar/decision", "قارن عروضي", "قارن العروض")):
        path = root / route / "index.html"
        page = path.read_text(encoding="utf-8")
        page = page.replace(f"<h1>{previous}</h1>", f"<h1>{title}</h1>")
        page = page.replace("Discounted cost &amp; three bids", "Life-cycle cost &amp; scoring")
        page = page.replace("Discounted cost & three bids", "Life-cycle cost &amp; scoring")
        page = page.replace("التكلفة المخصومة وثلاثة عروض", "تكلفة دورة الحياة وتقييم العروض")
        path.write_text(page, encoding="utf-8")
