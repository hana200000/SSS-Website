"""Build the bilingual, direct-delivery form only on the two contact pages."""
from pathlib import Path
from features import help_pages

MAIL = 'abdulmajeed@ss-sphere.com'
ENDPOINT = 'https://formsubmit.co/ajax/' + MAIL


def email_guide(ar):
    """Noninteractive help in the reserved form area while the enhancement is unavailable."""
    if ar:
        return '''<section class="email-guide" aria-labelledby="email-how">
<div><h2 id="email-how">ماذا أكتب في رسالتي؟</h2>
<p>تكفي بضعة أسطر للبدء.</p></div>
<ul><li>ما القرار الذي تعمل عليه أو المهارة التي تريد تعلّمها؟</li>
<li>متى تحتاج إلى الإجابة؟</li>
<li>ما الذي تودّ منّي مراجعته؟</li></ul>
<div class="email-example"><h3>مثال</h3>
<p>«استوفى مورّدان متطلباتنا. هل يمكنك مساعدتنا في مقارنة مخاطر التسليم قبل اجتماع الثلاثاء؟»</p></div>
<p class="email-privacy">تجنّب ذكر أسماء المورّدين وقيم العروض وإرفاق المستندات السرّية.</p>
</section>'''
    return '''<section class="email-guide" aria-labelledby="email-how">
<div><h2 id="email-how">What to include in your email</h2>
<p>A few lines are enough to start.</p></div>
<ul><li>What do you need to decide or learn?</li>
<li>When do you need an answer?</li>
<li>What would you like me to review?</li></ul>
<div class="email-example"><h3>Example</h3>
<p>“Two suppliers meet our requirements. Can you help us compare delivery risks before Tuesday’s review?”</p></div>
<p class="email-privacy">Leave out supplier names, bid values and confidential documents.</p>
</section>'''


def once(source, old, new):
    if source.count(old) != 1:
        raise ValueError('Contact template changed near ' + old[:48])
    return source.replace(old, new)


def replace_range(source, start, end, replacement):
    left = source.index(start)
    right = source.index(end, left)
    return once(source, source[left:right], replacement)


