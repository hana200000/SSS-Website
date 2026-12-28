/* Narrow bilingual screening rules. Each match retains a source range.
   No translation, legal conclusion, implied actor or automatic approval. */
const Wording=(()=>{
  'use strict';
  const limit=1200;
  const categories=['duty','party','event','deadline','period','quantity','amount','other','condition'];
  const fold=s=>s.normalize('NFKD').toLowerCase().replace(/[\p{M}ـ]/gu,'')
      .replace(/[أإآٱ]/g,'ا').replace(/ى/g,'ي').replace(/[٠-٩۰-۹]/g,d=>String(d.charCodeAt(0)&15));
  const words=[
    ['duty','optional','is not required to|not required to|need not|غير ملزم|لا يلزم|ليس ملزما|ليست ملزمة'],
    ['duty','negative','may not|might not|should not|cannot|can not|ليس من حق|قد لا|لا يمكن|لا يجب|لا ينبغي|لا يلتزم|لا يتعين|لم|لا|لن|not|never|does not|no obligation to'],
    ['duty','prohibition','must not|shall not|must never|is prohibited from|is forbidden to|لا يجوز|ممنوع|يحظر|يلتزم بعدم|يجب عليه الا|لا يسمح|لا يحق|يمنع|يجب الا|يجب ان لا|يتعين الا'],
    ['duty','mandatory','must|shall|is required to|is obliged to|is obligated to|has to|يتعين|يلتزم|يجب|ملزم|ملزمة|تلتزم|يلزم'],
    ['duty','permission','may|is permitted to|is allowed to|يجوز|يحق|يمكن|يسمح'],
    ['duty','advice','should|ينبغي|يفضل'],
    ['party','supplier','supplier|contractor|seller|vendor|المورد|للمورد|البائع|للبائع|المتعاقد|للمتعاقد|المقاول|للمقاول'],
    ['party','buyer','buyer|purchaser|customer|المشتري|للمشتري|العميل|للعميل|الجهة المشترية'],
    ['event','arrival','arrive|arrives|arrived|arrival|deliver|delivers|delivered|delivery|وصول|الوصول|يصل|تصل|تسليم|التسليم|بالتسليم|يسلم|بتسليم|تسلم الى'],
    ['event','dispatch','send|sent|dispatch|dispatched|ship|ships|shipment|shipped|ارسال|الارسال|ترسل|يرسل|شحن|الشحن|بالشحن|بالارسال|يشحن|تشحن|شحنة|بشحن|بارسال'],
    ['event','receipt','receipt|receive|receives|received|الاستلام|بالاستلام|استلام|يستلم|باستلام'],
    ['event','acceptance','acceptance|accept|approval|approved|اعتماد|الاعتماد|القبول|بالقبول|قبول|الموافقة|موافقة'],
    ['event','pay','pay|paid|payment|يدفع|يسدد|الدفع|بالدفع|دفع|سداد|السداد|بالسداد|بسداد|تسدد'],
    ['condition','unless','unless|except|باستثناء|الا اذا|ما لم|عدا'],
    ['condition','conditional','if|provided that|subject to|conditional on|pending|اذا|في حال|في حالة|بشرط|رهنا|شريطة']
  ];
  const unit=[
    ['quantity','kit','kit|kits|طقم|اطقم|طقما'],
    ['quantity','pack','pack|packs|package|packages|عبوة|عبوات|حزمة|حزم'],
    ['quantity','unit','unit|units|وحدة|وحدات'],
    ['quantity','piece','piece|pieces|قطعة|قطع'],
    ['quantity','box','box|boxes|صندوق|صناديق|صندوقا'],
    ['quantity','kg','kilogram|kilograms|kg|كيلوغرام|كيلوجرام|كجم|كغ'],
    ['quantity','ton','tonne|tonnes|طن|اطنان'],
    ['quantity','litre','litre|litres|liter|liters|لتر|لترا|لترات'],
    ['amount','sar','saudi riyals|saudi riyal|sar|ريال سعودي|ريالا سعوديا|ريالات سعودية|ريال|ريالات|ريالا'],
    ['amount','usd','us dollars|us dollar|usd|دولار امريكي|دولارا امريكيا|دولارات امريكية'],
    ['amount','eur','eur|euros|euro|يورو'],
    ['amount','percent','percent|per cent|بالمئة|بالمائة|في المائة|في المئة'],
    ['period','business','business days|working days|business day|working day|يوم عمل|ايام عمل|يوما عمل|يوم عمل واحد|ايام العمل'],
    ['period','calendar','calendar days|calendar day|يوم تقويمي|ايام تقويمية|يوما تقويميا|يوم ميلادي|ايام ميلادية'],
    ['period','days','days|day|يوم|ايام|يوما'],
    ['period','hours','hours|hour|ساعة|ساعات'],
    ['period','weeks','weeks|week|اسابيع|اسبوع|اسبوعا'],
    ['period','months','months|month|اشهر|شهور|شهرا|شهر'],
    ['period','years','years|year|سنة|سنوات|عام|اعوام|عاما']
  ];
  const moment=[
    ['deadline','by','by day|no later than day|not later than day|by the end of day|بحلول اليوم|في موعد اقصاه اليوم|في موعد لا يتجاوز اليوم|في او قبل اليوم|حتي اليوم'],
    ['deadline','on','on day|في اليوم'],
    ['deadline','before','before day|prior to day|قبل اليوم'],
    ['deadline','after','after day|بعد اليوم'],
    ['deadline','day','day|اليوم']
  ];
  const interval=[
    ['period','within','within|خلال|في غضون'],
    ['period','before','before|prior to|قبل'],
    ['period','after','after|بعد'],
    ['period','max','no more than|not more than|بحد اقصي|بما لا يتجاوز'],
    ['period','min','at least|no fewer than|بحد ادني|ما لا يقل عن']
  ];
  const letters=['','one','two','three','four','five','six','seven','eight','nine','ten','eleven','twelve',
    'thirteen','fourteen','fifteen','sixteen','seventeen','eighteen','nineteen','twenty'];
  const ordinals=['','الاول','الثاني','الثالث','الرابع','الخامس','السادس','السابع','الثامن','التاسع','العاشر',
    'الحادي عشر','الثاني عشر','الثالث عشر','الرابع عشر','الخامس عشر','السادس عشر','السابع عشر','الثامن عشر','التاسع عشر','العشرين'];
  function compile(table){
    const byFirst=new Map();
    for(const [cat,code,options] of table)for(const name of options.split('|')){
      const tokens=fold(name).split(' ');
      if(!byFirst.has(tokens[0]))byFirst.set(tokens[0],[]);
      byFirst.get(tokens[0]).push({cat,code,tokens});
    }
    for(const values of byFirst.values())values.sort((a,b)=>b.tokens.length-a.tokens.length);
    return byFirst;
  }
  const actions=compile(words),units=compile(unit),dates=compile(moment),windows=compile(interval);
  const dual=compile([
    ['period','business','يومي عمل|يومين عمل|يومان عمل'],
    ['period','calendar','يومين تقويميين|يومي تقويم|يومان تقويميان'],
    ['period','days','يومين|يومان'],
    ['period','weeks','اسبوعين|اسبوعان'],
    ['period','hours','ساعتين|ساعتان'],
    ['period','months','شهرين|شهران'],
    ['period','years','سنتين|سنتان|عامين|عامان']
  ]);
  const ordinal=compile(ordinals.slice(1).map((w,i)=>['index',String(i+1),w+'|'+letters[i+1]]));
  const errors=s=>{
    if(typeof s!=='string'||s.length>limit)return 'long';
    if(/[\p{Cf}\u034f\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/u.test(s))return 'direction';
    if(!/[\p{L}\p{N}]/u.test(s.replace(/[\p{Default_Ignorable_Code_Point}\u0640]/gu,'')))return 'empty';
    return '';
  };
  function analyze(input){
    const data=new Map(categories.map(k=>[k,[]]));
    const tokens=[];
    const pattern=/[+\-−]?[0-9٠-٩۰-۹]+(?:[.,٫٬/:\-][0-9٠-٩۰-۹]+)*(?:[ \u00a0]?[٪%])?|[\p{L}\p{M}]+/gu;
    for(const m of input.matchAll(pattern)){
      const word=fold(m[0]);
      if(word)tokens.push({start:m.index,end:m.index+m[0].length,word,num:/^[+\-−]?\d/.test(word)});
    }
    const gap=(i,j)=>input.slice(tokens[i].end,tokens[j].start);
    function join(i,j){return i>=0&&i<tokens.length&&j>=0&&j<tokens.length&&/^[\s\-‐‑]*$/u.test(gap(i,j));}
    function match(table,i){
      if(i<0||i>=tokens.length)return null;
      const first=tokens[i].word;
      for(const w of first.startsWith('و')?[first,first.slice(1)]:[first]){
        for(const test of table.get(w)||[]){
          const end=i+test.tokens.length;
          if(end>tokens.length)continue;
          if(!test.tokens.every((t,n)=>n===0||tokens[i+n].word===t&&join(i+n-1,i+n)))continue;
          return {code:test.code,cat:test.cat,end};
        }
      }
      return null;
    }
    function note(category,key,i,end,uncertain=false){
      const start=tokens[i].start,last=tokens[end-1].end;
      data.get(category).push({key,start,end:last,text:input.slice(start,last),uncertain});
      return end;
    }
    const count=s=>s.replace(/\s*٪/g,'%').replace(/\s*%/g,'%').replace(/٫/g,'.').replace(/−/g,'-');
    const complex=v=>/[,٬/:\-+]/.test(v)||/^\d+\.\d{3}%?$/.test(v)||!/^(?:0|[1-9]\d*)(?:\.\d+)?%?$/.test(v);
    // Compare plain decimal notation without rounding. Grouping and dates stay for review.
    const normalized=v=>v.replace(/(\.\d*?)0+(?=%?$)/,'$1').replace(/\.(?=%?$)/,'');
    function atNumber(i){
      const token=tokens[i];
      if(!token?.num)return null;
      const value=count(token.word);
      const uncertain=complex(value);
      return {value:uncertain?value:normalized(value),end:i+1,uncertain};
    }
    for(let i=0;i<tokens.length;){
      const head=match(dates,i);
      if(head&&join(head.end-1,head.end)){
        const num=atNumber(head.end)||match(ordinal,head.end);
        if(num){
          const value=num.value??num.code;
          i=note(head.cat,head.code+'|'+value,i,num.end,num.uncertain||head.code==='day'||!/^\d+$/.test(value)||tokens[num.end]?.word==='والعشرين');
          continue;
        }
      }
      const span=match(windows,i);
      const currency=match(units,i);
      const prefix=span||(currency?.cat==='amount'?currency:null);
      const start=prefix&&join(prefix.end-1,prefix.end)?prefix.end:i;
      const two=match(dual,start);
      if(two&&(!prefix||span)){
        i=note('period',(span?span.code+'|':'')+two.code+'|2',i,two.end,two.code==='days');continue;
      }
      const num=atNumber(start);
      if(num){
        const {value,end,uncertain}=num;
        const tail=join(end-1,end)?match(units,end):null;
        const grouped=(tokens[start-1]?.num&&join(start-1,start))||(tokens[end]?.num&&join(end-1,end));
        if(value.endsWith('%')){i=note('amount','percent|'+value.slice(0,-1),i,end,uncertain||!!prefix||!!grouped);continue;}
        if(prefix?.cat==='amount'){
          i=note('amount',prefix.code+'|'+value,i,end,uncertain||!!grouped||!!(tail&&tail.cat==='amount'));continue;
        }
        if(tail){
          const kind=tail.cat==='period'&&span?span.code+'|':'';
          i=note(tail.cat,kind+tail.code+'|'+value,i,tail.end,uncertain||!!grouped||tail.code==='days'||!!span&&tail.cat!=='period');
          continue;
        }
        i=note('other',value,i,end,true);continue;
      }
      const cue=match(actions,i);
      if(cue){
        // "May 10" and "10 May" are dates, not permission.
        if(tokens[i].word==='may'&&((tokens[i+1]?.num&&join(i,i+1))||(i>0&&tokens[i-1].num&&join(i-1,i)))){i++;continue;}
        i=note(cue.cat,cue.code,i,cue.end,cue.cat==='condition'||cue.code==='negative');
        continue;
      }
      i++;
    }
    return data;
  }
  function compare(a,b){
    const left=errors(a)||(!/[a-z]/i.test(a)&&/\p{L}/u.test(a)?'language':'');
    const right=errors(b)||(!/(?=\p{L})\p{Script=Arabic}/u.test(b)&&/\p{L}/u.test(b)?'language':'');
    if(left||right)return {errors:[left,right],rows:[]};
    const x=analyze(a),y=analyze(b);
    const rows=[];
    for(const key of categories){
      const from=x.get(key),to=y.get(key);
      if(!from.length&&!to.length)continue;
      let result='check';
      if(!from.length||!to.length)result='missing';
      else if(from.length===1&&to.length===1&&!from[0].uncertain&&!to[0].uncertain){
        result=from[0].key===to[0].key?'similar':'different';
      }
      rows.push({key,from,to,result});
    }
    const order=['different','missing','check','similar'];
    rows.sort((a,b)=>order.indexOf(a.result)-order.indexOf(b.result));
    const flags=rows.filter(row=>row.result!=='similar').length;
    return {rows,flags};
  }
  return Object.freeze({limit,compare});
})();
if(typeof module!=='undefined'&&module.exports)module.exports=Wording;
