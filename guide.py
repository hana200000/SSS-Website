"""Bilingual, locally searchable learning paths. Resources are existing public site pages."""
from html import escape
from features.guide_tasks import BUYING, PHRASES

# A role selects a short list of common tasks. A question can find any task.
ROLES = (
    ("buyer", "Buyer", "المشتري", "compare brief scope verify wording lines score allocation packs life negotiate renew invoice reorder expedite reserve spend reconcile local prompt trace charts"),
    ("leader", "Executive", "المسؤول التنفيذي", "return reconcile spend renew risk reserve allocation terms life local charts prompt"),
    ("supplier", "Supplier", "المورّد", "qualify scope negotiate packs terms invoice verify wording prompt skills"),
    ("team", "Team lead", "قائد الفريق", "staff brief spend reconcile improve lines allocation risk score reorder expedite reserve skills trace charts prompt"),
    ("learner", "Learner", "المتعلّم", "begin brief compare score negotiate scope skills prompt charts trace"),
    ("audit", "Auditor", "المدقّق", "trace invoice verify wording spend reconcile risk improve charts prompt"),
)
# Each entry includes a task, matching examples in both languages, a concise answer
# and a sequence of three source links. Keep the first step directly actionable.
TOPICS = {
    **BUYING,
    "prompt": (
        "Use AI on a procurement task", "الذكاء الاصطناعي في المشتريات",
        "chatgpt copilot ai prompt prompts gpt microsoft artificial intelligence ذكاء اصطناعي اوامر برومبت كوبايلوت شات جي بي تي",
        "Try a fictional case first. Ask for the source of each claim, check the numbers and decide what still needs a human review.",
        "ابدأ بحالة افتراضية، واطلب مصدر كل معلومة. راجع الحسابات وحدّد ما يحتاج إلى مراجعة المختص.",
        ("ai/", "Build a prompt", "صمّم أمرًا"),
        ("practice/#guides", "Try the same case in different apps", "طبّق المثال في عدة تطبيقات"),
        ("practice/#clauses", "Check an Arabic and English clause", "راجع بندًا بالعربية والإنجليزية")),
    "trace": (
        "Check for double payment", "التحقق من تكرار السداد",
        "duplicate paid twice payment audit evidence assurance findings controls register checks تدقيق تكرار سداد فاتورة مكررة دفع دفعة مدفوعة دفعتين مرتين ادلة اثبات سجل ضوابط ملاحظات تحقق",
        "Two instructions may lead to just one settlement. Trace each bank entry and verify any refund separately before reporting a balance.",
        "قد ينتهي أمرا دفع بتسوية واحدة. طابق كل حركة بنكية وتحقّق من مبالغ الاسترداد قبل الإبلاغ عن الرصيد.",
        ("audit/#payment","Investigate the example","افحص المثال"),
        ("audit/#register","Open the evidence register","افتح سجل الأدلة"),
        ("audit/#cases","Practice on five more cases","تدرّب على خمس حالات أخرى")),
    "charts": (
        "Explain a performance indicator", "شرح مؤشر أداء",
        "dashboard kpi metrics charts chart graphs graph infographic visualization visualize visualise report indicator excel power bi رسم بياني تقرير بيانات انفوجرافيك مؤشرات اداء مخطط لوحة تقارير بيانية مؤشر",
        "Check which records belong in the calculation. Choose a chart for the decision and show the exact numbers with it.",
        "تحقّق من السجلات الداخلة في الحساب، ثم اختر الرسم المناسب للقرار وأظهر معه الأرقام الدقيقة.",
        ("desk/#kpi","Check the KPI formula","راجع معادلة المؤشر"),
        ("insights/#charts","Choose a chart","اختر رسمًا"),
        ("insights/#posters","Download a visual guide","حمّل دليلًا مرئيًا")),
    "skills": (
        "Build professional skills", "تطوير المهارات المهنية",
        "cips competency skills career profession professional growth promotion مسار كفاءة تدريب مهارات مسارات تطوير مهني مساري قدرات ترقية شهادة وظيفية",
        "Pick a target role. Practice one responsibility using sample data and ask a colleague to check the work against the evidence.",
        "حدّد الدور المستهدف. تدرّب على إحدى مسؤولياته ببيانات افتراضية واطلب من زميل مطابقة النتيجة بالأدلة.",
        ("roadmap/#careers","Choose a role","اختر دورًا"),
        ("academy/","Practice a decision","تدرّب على اتخاذ قرار"),
        ("learn/#career","Create a work sample","أنشئ نموذجًا من عملك")),

    "compare": (
        "Compare offers", "مقارنة العروض",
        "compare offers suppliers quotes bids prices cheaper delivery shipping freight unit quantity equal price cost memo recommendation award word compare two bids مقارنه قارن مقارنة اقارن اختلاف عرض عروض موردين اسعار ارخص تكلفة توصيل شحن نقل كمية مذكرة توصية ترسية عرضين",
        "Use the same quantity and scope. Add delivery for every shipment, then change the quantity to see when the cheaper offer changes.",
        "وحّد الكمية والنطاق وأضف تكلفة التوصيل لكل شحنة. غيّر الكمية لترى متى يتغيّر العرض الأقل تكلفة.",
        ("decision/", "Compare offers and get a Word memo", "قارن العروض وحمّل مذكرة وورد"),
        ("calculators/#bids", "Test the impact of another shipment", "اختبر أثر شحنة إضافية"),
        ("templates/#award", "Review the award template", "راجع نموذج الترسية")),
    "score": (
        "Score price and quality", "تقييم السعر والجودة",
        "score scoring evaluate evaluation bids criteria points price quality weight weighting weighted technical commercial assessment tender تقييم فني فنية تجاري تجارية اقيم مرجحة اوزان جودة وزن نقاط معايير مفاضلة ترجيح",
        "Check mandatory requirements first. Apply the agreed weights to eligible offers, then test whether a small change would alter the ranking.",
        "تحقق من المتطلبات الإلزامية أولًا. طبّق الأوزان المتفق عليها على العروض المؤهّلة واختبر أثر تغييرها على الترتيب.",
        ("lab/#evaluation", "Score the eligible bids", "قيّم العروض المؤهّلة"),
        ("playbooks/#play-technical", "Document the technical review", "وثّق التقييم الفني"),
        ("playbooks/#play-commercial", "Record the commercial review", "سجّل التقييم التجاري")),
    "life": (
        "Compare lifetime costs", "مقارنة تكاليف دورة الحياة",
        "life cycle lifecycle lifetime total ownership tco running operating recurring maintenance residual value disposal npv discount years تكلفة ملكية تملك للملكية اجمالية دورة حياة تشغيل صيانة سنوات خصم قيمة حالية",
        "Compare the same period for both options. Include setup, running costs and disposal, then deduct the value you expect to recover.",
        "قارن الخيارين على المدة نفسها. أضف تكاليف التجهيز والتشغيل والتخلص من الأصل، ثم اطرح قيمة إعادة البيع المتوقعة.",
        ("lab/#cost", "Compare life-cycle costs", "قارن تكاليف دورة الحياة"),
        ("calculators/#tco", "Test a different service life", "اختبر أثر تغيير العمر التشغيلي"),
        ("playbooks/#play-business-case", "Explain the investment", "وثّق مبررات الاستثمار")),
    "scope": (
        "Prepare a tender", "إعداد وثائق المنافسة",
        "rfp rfq sow request proposal quotation specifications specification tender write template download excel scope documents مناقصة منافسة نطاق عمل كراسة شروط مواصفات نموذج نماذج مستندات طلب تقديم تسعير اكسل",
        "Describe the outcome and how you will accept the work. Ask every supplier to price the same scope and list exclusions separately.",
        "حدّد النتيجة المطلوبة ومعايير قبول العمل. اطلب من جميع المورّدين تسعير النطاق نفسه وبيان الاستثناءات بشكل منفصل.",
        ("templates/#scope", "Draft the scope of work", "اكتب نطاق العمل"),
        ("templates/#rfp", "Prepare a request for proposals", "أعدّ طلب تقديم العروض"),
        ("templates/#rfq", "Prepare a request for quotations", "أعدّ طلب عروض الأسعار")),
    "renew": (
        "Review a contract renewal", "مراجعة تجديد عقد",
        "contracts contract renew renewal expiry notice expires expire switch extension renegotiate retender performance sla kpi penalties maintenance switching تجديد نجدد اجدد عقد عقود اداء اتفاقية مؤشرات خدمة نمدد امدد نبدل اشعار تلقائي انتهاء تمديد اعادة طرح",
        "Compare renewal, renegotiation and switching on the same basis. Check repeat failures and the cost of moving to a new supplier.",
        "قارن التجديد وإعادة التفاوض وتغيير المورّد على أساس موحّد. راجع الأعطال المتكررة وتكلفة الانتقال إلى مورّد آخر.",
        ("renewal-memo/", "Test notice dates and switching costs", "اختبر مواعيد الإشعار وتكلفة تغيير المورّد"),
        ("templates/#performance", "Check supplier performance", "راجع أداء المورّد"),
        ("playbooks/#play-contract", "Plan contract management", "خطّط لإدارة العقد")),
    "negotiate": (
        "Practice a negotiation", "التدرّب على التفاوض",
        "negotiate negotiations negotiation concession concessions counteroffer bargaining practice discount تفاوض اتفاوض مفاوضات مضاد تنازلات تدريب صفقة",
        "Choose what you can trade and what you need in return. Recalculate the whole offer if a concession changes delivery or payment terms.",
        "حدّد ما يمكنك تقديمه وما تطلبه في المقابل. أعد حساب التكلفة الكاملة إذا تغيّرت شروط التسليم أو السداد.",
        ("learn/#negotiation", "Practice a negotiation", "تدرّب على التفاوض"),
        ("playbooks/#play-negotiation", "Plan your concessions", "خطّط لتنازلاتك"),
        ("calculators/#terms", "Value a change in payment terms", "احسب أثر تغيير شروط السداد")),
    "local": (
        "Understand local content", "فهم المحتوى المحلي",
        "local content saudi localisation localization domestic contribution محتوى محلي محلية مساهمة توطين نسبة سعودي وطنية",
        "Separate the invoice total from the amount supported by evidence. Use the calculator as an illustration and confirm the applicable rules for your tender.",
        "ميّز بين إجمالي الفاتورة والمبلغ الذي تؤيده المستندات. استخدم الحاسبة للتوضيح وراجع القواعد المعتمدة لمنافستك.",
        ("calculators/#local-content", "Explore the illustrative calculation", "جرّب الحساب التوضيحي"),
        ("value/#local", "Examine local impact", "راجع الأثر المحلي"),
        ("desk/#saudi", "Check official Saudi sources", "راجع المصادر السعودية الرسمية")),
    "return": (
        "Explain savings and return", "شرح الوفورات والعائد",
        "return roi investment savings saved baseline reduction profit benefits business case justify impact عائد استثمار مبررات وفورات توفير ارباح ربح فائدة اساسي",
        "Agree on a baseline and subtract implementation costs. Show when the benefit begins and who will verify it.",
        "اتفق على خط أساس واطرح تكاليف التنفيذ. حدّد متى تبدأ المنفعة ومن سيتحقّق منها.",
        ("calculators/#savings", "Calculate savings", "احسب الوفورات"),
        ("calculators/#roi", "Test the return on investment", "اختبر العائد على الاستثمار"),
        ("playbooks/#play-business-case", "Draft a business case", "أعدّ مبررات الاستثمار")),
    "risk": (
        "Assess supply risk", "تقييم مخاطر الإمداد",
        "risk manage management disruption exposure continuity resilience interruption likelihood delay mitigate shortage risks خطر ادارة مخاطر انقطاع استمرارية توريد امداد تاخير تعطل",
        "Identify what could interrupt supply. Estimate its likelihood and impact, agree on a response and assign an owner.",
        "حدّد ما قد يعطّل الإمداد. قدّر احتمال وقوعه وأثره، واتفق على إجراء للتعامل معه وعيّن مسؤولًا عنه.",
        ("calculators/#risk", "Estimate risk exposure", "قدّر حجم التعرّض للمخاطر"),
        ("value/#continuity", "Test continuity assumptions", "اختبر افتراضات الاستمرارية"),
        ("playbooks/#play-risk", "Record actions and owners", "وثّق الإجراءات والمسؤوليات")),
    "terms": (
        "Check payment terms", "مراجعة شروط الدفع",
        "payment terms cash flow liquidity credit days financing working capital period longer discount سداد دفع شروط اجل سيولة نقد تدفق نقدي تمويل ايام مهلة",
        "Compare the value of extra payment days with any price increase. Use a consistent financing rate and keep timing benefits separate from price savings.",
        "قارن قيمة تمديد مهلة السداد بأي زيادة في السعر. وحّد معدل التمويل وافصل أثر توقيت الدفع عن وفورات السعر.",
        ("calculators/#terms", "Compare payment terms", "قارن شروط السداد"),
        ("value/#cash", "Check the cash impact", "راجع أثر القرار على السيولة"),
        ("playbooks/#play-negotiation", "Prepare to negotiate", "استعدّ للتفاوض")),
    "qualify": (
        "Decide whether to bid", "تحديد جدوى المشاركة",
        "qualify qualification bidder eligibility submit opportunity bid pqq supplier registration tender chance requirements تأهيل اهلية شروط مشاركة نشارك اشترك مسبق فرصة عطاء تقديم مؤهل تسجيل",
        "Check each mandatory requirement against the evidence you have. Estimate the cost of delivery before committing to a price.",
        "طابق كل شرط إلزامي مع الأدلة المتوفرة لديك. قدّر تكلفة التنفيذ قبل الالتزام بسعر.",
        ("playbooks/#play-pqq", "Check qualification evidence", "تحقّق من أدلة التأهيل"),
        ("calculators/#should-cost", "Estimate the cost to deliver", "قدّر تكلفة التنفيذ"),
        ("learn/#negotiation", "Practice a negotiation", "تدرّب على التفاوض")),
    "staff": (
        "Estimate team capacity", "تقدير احتياج الفريق",
        "team staffing size workload headcount capacity staff people hire employees hours hiring fte فريق حجم موظفين موظف فريقي توظيف عدد موارد احتياج ساعات عبء طاقة",
        "Group work by complexity. Estimate the hours per request, then compare total demand with the team's available time.",
        "صنّف الطلبات حسب تعقيدها. قدّر ساعات العمل لكل طلب وقارن إجمالي الساعات المطلوبة بالوقت المتاح للفريق.",
        ("staffing/", "Estimate staffing needs", "قدّر احتياجك من الموظفين"),
        ("calculators/#productivity", "Review productivity", "راجع الإنتاجية"),
        ("playbooks/#play-raci", "Assign responsibilities", "وزّع المسؤوليات")),
    "improve": (
        "Improve procurement practice", "تطوير ممارسات المشتريات",
        "maturity improve improvement improving governance assess processes policy capability compliance نضج حوكمة فجوات امتثال سياسات اجراءات احسن تحسين تطوير قدرات",
        "Pick a recurring problem and gather evidence of where it happens. Assign one improvement and decide how to measure it.",
        "حدّد مشكلة متكررة واجمع أدلة توضّح موضعها. كلّف شخصًا بإجراء تحسين واحد واتفق على طريقة قياسه.",
        ("assessment/", "Assess procurement maturity", "قيّم نضج المشتريات"),
        ("roadmap/#assessment", "Build a 90-day plan", "أعدّ خطة لتسعين يومًا"),
        ("playbooks/#play-dashboard", "Track progress", "تابع التقدم")),
    "begin": (
        "Learn the basics", "تعلّم الأساسيات",
        "learn beginner basics start process vocabulary definition meaning dictionary gloss glossary purchasing stages course training ابدأ ابدا مبتدئ تعلم تعريف معنى مصطلح قاموس مصطلحات مراحل اساسيات شراء",
        "Follow one purchase from the initial need to delivery. Look up unfamiliar terms, then test your judgment with a practice case.",
        "تتبّع عملية شراء واحدة من تحديد الحاجة إلى التسليم. راجع المصطلحات الجديدة ثم اختبر قرارك في حالة تدريبية.",
        ("learn/#lifecycle", "Follow a purchase", "تتبّع عملية شراء"),
        ("dictionary/", "Look up a term", "ابحث عن مصطلح"),
        ("academy/", "Try a practice case", "جرّب حالة تدريبية")),
}


