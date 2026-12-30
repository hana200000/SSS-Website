"""Local-only responsive checks and review captures against the built sitemap."""
from pathlib import Path
from urllib.parse import urlsplit
import argparse,json,sys,hashlib
from xml.etree.ElementTree import parse
from check_journeys import run
from playwright.sync_api import expect
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('root',type=Path)
p.add_argument('out',type=Path)
p.add_argument('--engines',nargs='+',default=['chromium'])
p.add_argument('--chromium')
p.add_argument('--all-pages',action='store_true')
args=p.parse_args()
args.root=args.root.resolve()
args.out.mkdir()
routes=[urlsplit(t.text).path for t in parse(args.root/'sitemap.xml').iterfind('.//{*}loc')]
assert len(routes)==len(set(routes))==228
compact={'de','es','fr','pt-br','zh-hans','hi','ja'}
def check(browser,origin):
 name=browser.browser_type.name
 ctx=browser.new_context(service_workers='block',reduced_motion='reduce',locale='en-GB')
 ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(origin+'/') and r.request.method=='GET' else r.abort())
 page=ctx.new_page()
 page.set_default_timeout(10000)
 errors=[];allrows=[]
 page.on('pageerror',lambda e:errors.append([page.url.split(origin)[-1],str(e)[:120]]))
 paths=routes if args.all_pages else ['/','/ar/','/toolkit/','/ar/toolkit/','/library/','/ar/library/','/about/','/ar/about/','/dashboard/','/ar/dashboard/','/excellence/','/ar/excellence/']+['/'+x+'/'for x in sorted(compact)]
 for path in paths:
  prefix=path.split('/')[1]
  small=prefix in compact
  ar=path.startswith('/ar/')
  root='/ar/' if ar else '/'+prefix+'/' if small else '/'
  key=path[len(root):].strip('/').replace('/','-') or 'home'
  stem=(prefix+'-' if ar or small else '')+key
  for w,h in ((1440,900),(390,844)):
   page.set_viewport_size({'width':w,'height':h})
   resp=page.goto(origin+path,wait_until='domcontentloaded')
   assert resp.ok
   page.evaluate('document.fonts.ready')
   page.evaluate('()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok(1))))')
   values=page.evaluate("""()=>{const h1=document.querySelector('main h1'), el=document.documentElement;
      const bounds=e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height].map(Math.round)};
      const q=document.querySelector('#quick-start');return {dir:el.dir,lang:el.lang,width:el.clientWidth,overflow:el.scrollWidth-el.clientWidth,height:el.scrollHeight,h1:h1?bounds(h1):null,
      shortcuts:q?bounds(q):null,visibleCTA:document.querySelector('.ds-person')?bounds(document.querySelector('.ds-person')):null,nav:document.querySelectorAll('#nav details a').length}
   }""")
   values.update(path=path,viewport=w)
   if values['overflow']>1 or values['dir']!=('rtl' if ar else 'ltr') or values['nav']!=(0 if small else 28) or values['lang'].lower()!=(prefix if ar or small else 'en') or not values['h1'] or values['h1'][2]<1:errors.append(values)
   allrows.append(values)
   if args.all_pages or key=='home':
    page.screenshot(path=str(args.out/f'{name}-{stem}-{w}.jpg'),quality=85)
   if small:assert page.locator('header nav a').count()==3
   if key=='home':
    loc=page.locator
    assert not loc('main [id*="risk-radar"], main [href*="risk-radar"]').count()
    if small:
     assert loc('.ds-person').get_attribute('href')==root+'about/'
     assert loc('main .w-localcards a').count()==3
     continue
    assert loc('.ds-person').get_attribute('href')==root+'about/'
    expect(loc('#ds-begin')).to_have_attribute('href',root+'procurement-journey/')
    assert loc('#quick-start a').evaluate_all("els=>els.every(a=>{const r=a.getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight+1&&r.width>=44&&r.height>=44})")
    assert loc('#quick-start a').evaluate_all('links=>links.map(a=>a.getAttribute("href"))')==[root+k+'/' for k in ['templates','dashboard','excellence','toolkit']]
    expect(loc('#quick-start svg.w-art')).to_have_count(4)
    button=loc('.ds-advanced > summary')
    button.focus()
    page.keyboard.press('Enter')
    expect(loc('.ds-advanced[open] #quantity')).to_be_enabled()
    expect(loc('.ds-advanced[open] #continue-example')).to_be_visible()
    loc('.w-cards a').first.scroll_into_view_if_needed()
    checklinks=loc('.w-cards a').evaluate_all("""els=>els.length===3&&els.every(e=>{
     const a=e.querySelector('h3'),b=e.querySelector('svg');
     if(!a||!a.getBoundingClientRect().height)return false;
     if(!b)return true;
     const x=a.getBoundingClientRect(),y=b.getBoundingClientRect();return y.bottom<=x.top+1||y.top>=x.bottom-1||y.right<=x.left+1||x.right<=y.left+1})""")
    assert checklinks,(path,w)
    button.press('Space')
    expect(loc('.ds-advanced[open]')).to_have_count(0)
    img=loc('#leadership img')
    img.scroll_into_view_if_needed()
    img.evaluate("async im=>await im.decode()")
    assert img.bounding_box()['height']>100
    if name=='chromium':
     button.press('Enter')
     loc('.w-extra>summary').press('Enter')
     for sel,tag in [('#leadership','profile'),('.ds-lessons','learn'),('#compare','example')]:
      page.locator(sel).evaluate("e=>e.scrollIntoView({behavior:'instant',block:'start'})")
      page.wait_for_timeout(160)
      page.screenshot(path=str(args.out/f'{name}-{stem}-{tag}-{w}.jpg'),quality=87)
    loc('footer a.ds-up').first.click()
    page.wait_for_timeout(140)
    assert page.url.endswith('#main'),page.url
    page.goto(origin+path)
    loc('.ds-person').click()
    expect(page).to_have_url(origin+root+'about/')
    expect(loc('main a[download]').first).to_be_visible()
  if len(allrows)%20==0:print('checked',len(allrows),flush=True)
 print(name,len(allrows),'views',len(errors),'flags',errors[:4],flush=True)
 (args.out/(name+'.json')).write_text(json.dumps({'version':browser.version,'views':allrows,'flags':errors},ensure_ascii=False,indent=1),encoding='utf8')
 ctx.close()
 assert not errors,errors[:3]
run(args,check)
