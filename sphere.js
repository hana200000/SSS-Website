(() => {
  'use strict';
  const ar=document.documentElement.lang==='ar';
  const notice=document.getElementById('sp-status');
  let timer;
  const announce=(s)=>{
    notice.textContent=s;
    clearTimeout(timer);
    timer=setTimeout(()=>notice.textContent='',4200);
  };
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
      if(typeof v!=='number' && /^[\s\u0000-\u001f]*[+=@-]/u.test(value))value="'"+value;
      return '"'+value.replace(/"/g,'""')+'"';
    };
    download(name,'\ufeff'+rows.map(r=>r.map(quote).join(',')).join('\r\n')+'\r\n','text/csv;charset=utf-8');
  }
  async function copy(text,button){
    try{
      await navigator.clipboard.writeText(text);
    }catch{
      const box=document.createElement('textarea');
      box.className='sp-manual';box.dir='auto';box.value=text;
      box.setAttribute('aria-label',ar?'انسخ النص':'Copy text');
      (button?.parentElement||document.querySelector('main')).append(box);
      box.focus();box.select();
      let ok=false;
      try{ok=document.execCommand('copy');}catch{}
      if(!ok){
        announce(ar?'حدّد النص وانسخه يدويًا.':'Select and copy the text manually.');
        box.addEventListener('blur',()=>box.remove(),{once:true});
        return false;
      }
      box.remove();button?.focus({preventScroll:true});
    }
    announce(ar?'نُسخ النص.':'Copied to clipboard.');
    return true;
  }
  function save(id,title){return window.ssBookmark?.(id,title);}
  window.Sphere=Object.freeze({download,csv,copy,save});
  function sync(){
    const id=location.hash.slice(1);
    const el=document.getElementById(id);
    if(el && el.closest('main')) {
      for(let p=el;p;p=p.parentElement)if(p.tagName==='DETAILS')p.open=true;
      for(const a of document.querySelectorAll('a.language'))a.hash=id;
    }
  }
  window.addEventListener('hashchange',sync);
  window.addEventListener('DOMContentLoaded',sync);
})();
