"""Test real selected captions, including updates without input events, at 200% text."""
from check_journeys import main
from features.choice import PAGES
from playwright.sync_api import expect

MEASURE="""()=>{
  const errors=[],controls=[],current=[];
  const viewport=document.documentElement.clientWidth;
  for (const el of document.querySelectorAll('main select')) {
    if (el.closest('.fit-choice')||el.hidden||el.getBoundingClientRect().height<1) continue;
    const id = el.id || el.name;
    const copy=el.closest('.zoom-ready')?.querySelector('.zoom-label');
    if (!copy || copy.getAttribute('aria-hidden')!=='true') {errors.push([id,'missing caption']); continue;}
    const original=el.selectedIndex;
    const values=[];
    for (let i=0;i<el.options.length;i++) {
      el.selectedIndex=i;
      const option=el.selectedOptions[0], key='data-label-'+(i+1);
      const native=el.getBoundingClientRect(),r=copy.getBoundingClientRect();
      const visible=getComputedStyle(copy,'::before').content;
      const equal=copy.getAttribute(key)===option.label&&
        (visible.includes(key)||visible.includes(option.label)||visible.replace(/^["']|["']$/g,'')===option.label);
      const xy=[native.left,native.right,native.top,native.bottom], z=[r.left,r.right,r.top,r.bottom];
      if (!equal||r.width<32||r.height<44||r.left< -2||r.right>innerWidth+2||copy.scrollWidth>copy.clientWidth+2||
          xy.some((x,j)=>Math.abs(x-z[j])>2)||getComputedStyle(el).opacity!=='0') {
        errors.push([id,i,option.label,visible,xy.map(Math.round),z.map(Math.round),copy.scrollWidth,copy.clientWidth,innerWidth]);
      }
      values.push([option.label,Math.round(r.width),Math.round(r.height)]);
    }
    el.selectedIndex=original;
    current.push([id,original,copy.getAttribute('data-label-'+(original+1))]);
    controls.push([id,values]);
  }
  return {viewport,errors,current,controls,over:document.documentElement.scrollWidth-viewport};
}"""
REFRESH="""async v=>{
  document.documentElement.style.fontSize=v;
  document.documentElement.getBoundingClientRect();await document.fonts.ready;
  for(let i=0;i<5;i++)await new Promise(requestAnimationFrame);
}"""
def run(browser,origin):
    issues=[]
    for base in ['/','/ar/']:
        c=browser.new_context(viewport={'width':320,'height':740},service_workers='block',reduced_motion='reduce')
        def limit(r):
            if not r.request.url.startswith(origin+'/') or r.request.method!='GET':
                issues.append(('request',r.request.method,r.request.url[:80]))
                return r.abort()
            return r.continue_()
        c.route('**/*',limit)
        p=c.new_page()
        p.set_default_timeout(6000)
        p.on('pageerror',lambda e:issues.append(str(e)[:160]))
        l=p.locator
        controls=cases=0
        for path in sorted(PAGES):
            p.set_viewport_size({'width':320,'height':740})
            p.goto(origin+base+path+'/')
            assert l('script[src*="/large-type-"]').count()==1,(base,path)
            assert l('.zoom-ready').count()==0,(base,path)
            p.evaluate("()=>document.querySelectorAll('main details:has(select)').forEach(n=>n.open=true)")
            first=l('main select:visible').first
            if first.count() and first.is_enabled():first.focus()
            p.evaluate(REFRESH,'200%')
            for w in [320,768,1280]:
                p.set_viewport_size({'width':w,'height':740})
                p.evaluate(REFRESH,'200%')
                result=p.evaluate(MEASURE)
                controls+=len(result['controls'])
                cases+=sum(len(v[1])for v in result['controls'])
                if result['errors'] or result['over']>2:
                    print('ISSUE',browser.browser_type.name,base,path,w,'over',result['over'],'count',len(result['errors']),result['errors'][:2],flush=True)
                    issues.append((base,path,w,result['over'],result['errors'][:1]))
            if path=='contact':
                s=l('#subject')
                s.select_option('philanthropy')
                s.focus()
                expect(s).to_be_focused()
                assert s.evaluate("e=>getComputedStyle(e.nextElementSibling).outlineStyle!=='none'")
                l('header .w-lang > summary').click()
                l('header a.language:visible').click()
                expect(l('html')).to_have_attribute('lang','en' if base=='/ar/' else 'ar')
                expect(s).to_have_value('philanthropy')
                expect(l('.zoom-ready:has(#subject)')).to_have_count(1)
                p.evaluate("()=>document.getElementById('inquiry').reset()")
                expect(s).to_have_value('')
                assert not p.evaluate(MEASURE)['errors']
            p.evaluate(REFRESH,'')
            assert not p.evaluate("()=>[...document.querySelectorAll('.zoom-label')].some(e=>e.getBoundingClientRect().width>0)"),path
            print('CHECK',browser.browser_type.name,base,path,controls,cases,flush=True)
        print('Checked',browser.browser_type.name,base,controls,'visible control states,',cases,'options',flush=True)
        c.close()
    assert not issues,(len(issues),issues[:5])
    print('PASS',browser.browser_type.name,'200% text, captions, native state, focus and recovery',flush=True)
if __name__=='__main__':main(run)
