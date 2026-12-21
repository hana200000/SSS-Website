(() => {
  'use strict';
  const root = document.querySelector('.sp-practice');
  if (!root) return;
  const q = s => root.querySelector(s);
  const all = s => Array.from(root.querySelectorAll(s));
  const ar = document.documentElement.lang === 'ar';
  const t = (en, arabic) => ar ? arabic : en;
  const guides = all('.pr-guide');
  function choose(id) {
    if (!guides.some(g => g.id === id)) return;
    guides.forEach(g => {g.hidden = id !== g.id;});
    all('.pr-nav').forEach(a => {
      if (a.hash === '#' + id) a.setAttribute('aria-current', 'true');
      else a.removeAttribute('aria-current');
    });
  }
  function showGuide() {
    const id = location.hash.slice(1);
    if (!guides.some(g => g.id === id)) return;
    choose(id);
    const el = document.getElementById(id);
    el.focus({preventScroll:true});
    el.scrollIntoView({block:'start'});
  }
  choose(guides[0].id);
  showGuide();
  window.addEventListener('hashchange', showGuide);
  all('a[href^="#guide-"]').forEach(a => a.addEventListener('click', e => {
    if (!e.ctrlKey && !e.metaKey && !e.shiftKey && !e.altKey) choose(a.hash.slice(1));
  }));
  if (window.Sphere) {
    for (const card of guides) {
      const btn = card.querySelector('.pr-download');
      const copy = card.querySelector('.pr-copy');
      const save = card.querySelector('.pr-save');
      const sample = card.querySelector('.pr-sample');
      btn.hidden = copy.hidden = save.hidden = false;
      btn.onclick = () => {
        if (sample.tagName === 'TABLE') {
          const rows = Array.from(sample.rows, row => Array.from(row.cells, c => c.textContent));
          Sphere.csv(btn.dataset.fn, rows);
        } else {
          Sphere.download(btn.dataset.fn, '\ufeff' + sample.textContent, 'text/plain;charset=utf-8');
        }
      };
      copy.onclick = () => Sphere.copy(card.querySelector('.pr-prompt').textContent, copy);
      save.onclick = () => Sphere.save(card.id, card.querySelector('h3').textContent);
    }
  }
  const reason = q('.pr-reason');
  const status = q('.pr-status');
  q('.pr-test').hidden = false;
  reason.ontoggle = () => {q('.pr-quotes').classList.toggle('pr-highlight', reason.open);};
  q('#pr-check').onclick = () => {
    const correct = all('.pr-test input').every(el => el.checked === (el.value !== '1'));
    status.textContent = correct ? t('Exactly. Three terms change and the quantity stays the same.', 'صحيح. تغيّرت ثلاثة شروط وبقيت الكمية نفسها.') :
      t('Review the explanation below, then try again.','راجع التوضيح أدناه ثم جرّب مرة أخرى.');
    reason.open = true;
  };
  q('#pr-retry').onclick = () => {
    reason.open = false;
    status.textContent = '';
    all('.pr-test input').forEach(el => {el.checked = false;});
    q('.pr-test input').focus();
  };
  const feedback = [
    [t('Keep rival terms private','احمِ سرية العروض'),
     t('The proposed opening discloses a competitor’s terms and overlooks delivery. Ask B to price the required delivery date without sharing A’s price.',
       'يكشف هذا الخيار سعر المنافس ويتجاهل موعد التسليم. اطلب من ب تسعير الالتزام بموعد التسليم دون الإفصاح عن سعر أ.')],
    [t('A new price to verify','سعر جديد يحتاج إلى تحقق'),
     t('B offers a SAR 300 premium for one unloading slot. SAR 34,800 + 300 = 35,100, which is SAR 100 below A. Obtain the written terms, confirm the slot and apply the same approved evaluation rules. No award is implied.',
       'يعرض ب تخفيض علاوة التسليم إلى 300 ريال مقابل موعد تفريغ واحد. يصبح الإجمالي 35,100 ريال، أي أقل بمئة ريال من أ. اطلب الشروط مكتوبة وأكّد الموعد وطبّق قواعد التقييم المعتمدة نفسها قبل أي قرار بالترسية.')],
    [t('The date is outside your authority','تغيير المهلة خارج صلاحياتك'),
     t('Dispatch on day 12 misses the required arrival deadline. The apparent SAR 400 difference cannot justify waiving the requirement. Seek compliant terms or refer the issue for review.',
       'الإرسال في اليوم الثاني عشر يتجاوز مهلة الوصول. لا يبرر الفرق الظاهري البالغ 400 ريال تجاوز الشرط. اطلب شروطًا مطابقة أو ارفع المسألة للمراجعة.')],
    [t('Submit a comparable pair','ارفع العرضين للمقارنة'),
     t('B now quotes SAR 35,300, SAR 100 above A. Confirm both commitments in writing and document the negotiation record. Apply the approved criteria before any award.',
       'يبلغ عرض ب الآن 35,300 ريال، أي أعلى بمئة ريال من أ. ثبّت الالتزامين كتابة ووثّق محضر التفاوض وطبّق المعايير المعتمدة قبل الترسية.')]
  ];
  q('.pr-talk').hidden = false;
  const rounds = all('.pr-turn');
  const finish = q('.pr-finish');
  const start = q('.pr-clear');
  const actions = [];
  let report = '';
  const show = n => {
    rounds.forEach((el, i) => {el.hidden = i !== n;});
    finish.hidden = n !== 2;
    start.hidden = n === 0;
    (n === 2 ? finish : rounds[n].querySelector('h3')).focus();
  };
  rounds.forEach((round, n) => {
    round.querySelectorAll('button').forEach((btn,i) => {
      btn.onclick = () => {
        actions[n] = btn.textContent;
        if (n === 0 && i === 1) return show(1);
        const [title,reason] = feedback[n ? i+1 : 0];
        q('.pr-finish h3').textContent = title;
        q('.pr-finish p').textContent = reason;
        report = ['SS Sphere · '+t('Fictional negotiation','تفاوض افتراضي'), ...actions, title, reason].join('\n\n');
        show(2);
      };
    });
  });
  q('.pr-rewind').onclick = () => show(actions.length-1);
  start.onclick = () => {actions.length = 0; report = ''; show(0);};
  if (window.Sphere) {
    q('.pr-export').onclick = () => Sphere.download('ss-sphere-negotiation-'+t('en','ar')+'.txt', '\ufeff'+report,'text/plain;charset=utf-8');
  } else q('.pr-export').hidden = true;
})();
