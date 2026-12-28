"""Exercise every local collection title, facet combination, cover and page reference.
Only GET requests to the disposable loopback server are allowed.
"""
import re
from urllib.parse import urlparse
from check_journeys import main, expect

ROUTES = [
    ('workbooks', '#kit-filter', '.v3-book', 'h2', 25, '#kit-reset', 0),
    ('playbooks', '#pb13-search', '.pb13-entry', 'h2', 24, '#pb13-reset', 0),
    ('journal', '#q7', '.issue7', 'h3', 83, '#reset7', 9),
    ('books', '#q7', '.volume7', 'h3', 13, '#reset7', 0),
    ('dictionary', '#term-q', '.term5', 'summary strong', 60, '#term-reset', 0),
    ('library/linkedin', '#rr-q', '.rr-item', 'h2', 149, '#rr-reset', 12),
]
FACETS = {
    'workbooks': ['stage'], 'playbooks': ['sector','stage','use','level'],
    'journal': ['lang','topic','year'], 'books': ['lang'],
    'library/linkedin':['credit','topic','lang','where'], 'dictionary':['stage']
}

FILTER = r"""(els,[qs,title,facets,limit])=>{
 const q=document.querySelector(qs);
 const run=s=>{q.value=s;q.dispatchEvent(new Event('input',{bubbles:true}))};
 const covered={titles:0,variants:0,filters:0};
 const selects=Array.from(document.querySelectorAll('main select'));
 if(selects.length!==facets.length)throw Error('Unexpected filters');
 const changed=s=>s.dispatchEvent(new Event('change',{bubbles:true}));
 for(const el of els){
    const t=el.querySelector(title)?.textContent.trim();
    if(!t)throw Error(el.id);
    run(t);
    if(el.hidden)throw Error('Missing title: '+t);
    covered.titles++;
    for(const v of [t.replaceAll('ة','ه'),t.replaceAll('ي','ی').replaceAll('ك','ک').replace(/[٠-٩]/g,c=>String(c.charCodeAt(0)&15))]){
       if(v===t)continue;
       run(v);
       if(el.hidden)throw Error('Missing keyboard alternative: '+v);
       covered.variants++;
    }
 }
 run('');
 const values=selects.map(s=>Array.from(s.options,o=>o.value));
 const attrs=els.map(e=>facets.map(k=>e.dataset[k]));
 if(attrs.some(a=>a.some(v=>!v)))throw Error('Missing data on a card');
 function combos(a){
   const d=a.length;
   if(d<facets.length){
     for(const v of values[d]){selects[d].value=v;combos(a.concat(v))}
   }else{
     changed(selects[d-1]);
     let total=0;
     for(let i=0;i<els.length;i++){
       const included=a.every((v,j)=>!v||v===attrs[i][j]);
       if(included)total++;
       if(els[i].hidden===(included&&(!limit||total<=limit)))throw Error('Unexpected filter result '+els[i].id+' '+a);
     }
     const more=document.getElementById('more7')||document.getElementById('rr-more');
     if(limit&&more.hidden!==(total<=limit))throw Error('Incorrect more button '+a);
     const num=document.querySelector('#pb13-total');
     if(num&&Number(num.textContent.replace(/[٠-٩]/g,c=>String(c.charCodeAt(0)&15)))!==total)throw Error('Incorrect result count '+a);
     covered.filters++;
   }
 }
 combos([]);
 for(const s of selects)s.value='';
 changed(selects[0]);
 return covered;
}"""


def verify_reader(p, ar):
    loc=p.locator
    art=loc('[data-art]')
    expect(art).to_have_count(13)
    viewed=0
    for link in art.all():
        code=link.get_attribute('data-art')
        pages=[x for x in link.get_attribute('data-pages').split(',') if x]
        link.focus()
        p.keyboard.press('Enter')
        expect(loc('#reader7')).to_be_visible()
        for i,part in enumerate(['']+pages):
            if i:
                p.keyboard.press('ArrowLeft' if ar else 'ArrowRight')
            key=code+('-'+part if part else '')+'.webp'
            img=loc('#image7')
            expect(img).to_have_attribute('src','/assets/editions/'+key)
            assert img.evaluate('async e=>{await e.decode();return e.naturalWidth>0 && !!e.alt}')
            assert loc('#number7').inner_text() in loc('#caption7').inner_text()
            if pages:
                assert loc('#prev7').is_enabled()==(i>0)
                assert loc('#next7').is_enabled()==(i<len(pages))
            else:
                expect(loc('#next7')).to_be_hidden()
                expect(loc('#prev7')).to_be_hidden()
            viewed+=1
        loc('#zoom7').click()
        expect(loc('#zoom7')).to_have_attribute('aria-pressed','true')
        p.keyboard.press('ArrowRight' if ar else 'ArrowLeft')
        expect(loc('#image7')).to_have_attribute('src','/assets/editions/'+key)
        loc('#zoom7').click()
        if pages:
            # Use actual keyboard activation. WebKit pointer clicks intentionally
            # leave focus off the button, so they do not exercise the transfer.
            loc('#prev7').focus()
            for _ in pages:
                p.keyboard.press('Enter')
            expect(loc('#image7')).to_have_attribute('src','/assets/editions/'+code+'.webp')
            expect(loc('#next7')).to_be_focused()
            loc('#next7').click()
        if viewed%2:p.keyboard.press('Escape')
        else:loc('#close7').click()
        expect(loc('#reader7')).to_be_hidden()
        expect(link).to_be_focused()
    assert viewed==22,viewed


