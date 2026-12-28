/* Native single-selects do not wrap at large text sizes. Keep the real picker,
   name, focus, disabled state, input events and form ownership. The visible
   caption follows :checked even after a programmatic change or form reset. */
(() => {
  'use strict';
  if (!window.ResizeObserver || !CSS.supports('selector(select:has(option:checked))')) return;
  const probe = document.createElement('i');
  probe.className = 'zoom-choice-measure';
  probe.setAttribute('aria-hidden','true');
  let enlarged = false;
  const excluded = '.fit-choice,.zoom-choice';
  function update(select) {
    if (!select.closest('main') || select.closest('.fit-choice') || select.multiple || select.size>1) return;
    let box = select.closest('.zoom-choice');
    const options = Array.from(select.options);
    const usable = options.length>0 && options.length<=24;
    if (!usable) {
      if (box) box.classList.remove('zoom-ready');
      return;
    }
    if (!box) {
      const focused = document.activeElement===select;
      box = document.createElement('span');
      box.className='zoom-choice';
      const label = document.createElement('span');
      label.setAttribute('aria-hidden','true');
      label.className='zoom-label';
      select.before(box);
      box.append(select,label);
      if (focused) select.focus({preventScroll:true});
    }
    const copy=box.lastElementChild;
    options.forEach((option,i)=>{
      option.setAttribute('data-zoom',String(i+1));
      copy.setAttribute('data-label-'+(i+1),option.label);
    });
    box.classList.add('zoom-ready');
  }
  function find(root) {
    if (root.nodeType!==1 || root.closest(excluded)) return;
    if (root.nodeName==='SELECT') update(root);
    else if (root.childElementCount) root.querySelectorAll('select').forEach(update);
  }
  const changes = new MutationObserver(records=>{
    const pending = new Set();
    for(const mutation of records) {
      const target=mutation.target;
      if (target.nodeType===1 && target.matches('option,optgroup,select')) {
        const control=target.closest('select');
        if (control)pending.add(control);
      } else if (mutation.type==='childList') {
        for (const item of mutation.addedNodes)if(item.nodeType===1) find(item);
      } else if(target.parentNode?.nodeName==='OPTION') {
        const control=target.parentNode.closest('select');
        if(control)pending.add(control);
      }
    }
    pending.forEach(update);
  });
  function refresh() {
    const wide = parseFloat(getComputedStyle(document.documentElement).fontSize)>16.25;
    if (wide===enlarged)return;
    enlarged=wide;
    changes.disconnect();
    document.documentElement.classList.toggle('zoom-choices',wide);
    if (!wide)return;
    document.querySelectorAll('main select').forEach(update);
    changes.observe(document.documentElement,{subtree:true,childList:true,characterData:true,
      attributes:true,attributeFilter:['label']});
  }
  // This measurement survives the site's in-place language switches.
  document.body.append(probe);
  new MutationObserver(()=>{
    if (document.body && !probe.isConnected) document.body.append(probe);
  }).observe(document.documentElement,{childList:true});
  new ResizeObserver(refresh).observe(probe);
  refresh();
})();
