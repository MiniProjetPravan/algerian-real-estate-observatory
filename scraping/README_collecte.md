# Collecte des données

Partie « acquisition des données » de l'observatoire des prix de l'immobilier en Algérie.

**Responsable :celina

## Sources

| Source | Technique | Données | Script | Fichier produit |
| --- | --- | --- | --- | --- |
| Lkeria, Darrna | Web scraping | Annonces de vente | `collecte_lkeria.py`, `collecte_darrna.py` | `annonces_brutes.csv` |
| Kaggle « algeria-real-estate-asset-sells » | Données ouvertes | Annonces (communes d'Alger) | `fusion.py` | `annonces_final.csv` |
| Wikipédia | Web scraping | Population par wilaya (2008) | `open_data.py` | `population.csv` |
| Banque mondiale | API | Inflation, PIB par habitant, population urbaine | `open_data.py` | `economie.csv` |
| OpenStreetMap (Nominatim) | API | Coordonnées des communes, distance au centre | `geo.py` | `communes.csv` |

## Nettoyage

- Conversion des prix (millions et milliards de centimes) en dinars.
- Calcul du prix au m².
- Suppression des annonces incomplètes, des doublons et des valeurs hors bornes.
- Types retenus : appartement, studio, villa, duplex et terrain.

## Résultat

7 106 annonces nettoyées dans `annonces_final.csv` :

| Source | Annonces |
| --- | --- |
| Kaggle | 6 720 |
| Lkeria | 242 |
| Darrna | 144 |

| Type | Annonces |
| --- | --- |
| Appartement | 2 579 |
| Villa | 2 316 |
| Terrain | 1 635 |
| Duplex | 377 |
| Studio | 199 |

## Exécution

Placer les scripts dans un même dossier, avec `algeria_realEstate_dataset.csv` (à télécharger depuis Kaggle).

```bash
python -m pip install -r requirements.txt
python open_data.py
python collecte_lkeria.py --pages 19
python collecte_darrna.py --pages 25
python nettoyage.py
python fusion.py
python geo.py
```

## Limites

- Environ 95 % des annonces viennent du jeu Kaggle, qui couvre Alger.
- La date et l'origine du jeu Kaggle restent à vérifier.
- Il s'agit de prix demandés, pas de prix de vente réels.
- La population date du recensement de 2008.
- Les distances sont calculées à vol d'oiseau.
- Les annonces en ligne changent : une nouvelle collecte peut donner d'autres chiffres.
- Des erreurs de saisie et des noms de communes écrits de plusieurs façons peuvent subsister.
