"""Check an assembled SS Sphere site without sending any requests outside loopback.

Requires Python 3.10+, lxml and Playwright. Example from the checkout root:
python3 check_site.py ss-public --out /tmp/ss-review --axe path/to/axe.min.js
Use --chromium to choose a Chromium executable, or let Playwright use its own.
"""
from __future__ import annotations
import argparse
import asyncio
from collections import Counter, defaultdict
import functools
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import threading
from urllib.parse import urljoin, urlsplit, unquote
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from lxml import html

SITE = 'https://ss-sphere.com'
WCAG = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']
SMOKE = ['/ai/','/practice/','/audit/','/roadmap/','/desk/','/insights/', '/', '/hub/', '/decision/', '/lab/', '/templates/', '/contact/', '/toolkit/']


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


def static(root, rules):
    files = {'/'+f.relative_to(root).as_posix() for f in root.rglob('*') if f.is_file()}
    indexable, ids, refs, edges = set(), {}, [], defaultdict(set)
    issues, offsite, totals = [], set(), Counter()
    metadata = {'title':defaultdict(list),'description':defaultdict(list)}
    for name in sorted(files):
        file = root/name[1:]
        if file.suffix in ('.xlsx','.docx','.pptx'):
            with ZipFile(file) as z:
                if z.testzip():
                    issues.append([name,'corrupt package'])
                for part in z.namelist():
                    if part.endswith(('.xml','.rels')):
                        ET.fromstring(z.read(part))
            totals['office_packages'] += 1
        if file.suffix == '.css':
            css = re.sub(r'/\*.*?\*/','',file.read_text(),flags=re.S)
            for url in re.findall(r'url\(\s*["\x27]?([^"\x27)]+)',css):
                if not url.startswith('#'):
                    refs.append((name,url.strip(),'css'))
        if file.suffix != '.html':
            continue
        page = name.removesuffix('index.html')
        doc = html.fromstring(file.read_text(encoding='utf8'))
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
            for key,vals in [('title',doc.xpath('//title/text()')),('description',doc.xpath('//meta[@name="description"]/@content'))]:
                if len(vals)!=1 or not vals[0].strip():
                    issues.append([page,key])
                else:
                    metadata[key][vals[0].strip()].append(page)
        if page=='/404.html':
            continue
        ar=page.startswith('/ar/')
        en=page[3:] if ar else page
        for key,actual,expected in [
            ('lang',doc.get('lang'),'ar' if ar else 'en'),
            ('dir',doc.get('dir'),'rtl' if ar else 'ltr'),
            ('h1 count',len(doc.xpath('//h1')),1),
            ('canonical',doc.xpath('//link[@rel="canonical"]/@href'),[SITE+page])
        ]:
            if actual!=expected:
                issues.append([page,key,actual,expected])
        for lang,path in [('en',en),('ar','/ar'+en),('x-default',en)]:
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
            except (BrokenPipeError, ConnectionResetError):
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
                    missing_controls:[...document.querySelectorAll("[aria-controls]")]
                        .flatMap(el=>el.getAttribute("aria-controls").trim().split(/ +/))
                        .filter(id=>!document.getElementById(id))
                })''')
                row.update(metrics)
                if metrics['scroll']>metrics['viewport']+1:
                    errors.append('horizontal overflow')
                if metrics['missing_controls']:
                    errors.append('missing aria-controls target')
                if metrics['h1']!=1:
                    errors.append('h1 count')
                if (metrics['lang'],metrics['dir'])!=(('ar','rtl') if path.startswith('/ar/') else ('en','ltr')):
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
    server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(root)))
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
            await asyncio.gather(*(audit(browser,todo,base,axe,args,rows) for _ in range(args.workers)))
            await browser.close()
    finally:
        server.shutdown()
        server.server_close()
        save(args.out/'browser.json',sorted(rows,key=lambda r:(r['path'],r['width'])))
    failures=sum(bool(r['errors'] or r['violations']) for r in rows)
    return dict(chromium=version,requested_widths=args.widths,views=len(rows),pages=len(pages),
                axe_tags=WCAG if axe else [],axe_views=sum('axe' in r for r in rows),
                manual_review_rule_types=sorted({k for r in rows for k in r.get('incomplete',[])}),
                errors=sum(len(r['errors']) for r in rows),
                violation_nodes=sum(len(v['nodes']) for r in rows for v in r['violations']),
                failed_views=failures)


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
