"""Regression tests for the two guided tools and the eight dashboard views.

Run python check_operating.py ss-public after building, with Playwright installed.
Only the chosen local site folder is served. The browser cannot post or fetch another site.
"""
import argparse
import contextlib
import csv
import functools
import io
import json
import re
import threading
from datetime import date, timedelta
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from operating_data import DOCS, ROLES, STEPS
from capability_data import ITEMS
from dashboard_views import VIEWS

BASE_KEYS='order_id requested released category supplier spend_sar baseline_sar contract otif'.split()
EXTRA_KEYS='agreement_id notice_by owner effort_hours local_scope eligible_sar verified_local_sar event_id method bidders qualified'.split()
SAMPLE=[
 ['A001','2026-01-01','2026-01-01','Goods','PrivateAlias','100','120','Y','Y','C1','2027-01-31','B01','10','Y','100','25','E01','OPEN','3','1'],
 ['A002','2026-01-02','2026-01-07','Goods','PrivateAlias','80','','Y','N','C1','2027-01-31','B01','20','Y','40','','E01','OPEN','3','1'],
 ['A003','2026-03-01','2026-03-08','Services','مورّد ب','20','10','N','NA','','','B02','5','N','','','E02','DIRECT','',''],
 ['A004','2026-03-03','2026-03-13','Services','مورّد ب','200','200','Y','Y','C2','2027-04-30','B02','','Y','100','0','E03','SELECTIVE','1','1'],
]


def dataset(rows,short=False):
    f=io.StringIO()
    w=csv.writer(f)
    w.writerow(BASE_KEYS if short else BASE_KEYS+EXTRA_KEYS)
    for row in rows:w.writerow(row[:9] if short else row)
    return f.getvalue().encode('utf-8-sig')


def decode(data):
    return list(csv.reader(io.StringIO(data.decode('utf-8-sig'))))


def save(p,selector,kind=''):
    with p.expect_download(timeout=7000) as answer:
        p.locator(selector).first.click()
    f=answer.value
    if kind:assert f.suggested_filename.endswith(kind),f.suggested_filename
    return f.path().read_bytes()


def swap(p):
    target='ar' if p.locator('html').get_attribute('lang')=='en' else 'en'
    p.locator('.w-lang:visible > summary').first.click()
    p.locator(f'.w-lang a.language[hreflang="{target}"]:visible').first.click()
    expect(p.locator('html')).to_have_attribute('lang',target)
    expect(p.locator('body')).not_to_have_attribute('inert','')
    assert not p.locator('#mx-retry').count()


def download_state(p):
    return json.loads(save(p,'#op-save','.json').decode('utf-8-sig'))


def load_state(p,payload,yes=True):
    p.locator('#op-file').set_input_files(dict(name='progress.json',mimeType='application/json',buffer=json.dumps(payload).encode()))
    if yes is None:
        expect(p.locator('#op-message')).not_to_be_empty()
        expect(p.locator('#op-confirm')).to_be_hidden()
    else:
        expect(p.locator('#op-confirm')).to_be_visible()
        p.locator('#op-replace' if yes else '#op-back').click()


def no_leak(p):
    assert p.evaluate("""!['PrivateAlias','PrivateSample'].some(s=>JSON.stringify([location.href,localStorage,sessionStorage,document.cookie]).includes(s))""")


def open_page(p,base,ar,key):
    p.goto(base+('/ar/' if ar else '/')+key+'/',wait_until='load')
    if key!='dashboard':expect(p.locator('.op-ready')).to_have_count(1)
    else:expect(p.locator('#ux-kpis')).to_be_visible()


