# Registre des offres et candidatures

Le fichier canonique est [`data/job_application_registry.csv`](../../data/job_application_registry.csv), UTF-8, séparateur virgule et guillemets CSV standards. Une ligne représente une offre unique, analysée, écartée, en brouillon ou postulée. Le miroir JSON est généré, jamais édité séparément. Git conserve les versions et les décisions antérieures.

## Architecture, version 2.0.0

| Groupe | Colonnes | Rôle |
| --- | --- | --- |
| Identité | `record_id`, `canonical_key`, `source`, `source_job_id`, `source_url` | Clé principale `linkedin:<ID>`. Le titre seul ne suffit pas. Pour une autre source, utiliser sa référence stable. Une empreinte entreprise/titre/pays est le dernier recours. |
| Offre | `company`, `title`, `country`, `location`, `offer_language`, `contract_type`, `internship_flag`, `easy_apply` | Nom du poste, employeur et conditions observées. |
| Analyse | `analysis_status`, `screening_status`, `decision_reason_code`, `decision_reason`, `criteria_version`, `native_match`, `required_experience`, `experience_gate`, `skill_match_count`, `matched_skills`, `mandatory_languages`, `language_gate` | Séparer analyse et résultat. `skill_match_count=0` accompagné de portes `not_assessed` ne signifie pas zéro compétence : champs hérités non recalculés dans le mode d'adéquation native. |
| Employeur | `company_size_range`, `company_size_evidence_url`, `employer_entity_key` | Effectif prouvé et entité employeur vérifiée pour le plafond de deux candidatures. Une entité inconnue reste vide ; ne pas fusionner toutes les filiales. |
| Mobilité | `work_authorization`, `sponsorship_required` | Statut connu ou `unknown`, sans supposition. |
| Candidature | `application_status`, `application_method`, `application_site`, `application_email`, `application_url`, `ats_platform`, `external_application_url`, `cv_used` | Statut d'envoi, méthode, destination, e-mail réellement utilisé, lien de suivi et CV. |
| Dates et preuves | `first_seen_date`, `last_seen_at_utc`, `last_reviewed_at_utc`, `submitted_at_utc`, `submitted_timezone`, `submitted_at_raw`, `confirmation_evidence`, `verification_source` | Heure exacte d'envoi en ISO 8601 UTC ; fuseau d'affichage généralement `Europe/Paris`. Une date relative ancienne reste dans `submitted_at_raw`. Ne jamais inventer une heure précise. |
| Reprise | `batch_id`, `search_page`, `search_position`, `duplicate_of_key`, `job_content_hash`, `reanalysis_reason`, `next_action`, `notes` | Lot de dix et prochaine action. Le classement LinkedIn change : les IDs priment sur la position. |

### Statuts

- Analyse : `observed`, `imported`, `completed`, `needs_review`. `imported` garde une décision historique ou un état attesté sans prétendre qu'une nouvelle qualification a été faite.
- Qualification : `eligible`, `ineligible`, `blocked`, `out_of_scope`.
- Candidature : `not_started`, `form_in_progress`, `awaiting_approval`, `submitted`, `blocked`, `skipped`, `out_of_scope`. Cela répond à « postulé ou non » sans booléen redondant.
- Méthode : `linkedin_easy_apply`, `external_ats`, `company_site`, `email`, `unknown`. Le site est le domaine destinataire réel ; LinkedIn peut être la source d'une candidature sur un ATS externe.

Un champ vide signifie que l'information n'est pas prouvée. L'e-mail courant du profil ne permet pas de déduire celui des anciennes candidatures. `source_url` conserve l'annonce ; `application_url` conserve le lien de candidature/confirmation ou le lien vérifié qui permet de retrouver son suivi, précisé dans la preuve. Ne pas stocker de jetons de session ou de secrets. L'heure locale se calcule depuis l'UTC et le fuseau.

## Procédure avant chaque annonce

1. Charger le CSV à jour depuis GitHub et extraire l'ID de l'annonce.
2. Exécuter `check`. `BLOCK_ALREADY_SUBMITTED` interdit toute nouvelle candidature ; `SKIP_ALREADY_ANALYSED` réutilise le verdict ; `RESUME_APPLICATION_NO_REANALYSIS` reprend seulement le formulaire ; `RESOLVE_MISSING_EVIDENCE` traite seulement l'information manquante.
3. Pour une nouvelle offre, vérifier les critères puis créer sa ligne. Pour un état existant, mettre à jour la même ligne par `upsert`.
4. Valider puis publier CSV, JSON et checkpoint dans **un même commit GitHub**, avec le HEAD courant et sans forcer la branche. Vérifier le commit publié avant la prochaine annonce. En cas d'échec, arrêter le lot à cette offre.
5. Après confirmation d'envoi, actualiser cette même ligne avec `submitted`, heure, méthode, e-mail effectivement utilisé, destination, CV et preuve.

Une analyse en cache n'est pas recommencée à chaque session ni pour une simple promotion/republication. Une modification démontrée du contenu, du profil ou des critères, ou une preuve manquante résolue, peut justifier une révision : renseigner `reanalysis_reason`. Une candidature envoyée reste protégée. Une offre sous un nouvel ID n'est liée par `duplicate_of_key` qu'après vérification de son identité.

```sh
python scripts/job_registry.py check --source-job-id 4461692052
python scripts/job_registry.py upsert --record-json /chemin/offre.json
python scripts/job_registry.py validate
python -m unittest discover -s scripts/tests -v
```

`check` retourne 0 pour une offre nouvelle, 10 pour un ID enregistré. `upsert` conserve l'identifiant interne et la première date d'observation, protège `submitted` et exige un motif pour changer une analyse existante. Chaque fichier local est remplacé atomiquement ; un seul rédacteur doit intervenir. CSV et JSON locaux ne constituent pas à eux seuls une transaction : la publication du commit commun fait foi.

Les réponses de chaque formulaire LinkedIn Candidature simplifiée sont enregistrées dans [`data/linkedin_easy_apply_answers.csv`](../../data/linkedin_easy_apply_answers.csv), avec l'ID d'offre, la question, la valeur, le statut, la provenance et la clé du fait réutilisable. Valider ce journal avec `python scripts/easy_apply_answers.py validate` et le publier dans le même commit que le registre après la candidature ou le brouillon.

## Historique et reprise

[`reviewed_offers.csv`](reviewed_offers.csv) est une archive importée une seule fois dans le CSV canonique. Ne plus y ajouter de nouvelles analyses. [`data/linkedin_search_checkpoint.json`](../../data/linkedin_search_checkpoint.json) contient le pays, le lot, les offres en attente et les écarts de rapprochement LinkedIn.

France avant Royaume-Uni, par dix annonces, avec l'exception Candidature simplifiée. Les suggestions peuvent s'écarter des filtres et doivent être vérifiées individuellement. Ne pas supprimer de brouillons pour remettre le compteur à zéro.
