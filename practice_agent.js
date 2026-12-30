function bootAgent(initial){
 const root=document.getElementById('pt-agent');if(!root)return;
 const ar=document.documentElement.lang==='ar',t=(a,b)=>ar?b:a;
 const $=(s,n=root)=>n.querySelector(s),all=(s,n=root)=>[...n.querySelectorAll(s)];
 const el=(tag,text)=>{const x=document.createElement(tag);if(text!=null)x.textContent=text;return x};
 const byId=id=>document.getElementById(id);
 const set=(node,attr,value)=>value?node.setAttribute(attr,value):node.removeAttribute(attr);
 const watch=$('#watch'),video=$('video'),where=$('#ag-where'),report=$('#ag-report'),play=$('#ag-play');
 const chapters=Array.from(where.options),duration=Number(chapters.at(-1).dataset.end);
 const steps=all('.ag-step'),byKey=new Map(steps.map(n=>[n.id,n])),pick=$('#ag-select');
 const qs=all('.ag-question'),progress=all('#ag-progress li'),log=$('#decision-log'),rows=$('#ag-record'),historyButton=$('#ag-history');
 const records=initial?.records||qs.map(()=>({blocked:false,accepted:false}));
 let session=initial?.session||0,active=initial?.active||steps[0].id;
 const reset=$('#ag-again'),ask=$('#ag-confirm'),end=$('#ag-done');
 const inside=(a,b)=>a.origin===location.origin&&a.pathname===location.pathname&&a.hash==='#'+b;
 function focus(target,container=target){
   if(!target)return;
   if(!target.matches('a,button,summary,input,select,[tabindex],video'))target.tabIndex=-1;
   target.focus({preventScroll:true});
   if(container.id==='transcript'){
     const bar=document.querySelector('header');
     const y=bar?bar.getBoundingClientRect().bottom:0;
     window.scrollTo({top:window.scrollY+container.getBoundingClientRect().top-Math.max(0,y)-7,behavior:'instant'});
   }else container.scrollIntoView({block:'start',behavior:'instant'})
 }
 function historyOf(id,replace=false){
   const u=new URL(location.href);u.hash=id;u.searchParams.delete('t');
   if(u.href!==location.href)history[replace?'replaceState':'pushState'](null,'',u.href);
   document.querySelectorAll('a.language').forEach(n=>n.hash=id)
 }
 function showStep(k,jump=false){
  if(!byKey.has(k))return;
  active=k;pick.value=k;
  for(const node of steps)node.hidden=k!==node.id;
  all('#ag-rail a').forEach(a=>set(a,'aria-current',a.dataset.step===k?'step':''));
  if(jump)focus($('h3',byKey.get(k)),byKey.get(k))
 }
 function atChapter(time){return chapters.find(c=>Number(c.value)<=time&&time<Number(c.dataset.end))||chapters[0]}
 function selectAt(v){
   const ts=Number(v);
   if(!Number.isFinite(ts)||ts<0||ts>=duration)return false;
   where.value=atChapter(ts).value;
   return true
 }
 const cover=$('#ag-cover');
 function reveal(){cover.hidden=true;play.hidden=false;video.controls=true;video.removeAttribute("tabindex")}
 video.controls=false;video.tabIndex=-1;
 cover.onclick=()=>{selectPlayback(where.value)};
 let seek=null,attempts=0,setting=false,failed=false;
 function maybeSeek(){
   if(seek===null||video.readyState===0||video.seeking)return;
   const target=seek;
   if(Math.abs(video.currentTime-target)<.15){selectAt(target);seek=null;return}
   if(attempts>=3){
     seek=null;stop(t('The browser could not jump to this time. Choose the chapter again.','تعذّر الانتقال إلى هذا الوقت. اختر الفصل مجددًا.'));return
   }
   attempts++;
   try{video.currentTime=target;where.value=atChapter(target).value}catch{}
 }
 function stop(message){
   report.textContent=message||t('Playback is unavailable. Use the MP4 link or read the transcript.','تعذّر التشغيل. استخدم رابط MP4 أو اقرأ النص الوصفي.');
 }
 const reportFailure=()=>{failed=true;reveal();stop()};
 video.addEventListener('error',reportFailure);
 $('source:last-of-type',video).addEventListener('error',()=>{if(video.readyState===0)reportFailure()});
 video.addEventListener('loadedmetadata',()=>{
   failed=false;report.textContent='';maybeSeek();
   if(initial?.captions&&video.textTracks[0])video.textTracks[0].mode='showing'
 });
 video.addEventListener('playing',()=>{
   failed=false;report.textContent='';setting=false;reveal();maybeSeek();
 });
 video.addEventListener('canplay',maybeSeek);
 // A decoder can report the preceding frame after an exact chapter seek.
 // Preserve the selected chapter across that one-frame rounding boundary.
 function syncChapter(){
   const next=Number(where.value),stamp=video.currentTime;
   if(stamp<next&&next-stamp<=1/25+.001)return;
   selectAt(stamp)
 }
 video.addEventListener('seeked',()=>{
   if(seek!==null)maybeSeek();
   if(!setting&&seek===null)syncChapter()
 });
 video.addEventListener('timeupdate',()=>{
   if(seek!==null||video.paused||video.seeking||setting||document.activeElement===where)return;
   syncChapter()
 });
 video.addEventListener('ended',()=>{where.value='0';setting=false;seek=null});
 // Share only a public stage or an explicit time link. The agent's decisions
 // and any unrelated query parameters stay out of the translated address.
 function bookmark(){
   const id=location.hash.slice(1);
   if(id&&(byKey.has(id)||['guide','steps','controls','watch','transcript'].includes(id)))return '#'+id;
   const raw=new URL(location.href).searchParams.get('t');
   return !id&&raw!==null&&/^\d{1,3}(?:[.]\d{1,3})?$/.test(raw)&&+raw<duration?'?t='+String(+raw):''
 }
 function resumeAt(){
   if(seek!==null)return seek;
   if(video.ended)return 0;
   if(video.currentTime>0||video.readyState>=2&&!video.seeking)return video.currentTime;
   const mark=bookmark();
   return mark.startsWith('?t=')?Number(mark.slice(3)):0
 }
 function goVideo(n,run=false,jump=false){
   if(!selectAt(n))return;
   const pos=Number(n);
   seek=pos;attempts=0;setting=false;
   if(run||pos>0)reveal();
   if(failed){report.textContent='';failed=false;video.load()}
   if(video.readyState===0){
     // In WebKit a position requested before metadata can revert to zero on first load.
     if(run||pos>0){video.preload='metadata';if(!run)video.load()}
   }
   maybeSeek();
   if(jump)focus(video,watch);
   if(run){
    const promise=video.play();
    if(promise)promise.catch(error=>{
      if(error.name!=='AbortError')stop(error.name==='NotAllowedError'?t('Press the play button on the film to start.','استخدم زر التشغيل على الفيلم للبدء.'):null);
    })
   }
 }
 function selectPlayback(value){
   if(!selectAt(value))return;
   const u=new URL(location.href);u.hash='';u.searchParams.set('t',String(+value));
   if(location.href!==u.href)history.pushState(null,'',u.href);
   showStep(atChapter(Number(value)).dataset.key);
   goVideo(value,true,true)
 }
 where.addEventListener('change',()=>{
   const num=where.value;
   video.pause();setting=true;
   goVideo(num);setting=true;
   showStep(atChapter(+num).dataset.key)
 });
 play.onclick=()=>selectPlayback(where.value);
 for(const button of all('[data-play]'))button.onclick=()=>selectPlayback(button.dataset.play);
 function address(scroll){
   const id=location.hash.slice(1);
   if(byKey.has(id)){showStep(id,scroll);return}
   if(id==='transcript'){
     const panel=$('#transcript');panel.open=true;
     if(scroll)focus($('summary',panel),panel);return
   }
   if(['steps','guide','controls','watch','decision-log'].includes(id)){
     const dest=byId(id);
     if(dest.hidden)return;
     if(scroll)focus(id==='watch'?video:$('h2',dest),dest);
     return
   }
   const raw=new URL(location.href).searchParams.get('t');
   if(!id&&raw!==null&&/^\d{1,3}(?:[.]\d{1,3})?$/.test(raw)&&+raw<duration){
     const sec=Number(raw);video.pause();goVideo(sec);
     showStep(atChapter(sec).dataset.key);
     if(scroll)focus(video,watch)
   }
 }
 pick.onchange=()=>{historyOf(pick.value);showStep(pick.value,true)};
 root.addEventListener('click',event=>{
   if(event.defaultPrevented||event.button!==0||event.ctrlKey||event.shiftKey||event.altKey||event.metaKey)return;
   const link=event.target.closest('a[href^="#"]');
   if(!link||link.target||link.hasAttribute('download'))return;
   const id=link.hash.slice(1);
   if(!inside(link,id)||!byKey.has(id)&&!['guide','steps','controls','watch','transcript'].includes(id))return;
   event.preventDefault();historyOf(id);address(true);
 });
 window.addEventListener('popstate',()=>{if(root.isConnected)address(true)});
 window.addEventListener('hashchange',()=>{if(root.isConnected)address(true)});
 function logEntry(i){
   const q=qs[i],v=records[i],good=+q.dataset.good;
   if(!v.blocked&&!v.accepted)return;
   const row=el('li');
   row.append(el('h3',(i+1)+' · '+$('h3',q).textContent),el('p',$('.ag-ask',q).textContent));
   function choice(name,n,msg){
     const sub=el('div');sub.className='ag-log-'+msg;
     sub.append(el('strong',name+' · '+$('[data-choose="'+n+'"] span',q).textContent),el('p',$('[data-reply="'+msg+'"] p',q).textContent));
     row.append(sub)
   }
   if(v.blocked)choice(t('Held','عُلّق'),1-good,'stop');
   if(v.accepted)choice(t('Referred for review','أُحيل للمراجعة'),good,'accept');
   row.append(el('small',t('Evidence','الأدلة')+' · '+all('[data-step]',q).map(a=>$('.ag-proof',byKey.get(a.dataset.step)).textContent.trim()).join(' / ')));
   rows.append(row)
 }
 function refresh(){
   rows.replaceChildren();
   qs.forEach((q,i)=>{
     const v=records[i];
     q.hidden=i!==session;
     const good=+q.dataset.good;
     all('[data-choose]',q).forEach((b,j)=>{
       b.disabled=v.accepted||(v.blocked&&j!==good);
       set(b,'data-pick',v.accepted&&j===good?'ok':v.blocked&&j!==good?'stop':'')
     });
     $('[data-reply="accept"]',q).hidden=!v.accepted;
     $('[data-reply="stop"]',q).hidden=!v.blocked||v.accepted;
     $('[data-run]',q).hidden=!v.accepted;
     set(progress[i],'aria-current',session===i?'step':'');
     set(progress[i],'data-result',v.accepted?'ok':v.blocked?'stop':'');
     logEntry(i)
   });
   end.hidden=session!==qs.length;
   $('#ag-questions').hidden=session===qs.length;
   const n=rows.children.length;
   historyButton.disabled=reset.disabled=n===0;
   $('[data-count]').textContent=String(n);
   if(!n)log.hidden=true
 }
 function jumpQ(){
    const q=session===qs.length?end:qs[session];
    focus($('h3',q),q)
 }
 for(const [i,q] of qs.entries()){
   for(const b of all('[data-choose]',q))b.onclick=()=>{
     const v=records[i];
     if(i!==session||v.accepted||b.disabled)return;
     if(b.dataset.choose===q.dataset.good)v.accepted=true;else v.blocked=true;
     ask.hidden=true;refresh();
     const result=$('.ag-response',q);
     const next=v.accepted?$('[data-run]',q):$('[data-choose]:not(:disabled)',q);
     next.focus({preventScroll:true});
     const bounds=result.getBoundingClientRect(),nextBox=next.getBoundingClientRect();
     if(bounds.bottom>innerHeight-22||nextBox.bottom>innerHeight-22||bounds.top<92||nextBox.top<92){
       const target=v.accepted?result:next;
       target.scrollIntoView({block:'center',behavior:'instant'})
     }
   };
   $('[data-run]',q).onclick=()=>{
     if(session!==i||!records[i].accepted)return;
     ask.hidden=true;session++;
     log.hidden=session<qs.length;
     refresh();historyOf('guide',true);jumpQ()
   }
 }
 historyButton.onclick=()=>{if(!rows.children.length)return;log.hidden=false;focus($('h2',log),log)};
 $('#ag-return').onclick=()=>{if(session<qs.length)log.hidden=true;jumpQ()};
 reset.onclick=()=>{ask.hidden=false;focus($('#ag-keep'),ask)};
 $('#ag-keep').onclick=()=>{ask.hidden=true;reset.focus()};
 $('#ag-clear').onclick=()=>{
   ask.hidden=true;log.hidden=true;
   for(const r of records){r.accepted=false;r.blocked=false}
   session=0;refresh();all('.ag-question details').forEach(n=>n.open=false);historyOf('guide',true);jumpQ()
 };
 function print(kind){
  root.dataset.print=kind;
  try{window.print()}finally{setTimeout(()=>delete root.dataset.print,1500)}
 }
 window.addEventListener('afterprint',()=>{delete root.dataset.print});
 $('#ag-print').onclick=()=>{if(rows.children.length)print('log')};
 $('[data-print-film]').onclick=()=>print('film');
 root.classList.add('pt-ready');
 showStep(active);refresh();
 if(initial){
    log.hidden=!initial.log;
    for(const i of initial.details||[]){const d=all('details')[i];if(d)d.open=true}
    if(initial.bookmark&&!location.hash&&!location.search){
      const url=new URL(location.href);
      if(initial.bookmark.startsWith('#'))url.hash=initial.bookmark;
      else url.search=initial.bookmark;
      try{history.replaceState(null,'',url.href)}
      catch(err){if(err.name!=='SecurityError')throw err}
    }
    if(initial.seek!=null)goVideo(initial.seek);
    // In an adopted document a pending metadata load may be cleared on close.
    // Restart only an empty, paused player with an explicit resume request.
    if(initial.seek>0){
      const resume=()=>{
        if(video.isConnected&&video.paused&&!failed&&video.networkState===0&&
           video.readyState===0&&!video.currentSrc&&seek===initial.seek)video.load()
      };
      if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',resume,{once:true});
      else requestAnimationFrame(resume)
    }
    if(initial.where&&chapters.some(c=>c.value===initial.where))where.value=initial.where;
 }else{
    address(false);
    if(location.hash)requestAnimationFrame(()=>address(true))
 }
 transferLanguage(root,'procurement-agent',()=>({
   records,session,active,log:!log.hidden,details:all('details').flatMap((n,i)=>n.open?[i]:[]),
   seek:resumeAt(),bookmark:bookmark(),where:where.value,captions:video.textTracks[0]?.mode==='showing'
 }),bootAgent,{anchor:'#guide',heading:'h1',scripts:['tools','world','practice_agent'],navigation:[0,1]});
}
bootAgent();
