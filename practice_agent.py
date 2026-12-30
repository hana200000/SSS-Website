"""Bilingual, human-directed demonstration. All records use fixed fictional case data."""
from html import escape as e
import json
import re
import continuum as cx
import agent_story as story
from agent_trace import DECISIONS,TRACE,preview
from decision_records import RECORDS
from practice_cases import NAMES,LINKS
from practice_refs import citations

# Date of the first public release of both cuts. Keep this stable on later builds.
FIRST_RELEASE='2026-12-30'
REFERENCES=('ai','identity','agent','retry','data','record','nca','contract')
def media(lang,kind):
    return cx.ASSETS[f'one-instruction-{lang}.{kind}']
def enrich(page,graph,lang,site,url):
    ar=lang=='ar'
    video={'@type':'VideoObject','@id':url+'#film','inLanguage':lang,'isFamilyFriendly':True,'isAccessibleForFree':True,
           'name':story.TITLE[ar],'description':story.DESC[ar],'contentUrl':site+media(lang,'mp4'),'encodingFormat':'video/mp4',
           'thumbnailUrl':[site+media(lang,'webp'),site+media(lang,'jpg')],'duration':'PT2M24S','mainEntityOfPage':{'@id':page.get('@id',url)},
           'creator':{'@type':'Person','name':story.SIGNATURE[ar],'url':site+('/ar/' if ar else '/')+'about/'},
           'transcript':' '.join(a+' '+b for k,start,end,a,b in story.transcript(ar)),
           'hasPart':[{'@type':'Clip','name':title,'startOffset':n/25,'endOffset':m/25,'url':url+f'?t={n/25:g}'} for key,n,m,title in story.chapters(ar)]}
    video['uploadDate']=FIRST_RELEASE
    page['video']={'@id':video['@id']}
    graph.append(video)

def labelled(c,ar):
    return {k:v[ar] if isinstance(v,tuple) else v for k,v in c.items()}
def chapter_label(n,offset,title):
    return f'{story.timing(offset)}  ·  {n:02}  {title}' if n in range(1,18) else story.timing(offset)+'  ·  '+title
def caption_time(frame):
    return f'<bdi dir="ltr">{story.timing(frame)}</bdi>'
def movie(lang,svg):
    ar=lang=='ar';t=lambda a,b:b if ar else a
    source=lambda k:media(lang,k)
    f=f'one-instruction-{lang}.mp4'
    labels={k:v['label'][ar] for k,v in story.SCENES.items()}
    labels.update(opening=t('Opening','البداية'),takeaway=t('Closing','الخلاصة'))
    items=''.join(f'<option value="{n/25:g}" data-end="{m/25:g}" data-key="{k}">{e(chapter_label(i,n,labels[k]))}</option>' for i,(k,n,m,title) in enumerate(story.chapters(ar)))
    return f'''<figure id="watch" aria-labelledby="ag-name">
   <div class="ag-screen">
    <video controls preload="none" playsinline width="1280" height="720" aria-label="{e(story.TITLE[ar])}" aria-describedby="ag-filmnote" poster="{source('webp')}">
      <source src="{source('mp4')}" type="video/mp4">
      <source src="{source('webm')}" type="video/webm">
      <track label="{t('English','العربية')}" kind="captions" srclang="{lang}" src="{source('vtt')}">
      <a href="{source('mp4')}">{t('Open the film','افتح الفيلم')}</a>
    </video>
    <button type="button" class="pt-js" id="ag-cover" aria-describedby="ag-name ag-filmnote"><span>{svg('play',21)}{t('Play','شغّل')} <bdi>2:24</bdi></span></button>
   </div>
   <figcaption><span id="ag-name">{e(story.TITLE[ar])}</span>
    <div class="ag-transport pt-js">
      <label for="ag-where">{t("Jump to a chapter","انتقل إلى فصل")}</label>
      <div><select id="ag-where">{items}</select>
      <button id="ag-play" type="button" hidden>{svg('play',17)}{t('Play','شغّل')}</button></div>
    </div>
    <div class="ag-links">
      <span id="ag-filmnote"><bdi>2:24</bdi> · {t('Music and on-screen text','موسيقى ونصوص على الشاشة')}</span>
      <a href="#transcript">{t('Transcript','اقرأ النص')}</a>
      <a href="{source('mp4')}" download="{f}">{svg('download',16)} <bdi>MP4</bdi> {cx.size(cx.SIZES[f],ar)}</a>
    </div><p id="ag-report" role="status" aria-live="polite"></p>
   </figcaption>
   </figure>'''

