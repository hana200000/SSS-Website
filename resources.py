"""Bilingual source repairs and usable template downloads for the archive build."""
from pathlib import Path
import re
from urllib.parse import urlsplit
from zipfile import ZipFile

LOCAL_CONTENT = ('https://www.mof.gov.sa/en/docslibrary/RegulationsInstructions/Documents/'
                 'Regulations%20on%20Preference%20for%20Local%20Content%20and%20Local%20SMEs%20'
                 'and%20Companies%20Listed%20on%20the%20Capital%20Market%20in%20Business%20and%20'
                 'Procurement%20Transactions2.pdf#page=3')
SALARY_PDF = 'https://johpartners.com/wp-content/uploads/2025/07/Salary-Guide-Market-Trends-JOH-Partners-2025.pdf#page=31'


def once(s,old,new):
    if s.count(old)!=1:
        raise ValueError(f'Resource template changed near {old[:60]}')
    return s.replace(old,new,1)


def templates(root,s,ar):
    """Populate real dialog destinations before JS customizes them per card."""
    cards = re.findall(r'<article class="tpl".*?</article>',s,re.S)
    suffix = 'ar' if ar else 'en'
    if not cards:
        raise ValueError('Missing template cards')
    for i,card in enumerate(cards):
        preview = re.search(r'href="(/assets/previews/[^"]+\.pdf)"',card)[1]
        files = re.findall(r'href="(/assets/templates/[^"]+\.(?:docx|xlsx))"',card)
        langs = ('ar','en') if ar else ('en','ar')
        if (len(files)!=2 or not preview.endswith('-'+suffix+'.pdf') or
                any(not Path(path).stem.endswith('-'+lang) for path,lang in zip(files,langs))):
            raise ValueError('Unexpected language order for '+preview)
        for ref in (preview,preview[:-4]+'.webp',*files):
            if not (root/ref[1:]).is_file():
                raise ValueError('Missing template file '+ref)
        updated = card
        for path in files:
            size = str(round((root/path[1:]).stat().st_size/1000))
            if ar:
                size = size.translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩'))
            download = re.search(r'<a href="'+re.escape(path)+r'".*?</a>',card,re.S)[0]
            # Keep the visible label verbatim and first for voice control.
            label, count = re.subn(r'aria-label="([^"]+) · (English|العربية) · (DOCX|XLSX) · \d+ KB"',
                                   lambda m:f'aria-label="{m[2]} {size} KB · {m[1]} · {m[3]}"',
                                   download)
            if count != 1:
                raise ValueError('Unknown template label for '+path)
            updated = once(updated, download, once(label,'</a>',
                           f' <small dir="ltr">{size} KB</small></a>'))
        s = once(s,card,updated)
        if i==0:
            s=once(s,'<a class="btn download6" download></a>',
                   f'<a class="btn download6" href="{files[0]}" download>'+('تنزيل' if ar else 'Download')+'</a>')
            s=once(s,'<a class="btn outline pdf6"',f'<a class="btn outline pdf6" href="{preview}"')
    # The kit is a larger mobile transfer than an individual template.
    kit = root/'assets/templates/SS-Sphere-Procurement-Kit.zip'
    size = f'{kit.stat().st_size / 1_000_000:.2f}'
    if ar:
        size = size.translate(str.maketrans('0123456789.','٠١٢٣٤٥٦٧٨٩٫'))
    label = ('نزّل الملفات الـ١٨' if ar else 'Download all 18 files')
    display = size + (' م.ب' if ar else ' MB')
    return once(s, f'</svg>{label} (ZIP)',
                f'</svg><span>{label} <span class="kit-size">(<bdi>ZIP</bdi> · {display})</span></span>')


# Always give visitors a useful independent option beside the relevant inquiry.
# Links contain no user-provided details. Retain the full introduction in print.
SERVICE_EXAMPLES={
    'entrepreneurship':('desk/#packs','Compare pack costs','قارن تكلفة العبوات'),
    'partnerships':('guides/scorecards/','Read a field guide','اقرأ دليلًا تطبيقيًا'),
    'philanthropy':('brief/','Plan a purchase','خطّط لعملية شراء'),
    'recruitment':('careers/#roles','Review job profiles','راجع الأوصاف الوظيفية'),
    'speaking':('speaking/','Explore talk topics','استعرض موضوعات المحاضرات'),
    'training':('learn/#negotiation','Try a negotiation','جرّب التفاوض'),
    'volunteering':('academy/','Try a buying decision','جرّب قرارًا شرائيًا'),
}

