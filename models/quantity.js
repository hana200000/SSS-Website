  // Reprice the same quantity under both offers. Only the units vary. Keep
  // every cost in minor units, and stay within the decision form's gross cap.
  function volumes(values,totals,q,ships){
    const prices=values.map(v=>v.price);
    const intercepts=totals.map((v,i)=>v-prices[i]*q);
    const max=prices.reduce((limit,price,i)=>{
      if(!price)return limit;
      const available=1000000000000000n-BigInt(intercepts[i]+values[i].residual);
      return Math.min(limit,Number(available/BigInt(price)));
    },10000000);
    const diff=BigInt(prices[0]-prices[1]);
    const fixed=BigInt(intercepts[1]-intercepts[0]);
    const sizes=new Set([q]);
    let at=null,edge=null;
    if(diff!==0n){
      const top=diff<0n?-fixed:fixed,bottom=diff<0n?-diff:diff;
      if(top>=BigInt(ships)*bottom && top<=BigInt(max)*bottom){
        const low=Number(top/bottom);
        if(top%bottom===0n){
          at=low;
          for(const size of [at-1,at,at+1])sizes.add(size);
        }else{
          edge=[low,low+1];
          edge.forEach(size=>sizes.add(size));
        }
      }
    }
    if(at===null && !edge){
      sizes.add(Math.max(ships,Math.floor(q*.75)));
      sizes.add(Math.min(max,Math.ceil(q*1.25)));
    }
    const rows=Array.from(sizes).filter(x=>x>=ships&&x<=max).sort((a,b)=>a-b)
      .map(x=>({q:x,a:prices[0]*x+intercepts[0],b:prices[1]*x+intercepts[1]}));
    return {rows,at,edge,max,q,ships,favors:diff<0n?0:1};
  }

  function volumeSummary(v,names){
    const high=names[v.favors],low=names[1-v.favors];
    if(v.edge){
      const l=count(v.edge[0]),h=count(v.edge[1]);
      return ar?'بثبات بقية التكاليف، ترجّح الكمية '+l+' '+low+' والكمية '+h+' '+high+' من حيث التكلفة.':
        'With other costs fixed, '+low+' costs less at quantity '+l+' and '+high+' at quantity '+h+'.';
    }
    if(v.at===null)return '';
    const quantity=ar?(v.at===1?'وحدة واحدة':v.at===2?'وحدتين':count(v.at)+(v.at<=10?' وحدات':' وحدة')):count(v.at)+(v.at===1?' unit':' units');
    return T('With other costs fixed, costs match at ','بثبات التكاليف الأخرى تتعادل التكلفة عند ')+quantity+'.'+
      (v.at<v.max?T(' Higher volume favors ',' زيادة الكمية ترجّح ')+high+'.':'');
  }

  function volumeTable(m){
    const v=m.volumes;
    const head=T('Order size','الكمية');
    const cell=(x,less)=>'<td><bdi>'+esc(format(x/100))+'</bdi>'+(less?'<small>'+T('Lower','الأقل')+'</small>':'')+'</td>';
    const rows=v.rows.map(r=>'<tr'+(v.q===r.q?' class="ss-reference"':'')+'><th scope="row"><bdi>'+count(r.q)+'</bdi>'+
      (r.q===v.q?'<small>'+T('Current','الحالية')+'</small>':'')+(r.a===r.b?'<small>'+T('Tie','تعادل')+'</small>':'')+
      '</th>'+cell(r.a,r.a<r.b)+cell(r.b,r.b<r.a)+'</tr>').join('');
    return '<details id="ssd-volume"><summary>'+T('Compare order sizes','قارن الكميات')+'</summary>'+
      '<p>'+T('Only unit charges change. Shipment count, annual costs and other fees stay fixed.','تتغيّر تكلفة الوحدات فقط. يظل عدد الشحنات والتكاليف السنوية والرسوم الأخرى ثابتة.')+'</p>'+
      '<table><caption>'+T('Total cost in ','التكلفة الإجمالية بعملة ')+esc(unitName(m.currency))+'</caption>'+
      '<thead><tr><th scope="col">'+head+'</th>'+m.labels.map(l=>'<th scope="col"><bdi>'+esc(l)+'</bdi></th>').join('')+
      '</tr></thead><tbody>'+rows+'</tbody></table>'+
      '<p>'+T('Check volume discounts, supplier capacity and delivery terms before using a different quantity. The scores above use the current quantity.','راجع خصومات الكمية وطاقة المورّد وشروط التسليم قبل تغيير الكمية. تعتمد الدرجات أعلاه على الكمية الحالية.')+'</p></details>';
  }
