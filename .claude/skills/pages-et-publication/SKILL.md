---
name: pages-et-publication
description: Montrer l'arbre en pages web (éventail, arbre, carte, métiers), exporter en GEDCOM, publier ou partager sans exposer les vivants.
---
# Voir et partager l'arbre

## Générer et regarder
1. `python3 scripts/build.py` : contrôle les données, écrit `data/arbre.ged` et les données des pages.
2. `python3 scripts/fonds.py` : dessine les fonds de carte. À lancer la première fois, puis à chaque nouveau pays ou
   département. Demande internet.
3. `python3 -m http.server -d site/explorateur` (en arrière-plan), puis ouvrir http://localhost:8000. Ouvrir le fichier
   d'un double-clic ne marche pas.

Quatre onglets : **Éventail** (cliquer un ancêtre le met au centre ; la roue crantée choisit la forme et la couleur :
géographie par défaut, preuve, siècle, métier, longévité, branche, année de naissance ; « + » déplie la légende), **Arbre** (avec les cousins), **Carte** (par année), **Métiers** (par année).

## Les petits pays (couleur Géographie)
Sans rien faire, une couleur par département ou région. Si la personne veut distinguer des pays plus petits (vallée, ancien
pays, canton), les écrire dans `data/pays.json` (format dans `MODELE.md`), avec elle : ne pas inventer de découpage.

## Messages du build
- « Communes à ranger dans data/pays.json » : les ajouter à un petit pays de leur région.
- « Lieux absents de places.json » : ajouter ces communes, puis relancer.
- « Intitulés absents de occupations.json » : ajouter le mot dans `terms` du métier qui convient, ou créer un métier dans la
  famille (`group`) la plus proche : soldat, marin, prêtre vont dans « Loi, charges et rentes », mineur dans « Bras loués ». Ne pas modifier la fiche de la personne.
- « Bouts de branche prouvés où rien n'a encore été cherché » : ne concerne que les lignées déjà prouvées. La liste complète est
  donnée par `python3 scripts/saisir.py a-chercher`.
- « Données refusées » : la liste dit quoi corriger.

## Publier sur claude.ai (accord demandé une fois, puis après chaque build)
Publier `site/explorateur/` comme artifact **privé** : `index.html`, tous les `.js`, tous les `.json`, et le dossier
`actes/` s'il existe. La première fois, noter l'adresse de
l'artifact dans `NOTES.md`. Ensuite, toujours republier sur ce même artifact (ne jamais en créer un second), en n'envoyant que les
fichiers changés (en général les `.json`). **Jamais de partage public.** La page `site/quetes/`, si elle sert, suit la même règle.

## Avant de partager le lien
Prévenir la personne, qui décide :
- la page montre ses **ascendants vivants** (nom, année et commune de naissance) et son prénom ;
- les **images d'actes** sont soumises aux conditions de réutilisation de chaque service d'archives.

Pour cacher les vivants : vider `vivants` dans la copie publiée de `site/explorateur/config.json` casserait l'arbre au-dessus
d'eux ; remplacer plutôt leurs prénoms par « Père », « Mère », et enlever année et commune.

## Autre logiciel
`data/arbre.ged` s'importe dans Geneanet, Gramps, MacFamilyTree, etc. Le statut de preuve est aussi écrit en note, car beaucoup de
logiciels ignorent le champ prévu. **Avant de l'envoyer où que ce soit**, regarder les personnes vivantes qu'il contient
(leur prénom y est suivi de « (vivant) ») et demander l'accord.

## Modifier l'onglet Arbre
`arbre.js` est généré depuis `scripts/arbre/` : `cd scripts/arbre && npm install && npm run build` (demande Node.js).
