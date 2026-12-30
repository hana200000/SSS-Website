"""End-to-end buyer-facing rounding, tie, invalidation and restoration checks."""
from check_journeys import main
from playwright.sync_api import expect
import json, csv, re
from zipfile import ZipFile
from pathlib import Path
from tempfile import TemporaryDirectory
from io import BytesIO
digits=str.maketrans('٠١٢٣٤٥٦٧٨٩٫٬','0123456789.,')

def working_values(page,ar):
    """A one-sheet action must never clear another sheet. A global reset names its scope."""
    q=page.locator
    replies=[];observed=[]
    def answer(dialog):
        observed.append((dialog.type,dialog.message))
        if replies and replies.pop(0):dialog.accept()
        else:dialog.dismiss()
    page.on('dialog',answer)
    def select(key):q('#st-picker').select_option(key)
    def raw(name):return q('#st-'+name).input_value().translate(digits)
    def press(key,choice=None):
        element=q('#st-'+key)
        before=len(observed)
        if choice is not None:replies.append(choice)
        element.press('Enter')
        if choice is None:
            assert len(observed)==before,(key,observed)
        else:
            assert len(observed)==before+1 and not replies,(key,observed)
            kind,text=observed[-1]
            assert kind=='confirm'and bool(re.search('[ء-ي]',text))==ar,(key,kind,text)
            assert ('كل الحاسبات'if ar else'all calculators')in text if key=='reset'else ('هذه الحاسبة'if ar else'this calculator')in text
            assert '28.22'not in text and '0.35'not in text
    try:
        assert raw('impact')=='0.35'
        select('evaluation')
        assert raw('price')=='49'and raw('a')==raw('b')=='yes'
        press('clear',False)
        press('example',False)
        assert raw('price')=='49'and raw('a')==raw('b')=='yes'
        assert q('#st-download').is_disabled()
        press('example',True)
        assert raw('price')!='49'and q('#st-download').is_enabled()
        # The visible sheet now shows a sample, but another one still holds work.
        press('reset',False)
        select('risk')
        assert raw('impact')=='0.35'
        press('clear',True)
        assert raw('impact')==''and q('#st-download').is_disabled()
        press('example')
        assert raw('impact') not in ('0.35','')
        q('#st-impact').fill('92')
        select('value')
        press('reset',True)
        select('risk')
        assert raw('impact')!='92'and q('#st-download').is_enabled()
        press('reset')
        print('PASS','ar'if ar else'en','single-tool replacement and global reset, cancel, accept, no edits and cross-tool retention',flush=True)
    finally:
        page.remove_listener('dialog',answer)

