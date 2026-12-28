// This callback runs again after a language switch. Share only this page's
// drafts across those calls. No URL, browser storage or export holds the map.
(() => {
const drafts=new Map();
(window.SSLanguage?.init || (start => start({paired:false})))(lifetime => {
  'use strict';
  const root = document.querySelector('.sp-desk');
  if (!root) return;
  window.Sphere.activate(root);
  const ar = document.documentElement.lang === 'ar', t = (en, arabic) => ar ? arabic : en;
  const el = id => root.querySelector('#dk-' + id);
  function printOnly(key){
    // Leave the screen intact. Print only the requested check until preview closes.
    root.dataset.dkPrint=key;
    try {window.print();} catch (e) {endPrint();throw e;}
  }
  function endPrint(){delete root.dataset.dkPrint;}
  for(const event of ['afterprint','pagehide'])lifetime.listen?.(window,event,endPrint);
  root.addEventListener('input',endPrint);
  root.addEventListener('pointerdown',endPrint);
  root.addEventListener('keydown',endPrint);
  const fmt = n => n.toLocaleString(ar ? 'ar-SA-u-nu-arab' : 'en-US', {maximumFractionDigits:2});
  // Use integer halalas for the ratio and for deciding exact 0% and 100%.
  // The raw numeric ratio also feeds the chart and CSV, never the display string.
  const ratio=(part,total)=>{
    const n=BigInt(Math.round(part*100)), d=BigInt(Math.round(total*100));
    const points=Number((n*10000n+d/2n)/d);
    const bound=points===0&&n>0?'<':points===10000&&n<d?'>':'';
    const label=fmt(bound==='<' ? 0.01 : bound==='>' ? 99.99 : points/100)+t('%','٪');
    const value=Number(n*100n)/Number(d);
    const sign=bound||(n*10000n===d*BigInt(points)?'=':'≈');
    return {value,short:bound+label,expression:sign+' '+label};
  };
  const saveTable = (write,name,rows) => write('SS-Sphere-' + name + t('-EN','-AR') + '.csv', rows);
  function number(raw, count=false) {
    const s = raw.trim().replace(/[٠-٩۰-۹]/g,n => String(n.charCodeAt(0)&15))
      .replace(/٫/g,'.').replace(/٬/g,',');
    if (!/^(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d{1,2})?$/.test(s)) return null;
    const value = Number(s.replace(/,/g,''));
    return value <= 1e11 && (!count || Number.isInteger(value)) ? value : null;
  }
  const picker=el('picker'), a=el('a'), b=el('b');
  const fitMetric=fitChoice(picker);
  function setMetric(keepValues=false) {
    fitMetric();
    const item=picker.options[picker.selectedIndex], data=item.dataset;
    el('name').textContent=item.textContent;
    el('tip').textContent=data.tip;
    el('al').textContent=data.a;
    el('bl').textContent=data.b;
    a.inputMode=b.inputMode=picker.selectedIndex===0?'decimal':'numeric';
    if (!keepValues) {
      [a.value,b.value]=drafts.get(picker.value)||[data.n,data.d];
    }
    recordMetric();
  }
  function metric() {
    const count=picker.selectedIndex!==0;
    const first=number(a.value, count), total=number(b.value, count);
    const invalidA=first===null || (total>0 && first>total);
    const invalidB=total===null || total===0;
    a.setAttribute('aria-invalid',String(invalidA));
    b.setAttribute('aria-invalid',String(invalidB));
    const valid=!invalidA&&!invalidB, rate=valid?ratio(first,total):null;
    const value=rate?.value??0;
    const error=count ?
      t('Use whole counts from 0 to 100 billion. The total must be positive and at least as large as the first count.', 'أدخل أعدادًا صحيحة من صفر إلى ١٠٠ مليار. يجب أن يكون الإجمالي موجبًا وألا يقل عن العدد الأول.') :
      t('Enter amounts from 0 to 100 billion with up to two decimals. The total must be positive and cover the first amount.', 'أدخل مبالغ من صفر إلى ١٠٠ مليار بمنزلتين عشريتين كحد أقصى. يجب أن يكون الإجمالي موجبًا وألا يقل عن المبلغ الأول.');
    el('metricprint').disabled=el('metriccsv').disabled=!valid;
    el('inline').textContent=el('percent').textContent=valid?rate.short:'…';
    el('arc').setAttribute('stroke-dasharray', value + ' 100');
    el('arc').setAttribute('opacity',value===0?'0':'1');
    el('message').dir=valid?'ltr':'auto';
    el('message').textContent=valid ? fmt(first)+' ÷ '+fmt(total)+' × 100 '+rate.expression : error;
    return valid ? [[t('Indicator','المؤشر'), el('al').textContent, el('bl').textContent,t('Result (%)','النتيجة (%)'),t('Check','التحقق')],[el('name').textContent, first,total,value,el('tip').textContent]] : null;
  }
  const recordMetric=()=>{
    const sample=picker.selectedOptions[0].dataset;
    if(a.value===sample.n&&b.value===sample.d) drafts.delete(picker.value);
    else drafts.set(picker.value,[a.value,b.value]);
    metric();
  };
  const chooseMetric=()=>setMetric();
  picker.addEventListener('change', chooseMetric);
  [a,b].forEach(input=>input.addEventListener('input', recordMetric));
  el('reset').addEventListener('click',()=>{
    const sample=picker.selectedOptions[0].dataset;
    if((a.value||b.value)&&(a.value!==sample.n||b.value!==sample.d)&&
       !window.confirm(t('Restore the example for this indicator? Other indicators will keep their inputs.',
                         'هل تريد استعادة مثال هذا المؤشر؟ ستبقى مدخلات المؤشرات الأخرى كما هي.')))return;
    drafts.delete(picker.value);
    setMetric();
  });
  window.Sphere.pair(el('metriccsv'),write=>{const rows=metric();if(rows)saveTable(write,'KPI',rows);});
  el('metricprint').addEventListener('click',()=>{if(metric())printOnly('kpi');});
  if(!lifetime.paired && location.hash==='#otif')picker.value='2';
  lifetime.listen?.(window,'hashchange',()=>{
    if(location.hash==='#otif'&&picker.value!=='2'){
      picker.value='2';
      setMetric();
    }
  });
  setMetric(lifetime.paired);
  initQuantities(root,printOnly);

  const amounts=el('amounts');
  const supplier=i=>t('Supplier ','المورّد ')+fmt(i);
  const make=(tag, label)=>{
    const node=document.createElement(tag);
    if(label!==undefined)node.textContent=label;
    return node;
  };
  function shares() {
    const array=amounts.value.split(/\r?\n/).filter(line=>line.trim()).map((line,i)=>({row:i+1,amount:number(line)}));
    let message='';
    const bad=array.find(o=>o.amount===null);
    if(array.length>100) message=t('Use up to 100 suppliers.','أدخل ١٠٠ مورّد كحد أقصى.');
    else if(bad)message=supplier(bad.row)+t(' needs a nonnegative amount up to 100 billion with up to two decimal places.',' يحتاج إلى مبلغ من صفر إلى ١٠٠ مليار بمنزلتين عشريتين كحد أقصى.');
    else if(!array.some(o=>o.amount>0))message=t('Enter at least one positive amount.','أدخل مبلغًا موجبًا واحدًا على الأقل.');
    el('shareprint').disabled=el('sharecsv').disabled=!!message;
    el('rank-note').hidden=!!message||array.length<=5;
    amounts.setAttribute('aria-invalid', String(!!message));
    el('err').textContent=message;
    el('total').replaceChildren();
    el('ranks').replaceChildren();
    if(message)return null;
    // Sum in halalas, keeping the maximum of 10^15 below the safe integer limit.
    array.sort((a,b)=>b.amount-a.amount);
    const total=array.reduce((sum,o)=>sum+Math.round(o.amount*100),0)/100;
    const top=ratio(array[0].amount,total);
    const summary=make('strong',t('Largest share ','أكبر حصة '));
    const label=make('bdi',top.short);
    label.dir='ltr';
    summary.append(label);
    el('total').append(summary,make('p',t('Total of SAR ','إجمالي الإنفاق ')+fmt(total)+t(' · Supplier count ',' ريال · عدد المورّدين ')+fmt(array.length)));
    function renderBar(label,rate){
      const wrap=make('div'), line=make('div');
      const figure=make('bdi',rate.short);
      figure.dir='ltr';
      line.append(make('span',label),figure);
      const bar=make('progress');
      bar.setAttribute('aria-hidden','true');
      bar.max=100;
      bar.value=rate.value;
      wrap.append(line,bar);
      el('ranks').append(wrap);
    }
    const rows=[[t('Supplier','المورّد'),t('Spend (SAR)','الإنفاق (ريال)'),t('Share (%)','الحصة (%)')]];
    array.forEach((o,i)=>{
      const rate=ratio(o.amount,total);
      if(i<5) renderBar(supplier(o.row),rate);
      rows.push([supplier(o.row),o.amount,rate.value]);
    });
    if(array.length>5)renderBar(t('Others combined','بقية المورّدين معًا'),ratio(array.slice(5).reduce((sum,o)=>sum+Math.round(o.amount*100),0)/100,total));
    return rows;
  }
  amounts.addEventListener('input', shares);
  el('share-reset').addEventListener('click',()=>{
    if(amounts.value.trim()&&amounts.value!==amounts.defaultValue&&
       !window.confirm(t('Replace the supplier amounts you entered with the example?',
                         'هل تريد استبدال مبالغ المورّدين التي أدخلتها بمبالغ المثال؟')))return;
    amounts.value=amounts.defaultValue;
    shares();
  });
  window.Sphere.pair(el('sharecsv'),write=>{const rows=shares();if(rows)saveTable(write,'Shares',rows);});
  el('shareprint').addEventListener('click',()=>{if(shares())printOnly('calculate');});
  shares();

  const checks=[...root.querySelectorAll('.dk-check')];
  function review() {
    let verified=0, missing=0;
    const rows=[[t('Check','الفحص'),t('Test','الاختبار'),t('Status','الحالة'),t('Evidence reference','مرجع الدليل')]];
    checks.forEach(row=>{
      const status=row.querySelector('select');
      const ref=row.querySelector('input');
      const code=/[^\s\p{Default_Ignorable_Code_Point}\p{M}\p{Cc}\u0640]/u.test(ref.value)?ref.value.trim():'';
      const needsReference=status.value==='3'&&!code;
      if(needsReference)missing++;
      ref.setAttribute('aria-invalid',String(needsReference));
      if(code&&status.value==='3')verified++;
      // Both writers protect text independently. Retain the original reference.
      rows.push([row.querySelector('h3').textContent,row.querySelector('p').textContent,status.options[status.selectedIndex].textContent,code]);
    });
    el('progress').textContent=t('Verified with evidence ','فحوص موثّقة بالدليل ')+fmt(verified)+t(' of ',' من ')+fmt(checks.length);
    el('verify').textContent=missing ? t('Add a reference for each verified check before downloading.','أضف مرجعًا لكل فحص تم التحقّق منه قبل التنزيل.') :
      verified===checks.length ? t('Send your evidence to the authorized reviewer.','اعرض الأدلة على المراجع المخوّل.') : t('Resolve gaps with the provider and retest before any recommendation.','عالج الفجوات مع المزوّد وأعد الاختبار قبل تقديم أي توصية.');
    el('pilotcsv').disabled=missing>0;
    return missing ? null : rows;
  }
  root.querySelectorAll('.dk-check select,.dk-check input').forEach(input=>{
    input.addEventListener(input.tagName==='SELECT'?'change':'input',review);
  });
  window.Sphere.pair(el('pilotcsv'),write=>{const rows=review();if(rows)saveTable(write,'AI-Review',rows);});
  review();
  // Keep the restored pair together. Replacing either value with an example
  // here could change an indicator's denominator after Back.
  lifetime.listen?.(window,'pageshow',()=>{
    setMetric(true);
    shares();
    review();
  });
  window.Sphere.pair(el('sourcecsv'),write=>{
    const rows=[[t('Agency or topic','الجهة أو الموضوع'),t('Reference','المرجع'),t('Link','الرابط'),t('Publication date','تاريخ النشر'),t('Where to look','موضع المراجعة'),t('Checked on','تاريخ التحقق'),t('Applicable version','النسخة المنطبقة'),t('Project reference','مرجع المشروع'),t('Reviewer','المراجع'),t('Action','الإجراء')]];
    root.querySelectorAll('#saudi article a').forEach(link=>rows.push([link.closest('article').querySelector('h3').textContent,link.textContent,link.href,link.dataset.publication||'',link.dataset.cite||'','','','','','']));
    saveTable(write,'Saudi-Sources',rows);
  });
});
})();