def apply(root):
    # Preserve the shared navigation, topic prompts and localized validation.
    # Give the new form its own assets so cached draft handlers never bind to it.
    paired = root / 'assets' / 'paired'
    script = (paired / 'site.js').read_text(encoding='utf-8')
    handler = Path(__file__).with_name('contact.js').read_text(encoding='utf-8')
    script = replace_range(script, "    const sample=$('draft6');",
                           "    $('preview-inquiry').disabled=false;", handler)
    script = once(script, "    $('preview-inquiry').disabled=false;", "    submit.disabled=false;")
    # Distinguish recruiting Abdulmajeed from engaging him as a hiring adviser.
    script = once(script, "      recruitment:t(", """      leadership:t("For a CPO or other leadership role, you can share the mandate, reporting line and location. Leave out confidential details and candidate documents.","يمكنك توضيح نطاق المسؤولية والارتباط التنظيمي ومقر العمل، دون ذكر معلومات سرية أو إرفاق مستندات تخص المرشحين."),
      recruitment:t(""")
    # On an in-place language switch re-create only an untouched book prompt.
    # A visitor's own text (including an intentional deletion) takes priority.
    script = once(script, "const title=qs.get('book');",
                  "const title=lifetime.publication?.id ?? qs.get('book');")
    script = once(script, "let autoMessage='';", """let autoMessage=lifetime.publication?.automatic===false ? null : '';
    if(lifetime.publication?.automatic)message.value='';
    lifetime.getPublication=()=>hasBook ? {id:title, automatic:message.value===autoMessage} : null;""")
    script = once(script, "const valid=!!f.value.trim() && f.validity.valid;",
                  r"const valid=/[^\s\p{Default_Ignorable_Code_Point}\p{M}\p{Cc}\u0640]/u.test(f.value) && f.validity.valid && "
                  "(f.type !== 'email' || f.value.split('@').pop().includes('.'));")
    (paired / 'contact.js').write_text(script, encoding='utf-8', newline='\n')
    (root / 'assets/contact.css').write_bytes(Path(__file__).with_suffix('.css').read_bytes())

    # The old language switch used requestSubmit to refresh a local preview.
    # A switch can now only copy values and the last response status.
    bridge = (paired / 'bridge.js').read_text(encoding='utf-8')
    bridge = once(bridge, "const draft = document.getElementById('draft6')?.hidden===false;",
                  """const result = document.getElementById('feedback')?.dataset.state;
      const publication = active.getPublication?.();""")
    bridge = once(bridge, "active=makeScope(true);",
                  "active=makeScope(true);\n      active.publication=publication;")
    bridge = once(bridge, "if(draft) document.getElementById('inquiry')?.requestSubmit();",
                  "if(result) active.showInquiryStatus?.(result);")
    bridge = once(bridge, "if(!pending) change(link);",
                  "if(!pending && !document.querySelector('#inquiry[aria-busy=true]')) change(link);")
    (paired / 'contact-bridge.js').write_text(bridge, encoding='utf-8', newline='\n')

    headers = root / '_headers'
    policy = headers.read_text(encoding='utf-8')
    policy = once(policy, "connect-src 'self';", f"connect-src 'self' {ENDPOINT};")
    headers.write_text(policy, encoding='utf-8', newline='\n')

    for ar in (False, True):
        folder = root / 'ar' if ar else root
        path = folder / 'contact' / 'index.html'
        html = path.read_text(encoding='utf-8')
        role = 'فرصة قيادية لعبدالمجيد' if ar else 'Role for Abdulmajeed'
        marker = '<option value="recruitment">'
        html = once(html, marker, f'<option value="leadership">{role}</option>'+marker)
        html = once(html, '/assets/paired/site.js', '/assets/paired/contact.js')
        html = once(html, '/assets/paired/bridge.js', '/assets/paired/contact-bridge.js')
        html = once(html, '<script src="/assets/inquiry.js" defer></script>', '')
        html = once(html, f'data-mode="draft" data-mail="{MAIL}"', f'data-endpoint="{ENDPOINT}"')
        notice = ('تصل رسالتك إلى بريدي مباشرةً عبر خدمة <bdi>FormSubmit</bdi> التي تحتفظ ببيانات النموذج لمدة 30 يومًا.'
                  if ar else 'FormSubmit delivers your inquiry directly to my inbox and keeps a copy for 30 days.')
        html = replace_range(html, '<p id="notice">', '<a href=', f'<p id="notice">{notice} ')
        # Lead with the visitor's task. Keep the full service disclosure
        # immediately before the control that actually transmits the form.
        intro = ('أنا عبدالمجيد آل شريم. راسلني بالعربية أو الإنجليزية بشأن فرصة قيادية أو قرار شراء أو تدريب لفريقك.'
                 if ar else 'I’m Abdulmajeed Al Sheraim. Write to me in English or Arabic about a leadership opportunity, a procurement decision or training.')
        html = once(html, '</head>', '<link rel="stylesheet" href="/assets/contact.css"></head>')
        email = 'راسلني بالبريد مباشرةً' if ar else 'Email me directly'
        html = once(html, '</h1>', f'''</h1><p>{intro}
 <a class="textlink inquiry-direct" href="mailto:{MAIL}">{email}</a></p>{email_guide(ar)}''')
        html = help_pages.contact_identity(html, ar, once)
        help_pages.accessibility(folder, ar, once)
        start = html.index('<p id="notice">')
        disclosure = html[start:html.index('</p>', start)+4]
        title = 'راجِع الحقول التالية' if ar else 'Check these fields'
        html = once(html, disclosure, f'''<div id="inquiry-errors" hidden>
 <h2>{title}</h2><ul></ul></div>''')
        html = once(html, 'aria-describedby="brief hint"', 'aria-describedby="brief hint message-count"')
        html = once(html, '</textarea>', f'''</textarea>
 <small id="message-count"></small>
 {disclosure}''')
        label = 'إرسال الاستفسار' if ar else 'Send inquiry'
        html = replace_range(html, '<button type="submit" disabled id="preview-inquiry"', '</form>', f'''
 <div hidden><label for="website">Website</label>
 <input id="website" name="_honey" tabindex="-1" autocomplete="off"></div>
 <button type="submit" disabled id="send-inquiry" class="btn" aria-describedby="notice">{label}</button>''')
        # A status inside an aria-busy form may not be announced until it is idle.
        html = once(html, '</form>', '</form><div role="status" aria-atomic="true" tabindex="-1" id="feedback"></div>')
        path.write_text(html, encoding='utf-8', newline='\n')

        path = folder / 'privacy' / 'index.html'
        html = path.read_text(encoding='utf-8')
        title = 'إرسال الاستفسار' if ar else 'Sending an inquiry'
        policy = ('عندما تضغط على «إرسال الاستفسار»، يرسل الموقع اسمك وبريدك الإلكتروني والموضوع والرسالة واسم الجهة إن أدخلته إلى خدمة <bdi>FormSubmit</bdi> لتوصيلها إلى بريدي المهني. تحتفظ الخدمة بنسخة لمدة 30 يومًا. وتسري على المراسلات في بريدي مدة الاحتفاظ الموضّحة أدناه. يمكنك مراسلتي مباشرةً دون استخدام النموذج.'
                  if ar else 'When you select “Send inquiry,” the site sends your name, email address, topic, message and optional organization to FormSubmit for delivery to my business mailbox. FormSubmit keeps a copy for 30 days. The retention period below applies to correspondence in my mailbox. You can also email me directly without using the form.')
        html = replace_range(html, f'<h2>{title}</h2><p>', '</p>', f'<h2>{title}</h2><p>{policy}')
        path.write_text(html, encoding='utf-8', newline='\n')
