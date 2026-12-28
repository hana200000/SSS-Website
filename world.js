(() => {
  'use strict';
  const lang = document.querySelector('.w-lang');
  if (lang) {
    const close = evt => { if (!lang.contains(evt.target)) lang.open = false; };
    document.addEventListener('click',close);
    document.addEventListener('focusin',close);
    lang.addEventListener('keydown',evt => {
      if (evt.key === 'Escape' && lang.open) {
        evt.preventDefault();
        lang.open = false;
        lang.querySelector('summary').focus();
      }
    });
  }
  const extra = document.querySelector('.w-extra');
  function reveal() {
    if (!extra) return;
    const id = location.hash.split('?')[0];
    if (id === '#academy' || id === '#explore' || id === '#answer') {
      extra.open = true;
      document.getElementById(id.substring(1))?.scrollIntoView({block:'start'});
    }
  }
  reveal();
  window.addEventListener('hashchange',reveal);
  const filter = document.getElementById('w-filter');
  if (filter) {
    const pane = filter.closest('.w-filter'), status = pane.querySelector('[role=status]');
    const groups = Array.from(document.querySelectorAll('.w-groups section'));
    const normal = v => v.normalize('NFKD').replace(/[\u064b-\u065f\u0640]/g,'').replace(/ى/g,'ي').toLowerCase().trim();
    const filterItems = () => {
      let total = 0;
      const words = normal(filter.value).split(/\s+/);
      groups.forEach(group => {
        const label = group.querySelector('h2').textContent;
        let count = 0;
        for (const item of group.querySelectorAll('li')) {
          const a = item.querySelector('a');
          const text=normal(label+' '+a.textContent+' '+a.pathname.replaceAll('-',' '));
          item.hidden = !words.every(w => text.includes(w));
          if (!item.hidden) count++;
        }
        const rest = group.querySelector('details');
        if (rest) {
          const active = !!filter.value.trim();
          if(active && !rest.hasAttribute('data-was-open')) rest.dataset.wasOpen = rest.open ? 'yes' : 'no';
          rest.hidden = !rest.querySelector('li:not([hidden])');
          if(active) rest.open = !rest.hidden;
          else if(rest.hasAttribute('data-was-open')){
            rest.open = rest.dataset.wasOpen === 'yes';
            delete rest.dataset.wasOpen;
          }
        }
        group.hidden = !count;
        total += count;
      });
      document.querySelector('.w-groups').classList.toggle('filtering', !!filter.value.trim());
      status.textContent = !filter.value ? '' : total ? status.dataset.count+' · '+total.toLocaleString(document.documentElement.lang) : status.dataset.zero;
    };
    pane.hidden = false;
    filter.addEventListener('input',filterItems);
    filter.addEventListener('keydown',e=>{if(e.key==='Escape'){filter.value='';filterItems();}});
    filterItems();
  }
})();

(() => {
  const detail = document.querySelector('.ds-advanced');
  if (!detail) return;
  function revealComparison() {
    const key=location.hash.slice(1);
    const target=key && document.getElementById(key);
    if(target && detail.contains(target)) {
      detail.open=true;
      target.scrollIntoView({block:'start'});
    }
  }
  revealComparison();
  window.addEventListener('hashchange',revealComparison);
})();
