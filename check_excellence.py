"""End-to-end checks using artificial orders only. Block all non-local requests."""
import argparse,csv,io,sys,json,hashlib,os
from pathlib import Path
from decimal import Decimal as D
from datetime import date
from urllib.parse import unquote
from check_journeys import run
from playwright.sync_api import expect
arg=argparse.ArgumentParser(description=__doc__)
arg.add_argument('root',type=Path)
arg.add_argument('--portable',type=Path)
arg.add_argument('--axe',type=Path)
arg.add_argument('--proof',type=Path)
arg.add_argument('--engines',nargs='+',default=['chromium'])
arg.add_argument('--chromium')
args=arg.parse_args()
args.root=args.root.resolve()
def sha(data):return hashlib.sha256(data).hexdigest()
def signature(d):
 return sha(json.dumps([[f.relative_to(d).as_posix(),sha(f.read_bytes())] for f in sorted(d.rglob('*')) if f.is_file()]).encode())
report={'site':signature(args.root) if args.proof else None,'results':[]}
if args.portable:report['portable']=signature(args.portable.resolve())
def audit(browser,origin):
 for offline in ([False,True] if args.portable else [False]):
  for ar in [False,True]:
   lang='AR' if ar else 'EN'
   def url(k):
    if offline:return (args.portable.resolve()/(('Dashboard' if k=='dashboard' else 'Library')+'-'+lang+'.html')).as_uri()
    return origin+('/ar/' if ar else '/')+k+'/'
   ctx=browser.new_context(viewport={'width':390 if ar else 1440,'height':900},accept_downloads=True,service_workers='block',reduced_motion='reduce',locale='ar-SA' if ar else 'en-US')
   errors=[];checks=[];a11y=[]
   print(browser.browser_type.name,lang,'offline' if offline else 'web',flush=True)
   def inspect(route):
    r=route.request
    if ((not offline and r.url.startswith(origin+'/')) or (offline and r.url.startswith(args.portable.resolve().as_uri()+'/')) or r.url.startswith('blob:')) and r.method=='GET' and not r.post_data and 'PrivateRow' not in unquote(r.url):route.continue_()
    else:
     errors.append('unexpected request '+r.url[:115]);route.abort()
   ctx.route('**/*',inspect)
   p=ctx.new_page()
   p.set_default_timeout(6000)
   p.on('pageerror',lambda e:errors.append(str(e)))
   loc=p.locator
   def click(sel):loc(sel).first.click()
   def txt(sel):return loc(sel).inner_text()
   def dl(sel):
    with p.expect_download() as item:click(sel)
    d=item.value
    assert not d.failure(),d.failure()
    return d.path().read_bytes()
   def auditpage(key):
    p.evaluate('document.fonts.ready')
    for w in (320,390,768,1024,1440):
     p.set_viewport_size({'width':w,'height':870})
     assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(key,w)
    p.set_viewport_size({'width':390 if ar else 1440,'height':900})
    if key=='plan' and not offline:
     # Sizing to tablet then desktop can leave a sliver of the first row under
     # the sticky header. Reproduce this offset and check the focused target
     # at its edges, not just its centre. The plan must survive the focus move.
     nav=loc('.sx-nav a')
     assert nav.count()==6
     target=loc('.sx-nav a[href$="templates/"]')
     nav.nth(2).focus()
     p.evaluate("scrollTo({top:48,behavior:'instant'})")
     if browser.browser_type.name=='webkit':target.focus()
     else:p.keyboard.press('Shift+Tab')
     expect(target).to_be_focused()
     p.wait_for_function("""()=>{const e=document.activeElement,r=e.getBoundingClientRect();
        return [r.top+2,r.top+r.height/2,r.bottom-2].every(y=>
           e.contains(document.elementFromPoint(r.left+r.width/2,y)))&&r.width>=24&&r.height>=24}""")
     assert txt('#ux-count')=='2' and loc('#ux-short input[type=text]').first.input_value()=='PrivateRow Lead'
     p.evaluate("window.scrollTo({top:0,behavior:'instant'})")
     p.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
    if args.axe:
     if not p.evaluate('!!window.axe'):p.evaluate(args.axe.read_text(encoding='utf8'))
     issues=p.evaluate("""async()=> (await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}})).violations.map(v=>[v.id,v.nodes.length,v.nodes[0].target,v.nodes[0].failureSummary.slice(0,175)])""")
     if issues:print('axe',key,issues,flush=True)
     a11y.append([key,issues])
   p.goto(url('dashboard'))
   expect(loc('#ux-kpis h2')).to_have_count(5)
   auditpage('dashboard')
   def kpis():return loc('.ux-kpi strong').all_text_contents()
   before=kpis()
   click('#ux-load')
   example=dl('#ux-example')
   blank=dl('#ux-blank').decode('utf-8-sig')
   rows=list(csv.DictReader(io.StringIO(example.decode('utf-8-sig'))))
   assert len(rows)==180 and len({x['order_id'] for x in rows})==180
   spend=sum(D(x['spend_sar']) for x in rows)
   val=sum(D(x['baseline_sar'])-D(x['spend_sar']) for x in rows if x['baseline_sar'])
   covered=sum(D(x['spend_sar']) for x in rows if x['contract']=='Y')
   passed=sum(x['otif']=='Y' for x in rows)
   assessed=sum(x['otif']!='NA' for x in rows)
   days=sum((date.fromisoformat(x['released'])-date.fromisoformat(x['requested'])).days for x in rows)
   assert before[:4]==[f'{spend:,.2f}',f'{val:,.2f}',f'{100*covered/spend:.1f}%',f'{100*passed/assessed:.1f}%'] and before[4].startswith(f'{days/180:.1f} '),before
   checks.append('independent CSV reconciliation, all 5 KPIs')
   click('#ux-load');click('[data-mode=sup]');click('[data-part="0"]')
   assert loc('#ux-supplier').input_value() and kpis()!=before
   click('#ux-reset');loc('[data-month]').first.focus();p.keyboard.press('Enter')
   assert loc('[data-month]').count()==1 and '15 ' in txt('#ux-scope')
   loc('#ux-from').select_option('2026-11')
   assert loc('#ux-report').is_disabled()
   click('[data-do=reset]')
   click('[data-do=next]');assert '11' in txt('#ux-table [role=status]');click('[data-do=back]')
   queue='.ux-queue:has(a[href$="#coverage"])'
   click(queue+' button');assert len(list(csv.DictReader(io.StringIO(dl('[data-do=export]').decode('utf-8-sig')))))==len([r for r in rows if r['contract']=='N'])
   click('[data-do=clear]')
   checks.append('filters, month keyboard selection, inverted dates, pagination and exceptions export')
   click('#ux-tune')
   loc('#ux-cover').fill('101');click('#ux-apply');assert '100' in txt('#ux-confirm')
   loc('#ux-cover').fill('85');click('#ux-apply');assert not loc('.ux-kpi').nth(2).locator('small.warn').count()
   click('#ux-tune')
   sample=blank.strip()+'\n'+''.join([
    'PrivateRow-1,2024-02-28,2024-03-01,"Parts, local",مورد ١,70.15,110.25,Y,Y\n',
    'X2,2024-02-02,2024-02-02,Travel,"Example ""Two""",29.85,20.10,N,N\n',
    'X3,2024-02-03,2024-02-04,Travel,Example 3,100,,N,NA\n'])
   def upload(data):
    if loc('#ux-import').is_hidden():click('#ux-load')
    loc('#ux-file').set_input_files({'name':'test.csv','mimeType':'text/csv','buffer':data.encode('utf-8-sig')})
   upload(sample)
   expect(loc('#ux-import')).to_be_hidden()
   after=kpis()
   assert after[:4]==['200','30.35','35.1%','50.0%'] and after[4].startswith('1.0'),after
   brief=dl('#ux-report').decode('utf-8-sig')
   assert '30.35' in brief and 'Example "Two"' in brief and '70.15' in brief
   loc('#ux-find').fill('privaterow');out=dl('[data-do=export]').decode('utf-8-sig')
   assert len(list(csv.DictReader(io.StringIO(out))))==1 and 'PrivateRow' in out
   loc('#ux-find').fill('missing');assert loc('[data-do=export]').is_disabled()
   for wrong in [sample.replace('X2','privaterow-1'),sample.replace('supplier','category'),sample.replace('70.15','70.155'),sample.replace('X2','=A1'),sample.replace('2024-02-28','2024-02-30'),sample.replace('2024-03-01','2024-01-01'),sample.replace(',Y,Y',',NA,Y'),sample.replace('Travel','"Travel'),blank,sample.replace('100,,','100,0,'),sample.replace(',NA\n',',Z\n'),sample.replace('70.15','10000000.01')]:
    upload(wrong)
    expect(loc('#ux-error')).not_to_be_empty()
    assert kpis()==after
   checks.append('target bounds, quoted Unicode CSV, leap day, mixed baselines, offset, brief, search and 12 rejected imports')
   loc('#ux-category').select_option('Travel')
   loc('#ux-supplier').select_option('مورد ١')
   assert loc('#ux-report').is_disabled()
   click('#ux-reset');loc('#ux-supplier').select_option('Example 3')
   assert kpis()[1]=='—' and kpis()[3]=='—'
   click('#ux-reset')
   upload(out);expect(loc('#ux-import')).to_be_hidden()
   assert kpis()[:4]==['70.15','40.10','100.0%','100.0%']
   checks.append('empty cohort, unsupported denominators and CSV round trip')
   if not offline:assert p.evaluate("!JSON.stringify([localStorage,sessionStorage,location.href]).includes('PrivateRow')")
   click('#ux-demo');assert kpis()==before
   assert loc(queue+' a').get_attribute('href').endswith('#coverage')
   with ctx.expect_page() as opened:click(queue+' a')
   new=opened.value;new.wait_for_load_state()
   expect(new.locator('#coverage details')).to_have_attribute('open','')
   new.close()
   p.goto(url('excellence'))
   expect(loc('.ux-card')).to_have_count(30)
   auditpage('library')
   for c in ['leader','buyer','analyst','risk']:
    loc('#ux-path').select_option(c)
    assert loc('.ux-card:visible').count()==(7 if c=='buyer' else 6)
   click('#ux-reset')
   for term in ['OTIF','الترسية','supplier','حوكمة','RFQ']:
    loc('#ux-q').fill(term)
    assert loc('.ux-card:visible').count(),term
   loc('#ux-q').fill('noMatch_xyz');assert not loc('.ux-card:visible').count()
   click('#ux-reset');click('[data-group=source]')
   assert loc('.ux-card:visible').count()==8
   click('#ux-reset')
   click('#coverage button');click('#value button');click('#ux-plan')
   assert txt('#ux-count')=='2'
   loc('#ux-short input[type=text]').first.fill('PrivateRow Lead')
   loc('#ux-short input[type=date]').first.fill('2027-01-31')
   loc('#ux-short input[type=checkbox]').first.check()
   plan=dl('#ux-short .ux-btn').decode('utf-8-sig')
   assert 'PrivateRow Lead' in plan and '2027-01-31' in plan and '[x]' in plan and 'savings-' in plan
   auditpage('plan')
   click('#ux-short button');assert txt('#ux-count')=='1'
   if not offline:assert p.evaluate("!JSON.stringify([localStorage,sessionStorage,location.href]).includes('PrivateRow')")
   checks.append('new tab deep link, plan, multilingual search, role paths, plan export, privacy')
   click('#coverage summary')
   click('#coverage details a');expect(loc('#contract details')).to_have_attribute('open','')
   if not offline or browser.browser_type.name=='chromium':
    for sel,sub in [('#contract a[download]','contract-'+lang.lower()+'.docx'),('.ux-dark a[download]','SS-Sphere-Playbooks-'+lang.lower()+'.zip')]:
     assert dl(sel)==(args.root/'assets/playbooks'/sub).read_bytes()
    checks.append('DOCX and ZIP byte match')
   if not offline:
    for k in ('dashboard','excellence'):
     expect(loc('#nav a[href="'+('/ar/' if ar else '/')+k+'/"]')).to_have_count(1)
    current = loc('#nav a[aria-current="page"]')
    expect(current).to_have_count(1)
    expect(current).to_have_attribute('href', ('/ar/' if ar else '/')+'excellence/')
   ctx.close()
   assert not errors,errors[:5]
   assert all(not row for name,row in a11y),a11y
   report['results'].append(dict(browser=browser.browser_type.name,version=browser.version,lang=lang,offline=offline,checks=checks,axe=a11y,sample=before))
   print('PASS',len(checks),'groups',flush=True)
run(args,audit)
if args.proof:
 with args.proof.open('x',encoding='utf8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
