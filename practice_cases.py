"""Scenario specification shared by the directory, guide, simulator and practice area."""
from pathlib import Path
import re
from decimal import Decimal
from decision_records import RECORDS,BEGIN
from practice_refs import REFS
ROOT=Path(__file__).resolve().parent
BUCKETS={
 'money':('money','Finance & prices','التكلفة والتمويل'),
 'tech':('spark','Technology & data','التقنية والبيانات'),
 'supply':('case','Supply & quality','الإمداد والجودة'),
 'people':('person','People & contracts','الأفراد والعقود')}
NAMES={
 'stock':('Stock cover','كفاية المخزون'),
 'options':('Delegation limits','حدود التفويض'),
 'currency':('Currency exposure','مخاطر العملة'),
 'export':('Technology exit','استعادة البيانات'),
 'recovery':('Backup supply','التوريد البديل'),
 'liquidity':('Supplier liquidity','سيولة المورّد'),
 'welfare':('Night staffing','المناوبات الليلية'),
 'permissions':('AI permissions','صلاحيات الوكيل'),
 'custody':('Tender notices','إيضاحات المنافسة'),
 'offers':('Bid sensitivity','حساسية العروض'),
 'award':('Conditional discount','الخصم المشروط'),
 'start':('SLA clock','بدء مهلة الخدمة'),
 'access':('Cybersecurity','الأمن السيبراني'),
 'release':('Duplicate order','تكرار أمر الشراء'),
 'shipment':('Shipment tracking','تتبّع الشحنة'),
 'defects':('Quality hold','عزل التشغيلة'),
 'invoice':('Invoice matching','مطابقة الفاتورة'),
 'fraud':('Beneficiary fraud','احتيال المستفيد'),
 'service':('Missing KPI data','نقص بيانات الأداء'),
 'index':('Price indexation','مراجعة السعر بالمؤشر'),
 'exit':('Exit deadline','مهلة الخروج')}
def scenarios():
    docs={}
    for block in (ROOT/'practice-cases.txt').read_text('utf8').strip().split('\n\n'):
        head,*rows=block.splitlines()
        assert head.startswith('@'),head
        key,step,form,group,sources=head[1:].split()
        assert key not in docs and key in NAMES and group in BUCKETS
        assert step in BEGIN and form in RECORDS and all(k in REFS for k in sources.split(','))
        data={'key':key,'title':NAMES[key],'step':step,'form':form,'group':group,'sources':sources.split(','),'index':len(docs)+1}
        for i,name in enumerate(('question','rule','brief','sample','math','owner','action')):
            pair=rows[i].split('|')
            assert len(pair)==2 and re.search('[\u0600-\u06ff]',pair[1]),(key,rows[i])
            data[name]=pair
        fields=[]
        for row in rows[7:-1]:
            en,ar,params=row.split('|');v=params.split()
            if len(v)==2:
                assert all(u in ['yes','no'] for u in v)
                field=dict(select=True,base=int(v[0]=='yes'),alt=int(v[1]=='yes'),lo=0,hi=1,digits=0)
            else:
                a,lo,hi,digits,b=v
                assert Decimal(lo)<=Decimal(a)<=Decimal(hi) and Decimal(lo)<=Decimal(b)<=Decimal(hi)
                assert int(digits) in (0,1,2,4)
                field=dict(select=False,base=a,alt=b,lo=lo,hi=hi,digits=int(digits))
            fields.append(dict(label=[en,ar],**field))
        assert fields and rows[-1][0]=='!' and rows[-1].count('|')==1
        docs[key]=dict(data,fields=fields,stress=rows[-1][1:].split('|'))
    assert list(docs)==list(NAMES)
    assert {v['step'] for v in docs.values()}==set(BEGIN)
    return docs
LABS=scenarios()
LINKS={key:tuple(c['key'] for c in LABS.values() if c['step']==key) for key in BEGIN}
