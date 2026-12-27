const numeric = new Intl.NumberFormat('fr-FR', {maximumFractionDigits: 2});
const compact = new Intl.NumberFormat('fr-FR', {notation: 'compact', maximumFractionDigits: 1});
const currency = new Intl.NumberFormat('fr-FR', {maximumFractionDigits: 0});

export const types = {house_code_0:'Appartement (estimé, 0)',house_code_1:'Duplex (estimé, 1)',house_code_2:'Villa (estimé, 2)',apartment:'Appartement', villa:'Villa', land:'Terrain', commercial:'Local commercial', unfinished_building:'Carcasse', building:'Immeuble', duplex:'Duplex', studio:'Studio', warehouse:'Hangar', bungalow:'Bungalow', factory:'Usine', villa_floor:'Niveau de villa', office:'Bureau', house:'Maison'};
export const transactions = {sale:'Vente', rental:'Location', unknown:'Non renseignée'};
export const conditions = {new:'Neuf', very_good:'Très bon état', good:'Bon état', needs_renovation:'À rénover', finished:'Fini', partially_finished:'Semi fini', finish:'Fini', semi_finish:'Semi fini'};
export const sources = {annonces_kaggle:'CSV annonces · Kaggle',annonces_lkeria:'CSV annonces · Lkeria',annonces_darrna:'CSV annonces · Darrna',house_prices:'Fichier fourni · prix des logements', real_estate:'Fichier fourni · immobilier', lkeria:'Lkeria', open_admin_data:'Open Admin Data'};
export const geography = {candidate_code:'Code provisoire', unique_commune_name:'Commune unique', unmatched:'Non apparié', ambiguous_commune:'Commune ambiguë', commune_with_wilaya:'Commune et wilaya', wilaya_only_commune_unmatched:'Wilaya seule'};
export const bases = {total_sale:'DZD', per_m2:'DZD/m²', per_month:'DZD/mois', per_day:'DZD/jour', per_night:'DZD/nuit', per_year:'DZD/an', per_week:'DZD/semaine', per_m2_month:'DZD/m²/mois'};
export const bands = {under_80:'< 80 m²', '80_to_149':'80–<150 m²', '150_to_299':'150–<300 m²', '300_and_above':'≥ 300 m²', unknown:'Non renseignée'};
export const characteristics = {population_2008:'Population 2008',schools:'Écoles',stops:'Arrêts',commune_distance_km:'Distance centre commune',price_type:'Type de négociation',proximity_to_public_facilities:'Proximité des services (code)',location_tier:'Niveau de localisation (code)',condition_score:'État (score source)',rooms:'Pièces', bathrooms:'Salles de bains', floor:'Étage', building_age_years:'Âge du bâtiment', condition:'État', condition_score:'Score d’état', has_elevator:'Ascenseur', has_parking:'Parking', has_garden_or_terrace:'Jardin / terrasse', has_legal_deed:'Acte', distance_to_center_km:'Distance au centre'};

export const finite = value => typeof value === 'number' && Number.isFinite(value);
export const fmt = value => finite(value) ? numeric.format(value) : '—';
export const fmtCompact = value => finite(value) ? compact.format(value) : '—';
// One million centimes equals 10,000 DZD. API values remain in DZD.
const centimeNumber = new Intl.NumberFormat('fr-FR', {maximumFractionDigits: 4});
export function priceShort(value, unit = 'DZD') {
  if (!finite(value)) return '—';
  if (!unit.startsWith('DZD')) return `${fmt(value)} ${unit}`;
  const magnitude = Math.abs(value);
  const scale = magnitude >= 1e7 ? 1e7 : magnitude >= 1e4 ? 1e4 : .01;
  const amount = value / scale;
  const label = scale === 1e7 ? 'milliard' : scale === 1e4 ? 'million' : 'centime';
  return `${centimeNumber.format(amount)} ${label}${Math.abs(amount)>1?'s':''}${scale===.01?'':' de centimes'}${unit.slice(3)}`;
}
export const money = (value, unit = 'DZD') => finite(value) ? (unit.startsWith('DZD') ? `${priceShort(value,unit)} (${currency.format(value)} ${unit})` : priceShort(value,unit)) : '—';
export function priceTick(value, unit = 'DZD') {
  return priceShort(value, unit).replace(/ milliards? de centimes/g,' Md c').replace(/ millions? de centimes/g,' M c').replace(/ centimes?/g,' c');
}
export function setPriceText(id, value, unit='DZD') {
  const node = document.getElementById(id);
  node.textContent = priceShort(value,unit);
  if (finite(value) && unit.startsWith('DZD')) node.append(element('span','price-equivalent',` (${currency.format(value)} ${unit})`));
}
// Presentation-only motion. Cancel a pending counter when its filter changes.
const kpiMotion = new Map();
const motionPreference = window.matchMedia('(prefers-reduced-motion: reduce)');
export const reducedMotion = () => motionPreference.matches;
export const chartAnimation = () => reducedMotion() ? false : {duration:480,easing:'easeOutQuart'};
motionPreference.addEventListener('change', () => {
  // Stop an in-flight chart transition when the OS/browser preference changes.
  if (reducedMotion() && window.Chart) {
    for (const chart of Object.values(window.Chart.instances)) {
      chart.stop();
      chart.options.animation = false;
      chart.update('none');
    }
  }
});

