"""Check an assembled SS Sphere site without sending any requests outside loopback.

Requires Python 3.10+, lxml, Pillow and Playwright. Example from the checkout root:
python3 check_site.py ss-public --out /tmp/ss-review --axe path/to/axe.min.js
Use --chromium to choose a Chromium executable, or let Playwright use its own.
"""
from __future__ import annotations
import argparse
import asyncio
from collections import Counter, defaultdict
import functools
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import threading
from urllib.parse import urljoin, urlsplit, unquote
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from lxml import html
from PIL import Image

SITE = 'https://ss-sphere.com'
WCAG = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']
SMOKE = ['/ai/','/practice/','/audit/','/roadmap/','/desk/','/insights/', '/', '/hub/', '/decision/', '/lab/', '/templates/', '/contact/', '/toolkit/']


# The four international routes have their own independent alternate-language matrix.
LOCALES = {'en':'en_US','ar':'ar_SA','de':'de_DE','zh-Hans':'zh_CN','es':'es_ES',
           'fr':'fr_FR','pt-BR':'pt_BR','hi':'hi_IN','ja':'ja_JP'}
def edition(path):
    language = next((k for k in LOCALES if k!='en' and path.startswith('/'+k.lower()+'/')), 'en')
    source = path if language=='en' else path[len(language)+1:]
    available = LOCALES if source in ('/','/about/','/compare/','/field-guide/') else ('en','ar')
    versions = {lang:('' if lang=='en' else '/'+lang.lower())+source for lang in available}
    return language,source,{**versions,'x-default':source}


def valid_digest(file, lengths):
    if not file.is_file():
        return False
    suffix = file.stem.rsplit('-',1)[-1]
    return len(suffix) in lengths and sha256(file.read_bytes()).hexdigest().startswith(suffix)


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf8')


def redirects(root):
    mapping = {}
    for line in (root/'_redirects').read_text().splitlines():
        parts = line.split('# ',1)[0].split()
        if len(parts) >= 3 and parts[0].startswith('/') and parts[1].startswith('/'):
            mapping[unquote(parts[0])] = (parts[1],int(parts[2].rstrip('!')))
    return mapping


def rewrite(path, rules):
    if path in rules:
        return rules[path]
    for pattern, (dest, status) in rules.items():
        if pattern.endswith('*') and path.startswith(pattern[:-1]):
            return dest.replace(':splat', path[len(pattern)-1:]), status
    return None



# Download labels use decimal units. Check the visible figure and any spoken
# counterpart against the local file rather than against each other alone.
SIZE_LABEL = re.compile(r'(?<![\d.])(\d+)(?:\.(\d+))?\s*(KB|MB|م\.ب|ميغابايت|ميجابايت|كيلوبايت)(?!\w)', re.I)
DIGITS = str.maketrans('٠١٢٣٤٥٦٧٨٩٫','0123456789.')


