"""Keep the library HTML, bilingual search runtime and data on one release."""
from datetime import date
from html import escape, unescape
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ARABIC = str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩')
MONTHS = ('يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر')
FORMATS = {'.docx':'Word DOCX وورد', '.xlsx':'Excel XLSX إكسل اكسل'}


def single(text, old, new):
    if text.count(old) != 1:
        raise ValueError('Unexpected library template near ' + old[:60])
    return text.replace(old, new, 1)


def index(root, rows, ar):
    """Distinguish the document, its playbook and its worked example."""
    prefix = '/ar/' if ar else '/'
    for row in rows:
        if row[0].startswith(prefix+'playbooks/#'):
            row[1] = 'نماذج تطبيقية' if ar else 'Playbooks'
        elif row[0].startswith(prefix+'templates/#'):
            row[1] = 'نماذج قابلة للتعديل' if ar else 'Editable templates'
        elif row[0].startswith(prefix+'calculators/#'):
            # A visitor can combine a calculation's name or acronym with its
            # type in either language, regardless of the current interface.
            row[3] += '\nCalculator\nCalculators\nحاسبة\nحاسبات'
            if row[0].endswith('#bids'):
                row[3]+='\nBid comparison calculator\nحاسبة مقارنة العروض التجارية'
            if row[0].endswith('#tco'):
                row[3] += ('\nTCO\nTCO calculator\nTotal cost of ownership'
                           '\nالتكلفة الإجمالية للملكية\nالتكلفة الكلية للملكية'
                           '\nتكلفة الملكية الإجمالية\nإجمالي تكلفة التملّك')
            elif row[0].endswith('#carrying'):
                row[3] += '\nInventory holding cost\nتكلفة الاحتفاظ بالمخزون'
    workbook = root/prefix.lstrip('/')/'workbooks/index.html'
    source = workbook.read_text(encoding='utf8')
    group = 'نموذج فارغ ومثال مكتمل' if ar else 'Blank form and worked example'
    cards = re.findall(r'<article class="v3-book"[^>]+>.*?</article>',source,re.S)
    if not cards:
        raise ValueError('Missing worked examples')
    for card in cards:
        key = re.search(r'\bid="([\w-]+)"',card)[1]
        title = unescape(re.sub(r'<[^>]*>','',re.search(r'<h2>(.*?)</h2>',card,re.S)[1]))
        attr = re.search(r'data-alias="([^"]+)"',card)
        alias = unescape(attr[1])
        files = re.findall(r'<a [^>]*href="([^"]+)"[^>]* download\b',card)
        if len(files)!=2:
            raise ValueError('Missing blank form or worked example for '+key)
        types = sorted({Path(f).suffix.lower() for f in files})
        keywords = ' '.join(FORMATS[ext] for ext in types)
        words = (alias+' '+keywords+' template templates editable download نموذج نماذج قالب قوالب تحميل تنزيل'
                 ' blank form worked example نموذج فارغ مثال مكتمل مثال محلول')
        # Put both language titles on equal footing for exact matches. Keep
        # abbreviations like RFI available as separate words in the full text.
        titles = re.split(r' (?=[\u0600-\u06ff])',alias.removesuffix(' '+key),maxsplit=1)
        terms = '\n'.join([words] + [re.sub(r' \([A-Z]+\)$','',name) for name in titles])
        rows.append([prefix+'workbooks/#'+key, group, title, terms, 'template'])
        source = single(source,attr[0],'data-alias="'+escape(words,quote=True)+'"')
    workbook.write_text(source,encoding='utf-8',newline='\n')
    from excellence import PAGES
    for slug,(titles,descriptions) in PAGES.items():
        aliases = ('KPI OTIF CSV spend performance contract coverage buyer workload manpower FTE local content supplier dashboards variance spend analytics الموردون المحتوى المحلي القوى العاملة عبء العمل أداء الإنفاق المشتريات مؤشرات الأداء'
                   if slug=='dashboard' else 'Procurement excellence library playbooks CPO التميز في المشتريات أدلة')
        rows.append([prefix+slug+'/', ('أدوات تفاعلية' if ar else 'Interactive tools'),
                     titles[ar], '\n'.join([*titles,*descriptions,aliases]), 'tool'])
    from leadership import catalog as leadership_rows
    rows.extend(leadership_rows(prefix,ar))
    import software_guides
    software_guides.index(rows,ar)
    import research
    research.index(rows,ar)
    import methods
    methods.index(rows,ar)
    import operating
    operating.index(rows,ar)
    import templates_desk
    templates_desk.index(rows,ar)
    import practice
    practice.index(rows,ar)
    from dashboard_views import index as dashboard_index
    dashboard_index(rows,ar)
    rows[0][-1].update(count=len(rows),date=software_guides.PUBLISHED)


