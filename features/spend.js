/* Anonymous codes only. Ranks and contract evidence are separate views of the same ledger. */
(window.SSLanguage?.init || (start=>start({paired:false})))(lifetime=>{
 'use strict';
 const root=document.querySelector('.sp-spend');
 if(!root)return;
 const M=SpendModel,S=window.Sphere,ar=document.documentElement.lang==='ar';
 const t=(en,arabic)=>ar?arabic:en;
 const el=k=>root.querySelector('#sa-'+k);
 const set=(k,value)=>{el(k).textContent=value;};
 const show=(k,on)=>{el(k).hidden=!on;};
 const panel=rowPanel(el('dialog'),el('cell0'),el('row-error'));
 const click=(k,fn)=>el(k).addEventListener('click',fn);
 const source=el('source'),sample=source.defaultValue;
 const money=new Intl.NumberFormat(ar?'ar-SA-u-nu-arab':'en-GB');
 const n=value=>money.format(value);
 const digits=s=>ar?s.replace(/[0-9]/g,x=>'٠١٢٣٤٥٦٧٨٩'[x]).replace('.', '٫'):s;
 function amount(value){
   const mag=value<0n?-value:value;
   const v=n(mag/100n)+(mag%100n===0n?'':digits('.'+String(mag%100n).padStart(2,'0')));
   return (value<0n?'−':'')+v+t(' SAR',' ريال');
 }
 const percent=s=>digits(s)+t('%','٪');
 const rate=(a,d)=>d?percent(M.ratio(a,d)):t('Not defined','غير معرّف');
 const targetDigits=a=>M.minor(a.pct).replace(/\.00$/,'').replace(/(\.\d)0$/,'$1');
 const fmtTarget=a=>percent(targetDigits(a));
 // Keep rounding from turning a real shortfall into an apparent match.
 function coverageValue(value,a){
   const ratio=M.ratio(value,a.eligible);
   return value<a.need && ratio===targetDigits(a)?'<'+ratio:ratio;
 }
 function coverageLabel(value){
   if(value===null)return t('Not defined','غير معرّف');
   if(value.startsWith('<'))return t('under ','أقل من ')+percent(value.slice(1));
   if(value.startsWith('>'))return t('over ','أكثر من ')+percent(value.slice(1));
   return percent(value);
 }
 const all=t('All categories','جميع الفئات');
 const labels={C:t('Covered','مغطّى'),U:t('Unverified','غير متحقّق منه'),O:t('Off contract','خارج عقد'),X:t('Excluded','مستبعد')};
 const make=(name,value,cls)=>{
   const e=document.createElement(name);
   if(value!=null)e.textContent=value;
   if(cls)e.className=cls;
   return e;
 };
 const btn=(title,fn,cls)=>{
   const b=make('button',title,cls);
   b.type='button';b.addEventListener('click',fn);return b;
 };
 const focus=e=>{e.focus({preventScroll:true});e.scrollIntoView({block:'center',behavior:'instant'});};
 const codeLabel=(r)=>r.joint?t('Group ','مجموعة ')+r.name:t('Supplier ','المورّد ')+r.name;
 let ledger=null, active=null, by='', rankOffset=0, lineOffset=0, editing=null, revision=0;
 const ranksPerPage=5,linesPerPage=10;
 const serial=r=>M.fields(r).join('\t');
 const rowsText=rows=>[M.columns.join('\t'),...rows.map(serial)].join('\n');
 const isSample=()=>source.value===sample;
 const marker=()=>isSample()?t('Worked example','مثال تطبيقي'):t('Your worksheet','جدولك');
 const rowsCount=k=>t(n(k)+(k===1?' row':' rows'),'عدد الصفوف '+n(k));
 const warn={
   mapping:t('Use each of the six headings once.','استخدم كل عنوان من العناوين الستة مرة واحدة.'),
   columns:t('Use exactly six columns in the order shown.','استخدم ستة أعمدة بالترتيب الموضّح.'),
   alias:t('Use a short code that starts with an uppercase English or Arabic letter.','استخدم رمزًا قصيرًا يبدأ بحرف عربي أو حرف إنجليزي كبير.'),
   money:t('Enter a non-zero amount up to 100 billion SAR with at most two decimals.','أدخل مبلغًا غير صفري لا يتجاوز ١٠٠ مليار ريال وبمنزلتين عشريتين على الأكثر.'),
   character:t('Remove hidden control characters.','احذف محارف التحكّم غير المرئية.'),
   status:t('Use C, U, O or X for coverage.','استخدم رمز التغطية C أو U أو O أو X.'),
   size:t('Use a UTF-8 table of 512 KB or less.','اختر جدولًا بترميز UTF-8 لا يتجاوز ٥١٢ كيلوبايت.'),
   rows:t('Use at most 2,000 rows and remove extra blank lines.','استخدم ٢٬٠٠٠ صف على الأكثر واحذف الأسطر الفارغة الزائدة.'),
   total:t('Gross purchases must be below 10 trillion SAR.','يجب أن يقلّ إجمالي المشتريات قبل الخصم عن ١٠ تريليونات ريال.'),
   empty:t('Add at least one purchase row.','أضف صف مشتريات واحدًا على الأقل.'),
   credit:t('Credits exceed purchases for this supplier, category and coverage code.','تتجاوز المبالغ الدائنة المشتريات لهذا المورّد والفئة ورمز التغطية.'),
   parent:t('This supplier has a different group on line ','سُجّل المورّد ضمن مجموعة مختلفة في السطر '),
   duplicate:t('This row ID is already used on line ','استُخدم رمز الصف نفسه في السطر '),
   category:t('Choose an existing category.','اختر فئة موجودة.'),
   target:t('Enter a target from 0 to 100, up to two decimals.','أدخل هدفًا من ٠ إلى ١٠٠ بمنزلتين عشريتين على الأكثر.')
 };
 const why=x=>(x.j!==undefined?M.columns[x.j]+' · ':'')+warn[x.code]+(x.other?n(x.other)+'.':'');
 function alertList(errors){
   el('edit').open=true;
   el('alert').replaceChildren(make('strong',t('Check the table before using any totals.','راجع الجدول قبل استخدام أي إجمالي.')));
   source.setAttribute('aria-invalid','true');
   for(const x of errors.slice(0,6)){
     if(!x.line){el('alert').append(make('p',why(x)));continue;}
     const jump=btn(t('Line ','السطر ')+n(x.line)+' · '+why(x),()=>{
       const lines=source.value.split('\n');
       const start=lines.slice(0,x.line-1).reduce((s,l)=>s+l.length+1,0);
       source.focus();
       source.setSelectionRange(start,start+lines[x.line-1].length);
       source.scrollTop=Math.max(0,(x.line-3)*parseFloat(getComputedStyle(source).lineHeight));
     });
     el('alert').append(jump);
   }
   if(errors.length>6)el('alert').append(make('p',t('Only the first six issues are shown.','تظهر أول ست مشكلات فقط.')));
   focus(el('alert'));
 }
 function dirty(){
   clearMapping();
   revision++;el('stale').value='1';
   ledger=active=null;
   show('lens',false);show('report',false);show('top',false);
   set('mode',marker());set('total','');set('alert','');set('file-msg','');
   source.removeAttribute('aria-invalid');
   set('live',t('Analyze the edited rows to refresh the results.','حلّل الصفوف المعدّلة لتحديث النتائج.'));
   for(const id of ['ranks','table','cats','tags','context','split','filter-note'])if(el(id))el(id).replaceChildren();
 }
 const entry=(label,value,type='')=>{
   const line=make('div',null,type);
   line.append(make('dt',label),make('dd',value));
   return line;
 };
 function bar(here,total,items){
   const ns='http://www.w3.org/2000/svg';
   const svg=document.createElementNS(ns,'svg');
   svg.setAttribute('viewBox','0 0 10000 100');
   svg.setAttribute('preserveAspectRatio','none');
   svg.setAttribute('aria-hidden','true');
   let start=0n;
   for(const [value,shade] of items){
     const pos=total?(start+value)*10000n/total:0n;
     const left=total?start*10000n/total:0n;
     const rect=document.createElementNS(ns,'rect');
     rect.setAttribute('x',String(ar?10000n-pos:left));
     rect.setAttribute('width',String(pos-left));rect.setAttribute('height','100');
     rect.setAttribute('class','sa-'+shade);
     svg.append(rect);start+=value;
   }
   here.replaceChildren(svg);
 }
 const provenance=t('This tool does not inspect contracts.','لا تفحص الأداة العقود.');
 function title(a){
   if(a.state==='na')return t('No eligible spend','لا إنفاق داخل النطاق');
   if(a.state==='met')return t('Entered codes indicate the target is met','التصنيف المدخل يشير إلى بلوغ الهدف');
   if(a.state==='below')return t('Evidence alone cannot close the gap','الأدلة وحدها لا تسدّ الفجوة');
   return t('Coverage depends on missing evidence','بلوغ الهدف يتوقف على أدلة ناقصة');
 }
 function story(a){
   if(a.state==='na')return t('Check the scope and the posted credits. A zero denominator has no coverage rate.','تحقّق من النطاق والمبالغ الدائنة. لا تُحسب نسبة التغطية عندما يكون المقام صفرًا.');
   if(a.state==='met')return t('The entered codes meet the target. Check the contracts behind rows marked C.','يشير التصنيف المدخل إلى بلوغ الهدف. تحقق من عقود الصفوف التي تحمل الرمز C.');
   if(a.state==='below')return t('Even if all unverified spend is covered, another '+amount(a.residual)+' would need a contract at the same eligible total.',
     'حتى لو ثبتت تغطية كل المبالغ غير المتحقّق منها، ستحتاج إلى تغطية '+amount(a.residual)+' إضافية عند ثبات الإجمالي.');
   return t('Verify contracts for at least '+amount(a.gap)+' of the '+amount(a.totals.U)+' still unconfirmed to establish that the target is met.',
      'لإثبات بلوغ الهدف، تحقّق من تغطية ما لا يقل عن '+amount(a.gap)+' من أصل '+amount(a.totals.U)+' لم تتأكد تغطيتها بعد.');
 }
 function buckets(a){
   const {totals:v,eligible:total}=a;
   const scope=(a.category||all)+' · '+t('Target ','الهدف ')+fmtTarget(a);
   const current=coverageValue(v.C,a),possible=coverageValue(v.C+v.U,a);
   const low=coverageLabel(current),high=coverageLabel(possible);
   const bestBelow=v.U && possible?.startsWith('<');
   let headline=title(a);
   if(total){
     if(bestBelow)headline=t('Still '+high+' in the best case','التغطية حتى في أفضل الأحوال '+high);
     else if(v.U)headline=t(low+' marked covered, up to '+high,'التغطية حسب الجدول '+low+' وقد تبلغ '+high);
     else headline=t(low+' marked covered','التغطية حسب الجدول '+low);
     if(!ar)headline=headline.charAt(0).toUpperCase()+headline.slice(1);
   }
   set('scope',scope);set('label',headline);set('summary',story(a));
   const limit=a.groups.entries.length>ranksPerPage?
     t(' · Top '+n(ranksPerPage)+' shown. See the analysis CSV for all ranks.',
       ' · أعلى '+n(ranksPerPage)+' فقط. الترتيب الكامل في ملف التحليل CSV.'):'';
   set('filter-note',marker()+' · '+scope+' · '+rowsCount(a.rows.length)+limit);
   set('eligible',amount(total));
   const names=['C','U','O'];
   bar(el('meter'),total,names.map(k=>[v[k],k]));
   el('parts').replaceChildren(...names.map(k=>entry(labels[k],amount(v[k])+' · '+(k==='C'?low:rate(v[k],total)),'sa-'+k)));
   el('tie').replaceChildren(
     entry(t('Gross purchases','إجمالي المشتريات'),amount(a.gross)),
     entry(t('Less credits','يُخصم الدائن'),amount(a.credits)),
     entry(t('Net spend','صافي الإنفاق'),amount(a.net),'sa-sum'),
     entry(t('Less excluded','يُخصم المستبعد'),amount(v.X)),
     entry(t('Eligible','داخل النطاق'),amount(total),'sa-sum'),
     entry(t('Required at target','المطلوب لبلوغ الهدف'),total?amount(a.need):'—'),
     entry(t('Unconfirmed gap','الفجوة قبل التحقّق'),total?amount(a.gap):'—'));
   let note=title(a);
   if(total){
     if(bestBelow)note=t('The table marks '+low+' as covered. Even if all unverified spend qualifies, coverage is '+high+'.',
       'التغطية حسب الجدول '+low+'. وحتى لو ثبتت تغطية كل المبالغ غير المحسومة، تبقى النسبة '+high+'.');
     else if(v.U)note=t('The table marks '+low+' as covered. This reaches '+high+' only if all unverified spend is covered.',
       'التغطية حسب الجدول '+low+'، وتبلغ '+high+' فقط إذا ثبتت تغطية كامل المبلغ غير المحسوم.');
     else note=t('The table marks '+low+' as covered. No balance is marked unverified.','التغطية حسب الجدول '+low+'. لا توجد مبالغ مصنّفة على أنها غير محسومة.');
     note+=' '+provenance;
   }
   set('coverage',note);
   set('round',t('Percentages are rounded. The target is tested in halalas before rounding, with any partial halala required rounded up.',
       'النسب المعروضة مقرّبة. تُقارن المبالغ بالهللة قبل تقريب النسبة، ويُرفع أي جزء مطلوب من الهللة إلى هللة كاملة.'));
 }
 function rankList(){
   const a=active;
   const {entries,count,first}=a.groups;
   const top=rate(first,a.eligible);
   const raw=rate(a.suppliers.first,a.eligible);
   set('title',a.combine?t('Spend by supplier group','الإنفاق حسب مجموعة المورّد'):t('Spend by supplier','الإنفاق حسب المورّد'));
   let story='';
   if(a.eligible){
     const share=a.combine?t('Largest share · '+raw+' separately, '+top+' grouped.','أكبر حصة · '+raw+' دون تجميع و'+top+' مع التجميع.'):t('Largest share · '+top+'.','أكبر حصة · '+top+'.');
     story=share+' '+t('Count needed to reach 80% of spend · '+n(count)+' of '+n(entries.length)+'.','العدد اللازم لبلوغ ٨٠٪ من الإنفاق · '+n(count)+' من '+n(entries.length)+'.');
   }
   set('split',story||title(a));
   const list=el('ranks');list.replaceChildren();
   for(const r of entries.slice(rankOffset,rankOffset+ranksPerPage)){
     const row=btn(null,()=>drill(r.key,true),'sa-rank');
     const name=make('bdi',codeLabel(r));
     const pct=make('strong',rate(r.value,a.eligible));
     const cost=make('bdi',amount(r.value),'sa-cost');
     const meter=make('span',null,'sa-rule');
     bar(meter,a.eligible,[[r.value,'ink']]);
     row.append(name,pct,meter,cost);
     list.append(row);
   }
   const open=a.unmapped?t('Ownership unverified for '+amount(a.unmapped)+'. ','لم تثبت الملكية لمبلغ '+amount(a.unmapped)+'. '):'';
   set('parent',open+(a.combine?t('Only shared group codes are combined. Unknown suppliers stay separate.','التجميع حسب رمز المجموعة المشترك فقط. يبقى من لم تتضح ملكيته مستقلًا في الحساب.'):
     t('Each supplier code is separate. A common parent may change the result.','لكل مورّد رمزه المستقل. قد تتغيّر النتيجة عند تجميع المورّدين تحت مجموعة أم واحدة.')));
   pager('pages','back','next','number',rankOffset,ranksPerPage,entries.length);
 }
 function pager(region,back,next,status,off,size,total){
   show(region,total>size);
   el(back).disabled=off===0;el(next).disabled=off+size>=total;
   set(status,n(off+1)+'–'+n(Math.min(off+size,total))+t(' of ',' من ')+n(total));
 }
 function drill(filter,move=false,preserveOffset=false){
   by=filter;
   if(!preserveOffset)lineOffset=0;
   const rows=active.rows,r=active.groups.entries.find(g=>g.key===by);
   const shown=r?rows.filter(x=>x.cover!=='X'&&(r.joint?x.parent===r.name:x.supplier===r.name)):by?rows.filter(x=>x.cover===by):rows;
   const note=r?codeLabel(r):by?labels[by]:t('All rows','جميع الصفوف');
   const net=shown.reduce((sum,x)=>sum+x.sar,0n);
   set('context',(active.category||all)+' · '+note+' · '+rowsCount(shown.length)+' · '+amount(net));
   if(r)el('context').append(make('span',t('Eligible scope only.','داخل النطاق فقط.')));
   const tags=el('tags');
   if(!preserveOffset){
     const live=document.activeElement?.closest('#sa-tags button');
     const old=live?.dataset.key;
     tags.replaceChildren();
     for(const k of ['',...M.statuses]){
       if(k&&!rows.some(x=>x.cover===k))continue;
       const b=btn(k?labels[k]:t('All rows','جميع الصفوف'),()=>drill(k),'sp-ghost');
       b.setAttribute('aria-pressed',String(by===k));b.dataset.key=k;tags.append(b);
       if(!move&&live&&old===k)b.focus({preventScroll:true});
     }
   }
   const list=el('table');
   list.replaceChildren();
   for(const x of shown.slice(lineOffset,lineOffset+linesPerPage)){
     const line=make('div',null,'sa-trans');
     const source=make('bdi',x.id,'sa-refno');
     const desc=make('div');
     desc.append(make('bdi',t('Supplier ','المورّد ')+x.supplier),make('small',t('Group ','المجموعة ')+x.parent+' · '+x.category));
     const status=make('span',labels[x.cover],'sa-tag sa-'+x.cover);
     const price=make('bdi',amount(x.sar));
     const edit=btn(t('Edit','تعديل'),()=>open(x),'sp-ghost');
     edit.setAttribute('aria-label',t('Edit row ','تعديل الصف ')+x.id);
     line.append(source,desc,status,price,edit);list.append(line);
   }
   pager('bottom','prev-lines','next-lines','where',lineOffset,linesPerPage,shown.length);
   if(move)focus(el('detail'));
 }
 function reflect(reset=true){
   if(!ledger)return;
   if(!active)reset=true;
   const a=M.analyze(ledger,el('target').value,el('filter').value,el('combine').checked);
   const invalid=a.errors.length>0;
   show('report',!invalid);show('top',!invalid);active=invalid?null:a;
   set('goal-error',invalid?why(a.errors[0]):'');
   el('target').setAttribute('aria-invalid',String(invalid));
   if(invalid)return;
   if(reset)rankOffset=0;
   buckets(a);
   if(reset){
     rankList();drill('');
     for(const b of el('cats').querySelectorAll('button'))b.setAttribute('aria-pressed',String(a.category===b.dataset.category));
   }
   set('live',(a.eligible?el('label').textContent+' · ':'')+title(a)+' '+story(a));
 }
 function choose(value,move){
   el('filter').value=value;
   set('choice',value||all);
   if(move){
      el('categories').open=false;
      el('categories').querySelector('summary').focus();
      reflect();
   }
 }
 // Never guess what a headerless column means. Show the supplied codes,
 // keep the previous table intact on file preview and revalidate on apply.
 let pending=null;
 const columnNames=[t('Row ID','رمز الصف'),t('Supplier','المورّد'),t('Parent group','المجموعة الأم'),
   t('Category','الفئة'),t('Coverage','التغطية'),t('Net SAR','الصافي بالريال')];
 const selectors=M.columns.map((_,i)=>el('column-'+i));
 selectors.forEach(s=>s.addEventListener('change',refreshMapping));
 function clearMapping(){
   pending=null;
   for(const s of selectors){
     s.removeAttribute('aria-invalid');s.removeAttribute('aria-describedby');
     el('park').append(s);
   }
   el('pending').value='';
   show('mapping',false);
   el('map-fields').replaceChildren();
   set('map-status','');set('map-guide','');
 }
 function refreshMapping(){
   const p=pending;
   if(!p)return null;
   const problem=el('map-status');
   const order=p.plan.named?p.plan.order:p.selectors.map(s=>Number(s.value)-1);
   let duplicate=false;
   order.forEach((value,i)=>{
     const values=p.values[i];
     values.replaceChildren();
     p.plan.samples.forEach((row,r)=>{
       if(r)values.append(' · ');
       values.append(make('bdi',row[value]));
     });
     const repeated=order.indexOf(value)!==order.lastIndexOf(value);
     if(repeated){duplicate=true;p.selectors[i]?.setAttribute('aria-invalid','true');}
     else p.selectors[i]?.removeAttribute('aria-invalid');
   });
   const result=duplicate?null:M.parse(p.raw,order);
   const error=result?.errors[0];
   const blocked=duplicate||!!error;
   el('map-apply').disabled=blocked;
   problem.toggleAttribute('data-error',blocked);
   if(duplicate){
     const value=order.find((k,i)=>order.indexOf(k)!==i);
     const names=columnNames.filter((_,i)=>order[i]===value).join(t(', ','، '));
     problem.textContent=t('Column '+n(value+1)+' is used for '+names+'. Choose a different column for each field.',
       'العمود '+n(value+1)+' مستخدم لأكثر من حقل ('+names+'). اختر عمودًا مختلفًا لكل حقل.');
   }
   else if(error)problem.textContent=(error.line?t('Line ','السطر ')+n(error.line)+' · ':'')+why(error);
   else problem.textContent=rowsCount(result.rows.length)+' · '+t('Check supplier and category codes against the original.','طابق رموز المورّدين والفئات مع الجدول الأصلي.');
   return blocked?null:result;
 }
 function review(raw,file=false,restoring=false){
   const plan=M.columnPlan(raw);
   if(!plan||plan.standard)return false;
   clearMapping();
   const p=pending={raw,plan,file,initial:source.value,selectors:[],values:[]};
   const origin=file?t('Your existing table stays unchanged until you confirm. ','لن يتغيّر جدولك الحالي حتى تؤكّد الترتيب. '):'';
   const how=plan.named?t('Recognized the headings. Check the examples below before reordering the data.','تعرّفنا على العناوين. راجع الأمثلة أدناه قبل إعادة ترتيب البيانات.'):
     t('No headings. Choose the source column number for each field. The examples come from the first rows.','لا توجد عناوين. اختر رقم العمود في المصدر لكل حقل. تعرض الأمثلة القيم الأولى في كل عمود.');
   set('map-guide',origin+how);
   set('file-msg','');
   const fields=el('map-fields');
   columnNames.forEach((name,i)=>{
     const row=make('div'),values=make('p');
     const j=plan.order[i];
     values.id='sa-examples-'+i;
     if(plan.named){
       row.append(make('strong',name),make('span',t('Column ','عمود ')+n(j+1)));
       if(plan.heads[j]!==name){
         const heading=make('small'),text=make('bdi',plan.heads[j]);
         text.lang=/[a-zA-Z]/.test(plan.heads[j])?'en':'ar';
         heading.append(text);row.append(heading);
       }
     }else{
       const label=make('label',name),s=selectors[i];
       label.htmlFor=s.id;
       s.setAttribute('aria-label',name);
       s.setAttribute('aria-describedby',values.id+' sa-map-status');
       if(!restoring)s.value=String(j+1);
       p.selectors.push(s);
       row.append(label,s);
     }
     p.values.push(values);row.append(values);fields.append(row);
   });
   el('edit').open=true;
   show('mapping',true);refreshMapping();
   if(!restoring){
     el('map-title').focus({preventScroll:true});
     el('mapping').scrollIntoView({block:'start',behavior:'instant'});
   }
   return true;
 }
 click('map-cancel',()=>{
   const file=pending?.file;
   clearMapping();
   focus(file?el('file-btn'):source);
 });
 click('map-apply',()=>{
   const p=pending;
   if(!p)return;
   if(p.initial!==source.value){dirty();focus(source);return;}
   const data=refreshMapping();
   if(!data)return;
   const normalized=rowsText(data.rows);
   if(M.parse(normalized).errors.length){set('map-status',warn.size);return;}
   if(p.file&&!mayReplace())return;
   source.value=normalized;el('filter').value='';
   dirty();analyze();
 });
 function analyze(move=true,close=true){
   if(review(source.value))return false;
   const data=M.parse(source.value);
   if(data.errors.length){dirty();alertList(data.errors);return false;}
   ledger=data;el('stale').value='';
   source.removeAttribute('aria-invalid');set('alert','');set('mode',marker());
   if(close)el('edit').open=false;
   set('total',rowsCount(ledger.rows.length));
   const cats=el('cats');cats.replaceChildren();
   for(const category of ['',...ledger.categories]){
     const b=btn(category||all,()=>choose(category,true),'sp-ghost');
     b.dataset.category=category;cats.append(b);
   }
   const wanted=el('filter').value;
   choose(ledger.categories.includes(wanted)?wanted:'',false);
   show('lens',true);reflect();
   if(move)focus(active?el('label'):el('target'));
   return true;
 }
 function open(row){
   revision++;clearMapping();
   if(!row&&source.value.trim()){
     if(review(source.value))return;
     const parsed=M.parse(source.value);
     if(parsed.errors.length&&source.value.trim()!==M.columns.join('\t')){alertList(parsed.errors);return;}
     if(parsed.rows?.length===M.maxRows){set('file-msg',warn.rows);return;}
   }
   editing=row;
   const cells=row?M.fields(row):['','','?','','U',''];
   cells.forEach((v,j)=>{el('cell'+j).value=v;el('cell'+j).removeAttribute('aria-invalid');});
   set('head',row?t('Edit row ','تعديل الصف ')+row.id:t('Add a row','أضف صفًا'));
   show('delete',!!row);
   const d=el('dialog');
   if(!d.showModal){el('edit').open=true;focus(source);return;}
   panel.open();
 }
 function commit(remove){
   const list=[];
   if(source.value.trim()&&source.value.trim()!==M.columns.join('\t')){
     const data=M.parse(source.value);
     if(data.errors.length){el('dialog').close();alertList(data.errors);return;}
     list.push(...data.rows);
   }
   for(let j=0;j<6;j++)el('cell'+j).removeAttribute('aria-invalid');
   const bad=x=>panel.error(x.j===undefined?null:el('cell'+x.j),why(x));
   const pos=editing?list.findIndex(r=>r.id===editing.id):list.length;
   if(remove){
     if(!editing||!confirm(t('Delete this row?','هل تريد حذف هذا الصف؟')))return;
     list.splice(pos,1);
   }else{
     const item=M.row(M.columns.map((_,i)=>el('cell'+i).value));
     if(item.code){bad(item);return;}
     list[pos]=item;
   }
   const next=rowsText(list);
   if(list.length){
     const data=M.parse(next);
     if(data.errors.length){
       const x=data.errors[0];
       if(x.code==='duplicate'||x.code==='parent'||x.code==='credit'){
          panel.error(x.code==='duplicate'?el('cell0'):x.code==='parent'?el('cell2'):null,x.code==='duplicate'?t('Choose a unique row ID.','اختر رمزًا فريدًا للصف.'):
            x.code==='parent'?t('Use one parent code per supplier. Edit the whole table to change several rows.','استخدم رمز مجموعة واحدًا لكل مورّد. عدّل الجدول كاملًا لتغيير عدة صفوف.'):warn.credit);
          return;
       }
       bad(x);return;
     }
   }
   const adding=!editing;
   el('dialog').close();
   source.value=next;dirty();
   if(list.length){
     if(adding)el('filter').value='';
     analyze(false,!adding);
     if(adding){
       set('file-msg',t('Row added. Add another or analyze the rows.','أُضيف الصف. أضف صفًا آخر أو حلّل الصفوف.'));
       focus(el('add'));
     }else focus(active?el('detail'):el('target'));
   }else{
     el('edit').open=true;focus(el('add'));
   }
 }
 function exportRows(sampleOnly,write){
   const from=sampleOnly?M.parse(sample).rows:ledger.rows;
   const values=from.map(r=>{
     const fields=M.fields(r);fields[5]=Number(fields[5]);return fields;
   });
   write(sampleOnly?'SS-Sphere-Spend-Example.csv':'SS-Sphere-Spend-Rows.csv',[M.columns,...values]);
 }
 function exportAnalysis(write){
   if(!active)return;
   const a=active,f=v=>Number(M.minor(v)),v=a.totals;
   const rows=[
     [t('Scope','النطاق'),a.category||all,marker()],
     [t('Measure','المقياس'),t('Value','القيمة'),t('Unit','الوحدة')],
     [t('Gross','الإجمالي'),f(a.gross),'SAR'],[t('Credits','الدائن'),f(a.credits),'SAR'],
     [t('Net','الصافي'),f(a.net),'SAR'],...M.statuses.map(k=>[labels[k],f(v[k]),'SAR']),
     [t('Eligible','داخل النطاق'),f(a.eligible),'SAR'],
     [t('Coverage from entered codes','التغطية حسب الرموز المدخلة'),coverageValue(v.C,a)??'N/A','%'],
     [t('Maximum possible coverage','الحد الأعلى للتغطية'),coverageValue(v.C+v.U,a)??'N/A','%'],
     [t('Target','الهدف'),f(a.pct),'%'],
     [t('At target','المبلغ المستهدف'),a.eligible?f(a.need):'N/A','SAR'],
     [t('Initial gap','الفجوة الحالية'),a.eligible?f(a.gap):'N/A','SAR'],
     [t('Minimum gap','أدنى فجوة'),a.eligible?f(a.residual):'N/A','SAR'],
     [t('Unverified ownership','ملكية غير مثبتة'),f(a.unmapped),'SAR'],
     [t('Smallest count at 80%','أقل عدد لبلوغ ٨٠٪'),a.eligible?a.groups.count:'N/A',a.combine?t('Groups','مجموعات'):t('Suppliers','مورّدون')],
     [title(a),story(a)+' '+provenance],[],
     [t('Unit','الجهة'),t('Supplier codes','رموز المورّدين'),'SAR',t('Share (%)','الحصة (٪)'),t('Cumulative (%)','التراكمي (٪)'),labels.U+' SAR',labels.O+' SAR'],
     ...a.groups.entries.map(r=>[codeLabel(r),r.suppliers.join(' / '),f(r.value),M.ratio(r.value,a.eligible),M.ratio(r.cumulative,a.eligible),f(r.unverified),f(r.open)])];
   write('SS-Sphere-Spend-'+t('EN','AR')+'.csv',rows);
 }
 function mayReplace(){
   return !source.value.trim()||source.value.trim()===M.columns.join('\t')||isSample()||
      confirm(t('Replace the current table? Unsaved changes will be lost.','هل تريد استبدال الجدول الحالي؟ ستفقد التغييرات غير المحفوظة.'));
 }
 function reset(demo){
   if(!mayReplace())return;
   source.value=demo?sample:M.columns.join('\t')+'\n';
   el('filter').value='';el('target').value='85';el('combine').checked=true;
   dirty();
   if(demo)analyze();
   else{el('edit').open=true;focus(source);source.setSelectionRange(source.value.length,source.value.length);}
 }
 source.addEventListener('input',()=>{el('filter').value='';dirty();});
 el('target').addEventListener('input',()=>reflect(false));
 el('combine').addEventListener('change',()=>reflect());
 el('file').addEventListener('change',async e=>{
   const file=e.target.files[0];e.target.value='';
   if(!file)return;
   clearMapping();set('file-msg','');
   const ticket=++revision;
   const note=()=>t('The current table is unchanged.','لم يتغيّر الجدول الحالي.');
   if(file.size>M.maxBytes){set('file-msg',warn.size+' '+note());return;}
   let raw;
   try{raw=new TextDecoder('utf-8',{fatal:true}).decode(await file.arrayBuffer());}
   catch{if(ticket===revision)set('file-msg',warn.size+' '+note());return;}
   if(ticket!==revision||!root.isConnected)return;
   if(review(raw,true))return;
   const data=M.parse(raw);
   if(data.errors.length){
     const problem=data.errors[0];
     set('file-msg',t('File not loaded. ','لم يُحمّل الملف. ')+(problem.line?t('Line ','السطر ')+n(problem.line)+' · ':'')+why(problem)+' '+note());return;
   }
   if(!mayReplace())return;
   source.value=rowsText(data.rows);el('filter').value='';dirty();
   analyze();
 });
 click('file-btn',()=>el('file').click());
 click('add',()=>open(null));click('run',()=>{revision++;clearMapping();analyze();});
 click('new',()=>reset(false));click('clear',()=>reset(false));click('demo',()=>reset(true));
 S.pair(el('sample'),write=>exportRows(true,write));
 S.pair(el('rows'),write=>{if(active)exportRows(false,write);});
 S.pair(el('csv'),exportAnalysis);
 click('copy',()=>S.copy(el('copytext').textContent,el('copy')));
 click('close',()=>el('dialog').close());click('cancel',()=>el('dialog').close());
 click('commit',()=>commit(false));click('delete',()=>commit(true));
 el('dialog').addEventListener('close',()=>{
   if(el('dialog').open)return;
   editing=null;M.columns.forEach((_,i)=>el('cell'+i).value=i===4?'U':'');
 });
 for(const [key,diff,other] of [['back',-1,'next'],['next',1,'back']]){
   click(key,()=>{
     rankOffset+=diff*ranksPerPage;rankList();
     if(el(key).disabled)el(other).focus();
     set('live',el('number').textContent);
   });
 }
 for(const [key,diff,other] of [['prev-lines',-1,'next-lines'],['next-lines',1,'prev-lines']]){
   click(key,()=>{
     lineOffset+=diff*linesPerPage;drill(by,false,true);
     if(el(key).disabled)el(other).focus();
     set('live',el('where').textContent);
   });
 }
 let savedRank=null;
 const listen=(name,callback)=>lifetime.listen?lifetime.listen(window,name,callback):window.addEventListener(name,callback);
 listen('pageshow',()=>{
   if(active&&active.combine!==el('combine').checked)reflect();
 });
 listen('beforeprint',()=>{
   if(active&&savedRank===null){savedRank=rankOffset;rankOffset=0;rankList();}
 });
 listen('afterprint',()=>{
   if(active&&savedRank!==null){rankOffset=savedRank;rankList();}
   savedRank=null;
 });
 click('print',()=>{if(active)window.print();});
 lifetime.manual=()=>({'sa-filter':el('filter').value,'sa-stale':el('stale').value,
   'sa-pending':pending?(pending.file?'file':'paste'):''});
 // A rebuilt example cannot use the flag from an unfinished paste or
 // the hidden category from a previous worksheet. A language change can.
 if(!lifetime.paired&&isSample()){
   for(const key of ['stale','filter','pending'])el(key).value='';
 }
 const resumed=lifetime.paired?el('pending').value:'';
 S.activate(root);show('tools',true);show('fallback',false);
 if(el('stale').value){dirty();el('edit').open=true;}
 else analyze(false,!lifetime.paired);
 if(resumed==='paste'&&!ledger)review(source.value,false,true);
 if(resumed==='file'){
   el('edit').open=true;
   set('file-msg',t('Select the file again to preview it in English. The current table has not changed.',
                  'اختر الملف مرة أخرى لمعاينته بالعربية. لم يتغيّر الجدول الحالي.'));
 }
});
