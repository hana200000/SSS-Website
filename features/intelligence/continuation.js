// Bundled once per tool. Destinations are fixed local paths or controls on this page.
function ssStudioNext(destination, label, guidance) {
  'use strict';
  const ar = document.documentElement.lang === 'ar';
  const result = document.getElementById('iq-result');
  const save = document.getElementById('iq-save');
  const next = document.createElement('div');
  next.className = 'iq-next';
  const heading = document.createElement('h3');
  heading.textContent = ar ? 'الخطوة التالية' : 'Next step';
  const tip = document.createElement('p');
  tip.textContent = guidance;
  const reminder = document.createElement('p');
  reminder.id = 'iq-reminder';
  reminder.textContent = ar
    ? 'نزّل نسخة قبل تغيير الأداة أو اللغة. تبقى مدخلاتك في هذه الصفحة فقط.'
    : 'Download a copy before switching tools or languages. Your entries stay on this page.';
  next.append(heading, tip, reminder);

  // Keep the original download handlers, including the calendar option on renewals.
  const inline = result.contains(save);
  const actions = inline ? save.parentElement : document.createElement('div');
  if (!inline) {
    actions.className = 'iq-actions';
    const copy = document.createElement('button');
    copy.type = 'button';
    copy.textContent = save.textContent;
    copy.addEventListener('click', () => save.click());
    actions.append(copy);
  }
  actions.querySelector('.iq-follow')?.remove();
  const local = typeof destination !== 'string';
  const follow = document.createElement(local ? 'button' : 'a');
  follow.className = 'secondary iq-follow';
  follow.textContent = label;
  follow.setAttribute('aria-describedby', reminder.id);
  if (local) {
    follow.type = 'button';
    follow.addEventListener('click', () => {
      destination.focus({preventScroll:true});
      destination.scrollIntoView({block:'center',behavior:'instant'});
    });
  } else {
    follow.href = (ar ? '/ar/' : '/') + destination;
    follow.referrerPolicy = 'no-referrer';
  }
  actions.append(follow);
  next.append(actions);
  result.querySelector('.iq-next')?.remove();
  result.append(next);
}
