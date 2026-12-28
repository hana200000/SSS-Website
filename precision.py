"""Use a single source of procurement math in both languages and offline.

The original archives are preserved for recovery. Fail the build when their
insertion points move. The normal content fingerprinting step runs afterwards.
"""
from pathlib import Path
from zipfile import ZipFile

MODELS = Path(__file__).with_name('models')


def source(name):
    return (MODELS / (name+'.js')).read_text(encoding='utf-8').rstrip()+'\n'


def once(code, old, new):
    if code.count(old)!=1:
        raise ValueError('Unexpected procurement model near '+old[:46])
    return code.replace(old,new)


def region(code, start, end, replacement):
    a=code.index(start)
    b=code.index(end,a+len(start))
    return once(code,code[a:b],replacement)


def worksheets(js):
    # Apply identical input, click and reset behavior in both offline archives.
    # The paired page cancels old-language timers and global listeners on a swap.
    controls=source('worksheet-actions')
    timer='setTimeout'
    if 'pending=lifetime.later(run,180);' in js:
        timer='lifetime.later'
        controls=once(controls,'settling=setTimeout(resume,','settling=lifetime.later(resume,')
        controls=controls.replace('window.addEventListener(','lifetime.listen(window,')
    js=once(js,f'pending={timer}(run,180);',f'pending={timer}(refresh,180);')
    js=once(js,'    const run=()=>{clearTimeout(pending);return update(section);};\n',controls)
    js=once(js,"section.addEventListener('change',run);","section.addEventListener('change',refresh);")
    js=region(js,"    section.querySelector('[data-reset]').addEventListener",
              "    section.querySelector('[data-export]').addEventListener",
              "    section.querySelector('[data-reset]').addEventListener('click',restoreExample);\n")
    js=region(js,'  const cents =','  if(typeof module',source('exact')+source('calculators'))
    js=once(js,'  const formatted=r=>',source('percent')+'  const formatted=r=>')
    return once(js,'number(r.v,r.digits)', '''(r.unit==='pct'?percentNumber(r.v,r.display??r.v,n=>number(n,r.digits),r.digits):number(r.display??r.v,r.digits))''')


def lab(js):
    js=region(js,'  function cost(row, years, rate)', "  const root = document.getElementById('dl');",
              source('exact')+source('lab'))
    js=once(js,'const round = x => Math.round((x + 1e-10) * 100) / 100;',
            'const round = x => Math.round(x * 100) / 100;')
    js=once(js,'money(round(v.total-low))','money((Math.round(v.total*100)-Math.round(low*100))/100)')
    js=once(js,'round(totals[j].total-low)','(Math.round(totals[j].total*100)-Math.round(low*100))/100')
    return js


def workbench(js):
    # Check edited values before mutating either numeric inputs or eligibility.
    js=once(js,'  function actions(){',source('working-values')+'  function actions(){')
    for key,label in [('example',"'Use example','استخدم المثال'"),('clear',"'Clear inputs','امسح القيم'")]:
        trigger="action('"+key+"',tr("+label+"),()=>{"
        js=once(js,trigger,trigger+"\n      if(!allowReplacement('"+key+"'))return;")
    js=once(js,'function reset(focus){confirmed.clear();',
            "function reset(focus){if(!allowReplacement('reset'))return;confirmed.clear();")
    js=region(js,'  const o=','  // Only the selected model ID',source('exact')+source('workbench'))
    js=once(js,'  function display(row){',source('percent')+'  function display(row){')
    js=once(js,'num(v,decimals)',"(row.unit==='pct'?percentNumber(v,row.rounded,n=>num(n,decimals),decimals):num(row.rounded,decimals))")
    js=once(js,"(v<0?'−':'')+'< '+num(.0001,4)", "(v<0?'−'+num(.0001,4)+' < x < '+num(0):num(0)+' < x < '+num(.0001,4))")
    js=once(js, "const rows=[\n      ['SS Sphere',pick(model.title),at('state').textContent]",
       '''const reported=r=>{
      const v=r.value;
      if(r.unit==='pct' && r.rounded===100 && v!==100) return v<100?'>99.99':'>100';
      if(v!==0&&Math.abs(v)<.00005)return v;
      const digits=v!==0&&Math.abs(v)<.005?4:2;
      return Number(new Intl.NumberFormat('en-US',{useGrouping:false,maximumFractionDigits:digits}).format(r.rounded));
    };
    const rows=[
      ['SS Sphere',pick(model.title),at('state').textContent]''')
    js=once(js,"[tr('Result','النتيجة'),tr('Value','القيمة'),tr('Unit','الوحدة')]",
          "[tr('Result','النتيجة'),tr('Reported value','القيمة المعروضة'),tr('Unit','الوحدة'),tr('Calculation value','قيمة الحساب')]")
    js=once(js,'[pick(r.label),Number(r.value.toFixed(8)),pick(units[r.unit])]',
            '[pick(r.label),reported(r),pick(units[r.unit]),r.value]')
    return once(js,"rows.map(row=>row.map(quote).join(','))","rows.map(row=>Array.from({length:4},(_,i)=>quote(row[i]??'')).join(','))")