def receipt(idx,lang,svg):
    ar=lang=='ar';t=lambda a,b:b if ar else a
    row=DECISIONS[idx];d=labelled(row,ar)
    steps=d['steps']
    trace=''.join(f'<a href="#{k}" data-step="{k}"><bdi>{story.SCENES[k]["i"]:02}</bdi> {e(story.SCENES[k]["title"][ar])}</a>' for k in steps)
    n0=story.SCENES[steps[0]]['i'];n1=story.SCENES[steps[-1]]['i']
    title=t('Your instruction','توجيهك')
    source=t('Inspect the steps','راجع الخطوات')
    return f'''<article class="ag-question" id="ag-q{idx}" data-good="{d["good"]}" data-key="{d["key"]}">
      <div class="pt-topline"><span>{svg("chat",17)} {t("Decision","القرار")} <bdi>{idx+1} / 5</bdi></span><bdi>{t("Stages","المراحل")} <bdi dir="ltr">{n0:02}–{n1:02}</bdi></bdi></div>
      <h3 tabindex="-1">{e(d["label"])}</h3>
      <div class="ag-exchange"><div class="ag-voice"><span>{svg('spark',18)}{t("AI agent","وكيل المشتريات")}</span><p>{e(d["brief"])}</p><p class="ag-ask">{e(d["ask"])}</p></div>
      <div class="ag-options"><b>{title}</b><div role="group" aria-label="{title} · {e(d["label"])}">
       <button type="button" data-choose="0"><span>{e(d["first"])}</span>{svg("arrow",18)}</button>
       <button type="button" data-choose="1"><span>{e(d["second"])}</span>{svg("arrow",18)}</button></div>
      </div></div>
      <div class="ag-response" role="status" aria-live="polite" aria-atomic="true">
        <div data-reply="stop" hidden><b>{svg('shield',19)}{t('Request on hold. Choose another instruction.','الطلب معلّق. اختر توجيهًا آخر.')}</b><p>{e(d["stop"])}</p></div>
        <div data-reply="accept" hidden><b>{svg('check',19)}{t('Sent for review in this example','أُحيل إلى المراجعة في المثال')}</b><p>{e(d["accept"])}</p></div>
      </div>
      <div class="ag-foot"><details><summary>{svg('zoom',18)} {source} {svg('down',15)}</summary>
       <nav aria-label="{e(d["label"])} · {source}">{trace}</nav>
      </details>
      <button type="button" class="pt-btn" hidden data-run>{t("Next decision","القرار التالي") if idx<4 else t("View the record","اعرض السجل")}{svg('arrow',17)}</button></div>
    </article>'''

