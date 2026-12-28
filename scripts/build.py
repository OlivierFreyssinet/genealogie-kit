#!/usr/bin/env python3
"""Contrôle les données, puis génère le GEDCOM et les données des pages.

Python 3 seul, sans dépendance : python3 scripts/build.py
Le modèle suit GEDCOM X (personnes, relations, sources) : voir MODELE.md.
"""
import json, re, sys
from datetime import date as jour
from collections import Counter, defaultdict
from pathlib import Path

from chronologie import controler as chronologie

ROOT = Path(__file__).resolve().parent.parent
MOI = "I1"                                                # la racine de l'arbre
STATUTS = {"proven": "vérifié", "unverified": "à vérifier", "challenged": "hypothèse", "disproven": "écarté"}
CONFIANCE = {"high": "fiable", "medium": "moyen", "low": "fragile"}   # du plus sûr au moins sûr, noms de GEDCOM X
TYPES = {"record", "index", "tree", "website"}
VERDICTS = {"confirmed": "confirmé", "doubtful": "douteux", "refuted": "réfuté"}
GRILLE = {"reading": 4, "identity": 4, "support": 2}              # note sur 10 d'une vérification, voir MODELE.md
AN = jour.today().year
NOMS_MOIS = "janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre"
DATE = re.compile(rf"((vers|avant|après) )?((1er |[2-9] |[12]\d |3[01] )?({NOMS_MOIS}) )?\d{{4}}")


def lire(f):
    return json.loads((ROOT / "data" / f).read_text("utf-8"))


P = {p["id"]: p for p in lire("persons.json")}
S = {s["id"]: s for s in lire("sources.json")}
# Images des actes (scripts/actes.py) ; jamais pour une personne vivante, fiches() les saute
ACTES = json.loads((ROOT / "data/actes.json").read_text("utf-8")) if (ROOT / "data/actes.json").exists() else {}
R = lire("relationships.json")
CONFIG = lire("config.json") if (ROOT / "data/config.json").exists() else {}
LIENS = [r for r in R if r["type"] == "ParentChild"]      # person1 = parent, person2 = enfant
COUPLES = {frozenset((r["person1"], r["person2"])): r for r in R if r["type"] == "Couple"}
nom = lambda i: f'{P[i].get("usage") or P[i].get("given") or "?"} {P[i].get("surname") or "?"}' if not P[i].get("living") else "?"
# Métier repris d'un arbre ou d'un index : ses sources sont citées, mais aucune n'a été lue
metier_a_verifier = lambda p: bool(p.get("occupation")) and not any(S[s]["read"] for s in p.get("occupationSources", []))
role = lambda i: "mère" if P[i]["gender"] == "Female" else "père"


# ---------- Contrôles

CHAMPS = {                                                # champ → obligatoire ? (MODELE.md)
    "personne": dict(id=1, given=1, surname=1, gender=1, usage=0, living=0, facts=0, occupation=0, occupationSources=0, note=0, sources=0, research=0),
    "ParentChild": dict(type=1, person1=1, person2=1, status=1, sources=1, confidence=0, note=0, reviews=0),
    "Couple": dict(type=1, person1=1, person2=1, facts=0, note=0),
    "source": dict(id=1, type=1, title=1, about=1, read=1),
    "fait": dict(type=1, status=1, sources=1, date=0, place=0),
    "recherche": dict(date=1, where=1, result=1),
    "lieu": dict(name=1, region=1, lat=1, lon=1, pays=0),
}


def jour_existe(d):
    m = re.fullmatch(rf".*?(\d+)(?:er)? ({NOMS_MOIS}) (\d{{4}})", d)
    try:
        return not m or bool(jour(int(m[3]), NOMS_MOIS.split("|").index(m[2]) + 1, int(m[1])))
    except ValueError:
        return False


def structure():
    """Chaque objet a les champs prévus, et eux seuls. À passer avant tout le reste."""
    err = []

    def voir(quoi, x, qui):
        c = CHAMPS[quoi]
        err.extend(f"{qui} : champ « {k} » manquant" for k in c if c[k] and k not in x)
        err.extend(f"{qui} : champ inconnu « {k} »" for k in x if k not in c)
        if x.get("status", "proven") not in STATUTS:
            err.append(f'{qui} : statut inconnu « {x["status"]} »')
        for f in x.get("facts", []):
            voir("fait", f, f"{qui}, {f.get('type')}")

    for f in ("persons.json", "sources.json"):
        err += [f"{f} : identifiant en double {i}" for i, k in Counter(x.get("id") for x in lire(f)).items() if k > 1]
    for p in P.values():
        voir("personne", p, p["id"])
        for x in p.get("research", []):
            voir("recherche", x, f'{p["id"]}, recherche')
            if not re.fullmatch(r"\d{4}-\d\d-\d\d", x.get("date", "")):
                err.append(f'{p["id"]}, recherche : date à écrire AAAA-MM-JJ')
    for s in S.values():
        voir("source", s, s["id"])
    for k, r in enumerate(R, 1):
        qui = f'relationships.json, ligne {k} ({r.get("person1")}, {r.get("person2")})'
        if r.get("type") in ("ParentChild", "Couple"):
            voir(r["type"], r, qui)
            if r.get("person1") == r.get("person2"):
                err.append(f"{qui} : deux fois la même personne")
        else:
            err.append(f'{qui} : type inconnu « {r.get("type")} »')
    for c, l in lire("places.json").items():
        voir("lieu", l, f"places.json, {c}")
    if err:
        sys.exit("Données refusées (format décrit dans MODELE.md) :\n- " + "\n- ".join(err))


