"""Test enlarged text, actual header hit targets and keyboard dismissal."""
from playwright.sync_api import expect
from check_journeys import main

SIZES = [(320,568),(360,640),(390,844),(768,1024),(844,390),
         (1056,650),(1057,660),(1180,820),(1280,720),(1440,900)]

PROBE = """async () => {
    await document.fonts.ready;
    await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(r))));
    const header = document.querySelector('header');
    const shown = [...header.querySelectorAll('.brand,.sp-entry,.actions a,.actions button,#nav>details>summary')]
        .filter(n=>n.offsetWidth && n.offsetHeight && getComputedStyle(n).visibility==='visible');
    const issues = [];
    if (document.documentElement.scrollWidth>innerWidth+1) issues.push('horizontal scroll');
    shown.forEach((node,i)=>{
        const box=node.getBoundingClientRect();
        const id=node.id||node.className||node.textContent;
        const mid=document.elementFromPoint(box.left+box.width/2,box.top+box.height/2);
        if(!node.contains(mid))issues.push([id,'obstructed']);
        if(box.left< -1 || box.right>document.documentElement.clientWidth+1)issues.push([id,'clipped']);
        for (const other of shown.slice(i+1)){
            const b=other.getBoundingClientRect();
            if(Math.min(box.right,b.right)-Math.max(box.left,b.left)>2 &&
               Math.min(box.bottom,b.bottom)-Math.max(box.top,b.top)>2)
                issues.push([id,'overlap',other.id||other.className]);
        }
    });
    return issues;
}"""


def navigation(browser, origin):
    page = browser.new_page(reduced_motion='reduce', service_workers='block')
    errors = []
    page.set_default_timeout(7000)
    page.on('pageerror', lambda e:errors.append(str(e)))
    page.route('**/*',lambda r:r.continue_() if r.request.method=='GET' and
               r.request.url.startswith(origin+'/') else r.abort())
    for path in ['/', '/ar/', '/decision/', '/ar/decision/']:
        page.goto(origin+path)
        for scale in (100,200):
            page.evaluate("s=>document.documentElement.style.fontSize=s+'%'",scale)
            for w,h in SIZES:
                page.set_viewport_size({'width':w, 'height':h})
                issues = page.evaluate(PROBE)
                assert not issues, (path,w,h,scale,issues)
                if w in (320,844,1057,1440):
                    menu = page.locator('button.menu')
                    compact = menu.is_visible()
                    if compact:
                        menu.click()
                        expect(menu).to_have_attribute('aria-expanded','true')
                    item = page.locator('#nav summary').first
                    item.focus()
                    page.keyboard.press('Enter')
                    expect(page.locator('#nav details[open] a').first).to_be_visible()
                    page.keyboard.press('Escape')
                    expect(page.locator('#nav details[open]')).to_have_count(0)
                    if compact:
                        expect(menu).to_have_attribute('aria-expanded','true')
                        page.keyboard.press('Escape')
                        expect(menu).to_be_focused()
                        expect(menu).to_have_attribute('aria-expanded','false')
            assert not errors, errors
            print('PASS',browser.browser_type.name,path,scale,len(SIZES),'sizes',flush=True)
    page.close()


if __name__=='__main__':
    main(navigation)
