# Capture obligatoire après chaque candidature

La fin d'une candidature passe par `scripts/post_application_capture.py`, quel
que soit le canal : ATS d'entreprise, LinkedIn Easy Apply, email, recommandation
ou autre canal. Une confirmation externe ne suffit pas à déclarer le workflow
terminé. La ligne de `applications.csv` doit aussi porter
`post_application_capture_status=complete`.

La capture est idempotente. Elle ne reclique jamais sur le bouton de soumission.
Si l'écriture échoue après une confirmation, la candidature reste confirmée mais
la capture est `local_pending_sync`; seule la projection CSV est réconciliée à partir du
rapport sûr ou d'un reçu non secret.

## Inventaire des CSV versionnés

| CSV | Rôle | Après une candidature |
| --- | --- | --- |
| `data/job_application_registry.csv` | ancien registre anti-doublon | Lecture seule pour les nouvelles candidatures. |
| `data/job_tracking/application_documents.csv` | documents utilisés | Obligatoire pour chaque document chargé ou généré. |
| `data/job_tracking/application_events.csv` | journal append-only | Obligatoire : un événement idempotent de soumission confirmée et capturée. |
| `data/job_tracking/applications.csv` | état courant | Obligatoire : statut, horodatage, confirmation, suite et état de capture. |
| `data/job_tracking/job_offers.csv` | identité de l'offre | Obligatoire : l'offre exacte doit exister. |
| `data/job_tracking/offer_evaluations.csv` | décision d'éligibilité | À remplir avant la candidature; aucune évaluation rétrospective inventée. |
| `data/job_tracking/search_runs.csv` | exécution des recherches | Non concerné par la fin d'une candidature. |
| `examples/form_answers_private.example.csv` | modèle du catalogue privé | Modèle seulement; aucune réponse réelle. |
| `profile/job_application/canonical_experience_records.csv` | expériences issues du CV | Source de profil; inchangée sauf nouveau CV revalidé. |
| `profile/job_application/reusable_form_answers.csv` | réponses réutilisables | Conditionnel : seulement les nouvelles réponses non secrètes validées et réellement réutilisables. |
| `recherche_emploi/offres/offres_a_postuler.csv` | file de candidatures | Conditionnel : terminer la ligne correspondante si l'offre y figure. |
| `recherche_emploi/offres/reviewed_offers.csv` | historique des offres examinées | Décision de sélection conservée; pas un journal de soumission. |

Le contrat machine correspondant est
`config/post_application_capture_contract.json`. Le test d'inventaire échoue si
un nouveau CSV versionné est ajouté sans politique explicite.

## Chemins d'exécution

Pour un canal générique, produire un reçu JSON non secret conforme au contrat,
puis lancer :

```bash
python scripts/post_application_capture.py capture --receipt <recu.json>
```

Pour réconcilier le pilote CDPQ déjà confirmé sans rouvrir l'ATS :

```bash
python scripts/post_application_capture.py reconcile-cdpq --report <rapport-sur.json>
```

Le runner CDPQ appelle désormais cette capture automatiquement après la
confirmation et avant de déclarer le run `PASS`.

## Synchronisation GitHub automatique

La capture automatique inclut désormais son propre commit et son push GitHub.
Elle n'est entièrement terminée que lorsque le SHA de la branche distante est
identique au SHA local. Le synchroniseur :

1. exige la branche et l'URL distante exactes du contrat ;
2. utilise un checkout isolé propre et préserve les modifications locales étrangères ;
3. accepte seulement les CSV explicitement autorisés ;
4. effectue uniquement un rattrapage `fast-forward` et ne force jamais un push ;
5. crée un commit `chore(tracking): capture <application_id>` limité aux CSV de
   la capture ;
6. refait un fetch et vérifie le SHA distant après le push.

Une panne conserve un reçu privé dans `runtime/private/capture_outbox`. Elle ne provoque ni nouvelle saisie ni nouvelle
soumission. À la prochaine réconciliation, seuls les commits automatiques dont
le préfixe et tous les chemins sont autorisés peuvent être poussés. Une
modification étrangère dans le checkout isolé, une divergence d'historique, une mauvaise branche ou une
mauvaise origine bloque la synchronisation pour revue humaine.

## Réconciliation du 9 octobre 2026

La fonction de production `capture_receipt()` synchronise par défaut. La branche
vient de la configuration (`current` pour la branche courante), sans dépendance
figée à Phase 5. Un clone isolé utilise les sources commitées et ne touche pas
les edits locaux étrangers. Un reçu sûr reste dans la boîte de reprise privée
jusqu'au succès. `local_pending_sync` précède le contrôle distant puis `complete`.
Une panne ne doit jamais relancer la soumission. Les statuts recruteur passent
dans application_events.csv sans identité ni URL de profil. Les deux CSV privés
ne sont plus dans le contrat public ni dans l'allowlist de synchronisation.