def publish(root, prefix, original, stamp):
    """Refresh the visible archive date and the runtime integrity check together."""
    path = root / prefix.lstrip('/') / 'library' / 'index.html'
    text = path.read_text(encoding='utf-8')
    old = f'data-catalog="{original}"'
    text = single(text, old, 'data-catalog="'+stamp['version']+'"')
    updated = date.fromisoformat(stamp['date'])
    label = (f'{updated.day} {MONTHS[updated.month-1]} {updated.year}'.translate(ARABIC)
             if prefix == '/ar/' else f'{updated:%B} {updated.day}, {updated.year}')
    text, found = re.subn(r'(<p class="catalog-date"[^>]+>[^<]+)<time [^>]+>.*?</time>',
                          lambda m: m[1]+f'<time datetime="{updated}">{label}</time>', text)
    if found != 1:
        raise ValueError('Missing catalog date')
    path.write_text(text,encoding='utf-8',newline='\n')


def layout(text, ar):
    """Start with the search controls. Keep the original shortcuts and non-JS directory."""
    def t(en, arabic):
        return arabic if ar else en

    intro = '<section class="wrap library">'
    start = text.index('<nav class="sp-cross"')
    end = text.index('<div class="filters js">', start)
    shortcuts = single(text[start:end], intro, '')
    text = text[:start] + intro + text[end:]
    # The initial collection includes all resources. A topic is only
    # available after selecting the insights collection.
    topic = t('Insight topic','موضوع المقال')+'<span class="sel5"><select id="topic">'
    text = single(text, '<label>'+topic, '<label hidden>'+topic)
    # Result counts and network feedback must precede *both* kinds of results.
    feedback = re.search(r'<p id="counter".*?</p><p id="feedstatus".*?</p>',text)[0]
    text = single(text, feedback, '')
    archive = re.search(r'<details[^>]+id="archive-rest".*?</details>',text,re.S)[0]
    total = len(re.findall(r'<a ',archive))
    shown = len(re.findall(r'<article\b',text))
    if not total or not 0 < shown <= total:
        raise ValueError('Missing initial library entries')
    count = t(f'Showing {shown} of {total} archive entries',
              f'عرض {shown} من {total} مادة في الأرشيف'.translate(ARABIC))
    feedback = re.sub(r'(<p id="counter"[^>]*>)[^<]*',lambda m:m[1]+count,feedback)
    browse = t('Browse collections and tools', 'تصفّح المجموعات والأدوات')
    disclosure = f'<details class="catalog-links"><summary>{browse}</summary>{shortcuts}</details>'
    marker = '<section id="related-resources"'
    text = single(text, marker, disclosure + feedback + marker)
    ref = t('Site information','معلومات الموقع')
    text = single(text, '<option value="service">', f'<option value="reference">{ref}</option><option value="service">')
    description = t('Find a template, tool, article or term in English or Arabic.',
                    'ابحث عن نموذج أو أداة أو مقال أو مصطلح بالعربية أو الإنجليزية.')
    text = re.sub(r'<p class="lead">.*?</p>', '<p class="lead">'+description+'</p>', text, count=1)
    note = t('Search stays in your browser. Copied links and history include your search. The language filter applies only to the archive.',
             'يتمّ البحث في متصفّحك. تظهر كلمات البحث في السجلّ والروابط المنسوخة. ينطبق فلتر اللغة على الأرشيف فقط.')
    text = re.sub(r'(<p id="searchnote"[^>]*>).*?</p>',lambda m:m[1]+note+'</p>',text)
    return text


