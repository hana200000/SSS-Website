"""Leave readable examples and real links when an individual script cannot start.

The common navigation and local tools use separate deferred scripts. A working
menu is not evidence that a calculator is ready. Enable controls from the
module which actually owns their listeners, including after language changes.
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONTROL_IDS = {
    '': ('quantity',),
    'toolkit': ('quantity',),
    'lab': ('dl-count',),
    'workbooks': ('kit-filter','kit-stage','kit-reset'),
    'library': ('search','kind','topic','language','clear'),
    'books': ('q7','lang7','reset7'),
    'journal': ('q7','lang7','topic7','year7','reset7'),
}
ENABLE = """document.querySelectorAll('main [data-wait]').forEach(el=>{
    el.disabled=false;
    el.removeAttribute('data-wait');
  });"""


def once(s, old, new):
    if s.count(old) != 1:
        raise ValueError('Unexpected activation markup near '+old[:70])
    return s.replace(old,new,1)


def prepare(root):
    assets = root/'assets'

    def amend(name, anchor, insert, before=False):
        path = assets/name
        s = path.read_text(encoding='utf-8')
        change = insert+'\n  '+anchor if before else anchor+'\n  '+insert
        path.write_text(once(s,anchor,change), encoding='utf-8',newline='\n')

    # Native Back can restore form values after every deferred module
    # has run. Recalculate from the controls without submitting or focusing.
    # These numeric offers are intentionally transient. Keep confirmations,
    # currencies and the choice to include names with that same form only.
    form = assets/'decision.js'
    offers = form.read_text(encoding='utf8')
    for attr in ('<select id="ssd-', '<label class="ss-check"><input id="ssd-'):
        offers=once(offers,attr,attr.replace(' id=', ' autocomplete="off" id='))
    terms = (HERE/'features/decision-review.js').read_text(encoding='utf8')
    offers=once(offers,'function render(data={},open=[]){',terms+"""
  function render(data={},open=[],translating=false){
    if(!translating)startReview();""")
    offers=once(offers,'    render(d,open);','    render(d,open,true);')
    offers=once(offers,'    const d=raw(), m=compute(d);','')
    grades="cols(i=>grades().map(([k,l])=>input(i+k,l,'')).join(''))"
    offers=once(offers,grades,grades+"""
        +'<div id="ssd-confirmScores" hidden>'+flag('scoresChecked',T(
          'I checked the scores against the revised offers.',
          'راجعت الدرجات على ضوء العروض المعدّلة.'))+'</div>'""")
    offers=once(offers,'    if(d.weighted){',"""    if(d.weighted){
      if(scoresNeedReview && !d.scoresChecked)
        problems.push(['scoresChecked',T('Check the scores for the revised offers.',
          'راجع الدرجات بعد تعديل العروض.')]);""")
    offers=once(offers,'function update(validate){',"""let appliedChoices=[];
  host.addEventListener('change',e=>{
    if(e.target.matches('#ssd-Aname,#ssd-Bname'))update(false,true);
  });
  window.addEventListener('pageshow',()=>{
    for(const [control,key,value] of appliedChoices){
      if(control.isConnected && control[key]!==value)control[key]=value;
    }
  });
  function update(validate,settledLabel=false){
    let d=raw(), m=compute(d);
    if(reconcileChecks(d,m,settledLabel)){d=raw();m=compute(d)}
    appliedChoices=all('select[data-field],input[data-field][type="checkbox"]').map(control=>{
      const key=control.type==='checkbox'?'checked':'value';
      return [control,key,control[key]];
    });""")
    form.write_text(offers,encoding='utf8',newline='\n')
    amend('tools.js',"window.addEventListener('hashchange',target);","""
  window.addEventListener('pageshow',()=>{
    const picker=at('picker');
    if(picker && picker.value!==model.id && !open(picker.value))picker.value=model.id;
  });""")
    amend('harbor.js','gauge();recalc();answer();',ENABLE+"""
  window.addEventListener('pageshow',()=>recalc());""")
    amend('front.js',"q.addEventListener('input',apply);cat.addEventListener('change',apply);apply();",
          "window.addEventListener('pageshow',()=>apply());")
    reading=assets/'reading-room.js'
    code=once(reading.read_text(encoding='utf8'),
        "window.addEventListener('pageshow', e => { if (e.persisted) apply(); });",
        "window.addEventListener('pageshow', () => apply());")
    reading.write_text(code,encoding='utf8',newline='\n')
    amend('workbooks.js',"filter();q.focus()};filter();",ENABLE)
    amend('desk.js',"window.addEventListener('hashchange',reveal);reveal();",ENABLE+"""
  window.addEventListener('pageshow',()=>show());""")
    # A data retry can recover a failed JSON request, but cannot install a
    # missing script or reconcile two cached versions. Leave the directory
    # and native links available without enabling any dead controls.
    amend('library.js',"const finder=window.SSFinder, stamp=document.querySelector('[data-catalog]');",
          """if(!finder || !stamp || stamp.dataset.catalog!==finder.revision){
    find('library-direct').firstChild.nodeValue=t(
      'Reload to retry search, or browse by title below. ',
      'أعِد تحميل الصفحة للبحث أو تصفّح العناوين أدناه. ');
    return;
  }""")
    # restore() owns the enabled/disabled state of conditional filters.
    amend('library.js','  restore();',ENABLE+"""
  find('library-direct').remove();
  if(!document.documentElement.classList.contains('ready')){
    search.closest('.filters').classList.remove('js');
    find('searchnote').classList.remove('js');
  }""", before=True)
    # WebKit may do its native fragment jump after the initial animation frame.
    # Match that jump to the actual picker, including a wrapped Arabic label.
    amend('paired/calc13.js',"function show(id) {", """const picker=root.querySelector('.c13-picker');
  function anchorAtPicker(active){
    if(!active || !picker.offsetHeight)return;
    const delta=active.getBoundingClientRect().top-picker.getBoundingClientRect().top;
    active.style.scrollMarginBlockStart=Math.max(0,delta)+'px';
  }
  if(window.ResizeObserver){
    lifetime.observe(ResizeObserver,()=>anchorAtPicker(cases.find(section=>!section.hidden))).observe(picker);
  }""", before=True)
    amend('paired/calc13.js',"for(const section of cases)section.hidden=section!==active;",
          "anchorAtPicker(active);")
    amend('paired/calc13.js',"lifetime.listen(window,'hashchange',visit);\n  visit();",
          """root.querySelectorAll('.c13-case input[readonly]').forEach(el=>{el.readOnly=false;});
  root.querySelector('.c13-static').remove();""")
    amend('paired/lab.js',"lifetime.listen(window,'pageshow',()=>refresh());\n  refresh();",
          ENABLE+"""
  root.querySelectorAll('form[inert]').forEach(form=>form.removeAttribute('inert'));
  root.querySelector('.dl-static').remove();""")
    amend('paired/staffing.js','compute(); form.hidden=false;',
          r"""// An already focused field gets no new focus event when the view changes.
  // Follow it only if it was in view. A reader can scroll away deliberately.
  let editor;
  function keepEditor(event) {
    if (!editor || document.activeElement !== editor.field) return;
    const field = editor.field;
    const box = field.getBoundingClientRect();
    if (!box.height) return;
    const viewport = window.visualViewport;
    const plain = !viewport || Math.abs(viewport.scale - 1) < .01;
    const bottom = plain && viewport ? viewport.offsetTop + viewport.height : innerHeight;
    const width = document.documentElement.clientWidth;
    const changed = editor.width !== width || editor.height !== innerHeight ||
      Math.abs(editor.size - box.height) > 1 || Math.abs(editor.bottom - bottom) > 1;
    // A scroll can precede a resize. Let the resize handle it, and ignore
    // rounding differences in the field's height while the reader scrolls.
    if (event?.type === 'scroll' && changed) return;
    const header = document.querySelector('body > header');
    const summary = form.querySelector('.sp-glance');
    const style = getComputedStyle(summary);
    const top = Math.max(0, plain && viewport ? viewport.offsetTop : 0,
      header?.getBoundingClientRect().bottom || 0,
      style.position === 'sticky' ? (parseFloat(style.top) || 0) + summary.offsetHeight : 0);
    let visible = box.bottom > top && box.top < bottom;
    if (plain && changed && editor.visible && bottom > top &&
        (box.top < top + 4 || box.bottom > bottom - 4)) {
      const centre = top + Math.max(0, (bottom - top - box.height) / 2);
      window.scrollBy({top:Math.round(box.top - centre), behavior:'instant'});
      visible = true;
    }
    editor = {field, width, height:innerHeight, size:box.height, bottom, visible};
  }
  lifetime.listen(form, 'focusin', event => {
    if (!fields.includes(event.target)) return;
    editor = {field:event.target};
    keepEditor();
  });
  lifetime.listen(form, 'focusout', () => { editor = null; });
  lifetime.listen(window, 'scroll', keepEditor, {passive:true});
  lifetime.listen(window, 'resize', keepEditor);
  if (window.visualViewport) lifetime.listen(window.visualViewport, 'resize', keepEditor);
  if (window.ResizeObserver) lifetime.observe(ResizeObserver, keepEditor).observe(form);""",before=True)
    amend('paired/staffing.js','compute(); form.hidden=false;',
          "document.getElementById('staffing-direct').remove();")

    # Keep page-specific rules in sheets these routes already download.
    for sheet, snippet in (
        ('decision.css','tool-start.css'), ('tools.css','tool-start.css'),
        ('library5.css','library-start.css'), ('staffing.css','staffing-start.css'),
        ('calc13.css','calculator-start.css')
    ):
        with (assets/sheet).open('a',encoding='utf-8',newline='\n') as f:
            f.write('\n'+(HERE/snippet).read_text(encoding='utf-8'))


def layout(s, page, prefix, ar, root):
    def t(en,arabic):
        return arabic if ar else en

    if page in CONTROL_IDS:
        for name in CONTROL_IDS[page]:
            attr='id="'+name+'"'
            s=once(s,attr,attr+' disabled data-wait')
    if page in ('','toolkit'):
        s,n=re.subn(r'<button (?=data-(?:q|ans)=)','<button disabled data-wait ',s)
        if n != (3 if page else 6):
            raise ValueError('Unexpected teaching controls')
    elif page in ('decision','workbench'):
        decision = page=='decision'
        host = 'decision' if decision else 'tools'
        kind = 'bid' if decision else 'savings'
        lang = 'ar' if ar else 'en'
        info = t('Live calculations need JavaScript. You can also use an Excel workbook.',
                 'تحتاج الحسابات التفاعلية إلى جافاسكربت. يمكنك أيضًا استخدام ملف إكسل.')
        title = (t('Download the bid comparison','نزّل ملف مقارنة العروض') if decision else
                 t('Download the savings and cost analysis','نزّل ملف تحليل الوفورات والتكلفة'))
        more = t('Browse all editable templates','تصفّح جميع النماذج القابلة للتعديل')
        link = f'/assets/templates/{kind}-{lang}.xlsx'
        kb = str(round((root / link[1:]).stat().st_size / 1000))
        size = t(kb, kb.translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩'))) + ' KB'
        start = (f'<div id="{host}"><div class="tool-start"><p>{info}</p>'
                 f'<a href="{link}" download>{title} <bdi dir="ltr">(XLSX · {size})</bdi></a>'
                 f'<a href="{prefix}templates/">{more}</a></div></div>')
        old = re.search(fr'<div id="{host}"></div><noscript>.*?</noscript>',s)[0]
        s=once(s,old,start)
    elif page=='calculators':
        s,n = re.subn(r'<input (?=id="c13-)','<input readonly ',s)
        if n!=75:
            raise ValueError('Unexpected calculator fields')
        notice = t('Examples stay read-only until the calculators load. You can review the formulas below.',
                   'تبقى الأمثلة للقراءة فقط حتى تكتمل تهيئة الحاسبات. يمكنك مراجعة المعادلات أدناه.')
        picker='<div class="c13-picker" hidden>'
        s=once(s,picker,'<div class="c13-slot">'+picker)
        s=once(s,re.search('<noscript>.*?</noscript>',s)[0],f'<p class="c13-static">{notice}</p></div>')
    elif page=='workbooks':
        count=s.count('<article class="v3-book"')
        if count<1:
            raise ValueError('Missing downloadable workbooks')
        total=t(f'{count} templates',
                f'عدد النماذج المعروضة {count}'.translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩')))
        empty='<p id="kit-count" role="status">'
        s=once(s,empty+'</p>',empty+total+'</p>')
    elif page=='lab':
        s,n=re.subn(r'<form class="js"','<form inert class="js"',s)
        if n!=2:
            raise ValueError('Unexpected cost forms')
        notice=t('Calculations need JavaScript. You can still use the review checklist below.',
                 'تحتاج الحسابات إلى جافاسكربت. يمكنك استخدام قائمة المراجعة أدناه.')
        s=once(s,re.search('<noscript>.*?</noscript>',s)[0],f'<p class="dl-static">{notice}</p>')
    elif page=='library':
        start='<section class="wrap library">'
        title=t('Browse all archive titles','تصفّح جميع عناوين الأرشيف')
        note=t('If search is unavailable, you can still browse by title or collection.',
               'إذا تعذّر البحث، يمكنك تصفّح العناوين أو المجموعات.')
        s=once(s,start,start+f'<p id="library-direct">{note} <a href="#archive-rest">{title}</a></p>')
    elif page=='staffing':
        title=t('See how to estimate staffing by hand','تعرّف على طريقة تقدير عدد الموظفين يدويًا')
        start=f'<p id="staffing-direct"><a href="#sp-method">{title}</a></p>'
        s=once(s,re.search('<noscript>.*?</noscript>',s)[0],start)
    return s
