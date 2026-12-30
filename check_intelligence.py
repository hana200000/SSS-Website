"""Bilingual integrated workflows under the built site policy, using synthetic evidence."""
from pathlib import Path
import argparse,json,hashlib
from urllib.parse import urlsplit
from check_journeys import run
from intelligence import DATA,HUB
p=argparse.ArgumentParser()
p.add_argument("root",type=Path)
p.add_argument("out",type=Path)
p.add_argument("--engines",nargs="+",default=["chromium"])
p.add_argument("--chromium")
p.add_argument("--axe",type=Path)
p.add_argument("--compact",action="store_true")
args=p.parse_args()
args.root=args.root.resolve()
args.out.mkdir()
vectors={
 'rfp':(['A-01','81.0','75.0'],'#w3','24'),
 'negotiation':(['SAR 50,000.00','SAR 20,000.00'],'#limit','1000000'),
 'spend-review':(['60,000.00','40.0%'],'#iq-csv','Bad,Header\n1,2'),
 'supplier-check':(['5 / 6','G04'],'#iq-csv','Broken,Header\n1,2'),
 'renewals':(['2028-02-29','FM-028'],'#iq-offset','-1'),
 'onboarding':(['SUP-B','CERT-7'],'#iq-alias','')}
cases=[
 ('contract renewal','fieldnotes/renewal/'),('renew a contract','fieldnotes/renewal/'),('auto-renewal','fieldnotes/renewal/'),('contract extension','sourcing-studio/renewals/'),('renegotiate','sourcing-studio/negotiation/'),('sourcing','sourcing-studio/rfp/'),('three-way match','invoice/'),('invoices','invoice/'),('RFQ','playbooks/#play-rfq'),('RFP','sourcing-studio/rfp/'),
 ('تجديد العقد','fieldnotes/renewal/'),('تجديد العقود','fieldnotes/renewal/'),('جدّد العقد','fieldnotes/renewal/'),('نُجَدِّدُ العقد','fieldnotes/renewal/'),('مخاطر المورد','fieldnotes/supplier-risk/'),('مخاطر الموردين','fieldnotes/supplier-risk/'),('فاتورة','invoice/'),('الفواتير','invoice/'),('للْفواتير','invoice/'),('مطابقة ثلاثية','invoice/'),('طلب عروض','decision/'),('طلب تقديم مقترحات','sourcing-studio/rfp/'),('اشتري أم أصنع','calculators/#make-buy'),('عطاءات','gcc/'),('مناقصة','gcc/'),('مناقصات','gcc/'),
 ('طلب عرض سعر','playbooks/#play-rfq'),('طلب تقديم عروض','sourcing-studio/rfp/'),('تسجيل مورد','sourcing-studio/onboarding/'),('مراجعة سجل مكرر','sourcing-studio/supplier-check/'),('category consolidation','sourcing-studio/spend-review/')]