def service_actions(s,ar,topic):
    base='/ar/' if ar else '/'
    link=base+'contact/?topic='+topic
    route,en,arabic=SERVICE_EXAMPLES[topic]
    current=re.findall(r'<a href="'+re.escape(link)+r'" class="btn"\s*>([^<]+)</a>',s)
    if len(current)!=1:raise ValueError('Missing service inquiry '+topic)
    label=arabic if ar else en
    intro=re.search(r'<p class="lead">[^<]*</p>',s)[0]
    pair=f'<div class="review-actions"><a href="{link}">{current[0]}</a><a href="{base}{route}">{label}</a></div>'
    return once(s,intro,intro+pair)


def consulting(s, ar, topic):
    """Let a visitor inspect the deliverable before making an inquiry."""
    prefix = '/ar/' if ar else '/'
    name = 'عبدالمجيد آل شريم' if ar else 'Abdulmajeed Al Sheraim'
    inquiry = 'ناقش قرارك معي' if ar else 'Discuss a decision'
    example = 'نموذج مذكرة قرار' if ar else 'Read a sample memo'
    award = ('فازت <bdi>Strategic Sourcing Sphere</bdi> بجائزة <bdi>WorldCC</bdi> للتميّز في إدارة العقود بعد الترسية لعام ٢٠٢٥ عن منطقة أوروبا والشرق الأوسط وأفريقيا.'
             if ar else 'WorldCC named Strategic Sourcing Sphere the 2025 EMEA winner for Post-Award Contract Excellence.')
    source = 'اطّلع على النتائج' if ar else 'View the WorldCC results'
    lead = re.search(r'<p class="lead">[^<]*</p>',s)[0]
    original = re.search(r'<a href="'+prefix+r'renewal-memo/" class="textlink"\s*>[^<]+</a>',s)[0]
    s = once(s,original,'')
    actions = f'''<div class="review-actions">
 <a href="{prefix}contact/?topic={topic}">{inquiry}</a>
 <a href="{prefix}renewal-memo/">{example}</a></div>'''
    s = once(s,lead,lead+actions)
    # The professional recognition applies to the credited organization,
    # and links to the award organizer's own description of the work.
    credit = f'''<div class="review-credit">
 <a href="{prefix}about/">{name}</a>
 <p>{award} <a href="https://info.worldcc.com/iea-emea-region" rel="external noreferrer">{source}</a></p></div>'''
    aside = re.search(r'<aside[^>]*>.*?</aside>',s[s.index('<main'):],re.S)[0]
    return once(s,aside,once(aside,'</aside>',credit+'</aside>'))


# An Arabic caption can conceal a change of language. Keep the publisher URL
# intact, including its query and fragment. Only the reviewed records below
# and links with an explicit English route get a destination language.
ENGLISH_RECORDS = {
    'https://link.springer.com/book/10.1007/978-3-658-08620-6',
    'https://link.springer.com/book/10.1007/978-3-319-57651-0',
    'https://onlinelibrary.wiley.com/doi/book/10.1002/9781119205098',
    'https://learn.microsoft.com/power-query/connectors/textcsv',
}
SOURCE_ANCHOR = re.compile(r'(<a\b[^>]*\shref="(https://[^"]+)"[^>]*)>(.*?)</a>', re.S)


def arabic_references(source, page):
    """Read the final links after substituting local versions of sources."""
    def describe(match):
        opening, url, name = match.groups()
        # Pronounce an English organization name independently of the
        # language of its page. The two attributes have different purposes.
        if page == 'calculators' and re.fullmatch(r'<bdi>[A-Za-z ]+</bdi>', name):
            name = name.replace('<bdi>', '<bdi lang="en" dir="ltr">', 1)
        if url in ENGLISH_RECORDS or re.search(r'/(?:en|en-us)/', urlsplit(url).path):
            if ' hreflang=' not in opening:
                opening += ' hreflang="en"'
            if re.search(r'[\u0621-\u064a]', name) and 'بالإنجليزية' not in name:
                name += ' (بالإنجليزية)'
        return opening + '>' + name + '</a>'

    return SOURCE_ANCHOR.sub(describe, source)