def render(ar: bool) -> str:
    def t(en, arabic):
        return escape(arabic if ar else en)
    root = "/ar/" if ar else "/"
    roles = "".join(f'<option value="{key}" data-topics="{ids}">{t(en, arabic)}</option>'
                    for key, en, arabic, ids in ROLES)
    paths = []
    for key, (en, arabic, keywords, advice, advice_ar, *steps) in TOPICS.items():
        links = "".join(f'<li><a href="{root}{url}">{t(label, label_ar)}</a></li>'
                        for url, label, label_ar in steps)
        paths.append(f'<template data-key="{key}" data-words="{escape(keywords)}" data-phrases="{escape(PHRASES.get(key, ""))}">'
                     f'<h3>{t(en, arabic)}</h3><p>{t(advice, advice_ar)}</p><ol>{links}</ol></template>')
    return f'''<section id="guide" class="wrap" aria-labelledby="guide-title">
<h2 id="guide-title">{t("Find a procurement tool", "اختر الأداة المناسبة")}</h2>
<div class="guide-basic"><a href="{root}decision/">{t("Compare offers", "قارن العروض")}</a>
<a href="{root}templates/">{t("Browse templates", "تصفّح النماذج")}</a>
<a href="{root}learn/">{t("Practice a skill", "تدرّب على مهارة")}</a></div>
<div class="guide-grid" hidden>
<div class="guide-choices">
<div class="guide-pair">
<label>{t("Your role", "دورك")}<select id="guide-role">{roles}</select></label>
<label>{t("What do you need?", "ماذا تحتاج؟")}<select id="guide-task"></select></label>
</div>
<div class="guide-ask">
<label for="guide-query">{t("Or describe your task", "أو اكتب ما تحتاج إليه")}</label>
<div><input id="guide-query" dir="auto" type="text" maxlength="180" autocomplete="off" spellcheck="false" autocapitalize="off" aria-describedby="guide-note" placeholder="{t("Should we renew our contract?", "هل نجدّد العقد؟")}">
<button type="button" id="guide-find">{t("Find", "ابحث")}</button></div>
<p id="guide-note">{t("English or Arabic. This device matches your words to a guide. Leave out names and prices.", "اكتب بالعربية أو الإنجليزية. يبحث جهازك عن دليل يناسب كلماتك. تجنّب ذكر الأسماء والأسعار.")}</p>
</div></div>
<div class="guide-panel">
<p id="guide-status" role="status" aria-atomic="true"></p>
<div id="guide-result" tabindex="-1" role="group" aria-labelledby="guide-status"></div>
<div id="guide-help" hidden><a href="{root}toolkit/">{t("Browse all tools","تصفّح جميع الأدوات")}</a>
<a href="{root}advisory/">{t("Explore advisory services", "تعرّف على الخدمات الاستشارية")}</a></div>
</div></div>
{"".join(paths)}
</section>'''
