#!/usr/bin/env python3
"""Contours des cartes de l'explorateur (site/explorateur/fonds.json). Vaut pour tous les pays.

    python3 scripts/fonds.py          # télécharge les sources, puis écrit fonds.json

D'après data/places.json : les frontières de tous les pays ; les départements (ou leur équivalent) des pays d'Europe
qui ont des ancêtres ; en France, toutes les communes des départements concernés.
Pays et départements viennent d'une même géométrie, simplifiée arc par arc : les tracés coïncident exactement.
À relancer quand un ancêtre apparaît dans un nouveau pays ou département.

Sources : Eurostat GISCO (© EuroGeographics, usage non commercial, mention sur la carte), france-geojson
(IGN Admin Express, licence ouverte), Natural Earth (domaine public) pour les régions hors d'Europe.
"""
import json, pathlib, subprocess, sys, tempfile, unicodedata, urllib.error, urllib.request
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
SORTIE = ROOT / "site/explorateur/fonds.json"
CACHE = pathlib.Path(tempfile.gettempdir()) / "genealogie-fonds"
GISCO = "https://gisco-services.ec.europa.eu/distribution/v2/"
NE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
FR = "https://raw.githubusercontent.com/gregoiredavid/france-geojson/master/"
FIN, GROS = 0.0012, 0.012                                  # tolérance de simplification, en degrés
ALIAS = {"russie": "RU", "angleterre": "UK", "ecosse": "UK", "pays-de-galles": "UK", "grece": "EL",
         "etats-unis": "US", "usa": "US", "republique-tcheque": "CZ", "tchequie": "CZ", "bielorussie": "BY",
         "moldavie": "MD", "syrie": "SY", "iran": "IR", "vietnam": "VN", "coree-du-sud": "KR"}


def lire(url):
    """Télécharge une fois : les fichiers restent dans le dossier temporaire."""
    f = CACHE / url.rsplit("/", 1)[1]
    if not f.exists():
        CACHE.mkdir(exist_ok=True)
        print("Téléchargement :", f.name)
        part = f.with_suffix(".part")
        try:
            with urllib.request.urlopen(url, timeout=300) as r:
                part.write_bytes(r.read())
        except urllib.error.URLError:    # sur Mac, le Python de python.org n'a pas toujours les certificats : curl, si
            subprocess.run(["curl", "-fsSL", "-o", str(part), url], check=True)
        f.with_suffix(".part").replace(f)
    return json.loads(f.read_bytes())


plat = lambda s: "-".join("".join(c if c.isalnum() else " " for c in unicodedata.normalize("NFD", s.lower())
                                  if not unicodedata.combining(c)).split())


def simplifie(r, t):
    """Douglas-Peucker."""
    if len(r) < 5:
        return r
    garde, pile = {0, len(r) - 1}, [(0, len(r) - 1)]
    if r[0] == r[-1]:
        m = max(range(len(r)), key=lambda i: (r[i][0] - r[0][0]) ** 2 + (r[i][1] - r[0][1]) ** 2)
        garde.add(m)
        pile = [(0, m), (m, len(r) - 1)]
    while pile:
        i, j = pile.pop()
        (x0, y0), (x1, y1) = r[i][:2], r[j][:2]
        dx, dy = x1 - x0, y1 - y0
        long, loin, k = (dx * dx + dy * dy) ** .5 or 1e-9, 0, 0
        for q in range(i + 1, j):
            d = abs(dy * (r[q][0] - x0) - dx * (r[q][1] - y0)) / long
            if d > loin:
                loin, k = d, q
        if loin > t:
            garde.add(k)
            pile += [(i, k), (k, j)]
    return [r[i] for i in sorted(garde)]


def ecarts(r):
    """[x, y, dx, dy, …] en dix-millièmes de degré : trois fois plus léger que des décimales."""
    o, px, py = [], 0, 0
    for x, y in (p[:2] for p in r):
        x, y = round(x * 1e4), round(max(-85, min(85, y)) * 1e4)
        if o and x == px and y == py:
            continue
        o += [x - px, y - py]
        px, py = x, y
    return o


def polygones(geometrie):
    if geometrie["type"] == "GeometryCollection":
        return [r for g in geometrie["geometries"] for r in polygones(g)]
    if geometrie["type"] not in ("Polygon", "MultiPolygon"):
        return []
    polys = [geometrie["coordinates"]] if geometrie["type"] == "Polygon" else geometrie["coordinates"]
    return [r for p in polys for r in p]


def anneaux(geometrie, t):
    return [ecarts(s) for r in polygones(geometrie) for s in [simplifie(r, t)] if len(s) >= 4]


