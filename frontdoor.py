"""Task navigation, connected teaching materials and reusable calls to action."""
import re
from studio_site import icon
from features import examples

def frontpage(s,root,ar):
    def t(en,arabic):
        return arabic if ar else en
    headline=t('Do the two clauses promise the same thing?','هل ينصّ البندان على الالتزام نفسه؟')
    left='<p lang="en" dir="ltr">The supplier <mark>must deliver</mark> 300 kits <mark>by day 10</mark>.</p>'
    right='<p lang="ar" dir="rtl"><mark>يجوز</mark> للمورّد <mark>إرسال</mark> ٣٠٠ طقم <mark>في اليوم الثاني عشر</mark>.</p>'
    challenge=f"""<section class="sp-invite" id="explore" aria-labelledby="invite-head"><div class="wrap">
      <div><p class="sp-kicker">{icon('ai')}{t('AI Studio','استوديو الذكاء الاصطناعي')}</p>
      <h2 id="invite-head">{headline}</h2>
      <p>{t('Read the highlighted words first. Then check what an AI review should catch before you send a clarification.','اقرأ الكلمات المظلّلة، ثم اكتشف ما ينبغي أن ترصده المراجعة بالذكاء الاصطناعي قبل إرسال طلب الاستيضاح.')}</p>
      <div class="sp-ways"><a href="{root}practice/#clauses">{t('Spot the differences','اكتشف الفروق')}</a>
      <a href="{root}ai/#prompts">{t('Explore 24 prompts','تصفّح ٢٤ أمرًا')}</a></div></div>
      <div class="sp-sheet"><div><b>{t('Delivery terms','شروط التسليم')}</b><span>{t('Fictional example','مثال افتراضي')}</span></div>
      {right+left if ar else left+right}</div>
    </div></section>"""
    home='''<section class="profile8">'''
    if s.count(home)!=1:raise ValueError('Missing homepage adviser')
    s=s.replace(home,challenge+home)
    # Preserve the ship, bookshelf and all editorial sections. Replace the overlapping second tool directory.
    services=(
      ('audit','audit/#payment','Was the invoice paid twice?','هل سُدّدت الفاتورة مرتين؟','Follow two payment instructions and find out how much is still due.','تتبّع أمرَي دفع وحدّد المبلغ الذي لا يزال مستحقًا.'),
      ('roadmap','roadmap/','Where should the team start?','من أين يبدأ الفريق؟','Compare current and target capabilities and take away a 90-day plan.','قارن مستوى فريقك بالمستوى المستهدف وأعدّ خطة لتسعين يومًا.'),
      ('insights','insights/','Which chart tells the story?','أيّ رسم يوضّح النتيجة؟','Choose a chart, inspect its data or print a guide for your team.','اختر رسمًا وراجع بياناته أو اطبع دليلًا لفريقك.'),
      ('practice','practice/','How can AI help with a bid?','كيف يساعدك الذكاء الاصطناعي في مراجعة عرض؟','Work through the same purchase in ChatGPT and seven Microsoft apps.','طبّق مثال شراء واحدًا في ChatGPT وسبعة تطبيقات من مايكروسوفت.'),
      ('desk','desk/','What does a KPI measure?','ماذا يقيس مؤشر الأداء؟','Check the calculation, its limits and the evidence you need.','تحقّق من طريقة الحساب وحدود المؤشر والأدلة المطلوبة.'),
      ('ai','learn/#lifecycle','What comes after the RFQ?','ما الخطوة التالية لطلب عرض السعر؟','Follow one order from the first request to receipt and review.','تتبّع الطلب من تحديد الاحتياج إلى الاستلام والمراجعة.'),
    )
    grid=''.join(f'<a href="{root}{url}">{icon(k)}<h3>{t(a,b)}</h3><p>{t(c,d)}</p></a>' for k,url,a,b,c,d in services)
    block=f"""<section class="sp-index" aria-labelledby="sp-question"><div class="wrap">
     <div><h2 id="sp-question">{t('What do you need to decide?','ما القرار الذي تحتاج إلى اتخاذه؟')}</h2>
     <a href="{root}hub/#guide">{t('Find a tool by role','اختر أداة حسب دورك')}</a></div>
     <div class="sp-directory">{grid}</div></div></section>"""
    s=re.sub(r'<section class="band13">.*?</section>',block,s,count=1,flags=re.S)
    # Keep the advisory profile after the learning and publication previews.
    profile=re.search(r'<section class="profile8">.*?</section>',s,re.S)[0]
    if '<div class="close9">' in s:
        s=s.replace(profile,'').replace('<div class="close9">',profile+'<div class="close9">')
    return s

