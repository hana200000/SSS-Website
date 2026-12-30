"""Reconcile the worked maintenance case across the journey, forms, agent and downloads.

Run after build_site.py. Uses only public case data and the standard library.
No condition here authorises an award, contract amendment or payment.
"""
import copy
import re
import sys
from collections import Counter
from datetime import datetime
from decimal import Decimal as D
from html.parser import HTMLParser
from pathlib import Path
from zipfile import ZipFile

from agent_story import FIELDS, SCENES, VISUALS, INTRO, PROMPT, CLOSE, PROMISE, SIGNATURE
from agent_trace import TRACE, DECISIONS
from continuum import PASSED
from decision_records import RECORDS
from money_path import MILESTONES
from operating_data import STEPS, ROLES
import procurement_kit as kit

KEYS = 'need funding scope route qualify pack tender evaluate award contract mobilise order receive pay performance change exit'.split()
REF = re.compile(r'(?<![A-Z0-9])[A-Z]{1,3}[0-9]{1,3}(?![A-Z0-9])')

def check(value, message):
    if not value:
        raise ValueError(message)

def paired(value, context):
    """Only compare reference tokens in bilingual text pairs, without guessing at the Arabic."""
    if isinstance(value, dict):
        return sum(paired(item, context+'.'+key) for key,item in value.items())
    if isinstance(value, (list,tuple)):
        if len(value)==2 and all(isinstance(s,str) for s in value):
            left, right = (Counter(REF.findall(x)) for x in value)
            check(left==right, f'{context} reference mismatch {left} versus {right}')
            return 1
        return sum(paired(item, f'{context}.{i}') for i,item in enumerate(value))
    return 0

def identifiers():
    count = 0
    check(len(RECORDS)==29 and len(STEPS)==len(SCENES)==len(PASSED)==len(TRACE)==17, 'Coverage')
    check([s['key'] for s in STEPS]==KEYS and list(RECORDS)[:17]==KEYS and list(TRACE)==KEYS, 'Handoff order')
    check(len(DECISIONS)==5 and len(VISUALS)==19, 'Agent decisions and chapters')
    for n, step in enumerate(STEPS,1):
        k=step['key']
        check(RECORDS[k]['code']==f'R{n:02d}', f'{k} record ID')
        check(len(step['tasks'])==len(step['roles'])==len(step['fields'])==3, f'{k} task coverage')
        check(step['days']>0, f'{k} working-day target')
        for r,a,c,i in step['roles']:
            group=r+a+c+i
            check(r and len(a)==1 and set(group)<=set(ROLES) and len(set(group))==len(group), f'{k} RACI conflict')
        count += paired(step['case'], 'worked.'+k)
        count += paired(PASSED[n-1], 'result.'+k)
        for field in FIELDS:
            count += paired(SCENES[k][field], 'agent.'+k+'.'+field)
    for k,record in RECORDS.items():
        check(len(record['fields'])==(5 if k in ('service','agent') else 4) and len(record['columns'])==4 and record['ledger'], k+' schema')
        for row in record['ledger']:
            check(len(row)==len(record['columns']), k+' ledger columns')
        for field in ('title','principle','result','fields','ledger','columns','label','responsible','reviewer'):
            count += paired(record[field], k+'.'+field)
    for decision in DECISIONS:
        for field in ('label','brief','ask','first','second','stop','accept'):
            count += paired(decision[field],'decision.'+decision['key']+'.'+field)
    for pair in [INTRO,PROMPT,CLOSE,PROMISE,SIGNATURE,*VISUALS.values()]:
        count += paired(pair,'film')
    for k,amount,title,note,_ in MILESTONES:
        count += paired(title, k+'.amount')
        count += paired(note, k+'.explanation')
    return count

