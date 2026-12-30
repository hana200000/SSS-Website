"""Local spreadsheet round trips, counterfactuals, no implicit approval, paired state and invalid input."""
import csv
from decimal import Decimal as D
from urllib.parse import unquote
from playwright.sync_api import expect
from check_journeys import main
from features.lines import EXAMPLE


def display(value, ar):
    return value.translate(str.maketrans('0123456789,.','٠١٢٣٤٥٦٧٨٩٬٫')) if ar else value


def test(browser, origin, ar, width):
    ctx=browser.new_context(viewport={'width':width,'height':760},reduced_motion='reduce',service_workers='block')
    p=ctx.new_page()
    p.add_init_script("""(()=>{
        window.attemptedCopies=[];
        window.denyCopy=false;
        Object.defineProperty(navigator,'clipboard',{value:{writeText:async text=>{
            window.attemptedCopies.push(text);
            if(window.denyCopy)throw Error('Clipboard blocked for test');
        }}});
        document.execCommand=()=>false;
    })()""")
    p.set_default_timeout(8000)
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.on('response',lambda res:errors.append(str(res.status)) if res.status>=400 else None)
    marker='PrivateOnly74'
    def local(route):
        req=route.request
        if not req.url.startswith(origin+'/') or req.method!='GET' or marker in unquote(req.url) or req.post_data:
            errors.append('Unexpected data transfer')
            return route.abort()
        return route.continue_()
    ctx.route('**/*',local)
    prompt=[]
    def respond(d):
        if not prompt:
            errors.append('Unexpected prompt '+d.message[:30])
            d.dismiss()
        elif prompt.pop(0):
            d.accept()
        else:
            d.dismiss()
    p.on('dialog',respond)

    def url(ar):
        return origin+('/ar/' if ar else '/')+'lines/'
    def el(key):
        return p.locator('#bl-'+key)
    def click(key):
        el(key).click()
    def money(amount,ar=ar):
        expect(el('total')).to_contain_text(display(amount,ar))
    def no():
        expect(el('csv')).to_be_disabled()
        expect(el('totals')).to_be_hidden()
        assert not el('total').text_content()
    def fit():
        assert p.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+1'),(width,p.url)
        assert p.evaluate('''()=>Array.from(document.querySelectorAll('.bl-dialog[open]')).every(n=>n.scrollWidth<=n.clientWidth+1)''')
    def privacy():
        assert p.evaluate('m=>!JSON.stringify([localStorage,sessionStorage,location.href,history.state,window.name]).includes(m)',marker)
        assert not errors,errors
        fit()
    def switch(target):
        p.locator('header .w-lang > summary').click();p.locator('header a.language').click()
        expect(p.locator('html')).to_have_attribute('lang','ar' if target else 'en')
        expect(el('app')).to_be_visible()
        privacy()
    def download(action):
        with p.expect_download() as evt:
            click(action)
        d=evt.value
        assert not d.failure()
        return d
    def report():
        d=download('csv')
        assert d.suggested_filename.endswith(('-AR' if ar else '-EN')+'.csv')
        with d.path().open(encoding='utf-8-sig',newline='') as f:
            return list(csv.reader(f))
    def import_table(text):
        click('load')
        el('paste').fill(text)
        if el('kind').input_value()!='example':prompt.append(True)
        click('apply')
        expect(el('ready')).not_to_be_checked()
        no()
    def edit(i):
        action=p.locator(f'[data-line="{i}"]')
        expect(action).to_have_accessible_name(' '.join(action.inner_text().split()))
        action.press('Enter')
        expect(el('editor')).to_be_visible()
        expect(el('code')).to_be_focused()
        fit()
    assert p.goto(url(ar)).ok
    money('2,990.00')
    expect(el('gap')).to_contain_text(display('60.00',ar))
    expect(el('ready')).not_to_be_checked()
    assert el('approval').is_hidden()
    expect(el('matrix').locator('.bl-win')).to_have_count(3)
    expect(el('impact')).to_contain_text(display('3,100.00',ar))
    el('outages').locator('summary').press('Enter')
    expect(el('backups')).to_contain_text(display('3,050.00',ar))
    expect(el('backups')).to_contain_text(display('3,100.00',ar))
    assert [r[-2] for r in report()[8:11]]==['A','B','A']
    r=report()
    p.evaluate("window.dispatchEvent(new Event('beforeprint'))")
    expect(p.locator('#bl-hardcopy table tbody tr')).to_have_count(4)
    p.evaluate("window.dispatchEvent(new Event('afterprint'))")
    assert not p.locator('#bl-hardcopy table').count()
    assert el('outages').evaluate('n=>n.open')
    assert [D(row[-1]) for row in r[8:11]]==[1000,950,980]
    assert [D(x) for x in r[16][-3:]]==[2930,60,2990],r[16]
    assert [D(row[4]) for row in r[19:25]]==[3050,2990,2990,3100,3050,3100]
    el('limit1').check()
    money('3,050.00')
    privacy()
    switch(not ar)
    money('3,050.00',not ar)
    expect(el('limit1')).to_be_checked()
    switch(ar)
    click('reset')
    money('2,990.00')
    switch(not ar)
    assert el('kind').input_value()=='example'
    switch(ar)
    assert el('data').input_value()==EXAMPLE
    money('2,990.00')
    click('load')
    assert el('work').is_hidden()
    expect(el('copy')).to_be_visible()
    assert p.evaluate("attemptedCopies")==[]
    sample=download('examplefile')
    assert sample.suggested_filename.endswith('.tsv')
    assert sample.path().read_text(encoding='utf-8-sig').strip()==EXAMPLE
    el('file').set_input_files({'name':'quotes.tsv','mimeType':'text/tab-separated-values','buffer':b'\xff\xfe\xef'})
    expect(el('importerror')).not_to_be_empty()
    el('file').set_input_files({'name':'sample.tsv','mimeType':'text/tab-separated-values','buffer':sample.path().read_bytes()})
    expect(el('paste')).to_have_value(EXAMPLE+'\n')
    for bad in [EXAMPLE.replace('K2','K١'),EXAMPLE.replace('K3','\u200bK1'),EXAMPLE.replace('K1','=A1'),
                EXAMPLE.replace('\t19\t','\t\t'),EXAMPLE.replace('180','12.555'),EXAMPLE.replace('K1','\u0640')]:
        el('paste').fill(bad)
        click('apply')
        expect(el('importerror')).not_to_be_empty()
        assert el('data').input_value()==EXAMPLE
    el('paste').fill(EXAMPLE.replace('K1',marker))
    switch(not ar)
    expect(el('paste')).to_have_value(EXAMPLE.replace('K1',marker))
    expect(el('work')).to_be_hidden()
    switch(ar)
    click('apply')
    no()
    el('ready').check()
    money('2,990.00')
    privacy()
    edit(0)
    el('code').fill('k٢')
    click('confirmline')
    expect(el('code')).to_be_focused()
    expect(el('lineerror')).not_to_be_empty()
    el('code').fill(marker)
    el('rate0').fill('')
    click('confirmline')
    expect(el('rate0')).to_be_focused()
    el('rate0').fill('١٠٫٠٠٥')
    click('confirmline')
    no()
    el('ready').check()
    money('2,990.50')
    switch(not ar)
    expect(el('ready')).to_be_checked()
    money('2,990.50',not ar)
    switch(ar)
    assert marker in el('matrix').inner_text()
    privacy()
    saved=download('save')
    tsv=saved.path().read_text(encoding='utf-8-sig')
    assert '10.0050' in tsv and marker in tsv
    row=report()[8]
    assert row[0]==marker and D(row[-1])==D('1000.50')
    click('load')
    assert p.evaluate("attemptedCopies")==[]
    click('copy')
    assert p.evaluate("attemptedCopies")==[EXAMPLE]
    p.evaluate("denyCopy=true")
    click('copy')
    manual=p.locator('#bl-import .sp-manual')
    expect(manual).to_be_focused()
    expect(manual).to_have_value(EXAMPLE)
    assert manual.evaluate("n=>n.selectionStart===0&&n.selectionEnd===n.value.length")
    assert p.evaluate("attemptedCopies")==[EXAMPLE,EXAMPLE]
    # The notice must leave the keyboard target and the selected rows visible.
    assert manual.evaluate("""n=>{
        const t=n.getBoundingClientRect(),status=document.getElementById('sp-status');
        const s=n.parentElement.querySelector('span').getBoundingClientRect();
        return n.readOnly&&n.getAttribute('aria-describedby')===status.id&&status.textContent&&
            s.bottom<=t.top&&t.top<innerHeight&&t.bottom>0;
    }""")
    assert marker in el('data').input_value()
    privacy()
    el('paste').focus()
    expect(manual).to_have_count(0)
    el('copy').press('Enter')
    expect(manual).to_be_focused()
    p.keyboard.press('Escape')
    expect(manual).to_have_count(0)
    expect(el('copy')).to_be_focused()
    el('copy').press('Enter')
    expect(manual).to_be_focused()
    # Intercept the trusted click without opening a system picker.
    el('file').evaluate("""file=>{
        window.pickerHits=0;
        file.addEventListener('click',e=>{e.preventDefault();if(e.isTrusted)window.pickerHits++},{once:true});
    }""")
    el('file').click(delay=120)
    assert p.evaluate("window.pickerHits") == 1
    expect(manual).to_have_count(0)
    assert p.evaluate("attemptedCopies")==[EXAMPLE]*4
    assert marker in el('data').input_value()
    privacy()
    el('file').set_input_files({'name':'saved.tsv','mimeType':'text/tab-separated-values','buffer':tsv.encode('utf-16')})
    expect(el('paste')).to_have_value(tsv)
    prompt.append(False)
    click('apply')
    assert el('import').is_visible() and el('ready').is_checked()
    prompt.append(True)
    click('apply')
    no()
    el('ready').check()
    money('2,990.50')
    click('config')
    el('fee0').fill('-1')
    click('confirmfees')
    expect(el('fee0')).to_be_focused()
    el('fee0').fill('٠')
    el('count').select_option('2')
    expect(el('reduce')).to_be_visible()
    prompt.append(False)
    click('confirmfees')
    expect(el('settings')).to_be_visible()
    prompt.append(True)
    click('confirmfees')
    no()
    el('ready').check()
    money('2,930.50')
    privacy()
    edit(1)
    for i in (0,1):
        el('out'+str(i)).check()
    click('confirmline')
    no()
    expect(el('message')).to_contain_text('K2')
    el('ready').check()
    no()
    click('new')
    el('fee0').fill('0')
    el('fee1').fill('٠')
    prompt.append(True)
    click('confirmfees')
    expect(el('editor')).to_be_visible()
    el('code').fill('ألف')
    el('unit').fill('عبوة')
    el('qty').fill('٢')
    el('rate0').fill('١٫٠٠٥')
    el('rate1').fill('1.0050')
    click('confirmline')
    no()
    el('ready').check()
    money('2.01')
    expect(el('ties')).to_be_visible()
    expect(el('ties')).to_contain_text(display('2',ar))
    click('add')
    el('code').fill('الف')
    el('unit').fill('عبوة')
    el('qty').fill('5')
    el('rate0').fill('٠')
    el('out1').check()
    click('confirmline')
    expect(el('code')).to_be_focused()
    el('code').fill('جيم')
    click('confirmline')
    expect(el('zero')).to_be_visible()
    el('ready').check()
    money('2.01')
    edit(1)
    prompt.append(True)
    click('remove')
    no()
    edit(0)
    prompt.append(True)
    click('remove')
    no()
    expect(el('save')).to_be_disabled()
    switch(not ar)
    expect(el('save')).to_be_disabled()
    switch(ar)
    import_table(EXAMPLE.replace('10\t11\t12','x\t11\tx').replace('22\t19\t18','22\tx\tx'))
    el('ready').check()
    el('limit1').check()
    no()
    expect(el('message')).to_contain_text(display('2',ar))
    el('limit2').check()
    money('3,240.00')
    fit()
    if width<400:
        lines='item\tunit\tqty\tA\tB\tC\tD\tE\tF\nfees\t-\t-\t0\t0\t0\t0\t0\t0\n'
        lines+='\n'.join('UNIT-'+str(i)+'\tea\t1000000\t'+'9999.9999\t'*5+'9999.9999' for i in range(100))
        import_table(lines)
        el('ready').check()
        money('999,999,990,000.00')
        expect(el('add')).to_be_disabled()
        expect(el('ties')).to_contain_text(display(str(6**100),ar))
        assert len(report())>=118
        p.evaluate("document.documentElement.style.fontSize='200%'")
        fit()
        edit(99)
        p.keyboard.press('Escape')
        p.evaluate("document.documentElement.style.fontSize=''")
    prompt.append(True)
    click('reset')
    money('2,990.00')
    privacy()
    assert not prompt,prompt
    ctx.close()
    print('PASS',browser.browser_type.name,ar,width,'plans, ties, files, editing, consent, locale and privacy',flush=True)


def run(browser,origin):
    for ar in (False,True):
        for width in (320,1366):
            test(browser,origin,ar,width)
        p=browser.new_page(java_script_enabled=False,viewport={'width':320,'height':690})
        p.goto(origin+('/ar/' if ar else '/')+'lines/')
        expect(p.locator('#bl-fallback')).to_be_visible()
        expect(p.locator('#bl-app')).to_be_visible()
        expect(p.locator('#bl-total')).to_contain_text(display('2,990.00',ar))
        assert p.locator('main :is(input,select,textarea,button):enabled').count()==0
        assert p.locator('.bl-items li').count()==3
        p.locator('#bl-how summary').press('Enter')
        expect(p.locator('#bl-how pre')).to_be_visible()
        assert p.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+1')
        p.close()


if __name__=='__main__':
    main(run)
