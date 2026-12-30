(()=>{
'use strict';
const host=document.querySelector('#risk-radar .rl-active');
if(!host)return;
const sliders=[...host.querySelectorAll('input')], ar=document.documentElement.lang==='ar';
const read=n=>new Intl.NumberFormat(ar?'ar-SA-u-nu-arab':'en-US').format(n);
function update(){
  const scores=sliders.map(s=>{
    const v=+s.value;
    s.labels[0].querySelector('bdi').textContent=read(v);
    s.setAttribute('aria-valuetext',read(v)+(ar?' من ٤':' of 4'));
    return v;
  });
  const [a,b,c,d]=scores.map(n=>n*20);
  host.querySelector('#rl-area').setAttribute('points','100,'+(100-a)+' '+(100+b)+',100 100,'+(100+c)+' '+(100-d)+',100');
  const high=Math.max(...scores);
  const top=sliders.filter(x=>+x.value===high);
  const output=host.querySelector('[role=status]');
  const next=high===0?(ar?'جميع التقديرات منخفضة. راجع الأدلة قبل الاعتماد عليها.':'All ratings are low. Verify the underlying evidence.'):
    top.map(s=>s.labels[0].querySelector('span').textContent).join(ar?'، ':', ')+' · '+read(high)+(ar?' من ٤. ':' of 4. ')+top.map(s=>s.dataset.action).join(' ');
  if(next!==output.textContent)output.textContent=next;
}
host.querySelector('button').addEventListener('click',()=>{for(const s of sliders)s.value=s.defaultValue;update()});
host.addEventListener('input',update);update();host.hidden=false;
})();
