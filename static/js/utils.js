const numeric = new Intl.NumberFormat('fr-FR', {maximumFractionDigits: 2});
const compact = new Intl.NumberFormat('fr-FR', {notation: 'compact', maximumFractionDigits: 1});
const currency = new Intl.NumberFormat('fr-FR', {maximumFractionDigits: 0});

export const types = {apartment:'Appartement', villa:'Villa', land:'Terrain', commercial:'Local commercial', unfinished_building:'Carcasse', building:'Immeuble', duplex:'Duplex', studio:'Studio', warehouse:'Hangar', bungalow:'Bungalow', factory:'Usine', villa_floor:'Niveau de villa', office:'Bureau', house:'Maison'};
export const transactions = {sale:'Vente', rental:'Location', unknown:'Non renseignée'};
export const conditions = {new:'Neuf', very_good:'Très bon état', good:'Bon état', needs_renovation:'À rénover', finished:'Fini', partially_finished:'Semi fini', finish:'Fini', semi_finish:'Semi fini'};
export const sources = {house_prices:'Fichier fourni · prix des logements', real_estate:'Fichier fourni · immobilier', lkeria:'Lkeria', open_admin_data:'Open Admin Data'};
export const geography = {candidate_code:'Code provisoire', unique_commune_name:'Commune unique', unmatched:'Non apparié', ambiguous_commune:'Commune ambiguë', commune_with_wilaya:'Commune et wilaya', wilaya_only_commune_unmatched:'Wilaya seule'};
export const bases = {total_sale:'DZD', per_m2:'DZD/m²', per_month:'DZD/mois', per_day:'DZD/jour', per_night:'DZD/nuit', per_year:'DZD/an', per_week:'DZD/semaine', per_m2_month:'DZD/m²/mois'};
export const bands = {under_80:'< 80 m²', '80_to_149':'80–<150 m²', '150_to_299':'150–<300 m²', '300_and_above':'≥ 300 m²', unknown:'Non renseignée'};
export const characteristics = {rooms:'Pièces', bathrooms:'Salles de bains', floor:'Étage', building_age_years:'Âge du bâtiment', condition:'État', condition_score:'Score d’état', has_elevator:'Ascenseur', has_parking:'Parking', has_garden_or_terrace:'Jardin / terrasse', has_legal_deed:'Acte', distance_to_center_km:'Distance au centre'};

export const finite = value => typeof value === 'number' && Number.isFinite(value);
export const fmt = value => finite(value) ? numeric.format(value) : '—';
export const fmtCompact = value => finite(value) ? compact.format(value) : '—';
export const money = (value, unit = 'DZD') => finite(value) ? `${currency.format(value)} ${unit}` : '—';
export const dateLabel = value => value ? new Intl.DateTimeFormat('fr-FR', {dateStyle:'medium', timeZone:'UTC'}).format(new Date(value)) : '—';
export const pLabel = value => finite(value) ? (value > 0 && value < .0001 ? '< 0,0001' : value.toFixed(4).replace('.', ',')) : '—';
export const typeLabel = value => value === null || value === undefined ? 'Non renseigné' : types[value] || value;
export const characteristicLabel = (key, value) => {
  if (value === null || value === undefined) return 'Non renseigné';
  if (key === 'condition') return conditions[value] || value;
  if (key.startsWith('has_')) return Number(value) === 1 ? 'Oui' : 'Non';
  if (key === 'distance_to_center_km') return `${fmt(Number(value))} km`;
  return fmt(Number(value));
};

export function metricSpec(mode, kind = 'rate') {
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
