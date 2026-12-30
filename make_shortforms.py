"""Offline Word authoring. The web build serves audited, pre-generated files."""
from make_decision_files import Form,TEAL,MUTED,INK,NAVY,BASE,qn,add,Mm
from desk_notes import STAGE,pack,PACKS,RECORDS
from legacy_inputs import keys,workshop,worksheet
from hashlib import sha256
import sys,json
out=BASE/'desk-files'
def status(f):
    t=f.t
    def result(p,r,c):
        f.field(p,'action',t('Decision','القرار'),t('Choose','اختر'),[t('Request evidence','استكمال الأدلة'),t('Escalate','تصعيد'),t('Revise','تعديل'),t('Send for review','إحالة للمراجعة')])
    f.table([47,79,49],[t('Next step','الخطوة التالية'),t('Reason and evidence','السبب والدليل'),t('Owner and due date','المسؤول والموعد')],[[result,None,None]],tag='action',min_mm=13,pad=53)
def referral(f,k,form=None):
    t,ar=f.t,f.ar
    key='policy' if k=='policy' else form['stage']
    p=f.para(before=7)
    f.run(p,t('Continue with   ','تابع باستخدام   '),10.5,TEAL,True)
    if key=='policy':name=t('Procurement and contracting policy','سياسة المشتريات والتعاقد')
    else:name=RECORDS[key]['code']+'    /    '+RECORDS[key]['title'][ar]
    f.run(p,name,10.5,INK,True)
def exercise(key,lang,kind='playbooks'):
    ar=lang=='ar'
    x=pack(key,ar)
    title,lead,paragraph,values=workshop(key,lang)
    code=f'WS{x["i"]:02d}'
    f=Form(lang,('ورشة قرار' if ar else 'Decision workshop')+'    '+code+'    /    '+STAGE[x['stage']]['title'][ar],code,'/ar/playbooks' if ar else '/playbooks')
    t=f.t
    f.title(title)
    f.para(lead,11.5,INK,after=7)
    f.table([62,42,33,38],[t('Package or reference','الحزمة أو المرجع'),t('Prepared by','إعداد'),t('Version','الإصدار'),t('Review date','تاريخ المراجعة')],[[None]*4],tag='id',pad=50,min_mm=10)
    f.head(t('Prepare the decision','إعداد القرار'),before=7)
    def prompts(p,r,c):
        f.run(p,values[r-1][0],10.5,TEAL,True)
        f.run(p,'\n'+x['prompts'][r-1],10.5,INK)
    def evidence(p,r,c):
        f.field(p,'answer'+str(r),values[r-1][0])
    f.table([91,84],[t('Check','الفحص'),t('Finding and reference','النتيجة والمرجع')],[[prompts,evidence] for row in values],pad=63,min_mm=17)
    f.head(x['gate'],3,7)
    status(f)
    f.para(t('For internal review. Remove the teaching example before sharing this record.','للمراجعة الداخلية. احذف المثال التعليمي قبل مشاركة هذا السجل.'),10,MUTED,before=6)
    start=f.para(t('Worked example','مثال تطبيقي'),18,'000000',True,after=5,bond=True,style='Heading 1')
    start.paragraph_format.page_break_before=True
    f.para(paragraph,11,INK,after=8)
    f.table([52,123],[t('Field','البند'),t('Example entry','تطبيق توضيحي')],values,tag='case',sz=11,pad=95,min_mm=15,emphasis=True)
    f.head(t('What changes the answer?','ما الذي يغيّر النتيجة؟'),2,11)
    f.para(x['question'],12,TEAL,True,after=6)
    f.para(x['answer'],11.5,INK,after=3)
    referral(f,key,x)
    f.head(t('Your recommendation','توصيتك'),3,10)
    def decision(p,r,c):
        f.field(p,'lesson'+str(c),labels[c])
    labels=[t('What to verify next','ما يلزم التحقّق منه'),t('Who can decide','صاحب القرار'),t('Review date','تاريخ المراجعة')]
    f.table([86,50,39],labels,[[decision]*3],min_mm=15)
    f.para(t('Illustrative assumptions only. Apply the rules, approval limits and current forms that govern your purchase.','الافتراضات للتوضيح. طبّق القواعد وحدود الصلاحية والنماذج السارية على عملية الشراء.'),10,MUTED,before=6)
    p=out/kind/f'{key}-{lang}.docx';p.parent.mkdir(parents=True,exist_ok=True)
    assert f.save(p)==16
    return p
