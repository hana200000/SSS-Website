"""Author the checked DOCX assets. Offline authoring only, python-docx 1.2.0 and lxml.
Run from a clean checkout with python make_decision_files.py. Production serves the verified bytes.
"""
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo
from hashlib import sha256
from datetime import datetime, timezone
import json, re, sys
from lxml import etree as ET
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH as Align, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT, WD_ROW_HEIGHT_RULE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor
from docx.enum.style import WD_STYLE_TYPE
from decision_records import RECORDS, BEGIN
from operating_data import STEPS

BASE = Path(__file__).resolve().parent
OUTPUT = BASE/'record-files'
NAVY = '0B3046'
TEAL = '006661'
INK = '163646'
MUTED = '425D69'
BORDER = 'D9D9D9'
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
REL = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
ZY = (2026, 12, 29, 0, 0, 0)

def add(parent, name, **attrs):
    el = OxmlElement('w:'+name)
    for key, val in attrs.items():
        el.set(qn('w:'+key), str(val))
    parent.append(el)
    return el

def xml(node):
    return ET.tostring(node,encoding='UTF-8',xml_declaration=True,standalone=True)

def make_zip(parts):
    stream = BytesIO()
    with ZipFile(stream,'w') as z:
        for n, v in sorted(parts.items()):
            meta=ZipInfo(n,ZY)
            meta.create_system=3
            meta.external_attr=0o644<<16
            z.writestr(meta,v,compress_type=ZIP_DEFLATED,compresslevel=9)
    return stream.getvalue()

def clean(elem):
    for old in list(elem):
        elem.remove(old)

def apply_font(node, font, size, color, bold=False, ar=False):
    pr = node.get_or_add_rPr()
    clean(pr)
    add(pr,'rFonts',ascii=font,hAnsi=font,cs=font,eastAsia=font)
    add(pr,'b',val=int(bold))
    add(pr,'bCs',val=int(bold))
    add(pr,'color',val=color)
    add(pr,'sz',val=round(size*2))
    add(pr,'szCs',val=round(size*2))
    add(pr,'rtl',val=int(ar))
    add(pr,'lang',val='en-GB',bidi='ar-SA')
    return node

def add_field(p,code):
    fld=add(p._p,'fldSimple',instr=code)
    er=add(fld,'r')
    add(er,'t').text='1'

# A field list and assistive software may announce a control outside its table.
# Qualify just the repeated titles. Keep the tags and visible column labels stable.
FIELD_TITLES={
    ('R10','id1x1','ar'):'مسؤول سجل العقد',
    ('R10','id1x1','en'):'Contract record owner',
    ('R17','id1x1','ar'):'مسؤول سجل الإقفال',
    ('WS22','lesson1','ar'):'صاحب قرار اعتماد التوصية',
    ('I3','sign1x2','en'):'Signature date and time',
}

