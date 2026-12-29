/* A standalone, synthetic outage case for the principles guide. */
(function mount(state){
 'use strict';
 const box=document.getElementById('mp-simulation'); if(!box)return;
 const x=id=>document.getElementById('mp-'+id),ar=document.documentElement.lang==='ar';
 const t=(a,b)=>ar?b:a;
 const number=n=>new Intl.NumberFormat('en-US').format(n);
 const hour=n=>ar?n+' س':n+' h';
 function paint(){
   const restore=Number(x('restore').value),cover=Number(x('cover').value);
   const gap=Math.max(0,restore-cover),cost=gap*30000;
   box.dataset.state=gap?'gap':'covered';
   x('cost').textContent=ar?number(cost)+' ريال':'SAR '+number(cost);
   x('gap').textContent=hour(gap);
   for(const key of ['restore','cover']){
     const value=hour(x(key).value);
     x(key+'-n').textContent=value;
     x(key).setAttribute('aria-valuetext',value);
   }
   const tiles=box.querySelectorAll('.mp-blocks i');
   tiles.forEach((node,i)=>{node.className=i<Math.min(cover,restore)?'covered':i<restore?'lost':'idle'});
   x('verdict').textContent=gap?t('Confirm whether the standby pump can run longer.','تحقّق من إمكان تشغيل المضخة الاحتياطية مدة أطول.'):
    t('No gap in this case. Test the standby pump under load.','لا توجد فجوة هنا. اختبر المضخة الاحتياطية تحت الحمل.');
   x('trial').textContent=gap?t('Match the repair time','غطِّ وقت الإصلاح'):t('Reset example','استعد المثال');
 }
 x('trial').addEventListener('click',()=>{
   if(box.dataset.state==='gap')x('cover').value=x('restore').value;
   else{x('cover').value=2;x('restore').value=4}
   paint();
 });
 box.addEventListener('input',paint);
 if(state){
   x('cover').value=state.cover;
   x('restore').value=state.restore;
 }
 paint();box.hidden=false;
 x('print').addEventListener('click',()=>window.print());
 x('print').hidden=false;
 transferLanguage(box,'procurement-principles',()=>({cover:x('cover').value,restore:x('restore').value}),mount);
})();