def arithmetic(trace):
    def source(key):return trace[key][1]
    def output(key):return trace[key][3]
    # All amounts are illustrative SAR net of tax. No option or reserve is a payment.
    f=source('funding')
    check(f['currency']=='SAR' and f['basis']=='pre_tax','Currency and tax basis')
    limit=f['annual_limit']
    annual=limit*f['base_years']
    options=limit*f['optional_years']
    authority=annual+options
    check((annual,options,authority)==(60000,120000,180000) and f['budget']>=annual,'Term and reserve')
    check(output('funding')==dict(base_year=annual,option_value=options,approval_basis=authority,reserve_request=annual),'Approval basis')
    visits=len(output('need')['sites'])*output('need')['visits_per_site']
    check(visits==source('pack')['fixed_visits']==12 and source('pack')['urgent_calls']==6,'Basket scope')
    check(source('pack')['approved_versions']==['I3','S3','P3','C3'],'Issued pack')
    check(output('pack')['travel']=='once' and output('pack')['parts']=='outside_rank','Travel and parts')
    check(output('pack')['empty_rate']=='hold' and output('pack')['tie']=='lower_call_rate','Missing rate and tie')
    check(source('tender')['visibility']=='receipts_only' and output('tender')['bid_access'] is False,'Sealed bids')
    rates=source('evaluate')['rates_visit_and_call']
    check(rates=={'A':[3600,1300+700],'B':[4000,800]},'Travel counted once')
    def basket(n):
        return tuple(rates[who][0]*visits + rates[who][1]*n for who in ('A','B'))
    check(basket(2)==(47200,49600) and basket(4)==(51200,51200),'Sensitivity and crossover')
    a,b=basket(6)
    check((a,b)==(55200,52800) and output('evaluate')==dict(visits=visits,calls=6,A=a,B=b,difference=a-b,crossover=4),'Ranking')
    check(output('award')['value_SAR']==authority and output('award')['hold_until']=='original_offer_confirmed','Award hold')
    start=source('scope')['start']
    clause=source('contract')
    check(clause['clause']==7 and start==clause['issued_C3']==clause['draft_ar']=='fault.logged','Logged start')
    check(clause['draft_en']=='team.dispatched' and output('contract')==dict(ar=start,en=start,recheck=True),'Clause reconciliation')
    ready=source('mobilise')
    check(ready['dispatch_tests']==dict(primary=3,backup=3) and ready['escort_test']==[False,True],'Escort and roster')
    check(ready['roster']==output('mobilise')['roster']=='R3' and output('mobilise')['backup_crew']=='tested','Mobilisation input')
    po=source('order')
    committed=po['lines']*po['unit_price']
    check(po['unit_price']==rates['B'][0] and committed==12000,'Order amount')
    check(output('order')==dict(existing='PO12',committed=committed,remaining=annual-committed,new_order=False),'Idempotent retry')
    received=source('receive')
    accepted=sum(received['witnessed_restart'])
    check(accepted==output('receive')['accepted']==2 and received['performed']==3 and output('receive')['pending']==1,'Acceptance')
    inv=source('pay')
    check(inv['order']==received['order']=='PO12' and inv['invoice']=='I14' and inv['billed']==committed,'Invoice lineage')
    review=accepted*po['unit_price']-inv['prior_paid']
    disputed=committed-review
    check(review==inv['accepted']==8000 and disputed==4000,'Payment amounts')
    check(output('pay')==dict(review=review,disputed=disputed,release=False,reset_due_date=False),'Payment remains gated')
    timestamps=source('performance')
    def instant(k):return datetime.strptime(timestamps[k],'%H:%M')
    elapsed=(instant('arrived')-instant('logged')).total_seconds()/60
    perf=output('performance')
    check(instant('logged')<instant('dispatched')<instant('arrived') and elapsed==perf['arrival_min']==132,'SLA origin')
    check(elapsed-output('scope')['arrival_max_min']==perf['late_min']==12,'Late arrival')
    check(perf['restart_min']==300 < output('scope')['restart_max_min']==480,'Separate restoration target')
    check((perf['on_time'],perf['eligible'])==(5,6),'Rate denominator')
    c=source('change')
    uplift=(D(c['review'])/D(c['base'])-1)*D(str(c['share']))
    check(uplift*100==D(str(output('change')['rate_change_pct']))==D('2.4'),'Index share')
    check(c['unit_SAR']*uplift==output('change')['future_amount_SAR']==96,'Price change')
    check(output('change')['apply_to_PO12'] is False and output('change')['before_caps'],'No retroactive change')
    out=output('exit')
    check(perf['active']==out['active']=='R3' and perf['proposed']=='R4' and perf['R4_drill']==out['R4_drill']=='pending','Proposed R4')
    check(not source('exit')['extension_exercised'] and not out['issue_notice'] and not out['close'] and out['dispute_SAR']==disputed,'No false closure')
    check([(k,v)for k,v,*_ in MILESTONES]==list(zip(('funding','evaluate','order','pay','exit'),(authority,b,committed,review,disputed))),'Five amounts')

