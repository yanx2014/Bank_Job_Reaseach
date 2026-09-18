# PRIORITY AMENDMENT — LINKEDIN INVITATIONS WITHOUT FIXED END DATE (2026-09-18)

This amendment supersedes every statement below that stops new LinkedIn invitations on 17 September 2026 or any other fixed campaign date.

- New LinkedIn invitations continue every day while eligible prospects remain in the 500-contact registry.
- Daily and rolling-24-hour cap: 50 confirmed invitations.
- Invitation batches: 08:30, 09:30, 12:30 and 14:30 Europe/Paris.
- At every batch, send exactly min(50 minus confirmed invitations today, currently eligible prospects not already invited and not connected).
- The 08:30 batch must fill the daily invitation capacity immediately when enough eligible stock exists; 09:30 is the first recovery batch if it did not.
- Invitations remain separate from the 40-message daily quota for openings/FU1/FU2.
- Never send a duplicate, to an existing connection, pending invitation, ambiguous identity, terminal exclusion or outside the daily 17:30 cutoff. Platform restrictions and required action-time confirmations remain hard stops.
- The fixed 17 September deadline remains applicable only to new initial emails unless a later amendment changes it.

## Amendement prioritaire — lots de relances et absences (18 septembre 2026)

Clé : `RELANCES_BATCH_2026_09_18`. Cette section prévaut sur toute fréquence horaire ou règle d'absence contradictoire.

- Les relances email sont exécutées en deux lots quotidiens : **08:30** et **12:30 Europe/Paris**.
- Capacité maximale : **50 actions email sortantes par lot**, Gmail et Outlook combinés, tous types traités par l'orchestrateur de relances confondus. Le reliquat reste dû pour le lot suivant, sans envoi anticipé ni doublon.
- L'intervalle minimal de 12 secondes, l'envoi séquentiel, les vérifications multicanales et les limites techniques des fournisseurs restent obligatoires.
- Une réponse automatique d'absence suspend toutes les relances pendant l'absence et le jour du retour.
- Si le retour réel est attesté à la date R, la prochaine relance devient éligible à **R + 2 jours ouvrés**. Elle part au premier lot de 08:30 ou 12:30 postérieur à cette échéance.
- Si le message indique « absent jusqu'au D inclus », R est le premier jour ouvré suivant D ; ajouter ensuite deux jours ouvrés.
- Une nouvelle absence recalcule l'échéance. Une réponse humaine ferme la séquence. Sans date de retour, suspendre cinq jours ouvrés puis recontrôler, sans envoyer tant que le retour effectif n'est pas raisonnablement établi.

# Correction des workflows de relance et d’acceptation

Amendement : `FOLLOWUP_EXECUTION_2026_09_17`.
Date : 17 septembre 2026. Fuseau : Europe/Paris.
Source : demande de Yann de corriger les workflows/automatisations existants pour réaliser les relances et traiter les acceptations devenues éligibles.

Cet amendement complète `docs/AUTOMATION_POLICY_FINAL.md` version 2.0 et prévaut uniquement sur les points contradictoires ci-dessous. Les modèles validés, destinataires, exclusions, oppositions, quotas, délais minimaux, échéances et protections réelles des outils restent applicables. Aucun nouvel envoi initial ni nouvelle invitation après le 17 septembre 2026 à 17:30. Les séquences déjà ouvertes continuent jusqu’au 30 septembre 2026, avec arrêt quotidien des envois à 17:30.

## 1. Réutiliser les automatisations existantes

- Relances email : `6aa3de25268c81918d6652086042f615`.
- Acceptations et messages LinkedIn : `6aaa837153108191a214f345a13aba6a`.
- Classification Outlook : `6aa3bcb929708191ba4fee972deff43f`.
- Classification événementielle Gmail : `6aaa8300458481918589d232e38b7991`.

Conserver leurs identifiants et leurs déclenchements. Ne pas recréer des routines parallèles, des événements Gmail concurrents ou plusieurs tâches décalées pour simuler une fréquence supérieure à une heure.

## 2. Lecture fiable et reprise

