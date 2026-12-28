/* Keep the active field and its correction together in short or magnified dialogs. */
function rowPanel(dialog,first,message){
  const area=message.parentNode;
  const after=message.nextSibling;
  let current=null,description=null;
  first.autofocus=true;
  function clear(){
    if(current){
      current.removeAttribute('aria-invalid');
      if(description===null)current.removeAttribute('aria-describedby');
      else current.setAttribute('aria-describedby',description);
      current=null;
    }
    message.textContent='';
    if(message.parentNode!==area)area.insertBefore(message,after);
  }
  function position(field,align){
    const d=dialog.getBoundingClientRect(),r=field.getBoundingClientRect();
    if(align||r.bottom>d.bottom-8||r.top<d.top+8){
      const room=Math.max(0,Math.min((dialog.clientHeight-r.height)/2,dialog.clientHeight*.24));
      dialog.scrollTop+=r.top-d.top-room;
    }
  }
  function reveal(field,align){
    field.focus({preventScroll:true});
    position(field,align);
  }
  function open(){
    clear();
    dialog.showModal();
    dialog.scrollTop=0;
    reveal(first,false);
  }
  function error(field,text){
    clear();
    if(field){
      current=field;
      description=field.getAttribute('aria-describedby');
      field.after(message);
      field.setAttribute('aria-invalid','true');
      field.setAttribute('aria-describedby',[message.id,description].filter(Boolean).join(' '));
    }
    message.textContent=text;
    reveal(field||message,true);
  }
  // Some native tab sequences reach browser chrome or stop at the last action.
  dialog.addEventListener('keydown',event=>{
    if(!dialog.open||event.key!=='Tab'||event.altKey||event.ctrlKey||event.metaKey||event.defaultPrevented)return;
    const items=[...dialog.querySelectorAll('input,select,button')].filter(e=>
      e.tabIndex>=0&&!e.disabled&&e.getClientRects().length&&getComputedStyle(e).visibility==='visible');
    if(!items.length)return;
    const start=items[0],end=items[items.length-1];
    if(event.target!==(event.shiftKey?start:end))return;
    event.preventDefault();
    reveal(event.shiftKey?end:start,false);
  });
  dialog.addEventListener('focusin',event=>{
    const field=event.target;
    if(field.matches('input:focus-visible,select:focus-visible,button:focus-visible'))position(field,false);
  });
  dialog.addEventListener('input',event=>{if(event.target===current||!current)clear();});
  // A close event can arrive after a fast reopen. Do not erase the new row.
  dialog.addEventListener('close',()=>{if(!dialog.open)clear();});
  return {open,error};
}
