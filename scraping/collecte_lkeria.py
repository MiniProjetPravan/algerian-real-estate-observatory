"""Collecte les annonces de vente immobilière sur lkeria.com (aucune donnée personnelle).
Usage : python collecte_lkeria.py --pages 1 --debug   puis   python collecte_lkeria.py --pages 20
"""
import argparse, csv, os, re, sys, time, unicodedata
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser
import requests
from bs4 import BeautifulSoup
from wilayas import CODES, compact

BASE = "https://www.lkeria.com"
LISTE = BASE + "/annonces/immobilier/vente"
ENTETES = {"User-Agent": "ProjetEtudiantImmobilier/1.0"}
FICHIER = "annonces_brutes.csv"
CHAMPS = ["id", "url", "titre", "prix", "prix_au_m2", "surface", "pieces",
          "commune", "wilaya", "promotion", "type"]
WILAYAS = {"alger": 16, "oran": 31, "constantine": 25, "blida": 9, "boumerdes": 35, "annaba": 23}
LIEN = re.compile(r"Vente-(Appartement|Studio|Villa|Duplex|Terrain)-(.+)-(\d+)-(\d+)-\d+\.html", re.I)


def sans_accents(t):
    return unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()


def lire_page(html):
    soupe = BeautifulSoup(html, "html.parser")
    liens = {}
    for a in soupe.find_all("a", href=LIEN):
        liens.setdefault(urljoin(BASE, a["href"]), a)

    for url, a in liens.items():
        # on remonte jusqu'au plus grand bloc qui ne contient que cette annonce
        carte = a
        while carte.parent and {urljoin(BASE, x["href"]) for x in carte.parent.find_all("a", href=LIEN)} == {url}:
            if carte.parent.name in ("body", "html", "[document]"):
                break
            carte = carte.parent
        texte = " ".join(carte.get_text(" ", strip=True).split())

        type_bien, lieu, id1, id2 = LIEN.search(url).groups()
        type_bien = type_bien.title()
        commune, wilaya = None, None
        mots = lieu.split("-")
        for k in (3, 2, 1):  # la wilaya est à la fin de l'adresse
            if len(mots) > k and compact("".join(mots[-k:])) in CODES:
                commune, wilaya = " ".join(mots[:-k]), CODES[compact("".join(mots[-k:]))]
                break
        prix = re.search(r"(\d{1,3}(?:[ .,]\d{3})+|\d+)\s*DA\b(\s*/\s*[mM])?", texte)
        surface = re.search(r"\b(\d{2,5})\s*m(?:²|2\b)", texte)
        pieces = re.search(r"\bF(\d)\b", texte) or re.search(r"\b(\d)\s*(?:pièces?|chambres?)", texte, re.I)
        yield texte, {
            "id": f"{id1}-{id2}", "url": url,
            "titre": f"Vente {type_bien} {commune}",
            "prix": re.sub(r"\D", "", prix.group(1)) if prix else None,
            "prix_au_m2": 1 if prix and prix.group(2) else 0,
            "surface": surface.group(1) if surface else None,
            "pieces": pieces.group(1) if pieces else None,
            "commune": commune, "wilaya": wilaya,
            "promotion": int(bool(re.search(r"promoteur|promotion", texte, re.I))),
            "type": type_bien}


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--pages", type=int, default=1)
    a.add_argument("--debug", action="store_true")
    args = a.parse_args()

    regles = RobotFileParser()
    r = requests.get(BASE + "/robots.txt", headers=ENTETES, timeout=30)
    regles.parse(r.text.splitlines() if r.ok else [])
    if not regles.can_fetch(ENTETES["User-Agent"], LISTE):
        sys.exit("robots.txt interdit cette page : arrêt.")

    vus, nouveau = set(), not os.path.exists(FICHIER)
    if not nouveau:
        with open(FICHIER, encoding="utf-8-sig") as f:
            vus = {x["id"] for x in csv.DictReader(f)}

    with open(FICHIER, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CHAMPS)
        if nouveau:
            w.writeheader()
        for n in range(1, args.pages + 1):
            url = LISTE if n == 1 else f"{LISTE}-algerie-P{n}"
            if not regles.can_fetch(ENTETES["User-Agent"], url):
                print("page interdite par robots.txt :", url)
                break
            r = requests.get(url, headers=ENTETES, timeout=30)
            if not r.ok:
                print(f"page {n} : erreur {r.status_code}, arrêt")
                break
            resultats = list(lire_page(r.content))
            autres = sum(1 for _, d in resultats if not d["wilaya"])
            deja = sum(1 for _, d in resultats if d["wilaya"] and d["id"] in vus)
            ajout = 0
            for i, (texte, d) in enumerate(resultats):
                if args.debug and i < 3:
                    print("-----\n" + texte[:600] + "\n=>", d)
                if d["wilaya"] and d["id"] not in vus:
                    w.writerow(d)
                    vus.add(d["id"])
                    ajout += 1
            print(f"page {n} : {len(resultats)} annonces trouvées, {ajout} ajoutées ({autres} hors des wilayas, {deja} déjà vues)")
            if not resultats:
                break
            time.sleep(4)


if __name__ == "__main__":
    main()
