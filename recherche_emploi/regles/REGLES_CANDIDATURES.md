# Règles canoniques — recherche et candidature aux offres

**Validation :** 7 octobre 2026  
**Propriétaire :** Yann-Emmanuel BROU  
**Configuration exécutable :** `recherche_emploi/config/linkedin_search_criteria.yaml`

## Recherche LinkedIn

Requête commune :

```text
analyst secteur services bancaires banque d'investissement services financiers entreprises de 501 employés ou plus
```

Filtres communs : `Le mois passé`, `Premier emploi`, `Temps plein` et `Contrat`.

- Candidature simplifiée : ajouter le filtre `Candidature simplifiée`.
- Candidature classique : utiliser les mêmes éléments sans ce filtre.

Ordre obligatoire : New York, Londres, Suisse, Île-de-France. Terminer les offres
pertinentes d'une zone avant de passer à la suivante.

La phrase LinkedIn indiquant que les résultats suivants peuvent ne plus correspondre
exactement à la recherche marque la fin du marché courant. Ne pas analyser,
enregistrer ou traiter les offres suivantes. Enregistrer seulement la frontière dans
`search_runs.csv`, puis passer à la zone suivante.

## Qualification

- compatibilité faible : enregistrer le rejet, ne pas candidater, ne pas inviter le
  recruteur, masquer l'offre ;
- compatibilité moyenne ou élevée : appliquer toutes les portes obligatoires ;
- compatibilité absente ou ambiguë : appliquer la qualification détaillée sans
  inventer de score.

Une offre est retenue seulement si elle respecte toutes les conditions :

1. offre officielle active dans la partie exacte des résultats ;
2. publication au cours du mois écoulé ;
3. New York, Londres, Suisse ou Île-de-France selon le run actif ;
4. Temps plein ou Contrat ;
5. niveau Premier emploi compatible ;
6. entreprise d'au moins 501 employés ;
7. secteur Services financiers, Services bancaires ou Banque d'investissement ;
8. entreprise hors conseil et services technologiques ;
9. absence de stage et d'alternance ;
10. au moins deux compétences vérifiées ;
11. expérience obligatoire satisfaite lorsqu'elle est indiquée ;
12. langue obligatoire maîtrisée ;
13. autorisation de travail ou sponsoring compatible ;
14. maximum deux candidatures confirmées par entité juridique ;
15. aucune offre ou candidature déjà enregistrée.

Une valeur indispensable inconnue produit une revue ou un blocage. Elle n'est jamais
inventée.

## Déduplication et suivi

Avant toute analyse, calculer la clé définie dans
`config/job_tracking_contract.json` et exécuter le contrôle de
`scripts/job_tracking.py`. Le registre historique reste consulté en lecture.

- une offre refusée exacte est conservée pour empêcher une nouvelle analyse ;
- une offre déjà soumise est bloquée par `BLOCK_ALREADY_SUBMITTED` ;
- une candidature inachevée reprend le checkpoint existant ;
- une soumission ambiguë interdit toute nouvelle tentative automatique ;
- une offre sous la frontière LinkedIn n'est pas créée dans `job_offers.csv`.

Les règles complètes de collecte figurent dans
`docs/JOB_TRACKING_COLLECTION_RULES.md`.

## Documents

1. Détecter la langue originale de l'offre.
2. Vérifier avant chaque candidature la dernière version du CV/Resume sur LinkedIn.
3. Exiger la concordance SHA-256 avec le fichier canonique.
4. Utiliser `cv/pdf/CV_Yann-Emmanuel_BROU.pdf` en français ou
   `cv/pdf/Resume_Yann-Emmanuel_BROU.pdf` en anglais.
5. Bloquer si la concordance ne peut pas être prouvée.
6. Rédiger le message et la lettre dans la langue de l'offre.
7. Générer une lettre seulement lorsqu'elle est demandée ou utile.

## Compte ATS et formulaire

Chercher d'abord un Login exact-origin dans 1Password. S'il manque, effectuer le
contrôle de récupération approuvé. Réinitialiser le compte existant ou créer un
nouveau compte seulement lorsque l'absence est suffisamment établie. Utiliser la
boîte Outlook approuvée pour les vérifications.

Chaque saisie doit être relue dans le navigateur. CAPTCHA, MFA, contrôle ambigu,
valeur obligatoire inconnue ou origine inattendue préservent le checkpoint et
bloquent le retry automatique.

## Soumission et suite

Une candidature devient `SUBMITTED` et `is_applied=true` uniquement après une
confirmation technique explicite. Sans confirmation, utiliser
`SUBMISSION_UNKNOWN`, interdire le retry et effectuer une réconciliation en lecture
seule.

Après confirmation :

1. enregistrer la candidature et l'événement ;
2. envoyer l'invitation personnalisée seulement si le recruteur exact est identifié ;
3. masquer l'offre LinkedIn afin qu'elle ne soit plus recommandée.

## Sécurité

Les CSV et GitHub ne doivent jamais contenir de mot de passe, token, cookie, code,
lien de reset ou de vérification, corps d'email ou donnée de session. Les identifiants
restent dans 1Password. Les réponses personnelles réutilisables restent dans le
stockage privé prévu pour la Phase 6.
