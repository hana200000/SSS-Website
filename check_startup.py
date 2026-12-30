"""Pause only the local tool script, then check activation and restored edits."""
import re
from playwright.sync_api import expect
from check_journeys import main


def unavailable_desk(browser, origin, prefix):
    """An absent dependency must leave the worked example read-only and explained."""
    ar=prefix=='/ar/'
    cue='أعد تحميل الصفحة' if ar else 'reload this page'
    route=origin+prefix+'desk/#kpi'
    ctx=browser.new_context(viewport={'width':390,'height':844},service_workers='block',has_touch=True)
    page=ctx.new_page()
    page.set_default_timeout(20000)
    errors=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    refused=[]
    blocking=''
    def serve(req):
        url=req.request.url
        if req.request.method!='GET' or not url.startswith(origin+'/'):
            errors.append('Unexpected request')
            req.abort()
        elif blocking and ('/assets/v/'+blocking+'-')in url and url.endswith('.js'):
            refused.append(blocking)
            req.abort()
        else:req.continue_()
    ctx.route('**/*',serve)
    try:
        for item in ('sp','sphere'):
            blocking=item
            # A second navigation to the same fragment would keep the live document.
            if page.url==route:page.reload()
            else:page.goto(route)
            assert refused[-1:]==[item],(item,refused)
            loc=page.locator
            expect(loc('#kpi #sp-on-hold')).to_be_visible(timeout=15000)
            expect(loc('#sp-on-hold')).to_contain_text(cue)
            assert loc('#sp-status').text_content()==loc('#sp-on-hold').text_content()
            expect(loc('main [data-sp-pending]')).to_have_count(43)
            expect(loc('main :is(button,input,textarea,select):enabled')).to_have_count(0)
            expect(loc('#dk-b')).to_be_disabled()
            expect(loc('#dk-metriccsv')).to_be_disabled()
            expect(loc('[data-sheet="dk-metriccsv"]')).to_be_disabled()
            expect(loc('#dk-percent')).to_have_text('80%')
            expect(loc('main .sp-tail a').first).to_be_visible()
            assert not errors and refused[-1:]==[item],(item,errors,refused)
            blocking=''
            page.reload()
            expect(loc('main [data-sp-pending]')).to_have_count(0)
            expect(loc('#sp-on-hold')).to_have_count(0)
            loc('#dk-b').fill('1000000')
            expect(loc('#dk-percent')).to_have_text('٧٢٪'if ar else '72%')
            expect(loc('#dk-metriccsv')).to_be_enabled()
            assert not errors,errors
        assert refused==['sp','sphere']
        print('RESTORED',browser.browser_type.name,prefix,'desk after two dependency failures',flush=True)
    finally:
        ctx.close()


