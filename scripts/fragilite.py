#!/usr/bin/env python3
"""Classe les filiations « vérifié » de la plus fragile à la plus solide, pour savoir quoi repasser d'abord.

    python3 scripts/fragilite.py [SORTIE.csv]

Le risque est une priorité de relecture, pas une probabilité d'erreur. Il vient des données et des transcriptions de
documents/SOURCES.md, sans relire d'image : un homonyme que nos données ne connaissent pas lui échappe.
Le résultat d'un vrai contrôle se note dans `reviews`, sur la relation (voir MODELE.md, « Les vérifications »).
"""
import csv, json, re, sys, unicodedata
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from functools import lru_cache
from math import asin, cos, radians, sin, sqrt
from pathlib import Path

from chronologie import controler as chronologie, lire_date

ROOT = Path(__file__).resolve().parent.parent
lire = lambda f: json.loads((ROOT / "data" / f).read_text("utf-8"))
P = {p["id"]: p for p in lire("persons.json")}
S = {s["id"]: s for s in lire("sources.json")}
R = lire("relationships.json")
LIEUX = lire("places.json")
LIENS = [r for r in R if r["type"] == "ParentChild"]
PROUVES = [r for r in LIENS if r["status"] == "proven"]
nom = lambda i: f'{P[i].get("given") or "?"} {P[i].get("surname") or "?"}'
GROS, MOYEN, PETIT = 4, 2, 1

parents, enfants, conjoints = defaultdict(list), defaultdict(list), defaultdict(set)
for r in PROUVES:
    parents[r["person2"]].append(r["person1"])
    enfants[r["person1"]].append(r["person2"])
MARIAGE = {}
for r in R:
    if r["type"] == "Couple":
        conjoints[r["person1"]].add(r["person2"])
        conjoints[r["person2"]].add(r["person1"])
        MARIAGE[frozenset((r["person1"], r["person2"]))] = next((d for f in r.get("facts", []) if (d := lire_date(f.get("date")))), None)


# ---------- Noms : une forme phonétique, car l'orthographe change d'un acte à l'autre

@lru_cache(None)
def mots(t):
    t = re.sub(r"\bK[/.]\s?", "Ker", t or "")
    t = unicodedata.normalize("NFD", t.lower().replace("œ", "oe"))
    t = "".join(c for c in t if not unicodedata.combining(c))
    return tuple(re.findall(r"[a-z]+", t.replace("'", "").replace("’", "").replace("-", " ")))


# Un même prénom, plusieurs écritures dans les actes
PRENOMS = {v: k for k, l in {"yves": "yvon ivon yvo ivo yve", "jean": "jan jehan joannes johann joan johannes", "jeanne": "janne jehanne janet joanna",
           "marguerite": "margueritte margarita marg", "francoise": "fse fsse", "francois": "franc franciscus", "guillaume": "guille guilhaume guillelmus",
           "isabelle": "elisabeth izabel isabeau ysabel elizabeth", "anne": "anna", "marie": "maria mie", "pierre": "petrus pierrre", "christian": "christianus",
           "antoine": "antonius anthoine", "alain": "allain", "etienne": "estienne", "yvonne": "ivonne", "rodolphe": "rodulphus rudolphus rodolf",
           "madeleine": "magdeleine magdelaine", "remi": "remy"}.items() for v in l.split()}


@lru_cache(None)
def son(m):
    m = PRENOMS.get(m, m)
    for a, b in (("ph", "f"), ("y", "i"), ("qu", "k"), ("ck", "k"), ("c", "k"), ("q", "k"), ("z", "s"), ("x", "s"), ("w", "v"), ("h", ""),
                 ("ei", "e"), ("ai", "e"), ("eau", "o"), ("au", "o"), ("j", "i"), ("ae", "e")):
        m = m.replace(a, b)
    m = re.sub(r"(.)\1+", r"\1", m)
    return re.sub(r"(?<=..)(es|e|s|t)$", "", m)


@lru_cache(None)
def pareil(a, b):
    a, b = son(a), son(b)
    return a == b or (min(len(a), len(b)) >= 3 and SequenceMatcher(None, a, b).ratio() >= .72)


