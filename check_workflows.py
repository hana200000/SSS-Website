"""Exercise every register row, evidence rule, stage filter, maturity level and role."""
from check_journeys import main,expect
from urllib.parse import unquote
import csv,io,json,re

PRIVATE='ExampleRow58'
SCALE_KEY='ss-sphere.roadmap.v1'
DIGITS=str.maketrans('٠١٢٣٤٥٦٧٨٩٬٫٪','0123456789,.%')
def numbers(text):
    return re.findall(r'\d+(?:\.\d+)?',text.translate(DIGITS).replace(',',''))

def drive(browser,origin):
    for ar in (False,True):
        prefix='/ar/' if ar else '/'
        width=390 if ar else 1280
        c=browser.new_context(viewport={'width':width,'height':810},reduced_motion='reduce',service_workers='block')
        failures=[]; dialogs=[]
        def only_local(r):
            req=r.request
            if req.method=='GET' and req.url.startswith(origin+'/') and PRIVATE not in unquote(req.url) and not req.post_data:
                return r.continue_()
            failures.append('unexpected request')
            return r.abort()
        c.route('**/*',only_local)
        c.add_init_script("""Object.defineProperty(navigator,'clipboard',{value:{writeText:async s=>{window.copied=s}}});""")
        p=c.new_page()
        p.on('pageerror',lambda err:failures.append(str(err)))
        def refuse(d):
            dialogs.append(d.type)
            d.dismiss()
        p.on('dialog',refuse)
        p.set_default_timeout(8500)
        l=p.locator
        au=lambda k:l('#au-'+k)
        rm=lambda k:l('#rm-'+k)
        def file_of(selector,ext='csv'):
            selector.focus()
            expect(selector).to_be_focused()
            with p.expect_download(timeout=15000) as d:selector.click()
            download=d.value
            assert download.suggested_filename.endswith('.'+ext)
            text=download.path().read_text(encoding='utf-8-sig')
            if ext=='json':return json.loads(text)
            if ext=='csv':return list(csv.reader(io.StringIO(text)))
            return text

        p.goto(origin+prefix+'audit/')
        # Every pair, including a previously selected refund that becomes irrelevant.
        l('.au-actions summary').press('Enter')
        for name in ['finance','owner']:au(name).fill(PRIVATE+name)
        au('due').fill('2028-02-29')
        au('retest').fill('2028-03-01')
        for refund in range(3):
            au('bank').select_option('0')
            au('refund').select_option(str(refund))
            returned=(30000,0,48000)[refund]
            for bank in range(3):
                au('bank').select_option(str(bank))
                actual=[numbers(au(k).text_content()) for k in ('owed','paid','excess','returned','balance')]
                expected=([48000,96000,48000,returned,48000-returned],[48000,48000,0,None,0],[48000,None,None,None,None])[bank]
                assert actual==[[] if n is None else [str(n)] for n in expected],(bank,refund,actual)
                assert au('recovery').is_visible()==(bank==0)
                if bank==0:
                    assert numbers(au('percent').inner_text())==[['62.5','37.5'],['0','100'],['100','0']][refund]
                open_case=bank==0 and refund<2
                assert au('due').is_enabled()==au('finance').is_enabled()==open_case
                note=au('finding').input_value()
                assert (PRIVATE+'finance' in note)==('2028-02-29' in note)==open_case
                assert PRIVATE+'owner' in note and '2028-03-01' in note
                au('prompt').click()
                prompt=p.evaluate('window.copied')
                assert PRIVATE not in prompt and '2028-' not in prompt and '48000' in numbers(prompt)
        if au('retest').evaluate('e=>e.type')=='text':
            au('retest').fill('2027-02-29')
            expect(au('retest')).to_have_attribute('aria-invalid','true')
            assert '2027-02-29' not in au('finding').input_value()
            au('retest').fill('٢٠٢٨-٠٣-٠١')
            assert '2028-03-01' in au('finding').input_value()
        assert au('finding').input_value()==file_of(au('note'),'txt')
        au('filter').select_option('todo')
        l('#check-A01').press('Enter')
        au('result').select_option('1')
        au('ref').fill('R')
        au('test').fill('T')
        l('#check-A02').press('Enter')
        expect(l('[data-check]:visible')).to_have_count(23)
        expect(l('#check-A01')).to_be_hidden()
        au('result').select_option('4')
        au('test').fill('Reason')
        l('#check-A02').press('Enter')
        expect(au('filter')).to_be_focused()
        expect(l('[data-check]:visible')).to_have_count(22)
        au('all').click()
        tests=p.evaluate(r"""async privateCode=>{
          const e=k=>document.getElementById('au-'+k), R=[...document.querySelectorAll('[data-check]')];
          const assign=(id,v,type='input')=>{const a=e(id);a.value=v;a.dispatchEvent(new Event(type,{bubbles:true}));};
          const assert=(q,txt)=>{if(!q)throw Error(txt)};
          let states=0,codes=0;
          for(let i=0;i<R.length;i++){
            const row=R[i],code='ABC'[Math.floor(i/24)]+String(i%24+1).padStart(2,'0');
            assert(row.dataset.check===code,'unexpected ID '+code);
            for(const lookup of [code, code[0].toLowerCase()+' '+(i%24+1), 'أبج'[Math.floor(i/24)]+code.slice(1).replace(/\d/g,d=>'۰۱۲۳۴۵۶۷۸۹'[d])]){
              assign('query',lookup);
              assert(R.filter(x=>!x.hidden).length===1&&!row.hidden,'lookup '+lookup);codes++;
            }
            assign('query','');
            row.querySelector('button').click();
            for(let status=0;status<5;status++){
              assign('result',status,'change');
              for(const [ref,note,ok] of [['','',false],['\u200e','\u200b',false],['R',' ',false],['','N',status===4],['R','N',status!==0]]){
                assign('ref',ref);assign('test',note);
                assert(row.classList.contains('au-ready')===ok,code+' / '+status+' / '+ref+note);
                assert(R.filter(x=>x.classList.contains('au-ready')).length===e('progress').value,'count '+code);
                states++;
              }
            }
            assign('result',String(i%5));
            assign('ref','R-'+code);
            assign('test',privateCode+' '+code+' · مثال');
            assign('action',['=1+1','+1','@draft','-2','  =3'][i%5]);
            assign('who','Reviewer '+code);
            assign('when','2028-02-29');assign('later','2028-03-01');
            e('close').click();
          }
          let combinations=0;
          for(const stage of ['all','0','1','2'])for(const result of ['all','0','1','2','3','4','todo']){
             assign('stage',stage,'change');assign('filter',result,'change');
             const expected=R.filter((r,i)=>(stage==='all'||Math.floor(i/24)===+stage)&&
               (result==='all'||i%5===(result==='todo'?0:+result)));
             assert(expected.map(x=>x.dataset.check).join()===R.filter(x=>!x.hidden).map(x=>x.dataset.check).join(),'filters '+stage+' '+result);
             combinations++;
          }
          e('all').click();
          for(const r of R){
            r.querySelector('button').click();
            assert(e('ref').value==='R-'+r.dataset.check&&e('follow').open,'restore '+r.dataset.check);
            e('close').click();
          }
          const links=[...document.querySelectorAll('.sp-audit a[href^="#check-"]')];
          for(const a of links){
            const same=location.hash===a.hash;
            const visited=same?Promise.resolve():new Promise(resolve=>window.addEventListener('hashchange',resolve,{once:true}));
            a.click();await visited;
            await new Promise(requestAnimationFrame);
            assert(document.activeElement.id===a.hash.slice(1),'deep link '+a.hash);
          }
          return {states,codes,combinations,links:links.length};
        }""",PRIVATE)
        assert tests['states']==1800 and tests['codes']==216 and tests['combinations']==28 and tests['links']>=6
        assert numbers(au('summary').text_content())==['57','72','14','14','14']
        rows=file_of(au('csv'))
        assert len(rows)==73 and all(len(r)==10 for r in rows)
        assert all(r[6].startswith("'") for r in rows[1:])
        assert all(r[0] in r[5] and r[-1]=='2028-03-01' and r[-2]=='2028-02-29' for r in rows[1:])
        assert file_of(au('report'),'txt').count(PRIVATE)==72
        l('a.language:visible').first.click()
        assert dialogs==['confirm']
        assert p.url.startswith(origin+prefix+'audit/')
        saved=file_of(au('json'),'json')
        assert len(saved['data'])==72
        assert PRIVATE not in p.evaluate('JSON.stringify([location.href,history.state,sessionStorage,localStorage])')
        p.reload()
        l('.au-restore summary').press('Enter')
        def pick(raw,name='rows.json'):
            au('file').set_input_files(dict(name=name,mimeType='application/json',buffer=raw))
        payload=json.dumps(saved,ensure_ascii=False).encode()
        pick(payload)
        au('load').click()
        expect(au('progress')).to_have_js_property('value',57)
        assert file_of(au('json'),'json')==saved
        invalid=[payload.replace(PRIVATE.encode(),b'\xfe',1)]
        for index,bad in [(0,'5'),(1,'Line\nBreak'),(2,'a'*701),(3,'\0'),(4,'\r'),(5,'2027-02-29'),(6,'9999-13-04')]:
            copy=json.loads(payload)
            copy['data']['A24'][index]=bad
            invalid.append(json.dumps(copy).encode())
        for j,raw in enumerate(invalid):
            pick(raw)
            au('load').click()
            try:expect(au('loaded')).to_contain_text('بقيت' if ar else 'kept')
            except AssertionError:
                raise AssertionError(('invalid copy',j,dialogs,au('loaded').text_content())) from None
        assert file_of(au('json'),'json')==saved
        assert dialogs==['confirm']
        # Real File object, intentionally delayed bytes. Do not replace later input.
        pick(payload)
        p.evaluate("""()=>{const f=document.getElementById('au-file').files[0],get=f.arrayBuffer.bind(f);
          f.arrayBuffer=()=>new Promise(resolve=>window.finishCopy=()=>resolve(get()));}""")
        au('load').click()
        l('#check-C24').click()
        au('ref').fill('LOCAL-EDIT')
        p.evaluate('window.finishCopy()')
        expect(au('loaded')).to_contain_text('احتُفظ' if ar else 'edits were kept')
        expect(au('ref')).to_have_value('LOCAL-EDIT')
        assert dialogs==['confirm']
        print('PASS',browser.browser_type.name,prefix,'9 payment pairs, audit',tests,'eight invalid copies and mid-read edit',flush=True)

        p.goto(origin+prefix+'roadmap/')
        tests=p.evaluate(r"""()=>{
          const e=k=>document.getElementById('rm-'+k), R=[...document.querySelectorAll('.rm-row')];
          const set=(key,v)=>{const a=e(key);a.value=v;a.dispatchEvent(new Event('change',{bubbles:true}));};
          const nums=k=>e(k).textContent.replace(/[٠-٩]/g,d=>String(d.charCodeAt(0)&15)).match(/\d+/g)?.map(Number)||[];
          const assert=(q,m)=>{if(!q)throw Error(m)};
          let n=0;
          R.forEach((row,i)=>{
            row.querySelector('a').click();
            assert(e('area').selectedIndex===i,'selected '+i);
            assert(e('template').hash==='#'+row.dataset.form,'template '+i);
            for(let now=0;now<=5;now++)for(let goal=0;goal<=5;goal++){
              set('now-'+i,now||'');set('goal-'+i,goal||'');
              const delta=nums('delta');
              const expected=[now,goal,now&&goal>now?goal-now:0].filter(Boolean);
              assert(String(delta)===String(expected),'delta '+i+' '+now+' '+goal+' '+delta);
              const status=nums('status');
              assert(String(status)===String([Number(now>0),8,Number(now>0&&goal>now)]),'total '+i);
              assert(row.querySelectorAll('.rm-current').length===Number(now>0),'current');
              assert(row.querySelectorAll('.rm-target').length===Number(goal>0),'target');
              assert(row.querySelectorAll('.rm-past').length===Math.max(0,now-1),'prior');
              n++;
            }
            set('now-'+i,'');set('goal-'+i,'');
          });
          return n;
        }""")
        assert tests==288
        rm('example').click()
        assert numbers(rm('status').inner_text())==['8','8','7']
        for i in range(8):
            rm('area').select_option(index=i)
            assert rm('now-'+str(i)).input_value()=='32432123'[i]
            assert rm('goal-'+str(i)).input_value()=='43443244'[i]
            rm('owner').fill(PRIVATE+'-'+str(i))
            rm('date').fill(f'2028-02-{i+1:02d}')
            for k in ('start','pilot','check','proof'):
                rm(k).fill('@draft-'+str(i)+' '+k+' · مسودة')
        prompts=set()
        for role in range(6):
            rm('role').select_option(index=role)
            path=rm('path-'+str(role))
            expect(path).to_be_visible()
            expect(l('.rm-path:visible')).to_have_count(1)
            path.locator('.rm-copy').click()
            prompt=p.evaluate('window.copied')
            assert PRIVATE not in prompt and len(prompt)>90
            prompts.add(prompt)
        assert len(prompts)==6
        if rm('date').evaluate('e=>e.type')=='text':
            rm('date').fill('2029-02-29')
            expect(rm('date')).to_have_attribute('aria-invalid','true')
            assert '2029-02-29' not in p.evaluate('k=>sessionStorage.getItem(k)',SCALE_KEY)
            rm('date').fill('۲۰۲۸-۰۲-۰۸')
        p.reload()
        assert rm('owner').input_value()==PRIVATE+'-7'
        rows=file_of(rm('export'))
        assert len(rows)==9 and all(len(row)==12 for row in rows)
        for i,row in enumerate(rows[1:]):
            assert row[5:7]==[PRIVATE+'-'+str(i),f'2028-02-{i+1:02d}']
            assert all(x.startswith("'@draft-") for x in row[7:11])
        p.evaluate("""k=>{const s=JSON.parse(sessionStorage.getItem(k));
          Object.assign(s.items[7],{date:'2027-02-29',owner:'a'.repeat(81),proof:'X'.repeat(181),goal:'6'});
          s.items[1].date='2028-02-29';sessionStorage.setItem(k,JSON.stringify(s));}""",SCALE_KEY)
        p.reload()
        assert not rm('date').input_value() and len(rm('owner').input_value())<=80 and not rm('goal-7').input_value()
        rows=file_of(rm('export'))
        assert rows[2][6]=='2028-02-29' and rows[-1][5:7]==[rm('owner').input_value(),''] and rows[-1][10]==rm('proof').input_value()
        assert '2027-02-29' not in str(rows)
        expect(l('#rm-privacy + p[role=status]')).to_be_visible()
        rm('clear').click()
        rm('yes').click()
        assert p.evaluate('k=>sessionStorage.getItem(k)',SCALE_KEY) is None
        assert PRIVATE not in p.evaluate('JSON.stringify([location.href,history.state,sessionStorage,localStorage])')
        p.evaluate("k=>sessionStorage.setItem(k,'{')",SCALE_KEY)
        p.reload()
        expect(l('#rm-privacy + p[role=status]')).to_be_visible()
        assert numbers(rm('status').inner_text())==['0','8','0']
        assert not failures,failures
        print('PASS',browser.browser_type.name,prefix,'288 level pairs, eight area plans, six distinct role prompts, partial and malformed restore, CSV',flush=True)
        c.close()

if __name__=='__main__':main(drive)