def simulator(lang,svg):
    ar=lang=='ar';t=lambda a,b:b if ar else a
    prompts=''.join(receipt(n,lang,svg) for n in range(len(DECISIONS)))
    bar=''.join(f'<li><bdi>{i+1}</bdi><span>{e(d["label"][ar])}</span></li>' for i,d in enumerate(DECISIONS))
    return f'''<section id="guide" class="ag-work">
     <div class="ag-intro">
      <div><h2 tabindex="-1">{t("Direct the agent","وجّه وكيل المشتريات")}</h2>
      <p>{t("Keep three sites running. The agent does the preparation and asks for five decisions. The people responsible for each step retain approval authority.","مهمتك الحفاظ على تشغيل ثلاثة مواقع. يجهّز الوكيل العمل ويطلب منك خمسة قرارات. يحتفظ كل مسؤول بصلاحية مراجعة ما يخصّه.")}</p></div>
      <a href="#steps" class="pt-link">{svg('grid',18)} {t("Inspect all 17 steps","استكشف الخطوات الـ17")}</a>
     </div>
     <div class="pt-js ag-session">
      <ol aria-label="{t('Decision progress','تقدّم القرارات')}" id="ag-progress">{bar}</ol>
      <div id="ag-questions">{prompts}</div>
      <div id="ag-done" hidden>
        <span class="pt-topline">{svg('check',20)}{t("Five decisions reviewed","تمت مراجعة القرارات الخمسة")}</span>
        <h3 tabindex="-1">{t("Keep the open items visible","تابع البنود التي ما زالت مفتوحة")}</h3>
        <p>{t("The agent prepared the handover. The owners must still test the proposed roster R4, resolve the disputed visit and review the proposed price change. No commitment was made here.","أعدّ الوكيل خطة الانتقال. تبقى مسؤوليات اختبار جدول المناوبات المقترح R4 وتسوية الزيارة المختلف عليها ومراجعة تعديل السعر لدى أصحابها. لم يصدر أي التزام هنا.")}</p>
      </div>
      <div class="ag-current"><small>{t('Scripted simulation · Fictional data in SAR before tax. No live AI, procurement systems or payments are connected.','محاكاة معدّة مسبقًا ببيانات افتراضية بالريال قبل الضريبة، دون اتصال بنموذج ذكاء اصطناعي أو نظام شراء أو دفع فعلي.')}</small>
       <div><button id="ag-history" class="pt-link" type="button" disabled>{svg('note',17)}{t('Decision record','سجل القرارات')} <bdi data-count>0</bdi></button>
       <button type="button" id="ag-again" class="pt-link" disabled>{t('Start over','ابدأ من جديد')}</button></div>
      </div>
      <div id="ag-confirm" hidden><p>{t("Clear this run from this tab? Save the record first if you need it.","هل تريد مسح هذه التجربة من التبويب؟ احفظ السجل أولًا إن احتجته.")}</p><button id="ag-keep" type="button" class="pt-link">{t("Continue this run","تابع التجربة")}</button><button id="ag-clear" class="pt-btn" type="button">{t("Clear and restart","امسح وابدأ")}</button></div>
     </div>
     <noscript><p>{t("The five-decision simulation needs JavaScript. All 17 worked steps and the film transcript are below.","تحتاج محاكاة القرارات إلى جافاسكربت. ستجد شرح الخطوات السبع عشرة ونص الفيلم أدناه.")}</p></noscript>
     <div id="decision-log" class="pt-js" hidden>
      <h2 tabindex="-1">{t("Your decision record","سجل قراراتك")}</h2>
      <p>{t('This is a local training exercise. No awards, orders or payments were approved. Save the record before leaving this page.','هذا تدريب محلي. لا يعتمد ترسية أو أمر شراء أو سدادًا. احفظ السجل قبل مغادرة الصفحة.')}</p>
      <ol id="ag-record"></ol>
      <div class="pt-save"><button type="button" class="pt-btn" id="ag-print">{svg('download',19)}{t('Print or save PDF','اطبع أو احفظ بصيغة PDF')}</button>
       <button type="button" class="pt-link" id="ag-return">{t('Return to decisions','عُد إلى القرارات')}</button></div>
     </div></section>'''
