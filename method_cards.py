"""Produce share images offline from the same illustrations and typography as the toolkit."""
from methods import KEYS,ROOT,info,mini,TITLE
from research_shares import uri
from html import escape as e
from playwright.sync_api import sync_playwright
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
                title=e(info(lang,key)['title'])
                page.set_content(f'''<!DOCTYPE html><html lang="{lang}" dir="{'rtl' if ar else 'ltr'}"><meta charset="utf-8"><style>
                @font-face{{font-family:brand;src:url({font})}}*{{box-sizing:border-box}}body{{margin:0;font:26px/1.5 brand;color:#092d40}}section{{height:630px;display:grid;grid-template-columns:57% 43%;background:#f8fbfa;border-bottom:8px solid #86b816}}article{{padding:48px 54px;display:flex;align-items:start;flex-direction:column;justify-content:space-between}}img{{width:230px}}h1{{font:normal {48 if ar else 55}px/{1.5 if ar else 1.13} brand;margin:0;text-wrap:balance}}span{{color:#006754}}aside{{position:relative;overflow:hidden;display:grid;place-items:center;background:radial-gradient(circle at 60% 0,#0b5460,#052535 75%)}}aside:after{{content:"";position:absolute;width:550px;height:550px;border:1px solid #ffffff24;border-radius:50%;box-shadow:0 0 0 55px #ffffff05,0 0 0 110px #ffffff05}}svg{{width:410px;height:auto}}small{{display:block;color:#d5f998;position:absolute;bottom:48px;font:22px brand}}</style>
                <section><article><img alt="" src="{logo}"><h1>{title}</h1><span>{"عبدالمجيد آل شريم" if ar else "Abdulmajeed Al Sheraim"}</span></article><aside>{mini(key.split('/')[-1])}<small>{TITLE[ar]}</small></aside></section></html>''')
                page.evaluate('document.fonts.ready')
                assert page.evaluate('document.documentElement.scrollHeight===630 && document.querySelector("article").scrollWidth<=684'),key
                page.screenshot(path=ROOT/'cards'/('method-'+lang+'-'+key.split('/')[-1]+'.jpg'),type='jpeg',quality=89)
        browser.close()
