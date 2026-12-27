"""Contrôle des dates : l'impossible bloque le build, l'improbable avertit.

Chaque date devient un intervalle d'années : « vers » laisse 5 ans de jeu, « avant » et « après » en laissent 60.
On ne bloque que ce qui reste impossible dans la lecture la plus favorable ; on avertit quand les années écrites sont
surprenantes. Un lien « écarté » n'est pas contrôlé ; une hypothèse (« challenged ») avertit sans bloquer.
"""
import re

MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()


def lire_date(s):
    """« vers 1620 » → (préfixe, année, (année, mois, jour) si la date est complète)."""
    m = re.search(r"\b(1\d{3}|20\d{2})\b", s or "")
    if not m:
        return None
    pref = (re.match(r"(vers|avant|après)\b", s) or [""])[0]
    j = re.fullmatch(r"(\d+)(?:er)? ([a-zéû]+) (\d{4})", s)
    jour = (int(j[3]), MOIS.index(j[2]) + 1, int(j[1])) if j and j[2] in MOIS else None
    return pref, int(m[0]), jour


def bornes(d):
    pref, a, _ = d
    return {"": (a, a), "vers": (a - 5, a + 5), "avant": (a - 60, a), "après": (a, a + 60)}[pref]


def controler(P, relations, nom):
    """P : id → personne ; relations : la liste. Rend (impossibles, improbables), deux listes de phrases."""
    imp, avert = [], []

    def date(x, t):
        return next((d for f in x.get("facts", []) if f["type"] == t and (d := lire_date(f.get("date")))), None)

    def juger(impossible, improbable, texte, dur=True):
        if impossible and dur:
            imp.append(texte)
        elif impossible or improbable:
            avert.append(texte)

    qui = lambda i: f"{nom(i)} ({i})"
    for i, p in P.items():
        n, m = date(p, "Birth"), date(p, "Death")
        if n and m:
            (n0, n1), (m0, m1) = bornes(n), bornes(m)
            avant = m1 < n0 or bool(n[2] and m[2] and m[2] < n[2])
            juger(avant or m0 - n1 > 115, m[1] - n[1] > 100, f"{qui(i)} : né en {n[1]}, mort en {m[1]}")
    for r in relations:
        a, b = r["person1"], r["person2"]
        if a not in P or b not in P:
            continue
        if r["type"] == "ParentChild":
            if r["status"] == "disproven":
                continue
            dur, mere = r["status"] != "challenged", P[a]["gender"] == "Female"
            ne, pn, pm = date(P[b], "Birth"), date(P[a], "Birth"), date(P[a], "Death")
            fin = date(P[b], "Death")
            if fin and pm:                                # même sans date de naissance de l'enfant
                juger(bornes(fin)[0] > bornes(pm)[1] + 116, False,
                      f"{qui(b)} mort en {fin[1]}, plus d'un siècle après son parent {qui(a)}, mort en {pm[1]}", dur)
            if ne and pn:
                (e0, e1), (p0, p1), age = bornes(ne), bornes(pn), ne[1] - pn[1]
                juger(e1 - p0 < 11 or e0 - p1 > (60 if mere else 90), age < 16 or age > (48 if mere else 65),
                      f"{qui(a)} a {age} ans à la naissance de {qui(b)}", dur)
            if ne and pm:
                (e0, e1), (m0, m1) = bornes(ne), bornes(pm)
                apres = e0 > m1 + (0 if mere else 1)
                if ne[2] and pm[2]:                       # deux dates complètes : au jour près (9 mois pour le père)
                    (ay, mo, j) = pm[2]
                    apres = apres or ne[2] > ((ay, mo, j) if mere else (ay + 1, mo, j))
                juger(apres, pm[0] != "après" and ne[1] > pm[1] + (0 if mere else 1),
                      f"{qui(b)} né en {ne[1]}, après la mort de son parent {qui(a)} en {pm[1]}", dur)
        else:
            for x, y in ((a, b), (b, a)):                 # deux vies qui ne se croisent pas
                m, n = date(P[x], "Death"), date(P[y], "Birth")
                if m and n:
                    juger(bornes(n)[0] > bornes(m)[1], False,
                          f"couple impossible : {qui(x)} mort en {m[1]}, avant la naissance de {qui(y)} en {n[1]}")
            for f in r.get("facts", []):
                mar = lire_date(f.get("date")) if f["type"] == "Marriage" else None
                if not mar:
                    continue
                (x0, x1) = bornes(mar)
                for i in (a, b):
                    n, m = date(P[i], "Birth"), date(P[i], "Death")
                    if n:
                        juger(x1 - bornes(n)[0] < 10, mar[1] - n[1] < 15,
                              f"{qui(i)} né en {n[1]}, marié en {mar[1]}")
                    if m:
                        juger(x0 > bornes(m)[1], m[0] != "après" and mar[1] > m[1], f"{qui(i)} mort en {m[1]}, marié en {mar[1]}")
    enfants = {}
    for r in relations:
        if r["type"] == "ParentChild" and r["status"] in ("proven", "unverified") and r["person1"] in P and r["person2"] in P:
            n = date(P[r["person2"]], "Birth")
            if n:
                enfants.setdefault(r["person1"], []).append(n)
    for i, l in enfants.items():                          # utile quand le parent n'a pas de date
        ages = [n[1] for n in l]
        mere = P[i]["gender"] == "Female"
        juger(max(bornes(n)[0] for n in l) - min(bornes(n)[1] for n in l) > (48 if mere else 80),
              max(ages) - min(ages) > (30 if mere else 50),
              f"{qui(i)} a des enfants nés de {min(ages)} à {max(ages)}")
    return imp, avert


if __name__ == "__main__":                                # la liste complète : python3 scripts/chronologie.py
    import json, sys
    from pathlib import Path
    lire = lambda f: json.loads((Path(__file__).resolve().parent.parent / "data" / f).read_text("utf-8"))
    P = {p["id"]: p for p in lire("persons.json")}
    imp, avert = controler(P, lire("relationships.json"),
                           lambda i: f'{P[i].get("given") or "?"} {P[i].get("surname") or "?"}')
    print(f"{len(imp)} impossibles, {len(avert)} improbables")
    print("\n".join([f"IMPOSSIBLE  {x}" for x in imp] + [f"à regarder  {x}" for x in avert]))
    sys.exit(1 if imp else 0)
