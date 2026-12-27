const titles = {
  'vue-ensemble': ['Analyse du marché', 'Vue d’ensemble', 'Analysez les annonces immobilières en Algérie, par localisation et caractéristiques.'],
  geographie: ['Analyse du marché', 'Analyse géographique', 'Comparez les observations et les prix médians par territoire.'],
  superficies: ['Analyse du marché', 'Analyse des superficies', 'Explorez la relation entre la taille des biens et les montants affichés.'],
  caracteristiques: ['Analyse du marché', 'Caractéristiques des biens', 'Comparez les types, les pièces et les caractéristiques disponibles.'],
  hypotheses: ['Analyse statistique', 'Hypothèses et résultats', 'Trois questions étudiées sur les ventes confirmées.'],
  explorateur: ['Données', 'Explorateur de données', 'Recherchez, triez et exportez les observations immobilières filtrées.'],
  estimation: ['Prédiction', 'Estimation du prix immobilier', 'Estimez un prix demandé ou un montant exploratoire du CSV et consultez les performances sur les données de test.'],
  sources: ['Données', 'Sources et méthodologie', 'Comprenez la provenance, les traitements et les limites du projet.']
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
    if (!Object.hasOwn(titles, name)) name = 'vue-ensemble';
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
    const [kicker, title, description] = titles[name];
    document.getElementById('page-kicker').textContent = kicker;
    document.getElementById('page-title').textContent = title;
    document.getElementById('page-description').textContent = description;
    document.getElementById('mode-control').hidden = ['hypotheses','sources','explorateur','estimation'].includes(name);
    document.getElementById('global-filters').hidden = ['estimation','sources','hypotheses'].includes(name);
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
