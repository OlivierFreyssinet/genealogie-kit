#!/usr/bin/env python3
"""Relecture à l'aveugle : un lecteur neuf relit des actes tirés au sort, sans savoir ce qu'on y attend.

    python3 scripts/relecture.py DOSSIER_LECTEUR CLE.json [nombre] [graine]

DOSSIER_LECTEUR (vide, hors du dépôt) reçoit les images sous des noms neutres et questions.txt : c'est tout ce que le
lecteur voit. CLE.json, ailleurs, dit ce que l'arbre affirme. Comparer seulement quand tout est lu.
Il faut les images des actes (data/actes.json, voir actes.py).
"""
import json, random, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
lire = lambda f: json.loads((ROOT / "data" / f).read_text("utf-8"))


def main(dossier, cle, nombre="10", graine="1"):
    dossier, cle = Path(dossier).resolve(), Path(cle).resolve()
    if cle.is_relative_to(dossier) or dossier.is_relative_to(ROOT) or (dossier.exists() and any(dossier.iterdir())):
        sys.exit("Il faut un dossier vide hors du dépôt, et une clé hors de ce dossier.")
    P = {p["id"]: p for p in lire("persons.json")}
    S = {s["id"]: s for s in lire("sources.json")}
    A = lire("actes.json")
    nom = lambda i: f'{P[i].get("given", "")} {P[i].get("surname", "")}'.strip()
    liens = {}
    for r in lire("relationships.json"):
        if r["type"] == "ParentChild" and r["status"] == "proven" and not P[r["person2"]].get("living"):
            for s in r["sources"]:
                if S[s]["read"] and A.get(s) and all((ROOT / "documents/actes" / f).exists() for f in A[s]):
                    liens.setdefault(s, []).append(f'{nom(r["person1"])} est parent de {nom(r["person2"])}')
    if not liens:
        sys.exit("Aucun acte avec image ne prouve de lien.")
    tirage = random.Random(int(graine)).sample(sorted(liens), min(int(nombre), len(liens)))
    dossier.mkdir(parents=True, exist_ok=True)
    questions, reponses = [], {}
    for n, s in enumerate(tirage, 1):
        titre = S[s]["title"]
        genre = re.search(r"(?i)mariage|naissance|baptême|décès|sépulture", titre)
        quand = re.search(r"\d{1,2}(?:er)? [a-zéû]+ (\d{4})", titre) or re.search(r"\b(1[5-9]\d\d)\b", titre)
        images = []
        for k, f in enumerate(A[s], 1):
            images.append(f"test-{n:02d}-{k}{Path(f).suffix}")
            shutil.copyfile(ROOT / "documents/actes" / f, dossier / images[-1])
        questions.append(f"test-{n:02d} ({', '.join(images)}) : acte de {genre[0].lower() if genre else 'nature à dire'}"
                         f"{'' if not quand else ', daté du ' + quand[0] if ' ' in quand[0] else ' de ' + quand[0]}. Qui concerne-t-il, et qui sont les parents nommés ? "
                         "Recopie les noms comme ils sont écrits, [?] après un mot douteux.")
        reponses[f"test-{n:02d}"] = {"source": s, "titre": titre, "annee": quand and int(quand[1]), "attendu": liens[s]}
    (dossier / "questions.txt").write_text("\n".join(questions) + "\n", "utf-8")
    cle.write_text(json.dumps(reponses, ensure_ascii=False, indent=1) + "\n", "utf-8")
    anciens = sum(1 for r in reponses.values() if (r["annee"] or 0) < 1800)
    print(f"{len(tirage)} actes sur {len(liens)} tirés (graine {graine}), dont {anciens} d'avant 1800 (à lire avec le modèle le plus fort).")


if __name__ == "__main__":
    main(*sys.argv[1:]) if len(sys.argv) > 2 else sys.exit(__doc__)
