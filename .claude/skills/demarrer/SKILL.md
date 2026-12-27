---
name: demarrer
description: À suivre quand l'arbre est vide (data/persons.json contient « Prénom Nom ») ou quand la personne dit qu'elle commence. Vérifie les outils, interroge la personne, crée les premières fiches.
---
# Démarrer un arbre

But de la séance : les fiches de la personne, de ses parents, de ses grands-parents, et si possible de ses
arrière-grands-parents ; une première page à regarder ; un plan pour la suite.

## 1. Les outils
- `python3 --version` (Windows : `py --version`). Absent : aider à l'installer (python.org). `scripts/actes.py` demande aussi
  Pillow (`pip install pillow`). Au premier `fonds.py`, internet est nécessaire.
- Les outils du navigateur (`mcp__claude-in-chrome__…`). Absents : renvoyer à l'étape 3 du README (extension, puis
  connecteur « Claude in Chrome » dans l'application ; dans un terminal, `claude --chrome` ou `/chrome`).
  On peut commencer l'interview sans.

## 2. L'interview
D'abord les trois choix de CLAUDE.md (langue, pays, vivants), en termes simples.
Une ou deux questions par message. S'arrêter dès que la personne ne sait plus : ce qui manque se trouvera.
Demander quelques repères précis (commune, année, actes, noms des arrière-grands-parents), mais commencer avec ce qu'il y a
et redemander ce qui manque au moment où la recherche en a besoin.
1. Son prénom, son nom ; ses parents : nom (de naissance pour les femmes), année et commune de naissance ; vivants ?
2. Les quatre grands-parents : pareil, avec la date et la commune de décès, même vagues. Puis les arrière-grands-parents.
3. Les papiers à la maison : livret de famille (le plus utile), actes, faire-part, photos annotées, livret
   militaire, médailles, tombes. Une photo d'un livret de famille se lit directement.
4. Un arbre déjà fait ? Demander l'export GEDCOM, ou le lien.
5. D'où vient la famille ? Hors de France, lire la fiche `autres-pays` avant de chercher.
6. Ce qui l'intéresse : remonter loin, les cousins, les guerres, les métiers, une légende familiale à vérifier.

## 3. Créer les fiches
La personne de départ existe déjà : c'est `I1` dans `data/persons.json`. Y mettre son prénom, son nom et son genre
(`Male` ou `Female`) à la main. Pour les autres, un petit script (à écrire hors du dossier, ou à supprimer après) :

```python
import sys; sys.path.insert(0, "scripts")
from saisir import *
t = source("Témoignage de Camille, 3 janvier 2027", type="website", lu=True)   # parents et grands-parents : sa parole fait foi
pere = personne("Basile", "Delaforêt", "H", vivant=True); lier(pere, "I1", t, "proven")
fait(pere, "naissance", "1970", "Dijon", t)
gp = personne("Émile", "Delaforêt", "H"); lier(gp, pere, t, "proven")
fait(gp, "naissance", "vers 1940", "Vannes", t); fait(gp, "deces", "2013", "Vannes", t)
enregistrer()
```
- **Arrière-grands-parents et au-delà** : témoignage non lu (`lu` absent), liens « à vérifier » jusqu'à l'acte.
- **Vivant** : `vivant=True`, et rien d'autre que le nom, l'année et la commune de naissance. Les liens d'une personne
  vivante avec ses parents n'ont pas besoin d'acte.
- Un livret de famille ou un acte photographié par la famille est une vraie source : `source(…, lu=True)`.
- Dates et lieux : voir le format dans `MODELE.md`, qu'il faut avoir lu avant de saisir.

## 4. Les lieux et les pages
Le build signale les communes absentes de `data/places.json` : les ajouter avec leur position (l'API
`https://geo.api.gouv.fr/communes?nom=…&fields=nom,centre,departement` les donne pour la France). Puis
`python3 scripts/fonds.py` pour le fond de carte, et montrer les pages (fiche `pages-et-publication`).

## 5. Les comptes
Expliquer à quoi sert chaque site, demander l'accord, donner le lien. La personne s'inscrit et se connecte elle-même
dans son Chrome.
- **Geneanet** (geneanet.org), compte gratuit : arbres publiés et registres numérisés. L'abonnement n'est pas nécessaire.
- **FamilySearch** (familysearch.org), gratuit : registres du monde entier, en partie indexés.
- **Archives départementales** : en général sans compte ; un site par département.

## 6. La suite
Créer `NOTES.md` (modèle dans CLAUDE.md), puis enchaîner sur `chercher-dans-les-arbres` sans attendre, en
commençant par les grands-parents ou arrière-grands-parents morts depuis longtemps : ils sont dans plus d'arbres publiés.
Dire à la personne ce qu'on va faire et ce qu'elle verra.