# Keep the search spelling rules shared at build time. Each section still works
# independently, even if the larger catalogue fails to load.
FOLD = r"""s => s.normalize('NFKD').toLowerCase()
    .replace(/[\p{M}\u0640\u200b-\u200f\u202a-\u202e\u2066-\u2069]/gu, '')
    .replace(/[ٱأإآ]/g,'ا').replace(/[ىی]/g,'ي').replace(/ک/g,'ك').replace(/ة/g,'ه')
    .replace(/[٠-٩۰-۹]/g, c => String(c.charCodeAt(0) & 15))
    .replace(/\b(?:[a-z]\.\s*){1,4}[a-z]\b\.?/g,s=>s.replace(/[.\s]/g,''))
    .replace(/[^\p{L}\p{N}]+/gu,' ').trim();"""


def prepare_collections(assets):
    def rewrite(name, start, stop, declaration, edits=()):
        file = assets/name
        text = file.read_text(encoding='utf-8')
        left = text.index(start)
        right = text.index(stop, left) + len(stop)
        text = single(text, text[left:right], 'const ' + declaration + ' = ' + FOLD)
        for old, new in edits:
            text = single(text,old,new)
        file.write_text(text,encoding='utf-8',newline='\n')

    rewrite('desk.js','const clean=s=>','.trim();','clean', (
        ("const id=location.hash.slice(1),card=$(id);", "const id=location.hash.slice(1),card=id ? $(id) : null;"),
    ))
    rewrite('careers.js','const clean = s =>','.trim();','clean')
    rewrite('sp-ai.js','const fold = text =>',';','fold')
    rewrite('sp-audit.js','const normalize = s =>',';','normalize')
    rewrite('reading-room.js','const normalize = s =>','.trim();','normalize', (
        ("requestAnimationFrame(() => card.scrollIntoView({block:'start'}));",
         """requestAnimationFrame(() => {
        card.scrollIntoView({block:'start'});
        card.focus({preventScroll:true});
      });"""),))
    rewrite('template13.js','const normalize = value =>','.trim();','normalize', (
        ("const search = page.querySelector",
         """const format = new Intl.NumberFormat(document.documentElement.lang === 'ar' ? 'ar-SA-u-nu-arab' : 'en');
  const search = page.querySelector"""),
        ("' (' + selected.length + ')'", "' (' + format.format(selected.length) + ')'"),
        (".textContent = String(count);", ".textContent = format.format(count);"),
        ("""if (target && target.element.hidden) {
      clear();
      target.element.scrollIntoView({block: 'start'});
    }""", """if (!target) return;
    const el = target.element;
    if (el.hidden) clear();
    el.tabIndex = -1;
    el.focus({preventScroll:true});
    el.scrollIntoView({block: 'start'});"""),
        ("apply(); revealLink();});", "apply(); if (!event.persisted) revealLink();});"),
        ("'pageshow', () =>", "'pageshow', event =>"),
        ("  apply();\n  revealLink();\n})();", "  apply();\n})();"),
    ))
    rewrite('workbooks.js','const norm=s=>','.trim();','norm', (
        (' function filter(){',r""" const index=new Map(cards.map(card=>[card,' '+norm(card.textContent+' '+card.dataset.alias)+' ']));
 const matches=(card,word)=>index.get(card).includes(/^(pr|rfi|rfp|rfq|raci|pqq|kpi)$/.test(word)?' '+word+' ':word);
 function filter(){"""),
        ("word=>norm(card.textContent+' '+card.dataset.alias).includes(word)", "word=>matches(card,word)"),
        ("document.querySelector('#kit-reset').onclick", """function reveal(){
   const target=cards.find(card=>card.id===location.hash.slice(1));
   if(!target)return;
   if(target.hidden){stage.value=q.value='';filter()}
   target.tabIndex=-1;
   target.focus({preventScroll:true});
   target.scrollIntoView({block:'start'});
 }
 addEventListener('hashchange',reveal);
 addEventListener('pageshow',event=>{filter();if(!event.persisted)reveal()});
 document.addEventListener('click',e=>{
   if(e.defaultPrevented||e.button||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
   const link=e.target.closest('a[href]');
   if(location.hash&&link?.href===location.href)reveal();
 });
 document.querySelector('#kit-reset').onclick"""),
    ))


