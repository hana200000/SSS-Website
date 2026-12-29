// Short, labelled comparisons. A chart selection always drills to source orders.
function comparison(){
 const m=(label,rows,x,value,hint='',minor=0)=>({label,rows,x,value,hint,minor});
 let heading='',caption='',marks=[],target=null,limit=1,style='horizontal';
 if(section==='procurement'){
   heading=t('Orders by cycle length','الأوامر حسب مدة الإصدار');
   caption=t('Each bar counts orders in one day range. Select a bar to check those orders.','يمثّل كل عمود عدد الأوامر ضمن فترة. اختر عمودًا لمراجعة أوامره.');
   const ranges=[[0,0],[1,1],[2,2],[3,3],[4,4],[5,5],[6,7],[8,10],[11,Infinity]];
   marks=ranges.map(([lo,hi])=>{
     const rows=view.filter(r=>r.days>=lo&&r.days<=hi);
     const label=lo===hi?lo+'':hi===Infinity?'11+':lo+'–'+hi;
     return m(label,rows,rows.length,rows.length+'',t('calendar days','أيام تقويمية'),rows.filter(r=>r.days>goals[2]).length);
   });
   caption+=' '+t('Amber indicates orders over the target.','اللون الكهرماني للأوامر المتجاوزة للهدف.');
   limit=Math.max(...marks.map(p=>p.x));style='columns';
 }else if(section==='suppliers'){
   heading=t('Delivery at the largest suppliers','التسليم لدى أكبر المورّدين');
   caption=t('Top five by spend. The marker shows your delivery target.','أكبر خمسة حسب الإنفاق. الخط يحدّد هدف التسليم.');
   marks=setList('sup').slice(0,5).map(({k,rows})=>{
     const n=rows.filter(r=>r.otif==='Y').length,d=rows.filter(r=>r.otif!=='NA').length;
     return m(k,rows,ratio(n,d),rate(n,d,goals[1]),n + t(' / ',' من ') + d);
   });target=goals[1]/100;
 }else if(section==='spend'){
   heading=t('Cumulative supplier spend','الإنفاق التراكمي للمورّدين');
   caption=t('First six suppliers by spend. The line marks 80% of total spend. Each bar opens the orders accumulated so far.','أكبر ستة مورّدين حسب الإنفاق. يحدّد الخط 80٪ من الإجمالي. يفتح كل شريط أوامر المجموعة حتى ترتيبه.');
   const suppliers=setList('sup'),spend=total(view);
   let n=0,items=[];
   marks=suppliers.slice(0,6).map(({k,rows,sum},i)=>{
     items=items.concat(rows);n+=sum;
     return m(t('Top ','أعلى ')+(i+1),items,n/spend,pct(n,spend),cash(n));
   });target=.8;
 }else if(section==='competition'){
   heading=t('Competitive awards by participation','الترسيات التنافسية حسب المشاركة');
   caption=t('Each competitive event appears in one group. Opening a group shows the linked orders.','تظهر كل عملية تنافسية في مجموعة واحدة. افتح المجموعة لرؤية الأوامر المرتبطة.');
   const events=setList('event',view.filter(r=>['OPEN','SELECTIVE'].includes(r.method)));
   if(!events.length)return null;
   marks=[t('One response','متنافس واحد'),t('Several bids, one qualified','عدة عروض ومؤهّل واحد'),t('Several qualified','عدة مؤهّلين'),t('Counts missing','الأعداد ناقصة')].map((label,i)=>{
     const match=events.filter(({rows:[r]})=>(!r.bidders?3:r.bidders===1?0:r.qualified===1?1:2)===i);
     return m(label,match.flatMap(e=>e.rows),match.length/events.length,num(match.length),pct(match.length,events.length));
   });
 }else if(section==='contracts'){
   const start=date(input('asof')),window=get('notice'),groups=setList('agreement',view.filter(r=>r.agreement));
   if(!groups.length)return null;
   heading=t('Contract notice horizon','مواعيد إشعارات العقود');
   caption=t('Distinct agreements by contractual notice date. Linked spend is shown below each count.','العقود المختلفة حسب موعد الإشعار التعاقدي. يظهر الإنفاق المرتبط تحت كل عدد.');
   marks=[t('Date passed','مضى الموعد'),t('Within window','ضمن المدة'),t('Later','لاحقًا'),t('No date','بلا موعد')].map((label,i)=>{
     const a=groups.filter(({rows:[r]})=>(!r.notice?3:date(r.notice)<start?0:date(r.notice)<=start+window?1:2)===i),rows=a.flatMap(g=>g.rows);
     return m(label,rows,a.length/groups.length,num(a.length),cash(total(rows)));
   });
 }else if(section==='value'){
   heading=t('Largest net differences','أكبر الفروق الصافية');
   caption=t('By absolute difference. Amber is adverse and green is favourable. Select a group to verify its matched orders.','بحسب القيمة المطلقة للفرق. الكهرماني لغير صالح المشتري والأخضر لصالحه. افتح المجموعة للتحقق من الأوامر المقارنة.');
   marks=listFor(input('vgroup')).map(({k,rows})=>{
     const matched=values(rows,'base'),diff=sum(matched,r=>r.base-r.cost);
     return m(labelOf(input('vgroup'),k),matched,diff,(diff>0?'+':'')+cash(diff));
   }).filter(p=>p.rows.length).sort((a,b)=>Math.abs(b.x)-Math.abs(a.x)).slice(0,5);
   style='signed';limit=Math.max(...marks.map(p=>Math.abs(p.x)),1);
 }else if(section==='local'){
   heading=t('Where is evidence incomplete?','أين تنقص الأدلة؟');
   caption=t('Five largest eligible amounts. Green is the evidenced share of eligible SAR. The amount below each bar is still unsupported.','أكبر خمسة مبالغ مؤهلة. الأخضر نسبة الموثّق من المبلغ المؤهل، وتحتها المبلغ المتبقي بلا إثبات.');
   const key=input('lgroup');
   marks=setList(key,view.filter(r=>r.eligible)).map(({k,rows})=>{
     const amount=sumField(rows,'eligible'),recorded=sumField(values(rows,'verified'),'eligible');
     return {...m(labelOf(key,k),rows,recorded/amount,pct(recorded,amount),cash(amount-recorded)),amount};
   }).sort((a,b)=>b.amount-a.amount).slice(0,5);
 }else if(section==='people'){
   heading=t('Recorded hours by month','الساعات المسجّلة حسب الشهر');
   caption=t('Up to 12 most recent months. Line = productive capacity for this scope. A dash means missing hours.','آخر 12 شهرًا كحد أقصى. الخط للطاقة الإنتاجية لهذا النطاق. الشرطة تعني غياب بيانات الساعات.');
   const dateTo=new Date(input('to')+'-01T00:00:00Z'),counts=Math.min(spanMonths(),12);
   const capacity=Math.round(get('team')*100)*Math.round(get('capacity')*100)/100;
   for(let i=counts-1;i>=0;i--){
     const d=new Date(dateTo);d.setUTCMonth(d.getUTCMonth()-i);
     const k=d.toISOString().slice(0,7),rows=values(view.filter(r=>r.m===k),'effort');
     const raw=rows.length?sumField(rows,'effort'):null;
     marks.push(m(k.slice(2,4)+'/'+k.slice(5),rows,raw,money(raw),month(k),raw===null?0:Math.max(0,raw-capacity)));
   }
   if(!marks.some(p=>p.rows.length))return null;
   limit=Math.max(capacity,...marks.map(p=>p.x));target=capacity/limit;style='columns';
 }
 if(!marks.length)return null;
 return {heading,caption,marks,target,limit,style};
}
function renderPlot(p){
 if(!p)return '';
 const {heading,caption,marks,target,limit,style}=p;
 const vertical=style==='columns',signed=style==='signed',rtlBar=ar&&!vertical&&!signed;
 const bars=marks.map(({label,rows,x,value,hint,minor},i)=>{
   const size=x===null?0:Math.min(1,Math.abs(x)/limit);
   const warn=minor/limit;
   // Place the bar and its target in the same coordinate system for either reading direction.
   const origin=signed?(x<0?200-200*size:200):rtlBar?400*(1-size):0;
   const marker=target===null?null:400*(rtlBar?1-target:target);
   const tick=target===null?'':vertical?'<path d="M0 '+(100-100*target)+'h50" stroke="#123857" stroke-width="2" stroke-dasharray="4 2"/>':
       '<line y1="0" y2="16" x1="'+marker+'" x2="'+marker+'" stroke="#092f43" stroke-width="3"/>';
   const graphic=vertical?
     '<svg viewBox="0 0 50 100" preserveAspectRatio="none" aria-hidden="true"><rect width="50" height="100" rx="4" fill="#e8f2ee"/>'+
     '<rect x="6" width="38" y="'+(100-100*size)+'" height="'+(100*size)+'" rx="3" fill="#007568"/>'+
     (warn?'<rect x="6" width="38" y="'+(100-100*size)+'" height="'+(warn*100)+'" rx="2" fill="#ba630c"/>':'')+tick+'</svg>':
     '<svg viewBox="0 0 400 16" preserveAspectRatio="none" aria-hidden="true"'+(rtlBar?' class="ux-rtl-bar"':'')+'><rect y="2" width="400" height="12" rx="6" fill="#e5f0ec"/>'+
      '<rect x="'+origin+'" width="'+(signed?200:400)*size+'" y="2" height="12" rx="4" fill="'+(signed&&x<0?'#ac5609':'#007568')+'"/>'+
      (signed?'<path d="M200 0v16" stroke="#16384d" stroke-width="3"/>':tick)+'</svg>';
   return '<button type="button" data-plot="'+i+'"'+(!rows.length?' disabled':'')+' title="'+esc([label,value,hint,orderCount(rows.length)].filter(v=>v!=='').join(' · '))+'">'+
     '<span>'+b(label)+'</span>'+graphic+'<strong>'+b(value)+(hint&&!vertical?'<small>'+b(hint)+'</small>':'')+'</strong><span class="ux-sr">'+esc((vertical?hint+' · ':'')+orderCount(rows.length))+'</span></button>';
 }).join('');
 return '<figure class="ux-plot"><figcaption><h3>'+esc(heading)+'</h3><p>'+esc(caption)+'</p></figcaption><div class="ux-plot-'+style+'">'+bars+'</div></figure>';
}
