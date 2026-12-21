# Règles de collecte et de remplissage du suivi des candidatures

**Version :** 1.0.0 (contrat CSV), règles réconciliées le 19 décembre 2026

**Validation utilisateur :** 7 octobre 2026  
**Portée :** recherche LinkedIn, qualification, candidature ATS, candidature
simplifiée, documents, recruteurs et résultats.

## 1. Autorité des fichiers

- `data/job_tracking/job_offers.csv` contient une ligne par offre exacte connue.
- `data/job_tracking/offer_evaluations.csv` contient les décisions prises avec une
  version déterminée des règles.
- `data/job_tracking/applications.csv` contient l'état actuel de chaque candidature
  ou décision de non-candidature.
- `data/job_tracking/application_events.csv` est un journal append-only.
- `data/job_tracking/search_runs.csv` contient les recherches par marché et leur
  frontière de résultats exacts.
- `data/job_tracking/application_documents.csv` contient les références et
  empreintes des documents.
- `runtime/private/recruiter_actions.csv` contient les identités et actions recruteurs,
  hors Git. Le journal public `application_events.csv` ne conserve que les statuts
  liés à l'offre, sans identité personnelle du recruteur.
- `runtime/private/form_answers_private.csv` est privé, ignoré par Git et construit
  à partir du modèle `examples/form_answers_private.example.csv`.

Le registre historique `data/job_application_registry.csv` reste consulté en
lecture pour empêcher la réanalyse ou la nouvelle soumission d'une ancienne offre.
Il n'est pas supprimé ni écrasé par cette version.

## 2. Recherche active

Appliquer la [politique de recherche canonique](../recherche_emploi/config/linkedin_search_criteria.yaml),
la [stratégie générée](JOB_SEARCH_STRATEGY.md) et les [règles de qualification](../config/JOB_QUALIFICATION_POLICY.md).
Chercher États-Unis, France, puis Royaume-Uni, par métier (Forward Deployed Engineer, Applied
AI Engineer, Software Engineer et titres associés), sur LinkedIn, Indeed, sites
carrière, Greenhouse, Lever, Ashby et Workday. Les alertes Gmail sont reportées. Temps plein, 30 jours,
0–1 an, sans filtre de niveau si pertinent. Enregistrer chaque run et sa frontière.
Le mode Easy Apply conserve les mêmes critères avec le filtre propre au canal.

### Frontière des résultats exacts

Le texte français :

```text
Nous avons trouvé plus de résultats qui ne correspondent peut-être pas exactement à votre recherche, mais qui pourraient tout de même convenir.
```

ou son équivalent anglais signifie que les résultats suivants sont des suggestions
élargies. Dès cette frontière :

1. ne pas analyser, valider, enregistrer ou candidater aux offres suivantes ;
2. enregistrer la frontière dans `search_runs.csv` ;
3. terminer le run avec `boundary_reached` ;
4. passer au marché suivant avec les mêmes règles.

## 3. Collecte par offre

### Étape A — identité minimale avant analyse

Collecter uniquement : source, identifiant de source, identifiant de réquisition,
URL canonique, intitulé, entreprise et localisation. Retirer les paramètres de
tracking de l'URL, calculer `dedup_key`, puis lancer :

```bash
python scripts/job_tracking.py check --identity-basis source_job_id --source-platform linkedin --source-job-id ID
```

Priorité d'identité :

1. identifiant stable de la plateforme ;
2. origine ATS et identifiant de réquisition ;
3. URL canonique ;
4. empreinte entreprise, intitulé et localisation.

Résultats :

- `NEW` : créer l'offre et continuer ;
- `MATCH_EXISTING` : reprendre ou respecter la décision existante ;
- `MATCH_LEGACY` : consulter l'ancien registre sans réanalyser ;
- `BLOCK_ALREADY_SUBMITTED` : ne jamais soumettre une seconde fois.

### Étape B — faits de l'offre

Ordre des sources :

1. page officielle de l'ATS ;
2. page complète de l'offre LinkedIn ;
3. carte de résultat LinkedIn ;
4. site officiel de l'entreprise ;
5. page LinkedIn officielle de l'entreprise.

