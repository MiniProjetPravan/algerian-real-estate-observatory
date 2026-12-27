import {clearCache, getJSON} from './api.js';
import {initNavigation} from './navigation.js';
import {initFilters} from './filters.js';
import {initMap} from './map.js';
import {initPrediction} from './prediction.js';
import {boxplot, countBar, heatmap, histogram, priceBar, scatter, typesDonut} from './charts.js';
import {bands, characteristicLabel, characteristics, element, findMetric, finite,
  fmt, metricSpec, money, setPriceText, animateKpi, pLabel, setText, typeLabel} from './utils.js';

let filters = {}, active = 'vue-ensemble', mode = 'sale', revision = 0;
const modeSelect = document.getElementById('analysis-mode');
const geoLevel = document.getElementById('geo-level');
const mapMetric = document.getElementById('map-metric');
const surfaceKind = document.getElementById('surface-price-kind');
const otherCharacteristic = document.getElementById('other-characteristic');
const status = document.getElementById('view-status');
const retry = document.getElementById('retry-view');

function stateMessage(kind, message = '') {
  status.hidden = !kind;
  status.dataset.state = kind || '';
  setText('status-message',message);
  document.getElementById('status-spinner').hidden = kind !== 'loading';
  retry.hidden = kind !== 'error';
}

async function checkHealth() {
  const indicator = document.getElementById('api-status');
  try {
    const result = await getJSON('/api/health',{}, {ttl:0});
    indicator.dataset.state = result.data.database === 'ok' ? 'ok' : 'error';
    indicator.lastElementChild.textContent = result.data.database === 'ok' ? 'MySQL connecté' : 'Base indisponible';
  } catch { indicator.dataset.state='error';indicator.lastElementChild.textContent='Service indisponible'; }
}

function qualityList(id, entries){
  const list=document.getElementById(id);list.replaceChildren();
  for(const [label,value] of entries){const row=element('div');row.append(element('dt','',label),element('dd','',finite(value)?fmt(value):value??'—'));list.append(row);}
}

function priceCards(data, segment) {
  const totalSpec=metricSpec(segment,'total'),rateSpec=metricSpec(segment,'rate');
  const total=findMetric(data.prices,totalSpec),rate=findMetric(data.prices,rateSpec),counts=data.counts;
  animateKpi('kpi-total',counts.observations,value=>setText('kpi-total',fmt(Math.round(value))));
  const short=segment==='supplied'?'CSV logements (base inconnue)':segment==='raw'?'CSV immobilier (unité inconnue)':segment==='sale'?'vente totale':'loyer mensuel';
  setText('kpi-median-label',`Prix médian · ${short}`);
  animateKpi('kpi-median',total?.median_dzd,value=>setPriceText('kpi-median',value,totalSpec.unit),totalSpec.unit);
  setText('kpi-rate-label',segment==='raw'?'Montant par surface':`Médiane · ${rateSpec.label}`);
  animateKpi('kpi-rate',segment==='raw'?null:rate?.median_dzd,value=>setPriceText('kpi-rate',value,rateSpec.unit),rateSpec.unit);
  animateKpi('kpi-wilayas',counts.distinct_wilayas,value=>setText('kpi-wilayas',fmt(Math.round(value))));
  qualityList('quality-list', [['Montants CSV logements (DZD)',counts.supplied_dzd_count],['Montants CSV immobilier (bruts)',counts.raw_source_count],['Prix Lkeria comparables',counts.comparable_prices],['Transactions non renseignées',counts.unknown_transactions],['Prix de substitution',counts.price_placeholders],['Sans wilaya appariée',counts.without_wilaya],['Montants extrêmes signalés',counts.extreme_prices]]);
}

