#!/usr/bin/env python3
"""Lire et modifier data/ sans écrire de JSON à la main.

En ligne de commande :
    python3 scripts/saisir.py voir 12         # la fiche du Sosa 12 (ou I34) : dates, liens, sources, recherches
    python3 scripts/saisir.py a-prouver       # les liens pas encore prouvés, génération par génération
    python3 scripts/saisir.py a-chercher      # les bouts de branche : personnes sans parents connus
    python3 scripts/saisir.py bilan           # combien d'ancêtres trouvés et prouvés à chaque génération

Dans un petit script Python (lancé depuis la racine du dossier) :
    import sys; sys.path.insert(0, "scripts")
    from saisir import *

    s = source("Acte de mariage n° 12, Dijon, 4 mai 1861, AD21 2 E 239/450, vue 87", "https://…", lu=True)
    prouver(8, "pere", s); prouver(8, "mere", s)          # l'acte nomme les parents du Sosa 8 (le marié)
    prouver(9, "pere", s); prouver(9, "mere", s)          # et ceux du Sosa 9 (la mariée)
    mariage(8, 9, "4 mai 1861", "Dijon", s)
    fait(8, "naissance", "3 mars 1835", "Beaune", s)
    enregistrer()                                         # contrôle tout ; en cas d'erreur, rien n'est changé

Repasser sur un lien déjà prouvé : verifier(8, "I16", s, 4, 4, 1, "Ce qui a été relu, l'homonyme cherché et où.")

Une personne se désigne par son numéro Sosa (8) ou son identifiant ("I34").
"""
import json, signal, subprocess, sys
from datetime import date as jour
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import importer as m

ROOT, P, R, S, ID = m.ROOT, m.P, m.R, m.S, m.ID
FAITS = {"naissance": "Birth", "deces": "Death", "décès": "Death", "mariage": "Marriage"}
GENRES = {"H": "Male", "F": "Female"}
ORDRE = ["Birth", "Marriage", "Death"]
MOTS = {"Birth": "Naissance", "Marriage": "Mariage", "Death": "Décès"}


def stop(message):
    sys.exit(f"Arrêt, rien n'est enregistré : {message}")


def ident(x):
    """8 ou "8" → l'identifiant du Sosa 8 ; "I34" → "I34"."""
    if isinstance(x, str) and x.startswith("I"):
        if x not in ID: stop(f"{x} : personne inconnue")
        return x
    if not str(x).isdigit(): stop(f"« {x} » : donner un numéro Sosa (8) ou un identifiant (I34)")
    return m.personne(int(x))


def nom(x):
    p = ID[ident(x)]
    return f'{p.get("usage") or p.get("given") or "?"} {p.get("surname") or "?"}'


# ---------- Écrire

def source(titre, lien="", lu=False, type="record"):
    """type : record (acte), index (relevé, base), tree (arbre publié), website (autre, dont un témoignage).
    lu=True seulement si l'image de l'acte, ou la page du site, a été lue. Interdit pour index et tree."""
    if type not in ("record", "index", "tree", "website"): stop(f"type de source inconnu « {type} »")
    if lu and type in ("index", "tree"): stop("un index ou un arbre ne compte jamais comme lu")
    s = next((s for s in S if s["title"] == titre and s["about"] == lien), None)
    if not s:
        s = {"id": f"S{max((int(x['id'][1:]) for x in S), default=0) + 1}", "type": type, "title": titre, "about": lien, "read": lu}
        S.append(s)
    s["read"] = s["read"] or lu
    return s["id"]


def _lue(src):
    if not src: return False
    s = next((s for s in S if s["id"] == src), None)
    if not s: stop(f"source inconnue « {src} » : la créer avec source(…)")
    return s["read"]


def _cite(i, s):
    l = ID[i].setdefault("sources", [])
    if s and s not in l:
        l.append(s)


def personne(prenoms, nom_, genre, vivant=False, usage=None, metier=None, src=None):
    """Crée une personne et rend son identifiant. genre : "H" ou "F"."""
    if genre not in GENRES: stop(f'genre « {genre} » : écrire "H" ou "F"')
    p = {"id": f"I{max(int(x['id'][1:]) for x in P) + 1}", "given": prenoms, "surname": nom_, "gender": GENRES[genre], "sources": []}
    if usage: p["usage"] = usage
    if vivant: p["living"] = True
    P.append(p); ID[p["id"]] = p
    _cite(p["id"], src)
    if metier: metier_(p["id"], metier, src)
    return p["id"]