Collecter le contrat, l'expérience, la langue, la date, la localisation, le mode de
travail et le salaire. Utiliser `unknown` ou une cellule vide lorsque la donnée ne
peut pas être prouvée. Ne jamais inventer une valeur.

Pour le salaire, enregistrer séparément minimum, maximum, devise et période. Garder
la formulation d'origine dans `salary_raw` lorsqu'elle ne peut pas être normalisée.

### Étape C — entreprise

Vérifier sur la page LinkedIn officielle, puis sur une source officielle de
l'entreprise : domaine, entité juridique, groupe parent, secteur et tranche
d'effectif. Les abonnés LinkedIn, le chiffre d'affaires ou la réputation ne prouvent
pas l'effectif.

- siège du groupe parent aux États-Unis ; toute taille aux États-Unis, au moins 1 000 salariés dans le monde pour la France et le Royaume-Uni ;
- siège ou effectif requis non prouvé : revue ; tranche 501–1 000 ambiguë sans preuve du seuil exact ;
- conserver les colonnes historiques de secteur et conseil pour compatibilité sans en faire des exclusions générales ;
- enregistrer le siège, la preuve et l’effectif mondial dans decision_detail ; utiliser policy_version=13 et company_size_gate=pass aux États-Unis (sans seuil), fail en cas de seuil non atteint, unknown en cas de preuve manquante. Une décision apply exige pass pour company_size_gate et experience_gate (version 11 et suivantes).
- maximum deux candidatures confirmées par entité juridique et par ville, sans limite globale entre villes distinctes.

Le nombre de candidatures par entité et ville normalisées est calculé depuis `applications.csv`; il ne
doit pas être enregistré comme compteur statique dans l'offre.

### Étape D — compatibilité et qualification

- compatibilité LinkedIn `low` ou `faible` : décision `skip`, motif
  `LOW_LINKEDIN_FIT`, aucune candidature ni invitation; enregistrer le refus localement ;
- `medium`, `moyen`, `high` ou `élevé` : lancer les portes objectives ;
- score absent, ambigu ou non lié à l'offre courante : appliquer la qualification
  détaillée complète.

Les portes obligatoires sont celles de la politique canonique : offre active, marché, rôle, récence, temps plein, localisation et mode de travail, employeur compatible, salaire annuel de base ou maximum de fourchette au moins 120 000 USD (US), 48 000 EUR (France), 48 000 GBP (Royaume-Uni) (salaire non communiqué accepté), expérience minimale obligatoire 0–1 an (fourchettes 0–3, 1–3, 1–5 acceptées ; prendre la borne inférieure), deux compétences vérifiées, langue, autorisation/sponsoring (disponible ou non communiqué aux États-Unis et Royaume-Uni, refus explicite interdit), autres exigences, limite par entité et par ville et absence de doublon.

Chaque décision reçoit `apply`, `skip` ou `review`, un code contrôlé et la version
des règles. Une offre refusée est enregistrée; une nouvelle évaluation exige une modification pertinente ou une nouvelle politique.

### Étape E — documents et recruteur

Pour une offre éligible :

1. prendre la langue originale de l'offre ;
2. vérifier le document approuvé dans le manifeste de référence ;
3. exiger la concordance SHA-256 avec le fichier canonique ;
4. utiliser `CV_Yann-Emmanuel_BROU.pdf` en français ou
   `Resume_Yann-Emmanuel_BROU.pdf` en anglais ;
5. bloquer si l'empreinte canonique ne correspond pas; un écart LinkedIn connu nécessite revue et aucune substitution automatique ;
6. générer la lettre uniquement lorsqu'elle est demandée ou utile ;
7. enregistrer chaque artefact dans `application_documents.csv`.

Identifier un recruteur seulement avec un profil exact, un employeur vérifié et un
lien explicite avec l'offre. L'invitation est préparée dans la langue principale du
profil, ou dans la langue de l'offre en fallback. Elle n'est envoyée qu'après une
soumission techniquement confirmée.

Modèle anglais validé :

```text
Hello [First name], I have just applied for the [Short title] role. After discovering your journey at [Company], I wanted to reach out. I would be glad to connect!
```

### Étape F — compte, formulaire et blocages

