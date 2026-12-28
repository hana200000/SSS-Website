"""Workforce, capability checks and pay-band arithmetic against independent oracles."""
import csv
import json
import random
import re
from fractions import Fraction
from decimal import Decimal, ROUND_HALF_UP
from math import ceil
from check_journeys import main
from playwright.sync_api import expect
from urllib.parse import urlsplit

digits=str.maketrans('٠١٢٣٤٥٦٧٨٩٫٬٪','0123456789.,%')
def normal(s):
    return re.sub('[\u061c\u200e\u200f,]','',s.translate(digits))
def csvrows(p,id):
    with p.expect_download()as result:p.locator(id).click()
    return list(csv.reader(result.value.path().read_text(encoding='utf-8-sig').splitlines()))

def cases():
    gen=random.Random(71046)
    def text(n):return str(Decimal(n)/100)
    for i in range(408):
        days=gen.randint(1,366)
        v={'days':days,'off':gen.randrange(days),'day':text(gen.randint(100,2400)),
           'span':gen.choice([0,1,3,7,11,20,999]),'overhead':text(gen.randint(0,9500)),
           'reserve':text(gen.randint(0,9500)),'growth':text(gen.randint(-10000,30000)),
           'current':gen.randint(0,150)}
        for j in range(7):v.update({'v'+str(j):gen.randrange(4000),'h'+str(j):text(gen.randint(1,3500))})
        if i<8:
            v.update(days=241,off=1,day=8,reserve=0,overhead=0,growth=0,span=2)
            for j in range(7):v['v'+str(j)]=0
            v.update(v0=192000,h0='.01')
            if i==1:v.update(v0=192001)
            if i==2:v.update(v0=191999)
            if i==3:v.update(growth=-100)
            if i==4:v.update(growth=300)
            if i==5:v.update(v0=0)
            if i==6:v.update(v0=1,span=0)
            if i==7:
                v.update(days=1,off=0,day=1,reserve=95,overhead=95,span=1,growth=300)
                for j in range(7):v.update({'v'+str(j):1000000,'h'+str(j):10000})
        time=sum(Fraction(v['h'+str(j)])*v['v'+str(j)] for j in range(7))
        cap=(v['days']-v['off'])*Fraction(v['day'])*(1-Fraction(v['reserve'])/100)*(1-Fraction(v['overhead'])/100)
        def required(mult):
            tasks=ceil(mult*time/cap)
            heads=ceil(Fraction(tasks,v['span'])) if v['span'] else 0
            return [tasks+heads,tasks,heads]
        yield [v,required(1),required(1+Fraction(v['growth'])/100)]

