"""Build the bilingual, direct-delivery form only on the two contact pages."""
from pathlib import Path

MAIL = 'abdulmajeed@ss-sphere.com'
ENDPOINT = 'https://formsubmit.co/ajax/' + MAIL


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
    script = once(script, "const valid=!!f.value.trim() && f.validity.valid;",
                  "const valid=!!f.value.trim() && f.validity.valid && "
                  "(f.type !== 'email' || f.value.split('@').pop().includes('.'));")
    (paired / 'contact.js').write_text(script, encoding='utf-8')

    # The old language switch used requestSubmit to refresh a local preview.
    # A switch can now only copy values and the last response status.
    bridge = (paired / 'bridge.js').read_text(encoding='utf-8')
    bridge = once(bridge, "const draft = document.getElementById('draft6')?.hidden===false;",
                  "const result = document.getElementById('feedback')?.dataset.state;")
    bridge = once(bridge, "if(draft) document.getElementById('inquiry')?.requestSubmit();",
                  "if(result) active.showInquiryStatus?.(result);")
    bridge = once(bridge, "if(!pending) change(link);",
                  "if(!pending && !document.querySelector('#inquiry[aria-busy=true]')) change(link);")
    (paired / 'contact-bridge.js').write_text(bridge, encoding='utf-8')

    headers = root / '_headers'
    policy = headers.read_text(encoding='utf-8')
    policy = once(policy, "connect-src 'self';", f"connect-src 'self' {ENDPOINT};")
    headers.write_text(policy, encoding='utf-8')

    for ar in (False, True):
        folder = root / 'ar' if ar else root
        path = folder / 'contact' / 'index.html'
        html = path.read_text(encoding='utf-8')
        html = once(html, '/assets/paired/site.js', '/assets/paired/contact.js')
        html = once(html, '/assets/paired/bridge.js', '/assets/paired/contact-bridge.js')
        html = once(html, '<script src="/assets/inquiry.js" defer></script>', '')
        html = once(html, f'data-mode="draft" data-mail="{MAIL}"', f'data-endpoint="{ENDPOINT}"')
        notice = ('تصل رسالتك إلى بريدي مباشرةً عبر خدمة <bdi>FormSubmit</bdi> التي تحتفظ ببيانات النموذج لمدة 30 يومًا.'
                  if ar else 'FormSubmit delivers your inquiry directly to my inbox and keeps a copy for 30 days.')
        html = replace_range(html, '<p id="notice">', '<a href=', f'<p id="notice">{notice} ')
        label = 'إرسال الاستفسار' if ar else 'Send inquiry'
        html = replace_range(html, '<button type="submit" disabled id="preview-inquiry"', '</form>', f'''
 <div hidden><label for="website">Website</label>
 <input id="website" name="_honey" tabindex="-1" autocomplete="off"></div>
 <button type="submit" disabled id="send-inquiry" class="btn" aria-describedby="notice">{label}</button>''')
        # A status inside an aria-busy form may not be announced until it is idle.
        html = once(html, '</form>', '</form><div role="status" aria-atomic="true" tabindex="-1" id="feedback"></div>')
        path.write_text(html, encoding='utf-8')

        path = folder / 'privacy' / 'index.html'
        html = path.read_text(encoding='utf-8')
        title = 'إرسال الاستفسار' if ar else 'Sending an inquiry'
        policy = ('عندما تضغط على «إرسال الاستفسار»، يرسل الموقع اسمك وبريدك الإلكتروني والموضوع والرسالة واسم الجهة إن أدخلته إلى خدمة <bdi>FormSubmit</bdi> لتوصيلها إلى بريدي المهني. تحتفظ الخدمة بنسخة لمدة 30 يومًا. وتسري على المراسلات في بريدي مدة الاحتفاظ الموضّحة أدناه. يمكنك مراسلتي مباشرةً دون استخدام النموذج.'
                  if ar else 'When you select “Send inquiry,” the site sends your name, email address, topic, message and optional organization to FormSubmit for delivery to my business mailbox. FormSubmit keeps a copy for 30 days. The retention period below applies to correspondence in my mailbox. You can also email me directly without using the form.')
        html = replace_range(html, f'<h2>{title}</h2><p>', '</p>', f'<h2>{title}</h2><p>{policy}')
        path.write_text(html, encoding='utf-8')
