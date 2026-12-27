"""Les 48 wilayas (codes 1 à 48) et leur reconnaissance dans les adresses des annonces."""
import re, unicodedata

NOMS = dict(enumerate("""Adrar|Chlef|Laghouat|Oum El Bouaghi|Batna|Béjaïa|Biskra|Béchar|Blida|Bouira|
Tamanrasset|Tébessa|Tlemcen|Tiaret|Tizi Ouzou|Alger|Djelfa|Jijel|Sétif|Saïda|Skikda|Sidi Bel Abbès|Annaba|
Guelma|Constantine|Médéa|Mostaganem|M'Sila|Mascara|Ouargla|Oran|El Bayadh|Illizi|Bordj Bou Arréridj|
Boumerdès|El Tarf|Tindouf|Tissemsilt|El Oued|Khenchela|Souk Ahras|Tipaza|Mila|Aïn Defla|Naâma|
Aïn Témouchent|Ghardaïa|Relizane""".replace("\n", "").split("|"), start=1))


def compact(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", t)


CODES = {compact(n): c for c, n in NOMS.items()}
