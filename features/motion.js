/* The entry image is static. Motion controls apply only to the two later illustrations. */
(() => {
  const root=document.documentElement, ar=root.lang==='ar';
  const prefers=matchMedia('(prefers-reduced-motion: reduce)');
  let paused=false;
  try {paused=sessionStorage.getItem('sphere-pause')==='1'} catch {}
  const controls=[];
  function sync(){
    root.toggleAttribute('data-still10',prefers.matches||paused);
    for(const {button,line} of controls){
      button.hidden=prefers.matches;
      const text=paused?(ar?'تشغيل الحركة':'Play animations'):(ar?'إيقاف الحركة مؤقتًا':'Pause animations');
      button.title=text;
      button.setAttribute('aria-label',text);
      line.setAttribute('d',paused?'M7 4.8v14.4L19 12z':'M8 5v14m8-14v14');
      line.setAttribute('stroke-width',paused?'1':'3.4');
    }
  }
  for(const host of document.querySelectorAll('#academy,.porthole9')){
    const button=document.createElement('button'), ns='http://www.w3.org/2000/svg';
    button.type='button';
    button.className='motion10';
    const icon=document.createElementNS(ns,'svg'), line=document.createElementNS(ns,'path');
    icon.setAttribute('viewBox','0 0 24 24');
    icon.setAttribute('width','20');
    icon.setAttribute('height','20');
    icon.setAttribute('aria-hidden','true');
    line.setAttribute('fill','currentColor');
    line.setAttribute('stroke','currentColor');
    icon.append(line);
    button.append(icon);
    button.addEventListener('click',()=>{
      paused=!paused;
      try{sessionStorage.setItem('sphere-pause',paused?'1':'0')} catch {}
      sync();
    });
    controls.push({button,line});
    host.append(button);
  }
  sync();
  prefers.addEventListener('change',sync);
})();