def test(b,o):
 name=b.browser_type.name
 ctx=b.new_context(service_workers="block",accept_downloads=True,reduced_motion="reduce")
 errors=[];checks=[];views=[];audits=[];queries=[]
 def watch(r):
    if r.request.method=='GET' and r.request.url.startswith(o+'/') and 'PrivateCheck' not in r.request.url:r.continue_()
    else:errors.append('blocked request '+urlsplit(r.request.url).path);r.abort()
 ctx.route('**/*',watch)
 axe=args.axe.read_text(encoding='utf8') if args.axe else None
 for i,lang in enumerate(['en','ar']):
    pre=('/','/ar/')[i]
    for key in ['',*DATA,'adviser']:
        path=pre+('adviser/' if key=='adviser' else HUB+'/'+(key+'/' if key else ''))
        pg=ctx.new_page()
        pg.set_default_timeout(12000)
        pg.on("pageerror",lambda v:errors.append([path,str(v)[:200]]))
        pg.on("response",lambda v:errors.append(v.url) if v.status>=400 else None)
        pg.on('dialog',lambda dlg:dlg.accept())
        loc=pg.locator
        pg.set_viewport_size({"width":390,"height":920})
        pg.goto(o+path)
        pg.evaluate('document.fonts.ready')
        assert loc('html').get_attribute('lang')==lang and loc('main h1').count()==1
        assert loc('link[rel=canonical]').get_attribute('href')=='https://ss-sphere.com'+path
        assert urlsplit(loc('header .language').first.get_attribute('href')).path==('/ar/','/')[i]+path[len(pre):]
        if key=='adviser':
            for q,target in cases:
                loc('#ls-query').fill(q);loc('#ls-query').press('Enter')
                actual=loc('#ls-list a').first.get_attribute('href')
                ok=actual==pre+target and loc('#ls-list section').count()<42
                queries.append([lang,q,actual,ok])
                if not ok:errors.append([lang,q,actual,target])
            loc('#ls-query').fill('PrivateCheck <svg onload=x()>')
            loc('#ls-query').press('Enter')
            assert loc('#ls-list section').count()==42 and loc('#ls-list svg').count()==0
            # A question in either language must lead to the page in the reader's edition.
            fixture=Path(__file__).with_name('adviser-questions.json')
            prompts=json.loads(fixture.read_text(encoding='utf8'))
            assert len(prompts)==len({k for k,_,_ in prompts})==42
            expected={pre+k.replace('#','/#')+('' if '#' in k else '/') for k,_,_ in prompts}
            returned=pg.evaluate("""examples=>{
              const field=document.querySelector('#ls-query');
              return examples.map(row=>row.slice(1).map(text=>{
                field.value=text;
                field.form.dispatchEvent(new Event('submit',{bubbles:true,cancelable:true}));
                return document.querySelector('#ls-list a').getAttribute('href');
              }));
            }""",prompts)
            for (k,_,__),paths in zip(prompts,returned):
                target=pre+k.replace('#','/#')+('' if '#' in k else '/')
                assert paths==[target,target],(lang,k,paths)
            loc('#ls-revise').press('Enter')
            assert loc('#ls-query').evaluate("a=>a===document.activeElement")
            buttons=loc('#ls-browse button')
            assert buttons.count()==6
            found=set()
            for btn in buttons.all():
                btn.press('Enter')
                assert btn.get_attribute('aria-pressed')=='true'
                assert loc('#ls-browse [aria-pressed=true]').count()==1
                sequence=set(loc('#ls-list a').evaluate_all("aa=>aa.map(a=>a.getAttribute('href'))"))
                assert sequence and not found&sequence
                found.update(sequence)
            assert found==expected
            loc('#ls-match button[type=reset]').click()
            assert not loc('#ls-query').input_value()
        elif key:
            values,field,bad=vectors[key]
            loc('#iq-example').click()
            loc('#iq-run').click()
            loc('#iq-result').wait_for(state='visible')
            assert loc('#iq-save').is_enabled()
            with pg.expect_download()as response:loc('#iq-save').click()
            data=Path(response.value.path()).read_text(encoding='utf-8-sig')
            assert all(x in data for x in values),(lang,key,values,data[:220])
            if key in ('spend-review','supplier-check'):
                # Saving a file should leave a visible path back to the source action.
                for control in ('#iq-run','#iq-save'):
                    assert loc(control).evaluate("""a=>{const r=a.getBoundingClientRect();
                        return r.width>=44&&r.height>=44&&[r.top+2,r.bottom-2].every(y=>
                                a.contains(document.elementFromPoint(r.x+r.width/2,y)))}"""),(lang,key,control)
                current=loc('#iq-read-grid-0')
                assert current.count()==1 and current.is_visible()
                buttons=loc('#iq-tool .iq-read-rows:visible')
                assert buttons.count()>=1,(lang,key)
                for sw in buttons.all():
                    grid,rows=sw.get_attribute('aria-controls').split()
                    box=loc('#'+grid)
                    assert box.is_visible() and not loc('#'+rows).is_visible()
                    values=box.locator('tbody tr').evaluate_all('rows=>rows.map(r=>Array.from(r.cells,c=>c.textContent))')
                    labels=box.locator('thead th').all_text_contents()
                    sw.press('Enter')
                    assert sw.get_attribute('aria-pressed')=='true' and not box.is_visible()
                    assert loc('#'+rows).is_visible()
                    assert loc('#'+rows+' li').evaluate_all("rows=>rows.map(r=>Array.from(r.querySelectorAll('dd bdi'),n=>n.textContent))")==values
                    assert loc('#'+rows+' li').first.locator('dt').all_text_contents()==labels
                    assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                    sw.press('Space')
                    assert sw.get_attribute('aria-pressed')=='false' and box.is_visible() and not loc('#'+rows).is_visible()
                # Test the whole report in its intended position after each interaction.
                loc('#iq-run').click()
                assert loc('#iq-result').is_visible()
            if key=='renewals':
                with pg.expect_download()as event:loc('#iq-calendar').click()
                ics=Path(event.value.path()).read_text(encoding='utf-8-sig')
                assert '20280215' in ics and 'ATTENDEE' not in ics and 'VALARM' not in ics
            checks.append([lang,key,len(data),hashlib.sha256(data.encode()).hexdigest()])
        else:
            assert len(loc('.iq-card').all())==6
            assert {a.get_attribute('href') for a in loc('.iq-card').all()}=={pre+HUB+'/'+t+'/' for t in DATA}
        if axe:
            pg.evaluate(axe)
            issues=pg.evaluate("""async()=> (await axe.run({runOnly:{type:"tag",values:["wcag2a","wcag2aa","wcag21a","wcag21aa","wcag22aa"]}})).violations.map(v=>[v.id,v.nodes.length,v.nodes.slice(0,2).map(n=>[n.target,n.failureSummary])])""")
            audits.append([path,issues])
            if issues:print('axe',path,str(issues)[:300],flush=True)
        for w in ([390,1440]if args.compact else [320,390,768,1024,1440]):
            pg.set_viewport_size({"width":w,"height":920})
            pg.wait_for_timeout(80)
            if key in DATA:loc('#iq-result').evaluate("e=>e.scrollIntoView({block:'start',behavior:'instant'})")
            extra=pg.evaluate("document.documentElement.scrollWidth-innerWidth")
            views.append([path,w,extra])
            if extra>1:errors.append([path,w,extra])
            if not args.compact and w in (390,1440):
                pg.screenshot(path=str(args.out/f'{lang}-{key or "hub"}-{w}.jpg'),quality=86)
        if key in DATA:
            loc(field).fill(bad)
            assert loc('#iq-save').is_disabled() or not loc('#iq-save').is_visible()
            loc('#iq-run').click()
            assert loc('#iq-save').is_disabled() or not loc('#iq-save').is_visible()
            assert not loc('#iq-result').is_visible()
            loc('#iq-clear').click()
            assert not loc('#iq-result').is_visible()
            loc('#iq-example').click()
            loc('#iq-run').click()
            assert loc('#iq-save').is_enabled()
        print('checked',path,flush=True)
        pg.close()
 ctx.close()
 report=dict(engine=name,version=b.version,views=views,queries=queries,checks=checks,errors=errors,audits=audits)
 (args.out/(name+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding='utf8')
 print(len(views),'views',len(checks),'workflows',len(queries),'queries',len(audits),'axe',errors[:6],flush=True)
 assert not errors and not any(x[1] for x in audits)
run(args,test)
