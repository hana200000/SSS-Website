"""Exercise the first touch, mouse, keyboard and reduced motion on loopback."""
from check_journeys import expect, main
import re

def check(browser, origin, lang, touch):
    ctx=browser.new_context(has_touch=touch, is_mobile=touch and browser.browser_type.name!='firefox',
        viewport={'width':390 if touch else 1370,'height':850},service_workers='block',
        reduced_motion='no-preference')
    errors=[]
    def local(route):
        req=route.request
        if req.method=='GET' and req.url.startswith(origin+'/'):
            return route.continue_()
        errors.append((req.method,req.url))
        route.abort()
    ctx.route('**/*',local)
    try:
        p=ctx.new_page()
        p.on('pageerror',lambda exc:errors.append(str(exc)))
        p.goto(origin+('/' if lang=='en' else '/'+lang+'/'))
        reel=p.locator('.ds-reel')
        play=p.locator('#ds-play')
        playing=re.compile(r'\bis-playing\b')
        expect(reel).to_have_class(playing)
        # Some mobile engines send focusin after pointerup but before click.
        # In that sequence the first tap used to stop and start the reel at once.
        action=play.tap if touch else play.click
        for on in (False,True,False):
            action()
            if on:expect(reel).to_have_class(playing)
            else:expect(reel).not_to_have_class(playing)
        p.locator('[data-scene]').first.focus()
        play.focus()
        p.keyboard.press('Enter')
        expect(reel).to_have_class(playing)
        p.keyboard.press('Space')
        expect(reel).not_to_have_class(playing)
        p.emulate_media(reduced_motion='reduce')
        p.reload()
        expect(reel).to_be_visible()
        expect(reel).not_to_have_class(playing)
        third=p.locator('[data-scene]').nth(2)
        third.focus()
        p.keyboard.press('Enter')
        expect(third).to_have_attribute('aria-pressed','true')
        expect(reel).not_to_have_class(playing)
        assert not errors,errors
        print('PASS',lang,'touch' if touch else 'mouse','keyboard and reduced motion',flush=True)
    finally:
        ctx.close()

def playback(browser, origin):
    for lang in ('en','ar'):
        for touch in (True,False):
            check(browser,origin,lang,touch)

if __name__=='__main__':
    main(playback)
