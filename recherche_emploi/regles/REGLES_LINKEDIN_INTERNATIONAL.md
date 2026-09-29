# Règles LinkedIn internationales / International LinkedIn rules

Validation : 29 septembre 2026  
Propriétaire : Yann-Emmanuel BROU

## Périmètre canonique / Canonical scope

Cette règle couvre uniquement la recherche et les alertes LinkedIn internationales. Elle remplace, pour ce canal, les anciennes contraintes « Île-de-France uniquement », « CDI uniquement » et « cinq groupes bancaires uniquement ». Elle ne modifie pas la campagne de prospection directe par email/LinkedIn.

La configuration exploitable par l’automatisation est dans `../config/linkedin_search_criteria.yaml`.

| Filtre | Français | English |
|---|---|---|
| Mot-clé / Keyword | analyst | analyst |
| Type de résultats | Emplois | Jobs |
| Date | La semaine dernière | Past week |
| Expérience | Premier emploi | Entry level |
| Type de contrat | Temps plein + Contrat | Full-time + Contract |
| Secteurs | Services financiers + Services bancaires + Banques d’investissement | Financial Services + Banking + Investment Banking |
| Pays | France, Royaume-Uni, États-Unis, Luxembourg, Suisse | France, United Kingdom, United States, Luxembourg, Switzerland |

Une seule alerte doit exister par pays, soit cinq alertes au total.

## Versions V1 et V2 des filtres LinkedIn

### V1 — filtres natifs

La V1 est la méthode normale. Elle utilise les filtres natifs LinkedIn Jobs pour appliquer exactement tous les critères du tableau ci-dessus, y compris la distance de 25 km configurée pour l’automatisation.

### V2 — phrase de recherche de secours

Utiliser la V2 uniquement lorsque LinkedIn Jobs ne permet pas d’appliquer exactement tous les filtres natifs de la V1.

La phrase suivante doit être saisie dans la barre de recherche LinkedIn Jobs, exactement et sans reformulation :

> Premier emploi analyst Contrat ou Temps plein publié la semaine écoulée secteur Services financiers Banques d’investissement ou Services bancaires.

Règles d’exécution de la V2 :

1. lancer séparément la même recherche pour chacun des cinq pays : France, Royaume-Uni, États-Unis, Luxembourg et Suisse ;
2. appliquer un seul filtre natif LinkedIn : le pays correspondant à la recherche en cours ;
3. ne pas ajouter de filtre natif de date, d’expérience, de type de contrat, de secteur, de distance ou tout autre filtre ;
4. conserver la phrase exacte, avec les mêmes mots et le même ordre ;
5. après collecte des résultats, appliquer toutes les règles habituelles de qualification, de vérification et de déduplication. La V2 résout uniquement l’impossibilité de configurer les filtres de recherche V1 ; elle ne contourne aucune règle d’éligibilité.

## Méthode hybride / Hybrid method

1. Collecter les résultats des alertes LinkedIn et ceux de recherches LinkedIn relancées périodiquement.
2. Fusionner les deux flux et dédupliquer par identifiant LinkedIn de l’offre.
3. Rejeter les offres hors pays, hors période, hors niveau, hors contrats ou hors secteurs.
4. Rejeter tout stage, toute offre exigeant plus d'années d'expérience que l'expérience pertinente démontrable, et toute offre présentant moins de deux compétences explicitement requises que Yann possède. Si aucune durée d'expérience n'est indiquée, l'offre peut rester éligible.
5. Vérifier l’offre complète, son statut actif, les compétences indispensables et le droit au travail avant de candidater.
6. Prioriser les offres les plus récentes, puis celles qui exposent Yann-Emmanuel à des problèmes métier concrets.
7. Enregistrer chaque offre et son statut dans le dépôt avant candidature.
8. Ne jamais candidater deux fois à la même offre.

La cadence d’une heure est recommandée pour la réactivité. La cadence de quatre heures reste l’option plus légère. Le choix final sera arrêté après la candidature pilote et l’observation du volume/bruit.

## Candidature autonome / Autonomous application

Ordre d’accès aux candidatures externes :

1. candidature par email seul si disponible ;
2. réutilisation d’un compte employeur existant ;
3. réinitialisation du mot de passe via Gmail ou Outlook si nécessaire ;
4. création d’un nouveau compte employeur seulement si aucun compte réutilisable n’existe et si la candidature par email seul est impossible ;
5. récupération du code de vérification dans Gmail ou Outlook, puis reprise de la candidature.

Pour une offre en français, utiliser `recherche_emploi/cv/pdf/CV_Yann-Emmanuel_BROU.pdf`. Pour une offre en anglais, utiliser `recherche_emploi/cv/pdf/CV_Yann-Emmanuel_BROU_EN.pdf`. Tous les documents, réponses de formulaire, messages et questions posées à Yann doivent suivre la langue de l'offre.

Ne jamais inventer une compétence, une expérience, un résultat, un droit au travail ou une information personnelle. Une candidature nécessitant une information inconnue reste bloquée jusqu’à obtention de cette information.
