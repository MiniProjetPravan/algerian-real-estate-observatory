import {getJSON, postJSON} from './api.js';
import {element, fmt, money, setText, typeLabel, characteristics, conditions} from './utils.js';

export function initPrediction() {
  const form = document.getElementById('prediction-form');
  const fields = document.getElementById('prediction-fields');
  const error = document.getElementById('prediction-error');
  const select = name => form.elements.namedItem(name);
  let metadata, chart, submitting = false;

  function fill(control, options, label) {
    const old = control.value;
    control.replaceChildren(new Option(label, ''), ...options.map(([value, text]) => new Option(text, value)));
    if (options.some(([value]) => value === old)) control.value = old;
    else if (options.length === 1) control.value = options[0][0];
  }

  function unique(rows, key, label) {
    return [...new Map(rows.map(row => [row[key], label(row)])).entries()];
  }

  function updateCommunes() {
    const rows = metadata.domain.locations.filter(row => row.wilaya_id === select('wilaya_id').value);
    if (metadata.features.includes('commune_id')) fill(select('commune_id'), unique(rows, 'commune_id', row => row.commune_name), 'Choisir une commune');
    updateTypes();
  }

  function updateTypes() {
    const rows = metadata.domain.locations.filter(row => row.wilaya_id === select('wilaya_id').value &&
      (!metadata.features.includes('commune_id') || row.commune_id === select('commune_id').value));
    fill(select('type_code'), unique(rows, 'type_code', row => typeLabel(row.type_code)), 'Choisir un type');
  }

  function limits(control, name) {
    const range = metadata.domain.ranges[name];
    if (range) {
      control.min = range.min;
      control.max = range.max;
      control.placeholder = `${fmt(range.min)} – ${fmt(range.max)}`;
    }
  }

  function resetResult() {
    setText('prediction-total', '—');
    setText('prediction-rate', '—');
    error.hidden = true;
  }

  function renderFeatures(features) {
    metadata = features;
    const commune = select('commune_id');
    commune.closest('label').hidden = !features.features.includes('commune_id');
    commune.required = features.features.includes('commune_id');
    commune.disabled = !commune.required;
    fill(select('wilaya_id'), unique(features.domain.locations, 'wilaya_id', row => row.wilaya_name), 'Choisir une wilaya');
    updateCommunes();
    limits(select('surface_m2'), 'surface_m2');
    const optional = document.getElementById('prediction-optional');
    optional.replaceChildren();
    for (const name of features.features.filter(name => !['wilaya_id','commune_id','type_code','surface_m2'].includes(name))) {
      const label = element('label', '', name === 'property_condition' ? 'État du bien' : characteristics[name] || name);
      let control;
      if (features.domain.categories[name]) {
        control = element('select');
        fill(control, features.domain.categories[name].map(value => [value, conditions[value] || value]), 'Non renseigné');
      } else {
        control = element('input');
        control.type = 'number';
        control.step = name === 'distance_to_center_km' ? 'any' : '1';
        limits(control, name);
      }
      control.name = name;
      label.append(control);
      optional.append(label);
    }
    fields.disabled = !features.domain.locations.length;
    setText('prediction-feature-note', features.status === 'ready'
      ? 'Les codes de type du CSV n’ont pas de définition connue. Les champs facultatifs peuvent être laissés vides ; la saisie est limitée au domaine d’entraînement.'
      : 'Les valeurs proposées proviennent du CSV admissible. Aucun modèle entraîné.');
  }

  function renderMetrics(data, importance) {
    const ready = data.status === 'ready';
    setText('prediction-status-title', ready ? `Modèle disponible · ${data.selected_model}` : 'Entraînement impossible avec les données actuelles');
    setText('prediction-status-text', ready ? 'Modèle du montant DZD fourni, sélectionné par validation croisée sur des groupes distincts. Transaction et base inconnues.'
      : `${fmt(data.audit.eligible_rows)} annonces admissibles sur ${fmt(data.audit.mysql_rows)} observations. Au moins ${fmt(data.audit.minimum_rows)} annonces et ${fmt(data.audit.minimum_groups)} groupes sont requis.`);
    setText('prediction-sample', `Entraînement : ${fmt(data.training_rows)} · Test : ${fmt(data.testing_rows)}`);
    const rows = document.getElementById('prediction-metrics');
    rows.replaceChildren();
    for (const [name, value] of Object.entries(data.models)) {
      const tr = element('tr');
      for (const text of [name, money(value?.test.mae), money(value?.test.rmse), fmt(value?.test.r2), money(value?.test.median_absolute_error)]) tr.append(element('td','',text));
      rows.append(tr);
    }
    document.getElementById('prediction-limitations').replaceChildren(...data.limitations.map(text => element('li','',text)));
    chart?.destroy();
    chart = null;
    const hasImportance = importance.status === 'ready' && importance.features.length > 0;
    document.getElementById('prediction-importance-wrap').hidden = !hasImportance;
    document.getElementById('prediction-importance-empty').hidden = hasImportance;
    const ranked = [...importance.features].sort((a,b)=>b.mean_mae_increase-a.mean_mae_increase);
    const labels = {wilaya_id:'Wilaya (code)',type_code:'Type (code)',surface_m2:'Superficie'};
    if (hasImportance) chart = new Chart(document.getElementById('prediction-importance'), {
      type:'bar', data:{labels:ranked.map(row => labels[row.feature] || characteristics[row.feature] || row.feature),
        datasets:[{label:'Variation de MAE (DZD)', data:ranked.map(row => row.mean_mae_increase), backgroundColor:'#14877e'}]},
      options:{indexAxis:'y', responsive:true, maintainAspectRatio:false, locale:'fr-FR', scales:{y:{ticks:{autoSkip:false,font:{size:10}}}}, plugins:{legend:{display:false}}}
    });
  }

  select('wilaya_id').addEventListener('change', updateCommunes);
  select('commune_id').addEventListener('change', updateTypes);
  form.addEventListener('input', resetResult);
  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (!metadata || submitting) return;
    resetResult();
    const data = {};
    for (const name of metadata.features) {
      const control = select(name);
      if (control.value !== '') data[name] = control.type === 'number' ? Number(control.value) : control.value;
    }
    submitting = true;
    fields.disabled = true;
    try {
      const result = (await postJSON('/api/predict', data)).data;
      setText('prediction-total', money(result.estimated_price_dzd));
      setText('prediction-rate', money(result.estimated_price_per_m2_dzd, 'DZD/m² (ratio)'));
    } catch (err) { error.textContent = err.message; error.hidden = false; }
    finally { submitting = false; fields.disabled = false; }
  });

  return {async refresh(current) {
    const [features, metrics, importance] = await Promise.all([
      getJSON('/api/model/features'), getJSON('/api/model/metrics'), getJSON('/api/model/importance')]);
    if (!current()) return;
    renderFeatures(features.data);
    renderMetrics(metrics.data, importance.data);
  }};
}
