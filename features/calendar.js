/* Gregorian calendar labels, independent of the device's local time zone.
   Empty optional fields and invalid dates are distinct. */
const CalendarDay=(()=>{
 'use strict';
 const millis=86400000;
 const digits=s=>s.replace(/[٠-٩۰-۹]/g,c=>String(c.charCodeAt(0)&15));
 function iso(s){
   if(typeof s!=='string')return null;
   const value=digits(s.trim());
   if(value==='')return '';
   const match=/^([0-9]{4})-([0-9]{2})-([0-9]{2})$/.exec(value);
   if(!match)return null;
   const y=+match[1],m=+match[2],d=+match[3];
   if(!y||m<1||m>12||d<1)return null;
   const leap=y%4===0&&(y%100!==0||y%400===0);
   const days=[31,leap?29:28,31,30,31,30,31,31,30,31,30,31];
   return d<=days[m-1]?value:null;
 }
 function ordinal(s){
   const d=iso(s);
   if(!d)return null;
   return Date.parse(d+'T00:00:00Z')/millis;
 }
 function label(n){
   if(!Number.isSafeInteger(n)||n < -719162||n > 2932896)return null;
   return new Date(n*millis).toISOString().slice(0,10);
 }
 // Some engines implement date as plain text. Keep the hint in the page,
 // never infer the month from an ambiguous date and never export invalid text.
 function optional(input,ar){
   const message=document.createElement('span');
   message.className='sp-note';
   message.id=input.id+'-calendar';
   input.after(message);
   const existing=input.getAttribute('aria-describedby');
   input.setAttribute('aria-describedby',[existing,message.id].filter(Boolean).join(' '));
   input.min='0001-01-01';input.max='9999-12-31';
   const hint=input.type==='date'?'':(ar?'مثال للتاريخ الميلادي 2028-01-31':'Date format 2028-01-31');
   if(input.type!=='date'){
     input.dir='ltr';
     input.placeholder='YYYY-MM-DD';
   }
   return ()=>{
     const value=input.disabled?'':input.validity?.badInput?null:iso(input.value);
     if(value===null)input.setAttribute('aria-invalid','true');
     else input.removeAttribute('aria-invalid');
     const info=value!==null?hint:ar?'لن يُحفظ هذا التاريخ. أدخل تاريخًا صحيحًا مثل 2028-01-31.':
         'This date will be left out. Enter a valid date such as 2028-01-31.';
     if(info!==message.textContent)message.textContent=info;
     message.hidden=!info;
     return value??'';
   };
 }
 return Object.freeze({iso,ordinal,label,optional});
})();
if(typeof module!=='undefined'&&module.exports)module.exports=CalendarDay;
