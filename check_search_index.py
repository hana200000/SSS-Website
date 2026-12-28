"""Verify the compact search index against the original browser algorithm.

Run on loopback with check_journeys.py. Browser tests cover the main site,
archive recovery, mixed versions, typing during a slow request and bookmarks.
"""
from pathlib import Path
from zipfile import ZipFile
from urllib.parse import urlsplit
from playwright.sync_api import expect
from check_journeys import main

# Build expectations using the original script in the website archive. This is
# intentionally independent of search_build.py and the new browser data reader.
with ZipFile(Path(__file__).with_name('ss-pages.zip')) as bundle:
    script = bundle.read('assets/front.js').decode('utf-8')
reference = script[script.index('  const codes'):script.index('  function emphasize')]
compare = """async ({lang,core,summary})=>{
  const t=(en,ar)=>lang==='ar'?ar:en;
""" + reference + r"""
  const read=url=>fetch(url).then(r=>{if(!r.ok)throw Error(url);return r.json();});
  const [raw,pack,archive]=await Promise.all([read('/assets/finder-'+lang+'.json'),read(core),read(summary)]);
  const original=prepare(raw);
  const runtime=await SSFinder.load();
  const stamp=pack[0][6];
  if(stamp.version!==SSFinder.revision || stamp.version!==raw[0][6].version ||
     stamp.version!==archive.version || stamp.language!==lang ||
     runtime.length!==raw.length || runtime.length!==original.length)throw Error('Revision or length');
  let n=0;
  const same=(a,b,key)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error('Mismatch '+key);};
  for(const [i,row] of original.entries()){
    const r=runtime[i];
    for(const key of ['href','group','label','text','title','aliases','kind'])same(row[key],r[key],row.href+key);
    same(row.archive?.slice(0,3)||null,r.archive,row.href+' metadata');
    if(row.archive)same(padded(row.summary),archive.text[n++],row.href+' excerpt');
  }
  same(n,archive.text.length,'archive size');
  correction(original,['zzzzzz']);
  const pairs=stamp.spelling.split(' ').map(spec=>{const [k,v=k]=spec.split(':');return [k,v];});
  same(Array.from(vocabulary),pairs,'ordered spelling pairs');
  for(const q of ['R.F.P.','rfps','KPI','PO','۱٢3','المشتريات','تكلفة الملكية','proccurement','suppler','التخطيط','النفاوض']){
    const parts=words(q);
    same(SSFinder.words(q),parts,'query '+q);
    const paths=rows=>rows.map(r=>r.href);
    same(paths(rank(original,parts)),paths(SSFinder.rank(runtime,parts)),'order '+q);
    const suggestion=item=>item?[item.parts,item.label,paths(item.rows)]:null;
    same(suggestion(correction(original,parts)),suggestion(SSFinder.correction(runtime,parts)),'correction '+q);
  }
  return [raw.length,n,pairs.length];
}"""


def check(browser, origin, language):
    prefix = '/ar/' if language=='ar' else '/'
    ctx = browser.new_context(viewport={'width':390,'height':844},reduced_motion='reduce',
                              service_workers='block',locale='ar-SA' if language=='ar' else 'en-US')
    errors, requests, held = [], [], []
    mode = 'normal'
    page = ctx.new_page()
    page.set_default_timeout(8000)
    page.on('pageerror',lambda e: errors.append(str(e)))

    def local(route):
        req = route.request
        if req.method!='GET' or not req.url.startswith(origin+'/'):
            errors.append('Unexpected external request')
            return route.abort()
        path = urlsplit(req.url).path
        if path.startswith('/assets/v/') and path.endswith('.json'):
            requests.append(path)
            if '/archive-text-' in path:
                if mode=='hold':
                    held.append(route)
                    return
                if mode=='fail':
                    return route.abort()
                if mode=='old':
                    return route.fulfill(json={'version':'old','text':[]})
                if mode=='short':
                    return route.fulfill(json={'version':version,'text':[' ']})
            elif mode=='wrong-language':
                rows = route.fetch().json()
                rows[0][6]['language'] = 'ar' if language=='en' else 'en'
                return route.fulfill(json=rows)
        return route.continue_()

    ctx.route('**/*',local)
    loc=page.locator
    home=origin+prefix
    library=home+'library/'
    open_site=loc('#find-open')
    box=loc('#search')
    retry=loc('#feedstatus button')
    related=loc('#lib-hits a[href="'+prefix+'templates/#rfp"]')
    extra=loc('#list a[href^="'+home+'library/i-367a03cb851dac25/"]')
    try:
        page.goto(home)
        open_site.click()
        expect(loc('#find-list a').first).to_be_visible()
        assert len(requests)==1 and '/finder-'+language+'-' in requests[0]
        core=requests[0]
        page.goto(library)
        version=page.locator('[data-catalog]').get_attribute('data-catalog')
        loc('#more').click()
        expect(loc('#list article')).to_have_count(24)
        loc('#kind').select_option('template')
        box.fill('RFP')
        expect(related).to_be_visible()
        assert requests==[core,core],requests
        mode='hold'
        loc('#kind').select_option('')
        expect(loc('#feedstatus')).to_be_visible()
        expect(related).to_be_visible()
        expect(loc('#more')).to_be_hidden()
        assert len(held)==1
        asset=requests[-1]
        assert '/archive-text-' in asset
        box.fill('transportation')
        expect(extra).to_have_count(0)
        held.pop().continue_()
        expect(extra).to_be_visible()
        expect(loc('#feedstatus')).to_be_hidden()
        expect(related).to_have_count(0)
        assert requests==[core,core,asset]
        mode='normal'
        counts=page.evaluate(compare,dict(lang=language,core=core,summary=asset))
        print('PASS search data',browser.browser_type.name,language,*counts,flush=True)

        # Refresh, switch filters while a secondary download is in progress
        # and then allow it to arrive. A late completion must preserve reset.
        page.goto(library)
        mode='hold'
        box.fill('RFP')
        expect(related).to_be_visible()
        assert len(held)==1
        loc('#clear').click()
        expect(loc('#feedstatus')).to_be_hidden()
        held.pop().continue_()
        expect(box).to_have_value('')
        expect(loc('#list article')).to_have_count(12)
        box.fill('transportation')
        expect(extra).to_be_visible()
        assert not held
        mode='normal'
        page.goto(library+'#q=عمليات&page=2')
        expect(loc('#list article')).to_have_count(18)
        assert 'page=2' in page.url
        expect(loc('#feedstatus')).to_be_hidden()
        print('PASS search timing',browser.browser_type.name,language,flush=True)

        for problem in ('fail','old','short'):
            mode=problem
            page.goto(library)
            box.fill('RFP')
            expect(related).to_be_visible()
            expect(retry).to_be_visible()
            assert not loc('#more').is_visible()
            box.fill('transportation')
            expect(extra).to_have_count(0)
            expect(retry).to_be_visible()
            mode='normal'
            retry.click()
            expect(extra).to_be_visible()
            expect(box).to_be_focused()
            expect(loc('#feedstatus')).to_be_hidden()
        mode='wrong-language'
        page.goto(library)
        box.fill('RFP')
        expect(retry).to_be_visible()
        expect(related).to_have_count(0)
        mode='normal'
        retry.click()
        expect(related).to_be_visible()
        expect(loc('#feedstatus')).to_be_hidden()
        assert not errors, errors
        print('PASS search retry',browser.browser_type.name,language,flush=True)
    finally:
        for route in held: route.abort()
        ctx.close()


def scenarios(browser, origin):
    for language in ('en','ar'):
        check(browser, origin, language)


if __name__=='__main__':
    main(scenarios)
