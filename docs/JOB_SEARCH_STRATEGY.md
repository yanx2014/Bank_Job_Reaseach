# Stratégie de recherche active

Référence générée depuis `recherche_emploi/config/linkedin_search_criteria.yaml` (version 13).
Empreinte du texte source : `9a7f7d6c8436b656bd1d2306a37c4fd89b4ab81fbeb602860e87e6e96f6f7ce8`.

Ne pas modifier ce document directement. Modifier la politique validée puis
exécuter `python scripts/job_search_policy.py --write`.

## Requête et filtres

Requête exacte : Forward Deployed Engineer OR Applied AI Engineer OR Software Engineer

Publication : Le mois passé. Niveau : Premier emploi et profils avec 0–1 an. Types : Temps plein.
Rejeter toute exigence minimale obligatoire supérieure à 1 an(s), même si le candidat possède davantage d’expérience. Durée non précisée : critère satisfait.
Fourchettes : 0–3, 1–3 et 1–5 ans passent le filtre ; 2–5 ans échoue. Utiliser la borne inférieure comme minimum obligatoire et vérifier séparément que le candidat la satisfait.
Entreprise : groupe américain de toute taille aux États-Unis ; au moins 1000 salariés dans le monde en France et 1000 au Royaume-Uni.
Siège américain et effectif requis vérifiés ; sinon revue. Sponsoring US/UK disponible ou non communiqué accepté ; indisponibilité explicite refusée.
Salaire de base annuel minimum : 120000 USD (US), 48000 EUR (France), 48000 GBP (Royaume-Uni).
Critère salarial PASS si le salaire ou le maximum de la fourchette atteint le seuil, ou si le salaire est non communiqué (PASS).
Critère salarial FAIL si le salaire ou le maximum de la fourchette est inférieur au seuil.
Télétravail US depuis la France ou les États-Unis ; hybride ou sur site aux États-Unis. Pour les marchés France et Royaume-Uni, vérifier le lieu réel de travail et les exigences d'autorisation.
Recherche quotidienne : LinkedIn, Indeed, sites carrière, Greenhouse, Lever, Ashby et Workday. Les alertes Gmail sont reportées.
Easy Apply et candidature classique utilisent ces mêmes filtres ; seul le filtre
Candidature simplifiée distingue les deux modes.

## Ordre des marchés

1. United States
2. France
3. United Kingdom

Terminer les résultats exacts pertinents du marché avant de passer au suivant.

## Frontière des résultats exacts

- Nous avons trouvé plus de résultats qui ne correspondent peut-être pas exactement à votre recherche, mais qui pourraient tout de même convenir.
- Nous avons eu du mal à trouver des correspondances exactes, mais voici des résultats qui partagent des critères semblables à votre recherche.

Ne pas analyser, enregistrer ni postuler sous cette frontière.
Consigner uniquement la frontière dans search_runs.csv et passer au marché suivant.

## Qualification

Compatibilité LinkedIn faible : rejeter localement, ne pas postuler et ne pas inviter le recruteur.
Compatibilité moyenne, élevée ou absente : qualification complète, sans niveau inventé.

- `active_job`
- `exact_result_segment`
- `target_market`
- `past_month`
- `full_time`
- `target_job_family`
- `american_employer`
- `france_uk_minimum_global_employees`
- `work_arrangement_and_location_verified`
- `salary_minimum_or_undisclosed`
- `mandatory_experience_at_most_1_year`
- `not_internship_or_apprenticeship`
- `minimum_two_verified_skills`
- `mandatory_experience`
- `mandatory_language`
- `work_authorization_or_sponsorship`
- `required_information_available`
- `legal_entity_application_limit`
- `not_duplicate`

Minimum de compétences explicitement vérifiées : 2.
Maximum de candidatures confirmées par entité juridique et par ville : 2.

Les filtres ne dispensent jamais des critères d'éligibilité ni de l'anti-doublon.
Après toute soumission confirmée : capture CSV commune et synchronisation GitHub
vérifiée. Un résultat ambigu autorise seulement une réconciliation en lecture seule.