async function overview(f,segment,current){
  const [statistics,geographical,types]=await Promise.all([getJSON('/api/statistics',f),getJSON('/api/analysis/geographic',f),getJSON('/api/analysis/property-types',f)]);
  if(!current())return;
  priceCards(statistics.data,segment);
  const rate=metricSpec(segment,'rate'),total=metricSpec(segment,'total');
  setText('overview-geo-title',`${rate.label} médian par wilaya`);
  setText('overview-geo-note',`Prix au m² · jusqu’à 14 territoires`);
  priceBar('overview-geo',geographical.data.groups,rate);
  typesDonut('overview-types',types.data.groups);
  setText('overview-hist-title',`Distribution · ${total.label.toLowerCase()}`);
  histogram('overview-hist',statistics.data.histogram,total);
}

function renderGeoTable(groups,spec){
  const table=document.getElementById('geo-table');table.replaceChildren();
  for(const row of groups){
    const rate=findMetric(row.prices,spec),tr=element('tr');
    for(const value of [row.label||'Non apparié',fmt(row.counts.observations),fmt(rate?.observations||0),money(rate?.median_dzd,spec.unit),fmt(row.counts.candidate_geography)])tr.append(element('td','',value));
    table.append(tr);
  }
  if(!groups.length){const tr=element('tr'),td=element('td','table-empty','Aucun territoire dans ce périmètre.');td.colSpan=5;tr.append(td);table.append(tr);}
}

async function geographical(f,segment,current){
  const level=geoLevel.value,metric=mapMetric.value,rate=metricSpec(segment,'rate');
  const [groups,mapData]=await Promise.all([getJSON('/api/analysis/geographic',{...f,level}),getJSON('/api/map',{...f,level})]);
  if(!current())return;
  const rows=groups.data.groups;
  await map.show(mapData.data,metric,rate,f,current);if(!current())return;
  setText('map-subtitle',level==='wilaya'?'Contours historiques du référentiel de 58 wilayas':'Points de référence des communes, contours des wilayas');
  setText('geo-price-title',`${rate.label} médian par ${level}`);
  setText('geo-price-note',`Prix au m² · jusqu’à 14 territoires`);
  setText('geo-table-unit',`Médiane (${rate.unit})`);
  setText('geo-quality','Certaines localisations sont provisoires ou non appariées.');
  countBar('geo-count',rows);
  priceBar('geo-price',rows,rate);
  renderGeoTable(rows,rate);
}

function rhoText(value){return finite(value)?value.toFixed(4).replace('.',','):'—';}

async function superficies(f,segment,current){
  const spec=metricSpec(segment,surfaceKind.value);
  // Request a live, not precomputed, correlation in the selected transaction population.
  const corrFilters={...f,population:spec.population};
  const [surface,correlation]=await Promise.all([getJSON('/api/analysis/surface',{...f,population:spec.population,point_limit:500}),getJSON('/api/analysis/correlations',corrFilters)]);
  if(!current())return;
  const plotted=scatter('surface-scatter',surface.data.points,spec,surface.meta.points.truncated,surface.data.fit);
  const corr=correlation.data.correlations[spec.population];
  const rho=corr?.spearman?.[spec.field]?.[spec.xField||'surface_m2'];
  setText('surface-rho',rhoText(rho));
  setText('surface-rho-note',finite(rho)?`Association ${rho>0?'positive':rho<0?'négative':'nulle'}, sans lien causal établi.`:'Corrélation indisponible.');
  const fit=surface.data.fit||plotted.fit;
  setText('surface-regression-note',fit?`Pente : ${rhoText(fit.slope)} · R² : ${rhoText(fit.rSquared)} (log-log).`:'Ajustement indisponible.');
  setText('scatter-note',surface.meta.points.truncated?'Points échantillonnés ; ajustement sur la population complète.':'Ajustement descriptif.');
  const ordered=[...surface.data.groups].sort((a,b)=>Object.keys(bands).indexOf(a.id)-Object.keys(bands).indexOf(b.id));
  setText('surface-bands-note',segment==='raw'?'Surfaces brutes sans unité normalisée':`Médiane (${spec.unit}) par classe`);
  priceBar('surface-bands',segment==='raw'?[]:ordered,spec,row=>bands[row.id]||row.label||'Non renseignée');
  heatmap('correlation-heatmap',corr,spec);
}

