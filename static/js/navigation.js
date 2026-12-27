const titles = {
  'vue-ensemble': 'Vue d’ensemble',
  geographie: 'Analyse géographique',
  superficies: 'Superficie et prix',
  caracteristiques: 'Types et caractéristiques',
  hypotheses: 'Hypothèses et résultats',
  estimation: 'Estimation du prix immobilier'
};

export function initNavigation(onNavigate) {
  const menu = document.getElementById('menu-toggle');
  const backdrop = document.getElementById('sidebar-backdrop');
  let active;
  function closeMenu() { document.body.classList.remove('menu-open'); menu.setAttribute('aria-expanded', 'false'); backdrop.hidden = true; }
  menu.addEventListener('click', () => {
    const opened = document.body.classList.toggle('menu-open');
    menu.setAttribute('aria-expanded', String(opened)); backdrop.hidden = !opened;
  });
  backdrop.addEventListener('click', closeMenu);
  document.addEventListener('keydown', event => { if (event.key === 'Escape') closeMenu(); });
  function navigate(name, updateHash = true) {
    if (!Object.hasOwn(titles, name)) {
      name = 'vue-ensemble';
      history.replaceState(null, '', '#vue-ensemble');
    }
    closeMenu();
    if (updateHash && location.hash !== `#${name}`) history.pushState(null, '', `#${name}`);
    if (name === active) return;
    active = name;
    document.querySelectorAll('[data-view]').forEach(view => { view.hidden = view.dataset.view !== name; });
    document.querySelectorAll('[data-nav]').forEach(link => {
      if (link.dataset.nav === name || (link.dataset.nav === 'geographie' && ['superficies','caracteristiques'].includes(name))) link.setAttribute('aria-current', 'page');
      else link.removeAttribute('aria-current');
    });
    document.getElementById('market-tabs').hidden = !['geographie','superficies','caracteristiques'].includes(name);
    document.querySelectorAll('[data-market-tab]').forEach(link => {
      if (link.dataset.marketTab === name) link.setAttribute('aria-current','page');
      else link.removeAttribute('aria-current');
    });
    document.getElementById('page-title').textContent = titles[name];
    document.getElementById('mode-control').hidden = ['hypotheses','estimation'].includes(name);
    document.getElementById('global-filters').hidden = ['estimation','hypotheses'].includes(name);
    window.scrollTo(0, 0);
    onNavigate(name);
  }
  document.querySelectorAll('[data-nav], [data-market-tab], .brand').forEach(link => link.addEventListener('click', event => {
    event.preventDefault(); navigate(link.hash.slice(1));
  }));
  const fromHash = () => navigate(location.hash.slice(1) || 'vue-ensemble', false);
  window.addEventListener('popstate', fromHash);
  window.addEventListener('hashchange', fromHash);
  return {start: fromHash, navigate};
}
