#!/usr/bin/env python3
"""Importe l'ascendance d'une personne depuis un arbre publié. Tout entre en « unverified ».

    python3 scripts/importer.py imports/arbres.txt [--write] [--autre-nom]

Le fichier contient un ou plusieurs blocs. En-tête : « # Sosa | titre de la source | lien | confiance | critères ».
La confiance (high, medium, low) et les critères disent si la personne de départ est bien la même dans l'arbre.
Ils vont sur les premiers liens non vérifiés au-dessus d'elle : tout le reste de la branche en dépend.
« ! Sosa | où | résultat » note une recherche sans résultat sur la fiche de la personne.
Puis une ligne par ancêtre : k|prénom|nom|naissance|lieu|décès|lieu|mariage|lieu
où k est le rang dans la table (1 = la personne de départ, 2 son père, 3 sa mère).
Dates : jj/mm/aaaa, mm/aaaa ou aaaa, avec v, < ou > devant pour vers, avant, après. Le mariage va sur la ligne du père
(rangs 2, 4, 6…) ; sur la ligne 1 il est ignoré.

Une valeur déjà présente n'est jamais remplacée : les écarts sont affichés, et une date plus précise
va dans la note. Une personne déjà connue (même nom, une date exacte commune, aucune contradiction)
est réutilisée. Un parent déjà écarté chez nous n'est pas repris, ni ses ancêtres. Un parent d'un autre nom que le nôtre devient un second candidat, sauf si le lien est vérifié.
"""
import difflib, json, re, sys, unicodedata
from datetime import date as jour
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
lire = lambda f: json.loads((ROOT / "data" / f).read_text("utf-8"))
P, R, S = lire("persons.json"), lire("relationships.json"), lire("sources.json")
ID = {p["id"]: p for p in P}
plat = lambda s: re.sub(r"[^a-z]", "", unicodedata.normalize("NFD", s.lower()))
annee = lambda s: int(re.search(r"\d{4}", s)[0]) if s and re.search(r"\d{4}", s) else None
exacte = lambda s: bool(s and re.match(r"\d", s) and " " in s)
bilan = {"personnes": 0, "liens": 0, "faits": 0, "réutilisées": 0}
NIVEAUX = ("high", "medium", "low")


def date(s):
    if not s:
        return ""
    m = re.fullmatch(r"([v<>]?)(?:(?:(\d\d)/)?(\d\d)/)?(\d{4})", s)
    if not m or m[3] and not 1 <= int(m[3]) <= 12:
        sys.exit(f"Arrêt, rien n'est écrit : date illisible « {s} » (attendu : jj/mm/aaaa, mm/aaaa ou aaaa, avec v, < ou > devant)")
    pre = {"v": "vers ", "<": "avant ", ">": "après ", "": ""}[m[1]]
    return pre + (("1er " if m[2] == "01" else f"{int(m[2])} ") if m[2] else "") + (MOIS[int(m[3]) - 1] + " " if m[3] else "") + m[4]


def fait(x, typ):
    return next((f for f in x.get("facts", []) if f["type"] == typ), None)


def valeur(x, typ):
    return (fait(x, typ) or {}).get("date", "")


def titre_source(i):
    t = next(s["title"] for s in S if s["id"] == i)
    return t[0].lower() + t[1:]


def completer(x, typ, d, lieu, src, qui):
    if not d and not lieu:
        return
    f = fait(x, typ)
    if f and (f.get("date") or not d):
        if d and f["date"] != d:
            print(f"  écart, {qui}, {typ} : nous {f['date']}, arbre {d}")
            if exacte(d) and not exacte(f["date"]):       # l'arbre est plus précis : on le note, sans remplacer
                if x.get("type") == "Couple":
                    return
                t = f"D'après l'{titre_source(src)}, à vérifier : {'naissance' if typ == 'Birth' else 'décès'} le {d}{', ' + lieu if lieu else ''}."
                if t not in x.get("note", ""):
                    x["note"] = (x.get("note", "") + " " + t).strip()
        elif src not in f["sources"] and f["status"] != "proven":
            f["sources"].append(src)
        return
    if f:                                                 # un lieu sans date : on garde le nôtre
        lieu = f.get("place") or lieu
        x["facts"].remove(f)
    n = {"type": typ, **({"date": d} if d else {}), **({"place": lieu} if lieu else {}), "status": "unverified", "sources": [src]}
    x.setdefault("facts", []).append(n)
    x["facts"].sort(key=lambda f: ["Birth", "Marriage", "Death"].index(f["type"]))
    bilan["faits"] += 1


def parent(i, genre, sur):
    """Le parent déjà connu : celui du même nom s'il y a plusieurs candidats, sinon le lien vérifié ou le premier."""
    l = [r for r in R if r["type"] == "ParentChild" and r["person2"] == i and r["status"] != "disproven"
         and ID[r["person1"]]["gender"] == genre]
    l.sort(key=lambda r: (not proche(ID[r["person1"]].get("surname", ""), sur), r["status"] != "proven"))
    return next((r for r in l if r["status"] == "proven"), l[0] if l else None)


