"""annonces_brutes.csv -> annonces_propres.csv, avec le décompte des rejets."""
import csv
from collections import Counter
from wilayas import NOMS

# par type : (surface min, surface max, prix/m² min, prix/m² max), à ajuster après examen
BORNES = {"Appartement": (20, 500, 30_000, 1_500_000), "Studio": (15, 80, 30_000, 1_500_000),
          "Duplex": (40, 800, 30_000, 1_500_000), "Villa": (50, 3000, 20_000, 2_000_000),
          "Terrain": (50, 20_000, 1_000, 2_000_000)}
CHAMPS = ["id", "type", "url", "wilaya", "nom_wilaya", "commune", "surface", "pieces",
          "promotion", "prix_total", "prix_m2"]


def nettoyer(lignes, rejets=None):
    rejets = Counter() if rejets is None else rejets
    propres, vus = [], set()
    for r in lignes:
        manque = next((c for c in ("prix", "surface", "wilaya", "commune") if not r.get(c)), None)
        if manque:
            rejets[f"{manque} absent(e)"] += 1
            continue
        type_bien = r.get("type") or "Appartement"
        smin, smax, pmin, pmax = BORNES[type_bien]
        prix, surface, wilaya = float(r["prix"]), int(r["surface"]), int(r["wilaya"])
        if not smin <= surface <= smax:
            rejets["surface hors bornes"] += 1
            continue
        prix_m2 = prix if r["prix_au_m2"] == "1" else prix / surface
        if not pmin <= prix_m2 <= pmax:
            rejets["prix au m² trop bas" if prix_m2 < pmin else "prix au m² trop haut"] += 1
            continue
        cle = (type_bien, r["commune"].lower(), surface, r["pieces"], round(prix_m2))
        if cle in vus:
            rejets["doublon"] += 1
            continue
        vus.add(cle)
        propres.append({**{c: r.get(c) for c in CHAMPS}, "type": type_bien, "nom_wilaya": NOMS[wilaya],
                        "prix_total": round(prix_m2 * surface), "prix_m2": round(prix_m2)})
    return propres


if __name__ == "__main__":
    with open("annonces_brutes.csv", encoding="utf-8-sig") as f:
        brutes = list(csv.DictReader(f))
    rejets = Counter()
    propres = nettoyer(brutes, rejets)
    with open("annonces_propres.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CHAMPS)
        w.writeheader()
        w.writerows(propres)
    print(f"{len(brutes)} brutes -> {len(propres)} propres")
    print("Rejets :", dict(rejets))
    print("Par type :", dict(Counter(p["type"] for p in propres)))
    print("Par wilaya :", dict(Counter(p["nom_wilaya"] for p in propres).most_common()))