def detail(lang,k,route,svg):
    ar=lang=='ar';t=lambda a,b:b if ar else a
    s=labelled(story.SCENES[k],ar)
    cl=lambda prop:e(s[prop])
    num=s['i'];prev=list(story.SCENES)[num-2];nxt=list(story.SCENES)[num%17]
    rec=RECORDS[k];plan=LINKS[k][0]
    def jump(value):
        row=story.SCENES[value]
        return f'<a href="#{value}" data-step="{value}"><bdi>{row["i"]:02}</bdi> {e(row["label"][ar])} {svg("arrow",15)}</a>'
    before=jump(prev) if num>1 else f'<a href="#guide">{svg("chat",16)}{t("Five decisions","القرارات الخمسة")}</a>'
    after=jump(nxt) if num<17 else f'<a href="#need" data-step="need">{t("Return to the need","عُد إلى تحديد الحاجة")}{svg("arrow",16)}</a>'
    content=e(json.dumps(preview(k),indent=2,ensure_ascii=False))
    ts=s['start']/25
    return f'''<article class="ag-step" id="{k}">
      <div class="pt-topline"><span>{svg("spark",17)}{cl('tool')}</span><bdi dir="ltr">{num:02} / 17</bdi></div>
      <div class="ag-head"><h3 tabindex="-1">{cl("title")}</h3>
      <button class="pt-js pt-link" data-play="{ts:g}" type="button">{svg("play",17)} {t("Watch this step","شاهد هذه الخطوة")} {caption_time(s['start'])}</button></div>
      <blockquote><b>{svg("chat",17)}{t("Your direction","توجيهك")}</b><p>{cl("ask")}</p></blockquote>
      <div class="ag-analysis">
        <div><h4>{svg("zoom",20)} {t("What I read","ما أقرأه")}</h4><p>{cl('read')}</p></div>
        <div><h4>{svg("chart",19)} {t("What I check","ما أتحقّق منه")}</h4><p>{cl("run")}</p></div>
        <div><h4>{svg("shield",20)} {t("Where I stop","أين أتوقّف")}</h4><p>{cl("gate")}</p></div>
      </div>
      <p class="ag-proof">{svg('note',19)} <span>{cl('file')}</span></p>
      <details class="ag-challenge"><summary>{svg('fork',19)}<span><small>{t('Challenge the agent','اختبر ردّ الوكيل')}</small>{cl("challenge")}</span>{svg('down',17)}</summary>
        <p>{cl("reply")}</p></details>
      <details class="ag-schema"><summary>{svg("grid",18)}{t('Technical example','مثال تقني')} <bdi>JSON</bdi> {svg('down',16)}</summary>
        <p>{t('Illustrative data exchange. Read and check are proposed operations. The final field names the human approval the agent cannot supply. No API is called here.',
              'مثال لتبادل البيانات. القراءة والتحقق عمليتان مقترحتان. يحدّد الحقل الأخير اعتمادًا بشريًا لا يملكه الوكيل. لا تُستدعى أي واجهة برمجية هنا.')}</p>
        <pre lang="en" dir="ltr"><code>{content}</code></pre>
      </details>
      <nav class="pt-actions" aria-label="{t('Use this step','طبّق الخطوة')} · {cl('title')}">
        <a data-route="journey" target="_blank" rel="noopener" href="{route(lang,cx.JOURNEY)}#{k}">{svg('compass',21)}<span><small>{t('Journey','الرحلة')} · {num:02}</small>{t('Procedure, RACI and SLA','الإجراء والأدوار والمدة')}</span></a>
        <a data-route="record" target="_blank" rel="noopener" href="{route(lang,'templates')}#record-{k}">{svg('bid',20)}<span><small>{t('Editable template','نموذج قابل للتعديل')} · <bdi>{rec['code']}</bdi></small>{e(rec['title'][ar])}</span></a>
        <a data-route="test" target="_blank" rel="noopener" href="{route(lang,cx.TESTS)}#{plan}">{svg('chart',20)}<span><small>{t('Related decision test','اختبار قرار مرتبط')}</small>{e(NAMES[plan][ar])}</span></a>
      </nav><div class="pt-next">{before}{after}</div>
    </article>'''

