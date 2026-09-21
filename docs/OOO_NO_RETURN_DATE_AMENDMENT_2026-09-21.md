# Absences sans date de retour — règle prioritaire du 21 septembre 2026

Clé : `OOO_NO_RETURN_DATE_STOP_2026_09_21`.
Source : instruction directe de Yann du 21 septembre 2026.
Périmètre : campagne bancaire, Gmail, Outlook et absence de contournement par LinkedIn ou Email 2.

## Priorité

Ce texte remplace exclusivement les anciennes règles proposant, après une absence sans date, une suspension de cinq jours ouvrés suivie d'un recontrôle ou une reprise sur un retour simplement supposé. Il prévaut sur ces dispositions dans `docs/AUTOMATION_POLICY_FINAL.md`, `docs/FOLLOWUP_EXECUTION_AMENDMENT_2026-09-17.md`, les configurations, projections, files et anciens prompts. Les autres règles, autorisations, modèles, quotas et calendriers restent inchangés.

## 1. Absence sans date explicite de retour

- Ne plus contacter automatiquement cette personne dans la campagne.
- Classer `OOO_NO_RETURN_DATE_STOPPED`, avec `next_followup_at = null` et aucune échéance de réactivation automatique.
- Annuler les actions non envoyées : FU1, FU2, relance de demande manuelle, report de relance et tout autre outreach visant à contourner cette absence. Conserver l'historique et les preuves ; ne jamais effacer une confirmation d'envoi ni un verrou incertain.
- Ne pas proposer à Yann une relance manuelle qui contournerait cette exclusion.
- Ne pas reprogrammer après cinq jours, ne pas déduire un retour de l'écoulement du temps, de l'absence de nouveau répondeur, d'une activité LinkedIn ou du quota à remplir.
- Ne pas utiliser Email 2, une autre boîte ou LinkedIn pour contourner l'arrêt.
- La clôture ne peut pas être levée par une reconstruction de file, un nouveau lot, une restauration ou une mise à jour de modèle. Seule une instruction explicite ultérieure de Yann autorisant la reprise peut la lever. Une réponse humaine ultérieure est signalée à Yann, mais ne rouvre pas automatiquement les relances de candidature.
- Une réponse d'absence n'est ni une absence de réponse ordinaire ni un refus : aucun message de courtoisie ou de demande de transmission ne lui est envoyé automatiquement.

## 2. Absence avec date explicite de retour

Conserver la règle précédemment explicitement validée : retour réel R + deux jours ouvrés, à la même heure locale lorsque celle-ci est connue, puis premier lot autorisé à cette échéance ou après. Aucun envoi pendant l'absence ni le jour du retour.

Si le message indique une absence jusqu'au D inclus, R est le premier jour ouvré suivant D, puis ajouter deux jours ouvrés. Ne pas confondre dernier jour d'absence et jour de retour. Une date ambiguë ou insuffisante pour établir R ne permet aucun envoi et relève de l'arrêt sans date exploitable, avec la réserve exacte conservée.

Une nouvelle absence recalculera la suspension si elle donne une date exploitable ; si elle ne donne aucune date exploitable, appliquer l'arrêt de la section 1. Une réponse humaine ferme les relances selon la politique existante. Aucun envoi rétroactif, aucune étape supplémentaire, aucun renvoi d'une action déjà confirmée.

La formulation du 21 septembre « the day of the return close to » n'est pas une autorisation suffisamment claire pour remplacer l'ancien délai explicitement validé de +2 jours ouvrés par un envoi le jour du retour. Le délai +2 reste donc inchangé.

## 3. Actions déjà en attente et contrôles avant envoi

Cette règle s'applique aussi aux absences et actions déjà enregistrées avant le 21 septembre, pas seulement aux nouveaux messages. Au prochain traitement de chaque contact, et obligatoirement avant toute réservation ou envoi, rapprocher l'historique reçu, les classifications et les preuves de l'absence. Une ancienne échéance ou le statut READY ne vaut jamais autorisation contre cette règle.

Les classificateurs et l'orchestrateur annulent les actions non envoyées des contacts concernés et persistent l'arrêt avec : BANK-ID, boîte, message/fil source, classification, date de décision et identifiant du présent amendement. Conserver `original_due_at` pour audit mais aucune nouvelle date de contact. Ne jamais inventer une absence, un message source ou une date.

Le contrôle est une porte d'éligibilité obligatoire, avant le calcul du stock utilisable et avant chaque envoi. Si la couverture de l'historique ou la persistance n'est pas suffisante, différer le contact sans envoyer. Une file ancienne ne peut pas contourner cette porte.

## 4. Séparation des messages

Conserver les règles déjà en vigueur : relance externe dans la même boîte, le même fil et sous le même objet, sans pièce jointe, CC ni CCI. Les notifications et comptes rendus internes destinés à Yann restent distincts du corps envoyé au contact.

L'instruction du 21 septembre sur « the recipient should not see » ne précise pas l'élément à masquer. Aucune modification supplémentaire du corps validé, aucun destinataire caché, aucun changement de canal de livraison des comptes rendus et aucune désactivation globale des relances ne sont déduits de cette phrase. Le texte actuel peut être montré à Yann pour lever ce point.

## 5. Vérification

- Absence sans date, action FU1 READY : action exclue, aucune nouvelle échéance.
- Ancienne suspension de cinq jours échue : toujours exclue, jamais réactivée par le temps.
- Absence sans date sur Gmail et action prête sur Outlook/LinkedIn : arrêt respecté sur les deux canaux.
- Retour explicite R : pas d'envoi avant R + deux jours ouvrés et un lot autorisé.
- Réponse humaine ou envoi déjà confirmé : arrêt/idempotence inchangés.

Une modification de configuration ou de prompt n'est pas une preuve que tous les fils ont déjà été reclassés ni qu'un message a été envoyé. Les comptes rendus doivent distinguer ces états.