class Form:
    def __init__(self,lang,label,ident,foot=None):
        self.ar=lang=='ar'
        self.lang=lang
        self.id=ident
        self.fields={}
        self.ph={}
        self.font=self.t('Calibri','Tahoma')
        self.doc=Document()
        sec=self.doc.sections[0]
        sec.page_width=Mm(210)
        sec.page_height=Mm(297)
        sec.left_margin=sec.right_margin=Mm(17.5)
        sec.top_margin=Mm(23)
        sec.bottom_margin=Mm(19)
        sec.header_distance=Mm(9)
        sec.footer_distance=Mm(8)
        for n,sz,bold,col in [('Title',22,True,'000000'),('Heading 1',16,True,'000000'),('Heading 2',13,True,'000000'),('Heading 3',11,True,'000000'),('Normal',11,False,INK)]:
            style=self.doc.styles[n]._element
            apply_font(style,self.font,sz,col,bold,self.ar)
            pp=style.get_or_add_pPr()
            clean(pp)
            if n!='Normal':add(pp,'keepNext')
            if self.ar:add(pp,'bidi')
            add(pp,'spacing',before=0,after=0,line=245,lineRule='auto')
            add(pp,'jc',val='left')
            if n.startswith('Heading'):add(pp,'outlineLvl',val=int(n[-1])-1)
        spacer=self.doc.styles.add_style('Entry hint',WD_STYLE_TYPE.CHARACTER)
        self.ph_style=spacer.style_id
        apply_font(spacer._element,self.font,10,MUTED,False,self.ar)
        p=sec.header.paragraphs[0]
        p.style='Normal'
        self.pformat(p,0,0,False,ar=False)
        tabs=p.paragraph_format.tab_stops
        tabs.clear_all()
        tabs.add_tab_stop(Mm(174),WD_TAB_ALIGNMENT.RIGHT)
        def logo():p.add_run().add_picture(str(OUTPUT/'sphere.png'),width=Mm(33))
        if self.ar:
            self.run(p,label,10,'000000',True)
            p.add_run('\t')
            logo()
        else:
            logo()
            p.add_run('\t')
            self.run(p,label,10,'000000',True)
        tail=sec.footer.paragraphs[0]
        tail.style='Normal'
        self.pformat(tail,0,0,False,ar=False)
        tabs=tail.paragraph_format.tab_stops
        tabs.clear_all()
        tabs.add_tab_stop(Mm(174),WD_TAB_ALIGNMENT.RIGHT)
        self.run(tail,'ss-sphere.com'+(foot if foot is not None else self.t('/templates','/ar/templates')),9,TEAL,True,False)
        tail.add_run('\t')
        self.run(tail,ident.upper()+'     /     ',9,MUTED,False,False)
        add_field(tail,'PAGE')
        self.run(tail,'  /  ',9,MUTED,False,False)
        add_field(tail,'NUMPAGES')
        props=self.doc.core_properties
        props.author='Strategic Sourcing Sphere'
        props.last_modified_by='Strategic Sourcing Sphere'
        props.comments=''
        props.language=lang
        props.subject=label
        props.created=props.modified=datetime(2026,12,29,0,0,0,tzinfo=timezone.utc)
        props.keywords='SS Sphere'
        settings=self.doc.settings.element
        for node in list(settings):
            if node.tag in (qn('w:trackRevisions'),qn('w:updateFields'),qn('w:attachedTemplate')):settings.remove(node)
        self.glob=ET.Element(qn('w:glossaryDocument'),nsmap={'w':W})
        self.parts=add(self.glob,'docParts')

    def t(self,en,ar):return ar if self.ar else en
    def pformat(self,p,before=0,after=0,bond=False,center=False,ar=None,line=1.03):
        rtl=self.ar if ar is None else ar
        pr=p._p.get_or_add_pPr()
        if bond:add(pr,'keepNext')
        add(pr,'keepLines')
        add(pr,'widowControl',val=0)
        add(pr,'bidi',val=int(rtl))
        add(pr,'spacing',before=round(before*20),after=round(after*20),line=round(line*240),lineRule='auto')
        add(pr,'jc',val='center' if center else 'left')
        return p

    def run(self,p,txt,sz=11,col=INK,b=False,ar=None):
        ar=self.ar if ar is None else ar
        if ar and re.search(r'[A-Za-z0-9]',txt):
            # Keep Latin identifiers and dotted clause numbers in their own runs.
            chunks=re.split(r'([a-zA-Z][a-zA-Z0-9-]*|[0-9]+(?:[.,][0-9]+)*)',txt)
            for i,frag in enumerate(chunks):
                if frag:
                    run=apply_font(p.add_run(frag)._r,self.font,sz,col,b,i%2==0)
                    if i%2:
                        node=run.rPr.find(qn('w:rtl'))
                        if node is not None:run.rPr.remove(node)
        else:apply_font(p.add_run(txt)._r,self.font,sz,col,b,ar)
        return p

    def para(self,txt='',sz=11,col=INK,b=False,before=0,after=0,bond=False,style=None,center=False):
        p=self.doc.add_paragraph(style=style)
        self.pformat(p,before,after,bond,center,line=1.05)
        if txt:self.run(p,txt,sz,col,b)
        return p
    def title(self,txt):
        self.doc.core_properties.title=txt
        return self.para(txt,21.5,'000000',True,after=5,bond=True,style='Title')
    def head(self,txt,level=2,before=10):
        return self.para(txt,{1:17,2:13.5,3:11.5}[level],'000000',True,before=before,after=4,bond=True,style='Heading '+str(level))
    def field(self,p,key,title,hint=None,opts=None):
        assert key not in self.fields
        title=FIELD_TITLES.get((self.id,key,self.lang),title)[:60]
        if not title.strip() or title in self.fields.values():
            raise ValueError(f'Control needs a distinct title in {self.id} ({self.lang}) at {key}')
        number=12000+len(self.fields)
        self.fields[key]=title
        hint=hint or '\u00a0'*8
        if hint not in self.ph:
            code='SpherePrompt'+str(len(self.ph)+1)
            self.ph[hint]=code
            part=add(self.parts,'docPart')
            props=add(part,'docPartPr')
            add(props,'name',val=code)
            add(add(props,'category'),'name',val='General')
            cat=props.find(qn('w:category'))
            add(cat,'gallery',val='default')
            add(add(props,'types'),'type',val='placeholder')
            add(add(props,'behaviors'),'behavior',val='content')
            body=add(part,'docPartBody')
            g=add(body,'p')
            if self.ar:add(add(g,'pPr'),'bidi')
            er=add(g,'r')
            add(add(er,'rPr'),'rStyle',val=self.ph_style)
            add(er,'t').text=hint
        sd=add(p._p,'sdt')
        prop=add(sd,'sdtPr')
        add(prop,'alias',val=title)
        add(prop,'tag',val=self.id+'.'+key)
        add(prop,'id',val=number)
        add(add(prop,'placeholder'),'docPart',val=self.ph[hint])
        add(prop,'showingPlcHdr')
        if opts:
            menu=add(prop,'dropDownList')
            for n,txt in enumerate(opts):
                add(menu,'listItem',displayText=txt,value=n+1)
        else:add(prop,'text',multiLine='1')
        box=add(sd,'sdtContent')
        value=add(box,'r')
        add(add(value,'rPr'),'rStyle',val=self.ph_style)
        add(value,'t').text=hint
        return p

    def table(self,widths,head,body,tag='rows',min_mm=10,pad=85,sz=10.5,centers=(),emphasis=False):
        assert abs(sum(widths)-175)<.01 and len(head)==len(widths)
        table=self.doc.add_table(rows=0,cols=len(widths))
        table.alignment=WD_TABLE_ALIGNMENT.CENTER
        table.autofit=False
        tp=table._tbl.tblPr
        if self.ar:
            toggle=OxmlElement('w:bidiVisual')
            tp.insert(1,toggle)
        w=tp.find(qn('w:tblW'))
        w.set(qn('w:w'),str(round(Mm(175).twips)))
        w.set(qn('w:type'),'dxa')
        borders=add(tp,'tblBorders')
        for edge in ['top','left','bottom','right','insideH','insideV']:
            add(borders,edge,val='single',sz='6',color=BORDER)
        mar=add(tp,'tblCellMar')
        for side,num in [('top',pad),('left',116),('bottom',pad),('right',116)]:
            add(mar,side,w=num,type='dxa')
        add(tp,'tblCaption',val=' / '.join(head)[:140])
        for c,mm in enumerate(widths):table.columns[c].width=Mm(mm)
        for r,data in enumerate([head]+body):
            assert len(data)==len(widths)
            row=table.add_row()
            trp=row._tr.get_or_add_trPr()
            add(trp,'cantSplit')
            if r==0:add(trp,'tblHeader')
            row.height_rule=WD_ROW_HEIGHT_RULE.AT_LEAST
            row.height=Mm(min_mm if r else 8)
            for c,(cell,item) in enumerate(zip(row.cells,data)):
                cell.width=Mm(widths[c])
                pr=cell._tc.get_or_add_tcPr()
                add(pr,'shd',val='clear',fill=NAVY if not r else 'F0F6F8' if r%2==0 else 'FFFFFF')
                cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
                p=cell.paragraphs[0]
                self.pformat(p,bond=r==0,center=c in centers,line=1.04)
                if callable(item):item(p,r,c)
                elif item is None:
                    hint=None
                    if tag=='id':hint=self.t(['Reference','Name or role','Revision','DD MMM YYYY'],['رقم المرجع','الاسم أو الدور','رقم النسخة','يوم شهر سنة'])[c]
                    if tag=='next':hint=self.t(['','Reason and action','Assigned to · due'],['','السبب والإجراء','المكلّف والموعد'])[c]
                    self.field(p,tag+str(r)+'x'+str(c),head[c]+' '+str(r),hint)
                else:self.run(p,item,sz if r else 10.5,'FFFFFF' if r==0 else INK,r==0 or c==0 and emphasis)
        return table

    def save(self,path):
        stream=BytesIO()
        self.doc.save(stream)
        with ZipFile(BytesIO(stream.getvalue())) as z:parts={k:z.read(k) for k in z.namelist()}
        relfile='word/_rels/document.xml.rels'
        rels=ET.fromstring(parts[relfile])
        types=ET.fromstring(parts['[Content_Types].xml'])
        for a in list(rels):
            if a.get('Type','').endswith('/customXml'):rels.remove(a)
        for name in list(parts):
            if name.startswith('customXml/') or name=='docProps/thumbnail.jpeg':del parts[name]
        rp=ET.fromstring(parts['_rels/.rels'])
        for r in list(rp):
            if r.get('Type','').endswith('thumbnail'):rp.remove(r)
        parts['_rels/.rels']=xml(rp)
        for a in list(types):
            if a.get('PartName','').startswith('/customXml/'):types.remove(a)
        if self.ph:
            ET.SubElement(rels,'{'+ET.QName(rels).namespace+'}Relationship',Id='rIdSphereGlossary',Type=REL+'/glossaryDocument',Target='glossary/document.xml')
            parts['word/glossary/document.xml']=xml(self.glob)
            ET.SubElement(types,'{'+ET.QName(types).namespace+'}Override',PartName='/word/glossary/document.xml',ContentType='application/vnd.openxmlformats-officedocument.wordprocessingml.document.glossary+xml')
        parts[relfile]=xml(rels)
        parts['[Content_Types].xml']=xml(types)
        path.write_bytes(make_zip(parts))
        return len(self.fields)

