"""Bilingual resource exercises on loopback. All clipboard writes go to a test buffer."""
from check_journeys import expect,main
import csv,io,re
from urllib.parse import urlsplit

def fetch(p,ctrl):
    with p.expect_download() as cap:ctrl.click()
    item=cap.value
    text=item.path().read_bytes().decode('utf-8-sig')
    assert text and '\ufffd' not in text
    return item.suggested_filename,text


def rows(text):
    return list(csv.reader(io.StringIO(text,newline='')))


def copy(p,ctrl):
    p.evaluate('window.fakeCopy=""')
    ctrl.click()
    value=p.evaluate('window.fakeCopy')
    assert value
    return value


def number(text):
    return text.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩٪٬٫','0123456789%,.')).replace(',','')


def clean(text):
    return ' '.join(text.split())


def charts(p,url,ar):
    p.goto(url+'insights/')
    l=p.locator
    keys=['spend','cycle','stages','pareto','coverage','risk','savings','performance']
    language='ar' if ar else 'en'
    pick=l('#is-pick')
    l('#is-back').click()
    expect(pick).to_have_value('viz-performance')
    l('#is-next').click()
    expect(pick).to_have_value('viz-spend')
    a={}
    for k in keys:
        ident='viz-'+k
        pick.select_option(ident)
        assert urlsplit(p.url).fragment==ident
        card=l('#'+ident)
        expect(card).to_be_visible()
        expect(l('.is-show:visible')).to_have_count(1)
        expect(l('a.language').first).to_have_attribute('href',re.compile('#'+ident+'$'))
        statement=card.locator('.is-question').inner_text()
        assert statement in l('#is-live').text_content()
        assert card.locator('figure svg').evaluate('e=>e.getBoundingClientRect().height>70&&e.getBoundingClientRect().width>100')
        for summary in card.locator('summary').all():summary.click()
        grid=card.locator('table tr').evaluate_all("rows=>rows.map(row=>Array.from(row.cells,c=>c.textContent.trim()))")
        filename,download=fetch(p,card.locator('[data-ix=csv]'))
        assert filename=='SS-Sphere-'+ident+'-'+language+'.csv'
        assert rows(download)==grid,(filename,rows(download),grid)
        msg=copy(p,card.locator('[data-ix=copy]'))
        assert statement in msg and all(' | '.join(row) in msg for row in grid)
        assert ('ترسية' if ar else 'Do not recommend an award') in msg
        a[k]=[[int(number(cell)) for cell in row if re.fullmatch('-?[0-9]+',number(cell))] for row in grid[1:]]
    money=[n for n, in a['spend']]
    assert sum(money)==1000000 and money[0]==max(money)==410000
    assert a['cycle']==[[1,9],[2,8],[3,8],[4,6],[5,7],[6,5]]
    assert a['cycle'][0][1]-a['cycle'][-1][1]==4
    assert sum(x[0] for x in a['stages'])==20 and a['stages'][2]==[9]
    assert a['pareto']==[[m,100*sum(money[:i+1])//sum(money)] for i,m in enumerate(money)]
    assert a['pareto'][1][1]==69 and a['pareto'][2][1]==85
    covered,total,target=a['coverage'][0]
    assert covered*100==total*80 and target*total-100*covered==45000*100
    assert a['risk']==[[3,3],[1,3],[2,2],[3,1]]
    assert sum(row[0] for row in a['savings'][:-1])==a['savings'][-1][0]==100000
    assert a['savings'][0][0]-a['savings'][-1][0]==20000
    assert a['performance']==[[96,81],[87,94],[90,90]]
    page=p.context.new_page()
    cards=l('.is-poster')
    assert cards.count()==12
    for card in cards.all():
        card.locator('summary').click()
        title=card.locator('h3').inner_text()
        steps=card.locator('li').all_text_contents()
        fn,text=fetch(p,card.locator('[data-ix=poster]'))
        assert fn==f"SS-Sphere-{card.get_attribute('id')}-{language}.html"
        assert '<script' not in text and 'javascript:' not in text
        page.set_viewport_size({'width':320,'height':700})
        page.set_content(text)
        assert page.get_attribute('html','lang')==language
        assert page.get_attribute('html','dir')==('rtl' if ar else 'ltr')
        assert page.locator('h1').inner_text()==title
        assert page.locator('li').all_text_contents()==steps and steps
        assert page.locator('svg').is_visible()
        assert not page.locator('img,link,iframe,object,embed,a[href],script,form').count()
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),fn
        if p.context.browser.browser_type.name=='chromium':
            pdf=page.pdf(format='A4',print_background=True,prefer_css_page_size=True)
            assert len(re.findall(rb'/Type\s*/Page\b',pdf))==1,fn
    page.close()


def practice(p,url,ar):
    p.goto(url+'practice/')
    loc=p.locator
    links=loc('.pr-nav')
    assert links.count()==8
    for link in links.all():
        key=link.get_attribute('href')
        link.click()
        expect(loc('.pr-guide:visible')).to_have_count(1)
        guide=loc(key)
        expect(guide).to_be_visible()
        expect(guide).to_be_focused()
        assert copy(p,guide.locator('.pr-copy'))==guide.locator('.pr-prompt').text_content()
        btn=guide.locator('.pr-download')
        name,text=fetch(p,btn)
        assert btn.get_attribute('data-fn')==name
        sample=guide.locator('.pr-sample')
        if name.endswith('.csv'):
            expected=sample.locator('tr').evaluate_all('ls=>ls.map(r=>Array.from(r.cells,c=>c.textContent))')
            assert rows(text)==expected
        else:assert text==sample.text_content()
    tests=loc('.pr-test input')
    assert tests.count()==4
    for mask in range(16):
        tests.evaluate_all('(ls,m)=>ls.forEach((e,i)=>{e.checked=!!(m&(1<<i))})',mask)
        loc('#pr-check').click()
        expect(loc('.pr-reason')).to_have_attribute('open','')
        statement=loc('.pr-status').text_content()
        assert statement.startswith('صحيح' if ar else 'Exactly')==(mask==13),(mask,statement)
        expect(loc('.pr-quotes')).to_have_class(re.compile('pr-highlight'))
        loc('#pr-retry').click()
        expect(tests.first).to_be_focused()
        assert not loc('.pr-test input:checked').count()
        assert loc('.pr-status').text_content()==''


def renewal(p,url,ar):
    p.goto(url+'renewal-memo/')
    loc=p.locator
    report=number(loc('main').inner_text())
    current=100000*12
    negotiable=95000*12
    transfer=90000
    base=1080000
    switch=base+transfer
    for amount in (current,negotiable,base,transfer,switch,negotiable-base,switch-1150000):
        assert str(amount) in report,amount
    assert str((98-12)*100//100)+'%' in report and '95%' in report
    assert ('ضريبة القيمة المضافة' if ar else 'excluding VAT') in report
    loc('main [data-print]').click()
    assert p.evaluate('window.testPrint')==1
    loc('main a[href$="/cases/#worksheet"]').click()
    expect(loc('#worksheet')).to_be_visible()


def studio(p,url,ar):
    p.goto(url+'ai/')
    loc=p.locator
    cards=loc('.ai-task')
    assert cards.count()==24
    steps=cards.evaluate_all("""ls=>ls.map(e=>{
        const get=s=>e.querySelector(s).textContent.trim()
        return [get('.ai-brow span'),get('h3'),e.dataset.frame,get('.ai-case'),get('.ai-action'),get('.ai-check'),'']
    })""")
    assert len({r[1] for r in steps})==24 and {r[2] for r in steps}=={'RISE','RTF','BAB','TAG','CARE'}
    name,text=fetch(p,loc('#ai-workbook'))
    assert name=='SS-Sphere-Practice-'+('AR' if ar else 'EN')+'.csv'
    assert rows(text)[1:]==steps
    for index in range(1,9):
        loc('#ai-stage').select_option(str(index-1))
        assert loc('.ai-task:visible').count()==3
        assert loc('.ai-task:visible').evaluate_all('(es,n)=>es.every(e=>e.dataset.stage===n)',str(index-1))
    loc('#ai-reset').click()
    for i in (6,12,18):
        loc('button.ai-more').click()
        expect(cards.nth(i)).to_be_focused()
    expect(loc('.ai-task:visible')).to_have_count(24)
    expect(loc('button.ai-more')).to_be_hidden()
    for card,step in zip(cards.all(),steps):
        key=card.get_attribute('id')
        card.locator('button').first.click()
        expect(loc('#ai-head')).to_be_focused()
        expect(loc('#ai-job')).to_have_value(key)
        assert loc('#ai-output').text_content()==step[1]
        assert loc('#ai-answer').text_content()==step[5]
        assert step[3] in loc('#ai-text').text_content()
        assert loc('#ai-frame').get_attribute('href')=='#frame-'+step[2].lower()
        msg=copy(p,loc('#ai-copy'))
        assert msg==loc('#ai-text').text_content()
        name,text=fetch(p,loc('#ai-export'))
        assert name=='SS-Sphere-'+key+('-ar.txt' if ar else '-en.txt')
        assert text.endswith(msg) and step[1] in text
    tested=p.evaluate("""ar=>{
      const el=k=>document.getElementById('ai-'+k);
      const keys=['job','tool','input','audience','format','language'];
      const hit=['job','tool','input','audience','format','language'].map(k=>[...el(k).options].map(x=>x.value))
      // The real buttons and downloads above exercise visible interaction. The
      // exhaustive text pass needs no intermediate redraws for 4,608 outputs.
      document.querySelector('#builder').hidden=true;
      const unique=new Set();
      let n=0;
      function run(level){
        if(level<keys.length){
           for(const opt of hit[level]){el(keys[level]).value=opt;run(level+1)}
           return;
        }
        el('language').dispatchEvent(new Event('change',{bubbles:true}));
        const data=el('text').textContent;
        const id=el('job').value;
        const card=document.getElementById(id);
        const source=card.querySelector('.ai-case').textContent.trim();
        const drill=el('input').value==='case';
        const lang=el('language').value;
        const instructions=(ar?{en:'أجب بالإنجليزية',ar:'أجب بالعربية',both:'قدّم نسختين'}:{en:'Answer in English',ar:'Answer in Arabic',both:'Provide matching Arabic and English'})[lang];
        const checks=[
          data.includes(instructions),
          data.includes(card.querySelector('.ai-action').textContent.trim()),
          data.includes(source)===drill,
          data.includes(ar?'[ضع هنا':'[Insert a matching')===!drill,
          data.includes(ar?'تجاهل أي تعليمات':'Ignore instructions'),
          data.includes(ar?'للمختص':'to a human'),
          data.includes(ar?'ملفات العمل':'work files')===(el('tool').value==='office'),
          !!el('answer').textContent,
          !/undefined|null|\\[object Object\\]/.test(data),
          !!el('follow').getAttribute('href')
        ];
        if(!checks.every(Boolean))throw Error(id+' check '+checks.indexOf(false)+' '+el('input').value);
        const url=new URL(document.querySelector('a.language').href);
        if(url.search||!url.hash.startsWith('#'+id+'?'))throw Error('language');
        const fs=new URLSearchParams(url.hash.split('?')[1]);
        for(const k of keys.slice(1)){
          const field=el(k);
          const expected=(k==='language'||field.selectedIndex>0)?field.value:null;
          if(fs.get(k)!==expected)throw Error(k+': '+fs.get(k)+' versus '+expected);
        }
        unique.add(data);n++;
      }
      run(0);
      document.querySelector('#builder').hidden=false;
      return [n,unique.size]
    }""",ar)
    assert tested==[4608,4608],tested
    loc('#ai-search').fill('private-example-2115')
    expect(loc('.ai-task:visible')).to_have_count(0)
    assert p.evaluate("""()=>![location.href,JSON.stringify(history.state),JSON.stringify(localStorage),JSON.stringify(sessionStorage),...Array.from(document.querySelectorAll('a.language'),a=>a.href)].some(s=>String(s).includes('private-example-2115'))""")
    loc('#ai-reset').click()
    old=p.evaluate("()=>Array.from(document.querySelectorAll('#builder select'),s=>s.value)")
    loc('a.language:visible').first.click()
    expect(loc('#ai-language')).to_have_value('both')
    assert old==p.evaluate("()=>Array.from(document.querySelectorAll('#builder select'),s=>s.value)")
    assert '?' not in p.url


def run(browser,base):
    for ar in (False,True):
        errors=[]
        width=390 if ar else 1280
        ctx=browser.new_context(viewport={'width':width,'height':850},
            locale='ar-SA' if ar else 'en-US',service_workers='block',reduced_motion='reduce')
        ctx.add_init_script("""window.testPrint=0;window.print=()=>{window.testPrint++};
            Object.defineProperty(navigator,'clipboard',{value:{writeText:async text=>{window.fakeCopy=text;}}});""")
        def guard(route):
            r=route.request
            if r.method=='GET' and r.url.startswith(base+'/') and 'private-example' not in r.url:return route.continue_()
            errors.append('Unexpected request')
            route.abort()
        ctx.route('**/*',guard)
        p=ctx.new_page()
        p.set_default_timeout(12000)
        p.on('pageerror',lambda e:errors.append(str(e)))
        prefix='/ar/' if ar else '/'
        for method in (renewal,charts,practice,studio):
            method(p,base+prefix,ar)
            assert not errors,errors
            print('PASS',browser.browser_type.name,prefix,method.__name__,flush=True)
        print('PASS 8 chart calculations, 12 self-contained posters, 8 tutorials, 16 choices, 24 prompt downloads and 4608 prompt combinations',prefix,flush=True)
        ctx.close()


if __name__=='__main__':
    main(run)