function knownGroups(groups){return groups.filter(group=>group.id!==null);}
function countKnown(groups){return knownGroups(groups).reduce((n,group)=>n+group.counts.observations,0);}

async function caracteristiques(f,segment,current){
  const characteristic=otherCharacteristic.value,spec=metricSpec(segment,'rate');
  const [typeResponse,rooms,condition,other]=await Promise.all([getJSON('/api/analysis/property-types',f),getJSON('/api/analysis/characteristics',{...f,characteristic:'rooms'}),getJSON('/api/analysis/characteristics',{...f,characteristic:'condition'}),getJSON('/api/analysis/characteristics',{...f,characteristic})]);
  if(!current())return;
  const types=knownGroups(typeResponse.data.groups),roomsRows=knownGroups(rooms.data.groups),conditionRows=knownGroups(condition.data.groups),otherRows=knownGroups(other.data.groups);
  setText('characteristic-types-note',`Prix médians comparables (${spec.unit})`);
  priceBar('characteristic-types',types,spec,row=>typeLabel(row.id),types.length);
  boxplot('characteristic-box',types,spec,row=>typeLabel(row.id),types.length);
  priceBar('characteristic-rooms',roomsRows,spec,row=>characteristicLabel('rooms',row.id));
  priceBar('characteristic-condition',conditionRows,spec,row=>characteristicLabel('condition',row.id));
  priceBar('characteristic-other',otherRows,spec,row=>characteristicLabel(characteristic,row.id));
  qualityList('characteristic-quality',[['Types de bien renseignés',countKnown(typeResponse.data.groups)],['Pièces renseignées',countKnown(rooms.data.groups)],['État standardisé renseigné',countKnown(condition.data.groups)],[`${characteristics[characteristic]} renseigné(e)`,countKnown(other.data.groups)]]);
}

function showFigure(url){
  if(!url?.startsWith('/api/analysis/figures/'))return;
  document.getElementById('figure-img').src=url;
  document.getElementById('figure-dialog').showModal();
}

function hypothesisCard(test,alpha,figures){
  const card=element('article','panel hypothesis-card');
  const decision=test.decision||'Non testable';
  card.append(element('span','test-tag',test.id),element('h2','',test.question),element('span',`decision${decision==='H0 rejetée'?' rejected':''}`,decision));
  const row=element('div','hypothesis-stats');
  for(const [label,value] of [[test.rho===undefined?'ε²':'ρ',rhoText(test.rho??test.effect)],['p brute',pLabel(test.p_value)],['p corrigée',pLabel(test.p_holm)]]){const cell=element('div');cell.append(element('span','',label),element('strong','',value));row.append(cell);}
  card.append(row);
  const effect=element('div'),axis=element('div','effect-axis');
  if(finite(test.rho)){const fill=element('span','effect-fill');fill.style.left=`${50+Math.min(0,test.rho)*50}%`;fill.style.width=`${Math.abs(test.rho)*50}%`;axis.append(fill);}
  const labels=element('div','effect-labels');labels.append(element('span','','−1'),element('span','','ρ = 0'),element('span','','+1'));
  if(finite(test.rho)){effect.append(axis,labels);card.append(effect);}
  const interpretation=test.interpretation|| (finite(test.effect)?`Les distributions observées sont comparées entre wilayas (codes provisoires). ${decision}. L’échantillonnage reste inconnu.`:finite(test.rho)?`L’association observée est ${test.rho>0?'positive':test.rho<0?'négative':'nulle'}. ${decision==='H0 rejetée'?'Le test rejette H0 au seuil corrigé.':'Le test ne rejette pas H0 au seuil corrigé; l’absence de lien n’est pas démontrée.'} L’importance pratique et la causalité restent à établir.`:'Le test ne dispose pas de suffisamment de données exploitables.');
  card.append(element('p','research-decision',decision==='H0 rejetée'?'Hypothèse de recherche soutenue':'Hypothèse de recherche non confirmée'),element('p','',interpretation));
  const details=element('details');details.append(element('summary','','Hypothèses, méthode et limites'));
  for(const [label,text] of [['H₀',test.h0],['Hypothèse de recherche',test.h1],['Méthode',`${test.method.replace(/ \(groupes n ≥ 10\)/,'')} · Holm à ${fmt(alpha*100)} %.`],['Limites','Provenance et indépendance non établies, facteurs de confusion possibles. Les populations sont analysées séparément.']]){
    const p=element('p');p.append(element('strong','',`${label} : `),document.createTextNode(text||'Non renseigné'));details.append(p);
  }
  card.append(details);
  const figure=figures.find(item=>item.name===test.figure);if(figure){const button=element('button','button button-secondary','Voir la figure associée');button.type='button';button.addEventListener('click',()=>showFigure(figure.url));card.append(button);}
  return card;
}

