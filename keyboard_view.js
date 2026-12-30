/* Keep keyboard selections in the reading area when a browser scrolls only
 * the first line of a card into view. Leave pointer and scripted moves alone. */
(() => {
  'use strict';
  let steering = false;
  const release = () => { steering = false; };
  document.addEventListener('keydown', event => {
    steering = event.key === 'Tab' ||
      (event.target.matches?.('input[type=radio]') && event.key.startsWith('Arrow'));
  }, true);
  document.addEventListener('keyup', release, true);
  document.addEventListener('pointerdown', release, true);
  window.addEventListener('blur', release);
  document.addEventListener('focusin', event => {
    const node = event.target;
    if (!steering || !node.closest('main,footer') || node.closest('dialog')) return;
    requestAnimationFrame(() => {
      // WebKit may move a checked radio with the arrow keys without matching
      // :focus-visible. The keydown check above already excludes pointer focus.
      if (node !== document.activeElement || !node.matches(':focus-visible, input[type=radio]')) return;
      const r = node.getBoundingClientRect();
      const header = document.querySelector('body > header');
      const top = Math.max(0, header?.getBoundingClientRect().bottom || 0) + 8;
      const bottom = document.documentElement.clientHeight - 8;
      if (bottom <= top || !r.height) return;
      // Fit the entire control, or show its opening line when zoomed beyond a screen.
      const dy = r.top < top || r.height > bottom - top
        ? r.top - top
        : Math.max(0, r.bottom - bottom);
      if (Math.abs(dy) > 0.5) window.scrollBy({top: dy, behavior: 'instant'});
    });
  });
})();
