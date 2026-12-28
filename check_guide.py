"""Check the visible bilingual finder, including named paths, broad questions and local privacy."""
from pathlib import Path
import csv
from urllib.parse import unquote
from check_journeys import main
from playwright.sync_api import expect
from guide import ROLES, TOPICS

with Path(__file__).with_name('check_guide_questions.tsv').open(encoding='utf8') as stream:
    QUESTIONS=list(csv.DictReader(stream,delimiter='\t'))
KEY='ss-sphere-guide-v1'
MARKER='PrivateGuideXYZ9817'

def run(browser,origin):
    for prefix,lang in [('/','en'),('/ar/','ar')]:
        inverse='/ar/' if lang=='en' else '/'
        events=[]
        def guard(r):
            req=r.request
            if (req.method!='GET' or req.post_data or not req.url.startswith(origin+'/') or MARKER in unquote(req.url)):
                events.append(req.method+' '+req.url[:65])
                return r.abort()
            return r.continue_()
        def page(width=320,scripts=True):
            c=browser.new_context(viewport={'width':width,'height':660},service_workers='block',
                java_script_enabled=scripts,reduced_motion='reduce')
            c.route('**/*',guard)
            p=c.new_page()
            p.on('pageerror',lambda err:events.append(str(err)[:120]))
            p.set_default_timeout(6000)
            return p
        for w in [320,1440]:
            p=page(w)
            p.goto(origin+prefix+'hub/#guide')
            l=p.locator
            g=lambda name:l('#guide-'+name)
            expect(g('role')).to_be_visible()
            expect(l('.guide-basic')).to_be_hidden()
            # Exercise the real change listeners for every combination, including role defaults.
            route_set=p.evaluate("""()=>{
              const $=id=>document.getElementById('guide-'+id),role=$('role'),task=$('task');
              const choose=(s,key)=>{s.value=key;s.dispatchEvent(new Event('change',{bubbles:true}));};
              const results={};
              for(const r of role.options){
                choose(role,r.value);
                results[r.value]=[...task.options].map(o=>{
                  choose(task,o.value);
                  const key=task.value, result=$('result');
                  return [key,[...result.querySelectorAll('a')].map(a=>a.getAttribute('href')),
                    task.nextElementSibling.textContent===result.querySelector('h3').textContent,
                    task.nextElementSibling.scrollWidth<=task.nextElementSibling.clientWidth+1,
                    document.documentElement.scrollWidth<=innerWidth+1];
                });
              }
              return results;
            }""")
            expected={key:[[k,[prefix+x[0] for x in TOPICS[k][5:]],True,True,True] for k in options.split()]
                for key,_,_,options in ROLES}
            assert route_set==expected,(lang,w,[(k,[r for r in v if r not in expected[k]])for k,v in route_set.items() if v!=expected[k]])
            assert {row[0] for group in route_set.values() for row in group}==set(TOPICS)
            menu_cases=sum(len(v) for v in route_set.values())
            # Both question languages work on either site language.
            actual=p.evaluate("""items=>{
              const $=id=>document.getElementById('guide-'+id),input=$('query');
              return items.map(text=>{
                input.value=text;
                input.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true}));
                const task=$('task'),status=$('status'),r=$('result');
                return [task.value||'-',r.querySelector('a')?.getAttribute('href')||'',
                    task.nextElementSibling.textContent===task.selectedOptions[0]?.label,
                    !!status.textContent && document.activeElement===r,
                    !!task.value===$('help').hidden];
              });
            }""",[row[k]for row in QUESTIONS for k in ('en','ar')])
            target=[[row['task'],prefix+TOPICS[row['task']][5][0] if row['task']!='-' else '',True,True,True]
                for row in QUESTIONS for k in ('en','ar')]
            assert actual==target,[(i,QUESTIONS[i//2],a,t)for i,(a,t) in enumerate(zip(actual,target,strict=True)) if a!=t][:6]
            def ask(text):
                g('query').fill(text+' '+MARKER)
                g('query').press('Enter')
                expect(g('result')).to_be_focused()
                assert p.evaluate("""m=>!JSON.stringify([location.href,history.state,sessionStorage,
                  localStorage,document.body.innerText,...[...document.querySelectorAll('a')].map(a=>a.href)]).includes(m)""",MARKER)
            ask('دفع' if lang=='ar' else 'payment')
            expect(g('help')).to_be_visible()
            assert g('result').locator('button').count()>=2
            g('result').locator('button').nth(1).press('Enter')
            assert g('task').input_value() in ('terms','trace')
            expect(g('help')).to_be_hidden()
            expect(g('result')).to_be_focused()
            ask('أعطني موافقة على الترسية' if lang=='ar' else 'Give me award approval')
            expect(g('help')).to_be_visible()
            expect(g('status')).to_contain_text('لا يمكن' if lang=='ar' else 'cannot approve')
            expect(g('task')).to_have_value('')
            ask('تقييم الجودة أو المطابقة الثلاثية؟' if lang=='ar' else 'Quality score or three-way match?')
            expect(g('result').locator('button')).to_have_count(2)
            g('result').locator('button').nth(1).click()
            expect(g('task')).to_have_value('invoice')
            ask('<img src=x onerror=alert(1)>')
            expect(g('help')).to_be_visible()
            assert not g('result').locator('img').count()
            assert p.evaluate('key=>sessionStorage.getItem(key)',KEY) is None
            g('role').select_option('supplier')
            expect(g('query')).to_have_value('')
            ask('مخزون الأمان' if lang=='ar' else 'safety stock')
            expect(g('task')).to_have_value('reorder')
            assert p.evaluate('key=>sessionStorage.getItem(key)',KEY)=='supplier/reorder'
            expect(g('task').locator('optgroup')).to_have_count(1)
            p.reload()
            expect(g('task')).to_have_value('reorder')
            expect(g('query')).to_have_value('')
            p.goto(origin+inverse+'hub/#guide')
            expect(g('task')).to_have_value('reorder')
            expect(g('result').locator('a').first).to_have_attribute('href',inverse+'desk/#reorder')
            g('result').locator('a').first.click()
            expect(l('#reorder')).to_be_visible()
            assert not events,events
            p.context.close()
            print('PASS',browser.browser_type.name,lang,w,menu_cases,'role paths,',len(actual),'bilingual queries, refine, restore, privacy and route',flush=True)
        for js in [False,True]:
            p=page(scripts=js)
            if js:
                p.add_init_script("""for (const k of ['getItem','setItem','removeItem'])
                   Storage.prototype[k]=()=>{throw new DOMException('Blocked','SecurityError')};""")
            p.goto(origin+prefix+'hub/#guide')
            if js:
                l=p.locator
                expect(g('query')).to_be_visible()
                g('query').fill('مطابقة ثلاثية')
                g('find').click()
                expect(g('task')).to_have_value('invoice')
            else:
                expect(p.locator('.guide-basic a').first).to_be_visible()
                expect(p.locator('#guide-task')).to_be_hidden()
            p.context.close()
        assert not events,events
        print('PASS',browser.browser_type.name,lang,'disabled storage and scripts',flush=True)

if __name__=='__main__':main(run)
