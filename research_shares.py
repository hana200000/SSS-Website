"""Render localized social preview cards with the live site's own type, mark and photography."""
import base64
from research import KEYS,ROOT,info
from html import escape as e
from playwright.sync_api import sync_playwright
def uri(path,mime):
 return 'data:'+mime+';base64,'+base64.b64encode(path.read_bytes()).decode('ascii')
if __name__=='__main__':
 assets=ROOT/'ss-public'/'assets'
 logo=uri(assets/'identity/SS-Sphere-Header.svg','image/svg+xml')
 with sync_playwright() as pw:
  browser=pw.chromium.launch()
  page=browser.new_page(viewport={'width':1200,'height':630})
  page.route('**/*',lambda r:r.abort())
  for lang in ('en','ar'):
   ar=lang=='ar'
   font=uri(assets/'identity'/('Noto-Sans-Arabic-Bold.woff2' if ar else 'DM-Sans-Bold.woff2'),'font/woff2')
   for i,key in enumerate(KEYS):
    shot=['voyage','assembly','sunrise','voyage','assembly','voyage','sunrise'][i]
    photo=uri(ROOT/'photos'/(shot+'-1100.webp'),'image/webp')
    title=e(info(lang,key)['title'])
    page.set_content(f'''<!DOCTYPE html><html lang="{lang}" dir="{'rtl' if ar else 'ltr'}"><meta charset="utf-8"><style>
    @font-face{{font-family:brand;src:url({font})}}body{{margin:0;font:26px/1.5 brand;color:#092d40}}section{{height:624px;display:grid;grid-template-columns:57% 43%;background:#f5faf9;border-bottom:6px solid #82b40f}}article{{padding:55px 52px;display:flex;align-items:start;flex-direction:column;justify-content:space-between}}img{{width:228px}}h1{{font:normal {46 if ar else 53}px/{1.55 if ar else 1.13} brand;margin:0;text-wrap:balance}}span{{color:#006754}}aside{{background:url({photo}) 78% center / cover;{'transform:scaleX(-1)' if ar else ''}}}
    </style><section><article><img alt="" src="{logo}"><h1>{title}</h1><span>{"عبدالمجيد آل شريم" if ar else "Abdulmajeed Al Sheraim"}</span></article><aside></aside></section></html>''')
    page.evaluate('document.fonts.ready')
    assert page.evaluate('document.documentElement.scrollHeight===630 && document.querySelector("article").scrollWidth<=684'),key
    page.screenshot(path=ROOT/'cards'/('research-'+lang+'-'+key.split('/')[-1]+'.jpg'),type='jpeg',quality=88)
  browser.close()
