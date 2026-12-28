// Standalone editable Word memo. Only text nodes contain visitor-entered text.
function briefDocument(m,ar){
  const T=(en,arabic)=>ar?arabic:en;
  const xml=s=>BriefModel.clean(String(s)).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
  const ns='http://schemas.openxmlformats.org/wordprocessingml/2006/main';
  const rel='http://schemas.openxmlformats.org/officeDocument/2006/relationships';
  const pkg='http://schemas.openxmlformats.org/package/2006/relationships';
  const mime='application/vnd.openxmlformats-officedocument.wordprocessingml.';
  const green='08635F', navy='082D4A', gray='3D5A6D', ochre='804411';
  const rtl=ar?'<w:rtl/>':'';
  const direction=ar?'<w:bidi/>':'';
  const run=(text,{size=21,color=navy,bold=false,ltr=false}={})=>
    '<w:r><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/>'+
    (bold?'<w:b/><w:bCs/>':'')+'<w:color w:val="'+color+'"/><w:sz w:val="'+size+'"/><w:szCs w:val="'+(size+2)+'"/>'+(ltr?'<w:rtl w:val="0"/>':rtl)+
    '<w:lang w:val="'+T('en-US','ar-SA')+'" w:bidi="ar-SA"/></w:rPr><w:t xml:space="preserve">'+xml(text)+'</w:t></w:r>';
  const p=(runs,style='',gap=90,keep=false)=>'<w:p><w:pPr>'+(style?'<w:pStyle w:val="'+style+'"/>':'')+
    (keep?'<w:keepNext/>':'')+'<w:keepLines/>'+direction+'<w:spacing w:before="'+(style==='Heading1'?115:0)+'" w:after="'+gap+'" w:line="271" w:lineRule="auto"/>'+
    '<w:jc w:val="left"/></w:pPr>'+runs+'</w:p>';
  const h=s=>p(run(s,{size:25,bold:true,color:green}),'Heading1',95,true);
  const cp=(s,sz,bold,clr)=>p(run(s,{size:sz,bold,color:clr}),'',55);
  const sections=[
    p(run('SS SPHERE    /    '+m.label+'    ·    '+m.status,{size:19,color:green,bold:true}),'',104,true),
    p(run(m.title,{size:34,bold:true}),'Title',115,true),
    p(run(m.why,{size:22}), '',155),
    h(T('Request for review','الطلب محل المراجعة')),
    ...m.facts.map(([name,value])=>p(run(name,{bold:true})+run('   ·   '+value,{color:gray,ltr:ar&&/^[a-z0-9]/iu.test(value)}),'',67)),
    p(run(m.required,{size:21,bold:true,color:m.missing?ochre:green}),'',90),
    h(T('Evidence and responsibilities','الأدلة والمسؤوليات'))
  ];
  const widths=[5080,2230,2050];
  const cell=(text,idx,heading,i,open=false)=>{
    const fill=heading?navy:i%2?'EFF6F6':'F7FAFC';
    const color=heading?'FFFFFF':idx===2?(open?ochre:green):navy;
    return '<w:tc><w:tcPr><w:tcW w:w="'+widths[idx]+'" w:type="dxa"/><w:shd w:val="clear" w:fill="'+fill+'"/><w:vAlign w:val="center"/></w:tcPr>'+cp(text,20,heading||idx===2,color)+'</w:tc>';
  };
  const row=(items,i,heading=false,open=false)=>'<w:tr><w:trPr><w:cantSplit/>'+(heading?'<w:tblHeader/>':'')+'</w:trPr>'+
    items.map((x,j)=>cell(x,j,heading,i,open)).join('')+'</w:tr>';
  sections.push('<w:tbl><w:tblPr>'+(ar?'<w:bidiVisual/>':'')+'<w:tblW w:w="9360" w:type="dxa"/><w:tblLayout w:type="fixed"/><w:tblCellMar>'+
     '<w:top w:w="46" w:type="dxa"/><w:left w:w="98" w:type="dxa"/><w:bottom w:w="12" w:type="dxa"/><w:right w:w="98" w:type="dxa"/>'+
     '</w:tblCellMar><w:tblCaption w:val="'+T('Evidence checks','مراجعة الأدلة')+'"/></w:tblPr><w:tblGrid>'+widths.map(w=>'<w:gridCol w:w="'+w+'"/>').join('')+'</w:tblGrid>'+
     row([T('Check','الإجراء'),T('Owner','المسؤول'),T('Status','الحالة')],0,true)+
     m.checks.map((r,i)=>row([r.label,r.role,r.done?T('Marked complete','مؤكّد من المستخدم'):T('Open','بانتظار المراجعة')],i,false,!r.done)).join('')+'</w:tbl>');
  sections.push(p(run(m.count,{size:20,bold:true,color:green}),'',105),
    h(T('Review with the request owner','ناقش مع صاحب الطلب')),
    p(run(m.next.join('   ·   '))),
    p(run(m.warning,{size:20,color:gray,bold:true}),'',85,true),
    p(run('ss-sphere.com',{size:18,color:green,ltr:true})),
    '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="990" w:right="1273" w:bottom="990" w:left="1273" w:header="400" w:footer="400" w:gutter="0"/>'+
      direction+'</w:sectPr>');
  const style=(id,name,extra='')=>'<w:style w:type="paragraph" w:styleId="'+id+'"'+(id==='Normal'?' w:default="1"':'')+'><w:name w:val="'+name+'"/>'+
    (id==='Normal'?'':'<w:basedOn w:val="Normal"/>')+'<w:qFormat/>'+extra+'</w:style>';
  return zip({
    '[Content_Types].xml':'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="'+mime+'document.main+xml"/><Override PartName="/word/styles.xml" ContentType="'+mime+'styles+xml"/></Types>',
    '_rels/.rels':'<Relationships xmlns="'+pkg+'"><Relationship Id="rId1" Type="'+rel+'/officeDocument" Target="word/document.xml"/></Relationships>',
    'word/_rels/document.xml.rels':'<Relationships xmlns="'+pkg+'"><Relationship Id="rId1" Type="'+rel+'/styles" Target="styles.xml"/></Relationships>',
    'word/styles.xml':'<w:styles xmlns:w="'+ns+'">'+style('Normal','Normal')+style('Title','Title')+style('Heading1','heading 1','<w:pPr><w:outlineLvl w:val="0"/></w:pPr>')+'</w:styles>',
    'word/document.xml':'<w:document xmlns:w="'+ns+'"><w:body>'+sections.join('')+'</w:body></w:document>'
  });
}