def lier(parent, enfant, src=None, statut="unverified", confiance=None, criteres=None):
    """Ajoute un lien parent-enfant (ou complète celui qui existe)."""
    a, b = ident(parent), ident(enfant)
    _lue(src)
    if statut not in ("unverified", "proven", "challenged", "disproven"): stop(f"statut inconnu « {statut} »")
    if confiance and not (confiance in m.NIVEAUX and criteres): stop('confiance : "high", "medium" ou "low", avec criteres="…"')
    r = next((r for r in R if r["type"] == "ParentChild" and r["person1"] == a and r["person2"] == b), None)
    if not r:
        r = {"type": "ParentChild", "person1": a, "person2": b, "status": statut, "sources": []}
        R.append(r)
    if statut != "unverified" or r["status"] != "proven":
        r["status"] = statut
    if src and src not in r["sources"]: r["sources"].append(src)
    if confiance: r["confidence"], r["note"] = confiance, criteres
    _cite(a, src)
    return r


def verifier(parent, enfant, sources, lecture, identite, appui, commentaire, refute=False):
    """Note un contrôle d'un lien prouvé, l'acte relu en image ce jour-là (MODELE.md, « Les vérifications »).
    lecture et identite sur 4, appui sur 2. Sous 3 en lecture ou en identité, le lien repasse « à vérifier » ;
    refute=True, quand l'acte dit autre chose, l'écarte. Terminer par enregistrer()."""
    a, b = ident(parent), ident(enfant)
    r = next((r for r in R if r["type"] == "ParentChild" and r["person1"] == a and r["person2"] == b), None)
    if not r or not (r["status"] == "proven" or r.get("reviews")): stop(f"aucun lien prouvé entre {nom(a)} et {nom(b)}")
    srcs = [sources] if isinstance(sources, str) else list(sources)
    if not srcs or not all(_lue(s) for s in srcs): stop("une vérification cite au moins un acte, et seulement des actes lus")
    verdict = "refuted" if refute else "confirmed" if min(lecture, identite) >= 3 else "doubtful"
    r.setdefault("reviews", []).append({"date": jour.today().isoformat(), "sources": srcs, "reading": lecture, "identity": identite,
                                        "support": appui, "score": lecture + identite + appui, "result": verdict, "comment": commentaire})
    r["status"] = {"confirmed": "proven", "doubtful": "unverified", "refuted": "disproven"}[verdict]
    r["sources"] += [s for s in srcs if s not in r["sources"]]
    return verdict


def parent_de(enfant, qui):
    """L'identifiant du parent affiché ("pere" ou "mere"), ou None."""
    g = "Male" if qui in ("pere", "père") else "Female"
    l = [r for r in R if r["type"] == "ParentChild" and r["person2"] == ident(enfant) and r["status"] != "disproven" and ID[r["person1"]]["gender"] == g]
    return sorted(l, key=lambda r: r["status"] != "proven")[0]["person1"] if l else None


def prouver(enfant, qui, src):
    """Le lien vers le père ou la mère ("pere", "mere", ou un identifiant) est prouvé par cette source, lue par nous."""
    a = parent_de(enfant, qui) if qui in ("pere", "père", "mere", "mère") else ident(qui)
    if not a: stop(f"{nom(enfant)} n'a pas de {qui} dans les données : créer d'abord la personne, puis lier(…)")
    if not _lue(src): stop("cette source n'a pas été lue : impossible de prouver avec elle")
    _cite(ident(enfant), src)
    r = lier(a, enfant, src, "proven")
    if "confidence" in r:                                 # le raccord remonte d'un cran : les parents de ce parent en dépendent
        confiance, criteres = r.pop("confidence"), r.pop("note")
        for x in R:
            if x["type"] == "ParentChild" and x["person2"] == a and x["status"] == "unverified" and "confidence" not in x and set(x["sources"]) & set(r["sources"]):
                x["confidence"], x["note"] = confiance, criteres
    return r


def ecarter(parent, enfant, src, pourquoi):
    """Un acte contredit ce lien : on le garde, écarté, pour ne pas le réimporter."""
    r = lier(parent, enfant, src, "disproven")
    r.pop("confidence", None)
    r["note"] = pourquoi