def create(record, lang):
    ar=lang=='ar'
    key=record['key']
    num=list(RECORDS).index(key)+1
    code=f'R{num:02}' if num<=17 else f'S{num-17:02}'
    clause=record['clause']
    label=('سجلّ مرحلة' if ar else 'Stage record') if num<=17 else ('نموذج مساند' if ar else 'Supporting form')
    form=Form(lang,label+'    '+code+'      /      '+('بند السياسة' if ar else 'Policy clause')+'  '+clause,code)
    t=form.t
    form.title(record['title'][ar])
    form.para(record['principle'][ar],11.5,INK,after=6)
    def prompt(p,r,c):
        title=record['fields'][r-1][0][ar]
        q=record['fields'][r-1][1][ar]
        form.run(p,title,10.5,TEAL,True)
        form.run(p,'\n'+q,10.5,INK)
    def answer(p,r,c):
        title=record['fields'][r-1][0][ar]
        form.field(p,'note'+str(r),title)
    form.table([63,42,33,37],[t('Requirement or contract','الطلب أو العقد'),t('Owner','المسؤول'),t('Version','الإصدار'),t('Review date','تاريخ المراجعة')],[[None]*4],tag='id',pad=60,min_mm=9)
    form.head(t('Evidence for the decision','أدلة القرار'),2,8)
    form.table([89,86],[t('What to check','ما يلزم فحصه'),t('Finding and source','النتيجة والمصدر')],[[prompt,answer] for item in record['fields']],pad=72)
    form.head(record['label'][ar],2,8)
    form.table([43,43,43,46],[a[ar] for a in record['columns']],[[None]*4 for _ in record['ledger']],tag='line',min_mm=10,pad=65)
    form.head(t('Decision and follow up','القرار والمتابعة'),2,8)
    def result(p,r,c):
        form.field(p,'status',t('Review outcome','نتيجة المراجعة'),t('Select status','اختر الحالة'),
                   [t('Open','مفتوح'),t('Return for correction','إعادة للتصحيح'),t('Hold and escalate','تعليق وتصعيد'),t('Ready for handover','جاهز للتسليم')])
    form.table([39,81,55],[t('Status','الحالة'),t('Reason and next action','السبب والإجراء التالي'),t('Owner and due date','المسؤول والموعد')],[[result,None,None]],tag='next',pad=60,min_mm=11)
    p=form.para(before=6)
    form.run(p,t('Reviewer  ','المراجع  '),10.5,TEAL,True)
    form.field(p,'reviewer',t('Independent reviewer','المراجع المستقل'),t('Role or reference','الدور أو المرجع'))
    form.run(p,t('       Decision record  ','       سجل القرار  '),10.5,TEAL,True)
    form.field(p,'act',t('Decision reference and date','مرجع القرار وتاريخه'),t('Reference and date','المرجع والتاريخ'))
    form.para(t('Keep sensitive details in the authorised system. A completed form does not authorise expenditure.',
                'احفظ التفاصيل الحساسة في النظام المعتمد. تعبئة النموذج لا تمنح صلاحية الصرف.'),9.5,MUTED,before=5)
    return form.save(OUTPUT/f'{key}-{lang}.docx')

if __name__=='__main__':
    for k,v in RECORDS.items():
        if len(sys.argv)==1 or k in sys.argv[1:]:
            for lng in ('en','ar'):
                print(k,lng,create(v,lng))
    if len(sys.argv)==1 or 'policy' in sys.argv[1:]:
        from policy_document import build_policy
        for lng in ('en','ar'):print('policy',lng,build_policy(Form,lng,OUTPUT))
