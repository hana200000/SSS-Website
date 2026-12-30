function mountDesk(initial){
const root=document.querySelector('#sx-templates');
if(!root)return;
const ar=document.documentElement.lang==='ar', t=(en,ab)=>ar?ab:en;
const $=(sel,el=root)=>el.querySelector(sel), all=(sel,el=root)=>[...el.querySelectorAll(sel)];
const linkOpts=all('.sx-opt'),records=all('.sx-detail'),mobile=matchMedia('(max-width: 50rem)');
const search=$('#sx-search'),family=$('#sx-family'),menu=$('#sx-results'),browse=$('#sx-browse');
const norm=value=>value.toLowerCase().normalize('NFKD').replace(/\p{M}|\u0640/gu,'').replace(/[إأآٱ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه')
 .replace(/[٠-٩۰-۹]/g,n=>String(n.charCodeAt(0)&15)).replace(/[^\p{Letter}\p{Number}]+/gu,' ').trim();
linkOpts.forEach(a=>{
 const target=document.getElementById(a.hash.slice(1));
 const types=[...target.querySelectorAll('a[download]')].map(n=>n.dataset.kitAsset||n.getAttribute('href')||'');
 a.dataset.file=types.some(name=>name.endsWith('.xlsx'))?'excel':'word';
 const extra=a.dataset.file==='excel'?'Excel XLSX إكسل اكسل مصنف':'Word DOCX وورد ورد';
 a.dataset.match=norm(a.textContent+' '+a.dataset.words+' '+extra);
});
function expanded(open){
  browse.setAttribute('aria-expanded',String(open));
  menu.hidden=mobile.matches&&!open;
}
function filter(expand){
 const words=norm(search.value).split(' ').filter(Boolean);
 const exact=words.length===1&&/^[a-z]{1,2}\d+$/u.test(words[0])?linkOpts.find(a=>norm($('bdi',a).textContent)===words[0]):null;
 let count=0,files=0;
 for(const a of linkOpts){
   const ok=(!family.value||family.value===a.dataset.kind||family.value===a.dataset.file)&&(!exact||a===exact)&&words.every(w=>a.dataset.match.includes(w));
   a.hidden=!ok;
   if(ok){count++;files+=a.dataset.kind==='exercises'?2:1}
 }
 const caption=count===1?t('1 result','نتيجة واحدة'):t(count+' results','عدد النتائج '+count);
 const unit=files%100;
 const tally=files===2?'ملفان':files+' '+(unit>=3&&unit<=10?'ملفات':unit>10?'ملفًا':'ملف');
 $('#sx-matches').textContent=caption+(files===count?'':' · '+t(files+' files',tally));
 $('#sx-unfilter').disabled=!family.value&&!search.value;
 $('#sx-no-matches').hidden=count!==0;
 browse.disabled=count===0;
 $('.sx-issue-list').hidden=!linkOpts.some(a=>a.dataset.kind==='issue'&&!a.hidden);
 if(expand){
   expanded(!!count);
   menu.scrollTop=0;
 }
}
function reset(){search.value='';family.value='';filter(true)}
function softJump(n){
 n.focus({preventScroll:true});
 n.scrollIntoView({block:'start',behavior:'instant'});
}
let pendingHash='';
function show(hash,focus=true){
 const id=hash.slice(1);
 const anchor=document.getElementById(id||'policy');
 const known=anchor?.closest('.sx-detail')||linkOpts.some(a=>a.hash===hash)||id==='find-file'||id==='issue-files';
 document.querySelectorAll('.w-lang a.language').forEach(a=>{a.hash=known?hash:''});
 if(!anchor)return;
 if(id==='find-file'){expanded(true);if(focus)softJump(search);return}
 const card=anchor.closest('.sx-detail');
 const item=linkOpts.find(a=>a.hash==='#'+(card&&card.id!=='tender-pack'?card.id:id));
 if(!card){
   if(item?.dataset.kind==='issue'){
     if(item.hidden)reset();
     for(const a of linkOpts){
        if(a===item)a.setAttribute('aria-current','true');else a.removeAttribute('aria-current');
     }
     const clear=document.querySelector('.kit-switch [data-phase=""]');
     if(anchor.hidden||!anchor.getClientRects().length)clear?.click();
     if(focus){anchor.tabIndex=-1;softJump(anchor)}
     expanded(false);
   }
   return;
 }
 if(item?.hidden)reset();
 for(const c of records)c.hidden=c!==card;
 // Extend the keyboard path from the current card's heading to its actions,
 // without putting the entire catalogue in front of the selected document.
 for(const a of all('a[href]:not([tabindex])',card))a.tabIndex=0;
 for(const a of linkOpts){
   if(a===item)a.setAttribute('aria-current','true');else a.removeAttribute('aria-current');
 }
 if(item&&!mobile.matches){
   const top=menu.getBoundingClientRect().top,rect=item.getBoundingClientRect();
   if(rect.top<top||rect.bottom>top+menu.clientHeight)menu.scrollTop+=rect.top-top-menu.clientHeight/2+rect.height/2;
 }
 expanded(false);
 const section=anchor.closest('details');
 if(section)section.open=true;
 if(focus&&card.id==='tender-pack'){softJump(anchor.querySelector('h2,h3,h4')||$('h2',card));return}
 if(focus)softJump(section?(anchor.querySelector('h4')||section.querySelector('summary')):$('h2',card));
}
search.oninput=()=>filter(true);
family.onchange=()=>filter(true);
search.onkeydown=ev=>{
 if(ev.key==='Enter'&&linkOpts.some(a=>!a.hidden)){ev.preventDefault();linkOpts.find(a=>!a.hidden).click()}
 if(ev.key==='Escape'){ev.preventDefault();reset()}
 if(ev.key==='ArrowDown'||ev.key==='ArrowUp'){
   const items=linkOpts.filter(a=>!a.hidden);
   if(items.length){
     ev.preventDefault();expanded(true);
     items[ev.key==='ArrowUp'?items.length-1:0].focus()
   }
 }
};
menu.addEventListener('keydown',ev=>{
 if(ev.altKey||ev.ctrlKey||ev.metaKey||ev.shiftKey)return;
 if(ev.key==='Escape'){ev.preventDefault();expanded(false);search.focus();return}
 const items=linkOpts.filter(a=>!a.hidden);
 const n=items.indexOf(ev.target);
 const dir=ev.key==='ArrowDown'?1:ev.key==='ArrowUp'?-1:0;
 if(dir&&n>=0){ev.preventDefault();(items[n+dir]||search).focus()}
});
browse.onclick=()=>expanded(menu.hidden);
$('#sx-unfilter').onclick=()=>{reset();search.focus()};
mobile.addEventListener('change',()=>expanded(false));
root.addEventListener('click',e=>{
 const a=e.target.closest('a[href^="#"]');
 if(!a||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey||e.button)return;
 if(a.hash==='#open-document'){
   e.preventDefault();expanded(false);
   const chosen=linkOpts.find(v=>v.getAttribute('aria-current')==='true');
   show(chosen?.hash||location.hash||'#policy',true);return
 }
 const n=document.getElementById(a.hash.slice(1));if(!n)return;
 if(n.closest('.sx-detail')||a.classList.contains('sx-opt')||a.hash==='#find-file'){
   e.preventDefault();
   pendingHash='';
   if(location.hash!==a.hash){
     // A browser may refuse a history entry. The selected file must still open.
     try{history.pushState(null,'',a.hash)}
     catch(err){if(err.name!=='SecurityError')throw err;pendingHash=a.hash}
   }
   show(a.hash,true);
 }
});
addEventListener('hashchange',()=>{
 if(!root.isConnected)return;
 pendingHash='';
 if(dialog.open){opener=null;dialog.close()}
 show(location.hash,!!location.hash);
});
const dialog=$('#sx-document'),views=$('.sx-views'),draft=$('#sx-drafting'),entry=$('#sx-entry'),bar=$('.sx-dialogend');
const leave=$('[data-leave]'),zoom=$('#sx-enlarge'),notice=$('#sx-notice');
const preview=$('.sx-scroll',views),waiting=$('.sx-await',views),retry=$('#sx-retry-page');
const previewRetries=new Map();
let image=$('#sx-page-img'),pendingPreview=0;
const write=$('#sx-write'),wipe=$('#sx-wipe'),ask=$('#sx-wipe-question');
const answers=initial?.answers||new Map();
let opener=null,active=null,number=0,pages=[],revision=0;
function setImage(n){
 number=Math.max(0,Math.min(n,pages.length-1));
 const text=t('Page '+(number+1)+' of '+pages.length,'الصفحة '+(number+1)+' من '+pages.length);
 // A browser may keep the last successful image while its replacement downloads.
 // A fresh element prevents even a slow landscape file from inheriting the previous page.
 clearTimeout(pendingPreview);
 const pagePath=pages[number],attempt=previewRetries.get(pagePath)||0;
 const landscape=views.classList.contains('sx-landscape'),candidate=new Image(landscape?1390:810,landscape?983:1146);
 candidate.id='sx-page-img';candidate.alt=$('#sx-filetitle').textContent+' · '+text;
 if(document.activeElement===retry)preview.focus({preventScroll:true});
 preview.setAttribute('aria-busy','true');
 waiting.hidden=retry.hidden=true;
 notice.textContent='';
 function finish(ok){
   if(candidate!==image||!dialog.open||views.hidden||!root.isConnected)return;
   clearTimeout(pendingPreview);
   preview.setAttribute('aria-busy','false');
   // Some engines cache a decode failure. Retry only a local web asset,
   // with a counter that contains no case or visitor information.
   if(!ok&&pagePath.startsWith('/assets/v/'))previewRetries.set(pagePath,attempt+1);
   candidate.hidden=!ok;
   waiting.hidden=retry.hidden=ok;
   $('span',waiting).hidden=!ok;
   notice.textContent=ok?'':t('Preview unavailable. The file can still be downloaded.','تعذّرت المعاينة. لا يزال بإمكانك تنزيل الملف.');
 }
 candidate.onload=()=>finish(candidate.naturalWidth>0);
 candidate.onerror=()=>finish(false);
 image.replaceWith(candidate);image=candidate;
 pendingPreview=setTimeout(()=>{
   if(candidate!==image||!dialog.open||views.hidden||!root.isConnected)return;
   $('span',waiting).hidden=false;waiting.hidden=false;
 },350);
 image.src=pagePath+(attempt?'?preview='+attempt:'');$('#sx-num').textContent=text;
 $('#sx-back').disabled=number===0;$('#sx-ahead').disabled=number===pages.length-1;
 $('#sx-back').hidden=$('#sx-ahead').hidden=pages.length===1;
 $('.sx-scroll',views).scrollTop=0;$('.sx-scroll',views).scrollLeft=0;
}
function useZoom(flag){
 zoom.setAttribute('aria-pressed',String(flag));
 views.classList.toggle('magnified',flag);
}
retry.onclick=()=>setImage(number);
zoom.onclick=()=>useZoom(!views.classList.contains('magnified'));
$('#sx-back').onclick=()=>setImage(number-1);
$('#sx-ahead').onclick=()=>setImage(number+1);
dialog.onkeydown=e=>{
 if(!views.hidden&&!views.classList.contains('magnified')&&['ArrowLeft','ArrowRight'].includes(e.key)){
   e.preventDefault();setImage(number+((e.key==='ArrowLeft')===ar?1:-1));
 }
};
dialog.onclose=()=>{if(dialog.open)return;clearTimeout(pendingPreview);revision++;opener?.focus({preventScroll:true});entry.replaceChildren();opener=null;active=null};
leave.onclick=()=>dialog.close();
const fields=()=>all('[data-tag]',entry);
function keep(){
 const map=new Map();
 for(const el of fields())if(el.value)map.set(el.dataset.tag,el.tagName==='SELECT'?el.selectedIndex:el.value);
 if(map.size)answers.set(active.id,map);else answers.delete(active.id);
}
function askErase(open){
 ask.hidden=!open;
 if(open)$('#sx-keep').focus();else wipe.focus();
}
wipe.onclick=()=>askErase(true);
$('#sx-keep').onclick=()=>askErase(false);
$('#sx-erase').onclick=()=>{
 fields().forEach(el=>{el.value='';el.removeAttribute('aria-invalid')});keep();askErase(false);
 notice.textContent=t('This draft was cleared.','مُسحت المسودة.');
};
function openFile(source){
 revision++;
 opener=source;active=source.closest('.sx-detail');
 const edit=source.hasAttribute('data-draft');
 const tender=source.closest('.p17-doc');
 $('#sx-filetitle').textContent=source.dataset.title||$('h2',active).textContent;
 const blank=$('a.sx-get',tender||active).cloneNode(true);
 if(tender){const type=blank.querySelector('bdi');type.textContent=(tender.dataset.file==='e3'?t('Download blank Excel','نزّل مصنفًا فارغًا'):t('Download Word','نزّل ملف وورد'));type.removeAttribute('dir')}
 const land=tender?.dataset.file==='e3';
 views.classList.toggle('sx-landscape',land);
 $('#sx-empty-link').replaceChildren(blank);
 notice.textContent='';ask.hidden=true;
 views.hidden=edit;write.hidden=wipe.hidden=draft.hidden=!edit;
 write.disabled=false;
 if(edit){
   entry.replaceChildren($('template[data-editor]',active).content.cloneNode(true));
   const prev=answers.get(active.id);
   for(const el of fields()){
     if(el.tagName==='SELECT')el.selectedIndex=prev?.get(el.dataset.tag)||0;else el.value=prev?.get(el.dataset.tag)||'';
     el.oninput=()=>{keep();notice.textContent='';el.removeAttribute('aria-invalid');ask.hidden=true};
   }
 }else{
   pages=source.dataset.pages.split(' ');useZoom(false);setImage(0);
 }
 dialog.showModal();leave.focus({preventScroll:true});
 $('.sx-scroll',edit?draft:views).scrollTop=0;dialog.scrollTop=0;
}
write.onclick=async()=>{
 const pairs=new Map(),ver=revision;
 for(const el of fields()){
   let s=el.value.trim();
   el.removeAttribute('aria-invalid');
   if(!s)continue;
   if(el.inputMode==='numeric')s=s.replace(/[٠-٩۰-۹]/g,n=>String(n.charCodeAt(0)&15));
   if((el.inputMode==='numeric'&&(!/^\d{1,3}$/.test(s)||+s<1||+s>365))||el.validity.tooLong||/[\u0000-\u0008\u000b-\u001f\ufffe\uffff]/u.test(s)){
     const group=el.closest('details');if(group)group.open=true;
     notice.textContent=el.inputMode==='numeric'?t('Enter 1 to 365 whole working days.','أدخل عددًا صحيحًا من 1 إلى 365 يوم عمل.'):t('Check the highlighted value.','راجع القيمة المحددة.');
     el.setAttribute('aria-invalid','true');el.focus();return;
   }
   pairs.set(el.dataset.tag,el.inputMode==='numeric'?String(+s):s);
 }
 if(!pairs.size){
   notice.textContent=t('Enter at least one value or download the blank document.','أدخل قيمة واحدة على الأقل أو نزّل المستند الفارغ.');fields()[0].focus();return;
 }
 write.disabled=true;
 notice.textContent=t('Preparing your draft…','جارٍ إعداد المسودة…');
 try{
   const link=$('a.sx-get',active);
   const file=await wordDraft(link,active.dataset.code,pairs,active.dataset.sha);
   if(ver!==revision||!dialog.open)return;
   const dl=document.createElement('a'),url=URL.createObjectURL(file);
   dl.href=url;dl.download='DRAFT-'+link.download;dl.hidden=true;dialog.append(dl);dl.click();dl.remove();
   setTimeout(()=>URL.revokeObjectURL(url),30000);
   notice.textContent=t('Draft prepared. Check all entries and complete the remaining fields in Word.','أُعدّت المسودة. راجع المدخلات واستكمل الحقول المتبقية في وورد.');
 }catch{
   if(ver===revision)notice.textContent=t('Could not prepare the file. Your entries are still here. Retry or download a blank copy.','تعذّر إعداد الملف. مدخلاتك باقية هنا. أعد المحاولة أو نزّل نسخة فارغة.');
 }finally{if(ver===revision)write.disabled=false}
};
all('[data-draft], [data-pages]').forEach(button=>button.onclick=()=>openFile(button));
if(initial){
 search.value=initial.query;family.value=initial.family;
 const h=initial.hash;
 if(h&&document.getElementById(h.slice(1))){
   try{history.replaceState(null,'',h)}
   catch(err){if(err.name!=='SecurityError')throw err;pendingHash=h}
 }
}
$('.sx-skip-list').tabIndex=0;
expanded(false);show('',false);filter(false);
const targetHash=initial?.hash||location.hash;
if(targetHash)show(targetHash,false);
root.classList.add('sx-ready');
if(location.hash&&!initial)requestAnimationFrame(()=>show(location.hash,true));
transferLanguage(root,'templates',()=>({answers,query:search.value,family:family.value,hash:pendingHash||location.hash}),mountDesk,
 {anchor:'#sx-search',heading:'h1',scripts:['tools','previews','world','templates_desk'],navigation:[0,1,2]});
}
mountDesk();
