"""Run on a built SS Sphere directory with Playwright. Synthetic values only."""
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
from functools import partial
from playwright.sync_api import sync_playwright
import sys,unicodedata as u
languages=['en','ar','de','zh-Hans','es','fr','pt-BR','hi','ja']
def path(l):return ('/' if l=='en' else '/'+l.lower()+'/')+'compare/'
def digits(value):return ''.join(str(u.decimal(c)) for c in value if c.isdecimal())
directory=Path(sys.argv[1]).resolve()
engine=sys.argv[2] if len(sys.argv)>2 else 'chromium'
class Handler(SimpleHTTPRequestHandler):
 def copyfile(self,src,dest):
  try:super().copyfile(src,dest)
  except (ConnectionResetError,ConnectionAbortedError,BrokenPipeError):pass
 def log_message(self,*a):pass
 def end_headers(self):
  self.send_header("Content-Security-Policy",next(line.split(': ',1)[1] for line in (directory/'_headers').read_text('utf8').splitlines() if 'Content-Security-Policy:' in line))
  super().end_headers()

with ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(directory))) as server, sync_playwright() as pw:
 Thread(target=server.serve_forever,daemon=True).start()
 base='http://127.0.0.1:'+str(server.server_port)
 b=getattr(pw,engine).launch()
 p=b.new_page(viewport={'width':390,'height':844},service_workers='block',has_touch=True)
 p.set_default_timeout(9000)
 errors=[]
 block=''
 def guard(r):
  req=r.request
  if req.method!='GET' or not req.url.startswith(base+'/') or '58461' in req.url:errors.append(req.url);r.abort()
  elif block and block in req.url:r.abort()
  else:r.continue_()
 p.route('**/*',guard)
 p.on('pageerror',lambda err:errors.append(str(err)))
 p.on('console',lambda msg: print('console',msg.text[:120],flush=True) if msg.type=='error' else None)
 def item(k):return p.locator('#cw-'+k)
 def go(l,frag=''):
  if frag and p.url.startswith(base+path(l)):p.goto('about:blank')
  p.goto(base+path(l)+frag)
  p.wait_for_selector('.cw-widget[data-ready="true"]')
 def switch(l,footer=False):
  a=p.locator(('footer ' if footer else 'header ')+'a[hreflang="'+l+'"]')
  if not a.first.is_visible():p.locator('.w-lang summary').first.click()
  a.first.click()
  try:p.wait_for_function('l=>document.documentElement.lang===l&&document.querySelector(".cw-widget")?.dataset.ready==="true"',arg=l)
  except Exception:
   print(l,p.url,p.title(),errors,p.locator('body').inner_text()[:450]);raise
  p.wait_for_function("()=>!document.body.inert")
  assert p.evaluate("document.compatMode")== 'CSS1Compat'
  assert p.url==base+path(l),(p.url,l)
 def winner(l):
  assert item('result').get_attribute('data-lower')==l
 def result(a,b):
  assert digits(item('total-a').inner_text())==str(a),(p.url,a,item('total-a').inner_text())
  assert digits(item('total-b').inner_text())==str(b)
  assert digits(item('gap').inner_text()).lstrip('0')==str(abs(a-b)).lstrip('0')
  winner('a' if a<b else 'b' if b<a else 'tie')
 def state():
  return p.evaluate('''()=>JSON.stringify([history.state,location.href,localStorage,sessionStorage,document.cookie,window.name])''')
 go('en','#example-400')
 result(1690000,1720000)
 item('fee-a').fill('850')
 switch('ar')
 result(1685000,1720000)
 print('first switch passed',flush=True)
 switch('de')
 result(1685000,1720000)
 switch('en')
 result(1685000,1720000)
 item('memo').click()
 p.wait_for_selector('#ssd-units')
 p.wait_for_function("()=>document.querySelector('#ssd-units').value==='400'")
 print('memo',p.url,p.locator("#ssd-live").inner_text(),errors,flush=True)

 for lang in languages:
  go(lang)
  assert item('fallback').is_hidden()
  result(890000,860000)
  for key,val in zip(['qty','unit-a','fee-a','unit-b','fee-b'],['۵۸۴۶۱','٢٧٫٤٢','٨٥٠','३४.४२','４８.１８']):
   item(key).fill(val)
  result(58461*2742+85000,58461*3442+4818)
  target=languages[(languages.index(lang)+1)%len(languages)]
  switch(target)
  result(58461*2742+85000,58461*3442+4818)
  assert '58461' not in state()
  assert item("count").inner_text() and digits(item("count").inner_text())=='58461'
  item('fee-a').fill('0')
  item('qty').fill('1.5')
  switch(lang)
  assert item('qty').get_attribute('aria-invalid')=='true' and not item('memo').is_visible()
  item('qty').fill('1')
  result(2742,3442+4818)
  item('reset').click()
  result(890000,860000)
  print(lang,'native values + recovery passed',flush=True)
 for lang in ['en','ar']:
  for q in [50,200,300,400,1000]:
   go(lang,'#example-'+str(q))
   result(4000*q+90000,4300*q)
   assert not '#' in p.url
   switch('ar' if lang=='en' else 'en',footer=True)
   result(4000*q+90000,4300*q)
   switch(lang,footer=True)
   result(4000*q+90000,4300*q)
  for bad in ['0','49','400.5','-60','0200','1001','250x','1000?bad','1e3','']:
   go(lang,'#example-'+bad)
   assert item('qty').input_value()=='' and item('error').is_visible()
   assert item('result').is_hidden() and item('memo').is_hidden()
  go(lang,'#example-400')
  item('fee-a').fill('٨٥٠')
  item('unit-a').fill('٣٧٫٢٣')
  item('fee-b').fill('٤٩٫٢٢')
  item('memo').click()
  p.wait_for_function("()=>!!document.querySelector('#ssd-judgment[open]')")
  assert p.url==base+('/ar/' if lang=='ar' else '/')+'decision/'
  assert [digits(p.locator('#ssd-'+k).input_value()) for k in ['units','Aprice','Afreight','Bprice','Bfreight']]==['400','3723','85000','4300','4922']
  assert p.locator('#ssd-export').is_disabled() and p.locator('#ssd-same').is_checked()==False
  assert all(p.locator('#ssd-'+k+'pass').input_value()=='' for k in ['A','B'])
  assert '37.23' not in state()
  p.locator('#ssd-same').check()
  for k in ['A','B']:p.locator('#ssd-'+k+'pass').select_option('yes')
  assert p.locator('#ssd-export').is_enabled()
  print(lang,'public quantities, eligibility and memo passed',flush=True)
 go('de')
 item("unit-a").fill("1,234")
 assert item('error').is_visible()
 switch('en')
 assert item('error').is_visible() and item("unit-a").get_attribute('aria-invalid')=='true'
 item("unit-a").fill("1,234.00")
 result(24770000,860000)
 go('en','#example-400')
 block='/ar/compare/'
 p.locator('header .w-lang summary').first.click()
 p.locator('header a[hreflang=ar]').first.click()
 item('retry').wait_for()
 result(1690000,1720000)
 assert p.url==base+'/compare/'
 block=''
 switch('ar')
 result(1690000,1720000)
 for lang in ['en','ar','de']:
  block='/assets/v/cost_widget-'
  p.goto(base+path(lang))
  assert item('fallback').is_visible() and p.locator('.cw-widget input[readonly]').count()==5
  assert item('fallback').locator('a').get_attribute('href')=='/assets/templates/bid-'+('ar' if lang=='ar' else 'en')+'.xlsx'
  assert item('memo').is_hidden()
  block=''
  go(lang)
  assert item("fallback").is_hidden() and p.locator('.cw-widget input[readonly]').count()==0
 go('en','#example-400')
 block='/assets/v/page-'
 item('memo').click()
 item('retry').wait_for()
 assert p.url==base+'/compare/'
 result(1690000,1720000)
 block=''
 switch('ar')
 result(1690000,1720000)
 print('fallback, localized invalid transitions and failed switch passed',flush=True)
 assert not errors,errors


 b.close()
 server.shutdown()
