/* Each workbook is assembled from a fresh, page-owned table in this tab.
   One visible sheet, inline strings, no formulas, macros, linked data or hidden state. */
(()=>{
  'use strict';
  // INSERT ZIP
  const ns='http://schemas.openxmlformats.org/spreadsheetml/2006/main';
  const rel='http://schemas.openxmlformats.org/officeDocument/2006/relationships';
  const pkg='http://schemas.openxmlformats.org/package/2006/relationships';
  const type='application/vnd.openxmlformats-officedocument.spreadsheetml.';
  // Keep Excel from interpreting an actual reference such as QA_x0041_ as an escape.
  function xml(value){
    return String(value).replace(/_x([0-9a-f]{4})_/ig,'_x005F_x$1_')
      .replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f\ufffe\uffff]/g,' ')
      .replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/\r/g,'&#13;');
  }
  const col=j=>String.fromCharCode(65+j); // every supported report has at most twelve columns
  const reference=(i,j)=>col(j)+(i+1);
  const inputTable=new Set(['bl-save','bl-examplefile','bl-blank','vr-pair-save','sa-rows','sa-sample']);
  const listTable=new Set(['ai-workbook','au-csv','rm-export','dk-pilotcsv','dk-sourcecsv','dk-sharecsv','dk-metriccsv','sa-sample','sa-rows','vr-export','iv-csv']);
  const dayField=(k,j)=>
      k==='rn-export'&&j===1||k==='au-csv'&&j>=8||k==='rm-export'&&j===6||k==='dk-sourcecsv'&&(j===3||j===5);
  function serial(s){
    if(!/^\d{4}-\d\d-\d\d$/.test(s)||s<'1900-03-01')return null;
    const d=new Date(s+'T00:00:00Z');
    return Number.isFinite(+d)&&d.toISOString().startsWith(s)?(+d)/86400000+25569:null;
  }
  // User-entered evidence is always text, even when a reference looks like a price or day.
  function textField(k,i,j){
    switch(k){
      case 'dk-pilotcsv':case 'dk-sourcecsv':case 'au-csv': return true;
      case 'rm-export':return j!==2&&j!==3;
      case 'sa-rows':case 'sa-sample':return j<5;
      case 'bl-save':case 'bl-examplefile':case 'bl-blank':return j<2;
      case 'vr-pair-save':return j<2||j===6||j===9;
      case 'vr-export':return j<2||j===4||j===8||((j===2||j===3)&&(i-1)%8<2);
      case 'bl-csv':return j===0;
      default:return false;
    }
  }
  // Excel stores only 15 significant digits. An exact tie count can be much longer.
  function typed(k,i,j,raw){
    const s=String(raw??'');
    if(i===0)return {text:s};
    if(dayField(k,j)){
      const n=serial(s);
      if(n!==null)return {n,fmt:166};
    }
    if(textField(k,i,j)||!(/^-?(?:0|[1-9]\d*)(?:\.\d+)?$/).test(s))return {text:s};
    const significant=s.replace(/^-/,'').replace('.','').replace(/^0+/,'').replace(/0+$/,'');
    if(significant.length>15||s.length>25||!Number.isFinite(Number(s)))return {text:s};
    const places=s.includes('.')?s.length-s.indexOf('.')-1:0;
    // Do not group input-file numbers. Copying a visible range back must preserve the delimiters.
    const report=!inputTable.has(k);
    // Keep raw staffing ratios for reuse. Avoid ten visible decimal places
    // unless rounding could obscure a positive fraction or a staffing threshold.
    if(k==='sp-export'&&places>4){
      const shown=Number(Number(s).toFixed(4));
      if(!Number.isInteger(shown))return {n:s,fmt:164};
    }
    return {n:s,fmt:places===0?(report?3:1):places<=2?(report?4:2):places<=4?164:165};
  }
  const widths={
    'ai-workbook':[19,27,16,42,33,42,24],
    'bl-blank':[27,27,15,32],
    'sa-rows':[25,25,25,25,15,24], 'sa-sample':[25,25,25,25,15,24],
    'vr-pair-save':[25,25,14,20,20,22,20,13,15,16],
    'dk-sourcecsv':[20,31,29,17,30,17,21,20,18,20],
    'dk-pilotcsv':[36,63,24,37], 'dk-metriccsv':[30,25,25,19,53], 'dk-sharecsv':[33,26,23],
    'au-csv':[10,37,16,17,20,32,30,19,17,17],
    'rm-export':[19,13,11,11,19,17,17,24,24,24,23,16],
    'sc-csv':[25,40,24,27],
    'iv-csv':[22,38,14,15,27], 'rn-export':[43,46],
    'al-csv':[31,30,18,17,15,15,15,14,21,35],
    'vr-export':[24,23,24,24,32,20,20,14,19],
    'sa-csv':[42,40,24,22,22,23,24],
    'sp-export':[30,15,25,15,16,15], 'pa-save':[25,48,44,20,35,24,18],
    'qt-packs-csv':[46,49], 'qt-reorder-csv':[46,49]
  };
  function measure(k,table,count){
    return Array.from({length:count},(_,j)=>{
      if(widths[k]?.[j])return widths[k][j];
      if(k==='st-value')return [35,31,25,25][j];
      if(k.startsWith('st-'))return [38,33,25,28][j];
      if(k==='bl-csv')return j<2?26:18;
      if(k==='bl-save'||k==='bl-examplefile')return j<2?27:20;
      if(k.startsWith('dl-'))return j<2?24:17;
      return Math.min(50,Math.max(17,...table.map(r=>String(r[j]??'').length*1.16+7)));
    });
  }
  function kind(k,rows,i){
    if(i===0)return 'main';
    if(!rows[i].length)return 'gap';
    if(k.startsWith('st-')&&(i===1||['Result','النتيجة'].includes(rows[i][0]))||
       k==='bl-csv'&&i>1&&!rows[i-1].length||k==='al-csv'&&i===8||
       k==='dl-cost-csv'&&i===5||k==='dl-score-csv'&&(i===4||i===9)||
       k==='pa-save'&&[7,13,27].includes(i)||k==='sa-csv'&&(i===1||i===20)||
       k==='sp-export'&&(i===1||!rows[i-1].length&&rows[i].length>1))
      return 'section';
    return i%2?'odd':'even';
  }
  const field=(k,i,j)=>k==='bl-blank'&&j===3&&i>=2||
      i>0&&(k==='ai-workbook'&&j===6||k==='dk-sourcecsv'&&j>=5||k==='au-csv'&&j>=4);
  function definitions(ar){
    const inventory=new Map();
    const records=['<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'];
    const key=(color,fmt,head)=>{
      const sig=[color,fmt,head].join(':');
      if(!inventory.has(sig)){
        const fid=head?1:color===6?2:0;
        const align=head||fmt===166?'center':fmt===49&&!ar?'left':'right';
        const inset=align==='center'?'':' indent="1"';
        inventory.set(sig,records.length);
        records.push('<xf numFmtId="'+fmt+'" fontId="'+fid+'" fillId="'+color+'" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1" applyNumberFormat="1"><alignment horizontal="'+align+'"'+inset+' vertical="center" wrapText="'+(fmt===49?1:0)+'"/></xf>');
      }
      return inventory.get(sig);
    };
    const style=()=>{
      const font=(color,bold)=>'<font>'+(bold?'<b/>':'')+'<sz val="11"/><color rgb="FF'+color+'"/><name val="Arial"/><family val="2"/></font>';
      const fills=['0C2E48','006961','FFFFFF','F0F7F7','FFF1CB'].map(hex=>'<fill><patternFill patternType="solid"><fgColor rgb="FF'+hex+'"/><bgColor indexed="64"/></patternFill></fill>');
      return '<styleSheet xmlns="'+ns+'">'+
        '<numFmts count="3"><numFmt numFmtId="164" formatCode="0.00##"/><numFmt numFmtId="165" formatCode="0.00############"/><numFmt numFmtId="166" formatCode="yyyy-mm-dd"/></numFmts>'+
        '<fonts count="3">'+font('10334A',false)+font('FFFFFF',true)+font('674C05',false)+'</fonts>'+
        '<fills count="7"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>'+fills.join('')+'</fills>'+
        '<borders count="2"><border><left/><right/><top/><bottom/><diagonal/></border><border><left style="thin"><color rgb="FFD9E6E9"/></left><right style="thin"><color rgb="FFD9E6E9"/></right><top/><bottom style="thin"><color rgb="FFCBDBDE"/></bottom><diagonal/></border></borders>'+
        '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'+
        '<cellXfs count="'+records.length+'">'+records.join('')+'</cellXfs>'+
        '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>';
    };
    return {key,style};
  }
  function workbook(k,rows,ar){
    const data=typeof rows==='string'?rows.replace(/\r\n?/g,'\n').replace(/\n$/,'').split('\n').map(r=>r.split('\t')):rows;
    const count=Math.max(...data.map(row=>row.length));
    if(!data.length||data.length>2400||count<1||count>26)throw new RangeError('Unexpected table');
    const styles=definitions(ar),sizes=measure(k,data,count),merges=[];
    const transfer=inputTable.has(k);
    const width=sizes.reduce((a,b)=>a+b,0);
    const wide=width>162;
    let totalHeight=0;
    const list=listTable.has(k)||/^insights-|^practice-/.test(k);
    const color={main:2,section:3,odd:4,even:5};
    const body=data.map((row,i)=>{
      const group=kind(k,data,i);
      if(group==='gap')return '<row r="'+(i+1)+'" ht="10" customHeight="1"/>';
      const head=group==='main'||group==='section';
      let height=head?32:24;
      const last=row.reduce((n,v,j)=>v!=null&&v!==''?j:n,0);
      const cells=row.map((value,j)=>{
        const id=reference(i,j);
        const cell=typed(k,i,j,value);
        const text=cell.text;
        const entry=field(k,i,j)&&!value;
        const style=styles.key(entry?6:color[group],cell.fmt??49,head);
        let width=sizes[j];
        // Use the free columns at the end for method notes. The data grid remains unmerged.
        if((!list||k==='iv-csv')&&!transfer&&text&&j===last&&j<count-1&&
           (text.length>width*.8||row.length===1||head&&i===0)){
          merges.push('<mergeCell ref="'+id+':'+reference(i,count-1)+'"/>');
          width=sizes.slice(j).reduce((a,b)=>a+b,0);
        }
        if(text!=null){
          const lines=text.split('\n').reduce((s,v)=>s+Math.max(1,Math.ceil((v.length+2)*(head?1.32:1.18)/Math.max(1,width-(head?1:5)))),0);
          height=Math.max(height,Math.min(408,lines*17+8));
          return '<c r="'+id+'" s="'+style+'" t="inlineStr"><is><t xml:space="preserve">'+xml(text)+'</t></is></c>';
        }
        return '<c r="'+id+'" s="'+style+'"><v>'+cell.n+'</v></c>';
      });
      totalHeight+=height;
      return '<row r="'+(i+1)+'" ht="'+height+'" customHeight="1">'+cells.join('')+'</row>';
    });
    // Taller, narrow reports can use the height of an A4 sheet and still
    // keep the type legible. Let longer lists flow onto subsequent sheets.
    const portrait=width<=107||width<=116&&totalHeight>690;
    const name=k==='bl-blank'?(ar?'رد المورد':'Supplier reply'):transfer?(ar?'البيانات':'Data'):(ar?'المراجعة':'Review');
    const table='A1:'+reference(data.length-1,count-1);
    const first=k==='bl-blank'?3:1;
    const sheet='<worksheet xmlns="'+ns+'">'+
      '<sheetPr><tabColor rgb="FF006961"/><pageSetUpPr fitToPage="1"/></sheetPr>'+
      '<dimension ref="'+table+'"/><sheetViews><sheetView showGridLines="0" rightToLeft="'+(ar?1:0)+'" workbookViewId="0">'+
      '<pane ySplit="'+first+'" topLeftCell="A'+(first+1)+'" activePane="bottomLeft" state="frozen"/>'+
      '<selection pane="bottomLeft" activeCell="'+(k==='bl-blank'?'D4':'A2')+'" sqref="'+(k==='bl-blank'?'D4':'A2')+'"/></sheetView></sheetViews>'+
      '<sheetFormatPr defaultRowHeight="16"/><cols>'+sizes.map((w,j)=>'<col min="'+(j+1)+'" max="'+(j+1)+'" width="'+w+'" customWidth="1"/>').join('')+'</cols>'+
      '<sheetData>'+body.join('')+'</sheetData>'+
      (list?'<autoFilter ref="'+table+'"/>':'')+
      (merges.length?'<mergeCells count="'+merges.length+'">'+merges.join('')+'</mergeCells>':'')+
      '<printOptions horizontalCentered="1"/><pageMargins left="0.34" right="0.34" top="0.48" bottom="0.56" header="0.18" footer="0.2"/>'+
      '<pageSetup paperSize="'+(wide?8:9)+'" orientation="'+(portrait?'portrait':'landscape')+'" fitToWidth="1" fitToHeight="'+(totalHeight<=(wide?1040:portrait?1000:690)?1:0)+'"/>'+
      '<headerFooter><oddFooter>&amp;LSS Sphere&amp;R&amp;P / &amp;N</oddFooter></headerFooter></worksheet>';
    const titles=(list||transfer)?'<definedNames><definedName name="_xlnm.Print_Titles" localSheetId="0">&apos;'+name+'&apos;!$1:$1</definedName></definedNames>':'';
    return zip({
      '[Content_Types].xml':'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="'+type+'sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="'+type+'worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="'+type+'styles+xml"/></Types>',
      '_rels/.rels':'<Relationships xmlns="'+pkg+'"><Relationship Id="rId1" Type="'+rel+'/officeDocument" Target="xl/workbook.xml"/></Relationships>',
      'xl/workbook.xml':'<workbook xmlns="'+ns+'" xmlns:r="'+rel+'"><bookViews><workbookView activeTab="0"/></bookViews><sheets><sheet name="'+name+'" sheetId="1" r:id="rId1"/></sheets>'+titles+'</workbook>',
      'xl/_rels/workbook.xml.rels':'<Relationships xmlns="'+pkg+'"><Relationship Id="rId1" Type="'+rel+'/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="'+rel+'/styles" Target="styles.xml"/></Relationships>',
      'xl/styles.xml':styles.style(),'xl/worksheets/sheet1.xml':sheet
    });
  }
  function attach(raw,make){
    const button=raw?.nextElementSibling;
    if(!button?.dataset.sheet)return;
    function update(){
      button.disabled=raw.disabled;
      button.hidden=raw.hidden;
    }
    new MutationObserver(update).observe(raw,{attributes:true,attributeFilter:['disabled','hidden']});
    update();
    button.addEventListener('click',()=>{
      if(raw.disabled||raw.hidden)return;
      make((filename,rows)=>{
        const a=document.createElement('a');
        a.href=URL.createObjectURL(workbook(button.dataset.sheet,rows,document.documentElement.lang==='ar'));
        a.download=filename.replace(/\.(csv|tsv)$/i,'.xlsx');
        document.body.append(a);a.click();a.remove();
        setTimeout(()=>URL.revokeObjectURL(a.href),45000);
      });
    });
  }
  window.SphereBooks=Object.freeze({attach});
})();
