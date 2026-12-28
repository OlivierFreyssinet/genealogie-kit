# Le modèle de données

Tout l'arbre tient dans `data/`. Trois fichiers font référence : les **personnes**, les **relations** entre elles, les **sources**.
Le reste (numéros Sosa, pages, GEDCOM) est **calculé** par `scripts/build.py` : ne jamais le modifier à la main.
Les noms de champs suivent [GEDCOM X](https://github.com/FamilySearch/gedcomx), le modèle de FamilySearch.

```
persons.json        qui        I34 = Jules Delaforêt, né le…, mort le…
relationships.json  liens      I35 est le père de I34 [prouvé par S12]  ·  I34 et I36 se sont mariés le…
sources.json        preuves    S12 = acte de mariage n° 12, Dijon, 1861, lu
```

**L'idée centrale : le statut de preuve est porté par chaque lien et chaque date**, pas par la personne. On peut être sûr du
décès de quelqu'un et pas de son père.

Pour lire et écrire, passer par `scripts/saisir.py` plutôt que par le JSON (mode d'emploi en tête du fichier).
Chaque fichier contient **un objet par ligne**, pour que les changements se relisent facilement.

## `persons.json` : une liste de personnes
```json
{"id": "I34", "given": "Jules Octave", "usage": "Octave", "surname": "Delaforêt", "gender": "Male",
 "occupation": "Tonnelier", "occupationSources": ["S12"],
 "facts": [
   {"type": "Birth", "date": "3 mars 1835", "place": "La Combe, Beaune", "status": "proven", "sources": ["S12"]},
   {"type": "Death", "date": "vers 1899", "place": "Dijon", "status": "unverified", "sources": ["S7"]}],
 "note": "Signe « Delaforest ».",
 "sources": ["S7", "S12"],
 "research": [{"date": "2027-01-14", "where": "AD21, décès de Dijon 1895-1902", "result": "Tables lues, absent."}]}
```
| Champ | Obligatoire | Contenu |
|---|---|---|
| `id` | oui | `I` + un nombre, jamais réutilisé ni changé. **`I1` est la personne de départ** (celle dont on fait l'arbre) |
| `given` | oui | tous les prénoms de l'état civil. Inconnu : `""` |
| `surname` | oui | nom de naissance, y compris pour les femmes mariées. Inconnu : `""` |
| `gender` | oui | `"Male"` ou `"Female"` : décide qui est le père et qui est la mère |
| `usage` | non | prénom employé dans la vie, s'il diffère du premier. C'est lui qui s'affiche. Ne pas le deviner |
| `living` | non | `true` si la personne est ou peut être vivante. Alors : nom, année et commune de naissance seulement |
| `facts` | non | naissance et décès, voir « Un fait ». Au plus un de chaque |
| `occupation` | non | métiers en texte libre (« Meunier, puis cultivateur ») |
| `occupationSources` | non | d'où vient le métier. Sans source lue, il s'affiche « à vérifier » |
| `note` | non | tout ce qui aide : contradictions, orthographes, récit |
| `sources` | non | toutes les sources qui parlent de cette personne |
| `research` | non | recherches faites : `date` (`AAAA-MM-JJ`), `where`, `result`, les trois obligatoires |

## `relationships.json` : une liste de relations
**Parent et enfant.** Une relation par parent : un enfant avec père et mère a deux lignes.
```json
{"type": "ParentChild", "person1": "I35", "person2": "I34", "status": "proven", "sources": ["S12"]}
{"type": "ParentChild", "person1": "I40", "person2": "I35", "status": "unverified", "sources": ["S7"],
 "confidence": "medium", "note": "Concorde : épouse et paroisse. Ne concorde pas : naissance en 1803, 1805 dans l'acte."}
```
**Couple.** Mariés ou non ; l'ordre ne compte pas.
```json
{"type": "Couple", "person1": "I34", "person2": "I36",
 "facts": [{"type": "Marriage", "date": "4 mai 1861", "place": "Dijon", "status": "proven", "sources": ["S12"]}]}
```
| Champ | Obligatoire | Contenu |
|---|---|---|
| `type` | oui | `"ParentChild"` ou `"Couple"` |
| `person1`, `person2` | oui | identifiants. Pour `ParentChild` : **1 = le parent, 2 = l'enfant** |
| `status`, `sources` | `ParentChild` | voir « Le statut de preuve » |
| `confidence`, `note` | non | solidité d'un raccord à un arbre publié, et pourquoi (voir plus bas). `confidence` exige `note` |
| `facts` | non | `Couple` seulement : le mariage |
| `reviews` | non | `ParentChild` seulement : les contrôles d'un lien déjà prouvé (voir « Les vérifications ») |

Deux pères possibles : deux relations. Le prouvé s'affiche, sinon le premier de la liste ; l'autre est signalé sur la fiche.
Frères, sœurs et cousins sont des personnes ordinaires, reliées à leurs parents.

## Les vérifications
Repasser sur un lien déjà prouvé se note dans `reviews`, sur la relation `ParentChild` : une entrée par passage, la dernière
compte, on n'efface pas les autres. `saisir.py` le fait avec `verifier(…)`.
```json
"reviews": [{"date": "2026-03-04", "sources": ["S12"], "reading": 4, "identity": 4, "support": 1, "score": 9,
             "result": "confirmed", "comment": "Acte relu en image. Homonyme cherché dans les tables 1830-1840 : aucun."}]
```
`sources` : les actes **relus en image** ce jour-là. `score` est la somme des trois notes :

| Note | Question | Barème |
|---|---|---|
| `reading` sur 4 | L'acte dit-il que A est le parent de B ? | 4 : noms lus sans hésiter ; 3 : un mot douteux sans autre lecture plausible ; 2 : un nom vraiment incertain ; 0 : l'acte ne le dit pas |
| `identity` sur 4 | L'enfant de l'acte est-il bien notre ancêtre ? | 4 : établi par le conjoint, un autre acte ou une date exacte ; 3 : indices solides et aucun homonyme trouvé ; 2 : plausible seulement ; 0 : contredit |
| `support` sur 2 | Un autre acte lu, indépendant, dit-il la même chose ? | 2 : oui, il nomme le même parent ; 1 : il va dans le même sens (âge, témoin, hameau) ; 0 : rien |

`result` : `confirmed` (au moins 3 en lecture et en identité), `doubtful`, `refuted`. Un lien `doubtful` repasse en
`unverified`, un lien `refuted` en `disproven` ; leurs sources restent. Le build refuse le contraire.

## Un fait
`{"type": "Birth", "date": "3 mars 1835", "place": "La Combe, Beaune", "status": "proven", "sources": ["S12"]}`
- `type` : `Birth`, `Death` (sur une personne), `Marriage` (sur un couple). Un baptême sert de `Birth`, une sépulture de `Death` : le
  préciser en note.
- `date` ou `place` peuvent manquer. `status` et `sources` sont obligatoires (`[]` si aucune source).

**Dates**, toujours en toutes lettres et en français :
`3 mars 1835` · `1er mai 1652` · `mars 1835` · `1835` · `vers 1835` · `avant 1861` · `après 4 mai 1861`.
Rien d'autre : pas de `03/03/1835`, pas d'intervalle.

**Lieux** : `Commune` ou `Hameau, Commune`. À l'étranger, au choix `Bamberg` ou `Bamberg, Bavière (Allemagne)`. La commune (dernier
élément, ou avant-dernier s'il finit par un pays entre parenthèses) est à ajouter dans `places.json` ; le build liste celles qui manquent,
sans bloquer : la personne n'est alors pas sur la carte. Une commune « inconnue » est parfois une faute de frappe.

## `sources.json` : une liste de sources
```json
{"id": "S12", "type": "record", "title": "Acte de mariage n° 12, Dijon, 4 mai 1861, AD21 2 E 239/450, vue 87",
 "about": "https://archives.example/registre/87", "read": true}
```
| Champ | Contenu |
|---|---|
| `id` | `S` + un nombre |
| `type` | `record` : acte ou document original · `index` : table, relevé, base de noms · `tree` : arbre publié · `website` : autre (fichier Insee, notice, témoignage) |
| `title` | assez précis pour retrouver l'acte sans le lien : type, commune, date, service d'archives, cote, vue |
| `about` | lien direct vers la vue, ou `""` |
| `read` | `true` si **nous** avons lu l'image ou la page. Toujours `false` pour `index` et `tree` |

Un acte cité par un arbre mais pas encore lu : une source `record` avec `read: false`.

## Le statut de preuve
`status`, sur un lien parent-enfant et sur un fait :
| Valeur | Affiché | Sens |
|---|---|---|
| `unverified` | à vérifier | vient d'un arbre, d'un index ou d'un témoignage |
| `proven` | vérifié | une de ses `sources` a `read: true` **et le dit**. Le build refuse `proven` sans source lue |
| `challenged` | hypothèse | idée fragile ou contredite. Affichée, jamais comptée |
| `disproven` | écarté | faux. Gardé pour ne pas le réimporter, n'apparaît plus dans l'arbre |

Exception : les liens et la naissance d'une personne `living` se passent de source.

Dans les pages, un ancêtre est « **prouvé jusqu'à** » la personne de départ quand **tous** les liens entre eux sont `proven`.

**Parole de la famille.** Ce que la personne sait de ses parents et grands-parents est `proven`, avec une source
`website` « Témoignage de … » marquée `read: true`. Au-delà des grands-parents, il faut un acte.

## La confiance d'un raccord
Quand on reprend un arbre publié, tout dépend d'un point : la personne de départ est-elle la même des deux côtés ? Le premier lien non
prouvé au-dessus d'elle (une fois celui-ci prouvé, le suivant) porte donc `confidence` (`high`, `medium`, `low`) et les critères dans `note`. Le tout reste `unverified` :
la confiance dit s'il est raisonnable de chercher là, le statut dit si c'est prouvé.

## Les numéros Sosa
Calculés, jamais stockés. La personne de départ est 1 ; le père de *n* est 2*n*, sa mère 2*n* + 1.
Parents : 2-3. Grands-parents : 4-7. Arrière-grands-parents : 8-15. Puis 16-31, 32-63…
À partir de 2, un homme est pair, une femme impaire ; le conjoint de 8 est 9, leur enfant est 4. Un ancêtre présent dans deux branches a
deux numéros et un seul `id`.

## Les fichiers d'appui
- **`places.json`** : un objet dont chaque clé est une commune, telle qu'écrite dans les lieux.
  ```json
  "Dijon": {"name": "Dijon", "region": "Côte-d'Or", "pays": "France", "lat": 47.322, "lon": 5.041}
  ```
  `region` : le département en France, la région ailleurs. `pays` : en français ou en anglais, « France » si absent. Une ancienne
  paroisse peut avoir sa clé et le `name` de la commune actuelle. `name`, `region`, `lat` et `lon` sont obligatoires.
- **`pays.json`** (facultatif, `{}` au départ) : les **petits pays** d'une région, pour la couleur Géographie de l'éventail.
  `{"Côte-d'Or": {"Dijonnais": ["Dijon"], "Auxois": ["Semur-en-Auxois"]}}`. La première clé est la `region` de `places.json`,
  puis le nom du petit pays, puis ses communes (leur `name`). Sans ce fichier, ou pour une région qui n'y est pas, une couleur
  par région. Une région découpée dont une commune manque : le build la signale.
- **`occupations.json`** : `{"name": "Tonnelier", "group": "Bois, fer et pierre", "terms": ["tonnelier"], "note": "…"}`. Range les
  métiers par famille pour l'onglet Métiers. `terms` : les mots reconnus, en minuscules. `group` : Terre ;
  Moulin et table ; Fil et cuir ; Bois, fer et pierre ; Commerce ; Bras loués ; Loi, charges et rentes.
- **`actes.json`** : image de chaque source, `{"S12": ["a_3f….jpg"]}`. Rempli par `scripts/actes.py`.
- **`config.json`** : `montrer_dans_l_arbre`, identifiants de cousins à montrer bien que rien ne dise qu'ils sont morts ; `montrer_les_vivants` (`true` : les pages nomment tout le monde, à garder privées).

## Ce que le build produit
`data/arbre.ged` (GEDCOM 5.5.1), et dans `site/explorateur/` : `personnes.json`, `collateraux.json`, `carte.json`, `metiers.json`, `config.json`.

## Ce que le build refuse
Un champ manquant ou inconnu ; un identifiant en double ou inconnu ; pour une personne vivante, autre chose qu'une année et une
commune de naissance ; une date mal écrite ; un `status`, `type` ou `confidence` hors liste ; `proven` sans source lue ; un arbre ou un index
marqué lu ; `confidence` sans `note` ; une relation en double ; deux pères ou deux mères prouvés pour un même enfant ; une recherche incomplète ;
quelqu'un qui serait son propre ancêtre ; une vérification incomplète, mal notée ou contraire au statut du lien ; des dates impossibles (`scripts/chronologie.py` : enfant né après la mort de
son parent, couple dont les vies ne se croisent pas, parent de 10 ans…). Il avertit seulement pour l'improbable.

## Voir une famille complète
`exemple/data/` : une famille inventée, avec actes lus, arbre importé, raccord, parent écarté, hypothèse et recherche vide.

## Changer le modèle
Mettre à jour ensemble ce fichier, `scripts/build.py`, `scripts/saisir.py`, `scripts/importer.py` et `exemple/`.
