  // Core results work as soon as the index arrives. Only archive searches
  // need the extra text, shared by both languages when their sources match.
  const wantsText=()=>Boolean(search.value.trim()) &&
    (!kind.value||kind.value==='insight'||kind.value==='document');
  let excerpts, reading=false, limited=false, attached=false;

  async function loadExcerpts(){
    if(!wantsText()||excerpts||reading||limited)return;
    reading=true;
    const stop=new AbortController(),timer=setTimeout(()=>stop.abort(),10000);
    try{
      const response=await fetch(t('@@EN@@','@@AR@@'),{
        mode:'same-origin',credentials:'same-origin',referrerPolicy:'no-referrer',
        redirect:'error',signal:stop.signal
      });
      if(!response.ok)throw new Error('Missing article summaries');
      const payload=await response.json();
      if(payload.version!==finder.revision||!Array.isArray(payload.text)||
         !payload.text.every(s=>typeof s==='string'))throw new Error('Archive mismatch');
      excerpts=payload.text;
    }catch{
      limited=true;
    }finally{
      clearTimeout(timer);
      reading=false;
    }
    // A late response must apply to the current filter, never an old query.
    if(rows&&wantsText())render();
  }

  function excerptStatus(){
    status.hidden=true;
    status.textContent='';
    if(!wantsText()||attached)return;
    if(excerpts){
      const articles=rows.filter(row=>row.archive);
      if(articles.length===excerpts.length){
        articles.forEach((row,i)=>{row.description=excerpts[i];});
        attached=true;
        excerpts=null;
        return;
      }
      excerpts=null;
      limited=true;
    }
    status.hidden=false;
    if(!limited){
      status.textContent=t('Also checking article summaries…','جارٍ البحث في ملخّصات المقالات أيضًا…');
      loadExcerpts();
      return;
    }
    status.textContent=t('Article summaries could not be searched. ',
                         'تعذّر البحث في ملخّصات المقالات. ');
    const retry=document.createElement('button');
    retry.type='button';
    retry.textContent=t('Retry with summaries','أعِد البحث في الملخّصات');
    retry.addEventListener('click',()=>{
      search.focus();limited=false;render();
    });
    status.append(retry);
  }
