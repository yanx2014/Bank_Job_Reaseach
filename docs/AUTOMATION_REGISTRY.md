# Registre des automatisations de campagne

Mise à jour : 14 septembre 2026, contrôle de 10 h 02 à 10 h 07 — Europe/Paris.

**État réel constaté auprès du service : les quatre moteurs de premiers envois email et LinkedIn sont désactivés. Les contrôles de retours, les relances email, le bilan et l’alerte emploi restent activés. Cette mise à jour est documentaire : aucune tâche n’a été activée ou désactivée pendant cet audit.**

| Routine | Déclenchement configuré | État réel au contrôle | Rôle |
|---|---|---|---|
| Classifier retours Gmail | Événement nouvel email Gmail | Active | Classer, arrêter/suspendre les relances, basculer les rebonds définitifs vers LinkedIn et tracer |
| Classifier retours Outlook | Toutes les heures | Active | Même traitement pour Outlook, avec curseur anti-doublon |
| Suivi prioritaire LinkedIn | Toutes les heures à partir de 8 h 30 | Désactivée depuis le 12 septembre | Acceptations, messages initiaux et relances validés ; aucune reprise automatique tant que la routine reste désactivée |
| Invitations LinkedIn 8 h 30 | 8 h 30 du 12 au 17 septembre | Désactivée depuis le 12 septembre | Messages échus d’abord, puis invitations éligibles ; aucun départ automatique actuellement |
| Reliquat LinkedIn 11 h | 11 h du 12 au 17 septembre | Désactivée depuis le 12 septembre | Compléter avant 13 h sans dépasser 50/24 h ; aucun départ automatique actuellement |
| Lots email sécurisés | Créneaux approuvés du 12 au 16 septembre | Désactivée depuis le 12 septembre | Lots initiaux selon les quotas, contrôles et protections anti-doublon ; aucun départ automatique actuellement |
| Relances email dues | Toutes les heures à partir du 14 septembre | Active | Relancer dans le fil, avec arrêt sur réponse/rebond/absence |
| Bilan campagne quotidien | 21 h 15 jusqu’au 30 septembre | Active | Réconcilier les canaux et mettre à jour les métriques |
| Alertes banques junior | Toutes les heures | Active | Veille sur BNP Paribas, Natixis, BPCE, Groupe Crédit Agricole, Société Générale et Crédit Mutuel Arkéa ; préparation sans soumission de candidature |

## Preuve et limites du contrôle du 14 septembre

Audit détaillé : [docs/audits/2026-09-14_execution_progress_1007.md](audits/2026-09-14_execution_progress_1007.md).

- État réel des routines lu directement dans le service. Un calendrier configuré ou un statut email OPEN ne prouve pas qu’un moteur d’envoi est actif.
- Gmail / Outlook : 20 / 10 emails initiaux cumulés vérifiés ; 0 / 0 email envoyé ce lundi au contrôle.
- LinkedIn : dernier bilan documenté du 13 septembre, 50 invitations, 10 acceptations et 7 messages. Fils non revérifiés en direct pendant cet audit.
- BANK-206 et BANK-213 restent signalés non envoyés depuis leur échéance du 12 septembre à 8 h 30 ; BANK-235 depuis le 14 septembre à 8 h 30.
- Les motifs historiques de confirmation d’envoi n’ont pas été reproduits aujourd’hui ; aucune exigence actuelle de plateforme n’est déduite d’un ancien journal.
- L’ancienne tâche ponctuelle Envoyer lot Outlook 10 reste désactivée normalement : son lot BANK-011 à BANK-020 a déjà été envoyé. Ne pas la réactiver pour le rattrapage.
- Anomalies non corrigées pendant cet audit : états descriptifs LinkedIn obsolètes dans outreach_policy.json ; section today du runtime encore datée du 13 septembre ; prompt de veille contenant CDI ou CDD malgré la consigne enregistrée CDI uniquement.
- Le 17 septembre est une journée tampon prévue au plan, mais aucun créneau de lot email initial n’y figure actuellement dans la routine.
- Aucun envoi ni changement d’autorisation, de quota, de calendrier ou d’état de tâche effectué pendant cet audit.

## Priorités

1. Réponse humaine ou entretien.
2. Message LinkedIn dû après acceptation.
3. Relance due sans réponse.
4. Nouvelle invitation LinkedIn avant 13 h.
5. Nouvel email initial selon le calendrier et les quotas.

## Verrous

- Clé d’idempotence : `contact_id + channel + sequence_step + thread_id`.
- Réservation atomique avant action, confirmation après preuve dans Envoyés ou dans le fil LinkedIn.
- Arrêt immédiat si GitHub ne peut pas enregistrer l’action.
- Arrêt LinkedIn sur CAPTCHA, avertissement, limite ou perte de session.
- Arrêt du lot sur limite fournisseur, problème d’authentification, pièce jointe non confirmée ou état incertain.
- Aucun premier contact après le 17 septembre 2026 à 16 h Europe/Paris.

## Règle des rebonds

Un rebond permanent arrête uniquement les emails et relances du contact concerné, conserve la preuve et ajoute ce contact à la file LinkedIn sans doublon ; aucun taux global de rebonds ne suspend la campagne.

## Autorisation LinkedIn permanente

Depuis le 11 septembre 2026 à 15 h 06 Europe/Paris, Yann autorise l’envoi sans nouvelle confirmation de routine des messages initiaux et relances LinkedIn déjà validés lorsque l’identité/URL, la relation, le fil, l’absence de réponse humaine et l’échéance sont vérifiés. Les CAPTCHA, restrictions, pertes de session, ambiguïtés de destinataire ou d’envoi, réponses humaines et échecs de persistance restent bloquants.

## Fenêtre quotidienne LinkedIn

- Jusqu’à 16 h 30 Europe/Paris : une acceptation peut encore être traitée le jour même si le délai minimal et les autres contrôles permettent un envoi avant l’arrêt.
- Après 16 h 30 : toute nouvelle acceptation est journalisée `DEFERRED_TO_NEXT_DAY_0830` et toutes ses actions restantes sont reportées au lendemain à 8 h 30.
- À partir de 16 h 40 : aucune nouvelle action LinkedIn ne commence ni ne part.
- À 8 h 30 : les reports de la veille sont repris en priorité, après vérification de l’identité, du fil et de l’absence de réponse humaine.


## Correctif du 14 septembre 2026 — Lots email sécurisés

La routine doit rester active après un refus de validation de routine déjà couvert par l’autorisation explicite de Yann ou après un délai transitoire d’indexation du dossier Envoyés. Elle effectue jusqu’à deux contrôles bornés de confirmation. En cas de résultat toujours incertain, elle arrête uniquement la boîte et le lot concernés, conserve la routine active pour le créneau suivant et reprend depuis l’état GitHub. Une suspension complète reste réservée à une perte d’authentification, une limite fournisseur, un conflit GitHub, un destinataire ambigu ou un résultat d’envoi non résolu.


### Créneaux exacts du moteur de premiers emails — correctif du 14 septembre 2026

Le moteur est réparti en cinq tâches actives et indépendantes utilisant le même verrou GitHub : 08:20, 09:20, 10:20, 13:40 et 14:40 Europe/Paris. Cette séparation remplace le calendrier RDATE qui ne calculait aucune prochaine exécution. Les créneaux se terminent le 16 septembre 2026 ; aucun premier contact n’est autorisé après le 17 septembre à 16:00. Toutes les tâches relisent Envoyés et l’état GitHub avant chaque lot, excluent BANK-031 à BANK-050 déjà confirmés et conservent le plafond glissant de 50 messages sortants par boîte.
