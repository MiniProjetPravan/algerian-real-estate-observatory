import { getJSON } from './api.js';
import { element, sources, typeLabel, money, priceInputScale, priceInputToDzd } from './utils.js';

const fieldLabels = {wilaya:'Wilaya', commune:'Commune', property_type:'Type', transaction_type:'Transaction', min_price:'Prix min.', max_price:'Prix max.', min_surface:'Surface min.', max_surface:'Surface max.', rooms:'Pièces', condition:'État', publication_from:'Publication depuis', publication_to:'Publication jusqu’au', price_basis:'Base du prix', source:'Source', geo_match_status:'Géographie'};

export function initFilters(onChange, onError) {
  const form = document.getElementById('global-filters');
  const wilaya = form.elements.wilaya, commune = form.elements.commune;
  const error = document.getElementById('filter-error');
  const errorMessage = document.getElementById('filter-error-message');
  const retryFilters = document.getElementById('retry-filters');
  const chips = document.getElementById('active-filters');
  let communeVersion = 0, pendingInput, last = null;

  function options(select, entries, prompt) {
    const selected = select.value;
    select.replaceChildren(new Option(prompt, ''));
    entries.forEach(([value, label]) => select.append(new Option(label, value)));
    if ([...select.options].some(option => option.value === selected)) select.value = selected;
  }

  async function loadCommunes(selected = '') {
    const version = ++communeVersion;
    commune.disabled = true;
    options(commune, [], wilaya.value ? 'Chargement des communes…' : 'Toutes les communes');
    if (!wilaya.value) return true;
    try {
      const result = await getJSON('/api/communes', {wilaya: wilaya.value}, {ttl: 3600000});
      if (version !== communeVersion) return false;
      options(commune, result.data.map(row => [row.commune_id, row.name_en]), 'Toutes les communes');
      commune.disabled = false;
      if ([...commune.options].some(option => option.value === selected)) commune.value = selected;
      return true;
    } catch (err) {
      if (version !== communeVersion) return false;
      options(commune, [], 'Communes indisponibles');
      onError(err);
      return false;
    }
  }

  async function loadCatalogs() {
    try {
      const [wilayas, types, dataSources] = await Promise.all([
        getJSON('/api/wilayas', {}, {ttl: 3600000}), getJSON('/api/property-types', {}, {ttl: 3600000}), getJSON('/api/sources', {}, {ttl: 3600000})
      ]);
      options(wilaya, wilayas.data.map(row => [row.wilaya_id, `${String(row.code_candidate).padStart(2,'0')} · ${row.name_en}`]), 'Toutes les wilayas');
      options(form.elements.property_type, [...types.data.map(row => [row.type_code, typeLabel(row.type_code)]), ['unknown','Non renseigné']], 'Tous les types');
      options(form.elements.source, dataSources.data.filter(row => row.properties > 0 || row.linked_properties > 0).map(row => [row.source_code, sources[row.source_code] || row.source_code]), 'Toutes les sources');
      if (wilaya.value && !await loadCommunes(commune.value)) return false;
      delete error.dataset.catalog; error.hidden = true; retryFilters.hidden = true;
      return true;
    } catch (err) { onError(err); return false; }
  }

  function collect() {
    const values = Object.fromEntries([...new FormData(form)].filter(([,value]) => value !== ''));
    const priceScale = priceInputScale(values.price_input_unit);
    delete values.price_input_unit;
    for (const name of ['min_price','max_price','min_surface','max_surface']) {
      if (!(name in values)) continue;
      if (!/^\d+(\.\d{1,6})?$/.test(values[name]) || !Number.isFinite(Number(values[name]))) throw new Error('Saisissez des nombres positifs ou nuls avec au maximum six décimales.');
    }
    for (const name of ['min_price','max_price']) {
      if (name in values) values[name] = priceInputToDzd(values[name],priceScale);
    }
    if ('rooms' in values && (!/^\d+$/.test(values.rooms) || Number(values.rooms) > 32767)) throw new Error('Le nombre de pièces doit être un entier positif ou nul.');
    for (const [min,max,label] of [['min_price','max_price','Le prix'],['min_surface','max_surface','La surface']]) {
      if (min in values && max in values && Number(values[min]) > Number(values[max])) throw new Error(`${label} minimum doit être inférieur ou égal au maximum.`);
    }
    if (values.publication_from && values.publication_to && values.publication_from > values.publication_to) throw new Error('La date de début doit précéder la date de fin.');
    return values;
  }

  function drawChips(values) {
    chips.replaceChildren();
    for (const [key,value] of Object.entries(values)) {
      const field = form.elements[key];
      const display = ['min_price','max_price'].includes(key) ? money(Number(value)) : field.tagName === 'SELECT' ? field.selectedOptions[0]?.textContent || value : value;
      const button = element('button','filter-chip',`${fieldLabels[key]} : ${display}`);
      button.type = 'button'; button.setAttribute('aria-label',`Retirer le filtre ${fieldLabels[key]}`);
      button.append(element('span','', '×'));
      button.addEventListener('click', async () => {
        field.value = '';
        if (key === 'wilaya') { commune.value = ''; await loadCommunes(); }
        apply();
      });
      chips.append(button);
    }
    if (!Object.keys(values).length) chips.append(element('span','filter-none','Aucun filtre'));
  }

  function apply() {
    clearTimeout(pendingInput);
    try {
      const values = collect();
      if (!error.dataset.catalog) error.hidden = true;
      drawChips(values);
      const snapshot = JSON.stringify(values);
      if (snapshot !== last) { last = snapshot; onChange(values); }
    } catch (err) { delete error.dataset.catalog; retryFilters.hidden=true; errorMessage.textContent = err.message; error.hidden = false; }
  }

  form.addEventListener('submit', event => { event.preventDefault(); apply(); });
  form.addEventListener('change', async event => {
    if (event.target === wilaya) { commune.value = ''; await loadCommunes(); }
    apply();
  });
  form.addEventListener('input', event => {
    if (event.target.type === 'number') { clearTimeout(pendingInput); pendingInput = setTimeout(apply, 320); }
  });
  document.getElementById('reset-filters').addEventListener('click', async () => { form.reset(); await loadCommunes(); apply(); });
  retryFilters.addEventListener('click',async()=>{if(await loadCatalogs())apply();});
  async function setLocation(wid, cid = '') {
    wilaya.value = wid;
    commune.value = '';
    await loadCommunes(cid);
    apply();
  }

  return {loadCatalogs, setLocation, apply};
}
