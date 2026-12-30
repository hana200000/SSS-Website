function bootLabs(initial){
 const root=document.getElementById('pt-tests');if(!root)return;
 const ar=document.documentElement.lang==='ar',t=(en,ab)=>ar?ab:en;
 const $=(q,n=root)=>n.querySelector(q),all=(q,n=root)=>[...n.querySelectorAll(q)];
 const make=(tag,s,c)=>{const x=document.createElement(tag);if(s!=null)x.textContent=s;if(c)x.className=c;return x};
 const labs=all('.pt-lab'),byID=new Map(labs.map(n=>[n.id,n]));
 const active=$('#pt-pick'),saved=$('#pt-saved'),evt=$('#pt-event');
 const links=all('a.pt-tile');
 const receipts=new Map(initial?.saved||[]);
 const records=lab=>all('[data-var]',lab);
 const values=lab=>records(lab).map(n=>n.value);
 const typed=lab=>records(lab).map(n=>decisionMath.parse(n.value,n.dataset.lo,n.dataset.hi,n.dataset.digits));
 const safe=lab=>typed(lab).every(Number.isFinite);
 const result=(key,v)=>decisionMath.compute(key,v,ar);
 function put(lab,v){
   records(lab).forEach((n,i)=>n.value=String(v[i]));
 }
 const label=n=>$('span',n.closest('label')).textContent;
 const current=(el,ok)=>ok?el.setAttribute('aria-current','true'):el.removeAttribute('aria-current');
 const hash=id=>{const code=id?'#'+id:'';document.querySelectorAll('a.language').forEach(link=>link.hash=code)};
 function jump(n){n.focus({preventScroll:true});n.scrollIntoView({block:'start',behavior:'instant'})}
 function choose(id,focus,historyChange){
   if(!byID.has(id)&&!['tests','brief'].includes(id))return;
   if(historyChange&&location.hash!=='#'+id)history.pushState(null,'','#'+id);
   hash(id);
   if(!byID.has(id)){
     if(focus)jump($('#'+id+' h2'));return;
   }
   active.value=id;
   for(const lab of labs)lab.hidden=lab.id!==id;
   for(const a of links)current(a,a.hash==='#'+id);
   if(id==='offers')hero();
   render(byID.get(id));
   if(focus)jump($('h2',byID.get(id)));
 }
 function chart(rows,host){
   const max=Math.max(.00000001,...rows.map(r=>r[1]));
   host.replaceChildren();
   rows.forEach(([name,value,read,tone])=>{
     const item=make('div',null,'pt-bar'),header=make('div');
     const amount=make('bdi',read);
     header.append(make('span',name),amount);
     const meter=make('div'),ink=make('i');
     meter.setAttribute('aria-hidden','true');
     ink.style.width=(value/max*100)+'%';ink.dataset.tone=tone;
     meter.append(ink);item.append(header,meter);host.append(item);
   });
 }
 function render(lab){
   const shell=$('.pt-answer',lab),status=$('.pt-status',shell);
   const band=$('span',status),title=$('strong',status),message=$('p',status);
   const action=$('button[data-save]',lab),formula=$('.pt-formula',shell);
   const bars=$('.pt-bars',lab);
   const inputs=records(lab),v=typed(lab),bad=v.findIndex(x=>x===null);
   const snapshot=receipts.get(lab.id);
   const match=!!snapshot&&v.every((x,i)=>x===snapshot[i]);
   $('[data-restore]',lab).hidden=!snapshot||match;
   $('span',action).textContent=match?t('Added to brief','أُضيفت للمذكرة'):snapshot?t('Update in brief','حدّث في المذكرة'):t('Add to brief','أضف إلى المذكرة');
   inputs.forEach(el=>{el.removeAttribute('aria-invalid');el.removeAttribute('aria-describedby')});
   message.id='check-'+lab.id;
   let outcome;
   if(bad>=0){
     const {lo,hi,digits}=inputs[bad].dataset;
     const range=lo+' – '+hi;
     outcome={invalid:bad,reason:t('Use '+range+'. '+(+digits?'Decimal places allowed · '+digits:'Whole numbers only.'),'النطاق '+range+'. '+(+digits?'الحد الأقصى للمنازل العشرية '+digits:'أعداد صحيحة فقط.'))};
   }else outcome=result(lab.id,v);
   const invalid=Number.isInteger(outcome.invalid);
   action.disabled=invalid||match;
   if(invalid){
     const input=inputs[outcome.invalid];
     input.setAttribute('aria-invalid','true');input.setAttribute('aria-describedby',message.id);
     shell.dataset.level='stop';band.textContent=t('Check inputs','راجع المدخلات');
     title.textContent=label(input);message.textContent=outcome.reason;
     bars.replaceChildren();formula.textContent='';
     return;
   }
   shell.dataset.level=outcome.level;
   band.textContent=outcome.level==='stop'?t('Investigate','يتطلب فحصًا'):outcome.level==='compare'?t('Sensitivity','الحساسية'):t('For review','للمراجعة');
   title.textContent=outcome.title;message.textContent=outcome.explain;
   chart(outcome.rows,bars);formula.textContent=outcome.formula;
 }
 const offer=byID.get('offers'),marker=$('#pt-marker'),amount=$('#pt-winner'),dials=all('[data-calls]');
 function hero(){
   const raw=typed(offer)[0],calls=raw!==null&&raw<=8?raw:6;
   const answer=result('offers',[calls]);
   marker.setAttribute('transform','translate('+(78+47*calls)+' 0)');
   $('.dot-a',marker).setAttribute('cy',197-(43200+2000*calls-42000)/110);
   $('.dot-b',marker).setAttribute('cy',197-(48000+800*calls-42000)/110);
   dials.forEach(n=>n.setAttribute('aria-pressed',String(+n.dataset.calls===calls)));
   amount.textContent=t(calls+(calls===1?' call · ':' calls · '),'عدد الاستدعاءات '+calls+' · ')+answer.title;
 }
 function brief(){
   saved.replaceChildren();
   all('[data-count]').forEach(n=>n.textContent=String(receipts.size));
   $('#pt-empty').hidden=receipts.size>0;
   $('#pt-print').disabled=$('#pt-export').disabled=!receipts.size;
   for(const [id,l] of byID){
     if(!receipts.has(id))continue;
     const data=receipts.get(id),res=result(id,data);
     const box=make('article');box.dataset.entry=id;
     const back=make('a',l.dataset.title);back.href='#'+id;
     const h=make('h3');h.append(back);
     const changed=records(l).some((n,i)=>+n.dataset.default!==data[i]);
     const source=changed?t('Adjusted inputs','قيم معدّلة'):t('Original example','المثال الأصلي');
     box.append(h,make('div',source,'pt-origin'),make('strong',res.title),make('p',res.explain));
     const list=make('dl');
     records(l).forEach((n,i)=>{
       const term=make('div'),name=make('dt',label(n)),val=make('dd',n.tagName==='SELECT'?n.options[data[i]].textContent:new Intl.NumberFormat('en-US',{maximumFractionDigits:6}).format(data[i]));
       term.append(name,val);list.append(term);
     });
     const eq=make('bdi',res.formula,'pt-formula');eq.dir='ltr';
     box.append(list,eq,make('p',$('.pt-who',l).textContent),make('p',$('.pt-action',l).textContent));
     const form=$('[data-form]',l);
     box.append(make('p',$('small',form).textContent+' · '+$('span',form).lastChild.textContent,'pt-reftext'));
     const remove=make('button',t('Remove','حذف'),'pt-link');remove.type='button';
     remove.setAttribute('aria-label',t('Remove ','حذف ')+l.dataset.title);
     remove.onclick=()=>{
       receipts.delete(id);render(l);brief();
       evt.textContent=t('Removed · ','تم الحذف · ')+l.dataset.title;
       jump($('#brief h2'));
     };
     box.append(remove);saved.append(box);
   }
 }
 function exportFile(){
   if(!receipts.size)return;
   const doc=document.implementation.createHTMLDocument(t('Decision brief','مذكرة القرارات'));
   doc.documentElement.setAttribute('lang',ar?'ar':'en');doc.documentElement.dir=ar?'rtl':'ltr';
   const charset=doc.createElement('meta');charset.setAttribute('charset','utf-8');doc.head.prepend(charset);
   const vp=doc.createElement('meta');vp.name='viewport';vp.content='width=device-width, initial-scale=1';doc.head.append(vp);
   const style=make('style',"body{font:17px/1.65 Arial,Tahoma,sans-serif;max-width:50rem;margin:1.5rem auto;padding:0 1.15rem;color:#103247;overflow-wrap:anywhere}article{border-top:3px solid #007060;margin:1.3rem 0;padding:.7rem 0;break-inside:avoid}h1,h2{line-height:1.4;margin:.4rem 0}dl{padding:.8rem 1rem;background:#f0f8f6}dl div{display:flex;justify-content:space-between;gap:.8rem;border-bottom:1px solid #c7dfd6;padding:.25rem}dd{font-weight:bold}a,strong{color:#065c52}bdi{display:block}header{font-weight:bold;letter-spacing:.02em}p{margin:.65rem 0}a{margin-inline-end:1.25rem;display:inline-block}");
   // Add the constant print styles to the downloaded text only.
   doc.body.append(make('header','Strategic Sourcing Sphere'),make('h1',t('My decision brief','مذكرة قراراتي')),
     make('p',t('Scenario calculations for review only. Values in SAR before tax except where specified. No authority, award, claim or payment is created.','حسابات افتراضية للمراجعة فقط. القيم بالريال قبل الضريبة ما لم يذكر خلاف ذلك. لا تمثل تفويضًا أو ترسية أو مطالبة أو إذن صرف.')));
   for(const box of all('[data-entry]',saved)){
     const id=box.dataset.entry,el=byID.get(id),copy=box.cloneNode(true);
     $('button',copy).remove();$('.pt-reftext',copy).remove();
     $('h3',copy).replaceWith(make('h2',el.dataset.title));
     copy.prepend(make('small',$('.pt-topline',el).textContent.trim()));
     $('.pt-origin',copy).before(make('p',$('.pt-rule',el).textContent),make('p',t('Starting scenario · ','الحالة الأصلية · ')+$('.pt-scenario',el).textContent),make('h3',t('Your test','اختبارك')));
     const rows=make('ul');
     for(const [label,,value] of result(id,receipts.get(id)).rows)rows.append(make('li',label+' · '+value));
     $('.pt-formula',copy).after(rows,make('p',$('.pt-math',el).textContent));
     const nav=make('nav');
     for(const n of all('.pt-actions a,.pt-refs a',el)){
       const link=make('a',n.querySelector('small')?n.querySelector('small').textContent:n.textContent);
       link.href=n.getAttribute('href').startsWith('/')?'https://ss-sphere.com'+n.getAttribute('href'):n.href;
       nav.append(link);
     }
     copy.append(nav);doc.body.append(copy);
   }
   const blob=new Blob(['<!doctype html>\n',doc.documentElement.outerHTML.replace('</head>',style.outerHTML+'</head>')],{type:'text/html;charset=utf-8'});
   const url=URL.createObjectURL(blob),a=make('a');
   a.download='SS-Sphere-'+(ar?'ar':'en')+'-decision-brief.html';a.href=url;
   document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),30000);
   evt.textContent=t('Prepared an offline HTML brief. Open it in a browser or print it.','أُعدّت مذكرة HTML تعمل دون اتصال. افتحها بالمتصفح أو اطبعها.');
 }
 for(const lab of labs){
   if(initial?.edits[lab.id])put(lab,initial.edits[lab.id]);
   lab.addEventListener('input',ev=>{
     if(!ev.target.hasAttribute('data-var'))return;
     render(lab);if(lab===offer)hero();
   });
   all('button[data-use]',lab).forEach(btn=>btn.onclick=()=>{
     records(lab).forEach(n=>n.value=btn.dataset.use==='base'?n.dataset.default:n.dataset.other);
     render(lab);if(lab===offer)hero();
   });
   $('.pt-jump',lab).onclick=()=>jump($('.pt-answer',lab));
   $('[data-restore]',lab).onclick=()=>{
     if(!receipts.has(lab.id))return;
     put(lab,receipts.get(lab.id));render(lab);if(lab===offer)hero();
     records(lab)[0].focus();
   };
   $('button[data-save]',lab).onclick=()=>{
     if(!safe(lab))return;
     const v=typed(lab);if(Number.isInteger(result(lab.id,v).invalid))return;
     const updating=receipts.has(lab.id);
     receipts.set(lab.id,v);brief();render(lab);
     evt.textContent=(updating?t('Updated · ','تم التحديث · '):t('Added · ','أُضيف · '))+lab.dataset.title;
     $('.pt-save a',lab).focus({preventScroll:true});
   };
 }
 dials.forEach(btn=>btn.onclick=()=>{
   put(offer,[btn.dataset.calls]);render(offer);hero();
 });
 $('#pt-export').onclick=exportFile;
 $('#pt-print').onclick=()=>{
   if(receipts.size){root.classList.add('pt-print');window.print()}
 };
 window.addEventListener('afterprint',()=>root.classList.remove('pt-print'));
 active.onchange=()=>choose(active.value,true,true);
 root.addEventListener('click',ev=>{
   const link=ev.target.closest('a[href^="#"]');
   if(!link||ev.button||ev.ctrlKey||ev.metaKey||ev.shiftKey||ev.altKey)return;
   const id=link.hash.slice(1);if(!byID.has(id)&&id!=='tests'&&id!=='brief')return;
   ev.preventDefault();choose(id,true,true);
 });
 function restoreHash(){
   const id=location.hash.slice(1);
   if(byID.has(id)||id==='tests'||id==='brief')choose(id,true,false);else if(!id)choose('offers',false,false);
 }
 addEventListener('hashchange',restoreHash);
 root.classList.add('pt-ready');brief();hero();
 choose(initial?.id||'offers',false,false);
 if(initial){
   const id=initial.destination||initial.id;
   history.replaceState(null,'','#'+id);
   choose(id,false,false);
 }else if(location.hash)requestAnimationFrame(restoreHash);
 transferLanguage(root,'procurement-decisions',()=>({saved:[...receipts],edits:Object.fromEntries(labs.map(l=>[l.id,values(l)])),id:active.value,destination:['tests','brief'].includes(location.hash.slice(1))?location.hash.slice(1):active.value}),bootLabs,
 {anchor:'#pt-pick',heading:'h1',scripts:['tools','world','practice_tests'],navigation:[0,1]});
}
bootLabs();
