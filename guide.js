(() => {
  'use strict';
  const guide = document.getElementById('guide');
  if (!guide) return;
  const ar = document.documentElement.lang === 'ar';
  const t = (en, arabic) => ar ? arabic : en;
  const get = id => guide.querySelector('#guide-' + id);
  const role = get('role'), task = get('task'), query = get('query');
  const result = get('result'), status = get('status'), help = get('help');
  const roles = [...role.options];
  const topics = new Map([...guide.querySelectorAll('template[data-key]')].map(node => [node.dataset.key, node]));
  const choices = item => item.dataset.topics.split(' ');
  const title = node => node.content.querySelector('h3').textContent;
  const stateKey = 'ss-sphere-guide-v1';
  const syncRole = fitChoice(role), syncTask = fitChoice(task);

  // Keep question text out of URLs, persistent storage and rendered output.
  // The vocabulary limits expansion of Arabic articles, prepositions and endings.
  const tokens = value => value.toLowerCase().normalize('NFKC')
    .replace(/[ً-ٟـ\u0670]/g, '').replace(/[إأآٱ]/g, 'ا').replace(/[ىی]/g,'ي').replace(/ک/g,'ك')
    .replace(/\b(?:[a-z]\.\s*){1,4}[a-z]\b\.?/g,s=>s.replace(/[.\s]/g,''))
    .replace(/ة/g,'ه').replace(/[٣۳]/g,'3').split(/[^a-z3ء-ي]+/u)
    .map(word => word.replace(/^(?:[وفبك]?ال|[وف]?لل)(?=[ء-ي]{3})/, ''))
    .filter(word => word.length > 1 || word === '3');
  const docs = [...topics].map(([key,node]) => ({
    key,
    terms:new Set(tokens(node.dataset.words)),
    phrases:node.dataset.phrases.split('|').filter(Boolean).map(p => ' '+tokens(p).join(' ')+' ')
  }));
  const counts = new Map();
  for (const doc of docs) for (const word of doc.terms) {
    counts.set(word, (counts.get(word) || 0) + 1);
  }
  function stem(word) {
    if (counts.has(word)) return word;
    if (/^[ء-ي]/.test(word)) {
      const root = word.replace(/^[وفبل](?=[ء-ي]{3})/, '');
      for (const value of [root,word]) {
        if (counts.has(value)) return value;
        for (const base of [value.replace(/(?:ها|هم|نا|ا|ي)$/,''),value.replace(/(?:ات|ون)$/,'')]) {
          if (base.length >= 3 && counts.has(base)) return base;
        }
      }
    } else if (word.endsWith('s') && counts.has(word.slice(0,-1))) return word.slice(0,-1);
    return word;
  }
  const weak = new Set(tokens('supplier suppliers impact performance size draft unit units cost price prices compare offer offers quotes delivery total purchasing start payment contract contracts invoice tender request team staff ai work check purchase order two terms award قارن مقارنة عرض عروض مورد موردين تكلفة شحن اسعار كمية فريق سعر تجاري محتوى دفع سداد فاتورة منافسة عقد طلب تحقق شراء عمل ترسية امداد توريد ادارة ابدأ شروط ذكاء اصطناعي'));
  const ambiguous = new Set(tokens('contract invoice payment tender supplier suppliers request price cost purchasing check award عقد فاتورة منافسة دفع سداد طلب شروط شراء عرض مورد موردين تكلفة ترسية'));
  const authority = new Set(tokens('approve approval authorize authorise approvals اعتماد موافقة اعتمد وافق تفويض'));
  function match(text, part = false) {
    const raw = tokens(text), normalized = raw.map(stem);
    if (!part) {
      const alternatives = text.split(/\s+(?:or|أو|او|أم|ام)\s+/i);
      if (alternatives.length > 1 && alternatives.length <= 4) {
        const ids = [...new Set(alternatives.map(value=>match(value,true).key).filter(Boolean))];
        if (ids.length > 1) return {options:ids};
      }
    }
    const terms = new Set(normalized.filter(word => counts.has(word)));
    const sentence = ' '+raw.join(' ')+' ', simple = ' '+normalized.join(' ')+' ';
    const ranking = docs.map(doc => {
      const phrase = doc.phrases.some(p => sentence.includes(p) || simple.includes(p));
      let score = phrase ? 5 : 0, strong = phrase, hits = 0;
      for (const word of terms) if (doc.terms.has(word)) {
        hits++;
        score += Math.log((docs.length+1) / counts.get(word)) * (weak.has(word) ? 0.35 : 1);
        strong ||= !ambiguous.has(word);
      }
      return {key:doc.key, score, strong, hits};
    }).filter(item => item.score > 0).sort((a,b) => b.score-a.score);
    const [a,b] = ranking;
    if (!part && raw.some(w => authority.has(w)) &&
        (!a || !a.strong || raw.some(w=>['approve','اعتمد','وافق','authorize','authorise'].includes(w)))) {
      return {options:ranking.slice(0,3).map(item=>item.key),boundary:true};
    }
    if (!a) return {options:[]};
    // Prefer to ask when only a broad term or two equally strong tasks are present.
    if ((a.strong || a.hits >= 2) && (!b || a.score-b.score > 0.45)) return {key:a.key};
    return {options:ranking.slice(0,3).map(item => item.key)};
  }
  function setTask(key) {
    task.replaceChildren(...choices(role.selectedOptions[0]).map(id => new Option(title(topics.get(id)), id)));
    if (topics.has(key)) {
      if (!choices(role.selectedOptions[0]).includes(key)) {
        const extra = document.createElement('optgroup');
        extra.label = t('Other search result', 'نتيجة بحث أخرى');
        extra.append(new Option(title(topics.get(key)), key));
        task.append(extra);
      }
      task.value = key;
    }
    syncRole();
    syncTask();
  }
  function display(answer = false) {
    const topic = topics.get(task.value);
    const label = answer ? t('Closest guide', 'أقرب دليل') : t('Your three steps', 'مسارك في ثلاث خطوات');
    result.replaceChildren(topic.content.cloneNode(true));
    status.textContent = label;
    if (!answer) status.textContent += ' · ' + role.selectedOptions[0].textContent;
    help.hidden = true;
    try { sessionStorage.setItem(stateKey, role.value + '/' + task.value); } catch {}
  }
  function resolve(key) {
    setTask(key);
    display(true);
    result.focus({preventScroll:true});
    result.parentElement.scrollIntoView({block:'start',behavior:'instant'});
  }
  function ask() {
    const {key,options,boundary} = match(query.value);
    if (key) return resolve(key);
    status.textContent = boundary ? t('This site cannot approve an award or make a payment.', 'لا يمكن اعتماد الترسية أو تنفيذ دفعة عبر هذا الموقع.')
      : options.length ? t('Which task do you mean?', 'أيّ مهمة تقصد؟')
      : t('Choose a task or try a more specific question.', 'اختر مهمة أو اطرح سؤالًا أكثر تحديدًا.');
    setTask();
    const prompt = new Option(t('Choose a task','اختر مهمة'), '', false, true);
    prompt.disabled = true;
    task.prepend(prompt);
    syncTask();
    try { sessionStorage.removeItem(stateKey); } catch {}
    result.replaceChildren();
    if (options.length) {
      for (const id of options) {
        const button = document.createElement('button');
        button.type = 'button';
        button.textContent = title(topics.get(id));
        button.addEventListener('click',()=>resolve(id));
        result.append(button);
      }
    } else {
      const hint = document.createElement('p');
      hint.textContent = boundary ? t('Choose a task to prepare for a review.', 'اختر مهمة للتحضير للمراجعة.')
        : t('Try “How do I compare delivery costs?” or “How many staff do we need?”', 'جرّب «كيف أقارن تكاليف التوصيل؟» أو «كم موظفًا نحتاج؟»');
      result.append(hint);
    }
    help.hidden = false;
    result.focus({preventScroll:true});
    result.parentElement.scrollIntoView({block:'start',behavior:'instant'});
  }
  role.addEventListener('change', () => { query.value=''; setTask(); display(); });
  task.addEventListener('change', () => { query.value=''; display(); });
  get('find').addEventListener('click', ask);
  query.addEventListener('keydown', e => {
    if (e.key === 'Enter' && !e.isComposing) { e.preventDefault(); ask(); }
  });
  window.addEventListener('pagehide', () => { query.value=''; });
  let selected;
  try {
    const [r,k] = (sessionStorage.getItem(stateKey) || '').split('/');
    if (roles.some(item => item.value === r) && topics.has(k)) { role.value = r; selected = k; }
  } catch {}
  setTask(selected);
  display();
  guide.querySelector('.guide-basic').hidden=true;
  guide.querySelector('.guide-grid').hidden=false;
})();
