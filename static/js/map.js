import { getJSON } from './api.js';
import { element, finite, fmt, money, fmtCompact, findMetric } from './utils.js';

const palette = ['#c8e5db','#8bc6b6','#4d9f90','#207d73','#11554f'];
const missingColor = '#d0dbd5';

function colorScale(values, metric, spec) {
  const distinct = [...new Set(values.filter(value => finite(value) && value > 0))].sort((a,b)=>a-b);
  if(!distinct.length) return {color:()=>missingColor,entries:[],note:''};
  let thresholds, log=false;
  if(distinct.length<=5) thresholds=distinct;
  else {
    const min=distinct[0],max=distinct.at(-1);
    log=max/min>30;
    const transform=log?Math.log:value=>value,inverse=log?Math.exp:value=>value;
    const start=transform(min),step=(transform(max)-start)/5;
    thresholds=Array.from({length:5},(_,i)=>i===4?max:inverse(start+step*(i+1)));
  }
  if(metric==='count') thresholds=[...new Set(thresholds.map(Math.ceil))];
  const colors=thresholds.map((_,i)=>palette[Math.round(i*4/Math.max(1,thresholds.length-1))]);
  const display=value=>metric==='count'?fmt(value):`${fmtCompact(value)} ${spec.unit}`;
  return {color:value=>{if(!finite(value)||value<=0)return missingColor;let i=thresholds.findIndex(t=>value<=t);return colors[i<0?colors.length-1:i];},
    entries:thresholds.map((threshold,i)=>({color:colors[i],label:i===0?`≤ ${display(threshold)}`:`> ${display(thresholds[i-1])} – ${display(threshold)}`})),
    note:log?'Classes logarithmiques':thresholds.length>1?'Classes sur les valeurs observées':''};
}

export function initMap(onLocation) {
  let map, polygonLayer, markerLayer, boundaries, lastState;
  const node=document.getElementById('algeria-map');
  const legend=document.getElementById('map-legend');

  async function show(data, metric, spec, filters, isCurrent = () => true) {
    if(!window.L) throw new Error('Bibliothèque cartographique indisponible.');
    if(!boundaries) boundaries=await getJSON('/static/data/wilayas.geojson',{}, {ttl:Infinity});
    if (!isCurrent()) return;
    if(!map) {
      map=L.map(node,{scrollWheelZoom:false,minZoom:3.5,maxZoom:12,zoomSnap:.25,zoomDelta:.75,attributionControl:true,zoomControl:false});
      L.control.zoom({zoomInTitle:'Zoom avant',zoomOutTitle:'Zoom arrière'}).addTo(map);
      map.attributionControl.setPrefix(false);
      map.attributionControl.addAttribution('Contours : <a href="https://github.com/samdace/Algeria-Cities-GeoJson" target="_blank" rel="noopener">samdace · MIT</a>');
    }
    if(polygonLayer) map.removeLayer(polygonLayer);
    if(markerLayer) map.removeLayer(markerLayer);
    const locations=new Map(data.locations.map(row=>[row.id,row]));
    const value=row=>!row?null:metric==='count'?row.counts.observations:findMetric(row.prices,spec)?.median_dzd??null;
    const scale=colorScale(data.locations.map(value),metric,spec);
    function tooltip(name,row) {
      const tip=element('div','map-tooltip');
      tip.append(element('strong','',name),element('span','',`${fmt(row?.counts.observations||0)} observations`));
      const price=findMetric(row?.prices,spec);
      tip.append(element('span','',price?`${money(price.median_dzd,spec.unit)} · n=${price.observations}`:'Aucun prix comparable'));
      if(row?.counts.candidate_geography)tip.append(element('span','',`${fmt(row.counts.candidate_geography)} codes provisoires`));
      return tip;
    }
    polygonLayer=L.geoJSON(boundaries,{
      style:feature=>({color:feature.properties.wilaya_id===filters.wilaya?'#0b504b':'#fff',weight:feature.properties.wilaya_id===filters.wilaya?2.3:1.1,
        fillColor:data.level==='wilaya'?scale.color(value(locations.get(feature.properties.wilaya_id))):'#d9e4dd',fillOpacity:1}),
      onEachFeature:(feature,layer)=>{
        const id=feature.properties.wilaya_id,row=data.level==='wilaya'?locations.get(id):null;
        layer.on('add',()=>{const shape=layer.getElement();if(shape){shape.setAttribute('data-wilaya-id',id);shape.setAttribute('aria-label',feature.properties.name);shape.setAttribute('tabindex','0');shape.addEventListener('keydown',event=>{if(event.key==='Enter'||event.key===' '){event.preventDefault();onLocation(id,'');}});}});
        layer.bindTooltip(data.level==='wilaya'?tooltip(feature.properties.name,row):element('strong','',feature.properties.name));
        layer.on('mouseover',()=>{layer.setStyle({color:'#315f60',weight:2.3});layer.bringToFront();});
        layer.on('mouseout',()=>polygonLayer.resetStyle(layer));
        layer.on('click',()=>onLocation(id,''));
      }
    }).addTo(map);
    markerLayer=L.layerGroup().addTo(map);
    if(data.level==='commune') {
      for(const row of data.locations) {
        if(!finite(row.latitude)||!finite(row.longitude)) continue;
        const radius=metric==='count'?Math.max(5,Math.min(15,3+Math.sqrt(row.counts.observations))):8;
        L.circleMarker([row.latitude,row.longitude],{radius,fillColor:scale.color(value(row)),color:'#264f4e',weight:1.2,fillOpacity:.95})
          .bindTooltip(tooltip(row.name_en,row)).on('click',()=>onLocation(row.wilaya_id,row.id)).addTo(markerLayer);
      }
    }
    const nextState=`${data.level}:${filters.wilaya||''}`;
    map.invalidateSize();
    if(lastState!==nextState) {
      let selected;
      polygonLayer.eachLayer(layer=>{if(layer.feature.properties.wilaya_id===filters.wilaya)selected=layer;});
      map.fitBounds(selected?selected.getBounds():polygonLayer.getBounds(),{padding:[18,18],maxZoom:selected?9:6,animate:false});
      lastState=nextState;
    }
    legend.replaceChildren(element('strong','',metric==='count'?'Observations':spec.label));
    for(const entry of [...scale.entries,{color:missingColor,label:metric==='count'?'Aucune observation':'Aucun prix comparable'}]) {
      const item=element('span','legend-item'),swatch=element('span','legend-color');swatch.style.background=entry.color;item.append(swatch,element('span','',entry.label));legend.append(item);
    }
    if(scale.note)legend.append(element('span','muted',scale.note));
    if(data.level==='commune')legend.append(element('span','muted','Communes : points de référence sur les contours des wilayas.'));
    document.getElementById('map-coverage').textContent=`${fmt(data.locations.length)} territoires appariés · ${fmt(data.unmapped_observations)} observations sans identifiant à ce niveau`;
  }
  return {show,refreshSize:()=>map?.invalidateSize()};
}
