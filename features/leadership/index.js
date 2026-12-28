(() => {
  'use strict';
  const root = document.getElementById('lx-index');
  if (!root) return;
  const ar = document.documentElement.lang === 'ar';
  const t = (en, arabic) => ar ? arabic : en;
  const id = key => root.querySelector('#ix-' + key);
  const fields = Array.from(root.querySelectorAll('fieldset'));
  const month = id('month'), base = id('base'), agree = id('agree');
  const now = new Date(Date.now() + 10800000);
  now.setUTCDate(1);
  now.setUTCMonth(now.getUTCMonth() - 1);
  const last = now.toISOString().slice(0,7);
  const previous = m => new Date(Date.UTC(+m.slice(0,4),+m.slice(5)-2,1)).toISOString().slice(0,7).replace('-','');
  const total = a => a.reduce((sum,n) => sum+n,0);
  const points = v => (v*100/24).toFixed(1);
  const name = f => f.querySelector('legend b').textContent;
  const step = (f,n) => f.querySelectorAll('label span')[n].textContent;
  const readings = () => fields.map(f => f.querySelector(':checked')?.value ?? '');
  let demo = false;
  let report = '';
  function render(){
    const raw = readings(), ratings = raw.map(Number);
    const count = raw.filter(Boolean).length;
    fields.forEach((f,i)=>f.querySelector('.ix-skip').disabled = !raw[i]);
    const m = month.value;
    const valid = /^20\d{2}-(0[1-9]|1[012])$/.test(m) && m <= last;
    const key = base.value.trim().toUpperCase();
    const match = /^SS1-(\d{6})-([0-4]{6})$/.exec(key);
    const ok = valid && match && match[1] === previous(m);
    const prior = ok && agree.checked ? match[2].split('').map(Number) : null;
    const complete = count === 6 && valid;
    const sum = total(ratings), change = prior ? sum-total(prior) : 0;
    id('message').textContent = !valid ? t('Select a completed month from January 2000 onwards.','اختر شهرًا مكتملًا بدءًا من يناير 2000.')
      : !key ? t('No comparison yet. Use the code from the previous month’s report.','للمقارنة، أدخل رمز التقرير من الشهر السابق.')
      : !ok ? t('Check the code. Expected month ','تحقّق من الرمز. الشهر المطلوب ') + previous(m)
      : !agree.checked ? t('Confirm that the scope and evidence rules match to compare.','أكّد تطابق النطاق ومعايير الإثبات للمقارنة.')
      : t('Comparison enabled for the previous month.','تم تفعيل المقارنة بالشهر السابق.');
    base.setAttribute('aria-invalid', String(Boolean(key && valid && !ok)));
    month.setAttribute('aria-invalid', String(!valid));
    id('example').disabled = !!(count || key || agree.checked || demo);
    id('demo').hidden = !demo;
    id('count').textContent = count+' / 6';
    id('score').textContent = complete ? points(sum) : '—';
    id('prior').textContent = prior ? points(total(prior)) : '—';
    id('delta').textContent = complete && prior ? (change>0 ? '+' : '') + points(change) : '—';
    id('save').disabled = !complete;
    id('full').hidden = !complete;
    id('note').textContent = !valid ? id('message').textContent : !complete ?
      t('Still to assess • ','محاور لم تُقيّم بعد • ')+fields.filter((f,i)=>!raw[i]).map(name).join(' · ')
      : demo ? id('demo').textContent : t('Keep your code private. It contains your ratings.','احتفظ بالرمز بسرية، فهو يتضمن تقييماتك.');
    const plan = id('plan');
    plan.replaceChildren();
    report = '';
    if(!complete) return;
    const code = (demo?'DEMO-':'')+'SS1-'+m.replace('-','')+'-'+raw.join('');
    id('code').textContent = code;
    id('code').parentElement.firstChild.textContent = demo
      ? t('Example code only. Excluded from future comparisons. ','رمز توضيحي فقط، لا يدخل في المقارنات المقبلة. ')
      : t('Code for next month ','رمز المقارنة للشهر القادم ');
    const lines = [t('SS Sphere | Procurement Excellence Index','إس إس سفير | مؤشر تميّز المشتريات')+' • '+m,
      demo ? id('demo').textContent : '', t('Index','المؤشر')+' • '+points(sum)+' / 100',
      t('Previous month','الشهر السابق')+' • '+id('prior').textContent,
      t('Change in points','التغيّر بالنقاط')+' • '+id('delta').textContent,
      id('message').textContent, t('Report code','رمز التقرير')+' • '+code,''];
    fields.forEach((f,i)=>{
      lines.push(name(f)+' • '+ratings[i]+'/4'+(prior?t(' (previous ',' (سابقًا ')+prior[i]+'/4)':'')+' • '+step(f,ratings[i]));
    });
    const priorities = fields.map((f,i)=>({f,r:ratings[i]})).filter(x=>x.r<4).sort((a,b)=>a.r-b.r).slice(0,3);
    lines.push('',id('full').querySelector('h3').textContent);
    if(!priorities.length){
      plan.textContent = t('All areas are at level 4. Retest a fresh sample next month and document exceptions.','بلغت جميع المحاور المستوى 4. افحص عيّنة جديدة الشهر المقبل ووثّق الاستثناءات.');
      lines.push(plan.textContent);
    }
    priorities.forEach(({f,r},i)=>{
      const days = 30*(i+1);
      const heading = t('By day '+days,'خلال '+days+' يومًا')+' • '+name(f)+' • '+t('Level ','المستوى ')+(r+1);
      const action = step(f,r+1);
      const owner = t('Suggested owner • ','المسؤول المقترح • ')+f.dataset.owner;
      const item = document.createElement('div');
      const title = document.createElement('strong'), detail = document.createElement('p'), link = document.createElement('a');
      title.textContent = heading;
      detail.textContent = action;
      link.href = f.dataset.link;
      link.textContent = t('Open guide','فتح الدليل');
      link.setAttribute('aria-label',link.textContent+' • '+name(f));
      item.append(title,detail,owner+' · ',link);
      plan.append(item);
      lines.push('',heading,action,owner,'https://ss-sphere.com'+f.dataset.link);
    });
    lines.push('',id('method').textContent,id('rules').textContent);
    report = lines.join('\r\n');
  }
  fields.forEach(f=>{
    const clear = document.createElement('button');
    clear.type = 'button';
    clear.className = 'ix-skip';
    clear.textContent = t('Leave unrated','ترك المحور بلا تقييم');
    clear.setAttribute('aria-label',clear.textContent+' • '+name(f));
    clear.addEventListener('click',()=>{
      const checked = f.querySelector(':checked');
      if(checked) checked.checked = false;
      render();
      f.querySelector('input').focus();
    });
    f.append(clear);
  });
  month.max = last;
  month.value = last;
  root.addEventListener('change', render);
  base.addEventListener('input', render);
  month.addEventListener('input', render);
  id('example').addEventListener('click',()=>{
    demo=true;
    month.value=last;
    base.value='SS1-'+previous(last)+'-211112';
    agree.checked=true;
    fields.forEach((f,i)=>f.querySelectorAll('input')[[3,2,3,1,2,3][i]].checked=true);
    render();
    id('reset').focus();
  });
  id('reset').addEventListener('click',()=>{
    if(!demo && (readings().some(Boolean)||base.value) && !window.confirm(t('Clear the current review and its comparison?','مسح المراجعة الحالية والمقارنة؟'))) return;
    demo=false;
    month.value=last;
    base.value='';
    agree.checked=false;
    root.querySelectorAll('input[type=radio]').forEach(r=>r.checked=false);
    render();
    month.focus();
  });
  id('save').addEventListener('click',()=>{
    render();
    if(!report) return;
    const url=URL.createObjectURL(new Blob(['\ufeff',report],{type:'text/plain;charset=utf-8'}));
    const a=document.createElement('a');
    a.download=(demo?'example-':'')+'ss-sphere-index-'+month.value+'-'+(ar?'ar':'en')+'.txt';
    a.href=url;
    a.hidden=true;
    root.append(a);
    a.click();
    a.remove();
    setTimeout(()=>URL.revokeObjectURL(url),30000);
  });
  render();
})();