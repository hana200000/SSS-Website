"""Twenty-one interactive decision checks with evidence, calculations and matched forms."""
from html import escape as e
from practice_cases import LABS,NAMES,LINKS,BUCKETS
from practice_refs import citations
import continuum as cx
from decision_records import BEGIN,RECORDS
from operating_data import STEPS

def chart(lang):
 ar=lang=='ar';t=lambda a,b:b if ar else a
 # All price lines use the exact same coordinates and scale. Six calls are the disclosed case.
 x=lambda c:78+c*47
 y=lambda price:197-(price-42000)/110
 pos=lambda i:' '.join(f'{x(c)},{y((43200+2000*c,48000+800*c)[i]):.2f}' for c in (0,8))
 grid=''.join(f'<g><line class="pt-axis" x1="78" y1="{y(p):.2f}" x2="454" y2="{y(p):.2f}"/><text x="68" y="{y(p)+5:.2f}" text-anchor="end">{p:,}</text></g>' for p in [42000,48000,54000,60000])
 crossings=''.join(f'<text x="{x(i)}" y="222" text-anchor="middle">{i}</text>' for i in range(0,9,2))
 a,b=t('A','أ'),t('B','ب')
 return f'''<div class="pt-model">
  <div class="pt-at"><b>{t("Annual cost · SAR","التكلفة السنوية · ريال")}</b><span>{t("12 planned visits","12 زيارة دورية")}</span></div>
  <svg class="pt-chart" viewBox="0 0 500 232" role="img" aria-labelledby="pt-key pt-equation" dir="ltr">
    <title id="pt-key">{t("The two offers tie at four emergency calls","يتعادل العرضان عند أربعة استدعاءات طارئة")}</title>
    <desc id="pt-equation">{t("From zero to eight calls, A rises by SAR 2,000 per call while B rises by SAR 800. Their costs meet at SAR 51,200.","من صفر إلى ثمانية استدعاءات يزداد سعر أ ألفي ريال لكل استدعاء ويزداد ب 800. يتساويان عند 51,200 ريال.")}</desc>
    {grid}{crossings}
    <polyline points="{pos(0)}" stroke="#f9c874" fill="none" stroke-width="4" pathLength="1" class="pt-draw"/>
    <polyline points="{pos(1)}" stroke="#64dfd2" fill="none" stroke-width="4" pathLength="1" class="pt-draw"/>
    <text x="468" y="46" class="pt-a">{a}</text><text x="468" y="91" class="pt-b">{b}</text>
    <line x1="266" y1="{y(51200):.2f}" x2="266" y2="197" stroke="#c1e8db" stroke-dasharray="4 5"/>
    <circle class="pt-halo" cx="266" cy="{y(51200):.2f}" r="15" fill="#d0ff9523" stroke="#cef694"/>
    <circle cx="266" cy="{y(51200):.2f}" r="6" fill="#d2ff9f" stroke="#0f3442" stroke-width="2"/>
    <text x="261" y="88" class="pt-hit" text-anchor="end">51,200</text>
    <g id="pt-marker" transform="translate({x(6)} 0)">
     <line y1="25" y2="197" stroke="#c9f8f5" stroke-dasharray="3 4"/>
     <circle class="dot-a" cy="{y(55200):.2f}" r="6" fill="#f9c874" stroke="#092f3f" stroke-width="2"/>
     <circle class="dot-b" cy="{y(52800):.2f}" r="6" fill="#64dfd2" stroke="#092f3f" stroke-width="2"/>
    </g>
  </svg>
  <div class="pt-quick pt-js" role="group" aria-label="{t('Emergency calls per year','الاستدعاءات الطارئة في السنة')}">
   <span>{t('Emergency calls','الاستدعاءات الطارئة')}</span>
   {''.join(f'<button type="button" data-calls="{i}" aria-pressed="{str(i==6).lower()}">{i}</button>' for i in (2,4,6))}
  </div>
  <a class="pt-reveal" href="#offers"><span id="pt-winner" aria-live="polite">{t("At six calls, B costs SAR 2,400 less","عند ستة استدعاءات تقلّ تكلفة ب بمقدار 2,400 ريال")}</span><span aria-hidden="true">{t("↘","↙")}</span></a>
 </div>'''