def controler():
    structure()
    err = []
    if MOI not in P:
        sys.exit("Données refusées : la personne de départ doit avoir l'identifiant I1")
    for s in S.values():
        if s["type"] not in TYPES:
            err.append(f'{s["id"]} : type inconnu {s["type"]}')
        if s["type"] in ("tree", "index") and s["read"]:
            err.append(f'{s["id"]} : un arbre ou un index ne compte jamais comme un acte lu')

    def faits(qui, x, permis):
        t = [f.get("type") for f in x.get("facts", [])]
        if set(t) - permis or len(t) > len(set(t)):
            err.append(f"{qui} : fait inconnu ou en double ({', '.join(map(str, t))})")
        err.extend(f'{qui} : date mal écrite « {f["date"]} » (voir MODELE.md)' for f in x.get("facts", []) if "date" in f and not (DATE.fullmatch(f["date"]) and jour_existe(f["date"])))

    def preuve(qui, x):
        """La règle : rien n'est « proven » sans une source lue par nous."""
        for s in x["sources"]:
            if s not in S:
                err.append(f"{qui} : source inconnue {s}")
        if x["status"] == "proven" and not any(S[s]["read"] for s in x["sources"] if s in S):
            err.append(f"{qui} : « proven » sans source lue")

    def verifications(qui, r):
        """Une vérification par passage, la dernière compte : on n'efface pas les précédentes."""
        for v in r["reviews"]:
            if not all(v.get(k) for k in ("date", "sources", "comment")) or v.get("result") not in VERDICTS:
                err.append(f"{qui} : vérification incomplète (date, sources, result, comment)")
            elif not all(isinstance(v.get(k), int) and 0 <= v[k] <= m for k, m in GRILLE.items()) or v.get("score") != sum(v[k] for k in GRILLE):
                err.append(f"{qui} : note de vérification fausse ({' + '.join(f'{k} sur {m}' for k, m in GRILLE.items())} = score)")
            elif any(s not in S or not S[s]["read"] for s in v["sources"]):
                err.append(f"{qui} : vérification sans acte lu")
            elif v["result"] == "confirmed" and (v["reading"] < 3 or v["identity"] < 3):
                err.append(f"{qui} : « confirmed » demande au moins 3 en lecture et 3 en identité")
        if r["status"] == "proven" and r["reviews"][-1].get("result") in ("doubtful", "refuted"):
            err.append(f"{qui} : la dernière vérification ne confirme pas, le lien ne peut pas rester « proven »")

    vus, prouves = set(), Counter()
    for r in R:
        a, b = r["person1"], r["person2"]
        if a not in P or b not in P:
            err.append(f"relation vers une personne absente : {a}, {b}")
            continue
        qui = f"{nom(a)} et {nom(b)} ({a}, {b})"
        cle = (r["type"], a, b) if r["type"] == "ParentChild" else frozenset((a, b))
        if cle in vus:
            err.append(f"{qui} : relation en double")
        vus.add(cle)
        faits(qui, r, {"Marriage"})
        if "confidence" in r and r["confidence"] not in CONFIANCE:
            err.append(f'{qui} : confiance inconnue {r["confidence"]}')
        if "confidence" in r and not r.get("note"):
            err.append(f"{qui} : confiance sans critères")
        if r["type"] == "ParentChild":
            if not P[b].get("living"):                    # les filiations des vivants se savent sans acte
                preuve(qui, r)
            if r.get("reviews"):
                verifications(qui, r)
            if r["status"] == "proven":
                prouves[b, role(a)] += 1
        for f in r.get("facts", []):
            preuve(qui, f)
    err += [f"{nom(i)} ({i}) : deux {x}s vérifiés" for (i, x), k in prouves.items() if k > 1]
    for i, p in P.items():
        if p["gender"] not in ("Male", "Female"):
            err.append(f"{i} : gender doit être Male ou Female")
        if p.get("living"):
            for f in p.get("facts", []):
                if f["type"] != "Birth" or not re.fullmatch(r"((vers|avant|après) )?\d{4}", f.get("date", "1900")) or "," in re.sub(r", [^,]+\)$", "", f.get("place", "")):
                    err.append(f"{i} : personne vivante, ne garder que l'année et la commune de naissance")
        faits(f"{nom(i)} ({i})", p, {"Birth", "Death"})
        err += [f"{nom(i)} ({i}) : source inconnue {s}" for s in p.get("sources", []) if s not in S]
        err += [f"{nom(i)} ({i}) : source du métier inconnue {s}" for s in p.get("occupationSources", []) if s not in S]
        if p.get("occupationSources") and not p.get("occupation"):
            err.append(f"{nom(i)} ({i}) : source d'un métier absent")
        for f in p.get("facts", []) if not p.get("living") else []:   # idem pour la naissance des vivants
            preuve(f"{nom(i)} ({i})", f)
    if not err:                                           # les dates, une fois les relations saines
        impossibles, improbables = chronologie(P, R, nom)
        err += [f"dates impossibles : {x}" for x in impossibles]
        if improbables:
            print(f"Dates improbables : {len(improbables)} à regarder (python3 scripts/chronologie.py)")
    if err:
        sys.exit("Données refusées :\n- " + "\n- ".join(err))


# ---------- Ascendance calculée : numéros Sosa et preuve de toute la lignée

def candidats():
    """Pour chaque enfant : pères et mères possibles. Le premier est affiché, un lien vérifié passe devant."""
    c = defaultdict(lambda: {"père": [], "mère": []})
    for r in LIENS:
        c[r["person2"]][role(r["person1"])].append(r)
    for x in c.values():
        for l in x.values():
            l.sort(key=lambda r: {"proven": 0, "disproven": 2}.get(r["status"], 1))
    return c


CAND = candidats()


def retenu(i, x):
    l = CAND[i][x] if i in CAND else []
    return l[0] if l and l[0]["status"] != "disproven" else None


def ascendance():
    """Sosa → (personne, code de preuve). Une personne peut avoir plusieurs numéros."""
    out = {}

    def monter(i, n, chaine, lignee):
        if i in lignee:
            sys.exit(f"Boucle : {nom(i)} est son propre ancêtre")
        for x, k in (("père", 2 * n), ("mère", 2 * n + 1)):
            r = retenu(i, x)
            if not r:
                continue
            # les filiations des vivants se savent sans acte
            st, faible = "proven" if P[i].get("living") and r["status"] == "unverified" else r["status"], any(S[s]["type"] in ("index", "record") for s in r["sources"])
            suite = "h" if chaine == "h" or st == "challenged" else "o" if chaine == "o" and st == "proven" else "x"
            code = "h" if suite == "h" else "o" if suite == "o" else "l" if st == "proven" else "a" if faible else "p"
            out[k] = (r["person1"], code)
            monter(r["person1"], k, suite, lignee | {i})

    monter(MOI, 1, "o", frozenset())
    return dict(sorted(out.items()))


