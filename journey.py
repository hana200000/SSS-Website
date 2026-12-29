"""Static stage guidance, progressively enhanced by a local handoff record."""
from html import escape as e
from operating_data import PHASES, ROLES, STEPS, DOCS, RETURNS

STARTS = (0, 4, 8, 12, 14)
NAMES = (("Responsible","ينفّذ"),("Accountable","يعتمد"),("Consulted","يُستشار"),("Informed","يُبلّغ"))
CONTEXTS = (("Commercial","قطاع خاص"),("Public sector","قطاع حكومي"),("Nonprofit","قطاع غير ربحي"))


def stage_detail(s, i, lang, route, svg):
    ar = lang == "ar"
    t = lambda x,y: y if ar else x
    phase = max(p for p,v in enumerate(STARTS) if v <= i)
    jobs = ""
    heads = []
    for k,(task,row) in enumerate(zip(s["tasks"],s["roles"])):
        jobid=f'job-{i}-{k}'
        jobs += f'<li><label for="{jobid}"><input type="checkbox" id="{jobid}" class="op-only" data-job="{k}"><span>{e(task[ar])}</span></label></li>'
        cells = ""
        for pos,codes in enumerate(row):
            letter = "RACI"[pos]
            desc = NAMES[pos][ar]
            people = ("، " if ar else ", ").join(ROLES[x][ar] for x in codes)
            cells += f'<td><span aria-hidden="true">{letter} · {desc}</span>{people}</td>'
        heads.append(f'<tr data-roles="{".".join(row)}"><th scope="row">{s["fields"][k][ar]}</th>{cells}</tr>')
    alt,en,arabic = RETURNS[s["key"]]
    other = next(x["title"][ar] for x in STEPS if x["key"]==alt)
    final_owner=ROLES[s["roles"][-1][1]][ar]
    rc = ''.join(f'<th scope="col"><bdi>{letter}</bdi> · {names[ar]}</th>' for letter,names in zip("RACI",NAMES))
    files = ''.join(f'<a href="/assets/playbooks/{doc}-{lang}.docx" download>{svg("download",17)}{DOCS[doc][ar]}<small>DOCX</small></a>' for doc in s['docs'])
    context = ''.join(f'<p data-sector="{k}"><b>{CONTEXTS[k][ar]}</b> · {e(note[ar])}</p>' for k,note in enumerate(s['sectors']))
    inputs = "".join(f'<label>{e(name[ar])}<textarea rows="2" maxlength="320" data-field="{k}" autocomplete="off"></textarea></label>' for k,name in enumerate(s['fields']))
    return f'''<section class="op-stage" id="{s["key"]}" data-phase="{phase}" data-target="{s["days"]}">
      <div class="op-lead"><div class="op-kicker">{PHASES[phase][ar]} · <bdi>{i+1:02d} / 17</bdi></div>
      <h2 tabindex="-1">{s['title'][ar]}</h2><p class="op-question">{e(s["decision"][ar])}</p></div>
      <div class="op-keys op-only">
        <button type="button" data-open="raci">{svg("person",18)}<bdi>RACI</bdi> · {final_owner}</button>
        <button type="button" data-open="clock">{svg("time",18)}<bdi>SLA</bdi> · <span data-preview>{s["days"]} {t("workdays","يوم عمل")}</span></button>
        <button type="button" data-open="resources">{svg("download",17)}{t("Templates","النماذج")}</button>
      </div>
      <div class="op-transfer"><div><b>{t("Ready to start when","يبدأ العمل عند")}</b><p>{e(s['start'][ar])}</p></div>
      <div><b>{t("Hand over","ما يُسلَّم")}</b><p>{e(s['finish'][ar])}</p></div></div>
      <div class="op-do"><h3>{t("Procedure","خطوات التنفيذ")}</h3>
      <ol class="op-jobs">{jobs}</ol></div>
      <aside class="op-hold">{svg("case",22)}<div><h3>{t("When to escalate","متى تصعّد؟")}</h3><p>{e(s['alert'][ar])}</p></div></aside>
      <details class="op-fold op-raci"><summary>{svg("person",20)}{t("Responsibilities and stakeholders","المسؤوليات وأصحاب المصلحة")} <bdi>RACI</bdi></summary>
        <div><p>{t("One accountable role per activity. Replace the role names with authorised equivalents before use.","مسؤول اعتماد واحد لكل نشاط. طابق الأدوار مع أصحاب الصلاحيات الفعليين قبل التطبيق.")}</p>
        <table><caption>{s["title"][ar]}</caption><thead><tr><th scope="col">{t("Work product","المُخرج")}</th>{rc}</tr></thead><tbody>{"".join(heads)}</tbody></table></div></details>
      <details class="op-fold op-control"><summary>{svg("check",20)}{t("Policy, controls and performance","السياسة والضوابط والأداء")}</summary>
        <div><h4>{t("Suggested policy","السياسة المقترحة")}</h4><p>{e(s["rule"][ar])}</p>{context}
        <h4>{t("What to measure","ما الذي يُقاس؟")}</h4><p>{e(s['kpi'][ar])}</p></div></details>
      <details class="op-fold op-path"><summary>{svg("fork",20)}{t("If the plan changes","عند تغيّر المسار")}</summary>
        <div><p>{e(t(en,arabic))}</p><a href="#{alt}">{t("Review","راجع")} · {other} {svg("arrow",15)}</a></div></details>
      <details class="op-fold op-example"><summary>{svg("book",20)}{t("Worked case · three sites","مثال تطبيقي · ثلاثة مواقع")}</summary>
        <div><p>{e(s["case"][ar])}</p><small>{t("Fictional pump maintenance contract.","مثال افتراضي لعقد صيانة مضخات.")}</small></div></details>
      <div class="op-resources"><h3 tabindex="-1">{t("Templates and tools","النماذج والأدوات")}</h3><div>{files}
        <a class="op-tool" href="{route(lang,s['tool'])}" target="_blank" rel="noopener">{svg("compass",18)}{s["action"][ar]}<small>{t("New tab","تبويب جديد")}</small></a>
      </div></div>
      <p class="op-default">{t("Illustrative internal target in working days","هدف داخلي توضيحي بأيام العمل")} · {s['days']}</p>
      <details class="op-fold op-record op-only"><summary>{svg("note",20)}{t("Prepare a handoff record","إعداد سجل التسليم")}</summary>
        <div><p>{t("Use aliases and reference codes. Keep names, bank details and actual bids out of this example.","استخدم رموزًا ومراجع فقط. تجنّب الأسماء والبيانات البنكية والعروض الفعلية.")}</p>
        {inputs}
        <label>{t("Review status","حالة المراجعة")}<select data-decision>
        <option value="pending">{t("Waiting for evidence","بانتظار الأدلة")}</option>
        <option value="hold">{t("Hold and escalate","تعليق وتصعيد")}</option>
        <option value="pass">{t("Reviewed for handoff","رُوجع للتسليم")}</option></select></label>
        <label>{t("Decision or escalation reference","مرجع القرار أو التصعيد")}<input type="text" data-ref maxlength="80" autocomplete="off"></label>
        <p class="op-check" role="status"></p>
        <div class="op-actions"><button type="button" data-command="sheet">{svg("download",18)}{t("Download record","تنزيل السجل")}</button>
            <button type="button" data-command="print">{t("Print stage / PDF","طباعة المرحلة أو حفظ PDF")}</button></div></div>
      </details></section>'''


