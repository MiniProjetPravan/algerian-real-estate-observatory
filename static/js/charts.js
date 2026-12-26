import { element, finite, fmt, fmtCompact, money, typeLabel, characteristicLabel, findMetric } from './utils.js';

const instances = new Map();
const teal = '#237f78', softTeal = '#8fcbc0', amber = '#b87b43', ink = '#375159', grid = '#e8eeeb';
const palette = ['#237f78','#70ada6','#a3c9bc','#c9a66c','#597b8e','#829eaa','#d1d9d5','#8f9e9b'];

function destroy(id) {
  instances.get(id)?.destroy();
  instances.delete(id);
}

function render(id, config, message = 'Aucune valeur comparable dans ce périmètre.') {
  const canvas = document.getElementById(id);
  const empty = canvas.parentElement.querySelector('.chart-empty');
  destroy(id);
  if (!config || !window.Chart) {
    canvas.hidden = true;
    empty.hidden = false;
    empty.textContent = !window.Chart ? 'Bibliothèque de graphiques indisponible.' : message;
    return;
  }
  canvas.hidden = false;
  empty.hidden = true;
  // Recreate each chart after a filter change; this also releases any old tooltips and listeners.
  const chart = new window.Chart(canvas, config);
  instances.set(id, chart);
}

function commonOptions() {
  return {responsive:true, maintainAspectRatio:false, animation:false, locale:'fr-FR',
    layout:{padding: {top:5, right:6, bottom:2}},
    plugins:{legend:{display:false, labels:{usePointStyle:true, boxWidth:8, font:{size:11}, color:ink}},
      tooltip:{padding:10, backgroundColor:'#20363c', titleColor:'#fff', bodyColor:'#fff', displayColors:false}}};
}

const axis = (title, ticks, extra = {}) => ({title:{display:true,text:title,color:ink,font:{size:11}},
  grid:{color:grid}, border:{display:false}, ticks:{color:ink,font:{size:10},...ticks}, ...extra});

function categoryAxis(title = '') {
  return {title:{display:Boolean(title), text:title,color:ink,font:{size:11}}, grid:{display:false}, border:{display:false}, ticks:{color:ink,font:{size:10}}};
}

function groupedValues(groups, spec, label, max) {
  return groups.map(group => ({label:label(group), stat:findMetric(group.prices, spec), group}))
    .filter(row => finite(row.stat?.median_dzd)).slice(0, max);
}

export function priceBar(id, groups, spec, label = group => group.label || 'Non renseigné', max = 14) {
  const rows = groupedValues(groups, spec, label, max);
  const opts = commonOptions();
  opts.indexAxis = 'y';
  opts.scales = {x:axis(`Médiane (${spec.unit})`, {callback:value => fmtCompact(value)}, {beginAtZero:true}), y:categoryAxis()};
  opts.plugins.tooltip.callbacks = {label:context => money(context.raw, spec.unit), afterLabel:context => `n = ${rows[context.dataIndex].stat.observations} prix`};
  render(id, rows.length ? {type:'bar',data:{labels:rows.map(row=>`${row.label} · n=${row.stat.observations}`),datasets:[{label:spec.label,data:rows.map(row=>row.stat.median_dzd),backgroundColor:teal,borderRadius:4,maxBarThickness:27}]},options:opts} : null);
}

export function countBar(id, groups, label = group => group.label || 'Non renseigné', max = 14) {
  const rows = groups.filter(group => group.counts.observations > 0).slice(0,max);
  const opts = commonOptions(); opts.indexAxis='y';
  opts.scales = {x:axis('Observations',{precision:0,callback:value=>fmtCompact(value)},{beginAtZero:true}),y:categoryAxis()};
  opts.plugins.tooltip.callbacks = {label:ctx=>`${fmt(ctx.raw)} observations`};
  render(id, rows.length ? {type:'bar',data:{labels:rows.map(label),datasets:[{data:rows.map(row=>row.counts.observations),backgroundColor:softTeal,borderRadius:4,maxBarThickness:27}]},options:opts} : null,'Aucune observation dans ce périmètre.');
}

export function typesDonut(id, groups) {
  const observed = groups.filter(group => group.counts.observations > 0);
  const first = observed.slice(0,6).map(group=>({label:typeLabel(group.id),n:group.counts.observations}));
  if (observed.length > 6) first.push({label:'Autres types',n:observed.slice(6).reduce((total,row)=>total+row.counts.observations,0)});
  const opts=commonOptions();
  opts.cutout='65%';
  opts.plugins.legend={display:true,position:'bottom',labels:{usePointStyle:true,boxWidth:7,color:ink,padding:11,font:{size:10}}};
  opts.plugins.tooltip.callbacks={label:ctx=>`${ctx.label} : ${fmt(ctx.raw)} observations`};
  render(id,first.length ? {type:'doughnut',data:{labels:first.map(row=>row.label),datasets:[{data:first.map(row=>row.n),backgroundColor:palette,borderColor:'#fff',borderWidth:2}]},options:opts} : null,'Aucun bien dans ce périmètre.');
}