def _poser(x, typ, date, lieu, src, statut):
    f = next((f for f in x.setdefault("facts", []) if f["type"] == typ), None)
    avant, perdu = f.get("date") if f else None, None
    if not f:
        f = {"type": typ}
        x["facts"].append(f)
    if f.get("status") == "proven" and statut != "proven":   # un arbre ou un index ne touche pas à ce qu'un acte a établi
        return date
    if avant and not date: date = avant
    vieilles = f.get("sources", []) if avant == date else []
    if not lieu and f.get("place"):
        if f.get("status") == "proven" or statut != "proven": lieu = f["place"]
        else: perdu = f["place"]
    f.clear()
    f.update({"type": typ, **({"date": date} if date else {}), **({"place": lieu} if lieu else {}), "status": statut,
              "sources": vieilles + [src] * bool(src and src not in vieilles)})
    x["facts"].sort(key=lambda f: ORDRE.index(f["type"]))
    if perdu:
        note(x.get("id") or x["person1"], f"{MOTS[typ]} à {perdu}, d'après un arbre ou un index : lieu à vérifier.")
    return avant


def fait(qui, quoi, date, lieu="", src=None, statut=None):
    """quoi : "naissance" ou "deces". Prouvé d'office si la source a été lue. Une ancienne date différente passe en note."""
    if FAITS.get(quoi) not in ("Birth", "Death"): stop(f'fait « {quoi} » : écrire "naissance" ou "deces" (un baptême se saisit en naissance, une sépulture en décès) ; pour un mariage, mariage(…)')
    i, typ = ident(qui), FAITS[quoi]
    lue = _lue(src)
    ancien = next((f for f in ID[i].get("facts", []) if f["type"] == typ), {})
    if ancien.get("status") == "proven" and not lue:
        if date and date != ancien.get("date"):
            titre = next((s["title"] for s in S if s["id"] == src), "une source non précisée")
            note(i, f"{MOTS[typ]} : {date} d'après {titre}, non lu.")
        print(f"{nom(i)}, {quoi} : déjà prouvé ({ancien.get('date')}), inchangé")
        _cite(i, src)
        return
    avant = _poser(ID[i], typ, date, lieu, src, statut or ("proven" if lue else "unverified"))
    if avant and date and avant != date:
        note(i, f"{MOTS[typ]} : {avant} d'après la source précédente.")
        print(f"{nom(i)}, {quoi} : {avant} remplacé par {date} (ancienne valeur gardée en note)")
    _cite(i, src)


def mariage(a, b, date, lieu="", src=None, statut=None):
    lue = _lue(src)
    avant = _poser(m.couple(ident(a), ident(b)), "Marriage", date, lieu, src, statut or ("proven" if lue else "unverified"))
    if avant and date and avant != date:
        note(a, f"Mariage : {avant} d'après la source précédente.")
    _cite(ident(a), src); _cite(ident(b), src)


def metier_(qui, intitule, src=None):
    p = ID[ident(qui)]
    p["occupation"] = intitule
    if src: p["occupationSources"] = [src]


def note(qui, texte):
    p = ID[ident(qui)]
    if texte not in p.get("note", ""):
        p["note"] = (p.get("note", "") + " " + texte).strip()


def recherche(qui, ou, resultat):
    """Une recherche faite, surtout si elle n'a rien donné."""
    m.recherche(ident(qui), ou, resultat, jour.today().isoformat())


def enregistrer():
    """Écrit data/, lance build.py, et remet tout en place si le contrôle échoue."""
    fichiers = {"persons.json": P, "relationships.json": R, "sources.json": S}
    avant = {f: (ROOT / "data" / f).read_text("utf-8") for f in fichiers}
    for f, l in fichiers.items():
        (ROOT / "data" / f).write_text("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in l) + "\n]\n", "utf-8")
    x = subprocess.run([sys.executable, str(ROOT / "scripts/build.py")], capture_output=True, text=True)
    print(x.stdout + x.stderr)
    if x.returncode:
        for f, t in avant.items():
            (ROOT / "data" / f).write_text(t, "utf-8")
        sys.exit("Rien n'a été enregistré : corriger, puis relancer.")


# ---------- Lire

def ascendance():
    """Sosa → identifiant, en partant de la personne I1."""
    out, file = {1: "I1"}, [1]
    while file:
        n = file.pop(0)
        for k, qui in ((2 * n, "pere"), (2 * n + 1, "mere")):
            p = parent_de(out[n], qui)
            if p and p not in {out[k >> d] for d in range(1, k.bit_length())}:
                out[k] = p
                file.append(k)
    return out


