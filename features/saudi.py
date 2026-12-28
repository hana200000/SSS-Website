"""Point to the official Arabic instruments. No automatic legal determination."""
from html import escape

# (Umm Al-Qura record, publication date, instrument, place to look, question)
SOURCES = (
    ('4001762', '2026-09-04',
     ('Government Tenders and Procurement Law', 'نظام المنافسات والمشتريات الحكومية'),
     ('Articles 100 and 101', 'المادتان ١٠٠ و١٠١'),
     ('Article 101 specifies 120 days from publication. Confirm the effective date with the responsible authority.',
      'تحدّد المادة ١٠١ بدء العمل بالنظام بعد مضي ١٢٠ يومًا من تاريخ النشر. تحقّق من تاريخ النفاذ لدى الجهة المختصّة.')),
    ('4001760', '2026-09-04',
     ('Council of Ministers Decision 199', 'قرار مجلس الوزراء رقم ١٩٩'),
     ('Clauses II to V', 'البنود من ثانيًا إلى خامسًا'),
     ('When was the work put out to tender? Check the transition provisions and any exceptions that apply to the entity or project.',
      'متى طُرحت المنافسة؟ راجع الأحكام الانتقالية وأي استثناءات تخصّ الجهة أو المشروع.')),
    ('4002572', '2026-12-04',
     ('Minister of Finance Decision 443', 'قرار وزير المالية رقم ٤٤٣'),
     ('Clause II', 'البند ثانيًا'),
     ('The decision ties the start of the regulations to the start of the law. Record both references in the file.',
      'يربط القرار بدء العمل باللائحة ببدء العمل بالنظام. دوّن المرجعين في ملف المنافسة.')),
    ('4002573', '2026-12-04',
     ('Implementing regulations', 'اللائحة التنفيذية لنظام المنافسات والمشتريات الحكومية'),
     ('Applicable article and any amendments', 'المادة المنطبقة وأي تعديلات'),
     ('Locate the provision for your procedure. Check for later amendments and confirm the applicable version before relying on it.',
      'حدّد المادة التي تتناول الإجراء المطلوب. تحقّق من أي تعديلات لاحقة ومن النسخة المنطبقة قبل الاستناد إليها.')),
)


def gazette(ar):
    def t(en, arabic):
        return arabic if ar else en
    heading = t('Which rules apply to this tender?', 'ما الأحكام التي تنطبق على هذه المنافسة؟')
    intro = t('Start with the official Arabic texts in Umm Al-Qura. The dates below are publication dates.',
              'ابدأ بالنصوص الرسمية في جريدة أم القرى. التواريخ أدناه هي تواريخ النشر.')
    out = f'<article class="dk-gazette"><h3>{heading}</h3><p>{intro}</p><ol role="list">'
    for number, date, title, ref, question in SOURCES:
        month = {'09': t('September', 'سبتمبر'), '12': t('December', 'ديسمبر')}[date[5:7]]
        display = t('4 ' + month + ' 2026', '٤ ' + month + ' ٢٠٢٦')
        out += (f'<li><div><a hreflang="ar" rel="noreferrer external" data-publication="{date}" '
                f'data-cite="{escape(ref[ar])}" href="https://www.uqn.gov.sa/decisions-and-regulations/{number}">'
                f'{title[ar]}</a><span>{ref[ar]} · <time datetime="{date}">{display}</time></span></div>'
                f'<p>{question[ar]}</p></li>')
    out += '</ol></article>'
    return out