def staffing(p,base):
    l=p.locator;p.goto(base+'staffing/')
    original=l('#sp-v0').input_value()
    batch=list(cases())
    for i in range(0,len(batch),34):
        errors=p.evaluate("""batch=>{
          const $=id=>document.getElementById('sp-'+id), digits=t=>t.replace(/[٠-٩]/g,x=>x.charCodeAt(0)-1632).replace(/[,٬]/g,'');
          const errors=[];
          batch.forEach(([v,b,c],index)=>{
            Object.entries(v).forEach(([k,val])=>$(k).value=val);
            $('growth').dispatchEvent(new Event('input',{bubbles:true}));
            const got=['total','delivery','managers'].map(key=>Number(digits($(key).textContent)));
            const changed=(digits($('split').textContent).match(/[0-9]+/g)||[]).map(Number);
            if($('good').hidden||got.join()!==b.join()||changed.join()!==c.join())
               errors.push({index,b,c,got,changed,error:$('problem').textContent});
          });return errors.slice(0,3)
        }""",batch[i:i+34])
        assert not errors,(base,i,errors)
    raw=csvrows(p,'#sp-export')
    forecast=[line for line in raw if len(line)==6][-2:]
    assert [[int(line[i])for i in (-1,-3,-2)]for line in forecast]==batch[-1][1:],forecast
    p.once('dialog',lambda d:d.dismiss())
    l('#sp-clear-counts').click()
    assert l('#sp-v0').input_value()==str(batch[-1][0]['v0'])
    p.once('dialog',lambda d:d.accept())
    l('#sp-clear-counts').click()
    assert normal(l('#sp-total').text_content())=='0'
    p.once('dialog',lambda d:d.accept())
    l('#sp-form button[type=reset]').click()
    expect(l('#sp-v0')).to_have_value(original)
    for k,wrong in [('v0','1.01'),('h0','0'),('off','260'),('day','25'),('reserve','95.01'),('overhead','101'),('growth','-100.01'),('growth','3.1415'),('span','1.2'),('current','1,00')]:
        el=l('#sp-'+k)
        started=el.input_value()
        el.fill(wrong)
        expect(el).to_have_attribute('aria-invalid','true')
        expect(l('#sp-export')).to_be_hidden()
        if k=='reserve' and l('#sp-preview-action').is_visible():
            # A locator click may scroll an obscured button into view and hide a real problem.
            el.evaluate("n=>n.scrollIntoView({block:'center',behavior:'instant'})")
            accessible=l('#sp-preview-action').evaluate("""async button=>{
                await new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok)));
                if(getComputedStyle(button.closest('.sp-glance')).position!=='sticky')return true;
                const box=button.getBoundingClientRect();
                const header=document.querySelector('header').getBoundingClientRect();
                return box.top>=header.bottom-1 && box.bottom<=innerHeight+1 &&
                    [[.5,.5],[.12,.25],[.88,.25],[.18,.75],[.82,.75]].every(([x,y])=>
                        button.contains(document.elementFromPoint(box.left+x*box.width,box.top+y*box.height)));
            }""")
            assert accessible,(base,'A sticky control is covered while editing the reserve')
        l('#sp-preview-action' if l('#sp-preview-action').is_visible() else '#sp-fix').click()
        expect(el).to_be_focused()
        el.fill(started)
        expect(l('#sp-export')).to_be_visible()
    l('#sp-v0').fill('١٬٢٠٠')
    l('#sp-h0').fill('٠٫٢٥')
    expect(l('#sp-export')).to_be_visible()
    data=csvrows(p,'#sp-export')
    assert data[2][1:4]==['1200','0.25','300']
    if l('#sp-preview-action').is_visible():
        # Keep keyboard focus clear of both sticky surfaces. Tab order
        # matters in both directions, especially when backing up a row.
        inputs=l('#sp-form input').evaluate_all("fields=>fields.map(f=>f.id)")
        assert len(inputs)==22 and inputs[0]=='sp-v0' and inputs[-1]=='sp-growth'
        p.evaluate('document.fonts.ready.then(()=>true)')
        viewport=p.viewport_size
        original_style=l('html').get_attribute('style')
        for large in [False,True]:
            if large:
                p.set_viewport_size({'width':768,'height':844})
                l('html').evaluate("el=>el.style.setProperty('font-size','200%','important')")
            l('#sp-v0').focus()
            for i,name in enumerate(inputs+inputs[-2::-1]):
                if i:
                    p.keyboard.press('Tab' if i<len(inputs) else 'Shift+Tab')
                visible=p.evaluate("""async expected=>{
                    await new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok)));
                    const el=document.activeElement;
                    if(el.id!==expected)return false;
                    const b=el.getBoundingClientRect();
                    return [[.5,.5],[.2,.15],[.8,.15],[.2,.85],[.8,.85]].every(([x,y])=>
                        el.contains(document.elementFromPoint(b.x+b.width*x,b.y+b.height*y)));
                }""",name)
                assert visible,(base,large,name,i,'Keyboard focus must stay clear of the summary')
        p.set_viewport_size(viewport)
        l('html').evaluate("(el,style)=>style===null?el.removeAttribute('style'):el.setAttribute('style',style)",original_style)
        print('PASS staffing keyboard',base,(len(inputs)*2-1)*2,flush=True)
    return '408 exact headcounts × 2 states, invalid inputs, reset, exports'

