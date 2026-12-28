/* Independent decision table. Every possible category, risk, scope and supply combination. */
const assert = require('node:assert/strict');
const model = require('./features/brief-model.js');
let cases=0;
for(const kind of ['','goods','service','renew']){
 for(const scope of ['','defined','open']){
  for(const supply of ['','one','unknown','several']){
   for(let i=0;i<8;i++){
    const draft={kind,scope,supply,critical:!!(i&1),access:!!(i&2),recurring:!!(i&4),days:'۰',goal:'<test> 📝',test:'انطباق المواصفات'};
    const {missing,checks,route,days}=model.review(draft);
    assert.equal(days,0);
    const expected=['kind','scope','supply'].filter(k=>!draft[k]);
    assert.deepEqual(missing,expected);
    const table={'goods-unknown':'market','goods-one':'source','goods-several':'quote','service-unknown':'market','service-one':'source','service-several':'proposal'};
    assert.equal(route,kind==='renew'?'renewal':scope==='defined'&&table[kind+'-'+supply]||'define');
    const required={expiry:kind==='renew',sole:supply==='one',backup:!!(i&1),data:!!(i&2),cost:!!(i&4)};
    assert.deepEqual(checks,['need','money','method',...Object.keys(required).filter(k=>required[k])]);
    assert.deepEqual(model.restore(model.serialize({...draft,need:true,approval:'OK'})),draft);
    cases++;
   }
  }
 }
}
for(const [s,n] of Object.entries({'':null,'٩':9,'٠':0,'۳٬۶۵۰':3650,'0,001':1,'3,651':-1,'2 000':-1,'4.50':-1,'۱٫۲':-1,'01e2':-1,'0x10':-1,'1,1':-1,'3٬٬100':-1,'-3':-1,'٣٥٥٥':3555,'00000':-1,' 0 ':0})){
 assert.equal(model.parseDays(s),n,s);
}
for(const s of ['\u200f','\u061c','\u2060','\u0640','\u0651','\u034f','\u200b\u200c\u200d'])assert(!model.present(s));
for(const s of ['B19','مرفق ٢','\u200fنص','تَوريد'])assert(model.present(s));
const draft={kind:'goods',scope:'defined',supply:'one',critical:false,access:false,recurring:false,days:'1',goal:'\ufeff  \u200f',test:'\u2066  '};
assert.deepEqual(model.review(draft).missing,['goal','test']);
assert.equal(model.clean('📝\u202e  <ا> \n & \rDATA'),'📝 <ا> & DATA');
for(const change of [{kind:'item'},{goal:123},{goal:'x'.repeat(181)},{days:'9999'},{critical:'false'},{days:'1.2'},{extra:1},{test:'\ud800'},{goal:'\u202eABC'},{need:true}]){
 const obj=JSON.parse(model.serialize(draft));Object.assign(obj.fields,change);
 assert.throws(()=>model.restore(JSON.stringify(obj)));
}
console.log('PASS',cases,'intake decisions and round trips, 17 time boundaries, missing text, 10 rejected mutations');
