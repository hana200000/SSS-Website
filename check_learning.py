"""Exercise the 9 case decisions, process steps, negotiation, value curves and sector guides."""
from check_journeys import main
from playwright.sync_api import expect
import re
from urllib.parse import urlsplit

NUMBERS="""const num=t=>Number(String(t).replace(/[٠-٩]/g,x=>String(x.charCodeAt(0)-1632)).replace(/٫/g,'.').replace(/[^0-9.]/g,''));"""

def academy(p,base):
    l=p.locator
    p.goto(base+'academy/')
    cards=l('.ac-case')
    expect(cards).to_have_count(9)
    assert cards.evaluate_all('a=>a.map(c=>+c.dataset.right)')==[1,2,0,2,1,0,2,0,1]
    cards.first.locator('.ac-check').click()
    expect(cards.first.locator('.ac-error')).to_be_visible()
    expect(cards.first.locator('input').first).to_be_focused()
    for group in [1,2,0]:
        l('.ac-path').nth(group).click()
        for j in [1,2,0]:
            l('button[data-jump]').nth(j).click()
            expect(cards.nth(group*3+j)).to_be_visible()
    for i in range(9):
        c=cards.nth(i)
        expect(c).to_be_visible()
        key=int(c.get_attribute('data-right'))
        for answer in ((key+1)%3,(key+2)%3,key):
            c.locator('input').nth(answer).check()
            c.locator('.ac-check').click()
            expect(c.locator('.ac-review')).to_be_visible()
            expect(c.locator('input:disabled')).to_have_count(3)
            expect(c.locator('.ac-review.ac-rethink')).to_have_count(int(key!=answer))
            if answer!=key:
                c.locator('.ac-retry').click()
                expect(c.locator('input:checked')).to_have_count(0)
        expect(l('#ac-meter')).to_have_js_property('value',i+1)
        c.locator('.ac-next').click()
        if i==3:
            p.reload()
            expect(l('#ac-meter')).to_have_js_property('value',i+1)
    expect(l('#ac-finish')).to_be_visible()
    expect(l('#ac-revisit')).to_be_hidden()
    href=l('a.language').first.get_attribute('href')
    assert href and 'academy' in href
    l('a.language:visible').first.click()
    expect(l('html')).to_have_attribute('lang','en' if base.endswith('/ar/') else 'ar')
    expect(l('#ac-finish')).to_be_visible()
    expect(l('#ac-meter')).to_have_js_property('value',9)
    p.once('dialog',lambda d:d.dismiss())
    l('#ac-again').click()
    expect(l('#ac-meter')).to_have_js_property('value',9)
    p.once('dialog',lambda d:d.accept())
    l('#ac-again').click()
    expect(l('#ac-meter')).to_have_js_property('value',0)
    expect(l('.ac-case input:checked')).to_have_count(0)

def learn(p,base):
    l=p.locator
    p.goto(base+'learn/')
    stages=l('.lprocess nav a')
    count=stages.count()
    assert count>3
    for i in range(count):
        a=stages.nth(i)
        a.click()
        expect(a).to_have_attribute('aria-current','step')
        expect(l('.lpanels article:not([hidden])')).to_have_count(1)
        expect(l(a.get_attribute('href'))).to_be_visible()
    p.locator('[data-move="-1"]').click()
    expect(stages.nth(count-2)).to_have_attribute('aria-current','step')
    p.locator('[data-move="1"]').click()
    expect(stages.last).to_have_attribute('aria-current','step')
    outcomes=[]
    for approach,change,good in [('price',False,'backup'),('split',False,'primary'),('split',True,'backup'),('term',False,'backup')]:
        for choice in ('primary','backup'):
            l('[data-offer="'+approach+'"]').click()
            expect(l('#lround2')).to_be_visible()
            if change:
                l('[data-choose="primary"]').click()
                l('[data-revise]').click()
                expect(l('#lrevision')).to_be_visible()
            l('[data-choose="'+choice+'"]').click()
            t=l('#loutcome h3').inner_text()
            ok='meets the brief' in t or 'يلبّي المتطلبات' in t
            assert (choice==good)==ok,(approach,change,choice,t)
            outcomes.append(ok)
            l('[data-again]').click()
    assert sum(outcomes)==4
    details=l('details:has(#lurgent)')
    if not details.evaluate("x=>x.open"):details.locator('summary').click()
    expect(l('#lurgent')).to_be_visible()
    errors=p.evaluate("""()=>{"""+NUMBERS+"""
      const $=s=>document.querySelector(s), q=$('#lurgent'),errors=[];
      for(let n=0;n<=1200;n++){
        q.value=n;q.dispatchEvent(new Event('input',{bubbles:true}));
        let total=48*1200+6*n+2*(1200-n);
        let shown=num($('.lanswer .lmath').textContent.split('=').pop());
        let gap=num($('.lanswer p').textContent.replace(/\\.$/,''));
        if(num($('#lqty').textContent)!==n||shown!==total||gap!==(total===62400?62400:Math.abs(62400-total)))errors.push([n,shown,gap]);
      }
      return errors.slice(0,3);
    }""")
    assert not errors,errors
    for n in [300,600,700]:
        l('[data-qty="'+str(n)+'"]').click()
        expect(l('#lurgent')).to_have_value(str(n))
    return count

