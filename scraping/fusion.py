"""Ajoute le jeu Kaggle à vos annonces.
Entrées : algeria_realEstate_dataset.csv et annonces_propres.csv (si présent). Sortie : annonces_final.csv
"""
import csv, os
from collections import Counter
from nettoyage import nettoyer, CHAMPS, BORNES


def lire_kaggle(chemin):
    lignes = []
    with open(chemin, encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f)):
            type_bien = r["asset_type"].strip().title()
            if type_bien not in BORNES:  # locaux, hangars, usines... hors périmètre
                continue
            lignes.append({"id": f"kaggle-{i}", "type": type_bien, "url": "", "wilaya": "16",  # communes d'Alger
                           "commune": r["location"].strip().title(), "surface": str(round(float(r["area"]))),
                           "pieces": "", "promotion": "", "prix": r["price"], "prix_au_m2": "0",
                           "proximite": r["proximity_to_public_facilities"]})
    return lignes


if __name__ == "__main__":
    brutes = lire_kaggle("algeria_realEstate_dataset.csv")
    rejets = Counter()
    proximite = {r["id"]: r["proximite"] for r in brutes}
    finales = [{**p, "source": "kaggle", "proximite": proximite[p["id"]]} for p in nettoyer(brutes, rejets)]
    print(f"Kaggle : {len(brutes)} retenues par type -> {len(finales)} propres ; rejets {dict(rejets)}")

    if os.path.exists("annonces_propres.csv"):
        with open("annonces_propres.csv", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                source = "darrna" if r["id"].startswith("darrna") else "lkeria"
                finales.append({**r, "source": source, "proximite": ""})

    with open("annonces_final.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CHAMPS + ["source", "proximite"])
        w.writeheader()
        w.writerows(finales)
    print("Total :", len(finales), dict(Counter(x["source"] for x in finales)))
    print("Par type :", dict(Counter(x["type"] for x in finales)))
