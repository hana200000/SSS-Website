/* Optional enhancements for the illustrations and bookshelf load near their sections.
   The links, text and static versions are already in the HTML. */
(() => {
  const scenes = document.querySelectorAll('[data-sf-later]');
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => {
      for (const {target,isIntersecting} of entries) {
        if (!isIntersecting) continue;
        target.removeAttribute('data-sf-later');
        observer.unobserve(target);
      }
    }, {rootMargin:'380px 0px'});
    scenes.forEach(n=>observer.observe(n));
  } else scenes.forEach(n=>n.removeAttribute('data-sf-later'));
  const features = [
    ['#academy .wrap > figure', 'voyage'],
    ['[data-harbor-glass]', 'harbor-glass'],
    ['.bookcase10', 'stack']
  ];
  for (const [selector, file] of features) {
    const host = document.querySelector(selector);
    if (!host) continue;
    const add = () => {
      const script = document.createElement('script');
      script.src = '/assets/' + file + '.js';
      document.head.appendChild(script);
    };
    if (!('IntersectionObserver' in window)) { add(); continue; }
    const watch = new IntersectionObserver(entries => {
      if (!entries.some(entry => entry.isIntersecting)) return;
      watch.disconnect();
      add();
    }, {rootMargin: '480px 0px'});
    watch.observe(host);
  }
})();