def connect(s,prefix,route,ar):
    from studio_site import PAGES
    t=lambda en,arabic:arabic if ar else en
    local=route[len(prefix):].strip('/')
    if not local:s=frontpage(s,prefix,ar)
    s=examples.add(s,local,prefix,ar)
    if local=='privacy':
        title=t('<h2>Procurement assistant</h2>','<h2>مساعد المشتريات</h2>')
        intro=t('AI practice and worksheets','تمارين الذكاء الاصطناعي وأوراق العمل')
        disclosure=t('The prompt builder uses examples stored on this site. It does not send material to an AI service. Anything you paste into another service is subject to its own terms. The team roadmap can retain drafts in this tab. Clear the plan on a shared device. The sourcing brief, split order, quote checks, invoice matching, spend analysis, renewal planner and audit register run in this tab. When you select a worksheet or working copy, your browser reads it locally. These tools do not upload your file or send your entries. Downloads are unencrypted. Keep sensitive data out of practice exercises and protect your files.',
        'يستخدم منشئ الأوامر أمثلة من هذا الموقع ولا يرسل أي محتوى إلى خدمات الذكاء الاصطناعي. يخضع ما تلصقه في خدمة أخرى لشروطها. قد تُحفظ مسودة خطة الفريق في هذه التبويبة، لذا امسح الخطة عند استخدام جهاز مشترك. تعمل أدوات موجز التوريد وتوزيع الطلب ومراجعة العروض ومطابقة الفواتير وتحليل الإنفاق وتخطيط التجديد وسجل التدقيق في علامة التبويب هذه. يقرأ متصفّحك جدول البيانات أو نسخة العمل التي تختارها على جهازك. لا ترفع هذه الأدوات الملف ولا ترسل مدخلاتك. الملفات التي تنزّلها غير مشفّرة. تجنّب البيانات الحساسة في التمارين واحمِ ملفاتك.')
        s=s.replace(title,f'<h2>{intro}</h2><p>{disclosure}</p>'+title)
    if local=='learn':
        for n,slug in enumerate(['scope','rfi','weights','rfq','compare','negotiation','mobilize','audit'],1):
            cta=t('Practice with AI','تدرّب بالذكاء الاصطناعي')
            s=re.sub(fr'(<article id="stage-{n}".*?)(</article>)',lambda m:m[1]+f'<a class="lgoto sp-learning" href="{prefix}ai/#job-{slug}">{cta}</a>'+m[2],s,count=1,flags=re.S)
    choices={
     'learn':('ai','practice','insights'),
     'hub':('ai','audit','roadmap','desk'),
     'books':('audit','insights#posters','roadmap'),
     'assessment':('roadmap','audit','desk#kpi'),
     'templates':('brief','ai','audit#register'),
     'workbooks':('desk','roadmap','audit#register'),
     'library':('ai','audit','insights#posters','desk#saudi'),
     'toolkit':('ai','audit','roadmap','insights'),
     'playbooks':('practice','insights','desk'),
     'careers':('roadmap#careers','practice','ai'),
     'academy':('practice','audit#cases','ai'),
     'calculators':('desk#calculate','roadmap','insights'),
     'industries':('desk#buying','practice','desk#technology')
    }
    if local in choices:
        short={'ai':t('AI Studio','استوديو الأوامر'),'insights#posters':t('Visual guides','أدلة مرئية'),'roadmap#careers':t('Skill paths','مسارات المهارات'),'audit#cases':t('Audit cases','حالات تدقيق'),'audit#register':t('Evidence register','سجل الأدلة'),'roadmap':t('90-day plan','خطة تسعين يومًا'),'audit':t('Audit Center','مركز التدقيق'),'insights':t('Chart finder','اختيار الرسم'),'desk#kpi':t('KPI library','مكتبة المؤشرات'),'desk#buying':t('Buying AI','شراء خدمات الذكاء الاصطناعي'),'desk#calculate':t('Supplier concentration','تركّز الإنفاق'),'desk#saudi':t('Saudi resources','مراجع سعودية'),'desk#technology':t('Technology map','خريطة التقنيات'),'practice':t('AI walkthroughs','تطبيقات عملية للذكاء الاصطناعي')}
        links=''
        for url in choices[local]:
            slug,_,frag=url.partition('#')
            links+=f'<a href="{prefix}{slug}/'+(('#'+frag) if frag else '')+f'">{icon(slug)}{short.get(url,PAGES[slug][0][ar])}</a>'
        strip=f'<nav class="sp-cross" aria-label="{t("Related resources","موارد ذات صلة")}">{links}</nav>'
        marker={'hub':'<section class="pathways13 wrap">','library':'<section class="wrap library">','toolkit':'<div class="wrap kit-shell">','assessment':'<div id="pa"','playbooks':'<div class="wrap pb13"','learn':'<section class="lchapter" id="prompts"','books':'<div class="collection"','academy':'<section class="wrap closing">','workbooks':'<div class="v3-collection">'}.get(local,'</main>')
        if marker not in s:marker='</main>'
        s=s.replace(marker,strip+marker,1)
    start,f=s.split('<nav id="footer-nav6"',1)
    target=f'<a href="{prefix}decision/">'
    extra=''.join(f'<a href="{prefix}{k}/">{label}</a>' for k,label in [('ai',t('AI Studio','استوديو الأوامر')),('audit',t('Audit Center','مركز التدقيق')),('roadmap',t('Development plan','خطة التطوير'))])
    return start+'<nav id="footer-nav6"'+f.replace(target,extra+target,1)