VIDES = {"le", "la", "de", "du", "des", "l", "d", "an", "ar", "et", "dit", "dite", "ou", "nom", "relire", "a"}


def forme(i, champ):
    return [m for m in mots(re.sub(r"\(.*?\)|\[.*?\]", "", P[i].get(champ) or "")) if m not in VIDES]


@lru_cache(None)
def nomme(i, texte):
    """(prénom trouvé, nom trouvé) dans un texte ; un nom inconnu compte comme absent."""
    t = set(mots(texte))
    ok = lambda ch: any(pareil(m, x) for m in forme(i, ch) for x in t)
    return ok("given"), ok("surname")


def meme_nom(i, j):
    if P[i]["gender"] != P[j]["gender"]:
        return False
    f = lambda x: (forme(x, "given")[:1], forme(x, "surname"))
    (a, b), (c, d) = f(i), f(j)
    return bool(a and b and c and d) and son(a[0]) == son(c[0]) and SequenceMatcher(None, son("".join(b)), son("".join(d))).ratio() >= .85


# ---------- Sources : transcription, nature, année, commune

TEXTES = defaultdict(list)
for bloc in re.split(r"\n(?=## |- (?!Contenu|Remarques|Cote|Lien|Fichiers|Source))", (ROOT / "documents/SOURCES.md").read_text("utf-8")):
    for u in set(re.findall(r"https?://[^\s<>]+", bloc)):
        TEXTES[u.rstrip(".,;)")].append(bloc)


@lru_cache(None)
def texte(s):
    """La transcription de l'acte ; s'il y en a plusieurs à la même vue, celles de la même date."""
    l = TEXTES.get(S[s]["about"], [])
    d = re.search(r"\d{1,2}(?:er)? [a-zéû]+ \d{4}", S[s]["title"])
    return "\n".join([b for b in l if d and d[0] in b] or l)


def nature(s):
    m = re.search(r"(?i)mariage|naissance|bapt[êe]me|décès|sépulture|enfant sans vie|recensement|contrat|confirmation", S[s]["title"])
    return {"baptême": "naissance", "sépulture": "décès"}.get(m[0].lower(), m[0].lower()) if m else "autre"


@lru_cache(None)
def commune(t):
    l = [c for c in LIEUX if re.search(rf"(?<![\w-]){re.escape(c)}(?![\w-])", t or "")]
    return max(l, key=len) if l else None


def position(c):
    x = LIEUX.get(c) or {}
    return (x["lat"], x["lon"]) if "lat" in x else None


@lru_cache(None)
def km(a, b):
    p, q = position(a), position(b)
    if not p or not q:
        return None
    (x, y), (u, v) = ([radians(z) for z in k] for k in (p, q))
    return 12742 * asin(sqrt(sin((u - x) / 2) ** 2 + cos(x) * cos(u) * sin((v - y) / 2) ** 2))


COMMUNES = {i: [c for c in {commune(f.get("place")) for f in p.get("facts", [])} |
                {commune(S[s]["title"]) for s in p.get("sources", []) if S[s]["read"]} if c] for i, p in P.items()}


@lru_cache(None)
def annee(i, sens=0):
    """Année de naissance, à défaut estimée par le mariage, puis les enfants, puis les parents."""
    d = next((d for f in P[i].get("facts", []) if f["type"] == "Birth" and (d := lire_date(f.get("date")))), None)
    if d:
        return d[1]
    m = [MARIAGE[frozenset((i, c))][1] for c in conjoints[i] if MARIAGE.get(frozenset((i, c)))]
    if m:
        return min(m) - 25
    if sens >= 0 and (l := [a for e in enfants[i] if (a := annee(e, 1))]):
        return min(l) - 30
    if sens <= 0 and (l := [a for e in parents[i] if (a := annee(e, -1))]):
        return max(l) + 30


def proches(i, j):
    d = [x for a in COMMUNES[i] for b in COMMUNES[j] if (x := km(a, b)) is not None]
    return bool(d) and min(d) <= 15


PAR_SON = defaultdict(list)
for i in P:
    if forme(i, "given") and forme(i, "surname"):
        PAR_SON[son(forme(i, "given")[0])].append(i)