Charger la politique, le présent amendement, le registre et l’état actuels sur `main`, puis les modèles nécessaires. Si `GitHub.fetch_file` retourne un contenu vide alors qu’un blob existe, ne conclure ni que le fichier est vide ni que la file est vide. Essayer `GitHub.fetch` sur l’URL Contents du même fichier, avec `?ref=main`, ou la ressource raw/blob autorisée. Paginer/lire la ressource retournée sans prendre une réponse tronquée pour le fichier complet. La lecture via l’URL Contents de l’état a effectivement renvoyé du contenu lors de cette correction.

Si les éléments requis restent illisibles ou incohérents, enregistrer `BLOCKED_STATE_READ`, conserver les preuves et les files, notifier le blocage et ne pas effectuer d’envoi non vérifiable. Ne jamais réinitialiser le registre, les compteurs, les verrous ou les statuts terminaux pour résoudre une lecture vide. Ne pas écraser une révision concurrente.

## 3. Découverte des relances email

L’orchestrateur email ne se limite pas à consommer les anciennes files. À chaque passage, rapprocher les séquences ouvertes du registre des fils Gmail/Outlook et des messages confirmés dans Envoyés. Détecter les envois initiaux et Email 2 admissibles non encore pris en compte, sans jamais les renvoyer. Recalculer les échéances par contact ; une ancienne valeur globale `next_due_at` ou un ancien compteur à zéro ne remplace pas ce calcul.

FU1 : deux jours ouvrés après l’envoi initial confirmé. FU2 : deux jours ouvrés après l’envoi réel confirmé de FU1. Il s’agit de deux dates de travail supplémentaires à la même heure locale, pas de 48 heures de présence au bureau. Lundi à vendredi ; jours fériés seulement selon le calendrier déjà fourni. Une échéance est un minimum, jamais une obligation d’envoyer avant les contrôles. Après FU2 sans réponse, fermer la séquence.

Rechercher également les nouvelles demandes rédigées manuellement par Yann dans les messages envoyés de la campagne. Créer ou actualiser `pending_manual_request_followups` si le dernier message humain significatif contient une question/demande explicite, est confirmé envoyé et n’a reçu aucune réponse ultérieure. Une seule relance dédiée à deux jours ouvrés. Exclure simples remerciements, informations, confirmations, réponses de courtoisie après refus et cas ambigus. Conserver la clé `contact_id+email+manual_request_fu1+thread_id+source_message_id` et les anciennes preuves ; aucune recréation d’une action déjà terminée.

Les curseurs d’entrants et d’envoyés doivent être distincts. Ne les avancer qu’après traitement et persistance des éléments concernés. Parcourir toutes les pages nécessaires et reprendre toute portion non examinée ; une recherche partielle ne permet pas de conclure qu’aucune réponse ou aucun envoi n’existe.

## 4. Un seul expéditeur email

Les classificateurs Gmail et Outlook lisent, classent, ferment/suspendent les séquences et alimentent les files. Ils n’envoient plus directement de réponses de courtoisie. L’orchestrateur des relances est le seul expéditeur email pour : réponses de courtoisie autorisées, relances de demandes manuelles, FU1 puis FU2. Cette séparation évite que l’arrivée d’un email et le passage horaire envoient simultanément une même réponse.

Avant chaque envoi : vérifier destinataire, fil, historique envoyé et reçu, absence d’opposition/réponse humaine, réservations et preuves déjà présentes. Réutiliser les clés d’idempotence historiques ; reconnaître leurs éventuels alias plutôt que créer une seconde autorisation pour la même étape. Même boîte, même fil et même objet, sans pièce jointe, CC ni CCI. Modèles exacts actuels inchangés. Respecter au moins 12 secondes après confirmation et persistance de l’envoi précédent. Les relances et courtoisies restent hors quota d’emails initiaux.

Une réponse humaine ferme les FU1/FU2 de candidature sur tous les canaux. Pour un contact ayant une séquence LinkedIn associée, vérifier aussi ce fil avant l’envoi ; s’il est inaccessible, différer les actions dépendantes sans bloquer artificiellement les autres contacts dont l’absence de séquence LinkedIn est attestée. Ne pas assimiler indisponibilité du canal à absence de réponse.

Les critères `UNFAVORABLE_REPLY_2026_09_16` restent inchangés : pas de réponse automatique aux redirections, oppositions, réponses neutres, cas ambigus ou retours déjà traités. Les courtoisies ne rouvrent aucune séquence et ne créent aucune relance manuelle, même si le modèle contient une demande de transmission.

## 5. Acceptations LinkedIn et messages éligibles