Ordre : chercher l'origine exacte dans 1Password, utiliser le compte trouvé,
effectuer la récupération si nécessaire, puis créer un compte uniquement après résolution positive de l'état et autorisation liée à l'origine; une récupération sans réponse ne prouve pas l'absence de compte. Traiter la vérification par l'adresse Outlook approuvée.

Le CSV conserve seulement les alias et statuts. Il ne conserve jamais de mot de
passe, token, cookie, code, lien de vérification, lien de reset, corps d'email ou
session navigateur.

Chaque champ saisi doit faire l'objet d'un readback. Une valeur inconnue, un CAPTCHA,
un MFA, un contrôle ambigu ou une origine inattendue produit `BLOCKED`, préserve le
checkpoint et interdit le retry aveugle.

### Étape G — soumission et confirmation

`is_applied=true` est autorisé uniquement lorsque :

- l'action finale a été inspectée ;
- elle a été cliquée une seule fois ;
- `application_status=SUBMITTED` ;
- `submission_confirmation_status=confirmed` ;
- `submitted_at` est rempli.

Sans confirmation, utiliser `SUBMISSION_UNKNOWN`, `is_applied=false` et
`retry_allowed=false`, puis effectuer une réconciliation en lecture seule.

Après confirmation : exécuter la capture obligatoire décrite dans
`docs/POST_APPLICATION_CAPTURE.md`. Elle écrit l'offre, l'état, l'événement et les
documents de façon idempotente, crée un commit limité aux CSV autorisés, le pousse
sur la branche GitHub configurée et vérifie l'égalité des SHA local et distant.
Une candidature confirmée ne valide pas le suivi tant que
`post_application_capture_status` n'est pas `complete` et que cette vérification
distante n'a pas réussi. En cas d'échec, réconcilier uniquement les CSV depuis le
reçu sûr; ne jamais resoumettre. Préparer ensuite l'invitation recruteur si applicable, conformément aux autorisations et capacités du canal.

## 4. Règles d'écriture

1. Utiliser UTF-8, une ligne d'en-tête et des fins de ligne LF.
2. Utiliser ISO-8601 UTC pour les dates et heures.
3. Utiliser `true` ou `false` en minuscules.
4. Utiliser `;` pour les listes simples ; utiliser un JSON valide seulement dans
   les colonnes finissant par `_json`.
5. Ne jamais modifier une ancienne ligne de `application_events.csv`.
6. Conserver une seule ligne d'état courant par offre dans `applications.csv`.
7. Ajouter une nouvelle évaluation si la politique change ; ne pas réécrire
   silencieusement l'ancienne décision.
8. Valider les clés étrangères, les valeurs contrôlées et les secrets avant commit.

Commande obligatoire :

```bash
python scripts/job_tracking.py validate
```

Le contrat de capture vérifie aussi que chaque CSV versionné possède une politique
explicite. Toute nouvelle voie de candidature doit produire le même reçu non secret
et appeler `scripts/post_application_capture.py` après confirmation.

## 5. Fichier privé des réponses

`runtime/private/form_answers_private.csv` est créé localement à partir du modèle
d'exemple. Le programme actuel le réutilisera pour la migration vers la mémoire privée des réponses et le registre de questions. Il contient une
référence sécurisée vers la valeur, sa provenance, sa confiance et sa validation.
Il ne doit jamais être ajouté à Git. Les mots de passe et codes restent exclus même
de ce fichier.

## 6. Migration Supabase

Chaque CSV public correspondra à une table. Les identifiants deviennent des clés
primaires et étrangères, les énumérations deviennent des contraintes, et
`dedup_key` reçoit une contrainte `UNIQUE`. Les documents restent dans un stockage
privé et les secrets restent hors de Supabase. Une éventuelle migration Supabase est différée; le programme actuel utilise le stockage local privé.

## Règles réconciliées du 19 décembre 2026

La stratégie de recherche canonique est le YAML de recherche actif et sa référence
docs/JOB_SEARCH_STRATEGY.md. Les contacts et actions nominatives recruteur
sont privés dans runtime/private/. Seuls les statuts sans données personnelles
des actions recruteur sont projetés dans application_events.csv. Le contrat
post_application_capture_contract.json décrit l'inventaire public actuel.
La capture n'est close qu'après synchronisation distante vérifiée ; un état
local_pending_sync n'autorise aucun nouvel envoi d'application.
