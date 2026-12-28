    // Runs inside the paired contact page's form initializer (see contact.py).
    const label = submit.textContent;
    const counter = $('message-count');
    const summary = $('inquiry-errors');
    const direct = document.querySelector('.contact aside a[href^="mailto:"]');
    const count = () => {
      // Use the same units the browser uses for maxlength, even for emoji.
      const remaining = message.maxLength - message.value.length;
      const value = remaining.toLocaleString(lang);
      counter.dataset.remaining = String(remaining);
      counter.toggleAttribute('data-low', remaining <= 100);
      counter.textContent = t(value + (remaining === 1 ? ' character left' : ' characters left'),
                              'الأحرف المتبقية ' + value);
    };
    const showErrors = invalid => {
      const links = invalid.map(field => {
        const item = document.createElement('li');
        const link = document.createElement('a');
        link.href = '#' + field.id;
        link.textContent = errors[field.id];
        link.addEventListener('click', event => {
          event.preventDefault();
          field.focus();
          field.scrollIntoView({block: 'center'});
        });
        item.append(link);
        return item;
      });
      summary.querySelector('ul').replaceChildren(...links);
      summary.hidden = !links.length;
    };
    count();
    topic.addEventListener('change', count);
    lifetime.listen(window, 'pageshow', () => { setTopic(); count(); });
    const states = {
      sending: t('Sending…', 'جارٍ الإرسال…'),
      success: t('Thank you. Your inquiry was submitted. No further action is needed.',
                 'شكرًا لك. تم إرسال استفسارك ولا يلزمك أي إجراء آخر.'),
      error: t('We couldn’t confirm delivery. Your message may still arrive. Sending it again could create a duplicate. Your text is still here if you need a copy.',
               'تعذّر تأكيد الإرسال. قد تصل رسالتك لاحقًا، وقد يؤدي إرسالها من جديد إلى وصول نسختين. أبقينا النص هنا لتتمكّن من نسخه.')
    };
    const copyMessage = () => {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'copy-inquiry';
      button.textContent = t('Copy message text', 'نسخ نص الرسالة');
      button.addEventListener('click', async () => {
        try {
          await navigator.clipboard.writeText(message.value);
          button.textContent = t('Message text copied', 'نُسخ نص الرسالة');
        } catch {
          button.textContent = t('Use Copy on your device', 'اختر «نسخ» من قائمة الجهاز');
          message.focus();
          message.select();
        }
      });
      return button;
    };
    const show = state => {
      feedback.dataset.state = state;
      feedback.classList.toggle('fail', state === 'error');
      feedback.textContent = states[state] || '';
      if (state === 'sending') {
        feedback.textContent = t('Please keep this page open. Confirmation can take a minute or two.',
                                 'يُرجى إبقاء الصفحة مفتوحة. قد يستغرق تأكيد الإرسال دقيقة أو دقيقتين.');
        feedback.scrollIntoView({block:'nearest'});
      }
      if (state === 'error' && direct) {
        // Never put the visitor's message, email or topic in a mailto URL.
        const link = direct.cloneNode(true);
        link.dir = 'ltr';
        feedback.append(document.createElement('br'), t('Direct email ', 'البريد المباشر '), link);
        if (message.value.trim()) feedback.append(copyMessage());
      }
      submit.textContent = state === 'sending' ? states.sending : label;
    };
    lifetime.showInquiryStatus = show;
    form.noValidate = true;
    form.addEventListener('input', event => {
      if (event.target === message) count();
      if (event.target.getAttribute('aria-invalid') === 'true') {
        validate(event.target);
        showErrors(required.filter(field => field.getAttribute('aria-invalid') === 'true'));
      }
      if (!submit.disabled) show('');
    });
    form.addEventListener('submit', async event => {
      event.preventDefault();
      // A language fetch replaces the form. Do not start a delivery mid-switch.
      if (submit.disabled || document.querySelector('a.language[aria-busy=true]')) return;
      const invalid = required.filter(field => !validate(field));
      showErrors(invalid);
      if (invalid.length) { invalid[0].focus(); return; }
      if ($('website').value) { show('error'); feedback.focus(); return; }

      const title = topic.selectedOptions[0].textContent.trim();
      const fields = new URLSearchParams({
        name: $('fullname').value.trim(),
        email: $('email').value.trim(),
        topic: title,
        message: message.value.trim(),
        _subject: 'SS Sphere | ' + title,
        _honey: ''
      });
      if ($('org').value.trim()) fields.set('organization', $('org').value.trim());
      const controls = Array.from(form.elements).filter(field => !field.disabled);
      controls.forEach(field => { field.disabled = true; });
      form.setAttribute('aria-busy', 'true');
      show('sending');
      const controller = new AbortController();
      // Delivery may outlast a short mobile request. Wait for confirmation
      // without prompting a duplicate or reporting a premature failure.
      const slow = setTimeout(() => {
        feedback.textContent = t('Still waiting for confirmation. Keep this page open. There’s no need to send again.',
                                 'ما زلنا ننتظر تأكيد الإرسال. أبقِ الصفحة مفتوحة ولا تُعد الإرسال.');
        feedback.scrollIntoView({block:'nearest'});
      }, 20000);
      // A valid bilingual submission can take longer than 90 seconds.
      // This is one POST throughout. Neither progress notice initiates a retry.
      const delayed = setTimeout(() => {
        feedback.textContent = t('This is taking longer than usual. Your message may already be on its way. Please leave this tab open for confirmation.',
                                 'استغرق الإرسال وقتًا أطول من المعتاد. قد تكون رسالتك في طريقها إلينا. يُرجى إبقاء هذه الصفحة مفتوحة حتى يظهر التأكيد.');
      }, 75000);
      const timer = setTimeout(() => controller.abort(), 150000);
      try {
        const response = await fetch(form.dataset.endpoint, {
          method: 'POST', headers: {Accept: 'application/json'}, body: fields,
          credentials: 'omit', referrerPolicy: 'origin', redirect: 'error',
          signal: controller.signal
        });
        if (!response.ok) throw new Error('Submission rejected');
        const result = await response.json();
        if ((result.success !== true && result.success !== 'true') ||
            /activat|confirm your email/i.test(String(result.message || ''))) {
          throw new Error('Submission unconfirmed');
        }
        form.reset();
        autoMessage = '';
        setTopic();
        count();
        show('success');
      } catch {
        // A timeout can occur after acceptance. Never automatically re-send.
        show('error');
      } finally {
        clearTimeout(timer);
        clearTimeout(delayed);
        clearTimeout(slow);
        controls.forEach(field => { field.disabled = false; });
        form.removeAttribute('aria-busy');
        feedback.focus({preventScroll:true});
        feedback.scrollIntoView({block:'nearest'});
      }
    });
