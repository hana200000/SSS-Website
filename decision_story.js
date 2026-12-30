// The complete cost comparison is independent of the photos and their clock.
(() => {
  'use strict';
  const $ = id => document.getElementById(id), root = $('quick-cost');
  if (!root) return;
  const lang=document.documentElement.lang, ar=lang==='ar', money=ar?' ريال':' SAR';
  const format=new Intl.NumberFormat(ar?'ar-SA-u-nu-arab':lang);
  const result=root.querySelector('.ds-result'), labels=result.dataset.labels.split('|');
  const picks=[...root.querySelectorAll('[data-units]')], slider=$('quantity');
  const valid=q=>Number.isInteger(q) && q>=50 && q<=1000;
  let n;
  function select(units) {
    if(!valid(units))return;
    n=units;
    const a=40*n+900,b=43*n,factor=100/Math.max(a,b);
    $('ds-a').textContent=format.format(a)+money;
    $('ds-b').textContent=format.format(b)+money;
    $('ds-bar-a').style.width=40*n*factor+'%';
    $('ds-bar-b').style.width=b*factor+'%';
    root.querySelector('.ds-charge').style.width=900*factor+'%';
    result.querySelector('span').textContent=labels[a===b?6:a<b?4:5].replace('{n}',format.format(a===b?a:Math.abs(a-b))+money);
    picks.forEach(button=>button.setAttribute('aria-pressed',String(+button.dataset.units===n)));
    root.querySelectorAll('.ds-qty').forEach(el=>el.textContent=format.format(n));
    for(const a of [$('ds-edit'),$('ds-open'),$('edit-example'),$('continue-example')])if(a)a.hash='example-'+n;
    if(slider && !slider.disabled && +slider.value!==n){
      slider.value=String(n);
      slider.dispatchEvent(new Event('input',{bubbles:true}));
    }
  }
  for(const button of picks)button.addEventListener('click',()=>select(+button.dataset.units));
  const sync=()=>{if(slider && +slider.value!==n)select(+slider.value)};
  if(slider){
    slider.addEventListener('input',sync);
    $('compare').addEventListener('click',sync);
    new MutationObserver(sync).observe(slider,{attributes:true,attributeFilter:['aria-valuetext']});
  }
  // EN/AR's detailed exercise uses the same bounded one-use handoff.
  const key='sphere-public-example';
  let initial=Number(slider?.value || 200);
  if(!slider){
    try{
      const sample=JSON.parse(sessionStorage.getItem(key)||'null');
      sessionStorage.removeItem(key);
      if(sample?.target===location.pathname && Date.now()-sample.time<15000 && valid(sample.q))initial=sample.q;
    }catch{}
  }
  document.querySelectorAll('.w-lang a').forEach(link=>{
    link.addEventListener('click',ev=>{
      if(n===200||ev.ctrlKey||ev.metaKey||ev.altKey||ev.shiftKey||ev.button!==0||ev.defaultPrevented)return;
      const url=new URL(link.href);
      if(url.origin!==location.origin)return;
      try{
        sessionStorage.setItem(key,JSON.stringify({q:n,target:url.pathname,time:Date.now()}));
      }catch{}
    });
  });
  select(initial);
  root.querySelector('.ds-picks').hidden=false;
  addEventListener('pageshow',ev=>{if(ev.persisted)sync()});
})();

