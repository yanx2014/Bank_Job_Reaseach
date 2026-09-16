# Création et adaptation du CV par offre

## 1. Objectif

Produire un CV d'une page, lisible par un recruteur et par un ATS, qui reprend
le vocabulaire utile de l'offre sans modifier la réalité du parcours de
Yann-Emmanuel BROU.

Le but n'est pas de faire croire à une correspondance parfaite. Le but est de
rendre immédiatement visibles les preuves réelles qui répondent au besoin.

Principes de forme validés : CV sans photo, une colonne, rubriques classiques,
mise en page sobre et PDF avec texte sélectionnable.

Le gabarit visuel de référence est celui des campagnes email. Il est obligatoire
pour toutes les nouvelles variantes : Liberation Sans (équivalent métrique du
gabarit Arial), nom 18 pt, titre 9,8 pt, corps 8,9 pt, rubriques 10,3 pt,
marges latérales de 1,25 cm, marge haute de 0,9 cm et marge basse de 0,8 cm.
Les interlignes, espacements entre puces, filets noirs, dates alignées à droite
et densité verticale doivent reprendre ce gabarit. Le contenu doit occuper la
page jusqu'aux informations complémentaires, sans grand vide final, tout en
restant lisible.

Source France Travail : [Comment rédiger un CV efficace et percutant](https://www.francetravail.fr/candidat/vos-recherches/preparer-votre-candidature/cv-lettre-de-motivation-e-mail/comment-rediger-un-cv-efficace-e.html).

## 2. Sources de vérité

- variantes approuvées : `cv/pdf/` ;
- sources éditables : `cv/source/` ;
- sélection des variantes : `config/cv_variants.json` ;
- parcours, dates et réalisations validés : CV source le plus récent ;
- besoin du recruteur : description intégrale de l'offre officielle.

Les documents anciens, les titres LinkedIn et les formulations générées ne
remplacent jamais ces sources.

## 3. Qualification avant adaptation

Ne pas personnaliser mécaniquement une offre non qualifiée. Vérifier d'abord :

- contrat et localisation compatibles ;
- offre encore active ;
- famille de métier pertinente ;
- niveau d'expérience compatible ;
- absence de prérequis indispensable manquant.

Un mot-clé ne compense pas un prérequis absent. Trois ans de risque de crédit,
dix ans de banque, une certification obligatoire ou la maîtrise exigée d'un
outil ne peuvent pas être fabriqués par reformulation.

## 4. Lecture structurée de l'offre

Extraire dans cet ordre :

1. intitulé exact, entité, contrat, lieu et référence ;
2. finalité du poste en une phrase ;
3. trois à cinq missions centrales ;
4. critères obligatoires ;
5. critères souhaités ;
6. outils et méthodes ;
7. verbes d'action utilisés ;
8. vocabulaire métier ou réglementaire ;
9. résultats attendus et problèmes à résoudre ;
10. niveau d'autonomie et interlocuteurs.

Utiliser la grille `GRILLE_ANALYSE_OFFRE.md` avant toute réécriture.

## 5. Classification des mots-clés

Chaque mot-clé de l'offre reçoit une seule classe.

| Classe | Situation | Action autorisée |
|---|---|---|
| A — preuve exacte | Le terme et la compétence figurent dans le parcours validé | Reprendre le terme exact et l'associer à une réalisation |
| B — équivalence fidèle | Le vocabulaire diffère, mais la compétence est réellement équivalente | Employer le vocabulaire de l'offre sans élargir la portée |
| C — compétence transférable | L'expérience est pertinente mais acquise dans un autre contexte | Mentionner la preuve et conserver explicitement son contexte |
| D — absence | Aucune preuve suffisante | Ne pas ajouter au CV ; signaler l'écart |

### Exemples appliqués au parcours

| Mot-clé de l'offre | Preuve réelle | Formulation acceptable | Formulation interdite |
|---|---|---|---|
| automatisation de reportings | Python, VBA et Power BI chez Safran | « Automatisation de traitements et de reportings avec Python, VBA et Power BI » | « Expert en automatisation du reporting réglementaire bancaire » |
| qualité des données de risque | contrôles et fiabilisation de données SAP/portail | « Contrôle et fiabilisation de données opérationnelles issues de plusieurs sources » | « Maîtrise de BCBS 239 » |
| recueil des besoins métiers | traduction de besoins Safran en solutions data | « Analyse des besoins métiers et traduction en solutions data concrètes » | « Pilotage MOA bancaire » sans preuve |
| modélisation du risque de crédit | aucune expérience validée | aucune insertion | toute affirmation de maîtrise ou d'expérience |
| dix ans d'expérience bancaire | aucune preuve | signaler l'incompatibilité | masquer ou contourner le critère |

## 6. Sélection du CV source

Choisir la variante selon les missions dominantes, pas uniquement selon le
titre de l'offre :

- paiements et flux : `paiements` ;
- contrôle permanent et risques opérationnels : `risques_operationnels` ;
- données, qualité et reporting risques : `risk_data` ;
- processus, transformation et interface métier–IT : `transformation` ;
- finance et gestion des risques généraliste : `finance_risques`.

Si deux variantes sont proches, choisir celle qui couvre le mieux les missions
obligatoires. Ne pas fusionner toutes les variantes dans un CV surchargé.

## 7. Règles d'adaptation

Conserver environ 75 à 85 % du fond validé. Personnaliser 15 à 25 % :

- titre fonctionnel et accroche ;
- ordre des compétences ;
- ordre des réalisations au sein d'une expérience ;
- vocabulaire des réalisations lorsque l'équivalence est fidèle ;
- sélection des projets les plus utiles au poste.

Règles obligatoires :

- utiliser des mots-clés précis, courts et pertinents ;
- placer les plus importants dans le titre, l'accroche, les compétences et une
  réalisation prouvée, sans répétition artificielle ;
- commencer les puces par des verbes d'action ;
- privilégier action, contexte, outil et résultat vérifiable ;
- conserver les employeurs, dates, diplômes, statuts et résultats exacts ;
- présenter Safran comme une expérience industrielle transférable, jamais
  comme une expérience bancaire ;
- conserver le rôle Technfirms : « Responsable stratégie — entrepreneur
  individuel » ;
- ne pas mentionner AKE Chile ;
- conserver les centres d'intérêt validés : « Football, Jeux de société » ;
- ne jamais inventer un chiffre pour rendre une réalisation plus forte.
- ne pas ajouter une liste générique de qualités humaines : les qualités sont
  montrées par des situations concrètes dans la lettre de motivation.

## 8. Ce qui peut changer ou non

| Élément | Adaptable ? | Limite |
|---|---:|---|
| Titre fonctionnel | Oui | Proche du besoin, sans usurper l'intitulé officiel |
| Accroche | Oui | Courte, ciblée et factuelle |
| Ordre des compétences | Oui | Compétences existantes uniquement |
| Ordre des puces | Oui | Prioriser la preuve la plus pertinente |
| Vocabulaire d'une puce | Oui | Sens et niveau de responsabilité inchangés |
| Intitulé réel d'un emploi | Non | Ne jamais rebaptiser une expérience |
| Dates, employeurs, diplôme | Non | Exactitude absolue |
| Outils, normes, langues | Non si absents | Aucun ajout sans preuve |
| Résultats chiffrés | Non si non sourcés | Aucun chiffre estimé ou reconstruit |

## 9. Contrôle ATS et lisibilité

- une page ;
- une seule colonne ;
- titres de rubriques standards ;
- police simple et taille lisible ;
- pas de tableau complexe, graphique de niveau ou pictogramme porteur
  d'information ;
- PDF texte sélectionnable ;
- mots-clés intégrés dans des phrases ou rubriques utiles ;
- nom de fichier explicite et stable ;
- contrôle visuel en PDF et relecture du texte extrait.

Le contrôle visuel doit comparer la nouvelle version au CV de campagne de
référence. Utiliser une police ou une densité seulement « proche » n'est pas
suffisant.

La répétition massive de mots-clés est interdite : elle dégrade la lecture et
signale une candidature artificielle.

## 10. Décision finale

Le dossier CV est prêt uniquement si les réponses suivantes sont toutes
positives :

- chaque mot-clé ajouté possède-t-il une preuve ?
- les missions les plus importantes sont-elles visibles dans le premier tiers ?
- le CV reste-t-il cohérent avec la lettre ?
- le contexte industriel de Safran est-il clair ?
- aucun prérequis manquant n'est-il présenté comme acquis ?
- le document tient-il sur une page et reste-t-il lisible ?
- le PDF contient-il du texte sélectionnable ?

Si un critère obligatoire manque, produire un verdict d'incompatibilité ou de
candidature ambitieuse. Ne jamais corriger le problème par une invention.
