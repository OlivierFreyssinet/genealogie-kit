# Remonter ton arbre avec Claude

[English version](README.en.md)

Ce dossier apprend à Claude à faire ta généalogie : chercher tes ancêtres, lire les vieux actes, distinguer ce qui est prouvé
de ce qui est supposé, et te montrer le tout dans de belles pages. Il est vide : tu pars de zéro, avec ta famille.

Claude est l'assistant de la société Anthropic. Ici, il travaille sur ton ordinateur, dans ce dossier, et se sert de ton
navigateur Chrome pour consulter les sites d'archives. Tu n'as pas besoin de savoir programmer.

![La carte des ancêtres d'une famille inventée](exemple/carte.jpg)

# Démarrer quand on n'a jamais utilisé Claude

Compte une bonne demi-heure la première fois. Les menus d'Anthropic sont en anglais : leurs noms sont recopiés tels quels.
Prix et menus vérifiés le 27 décembre 2026 ; ils changent souvent, les liens font foi.

## Ce qu'il faut
- Un **ordinateur** Mac ou Windows (un téléphone ne suffit pas). Linux existe en version bêta.
- **Google Chrome**.
- Avoir **18 ans** ([conditions](https://support.claude.com/en/articles/8114491-getting-started-with-claude)).
- Un **abonnement Claude payant**. L'offre gratuite ne permet pas ce travail.

## 1. Créer un compte et s'abonner
1. Va sur [claude.ai](https://claude.ai) et crée ton compte.
2. Choisis un abonnement sur [claude.com/pricing](https://claude.com/pricing) :

| Offre | Prix affiché (dollars, hors taxes) | Pour qui |
|---|---|---|
| **Pro** | 20 $ par mois, ou 17 $ par mois payé à l'année (200 $ d'un coup) | pour commencer |
| **Max** | à partir de 100 $ par mois, 5 fois l'usage de Pro | si tu bloques souvent sur la limite et que tu veux avancer vite |

Pro est le minimum. Commence par lui, au mois : tu pourras toujours monter. Le montant en euros, taxes comprises, s'affiche au
moment de payer.

## 2. Installer l'application Claude
1. Télécharge-la sur [claude.com/download](https://claude.com/download) (**Download for macOS** ou **Download for Windows**).
2. Installe-la, ouvre-la, connecte-toi avec ton compte.

## 3. Installer « Claude in Chrome »
C'est l'extension qui permet à Claude de lire les sites d'archives **avec ton navigateur et tes comptes**.
1. Dans Google Chrome, ouvre [la page de l'extension](https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn)
   et clique **Add to Chrome**.
2. Connecte-toi à l'extension avec **le même compte Claude**.
3. Épingle-la : icône en forme de pièce de puzzle, puis la punaise à côté de « Claude ».
4. Dans l'application : tes initiales en bas à gauche, **Settings**, puis les **connecteurs**
   ([claude.ai/customize/connectors](https://claude.ai/customize/connectors)). Trouve **Claude in Chrome**, **Configure**, et
   active-le. Il peut falloir l'activer aussi dans chaque conversation, avec le bouton **+** près de la zone de texte, puis
   **Connectors**.

Aide officielle : [Getting started with Claude in Chrome](https://support.claude.com/en/articles/12012173-getting-started-with-claude-in-chrome).
Les menus exacts de l'onglet Code ne sont pas décrits par Anthropic : si tu ne trouves pas, demande à Claude, dans la
conversation : « Aide-moi à relier Claude in Chrome. »

## 4. Créer un projet sur le dossier du kit
Un **projet** garde ta généalogie au même endroit : une conversation principale, où tu parles à un Claude qui coordonne, et des
fils de travail qu'il lance pour chaque tâche.

1. Télécharge [genealogie-kit.zip](https://github.com/OlivierFreyssinet/genealogie-kit/releases/latest/download/genealogie-kit.zip),
   **dézippe**-le et range le dossier à un endroit que tu retrouveras (Documents, par exemple). Il contient un dossier caché,
   `.claude`, avec le mode d'emploi de Claude : copie toujours le dossier entier.
2. Dans les réglages de l'application, liste **Remote Control** : choisis **Continue and start new sessions**, puis ajoute le
   dossier `genealogie-kit` à la liste **Folders**. C'est ce qui permet au projet de travailler sur ton ordinateur.
3. Dans l'onglet **Code**, clique **Projects** à gauche (ou dans **More**), puis **New project**.
4. **Name** : « Ma généalogie ». Laisse **Project coordinator** activé, puis **Create project**.
5. Dans les réglages du projet (roue dentée), **General > Project instructions**, colle :
   « Tout le travail se fait sur mon ordinateur, dans le dossier genealogie-kit, en suivant son CLAUDE.md. Un seul fil à la
   fois écrit dans data/. »
6. Au premier message, choisis **Work locally** (menu **+**) ou **Work in a local folder**, et prends le dossier. Si Claude
   demande l'autorisation de travailler dans ce dossier, accepte.

Pendant qu'il travaille, laisse l'ordinateur allumé et l'application ouverte. Sur ton ordinateur, les fils d'un projet agissent
en général sans demander confirmation à chaque fichier ou commande.

Les projets sont en **bêta** et arrivent progressivement : si tu ne vois pas **Projects**, inscris-toi sur
[la liste d'attente](https://claude.com/form/projects) et, en attendant, ouvre simplement le dossier : onglet **Code**,
**Local**, **Open folder…**. Tout le kit marche aussi comme ça, et ça consomme moins : avec un projet, la limite d'utilisation
arrive plus vite, surtout avec Pro.

Aide officielle : [les projets](https://code.claude.com/docs/en/claude-projects).

## 5. Écrire la première phrase
> **On commence mon arbre.**

Claude te posera d'abord trois choix (la langue, les pays d'origine, montrer ou non les personnes vivantes), puis des questions
sur ta famille.

## Les informations à préparer
Il faut **un point de départ un peu précis** : les noms de tes parents et de tes grands-parents, et quelques repères sûrs (une
commune, une année même approximative, un métier).

**L'idéal** : quelques actes de naissance (ou le livret de famille) et les noms de tes arrière-grands-parents. Avec ça, la
recherche part beaucoup plus vite et se trompe moins.

Tu n'as pas tout ? Commence quand même : Claude s'adapte à ce que tu as et te demandera ce qui lui manque. Servent aussi :
faire-part, photos annotées, livret militaire, photos de tombes, un arbre fait par quelqu'un de la famille, et les souvenirs
des anciens (appelle-les tôt). Une simple photo d'un papier suffit, Claude sait le lire.

## Pendant qu'il travaille
- Laisse Chrome ouvert : tu le verras ouvrir des onglets.
- Il te demandera de créer des **comptes gratuits** (Geneanet, FamilySearch). Tu les crées toi-même, et tu tapes toi-même tes
  mots de passe. Les sites te redemanderont parfois de te connecter, de passer un « je ne suis pas un robot » ou d'accepter un
  téléchargement.
- Quelques outils gratuits peuvent manquer sur l'ordinateur (**Python 3**, sa bibliothèque Pillow pour les images). Claude le
  dit et t'aide à les installer. Sur Mac, une fenêtre peut proposer les « outils de développement » : accepte.

## Quand la limite d'utilisation est atteinte
L'abonnement donne un usage limité, avec une limite sur **5 heures** et une limite **par semaine**. Lire des registres en image
consomme beaucoup.
- Où la voir : **Settings > Usage** ([lien](https://claude.ai/settings/usage)). La limite de 5 heures s'appelle
  « Current session ».
- Quand elle est atteinte : attendre la remise à zéro (rien n'est perdu, écris « Continue »), ou prendre des crédits payants en
  plus, ou passer à l'offre supérieure ([explications](https://support.claude.com/en/articles/11647753-how-do-usage-and-length-limits-work)).
- Pour économiser : garde le modèle **Sonnet** pour le courant et **Opus** pour les actes d'avant 1800 ; ouvre une nouvelle
  conversation après chaque gros lot.

## Garder privé
- Ce **dossier** contient des informations sur des gens vivants. Ne l'envoie pas, ne le mets pas dans un dépôt public. Pour le
  sauvegarder, demande à Claude un **dépôt GitHub privé**, ou copie-le sur un disque.
- Les **pages** publiées sur claude.ai sont privées tant que tu ne cliques pas sur **Share**. Elles montrent tes parents vivants
  (nom, année et commune de naissance), et des images d'archives soumises aux règles de chaque service.
- Ne donne jamais de mot de passe ni de numéro de carte dans la conversation.
- Pour que tes conversations ne servent pas à entraîner les modèles : **Settings > Privacy**, désactive
  « Help Improve our AI models » ([explications](https://privacy.claude.com/en/articles/12109829-how-do-i-change-my-model-improvement-privacy-settings)).

# Ensuite

## Ce qui va se passer
1. **Il trouve** : il cherche des arbres publiés par d'autres qui ont les mêmes ancêtres. Tout est noté « à vérifier ».
2. **Il prouve** : il lit les vrais actes, une génération après l'autre.
3. Tu regardes ton arbre grandir : éventail, arbre, carte, métiers.

## Ce que tu peux lui demander
- « Où on en est ? » · « Continue » · « Montre-moi l'éventail »
- « Trouve les ancêtres de ma grand-mère maternelle » · « Prouve la génération suivante »
- « Vérifie les liens prouvés les plus fragiles » : il relit les actes et note chaque lien sur 10
- « Découpe nos régions en petits pays » : la couleur Géographie de l'éventail les distingue
- « Qui a fait la guerre de 14 ? » · « Trouve mes cousins » · « Est-ce qu'on a des nobles ? »
- « Prépare un mail pour la mairie de… » · « Fais-moi la liste de ce que je dois demander à ma famille »

## Questions fréquentes
**Que veut dire « à vérifier » ?** L'information vient d'un arbre publié, d'un index ou d'un souvenir : personne n'a encore lu
l'acte. Ce n'est pas faux, ce n'est pas encore prouvé.

**Et ce que je sais de mes parents et grands-parents ?** Ta parole fait foi. Au-delà, il faut un acte.

**Un papier de famille est-il une preuve ?** Un acte ou un livret de famille photographié, oui. Une note ou un arbre recopié, non.

**Les sites d'archives sont-ils payants ?** Les archives départementales françaises sont en général gratuites et sans compte.
FamilySearch est gratuit avec un compte. Geneanet a un compte gratuit, suffisant pour commencer. Certains sites étrangers sont
payants.

**Claude peut-il utiliser un site à ma place ?** Cela dépend des conditions du site : certains interdisent la lecture
automatisée. Dans ce cas, tu feuillettes et tu lui envoies des captures.

**Ma famille vient d'ailleurs.** La méthode est la même ; Claude a des fiches par pays. Il sait aussi consulter un [annuaire public de sources
par pays](https://gist.github.com/danmunz/85b7725536aed8730d5b7f25018d78c2), tenu par Dan Munz. Plus on en sait sur le village d'origine,
mieux c'est.

**Les pages peuvent-elles être dans une autre langue ?** Elles sont en français. Claude peut les traduire, demande-le au début.

**Puis-je ouvrir deux conversations à la fois ?** Mieux vaut une seule qui travaille sur le dossier : elles partagent les mêmes
fichiers et le même navigateur.

## Ce qu'il y a dans le dossier
`CLAUDE.md` (les consignes), `.claude/skills/` (une fiche par tâche), `MODELE.md` (la forme des données), `data/` (ton arbre),
`scripts/`, `site/` (les pages), `documents/` (les actes), `exemple/` (une famille entièrement inventée).

Les contours des cartes viennent d'Eurostat GISCO (© EuroGeographics, **usage non commercial**) et de france-geojson.