# A ZIP member has no site-wide styles, navigation or language switch.
SHEET_CSS = """/* This worksheet also works as a standalone file. Size controls and grids
   against their available space, including when a reader enlarges text. */
.c13 [hidden]{display:none!important}
.c13-field input{width:100%;min-width:0}
main[data-examples] .c13-case[hidden]{display:block!important}
main[data-examples] :is(.c13-picker,.c13-actions,.c13-result,.sheet-live){display:none!important}
.sheet-note{margin-block:1rem 2rem;border-inline-start:.25rem solid #007161;background:#eff9f6;padding:.9rem 1rem;color:#17395a;line-height:1.65}
.c13-field input:read-only{background:#f3f6f8;color:#193852}
@media screen{
  body{overflow-wrap:anywhere}
  header{display:flex;flex-wrap:wrap;gap:.35em 1.5em;align-items:center;justify-content:space-between;padding:1rem max(5vw, (100vw - 1140px) / 2)}
  header span{color:#c5e983}
  .c13{container:sheet / inline-size}
  .c13 :is(.c13-heading,.c13-layout,.c13-fields,.c13-field)>*{min-width:0}
  .c13-layout>div:first-child{container:entries / inline-size}
  .c13-field input{padding:.5rem .65rem}
  .c13 :is(button,select){max-width:100%;min-height:44px}
  .c13 :is(button,select,input):focus-visible{outline-offset:3px}
  .c13 :is(button,select){padding-block:.54rem}
  .c13 button{white-space:normal;overflow-wrap:anywhere}
  .c13-heading :is(h1,p){margin:0}
  .c13-numbers dl>div>*{min-width:0}
  @container sheet (max-width:52em){
    .c13-heading,.c13-layout{grid-template-columns:minmax(0,1fr);gap:1rem}
    .c13-picker select{width:100%}
  }
  @container entries (max-width:32em){
    .c13-fields{grid-template-columns:minmax(0,1fr)}
    .c13-field{grid-template-rows:auto;grid-row:auto}
  }
  @container sheet (max-width:19em){
    .c13-heading h1{font-size:clamp(1.25em,14.5cqi,2em)}
    .c13-case h2{font-size:clamp(1.2em,14cqi,1.65em)}
    .c13 button{padding-inline:.46em}
    .c13-result,.c13-method{padding-inline:.55em}
  }
  @media(max-width:42em){
    header{gap:.1rem .8rem;text-align:start}
    header span{width:100%}
    .c13{padding-block-start:1.25rem}
  }
}
.c13 .sheet-note{margin-block:1rem 1.25rem}
main:not([data-examples]) .sheet-static{display:none!important}
@media screen{
  main[data-examples] :is(.c13-heading,.c13-layout){grid-template-columns:minmax(0,1fr)}
  main[data-examples] .c13-case{scroll-margin-block-start:1rem}
  main[data-examples] .c13-case:focus-visible{outline:2px solid #bc5700;outline-offset:.4rem}
  main[data-examples] .c13-case+.c13-case{margin-block-start:1.5rem;padding-block-start:2rem;border-block-start:1px solid #bbcbd4}
  .sheet-static summary{cursor:pointer;min-block-size:44px;font-weight:700;padding:.75rem 1rem;color:#fff;background:#0a3155;line-height:1.55;scroll-margin-block:1rem}
  .sheet-static summary::marker{color:#c5e983}
  .sheet-static nav{padding:1rem 1.5rem;border:1px solid #bbcbd4}
  .sheet-static ol{list-style-type:decimal;margin:0;padding-inline-start:1.85rem;display:grid;column-gap:2.5rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,17em),1fr))}
  :lang(ar) .sheet-static ol{list-style-type:arabic-indic}
  .sheet-static li{color:var(--c13-green);padding-inline:.25rem}
  .sheet-static li a,.c13 .sheet-static.sheet-up{display:flex;align-items:center;min-height:44px;padding-block:.5rem;line-height:1.55}
  .c13 .sheet-static.sheet-up{inline-size:fit-content;margin-block-start:.7rem}
  .c13 details.sheet-static{margin-block-end:2rem}
  .c13 :is(summary,a):focus-visible{outline:3px solid #bc5700;outline-offset:3px}
  @container sheet (max-width:19em){
    .sheet-static nav{padding:.4rem}
    .sheet-static ol{padding-inline-start:1.5rem}
    .sheet-static li{padding-inline:0}
  }
}
@media print{
  .sheet-static{display:none!important}
  .c13-field,.c13-numbers dl>div{break-inside:avoid}
  .c13 :is(h1,h2,h3,.c13-question){break-after:avoid}
  main[data-examples] .c13-case+.c13-case{break-before:page}
}
"""
SHEET_READY = """  // A filtered or interrupted script must leave readable, static examples.
  for (const input of root.querySelectorAll('.c13-case input[readonly]')) {
    input.required=true;
    input.readOnly=false;
  }
  root.querySelector('.sheet-note').hidden=true;
  root.closest('main').removeAttribute('data-examples');
"""


