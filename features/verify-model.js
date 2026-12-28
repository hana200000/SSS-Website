/* Compare two independently entered tables. No NLP, network, persistence or supplier ranking. */
const QuoteCheck=(()=>{
  'use strict';
  const keys=Object.freeze(['REF','SUPPLIER','QTY','UNIT_SAR','FREIGHT_SAR','TOTAL_SAR','TERM','DAY']);
  const terms=Object.freeze(['ARRIVE_BY','SHIP_BY','MAY_SHIP','MAY_ARRIVE','?']);
  const maxRows=50;
  const priceLimit=10000000000000n;
  const decimal=s=>s.replace(/[٠-٩۰-۹]/g,c=>String(c.charCodeAt(0)&15)).replace(/٬/g,',').replace(/٫/g,'.');
  const invalid=/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f-\u009f\u061c\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]/u;
  function number(raw,money,limit){
    if(raw.length>28)return null;
    const m=/^(\d+|[1-9]\d{0,2}(?:,\d{3})+)(?:\.(\d{1,2}))?$/.exec(decimal(raw));
    if(!m||(!money&&m[2]))return null;
    let value=BigInt(m[1].replace(/,/g,''));
    if(money)value=value*100n+BigInt((m[2]||'').padEnd(2,'0'));
    return value>limit||(!money&&value===0n)?null:value;
  }
  const moneyText=n=>String(n/100n)+'.'+String(n%100n).padStart(2,'0');
  const asText=(value,index)=>typeof value==='bigint'&&(index>=3&&index<=5)?moneyText(value):String(value);
  function parseRow(parts){
    if(parts.length!==keys.length)return {code:'columns'};
    const values=[];
    for(let i=0;i<parts.length;i++){
      const raw=parts[i].trim();
      let value=null;
      if(invalid.test(parts[i]))return {code:'invalid',index:i};
      if(i<2){
        if(/^[A-Z][A-Z0-9_-]{0,19}$/.test(raw))value=raw;
      }else if(raw==='?'||raw==='؟')value='?';
      else if(i===6)value=terms.includes(raw)?raw:null;
      else value=number(raw,i>=3&&i<=5,i===2?1000000n:i===7?3650n:priceLimit);
      if(value===null)return {code:'invalid',index:i};
      values.push(value);
    }
    if(values[6]==='?'&&values[7]!=='?')return {code:'dayNeedsTerm',index:7};
    return {values};
  }
  function parse(text){
    if(typeof text!=='string'||text.length>32768)return {errors:[{code:'length'}]};
    const lines=text.replace(/^\ufeff/,'').split(/\r\n?|\n/);
    const rows=[],byRef=new Map(),errors=[];
    if(lines.length>128)return {errors:[{code:'length'}]};
    let groups=0;
    for(let i=0;i<lines.length;i++){
      const raw=lines[i],line=i+1;
      if(/^[ ]*$/.test(raw))continue;
      const parts=raw.split(raw.includes('\t')?'\t':'|');
      if(!groups&&parts.map(x=>x.trim()).join('\t')===keys.join('\t')&&parts.length===keys.length&&!invalid.test(raw)){
        groups++;continue;
      }
      if(groups++>=maxRows+1||rows.length>=maxRows){errors.push({code:'limit',line});break;}
      const result=parseRow(parts);
      if(result.code){errors.push({line,...result});continue;}
      const values=result.values,ref=values[0];
      if(byRef.has(ref)){errors.push({line,code:'duplicate',index:0,ref,first:byRef.get(ref).line});continue;}
      const item={ref,line,values};
      rows.push(item);byRef.set(ref,item);
    }
    if(!rows.length&&!errors.length)errors.push({code:'empty'});
    return {rows,byRef,errors};
  }
  function reconcile(reference,draft,deadline){
    const entry=typeof deadline==='string'&&!invalid.test(deadline)?deadline.trim():'';
    const due=number(entry,false,3650n);
    const source=parse(reference),summary=parse(draft);
    const problems=[];
    if(due===null&&!['?','؟'].includes(entry))problems.push({side:'due',code:'invalid'});
    for(const [side,input] of [['source',source],['draft',summary]]){
      for(const err of input.errors)problems.push({...err,side});
    }
    if(problems.length)return {errors:problems};
    const records=[],issues=[],notes=[];
    const refs=new Set([...source.byRef.keys(),...summary.byRef.keys()]);
    let paired=0,changes=0,arithmetic=0,unresolved=0;
    for(const ref of refs){
      const a=source.byRef.get(ref),b=summary.byRef.get(ref);
      const record={ref,a,b,issues:[],notes:[]};
      records.push(record);
      function flag(code,index,side,expected,actual){
        const detail={ref,code,index,side,expected,actual};
        issues.push(detail);record.issues.push(detail);
      }
      function note(code,index,actual){
        const detail={ref,code,index,actual};
        notes.push(detail);record.notes.push(detail);
      }
      if(!a)flag('unsupported',0,'draft',null,ref);
      else if(!b)flag('omitted',0,'source',ref,null);
      else{
        paired++;
        for(let i=1;i<keys.length;i++){
          const expected=a.values[i],actual=b.values[i];
          if(expected!==actual){
            flag(expected==='?'?'notInRecord':actual==='?'?'notInDraft':'changed',i,'draft',expected,actual);
            changes++;
          }
        }
      }
      for(const [side,row]of [['source',a],['draft',b]]){
        if(!row)continue;
        const [,,qty,price,freight,total]=row.values;
        if(![qty,price,freight,total].includes('?')){
          const expected=qty*price+freight;
          if(total!==expected){flag('math',5,side,expected,total);arithmetic++;}
        }
      }
      if(a){
        for(let i=2;i<=5;i++)if(a.values[i]==='?')note('missing',i,'?');
        const term=a.values[6],day=a.values[7];
        if(term!=='ARRIVE_BY'||day==='?'||due===null||day>due){
          const code=term==='ARRIVE_BY'&&day!=='?'?(due===null?'noDeadline':'late'):term==='?'?'noTerm':
            ['SHIP_BY','MAY_SHIP'].includes(term)?'shipment':term==='MAY_ARRIVE'?'tentative':'noDay';
          note(code,6,term);unresolved++;
        }
      }
    }
    return {errors:[],records,issues,notes,paired,changes,arithmetic,unresolved,due,
            sourceCount:source.rows.length,draftCount:summary.rows.length};
  }
  function format(values){return values.map(asText).join('\t');}
  return Object.freeze({keys,terms,maxRows,parseRow,parse,reconcile,decimal,asText,format,moneyText});
})();
if(typeof module==='object'&&module.exports)module.exports=QuoteCheck;
