"""Use the real bilingual pages to check enlarged text below the fold."""
from playwright.sync_api import expect
from check_journeys import main

# A narrow phone, a larger phone, a tablet and a desktop exercise independent
# breakpoints. Test number fields and the visible text adjacent to them.
CASES = (
    ('toolkit', 320, '.qcard h3'),
    ('cases', 320, '#worksheet label'),
    ('workbench', 320, '#st-base'),
    ('staffing', 320, '#sp-v3'),
    ('about', 320, '#people h3:has-text("WorldCC")'),
    ('about', 320, '#credentials .cv-certs strong'),
    ('learn', 320, '.lpresets button'),
    ('lab', 390, '.dl-field label'),
    ('lab', 768, '#dl-price0'),
    ('careers', 768, '.cr-table tbody td bdi'),
    ('assessment', 1280, '.pa-check label')
)

MEASURE = """async nodes=>{
  document.documentElement.style.fontSize='200%';
  // Trigger sizing before awaiting fonts. The navigation intentionally does
  // its write on the frame after ResizeObserver delivers the new dimensions.
  document.documentElement.getBoundingClientRect();
  await document.fonts.ready;
  for(let i=0;i<4;i++)await new Promise(resolve=>requestAnimationFrame(resolve));
  const shown=nodes.filter(n=>n.getBoundingClientRect().width>2&&getComputedStyle(n).visibility==='visible');
  const values=[...document.querySelectorAll('main input[type=text]')].filter(n=>
      n.value&&n.clientWidth>5&&n.scrollWidth-n.clientWidth>3&&getComputedStyle(n).visibility==='visible');
  const cramped=shown.filter(n=>{
    const text=document.createRange();text.selectNodeContents(n);
    const bounds=text.getBoundingClientRect();
    const em=parseFloat(getComputedStyle(n).fontSize);
    return n.textContent.trim().length>8&&bounds.width<2.4*em&&bounds.height>5*em;
  });
  const preview=document.querySelector('#sp-form .sp-glance');
  const sticky=!!preview&&getComputedStyle(preview).position==='sticky'
    &&preview.getBoundingClientRect().height>innerHeight*.25;
  const numbers=shown.filter(n=>n.matches('.cr-table td bdi')&&n.getClientRects().length>1);
  return {shown:shown.length,overflow:document.documentElement.scrollWidth-document.documentElement.clientWidth,
          values:values.map(n=>n.id),cramped:cramped.length,sticky,split:numbers.length};
}"""


def check(browser, origin):
    ctx = browser.new_context(reduced_motion='reduce',service_workers='block')
    ctx.route('**/*',lambda r:r.continue_() if r.request.method=='GET' and
              r.request.url.startswith(origin+'/') else r.abort())
    errors = []
    page = ctx.new_page()
    page.set_default_timeout(7000)
    page.on('pageerror',lambda e:errors.append(str(e)))
    for prefix in ('/', '/ar/'):
        for path,width,query in CASES:
            page.set_viewport_size({'width':width,'height':844})
            page.goto(origin+prefix+path+'/')
            nodes=page.locator(query)
            expect(nodes.first).to_be_attached()
            if path=='about':
                if 'WorldCC' in query:
                    expect(nodes).to_have_count(1)
                    expect(nodes).to_have_text('WorldCC EMEA winner · 2025' if prefix=='/' else 'جائزة WorldCC الإقليمية · 2025')
                else:
                    expect(nodes).to_have_count(10)
            result=nodes.evaluate_all(MEASURE)
            if path=='about':
                assert result['shown']==nodes.count(), (page.url,query,result)
            assert result['shown'] and result['overflow']<=1, (page.url,width,result)
            assert not any(result[k] for k in ('values','cramped','sticky','split')), (page.url,width,result)
            assert not errors, (page.url,errors)
        print('PASS',browser.browser_type.name,prefix,len(CASES),'layouts with 200% text',flush=True)
    ctx.close()


if __name__=='__main__':
    main(check)
