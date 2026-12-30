(() => {
  'use strict';
  const el = id => document.getElementById('ls-' + id);
  const form = el('match'), list = el('list'), status = el('response'), input = el('query');
  const ar = document.documentElement.lang === 'ar';
  let filters = [...el('browse').querySelectorAll('[data-topic]')];
  const clean = text => text.toLowerCase().normalize('NFKD')
    .replace(/\p{M}|ـ/gu,'').replace(/ى/g,'ي').replace(/ة/g,'ه')
    .replace(/[^\p{L}\p{N}]+/gu,' ').trim();
  const words = text => new Set(clean(text).split(' ')
    .map(w=>w.replace(/^(?:وال|بال|لل|ال)(?=[\u0621-\u064A]{3})/u,'')).filter(w=>w.length>1));
  const generic = words('the for this that with and or buy we to do what will is need my how should best procurement purchasing management المشتريات الشراء مشتريات ما كيف من هل مع على الى في عن اريد نحتاج أفضل إدارة عند');
  const groups={
    plan:'procurement-journey templates#policy templates brief procurement-principles calculators#make-buy toolkit/kraljic-matrix',
    source:'gcc decision sourcing-studio/rfp sourcing-studio/negotiation playbooks#play-rfq toolkit/batna-zopa-negotiation',
    supply:'fieldnotes/supplier-risk sourcing-studio/supplier-check sourcing-studio/onboarding toolkit/abc-xyz-analysis toolkit/supplier-concentration toolkit/supplier-scorecard procurement-decisions#shipment procurement-decisions#liquidity',
    contract:'fieldnotes/renewal invoice sourcing-studio/renewals templates#record-contract templates#record-service',
    performance:'fieldnotes/savings dashboard procurement-index sourcing-studio/spend-review toolkit/price-adjustment procurement-maturity procurement-decisions dashboard#local dashboard#people calculators#tco',
    tech:'ai procurement-agent templates#record-cyber procurement-decisions#permissions compare-software/ai-procurement-tools compare-software/procurement-erp-systems'
  };
  const topics=new Map(Object.entries(groups).flatMap(([key,urls])=>urls.split(' ').map(url=>[url,key])));
  const all=[...list.children].map(node=>{
    const a=node.querySelector('a');
    const path=a.pathname.replace(/^\/(?:ar\/)?/,'').replace(/\/$/,'')+a.hash;
    return {node,path,topic:topics.get(path),tags:words(node.dataset.keys)};
  });
  // Prioritise specific phrases over shared words such as "contract" or "matrix".
  // Rules match only dictionary terms and pre-existing local links. No query
  // is rendered as markup, added to a URL, sent to a server or saved.
  const rules=[
    ['procurement-decisions#permissions',/(?:\bagents?\b|وكيل|وكلاء)/u,/(?:limits?|permissions?|authorit|guardrails?|allow|deny|reject|stop|block|صلاحيات|مسموح|ممنوع|منع|حدود|ايقاف|يتوقف)/u],
    ['templates#record-cyber',/(?:\bcyber|data (?:leak|breach|loss|access|protection|privacy|sharing)|access review|\bdlp\b|سيبران|تسر[بي]|تسريب|تسرب|خصوصي|حمايه البيانات|امن المعلومات|وصول.*بيانات|مشاركه البيانات)/u],
    ['templates#record-service',/(?:\bslas?\b|service response|مهله الاستجابه|service levels?|response time|مستوي (?:ال)?خدمه|زمن الاستجابه|اتفاقيه خدمات)/u],
    ['dashboard#local',/(?:local content|\biktva\b|محتوي (?:ال)?محلي|اكتفاء)/u],
    ['dashboard#people',/(?:manpower|workforce|headcount|workload|team capacity|قوي (?:ال)?عامله|قوه (?:ال)?عامله|موارد بشريه|عبء العمل|طاقه الفريق)/u],
    ['calculators#tco',/(?:\btco\b|cost of ownership|whole life cost|life cycle cost|total ownership|تكلفه.*(?:ملكيه|تملك|الحياه)|كلفه التملك)/u],
    ['procurement-decisions#liquidity',/(?:liquidity|solvency|cash flow|working capital|سيوله|ملاءه|تدفق نقدي|تمويل التعبئه)/u],
    ['compare-software/ai-procurement-tools',/(?:\bai\b|artificial intelligence|claude|chatgpt|ذكاء اصطناعي|كلود)/u,/(?:compare|best|tools?|versus|software|\bvs\b|ادوات|تطبيقات|مقارنه|افضل|مقابل)/u],
    ['procurement-agent',/(?:\bagents?\b|agentic|chatbot|وكيل|وكلاء|اتمته|\bautomat(?:e|ion|ing)\b)/u],
    ['templates#record-cyber',/(?:access|وصول|يطلع|يستخدم)/u,/(?:data|personal|credentials|customer records|بيانات|شخصيه|ملفات العملاء)/u],
    ['fieldnotes/supplier-risk',/(?:warehouse|factory|port|facility|disrupt|مستودع|مخزن|مصنع|ميناء|منشاه)/u,/(?:same|common|share|both|supplier|واحد|مشترك|نفس|كلا|مورد)/u],
    ['fieldnotes/supplier-risk',/(?:supplier|vendor|مورد)/u,/(?:continuity|risks?|backup|fallback|استمراري|مخاطر|بديل)/u],
    ['toolkit/batna-zopa-negotiation',/(?:batna|zopa|bargaining zone|walk away|خط الانسحاب|حد الانسحاب|منطقه الاتفاق)/u],
    ['calculators#tco',/(?:purchase|asset|costs?|lifecycle|شراء|اصل|تكلفه)/u,/(?:operating|life of|upkeep|disposal|تشغيل|عمر|تخلص|صيانه سنويه)/u],
    ['sourcing-studio/onboarding',/(?:\bonboard(?:ing)?\b|register|registration|تسجيل|اضافه|انشاء)/u,/(?:supplier|vendor|مورد|متعاقد)/u],
    ['sourcing-studio/spend-review',/(?:spend|expenditure|انفاق|مصروفات)/u,/(?:categor|classif|breakdown|حسب|فئات|فئه الشراء|تصنيف|بنود)/u],
    ['calculators#make-buy',/(?:make|outsource|نصنع|تصنيع|انتاج)/u,/(?:buy|in house|insource|نشتري|شراء|خارج|تعهيد)/u],
    ['procurement-journey',/(?:responsib|accountab|stakeholders?|owner|مسوولي|مسوول|ادوار|مسووليه)/u,/(?:step|stage|sourc|process|approv|procurement|خطو|مرحل|اجراء|اعتماد|مشتريات)/u],
    ['ai',/(?:prompt|summari[zs]|تلخيص|لخص|صياغه امر|برومبت)/u],
    ['dashboard',/(?:dashboard|kpis|لوحه اداء|موشرات الاداء|لوحه موشرات)/u],
    ['procurement-decisions#shipment',/(?:missing (?:carton|shipment|cargo)|shipment|شحنه|طرود|فقد الشحن)/u],
    ['templates#record-contract',/(?:obligations?|redlin|contract (?:governance|draft|management|reconcil)|contractual terms|التزامات|اداره العقود|صياغه عقد|بنود العقد|حوكمه العقود)/u],
    ['sourcing-studio/renewals',/(?:extensions?|notice period|renewal calendar|renewal dates?|notice deadline|مهله اشعار|تقويم التجديد|تمديد (?:ال)?عقد|مواعيد التجديد)/u],
    ['fieldnotes/renewal',/(?:\brenew(?:al|ing|ed)?\b|تجديد|نجدد|جدد العقد|اجدد)/u],
    ['invoice',/(?:مطابقه ثلاثيه|three way match|duplicate invoice|invoice payment|سداد فاتور|دفع فاتور)/u],
    ['playbooks#play-rfq',/(?:\brfq\b|طلب عرض سعر|طلب عروض اسعار|request for (?:a )?quot(?:e|ation))/u],
    ['sourcing-studio/rfp',/(?:\brfp\b|طلب تقديم (?:ال)?(?:عروض|مقترحات)|request for proposals?)/u],
    ['decision',/(?:طلب عروض|العرضين|مقارنه (?:ال)?عروض|compare (?:offers|bids)|bid (?:comparison|evaluation))/u],
    ['procurement-maturity',/(?:\bmatur(?:e|ity)\b|self assessment|نضج|تقييم ذاتي)/u],
    ['procurement-journey',/(?:\braci\b|journey|end to end|source to pay|procure to pay|procurement (?:process|cycle|workflow)|رحله|مصفوفه (?:ال)?مسووليات|ادوار ومسؤوليات|دوره المشتريات|مراحل الشراء|اجراءات المشتريات)/u],
    ['compare-software/procurement-erp-systems',/(?:\berp\b|\bsap\b|\boracle\b|procurement (?:systems?|software)|انظمه المشتريات|تخطيط موارد الموسسه|نظام (?:ال)?مشتريات)/u],
    ['templates#policy',/(?:\bpolic(?:y|ies)\b|governance|delegation|authority matrix|سياسه|سياسات|حوكمه|لائحه|تفويض|مصفوفه الصلاحيات)/u],
    ['procurement-principles',/(?:principles|fundamentals|مبادي|اساسيات)/u],
    ['toolkit/abc-xyz-analysis',/(?:\babc\b|\bxyz\b|inventory (?:management|analysis)|تحليل (?:ال)?مخزون|تصنيف (?:ال)?مخزون)/u],
    ['toolkit/supplier-scorecard',/(?:scorecard|supplier performance|تقييم اداء المورد|اداء الموردين)/u],
    ['toolkit/supplier-concentration',/(?:concentration|common ownership|single source|تركيز الموردين|تركز الموردين|مصدر واحد)/u],
    ['toolkit/kraljic-matrix',/(?:kraljic|كرالجيك|كراليج|كرالجك)/u],
    ['sourcing-studio/spend-review',/(?:spend analysis|spend review|تحليل (?:ال)?انفاق|مراجعه الانفاق)/u],
    ['procurement-decisions',/(?:decision tests?|stress test|exchange rate|currency risk|اختبار القرار|اختبارات القرار|مخاطر الصرف|سعر الصرف|اسعار الصرف)/u],
    ['templates',/(?:\btemplates?\b|\bforms?\b|نماذج|نموذج|قوالب)/u],
    ['brief',/(?:procurement plan|annual plan|purchase plan|planning|sourcing brief|scope of work|خطه (?:ال)?مشتريات|تخطيط المشتريات|نطاق العمل)/u]
  ];
  const heading=status.textContent;
  function show(query,group='',jump=false){
    const keys=[...words(query)].filter(k=>!generic.has(k));
    const phrase=clean(query);
    const intent=rules.find(([,one,two])=>one.test(phrase)&&(!two||two.test(phrase)))?.[0];
    const ranked=all.map(row=>({...row,score:(intent===row.path?1000:0)+keys.filter(x=>row.tags.has(x)).length}))
      .filter(x=>x.score).sort((a,b)=>b.score-a.score);
    const active=query.trim().length>0;
    const rows=group?all.filter(r=>r.topic===group):active&&ranked.length?ranked:all;
    list.replaceChildren(...rows.map(r=>r.node));
    // After a search or topic selection the links are the next task actions.
    // Leave a long, unfiltered directory at the browser's default setting.
    for(const a of list.querySelectorAll('a.ls-link')){
      if(group||active&&ranked.length)a.tabIndex=0;
      else a.removeAttribute('tabindex');
    }
    for(const b of filters)b.setAttribute('aria-pressed',String(b.dataset.topic===group));
    const label=filters.find(b=>b.dataset.topic===group)?.textContent;
    el('revise').hidden=!active&&!group;
    status.textContent=group?label+' · '+rows.length:!active?heading:!ranked.length?
      (ar?'لم نجد تطابقًا. تصفّح كل الخيارات أدناه.':'No match. Browse all checks below.'):
      (ar?'عدد المراجعات المقترحة '+rows.length:'Suggested checks · '+rows.length);
    if(jump){
      status.focus({preventScroll:true});
      const r=status.getBoundingClientRect();
      if(r.top<88||r.bottom>innerHeight*.54)status.scrollIntoView({block:'start',behavior:'instant'});
    }
  }
  // The six ordinary links reach useful destinations while scripts are
  // blocked or loading. Replace them only after the local matcher is ready.
  for(const link of filters){
    const button=document.createElement('button');
    button.type='button';
    button.dataset.topic=link.dataset.topic;
    button.setAttribute('aria-pressed','false');
    button.setAttribute('aria-controls','ls-list');
    button.append(...link.childNodes);
    link.replaceWith(button);
    button.addEventListener('click',()=>{input.value='';show('',button.dataset.topic,true)});
  }
  filters=[...el('browse').querySelectorAll('button[data-topic]')];
  el('revise').addEventListener('click',()=>{input.focus({preventScroll:true});input.select();form.scrollIntoView({block:'center',behavior:'instant'})});
  form.addEventListener('submit',event=>{event.preventDefault();show(input.value,'',true)});
  form.addEventListener('reset',()=>{show('');input.focus()});
  input.addEventListener('input',()=>{if(!input.value.trim())show('')});
  form.hidden=false;
})();
