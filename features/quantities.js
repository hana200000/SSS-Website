/* Pair a static worked example with a live, in-memory calculation. */
function initQuantities(root,printOnly){
  const q=Quantities, ar=document.documentElement.lang==='ar';
  const t=(en,arabic)=>ar?arabic:en;
  const el=key=>root.querySelector('#qt-'+key);
  const put=(key,value)=>{el(key).textContent=value;};
  const label=key=>root.querySelector('label[for="qt-'+key+'"]').textContent;
  const locale=ar?'ar-SA-u-nu-arab':'en-US';
  const df=new Intl.NumberFormat(locale,{maximumFractionDigits:2});
  const cash=v=>t('SAR ','')+df.format(Number(v)/100)+t('',' ر.س.');
  const amount=v=>String(v/100n)+'.'+String(v%100n).padStart(2,'0');
  const display=(key,value,unit='',positive=false)=>{
    const n=document.createElement('bdi');
    n.dir='ltr';
    n.textContent=(value<0?'−':positive&&value>0?'+':'')+df.format(Math.abs(Number(value)));
    el(key).replaceChildren(n,unit);
  };
  const error={
    whole:t('Use a whole number from 0 to 1,000,000.','أدخل عددًا صحيحًا من صفر إلى مليون.'),
    positive:t('Use a whole number from 1 to 1,000,000.','أدخل عددًا صحيحًا من ١ إلى مليون.'),
    money:t('Use SAR 0–1,000,000 with up to two decimals.','أدخل من صفر إلى مليون ريال بمنزلتين عشريتين كحد أقصى.'),
    usage:t('Use 0.01 to 1,000,000 units with up to two decimals.','أدخل من ٠٫٠١ إلى مليون وحدة بمنزلتين عشريتين كحد أقصى.')
  };
  for(const mode of ['packs','reorder']){
    const keys=q.fields[mode], button=el(mode+'-csv');
    const rows=el(mode+'-rows');
    const sample=t('Worked example','مثال محلول'), edited=t('Your figures','أرقامك');
    function update(){
      const values=Object.fromEntries(keys.map(key=>[key,el(key).value]));
      const r=q.check(mode,values);
      const example=keys.every(key=>values[key]===el(key).defaultValue);
      const fail=r.errors.length>0;
      el(mode+'-print').disabled=button.disabled=fail;
      rows.hidden=fail;
      for(const key of keys){
        const invalid=r.errors.find(e=>e.key===key);
        el(key).setAttribute('aria-invalid',String(!!invalid));
        put(key+'-err',invalid?error[invalid.code]:'');
      }
      put(mode+'-type',example?sample:edited);
      if(fail){
        const first=r.errors[0];
        put(mode+'-result',label(first.key)+' — '+error[first.code]);
        for(const n of rows.querySelectorAll('dd'))n.textContent='—';
        return null;
      }
      const report=[
        [t('Quantity check','حساب الكميات'),t('Value','القيمة')],
        [root.querySelector('#'+mode+' summary').textContent,example?sample:edited],
        ...keys.map(key=>[label(key),['money','usage'].includes(q.scale[key])?amount(r.v[key]):String(r.v[key])])
      ];
      const output=(name,value,unit='',positive=false)=>{
        const money=!!unit, scaled=money||name==='demand';
        display(name,scaled?Number(value)/100:value,unit,positive);
        const part=el(name).closest('.qt-receipt');
        const header=(part?part.querySelector('h3').textContent+' · ':'')+el(name).previousElementSibling.textContent;
        report.push([header+(money?t(' (SAR)',' (ريال)'):''),scaled?amount(value):Number(value)]);
      };
      let result;
      if(mode==='packs'){
        const unit=t(' SAR',' ريال');
        for(const side of ['A','B']){
          for(const field of ['count','units','extra','total']){
            output(field+side,r[side][field],field==='total'?unit:'');
          }
        }
        report.push([t('Difference (SAR)','الفرق (ريال)'),amount(r.gap)]);
        result=r.lower==='tie'?t('The two totals are equal','إجمالي العرضين متساوٍ'):
          t(r.lower+' costs '+cash(r.gap)+' less','تكلفة العرض '+r.lower+' أقل بمقدار '+cash(r.gap));
      }else{
        for(const field of ['demand','threshold','position','margin'])output(field,r[field],'',field==='margin');
        report.push([t('Position method','طريقة حساب الرصيد'),el('method').textContent]);
        result=r.review?t('Review replenishment now','راجع الحاجة إلى التوريد الآن'):
          t('Above the reorder point','الرصيد أعلى من نقطة إعادة الطلب');
      }
      put(mode+'-result',result);
      report.push([t('Result','النتيجة'),result],[t('Basis','الأساس'),el(mode+'-basis').textContent]);
      return report;
    }
    for(const key of keys)el(key).addEventListener('input',update);
    el(mode+'-print').addEventListener('click',()=>{if(update())printOnly(mode);});
    window.Sphere.pair(button,write=>{
      const data=update();
      if(data)write('SS-Sphere-'+mode+t('-EN','-AR')+'.csv',data);
    });
    el(mode+'-reset').addEventListener('click',()=>{
      if(keys.some(k=>el(k).value)&&keys.some(k=>el(k).value!==el(k).defaultValue)){
        const question=mode==='packs'
          ?t('Replace your pack prices and quantities with the example?',
             'هل تريد استبدال أسعار العبوات والكميات التي أدخلتها بقيم المثال؟')
          :t('Replace your reorder inputs with the example?',
             'هل تريد استبدال مدخلات إعادة الطلب بقيم المثال؟');
        if(!window.confirm(question))return;
      }
      for(const key of keys)el(key).value=el(key).defaultValue;
      update();
      el(keys[0]).focus();
    });
    update();
  }
}
