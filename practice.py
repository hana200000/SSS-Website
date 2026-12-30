"""Two bilingual procurement practice pages and shared section discovery."""
from html import escape as e
from pathlib import Path
import re
import continuum as cx
from continuum import JOURNEY,AGENT,TESTS,STEPS
from practice_cases import LABS,LINKS
from practice_refs import ref_urls
import practice_lab
KEYS=(TESTS,AGENT)
SHARES={}
TITLES={TESTS:('Procurement decision tests','اختبارات قرارات المشتريات'),AGENT:('AI agents in procurement','وكلاء الذكاء الاصطناعي في المشتريات')}
DESC={
 TESTS:('Try 21 procurement scenarios. Check bid sensitivity, supplier cash flow, currency risk, cybersecurity, data quality, service levels and contract changes.',
 'جرّب 21 حالة في المشتريات. اختبر حساسية العروض وسيولة المورّد ومخاطر العملة والأمن السيبراني وجودة البيانات ومستوى الخدمة وتعديلات العقود.'),
 AGENT:('See how an AI procurement agent could work from request to contract exit. Explore the evidence, integrations and human approvals behind all 17 steps.',
 'تابع كيف يمكن لوكيل ذكاء اصطناعي دعم المشتريات من الطلب إلى إقفال العقد. استكشف الأدلة وتكامل الأنظمة والاعتمادات البشرية في 17 خطوة.')}
SOURCES={TESTS:tuple(dict.fromkeys(i for x in LABS.values() for i in x['sources'])),AGENT:('ai','identity','agent','retry','data','record','nca','contract')}
ROOT=Path(__file__).resolve().parent
def info(lang,key):
 ar=lang=='ar'
 return dict(title=TITLES[key][ar],description=DESC[key][ar],sources=ref_urls(SOURCES[key],ar))
def install(stage):
 from methods import asset
 for key in KEYS:
  for lang in ('en','ar'):
   name=f'{key}-{lang}.jpg'
   p=ROOT/'cards'/name
   SHARES[lang,key]=asset(stage,name,p.read_bytes())
def index(rows,ar):
 prefix='/ar/' if ar else '/'
 for key in KEYS:
  rows.append([prefix+key+'/',('Procurement tools','أدوات المشتريات')[ar],TITLES[key][ar],TITLES[key][not ar]+' '+DESC[key][ar],'tool'])
 for slug,c in LABS.items():
  terms=[c['title'][not ar],c['question'][ar],c['rule'][ar],*(f['label'][ar] for f in c['fields'])]
  rows.append([prefix+TESTS+'/#'+slug,TITLES[TESTS][ar],c['title'][ar],' '.join(terms),'tool'])
 for s in STEPS:
  rows.append([prefix+AGENT+'/#'+s['key'],TITLES[AGENT][ar],s['title'][ar],s['title'][not ar]+' AI agent automation process procurement approval agentic الذكاء الاصطناعي وكيل المشتريات أتمتة','tool'])
def enrich(data,lang,key,site,route):
 ar=lang=='ar';graph=data['@graph'];page=graph[-1];url=site+route(lang,key)
 crumbs=[(site+route(lang),('Home','الرئيسية')[ar]),(site+route(lang,'toolkit'),('Procurement tools','أدوات المشتريات')[ar]),(url,TITLES[key][ar])]
 page.update({'@type':'WebPage','citation':ref_urls(SOURCES[key],ar),'breadcrumb':{'@id':url+'#crumbs'}})
 graph.append({'@type':'BreadcrumbList','@id':url+'#crumbs','itemListElement':[{'@type':'ListItem','position':i,'name':n,'item':u} for i,(u,n) in enumerate(crumbs,1)]})
 rows=[(d['key'],d['question'][ar]) for d in LABS.values()] if key==TESTS else [(s['key'],s['title'][ar]) for s in STEPS]
 page['mainEntity']={'@type':'ItemList','name':TITLES[key][ar],'numberOfItems':len(rows),'itemListElement':[{'@type':'ListItem','position':i,'url':url+'#'+slug,'name':n} for i,(slug,n) in enumerate(rows,1)]}
 if key==AGENT:
  import practice_agent
  practice_agent.enrich(page,graph,lang,site,url)
def page(lang,key,route,svg,person):
 if key==TESTS:return practice_lab.page(lang,route,svg,person)
 import practice_agent
 return practice_agent.page(lang,route,svg,person)
