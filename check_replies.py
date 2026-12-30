"""An outbound price sheet has no competing offers. An inbound sheet changes one column with consent."""
from check_journeys import main
from playwright.sync_api import expect
from features.lines import EXAMPLE
from urllib.parse import unquote


def run(browser,origin):
    for ar in (False,True):
        for width in (320,1366):
            errors=[]
            marker='RFQ-Z112'
            ctx=browser.new_context(viewport={'width':width,'height':800},reduced_motion='reduce',service_workers='block')
            def protect(r):
                req=r.request
                if req.method=='GET' and req.url.startswith(origin+'/') and marker not in unquote(req.url) and not req.post_data:
                    return r.continue_()
                errors.append('Request outside the preview')
                return r.abort()
            ctx.route('**/*',protect)
            p=ctx.new_page()
            p.set_default_timeout(7000)
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.goto(origin+('/ar/' if ar else '/')+'lines/')
            def el(name):return p.locator('#bl-'+name)
            def go(name):el(name).press('Enter')
            def fit():
                assert p.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+1')
                assert p.evaluate('''m=>!JSON.stringify([localStorage,sessionStorage,location.href,history.state,window.name]).includes(m)''',marker)
            def switch(ar):
                p.locator('header .w-lang > summary').click();p.locator('header a.language').click()
                expect(p.locator('html')).to_have_attribute('lang','ar' if ar else 'en')
                expect(el('reply')).to_be_visible()
                expect(el('ref')).to_have_value(marker)
                expect(el('destination')).to_have_value('B')
                expect(el('review')).to_be_hidden()
                fit()
            go('single')
            expect(el('replytitle')).to_be_focused()
            assert el('work').is_hidden()
            go('blank')
            expect(el('ref')).to_be_focused()
            el('ref').fill(marker)
            with p.expect_download() as request:
                go('blank')
            d=request.value
            assert d.suggested_filename=='SS-Sphere-Price-Request.tsv'
            txt=d.path().read_text(encoding='utf-8-sig')
            assert txt==('item\tunit\tqty\tunit_price_SAR_exVAT\nreference\t'+marker+
                    '\t-\t-\nfees\t-\t-\t\nK1\tea\t100\t\nK2\tea\t50\t\nK3\tea\t20\t\n')
            assert el('destination').input_value()==''
            assert el('destination').locator('option:disabled').count()==3
            go('preview')
            expect(el('destination')).to_be_focused()
            el('destination').select_option('B')
            answer=txt.splitlines()
            answer[2]+='٥٠'
            answer[3]+='X'
            answer[4]+='17'
            answer[5]+='42'
            response='\n'.join(answer[:3]+list(reversed(answer[3:])))
            for bad in (txt,response.replace(marker,'Other'),response.replace('K1','K3'),response.replace('\t50\t','\t49\t'),
                        response.replace('ea','ea2'),response.replace('42','   '),response.replace('X','=A1')):
                el('replytext').fill(bad)
                go('preview')
                expect(el('responseerror')).not_to_be_empty()
                expect(el('review')).to_be_hidden()
                assert el('data').input_value()==EXAMPLE
            el('replyfile').set_input_files({'name':'quote.tsv','mimeType':'text/tab-separated-values','buffer':response.encode('utf-8-sig')})
            expect(el('replytext')).to_have_value(response)
            go('preview')
            expect(el('reviewtitle')).to_be_focused()
            assert el('changes').locator('tbody tr').count()==4
            assert el('changes').locator('tbody tr th').all_text_contents()[1:]==['K1','K2','K3']
            fit()
            el('destination').select_option('C')
            expect(el('review')).to_be_hidden()
            el('destination').select_option('B')
            go('preview')
            el('destination').evaluate("n=>n.value='A'")
            go('accept')
            expect(el('review')).to_be_hidden()
            expect(el('responseerror')).not_to_be_empty()
            assert el('data').input_value()==EXAMPLE
            el('destination').select_option('B')
            go('preview')
            switch(not ar)
            expect(el('replytext')).to_have_value(response)
            switch(ar)
            go('preview')
            p.once('dialog',lambda d:d.dismiss())
            go('reject')
            expect(el('review')).to_be_visible()
            go('accept')
            expect(el('reply')).to_be_hidden()
            expect(el('ready')).not_to_be_checked()
            expect(el('csv')).to_be_disabled()
            assert el('replytext').input_value()=='' and el('ref').input_value()==''
            assert el('data').input_value()==('item\tunit\tqty\tA\tB\tC\nfees\t-\t-\t60.00\t50.00\t180.00\n'
                'K1\tea\t100\t10.00\tx\t12.00\nK2\tea\t50\t22.00\t17.00\t18.00\nK3\tea\t20\t49.00\t42.00\t48.00')
            el('ready').check()
            expect(el('total')).to_contain_text('٢٬٨٠٠٫٠٠' if ar else '2,800.00')
            previous=el('data').input_value()
            go('single')
            el('ref').fill(marker)
            el('destination').select_option('A')
            el('replytext').fill(response)
            go('preview')
            expect(el('review')).to_be_visible()
            if width<400:
                p.evaluate("document.documentElement.style.fontSize='200%'")
                fit()
                p.evaluate("document.documentElement.style.fontSize=''")
            p.once('dialog',lambda d:d.accept())
            go('reject')
            expect(el('ready')).to_be_checked()
            expect(el('total')).to_contain_text('٢٬٨٠٠٫٠٠' if ar else '2,800.00')
            assert el('data').input_value()==previous
            fit()
            assert not errors,errors
            ctx.close()
            print('PASS',browser.browser_type.name,ar,width,'isolated request, reordering, stale preview, cancel, one-column update',flush=True)


if __name__=='__main__':
    main(run)
