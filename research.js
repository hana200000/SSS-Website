/* All buyer simulations run in memory, with fixed synthetic inputs. */
(() => {
  'use strict';
  const ar = document.documentElement.lang === 'ar';
  const n = new Intl.NumberFormat(ar ? 'ar-SA-u-nu-latn' : 'en', {maximumFractionDigits: 2});
  const money = value => ar ? n.format(value)+' ريالًا' : 'SAR '+n.format(value);
  const model = document.querySelector('.rs-lab[data-model]');
  if (model) {
    const sliders = Array.from(model.querySelectorAll('input[type=range]'));
    const render = () => {
      const [a,b] = sliders.map(slider => {
        const value = Number(slider.value);
        const label = n.format(value) + (slider.id === 'mix' ? '%' : '');
        document.getElementById(slider.id+'Value').textContent = label;
        slider.setAttribute('aria-valuetext',label);
        return value;
      });
      let result;
      if (model.dataset.model === 'rent') {
        // 1m SAR * (0.83% + mix / 100 * 4.93%), integer SAR at 1% intervals.
        const ref = 8300 + a*493, delta = 40000-ref;
        model.querySelector('[data-ref]').textContent = money(ref);
        result = delta > 0
          ? (ar ? 'الطلب أعلى من المرجع بمقدار ' : 'The request exceeds the reference by ')
          : (ar ? 'الطلب أقل من المرجع بمقدار ' : 'The request falls below the reference by ');
        result = delta === 0 ? (ar ? 'يتساوى الطلب والمرجع.' : 'The request matches the reference.') : result + money(Math.abs(delta)) + '.';
      } else {
        const flex = a*100, fixed = Math.max(a,b)*92, delta = flex-fixed;
        model.querySelector('[data-flex]').textContent = money(flex);
        model.querySelector('[data-fixed]').textContent = money(fixed);
        const label = delta > 0
          ? (ar ? 'الالتزام أوفر بمقدار ' : 'The commitment costs less by ')
          : (ar ? 'الخيار المرن أوفر بمقدار ' : 'Flexibility costs less by ');
        result = delta === 0 ? (ar ? 'تتساوى الفاتورتان.' : 'Both invoices are equal.') : label + money(Math.abs(delta)) + '.';
        result += (ar ? ' نقطة التعادل حسابيًا عند ' : ' Break-even demand is ') + n.format(b*92/100) + (ar ? ' وحدة.' : ' units.');
      }
      model.querySelector('output').textContent = result;
    };
    sliders.forEach(s => s.addEventListener('input',render));
    window.addEventListener('pageshow',render);
    render();
    model.hidden = false;
  }
  const test = document.querySelector('.rs-score');
  if (!test) return;
  const checks = Array.from(test.querySelectorAll('input'));
  const reset = test.querySelector('button');
  const score = () => {
    const count = checks.filter(c => c.checked).length;
    const critical = checks.slice(-2).every(c => c.checked);
    const message = !critical ? (ar ? 'توقّف حتى يتحقق الشرطان الإلزاميان.' : 'Stop until both mandatory checks pass.')
      : count < checks.length ? (ar ? 'صحّح النواقص وأعد الاختبار.' : 'Correct the omissions and retest.')
      : (ar ? 'اكتمل هذا التمرين فقط. اختبر حالة جديدة.' : 'This exercise is complete. Try a fresh case.');
    test.querySelector('output').textContent = n.format(count)+' / '+n.format(checks.length)+' · '+message;
  };
  reset.hidden = false;
  reset.addEventListener('click', () => {
    checks.forEach(c => { c.checked = false; });
    score();
    checks[0].focus();
  });
  test.addEventListener('change',score);
  window.addEventListener('pageshow',score);
  score();
})();
