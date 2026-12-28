  // Part of the decision tool, inserted by decision_upgrade.py.
  // Each field has its own messages, even when it violates two checks.
  function explain(id) {
    $('reason')?.remove();
    const el=$(id);
    const messages=(el.getAttribute('aria-describedby')||'').split(' ')
      .filter(Boolean).map(ref=>document.getElementById(ref).textContent);
    if(!messages.length)return;
    const note=document.createElement('small');
    note.id='ssd-reason';
    note.dataset.for=id;
    // The field already references the same text in the summary by ID.
    note.setAttribute('aria-hidden','true');
    note.textContent=messages.join(' ');
    const label=el.closest('label');
    (el.type==='checkbox'?label.querySelector('span'):label).append(note);
  }

  function jump(id) {
    const el=$(id);
    for(let section=el.closest('details');section;section=section.parentElement.closest('details')){
      section.open=true;
    }
    explain(id);
    el.focus({preventScroll:true});
    el.scrollIntoView({block:'center'});
  }

  function instructions(issues,hasErrors,show){
    const review=$('reason')?.dataset.for;
    all('[aria-invalid]').forEach(el=>{
      el.removeAttribute('aria-invalid');
      el.removeAttribute('aria-describedby');
    });
    const alert=$('alert');
    if(!show||!issues.length){
      alert.replaceChildren();
      $('reason')?.remove();
      return;
    }
    const heading=hasErrors?T('Check your inputs','راجع البيانات'):T('Before you recommend an offer','قبل التوصية بعرض');
    const links=issues.map(([id,message],index)=>{
      const el=$(id),ref='ssd-issue-'+index;
      el.setAttribute('aria-invalid','true');
      const prior=el.getAttribute('aria-describedby');
      el.setAttribute('aria-describedby',prior?prior+' '+ref:ref);
      return '<li><a id="'+ref+'" href="#ssd-'+id+'">'+esc(message)+'</a></li>';
    }).join('');
    const html='<strong>'+heading+'</strong><ul>'+links+'</ul><button type="button" class="ss-action" id="ssd-verify">'+
      T('Review missing checks','راجع المتطلبات')+'</button>';
    // Repeated keystrokes need not announce an unchanged list.
    if(alert.innerHTML!==html){
      alert.innerHTML=html;
      alert.querySelectorAll('a').forEach((link,i)=>{
        link.onclick=event=>{event.preventDefault();jump(issues[i][0])};
      });
      $('verify').onclick=()=>jump(issues[0][0]);
    }
    if(review)explain(review);
  }
