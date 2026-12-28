'use strict';
const assert=require('node:assert/strict');
const L=require('./features/lines-model.js');
const parse=text=>{const x=L.read(text);assert.ok(x.ok);return x.grid};
const source='item\tunit\tqty\tA\tB\tC\nfees\t-\t-\t232.75\t3\t4\nأ١\tصندوق\t25\t74.5\tx\t7.5\nB2\tkg\t555\t0\t12.97\t35.7';
const base=parse(source);
const ref='Case-17';
const template=L.responseSheet(base.lines,ref);
assert.equal(template.text,'item\tunit\tqty\tunit_price_SAR_exVAT\nreference\tCase-17\t-\t-\nfees\t-\t-\t\nأ١\tصندوق\t25\t\nB2\tkg\t555\t');
const reply='item\tunit\tqty\tunit_price_SAR_exVAT\nreference\tCase-17\t-\t-\nfees\t-\t-\t١٤٫٢٥\nB2\tkg\t٥٥٥\tx\nأ١\tصندوق\t25\t4.9377';
const changed=L.mergeResponse(base,'B',ref,reply);
assert.equal(changed.ok,true);
assert.equal(changed.target,1);
assert.deepEqual(changed.grid,parse(source.replace('3\t4\n','14.25\t4\n').replace('74.5\tx','74.5\t4.9377').replace('12.97','x')));
assert.deepEqual(base,parse(source));
let rejected=0;
for(const code of ['','?','1',' Case-17','=ABC','X\u2066','رد\u200b','a\tb','@','-','*','\ufeffA','ر'.repeat(25)]){
  assert.equal(L.responseSheet(base.lines,code).ok,false);
  assert.equal(L.mergeResponse(base,'B',code,reply).ok,false);
  rejected+=2;
}
for(const bad of [template.text,source,reply.replace('25\t4.9377','25\t'),reply.replace('14.25','').replace('١٤٫٢٥','-1'),
  reply.replace('١٤٫٢٥','1.005'), reply.replace('Case-17','case-17'), reply.replace('SAR','USD'),
  reply.replace('B2','B3'),reply.replace('أ١','B2'),reply.replace('أ١','أ1'),
  reply.replace('صندوق','كرتون'),reply.replace('٥٥٥','556'),reply.replace('4.9377','4.93773'),
  reply.replace('4.9377','=1+2'),reply.replace('\tx','\t2\t3'),reply.replace('B2','B\u200e2'),
  reply.replace('B2\tkg\t٥٥٥\tx\n',''),reply+'\nB2\tkg\t555\t5',reply+'\t',reply+'\n\n']){
  assert.equal(L.mergeResponse(base,'C',ref,bad).ok,false,bad);rejected++;
}
assert.equal(L.mergeResponse(base,'F',ref,reply).ok,false);
assert.equal(L.mergeResponse(base,'B',ref,reply.replace('4.9377','x')).ok,true);
let seed=122626;const rnd=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%n};
let tests=0,checked=0;
for(let z=0;z<6000;z++){
  const sellers=[...'ABCDEF'].slice(0,2+rnd(5)),m=sellers.length,n=1+rnd(22);
  const cols=()=>sellers.map(()=>String(100000+rnd(500000)));
  let s='item\tunit\tqty\t'+sellers.join('\t')+'\nfees\t-\t-\t'+cols().join('\t');
  for(let i=0;i<n;i++)s+='\nPart-'+i+'\tbox\t'+(i+25)+'\t'+cols().join('\t');
  const grid=parse(s);
  const file=L.responseSheet(grid.lines,ref).text;
  assert.equal(file,L.responseSheet(grid.lines.map(({id,unit,qty})=>({id,unit,qty})),ref).text);
  assert(!/\d{6}/.test(file));
  const index=rnd(m);
  const rows=file.split('\n');
  rows[2]+='200.10';
  const other=rows.splice(3).reverse().map((row,i)=>row+String(5+i));
  const updated=L.mergeResponse(grid,sellers[index],ref,rows.concat(other).join('\r\n'));
  assert.equal(updated.ok,true);
  for(let j=0;j<m;j++){
    assert.equal(updated.grid.fees[j],j===index?20010n:grid.fees[j]);
    for(let i=0;i<n;i++){
      assert.equal(updated.grid.lines[i].prices[j],j===index?BigInt(n+4-i)*10000n:grid.lines[i].prices[j]);
      checked++;
    }
  }
  assert.deepEqual(grid,parse(s));tests++;
}
console.log('PASS',{tests,checked,rejected:rejected+1});
