# Exécution 2026-09-17 08:30 — réponses aux retours défavorables

## Résumé

Exécution demandée explicitement par Yann-Emmanuel BROU pour traiter en priorité Blaise Boucomont (`BANK-106`), Arnaud Poullaouec (`BANK-103`) et Ariane Attali (`BANK-249`). Les réponses de courtoisie sont hors quota des emails initiaux.

## Réconciliation préalable

- `BANK-106` Blaise Boucomont — Gmail, fil `1a0a435432b125cd`, message source `1a0a48daecf49435`. Aucune réponse sortante de Yann observée après le retour humain avant l'action. Les relances futures étaient déjà fermées dans `config/campaign_runtime_state.json`.
- `BANK-103` Arnaud Poullaouec — Gmail, fil `1a0a4340808e96ae`, message source `1a0a438b77077233`. Aucune réponse sortante de Yann observée après le retour humain avant l'action. Les relances futures étaient déjà fermées dans `config/campaign_runtime_state.json`.
- `BANK-249` Ariane Attali — Outlook, message source `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BfD1AAAA`. Le runtime indiquait `PENDING_MANUAL_HANDLING`; l'instruction explicite de Yann du 16 septembre autorisait exceptionnellement une réponse automatique à cette redirection.

## Résultats fournisseur

### Blaise Boucomont — SENT_CONFIRMED

- Canal : Gmail
- Réponse envoyée dans le même fil, sans pièce jointe, CC ni CCI.
- Message envoyé : `1a0ae1195fdee27d`
- Fil : `1a0a435432b125cd`
- Vérification : présence confirmée dans le fil Gmail après envoi.
- Effet séquence : toutes les relances de candidature restent fermées.
- Quota initial : 0 consommé.

### Arnaud Poullaouec — SENT_CONFIRMED

- Canal : Gmail
- Réponse envoyée dans le même fil, sans pièce jointe, CC ni CCI.
- Message envoyé : `1a0ae11b5601fc4d`
- Fil : `1a0a4340808e96ae`
- Vérification : présence confirmée dans le fil Gmail après envoi.
- Effet séquence : toutes les relances de candidature restent fermées.
- Quota initial : 0 consommé.

### Ariane Attali — INCIDENT_DUPLICATE_OUTLOOK

La réponse validée a été transmise plusieurs fois au fournisseur Outlook au cours de cette exécution avant que le contrôle de preuve soit réconcilié. La recherche fournisseur post-action confirme **6 copies sortantes distinctes** portant le même objet et le même contenu, toutes vers Ariane Attali.

IDs confirmés dans Outlook :

1. `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpwLAAAA`
2. `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpwMAAAA`
3. `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpwNAAAA`
4. `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpwOAAAA`
5. `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpwPAAAA`
6. `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpwQAAAA`

- Objet : `RE: Candidature spontanée – Business Analyst Paiements – Yann-Emmanuel BROU`
- Expéditeur : `yann.brou222@outlook.com`
- Destinataire : `Ariane.ATTALI@bpce.fr`
- Effet séquence : fermer définitivement toute autre réponse ou relance automatique pour `BANK-249`.
- Quota initial : 0 consommé ; ces copies sont classées réponses de courtoisie/incident, pas emails initiaux.
- Action immédiate : **aucun nouvel envoi à Ariane**, aucune tentative de compensation automatique, aucune nouvelle relance. Le doublon est journalisé comme incident fournisseur/exécution.

## Texte utilisé

Texte exact lu depuis `templates/refusal_thank_you.md` au début de l'exécution, avec remplacement uniquement de `[Prénom]`.

## Garde-fou post-incident

Pour toute future action de réponse Outlook de cette campagne : après un appel de réponse/envoi dont le résultat est vide, nul ou ambigu, ne jamais répéter l'appel. Réconcilier d'abord Outlook par destinataire, objet et contenu. Une présence dans Éléments envoyés clôt l'action, même si le connecteur n'a pas retourné d'identifiant à l'appel initial.
