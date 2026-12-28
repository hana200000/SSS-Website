    // A blur can add or remove an inline error between pointerdown and click.
    // Keep the layout steady through the browser's click. Let the browser decide whether a
    // click happened, including cancellation, scrolling or releasing elsewhere.
    const actions=section.querySelector('.c13-actions');
    let held=null, deferred=false, settling=0;
    const run=()=>{
      clearTimeout(pending);
      if(settling){clearTimeout(settling);settling=0;held=null;}
      deferred=false;
      return update(section);
    };
    const refresh=()=>{
      if(held===null)run();
      else deferred=true;
    };
    function resume(){
      held=null;
      settling=0;
      if(deferred)run();
    }
    function release(event){
      if(event.pointerId!==undefined && event.pointerId!==held)return;
      window.removeEventListener('pointerup',release,true);
      window.removeEventListener('pointercancel',release,true);
      window.removeEventListener('blur',release);
      // On touch screens the input can lose focus AFTER pointerup, just
      // before click. A real activation runs immediately. A cancelled gesture
      // or release outside still needs to refresh the edits.
      if(event.type==='pointerup'){
        settling=setTimeout(resume,event.pointerType==='touch'?420:100);
      }else resume();
    }
    actions.addEventListener('pointerdown',event=>{
      if(!event.isPrimary || event.button!==0 || !event.target.closest('button:enabled'))return;
      clearTimeout(settling);
      settling=0;
      held=event.pointerId;
      window.addEventListener('pointerup',release,true);
      window.addEventListener('pointercancel',release,true);
      window.addEventListener('blur',release);
    });
    function restoreExample(){
      if(inputs.some(n=>n.value!==n.defaultValue) && !window.confirm(t(
        'Replace your inputs in this calculator with the example? Your other calculators will keep their figures.',
        'هل تريد استبدال مدخلات هذه الحاسبة بأرقام المثال؟ ستبقى بيانات الحاسبات الأخرى كما هي.'
      )))return;
      for(const input of inputs)input.value=input.defaultValue;
      run();
      inputs[0].focus();
    }
