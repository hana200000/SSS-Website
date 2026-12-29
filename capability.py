"""Separate behaviour and organisational practice reviews."""
from html import escape as e
from capability_data import DOMAINS, ITEMS, LEVELS
from operating_data import JOURNEY


def capability(lang, route, svg):
    ar = lang == 'ar'
    t = lambda x,y: y if ar else x
    tabs, bodies = "", ""
    for group,(icon,name,when) in enumerate([
        ("person", t("Individual","فرد"), t("Use your own recent work.","استند إلى عملك الشخصي الأخير.")),
        ("case", t("Organisation","مؤسسة"), t("Review a team, unit or function.","راجع فريقًا أو وحدة أو إدارة."))]):
        tabs += f'<a href="#{["individual","organisation"][group]}" data-audience="{group}">{svg(icon,26)}<span><strong>{name}</strong><small>{when}</small></span>{svg("arrow",18)}</a>'
        levels = ''.join(f'<li><b>{k}</b> {s[ar]}</li>' for k,s in enumerate(LEVELS[group]))
        context = t("Use one recent assignment per practice. Select the highest statement you can demonstrate to a colleague.", "استشهد بمهمة حديثة لكل ممارسة واختر أعلى وصف تستطيع إثباته لزميل.") if not group else t("Use one team and period. Sample at least three comparable files per practice where possible, including an exception. Record conflicting evidence at the lower supported level.", "التزم بفريق وفترة محدّدين. راجع ثلاث حالات متماثلة على الأقل لكل ممارسة قدر الإمكان، بينها استثناء. عند تعارض الأدلة اختر المستوى الأقل الذي تؤيده السجلات.")
        bodies += f'<section id="{["individual","organisation"][group]}" data-scale="{group}"><h2>{name}</h2><p>{context}</p><ul class="op-levels">{levels}</ul></section>'
    intro = t("Choose who you are assessing. The two reviews keep separate answers.", "اختر من تقيّم. تُحفَظ إجابات كل مسار على حدة.")
    cards,nav = "", ""
    for j,domain in enumerate(DOMAINS):
        name=domain[ar]
        nav += f'<a href="#area-{j+1}" data-area="{j}"><bdi>{j+1:02d}</bdi> {name}<small></small></a>'
        body = ""
        for k in (2*j, 2*j+1):
            item = ITEMS[k]
            question = "".join(f'<span data-mode="{g}">{e(s[ar])}</span>' for g,s in enumerate(item['prompts']))
            examples = "".join(f'<span data-mode="{g}">{e(s[ar])}</span>' for g,s in enumerate(item['proof']))
            tips = "".join(f'<span data-mode="{g}">{e(s[ar])}</span>' for g,s in enumerate(item['actions']))
            key,_,anchor = item["tool"].partition("#")
            target=route(lang,key)+("#"+anchor if anchor else "")
            bullet=t("Essential control","ضابط أساسي") if item["safeguard"] else ""
            options="".join(f'<label><input type="radio" name="answer{k}" value="{v}"><b>{v}</b></label>' for v in range(5))
            options+=f'<label><input type="radio" name="answer{k}" value="?"><b>{t("Unsure","غير متأكد")}</b></label>'
            body += f'''<fieldset class="op-item" data-q="{k}" data-critical="{int(item["safeguard"])}">
              <legend><small>{k+1:02d} {bullet}</small>{question}</legend>
              <p class="op-proof"><strong>{t("Evidence","الإثبات")}</strong> · {examples}</p>
              <div class="op-rate op-only">{options}</div>
              <p class="op-verdict op-only" aria-live="polite"></p>
              <label class="op-ref op-only">{t("Evidence reference, optional","مرجع الإثبات، اختياري")}<input type="text" autocomplete="off" maxlength="100" placeholder="{t('Alias or date only','رمز أو تاريخ فقط')}"></label>
              <details class="op-suggestion"><summary>{t("Practice this skill","طوّر هذه الممارسة")}</summary><p>{tips}</p>
              <div class="op-actions"><a href="{target}" target="_blank" rel="noopener">{item["jump"][ar]} {svg("arrow",15)}</a>
              <a href="{route(lang,JOURNEY)}#{item["step"]}" target="_blank" rel="noopener">{t("See the stage","راجع الخطوة")} {svg("arrow",15)}</a></div></details>
              </fieldset>'''
        cards+=f'<section id="area-{j+1}" class="op-area"><h2 tabindex="-1">{name}</h2>{body}</section>'
    return f'''<div class="op-scope"><p>{intro}</p><div class="op-tabs">{tabs}</div></div>
    <div class="op-review">
    <div class="op-setup op-only">
        <label>{t("Target level","المستوى المستهدف")}<select id="op-target"><option value="1">1</option><option value="2">2</option><option selected value="3">3</option><option value="4">4</option></select></label>
        <label>{t("Scope or period, optional","النطاق أو الفترة، اختياري")}<input id="op-period" maxlength="60" autocomplete="off" placeholder="{t('e.g. Q3 · Team A','مثلًا الربع الثالث · فريق أ')}"></label>
        <button type="button" id="op-example">{svg("book",18)}{t("Try an example","جرّب مثالًا")}</button>
        <a class="op-btn" href="#priorities">{t("View results","عرض النتيجة")}{svg("down",16)}</a>
    </div>
    <p id="op-demo" hidden>{t("Fictional answers. You can adjust them or return to your own review.","إجابات افتراضية. عدّلها أو عُد إلى تقييمك الشخصي.")} <button type="button" id="op-return">{t("Return to my review","العودة لتقييمي")}</button></p>
    <div class="op-columns">
     <nav class="op-rail" aria-label="{t('Assessment areas','مجالات التقييم')}">{nav}</nav>
     <div class="op-main">
      <div class="op-scale">{bodies}</div>
      <div class="op-stepbar op-only">
       <button type="button" id="op-prev" aria-label="{t('Previous area','المجال السابق')}">{svg("arrow",19)}</button>
       <select id="op-area" aria-label="{t("Review area","مجال المراجعة")}">{''.join(f'<option value="{i}">{i+1:02d} · {d[ar]}</option>' for i,d in enumerate(DOMAINS))}</select>
       <button type="button" id="op-next" aria-label="{t('Next area','المجال التالي')}">{svg("arrow",19)}</button></div>
      <div id="op-questions">{cards}</div>
      <div class="op-actions op-only op-forward"><button type="button" id="op-jump" class="op-primary"></button>
      <button type="button" id="op-open-items">{t("First unrated item","أول ممارسة غير مقيّمة")}</button></div>
     </div>
    </div>
    <section id="priorities" class="op-summary">
      <h2 tabindex="-1">{t("Your results and 90-day plan","النتيجة وخطة التسعين يومًا")}</h2>
      <div id="op-results" class="op-only"></div>
      <details class="op-fold"><summary>{svg("grid",18)}{t("How scores and priorities work","كيف تُحتسب الدرجات والأولويات؟")}</summary>
      <div><ul>
       <li>{t("Score 0 only for an observed absence. Unsure or blank leaves an evidence gap. Each area has two equally weighted practices. Each of the eight areas is worth 12.5% of a complete review.","اختر صفرًا عند ثبوت غياب الممارسة فقط. الإجابة غير المؤكدة أو الفارغة فجوة في الإثبات. لكل مجال ممارستان متساويتان ولكل مجال من الثمانية 12.5٪ من النتيجة الكاملة.")}</li>
       <li>{t("An area needs both ratings. The overall score needs 16. Divide the sum by 64 and multiply by 100. The chosen target changes priorities, never the score. Level 3 means 75 out of 100 on this scale.","يلزم تقييم الممارستين لنتيجة المجال وكل الممارسات الست عشرة للنتيجة الإجمالية. اقسم المجموع على 64 واضربه في 100. يغيّر الهدف الأولويات دون الدرجة. المستوى 3 يعادل 75 من 100 على هذا المقياس.")}</li>
       <li>{t("First review essential controls below level 2 or missing evidence, then other unknowns and the largest gaps to target. Break ties by question order. Scores use self-reports. Evidence references help you recheck them.","راجع أولًا الضوابط الأساسية دون المستوى 2 أو غير المقيّمة، ثم الممارسات المجهولة فأكبر الفجوات عن الهدف. يُحسم التعادل بترتيب الأسئلة. النتائج ذاتية، وتُعينك المراجع على التحقّق منها.")}</li></ul>
      <p><a href="{route(lang,'assessment')}" target="_blank" rel="noopener">{t("Cross-check 12 practices against records","تحقّق من 12 ممارسة بالسجلات")}</a></p></div></details>
      <div class="op-actions op-only"><button data-command="plan">{svg("download",16)}{t("Download action plan","تنزيل خطة العمل")}</button>
       <button data-command="print">{t("Print review / PDF","طباعة التقييم أو حفظ PDF")}</button>
       <a href="{route(lang,'roadmap')}" target="_blank" rel="noopener">{t("Plan the next 90 days","خطّط للتسعين يومًا القادمة")}{svg("arrow",15)}</a></div>
    </section></div>'''
