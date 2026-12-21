(() => {
  'use strict';
  const root = document.querySelector('.sp-desk');
  if (!root) return;
  const ar = document.documentElement.lang === 'ar', t = (en, arabic) => ar ? arabic : en;
  const el = id => root.querySelector('#dk-' + id);
  const fmt = n => n.toLocaleString(ar ? 'ar-SA-u-nu-arab' : 'en-US', {maximumFractionDigits:2});
  const pct = n => fmt(n) + t('%','٪');
  const csv = (name, rows) => window.Sphere.csv('SS-Sphere-' + name + t('-EN','-AR') + '.csv', rows);
  function number(raw, count=false) {
    const s = raw.trim().replace(/[٠-٩۰-۹]/g,n => String(n.charCodeAt(0)&15))
      .replace(/٫/g,'.').replace(/٬/g,',');
    if (!/^(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d{1,2})?$/.test(s)) return null;
    const value = Number(s.replace(/,/g,''));
    return value <= 1e11 && (!count || Number.isInteger(value)) ? value : null;
  }
  const picker=el('picker'), a=el('a'), b=el('b');
  function resetMetric() {
    const item=picker.options[picker.selectedIndex], data=item.dataset;
    el('name').textContent=item.textContent;
    el('tip').textContent=data.tip;
    el('al').textContent=data.a;
    el('bl').textContent=data.b;
    a.inputMode=b.inputMode=picker.selectedIndex===0?'decimal':'numeric';
    a.value=data.n;
    b.value=data.d;
    metric();
  }
  function metric() {
    const count=picker.selectedIndex!==0;
    const first=number(a.value, count), total=number(b.value, count);
    const invalidA=first===null || (total>0 && first>total);
    const invalidB=total===null || total===0;
    a.setAttribute('aria-invalid',String(invalidA));
    b.setAttribute('aria-invalid',String(invalidB));
    const valid=!invalidA&&!invalidB, value=valid ? first/total*100 : 0;
    const error=count ?
      t('Use whole counts from 0 to 100 billion. The total must be positive and at least as large as the first count.', 'أدخل أعدادًا صحيحة من صفر إلى ١٠٠ مليار. يجب أن يكون الإجمالي موجبًا وألا يقل عن العدد الأول.') :
      t('Enter amounts from 0 to 100 billion with up to two decimals. The total must be positive and cover the first amount.', 'أدخل مبالغ من صفر إلى ١٠٠ مليار بمنزلتين عشريتين كحد أقصى. يجب أن يكون الإجمالي موجبًا وألا يقل عن المبلغ الأول.');
    el('metriccsv').disabled=!valid;
    el('inline').textContent=el('percent').textContent=valid?pct(value):'…';
    el('arc').setAttribute('stroke-dasharray', value + ' 100');
    el('arc').setAttribute('opacity',value===0?'0':'1');
    el('message').dir=valid?'ltr':'auto';
    el('message').textContent=valid ? fmt(first)+' ÷ '+fmt(total)+' × 100 = '+pct(value) : error;
    return valid ? [[t('Indicator','المؤشر'), el('al').textContent, el('bl').textContent,t('Result (%)','النتيجة (%)'),t('Check','التحقق')],[el('name').textContent, first,total,+value.toFixed(6),el('tip').textContent]] : null;
  }
  picker.addEventListener('change', resetMetric);
  [a,b].forEach(input=>input.addEventListener('input', metric));
  el('reset').addEventListener('click', resetMetric);
  el('metriccsv').addEventListener('click',()=>{const rows=metric();if(rows)csv('KPI',rows);});
  resetMetric();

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
    el('sharecsv').disabled=!!message;
    amounts.setAttribute('aria-invalid', String(!!message));
    el('err').textContent=message;
    el('total').replaceChildren();
    el('ranks').replaceChildren();
    if(message)return null;
    // Sum in halalas, keeping the maximum of 10^15 below the safe integer limit.
    array.sort((a,b)=>b.amount-a.amount);
    const total=array.reduce((sum,o)=>sum+Math.round(o.amount*100),0)/100;
    const top=array[0].amount/total*100;
    const summary=make('strong',t('Largest share ','أكبر حصة ')+pct(top));
    el('total').append(summary,make('p',t('Total of SAR ','إجمالي الإنفاق ')+fmt(total)+t(' · Supplier count ',' ريال · عدد المورّدين ')+fmt(array.length)));
    function renderBar(label,value){
      const wrap=make('div'), line=make('div');
      line.append(make('span',label),make('bdi',pct(value)));
      const bar=make('progress');
      bar.setAttribute('aria-hidden','true');
      bar.max=100;
      bar.value=value;
      wrap.append(line,bar);
      el('ranks').append(wrap);
    }
    const rows=[[t('Supplier','المورّد'),t('Spend (SAR)','الإنفاق (ريال)'),t('Share (%)','الحصة (%)')]];
    array.forEach((o,i)=>{
      const value=o.amount/total*100;
      if(i<5) renderBar(supplier(o.row),value);
      rows.push([supplier(o.row),o.amount,+value.toFixed(6)]);
    });
    if(array.length>5)renderBar(t('Others combined','بقية المورّدين معًا'),array.slice(5).reduce((sum,o)=>sum+o.amount,0)/total*100);
    return rows;
  }
  amounts.addEventListener('input', shares);
  el('share-reset').addEventListener('click',()=>{amounts.value=amounts.defaultValue; shares();});
  el('sharecsv').addEventListener('click',()=>{const rows=shares();if(rows)csv('Shares',rows);});
  shares();

  const checks=[...root.querySelectorAll('.dk-check')];
  function review() {
    let verified=0, missing=0;
    const rows=[[t('Check','الفحص'),t('Test','الاختبار'),t('Status','الحالة'),t('Evidence reference','مرجع الدليل')]];
    checks.forEach(row=>{
      const status=row.querySelector('select');
      const ref=row.querySelector('input'), code=ref.value.trim();
      const needsReference=status.value==='3'&&!code;
      if(needsReference)missing++;
      ref.setAttribute('aria-invalid',String(needsReference));
      if(code&&status.value==='3')verified++;
      // Protect spreadsheet consumers against formulas in free text.
      const safe=/^[=+@\-＝＋＠－]/u.test(code) ? "'"+code : code;
      rows.push([row.querySelector('h3').textContent,row.querySelector('p').textContent,status.options[status.selectedIndex].textContent,safe]);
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
  el('pilotcsv').addEventListener('click',()=>{const rows=review();if(rows)csv('AI-Review',rows);});
  review();
  el('sourcecsv').addEventListener('click',()=>{
    const rows=[[t('Agency or topic','الجهة أو الموضوع'),t('Reference','المرجع'),t('Link','الرابط'),t('Checked on','تاريخ التحقق'),t('Applicable version','النسخة المنطبقة'),t('Project reference','مرجع المشروع'),t('Reviewer','المراجع'),t('Action','الإجراء')]];
    root.querySelectorAll('#saudi article a').forEach(link=>rows.push([link.closest('article').querySelector('h3').textContent,link.textContent,link.href,'','','','','']));
    csv('Saudi-Sources',rows);
  });
})();
