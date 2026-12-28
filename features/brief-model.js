/* Decisions about tender thresholds and authority remain with the organization. */
const BriefModel=(()=>{
  const version='ss-sphere-intake-1';
  const choices={kind:['','goods','service','renew'],scope:['','defined','open'],supply:['','unknown','one','several']};
  const flags=['critical','access','recurring'];
  const fields=['kind','goal','test','days','scope','supply',...flags];
  const present=s=>/[^\s\p{Default_Ignorable_Code_Point}\p{M}\p{Cc}\u0640]/u.test(s);
  const clean=s=>s.replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f\u202a-\u202e\u2066-\u2069\ufffe\uffff]/gu,'')
      .replace(/[\ud800-\udfff]/gu,'\ufffd').replace(/\s+/gu,' ').trim();
  const parseDays=text=>{
    const v=text.trim().replace(/[٠-٩۰-۹]/g,ch=>String(ch.charCodeAt(0)&15)).replace(/٬/g,',');
    if(!v)return null;
    if(!/^(?:\d{1,4}|\d,\d{3})$/.test(v))return -1;
    const n=Number(v.replace(',',''));
    return n>3650?-1:n;
  };
  const review=draft=>{
    const missing=['kind','goal','test','scope','supply'].filter(k=>!present(draft[k]));
    const days=parseDays(draft.days);
    if(days===-1)missing.push('days');
    const checks=['need','money','method'];
    if(draft.kind==='renew')checks.push('expiry');
    if(draft.supply==='one')checks.push('sole');
    if(draft.critical)checks.push('backup');
    if(draft.access)checks.push('data');
    if(draft.recurring)checks.push('cost');
    let route='define';
    if(draft.kind==='renew')route='renewal';
    else if(draft.kind && draft.scope==='defined' && draft.supply){
      if(draft.supply==='unknown')route='market';
      else if(draft.supply==='one')route='source';
      else route=draft.kind==='goods'?'quote':'proposal';
    }
    return {missing,checks,route,days};
  };
  const serialize=d=>JSON.stringify({version,fields:Object.fromEntries(fields.map(key=>[key,d[key]]))},null,2);
  function restore(text) {
    const obj=JSON.parse(text.replace(/^\ufeff/,''));
    if(!obj||Object.keys(obj).length!==2||obj.version!==version)throw Error('format');
    const d=obj.fields;
    if(!d||typeof d!=='object'||Array.isArray(d)||Object.keys(d).length!==fields.length)throw Error('fields');
    for(const k of fields){
      if(!Object.hasOwn(d,k))throw Error('missing');
      if(flags.includes(k)){
        if(typeof d[k]!=='boolean')throw Error('condition');
      }else if(typeof d[k]!=='string'||d[k].length>(k==='days'?8:180))throw Error('length');
      else if(choices[k]&&!choices[k].includes(d[k]))throw Error('choice');
      else if(/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f\u202a-\u202e\u2066-\u2069\ufffe\uffff\ud800-\udfff]/u.test(d[k]))throw Error('characters');
    }
    if(parseDays(d.days)===-1)throw Error('days');
    return d;
  }
  return Object.freeze({fields,flags,choices,clean,present,review,parseDays,serialize,restore});
})();
if(typeof module==='object'&&module.exports)module.exports=BriefModel;