def journey(p,base,ar,quick=False):
    open_page(p,base,ar,'procurement-journey')
    el=p.locator
    lang='ar' if ar else 'en'
    assert el('.op-stage').count()==17 and el('.op-stage:visible').count()==1
    pack=save(p,'.op-xlsx','.xlsx')
    assert pack==(Path(__file__).resolve().parent/'models'/f'procurement-handover-{lang}.xlsx').read_bytes()
    data=decode(save(p,'[data-command=raci]','.csv'))
    assert len(data)==52 and all(len(row)==7 and all(row) for row in data)
    for i,row in enumerate(data[1:]):
        assert row[3:]==[('، ' if ar else ', ').join(ROLES[r][ar] for r in role) for role in STEPS[i//3]['roles'][i%3]],row
    el('#op-sector').select_option('1')
    assert el('.op-stage:visible [data-sector="1"]').is_visible()
    el('#op-role').select_option('B')
    assert el('#op-duties li').count()==sum('B' in ''.join(r) for s in STEPS for r in s['roles'])
    el('#op-duties summary').click()
    el('#op-duties a').last.click()
    assert el('#op-step').input_value()==el('.op-stage:visible').get_attribute('id')
    el('#op-step').select_option('need')
    el('#need [data-open=clock]').click()
    el('#op-asof').fill('2027-01-07')
    el('#op-start').fill('2026-12-31')
    # The workday count also appears in the stage preview, register and handover.
    for value,en_label,ar_label in (
        ('1','1 workday','يوم عمل واحد'), ('002','2 workdays','يوما عمل'),
        ('3','3 workdays','3 أيام عمل'), ('10','10 workdays','10 أيام عمل'),
        ('11','11 workdays','11 يوم عمل'), ('103','103 workdays','103 أيام عمل'),
        ('365','365 workdays','365 يوم عمل')):
        converted=value.translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩')) if ar else value
        el('#op-days').fill(converted)
        summary=el('#op-due').inner_text()
        assert summary.split(' · ')[0]==(ar_label if ar else en_label),summary
        assert el('#need [data-preview]').text_content()==summary
        if value=='1':assert summary.endswith('2027-01-03')
    el('#op-days').fill('٢' if ar else '2')
    assert '2027-01-04' in el('#op-due').inner_text(),el('#op-due').inner_text()
    el('#op-holidays').fill('2027-01-03، 2027-01-04')
    assert '2027-01-06' in el('#op-due').inner_text()
    assert el('.op-clock.is-late').count()
    el('#op-finish').fill('2027-01-06')
    assert not el('.op-clock.is-late').count()
    el('#op-week').select_option('6')
    assert '2027-01-05' in el('#op-due').inner_text()
    el('#op-week').select_option('7')
    assert '2027-01-02' in el('#op-due').inner_text()
    for value in ('2027-02-29','2027-01-03,2027-01-03','2027-01-01,'):
        el('#op-holidays').fill(value)
        expect(el('#op-holidays')).to_have_attribute('aria-invalid','true')
    el('#op-holidays').fill('')
    el('#op-finish').fill('2026-12-30')
    expect(el('#op-finish')).to_have_attribute('aria-invalid','true')
    el('#op-finish').fill('2027-01-02')
    for d in ('0','-2','366','2.1'):
        el('#op-days').fill(d)
        expect(el('#op-days')).to_have_attribute('aria-invalid','true')
    el('#op-days').fill('2')
    el('#need .op-record summary').click()
    for k in range(3):
        el(f'#need [data-job="{k}"]').check()
        el(f'#need [data-field="{k}"]').fill(['=neutral','PrivateSample\nملاحظة','<b>Text</b>'][k])
    el('#need [data-decision]').select_option('pass')
    assert el('#op-count').text_content()=='0'
    el('#need [data-ref]').fill('+X')
    assert el('#op-count').text_content()=='1'
    rail=el('a[data-step]').evaluate_all('''links=>links.map(link=>[
      link.getAttribute('aria-label'),
      [...link.childNodes].filter(n=>n.nodeType===3||!n.hasAttribute('aria-hidden')).map(n=>n.textContent).join('').trim()
    ])''')
    assert len(rail)==17 and all(label.startswith(visible+' · ') for label,visible in rail)
    el('#need [data-decision]').select_option('hold')
    assert el('#op-count').text_content()=='0'
    el('#need [data-decision]').select_option('pass')
    assert 'PrivateSample' in save(p,'#need [data-command=sheet]','.txt').decode('utf8')
    rows=decode(save(p,'[data-command=register]','.csv'))
    assert len(rows)==18 and rows[1][7]=='2027-01-02' and "'=neutral" in rows[1] and "'+X" in rows[1]
    before=download_state(p)
    if not quick:
        el('[data-command=first]').click()
        assert el('#op-step').input_value()=='funding'
        for row in STEPS:
            k=row['key']
            el('#op-step').select_option(k)
            assert el('.op-stage:visible').get_attribute('id')==k
            assert el(f'#{k} .op-raci tbody tr').count()==3
            assert el(f'#{k} .op-resources a[download]').count()==len(row['docs'])
        el('#op-step').select_option('need')
        el('#need [data-open=resources]').click()
        expect(el('#need .op-resources h3')).to_be_focused()
        el('#need .op-path summary').click()
        el('#need .op-path a').click()
        assert el('#op-step').input_value()=='route'
        el('#op-step').select_option('need')
    swap(p)
    assert p.url.endswith('#need'),p.url
    assert download_state(p)==before
    swap(p)
    assert p.url.endswith('#need'),p.url
    assert download_state(p)==before
    el('#op-reset').click()
    el('#op-back').click()
    assert download_state(p)==before
    el('#op-reset').click()
    el('#op-replace').click()
    assert el('#op-count').text_content()=='0'
    load_state(p,before,False)
    assert el('#op-count').text_content()=='0'
    load_state(p,before)
    assert download_state(p)==before
    bad=json.loads(json.dumps(before))
    bad['data']['records'][0]['notes'][0]='f'*333
    load_state(p,bad,None)
    assert download_state(p)==before
    no_leak(p)
    return '17 stages, 51 tasks, role links, service dates, handoffs, reset and file validation'


def maturity(p,base,ar,quick=False):
    open_page(p,base,ar,'procurement-maturity')
    el=p.locator
    def choose(k,v):
        if el('#op-area').input_value()!=str(k//2):el('#op-area').select_option(str(k//2))
        el(f'[name=answer{k}][value="{v}"]').check()
    def score():return el('.op-scores bdi').first.text_content()
    assert score().startswith('—')
    el('#op-period').fill('PrivateSample <span> & ع')
    assert el('.op-who span').count()==0 and 'PrivateSample' in el('.op-who').text_content()
    el('.op-area:visible .op-ref input').first.fill('=test')
    for k in range(16):choose(k,3 if k!=15 else '?')
    assert score().startswith('—') and el('#op-count').text_content()=='15'
    choose(15,3)
    assert score()=='75 / 100'
    el('#op-target').select_option('4')
    assert score()=='75 / 100'
    control=next(k for k,v in enumerate(ITEMS) if v['safeguard'])
    choose(control,'?')
    assert score().startswith('—')
    first=el('.op-plans details').first
    warning='صعّد فجوة' if ar else 'Escalate the control gap'
    assert ('تحقّق من الضابط' if ar else 'Verify essential control') in first.inner_text()
    assert warning not in first.inner_text()
    choose(control,'0')
    assert warning in first.inner_text()
    assert score()=='70.3 / 100'
    assert el('.op-plans [data-review]').first.get_attribute('data-review')==str(control)
    plan=decode(save(p,'[data-command=plan]','.csv'))
    assert len(plan)==17 and len(plan[1])==22 and int(plan[1][5])==control+1
    assert any("'=test" in r for r in plan)
    choose(control,3)
    el('[data-audience="1"]').click()
    assert score().startswith('—') and not el('#op-period').input_value()
    for k in range(16):choose(k,4)
    assert score()=='100 / 100'
    mine=download_state(p)
    el('#op-example').click()
    assert score()!='100 / 100'
    el('#op-return').click()
    assert download_state(p)==mine
    el('#op-repeat').click()
    assert score().startswith('—')
    for k in range(16):choose(k,0)
    assert score()=='0 / 100'
    assert '-100' in el('#op-results').text_content()
    plan=decode(save(p,'[data-command=plan]','.csv'))
    assert all(row[19]=='4' for row in plan[1:])
    el('[data-audience="0"]').click()
    assert score()=='75 / 100' and 'PrivateSample' in el('#op-period').input_value()
    before=download_state(p)
    swap(p)
    assert p.url.endswith('#individual'),p.url
    assert download_state(p)==before
    swap(p)
    assert p.url.endswith('#individual'),p.url
    assert download_state(p)==before
    el('#op-reset').click()
    el('#op-replace').click()
    assert score().startswith('—')
    load_state(p,before)
    assert download_state(p)==before
    before['data']['tracks'][0]['answers'][0]='12'
    load_state(p,before,None)
    assert score()=='75 / 100'
    no_leak(p)
    return 'both reviews, unknowns, safeguards, priorities, retest, sample separation and 0/75/100'


def dashboards(p,base,ar,quick=False):
    open_page(p,base,ar,'dashboard')
    el=p.locator
    def change(key):
        el(f'[data-view-link="{key}"]').click()
        assert el('#ux-views [aria-current]').get_attribute('data-view-link')==key
    def stats():return el('.ux-figures strong').all_text_contents()
    def load(data,valid=True):
        if el('#ux-import').is_hidden():el('#ux-load').click()
        el('#ux-file').set_input_files(dict(name='orders.csv',mimeType='text/csv',buffer=data))
        if valid:expect(el('#ux-import')).to_be_hidden()
        else:expect(el('#ux-error')).not_to_be_empty()
    def field(key,val):
        el('#ux-'+key).fill(val)
        el('#ux-'+key).press('Tab')
    el('#ux-load').click()
    full=save(p,'#ux-full-example','.csv')
    assert decode(save(p,'#ux-full-blank','.csv'))==[BASE_KEYS+EXTRA_KEYS]
    assert len(decode(full))==181 and len(decode(full)[1])==20
    load(full)
    p.emulate_media(reduced_motion='no-preference')
    for key,*_ in VIEWS:
        change(key)
        assert len(stats())==4 and el('#ux-matrix tbody tr').count()
        assert el('button[data-plot]:enabled').count()
        assert p.evaluate("""()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+1 &&
          [...document.querySelectorAll('button[data-plot] > svg')].every(s=>{
            const block=s.parentElement.getBoundingClientRect(),bar=s.getBoundingClientRect();
            return bar.width>0&&bar.left>=block.left-1&&bar.right<=block.right+1;
          })"""), (ar,key,'chart outside the button')
        if not quick:
            groups=decode(save(p,'#ux-board-file','.csv'))
            assert len(groups)>1
            el('#ux-matrix [data-sort="1"]').click()
            assert el('#ux-matrix th[aria-sort]').count()==1
            el('[data-row]').first.click()
            assert len(decode(save(p,'[data-do=export]','.csv')))>1
            el('[data-do=clear]').click()
            el('button[data-plot]:enabled').first.click()
            expect(el('#ux-list-title')).to_be_focused()
            assert el('#ux-table tbody tr').count()>0
            if el('#ux-matrix [data-shift="1"]').count():
                el('#ux-matrix [data-shift="1"]').click()
                el('#ux-matrix [data-shift="-1"]').click()
    change('procurement')
    load(dataset(SAMPLE))
    assert el('.ux-kpi strong').all_text_contents()[:4]==['400','10','95.0%','66.7%']
    assert stats()[:3]==['6','10','50.0%'] and '220' in stats()[3],stats()
    change('competition')
    assert stats()==['3','50.0%','100.0%','5.0%'],stats()
    assert len(decode(save(p,'#ux-board-file','.csv')))==4
    el('[data-row="1"]').click()
    assert {r[0] for r in decode(save(p,'[data-do=export]','.csv'))[1:]}=={'A001','A002'}
    change('suppliers')
    assert stats()==['2','55.0%','66.7%','0'],stats()
    field('minimum','2')
    assert stats()[-1]=='1'
    change('spend')
    assert stats()[2:] == ['5,050','—'],stats()
    el('#ux-split').select_option('sup')
    assert len(decode(save(p,'#ux-board-file','.csv')))==3
    change('contracts')
    field('asof','2027-01-31')
    field('notice','0')
    assert stats()[0]=='95.0%' and stats()[2:]==['1','0'],stats()
    field('asof','2027-02-01')
    assert stats()[2:]==['0','1'],stats()
    change('value')
    assert [v.split()[0] for v in stats()]==['10','20','10','80.0%'],stats()
    change('people')
    field('capacity','10')
    assert stats()==['35','1.17','58.3%','3.00'],stats()
    field('team','0')
    assert el('#ux-report').is_disabled() and not stats()
    field('team','2')
    assert stats()[2]=='58.3%'
    change('local')
    assert stats()[:3]==['12.5%','83.3%','10.4% – 27.1%'],stats()
    el('#ux-lgroup').select_option('cat')
    brief=save(p,'#ux-report','.txt').decode('utf-8-sig')
    assert '12.5%' in brief and 'PrivateAlias' in brief
    el('#ux-category').select_option('Goods')
    assert stats()[:2]==['25.0%','71.4%']
    el('#ux-supplier').select_option('مورّد ب')
    assert el('#ux-report').is_disabled() and not stats()
    el('#ux-reset').click()
    el('#ux-supplier').select_option('مورّد ب')
    assert stats()[:2]==['0.0%','100.0%']
    swap(p)
    assert stats()[:2]==['0.0%','100.0%'] and el('#ux-supplier').input_value()=='مورّد ب' and el('#ux-lgroup').input_value()=='cat'
    swap(p)
    assert stats()[:2]==['0.0%','100.0%']
    el('#ux-reset').click()
    bad=[(3,15,'101'),(3,13,'N'),(1,14,'81'),(1,12,'-1'),(0,17,'OPENED'),(0,19,'4'),(0,19,'2'),
         (1,10,'2027-02-29'),(1,10,'2027-01-30'),(0,11,'=formula'),(0,14,'0'),(1,0,'a001'),(2,9,'C2'),(1,15,'missing')]
    for row,col,v in bad:
        sample=[x[:] for x in SAMPLE]
        sample[row][col]=v
        load(dataset(sample),False)
        assert stats()[0]=='12.5%'
    load(dataset(SAMPLE,True))
    assert stats()[:3]==['—','—','—'],stats()
    change('people')
    assert stats()==['—']*4
    change('contracts')
    assert stats()[0]=='95.0%' and stats()[2:]==['—','—']
    change('competition')
    assert stats()==['—']*4
    no_leak(p)
    el('#ux-demo').click()
    change('spend')
    el('#ux-category').select_option(index=2)
    original=stats()
    translated=[x.replace('ر.س','SAR').replace(' من ',' / ') if ar else x.replace('SAR','ر.س').replace(' / ',' من ') for x in original]
    swap(p)
    assert stats()==translated,(stats(),translated)
    swap(p)
    assert stats()==original
    return '8 dashboards, distinct sourcing events, 4-row arithmetic, target dates, blanks, 14 invalid files and drilldowns'


@contextlib.contextmanager
def serve(root):
    csp=next(line.strip().split(': ',1)[1] for line in (root/'_headers').read_text().splitlines() if 'Content-Security-Policy' in line)
    class Static(SimpleHTTPRequestHandler):
        def log_message(self,*_):pass
        def end_headers(self):
            self.send_header('Content-Security-Policy',csp)
            super().end_headers()
    class LocalServer(ThreadingHTTPServer):
        request_queue_size=128
    server=LocalServer(('127.0.0.1',0),functools.partial(Static,directory=str(root)))
    thread=threading.Thread(target=server.serve_forever,daemon=True)
    thread.start()
    try:yield f'http://127.0.0.1:{server.server_port}'
    finally:server.shutdown();server.server_close()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('root',type=Path)
    parser.add_argument('--engine',choices=['chromium','firefox','webkit'],default='chromium')
    parser.add_argument('--quick',action='store_true')
    args=parser.parse_args()
    for lang in ['en','ar']:
        for key in DOCS:
            f=args.root/'assets/playbooks'/f'{key}-{lang}.docx'
            assert f.read_bytes()[:2]==b'PK',f
    with serve(args.root.resolve()) as base,sync_playwright() as pw:
        browser=getattr(pw,args.engine).launch()
        for ar in [False,True]:
            for test in [journey,maturity,dashboards]:
                errors=[]
                def guard(route):
                    req=route.request
                    if req.method=='GET' and req.url.startswith(base+'/'):return route.continue_()
                    if not req.url.startswith(('blob:','data:')):errors.append(req.method+' '+req.url)
                    return route.abort()
                ctx=browser.new_context(accept_downloads=True,service_workers='block',reduced_motion='reduce',
                    viewport={'width':390 if ar else 1366,'height':918},locale='ar-SA' if ar else 'en-GB')
                ctx.route('**/*',guard)
                p=ctx.new_page()
                p.set_default_timeout(8000)
                p.on('pageerror',lambda e:errors.append(str(e)))
                p.on('response',lambda res:errors.append(str(res.status)+' '+res.url) if res.status>=400 else None)
                p.on('console',lambda msg:errors.append(msg.text[:200]) if msg.type=='error' else None)
                result=test(p,base,ar,args.quick)
                assert not errors,errors[:3]
                print(args.engine,'ar' if ar else 'en',test.__name__,result,flush=True)
                ctx.close()
        browser.close()


if __name__=='__main__':main()