(() => {
  'use strict';
  const hero=document.querySelector('.ds-harbor');
  if(!hero)return;
  const reel=hero.querySelector('.ds-reel'), player=hero.querySelector('#ds-play');
  const frames=[...hero.querySelectorAll('.ds-photo')], buttons=[...reel.querySelectorAll('[data-scene]')];
  const motion=matchMedia('(prefers-reduced-motion: reduce)');
  const interval=6000;
  let active=0, timer, preload, generation=0, running=false, inView=true, animation;
  const loading=new Map();
  function prepare(i){
    const img=frames[i];
    if(loading.has(img))return loading.get(img);
    if(!img.hasAttribute('src')){
      img.srcset=img.dataset.srcset;
      img.src=img.dataset.src;
    }
    const ready=img.decode ? img.decode().catch(()=>{}) : img.complete?Promise.resolve():new Promise(done=>{
      img.addEventListener('load',done,{once:true});
      img.addEventListener('error',done,{once:true});
    });
    const checked=ready.then(()=>{
      if(img.naturalWidth)return true;
      loading.delete(img);
      if(img.dataset.src) {img.removeAttribute('srcset');img.removeAttribute('src')}
      return false;
    });
    loading.set(img,checked);
    return checked;
  }
  function schedule(){
    clearTimeout(preload); clearTimeout(timer);
    reel.classList.toggle('is-playing',running && inView && !document.hidden);
    player.setAttribute('aria-label',running?player.dataset.pause:player.dataset.play);
    player.title=player.getAttribute('aria-label');
    hero.querySelector('#ds-symbol').setAttribute('d',running?'M4 3H8V17H4ZM12 3H16V17H12Z':'M5 2L18 10L5 18Z');
    if(!running || document.hidden || !inView)return;
    const next=(active+1)%frames.length;
    preload=setTimeout(()=>prepare(next),interval-2200);
    timer=setTimeout(()=>show(next),interval);
  }
  function stop(){
    if(!running)return;
    generation++;
    running=false;
    schedule();
  }
  async function show(index){
    const token=++generation;
    const ready=await prepare(index);
    if(token!==generation)return;
    if(!ready){
      buttons[index].disabled=true;
      player.disabled=true;
      stop();
      return;
    }
    if(active!==index){
      animation?.cancel();
      frames.forEach((f,i)=>{
        f.classList.toggle('is-behind',i===active);
        f.classList.toggle('is-current',i===index);
        buttons[i].setAttribute('aria-pressed',String(i===index));
      });
      active=index;
      const frame=frames[index];
      if(!motion.matches && frame.animate)animation=frame.animate([{opacity:0},{opacity:1}],{duration:1050,easing:'cubic-bezier(.4,0,.2,1)'});
    }
    schedule();
  }
  // If the first photograph is unavailable, keep the page usable against
  // the solid backdrop. A failed scene never replaces a successful one.
  frames[0].classList.add('is-current');
  function firstError(){
    frames[0].hidden=true;
    buttons[0].disabled=true;
    player.disabled=true;
    stop();
  }
  frames[0].addEventListener('error',firstError,{once:true});
  buttons.forEach((button,index)=>button.addEventListener('click',()=>{stop();show(index)}));
  // Touch browsers can send focusin between pointerup and click. Keep the
  // intended action through that sequence so the first tap really pauses.
  let press=null,releaseTimer;
  function clearPress(){clearTimeout(releaseTimer);press=null}
  player.addEventListener('pointerdown',ev=>{
    if(ev.button!==0||!ev.isPrimary)return;
    clearPress();
    press={id:ev.pointerId,play:!running};
  });
  window.addEventListener('pointerup',ev=>{
    if(press?.id!==ev.pointerId)return;
    if(!player.contains(ev.target))return clearPress();
    releaseTimer=setTimeout(clearPress,800);
  });
  window.addEventListener('pointercancel',clearPress);
  window.addEventListener('blur',clearPress);
  player.addEventListener('keydown',clearPress);
  player.addEventListener('click',ev=>{
    generation++;
    running=press && ev.detail ? press.play : !running;
    clearPress();
    schedule();
  });
  hero.addEventListener('focusin',ev=>{if(ev.target!==player || !press)stop()});
  hero.addEventListener('pointerenter',ev=>{
    // Some browsers send a fresh enter on every pointer press. Over the
    // playback control the click itself must be the only state change.
    if(ev.pointerType==='touch' || player.contains(document.elementFromPoint(ev.clientX,ev.clientY)))return;
    stop();
  });
  motion.addEventListener('change',()=>{stop();animation?.cancel()});
  function suspend(){
    if(document.hidden || !inView)generation++;
    schedule();
  }
  document.addEventListener('visibilitychange',suspend);
  if('IntersectionObserver' in window)new IntersectionObserver(([entry])=>{
    if(inView===entry.isIntersecting)return;
    inView=entry.isIntersecting;
    suspend();
  }).observe(hero);
  running=!motion.matches && !navigator.connection?.saveData && !location.hash;
  if(frames[0].complete && !frames[0].naturalWidth)firstError();
  reel.hidden=false;
  schedule();
})();


