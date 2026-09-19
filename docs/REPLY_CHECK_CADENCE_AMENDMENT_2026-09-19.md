# Contrôle des réponses LinkedIn toutes les quatre heures

Clé : `REPLY_CHECK_EVERY_4H_2026_09_19`.
Date : 19 septembre 2026. Fuseau : Europe/Paris.
Automatisation existante : `6aaa837153108191a214f345a13aba6a` — Contrôler LinkedIn campagne.

## Portée et priorité

Ce changement applique la demande de contrôle des réponses toutes les quatre heures au contrôle LinkedIn. Il ne modifie pas les contrôles email, le déclencheur Gmail/BPCE, les alertes emploi, les modèles validés, les quotas, les règles d'éligibilité ni les échéances des séquences. Il prévaut sur les anciennes mentions de contrôle LinkedIn horaire. Les amendements d'outreach existants restent applicables.

## Contrôles et envois sont deux fonctions distinctes

Contrôle périodique des réponses : 00:30, 04:30, 08:30, 12:30, 16:30, 20:30, soit toutes les quatre heures en heure locale.

Lots d'invitations inchangés : 08:30, 09:30, 12:30, 14:30.
Lots d'ouvertures/FU1/FU2 inchangés : 08:30, 12:30, puis rattrapage final à 14:30.

Le calendrier unique est l'union de ces créneaux : 00:30, 04:30, 08:30, 09:30, 12:30, 14:30, 16:30, 20:30. Les créneaux supplémentaires de contrôle ne créent jamais un lot d'outreach ni du quota supplémentaire. Les contrôles ciblés des fils juste avant tout envoi restent obligatoires même entre deux vérifications périodiques. Toute exécution retardée conserve l'identité de son lot prévu et sa clé d'idempotence.

Les passages de 00:30, 04:30 et 20:30 sont strictement sans envoi. À 16:30, seules les courtoisies déjà autorisées, réellement admissibles et revalidées peuvent être envoyées ; aucun outreach supplémentaire.

## Critères outreach / réponse préservés

- Aucun outreach à partir de 17:30 inclus : invitation, ouverture, FU1/FU2 et autres sollicitations.
- Aucune réponse ni aucun autre message sortant à partir de 18:00 inclus.
- Les réponses/courtoisies ne consomment aucun quota d'outreach.
- Après une limite horaire, classer et persister sans envoi. Reprise au premier lot autorisé du lendemain, normalement 08:30, avec nouvelle vérification et conservation de l'échéance et de la priorité initiales.
- Toute réponse humaine ferme les relances de candidature sur les deux canaux. Préserver les exclusions, les redirections manuelles, les oppositions, les absences, les règles de non-duplication et le maximum d'une courtoisie après un retour défavorable éligible.
- Une vérification périodique n'autorise pas la rédaction/envoi automatique d'une réponse non couverte par une autorisation existante.

## Preuves et blocages

Vérifier les conversations avec un outil LinkedIn authentifié réellement disponible. La recherche de profils ne donne pas accès aux messages. Sans capacité adaptée, conserver `BLOCKED_LINKEDIN_CAPABILITY` : ne pas prétendre avoir vérifié les conversations ni détecté zéro réponse. Ne jamais avancer un curseur de lecture sans lecture effective et persistance.

Une planification active n'est pas une preuve de fonctionnement de bout en bout. Les confirmations réellement imposées à l'action, CAPTCHA, restrictions, authentification expirée, identité ambiguë, envoi incertain et échec de persistance restent des blocages. Aucun contournement ni renvoi incertain. Deux récupérations techniques maximum par incident ; aucune auto-désactivation.

## Vérification de configuration du 19 septembre 2026

Le service d'automatisation a confirmé la mise à jour de l'automatisation existante à `2026-09-19T07:45:38.038844Z`, avec `is_enabled=true` et `timing_mode=exact_schedule`.

Calendrier confirmé :

```ical
BEGIN:VEVENT
DTSTART;TZID=Europe/Paris:20260918T143000
RRULE:FREQ=DAILY;BYHOUR=0,4,8,9,12,14,16,20;BYMINUTE=30;BYSECOND=0
END:VEVENT
```

Le connecteur LinkedIn disponible dans la session ne propose que la recherche de profils ; la recherche de capacité complémentaire n'a pas fourni d'accès authentifié utilisable aux conversations. Statut du contrôle des messages dans cette session : `BLOCKED_LINKEDIN_CAPABILITY`. Aucune conversation relue et aucun message envoyé dans cette modification. Aucune conclusion sur la présence ou l'absence de nouvelles réponses.