def static_examples(text, lang):
    """Expose the examples by name when the interactive picker is unavailable."""
    ar = lang == 'ar'
    label = 'فهرس الأمثلة' if ar else 'Index of examples'
    top = 'العودة إلى فهرس الأمثلة' if ar else 'Back to the index'
    cases = re.findall(r'<section id="([a-z0-9-]+)"[^>]*>\s*<h2[^>]*>([^<]+)</h2>', text)
    keys = [key for key, _ in cases]
    if (len(cases) != 15 or len(set(keys)) != 15 or text.count('</section>') != 15
            or keys != re.findall(r'<option value="([a-z0-9-]+)">', text)):
        raise ValueError('Check the offline index against the available calculators')
    choices = ''.join(f'<li><a href="#{key}">{title}</a></li>' for key, title in cases)
    index = ('<details class="sheet-static"><summary id="sheet-index">'+label+'</summary>'
             '<nav aria-labelledby="sheet-index"><ol>'+choices+'</ol></nav></details>')
    link = f'<a class="sheet-static sheet-up" href="#sheet-index">{top}</a>'
    text = once(text,'<section id="bids"',index+'\n    <section id="bids"')
    text = text.replace('class="c13-case">','class="c13-case" tabindex="-1">')
    return text.replace('</section>',link+'</section>')


def prepare_worksheet(text, lang):
    """Keep all fifteen worked examples readable if scripts cannot start."""
    if lang == 'ar':
        edition = 'نسخة بلا اتصال · 13'
        count = '١٥ حاسبة · بلا اتصال'
        intro = 'عدّل المثال. جميع المبالغ بالريال السعودي. تجري الحسابات في متصفحك وتعود القيم الأصلية عند تغيير اللغة.'
        live = 'عدّل أرقام المثال في متصفّحك. المبالغ بالريال السعودي. نزّل مذكرة القرار للاحتفاظ بالنتيجة.'
        noscript = 'فعّل جافاسكربت للحساب والتنزيل. يمكنك قراءة الأمثلة والمعادلات أدناه.'
        readonly = 'الأمثلة للقراءة فقط. المبالغ بالريال السعودي. لتعديل القيم وتنزيل مذكرة القرار، افتح الملف في متصفّح يدعم تشغيل جافاسكربت.'
        refs = 'للقراءة'
        links = 'مراجع عبر الإنترنت'
    else:
        edition = 'Offline edition · 13'
        count = 'Offline · 15 calculators'
        intro = 'Edit the example. All amounts are in SAR. Calculations run in your browser. Changing language resets the numbers.'
        live = 'Edit an example in your browser. Amounts are in SAR. Download a memo to keep your result.'
        noscript = 'Enable JavaScript for live calculations and downloads. The examples and formulas are available below.'
        readonly = 'These examples are read-only. Amounts are in SAR. Open the file in a browser that runs JavaScript to edit values and download a decision memo.'
        refs = 'Further reading'
        links = 'Online references'
    header = ('<header><bdi dir="ltr" lang="en">Strategic Sourcing Sphere</bdi>'
              f'<span>{count}</span></header>')
    text = once(text,'</style>',SHEET_CSS+'</style>')
    text = once(text,f'<header>Strategic Sourcing Sphere · {edition}</header>',header)
    text = once(text,'<main>','<main data-examples>')
    text = once(text,f'<p>{intro}</p>',f'<p class="sheet-live">{live}</p>')
    text = once(text,f'<noscript>{noscript}</noscript>',f'<p class="sheet-note">{readonly}</p>')
    prefix = '<p class="c13-refs">'
    if text.count(prefix+refs+' · ') != 15 or text.count(' required aria-describedby=') != 75:
        raise ValueError('Check offline examples, references and fields')
    text = text.replace(prefix+refs+' · ',prefix+links+' · ')
    text = text.replace(' required aria-describedby=',' readonly aria-describedby=')
    text = static_examples(text, lang)
    # Do not present editable values or actions until the first result is ready.
    end = "  window.addEventListener('hashchange',visit);\n  visit();\n"
    return once(text,end+'})();',end+SHEET_READY+'})();')


def offline_calculators(root, lang, ministry):
    """The portable worksheet has its own reference list inside a one-file ZIP."""
    name = 'SS-Sphere-Calculators-'+lang.upper()
    path = root/'assets'/(name+'.zip')
    with ZipFile(path) as archive:
        if archive.namelist()!=[name+'.html']:
            raise ValueError('Unexpected worksheet archive '+name)
        info = archive.infolist()[0]
        text = once(archive.read(info).decode('utf8'),LOCAL_CONTENT,ministry)
    if lang == 'ar':
        text = arabic_references(text, 'calculators')
    text = prepare_worksheet(text, lang)
    # Reuse the original ZIP metadata to avoid a different file on each build.
    with ZipFile(path,'w') as archive:
        archive.writestr(info,text.encode('utf8'))



