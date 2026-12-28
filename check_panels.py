"""An earlier dialog close event must never clear a newer editing session."""
from check_journeys import main
from playwright.sync_api import expect

PANELS=[
    ('verify','vr','add-source','dialog','cell0','cell1','cell-error','commit'),
    ('spend','sa','add','dialog','cell0','cell1','row-error','commit'),
    ('lines','bl','add','editor','code','unit','lineerror','confirmline')
]

def run(browser,base):
    failures=[]
    for prefix in ('/','/ar/'):
        for slug,start,*keys in PANELS:
            for width in (320,1366):
                ctx=browser.new_context(viewport={'width':width,'height':780},reduced_motion='reduce',service_workers='block')
                p=ctx.new_page()
                p.set_default_timeout(6500)
                errors=[]
                p.on('pageerror',lambda err:errors.append(str(err)))
                p.goto(base+prefix+slug+'/')
                ids=[start+'-'+k for k in keys]
                expect(p.locator('#'+ids[0])).to_be_enabled()
                # Run the close and the next activation in the same task, then let
                # the browser dispatch the old close event in its own time.
                result=p.evaluate("""async ids=>{
                  const [open,d,first,second,alert,commit]=ids.map(k=>document.getElementById(k));
                  open.click();
                  if(!d.open)throw Error('first open');
                  const oldClose=new Promise(resolve=>d.addEventListener('close',()=>resolve(),{once:true}));
                  d.close();
                  open.click();
                  first.value='R7';
                  second.value='';
                  commit.click();
                  const snapshot=()=>({visible:d.open,value:first.value,feedback:!!alert?.textContent?.trim(),
                    invalid:d.querySelectorAll('[aria-invalid=true]').length,focused:document.activeElement?.id});
                  const before=snapshot();
                  await oldClose;
                  const after=snapshot();
                  return {before,after};
                }""",ids)
                a,b=result['before'],result['after']
                if not (a['visible'] and a['invalid'] and a['feedback'] and a['value']=='R7' and a==b and not errors):
                    failures.append((prefix,slug,width,a,b,errors))
                    print('FAIL',failures[-1],flush=True)
                else:
                    p.keyboard.press('Escape')
                    expect(p.locator('#'+ids[1])).to_be_hidden()
                    print('PASS',browser.browser_type.name,prefix,slug,width,'new edit and validation preserved',flush=True)
                ctx.close()
    assert not failures,len(failures)

if __name__=='__main__':main(run)