@lru_cache(None)
def homonymes(i):
    if not forme(i, "given"):
        return ()
    a = annee(i)
    return tuple(j for j in PAR_SON[son(forme(i, "given")[0])] if j != i and meme_nom(i, j) and proches(i, j)
                 and a and (b := annee(j)) and abs(a - b) <= 35)


# ---------- Ascendance : quels liens portent la lignée de départ, et combien d'ancêtres en dépendent

SOSA, file = {"I1": 1}, ["I1"]
POIDS = {}
while file:
    i = file.pop(0)
    for p in parents[i]:
        if p not in SOSA:
            SOSA[p] = 2 * SOSA[i] + (P[p]["gender"] == "Female")
            file.append(p)


def ancetres(i, vus=None):
    vus = set() if vus is None else vus
    for p in parents[i]:
        if p not in vus:
            vus.add(p)
            ancetres(p, vus)
    return vus


DOUTE = re.compile(r"(?i)identité (?:probable|non prouvée|possible)|non prouvé|compatible seulement|à trancher|pas certain|hypothèse|deux candidats|rien ne tranche|sous réserve")
A_RELIRE = re.compile(r"(?i)nom à (?:relire|confirmer)|prénom à confirmer|se lit mal|peu lisible|illisible")
_, SURPRENANT = chronologie(P, R, nom)


def juger(r):
    """Une filiation → (points, raisons)."""
    a, b = r["person1"], r["person2"]
    out = []
    plus = lambda n, t: out.append((n, t))
    lues = [s for s in r["sources"] if S[s]["read"]]
    textes = {s: t for s in lues if (t := texte(s))}
    # 1. L'acte dit-il bien ce lien ?
    if not lues:
        return 0, ["filiation d'un vivant, sans acte"]
    if not textes:
        plus(MOYEN, "acte sans transcription : texte impossible à contrôler")
    else:
        vus = {s: (nomme(a, t), nomme(b, t)) for s, t in textes.items()}
        bons = [s for s, ((g, n), (h, m)) in vus.items() if g and h and (n or m)]
        if not bons:
            plus(GROS, "parent ou enfant introuvable dans la transcription")
        elif not any(vus[s][0][1] for s in bons):
            plus(MOYEN, "nom de famille du parent inconnu ou absent de la transcription")
    if not forme(a, "surname") or not forme(a, "given") or "?" in nom(a):
        plus(MOYEN, "parent au nom incomplet")
    # 2. Un ou plusieurs actes
    if len({S[s]["about"] or s for s in lues}) == 1:
        plus(PETIT, "un seul acte")
    # 3. L'enfant de l'acte est-il bien notre ancêtre ?
    couple = [c for c in conjoints[b] if set(enfants[b]) & set(enfants[c])] or list(conjoints[b])
    descend = bool(enfants[b])
    if descend:
        ancre = any(all(nomme(c, t)) for t in textes.values() for c in couple)
        if textes and not ancre:
            if all(nature(s) == "naissance" for s in textes):
                recoupe = re.search(r"(?i)recoup", (r.get("note") or "") + "".join(textes.values()))
                plus(MOYEN if recoupe else GROS, "naissance seule, " + ("recoupée par un indice" if recoupe else "conjoint non nommé et aucun recoupement noté"))
            else:
                plus(GROS if couple else MOYEN, "l'acte ne nomme pas le conjoint connu : identité de l'enfant à établir")
        if not couple or not any(forme(c, "surname") for c in couple):
            plus(MOYEN, "conjoint de l'enfant inconnu : une seule moitié du couple pour le reconnaître")
    # 4. Homonymes déjà présents dans nos données
    h = homonymes(b)
    if h:
        double = [j for j in h if any(meme_nom(c, d) for c in conjoints[b] for d in conjoints[j])]
        if double:
            plus(GROS, "couple homonyme : " + ", ".join(f"{nom(j)} ({j})" for j in double[:3]))
        elif descend:
            plus(PETIT, "homonyme de l'enfant : " + ", ".join(f"{nom(j)} ({j})" for j in h[:3]))
    autre = [p for p in parents[b] if p != a]
    if autre:
        d = [j for j in homonymes(a) if any(meme_nom(autre[0], c) for c in conjoints[j])]
        if d:
            plus(GROS, "parents homonymes d'un autre couple : " + ", ".join(f"{nom(j)} ({j})" for j in d[:3]))
    else:
        plus(PETIT, "un seul parent prouvé")
    # 5. Lieux : l'acte du lien et les actes des enfants
    if descend and lues:
        ici = {c for s in lues if (c := commune(S[s]["title"]))}
        la = {c for x in PROUVES if x["person1"] == b for s in x["sources"] if S[s]["read"] and (c := commune(S[s]["title"]))} | set(COMMUNES[b]) - ici
        d = [x for u in ici for v in la if (x := km(u, v)) is not None]
        if d and min(d) > 15 and (annee(b) or 0) < 1850:
            plus(MOYEN, f"acte loin de la vie connue de l'enfant : {min(d):.0f} km")
    # 6. Dates
    for x in SURPRENANT:
        if f"({b})" in x and (f"({a})" in x or "marié en" in x):
            plus(GROS if f"({a})" in x else MOYEN, "date surprenante : " + x)
    m = MARIAGE.get(frozenset((a, autre[0]))) if autre else None
    n = next((d for f in P[b].get("facts", []) if f["type"] == "Birth" and (d := lire_date(f.get("date")))), None)
    if m and n and n[1] < m[1] - 1:
        plus(MOYEN, f"né en {n[1]}, avant le mariage de ses parents en {m[1]}")
    # 7. Ce que nos propres notes disent déjà
    notes = " ".join([r.get("note") or "", P[b].get("note") or ""] + ["\n".join(re.findall(r"- Remarques :.*", t)) for t in textes.values()])
    if DOUTE.search(notes):
        plus(GROS, "doute déjà écrit dans nos notes : « " + DOUTE.search(notes)[0] + " »")
    elif A_RELIRE.search((r.get("note") or "") + (P[a].get("note") or "")):
        plus(PETIT, "nom à confirmer")
    return sum(x for x, _ in out), [t for _, t in out]


