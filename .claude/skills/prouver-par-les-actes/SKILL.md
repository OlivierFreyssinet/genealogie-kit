---
name: prouver-par-les-actes
description: Étape 2 de la recherche. Trouver un acte (mariage, naissance, baptême, décès) dans les registres numérisés, le lire en image, et s'en servir pour prouver des liens parent-enfant et des dates.
---
# Prouver par les actes

## 1. Quoi prouver, dans quel ordre
`python3 scripts/saisir.py a-prouver` donne les liens à prouver, **génération par génération**. Finir une génération avant la
suivante : si un lien du bas est faux, tout ce qui est au-dessus est faux aussi. Un lien qui résiste est noté et repris plus tard.

**Chercher d'abord le mariage** du couple : il nomme en général les parents des deux époux. Un seul acte prouve
alors quatre liens. Exemple : le mariage des Sosa 8 et 9 prouve 16, 17, 18 et 19.

Ce que dit chaque acte français (à vérifier dans l'acte, il y a des exceptions) :
| Acte | Parents nommés ? | Autres informations |
|---|---|---|
| Mariage, depuis 1792 | oui, des deux époux | âges ou dates de naissance, métiers, parents vivants ou morts, témoins |
| Naissance, depuis 1792 | oui | en marge, parfois le mariage et le décès |
| Décès, depuis 1792 | souvent | âge, conjoint ; dates parfois approximatives |
| Mariage religieux, avant 1792 | souvent, surtout au XVIIIe siècle | veuvage, paroisse d'origine, parenté |
| Baptême, avant 1792 | oui | parrain et marraine, souvent de la famille |
| Sépulture, avant 1792 | rarement | âge, conjoint |

Un remariage nomme souvent l'ancien conjoint au lieu des parents : chercher alors le premier mariage.

## 2. Trouver la date
Si un arbre donne la date, aller droit au registre. Sinon :
- **Tables décennales** : index par nom, tous les dix ans depuis 1792, une série par type d'acte.
- **Table annuelle** : souvent à la fin de chaque année du registre.
- **Tables des successions et absences** (Archives départementales) : date de décès, âge, conjoint, héritiers.
- **FamilySearch**, recherche par nom, puis ouvrir l'image :
  `https://www.familysearch.org/en/search/record/results?q.surname=…&q.givenName=…&q.spouseSurname=…&q.anyPlace=…`
- **Fichier Insee**, décès depuis 1970 : `https://deces.matchid.io`. Date et lieu de naissance exacts : c'est la meilleure façon
  de passer d'un grand-parent à son acte de naissance. Source `website`, `lu=True` : il prouve les dates, pas les parents.
- **Recensements** (tous les cinq ans, 1836 à 1936 en général) : le foyer entier, avec âges et lieux de naissance.

État civil récent : naissances et mariages en ligne jusqu'à 1920-1925 environ selon les départements, décès souvent plus
loin. Au-delà, écrire à la mairie (fiche `quetes-et-courriers`).

## 3. Trouver le registre
- **Archives du département** : chercher « archives départementales <département> état civil en ligne ». Un site par
  département, gratuit. Choisir commune, type d'acte, années.
- **Geneanet, registres** : `https://www.geneanet.org/registres/fonds?type_periode=between&from=1855&to=1865&q=<commune>&size=50`
  puis `https://www.geneanet.org/registres/view/<registre>/<vue>`. Pratique : le numéro de vue est dans l'adresse. Tous les
  départements n'y sont pas.
- Un village a pu changer de nom ou dépendre d'une autre commune : chercher aussi les communes voisines.

Une **vue** est une photo du registre (souvent deux pages). Avancer **par dichotomie** : ouvrir le milieu, lire la date,
sauter en avant ou en arrière. Un registre de 300 vues se parcourt en six ou sept sauts.

## 4. Le navigateur
- Charger d'un coup les outils `mcp__claude-in-chrome__` : tabs_context_mcp, tabs_create_mcp, tabs_close_mcp, navigate, computer,
  browser_batch, get_page_text, javascript_tool. Travailler dans son propre onglet et le fermer à la fin.
- `navigate` seul, puis `browser_batch` avec une attente de 4 secondes et une capture : les visionneuses sont lentes.
- **Économie** : captures réduites (`scale` 0.4) pour se repérer, `zoom` sur l'acte seulement pour le lire. Environ six
  captures par acte ; au-delà, le noter et passer au suivant.
- `javascript_tool` coupe les longs résultats (environ 1 000 caractères) et peut bloquer ceux qui contiennent des adresses :
  préférer `get_page_text`, ou renvoyer des morceaux courts.
- Page de connexion ou captcha : demander à la personne de s'en occuper, ne pas contourner.

## 5. Lire l'acte
Un acte est **lu** si les noms des intéressés ont été déchiffrés sur l'image **et** qu'un second élément colle avec ce qu'on
sait : conjoint, parents, âge, hameau. Sinon, ce n'est pas une preuve.
- Relever : date, noms, âges, métiers, domiciles, parents, témoins et leur parenté, qui signe.
- **« feu », « feue », « défunt »** devant un nom : cette personne est morte avant l'acte (« avant 4 mai 1861 »).
- Comparer le nom écrit et les signatures. Recopier l'orthographe de l'acte ; mettre [?] après un mot douteux.
- Calendrier républicain (1793 à 1805) : convertir, et garder les deux dates dans le titre de la source.
- Si l'acte contredit l'arbre, **l'acte a raison**, à condition que ce soit bien la bonne personne.
- Un index ou un relevé tapé par quelqu'un se trompe souvent. Il sert à trouver l'image, jamais à prouver.

- **Lire la marge** : on y ajoute après coup le mariage, le décès, une rectification. La noter.

### Avant de dire « rien trouvé » : la recherche témoin
Chercher de la même façon (même site, même registre, mêmes filtres) quelqu'un qu'on **sait** présent. S'il ne sort pas non plus,
c'est la recherche qui ne marche pas (filtre, orthographe, registre incomplet) : elle ne prouve rien. Écrire le témoin dans le
résultat de `recherche(…)`.

## 6. Saisir
Exemple : le mariage de Jules Delaforêt (Sosa 8) et Berthe Orsenne (Sosa 9), qui nomme leurs quatre parents.
```python
import sys; sys.path.insert(0, "scripts")
from saisir import *
s = source("Acte de mariage n° 12, Dijon, 4 mai 1861, AD21 2 E 239/450, vue 87", "https://…/87", lu=True)
for epoux in (8, 9):
    prouver(epoux, "pere", s); prouver(epoux, "mere", s)
mariage(8, 9, "4 mai 1861", "Dijon", s)
fait(8, "naissance", "3 mars 1835", "Beaune", s)        # si l'acte le dit
fait(16, "deces", "avant 4 mai 1861", "", s)            # le père est dit « feu »
metier_(8, "Tonnelier", s)
enregistrer()
```
- Le parent n'existe pas encore : `x = personne("Octave", "Delaforêt", "H", src=s)`, puis `lier(x, 8, s, "proven")`.
- L'arbre avait un autre parent : `ecarter("I57", 8, s, "L'acte de 1861 nomme un autre père.")`, puis créer le bon et
  le lier. Vérifier aussi la mère : est-elle bien celle de l'acte ? Saisir le couple du vrai père et de la mère avec `mariage(…)`. Les
  ancêtres importés au-dessus du faux parent ne sont plus dans l'arbre : relancer la recherche au-dessus du vrai.
- L'acte ne donne pas le lieu : laisser `""`. Un lieu venu d'un arbre part alors en note, il n'est pas prouvé.
- Plusieurs actes qui, ensemble, ne laissent qu'une possibilité peuvent prouver un lien : expliquer le raisonnement en note.
- Rien trouvé : `recherche(8, "AD21, mariages de Dijon 1855-1865", "Tables lues, pas de Delaforêt.")`.

**Toujours garder le lien complet** de l'acte ou du registre, jamais la page d'accueil du site. Si le site n'a pas d'adresse
stable : l'identifiant du registre, le fichier et la page, assez pour que la personne retrouve l'acte seule.

Puis ajouter la transcription à `documents/SOURCES.md`. Après chaque génération : `python3 scripts/saisir.py bilan`.

**Le build refuse des dates impossibles** (enfant né après la mort de son parent, couple dont les vies ne se croisent pas) :
c'est presque toujours un homonyme. Chercher la bonne personne ou écarter le lien ; ne pas retoucher une date pour faire passer.

## 7. Garder l'image (facultatif)
Seulement si le site propose le téléchargement et que la personne est d'accord. `python3 scripts/actes.py cles` donne le nom à
donner à chaque fichier (`<clé>.jpg`, deuxième page `<clé>__2.jpg`), puis `python3 scripts/actes.py ajouter <dossier>`,
`python3 scripts/build.py`, `python3 scripts/actes.py site` (demande `pip install pillow`).

## 8. Aller plus vite avec des sous-agents
Quand il reste beaucoup d'actes datés à lire, donner à chaque sous-agent un lot de 5 à 10 (une zone, un site). Il ne connaît
rien du dossier : utiliser le texte de `consignes-sous-agent.md`, à côté de cette fiche. Lui cherche et rapporte ; toi seul saisis.

## 9. Repasser sur les liens prouvés
Quand la personne veut être sûre, ou avant de bâtir haut sur une lignée.
1. `python3 scripts/fragilite.py /tmp/fragilite.csv` classe les liens prouvés du plus fragile au plus solide, avec les raisons
   (un seul acte, conjoint non nommé, homonyme connu, doute déjà noté…). Ce classement dit par où commencer, il ne prouve rien.
2. Rouvrir l'acte **en image** (pas la transcription), chercher un homonyme, puis noter le résultat (barème dans `MODELE.md`) :
```python
verifier(8, "I16", "S12", 4, 3, 1, "Relu en image. Homonyme cherché dans les tables 1830-1840 de Dijon : aucun.")
enregistrer()
```
3. Le commentaire dit toujours si un homonyme a été cherché, et où. Un lien douteux repasse « à vérifier » : noter ce qui
   trancherait (quel acte, quel registre).
4. D'abord les liens les plus risqués de la lignée directe. Cela consomme beaucoup : le dire avant, et procéder par lots.

## 10. Vérifier notre fiabilité : la relecture à l'aveugle
De temps en temps (après un gros lot, ou avant de partager l'arbre), faire relire une dizaine d'actes tirés au sort.
1. `python3 scripts/relecture.py /tmp/relecture /tmp/cle.json 10` (changer le 4e nombre, la graine, pour un autre tirage).
2. Lancer un **lecteur neuf** (sous-agent) qui ne reçoit que le chemin de `/tmp/relecture` : ni la clé, ni le dépôt, ni un nom.
   Le modèle le plus fort pour les actes d'avant 1800.
3. Comparer avec la clé (un acte peut n'être qu'un appui pour un des liens listés) seulement quand tout est lu : **confirmé**, **détail à corriger** (orthographe, date), **illisible**, ou
   **autre personne**. Dans ce dernier cas, relire soi-même en agrandissant ; ne pas trancher au vote.
4. Noter dans `NOTES.md` la date, la graine et les chiffres. Plus d'un acte sur dix faux : resserrer la règle et refaire un tirage.
