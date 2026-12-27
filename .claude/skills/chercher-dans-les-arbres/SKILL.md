---
name: chercher-dans-les-arbres
description: Étape 1 de la recherche. Trouver sur Geneanet ou FamilySearch un arbre publié qui prolonge une branche, contrôler que c'est la bonne personne, importer son ascendance « à vérifier ».
---
# Chercher dans les arbres publiés

Des milliers de gens ont déjà publié leur arbre. Si l'un d'eux a le même ancêtre que nous, il donne d'un coup des dizaines
d'ancêtres, avec les dates et les communes où chercher les actes. **Rien de tout cela n'est une preuve** : les arbres
se recopient les uns les autres, erreurs comprises. Tout entre donc « à vérifier », même si l'arbre cite un acte.

## 1. Choisir par qui commencer
`python3 scripts/saisir.py a-chercher` donne les personnes sans parents connus, des plus proches aux plus lointaines.
Les prendre dans cet ordre. Les gens nés après 1920 environ sont rarement publiés : passer par leurs parents.

## 2. Chercher
Dans le Chrome de la personne, connectée à Geneanet (gestes du navigateur : fiche `prouver-par-les-actes`, « Le navigateur »).
```
https://www.geneanet.org/fonds/individus/?go=1&nom=<nom>&prenom=<prenom>&place__0__=<commune>&size=50&sources__arbres=1
```
- Trop de résultats : préciser la commune. Aucun : enlever la commune, le prénom, essayer d'autres orthographes.
- Chercher aussi l'**enfant** ou le **conjoint** : ils sont parfois plus faciles à trouver que la personne.
- Les liens utiles pointent vers `gw.geneanet.org/<arbre>?…`. Ouvrir deux ou trois arbres et les comparer.
- La recherche par conjoint demande un abonnement : s'en passer.
- FamilySearch a aussi un arbre commun (« Family Tree », « Find ») : même prudence.

## 3. Vérifier que c'est la bonne personne : le raccord
C'est le moment où l'on se trompe. Dans une même commune, deux hommes du même nom et du même âge sont **courants**.
Comparer dans l'arbre : le conjoint, les enfants et leurs dates, les dates et lieux, les parents déjà connus chez nous.

| Confiance | Quand |
|---|---|
| `high` | même conjoint **et** au moins une date exacte (jour, mois, année) identique, pour la personne ou l'enfant déjà connu |
| `medium` | même conjoint, même commune, dates compatibles mais pas identiques |
| `low` | seulement les noms et le secteur, ou une contradiction non expliquée |
| pas de raccord | le couple ne concorde pas : ne rien importer, noter la recherche |

Écrire ce qui concorde **et** ce qui ne concorde pas. Plusieurs arbres d'accord ne comptent pas pour plusieurs preuves.

## 4. Relever l'ascendance
Depuis la fiche dans l'arbre, garder `n=`, `p=` et `oc=` (`oc` distingue les homonymes) et ouvrir le tableau :
```
https://gw.geneanet.org/<arbre>?lang=fr&n=<nom>&p=<prenom>&oc=<oc>&m=A&t=Z&v=10&num=on&birth=on&birth_place=on&marr=on&marr_date=on&marr_place=on&death=on&death_place=on&gen=1&ns=1
```
Il donne 10 générations, chaque ancêtre avec son numéro **dans ce tableau** : 1 = la personne ouverte, 2 son père, 3 sa mère,
4 et 5 les parents du 2… Lire le tableau en texte (`get_page_text`). « Personne masquée » ou « Privé » = sans doute
vivant : ne pas écrire sa ligne. Pas de ligne non plus pour un inconnu (« ? ? ») : ses propres ancêtres sont alors laissés de côté.

## 5. Importer
Écrire un fichier `imports/AAAA-MM-JJ-sujet.txt`. Un bloc par arbre :
```
# 8 | Arbre dupontfamille | https://gw.geneanet.org/dupontfamille?lang=fr&n=delaforet&p=jules&oc=0 | high | Concorde : naissance le 3 mars 1835, épouse Berthe Orsenne, fils Isidore né en 1861. Ne concorde pas : rien.
1|Jules|Delaforêt|03/03/1835|Beaune|12/11/1899|Dijon||
2|Octave|Delaforêt|v1805|Beaune|<1861||11/01/1830|Beaune
3|Irma|Lormeau|14/02/1809|Meursault||||
! 9 | Geneanet, arbres | Berthe Orsenne : six résultats, aucun avec ce mari. Variantes Orsene et Horsenne essayées.
```
- Après `#` : le numéro Sosa **chez nous** de la personne ouverte (ici 8), le titre, le lien, la confiance, les critères.
- Puis `rang|prénoms|nom|naissance|lieu|décès|lieu|mariage|lieu`, le rang étant celui du tableau (1, 2, 3…).
- Dates `jj/mm/aaaa`, `mm/aaaa` ou `aaaa`, précédées de `v` (vers), `<` (avant), `>` (après). Vide si inconnu.
- Le mariage des parents va sur la ligne du **père** (rangs 2, 4, 6…). Celui du rang 1 est ignoré : le saisir avec `mariage(…)`.
- Lieu : la commune, avec le hameau devant s'il est donné (« La Combe, Beaune »).
- `!` note une recherche sans résultat.

`python3 scripts/importer.py imports/….txt` montre ce qui serait ajouté et les écarts. Les lire. Puis ajouter `--write`, et
lancer `python3 scripts/build.py`. Le script ne remplace jamais une valeur existante ni un lien
prouvé, et ne reprend pas un parent déjà écarté. Si le nom de départ diffère du nôtre, il s'arrête : vérifier le numéro Sosa.

S'arrêter avant une branche qui devient noble (« de X », « écuyer ») et la signaler : ces lignées sont souvent
inventées (fiche `lignees-anciennes`).

## 6. Après
Dire combien de personnes ont été ajoutées et avec quelle confiance, puis passer à la branche suivante. Quand chaque
branche a été tentée, passer aux preuves (fiche `prouver-par-les-actes`).

**Un GEDCOM fourni par la famille** : le convertir dans ce même format avec un petit script (titre « GEDCOM de … », lien vide :
`# 1 | GEDCOM de Camille |  | high | Son propre arbre`). Le rang 1 est alors la personne de départ. Confiance `high` si c'est
son propre arbre, mais toujours « à vérifier ».
