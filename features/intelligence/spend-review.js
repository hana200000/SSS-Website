// SS Sphere · local processing only. All inputs are treated as data.
(() => {
  'use strict';
  const root = document.getElementById('iq-tool');
  if (!root) return;
  const ar = document.documentElement.lang === 'ar';
  const t = (en,arabic) => ar ? arabic : en;
  const $ = name => root.querySelector('#iq-'+name);
  const maxBytes = 2 * 1024 * 1024;
  const labelOK = value => /^[\p{L}\p{N}][\p{L}\p{N}\p{M} &.,،()_/'"-]{0,79}$/u.test(value);
  const digits = value => value.replace(/[٠-٩۰-۹]/g,ch=>String(ch.charCodeAt(0)&15));
  const key = value => value.normalize('NFKC').toLowerCase().replace(/\p{M}|ـ/gu,'')
    .replace(/[آأإٱ]/g,'ا').replace(/ى/g,'ي').replace(/[^\p{L}\p{N}]+/gu,' ').trim();
  const group = (rows,fn) => {
    const map = new Map();
    rows.forEach(r => {
      const k = fn(r);
      if (k === '') return;
      if (!map.has(k)) map.set(k,[]);
      map.get(k).push(r);
    });
    return map;
  };
  const slug='spend-review';
  const title=t('Spend review','مراجعة الإنفاق');
  const formats=[
    'line_id,date,supplier_id,description,category,spend_sar',
    'order_id,requested,released,category,supplier,spend_sar,baseline_sar,contract,otif'
  ];
  const sample=[formats[0],...t([
    '001,2026-10-03,V01,Software licences,IT,12000',
    '002,2026-10-05,V01,Software licences,,12000',
    '003,2026-10-09,V02,Cloud hosting,,18000',
    '004,2026-10-14,V03,Office cleaning,FM,6000',
    '005,2026-10-18,V04,Office cleaning,,5000',
    '006,2026-10-21,V05,Equipment rental,,7000'
  ],[
    '001,2026-10-03,V01,تراخيص برامج,IT,١٢٠٠٠',
    '002,2026-10-05,V01,تراخيص برامج,,١٢٠٠٠',
    '003,2026-10-09,V02,استضافة سحابية,,١٨٠٠٠',
    '004,2026-10-14,V03,تنظيف مكاتب,FM,٦٠٠٠',
    '005,2026-10-18,V04,تنظيف مكاتب,,٥٠٠٠',
    '006,2026-10-21,V05,تأجير معدات,,٧٠٠٠'
  ])].join('\n');
  const notes=[
    t('Use one unique line ID per purchase and a consistent supplier ID. Include a short description and a valid date in YYYY-MM-DD format. Use positive SAR amounts excluding VAT, up to 99,999,999.99 per line. Use . or ٫ for decimals, no thousands separators. Separate credits before import.',
      'استخدم معرّفًا فريدًا لكل بند ومعرّفًا ثابتًا لكل مورّد. أدخل وصفًا مختصرًا وتاريخًا صحيحًا بصيغة YYYY-MM-DD. أدخل مبالغ موجبة بالريال قبل الضريبة بحد أقصى 99,999,999.99 للبند. استخدم النقطة أو ٫ للفاصل العشري دون فواصل الآلاف. افصل الإشعارات الدائنة قبل الاستيراد.'),
    t('Enter a category label or leave it blank for a tentative keyword match. Codes include IT for technology, FM for facilities, LOG for logistics and PRO for professional services. Other labels remain separate. Review suggestions before relying on the totals.',
      'أدخل الفئة أو اتركها خالية لاقتراح فئة من كلمات الوصف. الرموز هي IT للتقنية وFM للمرافق وLOG للخدمات اللوجستية وPRO للخدمات المهنية. تبقى التسميات الأخرى منفصلة. راجع الاقتراحات قبل الاعتماد على الإجماليات.'),
    t('Also accepts the dashboard CSV. Only order ID, release date, category, supplier label and spend are checked. The dashboard has no descriptions for matching repeated charges.',
      'يقبل أيضًا ملف لوحة الأداء. تقتصر المراجعة على معرّف الأمر وتاريخ الإصدار والفئة واسم المورّد والإنفاق. لا يتضمن ملف اللوحة أوصافًا لمطابقة المبالغ المتكررة.')
  ];
  const rules=[
    ['IT',t('Technology','التقنية'),['software','cloud','laptop','licence','licenses','برامج','البرامج','حاسوب','تقنية','التقنية','سحابية','برمجيات']],
    ['FM',t('Facilities','المرافق'),['cleaning','maintenance','facilities','janitorial','التنظيف','تنظيف','صيانة','الصيانة','نظافة','النظافة','المرافق']],
    ['LOG',t('Logistics','الخدمات اللوجستية'),['freight','shipping','transport','logistics','courier','شحن','الشحن','نقل','النقل','توصيل','الخدمات اللوجستية']],
    ['PRO',t('Professional services','الخدمات المهنية'),['consulting','consultancy','audit','training','professional services','استشارات','التدريب','تدريب','تدقيق','الخدمات المهنية']]
  ];
  const money=n=>(n/100).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});
  const total=rows=>rows.reduce((s,r)=>s+r.cost,0);
  const pct=(n,d)=>(100*n/d).toFixed(1)+'%';
  const classifiedName=code=>{
    if (!code) return t('Unclassified','غير مصنّف');
    const found=rules.find(([k])=>code===k);
    return found?code+' · '+found[1]:code;
  };
  function calculate(rows,header) {
    const seen=new Set();
    const dashboard=header===formats[1];
    const records=rows.map(({line,fields,bad})=>{
      const [id,date,supplier,desc,category,raw]=dashboard?
        [fields[0],fields[2],fields[4],'',fields[3],fields[5]]:fields;
      if (!labelOK(id) || seen.has(id)) bad(t('Use a unique line ID.','أدخل معرّفًا فريدًا للبند.'));
      seen.add(id);
      if (!labelOK(supplier)) bad(t('Check the supplier ID.','راجع معرّف المورّد.'));
      if (!dashboard && (!desc || desc.length>160 || !/[\p{L}\p{N}]/u.test(desc))) bad(t('Description required, up to 160 characters.','أدخل وصفًا بحد أقصى 160 محرفًا.'));
      if ((category || dashboard) && !labelOK(category)) bad(t('Check the category.','راجع الفئة.'));
      const day=digits(date);
      if (!/^[1-9]\d{3}-\d{2}-\d{2}$/.test(day) || !Number.isFinite(Date.parse(day)) ||
        new Date(day).toISOString().slice(0,10)!==day) bad(t('Check the date (YYYY-MM-DD).','راجع التاريخ (YYYY-MM-DD).'));
      const amount=digits(raw).replace('٫','.');
      if (!/^\d{1,8}(?:\.\d{1,2})?$/.test(amount)) bad(t('Use positive SAR amounts, up to two decimals.','أدخل مبلغًا موجبًا بالريال بمنزلتين عشريتين كحد أقصى.'));
      const [major,fraction='']=amount.split('.');
      const cost=100*Number(major)+Number(fraction.padEnd(2,'0'));
      if (!cost) bad(t('Zero spend is outside this review.','الإنفاق الصفري خارج نطاق هذه المراجعة.'));
      const terms=' '+key(desc)+' ';
      const matches=rules.filter(rule=>rule[2].some(w=>terms.includes(' '+key(w)+' ')));
      const code=category || (matches.length===1 ? matches[0][0] : '');
      return {line,id,date:day,day:Date.parse(day)/86400000,supplier,cost,code,desc:key(desc),source:category?
        t('Provided','مدخل'):code?t('Suggested','مقترح'):t('Review','للمراجعة'),suggested:!category&&!!code};
    });
    // Flag both members of any matching pair within 5 calendar days. Adjacent dates suffice.
    const repeated=new Set();
    if (!dashboard) {
      const pairs=group(records,r=>r.desc?JSON.stringify([r.supplier,r.cost,r.desc]):'');
      for (const set of pairs.values()) {
        set.sort((a,b)=>a.day-b.day);
        for (let i=1;i<set.length;i++) if (set[i].day-set[i-1].day<=5) {
          repeated.add(set[i-1].id);repeated.add(set[i].id);
        }
      }
    }
    const sum=total(records);
    const leaders=[...group(records,r=>r.supplier)].map(([id,r])=>[id,total(r),r.length]).sort((a,b)=>b[1]-a[1]);
    const categories=[...group(records,r=>JSON.stringify(r.code))].map(([,r])=>{
      const count=new Set(r.map(v=>v.supplier)).size;
      return {code:r[0].code,count,amount:total(r),pending:r.filter(v=>v.suggested).length};
    }).sort((a,b)=>b.amount-a.amount);
    const multiple=categories.filter(c=>c.code && c.count>1);
    const unclassified=total(records.filter(r=>!r.code));
    const dates=records.map(r=>r.date).sort();
    const summary=money(sum)+' '+t('SAR before VAT','ريال قبل الضريبة')+' · '+
      t('Lines','البنود')+' '+records.length+' · '+t('Suppliers','المورّدون')+' '+leaders.length+' · '+
      t('Largest supplier share','حصة أكبر مورّد')+' '+pct(leaders[0][1],sum);
    const more=[
      dates[0]+' – '+dates.at(-1)+' · '+t('Unclassified spend','الإنفاق غير المصنّف')+' '+money(unclassified)+' '+t('SAR','ريال')+' · '+
      t('Suggested lines','البنود المقترحة')+' '+records.filter(r=>r.suggested).length,
      dashboard?t('Dashboard format. Repeated charges were not checked. Supplier labels serve as IDs.','تنسيق لوحة الأداء. لم يُفحص تكرار المبالغ. استُخدمت أسماء المورّدين معرّفاتٍ لهم.'):
        t('Possible repeat lines','بنود يُحتمل تكرارها')+' '+repeated.size+' · '+
          t('Same supplier ID, amount and normalised description within five days. Every line remains in the total. Check the original order and receipt before any adjustment.',
          'تطابق معرّف المورّد والمبلغ والوصف بعد توحيد كتابته خلال خمسة أيام. بقيت كل البنود في المجموع. راجع الأمر والاستلام قبل أي تعديل.'),
      t('Categories with multiple suppliers','فئات بأكثر من مورّد')+' '+multiple.length+' · '+
        (multiple.length?t('Start with ','ابدأ بمراجعة ')+classifiedName(multiple[0].code)+t('. Compare specifications, capacity and continuity before combining volumes. No savings assumed.','، وقارن المواصفات والقدرات واستمرارية التوريد قبل تجميع الكميات. لم تُفترض أي وفورات.'):
        t('No pooling opportunity identified from category counts alone.','لم يظهر مجال لتجميع الكميات استنادًا إلى عدد المورّدين في الفئة.'))
    ];
    return {summary,hasRepeats:repeated.size>0,notes:more,tables:[
      {name:t('Category mix','توزيع الفئات'),heads:t(['Category','SAR','Share','Suppliers','Suggested lines'],['الفئة','ريال','الحصة','المورّدون','البنود المقترحة']),
       rows:categories.map(c=>[classifiedName(c.code),money(c.amount),pct(c.amount,sum),c.count,c.pending])},
      {name:t('Supplier concentration','تركّز الإنفاق لدى المورّدين'),heads:t(['Supplier','SAR','Share','Lines'],['المورّد','ريال','الحصة','البنود']),
       rows:leaders.map(([id,amount,n])=>[id,money(amount),pct(amount,sum),n])},
      {name:t('Line review · possible repeats first','مراجعة البنود بدءًا بالتكرار المحتمل'),heads:t(['ID','Date','Supplier','SAR','Category','Source','Repeat?'],['المعرّف','التاريخ','المورّد','ريال','الفئة','المصدر','تكرار؟']),
       rows:[...records].sort((a,b)=>Number(repeated.has(b.id))-Number(repeated.has(a.id))).map(r=>[r.id,r.date,r.supplier,money(r.cost),classifiedName(r.code),r.source,dashboard?t('Untested','لم يُفحص'):repeated.has(r.id)?t('Check','راجع'):'—'])}
    ]};
  }

  // Quoted commas and escaped double quotes are allowed. One physical line per record.
  function cells(line,count,bad) {
    const values=[];
    const malformed = () => bad(t('Use one line per record and check the CSV quotes and commas.','استخدم سطرًا لكل سجل وراجع علامات الاقتباس والفواصل.'));
    for (let i=0; i<=line.length;) {
      let value='';
      if (line[i]==='"') {
        i++;
        let closed=false;
        while (i<line.length) {
          if (line[i]==='"') {
            i++;
            if (line[i]!=='"') {closed=true; break;}
          }
          value+=line[i++];
        }
        if (!closed || (i<line.length && line[i]!==',')) malformed();
      } else {
        const next=line.indexOf(',',i);
        value=line.slice(i,next<0 ? line.length : next);
        i+=value.length;
        if (value.includes('"')) malformed();
      }
      if (/[\x00-\x1f\x7f-\x9f\u061c\u200b-\u200f\u2028-\u202e\u2060-\u206f\ufeff\ufffd]/u.test(value)) bad(t('Remove hidden control characters.','احذف محارف التحكم المخفية.'));
      values.push(value.trim());
      i++;
      if (values.length>count) malformed();
    }
    if (values.length!==count) malformed();
    return values;
  }
  const longMessage = t('Use a UTF-8 file up to 2 MiB.','استخدم ملفًا بترميز UTF-8 لا يتجاوز حجمه 2 ميبيبايت.');
  function parse(text) {
    if (text.length>maxBytes || new TextEncoder().encode(text).length>maxBytes) throw Error(longMessage);
    const lines=text.replace(/^\ufeff/,'').replace(/\r\n?/g,'\n').replace(/\n+$/,'').split('\n',5002);
    const header=lines.shift();
    if (!header || !lines.length || lines.length>5000) throw Error(t('Enter the header and 1 to 5,000 records.','أدخل سطر العناوين ومن 1 إلى 5000 سجل.'));
    if (!formats.includes(header)) throw Error(t('Copy the template header exactly, including the column order.','انسخ عناوين القالب كما هي وبالترتيب نفسه.'));
    const width=header.split(',').length;
    const rows=lines.map((line,i)=>{
      const bad=reason => { throw Error(t('Line ','السطر ')+(i+2)+' · '+reason); };
      if (line.length>1600) bad(t('Line too long.','السطر طويل جدًا.'));
      return {line:i+2,fields:cells(line,width,bad),bad};
    });
    return calculate(rows,header);
  }
  function add(target,tag,text,cls) {
    const node=document.createElement(tag);
    if (text!==null) node.textContent=text;
    if (cls) node.className=cls;
    target.append(node);
    return node;
  }
  function button(target,id,title,secondary=false) {
    const control=add(target,'button',title,secondary?'secondary':'');
    control.type='button';control.id='iq-'+id;
    return control;
  }
  function download(filename,body,csv=false) {
    const url=URL.createObjectURL(new Blob(['\ufeff',body],{type:(csv?'text/csv':'text/plain')+';charset=utf-8'}));
    const a=add(root,'a',null);
    a.download=filename;a.href=url;a.hidden=true;a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(url),30000);
  }
  const panel=add(root,'section',null,'iq-panel');
  add(panel,'h2',t('Start with a sample or your own CSV','ابدأ بمثال أو بملف CSV من جهازك'));
  add(panel,'p',t('Use one period and anonymised records only. This tool works in memory. Export before leaving or switching language. Downloads may contain your data.','استخدم سجلات من فترة واحدة بعد إخفاء الهوية. تُعالج البيانات في ذاكرة المتصفح. نزّل التقرير قبل المغادرة أو تغيير اللغة فقد تفقد النتائج. قد يتضمن التقرير بياناتك.'),'iq-note');
  const actions=add(panel,'div',null,'iq-actions');
  const example=button(actions,'example',t('Try an example','جرّب مثالًا'));
  const template=button(actions,'template',t('Blank CSV','تنزيل قالب فارغ'),true);
  const details=add(panel,'details',null);
  add(details,'summary',t('CSV format and review rules','تنسيق الملف وقواعد المراجعة'));
  const format=add(details,'p',formats[0]);
  format.dir='ltr';
  add(details,'p',t('UTF-8, up to 2 MiB and 5,000 records. Keep the header exactly as shown. Use English commas, double quotes around fields containing a comma and one line per record. Name and identifier fields start with a letter or digit, up to 80 characters. Surrounding spaces are trimmed.','ترميز UTF-8، بحد أقصى 2 ميبيبايت و5000 سجل. حافظ على عناوين القالب. استخدم الفاصلة الإنجليزية وضع الحقول التي تتضمن فاصلة بين علامتي اقتباس مزدوجتين. خصّص سطرًا لكل سجل. تبدأ الأسماء والمعرّفات بحرف أو رقم وبحد أقصى 80 محرفًا. تُحذف المسافات على طرفي الحقول.'));
  notes.forEach(note=>add(details,'p',note));
  add(panel,'label',t('Open a CSV file locally','افتح ملف CSV محليًا')).htmlFor='iq-file';
  const file=add(panel,'input',null);
  file.type='file';file.id='iq-file';file.accept='.csv,text/csv';
  add(panel,'label',t('Paste or edit CSV rows','الصق سطور الملف أو عدّلها')).htmlFor='iq-csv';
  const input=add(panel,'textarea',null);
  input.dir='ltr';input.id='iq-csv';input.rows=7;input.spellcheck=false;input.autocomplete='off';
  input.placeholder=formats[0];input.setAttribute('aria-describedby','iq-message');
  const controls=add(panel,'div',null,'iq-actions');
  const run=button(controls,'run',t('Run review','ابدأ المراجعة'));
  const clear=button(controls,'clear',t('Clear','مسح'),true);
  const save=button(controls,'save',t('Download report (.txt)','تنزيل التقرير (\u200e.txt)'),true);
  const message=add(panel,'p','');
  message.id='iq-message';message.setAttribute('role','status');
  const result=add(root,'section',null,'iq-results');
  result.id='iq-result';result.tabIndex=-1;
  let report='',demo=false,version=0;
  function resetView() {
    version++;
    report='';result.replaceChildren();result.hidden=true;save.disabled=true;
    message.className='';message.textContent='';input.removeAttribute('aria-invalid');
  }
  function error(text) {message.className='iq-error';message.textContent=text;}
  function review() {
    resetView();
    let data;
    try { data=parse(input.value); }
    catch(e) {input.setAttribute('aria-invalid','true');error(e.message);return;}
    const marker=demo?t('Fictional example, including any edits.','مثال افتراضي يشمل أي تعديلات.'):t('User-provided data.','بيانات أدخلها المستخدم.');
    const lines=['SS Sphere · '+title,marker,data.summary,...data.notes];
    add(result,'h2',title);
    add(result,'p',data.summary).id='iq-summary';
    for (const note of data.notes) add(result,'p',note);
    for (const section of data.tables) {
      const {name,heads,rows}=section;
      if (!rows.length) continue;
      lines.push('',name,heads.join(' | '));
      rows.forEach(row=>lines.push(row.join(' | ')));
      add(result,'h3',name);
      if (rows.length>50) add(result,'p',t('Showing 50 of ','يُعرض 50 من ')+rows.length+t('. Download the report for all rows.',' سجلًا. نزّل التقرير للاطلاع على جميع السجلات.'));
      const wrapper=add(result,'div',null,'iq-table');
      wrapper.tabIndex=0;wrapper.setAttribute('role','region');wrapper.setAttribute('aria-label',name);
      const table=add(wrapper,'table',null);table.setAttribute('aria-label',name);
      const tr=add(add(table,'thead',null),'tr',null);
      heads.forEach(label=>{add(tr,'th',label).scope='col';});
      const tbody=add(table,'tbody',null);
      for (const row of rows.slice(0,50)) {
        const line=add(tbody,'tr',null);
        row.forEach((v,i)=>{
          const cell=add(line,i?'td':'th',null);
          if (!i) cell.scope='row';
          add(cell,'bdi',String(v));
        });
      }
    }
    report=lines.join('\r\n')+'\r\n';
    if (data.hasRepeats) {
      ssStudioNext('audit/#payment',t('Investigate a possible duplicate','تحقّق من احتمال تكرار دفعة'),
        t('Check the order, receipt and payment records before treating matching lines as duplicate payments.',
          'راجع أمر الشراء والاستلام وسجلات الدفع قبل اعتبار البنود المتطابقة دفعات مكررة.'));
    } else {
      ssStudioNext('brief/',t('Plan a purchase','خطّط للشراء'),
        t('Choose a category to review and define the need, scope and market evidence.',
          'اختر فئة للمراجعة وحدّد الاحتياج والنطاق وأدلة السوق.'));
    }
    message.textContent=marker+' '+t('Review ready.','اكتملت المراجعة.');
    result.hidden=false;save.disabled=false;
    ssStudioShowReport(result);
  }
  function replaceOK() {
    return !input.value.trim() || (demo && input.value===sample) ||
      window.confirm(t('Replace the current rows and results?','هل تريد استبدال السجلات والنتائج الحالية؟'));
  }
  run.addEventListener('click',review);
  input.addEventListener('input',()=>{
    resetView();
    if (demo && !input.value.trim()) demo=false;
  });
  example.addEventListener('click',()=>{
    if (!replaceOK()) return;
    demo=true;input.value=sample;review();
  });
  clear.addEventListener('click',()=>{
    if (!replaceOK()) return;
    resetView();input.value='';file.value='';demo=false;input.focus();
  });
  template.addEventListener('click',()=>download('ss-sphere-'+slug+'-template.csv',formats[0]+'\r\n',true));
  save.addEventListener('click',()=>{
    if (report) download('ss-sphere-'+slug+(demo?'-example-':'-')+(ar?'ar':'en')+'.txt',report);
  });
  file.addEventListener('change',async()=>{
    const chosen=file.files[0];file.value='';
    if (!chosen || !replaceOK()) return;
    resetView();const ticket=version;
    if (!/\.csv$/i.test(chosen.name) || chosen.size>maxBytes) {
      error(t('Select a .csv file. ','اختر ملفًا بامتداد CSV. ')+longMessage);return;
    }
    let text;
    try {text=new TextDecoder('utf-8',{fatal:true}).decode(await chosen.arrayBuffer());}
    catch {if(ticket===version)error(t('Cannot read this file. ','تعذّرت قراءة الملف. ')+longMessage);return;}
    if(ticket!==version)return;
    demo=false;input.value=text;review();
  });
  resetView();
})();
