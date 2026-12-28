(() => {
  'use strict';
  const el = id => document.getElementById('ls-' + id);
  const form = el('match'), list = el('list'), status = el('response'), input = el('query');
  const ar = document.documentElement.lang === 'ar';
  const words = text => new Set(text.toLowerCase().normalize('NFKD')
    .replace(/\p{M}/gu, '').replace(/ـ/g,'').replace(/ى/g,'ي').replace(/ة/g,'ه').split(/[^\p{L}\p{N}]+/u)
    .map(w => w.replace(/^(?:وال|بال|لل|ال)(?=[\u0621-\u064A]{3})/u,'')).filter(w => w.length>1));
  const all = [...list.children].map(node => ({node, tags: words(node.dataset.keys)}));
  const phrases = [
    ['rfq', /(?:طلب عرض سعر|طلب عروض اسعار|request for (?:a )?quot(?:e|ation))/u],
    ['rfp', /(?:طلب تقديم (?:عروض|مقترحات)|request for proposals?)/u],
    ['invoice', /(?:مطابقه ثلاثيه|three way match(?:ing)?)/u],
    ['extension', /(?:contract extension|مهله اشعار|تمديد عقد)/u]
  ];
  const heading = status.textContent;
  function show(query) {
    const keys = [...words(query)];
    const phrase = query.toLowerCase().normalize('NFKD').replace(/\p{M}|ـ/gu,'').replace(/ة/g,'ه').replace(/[^\p{L}\p{N}]+/gu,' ').trim();
    const intent = phrases.find(([,pattern])=>pattern.test(phrase))?.[0];
    const ranked = all.map(row => ({...row, score: (intent && row.tags.has(intent) ? 6 : 0) + keys.filter(x => row.tags.has(x)).length}))
      .filter(x => x.score).sort((a,b) => b.score-a.score);
    // A miss always leaves all choices visible. No query leaves the device.
    const active = query.trim().length>0;
    const rows = active && ranked.length ? ranked : all;
    list.replaceChildren(...rows.map(r => r.node));
    status.textContent = !active ? heading : !ranked.length ?
      (ar ? 'لم نجد تطابقًا. تصفّح كل الخطوات أدناه.' : 'No match. Browse all checks below.') :
      (ar ? 'عدد المراجعات المقترحة ' : 'Suggested checks · ') + rows.length;
  }
  form.addEventListener('submit',event=>{ event.preventDefault(); show(input.value); });
  form.addEventListener('reset',()=>show(''));
  input.addEventListener('input',()=>{if (!input.value.trim()) show('');});
  form.hidden = false;
})();
