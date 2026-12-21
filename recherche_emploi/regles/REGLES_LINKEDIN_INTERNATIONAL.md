# Règles de recherche et de candidature — IA et ingénierie logicielle

Validation : 20 décembre 2026.

## Périmètre actif

- **Postes prioritaires** : Forward Deployed Engineer, Applied AI Engineer, Software Engineer. Titres associés dans `recherche_emploi/config/job_search_keywords.json`.
- **États-Unis** : employeurs américains, à distance, en hybride ou sur site. Travail à distance depuis la France si explicitement autorisé ; mobilité aux États-Unis. Vérifier autorisation de travail/sponsoring et géographie réelle.
- **France** : entreprises américaines comptant au moins 1 000 salariés dans le monde, à distance, en hybride ou sur site ; mobilité nationale.
- **Royaume-Uni** : entreprises américaines comptant au moins 1 000 salariés dans le monde, à distance, en hybride ou sur site ; vérifier le sponsoring requis.
- **Expérience** : début de carrière, 0 à 1 an ; accepter les fourchettes commençant à 0 ou contenant 1 an (0–3, 1–3, 1–5) et utiliser leur borne inférieure ; rejeter toute exigence minimale obligatoire supérieure à un an ; vérifier les exigences obligatoires avec l'expérience pertinente démontrée. Chercher aussi sans filtre de niveau si le classement est incomplet.
- **Contrat** : temps plein ; exclure les stages, alternances, temps partiels et offres de prestation indépendante.
- **Publication** : 30 derniers jours ; vérifier la date officielle.
- **Salaire annuel de base** : minimum 120 000 USD aux États-Unis, 48 000 EUR en France et 48 000 GBP au Royaume-Uni. Le critère salarial est PASS si le salaire de base publié ou le maximum de la fourchette atteint ou dépasse le seuil, ou si le salaire n’est pas communiqué. Il est FAIL si le salaire de base publié ou le maximum de la fourchette est inférieur au seuil. Consigner devise, taux/date/source de conversion, base/hors bonus/actionnariat.
- Toute taille d'entreprise aux États-Unis ; minimum 1 000 salariés dans le monde en France et au Royaume-Uni ; tout secteur pertinent ; aucun filtre bancaire ni exclusion générale du conseil.

Siège du groupe parent aux États-Unis et effectif mondial vérifiés sur une source fiable. Un siège ou effectif requis non vérifié impose une revue. Une tranche 501–1 000 exige une preuve du seuil exact ; les tranches 1 001+ satisfont le seuil. Aux États-Unis et au Royaume-Uni, le candidat confirme son autorisation de travail avec sponsoring requis. Le sponsoring disponible ou non communiqué passe ; l’indisponibilité explicite échoue.

## Découverte quotidienne

Rechercher pays par pays et intitulé par intitulé : LinkedIn (filtres natifs), Indeed (14 derniers jours puis tri par date jusqu'à 30 jours), sites carrière officiels, Greenhouse, Lever, Ashby et Workday. Les alertes Gmail sont reportées. Vérifier l'offre active et son URL directe. Dédupliquer par identifiant ATS ou lien canonique, entreprise et référence. Ne pas traiter les suggestions sous la frontière LinkedIn ; poursuivre avec une nouvelle requête ou un autre pays. Enregistrer filtre, date, source, salaire, lieu et mode de travail, exigences, statut et preuves. Prioriser les postes principaux et les compétences démontrées.

## Qualification

Les contrôles objectifs restent obligatoires : annonce active, périmètre ci-dessus, absence de doublon, deux compétences explicitement démontrées, expérience et langue obligatoires, autorisation/sponsoring compatible, limite de deux candidatures confirmées par entité juridique et par ville. Les inconnues doivent être signalées ; aucune autorisation de travail ne se déduit d'une possibilité de déménagement. Une offre américaine à distance depuis la France exige confirmation du droit de travailler depuis la France et des conditions d'emploi ; ne pas supposer que "remote US" le permet. Les offres à salaire non communiqué passent le critère salarial.

Pour LinkedIn, faible compatibilité explicite = rejet local ; moyenne, élevée ou absente = qualification complète, sans score inventé. Aucune candidature automatique pendant la recherche quotidienne.

## LinkedIn

La politique exécutable est `../config/linkedin_search_criteria.yaml`. Pour chaque intitulé et pays, appliquer les filtres de publication, contrat et type de travail disponibles. Easy Apply et candidature classique ne diffèrent que par le filtre Easy Apply. La recherche d'offres est distincte des campagnes de prospection historique.

Voir `REGLES_CANDIDATURES.md` pour les contrôles de documents, suivi et soumission.