def integrate(text,lang,key,route,svg,assets):
 t=lambda a,b:b if lang=='ar' else a
 if key in ('dashboard','excellence','toolkit'):
  marker='<section id="sk-directory"' if key=='toolkit' else '<div id="ux"'
  assert marker in text,(key,lang)
  line=f'<div class="sx sx-stack"><div class="w-max">{cx.rownav(lang,key,route,svg)}</div></div>'
  text=text.replace(marker,line+marker,1)
  text=text.replace('</head>',assets['continuum.css']+'</head>',1)
  if key=='toolkit':
   # Preserve the analysis workbook download and the original principles and library links.
   def single(m):
    return re.sub('<a [^>]*href="'+re.escape(route(lang,'dashboard'))+'"[^>]*>.*?</a>','',m[0])
   text=re.sub('<div class="ux-launch">.*?</div>',single,text,flags=re.S,count=1)
 if key=='ai':
  head='<div class="ai-skip sp-actions">'
  if head in text:
   text=text.replace(head,head+f'<a href="{route(lang,AGENT)}">{t("Follow a procurement agent","تتبّع عمل وكيل المشتريات")}{svg("arrow",16)}</a>',1)
 if key in KEYS:
  name='practice_tests' if key==TESTS else 'practice_agent'
  if key==AGENT:
   from practice_agent import media
   hint=f'<link rel="preload" as="image" type="image/webp" fetchpriority="high" href="{media(lang,"webp")}">'
   text=text.replace('</head>',hint+'</head>',1)
  text=text.replace('</head>',assets['continuum.css']+assets['practice.css']+assets[name+'.css']+'</head>',1)
  text=text.replace('</body>',assets[name+'.js']+'</body>',1)
 return text

def gate_home(lang,route,svg):
    """A mobilisation decision in the same case as the film. Works without animation or scripting."""
    from continuum import ASSETS
    ar=lang=='ar';t=lambda a,b:b if ar else a
    hold=t('Site C · Entry on hold','الموقع ج · الدخول معلّق')
    clear=t('Site C · Escort confirmed','الموقع ج · تأكّدت المرافقة')
    return f'''<section id="gate" class="w-max gx" aria-labelledby="gx-title">
      <div class="gx-lead"><p class="gx-kicker">{svg('clock',18)}{t("Mobilisation · Step 11 of 17","بدء الخدمة · المرحلة 11 من 17")}</p>
      <h2 id="gx-title">{t("Can the crew get in at night?","هل يستطيع الفريق الدخول ليلًا؟")}</h2>
      <p class="gx-story">{t("A supplier promises 24-hour pump repairs. During a trial at site C, the gate escort doesn’t answer. Keep the service on hold and test the backup.",
      "يتعهّد المورد بصيانة المضخات على مدار الساعة. في تجربة ليلية بالموقع ج، لم يردّ مرافق البوابة. علّق بدء الخدمة واختبر البديل.")}</p>
      <details id="gx-check"><summary>{svg('fork',19)}<span>{t("Test the backup escort","اختبر المرافق البديل")}</span><span>{t("Reset the test","أعد الاختبار")}</span></summary>
      <div class="gx-result"><p><strong>{t("The second escort answers.","ردّ المرافق البديل.")}</strong> {t("The team enters under supervision. Log the time and the witness. The contract manager can now review site C for release.",
      "دخل الفريق برفقة المسؤول. سجّل الوقت واسم الشاهد ليتمكّن مدير العقد من مراجعة جاهزية الموقع ج.")}</p>
      <a href="{route(lang,JOURNEY)}#mobilise">{t("Open the mobilisation checklist","افتح قائمة التحقق لبدء الخدمة")}{svg('arrow',16)}</a></div></details>
      <div class="gx-links"><a href="{route(lang,AGENT)}#watch">{svg('play',16)}{t("Watch the AI film","شاهد فيلم وكيل المشتريات")} <bdi dir="ltr">2:24</bdi></a><a href="{route(lang,AGENT)}#guide">{t("Direct the agent","وجّه الوكيل")}{svg("arrow",16)}</a></div></div>
      <div class="gx-scene" aria-hidden="true" data-sequence="{ASSETS["gate-turn.webp"]}" data-end="{ASSETS['gate-after.webp']}">
       <div class="gx-orbit"><i></i><i></i><i></i></div>
       <img width="920" height="634" decoding="async" loading="lazy" src="{ASSETS['gate-before.webp']}" alt="">
       <canvas width="552" height="380" hidden></canvas>
       <span class="gx-state"><b></b><span>{hold}</span><span>{clear}</span></span>
      </div>
     </section>'''
