"""Population par wilaya (scraping Wikipédia) et indicateurs économiques (API Banque mondiale)."""
import csv
import requests
from bs4 import BeautifulSoup

ENTETES = {"User-Agent": "ProjetEtudiantImmobilier/1.0"}
WIKI = "https://en.wikipedia.org/wiki/List_of_Algerian_provinces_by_population"
BM = "https://api.worldbank.org/v2/country/DZA/indicator/{}"
CODES = range(1, 49)
INDICATEURS = {"FP.CPI.TOTL.ZG": "inflation_pct",
               "NY.GDP.PCAP.CD": "pib_par_habitant_usd",
               "SP.URB.TOTL.IN.ZS": "population_urbaine_pct"}


def lire_population(html):
    lignes = []
    for tr in BeautifulSoup(html, "html.parser").select("table.wikitable tr"):
        c = [x.get_text(" ", strip=True) for x in tr.find_all(["td", "th"])]
        if len(c) >= 5 and c[0].isdigit() and int(c[0]) in CODES:
            pop = c[4].split("[")[0].replace(",", "").strip()
            if pop.isdigit():
                lignes.append({"wilaya": int(c[0]), "nom": c[1], "population_2008": int(pop)})
    return lignes


def ecrire(fichier, lignes):
    if not lignes:
        print(f"{fichier} : aucune donnée, vérifier la source")
        return
    with open(fichier, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(lignes[0]))
        w.writeheader()
        w.writerows(lignes)
    print(f"{fichier} : {len(lignes)} lignes")


if __name__ == "__main__":
    r = requests.get(WIKI, headers=ENTETES, timeout=30)
    r.raise_for_status()
    ecrire("population.csv", lire_population(r.text))

    eco = []
    for code, nom in INDICATEURS.items():
        r = requests.get(BM.format(code), params={"format": "json", "per_page": 100, "date": "2010:2025"},
                         headers=ENTETES, timeout=30)
        r.raise_for_status()
        for x in r.json()[1]:
            if x["value"] is not None:
                eco.append({"indicateur": nom, "annee": int(x["date"]), "valeur": x["value"]})
    ecrire("economie.csv", eco)
