# Règles LinkedIn internationales / International LinkedIn rules

Validation : 21 septembre 2026  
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
