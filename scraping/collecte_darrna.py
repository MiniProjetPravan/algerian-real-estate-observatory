"""Collecte les ventes immobilières sur darrna.com (aucune donnée personnelle).
Usage : python collecte_darrna.py --pages 2 --debug   puis   python collecte_darrna.py --pages 25
Nécessite collecte_lkeria.py dans le même dossier.
"""
import argparse, csv, os, re, sys, time
from urllib.parse import urljoin, unquote
from urllib.robotparser import RobotFileParser
import requests
from bs4 import BeautifulSoup
from collecte_lkeria import CHAMPS, ENTETES, FICHIER
from wilayas import CODES, compact

BASE = "https://www.darrna.com"
CATEGORIE = BASE + "/annonces/Vente-Appartement-et-Studio-et-Villa-et-Duplex-et-Terrain"
PAGE = BASE + "/liste-des-annonces.html?&pager={}"
LIEN = re.compile(r"detail-annonce/Vente-(Appartement|Studio|Villa|Duplex|Terrain)-.+-\d+$", re.I)


def lire_prix(texte):
    motif = r"(\d+(?:[.,]\d+)?)\s*(Milliards?|Millions?)\s*(?:de\s+)?Centimes|(\d{1,3}(?:[ .,]\d{3})+|\d+)\s*DA\b"
    trouves = list(re.finditer(motif, texte, re.I))
    if not trouves:
        return None
    nombre, unite, dinars = trouves[-1].groups()
    if dinars:
        return int(re.sub(r"\D", "", dinars))
    facteur = 10_000_000 if unite.lower().startswith("milliard") else 10_000
    return round(float(nombre.replace(",", ".")) * facteur)


def lire_page(html):
    soupe = BeautifulSoup(html, "html.parser")
    liens = {}
    for a in soupe.find_all("a", href=LIEN):
        liens.setdefault(urljoin(BASE, a["href"]), a)

    for url, a in liens.items():
        carte = a
        while carte.parent and carte.parent.name not in ("body", "html", "[document]") and \
                {urljoin(BASE, x["href"]) for x in carte.parent.find_all("a", href=LIEN)} == {url}:
            carte = carte.parent
        texte = " ".join(carte.get_text(" ", strip=True).split())

        morceaux = unquote(url).rsplit("/", 1)[1].split("-")
        numero, commune, wilaya = morceaux[-1], None, None
        essais = ((i, k) for i in range(2, len(morceaux) - 1) for k in (3, 2, 1))
        for i, k in essais:
            nom = compact("".join(morceaux[i:i + k]))
            if i + k <= len(morceaux) - 1 and nom in CODES:
                wilaya, commune = CODES[nom], " ".join(morceaux[i + k:-1])
                break
        surfaces = re.findall(r"\b(\d{2,5})\s*m²", texte) or re.findall(r"\b(\d{2,5})\s*m2\b", texte)
        pieces = re.search(r"\bF(\d)\b", texte) or re.search(r"\b(\d)\s*pièces?", texte, re.I)
        yield texte, {
            "id": f"darrna-{numero}", "url": url, "titre": f"Vente {morceaux[1].title()} {commune}",
            "prix": lire_prix(texte), "prix_au_m2": 0,
            "surface": surfaces[-1] if surfaces else None,
            "pieces": pieces.group(1) if pieces else None,
            "commune": commune or None, "wilaya": wilaya,
            "promotion": int(bool(re.search(r"promoteur|promotion", texte, re.I))),
            "type": morceaux[1].title()}


def telecharger(session, url):
    """Trois essais espacés ; renvoie None si le serveur ne répond toujours pas."""
    for attente in (20, 60, 0):
        try:
            return session.get(url, timeout=30)
        except requests.RequestException:
            print(f"connexion coupée, attente de {attente} s")
            time.sleep(attente)
    return None


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--pages", type=int, default=2)
    a.add_argument("--debut", type=int, default=1)
    a.add_argument("--debug", action="store_true")
    args = a.parse_args()

    session = requests.Session()  # garde la catégorie choisie d'une page à l'autre
    session.headers.update(ENTETES)
    regles = RobotFileParser()
    r = session.get(BASE + "/robots.txt", timeout=30)
    regles.parse(r.text.splitlines() if r.ok else [])

    vus, nouveau = set(), not os.path.exists(FICHIER)
    if not nouveau:
        with open(FICHIER, encoding="utf-8-sig") as f:
            vus = {x["id"] for x in csv.DictReader(f)}

    with open(FICHIER, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CHAMPS)
        if nouveau:
            w.writeheader()
        if args.debut > 1:
            telecharger(session, CATEGORIE)  # choisit la catégorie avant de reprendre
        for n in range(args.debut, args.pages + 1):
            url = CATEGORIE if n == 1 else PAGE.format(n)
            if not regles.can_fetch(ENTETES["User-Agent"], url):
                sys.exit(f"robots.txt interdit {url} : arrêt.")
            r = telecharger(session, url)
            if r is None:
                print(f"arrêt à la page {n}. Plus tard : --debut {n}")
                break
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
            f.flush()
            print(f"page {n} : {len(resultats)} annonces de vente, {ajout} ajoutées ({autres} hors des wilayas, {deja} déjà vues)")
            time.sleep(6)


if __name__ == "__main__":
    main()
