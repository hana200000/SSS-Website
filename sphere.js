(() => {
  'use strict';
  function download(filename,content,mime='text/plain;charset=utf-8'){
    const a=document.createElement('a');
    const url=URL.createObjectURL(content instanceof Blob?content:new Blob([content],{type:mime}));
    a.href=url;
    a.download=filename;
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(()=>URL.revokeObjectURL(url),45000);
  }
  function csv(name,rows){
    const quote=v=>{
      let value=String(v??'');
      if(typeof v!=='number' && /^[\s\u0000-\u001f]*[+=@＝＋＠－-]/u.test(value))value="'"+value;
      return '"'+value.replace(/"/g,'""')+'"';
    };
    download(name,'\ufeff'+rows.map(r=>r.map(quote).join(',')).join('\r\n')+'\r\n','text/csv;charset=utf-8');
  }
  let copyAttempt=0, feedback;
  // Keep the live region in place. Put its visible counterpart in the form,
  // where it cannot sit on top of a selection or the next keyboard target.
  function clearFeedback(){
    if(!feedback)return;
    const prior=feedback;
    feedback=null;
    prior.life.abort();
    clearTimeout(prior.timer);
    clearTimeout(prior.release);
    // An input can receive a click without becoming the active element.
    // Keep a visible pointer target in place as the manual row closes.
    const target=prior.target?.closest('input,button,select,textarea,summary');
    const before=target?.getBoundingClientRect();
    prior.row.remove();
    if(target?.isConnected&&before.top>=0&&before.bottom<=innerHeight){
      const after=target.getBoundingClientRect();
      if(after.height&&Math.abs(after.top-before.top)>1){
        window.scrollBy({top:after.top-before.top,behavior:'instant'});
      }
    }
    const live=document.getElementById('sp-status');
    if(live)live.textContent='';
  }
  function copyFeedback(button,box){
    const ar=document.documentElement.lang==='ar';
    const text=box?(ar?'انسخ النص المحدّد.':'Copy the selected text.'):(ar?'نُسخ النص.':'Copied to clipboard.');
    const live=document.getElementById('sp-status');
    const row=document.createElement('div'), label=document.createElement('span');
    row.className='sp-copy-note';
    label.textContent=text;
    row.append(label);
    if(live){
      live.textContent=text;
      label.setAttribute('aria-hidden','true');
    }
    if(button?.parentElement)button.after(row);
    else document.querySelector('main').append(row);
    // A pointer press can blur the field before the corresponding click.
    // Keep its space until the release so the following control stays put.
    const state=feedback={row,life:new AbortController()};
    const options={capture:true,signal:state.life.signal};
    const done=()=>{
      if(state!==feedback)return;
      if(state.pressed)state.waiting=true;
      else clearFeedback();
    };
    const release=()=>{
      state.pressed=false;
      if(state.waiting)done();
      state.target=null;
    };
    document.addEventListener('pointerdown',e=>{
      state.target=e.target;
      clearTimeout(state.release);
      state.pressed=true;
    },options);
    document.addEventListener('pointerup',()=>{
      // Also handle a release that produces no click, for instance a drag.
      state.release=setTimeout(release,400);
    },options);
    document.addEventListener('click',()=>{
      if(!state.pressed)return;
      clearTimeout(state.release);
      state.release=setTimeout(release,0);
    },options);
    document.addEventListener('pointercancel',release,options);
    window.addEventListener('blur',release,{...options,capture:false});
    if(box){
      if(live)box.setAttribute('aria-describedby',live.id);
      row.append(box);
      box.focus({preventScroll:true});
      box.select();
      box.scrollTop=box.scrollLeft=0;
      box.addEventListener('keydown',e=>{
        if(e.key==='Escape'){
          e.preventDefault();
          button?.focus();
        }
      });
      box.addEventListener('blur',done,{once:true});
      row.scrollIntoView({block:'center',inline:'nearest',behavior:'instant'});
    }else{
      state.timer=setTimeout(done,4200);
      row.scrollIntoView({block:'nearest',inline:'nearest',behavior:'instant'});
      // A sticky masthead can cover the beginning of the focused action.
      const header=document.querySelector('header');
      if(button&&header&&['fixed','sticky'].includes(getComputedStyle(header).position)){
        const room=Math.max(0,header.getBoundingClientRect().bottom)+8;
        const shift=room-button.getBoundingClientRect().top;
        if(shift>0&&row.getBoundingClientRect().bottom+shift<=innerHeight){
          window.scrollBy({top:-shift,behavior:'instant'});
        }
      }
    }
  }
  async function copy(text,button){
    const id=++copyAttempt, origin=document.activeElement;
    const current=()=>id===copyAttempt&&(document.activeElement===origin||document.activeElement===button)&&
      (!button||button.isConnected&&button.getClientRects().length);
    clearFeedback();
    try{
      await navigator.clipboard.writeText(text);
    }catch{
      if(!current())return false;
      const box=document.createElement('textarea');
      box.className='sp-manual';box.dir='auto';box.value=text;
      box.readOnly=true;box.spellcheck=false;
      box.setAttribute('aria-label',document.documentElement.lang==='ar'?'انسخ النص':'Copy text');
      (button?.parentElement||document.querySelector('main')).append(box);
      box.focus({preventScroll:true});box.select();
      let ok=false;
      try{ok=document.execCommand('copy');}catch{}
      if(!ok){
        copyFeedback(button,box);
        return false;
      }
      box.remove();button?.focus({preventScroll:true});
    }
    if(current())copyFeedback(button);
    return true;
  }
  // Both file formats use the same guards and the same current rows.
  function pair(button,make,plain=csv){
    button.addEventListener('click',()=>make(plain));
    window.SphereBooks?.attach(button,make);
  }
  function save(id,title){return window.ssBookmark?.(id,title);}
  function activate(root) {
    // Run in the same synchronous turn as setup. The component may then
    // disable individual actions based on the restored data.
    root.querySelectorAll('[data-sp-pending]').forEach(control => {
      control.removeAttribute('data-sp-pending');
      control.disabled = false;
    });
  }
  window.Sphere=Object.freeze({download,csv,copy,save,activate,pair});
  function sync(){
    const id=location.hash.slice(1);
    const el=document.getElementById(id);
    if(el && el.closest('main')) {
      for(let p=el;p;p=p.parentElement)if(p.tagName==='DETAILS')p.open=true;
      for(const a of document.querySelectorAll('a.language'))a.hash=id;
    }else if(!id && document.body.dataset.page==='desk'){
      for(const a of document.querySelectorAll('a.language'))a.hash='';
    }
  }
  window.addEventListener('hashchange',sync);
  window.addEventListener('DOMContentLoaded',sync);
})();
