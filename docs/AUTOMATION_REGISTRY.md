# Registre des automatisations de campagne

Mise à jour : 11 septembre 2026 — Europe/Paris.

| Routine | Déclenchement | État | Rôle |
|---|---|---|---|
| Classifier retours Gmail | Événement nouvel email Gmail | Active | Classer, arrêter/suspendre les relances, basculer les rebonds définitifs vers LinkedIn et tracer |
| Classifier retours Outlook | Toutes les heures | Active | Même traitement pour Outlook, avec curseur anti-doublon |
| Suivi prioritaire LinkedIn | Toutes les heures | Active | Acceptations, messages initiaux et relances validés envoyés sans confirmation de routine après vérification ; réponses surveillées ; aucun quota d’invitations |
| Invitations LinkedIn 8 h 30 | 8 h 30 du 12 au 17 septembre | Active | Messages échus d’abord, puis invitations éligibles |
| Reliquat LinkedIn 11 h | 11 h du 12 au 17 septembre | Active | Compléter avant 13 h sans dépasser 50/24 h |
| Lots email sécurisés | Créneaux approuvés du 12 au 16 septembre | Active | Envoyer les lots initiaux selon les quotas, contrôles et protections anti-doublon |
| Relances email dues | Toutes les heures à partir du 14 septembre | Active | Relancer dans le fil, avec arrêt sur réponse/rebond/absence |
| Bilan campagne quotidien | 21 h 15 jusqu’au 30 septembre | Active | Réconcilier les canaux et mettre à jour les métriques |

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