À chaque passage, contrôler les nouvelles acceptations ET les acceptations déjà enregistrées sans message initial confirmé, y compris celles antérieures à une restauration. Conserver le premier `first_observed_at` connu ; ne jamais le remettre à l’heure du contrôle suivant. Utiliser `accepted_at` seulement s’il est attesté. Sinon, échéance minimale = première observation fiable + 10 minutes.

Comparer l’heure courante à chaque échéance persistée et traiter les messages devenus éligibles, les reports et les FU1/FU2 dues. Ne pas exiger une nouvelle acceptation pour reprendre un message déjà prêt. Conserver le modèle initial final validé le 16 septembre et les modèles FU1/FU2 ; vérifier variables, BANK-ID, URL, relation de premier niveau, fil, historique et absence de réponse humaine.

Le contrôle reste horaire. Aucun envoi exactement à +10 minutes ni webhook LinkedIn n’est garanti ou prétendu. Les messages après acceptation et les relances ne consomment pas le quota d’invitations. La fin des nouvelles invitations ne ferme pas une séquence LinkedIn déjà ouverte.

## 6. Autorisation et capacité réelle d’envoi

L’autorisation de Yann porte sur les messages et relances validés des contacts de cette campagne. Ne pas ajouter une nouvelle validation de routine du texte/destinataire lorsqu’elle a déjà été donnée et que les contrôles concordent.

Cette autorisation ne crée aucune capacité technique et ne supprime aucune confirmation réellement imposée par un outil ou la plateforme. Le fait qu’une exécution soit planifiée ne suffit pas, à lui seul, à prouver une obligation universelle de confirmation. Évaluer la capacité du moyen effectivement disponible dans l’exécution et respecter ses instructions.

- Si un outil authentifié autorise l’action et que tous les contrôles sont satisfaits, exécuter l’action validée et vérifier le résultat dans le fil.
- Si l’outil impose effectivement une confirmation au moment de l’action, conserver `AWAITING_REQUIRED_TOOL_CONFIRMATION`, préparer le lot exact et présenter la confirmation requise sans contournement.
- Si aucun outil permettant de lire/envoyer sur LinkedIn n’est disponible, enregistrer `BLOCKED_LINKEDIN_CAPABILITY`. Un connecteur de recherche de profils n’est pas un accès à la messagerie. Ne pas annoncer « aucune nouvelle acceptation » faute d’avoir pu vérifier.
- CAPTCHA, restriction, reconnexion ou résultat incertain : arrêt ciblé, preuve, notification et aucune tentative de contournement.

La règle générale `READ_CLASSIFY_PREPARE` des anciennes configurations est remplacée par cette décision conditionnelle, mais les blocages réellement constatés et non résolus ne sont jamais effacés par la seule modification du présent texte. Réexaminer les anciens états d’attente sur preuves réelles avant toute action. Lors de cette correction, aucun accès navigateur LinkedIn authentifié n’a pu être testé dans la session interactive ; l’envoi autonome de bout en bout reste donc non validé.

## 7. Reprise et preuve de fonctionnement

Reprendre d’abord les actions en retard encore admissibles, notamment les quatre FU1 LinkedIn signalées pour BANK-206, BANK-213, BANK-175 et BANK-235, après relecture des fils. Ne pas traiter ces identifiants comme une preuve actuelle d’absence de réponse. Ne pas envoyer toutes les étapes en retard en une fois : FU2 dépend toujours de la date réelle de FU1.

Chaque contrôle distingue : nouvelles demandes/acceptations détectées, actions dues, envois confirmés, doublons évités, annulations après réponse, reports et blocages avec cause et ancienneté. Toute action due non envoyée doit conserver sa cause ; elle ne disparaît pas de la file.

Une erreur transitoire n’entraîne pas l’auto-désactivation. Deux récupérations techniques bornées au maximum ; persister puis laisser la routine active pour le prochain passage. Notifier à l’apparition/changement d’un blocage ou lorsqu’un lot devient prêt, et rappeler le reliquat au bilan quotidien sans répétition horaire inutile.

Une tâche activée ou un déclenchement récent ne prouve pas un envoi. Le statut `SENT_CONFIRMED` exige la présence vérifiée dans Envoyés ou dans le fil LinkedIn. Toute modification de configuration est distincte d’un test d’exécution et d’une preuve d’envoi.
