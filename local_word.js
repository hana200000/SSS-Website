// Generate a draft from one of this site's fixed, macro-free Word packages.
// No user files are accepted. Only the tagged plain-text fields and a status list
// in word/document.xml are edited. All other ZIP members keep their original bytes.
const wordDraft=(()=>{
 const W='http://schemas.openxmlformats.org/wordprocessingml/2006/main';
 const mime='application/vnd.openxmlformats-officedocument.wordprocessingml.document';
 const decoder=new TextDecoder('utf-8',{fatal:true}),encoder=new TextEncoder();
 const get=(n,tag)=>[...n.getElementsByTagNameNS(W,tag)];
 const words=(n,tag)=>get(n,tag)[0];
 const verify=ok=>{if(!ok)throw Error('Unexpected template')};
 function checksum(bytes){
   let crc=-1;
   for(const b of bytes){
     crc^=b;
     for(let bit=0;bit<8;bit++)crc=(crc>>>1)^((crc&1)?0xedb88320:0);
   }
   return (~crc)>>>0;
 }
 // These templates have a single central directory, no extra ZIP fields, no
 // comments, no encryption, no descriptor records and no Zip64 members.
 async function entries(buf){
   const bytes=new Uint8Array(buf),v=new DataView(buf);
   const u16=i=>v.getUint16(i,true),u32=i=>v.getUint32(i,true);
   const end=bytes.length-22;
   verify(end>0&&end<130000&&u32(end)===0x06054b50&&u16(end+20)===0);
   const count=u16(end+10),rows=[];
   let offset=u32(end+16);
   verify(count>1&&count<=64&&offset+u32(end+12)===end);
   for(let i=0;i<count;i++){
     verify(u32(offset)===0x02014b50&&u16(offset+8)===0&&u16(offset+10)===8&&!u16(offset+30)&&!u16(offset+32));
     const n=u16(offset+28),pos=u32(offset+42),size=u32(offset+20),full=u32(offset+24);
     const name=decoder.decode(bytes.slice(offset+46,offset+46+n));
     verify(!name.includes('..')&&!name.startsWith('/')&&!name.includes('\\')&&full<1100000);
     verify(u32(pos)===0x04034b50&&!u16(pos+6)&&u16(pos+8)===8&&!u16(pos+28)&&u16(pos+26)===n);
     const start=pos+30+n;
     verify(decoder.decode(bytes.slice(pos+30,start))===name&&size===u32(pos+18)&&u32(pos+22)===full);
     const row={name,head:bytes.slice(pos,start),meta:bytes.slice(offset,offset+46+n),data:bytes.slice(start,start+size)};
     if(name==='word/document.xml'){
       const s=new Blob([row.data]).stream().pipeThrough(new DecompressionStream('deflate-raw'));
       const raw=new Uint8Array(await new Response(s).arrayBuffer());
       verify(raw.length===full&&checksum(raw)===u32(pos+14));
       row.xml=decoder.decode(raw);
     }
     rows.push(row);offset+=46+n;
   }
   verify(offset===end&&rows.filter(r=>r.xml).length===1);
   return [rows,bytes.slice(end)];
 }
 function fill(xml,code,pairs){
   const doc=new DOMParser().parseFromString(xml,'application/xml');
   verify(doc.documentElement.localName==='document'&&doc.documentElement.namespaceURI===W);
   const used=new Set();
   for(const holder of get(doc,'sdt')){
     const props=words(holder,'sdtPr'),kind=words(props,'tag')?.getAttributeNS(W,'val');
     if(!kind?.startsWith(code+'.'))continue;
     const key=kind.slice(code.length+1);
     if(!pairs.has(key))continue;
     verify(!used.has(key));used.add(key);
     const value=pairs.get(key);
     verify(typeof value==='string'&&value.length<=500&&!/[\u0000-\u0008\u000b-\u001f\ufffe\uffff]/.test(value));
     const menu=words(props,'dropDownList');
     if(menu)verify(get(menu,'listItem').some(x=>x.getAttributeNS(W,'displayText')===value));
     else verify(words(props,'text'));
     words(props,'showingPlcHdr')?.remove();
     const content=words(holder,'sdtContent'),run=words(content,'r');
     verify(run&&get(content,'r').length===1);
     const format=words(run,'rPr');
     words(run,'rStyle')?.remove();
     if(format){
       const color=doc.createElementNS(W,'w:color');color.setAttributeNS(W,'w:val','103D4A');format.append(color);
       // Keep standard Word run styles for Arabic and mixed numerals.
     }
     const lines=value.split('\n');
     for(const child of [...run.childNodes])if(child!==format)child.remove();
     lines.forEach((line,i)=>{
       if(i)run.append(doc.createElementNS(W,'w:br'));
       const text=doc.createElementNS(W,'w:t');
       text.setAttributeNS('http://www.w3.org/XML/1998/namespace','xml:space','preserve');
       text.textContent=line;run.append(text);
     });
   }
   verify(used.size===pairs.size&&used.size>0);
   return encoder.encode('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'+new XMLSerializer().serializeToString(doc.documentElement));
 }
 function output([rows,tail],code,pairs){
   const local=[],meta=[];
   let len=0,total=0;
   for(const row of rows){
     const rec=new DataView(row.meta.buffer);
     if(row.xml){
       // STORE only the updated XML. No ZIP library or recompression is needed.
       row.data=fill(row.xml,code,pairs);
       const length=row.data.length,crc=checksum(row.data);
       for(const [raw,base] of [[row.head,8],[row.meta,10]]){
         const view=new DataView(raw.buffer);
         view.setUint16(base,0,true);
         view.setUint32(base+6,crc,true);view.setUint32(base+10,length,true);view.setUint32(base+14,length,true);
       }
     }
     rec.setUint32(42,len,true);
     local.push(row.head,row.data);len+=row.head.length+row.data.length;
     meta.push(row.meta);total+=row.meta.length;
   }
   const dir=new DataView(tail.buffer);
   dir.setUint32(12,total,true);dir.setUint32(16,len,true);
   return new Blob([...local,...meta,tail],{type:mime});
 }
 return async (a,code,pairs,expected)=>{
   const uri=new URL(a.href);
   verify(uri.origin===location.origin&&/^\/assets\/records\/[a-z]+-(en|ar)\.docx$/.test(uri.pathname)&&!uri.search&&!uri.hash);
   const response=await fetch(uri.href,{credentials:'omit',redirect:'error',referrerPolicy:'no-referrer'});
   verify(response.ok&&response.url===uri.href);
   const buf=await response.arrayBuffer();
   verify(buf.byteLength<130000&&buf.byteLength>14000);
   const sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',buf))).map(c=>c.toString(16).padStart(2,'0')).join('');
   verify(expected===sha);
   return output(await entries(buf),code,pairs);
 };
})();
