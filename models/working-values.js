  // Keep the original per-calculator state in memory only. Ask before changing
  // it, including any eligibility decisions that happen to match the example.
  function hasWork(m){
    const entry=data.get(m.id);
    if(!entry || m.fields.every(f=>entry[f.key]===''))return false;
    return m.fields.some(f=>entry[f.key]!==String(f.example)) ||
      (m.id==='evaluation' && confirmed.size>0);
  }
  function allowReplacement(action){
    if(action==='reset'){
      return !models.some(hasWork) || window.confirm(tr(
        'Reset all calculators? This discards your changes, including those in other calculators.',
        'هل تريد إعادة ضبط كل الحاسبات؟ ستفقد تعديلاتك، بما فيها ما أدخلته في الحاسبات الأخرى.'
      ));
    }
    if(!hasWork(model))return true;
    return window.confirm(action==='clear' ? tr(
      'Clear your inputs in this calculator? Your other calculators will keep their figures.',
      'هل تريد مسح مدخلات هذه الحاسبة؟ ستبقى بيانات الحاسبات الأخرى كما هي.'
    ) : tr(
      'Replace your inputs in this calculator with the example? Your other calculators will keep their figures.',
      'هل تريد استبدال مدخلات هذه الحاسبة بأرقام المثال؟ ستبقى بيانات الحاسبات الأخرى كما هي.'
    ));
  }
