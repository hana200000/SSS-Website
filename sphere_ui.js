/* SS Sphere UI. No animation is a prerequisite for reading or using a tool. */
(() => {
  'use strict';
  const panel=document.querySelector('.sg-work');
  if(panel){
    const controls=panel.querySelectorAll('[hidden]');
    const products=panel.querySelector('select'), status=panel.querySelector('output');
    const checks=[...panel.querySelectorAll('input[type=checkbox]')];
    const results=new Map(), ar=document.documentElement.dir==='rtl';
    const count=new Intl.NumberFormat(ar?'ar-SA-u-nu-arab':'en');
    function update(){
      const state=checks.map(c=>c.checked);
      results.set(products.value,state);
      const completed=state.filter(Boolean).length;
      status.textContent=status.dataset.complete+' · '+count.format(completed)+' / '+count.format(checks.length);
      panel.classList.toggle('sg-done',completed===checks.length);
      panel.querySelector('[data-clear]').disabled=completed===0;
    }
    function restore(){
      const state=results.get(products.value)||[];
      checks.forEach((box,i)=>box.checked=Boolean(state[i]));
      update();
    }
    products.addEventListener('change',restore);
    checks.forEach(box=>box.addEventListener('change',update));
    panel.querySelector('[data-clear]').addEventListener('click',()=>{
      results.delete(products.value);
      restore();
      checks[0].focus({preventScroll:true});
    });
    panel.querySelector('[data-sheet]').addEventListener('click',()=>window.print());
    controls.forEach(el=>{el.hidden=false});
    restore();
  }
  const reduced=window.matchMedia('(prefers-reduced-motion: reduce)');
  if(reduced.matches || !('IntersectionObserver' in window) || !Element.prototype.animate)return;
  // Animate only on first entry. Keep everything visible if scripts are blocked.
  const items=[...document.querySelectorAll('.w-cards>a,.w-dock>a,.sg-tile,.sg-focus,.w-me figure,.sg-row,.ds-example .ds-card,.w-groups>section,.sg-systems>ul,.w-case .w-graphic,.ds-lab .ds-stages>li')];
  const effects=new Set();
  const observer=new IntersectionObserver(changes=>{
    for(const entry of changes){
      if(!entry.isIntersecting)continue;
      const node=entry.target;
      observer.unobserve(node);
      if(reduced.matches || node.matches(':focus-within,:hover'))continue;
      const order=[...node.parentElement.children].indexOf(node)%4;
      const animation=node.animate([{opacity:.78,transform:'translateY(13px)'},{opacity:1,transform:'translateY(0)'}],
        {duration:485,delay:order*55,easing:'cubic-bezier(.2,.76,.25,1)',fill:'backwards'});
      effects.add(animation);
      animation.onfinish=animation.oncancel=()=>effects.delete(animation);
    }
  },{rootMargin:'0px 0px -4% 0px'});
  items.forEach(item=>observer.observe(item));
  const stop=()=>{
    observer.disconnect();
    effects.forEach(a=>a.cancel());
  };
  reduced.addEventListener('change',e=>{if(e.matches)stop()});
  window.addEventListener('beforeprint',stop);
})();