def value(p,base):
    p.goto(base+'value/')
    # Independent restatement of each example in its stated business units.
    r=p.evaluate("""()=>{"""+NUMBERS+"""
      const expected={
        revenue:[x=>(9000+x)*120,9000*120,1], profit:[x=>10000*(2+x/100*150),10000*.05*150,-1],
        cost:[x=>(112+x)*2000,125*2000,-1],cash:[x=>3650000*x/365,3650000*60/365,-1],
        risk:[x=>24000+1200000*x/100,120000,-1],continuity:[x=>40-x,40-8,-1],
        sustainability:[x=>5000*x/1000,5000*1200/1000,-1],local:[x=>2000000*x/100,400000,1],
        innovation:[x=>x*100/20,6*100/20,1],operations:[x=>12000*x/100*20/60,600,-1],
        advantage:[x=>x*100/50,36*100/50,1],transformation:[x=>x*100/400,120*100/400,1]
      },errors=[],selector=document.querySelector('#sv13-choice');
      let count=0;
      for(const [id,[calculate,start,direction]] of Object.entries(expected)){
         const panel=document.getElementById(id);
         selector.value=id;selector.dispatchEvent(new Event('change',{bubbles:true}));
         const field=panel.querySelector('input');
         if(panel.hidden||field.disabled||start!==Number(panel.dataset.base))errors.push([id,'base or activation']);
         for(let q=+field.min;q<=+field.max;q+=+field.step){
           field.value=q;field.dispatchEvent(new Event('input',{bubbles:true}));
           const result=calculate(q),shown=num(panel.querySelector('[data-v-after]').textContent);
           const bar=Number(panel.querySelector('.sv13-after rect').getAttribute('width'));
           const effect=panel.querySelector('[data-prefer]').dataset.effect;
           const want=(result-start)*direction;
           if(Math.abs(shown-result)>.000001||!Number.isFinite(shown)||Math.abs(bar-100*result/+panel.dataset.max)>1e-6||
              effect!==(want>0?'improved':want<0?'adverse':'equal'))errors.push([id,q,result,shown,bar,effect]);
           count++;
         }
         const buttons=panel.querySelectorAll('[data-nudge]');
         buttons[1].click();if(field.value!==field.max)errors.push([id,'high stop']);
         field.value=field.min;field.dispatchEvent(new Event('input'));buttons[0].click();if(field.value!==field.min)errors.push([id,'low stop']);
         panel.querySelector('.sv13-reset').click();if(field.value!==field.defaultValue)errors.push([id,'reset']);
      }
      return {errors:errors.slice(0,4),count};
    }""")
    assert not r['errors'] and r['count']>3500,r
    return r['count']

def industries(p,base):
    l=p.locator
    p.goto(base+'industries/')
    buttons=l('main button[data-filter]')
    for i in range(buttons.count()):
        button=buttons.nth(i)
        group=button.get_attribute('data-filter')
        button.click()
        expect(button).to_have_attribute('aria-pressed','true')
        visible=l('.sv13-guide:not([hidden])')
        count=visible.count()
        assert count and (group=='all' or count==l('.sv13-guide[data-set="'+group+'"]').count())
        bulk=l('.sv13-bulk')
        bulk.click()
        expect(l('.sv13-guide[open]:not([hidden])')).to_have_count(count)
        bulk.click()
        expect(l('.sv13-guide[open]:not([hidden])')).to_have_count(0)
    l('[data-filter="all"]').click()
    guides=l('.sv13-guide')
    for i in range(guides.count()):
        summary=guides.nth(i).locator('summary')
        if guides.nth(i).evaluate('x=>x.open'):summary.press('Enter')
        assert not guides.nth(i).evaluate('x=>x.open')
        summary.press('Enter')
        assert guides.nth(i).evaluate('x=>x.open')
        summary.press('Enter')
        assert not guides.nth(i).evaluate('x=>x.open')
    return guides.count()

def suite(browser,origin):
    for prefix in ['/','/ar/']:
        for width in [390,1280]:
            ctx=browser.new_context(viewport={'width':width,'height':844},reduced_motion='reduce',service_workers='block')
            errors=[]
            def block(r):
                if r.request.method=='GET' and r.request.url.startswith(origin+'/'):return r.continue_()
                errors.append(urlsplit(r.request.url).path)
                return r.abort()
            ctx.route('**/*',block)
            p=ctx.new_page()
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.set_default_timeout(5200)
            for test in [value,learn,industries,academy]:
                number=test(p,origin+prefix)
                assert not errors,errors
                assert p.evaluate('document.documentElement.scrollWidth<=document.documentElement.clientWidth+1')
                print('PASS',browser.browser_type.name,prefix,width,test.__name__,number if number is not None else '27 choices, restore, reset',flush=True)
            ctx.close()
if __name__=='__main__':main(suite)