async function hypotheses(current){
  const [hyp,summary]=await Promise.all([getJSON('/api/hypotheses',{}, {ttl:Infinity}),getJSON('/api/analysis/summary',{}, {ttl:Infinity})]);
  if(!current())return;
  const tests=hyp.data.tests;
  const grid=document.getElementById('hypothesis-grid');grid.replaceChildren(...tests.map(test=>hypothesisCard(test,hyp.data.alpha,summary.data.figures)));
}

async function refresh(){
  const currentRevision=++revision,currentView=active,snapshot={...filters},segment=mode;
  const current=()=>revision===currentRevision&&active===currentView;
  const section=document.getElementById(`view-${currentView}`);
  section.dataset.state='loading';section.classList.add('is-loading');section.setAttribute('aria-busy','true');stateMessage('loading','Actualisation des données…');
  try{
    if(currentView==='vue-ensemble')await overview(snapshot,segment,current);
    else if(currentView==='geographie')await geographical(snapshot,segment,current);
    else if(currentView==='superficies')await superficies(snapshot,segment,current);
    else if(currentView==='caracteristiques')await caracteristiques(snapshot,segment,current);
    else if(currentView==='hypotheses')await hypotheses(current);
    else if(currentView==='estimation')await prediction.refresh(current);
    if(!current())return;
    section.dataset.state='ready';stateMessage('');
  }catch(err){if(!current())return;section.dataset.state='error';stateMessage('error',err.message||'Impossible de charger les données.');}
  finally{if(current()){section.classList.remove('is-loading');section.setAttribute('aria-busy','false');}}
}

function filterError(err){const node=document.getElementById('filter-error');node.dataset.catalog='true';setText('filter-error-message',err.message);document.getElementById('retry-filters').hidden=false;node.hidden=false;}
const filterController=initFilters(newFilters=>{
  filters=newFilters;
  const forced=['sale','rental'].includes(filters.transaction_type)?filters.transaction_type:filters.source==='house_prices'?'supplied':filters.source==='real_estate'?'raw':filters.source?.startsWith('annonces_')?'sale':null;
  if(forced){mode=forced;modeSelect.value=mode;modeSelect.disabled=true;}
  else {modeSelect.disabled=false;if(filters.source==='lkeria'&&['supplied','raw'].includes(mode)){mode='sale';modeSelect.value=mode;} if(!Object.keys(filters).length){mode='sale';modeSelect.value=mode;}else if(mode==='supplied'&&(filters.commune||(filters.property_type&&!filters.property_type.startsWith('house_code_')&&filters.property_type!=='unknown'))){mode='raw';modeSelect.value=mode;}}
  if(!['hypotheses','estimation'].includes(active))refresh();
},filterError);
const map=initMap((wid,cid)=>filterController.setLocation(wid,cid));
const prediction=initPrediction(()=>{if(active==='estimation')refresh();});
const navigation=initNavigation(name=>{active=name;refresh();});
modeSelect.addEventListener('change',()=>{mode=modeSelect.value;refresh();});
for(const input of [geoLevel,mapMetric,surfaceKind,otherCharacteristic])input.addEventListener('change',refresh);
retry.addEventListener('click',()=>{clearCache();checkHealth();filterController.loadCatalogs();refresh();});
navigation.start();
filterController.loadCatalogs();
checkHealth();