def verify_room(p):
    loc=p.locator
    items=loc('a[data-rr-art]')
    assert items.count()==139
    # Verify every image/caption through the production dialog, including
    # close/reopen between books with different fonts and writing directions.
    for link in [items.first,items.last]:
        link.focus()
        p.keyboard.press('Enter')
        expect(loc('#rr-modal')).to_be_visible()
        expect(loc('#rr-modal button')).to_be_focused()
        expect(loc('#rr-modal img')).to_have_attribute('src',re.compile(re.escape(link.get_attribute('href'))+'$'))
        loc('#rr-modal img').evaluate('i=>i.decode()')
        p.keyboard.press('Escape')
        expect(loc('#rr-modal')).to_be_hidden()
        expect(link).to_be_focused()
    covered=items.evaluate_all("""async links=>{
      const box=document.querySelector('#rr-modal'),img=box.querySelector('img');
      for(const a of links){
        if(!a.getClientRects().length)throw Error(a.href+' hidden');
        a.click();
        if(!box.open||img.src!==a.href||box.querySelector('h2').textContent!==a.closest('article').querySelector('h2').textContent)throw Error(a.href+' wrong cover');
        await img.decode();
        if(!img.naturalWidth)throw Error(a.href+' missing');
        const closed=new Promise(r=>box.addEventListener('close',r,{once:true}));
        box.querySelector('button').click();
        await closed;
        if(img.hasAttribute('src'))throw Error('Retained image');
      }
      return links.length;
    }""")
    assert covered==139


def guides(p):
    loc=p.locator
    assert loc('main details').count()==43
    refs=loc('main a[href*="#page="]').evaluate_all('a=>a.map(e=>e.getAttribute("href"))')
    assert len(refs)==197
    for ref in refs:
        match=re.fullmatch(r'/assets/editions/book([456])\.pdf#page=(\d+)',ref)
        assert match and 1<=int(match[2])<={'4':360,'5':42,'6':76}[match[1]],ref
    states=loc('main details').evaluate_all("""els=>els.map(e=>{
        e.open=false;const ctrl=e.querySelector('summary');ctrl.click();
        if(!e.open||!e.querySelector('a[href]'))return false;
        ctrl.click();return !e.open;
    })""")
    assert all(states),states
    loc('.guide13index summary').first.focus()
    p.keyboard.press('Enter')
    jump=loc('.guide13index a').first
    key=jump.get_attribute('href')
    jump.click()
    expect(loc(key)).to_be_visible()