def confiances(asc):
    """Sosa → le raccord le plus faible entre cette personne et la partie vérifiée. Absent s'il n'a pas été évalué."""
    out, niveaux = {}, list(CONFIANCE)
    for n, (i, code) in asc.items():
        if code in "ap":
            r = next(r for r in LIENS if r["person1"] == i and r["person2"] == asc.get(n // 2, (MOI,))[0])
            l = [x for x in (out.get(n // 2), r.get("confidence")) if x]
            if l:
                out[n] = max(l, key=niveaux.index)
    return out


def a_chercher(asc):
    """Bouts de branche vérifiés où aucun arbre publié n'a été cherché ni trouvé."""
    return {n for n, (i, code) in asc.items() if code == "o" and not P[i].get("research") and 2 * n not in asc and 2 * n + 1 not in asc
            and not any(S[s]["type"] == "tree" for s in P[i].get("sources", []))}


# ---------- GEDCOM 5.5.1

MOIS = dict(zip("janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split(),
                "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()))
PREF = {"vers": "ABT ", "avant": "BEF ", "après": "AFT "}
TAGS = {"Birth": "BIRT", "Death": "DEAT", "Marriage": "MARR"}


def date(s):
    """« vers 1620 », « 1er mai 1652 » → date GEDCOM ; sinon texte libre entre parenthèses."""
    m = re.fullmatch(r"(?:(vers|avant|après) )?(?:(?:(\d+)(?:er)? )?([a-zéû]+) )?(\d{4})", s)
    if not m or (m[3] and m[3] not in MOIS):
        return f"({s})"
    return PREF.get(m[1], "") + " ".join(x for x in (m[2], MOIS.get(m[3]), m[4]) if x)


# Fichier Geneanet : les conjoints d'un collatéral ou d'un ancêtre entrent quand un acte lu prouve leur mariage
CONJOINTS_PROUVES = True


def prouve(x):
    """Ce qui va dans le fichier Geneanet : vérifié, avec les seules sources lues."""
    return [{**f, "sources": [s for s in f["sources"] if S[s]["read"]]} for f in x.get("facts", []) if f["status"] == "proven"]


def doublons():
    """Source → la première qui cite le même acte : même lien, même intitulé, même commune, même date."""
    premiere, out = {}, {}
    for i, s in S.items():
        date = re.search(r"\d{1,2}(?:er)? [a-zéû]+ \d{4}", s["title"])
        debut = [x.strip().lower() for x in s["title"].split(",")[:2]]
        cle = (s["about"], *debut, date[0]) if s["about"] and date else i
        out[i] = premiere.setdefault(cle, i)
    return out


def perimetre():
    """Fichier Geneanet → (personnes retenues, personnes masquées). Ancêtres et collatéraux par filiations vérifiées."""
    parents, enfants = defaultdict(set), defaultdict(set)
    for r in LIENS:
        if r["status"] == "proven":
            parents[r["person2"]].add(r["person1"])
            enfants[r["person1"]].add(r["person2"])

    def suivre(depart, liens):
        vus, file = set(), list(depart)
        while file:
            for j in liens[file.pop()]:
                if j not in vus:
                    vus.add(j)
                    file.append(j)
        return vus

    ancetres = suivre([MOI], parents)
    gens = {MOI} | ancetres | suivre(ancetres, enfants)
    if CONJOINTS_PROUVES:
        gens |= {i for couple, c in COUPLES.items() if couple & gens and prouve(c) for i in couple}
    # un ancêtre sans date est ancien ; les autres doivent être sûrement morts
    return gens, {i for i in gens if P[i].get("living") or (i not in ancetres and not mort_sure(i))}


def gedcom(geneanet=False):
    """Le GEDCOM complet, ou celui pour Geneanet : vérifié seulement, personnes peut-être vivantes sans rien."""
    gens, masques = perimetre() if geneanet else (set(P), set())
    cites = set()
    meme = doublons() if geneanet else {}
    uniques = lambda ids: list(dict.fromkeys(meme.get(s, s) for s in ids))
    out = []
    w = out.append

    def text(level, tag, s):
        parts = [s[i:i + 180] for i in range(0, len(s), 180)]
        # CONC : ne jamais couper sur une espace, certains lecteurs la suppriment
        for i in range(len(parts) - 1):
            while parts[i].endswith(" ") or parts[i + 1].startswith(" "):
                parts[i + 1] = parts[i][-1] + parts[i + 1]
                parts[i] = parts[i][:-1]
        w(f"{level} {tag} {parts[0]}")
        for x in parts[1:]:
            w(f"{level + 1} CONC {x}")

    def sources(level, ids):
        for s in uniques(ids):
            cites.add(s)
            w(f"{level} SOUR @{s}@")
            w(f"{level + 1} QUAY {3 if S[s]['read'] and S[s]['type'] == 'record' else 2 if S[s]['read'] or S[s]['type'] == 'index' else 1}")

    def faits(x):
        for f in prouve(x) if geneanet else x.get("facts", []):
            w(f"1 {TAGS[f['type']]}")
            if f.get("date"): w(f"2 DATE {date(f['date'])}")
            if f.get("place"): w(f"2 PLAC {f['place']}")
            # QUAY et STAT sont ignorés par beaucoup de logiciels, dont GeneWeb : la note garde le statut
            if not geneanet: w(f"2 NOTE Preuve : {STATUTS[f['status']]}")
            sources(2, f["sources"])

    fams, famc, fams_of = {}, defaultdict(list), defaultdict(set)

    def famille(f, m):
        k = (f, m)
        if k not in fams:
            fams[k] = (f"F{len(fams) + 1}", [])
            for x in k:
                if x: fams_of[x].add(fams[k][0])
        return fams[k]

    for c in COUPLES.values():
        a, b = c["person1"], c["person2"]
        if a not in gens or b not in gens:
            continue
        famille(*((a, b) if role(a) == "père" else (b, a)))
    for i in P:
        if i not in gens:
            continue
        l = [retenu(i, "père"), retenu(i, "mère")]
        autres = [r for x in CAND[i].values() for r in x if r not in l] if i in CAND else []
        if geneanet:
            l, autres = [r if r and r["status"] == "proven" and r["person1"] in gens else None for r in l], []
        if any(l):
            st = {r["status"] for r in l if r}
            fid, kids = famille(*(r and r["person1"] for r in l))
            kids.append(i)
            famc[i].append((fid, "PROVEN" if st == {"proven"} else "CHALLENGED" if "challenged" in st else ""))
        while autres:                                     # GEDCOM rattache à un couple, pas à un parent
            r = autres.pop(0)
            q = next((q for q in autres if frozenset((q["person1"], r["person1"])) in COUPLES), None)
            if q: autres.remove(q)
            a, b = r["person1"], q and q["person1"]
            fid, _ = famille(*((a, b) if role(a) == "père" else (b, a)))
            famc[i].append((fid, "DISPROVEN" if r["status"] == "disproven" else "CHALLENGED"))

    for l in ("0 HEAD", "1 SOUR genealogie", "1 GEDC", "2 VERS 5.5.1", "2 FORM LINEAGE-LINKED",
              "1 CHAR UTF-8", "1 LANG French", "1 SUBM @U1@", "0 @U1@ SUBM", "1 NAME " + prenom()):
        w(l)
    def filiations(i):
        for fid, st in famc[i]:
            w(f"1 FAMC @{fid}@")
            if st: w(f"2 STAT {st.lower()}")
        for fid in sorted(fams_of[i], key=lambda x: int(x[1:])): w(f"1 FAMS @{fid}@")

    for i, p in P.items():
        if i not in gens:
            continue
        w(f"0 @{i}@ INDI")
        if i in masques:
            w(f'1 NAME ({"vivante" if role(i) == "mère" else "vivant"}) //')
            w("1 SEX " + p["gender"][0])
            filiations(i)
            continue
        w("1 NAME " + (f'{p.get("given", "")} /{p.get("surname", "")}/' if not p.get("living") else
                       f'{p.get("given") or role(i).capitalize()} ({"vivante" if role(i) == "mère" else "vivant"}) /{p.get("surname", "")}/'))
        if p.get("usage"): w("2 NICK " + p["usage"])
        w("1 SEX " + p["gender"][0])
        faits(p)
        lues = lambda ids: [s for s in ids if S[s]["read"] or not geneanet]
        if p.get("occupation") and not (geneanet and not lues(p.get("occupationSources", []))):
            text(1, "OCCU", p["occupation"])
            if metier_a_verifier(p): w("2 NOTE Preuve : à vérifier")
            sources(2, lues(p.get("occupationSources", [])))
        if geneanet:
            for x in ("père", "mère"):
                r = retenu(i, x)
                if r and r["status"] == "proven" and r["person1"] in gens and r["sources"]:
                    qui = f"({x} peut-être vivant)" if r["person1"] in masques else nom(r["person1"])
                    text(1, "NOTE", f"Filiation vérifiée, {x} {qui} : " + " ; ".join(
                        f'{S[s]["title"]} {S[s]["about"]}'.strip() for s in uniques(lues(r["sources"]))))
        elif i in CAND and not p.get("living"):
            text(1, "NOTE", "Filiation : " + " ; ".join(
                f'{x} {nom(r["person1"])}, {STATUTS[r["status"]]}'
                + (f', raccord {CONFIANCE[r["confidence"]]} ({r["note"]})' if "confidence" in r else "") for x, l in CAND[i].items() for r in l))
        if not geneanet:
            if p.get("note"): text(1, "NOTE", p["note"])
            for x in p.get("research", []): text(1, "NOTE", f'Recherche du {x["date"]}, {x["where"]} : {x["result"]}')
        sources(1, lues(p.get("sources", [])))
        filiations(i)
    for (f, m), (fid, kids) in fams.items():
        w(f"0 @{fid}@ FAM")
        if f: w(f"1 HUSB @{f}@")
        if m: w(f"1 WIFE @{m}@")
        for k in kids: w(f"1 CHIL @{k}@")
        if not masques & {f, m}:
            faits(COUPLES.get(frozenset((f, m)), {}))
    for s in S.values():
        if geneanet and s["id"] not in cites:
            continue
        w(f'0 @{s["id"]}@ SOUR')
        text(1, "TITL", s["title"] + ("" if s["read"] or s["type"] != "record" else " (acte pas encore lu)") + (" " + s["about"] if s["about"] else ""))
    w("0 TRLR")
    fichier = "arbre" + ("-geneanet" if geneanet else "") + ".ged"
    (ROOT / "data" / fichier).write_text("\n".join(out) + "\n", "utf-8")
    print(f"GEDCOM {'Geneanet' if geneanet else 'complet'} : {len(gens)} personnes, {len(fams)} familles"
          + (f", {len(masques)} masquées" if geneanet else ""))


# ---------- Libellés des actes : de qui parle l'acte, vu depuis la fiche affichée

GENRES = {"naissance": "Birth", "baptême": "Birth", "décès": "Death", "sépulture": "Death", "inhumation": "Death", "mariage": "Marriage",
          "recensement": None, "fiche": None, "table": None}
PARENTS, ENFANTS = defaultdict(set), defaultdict(set)
for r in LIENS:
    if r["status"] != "disproven":
        PARENTS[r["person2"]].add(r["person1"])
        ENFANTS[r["person1"]].add(r["person2"])
CONJOINTS = defaultdict(set)
for c in COUPLES.values():
    CONJOINTS[c["person1"]].add(c["person2"])
    CONJOINTS[c["person2"]].add(c["person1"])


def fiches_sources():
    """Le carnet documents/SOURCES.md : lien → [(titre, contenu)]."""
    out = defaultdict(list)
    for bloc in re.split(r"(?m)^## ", (ROOT / "documents/SOURCES.md").read_text("utf-8"))[1:]:
        titre = bloc.split("\n")[0]
        d = dict(re.findall(r"(?m)^- (Contenu|Lien) : (.*)$", bloc))
        if d.get("Lien"):
            out[d["Lien"].strip()].append((titre, d.get("Contenu", "").strip()))
    return out


def actes_lus():
    """Source avec image → genre, année, personnes concernées et extrait du carnet."""
    faits_de, citent = defaultdict(list), defaultdict(set)
    for i, p in P.items():
        for s in p.get("sources", []):
            citent[s].add(i)
        for f in p.get("facts", []):
            for s in f["sources"]:
                faits_de[s].append((f["type"], (i,), f.get("date")))
    for r in COUPLES.values():
        for f in r.get("facts", []):
            for s in f["sources"]:
                faits_de[s].append((f["type"], (r["person1"], r["person2"]), f.get("date")))
    carnet, out = fiches_sources(), {}
    for s in ACTES:
        titre = S[s]["title"]
        m = re.search("|".join(GENRES), titre, re.I)
        mot = m[0].lower() if m else None
        genre = GENRES.get(mot)
        annees = re.findall(r"\b(?:1[5-9]|20)\d\d\b", titre)
        annee = annees[0] if annees else None
        notes = carnet.get(S[s].get("about"), [])
        if len(notes) > 1:                                    # plusieurs actes sur la même page
            notes = [x for x in notes if mot and mot in x[0].lower() and annee and annee in x[0]]
        note = notes[0] if len(notes) == 1 else ("", "")
        qui = []
        for t, ids, d in faits_de[s]:
            # un acte sert aussi de preuve pour d'autres faits : ne retenir que ceux de l'année de l'acte
            y = re.search(r"\d{4}", d or "")
            if t == genre and (not y or not annees or y[0] in annees):
                qui += [i for i in ids if i not in qui]
                annee = y[0] if y else annee
        if genre == "Marriage" and len(qui) > 2:
            qui = []
        if not qui:                                           # sinon, les noms écrits dans le titre
            texte = titre + " " + note[0]
            qui = [i for i in sorted(citent[s]) if P[i].get("surname") and P[i]["surname"] in texte
                   and (P[i].get("given") or "?").split()[0] in texte]
            if annees and genre in ("Birth", "Death"):         # un homonyme né ou mort une autre année
                qui = [i for i in qui if not any(f["type"] == genre and (y := re.search(r"\d{4}", f.get("date") or ""))
                                                 and abs(int(y[0]) - int(annees[0])) > 1 for f in P[i].get("facts", []))]
            if len(qui) > (2 if genre == "Marriage" else 1):
                qui = []
            if not qui and mot in ("fiche", "table") and len(citent[s]) == 1:
                qui = list(citent[s])
        if mot == "table":
            mot = "table des successions" if "succession" in titre.lower() else "table décennale"
        if mot == "fiche":
            mot = "fiche matricule"
        texte = re.sub(r"^(?:Vues? \d+[^.]*\.|(?:Haut|Bas|Milieu) [^.]*page[^.]*\.)\s*", "", note[1])
        out[s] = (mot, genre, annee if genre else None, qui, texte)
    return out


def lien_avec(v, i):
    """« son fils Jean », « sa mère » ; None sans parenté proche."""
    f = P[i]["gender"] == "Female"
    prenom = P[i].get("usage") or (P[i].get("given") or "").split(" ")[0]
    mot = lambda m, fe: ("sa " + fe if f else "son " + m)
    if i in PARENTS[v]:
        return mot("père", "mère")
    for trouve, m, fe in ((i in ENFANTS[v], "fils", "fille"), (i in CONJOINTS[v], "mari", "femme"),
                          (PARENTS[v] & PARENTS[i], "frère", "sœur"),
                          (any(i in ENFANTS[e] for e in ENFANTS[v]), "petit-fils", "petite-fille"),
                          (any(i in PARENTS[e] for e in PARENTS[v]), "grand-père", "grand-mère"),
                          (any(i in CONJOINTS[e] for e in ENFANTS[v]), "gendre", "belle-fille")):
        if trouve:
            return mot(m, fe) + " " + prenom
    return None


def libelle(v, acte):
    """Le titre court d'un acte sur la fiche de v. None : le titre de la source suffit."""
    mot, genre, annee, qui, _ = acte
    if not mot or not qui:
        return None
    nature = mot
    fem = nature in ("naissance", "sépulture", "inhumation", "fiche matricule", "table des successions", "table décennale")
    fin = f" ({annee})" if annee else ""
    maj = lambda x: x[0].upper() + x[1:]
    if v in qui:
        return maj(("sa " if fem else "son ") + nature) + fin
    if len(qui) == 2 and set(qui) <= PARENTS[v]:
        return maj(nature) + " de ses parents" + fin
    for i in qui:
        if lien := lien_avec(v, i):
            return f"{maj(nature)} de {lien}{fin}"
    noms = " et ".join(nom(i) for i in qui[:2])
    return f"{maj(nature)} {'d’' if noms[0] in 'AEÉÈIOUY' else 'de '}{noms}{fin}"


LUS = actes_lus()


# ---------- La fiche de l'Explorateur : chaque fait avec ses sources, et la famille de la personne

def entree(s, i, n):
    """[titre, lien], plus les images et le libellé vu depuis i quand l'Explorateur montre l'acte."""
    e = [S[s]["title"] + ("" if S[s]["read"] or S[s]["type"] != "record" else " (pas encore lu)"), S[s]["about"]]
    # images montrées dans l'Explorateur jusqu'à la 6e génération (Sosa < 128)
    if n < 128 and s in ACTES:
        e.append([f.rsplit(".", 1)[0] for f in ACTES[s]])
        if x := libelle(i, LUS[s]):
            e.append(x)
    return e


# data/config.json, "montrer_les_vivants": true : les pages nomment aussi les vivants. Le GEDCOM Geneanet ne change pas.
TOUS = bool(CONFIG.get("montrer_les_vivants"))
montrable = lambda i: TOUS or mort_sure(i)
nom_page = lambda i: f'{P[i].get("usage") or P[i].get("given") or "?"} {P[i].get("surname") or "(nom inconnu)"}'


def fiches_completes(rows, asc):
    """Les fiches de l'Explorateur. La page est publique : hors ascendance, on ne nomme que des personnes sûrement mortes."""
    premier = {}
    for n, (i, _) in sorted(asc.items()):
        premier.setdefault(i, n)
    premier[MOI] = 1
    enfants = defaultdict(list)
    for r in LIENS:
        if r["status"] != "disproven":
            enfants[r["person1"]].append(r)

    def annee(i, t):
        d = fait(P[i], t).get("date")
        y = an(d)
        return {"vers": "v. ", "avant": "av. ", "après": "ap. "}.get(d.split()[0], "") + str(y) if y else ""

    def personne(i):
        """Un ancêtre : son numéro, la page a le reste. Un autre : son nom et ses années. Peut-être vivant : None."""
        if i in premier:
            return {"n": premier[i]}
        if not montrable(i):
            return None
        b, d = annee(i, "Birth"), annee(i, "Death")
        f = P[i].get("gender") == "Female"
        vie = f"{b} – {d}" if b and d else ("née " if f else "né ") + b if b else "† " + d if d else ""
        return {"nom": nom_page(i), "vie": vie}

    out = []
    for row in rows:
        i, n = row["id"], row["n"]
        p = P[i]
        src = list(row["src"])
        rang = {s: k for k, s in enumerate(p.get("sources", []))}

        def ref(ids):
            for s in ids:
                if s not in rang:
                    rang[s] = len(src)
                    src.append(entree(s, i, n))
            return list(dict.fromkeys(rang[s] for s in ids))

        def preuve(liste):
            """Références d'un ou plusieurs faits, et « à vérifier » si aucun acte ne les prouve."""
            x = {"r": ref([s for f in liste for s in f["sources"]])}
            if any(f["status"] != "proven" for f in liste):
                x["av"] = 1
            return x

        x = {}
        for k, t in (("b", "Birth"), ("d", "Death")):
            if l := [f for f in p.get("facts", []) if f["type"] == t]:
                x[k] = preuve(l)
        if p.get("occupationSources"):
            x["job"] = {"r": ref(p["occupationSources"])}
        x["par"] = {}
        for k, m in enumerate(("père", "mère")):
            if r := retenu(i, m):
                x["par"][k] = preuve([r])
                if r["status"] == "challenged":
                    x["par"][k]["hyp"] = 1
        unions = {}                                       # autre parent (ou conjoint) → enfants
        for c in CONJOINTS[i]:
            unions[c] = []
        for r in enfants[i]:
            e = r["person2"]
            autre = [q for q in LIENS if q["person2"] == e and q["person1"] != i and role(q["person1"]) != role(i) and q["status"] != "disproven"]
            autre.sort(key=lambda q: q["status"] != "proven")
            unions.setdefault(autre[0]["person1"] if autre else None, []).append(r)
        x["u"] = []
        for c, liens in unions.items():
            u = {"qui": personne(c) if c else None, "inconnu": not c, "kids": []}
            couple = COUPLES.get(frozenset((i, c)), {}) if c else {}
            mar = [f for f in couple.get("facts", []) if f["type"] == "Marriage"]
            if mar and u["qui"]:
                u["mar"] = dict(preuve(mar), t=" ; ".join(", ".join(y for y in (f.get("date"), f.get("place")) if y) for f in mar))
            tri, caches = [], 0
            for r in liens:
                e = r["person2"]
                if q := personne(e):
                    q.update(preuve([r]))
                    if r["status"] == "challenged":
                        q["hyp"] = 1
                    tri.append((an(fait(P[e], "Birth").get("date")) or 9999, q))
                else:
                    caches += 1
            u["kids"] = [q for _, q in sorted(tri, key=lambda v: v[0])]
            if caches:
                u["caches"] = caches
            debut = min([an(f.get("date")) for f in mar if an(f.get("date"))] + [y for y, _ in tri], default=9999)
            x["u"].append((debut, {k: v for k, v in u.items() if v}))
        x["u"] = [u for _, u in sorted(x["u"], key=lambda v: v[0])]
        out.append(dict(row, src=src, x=x))
    return out


# ---------- Pages

prenom = lambda: P[MOI].get("usage") or (P[MOI].get("given") or "Moi").split()[0]
de = lambda s: ("d’" if s[:1].lower() in "aeiouyhàâéèêëîïôöùûü" else "de ") + s

def fiches(asc):
    """Une fiche à plat par numéro Sosa, le format que lisent les pages."""
    rows, conf, vide = [], confiances(asc), a_chercher(asc)
    for n, (i, code) in asc.items():
        p = P[i]
        if p.get("living"):
            continue
        f = {x["type"]: x for x in p.get("facts", [])}
        b, d = f.get("Birth", {}), f.get("Death", {})
        c = asc.get(n ^ 1)
        mar = COUPLES.get(frozenset((i, c[0])), {}).get("facts", []) if c else []
        autres = [r for r in CAND[i]["père"] + CAND[i]["mère"] if r not in (retenu(i, "père"), retenu(i, "mère"))] if i in CAND else []
        a_verifier = [k for k, x in (("b", [b]), ("d", [d]), ("mar", mar))
                      if any(y.get("date") and y["status"] != "proven" for y in x)]
        row = {"n": n, "id": i, "given": p["given"] or "?", "usage": p.get("usage"), "sur": p["surname"] or "(nom inconnu)", "st": code,
               "b": b.get("date"), "bp": b.get("place"), "d": d.get("date"), "dp": d.get("place"),
               "job": p.get("occupation"),
               "mar": " ; ".join(", ".join(y for y in (x.get("date"), x.get("place")) if y) for x in mar),
               "av": (a_verifier if code in "ol" else []) + ["job"] * metier_a_verifier(p),
               "alt": [[role(r["person1"]), nom(r["person1"]), STATUTS[r["status"]]] for r in autres],
               "note": p.get("note"),
               "cf": CONFIANCE.get(conf.get(n)),
               "cn": next((r.get("note") for r in LIENS if r["person1"] == i and r["person2"] == asc.get(n // 2, (MOI,))[0]), None),
               "rs": [[x["date"], x["where"], x["result"]] for x in p.get("research", [])],
               "nc": n in vide}
        row = {k: v for k, v in row.items() if v}
        row["src"] = [entree(s, i, n) for s in p.get("sources", [])]
        rows.append(row)
    return rows


def pages(asc):
    rows = fiches(asc)
    completes = fiches_completes(rows, asc)
    # Les extraits, une fois par image, pour les seuls actes montrés
    montres = {(s[1], f) for r in completes for s in r["src"] if len(s) > 2 for f in s[2]}
    extraits = {}
    for k, a in LUS.items():
        for f in (x.rsplit(".", 1)[0] for x in ACTES[k]):
            if a[4] and (S[k]["about"], f) in montres:
                extraits.setdefault(f, {})[S[k]["title"]] = a[4]
    ecrire("extraits.json", extraits)
    (ROOT / "site/explorateur/personnes.json").write_text(
        "[\n" + ",\n".join(json.dumps(p, ensure_ascii=False, separators=(",", ":")) for p in completes) + "\n]\n", "utf-8")

    vus = {r["id"]: r["st"] for r in reversed(rows) if r["st"] != "h"}
    prouves = len({r["id"] for r in rows if r["st"] == "o"})
    vivants = []
    for n, (i, _) in asc.items():                         # ascendants vivants : nom, année et commune seulement
        p = P[i]
        if p.get("living"):
            b = fait(p, "Birth")
            vivants.append({k: v for k, v in dict(n=n, given=p.get("usage") or p.get("given") or "?", sur=p.get("surname") or "",
                                                   b=b.get("date"), bp=b.get("place")).items() if v is not None})
    (ROOT / "site/explorateur/config.json").write_text(json.dumps(
        dict(prenom=prenom(), de=de(prenom()), nom=P[MOI].get("surname") or "", vivants=vivants), ensure_ascii=False) + "\n", "utf-8")
    print(f"Pages : {len(rows)} fiches, {len(vus)} ancêtres retrouvés, {prouves} prouvés jusqu'à {prenom()}.")
    c = Counter(STATUTS[r["status"]] for r in LIENS)
    print("Liens parent-enfant :", ", ".join(f"{v} {k}" for k, v in c.most_common()))
    v = sorted(a_chercher(asc))
    print(f"Bouts de branche prouvés où rien n'a encore été cherché : {len(v)}" + (f" ({', '.join(f'{nom(asc[n][0])}, Sosa {n}' for n in v)})" if v else ""))


# ---------- Carte

def commune(lieu):
    """« Hameau, Commune » → la clé de places.json : la commune, sans le village ni l'arrondissement."""
    l = (lieu or "").split(", ")
    c = l[-2] if l[-1].endswith(")") and len(l) > 1 else l[-1]     # « Village, Région (Pays) »
    return re.sub(r"^Paris \d+e$", "Paris", c)


def ecrire(fichier, d):
    """Un JSON avec un enregistrement par ligne, pour des différences git lisibles."""
    ligne = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
    bloc = lambda v: "[\n" + ",\n".join(map(ligne, v)) + "\n]" if isinstance(v, list) and v and isinstance(v[0], (list, dict)) else ligne(v)
    (ROOT / "site/explorateur" / fichier).write_text("{" + ",\n".join(f"{ligne(k)}:{bloc(v)}" for k, v in d.items()) + "}\n", "utf-8")


fait = lambda x, t: next((f for f in x.get("facts", []) if f["type"] == t), {})
an = lambda s: int(re.search(r"\d{4}", s)[0]) if s and re.search(r"\d{4}", s) else None


class Vies:
    """Quand chaque ancêtre a vécu, en estimant ce qui manque. Les hypothèses et les vivants n'y sont pas."""

    def __init__(self, asc):
        self.asc, self.premier = asc, {}                  # une personne présente dans deux branches ne compte qu'une fois
        for n, (i, code) in asc.items():
            if code != "h" and not P[i].get("living"):
                self.premier.setdefault(i, n)

    def enfant(self, i):
        return self.asc.get(self.premier[i] // 2, (None,))[0]

    def mariage(self, i):
        c = self.asc.get(self.premier[i] ^ 1)
        return fait(COUPLES.get(frozenset((i, c[0])), {}), "Marriage") if c else {}

    def naissance(self, i):
        """(année, estimée ?)"""
        b, m, d = an(fait(P[i], "Birth").get("date")), an(self.mariage(i).get("date")), an(fait(P[i], "Death").get("date"))
        if b: return b, 0
        if m: return m - 26, 1
        e = self.enfant(i)
        if e in self.premier:
            return self.naissance(e)[0] - 32, 1
        return (d - 60 if d else AN - 30 * (self.premier[i].bit_length() - 1) - 10), 1

    def fin(self, i):
        y, d = self.naissance(i)[0], an(fait(P[i], "Death").get("date"))
        return d if d and d >= y else y + 60

    def annees(self, i):
        v = lambda s: {"vers": "v. ", "avant": "av. ", "après": "ap. "}.get(s.split()[0], "") + str(an(s))
        b, d = (fait(P[i], t).get("date") for t in ("Birth", "Death"))
        b, d = b if an(b) else None, d if an(d) else None
        return (v(b) + (" – " + v(d) if d else "")) if b else "† " + v(d) if d else ""


def branche(n):
    """Lequel des quatre grands-parents : 0 à 3. Un parent compte avec la lignée de son père."""
    while n < 4:
        n *= 2
    return (n >> n.bit_length() - 3) - 4


def reperes():
    """Bornes des frises : de la plus vieille naissance connue à aujourd'hui."""
    ans = [an(f.get("date")) for p in P.values() for f in p.get("facts", []) if f["type"] == "Birth"]
    return (min([y for y in ans if y] + [1700]) // 20 * 20), (AN // 10 + 1) * 10


def vues(places, gens):
    """Les boutons « Aller à » : les régions où il y a le plus d'ancêtres."""
    poids = Counter(places[g[3]][1] for g in gens)
    out = {}
    for region, _ in poids.most_common(6):
        xs, ys = [p[2] for p in places if p[1] == region], [p[3] for p in places if p[1] == region]
        x, y = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        w, h = max(max(xs) - min(xs), .7) * .6, max(max(ys) - min(ys), .45) * .6
        out[region] = [round(v, 3) for v in (x - w, y - h, x + w, y + h)]
    return out


def noms_branches(asc):
    out = []
    for n in (4, 5, 6, 7):
        noms = [P[asc[k][0]].get("surname") for k in (n, 2 * n + 1) if k in asc]
        out.append(", ".join(x for x in noms if x) or f"Branche {n}")
    return out


def carte(asc):
    """Les personnes et les lieux de l'onglet Carte. Les contours, dans fonds.json, ne changent pas."""
    lieux, inconnus = lire("places.json"), set()
    # data/pays.json, facultatif : {"région": {"petit pays": ["commune", …]}}, pour la couleur Géographie.
    decoupe = lire("pays.json") if (ROOT / "data/pays.json").exists() else {}
    petits = {(r, c): z for r, zones in decoupe.items() for z, cs in zones.items() for c in cs}
    vies = Vies(asc)
    premier = vies.premier

    def place(f):
        c = commune(f.get("place"))
        if c and c not in lieux: inconnus.add(c)
        return lieux.get(c)

    for i in premier:                                     # toutes les communes citées, pas seulement celle affichée
        for f in P[i].get("facts", []): place(f)
        for r in COUPLES.values():
            if i in (r["person1"], r["person2"]):
                for f in r.get("facts", []): place(f)
    places, num, gens, idx, sans_petit = [], {}, [], {}, set()

    def rang_lieu(l):
        if not l:
            return -1
        p = l.get("pays", "France")                       # à l'étranger, la région porte aussi le pays
        k = (l["name"], l["region"] if p == "France" or p in l["region"] else f'{l["region"]}, {p}')
        if k not in num:
            num[k] = len(places)
            z = petits.get((l["region"], l["name"]))
            places.append([*k, l["lon"], l["lat"], *([z] if z else [])])
            if not z and l["region"] in decoupe: sans_petit.add(l["name"])
        return num[k]

    for i, n in sorted(premier.items(), key=lambda x: x[1]):
        p, defaut = P[i], 0
        l, mar, dec = place(fait(p, "Birth")), place(vies.mariage(i)), place(fait(p, "Death"))
        if not l:
            l, defaut = mar or dec, 1
        if not l:
            continue
        ici = rang_lieu(l)
        y, estimee = vies.naissance(i)
        idx[i] = len(gens)
        gens.append([nom(i), y, vies.fin(i), ici, branche(n), estimee, defaut, p.get("occupation", ""), n, vies.annees(i),
                     rang_lieu(mar), rang_lieu(dec)])
    liens = [[idx[i], idx[e]] for i, n in premier.items() if n > 7 and i in idx for e in [vies.enfant(i)] if e in idx]
    arbre, rang = [], {}

    def noeud(i):
        if i not in premier: return -1
        if i not in rang:
            r = rang[i] = len(arbre)
            arbre.append(None)
            parents = [asc.get(2 * premier[i] + x, (None,))[0] for x in (0, 1)]
            arbre[r] = [vies.naissance(i)[0], idx.get(i, -1), *map(noeud, parents)]
        return rang[i]

    racines = [noeud(asc[n][0]) if n in asc else -1 for n in (4, 5, 6, 7)]
    y0, y1 = reperes()
    ecrire("carte.json", dict(places=places, people=gens, links=liens, tree=arbre, roots=racines, y0=y0, y1=y1,
                              branches=noms_branches(asc), views=vues(places, gens), de=de(prenom())))
    print(f"Carte : {len(gens)} ancêtres dans {len(places)} communes, {len(premier) - len(gens)} sans lieu connu"
          + (f". Lieux absents de places.json : {', '.join(sorted(inconnus))}" if inconnus else ""))
    if sans_petit: print(f"Communes à ranger dans data/pays.json : {', '.join(sorted(sans_petit))}")


# ---------- Métiers

ADULTE = 18                                               # âge à partir duquel un métier est compté


def metiers(asc):
    """L'onglet Métiers. occupations.json range les intitulés ; ceux des personnes ne sont jamais modifiés."""
    table, vies = lire("occupations.json"), Vies(asc)
    rang = {t: k for k, o in enumerate(table) for t in o["terms"]}
    # Le terme le plus long d'abord : « clerc de notaire » n'est pas un notaire
    motif = re.compile(r"(?<!\w)(" + "|".join(map(re.escape, sorted(rang, key=len, reverse=True))) + r")(?!\w)")
    trouver = lambda s: list(dict.fromkeys(rang[t] for t in motif.findall(s.lower())))
    gens, inconnus, adultes = [], set(), Counter()
    for i, n in sorted(vies.premier.items(), key=lambda x: x[1]):
        debut, fin, titre = vies.naissance(i)[0] + ADULTE, vies.fin(i), P[i].get("occupation")
        adultes.update(range(debut, fin + 1))
        if not titre:
            continue
        m = trouver(titre)
        if not m:
            inconnus.add(titre)
        e = vies.enfant(i)
        gens.append([n, nom(i), debut, fin, vies.annees(i), titre + " (à vérifier)" * metier_a_verifier(P[i]), m, vies.premier.get(e, 0)])
    if not adultes:
        adultes[1900] = 0
    y0, y1 = reperes()
    ecrire("metiers.json", dict(debut=y0, fin=y1, de=de(prenom()), table=[[o["name"], o["group"], o.get("note", "")] for o in table], people=gens,
                                total=len(vies.premier), y0=min(adultes), adults=[adultes[y] for y in range(min(adultes), max(adultes) + 1)]))
    print(f"Métiers : connus pour {len(gens)} ancêtres sur {len(vies.premier)}"
          + (f". Intitulés absents de occupations.json : {' ; '.join(sorted(inconnus))}" if inconnus else ""))


# ---------- Collatéraux (frères, sœurs, cousins des ancêtres) pour la vue Arbre. La page est publique :
#            on n'y met que des personnes sûrement mortes.

# Personnes sans décès connu que le propriétaire de l'arbre veut quand même voir (data/config.json).
AJOUTES = set(CONFIG.get("montrer_dans_l_arbre", []))


def mort_sure(i):
    def an(j, t):
        d = next((f.get("date") for f in P[j].get("facts", []) if f["type"] == t), None)
        m = re.search(r"\d{4}", d or "")
        return int(m[0]) if m else None
    if P[i].get("living"):
        return False
    if i in AJOUTES:
        return True
    if any(f["type"] == "Death" for f in P[i].get("facts", [])):
        return True
    if an(i, "Birth"):
        return an(i, "Birth") <= AN - 111                            # plus de 110 ans
    return any((an(r["person1"], "Birth") or 9999) <= 1840 or (an(r["person1"], "Death") or 9999) <= 1870
               for r in LIENS if r["person2"] == i and r["status"] != "disproven")


def collateraux(asc):
    premier = {}
    for n, (i, _) in sorted(asc.items()):
        premier.setdefault(i, n)
    premier[MOI] = 1
    enfants = defaultdict(list)
    for r in LIENS:
        if r["status"] != "disproven":
            enfants[r["person1"]].append(r["person2"])
    parents = lambda i: [r["person1"] for r in LIENS if r["person2"] == i and r["status"] != "disproven"]
    out, masques, file = {}, set(), list(premier)
    while file:                                                     # sous une personne masquée, rien n'est montré
        for e in enfants[file.pop(0)]:
            if e in premier or e in out or e in masques:
                continue
            if montrable(e):
                out[e] = None
                file.append(e)
            else:
                masques.add(e)
    rows = []
    for i in out:
        p = P[i]
        f = {x["type"]: x for x in p.get("facts", [])}
        b, d = f.get("Birth", {}), f.get("Death", {})
        row = {"id": i, "given": p.get("given") or "?", "usage": p.get("usage"), "sur": p.get("surname") or "(nom inconnu)",
               "f": p.get("gender") == "Female", "b": b.get("date"), "bp": b.get("place"), "d": d.get("date"), "dp": d.get("place"),
               # un parent : son numéro Sosa s'il est dans l'ascendance, sinon son identifiant s'il est montré
               "par": [premier.get(j, j) for j in parents(i) if j in premier or j in out]}
        rows.append({k: v for k, v in row.items() if v})
    (ROOT / "site/explorateur/collateraux.json").write_text(json.dumps(
        {"masques": len(masques), "gens": rows}, ensure_ascii=False, separators=(",", ":")) + "\n", "utf-8")
    print(f"Collatéraux : {len(rows)} montrés, {len(masques)} masqués car peut-être vivants")


if __name__ == "__main__":
    controler()
    A = ascendance()
    gedcom()
    gedcom(geneanet=True)
    pages(A)
    carte(A)
    metiers(A)
    collateraux(A)
