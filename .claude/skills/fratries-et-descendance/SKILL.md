---
name: fratries-et-descendance
description: Trouver les frères et sœurs des ancêtres, puis leurs enfants et petits-enfants (oncles, cousins, cousins éloignés). À lancer quand la personne demande ses cousins ou veut élargir l'arbre.
---
# Frères, sœurs et cousins

Partir du couple d'ancêtres le plus proche et s'éloigner : tous ses enfants, puis leurs enfants, puis le couple suivant.

## Où chercher, du plus rentable au moins rentable
1. **Liste de descendance d'un arbre Geneanet** qui contient le couple :
   `https://gw.geneanet.org/<arbre>?lang=fr&n=<nom>&p=<prenom>&oc=<oc>&m=D&t=I&v=7&num=on&birth=on&birth_place=on&marr=on&marr_date=on&marr_place=on&death=on&death_place=on`
2. **Recensements** : le foyer complet, avec âge et lieu de naissance de chacun. Index national des recensements français
   (1836-1936, automatique, avec des erreurs) : `https://francearchives.gouv.fr/fr/basedenoms`.
3. **Tables décennales des naissances** des communes où le couple a vécu : elles trouvent les enfants morts jeunes, que
   personne n'a publiés.
4. **Fichier Insee** des décès depuis 1970 (`https://deces.matchid.io`) : pour suivre les générations récentes.
5. **La famille** : c'est la meilleure source après 1930. Préparer une liste de questions courtes.

## Règles
- Même rigueur que pour un ancêtre : conjoint, parents, commune, dates. Un rapprochement fait sur un nom et un âge dans le
  fichier Insee est au mieux `confiance="low"`.
- **Vivants.** Une personne née il y a moins de 110 ans et sans décès connu peut être vivante. Demander l'accord de la personne
  avant de la chercher en ligne, ne noter que nom, année et commune (`vivant=True`), et ne jamais la publier.
- Avant d'ajouter quelqu'un, vérifier qu'il n'y est pas déjà, sans tenir compte des accents, des tirets ni de l'ordre des prénoms.

## Saisir
Un frère est une personne comme une autre, reliée aux **deux** parents (I57 et I58 sont ici les parents) :
```python
f = personne("Léonard", "Delaforêt", "H", src=s); lier("I57", f, s); lier("I58", f, s)
```
L'onglet Arbre montre les cousins avec le bouton « Cousins », seulement s'ils sont sûrement morts. Exception voulue par la
personne : ajouter l'identifiant dans `data/config.json`, `montrer_dans_l_arbre`.
