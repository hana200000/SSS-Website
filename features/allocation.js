/* A local case never enters an address, browser storage, analytics or a network request. */
(window.SSLanguage?.init || (start => start({paired:false})))(lifetime=>{
  'use strict';
  const root=document.querySelector('.sp-allocation');
  if(!root)return;
  const M=AllocationModel, S=window.Sphere;
  const ar=document.documentElement.lang==='ar', t=(en,arabic)=>ar?arabic:en;
  const locale=ar?'ar-SA-u-nu-arab':'en-US';
  const fmt=new Intl.NumberFormat(locale,{maximumFractionDigits:2});
  const n=v=>fmt.format(v), money=v=>t('SAR '+n(v/100),n(v/100)+' ريال');
  const el=id=>root.querySelector('#al-'+id);
  const byId=id=>root.querySelector('#'+id);
  const name=j=>t('Supplier '+'ABCD'[j],'المورّد '+'أبجد'[j]);
  const tag=(type,text,cls='')=>{
    const node=document.createElement(type);
    if(cls)node.className=cls;
    if(text!=null)node.textContent=text;
    return node;
  };
  const on=(id,fn)=>el(id).addEventListener('click',fn);
  const draw=(dest,...items)=>el(dest).replaceChildren(...items);
  const label=id=>el(id).labels[0].textContent.trim();
  const selection=id=>el(id).selectedOptions[0]?.textContent||'';
  const keys=['price','fee','cap','min','days'];
  const basics=['demand','deadline','limit','minSources'];
  const idList=[0,1,2,3];
  const count=()=>Number(el('n').value);
  const set=(id,v)=>{el(id).value=String(v);};
  const show=(id,visible)=>{el(id).hidden=!visible;};
  const config=key=>M.bounds[key.replace(/\d+$/,'')];
  const read=id=>M.parse(el(id).value,...config(id));
  const where=id=>/\d$/.test(id)?name(Number(id.slice(-1)))+t(' · ',' · '):'';
  const note=msg=>{el('notice').textContent=msg;};
  const choice=t('Choose the common price basis before comparing.','حدّد أساسًا موحّدًا للأسعار قبل المقارنة.');
  const paused=t('Check every supplier’s eligibility.','تحقّق من أهلية كل مورّد.');
  const states={
    late:t('Delivery misses the deadline.','مدة التوريد تتجاوز المهلة.'),
    share:t('The quantity exceeds the share ceiling.','الكمية تتجاوز سقف الحصة.'),
    minimum:t('The order is below the supplier minimum.','الكمية دون الحد الأدنى للمورّد.'),
    fail:t('Excluded by a mandatory condition.','مستبعد لعدم استيفاء شرط إلزامي.'),
    pending:paused,capacity:t('The quantity exceeds capacity.','الكمية تتجاوز الطاقة المتاحة.'),
    whole:t('Enter a whole quantity for each offer, including zeros.','أدخل كمية صحيحة لكل عرض، بما في ذلك الأصفار.'),
    demand:t('Quantities must fill the order exactly.','يجب أن يساوي مجموع الكميات الكمية المطلوبة.'),
    sources:t('Too few suppliers for this rule.','عدد المورّدين أقل من المطلوب.'),
    lots:t('The minimum orders and share ceiling leave no valid split.','لا تسمح الحدود الدنيا للطلبات وسقف الحصة بتوزيع صالح.'),
    capMin:t('The minimum exceeds capacity.','الحد الأدنى أكبر من الطاقة المتاحة.'),
    capShare:t('The minimum order exceeds the share ceiling.','الحد الأدنى للطلب أكبر من سقف الحصة.')
  };
  const split=(plan)=>plan.units.flatMap((q,j)=>q?[name(j)+' · '+n(q)]:[]).join(t(', ','، '));
  const reason=r=>r.shortfall?t('At least '+n(r.shortfall)+' units uncovered.','عجز لا يقل عن '+n(r.shortfall)+' وحدة.'):states[r.reason];
  const amountLine=(text,amount,cls='')=>{
    const l=tag('div',null,'al-line '+cls);
    l.append(tag('span',text),tag('bdi',amount));return l;
  };
  let mode=el('mode').value;
  let current=null, errors=[], timer=0, modified=false;
  const typed=()=>Array.from(root.querySelectorAll('.al-input :is(input,select)')).some(v=>
    v.tagName==='SELECT'?!v.selectedOptions[0].defaultSelected:v.value!==v.defaultValue);
  const confirmReplace=()=>!(modified||typed()||el('paste').value||idList.some(j=>el('alt'+j).value))||
    window.confirm(t('Replace the current offers and the proposed split? Save a case first if you need it later.','هل تريد استبدال العروض والتوزيع المقترح؟ احفظ الحالة أولًا إن كنت ستحتاجها لاحقًا.'));
  function error(id,message){
    errors.push({id,message});
    const box=el(id+'-err');
    if(box){
      box.textContent=message;box.hidden=false;
      el(id).setAttribute('aria-invalid','true');
      el(id).setAttribute('aria-describedby',box.id);
    }
  }
  function input(id) {
    const v=read(id);
    if(v===null){
      const [places,min,max]=config(id);
      const range=n(min/(10**places))+t(' to ',' إلى ')+n(max/(10**places));
      error(id,places?t('Use '+range+', up to 2 decimals.','أدخل قيمة من '+range+' بمنزلتين عشريتين على الأكثر.'):
        t('Whole number, '+range+'.','عدد صحيح من '+range+'.'));
    }
    return v;
  }
  function collect(){
    errors=[];
    for(const f of root.querySelectorAll('.al-input [aria-invalid]')){
      f.removeAttribute('aria-invalid');f.removeAttribute('aria-describedby');
      el(f.id.slice(3)+'-err').hidden=true;
    }
    const data=Object.fromEntries(basics.map(id=>[id,input(id)]));
    data.bids=[];
    if(!el('basis').value)error('basis',choice);
    if(data.minSources>count())error('minSources',states.sources);
    for(const j of idList){
      const use=j<count(),gate=el('gate'+j).value;
      show('bid'+j,use);show('alt-wrap'+j,use);
      if(!use)continue;
      const b={gate};
      data.bids.push(b);
      show('edit'+j,gate!=='fail');
      let msg='';
      if(gate==='fail')msg=states.fail;
      else{
        if(gate==='pending'){
          error('gate'+j,t('Select eligible or excluded.','اختر مؤهلًا أو مستبعدًا.'));
        }
        for(const k of keys)b[k]=input(k+j);
        if(b.min!==null&&b.cap!==null&&b.min>b.cap)error('min'+j,states.capMin);
        if(b.days!==null&&data.deadline!==null&&b.days>data.deadline)msg=states.late;
        else if(b.min&&data.demand&&data.limit&&b.min*10000>data.demand*data.limit)msg=states.capShare;
      }
      el('status'+j).textContent=msg;
      show('status'+j,!!msg);
    }
    return data;
  }
  function feedback(){
    const list=tag('ul');
    for(const {id,message}of errors.slice(0,4)){
      const row=tag('li'),a=tag('a',label(id)+' · '+message);
      a.href='#al-'+id;
      a.addEventListener('click',e=>{e.preventDefault();el(id).focus();el(id).scrollIntoView({block:'center'});});
      row.append(a);list.append(row);
    }
    if(errors.length>4){
      const extra=errors.length-4;
      list.append(tag('li',t(n(extra)+' more fields to check.', 'عدد الحقول الإضافية المطلوب مراجعتها '+n(extra))));
    }
    draw('feedback',list);
  }
  function detail(tender,j){
    const b=tender.bids[j];
    if(b.gate==='fail')return states.fail;
    if(b.days>tender.deadline)return states.late;
    if(b.min>M.capacity(tender,j))return states.capShare;
    return t('Not selected at these prices.','لم يدخل التوزيع بهذه الأسعار.');
  }
  function allocation(data,r){
    const parts=[],lines=[];
    const p=r.plan;
    for(const [j,q]of p.units.entries()){
      const b=data.bids[j],pct=q*100/data.demand;
      if(q){
        const part=tag('span',null,'al-c'+j);
        part.style.flexGrow=String(q);parts.push(part);
      }
      const line=tag('div',null,'al-part'+(q?'':' al-away'));
      const top=tag('div',null,'al-top');
      top.append(tag('i',null,'al-spot al-c'+j),tag('strong',name(j)),tag('bdi',q?money(p.amounts[j]):t('0 units','٠ وحدة')));
      line.append(top);
      if(q){
        const qty=t(n(q)+(q===1?' unit':' units')+' · '+n(pct)+'%',n(q)+' وحدة · '+n(pct)+'٪');
        line.append(tag('p',qty),tag('bdi',n(q)+' × '+n(b.price/100)+' + '+n(b.fee/100)+' = '+n(p.amounts[j]/100),'al-eq'));
        line.lastChild.dir='ltr';
      }else line.append(tag('p',detail(data,j)));
      lines.push(line);
    }
    draw('bar',...parts);draw('distribution',...lines);
    const tests=[];
    for(const entry of r.outages){
      const test=tag('div',null,'al-outage');
      test.append(tag('h3',t('Without ','بدون ')+name(entry.j)));
      if(entry.plan)test.append(tag('p',split(entry.plan)),tag('strong',money(entry.plan.total)+(entry.plan.tie?t(' · Tied plans',' · خطط متعادلة'):'')));
      else test.append(tag('p',reason(entry)));
      tests.push(test);
    }
    draw('fallbacks',...tests);
  }
  function comparison(r){
    const parts=[];
    if(r.basic){
      const b=r.basic;
      parts.push(amountLine(t('Without split rules','دون شروط التوزيع'),money(b.total)),
        tag('p',split(b)+(b.tie?t(' · Tie',' · تعادل'):'')));
      if(r.plan)parts.push(amountLine(t('Extra cost of the rules','تكلفة تطبيق الشروط'),money(r.plan.total-b.total),'al-diff'));
      parts.push(tag('p',t('Only the supplier count and share cap change. Capacity, dates and minimum orders still apply.','تتغيّر فقط قيود عدد المورّدين وسقف الحصة. تبقى حدود الطاقة والمهلة والحد الأدنى للطلب سارية.')));
    }
    draw('basic',...parts);
  }
  // The mode, eligibility, common basis and prices describe one case.
  // The browser must not silently attach old decisions to fresh prices.
  const choices=()=>Array.from(root.querySelectorAll('select'),s=>s.value).join('|');
  let lastChoices;
  function calculate(announce=true){
    const data=collect();
    lastChoices=choices();
    const r=errors.length?null:M.analyze(data);
    current=r?{data,r}:null;
    const ok=!!r?.plan;
    el('save').disabled=!r;
    el('match').disabled=!ok;
    el('test').disabled=!ok;
    for(const id of ['bar','basic','feedback','distribution','fallbacks','review','record'])draw(id);
    show('feedback',!r);show('distribution',ok);show('bar',ok);
    show('basic',!!r?.basic);show('stress',ok);show('actions',ok);
    el('state').textContent=mode==='sample'?t('Illustrative case','حالة افتراضية'):t('Planning only','للتخطيط فقط');
    let title,total,note;
    if(!r){
      title=t('Check the inputs','راجع البيانات');
      total=t('On hold','معلّق');
      note=t('Resolve the linked items to calculate a split.','راجع البنود المرتبطة لإجراء الحساب.');
      feedback();
    }else if(!ok){
      title=t('Current rules','الشروط الحالية');
      total=t('No feasible split','لا يوجد توزيع ممكن');
      note=reason(r)+' '+t('Check the limits or seek clarification.','راجع القيود أو اطلب إيضاحًا.');
      comparison(r);
    }else{
      title=t('Lowest feasible cost','أقل تكلفة ممكنة');
      total=money(r.plan.total);
      note=r.plan.tie?t('Several allocations tie. One is shown. Apply your approved tie rule.','تساوت تكلفة عدة توزيعات. نعرض أحدها. طبّق قاعدة حسم التعادل المعتمدة.'):
        t(n(data.demand)+(data.demand===1?' unit · ':' units · ')+n(r.plan.sources)+(r.plan.sources===1?' supplier · Day ':' suppliers · Day ')+n(data.deadline),
          n(data.demand)+' وحدة · عدد المورّدين '+n(r.plan.sources)+' · المهلة بالأيام '+n(data.deadline));
      allocation(data,r);comparison(r);
    }
    el('glance').textContent=total;
    el('output-title').textContent=title;
    el('total').textContent=total;
    el('note').textContent=note;
    clearTimeout(timer);
    if(announce)timer=setTimeout(()=>{if(root.isConnected)el('live').textContent=title+' · '+total+' · '+note;},350);
    if(ok)report();
    else draw('record',tag('h2',title),tag('p',total+' · '+note));
  }
  function rows(){
    const {data:d,r}=current;
    const b=el('basis'),p=r.plan;
    const items=[
      [t('Split award review','مراجعة تجزئة الترسية'),el('state').textContent],
      [t('Currency','العملة'),'SAR'],[label('basis'),b.selectedOptions[0].textContent],
      ...basics.map(k=>[label(k),k==='limit'?d.limit/100:d[k]]),
      [],[t('Supplier','المورّد'),t('Eligibility','الأهلية'),...keys.map(k=>el(k+'0').labels[0].firstChild.textContent),
      t('Units','الكمية'),t('Allocated cost','التكلفة المخصّصة'),t('Explanation','الإيضاح')]];
    for(const [j,bid] of d.bids.entries()){
      items.push([name(j),selection('gate'+j),...keys.map(k=>bid.gate==='fail'?'':bid[k]/(10**M.bounds[k][0])),
        p.units[j],p.amounts[j]/100,p.units[j]?'':detail(d,j)]);
    }
    items.push([],[el('output-title').textContent,p.total/100],[t('Tied allocations','تساوي التوزيعات'),p.tie?t('Yes','نعم'):t('No','لا')],
      [t('Without split rules','دون شروط التوزيع'),r.basic.total/100,split(r.basic)],
      [t('Extra cost of the rules','تكلفة تطبيق الشروط'),(p.total-r.basic.total)/100],[]);
    for(const x of r.outages)items.push([t('Without ','بدون ')+name(x.j),x.plan?x.plan.total/100:reason(x),x.plan?split(x.plan):'']);
    items.push([],[t('Planning only. Verify eligibility, price basis and permission to split before approval.','للتخطيط فقط. تحقّق من الأهلية وأساس الأسعار وجواز التجزئة قبل الاعتماد.')],
      [t('Method','طريقة الحساب'),'https://ss-sphere.com/'+(ar?'ar/':'')+'allocation/#method'],
      [t('Evidence reference','مرجع الأدلة'),''],[t('Reviewer and date','المراجع والتاريخ'),'']);
    return items;
  }
  function report(){
    const {data,r}=current;
    const head=tag('h2',t('Split award review','مراجعة تجزئة الترسية')+' · '+el('state').textContent);
    const body=[head,tag('p',t('SAR · ','ريال · ')+selection('basis')+' · '+basics.map(k=>label(k)+' '+n(k==='limit'?data[k]/100:data[k])).join(' · ')),
      tag('h3',el('output-title').textContent+' · '+money(r.plan.total)),tag('p',el('note').textContent)];
    for(const [j,b] of data.bids.entries()){
      const msg=name(j)+' · '+selection('gate'+j)+' · '+n(r.plan.units[j])+t(' units',' وحدة')+' · '+money(r.plan.amounts[j]);
      body.push(tag('h3',msg));
      if(b.gate==='pass')body.push(tag('p',keys.map(k=>el(k+j).labels[0].firstChild.textContent+' '+n(b[k]/10**M.bounds[k][0])).join(' · ')));
      if(!r.plan.units[j])body.push(tag('p',detail(data,j)));
    }
    body.push(el('basic').cloneNode(true),tag('h3',t('Supplier outages','تعثّر المورّدين')));
    body[body.length-2].removeAttribute('id');
    for(const s of el('fallbacks').children)body.push(tag('p',Array.from(s.children,x=>x.textContent).join(' · ')));
    body.push(tag('p',t('Cost = units × unit price + one fee per selected supplier. Verify scope, eligibility and authority to split before approval.','التكلفة تساوي الكمية مضروبة في سعر الوحدة مع إضافة رسم واحد لكل مورّد مختار. تحقّق من النطاق والأهلية وجواز تجزئة الترسية قبل الاعتماد.')),
      tag('p',t('Evidence / reviewer / date __________________________________','مرجع الدليل / المراجع / التاريخ __________________________________')));
    draw('record',...body);
  }
  function proposal(){
    if(!current?.r.plan)return;
    const {data,r}=current;
    const units=data.bids.map((_,j)=>M.parse(el('alt'+j).value,0,0,1000000));
    const result=M.review(data,units);
    if(result.issues.length){
      const list=tag('ul');
      for(const x of result.issues)list.append(tag('li',(x.j===undefined?'':name(x.j)+' · ')+states[x.code]));
      draw('review',tag('strong',t('Proposal is not feasible','المقترح غير قابل للتنفيذ')),list);
    }else{
      const delta=result.total-r.plan.total;
      draw('review',tag('strong',money(result.total)),tag('p',delta?t('Feasible. '+money(delta)+' above the lowest feasible cost.','توزيع ممكن. يزيد على أقل تكلفة بمقدار '+money(delta)+'.'):t('Feasible at the lowest cost.','توزيع ممكن بأقل تكلفة.')));
    }
    el('review').focus({preventScroll:true});
  }
  function reset(next){
    for(const key of basics)set(key,next==='sample'?(key==='minSources'?'2':el(key).defaultValue):key==='limit'?'100':key==='minSources'?'1':'');
    set('basis',next==='sample'?'net':'');
    set('n',next==='sample'?3:2);
    for(const j of idList){
      for(const k of keys)set(k+j,next==='sample'?el(k+j).defaultValue:k==='min'?'1':'');
      set('gate'+j,next==='sample'&&j!==3?'pass':'pending');
      set('alt'+j,'');
    }
    set('mode',next);mode=next;modified=false;
    el('paste').value='';el('paste-error').textContent='';
    note('');calculate(false);
  }
  function install(bids,order=null){
    if(!confirmReplace())return;
    if(order)for(const k of basics)set(k,order[k]/10**M.bounds[k][0]);
    set('mode','own');mode='own';set('n',bids.length);set('basis','');
    for(const j of idList){
      const b=bids[j];
      for(const k of keys)set(k+j,b?.[k]!=null?b[k]/10**M.bounds[k][0]:'');
      set('gate'+j,b?.gate==='fail'?'fail':'pending');set('alt'+j,'');
    }
    set('paste','');el('paste-error').textContent='';el('paste-box').open=false;
    note(t('Offers loaded. Confirm the tax basis and check eligibility again.','تم تحميل العروض. أكّد أساس الضريبة وتحقّق من الأهلية مجددًا.'));
    modified=true;calculate();el('basis').focus();
  }
  function paste(){
    const lines=el('paste').value.replace(/\r/g,'').split('\n');
    while(lines.length&&!lines.at(-1).trim())lines.pop();
    const fail=message=>{el('paste-error').textContent=message;el('paste').focus();};
    if(lines.length<2||lines.length>4)return fail(t('Paste two to four rows.','الصق صفّين إلى أربعة صفوف.'));
    const bids=[];
    for(const [j,line]of lines.entries()){
      const values=line.split('\t');
      if(values.length!==keys.length)return fail(t('Use five cells in row ','استخدم خمس خلايا في الصف ')+n(j+1)+'.');
      const b={gate:'pass'};
      for(const [i,k] of keys.entries()){
        b[k]=M.parse(values[i],...M.bounds[k]);
        if(b[k]===null)return fail(t('Check row ','راجع الصف ')+n(j+1)+' · '+el(k+'0').labels[0].firstChild.textContent+'.');
      }
      if(b.min>b.cap)return fail(t('Row ','الصف ')+n(j+1)+' · '+states.capMin);
      bids.push(b);
    }
    install(bids);
  }
  async function loadFile(){
    const file=el('file').files[0];el('file').value='';
    if(!file)return;
    try{
      if(file.size>16384)throw new Error();
      const json=JSON.parse(await file.text());
      if(!root.isConnected)return;
      const data=json.order;
      if(json.type!=='ss-sphere-allocation-v1'||!data||!Array.isArray(data.bids))throw new Error();
      M.validate(data);
      if(data.bids.some(b=>b.gate==='pending'))throw new Error();
      // Only values with an explicit numeric contract reach the form.
      install(data.bids.map(b=>b.gate==='fail'?{gate:'fail'}:b),data);
    }catch{
      note(t('Choose a case saved by this planner. Your figures have not changed.','اختر ملف حالة من هذه الأداة. بقيت بياناتك كما هي.'));
    }
  }
  S.activate(root);
  el('mode').addEventListener('change',()=>{
    const next=el('mode').value;
    if(!confirmReplace()){set('mode',mode);return;}
    reset(next);el('demand').focus();
  });
  on('reset',()=>{if(confirmReplace()){reset(mode);el('demand').focus();}});
  on('open',()=>el('file').click());
  el('file').addEventListener('change',loadFile);
  on('apply',paste);
  on('save',()=>{
    if(current)S.download('SS-Sphere-allocation.json',JSON.stringify({type:'ss-sphere-allocation-v1',order:current.data,basis:el('basis').value,example:mode==='sample'},null,2),'application/json');
    note(t('The case file includes prices. Keep it private. Reconfirm the price basis and eligibility when reopening.','يتضمّن الملف الأسعار. احتفظ به في مكان آمن. أعد تأكيد أساس السعر والأهلية عند فتحه.'));
  });
  on('calculate',()=>{
    calculate(false);
    if(errors.length)el(errors[0].id).focus();
    else {const result=byId('allocation-result');result.focus({preventScroll:true});result.scrollIntoView({block:'start'});}
  });
  on('test',proposal);
  on('match',()=>{
    if(!current?.r.plan)return;
    current.r.plan.units.forEach((v,j)=>set('alt'+j,v));proposal();
  });
  S.pair(el('csv'),write=>{if(current?.r.plan)write('SS-Sphere-allocation-'+t('EN','AR')+'.csv',rows());});
  on('print',()=>{if(current?.r.plan)window.print();});
  on('copy',()=>S.copy(el('prompt').textContent,el('copy')));
  for(const field of root.querySelectorAll('.al-input input,.al-input select')){
    field.addEventListener(field.tagName==='SELECT'?'change':'input',()=>{
      modified=true;note('');calculate();
    });
    if(field.tagName==='INPUT')field.addEventListener('keydown',e=>{
      if(e.key==='Enter'&&!e.isComposing){e.preventDefault();el('calculate').click();}
    });
  }
  for(const j of idList)el('alt'+j).addEventListener('input',()=>draw('review'));
  el('paste').addEventListener('input',()=>draw('paste-error'));
  calculate(false);
  lifetime.listen?.(window,'pageshow',event=>{
    // A new document has no copy of the buyer's case. A default "pass"
    // must not stand in for decisions made before leaving the page.
    const navigation=performance.getEntriesByType?.('navigation')?.[0]?.type;
    const restarted=!event.persisted && !lifetime.paired && !modified && mode==='sample' &&
      (navigation==='back_forward'||navigation==='reload');
    if(!restarted && choices()===lastChoices)return;
    set('mode',mode);
    set('basis','');
    if(restarted){
      for(const j of idList)set('gate'+j,'pending');
    }else modified=true;
    calculate(false);
    note(restarted?t(
      'This page reopened with example prices. Open a saved case, restore the example or check all figures, eligibility and the price basis again.',
      'فُتحت الصفحة مجددًا بأسعار المثال. افتح حالة محفوظة أو استعد المثال أو راجع الأرقام والأهلية وأساس السعر من جديد.'
    ):t('The browser restored part of a case. Recheck all figures, eligibility and the price basis before comparing.',
      'استعاد المتصفح جزءًا من الحالة. راجع جميع الأرقام والأهلية وأساس السعر قبل المقارنة.'));
  });
  show('app',true);show('load',false);
});
