# Stratégie de recherche active

Référence générée depuis `recherche_emploi/config/linkedin_search_criteria.yaml` (version 7).
Empreinte du texte source : `49b422483711d65950f8f14e190c1ab5d19a9a74d34608d8df6888f836a14afe`.

Ne pas modifier ce document directement. Modifier la politique validée puis
exécuter `python scripts/job_search_policy.py --write`.

## Requête et filtres

Requête exacte : analyst secteur services bancaires banque d'investissement services financiers entreprises de 501 employés ou plus

Publication : Le mois passé. Niveau : Premier emploi. Types : Temps plein et Contrat.
Entreprise : au moins 501 employés ; taille inconnue = vérification requise.
Easy Apply et candidature classique utilisent ces mêmes filtres ; seul le filtre
Candidature simplifiée distingue les deux modes.

## Ordre des marchés

1. New York
2. London
3. Switzerland
4. Île-de-France

Terminer les résultats exacts pertinents du marché avant de passer au suivant.

## Frontière des résultats exacts

- Nous avons trouvé plus de résultats qui ne correspondent peut-être pas exactement à votre recherche, mais qui pourraient tout de même convenir.
- Nous avons eu du mal à trouver des correspondances exactes, mais voici des résultats qui partagent des critères semblables à votre recherche.

Ne pas analyser, enregistrer ni postuler sous cette frontière.
Consigner uniquement la frontière dans search_runs.csv et passer au marché suivant.

## Qualification

Compatibilité LinkedIn faible : rejeter, ne pas postuler et ne pas inviter le recruteur.
Compatibilité moyenne, élevée ou absente : qualification complète, sans niveau inventé.

- `active_job`
- `exact_result_segment`
- `target_market`
- `past_month`
- `full_time_or_contract`
- `company_size_minimum_501`
- `not_consulting_or_technology_services`
- `not_internship_or_apprenticeship`
- `minimum_two_verified_skills`
- `mandatory_experience`
- `mandatory_language`
- `work_authorization_or_sponsorship`
- `required_information_available`
- `legal_entity_application_limit`
- `not_duplicate`

Minimum de compétences explicitement vérifiées : 2.
Maximum de candidatures confirmées par entité juridique : 2.

Les filtres ne dispensent jamais des critères d'éligibilité ni de l'anti-doublon.
Après toute soumission confirmée : capture CSV commune et synchronisation GitHub
vérifiée. Un résultat ambigu autorise seulement une réconciliation en lecture seule.
