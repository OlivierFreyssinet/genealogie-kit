---
name: autres-pays
description: Chercher des ancêtres hors de France (Allemagne, Suisse, Autriche, Tchéquie, Russie et ex-URSS, Maroc, et méthode pour tout autre pays). À lire avant toute recherche dans un pays étranger.
---
# Ancêtres hors de France

La méthode ne change pas (arbres publiés, puis actes, génération par génération). Les sources, si. Les indications ci-dessous sont
des points de départ : **vérifier en ligne** ce qui existe aujourd'hui pour la région et la confession précises.

Pour une liste de sites par pays : fiche `annuaire-de-sources`.

## Pour n'importe quel pays
1. Trouver le **village exact** : sans lui, presque rien n'est possible. Papiers de naturalisation, livret de famille, dos de
   photos, registres d'immigration, acte de mariage ou de décès en France.
2. Répondre à quatre questions : quand commence l'état civil ? qui tenait les registres avant (Église, communauté, notaire) ? où
   sont-ils aujourd'hui ? sont-ils en ligne ?
3. Regarder le **catalogue FamilySearch par lieu** (`https://www.familysearch.org/en/search/catalog`) : beaucoup de registres y sont
   en images sans être indexés. Puis son wiki, un guide par pays.
4. Noter les réponses dans `NOTES.md`.
5. **Lire les conditions d'usage du site avant de s'en servir** : certains interdisent la lecture automatisée ou la copie
   d'images. Alors la personne feuillette elle-même et envoie ses captures, ou on ne garde que le lien.

Garder l'orthographe d'origine (et l'alphabet d'origine), chercher aussi les graphies anciennes. Le nom peut varier d'un acte à l'autre.

## Allemagne
État civil (Standesamt) partout depuis 1876, plus tôt en Prusse (1874) et sur la rive gauche du Rhin (époque française).
Avant : registres paroissiaux. **Matricula** (`https://data.matricula-online.eu`, gratuit, surtout catholique, aussi l'Autriche),
dont les conditions (clause 7, lues le 28 décembre 2026) interdisent la récupération automatisée ou systématique, agents IA
compris : ne pas y ouvrir de registre, donner à la personne la page à consulter elle-même.
**Archion** (`https://www.archion.de`, payant, protestant). Écriture gothique : lire les captures avec le modèle le plus fort.

**Archion** interdit la lecture automatisée (vérifier ses conditions) : la personne feuillette, Claude lit ses captures.
Depuis 1874-1876, l'état civil se demande par mail au Standesamt ou aux archives : demander d'abord si l'acte existe et son prix.

## Tchéquie (Bohême, Moravie)
Registres paroissiaux numérisés par les archives régionales. Bohême de l'Ouest : **Porta fontium** (`https://www.portafontium.eu`),
gratuit, pour un usage personnel : ne pas publier ses images. FamilySearch couvre bien la Bohême.

## Suisse
État civil fédéral depuis 1876. Avant : registres paroissiaux, dans les archives de chaque canton. Le **lieu d'origine**
(bourgeoisie) compte plus que le lieu de naissance. Beaucoup de services font les recherches sur demande, payantes.

## Russie, Ukraine, Biélorussie et ex-URSS
- État civil à partir de la Révolution. Avant : registres paroissiaux ou communautaires (метрические книги), recensements
  fiscaux (ревизские сказки, de 1719 à 1857 environ), listes de confession (исповедные ведомости).
- **Recherche Yandex dans les archives** (`https://yandex.ru/archive`) : textes reconnus automatiquement, plusieurs régions de Russie.
  Forum **VGD** (`https://forum.vgd.ru`). Seconde Guerre mondiale : `https://pamyat-naroda.ru`. Première : `https://gwar.mil.ru`. Répression : `https://base.memo.ru`.
- État civil de moins de 100 ans environ : au bureau ZAGS ; plus ancien : aux archives d'État de la région.
- **Yandex** interdit de copier les images : garder le lien et transcrire.
- Les index de FamilySearch sont presque vides après 1917-1919 ; sa session expire, la personne se reconnecte.
- Chercher **en cyrillique**. Le patronyme donne le prénom du père. Les noms de famille varient ou manquent avant le XIXe siècle.
- Calendrier julien jusqu'au début de 1918 (et plus tard pour certaines Églises) : saisir la date de l'acte et le dire en note.
- Familles juives : JewishGen. Certains sites sont inaccessibles depuis l'Europe : ne pas contourner, passer par les archives.

## Maroc
- Pour les Marocains, état civil créé en 1915, longtemps facultatif, déclarations obligatoires en 1963, général seulement ensuite. Les
  actes se demandent à la commune (bureau d'état civil). Les noms de famille ont souvent été fixés à l'inscription.
- Avant : actes des adouls (mariages, héritages), papiers de famille, mémoire orale. **Interroger les anciens est la source
  principale** : enregistrer qui l'a dit et quand, et saisir comme témoignage.
- Français et Européens du protectorat (1912-1956) : Service central d'état civil et archives diplomatiques, à Nantes.
- Familles juives : registres et contrats de mariage (ketoubot) des communautés, associations spécialisées.
- Noter l'orthographe en arabe et ses transcriptions ; une même personne en a souvent plusieurs.

## Saisir
- Lieu : « Bamberg » ou « Bamberg, Bavière (Allemagne) », et dans `data/places.json` :
  `"Bamberg": {"name": "Bamberg", "region": "Bavière", "pays": "Allemagne", "lat": 49.89, "lon": 10.89}`.
- Nom : comme dans l'acte ; les autres orthographes en note.
- Au-delà des grands-parents, une filiation que seule la famille affirme reste « à vérifier », avec sa source : ce n'est pas un échec.