def journey(lang, route, svg, book):
    ar = lang == "ar"
    t = lambda en,ab: ab if ar else en
    def workbook(title):
        return f'<a class="op-xlsx" href="{book}" download="SS-Sphere-handover-{lang}.xlsx">{svg("download",17)}{title}</a>'
    nav = '<div class="op-phases" role="group" aria-label="'+t('Journey phases','مراحل الرحلة')+'">'
    rail, options, stages = "", "", ""
    for i,s in enumerate(STEPS):
        if i in STARTS:
            p = STARTS.index(i)
            name = PHASES[p][ar]
            rail += f'<p class="op-section">{name}</p>'
            nav += f'<a href="#{s["key"]}" data-phase-link="{p}"><span>{svg(["compass","bid","case","money","chart"][p],21)}</span><b>{name}</b></a>'
        label = f'<bdi>{i+1:02d}</bdi> {s["title"][ar]}'
        rail+=f'<a data-step="{i}" href="#{s["key"]}">{label}<span aria-hidden="true"></span></a>'
        options+=f'<option value="{s["key"]}">{i+1:02d} · {s["title"][ar]}</option>'
        stages+=stage_detail(s,i,lang,route,svg)
    nav += "</div>"
    users=''.join(f'<option value="{key}">{role[ar]}</option>' for key,role in ROLES.items())
    sectors=''.join(f'<option value="{i}">{title[ar]}</option>' for i,title in enumerate(CONTEXTS))
    return f'''{nav}
    <div class="op-workbar op-only">
     <label>{t("Sector","القطاع")}<select id="op-sector">{sectors}</select></label>
     <label>{t("My role","دوري")}<select id="op-role"><option value="">{t("All stakeholders","جميع الأطراف")}</option>{users}</select></label>
     <div><p id="op-progress" role="status"></p><a class="op-register-jump" href="#op-register">{t("Overview and exports","الملخّص والتصدير")}{svg("down",14)}</a></div>
     <div class="op-take"><button type="button" data-command="raci">{svg("download",16)}{t("Full RACI","مصفوفة RACI")}</button>{workbook(t('Excel template','نموذج Excel'))}</div></div>
    <div id="op-duties" hidden></div>
    <div class="op-columns">
     <nav class="op-rail" aria-label="{t('All stages','جميع الخطوات')}">{rail}</nav>
     <div class="op-main">
      <div class="op-stepbar op-only"><button type="button" id="op-prev" aria-label="{t('Previous step','الخطوة السابقة')}">{svg("arrow",19)}</button>
      <select id="op-step" aria-label="{t('Choose a step','اختر خطوة')}">{options}</select>
      <button type="button" id="op-next" aria-label="{t('Next step','الخطوة التالية')}">{svg("arrow",19)}</button></div>
      <div class="op-stagebox">{stages}
        <details class="op-fold op-clock op-only">
        <summary>{svg("time",20)}<span>{t("Service target","مستوى الخدمة")} · <bdi>SLA</bdi></span><strong id="op-due"></strong></summary>
        <div><p>{t("Count the next working day as day one. These internal review targets exclude bidder response windows, standstills and statutory deadlines. Apply the controlling deadline separately.","يُحسب يوم العمل التالي يومًا أول. لا تشمل أهداف المراجعة الداخلية مدد تقديم العروض أو فترات التوقف أو المهل النظامية. تابع المهلة الملزمة على حدة.")}</p>
        <div class="op-fields">
        <label>{t("Stage start","بداية الخطوة")}<input id="op-start" type="date" min="2000-01-01" max="2099-12-31"></label>
        <label>{t("Target workdays","أيام العمل المستهدفة")}<input id="op-days" inputmode="numeric" maxlength="4"></label>
        <label>{t("Completion date, if done","تاريخ الإنجاز إن اكتمل")}<input id="op-finish" type="date" min="2000-01-01" max="2101-12-31"></label>
        <label>{t("Review date","تاريخ المراجعة")}<input id="op-asof" type="date" min="2000-01-01" max="2101-12-31"></label>
        <label>{t("Weekend for all stages","العطلة الأسبوعية لجميع الخطوات")}<select id="op-week"><option value="5">{t("Friday and Saturday","الجمعة والسبت")}</option><option value="6">{t("Saturday and Sunday","السبت والأحد")}</option><option value="7">{t("Count every day","كل الأيام")}</option></select></label>
        <label>{t("Excluded dates for all stages","التواريخ المستثناة لجميع الخطوات")}<input id="op-holidays" maxlength="650" dir="ltr" placeholder="2027-01-03, 2027-01-04"></label></div>
        <p class="op-check" id="op-sla" role="status"></p>
        <small>{t("Use 1–365 working days. Enter holidays explicitly as YYYY-MM-DD. The clock stops at the handoff above. For open delays, escalate to the accountable role in the final RACI row.","استخدم من 1 إلى 365 يوم عمل. أدخل الإجازات صراحة بصيغة YYYY-MM-DD. ينتهي القياس بالتسليم الموضّح أعلاه. عند التأخر صعّد إلى صاحب الاعتماد في الصف الأخير لمصفوفة المسؤوليات.")}</small></div></details>
      </div>
      <div class="op-actions op-forward op-only"><button type="button" id="op-jump" class="op-primary"></button><button type="button" data-command="first">{t("First open step","أول خطوة مفتوحة")}</button></div>
     </div>
    </div>
    <section class="op-summary op-only" id="op-register"><h2>{t("Review the whole purchase","راجع العملية كاملة")}</h2>
    <p>{t("A step counts as reviewed when its three tasks, three notes, decision and reference are complete. The checklist records your review. Only your authorised process can approve a purchase.","تُحتسب الخطوة مُراجَعة بعد إتمام المهام الثلاث وملاحظاتها الثلاث وتوثيق القرار ومرجعه. القائمة تسجّل مراجعتك ويبقى اعتماد الشراء لصاحب الصلاحية.")}</p>
    <p class="op-note">{t('Use the blank Excel workbook to assign roles and track service dates offline. The stage register below exports this session’s entries.','استخدم نموذج Excel الفارغ لتعيين الأدوار ومتابعة مواعيد الخدمة دون اتصال. يصدّر سجل المراحل أدناه مدخلات الجلسة الحالية.')}</p><div id="op-overview"></div>
    <div class="op-actions">{workbook(t('Team workbook · Excel','سجل الفريق · Excel'))}<button type="button" data-command="register">{svg("download",18)}{t("Download stage register","تنزيل سجل المراحل")}</button>
    <button type="button" data-command="print-all">{t("Print full journey / PDF","طباعة الرحلة كاملة أو حفظ PDF")}</button>
    <a href="{route(lang,'procurement-maturity')}">{t("Assess your practice","قيّم ممارستك")}{svg("arrow",16)}</a></div></section>
    '''
