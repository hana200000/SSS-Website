"""One source for the film, seek points, walkthrough, transcript and guide."""
from pathlib import Path
from decision_records import BEGIN
from operating_data import STEPS
from html import escape
import re

FIELDS='label headline sub tool ask read run gate file challenge reply'.split()
def parse():
    scripts=(Path(__file__).resolve().parent/'agent-scenes.txt').read_text('utf-8').strip().split('@')
    assert not scripts[0]
    result={}
    frame=240
    for n,block in enumerate(scripts[1:]):
        ls=[x.strip() for x in block.strip().splitlines() if x.strip()]
        key=ls.pop(0)
        assert key==BEGIN[n] and key==STEPS[n]['key'],key
        pairs=[tuple(x.split(' | ')) for x in ls]
        assert len(pairs)==len(FIELDS),(key,len(pairs))
        assert all(len(x)==2 and re.search('[a-zA-Z]',x[0]) and re.search('[ء-ي]',x[1]) for x in pairs),key
        end=frame+(240 if key=='evaluate' else 180)
        result[key]=dict(zip(FIELDS,pairs),key=key,i=n+1,title=STEPS[n]['title'],start=frame,end=end)
        frame=end
    assert tuple(result)==tuple(BEGIN) and frame==3360
    return result
SCENES=parse()
VISUALS={}
for line in Path(__file__).with_name('agent-visuals.txt').read_text('utf-8').splitlines():
    if not line.strip():continue
    key,en,ar=line.split(' | ')
    assert key not in VISUALS and en and ar
    VISUALS[key]=(en,ar)
assert tuple(VISUALS)==('opening',*BEGIN,'takeaway')
INTRO=('One instruction. Seventeen decisions.','توجيه واحد وسبعة عشر قرارًا')
PROMPT=('Keep all three sites running. Show me where I need to decide.','أبقِ المواقع الثلاثة قيد التشغيل. اعرض عليّ ما يتطلّب قراري.')
CLOSE=('I set the direction. The agent brings the evidence.','أحدّد المسار ويقدّم الوكيل الدليل.')
PROMISE=('People make the commitments.','أصحاب الصلاحية يعتمدون الالتزامات.')
SIGNATURE=('Abdulmajeed Al Sheraim','عبدالمجيد آل شريم')
TITLE=('AI in procurement · One instruction, 17 decisions','الذكاء الاصطناعي في المشتريات · توجيه واحد و17 قرارًا')
DESC=('A procurement leader asks an AI agent to keep three sites running. Follow a fictional pump maintenance case through 17 steps, with evidence, calculations and approvals.',
'يطلب قائد مشتريات من وكيل ذكاء اصطناعي الحفاظ على تشغيل ثلاثة مواقع. تابع حالة افتراضية لصيانة المضخات عبر 17 خطوة تشمل الأدلة والحسابات والاعتمادات.')
ROLE=('Direction from the procurement lead','توجيه قائد المشتريات')
SCORE=('Original instrumental music with strings, mechanical clicks and the sound of a closing lock. No dialogue.','موسيقى آلية بآلات وترية ونقرات ميكانيكية وصوت إغلاق قفل. دون حوار.')
DURATION=144
def timing(frame):
    return f'{frame//1500}:{frame//25%60:02d}'
def vtime(frame):
    return f'00:{frame//1500:02d}:{frame//25%60:02d}.{frame%25*40:03d}'
def short(data,ar):
    return {k:v[ar] if isinstance(v,tuple) else v for k,v in data.items()}
def chapters(ar):
    return [('opening',0,240,INTRO[ar])]+[(k,d['start'],d['end'],d['title'][ar]) for k,d in SCENES.items()]+[('takeaway',3360,3600,CLOSE[ar])]
def captions(ar):
    musical=('♪ Instrumental music','♪ موسيقى آلية')[ar]
    cues=[(0,60,musical),(60,120,INTRO[ar]),(120,240,PROMPT[ar])]
    for c in SCENES.values():
        start=c['start'];end=c['end']
        mid=start+(end-start)//2
        if c['key']=='evaluate':
            cues.extend([(start,start+90,('At two calls A costs SAR 2,400 less.','عند استدعاءين أ أوفر بـ2,400 ريال.')[ar]),(start+90,start+156,c['sub'][ar]),(start+156,end,('At six calls B costs SAR 2,400 less.','عند ستة استدعاءات ب أوفر بـ2,400 ريال.')[ar])])
        elif c['key']=='award':
            cues.extend([(start,start+63,c['headline'][ar]),(start+63,start+123,c['sub'][ar]),(start+123,end,('Legal confirms the original offer.','تؤكد الشؤون القانونية سريان العرض الأصلي.')[ar])])
        else:cues.extend([(start,mid,c['headline'][ar]),(mid,end,c['sub'][ar])])
    cues += [(3360,3433,CLOSE[ar]),(3433,3480,PROMISE[ar]),(3480,3550,SIGNATURE[ar]+' · ss-sphere.com'),(3550,3600,('♪ Music fades','♪ تتلاشى الموسيقى')[ar])]
    assert all(a==0 if i==0 else a==cues[i-1][1] for i,(a,b,s) in enumerate(cues)) and cues[-1][1]==3600
    return 'WEBVTT\n\n'+'\n\n'.join(f'{vtime(a)} --> {vtime(b)}\n{escape(s,quote=False)}' for a,b,s in cues)+'\n'
def transcript(ar):
    for k,n,m,title in chapters(ar):
        pieces=[VISUALS[k][ar]]
        if k=='opening':pieces.extend([SCORE[ar],PROMPT[ar]])
        if k=='takeaway':pieces.extend([PROMISE[ar],SIGNATURE[ar]])
        yield (k,n,m,title,' '.join(pieces))
def video_data(ar):
    return dict(ar=ar,intro=INTRO[ar],prompt=PROMPT[ar],close=CLOSE[ar],promise=PROMISE[ar],role=ROLE[ar],name=SIGNATURE[ar],title=TITLE[ar],chapters=[short(c,ar) for c in SCENES.values()])
if __name__=='__main__':
    for c in SCENES.values():
        print(c['key'],timing(c['start']),len(c['headline'][0]),len(c['headline'][1]),len(c['sub'][0]),len(c['sub'][1]))
    for ar in (False,True):print(captions(ar).count('-->'))
