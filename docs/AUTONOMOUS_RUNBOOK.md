# Runbook autonome — campagne bancaire

La politique autoritaire est `docs/AUTOMATION_POLICY_FINAL.md` version 2.0. Ce runbook décrit seulement l’ordre opérationnel.

## Début de chaque exécution

1. Lire intégralement la politique finale.
2. Lire l’état GitHub avec une révision fraîche.
3. Réconcilier le canal réel.
4. Classer les nouveaux événements.
5. Calculer les échéances, quotas et réserves.
6. Exécuter un destinataire à la fois.
7. Vérifier puis persister avant de continuer.

## Priorités

1. Réponses humaines et entretiens.
2. Relances déjà dues.
3. Messages LinkedIn dus après acceptation.
4. Invitations LinkedIn issues d’un rebond permanent.
5. Premiers emails dans la capacité non réservée.
6. Invitations LinkedIn pour emails vides.

## États

`READY → RESERVED → INITIAL_SENT → FU1_DUE → FU1_SENT → FU2_DUE → FU2_SENT → CLOSED_NO_REPLY`

Sorties : `HUMAN_REPLY`, `REJECTED`, `HARD_BOUNCE`, `AUTO_ABSENCE`, `SOFT_BOUNCE`, `AMBIGUOUS`.

## Erreur

Deux récupérations techniques au maximum. Ne jamais répéter un envoi incertain. Une routine récurrente reste active après l’arrêt de son exécution ; elle marque le canal dégradé et retente la lecture au passage suivant. Aucun contournement de CAPTCHA ou de restriction.