def tout():
    lignes = []
    for r in PROUVES:
        a, b = r["person1"], r["person2"]
        if P[b].get("living") or not any(S[s]["read"] for s in r["sources"]):
            continue
        pts, raisons = juger(r)
        direct = b in SOSA
        revue = (r.get("reviews") or [None])[-1]
        lignes.append({"risque": pts, "directe": "oui" if direct else "", "sosa_enfant": SOSA.get(b, ""), "parent": f"{nom(a)} ({a})", "enfant": f"{nom(b)} ({b})",
                       "ancetres_au_dessus": len(ancetres(a)) + 1 if direct else "", "raisons": " ; ".join(raisons),
                       "note_sur_10": revue["score"] if revue else "", "resultat": revue["result"] if revue else "", "repasse_le": revue["date"] if revue else "",
                       "actes": " | ".join(f'{S[s]["title"]} {S[s]["about"]}'.strip() for s in r["sources"] if S[s]["read"])})
    return sorted(lignes, key=lambda x: (-x["risque"], -(x["ancetres_au_dessus"] or 0)))


if __name__ == "__main__":
    L = tout()
    for titre, l in (("Lignée directe", [x for x in L if x["directe"]]), ("Collatéraux", [x for x in L if not x["directe"]])):
        niveaux = Counter("élevé (6 et plus)" if x["risque"] >= 6 else "moyen (3 à 5)" if x["risque"] >= 3 else "faible (0 à 2)" for x in l)
        print(f"{titre} : {len(l)} liens, " + ", ".join(f"{k} {niveaux[k]}" for k in ("élevé (6 et plus)", "moyen (3 à 5)", "faible (0 à 2)"))
              + f" ; repassés : {sum(x['note_sur_10'] != '' for x in l)}")
        print("   " + "\n   ".join(f"{n:5} {t}" for t, n in Counter(re.split(r" : |, \w|«| entre", t)[0] for x in l for t in x["raisons"].split(" ; ") if t).most_common(16)))
    if len(sys.argv) > 1 and L:
        with open(sys.argv[1], "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, L[0].keys())
            w.writeheader()
            w.writerows(L)
        print("Liste :", sys.argv[1])
