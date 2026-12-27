import { downloadCSV, getJSON } from './api.js';
import { bases, conditions, dateLabel, element, externalLink, fmt, geography, money, sources, transactions, typeLabel } from './utils.js';

export function initTable(onChange, getFilters) {
  const body=document.getElementById('property-rows'), dialog=document.getElementById('detail-dialog');
  const search=document.getElementById('search-input'), limit=document.getElementById('page-limit');
  const previous=document.getElementById('previous-page'), next=document.getElementById('next-page');
  let query={page:1,limit:20,sort:'record_id',order:'asc'}, timer, detailVersion=0, exportActive=false;

  function change(patch) {query={...query,...patch};onChange();}
  function searchNow(){clearTimeout(timer);const q=search.value.trim();if(q===(query.q||''))return;change({q,page:1});}
  document.getElementById('search-form').addEventListener('submit',event=>{event.preventDefault();searchNow();});
  search.addEventListener('input',()=>{clearTimeout(timer);timer=setTimeout(searchNow,320);});
  limit.addEventListener('change',()=>change({page:1,limit:Number(limit.value)}));
  previous.addEventListener('click',()=>change({page:Math.max(1,query.page-1)}));
  next.addEventListener('click',()=>change({page:query.page+1}));
  document.querySelectorAll('.sort-button').forEach(button=>button.addEventListener('click',()=>{
    const sort=button.dataset.sort, order=query.sort===sort&&query.order==='asc'?'desc':'asc';
    change({sort,order,page:1});
  }));

  document.getElementById('export-csv').addEventListener('click',async event=>{
    if(exportActive)return;
    exportActive=true;const button=event.currentTarget,status=document.getElementById('export-status');
    button.disabled=true;status.textContent='Préparation du fichier CSV complet…';
    try{
      const {page,limit,...tableFilters}=query;
      await downloadCSV({...getFilters(),...tableFilters});status.textContent='Export CSV téléchargé.';
    }catch(err){status.textContent=`Export impossible : ${err.message}`;}
    finally{exportActive=false;button.disabled=false;}
  });

  function cell(row, text, sub){const td=element('td','',text);if(sub)td.append(element('span','cell-sub',sub));row.append(td);return td;}
  function render(payload){
    const rows=payload.data, p=payload.meta.pagination;
    query.page=p.page;
    body.replaceChildren();
    for(const item of rows){
      const row=element('tr');
      cell(row,item.commune_name||item.wilaya_name||'Non apparié',item.commune_name?item.wilaya_name:null);
      cell(row,typeLabel(item.type_code));
      const td=element('td');td.append(element('span',`transaction-pill ${item.transaction_type}`,transactions[item.transaction_type]||'Non renseignée'));row.append(td);
      const unit=item.price_basis?bases[item.price_basis]||'DZD':'DZD';
      cell(row,item.price_dzd===null && item.source_code==='real_estate'?fmt(Number(item.raw_price))+' (brut)':money(item.price_dzd,unit),item.source_code==='real_estate'&&item.price_dzd===null?'Unité inconnue':item.price_placeholder?'Prix de substitution':item.price_dzd!==null&&!item.price_basis?'Base inconnue':item.extreme_price_screen?'Prix extrême signalé':null);
      cell(row,item.surface_m2===null?(item.source_code==='real_estate'?`${fmt(item.raw_area)} (brut)`:'—'):`${fmt(item.surface_m2)} m²`);
      cell(row,fmt(item.rooms));cell(row,sources[item.source_code]||item.source_code);cell(row,dateLabel(item.publication_date));
      const action=element('td'),button=element('button','button button-secondary','Voir');button.type='button';button.setAttribute('aria-label',`Voir les détails de ${item.record_id}`);button.addEventListener('click',()=>showDetail(item.detail_url));action.append(button);row.append(action);body.append(row);
    }
    if(!rows.length){const row=element('tr'),td=element('td','table-empty','Aucun bien ne correspond à ces critères.');td.colSpan=9;row.append(td);body.append(row);}
    document.getElementById('table-count').textContent=`${fmt(p.total)} observation${p.total===1?'':'s'} correspondant aux critères`;
    document.getElementById('page-indicator').textContent=p.total?`Page ${fmt(p.page)} sur ${fmt(p.pages)} · ${fmt(rows.length)} lignes affichées`:'Aucun résultat';
    previous.disabled=!p.has_previous;next.disabled=!p.has_next;
    document.querySelectorAll('.sort-button').forEach(button=>{const active=button.dataset.sort===query.sort;button.classList.toggle('active',active);button.parentElement.setAttribute('aria-sort',active?(query.order==='asc'?'ascending':'descending'):'none');button.querySelector('span').textContent=active?(query.order==='asc'?'↑':'↓'):'↕';});
  }

  function boolean(value){return value===null||value===undefined?'Non renseigné':value?'Oui':'Non';}
  async function showDetail(url){
    const version=++detailVersion, content=document.getElementById('detail-content');
    content.replaceChildren(element('p','notice','Chargement des détails…'));dialog.showModal();
    try{
      const {data:item}=await getJSON(url);
      if(version!==detailVersion||!dialog.open)return;
      const hero=element('div','detail-hero');hero.append(element('strong','',money(item.price_dzd,bases[item.price_basis]||'DZD')),element('p','',`${typeLabel(item.type_code)} · ${transactions[item.transaction_type]} · ${item.commune_name||item.wilaya_name||'Localisation non appariée'}`));
      const grid=element('dl','detail-grid');
      const fields=[['Wilaya',item.wilaya_name],['Commune',item.commune_name],['Appariement géographique',geography[item.geo_match_status]||item.geo_match_status],['Base du prix',bases[item.price_basis]||'Non renseignée'],['Montant brut',item.raw_price],['Unité monétaire brute',item.raw_currency],['Prix affiché d’origine',item.price_text],['Surface',item.surface_m2===null?null:`${fmt(item.surface_m2)} m²`],['Tarif de vente au m²',money(item.price_per_m2_dzd,'DZD/m²')],['Loyer au m²',money(item.monthly_rent_per_m2_dzd,'DZD/m²/mois')],['Pièces',fmt(item.rooms)],['Salles de bains',fmt(item.bathrooms)],['Étage',fmt(item.floor)],['État',conditions[item.property_condition]||item.condition_raw],['Ancienneté',item.building_age_years===null?null:`${fmt(item.building_age_years)} ans`],['Ascenseur',boolean(item.has_elevator)],['Parking',boolean(item.has_parking)],['Jardin / terrasse',boolean(item.has_garden_or_terrace)],['Acte',boolean(item.has_legal_deed)],['Prix de substitution',boolean(item.price_placeholder)],['Prix extrême signalé',boolean(item.extreme_price_screen)],['Population wilaya (2008)',fmt(item.population_2008)],['Écoles (CSV commune)',fmt(item.schools)],['Arrêts (CSV commune)',fmt(item.stops)],['Sources rapprochées',(item.source_links||[]).map(link=>sources[link.source_code]||link.source_code).join(', ')||null],['Source',sources[item.source_code]||item.source_code],['Date de publication',dateLabel(item.publication_date)],['Date de collecte',dateLabel(item.collection_date)],['Identifiant de référence',item.record_id]];
      for(const [label,value] of fields){const div=element('div');div.append(element('dt','',label),element('dd','',value??'Non renseigné'));grid.append(div);}
      content.replaceChildren(hero,grid);
      const link=externalLink(item.source_url,'Consulter la source de l’annonce');if(link){const p=element('p','notice');p.append(link);content.append(p);}
    }catch(err){if(version===detailVersion&&dialog.open)content.replaceChildren(element('p','notice',err.message));}
  }
  dialog.addEventListener('close',()=>{detailVersion++;});
  return {params:()=>({...query}),resetPage:()=>{query.page=1;},render};
}
