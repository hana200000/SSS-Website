"""Linked worked amounts. All values are illustrative, in SAR before tax."""
from html import escape as e
from decision_records import RECORDS

# Each value answers a different question. An evaluation basket is never posted to the order ledger.
MILESTONES = (
 ('funding',180000,('Check authority','فحص الصلاحية'),
  ('Check all three years. Reserve only 60,000 for the first. The two-year option is inactive.',
   'افحص صلاحية السنوات الثلاث. احجز 60,000 للسنة الأولى فقط. لم يُفعّل خيار السنتين.'),
  'M12 2 4 5v6q0 7 8 11 8-4 8-11V5Z M8 11l3 3 5-6'),
 ('evaluate',52800,('Compare the bids','مقارنة العرضين'),
  ('For 12 visits and 6 calls, B is 2,400 below A. The shared 4,000 parts allowance does not affect the ranking.',
   'عند احتساب 12 زيارة و6 بلاغات، يقلّ عرض ب عن عرض أ بمبلغ 2,400. لا يؤثّر مخصّص القطع المشترك البالغ 4,000 في الترتيب.'),
  'M3 20h18 M6 16V8h4v8H6Z M14 16V3h4v13h-4Z'),
 ('order',12000,('Release the order','إصدار أمر الشراء'),
  ('One order covers 3 visits at 4,000 each. The uncommitted annual balance is 48,000.',
   'أمر واحد لثلاث زيارات بقيمة 4,000 لكل زيارة. الرصيد السنوي غير الملتزم به 48,000.'),
  'M5 2h10l4 4v16H5Z M14 2v5h5 M8 11h8 M8 15h8 M8 18h4'),
 ('pay',8000,('Review for payment','مراجعة المستحق'),
  ('Two visits have signed acceptance. Check the terms and obtain independent approval before paying.',
   'قُبلت زيارتان بمحضرين موقّعين. راجع الشروط واحصل على اعتماد مستقل قبل السداد.'),
  'M5 2h14v20l-3-2-4 2-4-2-3 2Z M8 11l3 3 5-6'),
 ('exit',4000,('Keep the dispute open','متابعة الاعتراض'),
  ('The restart test at site C failed. Name an owner to resolve the dispute. This amount is separate from the parts allowance.',
   'أخفق اختبار إعادة التشغيل في الموقع ج. حدّد مسؤولًا عن تسوية الاعتراض. هذا المبلغ مستقل عن مخصّص القطع.'),
  'M12 3a9 9 0 1 0 0 18 9 9 0 1 0 0-18Z M12 7v6 M12 16v.3')
)
def headline(ar):
    return 'تتبّع المبالغ في عقد الصيانة' if ar else 'Follow the money through the contract'
def trail(lang,linked=False):
    ar=lang=='ar'
    def icon(path):
        return f'<svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><path d="{path}"/></svg>'
    instruction=('مبالغ افتراضية بالريال قبل الضريبة. اختر مبلغًا لمراجعة دليله. لكل مبلغ غرض مختلف، فلا تجمعها.'
        if ar else 'Illustrative SAR amounts before tax. Select an amount to see its evidence. Each has a different purpose. Do not add them together.')
    steps=''
    for key,cost,title,point,shape in MILESTONES:
        code=RECORDS[key]['code']
        target='sx-'+key+'-example' if linked else key
        steps+=f'''<li><a href="#{target}" data-cash="{key}">
        <span class="ct-icon">{icon(shape)}</span>
        <span class="ct-amount"><bdi dir="ltr">{cost:,}</bdi><strong>{e(title[ar])}</strong></span>
        <span class="ct-reason">{e(point[ar])}</span><span class="ct-show"><bdi dir="ltr">{code}</bdi>{icon('M3 12h17m-7-7 7 7-7 7')}</span>
        </a></li>'''
    return f'<div class="ct-flow"><p>{e(instruction)}</p><ol>{steps}</ol></div>'
def website(lang):
    ar=lang=='ar'
    title=headline(ar)
    note='5 قرارات' if ar else '5 decisions'
    return f'''<details class="ct-journey" id="case-amounts">
    <summary><span>{title}</span><span>{note}</span></summary>{trail(lang,linked=True)}</details>'''
def example_state(key):
    return ' open' if any(key==entry[0] for entry in MILESTONES) else ''
def back_link(lang,key):
    if not any(key==entry[0] for entry in MILESTONES):return ''
    title='عرض المبالغ الخمسة' if lang=='ar' else 'See all five amounts'
    return f'<button type="button" class="op-only ct-return" data-return-cash="{key}" aria-controls="case-amounts">{title}</button>'
