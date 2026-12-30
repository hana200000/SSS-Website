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
  const slug='supplier-check';
  const title=t('Supplier record review','مراجعة سجلات المورّدين');
  const formats=['supplier_id,name,country,registration_id,email'];
  const sample=[formats[0],...t([
    '001,Example Logistics,SA,R101,team1@example.invalid',
    '002,EXAMPLE LOGISTICS,SA,R101,team1@example.invalid',
    '003,Example Cleaning,BH,R101,team2@example.invalid',
    '004,Example Maintenance,SA,,contact',
    '005,Example Systems,AE,R600,team4@example.invalid',
    '006,Example Systems,AE,R602,team5@example.invalid'
  ],[
    '001,نموذج للنقل,SA,R101,team1@example.invalid',
    '002,نَموذج للنقل,SA,R101,team1@example.invalid',
    '003,نموذج للنظافة,BH,R101,team2@example.invalid',
    '004,نموذج للصيانة,SA,,contact',
    '005,نموذج للأنظمة,AE,R600,team4@example.invalid',
    '006,نموذج للانظمة,AE,R602,team5@example.invalid'
  ])].join('\n');
  const notes=[
    t('Use a stable alias for each ID, name and business mailbox. Use a two-letter country code. Keep leading zeros. Leave a missing name, country, registration ID or email blank for review. Never include banking, personal or confidential information.',
      'استخدم رموزًا بديلة ثابتة للمعرّفات والأسماء والبريد المهني. أدخل رمز الدولة بحرفين لاتينيين واحتفظ بالأصفار في بداية المعرّفات. اترك الحقول الناقصة خالية للمراجعة. تجنّب البيانات المصرفية والشخصية والسرية.'),
    t('IDs match exactly after trimming. Registration comparisons also require the same country code. Country codes and business email addresses are compared without regard to letter case. Basic email format checks cover common ASCII addresses only.',
      'تُطابق المعرّفات حرفيًا بعد حذف المسافات الطرفية. تشترط مطابقة أرقام التسجيل تطابق رمز الدولة كذلك. تُتجاهل حالة الأحرف في رموز الدول وعناوين البريد المهني. فحص البريد مبدئي ويقتصر على الصيغ الشائعة بالأحرف اللاتينية الأساسية.'),
    t('Names are compared after normalising letter case, spaces, punctuation, Arabic marks and selected spelling variants. The report includes supplier IDs and line numbers. It omits names, registration values and email addresses.',
      'تُقارن الأسماء بعد توحيد حالة الأحرف والمسافات وعلامات الترقيم وبعض أشكال الحروف العربية وإزالة التشكيل. يتضمن التقرير معرّفات المورّدين وأرقام السطور دون الأسماء أو أرقام التسجيل أو البريد الإلكتروني.')
  ];
  function emailOK(value) {
    const parts=value.split('@');
    if (parts.length!==2 || value.length>254) return false;
    const [local,host]=parts;
    return /^[A-Za-z0-9.!#$%&'*+/=?^_{}|~-]{1,64}$/.test(local) &&
      !local.includes('..') && !local.startsWith('.') && !local.endsWith('.') &&
      /^[a-z]{2,63}$/i.test(host.split('.').at(-1)) && host.includes('.') &&
      host.split('.').every(label=>/^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/i.test(label));
  }
  function calculate(rows) {
    const records=rows.map(({line,fields,bad})=>{
      const [id,name,country,reg,email]=fields;
      if (!labelOK(id)) bad(t('Enter a supplier ID starting with a letter or digit.','أدخل معرّف مورّد يبدأ بحرف أو رقم.'));
      if (name.length>160 || reg.length>80 || email.length>254 || country.length>80)
        bad(t('Limit name to 160, registration and country to 80 and email to 254 characters.',
          'الحد الأقصى للاسم 160 محرفًا ولرقم التسجيل والدولة 80 وللبريد 254.'));
      const problems=[];
      const normalName=key(name);
      if (!normalName) problems.push(t('Check name','راجع الاسم'));
      const code=/^[a-z]{2}$/i.test(country)?country.toUpperCase():'';
      if (!code) problems.push(t('Check country code','راجع رمز الدولة'));
      const registered=labelOK(reg);
      if (!registered) problems.push(t('Check registration ID','راجع رقم التسجيل'));
      const mailbox=emailOK(email)?email.toLowerCase():'';
      if (!mailbox) problems.push(t('Check email format','راجع صيغة البريد'));
      return {id,line,name:normalName,mailbox,company:code&&registered?JSON.stringify([code,reg]):'',problems,clusters:[]};
    });
    const groups=[];
    const reasons=[
      ['id',t('Repeated ID','معرّف متكرر'),t('Review source records and changes.','راجع السجلات الأصلية والتعديلات.')],
      ['company',t('Same registration and country','تطابق رقم التسجيل والدولة'),t('Confirm the legal entity and any branches.','تحقّق من الكيان القانوني وفروعه.')],
      ['name',t('Similar name','تشابه الاسم'),t('Compare legal names and supporting evidence.','قارن الأسماء القانونية والمستندات المؤيدة.')],
      ['mailbox',t('Shared email','بريد مشترك'),t('Confirm whether a common agent manages the mailbox.','تحقّق من وجود وكيل مشترك يدير البريد.')]
    ];
    for (const [field,label,action] of reasons) {
      for (const members of group(records,r=>r[field]).values()) {
        if (members.length<2) continue;
        const cluster='G'+String(groups.length+1).padStart(2,'0');
        members.forEach(r=>r.clusters.push(cluster));
        const sample=members.slice(0,6).map(r=>r.line).join(', ')+(members.length>6?' …':'');
        groups.push([cluster,label,members.length,sample,action]);
      }
    }
    const linked=records.filter(r=>r.clusters.length).length;
    const gaps=records.filter(r=>r.problems.length).length;
    const flagged=records.filter(r=>r.problems.length || r.clusters.length);
    const summary=flagged.length+' / '+records.length+t(' rows to review',' للمراجعة')+' · '+
      t('Match groups','مجموعات التطابق')+' '+groups.length+' · '+t('Rows with field issues','السجلات ذات الحقول التي تتطلب مراجعة')+' '+gaps;
    const notes=[
      t('Records in one or more groups','السجلات ضمن مجموعة واحدة أو أكثر')+' '+linked+
      ' · '+t('No flags in these checks','دون ملاحظات في هذه الفحوص')+' '+(records.length-flagged.length)+
      t('. Each row counts once in the review total.','، ويُحتسب كل سجل مرة واحدة في إجمالي المراجعة.'),
      t('A match is a review lead. Shared mailboxes, branches and similar names can be legitimate. Check original evidence before any merge, hold or change.',
        'التطابق مؤشر للمراجعة. قد يكون تشابه الأسماء أو وجود فروع أو بريد مشترك أمرًا طبيعيًا. تحقّق من الأدلة الأصلية قبل أي دمج أو إيقاف أو تعديل.'),
      t('Local format and duplicate checks only. No identity, registry, sanctions, tax, bank or eligibility verification.',
        'الفحص محلي للصيغ والتكرار فقط. لا يتحقق من الهوية أو السجل أو العقوبات أو الضرائب أو الحسابات البنكية أو الأهلية.')
    ];
    const ordered=[...flagged,...records.filter(r=>!r.problems.length&&!r.clusters.length)];
    return {summary,notes,tables:[
      {name:t('Possible matches','تطابقات محتملة'),heads:t(['Group','Signal','Count','First six lines','Next step'],['المجموعة','المؤشر','العدد','أول ستة سطور','الخطوة التالية']),rows:groups},
      {name:t('Record review · header is line 1','مراجعة السجلات · العناوين في السطر 1'),
      heads:t(['Line','Supplier ID','Groups','Field checks'],['السطر','معرّف المورّد','المجموعات','مراجعة الحقول']),
      rows:ordered.map(r=>[r.line,r.id,r.clusters.join(', ')||'—',r.problems.join(' · ')||'—'])}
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
    ssStudioNext('sourcing-studio/onboarding/',t('Review onboarding evidence','راجع مستندات تسجيل المورّد'),
      t('Resolve any matches against the original records, then check the evidence for one supplier.',
        'تحقّق من أي تطابق بالرجوع إلى السجلات الأصلية، ثم راجع مستندات مورّد واحد.'));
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
