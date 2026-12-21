    // Runs inside the paired contact page's form initializer (see contact.py).
    const label = submit.textContent;
    const states = {
      sending: t('Sending…', 'جارٍ الإرسال…'),
      success: t('Thank you. Your inquiry was submitted. No further action is needed.',
                 'شكرًا لك. تم إرسال استفسارك ولا يلزمك أي إجراء آخر.'),
      error: t('We couldn’t confirm delivery. Your message is still here. Check your connection and try again, or email me directly.',
               'تعذّر تأكيد الإرسال. رسالتك ما زالت هنا. تحقّق من اتصالك وحاول مرة أخرى، أو راسلني عبر البريد الإلكتروني مباشرةً.')
    };
    const show = state => {
      feedback.dataset.state = state;
      feedback.classList.toggle('fail', state === 'error');
      feedback.textContent = states[state] || '';
      submit.textContent = state === 'sending' ? states.sending : label;
    };
    lifetime.showInquiryStatus = show;
    form.noValidate = true;
    form.addEventListener('input', event => {
      if (event.target.getAttribute('aria-invalid') === 'true') validate(event.target);
      if (!submit.disabled) show('');
    });
    form.addEventListener('submit', async event => {
      event.preventDefault();
      // A language fetch replaces the form. Do not start a delivery mid-switch.
      if (submit.disabled || document.querySelector('a.language[aria-busy=true]')) return;
      const invalid = required.filter(field => !validate(field));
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
      const timer = setTimeout(() => controller.abort(), 18000);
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
        show('success');
      } catch {
        // A timeout can occur after acceptance. Never automatically re-send.
        show('error');
      } finally {
        clearTimeout(timer);
        controls.forEach(field => { field.disabled = false; });
        form.removeAttribute('aria-busy');
        feedback.focus({preventScroll:true});
        feedback.scrollIntoView({block:'nearest'});
      }
    });