def run(browser,origin):
    problems=[]
    for ar in (False,True):
        lang='ar' if ar else 'en'
        p=browser.new_page(viewport={'width':390 if ar else 1320,'height':840},reduced_motion='reduce',locale='ar-SA' if ar else 'en-US',service_workers='block')
        p.set_default_timeout(8000)
        p.on('pageerror',lambda e:problems.append(str(e)))
        p.route('**/*',lambda rt:rt.continue_() if rt.request.method=='GET' and (rt.request.url.startswith(origin+'/') or rt.request.url.startswith('file:///')) else rt.abort())
        root=origin+('/ar/' if ar else '/')
        L=p.locator
        def record(tag,actual,ok):
            print('PASS' if ok else 'FAIL',lang,tag,str(actual)[:200],flush=True)
            if not ok:problems.append((lang,tag,actual))
        def fill(prefix,kv):
            for k,v in kv.items(): L('#'+prefix+'-'+k).fill(str(v))
        def csvrows(btn):
            with p.expect_download()as dl:L(btn).click()
            return list(csv.reader(dl.value.path().read_text(encoding='utf-8-sig').splitlines()))
        p.goto(root+'workbench/#tools-evaluation')
        fill('st',dict(pA=100,pB=100,qA='28.23',qB='28.24',price=50,quality=50))
        for k in 'ab':L('#st-'+k).select_option('yes')
        lead=L('#st-output .st-lead').inner_text()
        shown=L('#st-output dd').all_inner_texts()[:2]
        record('displayed tie',[lead,*shown],('تعادل' if ar else 'Tie') in lead and all('64.12' in s.translate(digits)for s in shown))
        csv1=csvrows('#st-download')
        record('exported scores',[r[1]for r in csv1 if len(r)>1][-8:],sum(r[1]=='64.12' for r in csv1 if len(r)>1)==3)
        L('#st-qA').fill('28.22')
        lead=L('#st-output .st-lead').inner_text()
        record('one hundredth apart',lead,('«ب»' if ar else 'B scores') in lead)
        L('#st-price').fill('49')
        record('invalid weight',L('#st-output').inner_text(),L('#st-download').is_disabled())
        L('#st-picker').select_option('risk')
        fill('st',dict(chance=90,impact='0.35',residual=0,newImpact=0,cost=0))
        lead=L('#st-output .st-figure').inner_text().translate(digits)
        export=csvrows('#st-download')
        record('risk screen and unrounded audit column',lead+' '+str(export[-6:-4]),'0.32' in lead and
               all(len(row)==4 for row in export) and any(r[1]=='0.32' and r[3]=='0.315' for r in export))
        working_values(p,ar)
        p.goto(root+'lab/')
        L('#dl-count').select_option('2')
        for j in (0,1):L('#dl-gate'+str(j)).select_option('pass')
        if L('#dl-sync').is_checked():L('#dl-sync').uncheck()
        fill('dl',dict(wp=50,wq=50,ws=0,quote0='99.99',quote1='100',quality0='0',quality1='0.31'))
        threshold=L('.dl-threshold').inner_text().translate(digits)
        record('equal-score threshold 96.875',threshold,'96.88' in threshold)
        fill('dl',dict(wp=100,wq=0,ws=0,quote0='99994999999.99',quote1='100000000000'))
        budget=csvrows('#dl-score-csv')
        vals=[r[-1]for r in budget if len(r)==9][1:3]
        record('cost ratio just below half',vals,vals==['100','99.99'])
        fill('dl',dict(years=1,rate=20,price0=0,start0=0,run0=0,end0=0,salvage0='0.03',price1=0,start1=0,run1=0,end1=0,salvage1='0.02'))
        budget=csvrows('#dl-cost-csv')
        vals=[r[-2]for r in budget if len(r)==12][1:3]
        record('resale midpoint',vals,vals==['-0.03','-0.02'])
        L('#dl-sync').check()
        record('no negative price scoring',L('#dl-score-results').inner_text()[:65],L('#dl-score-csv').is_disabled())
        L('header .w-lang > summary').click();L('header .language').click()
        expect(L('html')).to_have_attribute('lang','en' if ar else 'ar')
        L('#dl-sync').uncheck()
        record('manual price restored',L('#dl-quote0').input_value(),L('#dl-quote0').input_value()=='99994999999.99')
        with TemporaryDirectory()as folder:
            for offline in (False,True):
                if offline:
                    name='SS-Sphere-Calculators-'+lang.upper()
                    file=Path(folder)/(name+'.html')
                    with ZipFile(BytesIO(p.request.get(origin+'/assets/'+name+'.zip').body())) as z:file.write_bytes(z.read(file.name))
                    p.goto(file.as_uri())
                else:p.goto(root+'calculators/')
                L('#c13-select').select_option('risk')
                fill('c13-risk',dict(p=90,loss='0.35',r=0,res=0,cost=0))
                L('#c13-risk-cost').press('Enter')
                value=L('#risk dd').first.inner_text().translate(digits)
                record('risk 0.315 '+('ZIP' if offline else 'web'),value,'0.32'in value)
                with p.expect_download()as ev:L('#risk [data-export]').click()
                memo=ev.value.path().read_text(encoding='utf-8-sig').translate(digits)
                record('risk memo '+('ZIP' if offline else 'web'),value,'0.32' in memo)
                L('#c13-select').select_option('tco')
                fill('c13-tco',dict(buy=0,run=0,rate=20,years=1,end=0,sale='0.03'))
                L('#c13-tco-sale').press('Enter')
                value=L('#tco dd').first.inner_text().translate(digits)
                record('TCO net resale '+('ZIP' if offline else 'web'),value,'-0.03'in value)
        p.close()
    assert not problems,problems
if __name__=='__main__':main(run)