def publication_sizes(root, text, spelled_arabic):
    """Keep the shelf and the accessible reading guide in step with the PDFs."""
    for number in (4, 5, 6):
        path = f'/assets/editions/book{number}.pdf'
        size = (root / path[1:]).stat().st_size
        if size < 1:
            raise ValueError(f'Empty publication {path}')
        tenths = (size + 50_000) // 100_000  # Decimal MB, rounded to the nearest tenth
        figure = f'{tenths // 10}.{tenths % 10}'
        if spelled_arabic:
            figure = figure.translate(str.maketrans('0123456789.', '٠١٢٣٤٥٦٧٨٩٫'))
        label = figure + (' ميغابايت' if spelled_arabic else ' MB')
        # Match just the full-file link. Leave page links, titles and units in
        # other components alone, even if their previous figures were equal.
        anchor = re.compile(r'<a\b[^>]*\bhref="' + re.escape(path) + r'"[^>]*>.*?</a>', re.S)
        links = anchor.findall(text)
        if len(links) != 1:
            raise ValueError(f'Expected one publication link for {path}')
        updated, count = re.subn(r'[0-9٠-٩]+(?:[.٫][0-9٠-٩]+)? (?:ميغابايت|MB)', label, links[0])
        if count != 1:
            raise ValueError(f'Expected one file-size label for {path}')
        text = once(text, links[0], updated)
    return text


def apply(root):
    source = Path(__file__).resolve().parent
    (root/'404.html').write_bytes((source/'missing.html').read_bytes())
    (root/'assets/missing.css').write_bytes((source/'missing.css').read_bytes())
    for ar in (False,True):
        lang = 'ar' if ar else 'en'
        folder = root/'ar' if ar else root
        page = folder/'calculators/index.html'
        ministry = f'https://www.mof.gov.sa/{lang}/new-tenders-procurement-low/local-content'
        s = once(page.read_text(encoding='utf8'),LOCAL_CONTENT,ministry)
        if ar:
            s = arabic_references(s, 'calculators')
            for section in ('books', 'desk', 'industries', 'learn', 'practice', 'value'):
                ref = folder/section/'index.html'
                original = ref.read_text(encoding='utf8')
                ref.write_text(arabic_references(original, section), encoding='utf8', newline='\n')
        offline_calculators(root,lang,ministry)
        page.write_text(s,encoding='utf8',newline='\n')
        page = folder/'guides/scorecards/index.html'
        route = '/ar/savings/' if ar else '/savings/'
        action = 'جرّب المثال مع أرقامك' if ar else 'Try this with your figures'
        s = once(page.read_text(encoding='utf8'),'</aside>',
                 f'<a class="textlink" href="{route}">{action}</a></aside>')
        page.write_text(s,encoding='utf8',newline='\n')
        page = folder/'careers/index.html'
        # The publisher retired the PDF (HTTP 410). Keep the original source
        # and year explicit. Its current services page is not the cited report.
        s = page.read_text(encoding='utf8')
        anchor = re.search(r'<a class="textlink" href="'+re.escape(SALARY_PDF)+r'">[^<]+</a>',s)[0]
        citation = ('المصدر هو دليل الرواتب الصادر عن <bdi>JOH Partners</bdi> لعام ٢٠٢٥، ص ٣١. لم يعد الملف متاحًا في رابط النشر الأصلي.'
                    if ar else 'These figures come from the 2025 JOH Partners Salary Guide, p. 31. The publisher has retired the original PDF link.')
        s = once(s,anchor,f'<p><small>{citation}</small></p>')
        page.write_text(s,encoding='utf8',newline='\n')
        for section in ('books', 'reading-access'):
            page = folder/section/'index.html'
            source_html = page.read_text(encoding='utf8')
            page.write_text(publication_sizes(root, source_html, ar and section == 'reading-access'),
                            encoding='utf8', newline='\n')
        page = folder/'templates/index.html'
        page.write_text(templates(root,page.read_text(encoding='utf8'),ar),encoding='utf8',newline='\n')
        for topic in SERVICE_EXAMPLES:
            page=folder/'services'/topic/'index.html'
            page.write_text(service_actions(page.read_text(encoding='utf8'),ar,topic),encoding='utf8',newline='\n')
        for route,topic in [('advisory','advisory'),('services/consulting','consulting')]:
            page = folder/route/'index.html'
            page.write_text(consulting(page.read_text(encoding='utf8'),ar,topic),encoding='utf8',newline='\n')