def proche(a, b):
    a, b = (re.sub(r"^(le|la|l)(?=[a-z]{3})", "", plat(x)) for x in (a, b))
    return a in b or b in a or difflib.SequenceMatcher(None, a, b).ratio() > .6


def ecarte(enfant, given, sur, genre):
    return any(r["type"] == "ParentChild" and r["person2"] == enfant and r["status"] == "disproven" and ID[r["person1"]]["gender"] == genre
               and plat(ID[r["person1"]]["given"] + ID[r["person1"]]["surname"]) == plat(given + sur) for r in R)


def connu(given, sur, genre, b, d):
    for p in P:
        if p.get("living") or p["gender"] != genre or plat(p["given"] + p["surname"]) != plat(given + sur):
            continue
        pb, pd = valeur(p, "Birth"), valeur(p, "Death")
        commune = exacte(b) and pb == b or exacte(d) and pd == d
        contraire = any(x and y and x != y and (exacte(x) and exacte(y) or abs(annee(x) - annee(y)) > 10) for x, y in ((b, pb), (d, pd)))
        if commune and not contraire:
            return p


def couple(a, b):
    r = next((r for r in R if r["type"] == "Couple" and {r["person1"], r["person2"]} == {a, b}), None)
    if not r:
        r = {"type": "Couple", "person1": a, "person2": b}
        R.append(r)
    return r


def personne(sosa):
    """La personne d'un numéro Sosa, à l'instant même : un bloc peut prolonger le bloc d'avant."""
    i = "I1"
    for c in bin(sosa)[3:]:
        g = "Female" if c == "1" else "Male"
        l = [r for r in R if r["type"] == "ParentChild" and r["person2"] == i and r["status"] != "disproven" and ID[r["person1"]]["gender"] == g]
        l.sort(key=lambda r: r["status"] != "proven")
        if not l:
            sys.exit(f"Sosa {sosa} : personne inconnue dans nos données. « python3 scripts/saisir.py a-chercher » montre jusqu'où l'on va.")
        i = l[0]["person1"]
    return i


def raccord(i, src, confiance, criteres):
    """Pose la confiance sur les premiers liens non vérifiés au-dessus de i qui viennent de cette source."""
    n = 0
    for r in [r for r in R if r["type"] == "ParentChild" and r["person2"] == i and r["status"] != "disproven"]:
        if r["status"] == "proven":
            n += raccord(r["person1"], src, confiance, criteres)
        elif src in r["sources"]:
            n += 1
            if NIVEAUX.index(confiance) <= NIVEAUX.index(r.get("confidence", "low")):   # le meilleur raccord l'emporte
                r["confidence"], r["note"] = confiance, criteres
    return n


def recherche(i, ou, resultat, quand=None):
    x = {"date": quand or jour.today().isoformat(), "where": ou, "result": resultat}
    l = ID[i].setdefault("research", [])
    if not any(y["where"] == ou and y["result"] == resultat for y in l):
        l.append(x)


