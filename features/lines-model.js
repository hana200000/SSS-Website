/* One supplier per intact line. All amounts are integer halalas except the
   quoted price, which is in ten-thousandths of one riyal. No I/O. */
const BidLines=(()=>{
  'use strict';
  const LETTERS='ABCDEF', MAX_LINES=100, MAX_CHARS=50000;
  const error=(code,row=0,col=0)=>({ok:false,error:{code,row,col}});
  const digits=s=>s.replace(/[٠-٩۰-۹]/g,d=>String(d.charCodeAt(0)&15));
  const clean=s=>s.replace(/^ +| +$/g,'');
  function decimal(raw,places,max){
    const v=digits(raw).replace(/٫/g,'.');
    // Unformatted values only. Reject ambiguous local decimal/group separators.
    if(v.length>24||!/^[0-9]+(?:\.[0-9]+)?$/.test(v))return null;
    const [left,right='']=v.split('.');
    if(right.length>places)return null;
    const n=BigInt(left+right.padEnd(places,'0'));
    return n<=max?n:null;
  }
  function fixed(n,places=2){
    const s=String(n).padStart(places+1,'0');
    return s.slice(0,-places)+'.'+s.slice(-places);
  }
  const field=s=>/^[A-Za-z\u0621-\u063a\u0641-\u064a][a-zA-Z0-9٠-٩۰-۹\u0621-\u063a\u0641-\u0652 ._-]{0,23}$/.test(s);
  function key(s){
    return digits(s).toLowerCase().replace(/[\u064b-\u0652]/g,'').replace(/[أإآ]/g,'ا').replace(/ى/g,'ي').replace(/ +/g,' ');
  }
  function read(raw,emptyDraft=false){
    if(typeof raw!=='string'||raw.length>MAX_CHARS)return error('size');
    const rows=raw.replace(/^\ufeff/,'').replace(/\r\n?/g,'\n').replace(/\n$/,'').split('\n');
    if(rows.length>MAX_LINES+2)return error('limit');
    if(rows.length<(emptyDraft?2:3))return error('empty');
    const head=rows[0].split('\t').map(clean),keys=head.slice(3);
    if(keys.length<2||keys.length>6||head.slice(0,3).join('|')!=='item|unit|qty'||
       !keys.every((x,j)=>x===LETTERS[j]))return error('header',1);
    const charges=rows[1].split('\t').map(clean);
    if(charges.length!==head.length||charges.slice(0,3).join('|')!=='fees|-|-')return error('fees',2);
    const fees=charges.slice(3).map(v=>decimal(v,2,999999999n));
    const bad=fees.indexOf(null);
    if(bad!==-1)return error('fee',2,bad+4);
    const seen=new Set(['fees','item']), lines=[];
    for(let i=2;i<rows.length;i++){
      const cells=rows[i].split('\t').map(clean);
      if(cells.length!==head.length)return error('columns',i+1);
      const [id,unit,q,...quotes]=cells;
      if(!field(id))return error('item',i+1,1);
      if(seen.has(key(id)))return error('duplicate',i+1,1);
      seen.add(key(id));
      if(!field(unit))return error('unit',i+1,2);
      const qty=decimal(q,0,1000000n);
      if(!qty)return error('qty',i+1,3);
      const prices=[],totals=[];
      for(const [j,v] of quotes.entries()){
        if(/^[xX]$/.test(v)){prices.push(null);totals.push(null);continue;}
        if(!v)return error('blank',i+1,j+4);
        const rate=decimal(v,4,99999999999n);
        if(rate===null)return error('price',i+1,j+4);
        const amount=(qty*rate+50n)/100n;
        if(amount>999999999999n)return error('amount',i+1,j+4);
        prices.push(rate);totals.push(amount);
      }
      lines.push({id,unit,qty:Number(qty),prices,totals});
    }
    return {ok:true,grid:{keys,fees,lines}};
  }
  const price=v=>v===null?'x':fixed(v,4).replace(/00$/,'');
  function format(grid){
    return [['item','unit','qty',...grid.keys],['fees','-','-',...grid.fees.map(v=>fixed(v))],
      ...grid.lines.map(r=>[r.id,r.unit,r.qty,...r.prices.map(price)])].map(a=>a.join('\t')).join('\n');
  }
  // Each state represents the exact set of suppliers used so far. Future line
  // and activation costs depend only on that set. Keep all equal-cost counts
  // but retain one deterministic example for display.
  function keep(previous,x){
    if(!previous||previous.amount>x.amount)return x;
    if(previous.amount<x.amount)return previous;
    const pick=previous.used<x.used||(previous.used===x.used&&previous.answer<x.answer)?previous:x;
    return {...pick,ways:previous.ways+x.ways};
  }
  function award(prev,j,total,grid){
    const bit=1<<j, additional=!(prev.mask&bit),charge=additional?grid.fees[j]:0n;
    return {answer:prev.answer+grid.keys[j],mask:prev.mask|bit,used:prev.used+Number(additional),
      fee:prev.fee+charge,materials:prev.materials+total,amount:prev.amount+total+charge,ways:prev.ways};
  }
  function solve(grid){
    const m=grid.keys.length;
    if(!grid.lines.length)throw new RangeError('At least one item is required');
    const empty={answer:'',mask:0,used:0,amount:0n,materials:0n,fee:0n,ways:1n};
    const missing=[];
    let states=[empty],lowest=empty;
    for(const [i,row] of grid.lines.entries()){
      const next=Array(1<<m).fill(null);
      let low=-1;
      for(const [j,cost] of row.totals.entries()){
        if(cost===null)continue;
        if(low<0||cost<row.totals[low])low=j;
        for(const old of states){
          const option=award(old,j,cost,grid);
          next[option.mask]=keep(next[option.mask],option);
        }
      }
      if(low<0){missing.push(i);lowest=null;}
      if(lowest)lowest=award(lowest,low,row.totals[low],grid);
      states=next.filter(Boolean);
    }
    const plans=[null],backup=[null];
    for(let cap=1;cap<=m;cap++){
      const eligible=states.filter(v=>v.used<=cap);
      plans.push(eligible.reduce(keep,null));
      backup.push(grid.keys.map((_,j)=>eligible.filter(v=>!(v.mask&(1<<j))).reduce(keep,null)));
    }
    return {plans,backup,missing,lowest};
  }
  // Generate from an explicit allowlist. The blank response excludes
  // prices, fees, supplier counts, scores and buyer choices.
  const responseHeading='item\tunit\tqty\tunit_price_SAR_exVAT';
  function responseSheet(lines,ref){
    if(!lines.length||typeof ref!=='string'||!field(ref)||ref!==clean(ref))return error('reference');
    return {ok:true,text:[responseHeading,'reference\t'+ref+'\t-\t-','fees\t-\t-\t',
      ...lines.map(({id,unit,qty})=>[id,unit,qty,''].join('\t'))].join('\n')};
  }
  function mergeResponse(grid,supplier,ref,raw){
    if(!grid.keys.includes(supplier))return error('destination');
    if(!linesReady(grid,ref))return error('reference');
    if(typeof raw!=='string'||raw.length>MAX_CHARS)return error('size');
    const rows=raw.replace(/^\ufeff/,'').replace(/\r\n?/g,'\n').replace(/\n$/,'').split('\n');
    if(rows[0]!==responseHeading)return error('sheetHeader',1);
    if(rows[1]!=='reference\t'+ref+'\t-\t-')return error('refMismatch',2);
    if(rows.length!==grid.lines.length+3)return error('itemCount');
    const fee=rows[2].split('\t').map(clean);
    if(fee.length!==4||fee.slice(0,3).join('|')!=='fees|-|-'||decimal(fee[3],2,999999999n)===null)
      return error('fee',3,4);
    const target=grid.keys.indexOf(supplier);
    const text=format(grid).split('\n').map(s=>s.split('\t'));
    text[1][target+3]=fee[3];
    const expected=new Map(grid.lines.map((line,i)=>[line.id,i]));
    const order=[];
    for(let i=3;i<rows.length;i++){
      const fields=rows[i].split('\t').map(clean);
      if(fields.length!==4)return error('columns',i+1);
      const [id,unit,qty,offer]=fields;
      if(!expected.has(id))return error('unexpected',i+1,1);
      const pos=expected.get(id),line=grid.lines[pos];
      if(unit!==line.unit)return error('unitMismatch',i+1,2);
      if(decimal(qty,0,1000000n)!==BigInt(line.qty))return error('qtyMismatch',i+1,3);
      text[pos+2][target+3]=offer;
      order[pos]=i+1;
      expected.delete(id);
    }
    if(expected.size)return error('itemCount');
    const checked=read(text.map(row=>row.join('\t')).join('\n'));
    if(!checked.ok)return error(checked.error.code,order[checked.error.row-3]||0,4);
    return {...checked,target};
  }
  function linesReady(grid,ref){
    return typeof ref==='string'&&field(ref)&&ref===clean(ref)&&!!grid.lines.length;
  }
  return Object.freeze({read,format,solve,price,fixed,responseSheet,mergeResponse,MAX_LINES,MAX_CHARS});
})();
if(typeof module!=='undefined'&&module.exports)module.exports=BidLines;
