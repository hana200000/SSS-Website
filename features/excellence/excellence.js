(() => {
'use strict';
const ux=document.querySelector('#ux'), ar=document.documentElement.lang==='ar', t=(en,arabic)=>ar?arabic:en;
const $=id=>ux.querySelector('#ux-'+id), cards=[...$('bank').children], selected=new Map(), onPlan=$('plan');
const paths={
 leader:['strategy','stakeholders','coverage','risk','value','dashboard'],
 buyer:['market','scope','pqq','rfp','technical','commercial','negotiation'],
 analyst:['dashboard','value','coverage','delivery','cycle','review-ai'],
 risk:['diligence','resilience','risk','contract','scorecard','change']
};
const clean=s=>s.normalize('NFKD').toLowerCase().replace(/[\u0640\u064B-\u065F\u0670\u0300-\u036f]/g,'').replace(/ى/g,'ي').replace(/ة/g,'ه').trim();
const title=c=>c.querySelector('h2').textContent, label=c=>c.querySelector('p').textContent;
const lookup=new Map(cards.map(c=>[c,clean(c.dataset.terms+' '+c.textContent)]));
let group='';
function filter(){
 const words=clean($('q').value).split(/\s+/), key=$('path').value, path=paths[key];
 const ordered=path?path.map(id=>cards.find(c=>c.id===id)):cards;
 let count=0;
 for(const c of cards) c.hidden=true;
 for(const c of ordered){
   $('bank').append(c);
   c.hidden=!!group&&c.dataset.kind!==group||!words.every(w=>lookup.get(c).includes(w));
   if(!c.hidden) count++;
 }
 for(const b of $('groups').children)b.setAttribute('aria-pressed',b.dataset.group===group);
 $('hits').textContent=(count?t(count+' guides',count+' من الأدلة'):t('No matches. Try fewer words or clear filters.','لا توجد نتائج. جرّب كلمات أقل أو امسح عوامل التصفية.'))+
  (key==='leader'?t(' · Start with two guides per month.',' · ابدأ بدليلين كل شهر.'):'');
}
function reset(){group='';$('path').value=$('q').value='';filter()}
$('reset').onclick=reset;
$('groups').onclick=e=>{const b=e.target.closest('button');if(b){group=b.dataset.group;filter()}};
$('path').onchange=()=>{group='';filter()};$('q').oninput=filter;
function go(id){
 const c=cards.find(c=>c.id===id);
 if(!c)return;
 if(c.hidden)reset();
 c.querySelector('details').open=true;
 c.querySelector('summary').focus({preventScroll:true});
 c.scrollIntoView({block:'start'});
}
window.addEventListener('hashchange',()=>go(location.hash.slice(1)));
ux.addEventListener('click',e=>{
 const a=e.target.closest('a[href^="#"]');
 if(a&&a.hash===location.hash)go(a.hash.slice(1));
});
function mark(c){
 const b=c.querySelector('button'),active=selected.has(c);
 b.setAttribute('aria-pressed',active);
 b.setAttribute('aria-label',(active?t('Remove from plan','إزالة من الخطة'):t('Add to plan','أضف للخطة'))+' · '+title(c));
 $('count').textContent=selected.size;
}
function plan(){
 const p=$('short');p.replaceChildren();
 const node=(el,v,parent=p)=>{const n=document.createElement(el);n.textContent=v;parent.append(n);return n};
 node('h2',t('My action plan','خطة عملي'));
 node('p',t('Only on this page. Download before leaving or switching language. Use role names, not personal details.','تبقى الخطة في هذه الصفحة فقط. نزّلها قبل المغادرة أو تغيير اللغة. استخدم المسميات الوظيفية دون بيانات شخصية.'));
 if(!selected.size){node('p',t('Bookmark a guide to add an action.','اختر الإشارة المرجعية على أي دليل لإضافة إجراء.'));return}
 for(const [c,item] of selected){
  const row=node('div','');row.className='ux-task';
  const tick=node('input','');tick.type='checkbox';tick.checked=item.done;
  tick.setAttribute('aria-label',t('Completed','تم')+' · '+title(c));tick.onchange=()=>item.done=tick.checked;
  const a=node('a',title(c),row);a.href='#'+c.id;row.prepend(tick);
  for (const [key,caption] of [['owner',t('Owner role','المسؤول')],['date',t('Due date','الموعد')]]){
   const l=node('label',caption,row);const f=node('input','',l);f.type=key==='date'?'date':'text';f.autocomplete='off';f.maxLength=60;f.value=item[key];f.oninput=()=>item[key]=f.value;
  }
  const del=node('button',t('Remove','إزالة'),row);del.className='ux-link';del.setAttribute('aria-label',del.textContent+' · '+title(c));del.onclick=()=>{selected.delete(c);mark(c);plan();onPlan.focus()};
 }
 const save=node('button',t('Download action plan · TXT','تنزيل خطة العمل · TXT'));save.className='ux-btn dark';
 save.onclick=()=>{
   const lines=['SS Sphere  /  '+t('Procurement action plan','خطة عمل المشتريات')];
   for (const [c,item] of selected){
     lines.push('',(item.done?'[x] ':'[ ] ')+title(c),label(c),t('Owner','المسؤول')+' — '+(item.owner||'…')+'   '+t('Due','الموعد')+' — '+(item.date||'…'),c.querySelector('[download]').href.split('/').pop());
     for(const row of c.querySelectorAll('dl div'))lines.push(row.firstElementChild.textContent+' — '+row.lastElementChild.textContent);
   }
   const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff'+lines.join('\r\n')],{type:'text/plain;charset=utf-8'}));a.download='SS-Sphere-plan-'+(ar?'AR':'EN')+'.txt';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),30000);
 };
}
for(const c of cards)c.querySelector('button').onclick=()=>{
 if(selected.has(c)) selected.delete(c);else selected.set(c,{done:false,owner:'',date:''});
 mark(c);plan();
};
onPlan.onclick=()=>{const box=$('short');box.hidden=!box.hidden;onPlan.setAttribute('aria-expanded',!box.hidden)};
filter();plan();go(location.hash.slice(1));
})();
