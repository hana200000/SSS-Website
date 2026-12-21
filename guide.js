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

  // Rank local guides by inverse document frequency. Keep question text out of
  // storage, history, URLs and the rest of the document.
  const words = value => new Set(value.toLowerCase().normalize('NFKC')
    .replace(/[ً-ٟـ]/g, '').replace(/[إأآٱ]/g, 'ا').replace(/ى/g,'ي')
    .replace(/ة/g,'ه').split(/[^a-zء-ي]+/u)
    .map(word => word.replace(/^وال(?=.{3})|^ال(?=.{3})/, ''))
    .filter(word => word.length > 1));
  const docs = [...topics].map(([key,node]) => ({key, terms:words(node.dataset.words)}));
  const weights = new Map();
  for (const doc of docs) for (const word of doc.terms) {
    weights.set(word, (weights.get(word) || 0) + 1);
  }
  function match(text) {
    const terms = [...words(text)].filter(word => weights.has(word));
    const ranking = docs.map(doc => {
      let score = 0;
      for (const term of terms) if (doc.terms.has(term)) score += Math.log((docs.length+1) / weights.get(term));
      return { key:doc.key, score };
    }).sort((a,b) => b.score-a.score);
    return ranking[0].score > ranking[1].score + 0.25 ? ranking[0].key : null;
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
  function ask() {
    const key = match(query.value);
    if (key) {
      setTask(key);
      display(true);
      result.focus();
    } else {
      status.textContent = t('Choose a task or try a more specific question.', 'اختر مهمة أو اطرح سؤالًا أكثر تحديدًا.');
      setTask();
      task.selectedIndex = -1;
      try { sessionStorage.removeItem(stateKey); } catch {}
      result.replaceChildren();
      const hint = document.createElement('p');
      hint.textContent = t('Try “How do I compare delivery costs?” or “How many staff do we need?”', 'جرّب «كيف أقارن تكاليف التوصيل؟» أو «كم موظفًا نحتاج؟»');
      result.append(hint);
      help.hidden = false;
      result.focus();
    }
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