(() => {
  'use strict';
  const host=document.querySelector('.ds-lab');
  if(!host)return;
  const $=id=>document.getElementById(id),ar=document.documentElement.lang==='ar';
  const t=(en,arabic)=>ar?arabic:en,fmt=new Intl.NumberFormat(ar?'ar-SA-u-nu-arab':'en-US');
  const sar=v=>fmt.format(v)+t(' SAR',' ريال');
  const say=(key,str)=>{const target=$(key).querySelector('.ds-reading');if(target.textContent!==str)target.textContent=str};
  function read(key){
    const input=$('ds-'+key),val=Number(input.value);
    $('ds-value-'+key).textContent=fmt.format(val);
    return val;
  }
  function bar(key,amt,cap,offset=0){
    $(key+'-amt').textContent=sar(amt);
    const el=$(key+'-bar');
    el.style.marginInlineStart=offset/cap*100+'%';
    el.style.width=Math.abs(amt)/cap*100+'%';
    el.classList.toggle('ds-negative',amt<0);
  }
  function trade(){
    const cost=read('volume')*96,delta=100000-cost;
    bar('baseprice',100000,120000);bar('newprice',cost,120000);
    say('trade',sar(Math.abs(delta))+(delta>0?t(' less. Keep the minimum at 1,041 units or fewer.',' أقل. احصر الحد الأدنى في ١٬٠٤١ وحدة أو أقل.'):t(' more. Counter at 1,041 units or fewer.',' زيادة. اقترح حدًا أدنى لا يتجاوز ١٬٠٤١ وحدة.')));
  }
  function bridge(){
    const fee=read('setup'),net=9000-fee;
    bar('gross',9000,12000,3000);
    bar('setupfee',-fee,12000,12000-fee);
    bar('netprice',net,12000,Math.min(3000,3000+net));
    say('bridge',net===0?t('Break-even. The fee consumes the entire saving.','نقطة التعادل. استهلكت الرسوم كامل الوفر.'):sar(Math.abs(net))+(net>0?t(' net saving. Check the actual invoices.',' صافي الوفر. تحقّق من الفواتير الفعلية.'):t(' extra cost. Revisit the fee.',' تكلفة إضافية. راجع الرسوم.')));
  }
  for(const [id,update] of [['trade',trade],['bridge',bridge]]){
    const group=$(id);
    group.addEventListener('input',update);update();group.classList.add('ds-working');
    group.querySelectorAll('input').forEach(i=>i.disabled=false);
  }
  function open(){const key=location.hash.slice(1);if(['trade','bridge'].includes(key))$(key).open=true}
  window.addEventListener('hashchange',open);open();
})();

// The gate opens only on a local rehearsal. The text and onward links never wait for the artwork.
(() => {
 const root=document.querySelector('#gate.gx');
 if(!root)return;
 const scene=root.querySelector('.gx-scene'),still=scene.querySelector('img'),canvas=scene.querySelector('canvas');
 const control=root.querySelector('#gx-check'), motion=matchMedia('(prefers-reduced-motion: reduce)');
 const original=still.getAttribute('src'),end=scene.dataset.end;
 let turn=0,frame=0,loaded;
 const read=async url=>{const img=new Image();img.src=url;await img.decode();return img};
 function show(url){
   still.src=url;
   canvas.hidden=true;
   still.hidden=false;
 }
 function leave(){
    turn++;cancelAnimationFrame(frame);show(control.open?end:original);
 }
 function change(){
   const current=++turn;
   cancelAnimationFrame(frame);
   if(!control.open){show(original);return}
   if(motion.matches||navigator.connection?.saveData||document.hidden||!canvas.getContext){show(end);return}
   const paint=canvas.getContext('2d');
   if(!paint){show(end);return}
   const timeout=setTimeout(()=>{if(turn===current)leave()},1500);
   if(!loaded)loaded=read(scene.dataset.sequence);
   loaded.then(img=>{
     clearTimeout(timeout);
     if(turn!==current||!control.open)return;
     if(img.naturalWidth!==3312||img.naturalHeight!==2280){show(end);return}
     const ready=read(end).catch(()=>null);
     const started=performance.now();
     let last=-1;
     function draw(time){
       if(turn!==current||!control.open)return;
       const index=Math.min(31,Math.max(0,Math.floor((time-started)/72)));
       if(index!==last){
         paint.clearRect(0,0,552,380);paint.drawImage(img,index%6*552,Math.floor(index/6)*380,552,380,0,0,552,380);
         if(last<0){still.hidden=true;canvas.hidden=false}
         last=index;
       }
       if(index<31)frame=requestAnimationFrame(draw);
       else ready.then(ok=>{if(ok&&turn===current)show(end)});
     }
     frame=requestAnimationFrame(draw);
   }).catch(()=>{clearTimeout(timeout);loaded=null;if(turn===current)show(end)});
 }
 control.addEventListener('toggle',change);
 motion.addEventListener('change',leave);
 document.addEventListener('visibilitychange',()=>{if(document.hidden&&control.open)leave()});
 if(control.open)leave();
})();
