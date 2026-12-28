"""A linked worksheet should start close to the top, with the actual header counted once."""
from check_journeys import main
from playwright.sync_api import expect

CASES=(
 ('workbench/#tools-closure','#tools'),
 ('calculators/#tco','.c13-picker'),
 ('hub/#guide','#guide'),
 ('ai/#job-ai-buy','#builder'),
 ('desk/#packs','#packs'),
 ('desk/#reorder','#reorder'),
 ('decision/#decision','#decision'),
 ('playbooks/#play-technical','#play-technical'),
 ('allocation/#al-need','#al-need'),
 ('invoice/#iv-review','#iv-review'),
 ('practice/#guide-excel','#guide-excel'),
 ('insights/#charts','#charts'),
 ('roadmap/#careers','#careers'),
 ('audit/#register','#register'),
 ('#compare','#compare'),
)
SETTLE="""async el=>{
  await document.fonts.ready;
  for(let i=0;i<5;i++)await new Promise(requestAnimationFrame);
  const h=document.querySelector('header');
  const top=Math.max(0,Math.round(h.getBoundingClientRect().bottom));
  const b=el.getBoundingClientRect(), y=Math.round(b.top);
  return {top,y,space:y-top,rest:Math.round(document.documentElement.scrollHeight-scrollY-innerHeight),
    margin:getComputedStyle(el).scrollMarginTop,position:getComputedStyle(h).position,start:Math.round(scrollY)};
}"""
def run(browser,origin):
    problems=[]
    for root in ['/','/ar/']:
        c=browser.new_context(service_workers='block',reduced_motion='reduce')
        c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(origin+'/') and r.request.method=='GET' else r.abort())
        p=c.new_page()
        p.set_default_timeout(7500)
        l=p.locator
        p.on('pageerror',lambda e:problems.append(str(e)[:120]))
        for w,h in [(844,390),(390,844),(1366,768)]:
            p.set_viewport_size({'width':w,'height':h})
            samples=[]
            for url,css in CASES:
                p.goto(origin+root+url)
                target=l(css).first
                expect(target).to_be_visible()
                if url.startswith('ai/'):expect(l('#ai-job')).to_have_value('job-ai-buy')
                if url.startswith('workbench/'):expect(l('#st-picker')).to_have_value('closure')
                if url.startswith('calculators/'):expect(l('#c13-select')).to_have_value('tco')
                def ok(r):
                    return r['space']>=-2 and (r['space']<=65 or r['rest']<3 or r['start']<3)
                r=target.evaluate(SETTLE)
                if not ok(r):
                    p.wait_for_timeout(250)
                    r=target.evaluate(SETTLE)
                if not ok(r):
                    problems.append((root,w,url,r))
                    print('ISSUE',root,w,url,r,flush=True)
                samples.append(r['space'])
            print('Arrivals',browser.browser_type.name,root,w,len(samples),samples,flush=True)
        c.close()
    assert not problems,(len(problems),problems[:4])
    print('PASS',browser.browser_type.name,'direct anchors and selected tools in English and Arabic',flush=True)
if __name__=='__main__':main(run)
