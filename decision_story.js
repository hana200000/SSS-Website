(() => {
  'use strict';
  const $ = id => document.getElementById(id), root = $('harbor');
  if (!root || !root.matches('.ds-harbor')) return;
  const lang = root.dataset.locale, ar=lang==='ar', money=ar?' ريال':' SAR';
  const format = new Intl.NumberFormat(ar?'ar-SA-u-nu-arab':lang);
  const result = root.querySelector('.ds-result'), labels = result.dataset.labels.split('|');
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const picks = [...root.querySelectorAll('[data-units]')], slider = $('quantity'), player = $('ds-play');
  const duration = 4250;
  let n = Number(slider?.value || 200), running = false, progress = duration, startTime, frame, priceStage;
  function controls() {
    player.querySelector('span').textContent=labels[running?7:progress>=duration?9:8];
    $('ds-symbol').setAttribute('d',running?'M4 3H8V17H4ZM12 3H16V17H12Z':progress>=duration?'M4 4L1 1V9H9L6 6A6 6 0 1 1 5 13L2 14A9 9 0 1 0 4 4Z':'M4 2L18 10L4 18Z');
  }
  function totals(delivered) {
    if(priceStage===delivered) return;
    priceStage=delivered;
    const a=40*n+(delivered?900:0), b=43*n, factor=100/Math.max(40*n+900,b);
    const caption=delivered ? a===b?6:a<b?4:5 : 3;
    $('ds-stage').textContent=labels[delivered?1:0];
    root.querySelector('.ds-charge-label').hidden=!delivered;
    root.querySelector('.ds-plus').hidden=!delivered;
    $('ds-a').textContent=format.format(a)+money;
    $('ds-b').textContent=format.format(b)+money;
    $('ds-bar-a').style.width=40*n*factor+'%';
    $('ds-bar-b').style.width=b*factor+'%';
    root.querySelector('.ds-charge').style.width=(delivered?900*factor:0)+'%';
    result.querySelector('span').textContent=labels[caption].replace('{n}',format.format(a===b?a:Math.abs(a-b))+money);
  }
  function move(id,x,y) { $(id).setAttribute('transform','translate('+x+','+y+')'); }
  function draw(ms) {
    progress=ms;
    totals(ms>=2420);
    const ease=(start,end)=>{const z=Math.min(1,Math.max(0,(ms-start)/(end-start)));return z*z*(3-2*z)};
    const x=122+148*ease(60,1520), y=86-17*ease(0,520)+74*ease(1470,2420);
    const hoist=y-74*ease(2480,3280), drive=181*ease(2690,4160);
    move('ship',327-76*ms/duration,0);
    move('truck',98+172*ease(0,1420)+drive,0);
    move('crate',x+drive,y); move('rig',x,0);
    $('cable').setAttribute('d','M-15 57L-50 '+(hoist-4)+'M15 57L50 '+(hoist-4));
    move('hook',0,hoist-3);
  }
  function tick(now){
    if(!running)return;
    draw(Math.min(duration,Math.max(0,now-startTime)));
    if(progress>=duration){running=false;controls()}else frame=requestAnimationFrame(tick);
  }
  function halt(){running=false;cancelAnimationFrame(frame);controls()}
  function play(){
    cancelAnimationFrame(frame);
    if(progress>=duration)draw(0);
    running=true;startTime=performance.now()-progress;controls();
    frame=requestAnimationFrame(tick);
  }
  function select(units) {
    if(!Number.isInteger(units)||units<50||units>1000) return;
    n=units;
    halt();priceStage=undefined;draw(duration);controls();
    picks.forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.units===n)));
    root.querySelectorAll('.ds-qty').forEach(el=>el.textContent=format.format(n));
    for(const a of [$('ds-edit'),$('edit-example'),$('continue-example')]){
      if(a)a.hash='example-'+n;
    }
  }
  player.addEventListener('click',()=>running?halt():play());
  for(const button of picks)button.addEventListener('click',()=>{
    select(+button.dataset.units);
    if(slider && !slider.disabled){
      slider.value=String(n);
      slider.dispatchEvent(new Event('input',{bubbles:true}));
    }
  });
  // The detailed example has its own slider, presets and accessible dial.
  const sync=()=>{if(slider && +slider.value!==n)select(+slider.value)};
  slider?.addEventListener('input',sync);
  if(slider){
    $('compare').addEventListener('click',sync);
    new MutationObserver(sync).observe(slider,{attributes:true,attributeFilter:['aria-valuetext']});
  }
  select(n);
  player.hidden=false;
  root.querySelector('.ds-picks').hidden=false;
  motion.addEventListener('change',()=>select(n));
  document.addEventListener('visibilitychange',()=>{if(document.hidden&&running)select(n)});
  addEventListener('pageshow',ev=>{if(ev.persisted)sync()});
  if(!motion.matches && !document.hidden && !location.hash && n===200)play();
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
  function risk(){
    const vals=[0,1,2,3].map(i=>read('exp'+i)),[u,r,d,l]=vals.map(v=>v*20);
    $('ds-polygon').setAttribute('points','100,'+(100-u)+' '+(100+r)+',100 100,'+(100+d)+' '+(100-l)+',100');
    const stop=Math.max(...vals);
    const names=vals.map((v,i)=>v===stop?$('ds-exp'+i).labels[0].textContent:'').filter(Boolean).join(t(', ','، '));
    const actions=[
      t('Verify an alternate supply route.','تحقّق من مسار توريد بديل.'),
      t('Agree a sample acceptance test.','اتفق على اختبار لقبول العينات.'),
      t('Request evidence of available capacity.','اطلب دليلًا على الطاقة الإنتاجية المتاحة.'),
      t('Confirm the delivery buffer.','تحقّق من هامش التأخير المتاح.')
    ];
    say('exposure',stop===0?t('All ratings are low. Verify the underlying evidence.','جميع التقديرات منخفضة. تحقّق من الأدلة الداعمة.'):names+' · '+fmt.format(stop)+t(' of 4. ',' من ٤. ')+actions.filter((a,i)=>vals[i]===stop).join(' '));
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
  for(const [id,update] of [['exposure',risk],['trade',trade],['bridge',bridge]]){
    const group=$(id);
    group.addEventListener('input',update);update();
    group.querySelectorAll('input').forEach(i=>i.disabled=false);
  }
  function open(){const key=location.hash.slice(1);if(['exposure','trade','bridge'].includes(key))$(key).open=true}
  window.addEventListener('hashchange',open);open();
})();