class Contents(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids = Counter()
        self.links = []
        self.back = []
        self.lang = ''
        self.feed(text)
        self.close()
    def handle_starttag(self,tag,attrs):
        d = dict(attrs)
        if tag=='html':self.lang=d.get('lang')
        if d.get('id'):self.ids[d['id']]+=1
        if 'data-cash' in d:
            self.links.append((d['data-cash'],d.get('href')))
        if 'data-return-cash' in d:
            self.back.append(d['data-return-cash'])

def check_render(text, lang, book):
    doc=Contents(text)
    check(doc.lang==lang,'Journey language')
    anchors=[(k,'#'+k if book else '#sx-'+k+'-example') for k,*_ in MILESTONES]
    check(doc.links==anchors, 'Financial evidence links')
    for key, href in anchors:
        check(doc.ids[href[1:]]==1 and RECORDS[key]['code'] in text, f'{key} missing destination')
    for key,amount,title,note,_ in MILESTONES:
        check(f'{amount:,}' in text and title[lang=='ar'] in text,'Missing amount '+key)
    if not book:
        check(doc.back==[k for k,_ in anchors],'Return buttons')
        for k in KEYS:
            for pane in ('raci','control','resources','example','do'):
                check(doc.ids[f'sx-{k}-{pane}']==1,'Missing branch '+k+'-'+pane)

def verify(root):
    records=root/'assets/records'
    for lang in ('en','ar'):
        page=root/('ar/' if lang=='ar' else'')/'procurement-journey/index.html'
        check_render(page.read_text(encoding='utf8'),lang,False)
        with ZipFile(records/f'procurement-policy-and-forms-{lang}.zip') as bundle:
            check(len(bundle.namelist())==31 and len(set(bundle.namelist()))==31 and not bundle.testzip(), 'Casebook package integrity')
            html=bundle.read(f'00-procurement-casebook-{lang}.html').decode('utf8')
            check_render(html,lang,True)
            for k in kit.STEMS:
                data=bundle.read(kit.kitname(k,lang))
                check(data==(records/f'{k}-{lang}.docx').read_bytes(), f'{k} packet mismatch')
                check(RECORDS[k]['code'] in html if k!='policy' else 'P01' in html,'Missing form code '+k)

def faults():
    # Check the checker itself using corrupted copies. Never edit a source file.
    def reject(fn,*args):
        try:fn(*args)
        except ValueError:return
        raise AssertionError('Corrupted case passed')
    reject(paired,('Visit PO12','زيارة 12'),'altered ID')
    cases=[
        ('evaluate',1,'rates_visit_and_call',{'A':[3600,2700],'B':[4000,800]}),
        ('mobilise',3,'backup_crew','not_verified'),
        ('exit',3,'active','R4'),
        ('pay',3,'release',True),
        ('change',3,'apply_to_PO12',True),
        ('order',3,'new_order',True),
        ('performance',3,'arrival_min',112),
        ('contract',3,'en','team.dispatched')]
    for k,side,item,value in cases:
        data=copy.deepcopy(TRACE)
        data[k][side][item]=value
        reject(arithmetic,data)
    return 1+len(cases)

if __name__=='__main__':
    num=identifiers()
    arithmetic(TRACE)
    tests=faults()
    verify(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent/'ss-public')
    print(f'PASS {num} bilingual pairs, 17 stages, 51 assignments, 5 milestones, 60 files, 2 casebooks and {tests} rejected corruptions')
