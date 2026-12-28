(window.SSLanguage?.init || (start=>start({paired:false})))(lifetime=>{
  'use strict';
  const root=document.querySelector('.sp-lines');
  if(!root)return;
  const S=window.Sphere, M=BidLines, $=k=>root.querySelector('#bl-'+k);
  const ar=document.documentElement.lang==='ar',t=(en,arabic)=>ar?arabic:en;
  const letters='ABCDEF',lang=t('EN','AR'),example=$('data').defaultValue;
  const digits=s=>ar?String(s).replace(/[0-9]/g,c=>'٠١٢٣٤٥٦٧٨٩'[c]).replaceAll(',','٬').replaceAll('.','٫'):String(s);
  const fmt=v=>digits(v.replace(/\B(?=(\d{3})+(?!\d))/g,','));
  const money=v=>fmt(String(v/100n))+digits('.'+String(v%100n).padStart(2,'0'));
  const cash=v=>money(v)+t(' SAR',' ريال');
  const limited=t('No complete plan','لا توجد خطة مكتملة');
  const sample=()=>$('kind').value==='example';
  const app=$('app');
  const header=count=>['item','unit','qty',...letters.slice(0,count)].join('\t');
  const node=(tag,cls,text)=>{
    const el=document.createElement(tag);
    if(cls)el.className=cls;
    if(text!==undefined)el.textContent=text;
    return el;
  };
  const code=s=>{
    const el=node('bdi','',s);
    if(/^[a-zA-Z][a-zA-Z 0-9_+.\-]*$/.test(s)){el.lang='en';el.dir='ltr';}
    return el;
  };
  const show=(k,visible)=>{$(k).hidden=!visible;};
  const set=(k,v)=>{$(k).textContent=v;};
  const focus=el=>{el.focus({preventScroll:true});el.scrollIntoView({block:'center',behavior:'instant'});};
  const setCap=max=>{$('limit'+max).checked=true;};
  const getCap=()=>Number(root.querySelector('[name="bl-limit"]:checked')?.value||1);
  const ask=question=>window.confirm(question);
  const replace=()=>sample()||ask(t('Replace the current prices and clear the eligibility check?',
    'هل تريد استبدال الأسعار الحالية ومسح تأكيد التأهيل؟'));
  const amountLabel=t('Total before VAT (SAR)','الإجمالي قبل الضريبة (ريال)');
  const message={
    size:t('Use a table of up to 50,000 characters.','استخدم جدولًا لا يتجاوز ٥٠٬٠٠٠ حرف.'),
    limit:t('Use no more than 100 items.','أدخل ١٠٠ بند كحد أقصى.'),
    empty:t('Include the two headers and at least one item.','أدرج أول صفّين وبندًا واحدًا على الأقل.'),
    header:t('Use item, unit, qty and 2 to 6 columns labelled A to F in order. Separate cells with tabs.',
      'استخدم item وunit وqty ثم عمودين إلى ستة أعمدة من A إلى F بالترتيب. افصل الخلايا بعلامات الجدولة.'),
    fees:t('Begin the second row with fees and two dashes in separate cells. Include one fee per supplier.',
      'ابدأ الصف الثاني بكلمة fees ثم شرطتين في خليتين منفصلتين. أدرج رسمًا لكل مورّد.'),
    fee:t('Enter a fee from 0 to 9,999,999.99 with up to two decimal places. Omit group separators.',
      'أدخل رسمًا من ٠ إلى ٩٬٩٩٩٬٩٩٩٫٩٩ بمنزلتين عشريتين كحد أقصى، دون فواصل الآلاف.'),
    columns:t('Match the number of cells to the headers. Use x for unavailable quotes.',
      'طابق عدد الخلايا مع عدد الأعمدة واستخدم x للعروض غير المتاحة.'),
    item:t('Use up to 24 characters. Start with an Arabic or English letter. Use letters, numbers, spaces, dots, underscores or hyphens.',
      'ابدأ بحرف عربي أو إنجليزي. استخدم حتى ٢٤ حرفًا أو رقمًا أو مسافة أو نقطة أو شرطة عادية أو سفلية.'),
    duplicate:t('Choose a distinct item code. The labels item and fees are reserved.','اختر رمزًا فريدًا للبند. الكلمتان item وfees محجوزتان.'),
    qty:t('Enter a whole quantity from 1 to 1,000,000 without separators.','أدخل كمية صحيحة من ١ إلى ١٬٠٠٠٬٠٠٠ دون فواصل.'),
    blank:t('Enter a price or mark the bid unavailable. In a file, use x.','أدخل سعرًا أو حدّد أن العرض غير متاح. استخدم x في الملف.'),
    price:t('Enter a price from 0 to 9,999,999.9999 with up to four decimal places and no group separators.',
      'أدخل سعرًا من ٠ إلى ٩٬٩٩٩٬٩٩٩٫٩٩٩٩ حتى أربع منازل عشرية ودون فواصل الآلاف.'),
    amount:t('Keep the extended line below SAR 10 billion.','يجب أن يقل إجمالي البند عن ١٠ مليارات ريال.')
  };
  message.unit=message.item;
  function describe(e,position){
    const at=e.row?t('Row ','الصف ')+digits(e.row)+(e.col?t(', column ','، العمود ')+digits(e.col):'')+' · ':'';
    return (position?at:'')+message[e.code];
  }
  function cell(title,content,mark=false){
    const box=node('div','bl-value'+(mark?' bl-win':''));
    box.append(node('span','bl-key',title),content);
    if(mark)box.append(node('span','bl-mark',t('Selected','المختار')));
    return box;
  }
  const caps=k=>k===1?t('One supplier','مورّد واحد'):t('Up to ','حتى ')+digits(k)+t(' suppliers','');
  const using=(p,grid)=>grid.keys.filter((_,i)=>p.mask&(1<<i)).join(' + ');
  const charged=t('Fixed fees','الرسوم الثابتة'),goods=t('Items','قيمة البنود'),none=t('Unavailable','غير متاح');
  const noBid=t('No valid bid','لا عرض مستوفٍ');
  let grid=null,evaluation=null,plan=null;
  let currentKind,checkedByBuyer,appliedCap;
  function prices(){
    const matrix=$('matrix');
    const m=grid.keys.length,items=grid.lines;
    matrix.dataset.count=m;
    matrix.replaceChildren();
    const headings=node('div','bl-row bl-columns');headings.setAttribute('aria-hidden','true');
    const fixed=node('div','bl-row bl-fixed');
    headings.append(node('span','',t('Item and quantity','البند والكمية')));
    fixed.append(node('strong','',charged));
    for(const [j,supplier] of grid.keys.entries()){
      headings.append(code(supplier));
      fixed.append(cell(supplier,code(money(grid.fees[j]))));
    }
    headings.append(node('span','',t('Line total','إجمالي البند')));
    fixed.append(node('span','bl-fixedend',t('Per supplier','لكل مورّد')));
    matrix.append(headings,fixed);
    const list=node('ol','bl-items');list.setAttribute('role','list');
    for(const [i,r] of items.entries()){
      const winner=plan?grid.keys.indexOf(plan.answer[i]):-1;
      const row=node('li','bl-row');
      const first=node('div','bl-item'),edit=node('button','bl-edit');
      edit.type='button';edit.dataset.line=i;
      edit.setAttribute('aria-haspopup','dialog');
      edit.append(code(r.id),node('span','',t('Edit','تعديل')));
      const qty=node('div','bl-sub');qty.append(code(fmt(r.qty.toString())), ' ',code(ar&&sample()&&r.unit==='ea'?'وحدة':r.unit));
      first.append(edit,qty);
      row.append(first);
      r.prices.forEach((v,j)=>row.append(cell(grid.keys[j],code(v===null?none:digits(M.price(v))),j===winner)));
      const last=node('div','bl-extended');
      if(winner<0){
        last.textContent=r.totals.every(v=>v===null)?noBid:t('Unassigned','لم يُسند');
      }else{
        last.append(code(money(r.totals[winner])));
        const seller=node('div','bl-sub');seller.append(t('Supplier ','المورّد '),code(grid.keys[winner]));last.append(seller);
      }
      row.append(last);list.append(row);
    }
    matrix.append(list);
    $('add').disabled=items.length>=M.MAX_LINES;
    show('single',items.length>0);
    $('save').disabled=!items.length;
    set('matrixnote',t('SAR per unit · Edit an item by selecting its code. The line total excludes one-time fees.',
      'السعر بالريال للوحدة. اختر رمز البند لتعديله. إجمالي البند لا يشمل الرسوم الثابتة.'));
    const tied=plan&&plan.ways>1n;
    show('ties',tied);
    if(tied)set('ties',t('Equal cost for ','تتعادل تكلفة ')+digits(plan.ways)+t(' assignments. One is shown. Check your agreed tie rule before recommending a plan.',
      ' من خطط الإسناد. نعرض إحداها. راجع قاعدة التعادل المعتمدة قبل تقديم التوصية.'));
  }
  function summary(p){
    const rows=grid.keys.map((supplier,j)=>({supplier,items:[],fee:grid.fees[j],base:0n}));
    [...p.answer].forEach((letter,i)=>{
      const j=grid.keys.indexOf(letter);
      rows[j].items.push(grid.lines[i].id);
      rows[j].base+=grid.lines[i].totals[j];
    });
    return rows.filter(r=>r.items.length);
  }
  function compare(){
    const cap=getCap(),{plans,backup,lowest}=evaluation;
    const panel=$('options');panel.replaceChildren();
    const choice=(label,p,selected=false)=>{
      const section=node('div','bl-scenario'+(selected?' bl-chosen':''));
      const head=node('div');head.append(node('strong','',label));
      if(selected)head.append(node('div','bl-sub',t('Current limit','الحد الحالي')));
      const suppliers=node('div');
      if(p){
        suppliers.append(code(using(p,grid)));
        suppliers.append(node('div','bl-sub',t('Fees ','الرسوم ')+cash(p.fee)));
      }
      const result=node('strong','bl-amount',p?cash(p.amount):limited);
      section.append(head,suppliers,result);
      return section;
    };
    for(let k=1;k<=grid.keys.length;k++)panel.append(choice(caps(k),plans[k],cap===k));
    if(lowest){
      const above=lowest.used>cap;
      set('impact',t('Picking the lowest unit price for each item would cost ','اختيار أقل سعر وحدة لكل بند يكلّف ')+cash(lowest.amount)
         +t(' including fees. Tied rates use the first column.',' شاملة الرسوم. عند تساوي الأسعار نستخدم العمود الأول.')
         +(above?t(' That mix exceeds the current supplier limit.',' هذا التوزيع يتجاوز الحد الحالي لعدد المورّدين.'):''));
    }else set('impact','');
    const share=$('share');share.replaceChildren();
    show('outages',!!plan);
    $('backups').replaceChildren();
    if(!plan)return;
    share.append(node('h3','',t('Spend by supplier','الإنفاق حسب المورّد')));
    for(const r of summary(plan)){
      const row=node('div','bl-sharerow');
      const head=node('div','bl-sharedesc'),name=node('strong');
      name.append(t('Supplier ','المورّد '),code(r.supplier));
      head.append(name,node('strong','',cash(r.base+r.fee)));
      const bar=node('meter','bl-meter');
      bar.max=Number(plan.amount)||1;bar.value=Number(r.base+r.fee);
      bar.setAttribute('aria-hidden','true');
      row.append(head,bar,node('div','bl-sub',t('Items ','قيمة البنود ')+cash(r.base)+' · '+charged+' '+cash(r.fee)));
      share.append(row);
    }
    grid.keys.forEach((v,j)=>{
      if(!(plan.mask&(1<<j)))return;
      $('backups').append(choice(t('Without ','بدون ')+v,backup[cap][j]));
    });
  }
  function render(){
    const m=grid.keys.length,n=grid.lines.length;
    if(getCap()>m)setCap(m);
    const cap=getCap();
    for(let i=1;i<=6;i++){
      show('limitbox'+i,i<=m);$('limit'+i).disabled=i>m;
    }
    set('context',sample()?t('Worked example','مثال تطبيقي'):t('Your prices','أسعارك'));
    set('size',ar?'عدد البنود '+digits(n)+' · عدد المورّدين '+digits(m):n+(n===1?' item':' items')+' · '+m+' suppliers');
    show('reset',!sample()||cap!==2);
    show('approval',!sample()&&n>0);
    if(!n||sample())$('ready').checked=false;
    currentKind=$('kind').value;
    checkedByBuyer=$('ready').checked;
    appliedCap=cap;
    const clear=sample()||checkedByBuyer;
    evaluation=n&&clear?M.solve(grid):null;
    plan=evaluation?.plans[cap]||null;
    const missing=grid.lines.filter(row=>row.totals.every(x=>x===null));
    show('totals',!!plan);
    show('message',!plan);
    show('zero',grid.lines.some(row=>row.totals.includes(0n)));
    show('results',!!evaluation&&!missing.length);
    show('skip',!$('results').hidden);
    show('csv',!!plan);show('print',!!plan);
    $('csv').disabled=!plan;$('print').disabled=!plan;
    if(plan){
      set('message','');set('total',cash(plan.amount));
      $('breakdown').replaceChildren(code(money(plan.materials)+' + '+money(plan.fee)));
      const one=evaluation.plans[1];
      set('gap',!one?t('No single bid covers all items','لا يغطي مورّد واحد كل البنود'):
        one.amount>plan.amount?cash(one.amount-plan.amount)+t(' less',' أقل'):t('Same total','نفس الإجمالي'));
    }else{
      for(const key of ['total','breakdown','gap','options','impact','share','backups','ties'])set(key,'');
      let text;
      if(!n)text=t('Add the first item and its prices to start.','أضف البند الأول وأسعاره للبدء.');
      else if(missing.length)text=t('No valid bid for ','لا يوجد عرض مستوفٍ للبنود التالية ')+missing.map(r=>r.id).join(t(', ','، '));
      else if(!clear)text=t('Check the offers above to see a plan. Each fee applies once.','أكّد مراجعة العروض أعلاه لإظهار الخطة. يُحتسب كل رسم مرة واحدة.');
      else text=t('No plan under this limit. Raise the maximum to at least ','لا توجد خطة ضمن هذا الحدّ. ارفع الحدّ إلى ')+digits(evaluation.plans.findIndex(Boolean))+t(' suppliers.',' على الأقل.');
      set('message',text);
    }
    prices();
    if(!$('results').hidden)compare();
  }

  function change(data,kind='user',limit=getCap()){
    grid=data;
    $('data').value=kind==='example'?example:M.format(data);
    $('kind').value=kind;
    $('ready').checked=false;
    setCap(Math.min(limit,grid.keys.length));
    render();
  }
  const notify=()=>set('announce',plan?t('Total ','الإجمالي ')+cash(plan.amount):$('message').textContent);
  const settings=$('settings'),editor=$('editor');
  const feesPanel=rowPanel(settings,$('count'),$('feeerror'));
  const rowView=rowPanel(editor,$('code'),$('lineerror'));
  let creating=false,index=-1;
  function feeRows(){
    const m=Number($('count').value);
    for(let i=0;i<6;i++)show('charge'+i,i<m);
    const reduce=!creating&&m<grid.keys.length;
    show('reduce',reduce);
    if(reduce)set('reduce',t('This removes prices for ','سيؤدي هذا إلى حذف أسعار ')+grid.keys.slice(m).join(' + '));
  }
  function config(makeNew){
    creating=makeNew;
    $('count').value=makeNew?'2':String(grid.keys.length);
    for(let j=0;j<6;j++)$('fee'+j).value=!makeNew&&j<grid.keys.length?M.fixed(grid.fees[j]):'';
    feeRows();
    feesPanel.open();
  }
  $('count').onchange=feeRows;
  $('config').onclick=()=>config(false);
  $('new').onclick=()=>config(true);
  $('feesclose').onclick=()=>settings.close();
  $('feeform').onsubmit=e=>{
    e.preventDefault();
    const m=Number($('count').value);
    const fees=Array.from({length:m},(_,i)=>$('fee'+i).value);
    // Validate text before serializing so pasted tabs never create extra cells.
    const tab=fees.findIndex(v=>v.includes('\t'));
    if(tab!==-1){feesPanel.error($('fee'+tab),message.fee);return;}
    const rows=creating?[]:grid.lines.map(r=>[r.id,r.unit,r.qty,...fees.map((_,i)=>i<r.prices.length?M.price(r.prices[i]):'x')].join('\t'));
    const check=M.read([header(m),['fees','-','-',...fees].join('\t'),...rows].join('\n'),true);
    if(!check.ok){
      const problem=check.error;
      feesPanel.error(problem.col?$('fee'+(problem.col-4)):$('count'),describe(problem,false));return;
    }
    if(creating&&!replace())return;
    if(!creating&&m<grid.keys.length&&!ask(t('Remove these suppliers and all their prices?','هل تريد حذف هؤلاء المورّدين وجميع أسعارهم؟')))return;
    settings.close();
    if(!creating&&M.format(check.grid)===M.format(grid))return;
    change(check.grid,'user',creating?m:getCap());
    set('announce','');
    if(creating){edit(-1);return;}
    notify();
    focus($('prices'));
  };
  function edit(i){
    index=i;
    const r=grid.lines[i];
    set('edittitle',r?t('Edit item','تعديل البند'):t('Add item','إضافة بند'));
    show('remove',!!r);
    $('code').value=r?.id||'';
    $('unit').value=r?.unit||'';
    $('qty').value=r?String(r.qty):'';
    for(let j=0;j<6;j++){
      show('offer'+j,j<grid.keys.length);
      const value=r?.prices[j];
      $('rate'+j).value=value==null?'':M.price(value);
      $('out'+j).checked=value===null;
      $('rate'+j).disabled=value===null;
    }
    rowView.open();
  }
  for(let j=0;j<6;j++)$('out'+j).onchange=()=>{
    $('rate'+j).disabled=$('out'+j).checked;
    if(!$('rate'+j).disabled)$('rate'+j).focus();
  };
  $('matrix').addEventListener('click',e=>{
    const trigger=e.target.closest('button[data-line]');
    if(trigger)edit(Number(trigger.dataset.line));
  });
  $('add').onclick=()=>edit(-1);
  $('lineclose').onclick=()=>editor.close();
  const values=()=>M.format(grid).split('\n');
  function afterChange(data,i){
    editor.close();
    if(M.format(data)!==M.format(grid)){
      change(data);
      notify();
    }
    const target=$('matrix').querySelector('[data-line="'+i+'"]')||$('add');
    focus(target);
  }
  $('remove').onclick=()=>{
    if(index<0||!ask(t('Remove this item and its prices?','هل تريد حذف هذا البند وأسعاره؟')))return;
    const rows=values();rows.splice(index+2,1);
    afterChange(M.read(rows.join('\n'),true).grid,Math.min(index,rows.length-3));
  };
  $('lineform').onsubmit=e=>{
    e.preventDefault();
    const inputs=['code','unit','qty'].map($).concat(grid.keys.map((_,j)=>$('rate'+j)));
    const cells=inputs.map((el,i)=>i>=3&&$('out'+(i-3)).checked?'x':el.value);
    const bad=cells.findIndex(v=>v.includes('\t'));
    if(bad!==-1){rowView.error(inputs[bad],message[['item','unit','qty'][bad]||'price']);return;}
    const rows=values(),k=index<0?grid.lines.length:index;
    rows[k+2]=cells.join('\t');
    const check=M.read(rows.join('\n'));
    if(!check.ok){
      rowView.error(inputs[check.error.col-1],describe(check.error,false));return;
    }
    afterChange(check.grid,k);
  };
  $('ready').onchange=()=>{render();notify();};
  $('cap').onchange=()=>{render();notify();};
  $('reset').onclick=()=>{
    if(!replace())return;
    change(M.read(example).grid,'example',2);
    set('announce',t('Example restored.','استعدنا المثال.'));
    focus($('outcome'));
  };
  const fileName='SS-Sphere-';
  function saveText(name,text){
    S.download(name,'\ufeff'+text.replace(/\r?\n/g,'\r\n')+'\r\n','text/tab-separated-values;charset=utf-8');
  }
  S.pair($('save'),write=>{if(grid.lines.length)write(fileName+'Line-Prices.tsv',M.format(grid));},saveText);
  S.pair($('examplefile'),write=>write(fileName+'Sample-Prices.tsv',example),saveText);
  $('copy').onclick=()=>S.copy(example,$('copy'));
  let revision=0;
  function openImport(on){
    revision++;
    $('load').setAttribute('aria-expanded',String(on));
    show('work',!on);show('import',on);
    $('new').disabled=on;
    $('reset').disabled=on;
    $('apply').disabled=false;
    if(!on)$('paste').value='';
    $('paste').removeAttribute('aria-invalid');
    set('importerror','');
    set('announce','');
  }
  function dismiss(){
    if($('paste').value&&!ask(t('Discard the table waiting for import?','هل تريد تجاهل الجدول الذي لم يُستورد بعد؟')))return;
    openImport(false);focus($('load'));
  }
  $('load').onclick=()=>{
    if(!$('import').hidden){dismiss();return;}
    openImport(true);
    focus($('examplefile'));
  };
  $('dismiss').onclick=dismiss;
  $('paste').addEventListener('input',()=>{
    revision++;$('apply').disabled=false;set('importerror','');
    $('paste').removeAttribute('aria-invalid');
  });
  // Supplier responses use a separate, price-free request layout. Changes
  // remain staged until the user explicitly applies the reviewed column.
  Object.assign(message,{
    reference:t('Enter an anonymous reference starting with a letter, up to 24 characters.',
      'أدخل رمزًا مرجعيًا لا يكشف الهوية، يبدأ بحرف ولا يتجاوز ٢٤ خانة.'),
    destination:t('Choose the supplier column to update.','اختر عمود المورّد المراد تحديثه.'),
    sheetHeader:t('Use the single-supplier sheet, including all headers.','استخدم جدول المورّد الواحد مع جميع العناوين.'),
    refMismatch:t('The reference does not match your entry. Check the sender and version.',
      'المرجع لا يطابق ما أدخلته. راجع المرسل والنسخة.'),
    itemCount:t('Include every requested item exactly once. Check the version of the request.',
      'أدرج كل بند مطلوب مرة واحدة. تحقّق من نسخة الطلب.'),
    unexpected:t('The item code is unknown or repeated.','رمز البند غير معروف أو مكرّر.'),
    unitMismatch:t('The unit differs from the request.','الوحدة تختلف عمّا ورد في الطلب.'),
    qtyMismatch:t('The quantity differs from the request.','الكمية تختلف عمّا ورد في الطلب.')
  });
  let reviewed=null;
  function clearPreview(){
    reviewed=null;show('review',false);
    $('changes').replaceChildren();
    for(const id of ['responseerror','referror','reviewtitle','announce'])set(id,'');
    for(const id of ['ref','replytext','destination'])$(id).removeAttribute('aria-invalid');
  }
  function replyPanel(on){
    clearPreview();
    revision++;
    show('reply',on);show('work',!on);
    $('single').setAttribute('aria-expanded',String(on));
    for(const id of ['load','new','reset'])$(id).disabled=on;
    $('preview').disabled=false;
    for(const option of $('destination').options){
      option.disabled=!!option.value&&!grid.keys.includes(option.value);
      option.hidden=option.disabled;
    }
    if(!grid.keys.includes($('destination').value))$('destination').value='';
    if(!on){
      for(const id of ['replytext','ref','destination'])$(id).value='';
      $('letter').open=false;
    }
  }
  $('single').onclick=()=>{replyPanel(true);focus($('replytitle'));};
  function leave(){
    if($('replytext').value&&!ask(t('Discard the uncommitted response?','هل تريد تجاهل الردّ قبل تطبيقه؟')))return;
    replyPanel(false);focus($('single'));
  }
  $('back').onclick=leave;
  $('reject').onclick=leave;
  function replyError(e){
    const field=e.code==='reference'?'ref':e.code==='destination'?'destination':'replytext';
    $(field).setAttribute('aria-invalid','true');
    set(field==='replytext'?'responseerror':'referror',describe(e,true));
    focus($(field));
  }
  S.pair($('blank'),write=>{
    const file=M.responseSheet(grid.lines,$('ref').value);
    if(!file.ok){replyError(file.error);return;}
    write(fileName+'Price-Request.tsv',file.text);
  },saveText);
  $('copyinstructions').onclick=()=>S.copy($('instructions').textContent,$('copyinstructions'));
  for(const id of ['destination','ref','replytext'])$(id).addEventListener('input',()=>{
    clearPreview();
    if(id==='replytext'){revision++;$('preview').disabled=false;}
  });
  function pendingResponse(){
    return M.mergeResponse(grid,$('destination').value,$('ref').value,$('replytext').value);
  }
  $('preview').onclick=()=>{
    clearPreview();
    const checked=pendingResponse();
    if(!checked.ok){replyError(checked.error);return;}
    const j=checked.target;
    const table=node('table'),head=table.createTHead().insertRow();
    for(const s of [t('Item','البند'),t('Current SAR','الحالي بالريال'),t('New SAR','الجديد بالريال')]){
      const cell=node('th','',s);cell.scope='col';head.append(cell);
    }
    const body=table.createTBody();
    const add=(label,oldValue,newValue)=>{
      const row=body.insertRow(),field=node('th');field.scope='row';field.append(code(label));row.append(field);
      row.insertCell().append(code(oldValue));
      const value=row.insertCell();
      if(oldValue!==newValue)value.className='bl-newrate';
      value.append(code(newValue));
    };
    const rate=v=>v===null?none:digits(M.price(v));
    add(charged,money(grid.fees[j]),money(checked.grid.fees[j]));
    grid.lines.forEach((line,i)=>add(line.id,rate(line.prices[j]),rate(checked.grid.lines[i].prices[j])));
    $('changes').replaceChildren(table);
    const letter=grid.keys[j];
    $('reviewtitle').replaceChildren(t('Review supplier ','راجع المورّد '),code(letter),' · ',code($('ref').value));
    set('accept',t('Apply to supplier ','تطبيق على المورّد ')+letter);
    reviewed={target:j,ref:$('ref').value,raw:$('replytext').value,content:M.format(checked.grid)};
    show('review',true);focus($('reviewtitle'));
  };
  $('accept').onclick=()=>{
    // Revalidate the live controls even if a browser autofill event was missed.
    const check=pendingResponse();
    if(!check.ok||!reviewed||check.target!==reviewed.target||$('ref').value!==reviewed.ref||
       $('replytext').value!==reviewed.raw||M.format(check.grid)!==reviewed.content){
      clearPreview();
      set('responseerror',t('Inputs changed. Preview the response again.','تغيّرت المدخلات. عاين الردّ من جديد.'));
      focus($('preview'));return;
    }
    const supplier=grid.keys[check.target];
    replyPanel(false);
    change(check.grid);
    set('announce',t('Updated supplier ','حُدّثت أسعار المورّد ')+supplier+t('. Review eligibility again.','. راجع التأهيل من جديد.'));
    focus($('ready'));
  };
  function localFile(input,box,apply,error,before){
    $(input).addEventListener('change',async()=>{
      const file=$(input).files[0];
      $(input).value='';
      if(!file)return;
      if(before)before();
      const ticket=++revision;
      $(apply).disabled=true;
      $(box).value='';
      $(box).removeAttribute('aria-invalid');
      set(error,'');
      try{
        if(file.size>3*M.MAX_CHARS||!/\.(tsv|txt)$/i.test(file.name))throw new RangeError();
        const bytes=new Uint8Array(await file.arrayBuffer());
        const enc=bytes[0]===255&&bytes[1]===254?'utf-16le':bytes[0]===254&&bytes[1]===255?'utf-16be':'utf-8';
        const text=new TextDecoder(enc,{fatal:true}).decode(bytes);
        if(text.length>M.MAX_CHARS||text.includes('\0'))throw new RangeError();
        if(ticket!==revision||!root.isConnected)return;
        $(box).value=text;
        set('announce',t('File read locally. Review the figures before applying changes.','قراءة محلية للملف. راجع الأرقام قبل تطبيق التغييرات.'));
      }catch{
        if(ticket===revision)set(error,t('Choose a readable TSV or TXT file with up to 50,000 characters.','اختر ملف TSV أو TXT قابلًا للقراءة لا يتجاوز ٥٠٬٠٠٠ حرف.'));
      }finally{
        if(ticket===revision)$(apply).disabled=false;
      }
    });
  }
  localFile('file','paste','apply','importerror');
  localFile('replyfile','replytext','preview','responseerror',clearPreview);
  $('apply').onclick=()=>{
    const check=M.read($('paste').value);
    if(!check.ok){
      $('paste').setAttribute('aria-invalid','true');
      set('importerror',describe(check.error,true));focus($('paste'));return;
    }
    if(!replace())return;
    change(check.grid,'user',check.grid.keys.length);
    openImport(false);
    set('announce',t('Prices loaded. Review your supplier limit and eligibility.','استُوردت الأسعار. راجع حدّ المورّدين وتحقّق من التأهيل.'));
    focus($('ready'));
  };

  function exportReview(write){
    if(!plan||!grid.lines.length||(!sample()&&!$('ready').checked)||!$('import').hidden)return;
    const cap=getCap(),{plans,backup,lowest}=evaluation;
    // One row per item for audit. Use the unit prices the reviewer entered, not rounded unit estimates.
    const table=[
      [t('Line comparison','مقارنة البنود'),sample()?t('Illustration','مثال فقط'):t('Eligibility confirmed by user','أكّد المستخدم التأهيل')],
      [t('Basis','الأساس'),t('Delivered SAR before VAT. Intact lines. One fee per selected supplier.','بالريال شاملة التوصيل وقبل الضريبة. لكل بند مورد واحد ولكل مورد مستخدم رسم واحد.')],
      [t('Supplier limit','حد المورّدين'),cap],
      [t('Assignments at this cost','عدد خطط الإسناد بهذه التكلفة'),String(plan.ways)],
      [t('Decision','القرار'),t('For review only. For equal cost, example uses fewer suppliers then column order.','للمراجعة فقط. عند التعادل نعرض مثالًا بأقل عدد موردين ثم حسب ترتيب الأعمدة.')],
      [t('Rounding','التقريب'),t('Each extended line to the nearest halala, halves up. x means no valid bid.','نقرّب إجمالي كل بند لأقرب هللة ونرفع النصف. يدل x على عدم وجود عرض مستوفٍ.')],
      [],
      [t('Item','البند'),t('Unit','الوحدة'),t('Quantity','الكمية'),...grid.keys.map(k=>t('Unit price ','سعر الوحدة ')+k),
       t('Chosen supplier','المورّد المختار'),t('Line cost','قيمة البند')],
      ...grid.lines.map((row,i)=>[row.id,row.unit,row.qty,...row.prices.map(M.price),plan.answer[i],M.fixed(row.totals[grid.keys.indexOf(plan.answer[i])])]),
      [],[t('Supplier','المورّد'),t('Quoted fee','الرسم المعروض'),goods,t('Charged fee','الرسم المحتسب'),amountLabel],
      ...grid.keys.map((k,j)=>{
        const allocation=summary(plan).find(r=>r.supplier===k);
        return [k,M.fixed(grid.fees[j]),M.fixed(allocation?.base||0n),M.fixed(allocation?.fee||0n),
          M.fixed(allocation?allocation.base+allocation.fee:0n)];
      }),
      [t('Total','الإجمالي'),'',M.fixed(plan.materials),M.fixed(plan.fee),M.fixed(plan.amount)],[],
      [t('Comparison','المقارنة'),t('Suppliers used','المورّدون المختارون'),goods,charged,amountLabel,t('Tied assignments','خطط بالقيمة نفسها')]
    ];
    const scenario=(label,p,count=true)=>p?[label,using(p,grid),M.fixed(p.materials),M.fixed(p.fee),M.fixed(p.amount),count?String(p.ways):'']:[label,limited,'','','',''];
    for(let k=1;k<=grid.keys.length;k++)table.push(scenario(caps(k),plans[k]));
    table.push(scenario(t('Lowest rates before fees','أدنى أسعار قبل الرسوم')+(lowest.used>cap?t(' (over supplier limit)',' (يتجاوز الحدّ)'):''),lowest,false));
    grid.keys.forEach((k,j)=>{if(plan.mask&(1<<j))table.push(scenario(t('Without ','بدون ')+k,backup[cap][j]));});
    write(fileName+'Item-Comparison-'+lang+'.csv',table);
  }
  S.pair($('csv'),exportReview);
  function printable(){
    const table=node('table','bl-printgrid');
    const head=table.createTHead().insertRow();
    for(const name of [t('Item and quantity','البند والكمية'),...grid.keys,t('Line total (SAR)','المجموع (ريال)')]){
      const th=node('th','',name);
      th.scope='col';head.append(th);
    }
    const body=table.createTBody(),top=body.insertRow();
    top.append(node('th','',charged));
    for(const amount of grid.fees)top.insertCell().append(code(money(amount)));
    top.insertCell().textContent=t('If used','عند الإسناد');
    grid.lines.forEach((line,i)=>{
      const row=body.insertRow(),name=node('th');
      const unit=sample()&&ar&&line.unit==='ea'?'وحدة':line.unit;
      name.scope='row';name.append(code(line.id),node('br'),code(digits(line.qty)), ' ',code(unit));row.append(name);
      const j=plan?grid.keys.indexOf(plan.answer[i]):-1;
      for(const [k,v] of line.prices.entries()){
        const td=row.insertCell();
        if(j===k)td.className='bl-printwin';
        td.append(code(digits(M.price(v))));
      }
      const end=row.insertCell();
      if(j>=0)end.append(code(grid.keys[j]),' · ',code(money(line.totals[j])));
      else end.textContent='—';
    });
    $('hardcopy').replaceChildren(table);
  }
  let wasOpen=null;
  const before=()=>{
    if(!$('work').hidden)printable();
    if(wasOpen===null&&plan&&!$('work').hidden){wasOpen=$('outages').open;$('outages').open=true;}
  };
  const after=()=>{$('hardcopy').replaceChildren();if(wasOpen!==null)$('outages').open=wasOpen;wasOpen=null;};
  lifetime.listen?.(window,'beforeprint',before);
  lifetime.listen?.(window,'afterprint',after);
  $('print').onclick=()=>{if(plan&&!$('work').hidden)window.print();};
  lifetime.manual=()=>({'bl-kind':$('kind').value,'bl-importing':String(!$('import').hidden),'bl-replying':String(!$('reply').hidden)});
  const seed=M.read($('data').value,true);
  if(!seed.ok)return;
  grid=seed.grid;
  // A new document may inherit a hidden mode but no table. Never
  // describe the packaged prices as a buyer's restored quotation.
  if(!lifetime.paired){
    $('kind').value=$('data').value===example?'example':'user';
    $('ready').checked=false;
  }else if($('data').value!==example&&sample())$('kind').value='user';
  // Language transfer uses the prices currently on screen. A history
  // restoration must not introduce a different matrix or a previous check.
  lifetime.listen?.(window,'pageshow',event=>{
    $('kind').value=currentKind;
    $('data').value=sample()?example:M.format(grid);
    $('ready').checked=checkedByBuyer;
    if(getCap()!==appliedCap)render();
    const type=performance.getEntriesByType?.('navigation')?.[0]?.type;
    if(!event.persisted&&!lifetime.paired&&sample()&&(type==='back_forward'||type==='reload')){
      set('announce',t('The page reopened with example prices. Load a saved table to continue your comparison.',
        'فُتحت الصفحة مجددًا بأسعار المثال. حمّل جدول الأسعار المحفوظ لمتابعة المقارنة.'));
    }
  });
  S.activate(root);
  show('fallback',false);show('plans',true);
  render();
  if(lifetime.paired&&$('replying').value==='true')replyPanel(true);
  else if((lifetime.paired&&$('importing').value==='true')||$('paste').value)openImport(true);
});
