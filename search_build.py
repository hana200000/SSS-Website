"""Move fixed bilingual search text processing out of the visitor's browser.

The source archives carry a JavaScript tokenizer. Keep these helpers in sync
with that tokenizer. Compare every search field and spelling suggestion in
check_search_index.py when the content, source archives or Python version changes.
"""
import re
import unicodedata as u

CODES = frozenset('boq cap cpo eoq fte grn jd pqq roi raci kpi moq ncr npv otif po pr rfi rfp rfq rop sla sow tco uom vfm'.split())
TRANSLATE = str.maketrans('ٱأإآىیكة٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹','ااااييكه01234567890123456789')
DOTS = re.compile(r'(?<![a-z0-9_])(?:[a-z]\.\s*){1,3}[a-z](?![a-z0-9_])\.?')
HIDE = re.compile(r'[\u0640\u200b-\u200f\u202a-\u202e\u2066-\u2069]')
ARTICLE = re.compile(r'^[وبف]?ال(?=[ء-ي]{3})')


def normalize(s):
    text = HIDE.sub('',u.normalize('NFKD',s).lower())
    text = ''.join(c for c in text if not u.category(c).startswith('M')).translate(TRANSLATE)
    text = DOTS.sub(lambda m: re.sub(r'[.\s]','',m[0]),text)
    return re.sub(r'[\W_]+',' ',text).strip()


def stem(w):
    if w.endswith('s') and w[:-1] in CODES:
        return w[:-1]
    return ARTICLE.sub('',w)


def padded(s):
    return ' '+' '.join(stem(w) for w in normalize(s).split())+' '


def wordlist(s):
    acc=[]
    for letter in s+' ':
        if u.category(letter)[0] in 'LM':
            acc.append(letter)
        elif acc:
            yield ''.join(acc)
            acc.clear()


def pack(raw, language):
    """Keep the readable JSON for maintenance. Publish the ready fields at immutable URLs."""
    compiled=[]
    summaries=[]
    lexicon={}
    for row in raw:
        href,group,label,extra,kind=row[:5]
        archive=row[5] if len(row)>5 else None
        for token in wordlist(label+' '+extra):
            key=stem(normalize(token))
            if len(key.encode('utf-16-le'))>=10 and key.isalpha():
                lexicon.setdefault(key,token)
        fields=[padded(label),padded(' '.join([group,label,extra])),
                [padded(s) for s in extra.split('\n')[1:]]]
        compiled.append([href,group,label,fields,kind,archive[:3] if archive else None])
        if archive:
            summaries.append(padded(archive[3]))
    # Keys contain letters and labels contain letters and optional combining
    # marks. Neither can contain an ASCII space or colon.
    words=' '.join(key if key==label else key+':'+label for key,label in lexicon.items())
    compiled[0].append({**raw[0][6], 'language':language, 'spelling':words})
    return compiled,summaries


def single(source, before, after):
    if source.count(before)!=1:
        raise ValueError('Unexpected search runtime near '+before[:50])
    return source.replace(before,after,1)