def fields(d,ar):
 t=lambda a,b:b if ar else a
 out=''
 for i,x in enumerate(d['fields']):
    attr=f'data-var="{i}" data-default="{x["base"]}" data-other="{x["alt"]}" data-lo="{x["lo"]}" data-hi="{x["hi"]}" data-digits="{x["digits"]}"'
    if x['select']:
        control=f'<select {attr}>'+''.join(f'<option value="{b}"'+(' selected' if b==x['base'] else '')+f'>{val}</option>' for b,val in enumerate([t('No','لا'),t('Yes','نعم')]))+'</select>'
    else:
        entry='decimal' if x['digits'] else 'numeric'
        control=f'<input type="text" autocomplete="off" inputmode="{entry}" dir="ltr" maxlength="24" spellcheck="false" {attr} value="{x["base"]}">'
    out+=f'<label><span>{e(x["label"][ar])}</span>{control}</label>'
 return out

def detail(d,lang,route,svg):
 ar=lang=='ar';t=lambda a,b:b if ar else a
 key=d['key'];i=d['index'];sidx=BEGIN.index(d['step'])
 data=RECORDS[d['form']];stage=STEPS[sidx]
 def q(k):return e(d[k][ar])
 icon=svg(BUCKETS[d['group']][0],19)
 nextk=tuple(LABS)[i%len(LABS)]
 extra='<span class="pt-sample-note">'+t('Linked to the three-site case','مرتبط بحالة المواقع الثلاثة')+'</span>' if key in ('options','custody','offers','start','release','invoice','service','index') else ''
 return f'''<article class="pt-lab" id="{key}" data-topic="{d['group']}" data-title="{q('title')}">
 <div class="pt-topline"><span>{icon}{e(BUCKETS[d['group']][ar+1])}</span><bdi>{i:02d} / {len(LABS)}</bdi></div>
 <h2 tabindex="-1">{q('question')}</h2>
 <p class="pt-rule">{q('rule')}</p>
 <p class="pt-scenario">{q('brief')}</p>
 <section class="pt-calc pt-js" aria-label="{t("Test the assumption","اختبر الفرضية")}">
   <div class="pt-enter"><h3>{t("Change the inputs","غيّر المدخلات")}</h3>
    <div class="pt-fields">{fields(d,ar)}</div>
    <div class="pt-presets"><button type="button" class="pt-jump pt-link">{t('View result','اعرض النتيجة')}{svg('down',16)}</button><button class="pt-link" data-use="different" type="button">{svg('compare',17)}{q("stress")}</button>
    <button class="pt-link" type="button" data-use="base">{t("Reset example","أعد المثال")}</button></div>
    <small>{t("Illustrative data only. No entries leave this page.","بيانات افتراضية فقط. لا تُرسَل مدخلاتك خارج هذه الصفحة.")}</small>
   </div>
   <div class="pt-answer" tabindex="-1">
    <div class="pt-status" role="status" aria-live="polite" aria-atomic="true"><span></span><strong></strong><p></p></div>
    <div class="pt-bars"></div><bdi class="pt-formula" dir="ltr"></bdi>
    <button type="button" class="pt-link" data-restore hidden>{t('Restore saved inputs','استعد القيم المحفوظة')}</button>
    <div class="pt-save"><button type="button" class="pt-btn" data-save>{svg("note",18)}<span>{t("Add to brief","أضف إلى المذكرة")}</span></button>
    <a href="#brief" class="pt-link">{t("View brief","اعرض المذكرة")} <bdi data-count>0</bdi></a></div>
   </div>
 </section>
 <div class="pt-caveat"><p>{t("Fictional example. Amounts in SAR before tax unless another currency is shown. Use the signed terms and applicable rules.","مثال افتراضي. المبالغ بالريال قبل الضريبة ما لم تُذكر عملة أخرى. اتّبع الشروط الموقّعة والقواعد المنطبقة.")}</p>{extra}</div>
 <div class="pt-notes">
   <div><h3>{svg('chart',19)}{t('Worked example','مثال محلول')}</h3><p class="pt-example">{q('sample')}</p>
   <details><summary>{t("How to check it","طريقة التحقق")}{svg("down",17)}</summary><p class="pt-math">{q("math")}</p></details></div>
   <div><h3>{svg('check',19)}{t('Who checks the evidence?','من يتحقّق من الأدلة؟')}</h3><p class="pt-who">{q("owner")}</p>
   <h3>{svg("fork",19)}{t("Next action","الخطوة التالية")}</h3><p class="pt-action">{q('action')}</p></div>
 </div>
 <nav class="pt-actions" aria-label="{t('Apply this test','طبّق الاختبار')} · {q("title")}">
   <a data-form href="{route(lang,'templates')}#record-{d['form']}" target="_blank" rel="noopener">{svg('bid',20)}<span><small>{t("Editable form","نموذج قابل للتعديل")} · <bdi>{data['code']}</bdi></small>{e(data['title'][ar])}</span></a>
   <a data-journey href="{route(lang,cx.JOURNEY)}#{d['step']}" target="_blank" rel="noopener">{svg('compass',20)}<span><small>{t("Journey","الرحلة")} · {sidx+1:02}</small>{e(stage['title'][ar])}</span></a>
   <a data-agent href="{route(lang,cx.AGENT)}#{d['step']}" target="_blank" rel="noopener">{svg('chat',20)}<span><small>{t("AI walkthrough","محاكاة الوكيل")}</small>{t("See what the agent checks","استكشف فحص الوكيل")}</span></a>
 </nav>
 <details class="pt-refs"><summary>{t("Sources and further reading","المراجع والقراءات المقترحة")}{svg("down",17)}</summary><div>
 <p>{t("These references inform the method. The case, values and controls are original teaching examples.","تسترشد المنهجية بهذه المراجع. الحالة والقيم والضوابط أمثلة تعليمية أعدّت لهذا الدليل.")}</p>
 {citations(d['sources'],ar)}</div></details>
 <div class="pt-next"><a href="#tests">{svg("up",17)}{t("All tests","كل الاختبارات")}</a>
 <a href="#{nextk}">{t("Next","التالي")} · {e(NAMES[nextk][ar])}{svg("arrow",17)}</a></div>
 </article>'''

