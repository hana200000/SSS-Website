  // Keep true endpoints distinct from rounded near misses. Accept a localized
  // formatter and return the number only, leaving the unit to the caller.
  function percentNumber(raw, shown, format, places=2) {
    const step=10**(-places);
    if(raw>0 && shown===0)return '<'+format(step);
    if(raw<0 && shown===0)return '<'+format(0);
    if(raw<100 && shown===100)return '>'+format(100-step);
    if(raw>100 && shown===100)return '>'+format(100);
    return format(shown);
  }
