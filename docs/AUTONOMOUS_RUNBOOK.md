# Runbook autonome — prospection emploi bancaire

## État opérationnel

La détection Gmail est événementielle. Outlook et LinkedIn sont réconciliés toutes les heures. Les invitations LinkedIn sont exécutées à 12 h 15 puis 14 h, avec priorité aux messages et relances. Les relances email sont évaluées toutes les heures. Le tableau de bord est réconcilié à 21 h 15.

Les premiers emails et les relances ont leurs déclencheurs configurés, mais tout envoi email sortant dépend du verrou central `config/campaign_runtime_state.json`.

## Machine d’état par contact

`READY → RESERVED → INITIAL_SENT → FU1_DUE → FU1_SENT → FU2_DUE → FU2_SENT → CLOSED`

Sorties immédiates :

- `HUMAN_REPLY` : fermeture des relances et traitement prioritaire ;
- `AUTO_ABSENCE` : suspension jusqu’au premier jour ouvré autorisé ;
- `HARD_BOUNCE` : arrêt email et file LinkedIn sans doublon ;
- `SOFT_BOUNCE` : suspension et contrôle ultérieur ;
- `REJECTED` : fermeture ;
- `AMBIGUOUS` : revue, aucune action irréversible.

## Reprise du canal email

Le taux observé de rebonds définitifs est de 4/20, soit 20 %, alors que le seuil d’arrêt approuvé est de 5 % après vingt envois. Le verrou est donc fermé.

Pour rendre l’envoi initial réellement autonome, il manque une source autorisée de vérification d’existence des boîtes email. Une simple validation du format ou du domaine ne suffit pas. Après connexion de cette source, la routine devra vérifier la file restante, exclure les adresses invalides, lancer un petit canari, puis ouvrir le verrou seulement si le taux reste sous le seuil.

## Limite LinkedIn

Le navigateur cloud permet les actions, mais l’horodatage exact d’acceptation n’est pas toujours fourni. La routine horaire utilise alors la borne prudente `first_observed_at + 10 minutes`. Un délai exact à la minute ne peut pas être garanti par un déclencheur limité à une vérification horaire.
