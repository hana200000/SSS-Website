"""Task shortcuts for the bilingual decision guide. The complete list is static."""
from world_art import badge,canvas,solid,LIME,LIGHT,BLUE

def symbol(group):
    if group=='supply':
        box=solid('M10 28 46 11 82 28 46 47Z','white')
        box+=solid('M10 28 46 47V73L10 55Z',LIGHT)
        box+=solid('M46 47 82 28V55L46 73Z',BLUE)
        box+=solid('M23 22 60 40V52L68 47V36L33 17Z',LIME)
        return canvas(box+'<path d="m19 46 11 6"/><path d="m19 53 7 4"/>')
    if group=='tech':
        chip='<path d="M29 8v11M46 8v11M63 8v11M29 61v11M46 61v11M63 61v11M13 25h11M13 40h11M13 55h11M68 25h11M68 40h11M68 55h11" stroke="#99e1cc" stroke-width="4"/>'
        chip+='<rect x="20" y="15" width="52" height="50" rx="7" fill="#f5fffc"/><rect x="28" y="23" width="36" height="34" rx="5" fill="#83dcca"/>'
        return canvas(chip+solid('M46 25Q47 38 60 40Q47 42 46 55Q45 42 32 40Q45 38 46 25Z',LIME))
    return badge({'plan':'compass','source':'brief','contract':'book','performance':'chart'}[group])

def entry(title,ar):
    t=lambda en,ab:ab if ar else en
    items=[
        ('plan','Plan & govern','التخطيط والحوكمة'),
        ('source','Source & negotiate','الطرح والتفاوض'),
        ('supply','Check suppliers','المورّدون والإمداد'),
        ('contract','Manage contracts','إدارة العقود'),
        ('performance','Cost & performance','التكلفة والأداء'),
        ('tech','AI & technology','التقنية والذكاء الاصطناعي')
    ]
    base='/ar/' if ar else '/'
    destinations={'plan':'procurement-journey/','source':'sourcing-studio/','supply':'fieldnotes/supplier-risk/',
                  'contract':'templates/#record-contract','performance':'dashboard/','tech':'compare-software/'}
    tiles=''.join(f'<a href="{base}{destinations[g]}" data-topic="{g}">{symbol(g)}<span>{t(en,ab)}</span></a>' for g,en,ab in items)
    return f'''<section class="ls-hero ls-start"><div class="wrap ls-entrypoint">
        <div class="ls-question">
            <p class="ls-eyebrow">{t("English & Arabic · On-device search","العربية والإنجليزية · بحث على جهازك")}</p>
            <h1>{title}</h1>
            <p>{t("Find the first check to run, the question to ask and the tool to use.",
                  "اعثر على الفحص الذي تبدأ به والسؤال الذي تطرحه والأداة التي تحتاجها.")}</p>
            <form id="ls-match" role="search" hidden>
              <label for="ls-query">{t("What are you deciding?","ما القرار الذي تدرسه؟")}</label>
              <div><input id="ls-query" type="search" dir="auto" autocomplete="off" spellcheck="false" maxlength="250" aria-describedby="ls-local" placeholder="{t("e.g. Renew a contract","مثل تجديد عقد")}">
              <button type="submit" aria-controls="ls-list">{t("Search","ابحث")}</button></div>
              <p id="ls-local">{t("Use general terms. Your question stays on this device.","استخدم عبارات عامة. يبقى سؤالك على هذا الجهاز.")}</p>
              <button type="reset" aria-controls="ls-list">{t("Show all checks","عرض كل الفحوص")}</button>
            </form>
        </div>
        <div id="ls-browse" role="group" aria-labelledby="ls-tasks">
          <p id="ls-tasks">{t("Browse by task","تصفّح حسب المهمة")}</p><div>{tiles}</div>
        </div>
        </div></section>'''