def partages(contours, proche):
    """Simplifie arc par arc : une frontière commune est simplifiée une seule fois."""
    voisins = defaultdict(set)
    for r in contours:
        for a, b in zip(r, r[1:] + r[:1]):
            voisins[a].add(b)
            voisins[b].add(a)
    noeuds = {p for p, v in voisins.items() if len(v) != 2}    # là où des frontières se rejoignent
    faits = {}

    def arc(a):
        sens = a[0] < a[-1] or (a[0] == a[-1] and a[1] <= a[-2])
        k = tuple(a if sens else a[::-1])
        if k not in faits:
            faits[k] = simplifie(list(k), .0015 if proche(k) else GROS)
        return faits[k] if sens else faits[k][::-1]

    for r in contours:
        ix = [i for i, p in enumerate(r) if p in noeuds]
        i = ix[0] if ix else r.index(min(r))
        r = r[i:] + r[:i + 1]
        out, debut = [r[0]], 0
        for j in range(1, len(r)):
            if r[j] in noeuds or j == len(r) - 1:
                out += arc(r[debut:j + 1])[1:]
                debut = j
        e = ecarts(out)
        yield e if len(e) >= 8 else None


def main():
    lieux = list(json.loads((ROOT / "data/places.json").read_text("utf-8")).values())
    monde = [f for f in lire(GISCO + "countries/geojson/CNTR_RG_03M_2024_4326.geojson")["features"]
             if f["properties"]["CNTR_ID"] != "AQ"]
    codes = dict(ALIAS)
    for f in monde:
        x = f["properties"]
        for k in ("NAME_FREN", "NAME_ENGL", "CNTR_NAME", "NAME_GERM"):
            if x.get(k):
                codes.setdefault(plat(x[k]), x["CNTR_ID"])
    presents = {(p.get("pays", "France"), p["region"]) for p in lieux}
    inconnus = sorted({p for p, _ in presents if plat(p) not in codes})
    if inconnus:
        sys.exit("Pays inconnu dans places.json (écrire son nom en anglais ou en français) : " + ", ".join(inconnus))
    voulus = {codes[plat(p)] for p, _ in presents}

    def proche(r):                                          # plus fin là où vivaient les ancêtres
        return any(abs(x - p["lon"]) < 3 and abs(y - p["lat"]) < 2 for x, y in (r[0], r[len(r) // 2], r[-1]) for p in lieux)

    def contours(features):
        out = []
        for f in features:
            for r in polygones(f["geometry"]):
                r = [(round(x, 4), round(y, 4)) for x, y in r[:-1]]
                r = [p for i, p in enumerate(r) if p != r[i - 1]]
                seuil = .02 if r and proche(r) else .12     # les îlots qu'on ne verrait pas sont laissés
                if len(r) >= 3 and max(max(p[k] for p in r) - min(p[k] for p in r) for k in (0, 1)) > seuil:
                    out.append(r)
        return out

    nuts = lire(GISCO + "nuts/geojson/NUTS_RG_03M_2024_4326.geojson")["features"] if voulus else []
    nuts = [f for f in nuts if f["properties"]["LEVL_CODE"] == 3 and f["properties"]["CNTR_CODE"] in voulus
            and not f["properties"]["NUTS_ID"].startswith("FRY")]
    pays, dep = contours(monde), contours(nuts)
    tous = list(partages(dep + pays, proche))               # ensemble, pour que les tracés coïncident
    departements = [r for r in tous[:len(dep)] if r]
    frontieres = [r for r in tous[len(dep):] if r]
    ailleurs = voulus - {f["properties"]["CNTR_CODE"] for f in nuts}
    if ailleurs:                                            # hors de la couverture européenne : régions de Natural Earth
        iso = {f["properties"]["CNTR_ID"]: f["properties"]["ISO3_CODE"] for f in monde}
        for f in lire(NE + "ne_10m_admin_1_states_provinces.geojson")["features"]:
            if f["properties"]["adm0_a3"] in {iso.get(c) for c in ailleurs}:
                departements += anneaux(f["geometry"], FIN * 3)
    com = []                                                # un paquet par territoire, pour ne dessiner que le visible
    regions = {plat(r) for p, r in presents if codes[plat(p)] == "FR"}
    if regions:
        noms = {plat(f["properties"]["nom"]): f["properties"]["code"]
                for f in lire(FR + "departements-version-simplifiee.geojson")["features"]}
        if regions - set(noms):
            sys.exit("En France, « region » est le nom du département. Inconnu : " + ", ".join(sorted(regions - set(noms))))
        for nom in sorted(regions):
            com.append([r for f in lire(f"{FR}departements/{noms[nom]}-{nom}/communes-{noms[nom]}-{nom}.geojson")["features"]
                        for r in anneaux(f["geometry"], FIN)])
    SORTIE.write_text(json.dumps(dict(u=1, dep=departements, com=com, pays=frontieres, terre=[]), separators=(",", ":")) + "\n", "utf-8")
    print(f"Fonds : {len(voulus)} pays avec des ancêtres, {len(com)} départements détaillés, {SORTIE.stat().st_size // 1000} ko")


if __name__ == "__main__":
    main()
