// Bundled once per tool. Destinations are fixed local paths or controls on this page.
function ssStudioNext(destination, label, guidance) {
  'use strict';
  const ar = document.documentElement.lang === 'ar';
  const result = document.getElementById('iq-result');
  const save = document.getElementById('iq-save');
  const next = document.createElement('div');
  next.className = 'iq-next';
  const heading = document.createElement('h3');
  heading.textContent = ar ? 'الخطوة التالية' : 'Next step';
  const tip = document.createElement('p');
  tip.textContent = guidance;
  const reminder = document.createElement('p');
  reminder.id = 'iq-reminder';
  reminder.textContent = ar
    ? 'نزّل نسخة قبل تغيير الأداة أو اللغة. تبقى مدخلاتك في هذه الصفحة فقط.'
    : 'Download a copy before switching tools or languages. Your entries stay on this page.';
  next.append(heading, tip, reminder);

  // Keep the original download handlers, including the calendar option on renewals.
  const inline = result.contains(save);
  const actions = inline ? save.parentElement : document.createElement('div');
  if (!inline) {
    actions.className = 'iq-actions';
    const copy = document.createElement('button');
    copy.type = 'button';
    copy.textContent = save.textContent;
    copy.addEventListener('click', () => save.click());
    actions.append(copy);
  }
  actions.querySelector('.iq-follow')?.remove();
  const local = typeof destination !== 'string';
  const follow = document.createElement(local ? 'button' : 'a');
  follow.className = 'secondary iq-follow';
  follow.textContent = label;
  follow.setAttribute('aria-describedby', reminder.id);
  if (local) {
    follow.type = 'button';
    follow.addEventListener('click', () => {
      destination.focus({preventScroll:true});
      destination.scrollIntoView({block:'center',behavior:'instant'});
    });
  } else {
    follow.href = (ar ? '/ar/' : '/') + destination;
    follow.referrerPolicy = 'no-referrer';
  }
  actions.append(follow);
  next.append(actions);
  result.querySelector('.iq-next')?.remove();
  result.append(next);
}

// Keep the control row and the first result together on tall screens.
// On short screens use the result heading as the anchor.
function ssStudioShowReport(result) {
  'use strict';
  result.focus({preventScroll:true});
  const run=document.getElementById('iq-run');
  const bar=document.querySelector('body > header');
  const sticky=bar&&['fixed','sticky'].includes(getComputedStyle(bar).position);
  const top=(sticky?Math.max(0,bar.getBoundingClientRect().bottom):0)+16;
  const start=result.getBoundingClientRect().top;
  const controls=run?.getBoundingClientRect().top??start;
  const y=start-controls<Math.max(0,(window.innerHeight-top)*.58)?controls:start;
  window.scrollBy({top:y-top,behavior:'instant'});
  const ar=document.documentElement.lang==='ar';
  function update(){
    result.querySelectorAll('.iq-table').forEach(box=>{
      const toggle=box.previousElementSibling;
      if(!toggle?.classList.contains('iq-read-rows'))return;
      if(!box.hidden)toggle.hidden=box.scrollWidth<=box.clientWidth+1;
    });
  }
  for(const [n,box] of [...result.querySelectorAll('.iq-table')].entries()){
    const table=box.querySelector('table');
    if(!table||!table.tHead||!table.tBodies[0])continue;
    const btn=document.createElement('button');
    btn.type='button';
    btn.className='secondary iq-read-rows';
    btn.setAttribute('aria-pressed','false');
    const name=table.getAttribute('aria-label')||'';
    const label=ar?'قراءة حسب الصف':'Read by row';
    btn.textContent=label;
    btn.setAttribute('aria-label',label+' · '+name);
    const list=document.createElement('ol');
    list.className='iq-row-list';
    list.hidden=true;
    list.setAttribute('aria-label',name);
    list.id='iq-read-list-'+n;
    box.id='iq-read-grid-'+n;
    btn.setAttribute('aria-controls',box.id+' '+list.id);
    box.before(btn);box.after(list);
    btn.addEventListener('click',()=>{
      if(!list.children.length){
        const columns=Array.from(table.tHead.rows[0].cells,c=>c.textContent);
        for(const row of table.tBodies[0].rows){
          const li=document.createElement('li'),dl=document.createElement('dl');
          for(const [i,cell] of [...row.cells].entries()){
            const term=document.createElement('dt'),value=document.createElement('dd'),bdi=document.createElement('bdi');
            term.textContent=columns[i];
            bdi.textContent=cell.textContent;
            value.append(bdi);dl.append(term,value);
          }
          li.append(dl);list.append(li);
        }
      }
      list.hidden=!list.hidden;box.hidden=!list.hidden;
      btn.setAttribute('aria-pressed',String(box.hidden));
      update();
    });
  }
  update();
  if(typeof ResizeObserver==='function'&&!result.hasAttribute('data-report-fit')){
    new ResizeObserver(update).observe(result);
    result.setAttribute('data-report-fit','');
  }
}