export function histogram(id, histogramRows, spec) {
  const rows=histogramRows.filter(row=>row.transaction_type===spec.transaction && row.metric===spec.metric && row.basis===spec.basis);
  if(!rows.length) return render(id,null);
  const byBin=new Map(rows.map(row=>[row.bin,row]));
  const bins=[];
  for(let bin=Math.min(...byBin.keys());bin<=Math.max(...byBin.keys());bin++) {
    const row=byBin.get(bin);
    bins.push(row || {lower_dzd:10**(bin/4),upper_dzd:10**((bin+1)/4),observations:0});
  }
  const opts=commonOptions();
  opts.scales={x:{...categoryAxis(`Intervalles logarithmiques (${spec.unit})`),ticks:{color:ink,font:{size:9},maxRotation:50,maxTicksLimit:12,autoSkip:true}},y:axis('Effectif',{precision:0},{beginAtZero:true})};
  opts.plugins.tooltip.callbacks={title:ctx=>{const b=bins[ctx[0].dataIndex];return `${money(b.lower_dzd,spec.unit)} à < ${money(b.upper_dzd,spec.unit)}`;},label:ctx=>`${fmt(ctx.raw)} observations`};
  render(id,{type:'bar',data:{labels:bins.map(b=>`${fmtCompact(b.lower_dzd)}–${fmtCompact(b.upper_dzd)}`),datasets:[{label:'Effectif',data:bins.map(b=>b.observations),backgroundColor:teal,borderColor:'#fff',borderWidth:1,barPercentage:1,categoryPercentage:1}]},options:opts});
}

function logFit(points) {
  if(points.length<3) return null;
  const x=points.map(p=>Math.log(p.x)), y=points.map(p=>Math.log(p.y));
  const avg=values=>values.reduce((sum,v)=>sum+v,0)/values.length;
  const mx=avg(x),my=avg(y);
  const xx=x.reduce((sum,v)=>sum+(v-mx)**2,0),yy=y.reduce((sum,v)=>sum+(v-my)**2,0);
  if(xx<=0 || yy<=0) return null;
  const xy=x.reduce((sum,v,i)=>sum+(v-mx)*(y[i]-my),0), slope=xy/xx;
  return {slope,intercept:my-slope*mx,rSquared:xy**2/(xx*yy),n:points.length};
}

export function scatter(id, points, spec, truncated, fullFit) {
  const xField=spec.xField||'surface_m2', xUnit=spec.xUnit||'m²';
  const data=points.filter(point=>point.transaction_type===spec.transaction && (!spec.source||point.source_code===spec.source) && finite(point[xField]) && point[xField]>0 &&
    finite(point[spec.field]) && point[spec.field]>0 && (spec.metric!=='advertised_dzd' || point.price_basis===spec.basis))
    .map(point=>({x:point[xField],y:point[spec.field],flag:point.extreme_price_screen}));
  if(!data.length) {render(id,null);return {count:0,fit:null};}
  const fit=fullFit || (truncated ? null : logFit(data));
  const datasets=[{label:'Montant source',data:data.filter(p=>!p.flag),backgroundColor:teal,pointRadius:5,pointHoverRadius:7}];
  if(data.some(p=>p.flag)) datasets.push({label:'Prix extrême signalé',data:data.filter(p=>p.flag),backgroundColor:amber,pointRadius:6,pointHoverRadius:8});
  if(fit) {
    const low=Math.min(...data.map(p=>p.x)),high=Math.max(...data.map(p=>p.x));
    datasets.push({label:'Ajustement log-log descriptif',data:[low,high].map(x=>({x,y:Math.exp(fit.intercept+fit.slope*Math.log(x))})),showLine:true,pointRadius:0,pointHoverRadius:0,borderColor:'#586f7d',borderDash:[5,4],borderWidth:2});
  }
  const opts=commonOptions();opts.plugins.legend.display=true;opts.plugins.legend.position='bottom';
  opts.scales={x:axis(`Superficie (${xUnit}) · échelle log.`,{callback:value=>fmtCompact(value)},{type:'logarithmic'}),y:axis(`${spec.unit} · échelle log.`,{callback:value=>fmtCompact(value)},{type:'logarithmic'})};
  opts.plugins.tooltip.callbacks={label:ctx=>`${fmt(ctx.raw.x)} ${xUnit} · ${money(ctx.raw.y,spec.unit)}`};
  render(id,{type:'scatter',data:{datasets},options:opts});
  return {count:data.length,fit};
}

