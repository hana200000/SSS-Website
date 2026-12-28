"""A rounded KPI must not say all or none when the count says otherwise."""
from check_journeys import main
import csv,re
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from io import BytesIO
from zipfile import ZipFile
from urllib.parse import urlsplit
digits=str.maketrans('٠١٢٣٤٥٦٧٨٩٫٬٪','0123456789.,%')
def read(s):return re.sub(r'[\s\u061c\u200e\u200f,]','',s.translate(digits))
def run(browser,origin):
    errors=[];count=0
    for ar in (False,True):
        prefix='/ar/' if ar else '/'
        root=origin+prefix
        c=browser.new_context(viewport={'width':320,'height':775},reduced_motion='reduce',service_workers='block')
        p=c.new_page()
        p.set_default_timeout(5000)
        p.on('pageerror',lambda e:errors.append(str(e)))
        def guard(r):
            if r.request.method=='GET' and (r.request.url.startswith(origin+'/')or r.request.url.startswith('file:///')):return r.continue_()
            errors.append(urlsplit(r.request.url).path)
            return r.abort()
        c.route('**/*',guard)
        l=p.locator
        def test(name,actual,passed):
            nonlocal count
            count+=1
            if not passed:
                print('FAIL',prefix,name,str(actual)[:155],flush=True)
                errors.append([prefix,name,str(actual)[:80]])
        def fill(names,values):
            for name,value in zip(names.split(),values):l('#'+name).fill(str(value))
        def download(id):
            with p.expect_download() as result:l(id).click()
            return result.value.path().read_text(encoding='utf-8-sig')
        def rows(id):return list(csv.reader(download(id).splitlines()))
        def range_test(label,sel,expected):
            raw=read(l(sel).first.inner_text())
            test(label,raw,expected in raw)
        p.goto(root+'cases/')
        for f,k in [(0,'0%'),(1000000,'100%'),(999999,'>99.99%'),(1,'<0.01%'),(1_234,'0.12%'),(999_900,'99.99%')]:
            fill('n k m',[1_000_000,f,0])
            range_test('case '+str(f),'#res',k)
        fill('n k m',['١٬٠٠٠','٩٨٠','١٢٠'])
        test('grouped counts',l('#res').text_content(),'86%'in read(l('#res').text_content()))
        for values in [('1,00',90,2),(100,101,0),(100,1,2),(0,0,0)]:
            fill('n k m',values)
            test('invalid '+str(values),l('#res').text_content(),l('#calc [aria-invalid="true"]').count()>0)
        p.goto(root+'careers/')
        for x,value in [('9999.99','>99.99%'),('10000','100%'),('1000.01','<0.01%'),('10000.01','>100%'),('999.99','<0%'),('5500','50%')]:
            fill('cr-low cr-high cr-offer',['1000','10000',x])
            range_test('range position '+x,'#cr-result',value)
        p.goto(root+'desk/')
        for amount,expected in [('99999999999.99','>99.99%'),('100000000000','100%'),('0','0%'),('0.01','<0.01%')]:
            fill('dk-b dk-a',['100000000000',amount])
            range_test('coverage '+amount,'#dk-percent',expected)
            v=rows('#dk-metriccsv')[1][3]
            test('KPI export '+amount,v,Decimal(v)==Decimal(amount)/Decimal(10**9))
        l('#dk-amounts').fill('100000000000\n0.01')
        for i,target in enumerate(['>99.99%','<0.01%']):
            r=read(l('#dk-ranks bdi').nth(i).text_content())
            test('share '+str(i),r,r==target)
        result=rows('#dk-sharecsv')
        test('shares export',result[1:],all(0<float(x[2])<100 for x in result[1:]) and abs(sum(float(x[2])for x in result[1:])-100)<1e-10)
        fill('dk-a dk-b',[11,32])
        range_test('KPI ordinary 34.375%','#dk-percent','34.38%')
        p.goto(root+'workbench/#tools-closure')
        fill('st-all st-closed st-opened',[1000000,999999,0])
        range_test('workbench closure','#st-output .st-figure','>99.99')
        data=rows('#st-download')
        test('workbench closure export',data[-4:],any('99.99' in ''.join(row[1:2]) and row[-1]=='99.9999' for row in data if len(row)==4))
        with TemporaryDirectory()as temp:
            for portable in (False,True):
                if portable:
                    key='SS-Sphere-Calculators-'+('AR' if ar else 'EN')
                    path=Path(temp)/(key+'.html')
                    with ZipFile(BytesIO(p.request.get(origin+'/assets/'+key+'.zip').body()))as z:path.write_bytes(z.read(path.name))
                    p.goto(path.as_uri())
                else:p.goto(root+'calculators/')
                l('#c13-select').select_option('local-content')
                key='c13-local-content-'
                fill(' '.join(key+x for x in ('total','local','unknown','target')),['1000000','999999.99','0.01','100'])
                l('#'+key+'target').press('Enter')
                view=read(l('#local-content').inner_text())
                memo=read(download('#local-content [data-export]'))
                for kind,content in [('screen',view),('memo',memo)]:
                    test(('zip'if portable else 'web')+' local share '+kind,content[-178:],'>99.99%' in content and '<0.01%' in content)
        c.close()
    print('CHECKED',browser.browser_type.name,count,'exceptions',len(errors),flush=True)
    assert not errors,errors[:2]
if __name__=='__main__':main(run)