def download_sizes(root, page, doc, files, issues, totals):
    shelf = page in ('/books/', '/ar/books/', '/reading-access/', '/ar/reading-access/')
    expected = {f'/assets/editions/book{i}.pdf' for i in (4, 5, 6)} if shelf else set()
    evidence = Counter()
    for a in doc.xpath('//main//a[@href]'):
        ref = a.get('href')
        if not ref.startswith('/assets/') or ref not in files:
            continue
        for source, label in (('visible', a.text_content()), ('aria-label', a.get('aria-label', ''))):
            for entry in SIZE_LABEL.finditer(label.translate(DIGITS)):
                unit = entry[3].upper()
                scale = 1_000 if unit in ('KB', 'كيلوبايت') else 1_000_000
                places = len(entry[2] or '')
                shown = int(entry[1] + (entry[2] or ''))
                length = (root / ref[1:]).stat().st_size
                rounded = (length * (10 ** places) + scale // 2) // scale
                totals['download_size_labels'] += 1
                if source == 'visible' and ref in expected:
                    evidence[ref] += 1
                    if places != 1 or scale != 1_000_000:
                        issues.append([page, 'book size in decimal MB to one place', ref])
                if shown != rounded:
                    issues.append([page, 'incorrect download size', ref, source, entry[0], length])
    for ref in sorted(expected):
        if evidence[ref] != 1:
            issues.append([page, 'missing or repeated book file size', ref])


def check_worksheet(sheet, lang, scope, issues):
    """Do not ship apparently editable examples if a file viewer strips scripts."""
    expected = '١٥ حاسبة · بلا اتصال' if lang == 'ar' else 'Offline · 15 calculators'
    reference = 'مراجع عبر الإنترنت' if lang == 'ar' else 'Online references'
    if (sheet.get('lang') != lang or sheet.xpath('//header/span/text()') != [expected]
            or len(sheet.xpath('//main[@data-examples]//p[@class="sheet-note" and normalize-space()]')) != 1
            or len(sheet.xpath('//p[@class="sheet-live" and normalize-space()]')) != 1):
        issues.append([scope, 'offline worksheet instructions'])
    fields = sheet.xpath('//input')
    if (len(fields) != 75 or any('readonly' not in f.attrib or 'required' in f.attrib for f in fields)
            or len(sheet.xpath('//section[@class="c13-case"]')) != 15
            or len(sheet.xpath('//div[@class="c13-method"]')) != 15
            or len(sheet.xpath('//div[@class="c13-actions" and @hidden]')) != 15
            or len(sheet.xpath('//div[@class="c13-result" and @hidden]')) != 15):
        issues.append([scope, 'offline worksheet examples'])
    cases = sheet.xpath('//section[@class="c13-case"]')
    links = sheet.xpath('//details[@class="sheet-static"]/nav//a')
    if (len(links) != 15 or len(sheet.xpath('//summary[@id="sheet-index"]')) != 1
            or len(cases) != 15 or any(
                case.get('tabindex') != '-1' or not case.get('id')
                or link.get('href') != '#'+case.get('id')
                or link.text_content() != case.xpath('string(./h2)')
                or len(case.xpath('./a[@href="#sheet-index" and @class="sheet-static sheet-up"]')) != 1
                for case, link in zip(cases, links))):
        issues.append([scope, 'offline example index'])
    refs = sheet.xpath('//p[@class="c13-refs"]')
    if len(refs) != 15 or not all(r.text and r.text.startswith(reference) for r in refs):
        issues.append([scope, 'offline worksheet reading links'])
    scripts = sheet.xpath('//script')
    ready = "root.closest('main').removeAttribute('data-examples');"
    if (len(scripts) != 1 or scripts[0].get('src') or not scripts[0].text
            or scripts[0].text.count(ready) != 1 or 'input.readOnly=false;' not in scripts[0].text):
        issues.append([scope, 'offline worksheet activation'])


def reference_languages(doc, page, scope, issues):
    """Check the rendered page, including the worksheet inside the Arabic ZIP."""
    expected = {'/books/': 4, '/calculators/': 6, '/desk/': 1, '/industries/': 1,
                '/learn/': 1, '/practice/': 8, '/value/': 1}
    if page not in expected:
        return
    targets = doc.xpath('//a[starts-with(@href,"https://") and @hreflang="en"]')
    if len(targets) != expected[page]:
        issues.append([scope, 'English reference count', len(targets), expected[page]])
    for link in doc.xpath('//a[starts-with(@href,"https://")]'):
        url = link.get('href')
        path = urlsplit(url).path
        english = link.get('hreflang') == 'en'
        if re.search(r'/(?:en|en-us)/', path) and not english:
            issues.append([scope, 'missing English destination language', url])
        label = link.text_content()
        if english and re.search(r'[\u0621-\u064a]', label) and label.count('بالإنجليزية') != 1:
            issues.append([scope, 'Arabic reference needs one English notice', url])
        if '/ar/' in path and (english or 'بالإنجليزية' in label):
            issues.append([scope, 'wrong language for Arabic destination', url])
    if page == '/calculators/':
        names = doc.xpath('//a[starts-with(@href,"https://")]/bdi[@lang="en" and @dir="ltr"]')
        if len(names) != 14:
            issues.append([scope, 'English organization names', len(names), 14])


def check_finder(page, doc, files, issues, totals):
    """Require every Word and Excel download to be reachable from a single localized search."""
    lang = 'ar' if page.startswith('/ar/') else 'en'
    wanted = {path for path in files if path.endswith(('.docx','.xlsx')) and
              re.search(r'-'+lang+r'(?:-(?:[a-f0-9]{18}|blank|example))?\.[^.]+$',path)}
    found, names = set(), {}
    anchors = {el.get('id'): el for el in doc.xpath('//*[@id]')}
    options = doc.xpath('//*[@id="sx-results"]//a[@data-kind and @href]')
    ids = [a.get('href')[1:] for a in options]
    listings = [obj.get('mainEntity',{}) for raw in doc.xpath('//script[@type="application/ld+json"]/text()')
                for obj in json.loads(raw).get('@graph',[]) if obj.get('@type')=='CollectionPage']
    if (len(listings)!=1 or len(ids)!=len(set(ids)) or listings[0].get('numberOfItems')!=len(ids) or
        [x['url'] for x in listings[0].get('itemListElement',[])]!=[SITE+page+'#'+k for k in ids]):
        issues.append([page,'template choices and structured search list differ'])
    for key in ids:
        if key not in anchors:
            issues.append([page,'missing template choice',key])
            continue
        linked = []
        for a in anchors[key].xpath('.//a[@href and @download]'):
            uri = a.get('href')
            if uri not in wanted:continue
            name = (a.get('download') or Path(uri).name).casefold()
            if name in names and names[name]!=uri:
                issues.append([page,'two downloads have the same suggested file name',name])
            names[name]=uri
            linked.append(uri)
            found.add(uri)
        if len(linked)!=(2 if key.startswith('practice-') else 1):
            issues.append([page,'unexpected number of template files',key,linked])
    if found!=wanted or not wanted:
        issues.append([page,'template search coverage',sorted(wanted-found),sorted(found-wanted)])
    totals['file_choices']+=len(options)
    totals['searchable_files']+=len(found)


def check_word_fields(package, name, issues, totals):
    w='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
    root=ET.fromstring(package.read('word/document.xml'))
    fields=root.findall('.//'+w+'sdtPr')
    if name.endswith('-example.docx'):
        totals['worked_word_examples']+=1
        return
    if not fields:
        issues.append([name,'no editable fields'])
        return
    glossary=ET.fromstring(package.read('word/glossary/document.xml'))
    prompts={item.get(w+'val') for item in glossary.findall('.//'+w+'docPartPr/'+w+'name')}
    for k in ('tag','id','alias'):
        values=[f.find(w+k).get(w+'val') for f in fields if f.find(w+k) is not None]
        if len(set(values))!=len(fields) or not all(values):
            issues.append([name,'missing or repeated field',k])
    for f in fields:
        hint=f.find(w+'placeholder/'+w+'docPart')
        if (hint is None or hint.get(w+'val') not in prompts or f.find(w+'alias') is None
            or f.find(w+'showingPlcHdr') is None or f.find(w+'lock') is not None):
            issues.append([name,'missing or locked input prompt'])
            break
    totals['word_forms']+=1
    totals['word_controls']+=len(fields)


def static(root, rules):
    files = {'/'+f.relative_to(root).as_posix() for f in root.rglob('*') if f.is_file()}
    indexable, ids, refs, edges = set(), {}, [], defaultdict(set)
    issues, offsite, totals = [], set(), Counter()
    share_images, share_digests = set(), set()
    suggested_downloads = {}
    metadata = {'title':defaultdict(list),'description':defaultdict(list)}
    catalogs = {}
    for lang in ('en','ar'):
        data = '/assets/finder-'+lang+'.json'
        rows = json.loads((root/data[1:]).read_text(encoding='utf8'))
        urls = [row[0] for row in rows]
        stamp = rows[0][6]
        if len(set(urls))!=len(rows) or len(rows)!=stamp['count']:
            issues.append([data,'catalog length or duplicate keys'])
        packed = list((root/'assets/v').glob('finder-'+lang+'-*.json'))
        if len(packed)!=1:
            issues.append([data,'missing or ambiguous prepared index'])
        else:
            ready = json.loads(packed[0].read_text(encoding='utf-8'))
            manifest = ready[0][6]
            if ([r[0] for r in ready]!=urls or manifest.get('language')!=lang or
                    not manifest.get('spelling') or any(manifest.get(k)!=v for k,v in stamp.items())):
                issues.append([data,'prepared index does not match the editable records'])
            totals['prepared_records'] += len(ready)
        catalogs[lang] = (stamp,urls)
        for url in urls:
            if not url.startswith('/') or url.startswith('//') or url.startswith('/ar/')!=(lang=='ar'):
                issues.append([data,'unexpected catalog destination',url])
            refs.append((data,url,'catalog'))
        totals['catalog_links'] += len(urls)
    if catalogs['ar'][1]!=['/ar'+url for url in catalogs['en'][1]]:
        issues.append(['finder','catalog language mismatch'])
    scripts = (root/'assets/library.js').read_text(encoding='utf-8')
    archives = list((root/'assets/v').glob('archive-text-*.json'))
    if not archives:
        issues.append(['library','missing search text'])
    for archive in archives:
        body = json.loads(archive.read_text(encoding='utf-8'))
        if (archive.name not in scripts or body['version']!=catalogs['en'][0]['version'] or
                not body['text'] or not all(isinstance(s,str) for s in body['text'])):
            issues.append([archive.name,'incorrect archive search data'])
        totals['prepared_archive_texts'] += len(body['text'])
    if '\n/assets/v/*\n  Cache-Control: public, max-age=31536000, immutable' not in (root/'_headers').read_text(encoding='utf8'):
        issues.append(['_headers','versioned cache rule'])
    for name in sorted(files):
        file = root/name[1:]
        if name.startswith('/assets/v/'):
            if not valid_digest(file,(18,20)):
                issues.append([name,'cache key does not match contents'])
            totals['versioned_assets'] += 1
        if file.suffix == '.zip':
            with ZipFile(file) as package:
                if package.testzip():
                    issues.append([name,'corrupt download archive'])
                members = package.namelist()
                if any(part.startswith('/') or '..' in part.split('/') for part in members):
                    issues.append([name,'invalid archive path'])
                if file.stem.startswith('SS-Sphere-Calculators-'):
                    lang = file.stem[-2:].lower()
                    target = f'https://www.mof.gov.sa/{lang}/new-tenders-procurement-low/local-content'
                    if (members!=[file.stem+'.html'] or
                            target not in package.read(members[0]).decode('utf-8')):
                        issues.append([name,'offline worksheet reference'])
                    else:
                        sheet = html.fromstring(package.read(members[0]).decode('utf-8'))
                        check_worksheet(sheet, lang, name, issues)
                        if lang == 'ar':
                            reference_languages(sheet, '/calculators/', name, issues)
                if file.parent.name in ('playbooks','templates'):
                    pattern = '*-'+file.stem[-2:]+'.docx' if file.parent.name=='playbooks' else '*.*x'
                    expected = {f.name for f in file.parent.glob(pattern) if f.suffix in ('.docx','.xlsx')}
                    for entry in members:
                        local = re.sub(r'^\d+-','',Path(entry).name)
                        if local not in expected or (file.parent/local).read_bytes()!=package.read(entry):
                            issues.append([name,'download mismatch',entry])
                        expected.discard(local)
                        totals['bundled_documents'] += 1
                    if expected:
                        issues.append([name,'missing documents',sorted(expected)])
                totals['download_archives'] += 1
        if file.suffix in ('.xlsx','.docx','.pptx'):
            with ZipFile(file) as z:
                if z.testzip():
                    issues.append([name,'corrupt package'])
                for part in z.namelist():
                    if part.endswith(('.xml','.rels')):
                        ET.fromstring(z.read(part))
                if file.suffix=='.docx':
                    check_word_fields(z,name,issues,totals)
            totals['office_packages'] += 1
        if file.suffix == '.css':
            css = re.sub(r'/\*.*?\*/','',file.read_text(encoding='utf8'),flags=re.S)
            for url in re.findall(r'url\(\s*["\x27]?([^"\x27)]+)',css):
                if not url.startswith('#'):
                    refs.append((name,url.strip(),'css'))
        if file.suffix != '.html':
            continue
        page = name.removesuffix('index.html')
        language, en, alternate = edition(page)
        doc = html.fromstring(file.read_text(encoding='utf8'))
        download_sizes(root, page, doc, files, issues, totals)
        if page in ('/templates/','/ar/templates/'):
            check_finder(page,doc,files,issues,totals)
        if doc.xpath('//a[not(@href) or not(normalize-space(@href))]'):
            issues.append([page,'link without a destination'])
        if doc.xpath('//input[@type="search" and not(@dir="auto")]'):
            issues.append([page,'search must follow the writing direction of the query'])
        if page in ('/library/','/ar/library/'):
            stamp = catalogs['ar' if page.startswith('/ar/') else 'en'][0]
            if doc.xpath('//@data-catalog')!=[stamp['version']]:
                issues.append([page,'catalog version mismatch'])
        if doc.xpath('//link[@rel="stylesheet" and not(starts-with(@href,"/assets/v/"))]'
                     '|//script[@src and not(starts-with(@src,"/assets/v/"))]'):
            issues.append([page,'unversioned script or stylesheet'])
        for a in doc.xpath('//a[@download and @href]'):
            uri=a.get('href')
            if uri.endswith(('.docx','.xlsx')):
                fname=(a.get('download') or Path(uri).name).casefold()
                previous=suggested_downloads.setdefault(fname,uri)
                if previous!=uri:
                    issues.append([page,'conflicting browser download names',fname,uri,previous])
        allids = doc.xpath('//@id')
        ids[page] = set(allids)
        if len(allids)!=len(ids[page]):
            issues.append([page,'duplicate id', [k for k,n in Counter(allids).items() if n>1]])
        for el in doc.xpath('//*[@href or @src or @poster or @srcset]'):
            for attr in ['href','src','poster']:
                if el.get(attr):
                    refs.append((page,el.get(attr),el.tag))
            for item in (el.get('srcset') or '').split(','):
                if item.strip():
                    refs.append((page,item.split()[0],'srcset'))
        for m in doc.xpath('//meta[@property="og:image" or @name="twitter:image"]/@content'):
            refs.append((page,m,'share image'))
        for data in doc.xpath('//script[@type="application/ld+json"]/text()'):
            try:
                json.loads(data)
                totals['structured_data'] += 1
            except ValueError as e:
                issues.append([page,'JSON-LD',str(e)])
        robots=' '.join(doc.xpath('//meta[@name="robots"]/@content')).lower()
        if 'noindex' not in robots:
            indexable.add(page)
            contact = ('/ar/contact/' if language == 'ar' else '/contact/')
            if not doc.xpath('//a[starts-with(@href,$href)]',href=contact):
                issues.append([page,'missing contact route'])
            if en == '/':
                if doc.xpath('//*[@id="risk-radar" or @id="exposure" or contains(@class,"ds-radar")]'):
                    issues.append([page,'supplier risk tool belongs in the field note'])
                totals['home_editions'] += 1
            if language not in ('en','ar'):
                labels = doc.xpath('//footer//div[@class="il-groups"]//a')
                if len(labels)!=30 or len({a.get('href') for a in labels})!=30:
                    issues.append([page,'expected fifteen paired destinations'])
                for a in labels:
                    refs2 = (a.get('aria-labelledby') or '').split()
                    if (len(refs2)!=2 or refs2[1]!=a.get('id') or a.get('lang')!=a.get('hreflang')
                            or not doc.xpath('//*[@id=$label and normalize-space()]',label=refs2[0])):
                        issues.append([page,'missing target or language in link name',a.get('href')])
                    totals['international_links'] += 1
            def meta_value(tag):
                return doc.xpath('//meta[@property=$key or @name=$key]/@content',key=tag)
            url = meta_value('og:image')
            if (len(url) != 1 or not url[0].startswith((SITE+'/assets/share/',SITE+'/assets/v/')) or
                    url != meta_value('og:image:secure_url') or url != meta_value('twitter:image') or
                    meta_value('og:image:type') != ['image/jpeg'] or
                    meta_value('og:image:width') != ['1200'] or meta_value('og:image:height') != ['630'] or
                    len(meta_value('og:image:alt'))!=1 or not meta_value('og:image:alt')[0].strip() or
                    meta_value('og:image:alt') != meta_value('twitter:image:alt')):
                issues.append([page,'missing or inconsistent link preview'])
            elif url[0] in share_images:
                issues.append([page,'duplicate link preview'])
            else:
                share_images.add(url[0])
                preview = root / url[0][len(SITE)+1:]
                keys=(16,) if preview.parent==root/'assets/share' else (18,20)
                if preview.suffix!='.jpg' or not valid_digest(preview,keys):
                    issues.append([page,'incorrect preview fingerprint'])
                else:
                    digest=sha256(preview.read_bytes()).digest()
                    if digest in share_digests:
                        issues.append([page,'duplicate preview content'])
                    share_digests.add(digest)
                    with Image.open(preview) as im:
                        im.load()
                        if im.format!='JPEG' or im.size!=(1200,630):
                            issues.append([page,'incorrect preview dimensions or type'])
                    totals['link_previews'] += 1
            if (meta_value('og:url') != [SITE+page] or
                    meta_value('og:locale') != [LOCALES[language]]):
                issues.append([page,'incorrect social URL or locale'])
            for key,vals in [('title',doc.xpath('//head/title/text()')),('description',doc.xpath('//meta[@name="description"]/@content'))]:
                if any(meta_value(prefix+key) != vals for prefix in ('og:', 'twitter:')):
                    issues.append([page,'inconsistent social '+key])
                if len(vals)!=1 or not vals[0].strip():
                    issues.append([page,key])
                else:
                    metadata[key][vals[0].strip()].append(page)
        if page=='/404.html':
            continue
        ar=language=='ar'
        if ar:
            reference_languages(doc, en, page, issues)
        for key,actual,expected in [
            ('lang',doc.get('lang'),language),
            ('dir',doc.get('dir'),'rtl' if ar else 'ltr'),
            ('h1 count',len(doc.xpath('//h1')),1),
            ('canonical',doc.xpath('//link[@rel="canonical"]/@href'),[SITE+page])
        ]:
            if actual!=expected:
                issues.append([page,key,actual,expected])
        tags=doc.xpath('//link[@rel="alternate"]/@hreflang')
        if language not in alternate or sorted(tags)!=sorted(alternate):
            issues.append([page,'hreflang set',tags,sorted(alternate)])
        for lang,path in alternate.items():
            alt=doc.xpath('//link[@rel="alternate" and @hreflang=$lang]/@href',lang=lang)
            if alt!=[SITE+path]:
                issues.append([page,'hreflang '+lang,alt,SITE+path])
    for key,values in metadata.items():
        for pages in values.values():
            if len(pages)>1:
                issues.append([key,'duplicate',pages])
    sitemap = [n.text for n in ET.parse(root/'sitemap.xml').iterfind('.//{*}loc')]
    if len(sitemap)!=len(set(sitemap)):
        issues.append(['sitemap.xml','duplicate entries'])
    for mismatch in sorted({SITE+p for p in indexable} ^ set(sitemap)):
        issues.append(['sitemap or indexability mismatch',mismatch])
    if 'Sitemap: '+SITE+'/sitemap.xml' not in (root/'robots.txt').read_text():
        issues.append(['robots.txt','sitemap'])
    for page, url, source in refs:
        if url.startswith(('data:','mailto:','tel:')):
            continue
        u=urlsplit(urljoin(SITE+page,url))
        if u.hostname not in ('ss-sphere.com','www.ss-sphere.com'):
            offsite.add(url)
            continue
        totals['internal_references']+=1
        path=unquote(u.path)
        frag=unquote(u.fragment)
        for step in range(6):
            red=rewrite(path,rules)
            if not red:
                break
            totals['redirects']+=1
            target=urlsplit(red[0])
            path=unquote(target.path)
            frag=unquote(target.fragment) or frag
        else:
            issues.append([page,'redirect loop',url])
            continue
        if path+'/' in ids:
            path+='/'
        path=path.removesuffix('index.html')
        if path not in ids and path not in files:
            issues.append([page,source,'missing',url])
        if source=='a' and path in ids:
            edges[page].add(path)
        if frag and path in ids:
            totals['fragments']+=1
            if frag not in ids[path]:
                if re.fullmatch(r'year-\d{4}|tools-[\w-]+|example-\d+',frag):
                    totals['js_fragments']+=1
                else:
                    issues.append([page,'missing anchor',url])
    seen={'/','/ar/'}
    depths=[len(seen)]
    while True:
        nxt=seen | {x for p in seen for x in edges[p]}
        if nxt==seen:
            break
        seen=nxt
        depths.append(len(seen))
    for page in sorted(indexable-seen):
        issues.append([page,'unreachable from homepage'])
    totals.update(files=len(files),html=len(ids),indexable=len(indexable),sitemap=len(sitemap),
                  external_links_not_followed=len(offsite),errors=len(issues))
    return sorted(indexable),dict(totals=totals,issues=issues,reachable_by_depth=depths)


class AuditServer(ThreadingHTTPServer):
    # Parallel browsers open multiple sockets per origin. The default queue of
    # five can drop requests on Windows before we even serve the first page.
    request_queue_size = 128


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        link=rewrite(unquote(urlsplit(self.path).path),self.server.rules)
        if link:
            self.send_response(link[1])
            self.send_header('Location',link[0])
            self.end_headers()
        else:
            try:
                super().do_GET()
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                # A second navigation may cancel the previous page's lazy loads.
                pass

    def end_headers(self):
        for k,v in self.server.headers.items():
            self.send_header(k,v)
        super().end_headers()


async def audit(browser, todo, base, axe, args, rows):
    context=await browser.new_context(reduced_motion='reduce',service_workers='block')
    page=await context.new_page()
    page.set_default_timeout(20000)
    errors=[]
    async def local_only(route):
        if route.request.url.startswith(base+'/'):
            await route.continue_()
        else:
            errors.append('external request blocked: '+urlsplit(route.request.url).netloc)
            await route.abort()
    await context.route('**/*',local_only)
    page.on('console',lambda m:errors.append(m.text[:400]) if m.type=='error' else None)
    page.on('pageerror',lambda e:errors.append(str(e)[:400]))
    page.on('response',lambda r:errors.append(str(r.status)+' '+r.url) if r.status>=400 else None)
    while todo:
        path=todo.pop()
        for width in args.widths:
            errors.clear()
            row={'path':path,'width':width,'violations':[]}
            try:
                await page.set_viewport_size({'width':width,'height':860})
                await page.goto(base+path,wait_until='load')
                await page.evaluate('''async()=>{await document.fonts.ready; await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))}''')
                metrics=await page.evaluate('''()=>({
                    viewport:document.documentElement.clientWidth,
                    scroll:document.documentElement.scrollWidth,
                    lang:document.documentElement.lang,
                    dir:document.documentElement.dir,
                    h1:document.querySelectorAll("h1").length,
                    blocked_controls:[...document.querySelectorAll('header .actions :is(a,button),header .brand,header .sp-entry,#nav>details>summary')]
                        .filter(el=>{
                          const {left,right,top,bottom,width,height}=el.getBoundingClientRect();
                          return width && height && top>=0 && bottom<=innerHeight && getComputedStyle(el).visibility==='visible'
                            && !el.contains(document.elementFromPoint((left+right)/2,(top+bottom)/2));
                        }).map(el=>el.id||el.className||el.innerText),
                    missing_controls:[...document.querySelectorAll("[aria-controls]")]
                        .flatMap(el=>el.getAttribute("aria-controls").trim().split(/ +/))
                        .filter(id=>!document.getElementById(id))
                })''')
                row.update(metrics)
                if metrics['scroll']>metrics['viewport']+1:
                    errors.append('horizontal overflow')
                if metrics['missing_controls']:
                    errors.append('missing aria-controls target')
                if metrics['blocked_controls']:
                    errors.append('blocked header control')
                if metrics['h1']!=1:
                    errors.append('h1 count')
                if (metrics['lang'],metrics['dir'])!=(edition(path)[0],'rtl' if path.startswith('/ar/') else 'ltr'):
                    errors.append('language or direction')
                if axe:
                    await page.evaluate(axe+'\n;void 0;')
                    result=await asyncio.wait_for(page.evaluate('''async tags=>{
                        const r=await axe.run(document,{runOnly:{type:'tag',values:tags},resultTypes:['violations']});
                        return {axe:axe.version,incomplete:r.incomplete.map(v=>v.id),
                            violations:r.violations.map(v=>({id:v.id,impact:v.impact,help:v.helpUrl,
                            nodes:v.nodes.map(n=>({target:n.target,why:n.failureSummary}))}))};
                    }''',WCAG),timeout=45)
                    row.update(result)
            except Exception as e:
                errors.append(str(e)[:450])
            row['errors']=list(dict.fromkeys(errors))
            rows.append(row)
            if errors or row['violations']:
                print(path,width,row['errors'][:2],[(v['id'],len(v['nodes'])) for v in row['violations']],flush=True)
            if len(rows)%20==0:
                print('Checked',len(rows),'page widths',flush=True)
                save(args.out/'browser.json',rows)
    await context.close()


async def run(args,pages,rules):
    from playwright.async_api import async_playwright
    root=args.site
    server=AuditServer(('127.0.0.1',0),functools.partial(Handler,directory=str(root)))
    server.rules=rules
    headers=(root/'_headers').read_text().splitlines()
    server.headers={}
    for line in headers[1:]:
        if not line.startswith(' '):
            break
        k,v=line.strip().split(':',1)
        server.headers[k]=v.strip()
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_port}'
    axe=args.axe.read_text() if args.axe else None
    if args.quick:
        pages=[p+u for u in SMOKE for p in ('','/ar')]
    rows=[]
    todo=pages[::-1]
    try:
        async with async_playwright() as p:
            browser=await p.chromium.launch(executable_path=args.chromium,args=['--disable-gpu'])
            version=browser.version
            # Recycle documents in bounded batches. A renderer failure in a long
            # archive run must not contaminate every subsequent URL.
            per_worker=max(1,64//len(args.widths))
            while todo:
                size=min(len(todo),per_worker*args.workers)
                chunk=[todo.pop() for _ in range(size)][::-1]
                await asyncio.gather(*(audit(browser,chunk,base,axe,args,rows)
                                       for _ in range(min(size,args.workers))))
            await browser.close()
    finally:
        server.shutdown()
        server.server_close()
        save(args.out/'browser.json',sorted(rows,key=lambda r:(r['path'],r['width'])))
    expected=Counter((path,width) for path in pages for width in args.widths)
    actual=Counter((r['path'],r['width']) for r in rows)
    untested=sum((expected-actual).values())+sum((actual-expected).values())
    failures=untested+sum(bool(r['errors'] or r['violations'] or (axe and 'axe' not in r)) for r in rows)
    return dict(chromium=version,requested_widths=args.widths,views=len(rows),pages=len(pages),
                axe_tags=WCAG if axe else [],axe_views=sum('axe' in r for r in rows),
                manual_review_rule_types=sorted({k for r in rows for k in r.get('incomplete',[])}),
                errors=sum(len(r['errors']) for r in rows),
                violation_nodes=sum(len(v['nodes']) for r in rows for v in r['violations']),
                coverage_mismatch=untested,failed_views=failures)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('site',type=Path)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--chromium',help='Local browser executable, defaults to Playwright Chromium')
    p.add_argument('--axe',type=Path,help='Path to trusted axe.min.js')
    p.add_argument('--workers',type=int,default=3)
    p.add_argument('--quick',action='store_true',help='Run the browser on thirteen journeys in both languages')
    p.add_argument('--static-only',action='store_true')
    p.add_argument('--widths',nargs='+',type=int,default=[320,1280])
    args=p.parse_args()
    if args.workers<1 or min(args.widths)<=0:
        p.error('Workers and widths must be positive')
    if args.out.resolve().is_relative_to(args.site.resolve()):
        p.error('Keep test evidence outside the published site')
    args.out.mkdir(exist_ok=True,parents=True)
    rules=redirects(args.site)
    pages,report=static(args.site,rules)
    save(args.out/'structure.json',report)
    summary={'structure':dict(report['totals'])}
    print(summary,report['issues'][:5],flush=True)
    if not args.static_only:
        summary['browser']=asyncio.run(run(args,pages,rules))
        print(summary['browser'])
    save(args.out/'summary.json',summary)
    return int(bool(summary['structure']['errors'] or summary.get('browser',{}).get('failed_views')))


if __name__=='__main__':
    raise SystemExit(main())
