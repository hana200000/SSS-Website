    // While the full no-script list collapses, a browser can remember the
    // old offset of a later worked example. Resolve against the visible panel.
    let pendingFrame=0, touched=false;
    function cancelJump(){
      if(pendingFrame)cancelAnimationFrame(pendingFrame);
      pendingFrame=0;
    }
    function manual(){
      touched=true;
      cancelJump();
    }
    for(const event of ['pointerdown','wheel','keydown','touchstart']){
      window.addEventListener(event,manual,{capture:true,passive:true});
    }
    function alignCase(){
      cancelJump();
      const selected=panels.find(el=>el.id===hash());
      if(!selected||selected.hidden)return;
      pendingFrame=requestAnimationFrame(()=>{
        pendingFrame=0;
        if(!selected.hidden && hash()===selected.id){
          selected.scrollIntoView({block:'start',behavior:'instant'});
        }
      });
    }
    window.addEventListener('load',()=>{if(!touched)alignCase();},{once:true});
