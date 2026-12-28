// Keep decisions attached to the quoted terms on this page only. The
// built-in, visibly illustrative exercises support what-if calculations.
let priorTerms=null, pendingTerms=false, scoresNeedReview=false, reviewReason='';
function startReview(){
  priorTerms=null;
  pendingTerms=false;
  scoresNeedReview=false;
  reviewReason='';
}
function reconcileChecks(d,model,settledLabel){
  if(activeExample)return false;
  const valid=!model.errors.length;
  const prior=priorTerms;
  const active=d.same || d.Apass || d.Bpass;
  const terms={};
  let changed=false;
  if(!valid && !prior && active)pendingTerms=true;
  for(const i of sides){
    const old=prior?.[i];
    const label=d[i+'name'].normalize('NFKC').trim().replace(/\s+/g,' ');
    const price=read(d[i+'price'],'money');
    const key=valid?JSON.stringify([
      d[i+'currency'],read(d.units,'units'),read(d.ships,'ships'),read(d.years,'years'),
      ...fields().map(([k])=>read(d[i+k],'money'))
    ]):null;
    // Reject stale checks on replacement. Allow a correction of an invalid
    // character back to the same amount. An explicitly erased price starts over.
    const renamed=old?.name && old.name!==label && (valid || !label);
    const edited=old && ((valid && old.key!==key) || (!d[i+'price'].trim() && old.price!==null));
    if(renamed || edited || (valid && pendingTerms)){
      if(d.same || d[i+'pass']){
        $('same').checked=false;
        $(i+'pass').value='';
        if(reviewReason!=='identity')reviewReason='terms';
        changed=true;
      }
      // A technical rating can be reused after review. Eligibility alone
      // does not establish the quality or resilience of a replacement.
      if(grades().some(([k])=>d[i+k].trim())){
        scoresNeedReview=true;
        $('scoresChecked').checked=false;
        if(reviewReason!=='identity')reviewReason='terms';
        changed=true;
      }
      if(renamed && !d.private){
        $('private').checked=true;
        reviewReason='identity';
        changed=true;
      }
    }
    // An optional first label can be typed onto an anonymous offer. Record
    // it when the user leaves that field so each keystroke is not a new name.
    if(valid){
      const typing=!settledLabel && document.activeElement===$(i+'name');
      terms[i]={key,price,name:typing?'':label};
    }else if(old){
      if(!d[i+'price'].trim()){
        if(old.price===null && (d.same || d[i+'pass']))pendingTerms=true;
        old.price=null;
      }
      if(!label)old.name='';
    }
  }
  if(valid){
    priorTerms=terms;
    pendingTerms=false;
  }
  $('confirmScores').hidden=!scoresNeedReview;
  if(!changed && valid && d.same && d.Apass && d.Bpass &&
      (!d.weighted || !scoresNeedReview || d.scoresChecked))reviewReason='';
  else if(!changed && reviewReason==='identity' && !d.private)reviewReason='terms';
  const notice=reviewReason?(
    T('Offers changed. Recheck scope, eligibility and any scores.',
      'تغيّرت العروض. راجع النطاق والأهلية وأي درجات تقييم.')+
    (reviewReason==='identity'?T(' Supplier names are hidden again.',
      ' أُخفيت أسماء المورّدين من المذكرة مجددًا.'):'')
  ):'';
  if($('mode').textContent!==notice)$('mode').textContent=notice;
  return changed;
}