if __name__=='__main__':
    if 'workshops' in sys.argv:
        assert set(keys('playbooks'))==set(PACKS)
        for lang in ('en','ar'):
            for k in PACKS:exercise(k,lang)
        print('Updated decision workshops',len(PACKS)*2)

def one_page(key,lang,example):
    from desk_notes import quick
    ar=lang=='ar'
    x=quick(key,ar)
    title,lead,headings,values=worksheet(key,lang)
    code=f'Q{x["i"]:02d}'
    heading=('مثال افتراضي' if ar else 'Worked example') if example else ('ورقة عمل' if ar else 'Working copy')
    f=Form(lang,heading+'    '+code+'    /    '+STAGE[x['stage']]['title'][ar],code,'/ar/workbooks' if ar else '/workbooks')
    t=f.t
    f.title(title)
    f.para(lead,11.5,after=7)
    if example:
        f.para(t('Fictional exercise     /     Review the evidence and the decision below.','حالة افتراضية     /     راجع الأدلة وأساس القرار أدناه.'),10.5,TEAL,True,after=6)
    else:
        f.table([59,40,37,39],[t('Reference','المرجع'),t('Owner','المسؤول'),t('Version','الإصدار'),t('Review date','تاريخ المراجعة')],[[None]*4],tag='id',pad=52,min_mm=9)
        f.para(sz=5,after=6)
    heads=headings[:]
    if not example and key!='raci':
        heads[2]=t('Your entry and source','بياناتك والمصدر')
    def entry(p,r,c):
        f.field(p,f'entry{r}x{c}',values[r-1][0]+' · '+heads[c])
    if key=='raci':
        widths=[39,34,36,33,33]
        rows=[(v if example else [v[0],entry,entry,entry,entry]) for v in values]
    else:
        widths=[33,65,77]
        rows=[(v if example else [v[0],v[1],entry]) for v in values]
    f.table(widths,heads,rows,pad=77,sz=10.5,min_mm=15,emphasis=True)
    f.head(x['gate'],3,9)
    if example:
        f.para(x['answer'],11.5,INK,after=4)
        referral(f,key,x)
        f.para(t('Adapt the blank copy to your procedure and authority limits. All amounts and dates belong to this exercise only.',
                 'كيّف النسخة الفارغة مع إجراءاتك وصلاحياتك. تخص المبالغ والتواريخ هذه الحالة وحدها.'),10,MUTED,before=7)
    else:
        status(f)
        referral(f,key,x)
        f.para(t('Internal working copy. Confirm the approval path before issuing any instruction or making a commitment.',
                 'ورقة عمل داخلية. تحقّق من مسار الاعتماد قبل توجيه أي تعليمات أو إنشاء أي التزام.'),10,MUTED,before=6)
    p=out/'workbooks'/f'{key}-{lang}-{"example" if example else "blank"}.docx';p.parent.mkdir(parents=True,exist_ok=True)
    assert f.save(p)==(0 if example else (39 if key=='raci' else 15))
    return p
if __name__=='__main__' and 'quick' in sys.argv:
    from desk_notes import QUICK
    assert set(QUICK)==set(keys('workbooks'))
    for lang in ('en','ar'):
        for k in QUICK:
            one_page(k,lang,False)
            one_page(k,lang,True)
    print('Updated one-page worksheets',len(QUICK)*4)