def integration(lang,route,svg):
    ar=lang=='ar';t=lambda a,b:b if ar else a
    tests=route(lang,cx.TESTS)
    design=[
      ('person','Identify the caller','تحديد هوية صاحب الطلب','Use a separate agent identity and a short-lived permission for the person, case and task. The receiving system must check all three. Remove access when the task ends.',
        'خصّص هوية للوكيل وإذنًا قصير الأجل يرتبط بالشخص والحالة والمهمة. يتحقق النظام المستقبِل من العناصر الثلاثة ويلغي الوصول بانتهاء المهمة.','permissions'),
      ('book','Read only the right evidence','قراءة الدليل المصرّح به','Retrieve authorised document versions from the contract or asset register. Keep source locations. Treat vendor material as data. Exclude sealed prices, personal records and bank fields from the model unless a separately approved process requires them.',
        'استرجع النسخ المصرّح بها من سجل العقود أو الأصول واحفظ مواضع الأدلة. عامل محتوى المورّد كبيانات. احجب الأسعار المغلقة والسجلات الشخصية والحقول البنكية عن النموذج إلا إذا تطلّبها إجراء مستقل معتمد.','access'),
      ('chart','Separate writing from calculation','فصل الصياغة عن الحساب','The language model proposes fields and wording. Schema checks and tested services calculate prices, currencies and deadlines. Missing units or mismatched versions stop the request.',
        'يقترح النموذج اللغوي الحقول والصياغة. تتحقق خدمات مختبرة من بنية البيانات وتحسب الأسعار والعملات والمواعيد. تتوقف المعالجة عند غياب الوحدات أو اختلاف الإصدارات.','currency'),
      ('shield','Require a named decision','اشتراط قرار من صاحب الصلاحية','Bind each approval to the supplier, amount, currency, scope and exact version. Recheck if anything changes. A chat message cannot sign a contract or change bank details.',
        'اربط الاعتماد بالمورّد والمبلغ والعملة والنطاق والإصدار المحدّد. أعد الفحص عند أي تغيير. رسالة المحادثة لا توقّع عقدًا ولا تغيّر بيانات بنكية.','fraud'),
      ('fork','Recover without a duplicate','التعافي دون تكرار','For an approved write, pass a unique request key to the system of record. After a timeout look up that key. Return a confirmed result once or hold for reconciliation. Never assume that silence means failure.',
        'أرسل مع القيد المعتمد مفتاح طلب فريدًا للنظام المرجعي. عند انقطاع الاتصال استعلم بالمفتاح. أعِد النتيجة المؤكدة مرة واحدة أو علّقها للمطابقة. عدم الرد لا يثبت الإخفاق.','release'),
      ('note','Retain a reviewable record','حفظ سجل قابل للمراجعة','Record the case ID, source version, tool result, reviewer and time with minimal sensitive detail. Test stale evidence, a denied action, changing prices and missing attachments. Stop automation and hand back to an owner when the controls fail.',
        'احفظ معرّف الحالة وإصدار المصدر ونتيجة الأداة والمراجع والوقت بأقل قدر من التفاصيل الحساسة. اختبر الأدلة القديمة والطلب المرفوض وتغيّر الأسعار ونقص المرفقات. أوقف الأتمتة وأعد المهمة إلى مسؤول عند تعثّر الضوابط.','export')]
    cards=''
    for icon,en,ab,body,arabic,key in design:
        cards+=f'<section><h3>{svg(icon,19)}{e(t(en,ab))}</h3><p>{e(t(body,arabic))}</p><a href="{tests}#{key}" target="_blank" rel="noopener">{t("Test","اختبر")} · {e(NAMES[key][ar])} {svg("arrow",14)}</a></section>'
    return f'''<section class="ag-controls" id="controls">
    <div class="ag-intro">
      <div><h2>{t("How would this connect to a real system?","كيف يتكامل الوكيل مع الأنظمة الفعلية؟")}</h2>
      <p>{t("Start in read-only mode on a closed case. Have another buyer check the evidence, errors and time saved. Move to private drafts only after the controls pass.",
        "ابدأ بحالة منتهية ووصول للقراءة فقط. اطلب من مشترٍ آخر مراجعة الأدلة والأخطاء والوقت الموفّر. انتقل إلى مسودات داخلية بعد اجتياز الضوابط.")}</p></div>
      <a class="pt-link" href="{route(lang,'templates')}#record-agent" target="_blank" rel="noopener">{svg('bid',19)}{t("Agent test template","نموذج اختبار الوكيل")}</a>
    </div>
    <div class="ag-checks">{cards}</div>
    <details class="pt-refs"><summary>{svg("book",18)} {t("Design references and limits","مراجع التصميم وحدوده")}{svg('down',17)}</summary>
      <p>{t("These sources inform the controls. The example, its thresholds and its data exchanges are original teaching material. Adapt the controls to your systems, sector and applicable rules with your data, security and legal teams.",
          "استند تصميم الضوابط إلى هذه المراجع. المثال وحدوده وتبادل البيانات مادة تدريبية أصلية. خصّص الضوابط بحسب أنظمتك وقطاعك والقواعد المنطبقة بالتنسيق مع فرق البيانات والأمن والشؤون القانونية.")}</p>
      <div>{citations(REFERENCES,ar)}</div></details>
    </section>'''

def script_panel(lang,route,svg):
    ar=lang=='ar';t=lambda a,b:b if ar else a
    rows=''
    for k,n,m,title,desc in story.transcript(ar):
        more=f'<a href="#{k}" data-step="{k}">{t("Inspect this step","راجع الخطوة")}</a>' if k in story.SCENES else ''
        rows+=f'''<li><div><bdi dir="ltr">{story.timing(n)}</bdi><button type="button" class="pt-js pt-link" data-play="{n/25:g}" aria-label="{t('Play','شغّل')} · {e(title)}">{svg('play',16)}{t('Play','شغّل')}</button></div>
         <div><h3>{e(title)}</h3><p>{e(desc)}</p>{more}</div></li>'''
    return f'''<details id="transcript" class="ag-caption">
      <summary>{svg('book',19)}{t("Descriptive film transcript","النص الوصفي للفيلم")}{svg("down",17)}</summary>
      <div><h2>{e(story.TITLE[ar])}</h2>
       <button type="button" class="pt-link pt-js" data-print-film>{t("Print the transcript","اطبع النص")} {svg("download",17)}</button>
       <ol>{rows}</ol><a href="#watch">{t("Back to the film","عُد إلى الفيلم")}</a>
      </div></details>'''
