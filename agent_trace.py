"""Example adapter contracts for the fictional case. No executable connections."""
from pathlib import Path
from agent_story import SCENES
from decision_records import BEGIN

def read_questions():
    sections=Path(__file__).with_name('agent-decisions.txt').read_text('utf8').strip().split('@')[1:]
    decisions=[];flow=[]
    for i,section in enumerate(sections):
        fields='label brief ask first second stop accept'.split()
        raw=[x.strip() for x in section.splitlines() if x.strip()]
        steps=raw.pop(0).split();good=int(raw.pop())
        assert len(raw)==len(fields) and good in (0,1)
        pairs=[tuple(item.split(' | ')) for item in raw]
        assert all(len(p)==2 and all(p) for p in pairs)
        decisions.append(dict(zip(fields,pairs),steps=steps,i=i,key=steps[-1],good=good));flow+=steps
    assert len(decisions)==5 and tuple(flow)==BEGIN
    return decisions
DECISIONS=read_questions()

# The approved adapters retrieve the minimum facts. A separate decision service owns every write.
TRACE={
 'need':('maintenance.coverage',dict(faults=['F01','F02','F03'],tested_spares={'A':1},field_cover=[]),
  'requirement.draft',dict(sites=['A','B','C'],visits_per_site=4,retain_spare=True),'sponsor.confirm'),
 'funding':('finance.available',dict(currency='SAR',basis='pre_tax',budget=65000,annual_limit=60000,base_years=1,optional_years=2),
  'authority.check',dict(base_year=60000,option_value=120000,approval_basis=180000,reserve_request=60000),'finance.reserve'),
 'scope':('service.events',dict(zone='Asia/Riyadh',source='service_desk',start='fault.logged'),
  'specification.check',dict(arrival_max_min=120,restart_max_min=480,witness_required=True),'technical.accept'),
 'route':('market.dependencies',dict(firms=4,dispatch_bases=3,shared_by=2),
  'contingency.test',dict(independence='unverified',route='two_stage'),'procurement.select'),
 'qualify':('prequal.find',dict(bidder='B',site='C',shift='night',received_before_close=True),
  'evidence.link',dict(source='R3',location='C/night',new_file=False),'compliance.verify'),
 'pack':('tender.manifest',dict(approved_versions=['I3','S3','P3','C3'],fixed_visits=12,urgent_calls=6),
  'pricing.test',dict(travel='once',empty_rate='hold',parts='outside_rank',tie='lower_call_rate'),'tender.release'),
 'tender':('portal.receipts',dict(event='P17',question='Q4',visibility='receipts_only',eligible=2),
  'recipients.compare',dict(confirmed=2,bid_access=False),'officer.open'),
 'evaluate':('bids.released',dict(event='P17',basis='SAR_pre_tax',rates_visit_and_call={'A':[3600,2000],'B':[4000,800]}),
  'basket.compute',dict(visits=12,calls=6,A=55200,B=52800,difference=2400,crossover=4),'panel.sign'),
 'award':('tender.compare',dict(baseline='B3',recommendation='E3',exception='remove_C_nights'),
  'notice.block',dict(required=True,hold_until='original_offer_confirmed',value_SAR=180000),'delegate.authorise'),
 'contract':('contract.align',dict(clause=7,issued_C3='fault.logged',draft_ar='fault.logged',draft_en='team.dispatched'),
  'redline.propose',dict(ar='fault.logged',en='fault.logged',recheck=True),'signatories.execute'),
 'mobilise':('onboarding.readiness',dict(supplier_record='V7',verified=True,roster='R3',dispatch_tests={'primary':3,'backup':3},site='C',escort_test=[False,True]),
  'readiness.report',dict(site_entry='retested',backup_crew='tested',roster='R3',bank_fields=False),'manager.clear'),
 'order':('orders.lookup',dict(request_key='R1-C4-PLANNED-01',currency='SAR',lines=3,unit_price=4000),
  'retry.reconcile',dict(existing='PO12',committed=12000,remaining=48000,new_order=False),'buyer.release'),
 'receive':('inspection.events',dict(order='PO12',performed=3,witnessed_restart=[True,True,False]),
  'receipt.propose',dict(accepted=2,pending=1,finally_rejected=0,defect='N3'),'receiver.confirm'),
 'pay':('payables.match',dict(invoice='I14',order='PO12',billed=12000,accepted=8000,prior_paid=0),
  'exception.draft',dict(review=8000,disputed=4000,release=False,reset_due_date=False),'finance.review'),
 'performance':('service.timeline',dict(logged='09:00',dispatched='09:20',arrived='11:12',zone='Asia/Riyadh'),
  'service.calculate',dict(arrival_min=132,late_min=12,restart_min=300,on_time=5,eligible=6,active='R3',proposed='R4',R4_drill='pending'),'manager.review'),
 'change':('contract.index',dict(clause=10,base=100,review=106,share=0.4,unit_SAR=4000),
  'index.model',dict(rate_change_pct=2.4,future_amount_SAR=96,before_caps=True,apply_to_PO12=False),'delegate.amend'),
 'exit':('contract.notice',dict(receipt_by='30 Sep',term_end='31 Dec',extension_exercised=False),
  'handover.draft',dict(dispute_SAR=4000,active='R3',R4_drill='pending',issue_notice=False,close=False),'owner.decide')
}
assert tuple(TRACE)==tuple(SCENES)
def preview(key):
    lookup,record,tool,result,required=TRACE[key]
    return {'read':lookup,'input':record,'check':tool,'result':result,'human_gate':required}
assert sum(TRACE['receive'][3][k] for k in ('accepted','pending','finally_rejected'))==TRACE['receive'][1]['performed']
assert TRACE['order'][3]['committed']==TRACE['pay'][3]['review']+TRACE['exit'][3]['dispute_SAR']