def bloc(sosa, titre, lien, lignes, confiance="", criteres=""):
    s = next((s for s in S if s["about"] == lien and (lien or s["title"] == titre)), None)
    if not s:
        s = {"id": f"S{max((int(x['id'][1:]) for x in S), default=0) + 1}", "type": "tree", "title": titre, "about": lien, "read": False}
        S.append(s)
    src = s["id"]
    T = {int(l[0]): l for l in (x.split("|") + [""] * 9 for x in lignes)}
    qui, sautes = {1: personne(sosa)}, set()
    print(f"\n{titre}, depuis {ID[qui[1]]['given']} {ID[qui[1]]['surname']}")
    racine = ID[qui[1]]
    _, given, sur = T.get(1, ["", racine["given"], racine["surname"]])[:3]
    if plat(sur) != plat(racine["surname"]) or not proche(racine["given"], given):
        if not proche(sur, racine["surname"]) and "--autre-nom" not in sys.argv:
            sys.exit(f"Arrêt, rien n'est écrit : le Sosa {sosa} s'appelle {racine['given']} {racine['surname']} chez nous, {given} {sur} dans l'arbre.\n"
                     "Vérifier le numéro Sosa. Si c'est bien la même personne, relancer avec --autre-nom.")
        t = f"L'{titre[0].lower() + titre[1:]} l'appelle {given} {sur}."
        print("  nom de départ différent :", t)
        if t not in racine.get("note", ""):
            racine["note"] = (racine.get("note", "") + " " + t).strip()
    for k in sorted(T):
        _, given, sur, b, bp, d, dp = T[k][:7]
        b, d, genre = date(b), date(d), "Female" if k % 2 and k > 1 else "Male"
        if k > 1:
            e = qui.get(k // 2)
            if k // 2 in sautes or e and ecarte(e, given, sur, genre):
                sautes.add(k)
                print(f"  ignoré : {given} {sur} (écarté chez nous, ou ancêtre d'un écarté)")
                continue
            assert e, f"{titre} : enfant absent pour {k}"
            r = parent(e, genre, sur)
            if r and not proche(ID[r["person1"]].get("surname", ""), sur):
                p = ID[r["person1"]]
                print(f"  nom différent : nous {p['given']} {p['surname']}, arbre {given} {sur}" + (" (lien vérifié : même personne)" if r["status"] == "proven" else " (autre parent possible)"))
                if r["status"] != "proven":
                    r = None                              # un second candidat, à départager par un acte
            if r:
                p = ID[r["person1"]]
                if r["status"] != "proven" and src not in r["sources"]:
                    r["sources"].append(src)
            else:
                p = connu(given, sur, genre, b, d)
                if p:
                    bilan["réutilisées"] += 1
                else:
                    p = {"id": f"I{max(int(x['id'][1:]) for x in P) + 1}", "given": given, "surname": sur, "gender": genre, "sources": []}
                    P.append(p); ID[p["id"]] = p
                    bilan["personnes"] += 1
                R.append({"type": "ParentChild", "person1": p["id"], "person2": e, "status": "unverified", "sources": [src]})
                bilan["liens"] += 1
            qui[k] = p["id"]
        p = ID[qui[k]]
        if src not in p["sources"]:
            p["sources"].append(src)
        nom = f'{p["given"]} {p["surname"]}'
        completer(p, "Birth", b, bp, src, nom)
        completer(p, "Death", d, dp, src, nom)
    for k in T:
        if k % 2 == 0 and k in qui and k + 1 in qui:
            c = couple(qui[k], qui[k + 1])
            completer(c, "Marriage", date(T[k][7]), T[k][8], src, f"couple {T[k][2]} et {T[k + 1][2]}")
    if confiance:
        assert confiance in NIVEAUX and criteres, f"{titre}, Sosa {sosa} : confiance ou critères absents"
        if not raccord(qui[1], src, confiance, criteres):
            recherche(qui[1], titre, "Personne trouvée, parents non donnés. " + criteres)


def vraisemblance():
    """Signale dans la note les dates qui se contredisent, pour les liens pas encore vérifiés."""
    for r in R:
        a, b = ID[r["person1"]], ID[r["person2"]]
        if r["type"] != "ParentChild" or r["status"] != "unverified":
            continue
        na, ne, da = annee(valeur(a, "Birth")), annee(valeur(b, "Birth")), annee(valeur(a, "Death"))
        pb = None
        if na and ne and ne - na < 14: pb = f"{ne - na} ans à la naissance de l'enfant {b['given']}"
        elif na and ne and a["gender"] == "Female" and ne - na > 52: pb = f"{ne - na} ans à la naissance de l'enfant {b['given']}"
        elif da and ne and re.match(r"\d|avant", valeur(a, "Death")) and ne - da > (a["gender"] == "Male"): pb = f"mort avant la naissance de l'enfant {b['given']}"
        if pb and pb not in a.get("note", ""):
            a["note"] = (a.get("note", "") + f" Dates peu crédibles : {pb}.").strip()
            print("  peu crédible :", a["given"], a["surname"], pb)


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1].startswith("-"):
        sys.exit(__doc__)
    texte = Path(sys.argv[1]).read_text("utf-8")
    for l in texte.split("\n"):
        if l.strip() and not (re.match(r"# \d+( \| [^|]+){1}( \| [^|]*){1}( \| (high|medium|low) \| .+)?$|! \d+ \| .+ \| .+$", l) or re.match(r"\d+(\|[^|]*){2,8}$", l)):
            sys.exit(f"Arrêt, rien n'est écrit : ligne mal formée\n    {l}\nLe format est décrit en tête de scripts/importer.py")
    for x in re.split(r"^(?=[#!] )", texte, flags=re.M):
        if x.startswith("! "):
            n, ou, resultat = (y.strip() for y in x[2:].split(" | ", 2))
            recherche(personne(int(n)), ou, resultat)
        elif x.startswith("# "):
            tete, *lignes = [l for l in x[2:].strip().split("\n") if l.strip()]
            n, *reste = (y.strip() for y in tete.split(" | ", 4))
            bloc(int(n), reste[0], reste[1], lignes, *reste[2:])
    vraisemblance()
    print("\nAjouts :", ", ".join(f"{v} {k}" for k, v in bilan.items()))
    if "--write" in sys.argv:
        for f, L in (("persons.json", P), ("relationships.json", R), ("sources.json", S)):
            (ROOT / "data" / f).write_text("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in L) + "\n]\n", "utf-8")
        print("Écrit. Lancer maintenant scripts/build.py")
    else:
        print("Essai seulement : ajouter --write pour écrire")