def capability(p,base):
    p.goto(base+'assessment/')
    l=p.locator
    expect(l('#pa-save')).to_be_disabled()
    l('#pa-a0').select_option('0')
    l('#pa-missing').click()
    expect(l('#pa-a1')).to_be_focused()
    partial=csvrows(p,'#pa-save')
    assert '%' not in normal(l('#pa-overall').text_content())
    assert any(('Incomplete' in line or 'غير مكتمل'in line)for line in partial)
    patterns=[]
    for total in range(37):
        values=[str(min(3,max(total-3*i,0))) for i in range(12)]
        pct=int((Decimal(total)*100/36).quantize(1,rounding=ROUND_HALF_UP))
        patterns.append([values,12,pct,min(3,len([x for x in values if x!='3']))])
    for i in range(12):
        patterns.append([['3' if j!=i else '' for j in range(12)],11,None,0])
    errors=p.evaluate("""patterns=>{
        const $=k=>document.getElementById('pa-'+k),errors=[];
        for(const [items,count,score,num]of patterns){
          items.forEach((v,i)=>$('a'+i).value=v);
          $('a11').dispatchEvent(new Event('change',{bubbles:true}));
          const text=$('overall').textContent.replace(/[٠-٩]/g,x=>x.charCodeAt(0)-1632).replace(/٪/g,'%').replace(/[\\u200e\\u200f\\u061c\\s]/g,'');
          const match=text.match(/(\\d+)%/);
          if((match?+match[1]:null)!==score||$('progress').value!==count||$('actions').children.length!==num)errors.push([text,count,score,num,$('actions').children.length]);
        }return errors.slice(0,3);
    }""",patterns)
    assert not errors,errors
    p.evaluate("""()=>{for(let i=0;i<12;i++)document.getElementById('pa-a'+i).value='1';document.getElementById('pa-a0').dispatchEvent(new Event('change',{bubbles:true}))}""")
    for choice in ['','0','1','2','3']:
        l('#pa-focus').select_option(choice)
        raw=csvrows(p,'#pa-save')
        jobs=[x for x in raw if len(x)==7 and x[0].isdigit()]
        assert len(jobs)==12
        sample=[x for x in raw if len(x)==5 and x[-1]=='3']
        expected=sorted(range(12),key=lambda i:(str(i//3)!=choice,i))
        assert [x[1]for x in jobs]==[sample[i][1]for i in expected]
    p.reload()
    expect(l('#pa-focus')).to_have_value('3')
    expect(l('#pa-progress')).to_have_js_property('value',12)
    p.once('dialog',lambda d:d.dismiss());l('#pa-reset').click()
    expect(l('#pa-progress')).to_have_js_property('value',12)
    p.once('dialog',lambda d:d.accept());l('#pa-reset').click()
    expect(l('#pa-save')).to_be_disabled()
    expect(l('#pa-progress')).to_have_js_property('value',0)
    return '37 possible totals, 12 partials, 5 priority orders, restore and reset'

def careers(p,base):
    p.goto(base+'careers/')
    l=p.locator
    jobs=l('.cr-role')
    expect(jobs).to_have_count(12)
    for i in range(4):
        l('#cr-level').select_option(str(i))
        expect(l('.cr-role:not([hidden])')).to_have_count(l(f'.cr-role[data-level="{i}"]').count())
    l('#cr-reset').click()
    roles=jobs.evaluate_all('items=>items.map(x=>x.querySelector("summary span").textContent)')
    for i,title in enumerate(roles):
        l('#cr-search').fill(title)
        expect(jobs.nth(i)).to_be_visible()
    l('#cr-search').fill('zznotfoundx')
    expect(l('.cr-role:not([hidden])')).to_have_count(0)
    l('#cr-reset').click()
    opts=l('#cr-industry option')
    for i in range(opts.count()):
        l('#cr-industry').select_option(index=i)
        expect(l('#cr-tip')).to_contain_text(opts.nth(i).get_attribute('data-tip'))
    refs=l('#cr-reference option')
    l('#cr-low').fill('12134.56')
    l('#cr-high').fill('16789.01')
    l('#cr-offer').fill('١٥٬٠٠٠٫٥٠')
    for i in range(1,refs.count()):
        ref=refs.nth(i)
        l('#cr-reference').select_option(index=i)
        for k in ['low','high']:
            expect(l('#cr-'+k)).to_have_js_property('readOnly',True)
            assert normal(l('#cr-'+k).input_value())==ref.get_attribute('data-'+k)
        assert '180006' in normal(l('#cr-result').text_content())
    l('#cr-reference').select_option('')
    expect(l('#cr-low')).to_have_value('12134.56')
    expect(l('#cr-high')).to_have_value('16789.01')
    l('#cr-high').fill('100')
    expect(l('#cr-high')).to_have_attribute('aria-invalid','true')
    l('#cr-clear').click()
    for key in ['low','high','offer']:expect(l('#cr-'+key)).to_have_value('')
    return '12 job titles, 4 levels, 13 sectors, 5 pay bands and custom restoration'

def run(browser,origin):
    for prefix in ['/','/ar/']:
        for w in [320,1280]:
            c=browser.new_context(viewport={'width':w,'height':844},reduced_motion='reduce',service_workers='block')
            errors=[]
            def guard(r):
                if r.request.method=='GET'and r.request.url.startswith(origin+'/'):return r.continue_()
                errors.append(urlsplit(r.request.url).path)
                return r.abort()
            c.route('**/*',guard)
            p=c.new_page()
            p.on('pageerror',lambda err:errors.append(str(err)))
            p.set_default_timeout(5500)
            for fn in (staffing,capability,careers):
                note=fn(p,origin+prefix)
                assert not errors,errors
                assert p.evaluate('document.documentElement.scrollWidth <= document.documentElement.clientWidth+1')
                print('PASS',browser.browser_type.name,prefix,w,note,flush=True)
            c.close()
if __name__=='__main__':main(run)