def prepare(root, summaries):
    assets = root / 'assets'
    prepare_collections(assets)
    css = assets/'library5.css'
    css.write_bytes(css.read_bytes() + b'\n' + (HERE/'catalog.css').read_bytes())
    script = assets/'library.js'
    js = script.read_text(encoding='utf-8')
    # No confusing old result list under a failed search. The independent,
    # server-rendered title directory remains available, even with JS off.
    # A new filter invalidates the twelve initial cards. A request for the
    # next page should keep them in place, without losing keyboard focus or
    # jumping to the footer before the download completes.
    js = single(js, "if(!rows){snapshot();request();return;}", """if(!rows){
      snapshot();
      const filtered=!!(search.value.trim()||kind.value||language.value||topic.value);
      list.hidden=counter.hidden=more.hidden=filtered;
      request();return;
    }""")
    js = single(js, "pending=true;counter.setAttribute('aria-busy','true');",
                """pending=true;counter.setAttribute('aria-busy','true');
    more.setAttribute('aria-disabled','true');
    const buttonLabel=more.textContent;
    more.textContent=t('Loading…','جارٍ التحميل…');""")
    js = single(js,"status.append(retry);","""status.append(retry);
      more.hidden=true;
      if(page>1 && !list.hidden)retry.focus();""")
    js = single(js,"pending=false;counter.removeAttribute('aria-busy');",
                """pending=false;counter.removeAttribute('aria-busy');
      more.removeAttribute('aria-disabled');more.textContent=buttonLabel;""")
    js = single(js,"articleFocus=event.detail===0?", "if(pending)return;\n    articleFocus=event.detail===0?")
    js = single(js,"status.hidden=true;status.textContent='';render();",
                "status.hidden=true;status.textContent='';list.hidden=counter.hidden=false;render();")
    # Non-archive excerpts also have kind=insight. Include them for the
    # corresponding unfiltered collection, without leaking through topic filters.
    js = single(js,"return !language.value && k!=='insight' &&", "return !language.value && !topic.value &&")
    # Query the primary catalog and optional article text in parallel. The
    # first results, their order and the retry path are independent of that
    # second download. Only clamp a bookmarked page when all matches are in.
    extra = (HERE/'archive_text.js').read_text(encoding='utf-8')
    extra = single(single(extra,'@@EN@@',summaries[0]),'@@AR@@',summaries[1])
    js = single(js,'  function render(){',extra+'\n  function render(){')
    js = single(js,'      rows=await finder.load();',
                '      const data=finder.load();\n      loadExcerpts();\n      rows=await data;')
    js = single(js,'    const k=kind.value;',"""    excerptStatus();
    const incomplete=reading&&wantsText();
    const k=kind.value;""")
    js = single(js,'    if(words.length){\n      const exact=',
                '    if(words.length&&attached){\n      const exact=')
    js = single(js,'        row.description??=finder.padded(row.summary);\n','')
    js = single(js,'    page=Math.min(page,','    if(!incomplete)page=Math.min(page,')
    js = single(js,'none.hidden=hits.length+extras.length>0;',
                'none.hidden=incomplete||hits.length+extras.length>0;')
    js = single(js,'    if(requested)focusReturn();\n    requested=false;',
                '    if(requested)focusReturn();\n    if(!incomplete)requested=false;')
    script.write_text(js,encoding='utf-8',newline='\n')
