/* A deliberately small, inspectable interchange format. A file carries entered
   prices and dates only. It can never assert eligibility, approval or evidence. */
function createQuotePair(Q){
  'use strict';
  const header=[...Q.keys,'DUE_DAY','BASIS'].join('\t');
  const limit=2048;
  const invalid=error=>({error});
  function assemble(rows,due,basis){
    if(rows.length!==2)return invalid('count');
    if(typeof due!=='bigint'||due<1n||due>3650n)return invalid('due');
    if(!['EXAMPLE','ENTERED'].includes(basis))return invalid('format');
    if(rows[0][0]===rows[1][0]||rows[0][1]===rows[1][1])return invalid('distinct');
    for(const row of rows){
      const [,,quantity,price,freight,total,term,day]=row;
      if([quantity,price,freight,total].includes('?'))return invalid('numbers');
      if(quantity*price+freight!==total)return invalid('math');
      if(term!=='ARRIVE_BY'||day==='?'||day>due)return invalid('arrival');
    }
    if(rows[0][2]!==rows[1][2])return invalid('quantity');
    const text=[header,...rows.map(r=>[Q.format(r),String(due),basis].join('\t'))].join('\r\n')+'\r\n';
    return {error:'',rows,due,basis,text};
  }
  function fromReview(review,example=false){
    if(!review||review.errors.length||review.issues.length)return invalid('review');
    if(review.sourceCount!==2||review.draftCount!==2||review.paired!==2)return invalid('count');
    return assemble(review.records.map(r=>r.a.values),review.due,example?'EXAMPLE':'ENTERED');
  }
  function read(text){
    if(typeof text!=='string'||!text||text.length>limit)return invalid('format');
    const data=text.replace(/^\ufeff/,'').replace(/\r\n?/g,'\n').replace(/\n$/,'').split('\n');
    if(data.length!==3||data[0]!==header)return invalid('format');
    const rows=[];
    let due,basis;
    for(const line of data.slice(1)){
      const cols=line.split('\t');
      if(cols.length!==10)return invalid('format');
      const item=Q.parseRow(cols.slice(0,8));
      if(!item.values)return invalid('format');
      const date=Q.decimal(cols[8]);
      if(!/^[1-9]\d{0,3}$/.test(date)||Number(date)>3650)return invalid('due');
      if(due!==undefined&&(due!==BigInt(date)||basis!==cols[9]))return invalid('format');
      due=BigInt(date);basis=cols[9];rows.push(item.values);
    }
    return assemble(rows,due,basis);
  }
  return Object.freeze({header,limit,fromReview,read});
}
if(typeof module!=='undefined'&&module.exports)module.exports=createQuotePair;