def hypotheses(A):
    """Les Sosa qui reposent sur un lien « challenged », avec tout ce qui est au-dessus d'eux."""
    h = set()
    for n in sorted(A):
        if n > 1 and (n // 2 in h or _lien(A[n], A[n // 2])["status"] == "challenged"): h.add(n)
    return h


def _lien(p, e):
    return next(r for r in R if r["type"] == "ParentChild" and r["person1"] == p and r["person2"] == e)


def _vie(i):
    f = {x["type"]: x for x in ID[i].get("facts", [])}
    t = lambda k, s: f"{s} {f[k].get('date', '?')}{', ' + f[k]['place'] if f[k].get('place') else ''}{'' if f[k]['status'] == 'proven' else ' (à vérifier)'}" if k in f else ""
    return " ; ".join(x for x in (t("Birth", "o"), t("Death", "+")) if x)


def _mariage(a, b):
    c = next((r for r in R if r["type"] == "Couple" and {r["person1"], r["person2"]} == {a, b}), {})
    f = (c.get("facts") or [{}])[0]
    return ", ".join(x for x in (f.get("date"), f.get("place")) if x) or "date inconnue"


def voir(x):
    i = ident(x)
    p = ID[i]
    titres = {s["id"]: s for s in S}
    print(nom(i), f"({i})", "| vivant" if p.get("living") else "", "|", _vie(i))
    for k in ("given", "usage", "occupation", "note"):
        if p.get(k): print(f"  {k} : {p[k]}")
    for r in R:
        if i in (r["person1"], r["person2"]):
            o = r["person2"] if r["person1"] == i else r["person1"]
            quoi = "conjoint, mariage " + _mariage(i, o) if r["type"] == "Couple" else ("enfant" if r["person1"] == i else "parent") + f' [{r["status"]}{", raccord " + r["confidence"] if "confidence" in r else ""}]'
            print(f"  {quoi} : {nom(o)} ({o}) {_vie(o)} {', '.join(r.get('sources', []))} {r.get('note', '')}")
    for s in p.get("sources", []): print(f"  {s} [{titres[s]['type']}{', lu' if titres[s]['read'] else ''}] {titres[s]['title']} {titres[s]['about']}")
    for x in p.get("research", []): print(f"  recherche du {x['date']}, {x['where']} : {x['result']}")


def a_prouver(limite=40):
    """Le travail à faire, dans l'ordre : une génération après l'autre. Un mariage prouve les parents des deux époux."""
    A, k = ascendance(), 0
    hyp = hypotheses(A)
    for n in sorted(A):
        if n < 2 or ID[A[n // 2]].get("living") or _lien(A[n], A[n // 2])["status"] == "proven":
            continue
        g = n.bit_length() - 1
        e = n // 2
        couple = f"mariage {_mariage(A[e], A[e ^ 1])}" if e > 1 and e ^ 1 in A else "conjoint inconnu"
        r = "" if not ID[A[e]].get("research") else " (déjà cherché, voir la fiche)"
        r += " [hypothèse]" * (n in hyp)
        print(f"G{g}  Sosa {n} {nom(A[n])} -> {nom(A[e])} (Sosa {e}, {_vie(A[e])}) | {couple}{r}")
        k += 1
        if k == limite:
            print("…"); break
    if not k: print("Tous les liens connus sont prouvés. Continuer avec a-chercher.")


def a_chercher(limite=40):
    A, k = ascendance(), 0
    hyp = hypotheses(A)
    for n in sorted(A):
        if n in hyp: continue
        manque = [q for q, z in (("père", 2 * n), ("mère", 2 * n + 1)) if z not in A]
        if manque:
            print(f"Sosa {n} {nom(A[n])} ({_vie(A[n])}) : {' et '.join(manque)} à trouver" + (" (déjà cherché, voir la fiche)" if ID[A[n]].get("research") else ""))
            k += 1
            if k == limite:
                print("…"); break


def bilan():
    A = ascendance()
    G, hyp = {}, hypotheses(A)
    for n in sorted(A):
        if n > 1 and n not in hyp:
            ok = all(ID[A[k // 2]].get("living") or _lien(A[k], A[k // 2])["status"] == "proven" for k in (n >> d for d in range(n.bit_length() - 1)))
            t = G.setdefault(n.bit_length() - 1, [0, 0])
            t[0] += 1; t[1] += ok
    if hyp: print(f"(sans compter {len(hyp)} hypothèse{'s' * (len(hyp) > 1)})")
    for g, (t, ok) in G.items():
        print(f"Génération {g} (Sosa {2**g} à {2**(g+1)-1}) : {t} trouvés sur {2**g}, dont {ok} prouvés jusqu'en bas")


if __name__ == "__main__":
    if hasattr(signal, "SIGPIPE"): signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    c = {"voir": lambda: [voir(x) for x in sys.argv[2:]], "a-prouver": a_prouver, "a-chercher": a_chercher, "bilan": bilan}
    if len(sys.argv) < 2 or sys.argv[1] not in c:
        sys.exit(__doc__)
    c[sys.argv[1]]()
