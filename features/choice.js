/* The original select covers the entire field and still owns option semantics,
   label, focus and native picker. A non-interactive label can wrap beneath it. */
function fitChoice(select){
  const wrap=document.createElement('span'), current=document.createElement('span');
  wrap.className='fit-choice';
  current.setAttribute('aria-hidden','true');
  current.className='fit-label';
  function sync(){
    const label=select.selectedOptions[0]?.label||'';
    if(current.textContent!==label)current.textContent=label;
  }
  sync();
  select.replaceWith(wrap);
  wrap.append(select,current);
  select.addEventListener('input',sync);
  select.addEventListener('change',sync);
  return sync;
}
