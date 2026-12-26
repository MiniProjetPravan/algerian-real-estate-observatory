const pending = new Map();
const cache = new Map();

const messages = {
  invalid_parameter: 'Vérifiez les valeurs des filtres.',
  database_unavailable: 'Le service de données MySQL est temporairement indisponible.',
  analysis_unavailable: 'Les résultats de la Phase 4 sont indisponibles.',
  correlation_limit: 'L’échantillon est trop grand. Affinez les filtres.',
  not_found: 'Cette ressource est introuvable.',
  internal_error: 'Le serveur a rencontré une erreur.'
};

export function requestURL(path, params = {}) {
  const url = new URL(path, window.location.origin);
  if (url.origin !== window.location.origin) throw new Error('Adresse de service non autorisée.');
  for (const key of Object.keys(params).sort()) {
    const value = params[key];
    if (value !== '' && value !== null && value !== undefined) url.searchParams.set(key, String(value));
  }
  return url.pathname + url.search;
}

async function checkedFetch(url) {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 22000);
  try {
    const result = await fetch(url, {signal: controller.signal, credentials: 'same-origin'});
    if (!result.ok) {
      let code;
      try { code = (await result.json()).error?.code; } catch { /* Non-JSON response. */ }
      throw new Error(messages[code] || `Service indisponible (HTTP ${result.status}).`);
    }
    return result;
  } catch (error) {
    if (error.name === 'AbortError') throw new Error('Le service met trop de temps à répondre.');
    if (error instanceof TypeError) throw new Error('Impossible de joindre le serveur.');
    throw error;
  } finally {
    clearTimeout(timeout);
  }
}

// Cache successful responses briefly; identical concurrent requests share one promise.
export function getJSON(path, params = {}, {ttl = 15000} = {}) {
  const url = requestURL(path, params);
  const saved = cache.get(url);
  if (saved && saved.until > Date.now()) return Promise.resolve(saved.value);
  if (pending.has(url)) return pending.get(url);
  const run = checkedFetch(url).then(async result => {
    const value = await result.json();
    cache.set(url, {value, until: Date.now() + ttl});
    // Keep client memory bounded during a long filtering session.
    if (cache.size > 160) cache.delete(cache.keys().next().value);
    return value;
  }).finally(() => pending.delete(url));
  pending.set(url, run);
  return run;
}

export function clearCache() { cache.clear(); }

export async function downloadCSV(filters) {
  const response = await checkedFetch(requestURL('/api/properties/export.csv', filters));
  const blob = await response.blob();
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement('a');
  anchor.href = url;
  anchor.download = 'immobilier_dz_filtre.csv';
  document.body.append(anchor);
  anchor.click();
  anchor.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1500);
}

export async function postJSON(path, body) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 22000);
  try {
    const response = await fetch(requestURL(path), {method:'POST', credentials:'same-origin',
      headers:{'Content-Type':'application/json'}, body:JSON.stringify(body), signal:controller.signal});
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.error?.message || 'Estimation indisponible.');
    return payload;
  } catch (error) {
    if (error.name === 'AbortError') throw new Error('Le service met trop de temps à répondre.');
    if (error instanceof TypeError) throw new Error('Impossible de joindre le serveur.');
    throw error;
  } finally { clearTimeout(timer); }
}