def directory(lang,svg):
 ar=lang=='ar';t=lambda a,b:b if ar else a
 groups=''
 for g,(ico,a,b) in BUCKETS.items():
    links=''.join(f'<a class="pt-tile" href="#{row["key"]}"><span>{e(row["title"][ar])}</span>{svg("arrow",15)}</a>' for row in LABS.values() if row['group']==g)
    groups+=f'<section><h3>{svg(ico,21)}{t(a,b)}</h3><div>{links}</div></section>'
 return f'''<section class="pt-select" id="tests"><div class="pt-titlebar"><h2 tabindex="-1">{t("What are you checking?","ماذا تريد أن تفحص؟")}</h2>
 <a href="#brief" class="pt-link pt-js">{svg('note',18)}{t('My brief','مذكرتي')} <bdi data-count>0</bdi></a></div>
 <div class="pt-list">{groups}</div>
 <p class="pt-collect pt-js">{svg('note',18)}{t('Add results from different tests to one printable brief. Your inputs stay in this tab.','اجمع نتائج اختبارات مختلفة في مذكرة واحدة للطباعة. تبقى مدخلاتك في هذا التبويب.')}</p>
 </section>'''

def page(lang,route,svg,person):
 ar=lang=='ar';t=lambda a,b:b if ar else a
 alltests=''.join(detail(d,lang,route,svg) for d in LABS.values())
 return f'''<article class="sx pt" id="pt-tests">
 <div class="pt-hero"><div class="w-max">
   {cx.rownav(lang,cx.TESTS,route,svg)}
   <div class="pt-feature"><div class="pt-copy">
    <p class="sx-eyebrow">{t('21 tests · 17 stages','21 اختبارًا · 17 مرحلة')}</p>
    <h1>{t('Procurement decision tests','اختبارات قرارات المشتريات')}</h1>
    <p>{t("A costs less for planned visits. B costs less for emergencies. How many calls would change your choice?",
             "أ أقل كلفة للزيارات الدورية وب أوفر للطوارئ. كم استدعاءً يغيّر اختيارك؟")}</p>
    <div class="sx-start"><a class="sx-go" href="#tests">{t("Explore all 21 tests","استكشف الاختبارات الـ21")}{svg("down",17)}</a><a class="sx-text" href="#offers">{t("Check the bids","راجع العرضين")}{svg("arrow",16)}</a></div>
    <a class="pt-by" href="{route(lang,'about')}">{e(person)} {svg('arrow',14)}</a>
   </div>{chart(lang)}</div></div></div>
 <div class="w-max pt-body">
   {directory(lang,svg)}
   <div class="pt-switch pt-js"><label>{t("Current test","الاختبار الحالي")}
    <select id="pt-pick">{''.join(f'<option value="{key}">{e(row["title"][ar])}</option>' for key,row in LABS.items())}</select></label>
   <a href="#tests" class="pt-link">{svg('grid',18)}{t("Choose another","اختر اختبارًا آخر")}</a></div>
   <div class="pt-items">{alltests}</div>
   <section id="brief" class="pt-js pt-brief">
     <div class="pt-topline">{svg('note',20)} {t("Decision record","سجل القرار")} <bdi data-count>0</bdi></div>
     <h2 tabindex="-1">{t("My decision brief","مذكرة قراراتي")}</h2>
     <p>{t("Save one result per test. Change an input and use Update to replace that result. Download your brief before leaving. Nothing is sent or stored by the site.",
      "احفظ نتيجة لكل اختبار. بعد تغيير القيم اضغط تحديث لاستبدال النتيجة المحفوظة. نزّل المذكرة قبل المغادرة. لا يرسل الموقع مدخلاتك أو يخزّنها.")}</p>
     <div class="pt-paper">{t("Strategic Sourcing Sphere · Illustrative calculations in SAR before tax unless stated. Review against your own evidence and authority limits. No approval is issued.","Strategic Sourcing Sphere · حسابات توضيحية بالريال قبل الضريبة ما لم يُذكر خلاف ذلك. راجع أدلتك وحدود صلاحياتك قبل اتخاذ القرار. لا تمنح المذكرة أي اعتماد.")}</div>
     <div id="pt-saved"></div>
     <p id="pt-empty">{t("Start with a test and choose Add to brief.","ابدأ بأحد الاختبارات واختر «أضف إلى المذكرة».")}</p>
     <div class="pt-save"><button id="pt-export" type="button" class="pt-btn" disabled>{svg("download",17)}{t("Download brief","نزّل المذكرة")}</button>
     <button type="button" class="pt-link" id="pt-print" disabled>{t("Print or save PDF","اطبع أو احفظ PDF")}</button>
     <a class="pt-link" href="#tests">{t("Choose a test","اختر اختبارًا")}</a></div>
     <p id="pt-event" role="status" aria-live="polite"></p>
   </section>
   <section class="pt-end"><div><h2>{t("Bring a decision to the table","للنقاش حول قرارك")}</h2>
   <p>{t("Discuss the assumptions with Abdulmajeed. Leave out live bids, personal details, supplier identities and bank information.",
     "ناقش الفرضيات مع عبدالمجيد، من دون عروض فعلية أو معلومات شخصية أو أسماء مورّدين أو بيانات بنكية.")}</p></div>
   <a class="pt-btn" href="{route(lang,'contact')}">{svg('chat',19)}{t('Ask Abdulmajeed','تواصل مع عبدالمجيد')}</a></section>
 </div></article>'''