export function boxplot(id, groups, spec, label, max=10) {
  const rows=groupedValues(groups,spec,label,max);
  if(!rows.length) return render(id,null);
  const min=Math.min(...rows.map(row=>row.stat.min_dzd)),maxValue=Math.max(...rows.map(row=>row.stat.max_dzd));
  const opts=commonOptions();
  opts.scales={x:categoryAxis(),y:axis(`${spec.unit} · échelle log.`,{callback:value=>fmtCompact(value)},{type:'logarithmic',suggestedMin:min*.8,suggestedMax:maxValue*1.25})};
  opts.plugins.tooltip.callbacks={label:ctx=>{const s=rows[ctx.dataIndex].stat;return [`n : ${s.observations}`,`Min : ${money(s.min_dzd,spec.unit)}`,`Q1 : ${money(s.q1_dzd,spec.unit)}`,`Médiane : ${money(s.median_dzd,spec.unit)}`,`Q3 : ${money(s.q3_dzd,spec.unit)}`,`Max : ${money(s.max_dzd,spec.unit)}`];}};
  const whiskers={id:'summaryBoxplot',afterDatasetsDraw(chart){
    const ctx=chart.ctx, {x,y}=chart.scales;
    const width=Math.min(22,(chart.chartArea.right-chart.chartArea.left)/Math.max(rows.length,1)/3);
    ctx.save(); ctx.strokeStyle=teal;ctx.lineWidth=1.5;ctx.fillStyle='#a8d4c9';
    rows.forEach((row,i)=>{
      const s=row.stat, px=x.getPixelForValue(i);
      const bottom=y.getPixelForValue(s.min_dzd), top=y.getPixelForValue(s.max_dzd), q1=y.getPixelForValue(s.q1_dzd), q3=y.getPixelForValue(s.q3_dzd), median=y.getPixelForValue(s.median_dzd);
      ctx.beginPath();ctx.moveTo(px,top);ctx.lineTo(px,bottom);ctx.moveTo(px-width/2,top);ctx.lineTo(px+width/2,top);ctx.moveTo(px-width/2,bottom);ctx.lineTo(px+width/2,bottom);ctx.stroke();
      ctx.fillRect(px-width,q3,width*2,Math.max(1,q1-q3));ctx.strokeRect(px-width,q3,width*2,Math.max(1,q1-q3));
      ctx.beginPath();ctx.moveTo(px-width,median);ctx.lineTo(px+width,median);ctx.stroke();
      if(s.observations===1){ctx.beginPath();ctx.arc(px,median,3,0,Math.PI*2);ctx.fillStyle=teal;ctx.fill();ctx.fillStyle='#a8d4c9';}
    });ctx.restore();
  }};
  render(id,{type:'bar',data:{labels:rows.map(row=>`${row.label} (n=${row.stat.observations})`),datasets:[{data:rows.map(row=>row.stat.median_dzd),backgroundColor:'transparent',borderColor:'transparent'}]},options:opts,plugins:[whiskers]});
}

export function heatmap(containerId, result, spec) {
  const container=document.getElementById(containerId);container.replaceChildren();
  const matrix=result?.spearman || {},counts=result?.pair_counts || {};
  const keys=Object.keys(matrix).sort((a,b)=>a===spec.field?-1:b===spec.field?1:a==='surface_m2'?-1:b==='surface_m2'?1:a.localeCompare(b));
  if(!keys.length){container.append(element('p','notice','Effectifs insuffisants ou variables constantes.'));return;}
  const titles={raw_price:'Montant brut',raw_area:'Surface brute',supplied_ratio:'Montant/surface',price_dzd:spec.label,price_per_m2_dzd:'Prix de vente/m²',monthly_rent_per_m2_dzd:'Loyer/m²',surface_m2:'Surface',rooms:'Pièces',bathrooms:'Salles de bains',floor:'Étage',building_age_years:'Âge',condition_score:'État (score)',location_tier:'Localisation (code)',has_legal_deed:'Acte',distance_to_center_km:'Distance',has_parking:'Parking',has_elevator:'Ascenseur'};
  const gridNode=element('div','heatmap');gridNode.style.gridTemplateColumns=`minmax(66px,auto) repeat(${keys.length},minmax(52px,1fr))`;
  gridNode.append(element('div','heat-label'));
  keys.forEach(key=>gridNode.append(element('div','heat-label',titles[key]||key)));
  keys.forEach(row=>{
    gridNode.append(element('div','heat-label',titles[row]||row));
    keys.forEach(col=>{
      const rho=matrix[col]?.[row],n=counts[col]?.[row];
      const cell=element('div','heat-cell',finite(rho)?rho.toFixed(2).replace('.',','):'—');
      cell.append(element('small','',`n=${n??0}`));
      if(finite(rho)) {
        const target=rho>=0?[24,110,105]:[175,100,44], mix=Math.abs(rho);
        cell.style.background=`rgb(${target.map(v=>Math.round(246+(v-246)*mix)).join(',')})`;
        cell.style.color=mix>.64?'#fff':ink;
      } else cell.style.background='#edf1ef';
      cell.title=`${titles[row]||row} × ${titles[col]||col} : ${finite(rho)?rho.toFixed(4):'non calculable'}, n=${n??0}`;
      gridNode.append(cell);
    });
  });container.append(gridNode,element('p','heatmap-note','Corrélation négative · orange  |  positive · vert  ·  n = paires complètes'));
}