def roi_labels(s):
    # The multi-year worksheet uses initial capital, whereas the workbench
    # divides a single period's net benefit by initial plus operating costs.
    old,new=('العائد على الاستثمار','العائد على الاستثمار الأولي') if 'value="roi">العائد' in s else (
        'Return on investment','Return on initial investment')
    for key in ('value="roi">', 'id="c13-title-roi">'):
        s=once(s,key+old+'<',key+new+'<')
    return s


def case_rates(js):
    js=region(js,'      const digits=field.value.replace(', '      return value<=1000000000',
       r'''      const digits=field.value.trim().replace(/[٠-٩۰-۹]/g,c=>String(c.charCodeAt(0) & 15)).replace(/٬/g,',');
      if(!/^(?:\d+|\d{1,3}(?:,\d{3})+)$/.test(digits))return NaN;
      const value=Number(digits.replace(/,/g,''));
''')
    return once(js,'rate.textContent=percent.format(fraction);','''const points=Math.round((closed-reopened)*10000/total);
      rate.dir='ltr';
      rate.textContent=(points===0 && closed>reopened)?'<'+percent.format(.0001)
        :(points===10000 && closed-reopened<total)?'>'+percent.format(.9999)
        :percent.format(points/10000);''')


def pay_bands(js):
    # Rounding is in hundredths of a percentage point. The maximum numerator,
    # 10^11 halalas times 10^4, fits within the safe integer range.
    js=once(js,"  const ref=get('reference')",source('percent')+"  const ref=get('reference')")
    js=once(js,'const position=num(100*(x-a)/(b-a));',r'''const raw=100*(x-a)/(b-a);
    const rounded=Math.sign(x-a)*Math.round(10000*Math.abs(x-a)/(b-a))/100;
    const position=percentNumber(raw,rounded,num);''')
    return once(js,'    write(report);',r'''    write(report);
    if(position.startsWith('>')||position.startsWith('<')){
      const mark=document.createElement('bdi');
      mark.dir='ltr';
      const value=position+t('%','٪'), at=report.indexOf(value);
      mark.textContent=value;
      result.replaceChildren(report.slice(0,at),mark,report.slice(at+value.length));
    }''')


def apply(root):
    assets=root/'assets'
    for name,patch in (('site',case_rates),('careers',pay_bands),('tools',workbench),('calc13',worksheets),('lab',lab)):
        for folder in ([assets] if name=='tools' else [assets,assets/'paired']):
            f=folder/(name+'.js')
            f.write_text(patch(f.read_text(encoding='utf-8')),encoding='utf-8',newline='\n')
    for language in ['EN','AR']:
        name='SS-Sphere-Calculators-'+language
        path=assets/(name+'.zip')
        with ZipFile(path) as z:
            if z.namelist()!=[name+'.html']:
                raise ValueError('Unexpected offline worksheet')
            info=z.infolist()[0]
            html=roi_labels(worksheets(z.read(info).decode()))
        with ZipFile(path,'w') as z:
            z.writestr(info,html.encode())
