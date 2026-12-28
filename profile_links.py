"""Add the owner's public X identity without loading an external feed or tracking script."""
import json
import re

HANDLE = 'A_AlSheraim666'
URL = 'https://x.com/' + HANDLE
LINKEDIN = 'https://www.linkedin.com/in/abdulmajeed-alsheraim/'
IDENTITY = 'https://ss-sphere.com/#person'
LOGO = ('<svg class="ic" aria-hidden="true" focusable="false" width="17" height="17" '
        'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">'
        '<path d="M3 3h5.4L21 21h-5.4zM3 21l7.4-8.4M13.6 10.4 20.4 3"/></svg>')
HANDLE_TEXT = '<bdi dir="ltr">@' + HANDLE + '</bdi>'


def profile_metadata(match):
    # Keep unrelated structured data intact, including organisations and release metadata.
    data=json.loads(match[1])
    persons=[obj for obj in data.get('@graph',[]) if obj.get('@type')=='Person' and obj.get('@id')==IDENTITY]
    if not persons:
        return match[0]
    if len(persons)!=1 or LINKEDIN not in persons[0].get('sameAs',[]):
        raise ValueError('Unexpected person identity')
    prior=persons[0]['sameAs']
    if URL in prior:
        raise ValueError('Duplicate X identity')
    old=json.dumps(prior,ensure_ascii=False,separators=(',',':'))
    if match[0].count(old)!=1:
        raise ValueError('Unexpected sameAs format')
    return match[0].replace(old,json.dumps(prior+[URL],separators=(',',':')))


def add_after_linkedin(area,extra):
    start=area.index('<a href="'+LINKEDIN+'"')
    pos=area.index('</a>',start)+4
    return area[:pos]+extra+area[pos:]


def render(s,key,ar):
    if URL in s:
        raise ValueError('X link already present')
    s=re.sub(r'<script type="application/ld\+json">(.*?)</script>',profile_metadata,s,flags=re.S)
    start=f'<a href="{URL}" rel="external noreferrer"'
    label=('Follow on X','تابعني على إكس')[ar]
    body,foot=s.split('<footer>',1)
    foot=add_after_linkedin(foot,start+' class="textlink">'+LOGO+label+'</a>')
    if key=='about':
        anchor='<meta name="twitter:card" content="summary_large_image">'
        if body.count(anchor)!=1:
            raise ValueError('Profile card expected')
        body=body.replace(anchor,anchor+f'<meta name="twitter:creator" content="@{HANDLE}">')
        name=('X profile','حسابي على إكس')[ar]
        body=add_after_linkedin(body,start+f' class="cv-link" aria-label="{name} · @{HANDLE}">'+LOGO+HANDLE_TEXT+'</a>')
    if key=='contact':
        body=add_after_linkedin(body,'<p>'+start+f' class="textlink" aria-label="{label} · @{HANDLE}">'+LOGO+HANDLE_TEXT+'</a></p>')
    return body+'<footer>'+foot
