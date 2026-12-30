"""Local checks for both languages, with CSP, downloads, redirects and offline assessment."""
import argparse, json, hashlib
from pathlib import Path
from urllib.parse import urlsplit
from leadership import PAGES, NOTES
from check_journeys import run
p=argparse.ArgumentParser()
p.add_argument('root',type=Path)
p.add_argument('out',type=Path)
p.add_argument('--engines',nargs='+',default=['chromium'])
p.add_argument('--chromium')
p.add_argument('--axe',type=Path)
p.add_argument('--compact',action='store_true')
args=p.parse_args()
args.root=args.root.resolve()
args.out.mkdir()
def check(browser,origin):
    engine=browser.browser_type.name
    ctx=browser.new_context(reduced_motion='reduce',service_workers='block',accept_downloads=True)
    errors=[]
    def route(r):
        if r.request.method=='GET' and r.request.url.startswith(origin+'/') and 'SecretExample' not in r.request.url:r.continue_()
        else:
            errors.append('network '+urlsplit(r.request.url).path)
            r.abort()
    ctx.route('**/*',route)
    pg=ctx.new_page()
    pg.set_default_timeout(6500)
    pg.on('pageerror',lambda e:errors.append(str(e)[:200]))
    pg.on('response',lambda r:errors.append(r.url) if r.status>=400 else None)
    loc=pg.locator
    views=[]; audits=[]; jobs=0
    axe=args.axe.read_text(encoding='utf8') if args.axe else ''
    for ar,lang in enumerate(('en','ar')):
        pre=('/','/ar/')[ar]
        opp=('/ar/','/')[ar]
        for k in PAGES:
            url=pre+k+'/'
            pg.set_viewport_size({'width':1440,'height':940})
            pg.goto(origin+url)
            pg.evaluate('document.fonts.ready')
            assert loc('h1').count()==1 and loc('html').get_attribute('lang')==lang
            assert loc('link[rel=canonical]').get_attribute('href')=='https://ss-sphere.com'+url
            assert loc('.language').count()==2 and all(urlsplit(a.get_attribute('href')).path==opp+k+'/' for a in loc('.language').all())
            assert 'https://x.com/A_AlSheraim666' in loc('script[type="application/ld+json"]').first.text_content()
            for w in ([1440,390] if args.compact else [1440,1024,768,390,320]):
                pg.set_viewport_size({'width':w,'height':920})
                pg.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
                overflow=pg.evaluate("document.documentElement.scrollWidth-innerWidth")
                if overflow>1:errors.append([url,w,overflow])
                views.append([url,w,overflow])
                if w in (1440,390) and not args.compact:
                    pg.screenshot(path=str(args.out/f'{lang}-{k.replace("/","-")}-{w}.jpg'),quality=84)
            if axe:
                pg.evaluate(axe)
                issues=pg.evaluate("""async()=> (await axe.run({runOnly:{type:"tag",values:["wcag2a","wcag2aa","wcag21a","wcag21aa","wcag22aa"]}})).violations.map(v=>[v.id,v.nodes.length,v.nodes.slice(0,2).map(n=>[n.target,n.failureSummary])])""")
                audits.append([url,issues])
                if issues:print(url,'axe',str(issues)[:350],flush=True)
            if k=='procurement-index':
                assert loc('#ix-save').is_disabled()
                loc('#ix-example').click()
                for key,value in [('score','58.3'),('prior','33.3'),('delta','+25.0')]:
                    assert value in loc('#ix-'+key).text_content(),(lang,key,loc('#ix-'+key).text_content())
                with pg.expect_download() as ev:loc('#ix-save').click()
                data=Path(ev.value.path()).read_text(encoding='utf-8-sig')
                assert '58.3' in data and ('توضيحية' if ar else 'example') in data.lower()
                loc('#ix-reset').click()
                assert loc('#ix-save').is_disabled() and not loc('#ix-full').is_visible()
                loc('#ix-base').fill('SecretExample')
                assert loc('#ix-message').inner_text().strip() and loc('#ix-base').get_attribute('aria-invalid')=='true'
                loc('#ix-base').fill('')
                loc('#ix-month').evaluate("""e=>{e.value='2025-12';e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}""")
                for val,score in [(0,'0.0'),(4,'100.0')]:
                    for i in range(6):loc(f'input[name=ix{i}][value="{val}"]').check()
                    assert loc('#ix-score').text_content()==score and loc('#ix-save').is_enabled()
                jobs+=7
            if k=='adviser':
                def ask(q):
                    loc('#ls-query').fill(q)
                    loc('#ls-query').press('Enter')
                for q,key in [('Should we renew the contract?','renewal'),('مخاطر المخزون','supplier-risk'),('Invoice payment','invoice'),('وفورات المشتريات','savings')]:
                    ask(q)
                    assert key+'/' in loc('#ls-list a').first.get_attribute('href')
                ask('SecretExample <svg onload=x()>')
                assert loc('#ls-list section').count()==42 and not loc('#ls-list svg').count()
                loc('#ls-match button[type=reset]').click()
                assert not loc('#ls-query').input_value()
                jobs+=6
            if k=='gcc':
                assert loc('main .ls-market').count()==6 and loc('main .ls-market [href^="https:"]').count()==11
                loc('.ls-chip').last.click()
                assert pg.url.endswith('#market-qa')
                jobs+=2
            if k=='portfolio':
                for link in loc('main a[download]').all():
                    with pg.expect_download() as ev:link.click()
                    assert Path(ev.value.path()).read_bytes()==(args.root/link.get_attribute('href').lstrip('/')).read_bytes()
                assert loc('main a[download]').count()==2
                expect_case=loc('main #worldcc')
                assert expect_case.is_visible() and len(expect_case.inner_text().strip())>200
                assert expect_case.locator('a[href^="https://info.worldcc.com/"]').count()==1
                cases=expect_case.locator('a[href="'+pre+'cases/"]')
                cases.focus()
                cases.press('Enter')
                pg.wait_for_url(origin+pre+'cases/')
                assert loc('main h1').is_visible()
                pg.go_back()
                assert pg.url==origin+url
                jobs+=4
            if k.startswith('fieldnotes/'):
                note=next(n for n in NOTES if n['slug']==k.split('/')[1])
                target=pre+note[lang]['tool'].strip('/')+'/'
                loc('article .ls-inset .ls-btn').click()
                assert pg.url==origin+target,pg.url
                jobs+=1
            if k=='fieldnotes':
                loc('header .w-lang > summary').click();loc('header .language').click()
                assert pg.url==origin+opp+k+'/'
                jobs+=1
            print(engine,url,'checked',flush=True)
        for destination in ('sourcing-studio/','fieldnotes/'):
            pg.goto(origin+pre)
            item=loc('#nav a[href="'+pre+destination+'"]')
            if loc('header button.menu').is_visible():loc('header button.menu').click()
            if not item.is_visible():item.locator('xpath=ancestor::details[1]').locator(':scope > summary').click()
            item.click()
            assert pg.url==origin+pre+destination
        loc('.ls-card').first.click()
        assert pg.url==origin+pre+'fieldnotes/renewal/'
        pg.goto(origin+pre+'about/')
        loc('main a[href$="/portfolio/"]').first.click()
        assert pg.url==origin+pre+'portfolio/'
        jobs+=4
    ctx.close()
    record=dict(engine=engine,version=browser.version,views=views,checks=jobs,errors=errors,audits=audits)
    (args.out/(engine+'.json')).write_text(json.dumps(record,ensure_ascii=False,indent=1),encoding='utf8')
    print(len(views),'views',jobs,'checks',len(audits),'axe audits',errors[:3],flush=True)
    assert not errors and not any(v for _,v in audits)
run(args,check)
