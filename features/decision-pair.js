  // A local file or pasted rows -> a preview -> an explicit replacement.
  // Incoming data cannot provide weights, eligibility, approval or free text.
  const pairKit=createQuotePair(QuoteCheck);
  let importedPair=null,pairDraft='';
  function pairBadge(){
    return importedPair?
      '<p id="ssd-pair-intro">'+T('Started from two quote rows. Check the source terms and eligibility before using the totals.','بدأت المقارنة من صفّي عرضين. راجع الشروط الأصلية والأهلية قبل الاعتماد على الإجماليات.')+'</p>':'';
  }
  function pairIntro(){
    const verify=ar?'/ar/verify/':'/verify/';
    return '<div class="ss-pair-file">'+
      (importedPair?'<div class="ss-pair-original"><strong>'+T('Original quote values','القيم الأصلية للعرضين')+'</strong>'+pairContents(importedPair)+'</div>':'')+
      '<p>'+T('Use comparison inputs from the quote checker. Review the two offers here before applying them.',
        'استخدم مدخلات المقارنة من أداة مراجعة العروض. راجع العرضين هنا قبل تطبيقهما.')+'</p>'+
      '<div class="ss-tools"><button type="button" class="ss-action" id="ssd-pick-pair">'+T('Choose TSV file','اختر ملف TSV')+'</button>'+
      '<input type="file" accept=".tsv,text/tab-separated-values" id="ssd-pair-file" hidden aria-label="'+T('Comparison inputs','مدخلات المقارنة')+'">'+
      '<a href="'+verify+'">'+T('Check the source rows','راجع صفوف المصدر')+'</a></div>'+
      '<label for="ssd-pair-paste">'+T('Or paste all three rows from Excel, including the headings','أو الصق الصفوف الثلاثة من Excel بما فيها العناوين')+'</label>'+
      '<textarea id="ssd-pair-paste" dir="ltr" spellcheck="false" rows="3" autocomplete="off" autocapitalize="off" aria-describedby="ssd-pair-status"></textarea>'+
      '<button type="button" class="ss-action" id="ssd-read-pair">'+T('Preview pasted rows','عاين الصفوف الملصقة')+'</button>'+
      '<p class="ss-pair-notice" id="ssd-pair-status" role="status" aria-atomic="true"></p>'+
      '<div id="ssd-pair-preview" hidden><div id="ssd-pair-rows"></div>'+
      '<p>'+T('One shipment in SAR. Other costs start at zero. Check scope, taxes, terms, eligibility and any extra charges.',
        'شحنة واحدة بالريال. تبدأ التكاليف الأخرى من صفر. تحقّق من النطاق والأساس الضريبي والشروط والأهلية وأي رسوم إضافية.')+'</p>'+
      '<div class="ss-tools"><button id="ssd-apply-pair" type="button" class="ss-action">'+T('Apply both offers','طبّق العرضين')+'</button>'+
      '<button id="ssd-cancel-pair" type="button" class="ss-action ss-muted">'+T('Cancel','إلغاء')+'</button></div></div></div>';
  }
  function pairContents(pair){
    const origin=pair.basis==='EXAMPLE'?T('Fictional example','مثال افتراضي'):T('Entered figures','أرقام مدخلة');
    const amount=value=>'<bdi dir="ltr">'+esc((Number(value)/100).toLocaleString(locale(),{
      minimumFractionDigits:2,maximumFractionDigits:2}))+'</bdi>';
    const item=(label,value)=>'<div><dt>'+label+'</dt><dd>'+value+'</dd></div>';
    const title='<p>'+origin+' · '+count(Number(pair.rows[0][2]))+T(' units · SAR',' وحدة · ريال')+
      T(' · Required by day ',' · الوصول مطلوب بحلول اليوم ')+count(Number(pair.due))+'</p>';
    return title+'<div class="ss-file-grid">'+pair.rows.map((row,i)=>{
      const [ref,alias,,price,freight,total,,day]=row;
      return '<div class="ss-file-offer"><strong>'+offer(sides[i])+' · <bdi dir="ltr">'+esc(alias)+' / '+esc(ref)+'</bdi></strong><dl>'+
        item(T('Unit price','سعر الوحدة'),amount(price))+item(T('Freight','الشحن'),amount(freight))+
        item(T('Total','الإجمالي'),amount(total))+item(T('Arrival by day','الوصول بحلول اليوم'),count(Number(day)))+
        '</dl></div>';
    }).join('')+'</div>';
  }
  function initPair(replace){
    const file=$('pair-file'),choose=$('pick-pair'),status=$('pair-status');
    const panel=$('pair-preview'),rows=$('pair-rows');
    const paste=$('pair-paste');
    paste.value=pairDraft;
    let revision=0, pending=null, busy=false;
    const errors={
      format:T('Use the comparison headings and two complete rows, up to 2 KB. A review CSV has different columns.',
        'أدخل عناوين المقارنة وصفّين كاملين بحجم لا يتجاوز ٢ كيلوبايت. تختلف أعمدة ملف المراجعة CSV.'),
      due:T('Check the required arrival day.','راجع موعد الوصول المطلوب.'),
      distinct:T('Use separate references and different suppliers.','استخدم مرجعين مختلفين لمورّدين مختلفين.'),
      numbers:T('Complete the quantity, prices, freight and totals.','أكمل الكمية والأسعار والشحن والإجماليات.'),
      math:T('The total must equal unit price times quantity plus one freight charge. Check the original quote.',
         'يجب أن يساوي الإجمالي سعر الوحدة مضروبًا في الكمية مضافًا إليه الشحن مرة واحدة. راجع العرض الأصلي.'),
      arrival:T('Check for firm arrival by the required day in both rows.','تحقّق من الالتزام بالوصول ضمن المهلة في كلا الصفّين.'),
      quantity:T('Both quantities must match.','يجب أن تتطابق الكميتان.')
    };
    function clear(message=''){
      revision++;pending=null;busy=false;paste.removeAttribute('aria-invalid');
      file.value='';panel.hidden=true;rows.replaceChildren();status.textContent=message;
      status.removeAttribute('data-issue');
    }
    const invalidate=()=>{
      if(pending||busy)clear(T('Your comparison changed. Preview both rows again.',
                                'تغيّرت المقارنة. عاين الصفّين مرة أخرى.'));
    };
    for(const input of all('[data-field]')){
      input.addEventListener('input',invalidate);
      input.addEventListener('change',invalidate);
    }
    function problem(key){
      clear(errors[key]||errors.format);
      status.dataset.issue='true';
    }
    const preview=(text,before,pasted=false)=>{
      const pair=pairKit.read(text);
      if(pair.error){
        problem(pair.error);
        if(pasted){paste.setAttribute('aria-invalid','true');paste.focus();}
        return;
      }
      busy=false;
      if(!pasted)paste.value=pairDraft='';
      pending={pair,before,pasted,snapshot:paste.value};
      rows.innerHTML=pairContents(pair);panel.hidden=false;
      status.textContent=T('Review both rows. Your current figures have not changed.',
                           'راجع الصفّين. تبقى أرقامك الحالية كما هي حتى تطبّق العرضين.');
    };
    paste.oninput=()=>{pairDraft=paste.value;clear();};
    $('read-pair').onclick=()=>{
      clear();
      if(new TextEncoder().encode(paste.value).length>pairKit.limit){
        problem('format');paste.setAttribute('aria-invalid','true');paste.focus();return;
      }
      preview(paste.value,JSON.stringify(raw()),true);
    };
    choose.onclick=()=>{clear();file.click();};
    file.onchange=async()=>{
      const f=file.files?.[0];clear();
      if(!f)return;
      if(!f.size||f.size>pairKit.limit)return problem('format');
      const epoch=revision,before=JSON.stringify(raw());
      busy=true;
      status.textContent=T('Reading the file locally…','تجري قراءة الملف محليًا…');
      try{
        const data=await f.arrayBuffer();
        if(!file.isConnected||epoch!==revision)return;
        if(before!==JSON.stringify(raw()))return invalidate();
        preview(new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(data),before);
      }catch{
        if(file.isConnected&&epoch===revision)problem('format');
      }
    };
    $('cancel-pair').onclick=()=>{const editing=pending?.pasted;clear();(editing?paste:choose).focus();};
    $('apply-pair').onclick=()=>{
      if(!pending)return;
      if(pending.before!==JSON.stringify(raw())||pending.snapshot!==paste.value)return invalidate();
      const pair=pending.pair;
      replace(()=>{
        const d={private:true,same:false,Apass:'',Bpass:'',Acurrency:'SAR',Bcurrency:'SAR',
                 units:arabicDigits(pair.rows[0][2]),ships:arabicDigits(1),years:arabicDigits(1)};
        for(const [i,side] of sides.entries()){
          const [,alias,,price,freight]=pair.rows[i];
          d[side+'name']=alias;
          d[side+'price']=arabicDigits(QuoteCheck.moneyText(price));
          d[side+'freight']=arabicDigits(QuoteCheck.moneyText(freight));
        }
        importedPair=pair;pairDraft='';
        dirty=true;
        activeExample=pair.basis==='EXAMPLE'?'pair':'';
        render(d,['ssd-judgment']);
      });
    };
  }