def page(lang,route,svg,person):
    ar=lang=='ar';t=lambda a,b:b if ar else a
    rows=''.join(detail(lang,k,route,svg) for k in story.SCENES)
    links=''.join(f'<a href="#{k}" data-step="{k}" aria-label="{s["i"]:02} · {e(s["title"][ar])}" title="{e(s["title"][ar])}"><bdi>{s["i"]:02}</bdi><span>{e(s["label"][ar])}</span></a>' for k,s in story.SCENES.items())
    opts=''.join(f'<option value="{k}">{s["i"]:02} · {e(s["title"][ar])}</option>' for k,s in story.SCENES.items())
    return f'''<article id="pt-agent" class="sx pt">
    <div class="pt-hero"><div class="w-max">
      {cx.rownav(lang,cx.AGENT,route,svg)}
      <div class="pt-feature">
       <div class="pt-copy">
         <p class="sx-eyebrow">{t('Procurement film · 17 stages','فيلم المشتريات · 17 مرحلة')}</p>
         <h1>{t("Can an AI agent run procurement?","هل يستطيع وكيل ذكي إدارة المشتريات؟")}</h1>
         <p>{t("Three sites depend on one service contract. See what an agent could check, what it might miss and when it needs your decision.",
            "ثلاثة مواقع تعتمد على عقد صيانة واحد. شاهد ما يمكن للوكيل فحصه، وما قد يفوته، ومتى يحتاج إلى قرارك.")}</p>
         <div class="sx-start"><a class="sx-go" href="#guide">{svg("chat",19)}{t("Direct the agent","وجّه الوكيل")}</a><a class="sx-text" href="#steps">{t('All 17 steps','الخطوات الـ17')}{svg("down",16)}</a></div>
         <a class="pt-by" href="{route(lang,'about')}">{e(person)}{svg('arrow',14)}</a>
       </div>
       {movie(lang,svg)}
      </div>
    </div></div>
    <div class="w-max ag-body">
      {script_panel(lang,route,svg)}
      {simulator(lang,svg)}
      <section id="steps">
       <div class="ag-intro"><div>
        <h2 tabindex="-1">{t("Inside each step","تفاصيل كل خطوة")}</h2>
        <p>{t("Choose a stage, inspect the agent’s evidence and try an instruction it should question. The amounts and rules belong to this fictional case.",
         "اختر مرحلة وراجع أدلة الوكيل وجرّب توجيهًا يستدعي الاعتراض. المبالغ والقواعد تخص هذه الحالة الافتراضية.")}</p></div>
        <a href="#controls" class="pt-link">{svg("shield",17)}{t("System design","تصميم النظام")}</a></div>
       <nav id="ag-rail" aria-label="{t("Procurement steps","خطوات المشتريات")}">{links}</nav>
       <div id="ag-picker" class="pt-js"><label>{t("Choose a step","اختر خطوة")}<select id="ag-select">{opts}</select></label>
       <a href="#guide" class="pt-link">{svg('chat',17)}{t('Five decisions','القرارات الخمسة')}</a></div>
       {rows}
      </section>
      {integration(lang,route,svg)}
      <section class="pt-end"><div><h2>{t("Where would you start?","من أين تبدأ؟")}</h2>
       <p>{t("Discuss a procurement decision or a control you want to test with Abdulmajeed. Please leave out real bids, supplier names and confidential details.",
               "ناقش مع عبدالمجيد قرار شراء أو ضابطًا تريد اختباره. تجنّب إدراج عروض فعلية أو أسماء مورّدين أو بيانات سرية.")}</p></div>
       <a href="{route(lang,'contact')}" class="pt-btn">{svg('chat',18)}{t("Ask Abdulmajeed","تواصل مع عبدالمجيد")}</a>
      </section>
    </div></article>'''
