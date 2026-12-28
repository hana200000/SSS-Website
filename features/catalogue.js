/* Local filtering only. No query is copied to a URL, analytics, storage or another language. */
(() => {
 const root=document.getElementById('sk-directory');
 if(!root)return;
 const ar=document.documentElement.lang==='ar';
 const t=(a,b)=>ar?b:a;
 const $=k=>document.getElementById('sk-'+k);
 const cards=[...root.querySelectorAll('[data-sk-group]')];
 const groups=[...root.querySelectorAll('[data-formulas]')];
 const chips=[...root.querySelectorAll('[data-filter]')];
 const q=$('query'),clear=$('clear'),formulas=$('formulas');
 const norm=x=>x.toLowerCase().normalize('NFKD')
   .replace(/[\u0300-\u036f\u0640\u064b-\u065f\u0670]/g,'')
   .replace(/[أإآٱ]/g,'ا').replace(/[ىی]/g,'ي').replace(/ک/g,'ك').replace(/ة/g,'ه')
   .replace(/\b(?:[a-z]\.\s*){1,4}[a-z]\b\.?/g,s=>s.replace(/[.\s]/g,''))
   .replace(/[٠-٩]/g,c=>String(c.charCodeAt(0)-1632)).replace(/[۰-۹]/g,c=>String(c.charCodeAt(0)-1776))
   .replace(/[^a-z0-9\u0621-\u063a\u0641-\u064a]+/g,' ').trim();
 const number=x=>x.toLocaleString(ar?'ar-SA-u-nu-arab':'en-GB');
 const index=cards.map(el=>norm(el.textContent+' '+el.dataset.terms));
 let chosen='featured';
 const select=v=>{chosen=v;paint()};
 const empty=$('empty'),note=$('count');
 function paint(){
   const normalized=norm(q.value),words=normalized.split(' ').filter(Boolean);
   const requested=q.value.trim()!=='';
   const active=requested && chosen==='featured'?'all':chosen;
   let count=0,math=0;
   cards.forEach((el,i)=>{
     const inStage=active==='all'||(active==='featured'?i<6:el.dataset.skGroup===active);
     const visible=inStage&&(!requested||words.length>0&&words.every(w=>index[i].includes(w)));
     el.hidden=!visible;
     if(visible){count++;if(el.dataset.math)math++}
   });
   for(const item of chips)item.setAttribute('aria-pressed',String(item.dataset.filter===active));
   for(const group of groups)group.hidden=!group.querySelector('[data-math]:not([hidden])');
   $('cards').hidden=count===math;
   formulas.hidden=!math;
   formulas.open=Boolean(requested||active==='money');
   $('subtotal').textContent=number(math);
   clear.disabled=!requested&&chosen==='featured';
   empty.hidden=count>0;
   $('show').hidden=active!=='featured';
   note.textContent=active==='featured'?t('Six starting points','ستّ أدوات للبدء'):t('Matches','عدد النتائج')+' · '+number(count);
 }
 for(const button of chips)button.addEventListener('click',()=>{
   if(button.dataset.filter==='featured')q.value='';
   select(button.dataset.filter);
 });
 q.addEventListener('input',paint);
 q.addEventListener('keydown',e=>{
   if(e.key==='Escape'&&q.value){e.preventDefault();q.value='';paint()}
   if(e.key==='Enter'){
     e.preventDefault();
     const first=root.querySelector('[data-sk-group]:not([hidden]) a');
     if(first){if(first.closest('details'))formulas.open=true;first.focus()}
   }
 });
 function reset(){q.value='';select('featured');q.focus()}
 clear.addEventListener('click',reset);
 $('retry').addEventListener('click',reset);
 $('show').addEventListener('click',()=>{
   q.value='';select('all');
   const first=cards[6]?.querySelector('a');
   if(first)first.focus();
 });
 paint();$('controls').disabled=false;
 $('live').hidden=false;$('static').hidden=true;
})();