def run(browser, base):
    for prefix in ('/','/ar/'):
        ar=prefix=='/ar/'
        for width in (390,1280):
            errors=[]
            ctx=browser.new_context(viewport={'width':width,'height':860},locale='ar-SA' if ar else 'en-US',
                                    reduced_motion='reduce',service_workers='block')
            def local(route):
                req=route.request
                if req.method=='GET' and req.url.startswith(base+'/') and 'private-example-2115' not in req.url:
                    return route.continue_()
                errors.append('Unexpected request')
                route.abort()
            ctx.route('**/*',local)
            p=ctx.new_page()
            p.on('pageerror',lambda err:errors.append(str(err)))
            p.set_default_timeout(10000)
            loc=p.locator
            sums={'titles':0,'variants':0,'filters':0}
            for route,qs,selector,title,expected,reset,limit in ROUTES:
                url=base+prefix+route+'/'
                p.goto(url,timeout=30000)
                query=loc(qs)
                cards=loc(selector)
                expect(cards).to_have_count(expected)
                expect(query).to_be_enabled()
                toggle=loc('#pb13-toggle,#rr-toggle')
                if toggle.count() and toggle.is_visible():
                    toggle.click()
                    expect(toggle).to_have_attribute('aria-expanded','true')
                first=loc('main select').first
                expect(first).to_be_visible()
                first.select_option(index=1)
                assert 0<loc(selector+':not([hidden])').count()<expected
                loc(reset).click()
                expect(query).to_be_focused()
                counts=cards.evaluate_all(FILTER,[qs,title,FACETS[route],limit])
                for name in sums:sums[name]+=counts[name]
                query.fill('private-example-2115')
                expect(loc(selector+':not([hidden])')).to_have_count(0)
                assert p.evaluate("""()=>![location.href,JSON.stringify(history.state),JSON.stringify(localStorage),JSON.stringify(sessionStorage),...Array.from(document.querySelectorAll('a.language'),a=>a.href)].some(s=>String(s).includes('private-example-2115'))""")
                loc(reset).click()
                expect(query).to_be_focused()
                expect(query).to_have_value('')
                expect(loc(selector+':not([hidden])')).to_have_count(limit or expected)
                if limit:
                    more=loc('#rr-more' if route=='library/linkedin' else '#more7')
                    for offset in range(limit,expected,limit):
                        more.focus()
                        p.keyboard.press('Enter')
                        expect(loc(selector+':not([hidden])')).to_have_count(min(offset+limit,expected))
                        focus=cards.nth(offset)
                        expect(focus if route=='library/linkedin' else focus.locator('a').first).to_be_focused()
                    expect(more).to_be_hidden()
                if route=='books':
                    verify_reader(p,ar)
                elif route=='library/linkedin':
                    verify_room(p)
                elif route=='playbooks':
                    assert cards.locator('a[download]').count()==24
                    assert cards.locator('details').evaluate_all("""els=>els.length===24&&els.every(e=>{
                       e.open=false;const s=e.querySelector('summary');s.click();
                       if(!e.open||e.textContent.trim().length<25)return false;
                       s.click();return !e.open
                    })""")
                elif route=='workbooks':
                    assert cards.evaluate_all("""els=>els.every(e=>{
                      const a=[...e.querySelectorAll('a[download]')].map(a=>a.pathname);
                      return a.length===2&&a[0].includes('-blank.')&&a[0].replace('-blank.','-example.')===a[1]&&
                             a.every(x=>x.endsWith('.docx')||x.endsWith('.xlsx'));
                    })""")
                elif route=='dictionary':
                    assert cards.evaluate_all("""els=>els.every(e=>{
                       const s=e.querySelector('summary');s.click();
                       if(!e.open||!e.querySelector('p').textContent.trim())return false;
                       s.click();return !e.open
                    })""")
                    cards.first.locator('summary').click()
                    p.evaluate("()=>window.dispatchEvent(new Event('beforeprint'))")
                    expect(loc('.term5[open]')).to_have_count(60)
                    p.evaluate("()=>window.dispatchEvent(new Event('afterprint'))")
                    expect(loc('.term5[open]')).to_have_count(1)
                query.fill('zznever')
                key=cards.last.get_attribute('id')
                p.evaluate('v=>location.hash=v',key)
                expect(cards.last).to_be_visible()
                focus=cards.last.locator('summary') if route=='dictionary' else cards.last
                expect(focus).to_be_focused()
                expect(loc('a.language').first).to_have_attribute('href', re.compile('#'+re.escape(key)+'$'))
                if width==390:
                    # Follow a language link at the end of each collection.
                    dest='/ar/' if not ar else '/'
                    loc('a.language:visible').first.click()
                    p.wait_for_url(base+dest+route+'/#'+key)
                    expect(loc('#'+key)).to_be_visible()
                assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                assert not errors,(route,errors)
                print('PASS',browser.browser_type.name,prefix,width,route,counts,flush=True)
            p.goto(base+prefix+'reading-access/')
            guides(p)
            assert not errors,errors
            print('PASS collections',browser.browser_type.name,prefix,width,sums,'139 publication covers, 22 book images, 197 PDF targets and 43 guide disclosures',flush=True)
            ctx.close()
        ctx=browser.new_context(java_script_enabled=False,viewport={'width':320,'height':680},
                                service_workers='block')
        ctx.route('**/*',local)
        p=ctx.new_page()
        for route,qs,sel,title,n,reset,limit in ROUTES:
            p.goto(base+prefix+route+'/')
            expect(p.locator(sel+':visible')).to_have_count(n)
            q=p.locator(qs)
            assert not q.is_visible() or q.is_disabled(),route
            if route in ('books','library/linkedin'):
                assert p.locator('[data-art],[data-rr-art]').evaluate_all("a=>a.every(e=>e.pathname.startsWith('/assets/')&&/[.](webp|jpg|png)$/.test(e.pathname))")
        assert not errors,errors
        print('PASS full no-JS collections',browser.browser_type.name,prefix,flush=True)
        ctx.close()


if __name__=='__main__':
    main(run)