def startup(browser, origin):
    for prefix in ('/', '/ar/'):
        ctx = browser.new_context(viewport={'width':1440,'height':900},
                                  service_workers='block', reduced_motion='reduce')
        ctx.route('**/*', lambda r: r.continue_() if r.request.method=='GET' and
                  r.request.url.startswith(origin+'/') else r.abort())
        p = ctx.new_page()
        errors = []
        p.set_default_timeout(8500)
        p.on('pageerror', lambda e: errors.append(str(e)))
        loc = p.locator
        for slug in ('ai','audit','desk','practice','insights','allocation','brief','verify','spend','invoice','lines','wording','savings','roadmap'):
            if slug == 'roadmap':
                other = '/ar/' if prefix == '/' else '/'
                p.goto(origin+other+slug+'/')
                loc('#rm-example').click()
                loc('#rm-owner').fill('Example owner')
                loc('#rm-goal-1').select_option('5')
            pending = []

            def pause(route):
                pending.append(route)

            # Only the final component script is delayed. All other styles
            # and scripts can arrive in the normal order.
            p.route('**/assets/v/sp-*.js', pause)
            url = origin+prefix+slug+'/'
            if slug == 'roadmap':
                loc('header .w-lang > summary').click();loc('header a.language').click(no_wait_after=True)
                p.wait_for_url(url, wait_until='commit')
            else:
                p.goto(url, wait_until='commit')
            expect(loc('main h1')).to_be_visible()
            expect(loc('main [data-sp-pending]').first).to_be_attached()
            assert loc('main :is(input,select,button,textarea):enabled').count() == 0
            expect(loc('main .sp-breadcrumb a').first).to_be_visible()
            if slug == 'roadmap':
                expect(loc('#rm-clear')).to_be_disabled()
                expect(loc('#rm-owner')).to_be_disabled()
            if slug == 'savings':
                initial=lambda:loc('#sc-mode,#sc-net,#sc-gap,#sc-result,#sc-covered,#sc-bars bdi').all_text_contents()
                example_numbers=initial()
                assert len(example_numbers)==12
                expect(loc('#sc-fallback')).to_be_visible()
                expect(loc('#sc-review')).to_be_disabled()
            if slug == 'wording':
                expect(loc('#wd-check')).to_be_disabled()
                expect(loc('#wd-fallback')).to_be_visible()
                phrase=loc('#wd-ar').input_value()
            if slug == 'lines':
                expect(loc('#bl-total')).to_be_visible()
                sample=lambda:loc('#bl-size,#bl-gap,#bl-total,#bl-breakdown,.bl-extended,.bl-win').all_text_contents()
                prices=sample()
                assert len(prices)==10
                expect(loc('#bl-fallback')).to_be_visible()
            if slug == 'spend':
                expect(loc('#sa-top')).to_be_visible()
                expect(loc('#sa-new')).to_be_disabled()
                compare=lambda:loc('#sa-mode,#sa-scope,#sa-label,#sa-summary,#sa-eligible,#sa-parts dt,#sa-parts dd,#sa-total').all_text_contents()
                example=compare()
                assert len(example)==12
                meter=loc('#sa-meter').inner_html()
            if slug == 'audit':
                # A visible result before activation must be the actual worked
                # example, with the same amount, denominator and recovery rail.
                payment=lambda:loc('#au-balance,#au-paid,#au-owed,#au-excess,#au-returned,#au-percent,#au-lesson,#au-summary').all_text_contents()
                visible=payment()
                assert len(visible)==8 and all(x.strip()for x in visible)
                expect(loc('.au-row:visible')).to_have_count(72)
                digits=str.maketrans('٠١٢٣٤٥٦٧٨٩٬٫','0123456789,.')
                def amounts(selector):
                    return re.findall(r'\d+(?:\.\d+)?',loc(selector).text_content().translate(digits).replace(',',''))
                assert [amounts('#au-'+k)for k in ('paid','owed','excess','returned','balance')]==[
                    ['96000'],['48000'],['48000'],['30000'],['18000']]
                assert amounts('#au-percent')==['62.5','37.5'] and amounts('#au-count')==['72']
                bar=lambda:loc('#au-fill').evaluate('n=>100*n.getBoundingClientRect().width/n.parentElement.getBoundingClientRect().width')
                assert abs(bar()-62.5)<0.2
            if slug == 'desk':
                expect(loc('#sp-on-hold')).to_be_visible(timeout=20000)
                expect(loc('#dk-b')).to_be_disabled()
                weights=lambda:loc('#dk-ranks progress').evaluate_all('ns=>ns.map(n=>n.value)')
                summary=lambda:loc('#dk-total,#dk-ranks,#dk-progress,#dk-verify').all_text_contents()
                display=summary()
                assert len(display)==4 and all(x.strip()for x in display)
                inputs=[int(s) for s in loc('#dk-amounts').input_value().splitlines()]
                assert sum(inputs)==1000000 and weights()==[42,26,12,10,10]
                assert weights()==[100*v/sum(inputs)for v in sorted(inputs,reverse=True)]
                expect(loc('#dk-rank-note')).to_be_hidden()
            if slug == 'brief':
                snapshot=loc('#br-gaps li').all_text_contents()
                start=loc('#br-signal').text_content()
                assert len(snapshot)==3 and start.strip()
                assert loc('.br-proof:not([hidden])').count()==3
            if slug == 'roadmap':
                waiting=loc('#rm-status').text_content()
                assert waiting.strip()and 'Example owner'not in waiting
            assert len(pending)==1, (slug,len(pending))
            pending[0].continue_()
            p.wait_for_load_state('load')
            p.unroute('**/assets/v/sp-*.js', pause)
            expect(loc('main [data-sp-pending]')).to_have_count(0)
            expect(loc('#sp-on-hold')).to_have_count(0)
            if slug == 'audit':
                assert payment()==visible and abs(bar()-62.5)<0.2
                # All three stages are readable in the static fallback. Once
                # active, the filter starts on the 24 planning checks.
                expect(loc('#au-stage')).to_have_value('0')
                expect(loc('.au-row:visible')).to_have_count(24)
                assert amounts('#au-count')==['24']
                loc('#au-stage').select_option('all')
                expect(loc('.au-row:visible')).to_have_count(72)
                assert amounts('#au-count')==['72']
                loc('#au-stage').select_option('0')
                expect(loc('.au-row:visible')).to_have_count(24)
                assert amounts('#au-count')==['24']
                loc('#au-refund').select_option('1')
                assert amounts('#au-balance')==['48000'] and bar()==0
                loc('#au-refund').select_option('2')
                assert amounts('#au-balance')==['0'] and abs(bar()-100)<0.2
                loc('#au-refund').select_option('0')
                assert payment()==visible
            if slug == 'desk':
                assert summary()==display and weights()==[42,26,12,10,10]
                loc('#dk-amounts').fill('300\n700')
                assert weights()==[70,30]
                loc('#dk-amounts').fill('0')
                assert not weights()and not loc('#dk-total').text_content()
                expect(loc('#dk-sharecsv')).to_be_disabled()
                loc('#dk-amounts').fill('\n'.join(map(str,inputs)))
                assert summary()==display
            if slug == 'brief':
                assert loc('#br-gaps li').all_text_contents()==snapshot
                assert loc('#br-signal').text_content()==start
                assert loc('.br-proof:not([hidden])').count()==3
            if slug == 'roadmap':
                assert loc('#rm-status').text_content()!=waiting
            if slug == 'savings':
                assert initial()==example_numbers,(initial(),example_numbers)
                expect(loc('#sc-fallback')).to_be_hidden()
                expect(loc('#sc-review')).to_be_enabled()
            if slug == 'wording':
                expect(loc('#wd-check')).to_be_enabled()
                expect(loc('#wd-fallback')).to_be_hidden()
                expect(loc('#wd-ar')).to_have_value(phrase)
                expect(loc('#wd-results')).to_be_hidden()
            if slug == 'lines':
                assert prices==sample(),(prices,sample())
                expect(loc('#bl-fallback')).to_be_hidden()
                expect(loc('#bl-config')).to_be_enabled()
            if slug == 'spend':
                expect(loc('#sa-new')).to_be_enabled()
                assert example==compare(),(prefix,example,compare())
                assert meter==loc('#sa-meter').inner_html()
            assert loc('main :is(input,select,button,textarea):enabled').count()>0
            if slug == 'roadmap':
                expect(loc('#rm-owner')).to_have_value('Example owner')
                expect(loc('#rm-goal-1')).to_have_value('5')
                loc('#rm-clear').click()
                expect(loc('#rm-no')).to_be_focused()
                loc('#rm-no').click()
                expect(loc('#rm-owner')).to_have_value('Example owner')
                expect(loc('#rm-clear')).to_be_focused()
            assert not errors, (slug, errors)
            print('PASS',browser.browser_type.name,prefix,slug,flush=True)
        ctx.close()
        unavailable_desk(browser,origin,prefix)


if __name__ == '__main__':
    main(startup)