def runtime(js):
    pos=js.index('  function prepare(raw)')
    end=js.index('  function rank(index',pos)
    js=js[:pos]+r"""  function prepare(raw) {
    return raw.filter(r => Array.isArray(r) && r.length >= 6 &&
      r.slice(0,3).every(v=>typeof v==='string' && v.trim()) &&
      /^\/(?:[a-z0-9-]+\/)*(?:#[a-z0-9-]+)?$/i.test(r[0]))
      .map(([href,group,label,fields,kind,archive])=>{
        const [title,text,aliases]=fields;
        if(typeof title!=='string'||typeof text!=='string'||!Array.isArray(aliases)||
           !aliases.every(v=>typeof v==='string')||
           (archive&&(!Array.isArray(archive)||archive.length!==3)))throw new Error('Missing fields');
        return {href,group,label,title,text,aliases,kind,archive,description:''};
      });
  }
"""+js[end:]
    # File and calculator requests should surface the actual asset ahead of a
    # definition, mention in a post or a case that happens to mention "Word".
    # Unqualified terms keep their established ordering.
    js=single(js,"    const phrase=' '+parts.join(' ')+' ', rows=[];",r"""    const phrase=' '+parts.join(' ')+' ', rows=[];
    const needsCalculation=parts.some(k=>/^(?:calculators?|حاسبه|حاسبات)$/.test(k));
    const needsFile=parts.some(k=>/^(?:templates?|downloads?|workbooks?|xlsx|excel|word|docx|وورد|ورد|اكسل|نموذج|نماذج|قالب|قوالب|تحميل|تنزيل)$/.test(k));""")
    js=single(js,"      rows.push({r,score});","""      const requested=(needsCalculation && r.href.includes('/calculators/#')) ||
         (needsFile && r.kind==='template' && /\\/(?:workbooks|templates)\\/#/.test(r.href));
      rows.push({r,score:score+(requested?64:0)});""")
    # The site dialog should lead with the named destination. Keep the shared
    # ranker untouched for library filters, spelling and more specific queries.
    js=single(js,"  function render() {",r"""  const destinations=new Map();
  for(const [path,queries] of [
    ['savings/', ['calculate savings','procurement savings calculator','savings calculator','net savings','savings calculation','cost savings','calculate cost savings','حساب الوفورات','حساب التوفير','حساب الوفر','حاسبة الوفورات','حاسبة التوفير','وفورات المشتريات','صافي الوفورات','حساب وفورات المشتريات','احتساب الوفورات']],
    ['compare/', ['compare offers','offer comparison','compare quotes','compare prices','compare bids','delivered cost','compare delivered costs','مقارنة العروض','قارن العروض','مقارنة الأسعار','مقارنة عروض الأسعار','قارن عرضين','مقارنة التكلفة']],
    ['decision/', ['decision memo','offer decision memo','bid decision memo','مذكرة القرار','مذكرة الترسية']],
    ['gcc/', ['Etimad','Etimad tenders','Saudi public tenders','منصة اعتماد','اعتماد','منافسات اعتماد','local content','Saudi local content','المحتوى المحلي','المحتوى المحلي السعودي']],
    ['dashboard/', ['dashboard','procurement dashboard','procurement KPI dashboard',
      'لوحة التحكم','لوحة المشتريات','لوحة الأداء','لوحة المؤشرات','لوحة مؤشرات المشتريات',
      'لوحة تحكم المشتريات','لوحة أداء المشتريات','لوحة مؤشرات أداء المشتريات']],
    ['procurement-journey/', ['procurement journey','procurement process','procurement lifecycle','procurement stages','RACI','RACI matrix','responsibility matrix','SLA','service level agreement','رحلة المشتريات','مراحل المشتريات','دورة المشتريات','إجراءات المشتريات','مصفوفة المسؤوليات','توزيع المسؤوليات','مستوى الخدمة','اتفاقية مستوى الخدمة']],
    ['procurement-maturity/', ['maturity','procurement maturity','maturity assessment','individual assessment','organisation maturity','organization maturity','organizational assessment','organisational assessment','organizational maturity','organisational maturity','تقييم النضج','نضج المشتريات','تقييم نضج المشتريات','تقييم فردي','تقييم مؤسسي','تقييم المؤسسة','نضج المؤسسة','النضج المؤسسي']],
    ['dashboard/#suppliers', ['supplier dashboard','suppliers dashboard','supplier performance dashboard','لوحة الموردين','لوحة المورّدين','لوحة أداء الموردين','مؤشرات الموردين']],
    ['dashboard/#spend', ['spend dashboard','spending dashboard','لوحة الإنفاق','لوحة المصروفات','لوحة تحليل الإنفاق']],
    ['dashboard/#competition', ['competition dashboard','competition','single bidder','لوحة المنافسة','المنافسة','عرض وحيد']],
    ['dashboard/#contracts', ['contract dashboard','contracts dashboard','contract coverage','لوحة العقود','تغطية العقود','التغطية بالعقود']],
    ['dashboard/#value', ['value dashboard','savings dashboard','لوحة القيمة','لوحة الوفورات']],
    ['dashboard/#local', ['local content dashboard','Saudi local content dashboard','لوحة المحتوى المحلي','لوحة المحتوى المحلي السعودي']],
    ['dashboard/#people', ['manpower','workforce','workload','capacity','buyer capacity','workforce dashboard','manpower dashboard','القوى العاملة','عبء العمل','أعباء العمل','الطاقة الاستيعابية','لوحة القوى العاملة','لوحة الكوادر']],
    ['sourcing-studio/', ['sourcing studio','استوديو التوريد','أستوديو المشتريات','ستوديو التوريد']],
    ['sourcing-studio/rfp/', ['RFP','request for proposal','request for proposals','RFP builder',
      'طلب تقديم عروض','طلب تقديم العروض','إعداد طلب عروض','إعداد طلب تقديم عروض']],
    ['excellence/', ['procurement excellence','procurement excellence library','excellence library',
      'مكتبة التميز في المشتريات','مكتبة تميز المشتريات','التميز في المشتريات']],
    ['about/', ['CV','executive CV','executive profile','السيرة الذاتية','الملف التنفيذي']],
    ['portfolio/', ['portfolio','leadership portfolio','ملف الإنجازات','محفظة الإنجازات']]
  ]){
    for(const query of queries)destinations.set(words(query).join(' '),t('/','/ar/')+path);
  }
  const localQueries=new Set(['local content','Saudi local content','المحتوى المحلي','المحتوى المحلي السعودي'].map(q=>words(q).join(' ')));
  function render() {""")
    js=single(js,"    let parts=words(input.value), rows=rank(index,parts), label='';",r"""    let parts=words(input.value), rows=rank(index,parts), label='';
    const query=parts.join(' '), destination=destinations.get(query);
    if(destination){
      const priority=[destination];
      if(localQueries.has(query))priority.push(t('/','/ar/')+'dashboard/#local');
      const matches=priority.map(href=>index.find(r=>r.href===href)).filter(Boolean);
      rows=[...matches,...rows.filter(r=>!priority.includes(r.href))];
    }""")
    pos=js.index('  let vocabulary;')
    end=js.index('    for(const [i,term] of parts.entries())',pos)
    js=js[:pos]+"""  let vocabulary, spelling;
  function correction(index,parts){
    if(!parts.some(k=>k.length>=5&&!strict(k)))return null;
    if(!vocabulary){
      vocabulary=new Map();
      for(const spec of spelling.split(' ')){
        const [key,label=key]=spec.split(':');
        vocabulary.set(key,label);
      }
    }
"""+js[end:]
    return single(js,'        const data=prepare(rows);',"""        if(stamp.language!==t('en','ar')||typeof stamp.spelling!=='string'||!stamp.spelling)
          throw new Error('Catalog language or spelling mismatch');
        spelling=stamp.spelling;
        const data=prepare(rows);""")
