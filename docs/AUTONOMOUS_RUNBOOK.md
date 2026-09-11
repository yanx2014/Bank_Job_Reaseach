# Runbook autonome — prospection emploi bancaire

## État opérationnel

La détection Gmail est événementielle. Outlook et LinkedIn sont réconciliés toutes les heures. Les invitations LinkedIn sont exécutées à 8 h 30 puis 11 h et terminées avant 13 h, avec priorité aux messages et relances. Les relances email sont évaluées toutes les heures. Le tableau de bord est réconcilié à 21 h 15.

Les premiers emails et les relances ont leurs déclencheurs configurés et le canal email est ouvert.

## Machine d’état par contact

`READY → RESERVED → INITIAL_SENT → FU1_DUE → FU1_SENT → FU2_DUE → FU2_SENT → CLOSED`

Sorties immédiates :

- `HUMAN_REPLY` : fermeture des relances et traitement prioritaire ;
- `AUTO_ABSENCE` : suspension jusqu’au premier jour ouvré autorisé ;
- `HARD_BOUNCE` : arrêt email et file LinkedIn sans doublon ;
- `SOFT_BOUNCE` : suspension et contrôle ultérieur ;
- `REJECTED` : fermeture ;
- `AMBIGUOUS` : revue, aucune action irréversible.

## Traitement des rebonds email

Le taux global de rebonds ne suspend jamais la campagne. Chaque rebond permanent arrête uniquement la séquence email du contact concerné, conserve la preuve, classe le retour et ajoute ce contact à la file LinkedIn sans doublon. Les autres envois continuent selon le calendrier et les quotas.

## Limite LinkedIn

Le navigateur cloud permet les actions, mais l’horodatage exact d’acceptation n’est pas toujours fourni. La routine horaire utilise alors la borne prudente `first_observed_at + 10 minutes`. Un délai exact à la minute ne peut pas être garanti par un déclencheur limité à une vérification horaire.


## Hygiène du navigateur cloud

- Ne traiter que les pages ouvertes par l’automatisation dans le navigateur cloud.
- Ne jamais consulter, modifier ni fermer les pages préexistantes appartenant à l’utilisateur.
- Dès qu’une page ouverte par l’automatisation n’est plus nécessaire, la fermer après vérification et journalisation de l’action.
- En cas d’incertitude sur l’origine d’une page, ne pas la manipuler.
