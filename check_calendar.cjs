'use strict';
const C=require('./features/calendar.js'),assert=require('node:assert/strict');
const day=86400000;
let valid=0,invalid=0;
for(let year=1900;year<2300;year++)for(let month=1;month<=12;month++)for(let d=1;d<=31;d++){
 const want=year+'-'+String(month).padStart(2,'0')+'-'+String(d).padStart(2,'0');
 const instant=Date.UTC(year,month-1,d);
 const actual=new Date(instant).toISOString().slice(0,10);
 if(actual!==want){
    assert.equal(C.iso(want),null);assert.equal(C.ordinal(want),null);invalid++;
 }else{
    assert.equal(C.iso(want),want);assert.equal(C.ordinal(want),instant/day);
    assert.equal(C.label(instant/day),want);valid++;
 }
}
assert.equal(valid,146097);
for(const value of ['0001-01-01','0099-04-30','0100-01-01','9999-12-31'])assert.equal(C.label(C.ordinal(value)),value);
for(const bad of ['2027-2-03','0','0000-04-02','2026-01-01T12:30:00Z','01-01-2026','2029-02-29','2028-13-20','2028-02-00','2028-00-31','10000-01-01',null,true,20281231]){
 assert.equal(C.iso(bad),null);assert.equal(C.ordinal(bad),null);
}
for(const bad of [1.1,NaN,'12',null,2932897,-719163])assert.equal(C.label(bad),null);
for(const value of ['٢٠٢٨-٠٢-٢٩','۲۰۲۸-۰۲-۲۹','2028-02-29'])assert.equal(C.iso(value),'2028-02-29');
assert.equal(C.iso(''),'');assert.equal(C.ordinal(''),null);
console.log('PASS calendar',valid,'valid and',invalid,'impossible days in 400 years, boundaries, invalid forms and three numeral sets');