export function animateKpi(id, value, render, unit='') {
  const prior = kpiMotion.get(id);
  if (prior?.frame) cancelAnimationFrame(prior.frame);
  const start = prior?.unit === unit && finite(prior.current) ? prior.current : 0;
  const state = {current:start, unit, frame:0};
  kpiMotion.set(id,state);
  const finish = () => {
    state.current = value;
    state.frame = 0;
    render(value);
  };
  if (reducedMotion() || !finite(value) || start === value) {
    finish();
    return;
  }
  const began = performance.now();
  const step = now => {
    const progress = Math.min(1,(now-began)/620);
    if (progress >= 1 || reducedMotion()) {
      finish();
      return;
    }
    state.current = start+(value-start)*(1-(1-progress)**3);
    render(state.current);
    state.frame = requestAnimationFrame(step);
  };
  state.frame = requestAnimationFrame(step);
}

export const priceInputScale = unit => ({DZD:1,million:10000,milliard:10000000})[unit] || 1;
export function priceInputToDzd(value, scale) {
  const [whole, fraction=''] = value.split('.');
  const numerator = BigInt(whole+fraction)*BigInt(scale);
  const divisor = 10n**BigInt(fraction.length);
  const remainder = (numerator%divisor).toString().padStart(fraction.length,'0').replace(/0+$/,'');
  return `${numerator/divisor}${remainder?'.'+remainder:''}`;
}
export const dateLabel = value => value ? new Intl.DateTimeFormat('fr-FR', {dateStyle:'medium', timeZone:'UTC'}).format(new Date(value)) : '—';
export const pLabel = value => finite(value) ? (value < .0001 ? '< 0,0001' : value.toFixed(4).replace('.', ',')) : '—';
export const typeLabel = value => value === null || value === undefined ? 'Non renseigné' : types[value] || value;
export const characteristicLabel = (key, value) => {
  if (value === null || value === undefined) return 'Non renseigné';
  if (['price_type','proximity_to_public_facilities'].includes(key)) return value;
  if (key === 'condition') return conditions[value] || value;
  if (key.startsWith('has_')) return Number(value) === 1 ? 'Oui' : 'Non';
  if (key === 'distance_to_center_km') return `${fmt(Number(value))} km`;
  return fmt(Number(value));
};

export function metricSpec(mode, kind = 'rate') {
  if (mode === 'supplied') return kind === 'rate'
    ? {transaction:'unknown',metric:'supplied_ratio',basis:'unknown',field:'supplied_ratio',unit:'DZD/m² (ratio)',label:'Montant/surface du CSV',population:'supplied_ratio',source:'house_prices'}
    : {transaction:'unknown',metric:'supplied_dzd',basis:'unknown',field:'price_dzd',unit:'DZD',label:'Montant du CSV logements',population:'supplied_unknown_basis',source:'house_prices'};
  if (mode === 'raw') return {transaction:'unknown',metric:'raw_source_amount',basis:'unknown',field:'raw_price',unit:'unité inconnue',label:'Montant brut du CSV immobilier',population:'real_estate_raw',source:'real_estate',xField:'raw_area',xUnit:'unité inconnue'};
  if (mode === 'rental') {
    return kind === 'rate' ? {transaction:'rental', metric:'rent_dzd_per_m2_month', basis:'per_m2_month', field:'monthly_rent_per_m2_dzd', unit:'DZD/m²/mois', label:'Loyer au m²', population:'rent_per_m2_month'}
      : {transaction:'rental', metric:'advertised_dzd', basis:'per_month', field:'price_dzd', unit:'DZD/mois', label:'Loyer mensuel', population:'rent_monthly'};
  }
  return kind === 'rate' ? {transaction:'sale', metric:'sale_dzd_per_m2', basis:'per_m2', field:'price_per_m2_dzd', unit:'DZD/m²', label:'Prix de vente au m²', population:'sale_per_m2'}
    : {transaction:'sale', metric:'advertised_dzd', basis:'total_sale', field:'price_dzd', unit:'DZD', label:'Prix total de vente', population:'sale_total'};
}

export function findMetric(prices, spec) {
  return prices?.find(row => row.transaction_type === spec.transaction && row.metric === spec.metric && row.basis === spec.basis);
}

export function element(tag, className = '', text = undefined) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}
export const setText = (id, text) => { document.getElementById(id).textContent = text; };
export function externalLink(url, label) {
  if (!url) return null;
  try {
    const parsed = new URL(url);
    if (!['https:', 'http:'].includes(parsed.protocol)) return null;
    const link = element('a', '', label);
    link.href = parsed.href;
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    return link;
  } catch { return null; }
}
