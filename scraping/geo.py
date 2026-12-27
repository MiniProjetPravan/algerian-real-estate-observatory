"""Pour chaque commune des annonces : coordonnées et distance au chef-lieu (API Nominatim, OpenStreetMap).
À lancer après fusion.py. Relançable : les communes déjà dans communes.csv sont sautées."""
import csv, math, os, time
import requests

ENTETES = {"User-Agent": "ProjetEtudiantImmobilier/1.0"}
CHAMPS = ["wilaya", "commune", "latitude", "longitude", "distance_centre_km", "ecoles", "arrets"]


def distance_km(a, b):
    lat1, lon1, lat2, lon2 = map(math.radians, (*a, *b))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


def localiser(lieu):
    time.sleep(1.5)  # Nominatim : 1 requête par seconde au maximum
    r = requests.get("https://nominatim.openstreetmap.org/search",
                     params={"q": f"{lieu}, Algeria", "format": "json", "limit": 1, "countrycodes": "dz"},
                     headers=ENTETES, timeout=30)
    r.raise_for_status()
    res = r.json()
    return (float(res[0]["lat"]), float(res[0]["lon"])) if res else None


def main():
    with open("annonces_final.csv", encoding="utf-8") as f:
        communes = sorted({(r["wilaya"], r["nom_wilaya"], r["commune"]) for r in csv.DictReader(f)})

    faites, nouveau = set(), not os.path.exists("communes.csv")
    if not nouveau:
        with open("communes.csv", encoding="utf-8") as f:
            faites = {(r["wilaya"], r["commune"]) for r in csv.DictReader(f)}

    centres = {}
    with open("communes.csv", "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CHAMPS)
        if nouveau:
            w.writeheader()
        for code, wilaya, commune in communes:
            if (code, commune) in faites:
                continue
            try:
                if wilaya not in centres:
                    centres[wilaya] = localiser(wilaya)
                point = localiser(f"{commune}, {wilaya}")
                if not point or not centres[wilaya]:
                    print("introuvable :", commune)
                    continue
                w.writerow({
                    "wilaya": code, "commune": commune, "latitude": point[0], "longitude": point[1],
                    "distance_centre_km": round(distance_km(point, centres[wilaya]), 2),
                    "ecoles": "", "arrets": ""})
                f.flush()
                print("ok :", commune)
            except Exception as err:
                print(f"{commune} : échec ({err}), relancer le script plus tard")


if __name__ == "__main__":
    main()