// No persistent store. A file is only read or written at the reader's request.
function operating(kind){
 const root=document.getElementById('op-'+kind);
 const ar=document.documentElement.lang==='ar',t=(x,y)=>ar?y:x;
 const $=(s,r=root)=>r.querySelector(s), all=(s,r=root)=>Array.from(r.querySelectorAll(s));
 const text=(node)=>node.textContent.trim(),value=(s)=>$(s).value;
 const escape=s=>String(s).replace(/[&<>"']/g,x=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[x]);
 const digits=s=>String(s).replace(/[٠-٩۰-۹]/g,c=>String(c.charCodeAt(0)&15));
 const current=(node,on)=>{if(on)node.setAttribute('aria-current','step');else node.removeAttribute('aria-current')};
 const jump=(el)=>{el.focus({preventScroll:true});el.scrollIntoView({block:'start',behavior:'instant'})};
 const url=id=>{if(id!==location.hash.slice(1))history.replaceState(null,'','#'+id)};
 function meter(states){
   $('#op-count').textContent=states.filter(Boolean).length;
   all('.op-node').forEach((c,i)=>c.classList.toggle('is-complete',!!states[i]));
 }
 function saveAs(name,s,type='text/plain'){
   const a=document.createElement('a'),href=URL.createObjectURL(new Blob([s],{type:type+';charset=utf-8'}));
   a.download='SS-Sphere-'+name+'-'+document.documentElement.lang+
     (type==='text/csv'?'.csv':type==='application/json'?'.json':'.txt');
   a.href=href;document.body.append(a);a.click();a.remove();
   setTimeout(()=>URL.revokeObjectURL(href),30000);
 }
 function csv(name,rows){
   function cell(v){
     let s=String(v??'').replace(/\r\n?/g,'\n');
     if(/^[\s\u200B-\u200F\u202A-\u202E\u2066-\u2069]*[=+\-@＝＋－＠]/u.test(s)||/^[\t\r\n]/.test(s))s="'"+s;
     return '"'+s.replace(/"/g,'""')+'"';
   }
   saveAs(name,'\ufeff'+rows.map(r=>r.map(cell).join(',')).join('\r\n')+'\r\n','text/csv');
 }
 const keys=(o,list)=>!!o&&typeof o==='object'&&!Array.isArray(o)&&
   Object.keys(o).length===list.length&&list.every(k=>Object.hasOwn(o,k));
 const str=(x,n,multi=false)=>typeof x==='string'&&x.length<=n&&
   !(multi?/[\x00-\x08\x0B-\x1F\x7F]/:/[\x00-\x1f\x7f]/).test(x);
 const series=(a,n,f)=>Array.isArray(a)&&a.length===n&&a.every(f);
 const index=(v,n)=>Number.isInteger(v)&&v>=0&&v<n;
 const command=(n,cb)=>all('[data-command="'+n+'"]').forEach(b=>b.addEventListener('click',cb));
 function files(take,valid,apply,clear){
   const input=$('#op-file'),msg=$('#op-message'),dialog=$('#op-confirm');
   let accept,trigger;
   const close=()=>{dialog.hidden=true;accept=null};
   function offer(button,label,action){
     trigger=button;accept=action;msg.textContent='';dialog.hidden=false;
     const line=$('strong',dialog);line.textContent=label;jump(line);
   }
   $('#op-back').onclick=()=>{close();trigger.focus()};
   $('#op-replace').onclick=()=>{
     const run=accept;if(!run)return;
     close();run();
   };
   $('#op-reset').onclick=ev=>offer(ev.currentTarget,t('Clear all entries in this tool, including both review tracks where available?','هل تريد مسح كل المدخلات في هذه الأداة، بما فيها مسارا التقييم إن وُجدا؟'),clear);
   $('#op-save').onclick=()=>{
     close();
     const data=take();
     if(!valid(data)){msg.textContent=t('Check invalid fields before saving.','راجع الحقول غير الصالحة قبل الحفظ.');return}
     saveAs(kind,JSON.stringify({format:'ss-sphere/'+kind+'/1',data}),'application/json');
     msg.textContent=t('Keep the downloaded file private. Open it here to continue.','احتفظ بالملف في مكان خاص وافتحه هنا للمتابعة.');
   };
   $('#op-open').onclick=()=>{close();input.value='';input.click()};
   input.onchange=async()=>{
     const f=input.files[0];if(!f)return;
     try{
       if(f.size>240000||!/\.json$/i.test(f.name))throw Error();
       const p=JSON.parse(await f.text());
       if(!keys(p,['format','data'])||p.format!=='ss-sphere/'+kind+'/1'||!valid(p.data))throw Error();
       if(root.isConnected&&input.files[0]===f)offer($('#op-open'),t('Replace your current entries with those in this file?','هل تريد استبدال المدخلات الحالية بمحتويات هذا الملف؟'),()=>apply(p.data));
     }catch{msg.textContent=t('This file does not match this tool. Your entries are unchanged.','هذا الملف لا يطابق الأداة. لم تتغيّر مدخلاتك.')}
   };
 }
 function printLayout(produce){
   function before(){
     if($('#op-pages'))return;
     const pages=document.createElement('div');
     pages.id='op-pages';
     const clean=x=>escape(x||'—').replace(/\n/g,'<br>');
     const pair=(label,v)=>'<p><b>'+escape(label)+'</b> · '+clean(v)+'</p>';
     const iso=x=>'<bdi dir="ltr">'+clean(x)+'</bdi>';
     function sheet(caption,trail,body,slug){
       const article=document.createElement('article');
       article.className='op-report';
       article.innerHTML='<div class="op-heading"><b>SS Sphere</b><span>'+clean(text($('.op-title h1')))+'</span><strong>'+clean(trail)+'</strong></div>'+
        '<h2>'+clean(caption)+'</h2>'+body+'<div class="op-sign"><bdi dir="ltr">ss-sphere.com'+escape(location.pathname+slug)+'</bdi><b>'+clean(text($('.op-by')))+'</b></div>';
       pages.append(article);
     }
     produce(sheet,pair,iso,clean);
     root.append(pages);
     root.classList.add('op-printing');
   }
   function after(){
     $('#op-pages')?.remove();
     root.classList.remove('op-printing','op-print-all');
   }
   window.addEventListener('beforeprint',before);
   window.addEventListener('afterprint',after);
   command('print',()=>window.print());
   command('print-all',()=>{root.classList.add('op-print-all');window.print()});
 }
 // Handle regular deep links while keeping the browser's modified-click behaviour.
 function links(find,go){
   root.addEventListener('click',ev=>{
     const a=ev.target.closest('a[href^="#"]');
     if(!a||ev.button||ev.ctrlKey||ev.metaKey||ev.shiftKey||ev.altKey)return;
     const n=find(a.hash.slice(1));if(n<0)return;
     ev.preventDefault();go(n,true);
   });
   window.addEventListener('hashchange',()=>{const n=find(location.hash.slice(1));if(n>=0)go(n,true)});
 }
 function bind(take,mount,anchor){
   root.classList.add('op-ready');
   transferLanguage(root,'procurement-'+kind,take,mount,{anchor,heading:'.op-title h1',scripts:['tools','world',kind],navigation:[0,1]});
 }
 return {root,ar,t,$,all,text,value,escape,digits,current,jump,url,meter,saveAs,csv,keys,str,series,index,files,command,links,bind,printLayout};
}
