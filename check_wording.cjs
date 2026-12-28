/* Run with node check_wording.cjs. Phrases are fictional test fixtures. */
const assert=require('node:assert/strict');
const M=require('./features/wording-model.js');
const sample=['The supplier must deliver 300 kits by day 10.', 'يجوز للمورّد إرسال ٣٠٠ طقم في اليوم الثاني عشر.'];
let cases=0,snippets=0,invalid=0;
const use=(en,ar,expected)=>{
  const result=M.compare(en,ar);
  assert(!result.errors,JSON.stringify(result));
  if(expected)assert.deepEqual(Object.fromEntries(result.rows.map(r=>[r.key,r.result])),expected,[en,ar,JSON.stringify(result)].join('\n'));
  assert.equal(result.flags,result.rows.filter(r=>r.result!=='similar').length);
  assert.equal(new Set(result.rows.map(r=>r.key)).size,result.rows.length);
  let order=-1;
  for(const row of result.rows){
    const current=['different','missing','check','similar'].indexOf(row.result);
    assert(current>=0&&current>=order);order=current;
    if(row.result==='similar'||row.result==='different'){
      for(const values of [row.from,row.to])assert(values.length===1&&!values[0].uncertain);
    }
  }
  for(const [side,text] of [['from',en],['to',ar]]){
    let pos=0;
    for(const m of result.rows.flatMap(r=>r[side]).sort((a,b)=>a.start-b.start)){
      assert(m.start>=pos && m.end>m.start && m.end<=text.length);
      assert.equal(m.text,text.slice(m.start,m.end));
      pos=m.end;snippets++;
    }
  }
  cases++;
  return result;
};
const D='different',MISSING='missing',C='check',S='similar';
const first=use(...sample,{duty:D,event:D,deadline:D,party:S,quantity:S});
assert.equal(first.flags,3);
assert.deepEqual(first.rows.slice(0,3).map(r=>r.to[0].text),['يجوز','إرسال','في اليوم الثاني عشر']);
use('Delivery','الإرسال',{event:D});
use('The buyer must not ship 5 boxes.','لا يجوز للمورد إرسال ٥ صناديق.',{duty:S,party:D,event:S,quantity:S});
use('The buyer may pay.','يلتزم المشتري بالسداد.',{party:S,duty:D,event:S});
use('The supplier is required to pay.','لا يلزم المورد الدفع.',{party:S,duty:D,event:S});
use('Order terms.','شروط الطلب.',{});
use('May 10, 2026','١٠ مايو ٢٠٢٦',{other:C});
use('10 May','١٠ مايو',{other:C});
use('may ship','قد لا يرسل',{duty:C,event:S});
use('must not send','لا يجب إرسال',{duty:C,event:S});
use('shall not pay','يجب ألّا يدفع',{duty:S,event:S});
use('is not required to accept','ليس ملزمًا بالقبول',{duty:S,event:S});
use('should not deliver.','لا يجوز التسليم.',{duty:C,event:S});
use('Supplier and buyer shall pay','يلتزم المشتري بالدفع',{party:C,duty:S,event:S});
use('unless late','بشرط الإشعار',{condition:C});
use('The supplier must ship unless delayed.','يجب أن يشحن المورّد.',{event:S,party:S,duty:S,condition:MISSING});
use('within 25 business days','خلال ٢٥ يوم عمل',{period:S});
use('within 15 days','خلال ١٥ يومًا',{period:C});
use('after 10 business days','بعد ١٠ أيام تقويمية',{period:D});
use('before 4 hours','في غضون ٤ ساعات',{period:D});
use('day 3','في اليوم ٣',{deadline:C});
use('no later than day nineteen','بحلول اليوم التاسع عشر',{deadline:S});
use('by day 1','قبل اليوم الأول',{deadline:D});
use('by day 1','خلال يومين',{deadline:MISSING,period:MISSING});
use('within 2 business days','خلال يومي عمل',{period:S});
use('2 hours','ساعتان',{period:S});
use('by day 15','في اليوم الخامس عشر',{deadline:D});
use('on day 8','في اليَوْم الثّامِن',{deadline:S});
use('day 10','اليوم الثاني عشر',{deadline:C});
use('pay 2.50 percent','دفع ٢٫٥ ٪',{event:S,amount:S});
use('10.00%','۱۰٪',{amount:S});
use('2.5 hours','٢٫٥ ساعة',{period:S});
use('SAR 1,200.00','١٬٢٠٠٫٠٠ ريال سعودي',{amount:C});
use('SAR 100','دولار أمريكي ١٠٠',{amount:D});
use('€100','١٠٠ يورو',{other:MISSING,amount:MISSING});
use('90.000 SAR','٩٠ ريال',{amount:C});
use('Amount $1200','المبلغ ١٢٠٠',{other:C});
use('300.00 units','٣٠٠ قطعة',{quantity:D});
use('300 kg','٣٠٠ كجم',{quantity:S});
use('45-55 packs','٥٠ عبوة',{quantity:C});
use('At least 12 kits','١٢ طقم',{quantity:C});
use('75 boxes and 75 kits','٧٥ صندوقا و٧٥ طقما',{quantity:C});
use('by day 4. On day 8.','بحلول اليوم الثامن',{deadline:C});
use('3/1/2027','١/٣/٢٠٢٧',{other:C});
use('1 234.50 SAR','١٢٣٤٫٥٠ ريال',{other:MISSING,amount:C});
use('Within','خلال',{});
use('✍🏽 MUST\tSHIP\n12 kits','يَجِب شَحْن ١٢ طقمًا',{duty:S,event:S,quantity:S});
use('<strong>pay</strong> 2.8 kg','دفع ٢٫٨ كجم',{event:S,quantity:S});
use('unit'.repeat(300),'س'.repeat(1200),{});
for(const [en,ar,err]of [
  ['','',['empty','empty']],['?','؟',['empty','empty']],['\n\t\r','ـ',['empty','empty']],
  ['\u200d','\ufeff',['direction','direction']],['\u034f','\u202Eس',['direction','direction']],
  ['test\u0001','\u2068صح',['direction','direction']],['عربي','English',['language','language']],
  ['English','١٠٠ ريال'.repeat(200),['','long']],['a'.repeat(1201),'ب',['long','']],
  [null,false,['long','long']],['9','abc',['','language']],['مرحبا','شكرًا',['language','']]
]){
  assert.deepEqual(M.compare(en,ar),{errors:err,rows:[]});invalid++;
}
let id=262612;
function pick(n){id=(Math.imul(id,1664525)+1013904223)>>>0;return id%n;}
const num=(x,f)=>String(x).replace(/\d/g,n=>String.fromCharCode((f?1776:1632)+Number(n)));
const duties=[['must','يجب'],['may','يجوز'],['must not','لا يجوز'],['should','ينبغي']];
const actions=[['deliver','تسليم'],['send','إرسال'],['pay','سداد'],['receive','استلام']];
for(let i=0;i<8000;i++){
  const q=pick(99999)+1,k=q+(pick(5)===0?1:0);
  const day=pick(300)+1,next=day+(pick(7)===0?2:0);
  const a=pick(4),b=pick(3)?a:pick(4),f=pick(4),g=pick(3)?f:pick(4);
  const en='Supplier '+duties[a][0]+' '+actions[f][0]+' '+q+' units by day '+day+'.';
  const ar=duties[b][1]+' للمورّد '+actions[g][1]+' '+num(k,i%2)+' وحدة بحلول اليوم '+num(next,i%2)+'.';
  use(en,ar,{party:S,duty:a===b?S:D,event:f===g?S:D,quantity:q===k?S:D,deadline:day===next?S:D});
}
for(let i=0;i<2000;i++){
  const token=['10','93.5157','1/2/3','-10','90%','zero','الخامس','within','20kg','ریال','٣٤٫٥','42٪','on day','المـورد','ريال','shipment','11','day','يشحن','٣ أيام عمل','قبل',' يجب ','ورد','إرسال','after','will','must','not','by','٦٬٤٥٠','\t','\n','of'];
  const series=()=>Array.from({length:pick(70)+1},()=>token[pick(token.length)]).join(' ');
  use('Test '+series(),'تجربة '+series());
}
console.log('PASS wording',cases,'valid pairs incl. 8000 controlled changes + 2000 mixed token pairs,',snippets,'exact source spans,',invalid,'rejected inputs. No accuracy inference.');
