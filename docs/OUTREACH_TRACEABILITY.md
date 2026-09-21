# Traçabilité de la prospection

Toute exécution manuelle ou automatique de la campagne doit être consignée dans ce dépôt privé.

- Relire la politique et les derniers journaux avant toute action.
- Pour chaque invitation, message, relance, réponse, acceptation, rejet, report ou erreur, conserver l'identifiant BANK, le canal, le profil concerné, l'horodatage avec fuseau, le résultat observé et la preuve utile.
- Distinguer tentative, envoi confirmé, état incertain, doublon évité et action bloquée. Un clic seul ne prouve pas l'envoi.
- Mettre à jour le journal après chaque action externe, avant de passer au contact suivant. En cas d'échec de sauvegarde, interrompre les nouveaux envois et réconcilier.
- Ne jamais retenter un envoi incertain sans vérifier l'historique LinkedIn ou les éléments envoyés.
- Conserver les événements antérieurs. Relire la version actuelle et fusionner les changements en cas de conflit GitHub.
- Actualiser docs/OUTREACH_METRICS.md en fin de lot. Utiliser Gmail / Outlook et des ratios avec /.
- Les messages restent dans des fichiers Markdown ou dans les templates et leurs variables. Aucun message complet dans le CSV.
- Ne conserver aucun mot de passe, cookie, jeton ou code de connexion.
- Toute modification d'automatisation doit conserver identifiant, règle, calendrier, état réel et résultat du service dans le dépôt.

Journal LinkedIn du 11 septembre : data/outreach_batches/2026-09-11_linkedin_execution.json.
Les cinq invitations du pilote sont le solde initial et ne doivent pas être recomptées comme nouveaux événements.

## Exécution LinkedIn prioritaire — 2026-09-11T11:02:16.094Z

- BANK-115 — Essi King : profil exact et relation de premier niveau confirmés ; nouveau fil vide ; aucune réponse humaine ; accepted_at inconnu ; first_observed_at = 2026-09-11T10:21:18.632Z ; délai prudent de dix minutes écoulé.
- BANK-218 — Hajar Nakiri : profil exact et relation de premier niveau confirmés ; nouveau fil vide ; aucune réponse humaine ; accepted_at inconnu ; first_observed_at = 2026-09-11T10:21:18.632Z ; délai prudent de dix minutes écoulé.
- Résultat : aucun texte saisi et aucun message envoyé. Le navigateur impose une confirmation humaine au moment de la communication représentative et avant la transmission des coordonnées présentes dans le modèle.
- Mesure de sécurité : arrêt sans contournement ; automation `6aa3b0916ed4819195e7d575d189e5a4` suspendue pour éviter des tentatives horaires vouées au même blocage.
- Preuve détaillée : `data/outreach_batches/2026-09-11_linkedin_execution.json`.


## Exécution LinkedIn confirmée — 2026-09-11T13:28:12+02:00

- Confirmation d’action reçue pour Essi King et Hajar Nakiri.
- BANK-115 — Essi King — profil vérifié : https://www.linkedin.com/in/essi-king-106a1b9/ — message personnalisé envoyé et visible dans le fil à 11:27 dans l’interface LinkedIn.
- BANK-218 — Hajar Nakiri — profil vérifié : https://www.linkedin.com/in/hajar-nakiri-b62b0983/ — message personnalisé envoyé et visible dans le fil à 11:27 dans l’interface LinkedIn.
- Aucun CAPTCHA, avertissement, restriction ni réponse humaine observé pendant ces deux envois.
- Compteur consolidé : 6 / 6 messages initiaux après acceptation ; file prioritaire vide.


## Contrôle des retours Outlook — 2026-09-11T13:41:32+02:00

- Reprise sûre depuis le dernier contrôle documenté `2026-09-11T09:12:51.848Z`, car `outlook_last_processed_received_at` était nul.
- Trois messages postérieurs inspectés et exclus comme hors campagne : rappel INSEAD, création du compte candidat Crédit Mutuel Arkéa et confirmation de modification de mot de passe.
- Aucun retour humain, absence automatique, rebond, accusé ou rejet lié aux contacts `BANK-001` à `BANK-020`.
- Aucun statut de contact ni calendrier de relance modifié ; aucune bascule LinkedIn nécessaire.
- Aucun lien cliqué et aucun accès Gmail.
- Curseur persistant : reçu à `2026-09-11T09:18:10Z`, identifiant Outlook `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH5BhvqAAAA`.


## Contrôle LinkedIn prioritaire — 2026-09-11T14:43:57+02:00

- BANK-115 — Essi King et BANK-218 — Hajar Nakiri : leurs messages initiaux envoyés à 11:27 sont visibles ; aucune réponse humaine ; renvoi évité.
- BANK-173 — Mehdi Quarmochi — profil vérifié : https://www.linkedin.com/in/mehdi-quarmochi/ — relation de premier niveau confirmée et fil de composition vide.
- `accepted_at` : inconnu et non inventé ; `first_observed_at` : `2026-09-11T12:08:39.961Z` ; première heure sûre d’envoi : `2026-09-11T12:18:39.961Z` ; délai écoulé.
- Aucun message antérieur et aucune réponse humaine observés pour BANK-173 ; aucun CAPTCHA, avertissement ou restriction.
- Message initial non saisi et non envoyé : une confirmation au moment de l’action est requise. Résultat certain ; aucune tentative ambiguë.
- Preuve détaillée : `data/outreach_batches/2026-09-11_linkedin_execution.json`.


## Contrôle des retours Outlook — 2026-09-11T14:58:29+02:00

- Reprise exclusive après le curseur `2026-09-11T09:18:10Z`.
- Un nouveau message reçu à `2026-09-11T12:24:59Z` a été examiné : IELTS Advantage, « From stuck at 6.0 to a new life in Canada ».
- Classement : exclu, sans lien avec la campagne `Bank_Job_Reaseach` ; aucune classification de retour de candidature et aucun effet sur une séquence.
- Identifiant Outlook : `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH52B2UAAAA`.
- Aucun lien cliqué ; Gmail non consulté ; aucun changement de contact, relance ou file LinkedIn.
- Curseur Outlook persistant avancé à `2026-09-11T12:24:59Z`.

## Autorisation permanente et envoi LinkedIn — 2026-09-11T15:06:24+02:00

- Yann autorise explicitement l’envoi sans nouvelle confirmation de routine des messages LinkedIn déjà validés dès que l’identité et l’URL du destinataire, la relation de premier niveau, l’absence de message ou réponse dans le fil et le délai minimal de dix minutes sont tous vérifiés.
- Cette autorisation couvre les messages initiaux assemblés depuis `templates/message_motivation.md` et les variables validées, ainsi que les relances issues de `templates/follow_up_messages.md` arrivées à échéance sans réponse humaine.
- Les motifs d’arrêt restent : destinataire ambigu, CAPTCHA, avertissement ou restriction LinkedIn, perte d’authentification, résultat d’envoi incertain, réponse humaine/refus et échec de persistance GitHub.
- BANK-173 — Mehdi Quarmochi — https://www.linkedin.com/in/mehdi-quarmochi/ : relation de premier niveau et destinataire exact vérifiés ; fil vide avant envoi ; `accepted_at` inconnu ; `first_observed_at` `2026-09-11T12:08:39.961Z` ; délai prudent écoulé.
- Message initial confirmé dans le fil à 13:05 affiché par LinkedIn ; aucun CAPTCHA, avertissement ou restriction. L’heure affichée par l’interface n’est pas utilisée comme preuve du fuseau.
- La page LinkedIn ouverte pour cette action a été fermée après vérification ; aucun autre onglet n’a été manipulé.
- Preuve structurée : `data/outreach_batches/2026-09-11_linkedin_execution.json`.

## Réponse humaine LinkedIn — 2026-09-11T15:37:37+02:00

- BANK-115 — Essi King — profil vérifié : https://www.linkedin.com/in/essi-king-106a1b9/.
- Message humain entrant affiché à 12:57 dans le fil et observé à 15:37:37 Europe/Paris : Essi précise qu’elle rejoindra prochainement un cabinet de conseil pour développer son offre Contrôle de gestion et propose un appel lundi à 11 h.
- Classement : `HUMAN_REPLY_POSITIVE` ; effet immédiat : arrêt définitif des relances LinkedIn pour BANK-115.
- Échange obtenu : appel fixé au lundi 14 septembre 2026 à 11:00 Europe/Paris. Il n’est pas compté comme entretien formel.
- Réponse de Yann déjà visible dans le fil à 13:17 : confirmation de l’appel. Aucun nouvel envoi n’a été effectué par ce contrôle.
- Les heures 12:57 et 13:17 sont celles affichées par LinkedIn ; leur fuseau n’est pas attesté séparément. Aucun CAPTCHA, avertissement, restriction ou perte de session observé.
- Contrôle des relations récentes : aucune acceptation postérieure à BANK-173 — Mehdi Quarmochi. Les autres fils suivis ne montrent aucune nouvelle réponse et aucune relance n’est échue.
- Preuve structurée : `data/outreach_batches/2026-09-11_linkedin_execution.json`.

## Contrôle des retours Outlook — 2026-09-11T15:45:22+02:00

- Reprise exclusive après le curseur `2026-09-11T12:24:59Z`.
- Un nouveau message reçu à `2026-09-11T13:41:31Z` a été examiné : Dropcontact, « ✅ Your first Dropcontact results - and what they reveal ».
- Classement : exclu, sans lien avec la campagne `Bank_Job_Reaseach` ; aucune classification de retour de candidature et aucun effet sur une séquence.
- Identifiant Outlook : `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH52B2VAAAA`.
- Aucun lien cliqué ; Gmail non consulté ; aucun changement de contact, relance ou file LinkedIn.
- Curseur Outlook persistant avancé à `2026-09-11T13:41:31Z`.

## Nouvelle règle de report LinkedIn — 2026-09-11T16:03:00+02:00

- Instruction de Yann : 16 h 30 Europe/Paris est la limite d’acceptation permettant un traitement potentiel le jour même ; toute acceptation observée après cette heure est reportée.
- 16 h 40 Europe/Paris est l’arrêt absolu des actions LinkedIn de la journée.
- Les actions restantes des contacts concernés sont marquées `DEFERRED_TO_NEXT_DAY_0830` et reprises le lendemain à 8 h 30 avant les autres actions, après contrôle du destinataire, du fil, du délai et de l’absence de réponse humaine.
- L’automatisation horaire prioritaire démarre désormais à 8 h 30 afin de traiter ces reports au créneau demandé.
- Les routines LinkedIn de 8 h 30 et 11 h portent la même règle ; leurs identifiants et leur état actif sont conservés.

## Contrôle des retours Outlook — 2026-09-11T17:04:39+02:00

- Reprise exclusive après le curseur `2026-09-11T13:41:31Z` ; le message portant exactement ce curseur a été exclu comme déjà traité.
- Deux nouveaux messages ont été examinés et exclus de la campagne : Dropcontact, « ✅ Your first Dropcontact results - and what they reveal », reçu à `2026-09-11T13:48:10Z`, et INSEAD Programmes Events, « Last chance: Explore the future of sustainable finance », reçu à `2026-09-11T14:18:03Z`.
- Classement : hors campagne pour les deux messages ; aucune classification de retour de candidature et aucun effet sur une séquence.
- Dernier identifiant Outlook traité : `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH52B2XAAAA`.
- Aucun lien cliqué ; Gmail non consulté ; aucun changement de contact, relance ou file LinkedIn.
- Curseur Outlook persistant avancé à `2026-09-11T14:18:03Z`.


## Bilan quotidien réconcilié — 2026-09-11T21:17:30+02:00

- Gmail : 10 envois initiaux confirmés ; 0 nouvelle réponse humaine ; 2 absences automatiques déjà classées ; 2 rebonds permanents déjà classés. Dernier message technique observé : `1a091dbfa33032b9`, promotion Tiege Hanley hors campagne.
- Outlook : 10 envois initiaux confirmés ; 0 nouvelle réponse humaine ; 2 rebonds permanents déjà classés. Un message postérieur au curseur a été exclu : Reddit, « Looking for An agency », reçu à `2026-09-11T19:03:49Z`, identifiant `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACARMAAAAKgGIAO5KxSIw3Hyrzl9l0AAH52FZOAAAA`.
- LinkedIn : 50 invitations envoyées ; 9 acceptations confirmées ; 7 messages initiaux envoyés ; 0 relance échue ; 1 personne ayant répondu humainement.
- BANK-206 — Anouar KOUROUT — https://www.linkedin.com/in/anouar-kourout-37101b76/ : relation de premier niveau confirmée ; `accepted_at` inconnu ; `first_observed_at` = `2026-09-11T21:17:30+02:00` ; aucun message envoyé après la fermeture quotidienne ; statut `DEFERRED_TO_NEXT_DAY_0830`, reprise prévue le 12 septembre à 08:30 Europe/Paris après contrôle du fil.
- BANK-213 — Divyanshu Gupta — https://www.linkedin.com/in/divyanshu-gupta-380632131/ : relation de premier niveau confirmée ; `accepted_at` inconnu ; `first_observed_at` = `2026-09-11T21:17:30+02:00` ; aucun message envoyé après la fermeture quotidienne ; statut `DEFERRED_TO_NEXT_DAY_0830`, reprise prévue le 12 septembre à 08:30 Europe/Paris après contrôle du fil.
- Leslie A. apparaît aussi parmi les relations du 11 septembre, mais aucune invitation de campagne ni BANK-ID correspondant n’a été retrouvé dans le journal LinkedIn du jour : elle n’est pas comptée dans les acceptations de campagne.
- Essi King a envoyé un message additionnel de courtoisie affiché à 13:42 dans le même fil. La classification reste `HUMAN_REPLY_POSITIVE`, les relances restent arrêtées et le nombre de contacts répondants reste 1.
- Taux réconciliés : acceptation LinkedIn 9 / 50 = 18,0 % ; messages après acceptation 7 / 9 = 77,8 % ; réponse LinkedIn 1 / 7 = 14,3 % ; réponse email 0 / 20 = 0,0 % ; entretiens 0 / 27 = 0,0 %.
- Déduplication : 66 personnes uniques approchées. Les quatre contacts basculés d’email vers LinkedIn après rebond ne sont pas recomptés.
- Rebonds permanents : 2 / 10 Gmail et 2 / 10 Outlook ; seule la séquence email de BANK-002, BANK-006, BANK-011 et BANK-012 est arrêtée. Les quatre preuves sont conservées et les quatre invitations LinkedIn sont déjà confirmées sans doublon.
- Canal email : `OPEN`. Aucun taux de rebond global ne suspend les envois.
- Blocages techniques réels : aucun ; session LinkedIn authentifiée, sans CAPTCHA, avertissement ni restriction pendant le contrôle. L’unique page ouverte pour ce bilan a été fermée après vérification.


## 2026-09-12T03:18:21+02:00 — Contrôle Outlook

- Curseur de départ exclusif : `2026-09-11T19:03:49Z`.
- Message examiné : `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH52B2YAAAA` reçu le `2026-09-12T00:09:41Z`.
- Expéditeur : `groupecreditagricole@profils.org` ; objet : « A new job matches your search criteria. ».
- Décision : `EXCLUDED_NON_CAMPAIGN` — alerte d’offres, sans correspondance avec un email d’outreach envoyé.
- Effet sur la séquence : aucun ; contacts, relances et métriques inchangés.
- Curseur Outlook avancé à `2026-09-12T00:09:41Z` ; aucun lien ouvert ; Gmail non consulté.


## 2026-09-12T08:30:14+02:00 — Contrôle LinkedIn prioritaire

- BANK-206 — Anouar KOUROUT — https://www.linkedin.com/in/anouar-kourout-37101b76/ : URL exacte ouverte ; nom, Groupe BPCE et relation de premier niveau affichés ; `accepted_at` reste inconnu et `first_observed_at` reste `2026-09-11T21:17:30+02:00`.
- Le destinataire Anouar KOUROUT a été sélectionné dans un écran « Nouveau message » ; éditeur vide, aucun message de campagne existant ni réponse humaine observés.
- BANK-213 — Divyanshu Gupta — https://www.linkedin.com/in/divyanshu-gupta-380632131/ : URL exacte ouverte ; nom, fonction « Business Analyst | Consultant MOA », Groupe BPCE et relation de premier niveau affichés ; `accepted_at` reste inconnu et `first_observed_at` reste `2026-09-11T21:17:30+02:00`.
- Le destinataire Divyanshu Gupta a été sélectionné dans un écran « Nouveau message » ; éditeur vide, aucun message de campagne existant ni réponse humaine observés.
- Les deux messages initiaux sont échus, mais aucune saisie et aucun envoi n’ont été effectués : le navigateur exige une confirmation au moment de cette communication externe.
- Aucune invitation n’a été lancée, car ces deux messages initiaux restent prioritaires. Aucun CAPTCHA, avertissement ou défaut de session n’a été observé.
- Pages ouvertes par cette exécution : onglets `142`, `143` et `144` ; les trois ont été fermés. Aucun onglet préexistant n’a été manipulé.
- Effet : `READY_AWAITING_ACTION_TIME_CONFIRMATION` pour BANK-206 et BANK-213 ; routine `6aa3bce9e81081919c2e1080572fba48` désactivée afin d’éviter des tentatives planifiées répétées impossibles à confirmer.
- Preuve structurée : `data/outreach_batches/2026-09-12_linkedin_execution.json`.


## 2026-09-12T08:52:21+02:00 — Contrôle Outlook

- Curseur de départ exclusif : `2026-09-12T00:09:41Z` ; le message portant exactement ce curseur a été exclu comme déjà traité.
- Nouveau message examiné : `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH6ZRMvAAAA`, reçu le `2026-09-12T06:24:34Z`, objet « Vos nouvelles offres BPCE ».
- Contenu réel contrôlé : alerte emploi annonçant « IT Data Architect (F/H) » chez Natixis CIB France, sans réponse à un email d’outreach ni référence à une candidature envoyée.
- Décision : `EXCLUDED_NON_CAMPAIGN` ; aucune classification de retour de candidature et aucun effet sur une séquence.
- Curseur Outlook avancé à `2026-09-12T06:24:34Z` ; aucun lien ouvert ; Gmail non consulté.


## 2026-09-12T09:02:04+02:00 — Événement Gmail

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0946c12df1f6b5:message_added`.
- Message réel récupéré : `1a0946c12df1f6b5`, fil `1a0946c12df1f6b5`, historique `9071857`.
- Expéditeur : Tiege Hanley <info@tiege.com> ; objet : « The Routine No One Taught You ».
- Contenu contrôlé : promotion commerciale pour une routine de soins de la peau, sans correspondance avec un contact, une candidature ou un envoi de `Bank_Job_Reaseach`.
- Décision : `EXCLUDED_NON_CAMPAIGN` ; aucune catégorie de retour attribuée et effet sur la séquence : `NONE`.
- Aucun lien, notamment de désinscription, n’a été ouvert ; Outlook non consulté.

## 2026-09-12T09:04:02+02:00 — Événement Gmail

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0946cb9fd489f4:message_added`.
- Message réel récupéré : `1a0946cb9fd489f4`, fil `1a0946cb9fd489f4`, historique `9071923`.
- Expéditeur : Loïc et Olga <contact@invest-malin.com> ; objet : « de chômage à 116 000 € en 2 mois ».
- Contenu contrôlé : promotion d’un atelier et d’une activité de conciergerie immobilière, sans correspondance avec un contact, une candidature ou un envoi de `Bank_Job_Reaseach`.
- Décision : `EXCLUDED_NON_CAMPAIGN` ; aucune catégorie de retour attribuée et effet sur la séquence : `NONE`.
- Aucun lien d’inscription ou de désinscription n’a été ouvert ; Outlook non consulté.

## 2026-09-12T09:17:51+02:00 — Contrôle LinkedIn prioritaire

- Priorité appliquée : messages initiaux reportés avant toute relance ou invitation.
- `BANK-206` — Anouar KOUROUT — `https://www.linkedin.com/in/anouar-kourout-37101b76/` : nom, URL, Groupe BPCE et relation de premier niveau revérifiés. Le fil exact a été ouvert avec Anouar sélectionné ; l’éditeur était vide et aucun message de campagne ni réponse humaine n’était affiché.
- `BANK-213` — Divyanshu Gupta — `https://www.linkedin.com/in/divyanshu-gupta-380632131/` : nom, URL, fonction Business Analyst | Consultant MOA, Groupe BPCE et relation de premier niveau revérifiés. L’ouverture du fil exact a été refusée par la politique d’URL du navigateur ; l’état du fil n’a donc pas été revérifié pendant ce passage.
- Décision : aucune action irréversible ; aucun texte saisi, aucun message ni invitation envoyé. Le délai prudent fondé sur `first_observed_at` est écoulé, mais `accepted_at` reste inconnu pour les deux contacts.
- Blocages : `ACTION_TIME_CONFIRMATION_REQUIRED` pour toute communication LinkedIn et `BROWSER_URL_POLICY` pour le contrôle du fil de BANK-213.
- Pages ouvertes par ce passage puis fermées : onglets `146` et `147` ; aucun onglet préexistant manipulé.
- Effet sur l’automatisation : `Suivi prioritaire LinkedIn` (`6aa3b0916ed4819195e7d575d189e5a4`) désactivée afin d’éviter des répétitions non interactives qui ne peuvent pas aboutir.

## 2026-09-12T09:18:44+02:00 — Événement Gmail

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0947b625a55cfe:message_added`.
- Message réel récupéré : `1a0947b625a55cfe`, fil `1a0947b625a55cfe`, historique `9071987`.
- Expéditeur : Katharine Viner <info@editorial.theguardian.com> ; objet : « The far right rises | Saturday Edition from the Guardian ».
- Contenu contrôlé : newsletter éditoriale du Guardian sur l’actualité politique européenne, sans correspondance avec un contact, une candidature ou un envoi de `Bank_Job_Reaseach`.
- Décision : `EXCLUDED_NON_CAMPAIGN` ; aucune catégorie de retour attribuée et effet sur la séquence : `NONE`.
- Aucun lien d’article, de soutien ou de désinscription n’a été ouvert ; Outlook non consulté.

## 2026-09-12T09:33:39+02:00 — Événement Gmail

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a09489044d09532:message_added`.
- Message réel récupéré : `1a09489044d09532`, fil `1a09489044d09532`, historique `9072057`.
- Expéditeur : Alec - Entrepreneurs.com <alec@entrepreneurs.com> ; objet : « x6 sur son CA, +500K€ signés, 13M€ de projection ».
- Contenu contrôlé : newsletter promotionnelle présentant des résultats clients et proposant un audit commercial, sans correspondance avec un contact, une candidature ou un envoi de `Bank_Job_Reaseach`.
- Décision : `EXCLUDED_NON_CAMPAIGN` ; aucune catégorie de retour attribuée et effet sur la séquence : `NONE`.
- Aucun lien d’audit ou de désinscription n’a été ouvert ; Outlook non consulté.

## 2026-09-12T09:48:03+02:00 — Événement Gmail

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a094964b5b9ad68:message_added`.
- Message réel récupéré : `1a094964b5b9ad68`, fil `1a094964b5b9ad68`, historique `9072140`.
- Expéditeur : « Lidl-fr® » <KfVE42hyF5n@tmni513azmzf7.fr> ; objet : « 🎉 yannebrou Vous avez gagné (1) 🎁 Friteuse à Air Silvercrest » ; libellé Gmail : `SPAM`.
- Contenu contrôlé : message promotionnel annonçant un faux gain et renvoyant vers un domaine de redirection sans rapport avec Lidl, sans correspondance avec un contact, une candidature ou un envoi de `Bank_Job_Reaseach`.
- Décision : `EXCLUDED_NON_CAMPAIGN` ; aucune catégorie de retour attribuée et effet sur la séquence : `NONE`.
- Aucun lien de redirection n’a été ouvert ; Outlook non consulté.

## 2026-09-12T10:00:51+02:00 — Événement Gmail

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a094a1fbd857af4:message_added`.
- Message réel récupéré : `1a094a1fbd857af4`, fil `1a094a1fbd857af4`, historique `9072163`.
- Expéditeur : L’Usine Digitale - Le Récap’ <usine-digitale@b2b.infopro-digital.com> ; objet : « Le meilleur de la semaine : Navier-Stokes : l’exploit d’OpenAI sous controverse ».
- Contenu contrôlé : newsletter hebdomadaire sur l’actualité numérique et technologique, sans correspondance avec un contact, une candidature ou un envoi de `Bank_Job_Reaseach`.
- Décision : `EXCLUDED_NON_CAMPAIGN` ; aucune catégorie de retour attribuée et effet sur la séquence : `NONE`.
- Aucun lien d’article n’a été ouvert ; Outlook non consulté.

## 2026-09-12T10:18:34+02:00 — Événement Gmail

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a094b1ca95e53a7:message_added`.
- Message réel récupéré : `1a094b1ca95e53a7`, fil `1a094b1ca95e53a7`, historique `9072234`.
- Expéditeur : Brico Dépôt <nepasrepondre@actu.bricodepot.com> ; objet : « Recevez des emails plus adaptés à vos projets ».
- Contenu contrôlé : demande d’activation du suivi des ouvertures afin de personnaliser les newsletters Brico Dépôt, sans correspondance avec un contact, une candidature ou un envoi de `Bank_Job_Reaseach`.
- Décision : `EXCLUDED_NON_CAMPAIGN` ; aucune catégorie de retour attribuée et effet sur la séquence : `NONE`.
- Aucun lien de préférence ou de personnalisation n’a été ouvert ; Outlook non consulté.

## 2026-09-12T10:34:19+02:00 — Événement Gmail

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a094c00fc07c398:message_added`.
- Message réel récupéré : `1a094c00fc07c398`, fil `1a094c00fc07c398`, historique `9072341`.
- Expéditeur : Auchan <newsauchan@newsletters.auchan.fr> ; objet : « Tic-tac... ces prix vont vous plaire😍 ».
- Contenu contrôlé : catalogue et avantages fidélité Auchan pour la semaine suivante, sans correspondance avec un contact, une candidature ou un envoi de `Bank_Job_Reaseach`.
- Décision : `EXCLUDED_NON_CAMPAIGN` ; aucune catégorie de retour attribuée et effet sur la séquence : `NONE`.
- Aucun lien de catalogue ou d’abonnement n’a été ouvert ; Outlook non consulté.


## 2026-09-12T10:36:10+02:00 — Contrôle Outlook

- Reprise après le curseur exclusif `2026-09-12T06:24:34Z` (message `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH6ZRMvAAAA`).
- Aucun message plus récent trouvé ; zéro retour lié à `Bank_Job_Reaseach` à classer.
- Décision : `NO_NEW_MESSAGE` ; effet sur les séquences : `NONE` ; curseur inchangé.
- Aucun lien de vérification ouvert ; Gmail non consulté.


## 2026-09-12T10:55:01+02:00 — Classification groupée de trois retours Gmail

- Événements traités une seule fois : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a094d0d882fb06a:message_added`, `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a094d0f26c56cae:message_added` et `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a094d116ab21ff0:message_added`.
- BANK-023 — Nicole Zannotti Mangamba — https://www.linkedin.com/in/nicole-zannotti-mangamba-02203619b/details/experience/ — message `1a094d0d882fb06a`, fil `1a094d08f3a54993`, historique `9072719` : `BOUNCE_DUR`, preuve `550 5.1.10 RESOLVER.ADR.RecipientNotFound` pour `nicole@bnpparibas.com`; relances email définitivement arrêtées; contact ajouté à la file LinkedIn sans doublon.
- BANK-026 — Anne de Limerville — https://www.linkedin.com/in/anne-de-limerville/details/experience/ — message `1a094d0f26c56cae`, fil `1a094d0a73befcf2`, historique `9072737` : `BOUNCE_DUR`, preuve `550 5.1.10 RESOLVER.ADR.RecipientNotFound` pour `anne@bnpparibas.com`; relances email définitivement arrêtées; contact ajouté à la file LinkedIn sans doublon.
- BANK-030 — Aurélien CLEMENT — https://www.linkedin.com/in/aur%C3%A9lien-clement-4849b735/details/experience/ — message `1a094d116ab21ff0`, fil `1a094d0c93202586`, historique `9072780` : `BOUNCE_DUR`, preuve `550 5.1.10 RESOLVER.ADR.RecipientNotFound` pour `ac@bnpparibas.com`; relances email définitivement arrêtées; contact ajouté à la file LinkedIn sans doublon.
- Nature : réponses automatiques de non-remise, aucune réponse humaine.
- Actions LinkedIn : mise en file uniquement; aucune invitation ni aucun message envoyé pendant ce contrôle.
- Liens de vérification : aucun lien cliqué. Outlook : non consulté.
- Effet global : le canal email reste `OPEN`; le taux de rebond ne suspend pas les autres contacts. Curseur Gmail avancé à `1a094d116ab21ff0` / historique `9072780`.


## 2026-09-12T11:05:45+02:00 — Reliquat LinkedIn de 11 h

- Session LinkedIn authentifiée ; aucun CAPTCHA, avertissement ni restriction observé.
- BANK-206 — Anouar KOUROUT — https://www.linkedin.com/in/anouar-kourout-37101b76/ : identité et relation « 1er » confirmées ; destinataire exact sélectionné dans une fenêtre « Nouveau message », éditeur vide, aucun message de campagne ni réponse humaine affiché ; décision `READY_AWAITING_ACTION_TIME_CONFIRMATION` ; aucun texte saisi et aucun envoi.
- BANK-213 — Divyanshu Gupta — https://www.linkedin.com/in/divyanshu-gupta-380632131/ : identité et relation « 1er » confirmées ; destinataire exact sélectionné dans une fenêtre « Nouveau message », éditeur vide, aucun message de campagne ni réponse humaine affiché ; décision `READY_AWAITING_ACTION_TIME_CONFIRMATION` ; aucun texte saisi et aucun envoi.
- Délai : `accepted_at` reste inconnu pour les deux contacts ; `first_observed_at=2026-09-11T21:17:30+02:00`, donc le délai minimal de dix minutes est dépassé sans inventer d’heure d’acceptation.
- Relances échues : 0. Invitations : 0, car les deux messages initiaux prioritaires restent non envoyés.
- Quota glissant : 45 invitations disposent d’horodatages exacts entre `2026-09-11T09:28:55.125Z` et `2026-09-11T10:46:12.991Z`; cinq invitations de référence n’ont pas d’heure exacte, donc capacité sûre retenue : 0 (`UNCERTAIN_BASELINE_TIMESTAMPS`).
- Pages ouvertes et fermées par ce passage : `148`, `149` ; aucun onglet antérieur manipulé.
- Effet : routine `6aa3bcebcff48191810a47acefb3749b` désactivée, car les exécutions non interactives ne peuvent pas satisfaire la validation exigée au moment exact de cette communication LinkedIn.


## 2026-09-12T11:47:49+02:00 — Contrôle Outlook

- Reprise après le curseur exclusif `2026-09-12T06:24:34Z` ; le message portant exactement ce curseur a été exclu comme déjà traité.
- Nouveau message examiné : `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACARMAAAAKgGIAO5KxSIw3Hyrzl9l0AAH6aCPvAAAA`, reçu le `2026-09-12T08:52:15Z`, expéditeur INSEAD Master Programmes <masters.programmes@info.insead.edu>, objet « No need to complete your INSEAD application all at once. ».
- Contenu réel contrôlé : rappel invitant Yann-Emmanuel à reprendre une candidature à un programme de master INSEAD, sans réponse à un email d’outreach ni référence à un contact de `Bank_Job_Reaseach`.
- Décision : `EXCLUDED_NON_CAMPAIGN` ; aucune classification de retour de candidature et aucun effet sur une séquence.
- Curseur Outlook avancé à `2026-09-12T08:52:15Z` ; aucun lien ouvert ; Gmail non consulté.


## Bilan quotidien réconcilié — 2026-09-12T21:15:20+02:00

- Gmail : 20 envois initiaux cumulés, dont 10 le 12 septembre ; 0 nouvelle réponse humaine après le curseur de campagne ; 5 rebonds permanents cumulés. Le curseur technique passe au message `1a09709af824e8d4`, historique `9075019`, promotion Activision hors campagne.
- Outlook : 10 envois initiaux cumulés, aucun nouvel envoi le 12 septembre ; 0 nouveau retour de campagne. Le message postérieur au curseur, `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACARMAAAAKgGIAO5KxSIw3Hyrzl9l0AAH6aCPxAAAA`, « Looking for an agency », reçu à `2026-09-12T19:04:42Z` pour Technfirms, est exclu.
- LinkedIn : 50 invitations cumulées ; 9 acceptations de campagne confirmées ; 7 messages initiaux confirmés ; 1 réponse humaine positive ; 1 appel obtenu ; 0 relance et 0 entretien formel.
- Contrôle des relations récentes : Divyanshu Gupta, Anouar KOUROUT, Mehdi Quarmochi, Hajar Nakiri, Souhaib MARZOUKI, Dorian Beuscart, Essi King, Brahim ATMANI et David DIGRIDI correspondent aux 9 acceptations de campagne. Leslie A. est exclue faute de BANK-ID ou de preuve d’invitation de campagne.
- BANK-206 et BANK-213 : messages initiaux échus depuis `2026-09-12T08:30:00+02:00`, mais aucun envoi confirmé. Prochaine reprise : créneau autorisé après contrôle du fil.
- Invitations LinkedIn du 12 septembre : `0 / 50`; fenêtre close à 16 h 40. Les routines de 8 h 30, 11 h et de suivi prioritaire sont désactivées. Blocages réels : validation exigée au moment de la communication et cinq horodatages historiques insuffisamment précis pour le plafond glissant.
- Lot Outlook du 12 septembre : `0 / 10`. La tentative BANK-031 a été rejetée avant création de message externe ; la routine de lot est désactivée.
- Déduplication : 76 personnes uniques = 30 contacts email + 50 invitations LinkedIn - 4 personnes déjà approchées par email puis invitées après rebond.
- Taux : acceptation LinkedIn `9 / 50 = 18,0 %` ; message après acceptation `7 / 9 = 77,8 %` ; réponse LinkedIn `1 / 7 = 14,3 %` ; réponses email Gmail / Outlook `0 / 20` et `0 / 10` ; rebonds Gmail / Outlook `5 / 20 = 25,0 %` et `2 / 10 = 20,0 %` ; entretiens `0 / 37 = 0,0 %`.
- Rebonds permanents : seule la séquence email de BANK-002, BANK-006, BANK-011, BANK-012, BANK-023, BANK-026 et BANK-030 est arrêtée. Les quatre premiers ont déjà une invitation LinkedIn confirmée ; les trois derniers sont mis en file sans doublon. Le canal email reste `OPEN` et aucun seuil global de rebonds ne suspend les autres contacts.
- Aucun CAPTCHA, avertissement LinkedIn, restriction ni déconnexion de messagerie observé pendant ce bilan. Aucun lien de vérification n’a été ouvert.
- La page LinkedIn créée pour ce contrôle (onglet `16`) a été fermée ; aucun onglet préexistant n’a été manipulé.


## Bilan quotidien réconcilié — 2026-09-13T21:15:51+02:00

- Gmail : 20 envois initiaux cumulés, aucun le 13 septembre ; 0 réponse humaine email et 5 rebonds permanents cumulés. Quatre messages postérieurs au curseur précédent ont été exclus comme newsletters ou promotions : `1a09bef4fd8c4130`, `1a09bfdb7321d393`, `1a09c06c24427886` et `1a09c0899d365128`. Effet séquence : `NONE` ; aucun lien ouvert.
- Outlook : 10 envois initiaux cumulés, aucun depuis le 11 septembre ; 0 réponse humaine email et 2 rebonds permanents cumulés. Le digest Reddit `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACARMAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BjsGAAAA`, reçu à `2026-09-13T19:09:57Z`, est exclu ; effet séquence : `NONE` ; aucun lien ouvert.
- LinkedIn — `BANK-235` — Sonia IMREK — `https://www.linkedin.com/in/sonia-imrek-371a6678/` : nouvelle relation de premier niveau confirmée, 10e acceptation de campagne. Fenêtre Nouveau message avec destinataire exact, éditeur vide et aucun échange existant. `accepted_at` non attesté ; `first_observed_at=2026-09-13T21:15:51+02:00`. Décision : `DEFERRED_TO_NEXT_DAY_0830`, reprise le `2026-09-14T08:30:00+02:00` après contrôle du fil ; aucun texte saisi ni message envoyé.
- LinkedIn — `BANK-210` — Brahim ATMANI — `https://www.linkedin.com/in/brahim-atmani-50469383/` : réponse réelle « Hello Yann, Je suis en mission actuellement. Excellente journée ». Classement unique : `HUMAN_REPLY_NEUTRAL`, car aucune acceptation ni refus explicite. Effet séquence : `STOP_ALL_LINKEDIN_FOLLOWUPS`. Un message de clarification de Yann est déjà visible après cette réponse et n’est pas compté comme relance automatique.
- Totaux LinkedIn : 50 invitations, 10 acceptations, 7 messages initiaux, 2 réponses humaines uniques, 0 relance et 0 entretien formel. Taux : acceptation `10 / 50 = 20,0 %` ; message après acceptation `7 / 10 = 70,0 %` ; réponse `2 / 7 = 28,6 %`.
- Déduplication : 76 personnes uniques = 30 contacts email + 50 invitations LinkedIn - 4 contacts email ensuite invités après rebond. BANK-235 était déjà comptée parmi les invitations.
- Actions échues : premiers emails Gmail / Outlook du 13 septembre à `0 / 0` sur `40 / 40` planifiés ; invitations LinkedIn à `0 / 50` ; messages initiaux BANK-206 et BANK-213 toujours échus depuis le 12 septembre à 08:30. BANK-235 est reportée et non échue ce soir.
- Blocages réels : aucun moteur actif de premiers envois email n’a exécuté les créneaux du jour ; les moteurs de premiers contacts LinkedIn ne sont pas actifs ; BANK-206 et BANK-213 restent bloqués par la validation exigée au moment de la communication ; Outlook conserve le blocage antérieur de BANK-031. Aucun CAPTCHA, avertissement, restriction ou défaut d’authentification observé.
- Rebonds : seule la séquence email de BANK-002, BANK-006, BANK-011, BANK-012, BANK-023, BANK-026 et BANK-030 reste arrêtée. Les quatre premiers sont déjà invités sur LinkedIn ; les trois derniers sont en file sans doublon. Le canal email demeure `OPEN` ; le taux global `7 / 30 = 23,3 %` ne suspend aucun autre contact.
- Aucune relance n’est échue le 13 septembre. Aucun lien de vérification n’a été ouvert.
- Page LinkedIn ouverte par ce bilan : onglet `8`, fermé après contrôle ; aucun onglet préexistant manipulé.


## 2026-09-13T21:33:00+02:00 — Événement Gmail

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a09bfdb7321d393:message_added`.
- Message réel récupéré : `1a09bfdb7321d393`, fil `1a09bfdb7321d393`, historique `9078970` ; expéditeur Carolin Arthaud <support@arthaudimmobilier.fr> ; objet « Yann ce n'est pas le moment ».
- Le contenu invite Yann à rejoindre un direct immobilier avec David Douillet ; le message est autonome (`In-Reply-To` et `References` absents) et ne correspond à aucun envoi ni contact de `Bank_Job_Reaseach`.
- Décision idempotente : `EXCLUDED_NON_CAMPAIGN` / `IGNORED_NON_CAMPAIGN`. Le message avait déjà été exclu dans le bilan quotidien ; aucune catégorie de retour n’est attribuée une seconde fois.
- Effet sur la séquence : `NONE` ; effet sur les métriques : `NONE`. Le curseur d’historique Gmail avance à `9078970` tandis que le dernier message déjà vu reste `1a09c0899d365128`.
- Aucun lien de direct ou de désinscription ouvert ; Outlook non consulté.

## 2026-09-13T21:34:56+02:00 — Événements Gmail groupés

- Événements : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a09bef4fd8c4130:message_added`, `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a09bf704753ff02:message_added`, `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a09c0499bfd112d:message_added`, `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a09c06c24427886:message_added` et `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a09c0899d365128:message_added`.
- `1a09bef4fd8c4130` / historique `9078885` — Bulk™ <bulk_fr@news.bulk.com> — « Vous vouliez 24 g de protéines dans un shake de tous les jours… » : newsletter de nutrition sportive, `EXCLUDED_NON_CAMPAIGN`.
- `1a09bf704753ff02` / historique `9078950` — Jean & Jody <momentum@libertywebi.com> — « ERRATUM : 🔴 on est en direct ! » : newsletter Momentum, `EXCLUDED_NON_CAMPAIGN`.
- `1a09c0499bfd112d` / historique `9079038` — Jean & Jody <momentum@libertywebi.com> — « on accueille Russell Brunson » : newsletter Momentum, `EXCLUDED_NON_CAMPAIGN`.
- `1a09c06c24427886` / historique `9079058` — Alec - Entrepreneurs.com <alec@entrepreneurs.com> — « Secrets d'entreprise - Épisode 1 enfin dévoilé » : newsletter Entrepreneurs.com, `EXCLUDED_NON_CAMPAIGN`.
- `1a09c0899d365128` / historique `9079129` — Alec - Entrepreneurs.com <alec@entrepreneurs.com> — « 🔴 Dernière chance pour nous rejoindre en LIVE ! » : newsletter Entrepreneurs.com, `EXCLUDED_NON_CAMPAIGN`.
- Les cinq messages sont autonomes, sans `In-Reply-To` ni `References`, et ne correspondent à aucun contact ou envoi de `Bank_Job_Reaseach`.
- Idempotence : `1a09bef4fd8c4130`, `1a09c06c24427886` et `1a09c0899d365128` avaient déjà été exclus pendant le bilan quotidien ; aucune seconde classification ni aucun double comptage.
- Effet séquence : `NONE` ; effet métriques : `NONE`. Le curseur Gmail est réconcilié à `1a09c0899d365128` / `9079129` sans régression.
- Aucun lien de direct, promotion, désinscription ou vérification ouvert ; Outlook non consulté.

## 2026-09-13T22:10:05+02:00 — Événement Gmail

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a09c62d849ae776:message_added`.
- Message réel récupéré : `1a09c62d849ae776`, fil `1a09c62d849ae776`, historique `9079222` ; expéditeur cofondateurauchomage <nouveau-profil@cofondateurauchomage.fr> ; objet « Nouveau profil Sales, Opérations ».
- Le contenu signale automatiquement un profil entrepreneurial nommé Yohann. Il est autonome, sans `In-Reply-To` ni `References`, et ne correspond à aucun contact ou envoi de `Bank_Job_Reaseach`.
- Décision unique : `EXCLUDED_NON_CAMPAIGN` / `IGNORED_NON_CAMPAIGN` ; aucune catégorie de retour de campagne attribuée.
- Effet sur la séquence : `NONE` ; effet sur les métriques : `NONE`. Le curseur Gmail avance à `1a09c62d849ae776` / `9079222`.
- Aucun lien de profil, de compte ou de désinscription ouvert ; Outlook non consulté.

## 2026-09-13T22:37:26+02:00 — Événement Gmail

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a09c7c2b86ba281:message_added`.
- Message réel récupéré : `1a09c7c2b86ba281`, fil `1a09c7c2b86ba281`, historique `9079295` ; expéditeur Marni (Your Wing Girl) <winggirl@winggirlmethod.com> ; objet « She can tell when you REALLY like her ».
- Le contenu est une newsletter autonome de conseils relationnels, sans `In-Reply-To` ni `References`, et ne correspond à aucun contact ou envoi de `Bank_Job_Reaseach`.
- Décision unique : `EXCLUDED_NON_CAMPAIGN` / `IGNORED_NON_CAMPAIGN` ; aucune catégorie de retour de campagne attribuée.
- Effet sur la séquence : `NONE` ; effet sur les métriques : `NONE`. Le curseur Gmail avance à `1a09c7c2b86ba281` / `9079295`.
- Aucun lien de formation, de rendez-vous ou de désinscription ouvert ; Outlook non consulté.

## 2026-09-13T23:13:55+02:00 — Contrôle Outlook

- Reprise après le curseur Outlook `2026-09-13T19:09:57Z` / `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACARMAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BjsGAAAA`.
- Le message situé exactement sur cette borne, déjà identifié comme digest Reddit hors campagne, a été ignoré comme doublon de frontière.
- Nouveau message réel contrôlé : `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BfDGAAAA`, reçu le `2026-09-13T21:01:48Z`, objet « Ready, set, code », expéditeur identifié par le contenu comme edX (adresse non exposée par le connecteur).
- Le contenu promeut des formations Python, R, HTML/CSS et autres cours de code ; il ne correspond à aucun envoi, contact ou retour de `Bank_Job_Reaseach`.
- Décision unique : `EXCLUDED_NON_CAMPAIGN` / `IGNORED_NON_CAMPAIGN` ; aucune catégorie de retour de campagne attribuée.
- Effet séquence : `NONE` ; effet métriques : `NONE`. Le curseur Outlook avance à `2026-09-13T21:01:48Z` / `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BfDGAAAA`.
- Aucun lien promotionnel, de désinscription ou de vérification ouvert ; Gmail non consulté.

## 2026-09-14T00:15:14+02:00 — Événement Gmail

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a09ca12ae3eb307:message_added`.
- Message réel récupéré : `1a09ca12ae3eb307`, fil `1a09ca12ae3eb307`, historique `9079393` ; expéditeur Jean & Jody <momentum@libertywebi.com> ; objet « soirée de folie » ; reçu le 13 septembre 2026 à 21 h 16 min 41 s UTC.
- Le contenu est une newsletter Momentum consacrée à un bootcamp IA et business en ligne, à un replay et à des ateliers ; le message est autonome, sans `In-Reply-To` ni `References`, et ne correspond à aucun contact ou envoi de `Bank_Job_Reaseach`.
- Décision unique : `EXCLUDED_NON_CAMPAIGN` / `IGNORED_NON_CAMPAIGN` ; aucune catégorie de retour de campagne attribuée.
- Effet sur la séquence : `NONE` ; effet sur les métriques : `NONE`. Le curseur Gmail avance à `1a09ca12ae3eb307` / `9079393`.
- Aucun lien de replay, de communauté, de désinscription ou de vérification ouvert ; Outlook non consulté.

## 2026-09-14T00:17:14+02:00 — Événements Gmail groupés

- Événements : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a09c9ecb46ef536:message_added` et `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a09ca3f6e6368ee:message_added`.
- `1a09c9ecb46ef536` / historique `9079373` — Carolin Arthaud <support@arthaudimmobilier.fr> — objet « IN-CRO-YABLE ! » : newsletter ActiveCampaign sur l’achat-revente immobilier, un appel stratégique et une formation ; message autonome, sans `In-Reply-To` ni `References`, `EXCLUDED_NON_CAMPAIGN`.
- `1a09ca3f6e6368ee` / historique `9079411` — Indeed <donotreply@jobalert.indeed.com> — objet « Alternant – Administration des infrastructures, réseaux et cybersécurité (F/H) à Ville de Clamart. 6 offres d'emploi supplémentaires réseau (Île-de-France) » : alerte automatique d’offres réseau et d’alternance, autonome, sans `In-Reply-To` ni `References`, `EXCLUDED_NON_CAMPAIGN`.
- Aucun des deux messages ne correspond à un contact, un envoi ou un retour de `Bank_Job_Reaseach`; aucune catégorie de retour de campagne n’est attribuée.
- Idempotence et ordre : l’événement `1a09c9ecb46ef536` est antérieur au curseur `9079373 < 9079393` mais n’avait pas été traité ; il est enregistré sans régression. Le curseur avance uniquement avec `1a09ca3f6e6368ee` à `9079411`.
- Effet séquence : `NONE` ; effet métriques : `NONE`. Aucun lien d’offre, de candidature, de prise de rendez-vous, de désinscription ou de vérification ouvert ; Outlook non consulté.

## 2026-09-14T02:51:44+02:00 — Événement Gmail

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a09d11b1b0e4b68:message_added`.
- Message réel récupéré : `1a09d11b1b0e4b68`, fil `1a09d11b1b0e4b68`, historique `9079615` ; expéditeur Groupe Crédit Agricole <groupecreditagricole@profils.org> ; objet « Une nouvelle offre correspond à vos recherches » ; reçu le 14 septembre 2026 à 1 h 19 min 37 s (Europe/Paris).
- Le contenu est une alerte automatique Talentsoft issue d’un abonnement au site de recrutement Crédit Agricole et présente plusieurs offres ; le message est autonome, sans `In-Reply-To` ni `References`, et ne correspond à aucun contact, envoi ou retour de `Bank_Job_Reaseach`.
- Décision unique : `EXCLUDED_NON_CAMPAIGN` / `IGNORED_NON_CAMPAIGN` ; aucune catégorie de retour de campagne attribuée.
- Effet séquence : `NONE` ; effet métriques : `NONE`. Le curseur Gmail avance à `1a09d11b1b0e4b68` / `9079615`.
- Aucun lien d’offre, de candidature, de désinscription ou de vérification ouvert ; Outlook non consulté.

## 2026-09-14T02:53:50+02:00 — Événement Gmail

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a09d3378d0d19b0:message_added`.
- Message réel récupéré : `1a09d3378d0d19b0`, fil `1a09d3378d0d19b0`, historique `9079679` ; expéditeur Marni (Your Wing Girl) <winggirl@winggirlmethod.com> ; objet « She didn’t feel the spark… » ; reçu le 14 septembre 2026 à 1 h 56 min 30 s (Europe/Paris).
- Le contenu promeut une masterclass consacrée aux relations et une séance stratégique ; le message est autonome, sans `In-Reply-To` ni `References`, et ne correspond à aucun contact, envoi ou retour de `Bank_Job_Reaseach`.
- Décision unique : `EXCLUDED_NON_CAMPAIGN` / `IGNORED_NON_CAMPAIGN` ; aucune catégorie de retour de campagne attribuée.
- Effet séquence : `NONE` ; effet métriques : `NONE`. Le curseur Gmail avance à `1a09d3378d0d19b0` / `9079679`.
- Aucun lien de masterclass, de rendez-vous, de désinscription ou de vérification ouvert ; Outlook non consulté.


## 2026-09-14T09:49:51+02:00 — Réconciliation des relances email

- Gmail : réponse réelle `1a09ec85ab0ff95e`, fil `1a094d0aed57527c`, historique `9080425`, reçue le `2026-09-14T07:18:29Z` de GARNIER Arnaud <arnaud.garnier@bnpparibas.com>.
- Correspondance : BANK-027 — Arnaud Garnier — message initial Gmail confirmé le 12 septembre 2026 à 08:51:40Z, objet « Candidature spontanée – Risk Data Analyst – Yann-Emmanuel BROU ».
- Contenu utile : le destinataire signale une erreur de personne et oriente vers son homonyme travaillant à la fonction Risks de BNP Paribas, `arnaud.g.garnier@bnpparibas.com`.
- Classement unique : `REDIRECTION`, réponse humaine. Effet : `EMAIL_FOLLOWUPS_STOPPED` pour BANK-027 ; aucun contact automatique du nouvel email fourni.
- Idempotence : identifiant de retour `1a09ec85ab0ff95e` enregistré ; aucun verrou d’envoi acquis, car aucune relance n’est due et aucun message n’a été envoyé.
- Outlook : aucun nouveau retour de campagne depuis le curseur `2026-09-14T07:03:57Z`; le message Dropcontact à 07:30Z est hors campagne.
- Relances dues : Gmail / Outlook = `0 / 0`; prochaine échéance le 15 septembre 2026. Les autres séquences restent ouvertes et aucun taux global de rebond ne les suspend.
- Aucun lien de vérification ouvert.

## 2026-09-14T10:23:12+02:00 — Suivi prioritaire LinkedIn bloqué

- Messages initiaux échus selon l’état GitHub : BANK-206 — Anouar KOUROUT — https://www.linkedin.com/in/anouar-kourout-37101b76/ ; BANK-213 — Divyanshu Gupta — https://www.linkedin.com/in/divyanshu-gupta-380632131/ ; BANK-235 — Sonia IMREK — https://www.linkedin.com/in/sonia-imrek-371a6678/.
- Précondition manquante : cette exécution ne dispose d’aucune capacité d’accès au navigateur cloud authentifié. La relation de premier niveau, l’identité exacte et l’absence de réponse ou de doublon dans les fils n’ont donc pas pu être revérifiées en direct.
- Décision sûre : `CLOUD_BROWSER_CAPABILITY_UNAVAILABLE` ; aucun connecteur LinkedIn utilisé, aucun onglet ouvert ou manipulé, aucun texte saisi, aucun message et aucune invitation envoyés.
- Effet séquence : les trois messages restent en attente sans modification de leurs preuves antérieures. Aucun compteur d’envoi n’est incrémenté et aucun email n’est envoyé.
- La routine « Suivi prioritaire LinkedIn » (`6aa3b0916ed4819195e7d575d189e5a4`) est suspendue pour éviter des tentatives aveugles répétées ; reprise seulement lorsqu’une exécution dispose du navigateur cloud authentifié.

## Tentative de reconnexion au navigateur cloud — 2026-09-14T10:30:14+02:00

- Demande explicite de Yann : rétablir l’accès au navigateur cloud pour reprendre les actions LinkedIn en attente.
- Résultat de cette exécution : connexion non établie ; le serveur d’exécution a dépassé son délai d’initialisation et aucune capacité de contrôle du navigateur n’a été exposée.
- Aucun onglet ouvert ou manipulé ; aucune action LinkedIn tentée ; aucun message envoyé.
- La routine horaire `Suivi prioritaire LinkedIn` (`6aa3b0916ed4819195e7d575d189e5a4`) a été réactivée pour retenter la connexion dans une nouvelle exécution.
- Les messages en attente d’Anouar KOUROUT, Divyanshu Gupta et Sonia IMREK restent inchangés jusqu’à une vérification réussie de leur fil.

## 2026-09-14T10:30:17+02:00 — Échec de reconnexion au navigateur LinkedIn

- La tentative de reconnexion annoncée à 10:30:14 a été exécutée deux fois ; les deux démarrages ont échoué avant toute ouverture de page. Erreur finale attestée : `CLOUD_BROWSER_ENVIRONMENT_OFFLINE` / « Environment is not connected ».
- Les contrôles en direct des fils de BANK-206, BANK-213 et BANK-235 n’ont pas pu être réalisés. Aucun connecteur LinkedIn utilisé, aucun onglet ouvert ou manipulé, aucun texte saisi, aucun message et aucune invitation envoyés.
- Effet séquence : les trois messages initiaux restent en attente et les compteurs demeurent inchangés.
- La routine `6aa3b0916ed4819195e7d575d189e5a4`, réactivée à 10:30:14, est de nouveau suspendue après cet échec confirmé afin d’éviter des tentatives aveugles répétées.


## 2026-09-14T10:38:25+02:00 — Reconnexion réussie au navigateur LinkedIn

- Demande explicite de Yann : redémarrer la session du navigateur cloud.
- Résultat : session cloud redémarrée et accès authentifié à `https://www.linkedin.com/feed/` confirmé ; titre observé « Fil d’actualité | LinkedIn » et profil affiché « Yann-Emmanuel Brou ».
- Aucune conversation ni relation inspectée ; aucun texte saisi ; aucun message, invitation ou autre action LinkedIn envoyé.
- L’unique onglet créé pour ce contrôle a été fermé ; aucun onglet préexistant n’a été manipulé.


## 2026-09-14T10:46:22+02:00 — Politique de récupération des automatisations LinkedIn

- Demande de Yann : redémarrer la session LinkedIn en cas de bug et éviter les suspensions inutiles.
- Prompts mis à jour : `Suivi prioritaire LinkedIn` (`6aa3b0916ed4819195e7d575d189e5a4`), `Invitations LinkedIn 8h30` (`6aa3bce9e81081919c2e1080572fba48`), `Reliquat LinkedIn 11h` (`6aa3bcebcff48191810a47acefb3749b`) et `Bilan campagne quotidien` (`6aa3de2714f081918ed0abc544d8c1ff`).
- Règle : au premier incident technique transitoire, fermer uniquement les onglets créés par l’exécution, puis tenter au maximum deux récupérations de la session cloud et vérifier le fil LinkedIn authentifié avant reprise.
- Un incident transitoire isolé est reporté sans désactivation ; la routine reste active pour l’exécution suivante.
- Suspension conservée uniquement après deux récupérations infructueuses ou en cas de CAPTCHA, avertissement/restriction LinkedIn, authentification nécessitant une intervention humaine, destinataire ou résultat d’envoi ambigu, ou échec de persistance GitHub.
- Les quatre automatisations sont actives au moment du contrôle. Aucun message ni invitation n’a été envoyé lors de cette modification.

## 2026-09-14T10:45:19+02:00 — Réconciliation des relances email

- Gmail : neuf messages strictement plus récents que le curseur `1a09ec85ab0ff95e` ont été examinés ; aucun ne correspond à un envoi ou retour de la campagne. Le message `1a09f17b5f3ba8e6`, objet « CV », provient d’Aymen Dhahri et contient le CV de Khaoula Benouaret : message personnel autonome, exclu comme hors campagne.
- Outlook : deux messages strictement plus récents que le curseur du 14 septembre 2026 à 07:30:00Z ont été examinés ; annonces Big Data & AI Paris et Forest Hill, toutes deux hors campagne.
- Nouveaux retours de campagne : `0`. Aucun fil n’a reçu de réponse humaine, absence ou rebond supplémentaire.
- Relances dues : Gmail / Outlook = `0 / 0` ; prochaine échéance enregistrée le 15 septembre 2026.
- Idempotence : aucun verrou d’envoi acquis et aucun message envoyé. Les autres séquences restent ouvertes indépendamment du taux global de rebonds.
- Curseurs avancés à Gmail `1a09f17b5f3ba8e6` / historique `9081137` et Outlook `2026-09-14T08:11:27Z`.
- Aucun lien de vérification ouvert ; effet métriques : `NONE`.


## 2026-09-14T10:57:00+02:00 — Préflight complet de la chaîne LinkedIn

- Session LinkedIn authentifiée au nom de Yann-Emmanuel Brou.
- BANK-206 — Anouar KOUROUT — https://www.linkedin.com/in/anouar-kourout-37101b76/ : identité, URL, relation de premier niveau et fil vide confirmés ; aucun message ni réponse humaine ; message échu réservé.
- BANK-213 — Divyanshu Gupta — https://www.linkedin.com/in/divyanshu-gupta-380632131/ : identité, URL, relation de premier niveau et fil vide confirmés ; aucun message ni réponse humaine ; message échu réservé.
- BANK-235 — Sonia IMREK — https://www.linkedin.com/in/sonia-imrek-371a6678/ : erreur technique LinkedIn récupérée après un rechargement ; identité, URL, relation de premier niveau et fil vide confirmés ; message échu réservé.
- BANK-175 — Mohamed YAKOUBOU — https://www.linkedin.com/in/mohamed-yakoubou-1334a3211/ : nouvelle relation datée du 14 septembre ; accepted_at inconnu ; first_observed_at=2026-09-14T10:57:00+02:00 ; envoi interdit avant 2026-09-14T09:07:00.077Z.
- Conversations suivies contrôlées : aucune nouvelle réponse humaine de campagne ; aucune relance LinkedIn échue avant le 15 septembre.
- Aucun texte saisi et aucun message ou invitation envoyé à ce stade ; confirmation d’action requise avant transmission.


## 2026-09-14T10:58:58+02:00 — Exécution LinkedIn arrêtée avant transmission

- La demande d’autorisation au moment précis de l’envoi pour BANK-206, BANK-213 et BANK-235 n’a renvoyé aucun choix utilisateur.
- Aucun texte saisi, aucun message envoyé et aucune invitation envoyée.
- Les réservations temporaires ont été libérées ; les trois messages restent prêts après nouveau contrôle.
- BANK-175 — Mohamed YAKOUBOU reste en attente de la borne prudente de dix minutes après first_observed_at.
- L’onglet `3`, créé par cette exécution, a été fermé. Aucun onglet préexistant n’a été manipulé.
- Les automatisations LinkedIn restent actives ; aucune suspension appliquée.


## 2026-09-14T11:08:53+02:00 — Suivi LinkedIn prioritaire

- Session du navigateur cloud active et compte **Yann-Emmanuel Brou** authentifié ; aucun CAPTCHA, avertissement, restriction ou défaut de session observé.
- BANK-206 — Anouar KOUROUT — https://www.linkedin.com/in/anouar-kourout-37101b76/ : identité, URL de campagne et relation de premier niveau confirmées ; fil de composition vide ; aucune réponse humaine ni message de campagne existant observé ; délai minimal écoulé.
- BANK-213 — Divyanshu Gupta — https://www.linkedin.com/in/divyanshu-gupta-380632131/ : mêmes contrôles réussis ; fil vide ; délai minimal écoulé.
- BANK-235 — Sonia IMREK — https://www.linkedin.com/in/sonia-imrek-371a6678/ : identité, URL et relation de premier niveau confirmées ; fil vide ; délai minimal écoulé.
- BANK-175 — Mohamed YAKOUBOU — https://www.linkedin.com/in/mohamed-yakoubou-1334a3211/ : `accepted_at` non attesté, `first_observed_at=2026-09-14T10:57:00+02:00` ; délai prudent de dix minutes écoulé à 11:07 ; identité, URL, relation de premier niveau et fil vide revérifiés.
- Aucun texte saisi, aucun message ni invitation envoyé : la confirmation obligatoire au moment précis de cette communication externe n’était pas disponible dans l’exécution non interactive. Aucun envoi n’est comptabilisé ; aucun verrou idempotent d’envoi n’est conservé.
- Les quatre messages initiaux restent prioritaires ; aucune relance n’est échue et aucune invitation n’a été lancée derrière ce blocage.
- Onglet créé par l’exécution : `5`, fermé ; aucun onglet préexistant manipulé. Le connecteur LinkedIn n’a pas été utilisé et aucun email n’a été envoyé.
- Routine prioritaire `6aa3b0916ed4819195e7d575d189e5a4` mise en pause afin d’éviter des tentatives non interactives répétées entièrement bloquées par cette validation.


## 2026-09-14T11:28:27+02:00 — Contrôle Outlook

- Curseur de départ exclusif : `2026-09-14T08:11:27Z`.
- Nouveau message examiné : `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACARMAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BjsIAAAA`, reçu le `2026-09-14T09:08:51Z`, objet « 🔍 Cold-email, the real cause of declining reply rates finally revealed », expéditeur Denis de Dropcontact <dc@dropcontact.io>.
- Classement : **hors campagne** — newsletter commerciale générique sur la prospection à froid, sans correspondance avec un contact, un envoi ou un retour de candidature.
- Effet sur les séquences et métriques : `NONE` ; Gmail non consulté ; aucun lien ouvert.
- Curseur Outlook avancé à `2026-09-14T09:08:51Z`.


## 2026-09-14T11:56:05+02:00 — Réconciliation des relances email

- Politique relue : `config/outreach_policy.json` version **1.7** ; modèles relus : `templates/follow_up_messages.md`, SHA `eace84c87dada7cd7ccaab72aa93e224377e5388`.
- Gmail — curseur exclusif `1a09f17b5f3ba8e6` : cinq messages plus récents examinés (`1a09f2b6e6d01043`, `1a09f2dd160e5f2a`, `1a09f37405acd835`, `1a09f421bafd6449`, `1a09f5353e60fcc1`) ; tous classés `EXCLUDED_NON_CAMPAIGN`.
- Outlook — curseur exclusif `2026-09-14T09:08:51Z` : message `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BfDMAAAA`, reçu à `2026-09-14T09:48:36Z`, expéditeur `yannebrou@gmail.com`, destinataire `yann.brou222@outlook.com`, objet « Candidature spontanée – Risk Data Analyst – Yann-Emmanuel BROU » ; classement `EXCLUDED_SELF_SENT_COPY`. Ce message n’est ni une réponse humaine ni une preuve d’envoi au contact visé.
- Aucun nouveau retour de campagne, refus, absence ou rebond permanent. Les arrêts existants restent inchangés : sept rebonds permanents au niveau contact et une réponse humaine/redirection.
- Calcul des échéances en heures ouvrées : aucune relance Gmail ou Outlook due avant le **15 septembre 2026**.
- Aucun verrou idempotent acquis, aucun brouillon créé, aucun message envoyé et aucun lien ouvert. Les curseurs avancent à `1a09f5353e60fcc1` pour Gmail et `2026-09-14T09:48:36Z` pour Outlook.


## 2026-09-14T12:22:35+02:00 — Contrôle Outlook

- Curseur de départ exclusif : `2026-09-14T09:48:36Z`.
- Aucun message Outlook strictement plus récent ; le message situé exactement sur la borne a été identifié comme déjà traité et n’a pas été classé une seconde fois.
- Résultat : `NO_NEW_MESSAGES` ; effet séquence `NONE`, effet métriques `NONE`.
- Gmail non consulté et aucun lien ouvert.


## 2026-09-14T13:28:14+02:00 — Contrôle Outlook

- Curseur de départ exclusif : `2026-09-14T09:48:36Z`.
- Élément examiné : `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BprkAAAA`, horodaté `2026-09-14T10:31:35Z`, expéditeur `yann.brou222@outlook.com`, destinataire `boutkhil.alla@bnpparibas.com`, objet « Candidature spontanée – Business Analyst Finance & Risques – Yann-Emmanuel BROU ».
- Rapprochement : **BANK-031 — Boutkhil Alla** ; message initial sortant visible dans Outlook, pièce jointe présente. Classification : `OUTBOUND_CAMPAIGN_INITIAL_SENT_ITEM`.
- Ce message n’est pas un retour entrant : réponses humaines `0`, absences `0`, rebonds `0`. Effet séquence : `NONE` ; relance 1 interdite avant `2026-09-16T10:31:35Z` et toujours conditionnée à un nouveau contrôle du fil.
- Curseur avancé à `2026-09-14T10:31:35Z` avec l’identifiant exact ci-dessus. Gmail non consulté ; aucun lien de vérification ouvert.


## 2026-09-14T13:36:30+02:00 — Reprise complète des lots email

- Réconciliation préalable de Gmail, Outlook et GitHub effectuée ; aucun envoi antérieur trouvé pour BANK-032 à BANK-040. BANK-031 était déjà confirmé dans Outlook.
- Gmail : BANK-041 à BANK-050 confirmés dans Envoyés entre 12:06:39 et 12:11:43, avec le CV attendu. BANK-046 et BANK-047 ont produit un rebond permanent 550 5.1.10 ; leurs séquences email sont arrêtées individuellement et ils sont ajoutés à la file LinkedIn sans doublon.
- Outlook : BANK-031 à BANK-040 confirmés dans Envoyés avec pièce jointe. BANK-032 à BANK-040 ont été envoyés pendant cette reprise ; aucun résultat ambigu ne subsiste après l’indexation du dossier Envoyés.
- La variante CV Paiements de BANK-034 a été corrigée avant l’envoi : rôle Technfirms « Responsable stratégie – entrepreneur individuel », dates Safran « oct. 2023 – sept. 2025 », retrait des formulations non validées et centres d’intérêt limités à « Football, jeux de société ». PDF A4 d’une page vérifié visuellement.
- Compteurs du jour : premiers messages Gmail / Outlook = 10 / 10 ; tous messages sortants observés = 15 / 10. Canal email OPEN ; aucune pause globale liée aux rebonds.
- Prochaine relance des nouveaux messages : pas avant le 16 septembre 2026, sous réserve d’absence de réponse, refus, absence active ou rebond.


## 2026-09-14T13:42:00+02:00 — Absence automatique Outlook BANK-034

- Message AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BfDNAAAA, reçu à 13:36:56 Europe/Paris de Cedric Albadoro.
- Classement unique : AUTOMATIC_ABSENCE ; retour explicite le 28 septembre 2026.
- Effet : aucune réponse humaine comptée ; relances Outlook de BANK-034 suspendues jusqu’au 29 septembre 2026. Les autres séquences restent actives.


## 2026-09-14T14:06:03+02:00 — Contrôle Outlook

- Curseur de départ exclusif : `2026-09-14T11:36:56Z`.
- Aucun message Outlook strictement plus récent ; l’élément situé sur la borne est déjà classé et n’a pas été traité une seconde fois.
- Résultat : `NO_NEW_MESSAGES` ; effet séquence `NONE`, effet métriques `NONE`.
- Gmail non consulté ; aucun lien de vérification ouvert.


## 2026-09-14T14:34:24+02:00 — Réconciliation des relances email

- Politique relue : `config/outreach_policy.json` version **1.7** ; modèles relus : `templates/follow_up_messages.md`, SHA `eace84c87dada7cd7ccaab72aa93e224377e5388`.
- Gmail — curseur exclusif `1a09f5353e60fcc1` : 29 éléments examinés ; 10 envois initiaux du lot déjà confirmés, 2 retours de campagne et 17 éléments hors campagne.
- BANK-046 — Jean-Denis Theron — retour `1a09f6694c69d387`, fil `1a09f65012cf1738`, destinataire `theron@bnpparibas.com` : `BOUNCE_DUR`, statut SMTP `5.1.10`, diagnostic `550 5.1.10 RESOLVER.ADR.RecipientNotFound; Recipient not found by SMTP address lookup`. Séquence email arrêtée pour ce contact uniquement ; file LinkedIn vérifiée sans doublon.
- BANK-047 — Jean-Milan Givadinovitch — retour `1a09f6ab18f2d025`, fil `1a09f6578ca1c0f4`, destinataire `jean@bnpparibas.com` : même classification et même diagnostic permanent. Séquence email arrêtée pour ce contact uniquement ; file LinkedIn vérifiée sans doublon.
- L’échange Essi King, fil `1a09f53d5eb4c9d3`, est personnel et distinct de la campagne bancaire ; il n’affecte aucune séquence de campagne.
- Outlook : aucun élément strictement plus récent que `2026-09-14T11:36:56Z`; la suspension automatique de BANK-034 jusqu’au 29 septembre reste inchangée.
- Échéances ouvrées : aucune relance due avant le 15 septembre 2026. Aucun verrou idempotent acquis, aucun brouillon créé, aucun message envoyé et aucun lien ouvert.
- Curseur Gmail avancé à `1a09fe2ba986ce34`, historique `9087185`; curseur Outlook inchangé.


## 2026-09-14T16:20:00+02:00 — Session Gmail immédiate et réconciliation

- 25 nouveaux emails Gmail ont été envoyés et confirmés individuellement, avec CV adapté et sans doublon détecté : BANK-052, BANK-054, BANK-056, BANK-057, BANK-066, BANK-075, BANK-085, BANK-086, BANK-090, BANK-092, BANK-095, BANK-100, BANK-101, BANK-105, BANK-109, BANK-111, BANK-117, BANK-124, BANK-125, BANK-136, BANK-144, BANK-146, BANK-149, BANK-150, BANK-155.
- Compteurs du jour après envoi : Gmail 40 sortants observés au total, dont 36 premiers contacts externes de campagne ; Outlook 10 premiers contacts ; combiné 50 sortants. La session respecte le maximum de 25 nouveaux emails, 50 par boîte et 100 combinés.
- BANK-109 — Charlie Ferreux : réponse automatique reçue à 16:16:54 Europe/Paris, absence jusqu’au 15 septembre ; redirections indiquées vers Brice Delsaut et Julien Pringuay. Classement Gmail appliqué : Campagne/Absence automatique + Campagne/Redirection. Aucune réponse humaine comptée ; relances de BANK-109 suspendues jusqu’au 16 septembre.
- Aucun nouveau retour Outlook après l’absence automatique déjà classée de BANK-034. Aucune nouvelle réponse humaine par email.
- Automatisations refondues : sessions email 08:30/09:30/10:30/11:30 avec objectifs cumulatifs 25/50/75/100 ; contrôles Gmail, Outlook et email horaires ; actions LinkedIn horaires ; clôture 16:45 ; arrêt absolu 17:30. Ancien lot 14:40 et reliquat LinkedIn 11:00 retirés.
- LinkedIn : quatre relations de 1er niveau vérifiées et éligibles (BANK-206, BANK-213, BANK-235, BANK-175), ainsi que cinq profils de la file email invalide. Aucun texte saisi, message ou invitation envoyé : confirmation navigateur au moment de l’action encore requise.


## 2026-09-14T16:36:00+02:00 — Reprise LinkedIn autorisée

- Autorisation explicite reçue pour les messages, emails et actions LinkedIn de la campagne.
- BANK-206 — Anouar KOUROUT : identité, URL, relation de 1er niveau et fil vérifiés ; message initial envoyé et confirmé dans le fil à 16:32.
- BANK-213 — Divyanshu Gupta : identité, URL, relation de 1er niveau et fil vérifiés ; message initial envoyé et confirmé dans le fil à 16:33.
- BANK-235 — Sonia IMREK : identité et relation de 1er niveau vérifiées. Après saisie, LinkedIn a conservé le texte dans le brouillon, désactivé le bouton puis affiché une erreur React dans les journaux. Un second onglet a confirmé l’absence de nouveau message dans le fil. Statut : DRAFT_PRESERVED_SEND_NOT_CONFIRMED ; aucune nouvelle tentative afin d’éviter un doublon.
- BANK-175 et les cinq invitations de la file email invalide n’ont pas été tentés après ce stop technique. Aucun CAPTCHA, avertissement ou restriction de quota n’a été observé.
- Contrôle email simultané : aucun nouveau rebond permanent, aucune nouvelle réponse humaine, aucun nouveau retour Outlook après 16:16. BANK-109 reste classé absence automatique avec redirection.

## 2026-09-14T17:03:00+02:00 — Achèvement des quotas email et actions LinkedIn

- Gmail : dix nouveaux premiers contacts envoyés et confirmés avec le CV adapté : BANK-160 (johan.mergui@natixis.com, 1a0a063b4b382a5d), BANK-166 (laetitia.fournier@natixis.com, 1a0a063b833f4f6b), BANK-170 (vl@natixis.com, 1a0a063bcf567ce4), BANK-172 (lynda.mansouri@natixis.com, 1a0a063beff78136), BANK-178 (nicolas.stathopoulos@natixis.com, 1a0a063c39fe162e), BANK-182 (samir.haouach@natixis.com, 1a0a063c7d49c375), BANK-185 (sophia.iich@natixis.com, 1a0a063cf8e49ccd), BANK-191 (frederic.oster@natixis.com, 1a0a063d245cbc4e), BANK-194 (khateeja.elaheebucus@natixis.com, 1a0a063d7abc6cc2), BANK-195 (mathieu.postel@natixis.com, 1a0a063db49f63a6).
- Outlook : quarante nouveaux premiers contacts envoyés séquentiellement et confirmés dans Éléments envoyés : BANK-196 (mickael.cohana@natixis.com), BANK-199 (sonia.gabriel@natixis.com), BANK-200 (mthomas@natixis.com), BANK-207 (archana.govindassamy@bpce.fr), BANK-214 (donatien.guillon@bpce.fr), BANK-222 (jimmy.didon@bpce.fr), BANK-228 (mb@groupebpce.com), BANK-231 (nolann.teurnier@bpce.fr), BANK-239 (tarby@kyc-consulting.com), BANK-246 (alexandre.fernandes@bpce.fr), BANK-247 (ameni.benletaifa@bpce.fr), BANK-272 (khalid.laksiouar@bpce.fr), BANK-279 (mathieu.tartarin@bpce.fr), BANK-286 (ro@bpce.fr), BANK-290 (sebastien.salliot@bpce.fr), BANK-294 (vincent.lascaud@bpce.fr), BANK-297 (youssef.ait-tahar@bpce.fr), BANK-300 (yousra.badji@quanteam.fr), BANK-305 (amarah@ca-pfm.com), BANK-308 (arnaud.gnaoule@credit-agricole-sa.fr), BANK-309 (arnaud.nujurally@ca-assurances.fr), BANK-310 (atoquet@ca-pfm.com), BANK-311 (acoursiere@ca-pfm.com), BANK-320 (francois.hoguet@credit-agricole-sa.fr), BANK-324 (jacqueline.trang@credit-agricole-sa.fr), BANK-328 (kcapocci@ca-pfm.com), BANK-338 (alexis.kohler@socgen.com), BANK-347 (dtarer@ca-pfm.com), BANK-365 (kenza.ouazzani-chahdi@talan.com), BANK-366 (laetitia.ait-ighil@ca-ts.fr), BANK-369 (slopez@pacificahost.com), BANK-375 (mohamed.soumah@ca-lf.com), BANK-376 (mohamedwajdi.boutiti@ca-cib.com), BANK-384 (rhocine@ca-pfm.com), BANK-406 (bunsary.lay@socgen.com), BANK-418 (emmanuelle.porret@socgen.com), BANK-447 (abou.ndiongue@socgen.com), BANK-463 (emilie.bea@socgen.com), BANK-468 (isabelle.brouaux@socgen.com), BANK-478 (ndeye.gueye@socgen.com).
- Contrôle final des boîtes à 16:52 Europe/Paris : Gmail 50 messages sortants sur le jour, Outlook 50, combiné 100. Les compteurs externes de campagne sont 46 Gmail et 50 Outlook aujourd’hui ; aucun dépassement du plafond par boîte ni du plafond combiné.
- Aucun nouveau rebond, refus, réponse humaine ou absence automatique n’est apparu après ces cinquante envois. Les retours Gmail déjà connus de BANK-109 (absence avec redirections) et BANK-027 (redirection humaine) restent classés sans double comptage ; Outlook ne présente aucun nouveau retour.
- Invitations LinkedIn sans note envoyées après résolution exacte du BANK-ID, de l’URL et de l’état réseau : BANK-023 — Nicole Zannotti Mangamba ; BANK-026 — Anne de Limerville ; BANK-030 — Aurélien CLEMENT ; BANK-046 — Jean-Denis Theron ; BANK-047 — Jean-Milan Givadinovitch. Chaque profil affiche « En attente » après envoi. Aucun CAPTCHA, avertissement ou restriction observé.
- Connexions récentes triées par ajouts récents : BANK-175 — Mohamed YAKOUBOU est la seule nouvelle connexion du 14 septembre ; BANK-235 — Sonia IMREK est datée du 12 septembre. BANK-206 et BANK-213 avaient déjà été traités à 16:32 et 16:33.
- BANK-175 — Mohamed YAKOUBOU : relation de 1er niveau, délai prudent first_observed_at + 10 minutes écoulé, fil sans message initial ; message de campagne envoyé et visible dans le fil à **17:01**.
- BANK-235 — Sonia IMREK : relation de 1er niveau, délai écoulé et fil sans message initial ; le brouillon conservé dans l’ancien onglet n’a pas confirmé l’envoi, puis une composition fraîche et vérifiée a produit un message visible dans le fil à **17:02**. L’état du fil fait foi et interdit toute répétition.
- Après réconciliation : aucun autre message d’ouverture n’est dû, aucune relance LinkedIn n’est échue et aucune nouvelle réponse LinkedIn n’est détectée.
- Le rattrapage Gmail ponctuel `6aa8046277d48191ac7684a79421f6ee` est désactivé après exécution manuelle afin d’éviter un doublon à 17:15. Les routines récurrentes restent actives jusqu’à l’arrêt absolu des actions sortantes à 17:30 Europe/Paris.

## 2026-09-14T17:10:00+02:00 — Réconciliation des rebonds Gmail et bascule LinkedIn

- Cinq retours Gmail ont été rapprochés de leurs envois initiaux puis classés `BOUNCE_DUR` : BANK-052 — Mouhamadou Gueye — `1a0a046e1c211a32` ; BANK-054 — Nicolas Da Silva — `1a0a046ec5892139` ; BANK-066 — Yacine Seini — `1a0a047337e02a4a` ; BANK-085 — Luke Hill — `1a0a046e19b95b8f` ; BANK-090 — Olivier MENARD — `1a0a04b55d5f12ea`.
- Preuve commune : notification `Undeliverable`, adresse destinataire introuvable et statut permanent 5.1.10. Le libellé Gmail `Campagne/Rebond permanent` est appliqué aux cinq messages.
- Effet séquence : arrêt des relances email de ces cinq contacts uniquement. Le compteur cumulé passe à 14 rebonds permanents sur 126 emails initiaux confirmés ; le canal général reste ouvert.
- Les URL LinkedIn exactes issues du registre ont été revérifiées en direct. Invitations sans note envoyées et état `En attente` confirmé pour BANK-052, BANK-054, BANK-066, BANK-085 et BANK-090.
- Total invitations LinkedIn confirmées aujourd’hui : 10. Aucun CAPTCHA, avertissement, restriction ou résultat ambigu.
- Contrôle Outlook après 16:51:42Z : aucun nouveau message entrant ; l’unique élément retourné est BANK-478 dans Éléments envoyés. Aucun retour Outlook à classer.


## 2026-09-15T07:53:31+02:00 — Contrôle LinkedIn planifié

- Politique autoritaire relue intégralement : `docs/AUTOMATION_POLICY_FINAL.md` version **2.0** ; mode appliqué : `READ_CLASSIFY_PREPARE`.
- Session authentifiée confirmée pour Yann-Emmanuel Brou. Conversations récentes contrôlées : aucune nouvelle réponse humaine et aucun fil de campagne entrant non classé.
- Nouvelle acceptation : **BANK-066 — Yacine Seini**, URL canonique `https://www.linkedin.com/in/yacine-seini-753438a6/`. Preuve LinkedIn : page Relations triée par ajouts récents, « Connexion le 14 septembre 2026 » ; l’heure d’acceptation n’est pas attestée.
- `accepted_at` reste nul. `first_observed_at = 2026-09-15T07:53:31+02:00` ; délai minimal atteint à `2026-09-15T08:03:31+02:00` ; premier contrôle horaire utile : `2026-09-15T08:20:00+02:00`.
- Profil et fil vérifiés : BANK-ID, nom, URL, relation de premier niveau et domaine professionnel concordants ; nouvelle composition vide, sans message identique ni réponse humaine.
- Message d’ouverture assemblé depuis le modèle validé et placé dans la file préparée avec l’état `WAITING_MINIMUM_DELAY`. Aucun verrou d’envoi acquis, aucun texte saisi, aucun message ni invitation envoyé.
- Les notifications visibles sont hors campagne. Aucun CAPTCHA, avertissement ou restriction. La seule page créée par cette exécution a été fermée ; les pages préexistantes n’ont pas été manipulées.

## 2026-09-15T08:12:16+02:00 — Classification Gmail : BANK-144

- Politique autoritaire relue : `docs/AUTOMATION_POLICY_FINAL.md` version **2.0**.
- Fenêtre rapprochée : après `1a09fe2ba986ce34` / historique `9087185`, avec **62** messages examinés, y compris Spam.
- Retour nouveau et idempotent : `gmail_reconciliation:1a0a046f7f37407e`.
- Contact : **BANK-144 — Amos .J. I.** ; adresse `amos.j@ens.psl.eu` ; URL LinkedIn canonique `https://www.linkedin.com/in/amos-j-i-64821a87/`.
- Preuve fournisseur : expéditeur `MAILER-DAEMON@relay.renater.fr`, objet `Undelivered Mail Returned to Sender`, destinataire final `amos.j@ens.psl.eu`, action `failed`, statut `5.1.1`, diagnostic `550 5.1.1 User unknown`.
- Classification : `BOUNCE_DUR`. Libellé Gmail `Campagne/Rebond permanent` confirmé.
- Effet : invalidation de cette adresse uniquement, arrêt de ses FU1/FU2 email, ajout sans doublon à la file LinkedIn avec statut `QUEUED_FOR_INVITATION`. Aucun arrêt global.
- Les six autres retours de campagne visibles dans la fenêtre étaient déjà persistés ; aucune double comptabilisation. Les 55 autres messages sont hors campagne.
- Nouveau total : **15 rebonds permanents sur 126 emails initiaux confirmés (11,9 %)**.
- Curseur avancé à `1a0a3b36005d04b5` / historique `9092956`. Aucune réponse humaine détectée, aucun lien de vérification ouvert et aucun message sortant.

## 2026-09-15T09:01:27+02:00 — Classification Gmail

- Politique autoritaire relue intégralement : `docs/AUTOMATION_POLICY_FINAL.md` version **2.0**.
- Curseur de départ exclusif : message `1a0a3b36005d04b5`, historique `9092956`.
- Un nouvel élément examiné : `1a0a3deb1d024009`, reçu le `2026-09-15T09:00:37+02:00`, expéditeur L’Usine Digitale <usine-digitale@b2b.infopro-digital.com>, objet « Zero trust : Comment Airbus fait évoluer sa cybersécurité à l'ère de l'IA ».
- Classification : `EXCLUDED_NON_CAMPAIGN_BULK_NEWSLETTER` ; en-tête `Precedence: bulk` et désabonnement de liste présents ; aucune correspondance avec un contact ou un fil de campagne.
- Effets : aucun compteur modifié, aucune séquence arrêtée ou suspendue, aucun libellé de campagne appliqué, aucun message sortant.
- Curseur Gmail avancé à `1a0a3deb1d024009` / historique `9092980`.


## 2026-09-15T08:54:37+02:00 — Réconciliation Outlook et contrôle FU1/FU2

- Politique autoritaire relue intégralement : `docs/AUTOMATION_POLICY_FINAL.md` version **2.0**. Gmail, Outlook, le registre et les plafonds ont été rapprochés avant toute décision d’envoi.
- **BANK-320 — François Hoguet** : réponse automatique reçue le 14 septembre à 16:50:44 Europe/Paris, ID `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BfDPAAAA`, classée `ABSENCE_AUTOMATIQUE`. Cette suspension est remplacée par sa réponse humaine ultérieure.
- **BANK-320 — François Hoguet** : réponse humaine reçue le 14 septembre à 17:07:32 Europe/Paris, ID `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BfDRAAAA`, [preuve Outlook](https://outlook.live.com/owa/?ItemID=AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN%2Ba3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BfDRAAAA&exvsurl=1&viewmodel=ReadMessageItem). Classification `REFUS` : aucun poste ouvert et priorité aux profils internes. Toutes les relances email et LinkedIn sont annulées.
- **BANK-199 — Sonia Gabriel** : réponse humaine reçue le 14 septembre à 17:53:44 Europe/Paris, ID `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BfDSAAAA`, [preuve Outlook](https://outlook.live.com/owa/?ItemID=AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN%2Ba3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BfDSAAAA&exvsurl=1&viewmodel=ReadMessageItem). Classification `REFUS` : aucun poste ouvert à court ou moyen terme. Toutes les relances email et LinkedIn sont annulées.
- **BANK-447 — Abou Ndiongue** : notification de non-livraison reçue le 14 septembre à 16:51:38 Europe/Paris, ID `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BfDQAAAA`, [preuve Outlook](https://outlook.live.com/owa/?ItemID=AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN%2Ba3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BfDQAAAA&exvsurl=1&viewmodel=ReadMessageItem). Classification `BOUNCE_DUR` sur l’adresse exacte `abou.ndiongue@socgen.com`. Sa séquence email est arrêtée et le contact est ajouté sans doublon à la file LinkedIn avec résolution de profil requise.
- Curseur Outlook avancé à `2026-09-15T06:24:51Z`. Six messages non liés à la campagne ont été exclus. Gmail avait déjà classé BANK-144 ; aucun autre retour Gmail nouveau n’a été détecté pendant ce rapprochement.
- Relances échues à 08:54: **0**. Les dix FU1 Gmail du 11 septembre commencent à devenir éligibles à partir de **09:33:51** ; les huit FU1 Outlook encore valides (BANK-013 à BANK-020) entre **10:57:14** et **11:00:15**, sous réserve d’une ultime absence de réponse.
- Plafond glissant observé avant action : Gmail **50 / 50**, Outlook **50 / 50**. La capacité de **10 Gmail + 8 Outlook** est réservée prioritairement aux relances ; aucun verrou d’envoi n’est acquis avant l’échéance.
- Aucun email envoyé, aucune pièce jointe ajoutée et aucun lien ouvert pendant ce contrôle.

## 2026-09-15T09:28:55+02:00 — Session email 09 h 30

- Politique autoritaire relue intégralement : `docs/AUTOMATION_POLICY_FINAL.md` version **2.0**.
- Réconciliation des dossiers Envoyés : jour civil Gmail / Outlook = **0 / 0** ; dernières 24 heures = **50 / 50**, soit **100 / 100** combinés.
- Capacité disponible : Gmail **0**, Outlook **0**, combinée **0**. Premier dégagement observé : Gmail à **11 h 44 min 48 s**, Outlook à **12 h 31 min 35 s** (Europe/Paris).
- Aucune FU1/FU2 échue au moment du contrôle ; première échéance Gmail à **09 h 33 min 51 s**, Outlook à **10 h 57 min 14 s**.
- Aucun verrou idempotent réservé, aucun destinataire sélectionné, aucun email envoyé. Résultat : `NO_SEND_ROLLING_24H_CAP_FULL`.

## 2026-09-15T09:37:39+02:00 — Classification Gmail

- Politique autoritaire relue intégralement : `docs/AUTOMATION_POLICY_FINAL.md` version **2.0**, SHA `577ac5bab9b591dd3313e6fc7b83d36e674f9a26` ; section 7 avec réponse unique après refus confirmée.
- Curseur de départ exclusif : `1a0a3deb1d024009` / historique `9092980`.
- Quatre nouveaux messages examinés, y compris Spam : easyJet (`1a0a3e3e7def8f4f`), faux LIDL (`1a0a3e830718df82`), faux VINCI (`1a0a3f27c5b6deb8`) et Journal du Net (`1a0a3f5bcc36d630`).
- Classification commune : `EXCLUDED_NON_CAMPAIGN`. Aucun message ne correspond à un contact, un fil ou un retour de campagne.
- Aucun refus humain, aucune réponse humaine, aucune réponse automatique de campagne, aucun rebond et aucun indéterminé. Aucun libellé de campagne appliqué.
- Aucune réponse de remerciement envoyée ou mise en attente ; aucun verrou `refusal_thanks` acquis ; aucun message sortant.
- Curseur avancé à `1a0a3f5bcc36d630` / historique `9093159`.



## 2026-09-15 09:41 Europe/Paris — Refusal thank-you BANK-320

- Contact : BANK-320 — François Hoguet — `francois.hoguet@credit-agricole-sa.fr`.
- Catégorie source : réponse humaine négative / refus ; toutes les relances restent fermées.
- Action : réponse de remerciement validée envoyée depuis Outlook dans le même fil, sans pièce jointe, CC ni CCI.
- Clé : `BANK-320|email|refusal_thanks|AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BfDRAAAA`.
- Preuve Éléments envoyés : `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpsWAAAA`, 09:41:33.
- Résultat : `SENT_CONFIRMED` ; aucune réouverture de séquence.


## 2026-09-15 09:42 Europe/Paris — Refusal thank-you BANK-199

- Contact : BANK-199 — Sonia Gabriel — `sonia.gabriel@natixis.com`.
- Catégorie source : réponse humaine négative / refus ; toutes les relances restent fermées.
- Action : réponse de remerciement validée envoyée depuis Outlook dans le même fil, sans pièce jointe, CC ni CCI.
- Clé : `BANK-199|email|refusal_thanks|AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BfDSAAAA`.
- Preuve Éléments envoyés : `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpsXAAAA`, 09:42:47.
- Résultat : `SENT_CONFIRMED` ; aucune réouverture de séquence.


## 2026-09-15 09:46 Europe/Paris — Inventaire et ordre de rattrapage

- Nouvelle fenêtre de quota email : 08:20–08:20 ; Gmail 50, Outlook 50, combiné 100 ; aucun compteur civil ou glissant distinct.
- Preuve boîtes : Gmail 0 sortant et Outlook 2 sortants depuis 08:20.
- Capacité restante : Gmail 50, Outlook 48, combiné 98.
- Files prioritaires : réponses de refus 2/2 déjà confirmées ; FU1 Gmail candidates 10 ; FU1 Outlook à partir de 10:57.
- Rattrapage : session 08:30 puis session 09:30, après réconciliation live, avec 30 secondes minimum entre deux envois et persistance après chacun.


## 2026-09-15 09:49 Europe/Paris — Rebonds pilotes rattrapés

- BANK-002 — Areta ELICE — `ea@bnpparibas.com` — message `1a08f63aa82b1aee` : destinataire introuvable ; email arrêté ; file LinkedIn ajoutée sans doublon.
- BANK-006 — Gabriel Arnoux — `ag@bnpparibas.com` — message `1a08f639b9881282` : destinataire introuvable ; email arrêté ; file LinkedIn ajoutée sans doublon.
- Aucun lien cliqué ; les autres FU1 ne sont pas suspendues.


## 2026-09-15 09:50 Europe/Paris — Gmail FU1 BANK-001

- Contact : BANK-001 — Sophie Paul — `sophie.paul@bnpparibas.com`.
- Fil préalablement réconcilié : message initial seul, aucune réponse humaine ni retour automatique.
- Action : FU1 envoyée dans le fil Gmail, sans pièce jointe, CC ni CCI.
- Clé : `BANK-001|gmail|follow_up_1|1a08f514b266bbf8`.
- Preuve Envoyés : `1a0a40bfb4ac1db0`, fil `1a08f514b266bbf8`, 09:50:43.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 09:52 Europe/Paris — Gmail FU1 BANK-004

- Contact : BANK-004 — Haitham Saddiki — `haitham.saddiki@bnpparibas.com`.
- Fil préalablement réconcilié : message initial seul, aucune réponse humaine ni retour automatique.
- Action : FU1 envoyée dans le fil Gmail, sans pièce jointe, CC ni CCI.
- Clé : `BANK-004|gmail|follow_up_1|1a08f5155d6d5611`.
- Preuve Envoyés : `1a0a40dfa9ab66fa`, fil `1a08f5155d6d5611`, 09:52:54.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 09:53 Europe/Paris — Gmail FU1 BANK-007

- Contact : BANK-007 — Stéphanie Lasne — `stephanie.lasne@bnpparibas.com`.
- Fil préalablement réconcilié : message initial seul, aucune réponse humaine ni retour automatique.
- Action : FU1 envoyée dans le fil Gmail, sans pièce jointe, CC ni CCI.
- Clé : `BANK-007|gmail|follow_up_1|1a08f515f9686c37`.
- Preuve Envoyés : `1a0a40e8e293a6ec`, fil `1a08f515f9686c37`, 09:53:32.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 09:54 Europe/Paris — Gmail FU1 BANK-008

- Contact : BANK-008 — Erwan Wagner — `erwan.wagner@bnpparibas.com`.
- Fil préalablement réconcilié : message initial seul, aucune réponse humaine ni retour automatique.
- Action : FU1 envoyée dans le fil Gmail, sans pièce jointe, CC ni CCI.
- Clé : `BANK-008|gmail|follow_up_1|1a08f51637a17187`.
- Preuve Envoyés : `1a0a40f2153da7c0`, fil `1a08f51637a17187`, 09:54:10.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 09:54 Europe/Paris — Gmail FU1 BANK-009

- Contact : BANK-009 — Kevin Khammy — `kevin.khammy@bnpparibas.com`.
- Fil préalablement réconcilié : message initial seul, aucune réponse humaine ni retour automatique.
- Action : FU1 envoyée dans le fil Gmail, sans pièce jointe, CC ni CCI.
- Clé : `BANK-009|gmail|follow_up_1|1a08f5168dceece0`.
- Preuve Envoyés : `1a0a40fb828af39d`, fil `1a08f5168dceece0`, 09:54:49.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 09:55 Europe/Paris — Gmail FU1 BANK-010

- Contact : BANK-010 — Jocelyn Brun — `jocelyn.brun@bnpparibas.com`.
- Fil préalablement réconcilié : message initial seul, aucune réponse humaine ni retour automatique.
- Action : FU1 envoyée dans le fil Gmail, sans pièce jointe, CC ni CCI.
- Clé : `BANK-010|gmail|follow_up_1|1a08f516d10af4a9`.
- Preuve Envoyés : `1a0a41055224416a`, fil `1a08f516d10af4a9`, 09:55:28.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 09:59 Europe/Paris — Outlook FU1 BANK-013

- Contact : BANK-013 — Claire Krug — `claire.krug@bnpparibas.com`.
- Fil préalablement réconcilié : aucune réponse humaine ni retour automatique classé.
- Action : FU1 envoyée dans le fil Outlook, sans pièce jointe, CC ni CCI.
- Clé : `BANK-013|outlook|follow_up_1|AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH5Bt_LAAAA`.
- Preuve Éléments envoyés : `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpsYAAAA`, 09:59:19.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:02 — Incident de calendrier FU1 Outlook

- BANK-013 a été confirmé à 09:59:19, avant sa borne locale correcte de 10:57:14.
- Cause : horodatage Outlook UTC interprété comme heure locale lors du contrôle d’échéance.
- Contention immédiate : aucune autre FU1 Outlook avant sa borne locale individuelle ; aucun renvoi de BANK-013.
- Impact quota : le message reste compté parmi les 3 sortants Outlook et les 9 sortants combinés.


## 2026-09-15 10:00 Europe/Paris — Gmail FU1 BANK-003

- Contact : BANK-003 — Domenico Sandroni — `domenico_sandroni@bnpparibas.com`.
- Fil préalablement réconcilié : message initial seul, aucune réponse humaine ni retour automatique.
- Action : FU1 envoyée dans le fil Gmail, sans pièce jointe, CC ni CCI.
- Clé : `BANK-003|gmail|follow_up_1|1a08f515114f87c4`.
- Preuve Envoyés : `1a0a4151277e76b8`, fil `1a08f515114f87c4`, 10:00:39.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:04 Europe/Paris — Gmail FU1 BANK-005

- Contact : BANK-005 — Avila BREME — `avila.breme@bnpparibas.com`.
- Fil réconcilié : message initial seul, aucune réponse humaine ni retour automatique.
- Action : FU1 envoyée dans le fil Gmail, sans pièce jointe, CC ni CCI.
- Clé : `BANK-005|gmail|follow_up_1|1a08f51592dc43a9`.
- Preuve Envoyés : `1a0a41760b8be3cc`, fil `1a08f51592dc43a9`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:03 Europe/Paris — Gmail initial BANK-493

- Contact : BANK-493 — Thierry Assuied — `thierry.assuied@socgen.com` ; identité et adresse concordantes dans le registre projet.
- Éligibilité : `Statut email=Vérifié`, `Confiance email=Fort`; aucune occurrence préalable trouvée dans Gmail, Outlook ou l’état partagé.
- Action : premier contact Gmail avec le modèle validé et `CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf`, sans CC ni CCI.
- Clé : `BANK-493|gmail|initial_email|thierry.assuied@socgen.com`.
- Preuve Envoyés : `1a0a4175756c9c01`, fil `1a0a4175756c9c01`, 10:03:08.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:05 — Rapprochement après collision d’écriture

- Décompte direct de la fenêtre 08:20–08:20 : **9 Gmail**, **3 Outlook**, **12 combinés**.
- Deux FU1 Gmail concurrentes ont été confirmées : BANK-003 et BANK-005.
- Le compteur partagé, momentanément inférieur d’une unité, a été corrigé depuis les preuves Envoyés.
- Aucun doublon détecté.

## 2026-09-15 10:06 Europe/Paris — Extension du remerciement après refus à LinkedIn

- Autorisation utilisateur enregistrée : appliquer sur LinkedIn le message de remerciement déjà validé pour les refus humains explicites.
- Politique canonique mise à jour : `docs/AUTOMATION_POLICY_FINAL.md` ; modèle commun créé dans `templates/refusal_thank_you.md`.
- Déclencheur : `EXPLICIT_HUMAN_REFUSAL_ONLY`. Une réponse neutre, automatique, une absence ou un rebond ne déclenche pas ce message.
- Effet : arrêt définitif des relances du contact sur tous les canaux, puis une seule réponse dans le même fil LinkedIn, sans objet ni pièce jointe, avec prénom vérifié.
- Exclusions : demande de ne plus être contacté, opposition ferme à toute nouvelle sollicitation, identité ou fil ambigu, doublon, résultat d’envoi incertain ou persistance GitHub indisponible.
- Clé d’idempotence : `contact_id+linkedin+refusal_thanks+thread_id`; `SENT_CONFIRMED` exige la preuve du message dans le fil.
- Automatisations actives mises à jour et maintenues actives : contrôle LinkedIn horaire `6aa3b0916ed4819195e7d575d189e5a4` et clôture quotidienne `6aa3de2714f081918ed0abc544d8c1ff`.
- État observé avant configuration : aucun refus humain explicite enregistré sur LinkedIn. BANK-115 reste `HUMAN_REPLY_POSITIVE` et BANK-210 `HUMAN_REPLY_NEUTRAL`; aucun message de refus envoyé pendant cette modification.
- Commits de configuration : `d0431e66efcadb5883fbe193b0c7a79fbfd07956`, `3f1c1f855a38d0d4382675ddef6185fee231a231`, `923bc8a49a3b522105033314a7b0c5ed9b9ec606`, `2463b6c561e718bebaf3edbe9257254a879ef989`, `2f9c0e84ceacedeac198e2627bc9474d9a815bc9`.



## 2026-09-15 10:06 Europe/Paris — Gmail initial BANK-496

- Contact : BANK-496 — Yasmine H. — `yasmine.hemdane@socgen.com` ; identité et adresse concordantes dans le registre projet.
- Éligibilité : `Statut email=Vérifié`, `Confiance email=Fort`; aucune occurrence préalable trouvée dans Gmail, Outlook ou l’état partagé.
- Action : premier contact Gmail avec le modèle validé et `CV_Yann_Emmanuel_Brou_Business_Analyst_Finance_Risques.pdf`, sans CC ni CCI.
- Clé : `BANK-496|gmail|initial_email|yasmine.hemdane@socgen.com`.
- Preuve Envoyés : `1a0a41a59ec7340d`, fil `1a0a41a59ec7340d`, 10:06:24.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:08 — Clôture du passage email 08:30

| Indicateur | Gmail | Outlook | Combiné |
|---|---:|---:|---:|
| Sortants confirmés fenêtre 08:20–08:20 | 10 | 3 | 13 |
| Plafond | 50 | 50 | 100 |

- FU1 Gmail confirmées dans le passage : BANK-001, BANK-004, BANK-007, BANK-008, BANK-009 et BANK-010.
- FU1 Gmail concurrentes réconciliées : BANK-003 et BANK-005.
- Premiers contacts sûrs confirmés : BANK-493 et BANK-496.
- BANK-042 écarté comme doublon réel ; BANK-047 écarté comme adresse déjà invalidée.
- Aucun autre premier contact inédit `Vérifié/Fort` n’est disponible.
- Sept FU1 Outlook restent différées jusqu’à leurs bornes locales comprises entre 10:57:49 et 11:00:15.
- Résultat : cible 25 non forcée ; le passage s’arrête à 13 sortants confirmés.


## 2026-09-15 10:07 Europe/Paris — Classification Outlook

- Politique autoritaire relue intégralement : version **2.0**.
- Depuis le curseur `2026-09-15T06:24:51Z`, un message entrant a été examiné : newsletter Open Source Experience, classée `EXCLUDED_NON_CAMPAIGN`.
- Trois éléments sortants déjà confirmés (deux remerciements après refus et FU1 BANK-013) ont été exclus de la classification entrante.
- Aucun nouveau refus, réponse humaine, absence automatique ni rebond ; aucune réponse envoyée et aucun lien ouvert.
- Curseur avancé à `2026-09-15T07:59:19Z` / `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpsYAAAA`.


## 2026-09-15 10:23 Europe/Paris — Rapprochement initial-only et BANK-042

- Politique v2.0 relue intégralement ; compteur prioritaire appliqué : seuls les emails initiaux alimentent les objectifs et plafonds de campagne.
- Fenêtre 08:20–08:20 : 2 emails initiaux Gmail, 0 Outlook ; 11 autres sortants tracés séparément.
- Déduplication : BANK-042 — Giovanni Cariello — `giovanni.cariello@bnpparibas.com` retrouvé dans Gmail Envoyés, message `1a09f62edca8fabf`, fil `1a09f62edca8fabf`.
- Action : ajout idempotent de la preuve manquante dans `email_initial_confirmed` ; aucun nouvel email envoyé.
- Files prioritaires : aucun remerciement en attente et aucune FU1/FU2 due à 10:23.
- Résultat : `NO_SEND_NO_QUALIFIED_UNSENT_STOCK_AND_FOLLOWUPS_NOT_DUE`.


## 2026-09-15 10:23 Europe/Paris — LinkedIn BANK-144

- Contact : **BANK-144 — Amos .J. I.** ; URL vérifiée : `https://www.linkedin.com/in/amos-j-i-64821a87/`.
- Identité observée : Executive Director – Head of Data & IA – Natixis CIB ; relation de deuxième niveau.
- Source : rebond permanent Gmail de `amos.j@ens.psl.eu` ; bascule individuelle vers LinkedIn.
- Action : invitation envoyée sans note depuis le profil exact.
- Clé : `BANK-144|linkedin|invitation|https://www.linkedin.com/in/amos-j-i-64821a87/`.
- Preuve : alerte LinkedIn `Invitation sent to Amos .J..` et bouton `Pending`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:27 Europe/Paris — Rattrapage LinkedIn des emails invalides

- **BANK-002 — Areta ELICE** : identité et URL concordantes ; profil BNP Paribas ; état LinkedIn `En attente` observé. Aucun nouvel envoi, verrou rapproché.
- **BANK-006 — Gabriel Arnoux** : identité et URL concordantes ; IT Chapter Lead chez BNP Paribas ; état LinkedIn `En attente` observé. Aucun nouvel envoi, verrou rapproché.
- **BANK-447 — Abou Ndiongue** : profil résolu par correspondance exacte du nom, du métier Risk/Finance et de Société Générale ; URL `https://www.linkedin.com/in/abou-ndiongue-7b460532/`.
- Action BANK-447 : invitation envoyée sans note ; preuve `Invitation envoyée à Abou.`.
- Clé BANK-447 : `BANK-447|linkedin|invitation|https://www.linkedin.com/in/abou-ndiongue-7b460532/` ; résultat `SENT_CONFIRMED`.


## 2026-09-15 10:30 — Retrait du filtre de confiance email

- Instruction explicite : suppression du filtre `Statut email=Vérifié / Confiance email=Fort`.
- Nouvelle éligibilité : toute adresse non vide et syntaxiquement valide du registre, quel que soit son niveau de confiance.
- Exclusions maintenues : adresse déjà invalidée, doublon, réponse/opposition humaine, séquence fermée ou incohérence d’identité.
- Politique, état et sessions 08:30/09:30/10:30/11:30 mis à jour ; routines émettrices décalées à midi pendant le rattrapage pour éviter les envois concurrents.


## 2026-09-15 10:33 Europe/Paris — Gmail initial BANK-102

- Contact : BANK-102 — Adrien Maurel — `adrien.maurel@natixis.com`; identité concordante avec le registre.
- Éligibilité : adresse non vide et syntaxiquement valide ; `À vérifier/Moyen` accepté conformément à la suppression du filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf`, sans CC ni CCI.
- Clé : `BANK-102|gmail|initial_email|adrien.maurel@natixis.com`.
- Preuve Envoyés : `1a0a433686431465`, fil `1a0a433686431465`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:33 Europe/Paris — Contrôle LinkedIn planifié

- Politique autoritaire relue intégralement : version **2.0**.
- Page Relations triée par ajouts récents : aucune nouvelle connexion depuis BANK-066 — Yacine Seini, affichée « Connexion le 14 septembre 2026 ».
- Fil BANK-066 : relation de premier niveau, composeur vide, aucun message antérieur ni réponse humaine ; ouverture toujours `READY_FOR_SUPERVISED_SEND`.
- Messages non lus : uniquement éléments hors campagne anciens ou sponsorisés ; aucun nouveau retour de campagne et aucun refus explicite.
- FU LinkedIn due à l’heure du contrôle : **0**.
- Mode appliqué : `READ_CLASSIFY_PREPARE` ; aucun message ni invitation envoyé.
- Une page ouverte par l’exécution, puis fermée.


## 2026-09-15 10:34 Europe/Paris — Gmail initial BANK-103

- Contact : BANK-103 — Arnaud Poullaouec — `arnaud.poullaouec@natixis.com`; identité concordante avec le registre.
- Éligibilité : adresse non vide et syntaxiquement valide ; `À vérifier/Moyen` accepté conformément à la suppression du filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf`, sans CC ni CCI.
- Clé : `BANK-103|gmail|initial_email|arnaud.poullaouec@natixis.com`.
- Preuve Envoyés : `1a0a4340808e96ae`, fil `1a0a4340808e96ae`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:35 Europe/Paris — Gmail initial BANK-104

- Contact : BANK-104 — Benoît Guillot-Le Goff — `benoit.guillot-legoff@natixis.com`; identité concordante avec le registre.
- Éligibilité : adresse non vide et syntaxiquement valide ; `À vérifier/Moyen` accepté conformément à la suppression du filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf`, sans CC ni CCI.
- Clé : `BANK-104|gmail|initial_email|benoit.guillot-legoff@natixis.com`.
- Preuve Envoyés : `1a0a434a43c1648b`, fil `1a0a434a43c1648b`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:35 Europe/Paris — Gmail initial BANK-106

- Contact : BANK-106 — Blaise Boucomont — `blaise.boucomont@natixis.com`; identité concordante avec le registre.
- Éligibilité : adresse non vide et syntaxiquement valide ; `À vérifier/Moyen` accepté conformément à la suppression du filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf`, sans CC ni CCI.
- Clé : `BANK-106|gmail|initial_email|blaise.boucomont@natixis.com`.
- Preuve Envoyés : `1a0a435432b125cd`, fil `1a0a435432b125cd`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:36 Europe/Paris — Gmail initial BANK-107

- Contact : BANK-107 — Cairon Fabrice — `fabrice.cairon@natixis.com`; identité concordante avec le registre.
- Éligibilité : adresse non vide et syntaxiquement valide ; `À vérifier/Moyen` accepté conformément à la suppression du filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf`, sans CC ni CCI.
- Clé : `BANK-107|gmail|initial_email|fabrice.cairon@natixis.com`.
- Preuve Envoyés : `1a0a435dc2e5abf0`, fil `1a0a435dc2e5abf0`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:37 Europe/Paris — Gmail initial BANK-108

- Contact : BANK-108 — Cedric Kalvelage — `cedric.kalvelage@natixis.com`; identité concordante avec le registre.
- Éligibilité : adresse non vide et syntaxiquement valide ; `À vérifier/Moyen` accepté conformément à la suppression du filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf`, sans CC ni CCI.
- Clé : `BANK-108|gmail|initial_email|cedric.kalvelage@natixis.com`.
- Preuve Envoyés : `1a0a4367d55282e7`, fil `1a0a4367d55282e7`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:37 Europe/Paris — Gmail initial BANK-110

- Contact : BANK-110 — Charlotte PAVIS — `charlotte.pavis@natixis.com`; identité concordante avec le registre.
- Éligibilité : adresse non vide et syntaxiquement valide ; `À vérifier/Moyen` accepté conformément à la suppression du filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf`, sans CC ni CCI.
- Clé : `BANK-110|gmail|initial_email|charlotte.pavis@natixis.com`.
- Preuve Envoyés : `1a0a4371868924e7`, fil `1a0a4371868924e7`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:38 Europe/Paris — Gmail initial BANK-113

- Contact : BANK-113 — David GUILLAUMIN — `david.guillaumin@natixis.com`; identité concordante avec le registre.
- Éligibilité : adresse non vide et syntaxiquement valide ; `À vérifier/Moyen` accepté conformément à la suppression du filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf`, sans CC ni CCI.
- Clé : `BANK-113|gmail|initial_email|david.guillaumin@natixis.com`.
- Preuve Envoyés : `1a0a437b0b44d1e7`, fil `1a0a437b0b44d1e7`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:38 Europe/Paris — Contrôle LinkedIn sans changement

- Politique 2.0 relue ; session LinkedIn authentifiée.
- Yacine Seini (BANK-066) reste la relation de campagne la plus récente et son ouverture reste prête.
- Aucun nouveau message, refus, acceptation ou FU due observé.
- Mode `READ_CLASSIFY_PREPARE` : aucune action externe ; page de contrôle fermée.


## 2026-09-15 10:39 Europe/Paris — Gmail initial BANK-116

- Contact : BANK-116 — Etienne CADO — `etienne.cado@natixis.com`; identité concordante avec le registre.
- Éligibilité : adresse non vide et syntaxiquement valide ; `À vérifier/Moyen` accepté conformément à la suppression du filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf`, sans CC ni CCI.
- Clé : `BANK-116|gmail|initial_email|etienne.cado@natixis.com`.
- Preuve Envoyés : `1a0a4384ef546f69`, fil `1a0a4384ef546f69`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:39 Europe/Paris — Gmail initial BANK-118

- Contact : BANK-118 — Florence Katz — `florence.katz@natixis.com`; identité concordante avec le registre.
- Éligibilité : adresse non vide et syntaxiquement valide ; `À vérifier/Moyen` accepté conformément à la suppression du filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Business_Analyst_Finance_Risques.pdf`, sans CC ni CCI.
- Clé : `BANK-118|gmail|initial_email|florence.katz@natixis.com`.
- Preuve Envoyés : `1a0a438f00a03e36`, fil `1a0a438f00a03e36`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:41 Europe/Paris — Gmail initial BANK-119

- Contact : BANK-119 — Florent Buiret — `florent.buiret@natixis.com`; identité concordante avec le registre.
- Éligibilité : adresse non vide et syntaxiquement valide ; `À vérifier/Moyen` accepté sans filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf`, sans CC ni CCI.
- Clé : `BANK-119|gmail|initial_email|florent.buiret@natixis.com`.
- Preuve Envoyés : `1a0a43ab222e8bf8`, fil `1a0a43ab222e8bf8`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:42 Europe/Paris — Gmail initial BANK-121

- Contact : BANK-121 — Guillaume Leménager — `guillaume.lemenager@natixis.com`; identité concordante avec le registre.
- Éligibilité : adresse non vide et syntaxiquement valide ; `À vérifier/Moyen` accepté sans filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf`, sans CC ni CCI.
- Clé : `BANK-121|gmail|initial_email|guillaume.lemenager@natixis.com`.
- Preuve Envoyés : `1a0a43b5084c458a`, fil `1a0a43b5084c458a`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:43 Europe/Paris — Gmail initial BANK-122

- Contact : BANK-122 — Julien Nguyen — `julien.nguyen@natixis.com`; identité concordante avec le registre.
- Éligibilité : adresse non vide et syntaxiquement valide ; `À vérifier/Moyen` accepté sans filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf`, sans CC ni CCI.
- Clé : `BANK-122|gmail|initial_email|julien.nguyen@natixis.com`.
- Preuve Envoyés : `1a0a43bebcf3762a`, fil `1a0a43bebcf3762a`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:43 Europe/Paris — Gmail initial BANK-123

- Contact : BANK-123 — Kévin Boissel — `kevin.boissel@natixis.com`.
- Action : message initial et CV personnalisé confirmés après récupération d’une lecture GitHub transitoirement vide.
- Clé : `BANK-123|gmail|initial_email|kevin.boissel@natixis.com`.
- Preuve Envoyés : `1a0a43c88a02aaec`, fil `1a0a43c88a02aaec`.
- Résultat : `SENT_CONFIRMED` ; aucun renvoi effectué.


## 2026-09-15 10:46 Europe/Paris — Gmail initial BANK-126

- Contact : BANK-126 — Mathieu KNIEST — `mathieu.kniest@natixis.com`.
- Éligibilité : adresse valide ; `À vérifier/Moyen` accepté sans filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf`, sans CC ni CCI.
- Clé : `BANK-126|gmail|initial_email|mathieu.kniest@natixis.com`.
- Preuve Envoyés : `1a0a43f0fdfb4d6d`, fil `1a0a43f0fdfb4d6d`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:47 Europe/Paris — Gmail initial BANK-128

- Contact : BANK-128 — Narjess Cheikh — `narjess.cheikh@natixis.com`.
- Éligibilité : adresse valide ; `À vérifier/Moyen` accepté sans filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf`, sans CC ni CCI.
- Clé : `BANK-128|gmail|initial_email|narjess.cheikh@natixis.com`.
- Preuve Envoyés : `1a0a43fadeabbdb7`, fil `1a0a43fadeabbdb7`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:47 Europe/Paris — Gmail initial BANK-129

- Contact : BANK-129 — Nelly Carlin — `nelly.carlin@natixis.com`.
- Éligibilité : adresse valide ; `À vérifier/Moyen` accepté sans filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf`, sans CC ni CCI.
- Clé : `BANK-129|gmail|initial_email|nelly.carlin@natixis.com`.
- Preuve Envoyés : `1a0a44053c75b396`, fil `1a0a44053c75b396`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:48 Europe/Paris — Gmail initial BANK-130

- Contact : BANK-130 — Olivier Guieu — `olivier.guieu@natixis.com`.
- Éligibilité : adresse valide ; `À vérifier/Moyen` accepté sans filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf`, sans CC ni CCI.
- Clé : `BANK-130|gmail|initial_email|olivier.guieu@natixis.com`.
- Preuve Envoyés : `1a0a440f5fa93e0c`, fil `1a0a440f5fa93e0c`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:49 Europe/Paris — Gmail initial BANK-131

- Contact : BANK-131 — Romain Thiebaut — `romain.thiebaut@natixis.com`.
- Éligibilité : adresse valide ; `À vérifier/Moyen` accepté sans filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf`, sans CC ni CCI.
- Clé : `BANK-131|gmail|initial_email|romain.thiebaut@natixis.com`.
- Preuve Envoyés : `1a0a4418e0d96c5e`, fil `1a0a4418e0d96c5e`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:49 Europe/Paris — Gmail initial BANK-132

- Contact : BANK-132 — Sabrina Chobert — `sabrina.chobert@natixis.com`.
- Éligibilité : adresse valide ; `À vérifier/Moyen` accepté sans filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf`, sans CC ni CCI.
- Clé : `BANK-132|gmail|initial_email|sabrina.chobert@natixis.com`.
- Preuve Envoyés : `1a0a442266cc83f2`, fil `1a0a442266cc83f2`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:50 Europe/Paris — Gmail initial BANK-133

- Contact : BANK-133 — Sébastien Boutin — `sebastien.boutin@natixis.com`.
- Éligibilité : adresse valide ; `À vérifier/Moyen` accepté sans filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf`, sans CC ni CCI.
- Clé : `BANK-133|gmail|initial_email|sebastien.boutin@natixis.com`.
- Preuve Envoyés : `1a0a442bffcd829a`, fil `1a0a442bffcd829a`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:51 Europe/Paris — Gmail initial BANK-134

- Contact : BANK-134 — Sonia AZIZA — `sonia.aziza@natixis.com`.
- Éligibilité : adresse valide ; `À vérifier/Moyen` accepté sans filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Business_Analyst_Finance_Risques.pdf`, sans CC ni CCI.
- Clé : `BANK-134|gmail|initial_email|sonia.aziza@natixis.com`.
- Preuve Envoyés : `1a0a4435c46529f3`, fil `1a0a4435c46529f3`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:51 Europe/Paris — Gmail initial BANK-135

- Contact : BANK-135 — Stéphanie Courtin — `stephanie.courtin@natixis.com`.
- Éligibilité : adresse valide ; `À vérifier/Moyen` accepté sans filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf`, sans CC ni CCI.
- Clé : `BANK-135|gmail|initial_email|stephanie.courtin@natixis.com`.
- Preuve Envoyés : `1a0a443f761d6154`, fil `1a0a443f761d6154`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:53 Europe/Paris — Gmail initial BANK-137

- Contact : BANK-137 — Yassine HAMDI, CFA — `yassine.hamdi@natixis.com`.
- Éligibilité : adresse valide ; `À vérifier/Faible` accepté sans filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf`.
- Clé : `BANK-137|gmail|initial_email|yassine.hamdi@natixis.com`.
- Preuve Envoyés : `1a0a4458c05846ea`, fil `1a0a4458c05846ea`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:54 Europe/Paris — Gmail initial BANK-201

- Contact : BANK-201 — Abdelkrim DIAB — `abdelkrim.diab@bpce.fr`.
- Éligibilité : adresse valide ; `À vérifier/Moyen` accepté sans filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf`.
- Clé : `BANK-201|gmail|initial_email|abdelkrim.diab@bpce.fr`.
- Preuve Envoyés : `1a0a446297c84a43`, fil `1a0a446297c84a43`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:54 Europe/Paris — Gmail initial BANK-202

- Contact : BANK-202 — Abdelnacer Bessaih — `abdelnacer.bessaih@bpce.fr`.
- Éligibilité : adresse valide ; `À vérifier/Moyen` accepté sans filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf`.
- Clé : `BANK-202|gmail|initial_email|abdelnacer.bessaih@bpce.fr`.
- Preuve Envoyés : `1a0a446c31302d3d`, fil `1a0a446c31302d3d`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:55 Europe/Paris — Gmail initial BANK-205

- Contact : BANK-205 — Alexis THIERY — `alexis.thiery@bpce.fr`.
- Éligibilité : adresse valide ; `À vérifier/Moyen` accepté sans filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf`.
- Clé : `BANK-205|gmail|initial_email|alexis.thiery@bpce.fr`.
- Preuve Envoyés : `1a0a447636e6365d`, fil `1a0a447636e6365d`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:56 Europe/Paris — Gmail initial BANK-208

- Contact : BANK-208 — Aristide Buirette — `aristide.buirette@protiviti.com`.
- Éligibilité : adresse valide ; `À vérifier/Moyen` accepté sans filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf`.
- Clé : `BANK-208|gmail|initial_email|aristide.buirette@protiviti.com`.
- Preuve Envoyés : `1a0a44802644380c`, fil `1a0a44802644380c`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:56 Europe/Paris — Gmail initial BANK-209

- Contact : BANK-209 — Aurélie SAR — `aurelie.sar@bpce.fr`.
- Éligibilité : adresse valide ; `À vérifier/Moyen` accepté sans filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf`.
- Clé : `BANK-209|gmail|initial_email|aurelie.sar@bpce.fr`.
- Preuve Envoyés : `1a0a4489d088a01c`, fil `1a0a4489d088a01c`.
- Résultat : `SENT_CONFIRMED`.


## 2026-09-15 10:57 Europe/Paris — Gmail initial BANK-211

- Contact : BANK-211 — Christophe Couchi — `christophe.couchi@bpce.fr`.
- Éligibilité : adresse valide ; `À vérifier/Moyen` accepté sans filtre de confiance.
- Action : modèle personnalisé et `CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf`.
- Clé : `BANK-211|gmail|initial_email|christophe.couchi@bpce.fr`.
- Preuve Envoyés : `1a0a4493ba671d3a`, fil `1a0a4493ba671d3a`.
- Résultat : `SENT_CONFIRMED`.

- 2026-09-15 10:56 Europe/Paris — Contrôle LinkedIn planifié, lecture seule : politique v2.0 vérifiée; session authentifiée; aucune nouvelle réponse humaine ni refus de campagne; Anass Barrahhou observé comme nouvelle relation mais absent du registre (hors campagne, aucune action); BANK-066 reste prêt pour un envoi supervisé; aucun message ni invitation envoyé; page ouverte par l’exécution refermée.


## 2026-09-15 10:59 Europe/Paris — Outlook FU1 BANK-014

- Contact : BANK-014 — Jean Heang — `jean.heang@bnpparibas.com`.
- Aucun retour trouvé avant l’envoi ; borne minimale : 2026-09-15T10:57:49+02:00.
- Action : FU1 dans le fil Outlook, sans pièce jointe, CC ni CCI.
- Clé : `BANK-014|outlook|follow_up_1|AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH5Bt_MAAAA`.
- Preuve Éléments envoyés : `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpsZAAAA`.
- Résultat : `SENT_CONFIRMED`; exclu du compteur initial.


## 2026-09-15 11:01 Europe/Paris — Outlook FU1 BANK-015

- Contact : BANK-015 — Ozge Korukmez — `ozge.korukmez@bnpparibas.com`.
- Aucun retour trouvé avant l’envoi ; borne minimale : 2026-09-15T10:58:09+02:00.
- Action : FU1 dans le fil Outlook, sans pièce jointe, CC ni CCI.
- Clé : `BANK-015|outlook|follow_up_1|AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH5Bt_NAAAA`.
- Preuve Éléments envoyés : `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpsaAAAA`.
- Résultat : `SENT_CONFIRMED`; exclu du compteur initial.


## 2026-09-15 11:02 Europe/Paris — Outlook FU1 BANK-016

- Contact : BANK-016 — Aurelie DESNOS — `aurelie.desnos@bnpparibas.com`.
- Aucun retour trouvé avant l’envoi ; borne minimale : 2026-09-15T10:58:32+02:00.
- Action : FU1 dans le fil Outlook, sans pièce jointe, CC ni CCI.
- Clé : `BANK-016|outlook|follow_up_1|AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH5Bt_OAAAA`.
- Preuve Éléments envoyés : `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpsbAAAA`.
- Résultat : `SENT_CONFIRMED`; exclu du compteur initial.


## 2026-09-15 11:02 Europe/Paris — Outlook FU1 BANK-017

- Contact : BANK-017 — Bertrand Bezanger — `bertrand.bezanger@bnpparibas.com`.
- Aucun retour trouvé avant l’envoi ; borne minimale : 2026-09-15T10:59:08+02:00.
- Action : FU1 dans le fil Outlook, sans pièce jointe, CC ni CCI.
- Clé : `BANK-017|outlook|follow_up_1|AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH5Bt_PAAAA`.
- Preuve Éléments envoyés : `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpscAAAA`.
- Résultat : `SENT_CONFIRMED`; exclu du compteur initial.


## 2026-09-15 11:03 Europe/Paris — Outlook FU1 BANK-018

- Contact : BANK-018 — Gaël Le Roux — `gael.leroux@bnpparibas.com`.
- Aucun retour trouvé avant l’envoi ; borne minimale : 2026-09-15T10:59:34+02:00.
- Action : FU1 dans le fil Outlook, sans pièce jointe, CC ni CCI.
- Clé : `BANK-018|outlook|follow_up_1|AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH5Bt_QAAAA`.
- Preuve Éléments envoyés : `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpsdAAAA`.
- Résultat : `SENT_CONFIRMED`; exclu du compteur initial.


## 2026-09-15 11:04 Europe/Paris — Outlook FU1 BANK-019

- Contact : BANK-019 — Cyril CHANARD — `cyril.chanard@bnpparibas.com`.
- Aucun retour trouvé avant l’envoi ; borne minimale : 2026-09-15T10:59:54+02:00.
- Action : FU1 dans le fil Outlook, sans pièce jointe, CC ni CCI.
- Clé : `BANK-019|outlook|follow_up_1|AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH5Bt_RAAAA`.
- Preuve Éléments envoyés : `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpseAAAA`.
- Résultat : `SENT_CONFIRMED`; exclu du compteur initial.


## 2026-09-15 11:04 Europe/Paris — Outlook FU1 BANK-020

- Contact : BANK-020 — Stephane Giovannoni — `stephane.giovannoni@bnpparibas.com`.
- Aucun retour trouvé avant l’envoi ; borne minimale : 2026-09-15T11:00:15+02:00.
- Action : FU1 dans le fil Outlook, sans pièce jointe, CC ni CCI.
- Clé : `BANK-020|outlook|follow_up_1|AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH5Bt_SAAAA`.
- Preuve Éléments envoyés : `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpsfAAAA`.
- Résultat : `SENT_CONFIRMED`; exclu du compteur initial.

- 2026-09-15T11:11:15.000+02:00 — BANK-212 — Gmail `initial_email` — destinataire `david.soulat@bpce.fr` — clé `BANK-212|gmail|initial_email|david.soulat@bpce.fr` — `SENT_CONFIRMED` — preuve Envoyés/thread `1a0a455b6032c26e`, message `1a0a455b6032c26e`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:11:58.000+02:00 — BANK-216 — Gmail `initial_email` — destinataire `gautier.bariety@bpce.fr` — clé `BANK-216|gmail|initial_email|gautier.bariety@bpce.fr` — `SENT_CONFIRMED` — preuve Envoyés/thread `1a0a4565fccc8109`, message `1a0a4565fccc8109`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:12:43.000+02:00 — BANK-217 — Gmail `initial_email` — destinataire `hadya.ndieguene@bpce.fr` — clé `BANK-217|gmail|initial_email|hadya.ndieguene@bpce.fr` — `SENT_CONFIRMED` — preuve Envoyés/thread `1a0a4570b511176d`, message `1a0a4570b511176d`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:13:25.000+02:00 — BANK-219 — Gmail `initial_email` — destinataire `iris.dahan@bpce.fr` — clé `BANK-219|gmail|initial_email|iris.dahan@bpce.fr` — `SENT_CONFIRMED` — preuve Envoyés/thread `1a0a457afdac8a49`, message `1a0a457afdac8a49`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:14:07.000+02:00 — BANK-221 — Gmail `initial_email` — destinataire `jeanpaul.bey@bpce.fr` — clé `BANK-221|gmail|initial_email|jeanpaul.bey@bpce.fr` — `SENT_CONFIRMED` — preuve Envoyés/thread `1a0a45855efbe08e`, message `1a0a45855efbe08e`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:14:49.000+02:00 — BANK-224 — Gmail `initial_email` — destinataire `jonathan.mattheuws@bpce.fr` — clé `BANK-224|gmail|initial_email|jonathan.mattheuws@bpce.fr` — `SENT_CONFIRMED` — preuve Envoyés/thread `1a0a458f82deb730`, message `1a0a458f82deb730`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:15:32.000+02:00 — BANK-234 — Gmail `initial_email` — destinataire `ronan.chambe@bpce.fr` — clé `BANK-234|gmail|initial_email|ronan.chambe@bpce.fr` — `SENT_CONFIRMED` — preuve Envoyés/thread `1a0a459a05ffbe76`, message `1a0a459a05ffbe76`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:16:14.000+02:00 — BANK-237 — Gmail `initial_email` — destinataire `stephanie.tardieux@bpce.fr` — clé `BANK-237|gmail|initial_email|stephanie.tardieux@bpce.fr` — `SENT_CONFIRMED` — preuve Envoyés/thread `1a0a45a479610c5a`, message `1a0a45a479610c5a`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:16:57.000+02:00 — BANK-238 — Gmail `initial_email` — destinataire `tetiana.bila@bpce.fr` — clé `BANK-238|gmail|initial_email|tetiana.bila@bpce.fr` — `SENT_CONFIRMED` — preuve Envoyés/thread `1a0a45aecfe7fabd`, message `1a0a45aecfe7fabd`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:17:41.000+02:00 — BANK-241 — Gmail `initial_email` — destinataire `vincent.dai@meritis.fr` — clé `BANK-241|gmail|initial_email|vincent.dai@meritis.fr` — `SENT_CONFIRMED` — preuve Envoyés/thread `1a0a45b98d6e083e`, message `1a0a45b98d6e083e`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:18:22.000+02:00 — BANK-242 — Gmail `initial_email` — destinataire `vincent.maze@metrane.com` — clé `BANK-242|gmail|initial_email|vincent.maze@metrane.com` — `SENT_CONFIRMED` — preuve Envoyés/thread `1a0a45c3b4e42c6a`, message `1a0a45c3b4e42c6a`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:19:04.000+02:00 — BANK-244 — Gmail `initial_email` — destinataire `yannick.bruneau@bpce.fr` — clé `BANK-244|gmail|initial_email|yannick.bruneau@bpce.fr` — `SENT_CONFIRMED` — preuve Envoyés/thread `1a0a45cdfbf6b168`, message `1a0a45cdfbf6b168`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:19:46.000+02:00 — BANK-245 — Gmail `initial_email` — destinataire `yvesmarie.cosquer@bpce.fr` — clé `BANK-245|gmail|initial_email|yvesmarie.cosquer@bpce.fr` — `SENT_CONFIRMED` — preuve Envoyés/thread `1a0a45d83e764e3a`, message `1a0a45d83e764e3a`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:20:28.000+02:00 — BANK-301 — Gmail `initial_email` — destinataire `aboubacar.toure@ca-cib.com` — clé `BANK-301|gmail|initial_email|aboubacar.toure@ca-cib.com` — `SENT_CONFIRMED` — preuve Envoyés/thread `1a0a45e27e0c471b`, message `1a0a45e27e0c471b`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:21:11.000+02:00 — BANK-306 — Gmail `initial_email` — destinataire `anneperrault@credit-agricole.net` — clé `BANK-306|gmail|initial_email|anneperrault@credit-agricole.net` — `SENT_CONFIRMED` — preuve Envoyés/thread `1a0a45ecd5545f96`, message `1a0a45ecd5545f96`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:21:54.000+02:00 — BANK-307 — Gmail `initial_email` — destinataire `anthony.simpson@ca-cib.com` — clé `BANK-307|gmail|initial_email|anthony.simpson@ca-cib.com` — `SENT_CONFIRMED` — preuve Envoyés/thread `1a0a45f74ddf98cc`, message `1a0a45f74ddf98cc`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:22:36.000+02:00 — BANK-312 — Gmail `initial_email` — destinataire `ayad.ouabbou@ca-cib.com` — clé `BANK-312|gmail|initial_email|ayad.ouabbou@ca-cib.com` — `SENT_CONFIRMED` — preuve Envoyés/thread `1a0a460184c67de1`, message `1a0a460184c67de1`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:23:18.000+02:00 — BANK-313 — Gmail `initial_email` — destinataire `bertrandayoul@credit-agricole.net` — clé `BANK-313|gmail|initial_email|bertrandayoul@credit-agricole.net` — `SENT_CONFIRMED` — preuve Envoyés/thread `1a0a460bd104e189`, message `1a0a460bd104e189`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:25:22.000+02:00 — BANK-315 — Outlook `initial_email` — destinataire `caroline.poulin@ca-cib.com` — clé `BANK-315|outlook|initial_email|caroline.poulin@ca-cib.com` — `SENT_CONFIRMED` après indexation différée — preuve Outlook Envoyés `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpsgAAAA`; aucun renvoi.

- 2026-09-15T11:39:51.000+02:00 — BANK-316 — Outlook `initial_email` — destinataire `assissou@societegenerale.fr` — clé `BANK-316|outlook|initial_email|assissou@societegenerale.fr` — `SENT_CONFIRMED` — preuve Outlook Envoyés `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpshAAAA`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:40:43.000+02:00 — BANK-317 — Outlook `initial_email` — destinataire `christophe.jourdan@ca-cib.com` — clé `BANK-317|outlook|initial_email|christophe.jourdan@ca-cib.com` — `SENT_CONFIRMED` — preuve Outlook Envoyés `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpsiAAAA`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:41:42.000+02:00 — BANK-318 — Outlook `initial_email` — destinataire `christophe.roques@ca-assurances.fr` — clé `BANK-318|outlook|initial_email|christophe.roques@ca-assurances.fr` — `SENT_CONFIRMED` — preuve Outlook Envoyés `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpsjAAAA`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:42:38.000+02:00 — BANK-319 — Outlook `initial_email` — destinataire `francoisbourgade@credit-agricole.net` — clé `BANK-319|outlook|initial_email|francoisbourgade@credit-agricole.net` — `SENT_CONFIRMED` — preuve Outlook Envoyés `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpskAAAA`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:43:31.000+02:00 — BANK-321 — Outlook `initial_email` — destinataire `gregory.philippe@ca-cib.com` — clé `BANK-321|outlook|initial_email|gregory.philippe@ca-cib.com` — `SENT_CONFIRMED` — preuve Outlook Envoyés `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpslAAAA`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:44:23.000+02:00 — BANK-322 — Outlook `initial_email` — destinataire `herve.hoarau@ca-cib.com` — clé `BANK-322|outlook|initial_email|herve.hoarau@ca-cib.com` — `SENT_CONFIRMED` — preuve Outlook Envoyés `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpsmAAAA`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:45:17.000+02:00 — BANK-323 — Outlook `initial_email` — destinataire `ilona@ca-cib.com` — clé `BANK-323|outlook|initial_email|ilona@ca-cib.com` — `SENT_CONFIRMED` — preuve Outlook Envoyés `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpsnAAAA`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:46:08.000+02:00 — BANK-325 — Outlook `initial_email` — destinataire `jeanclaude.c@ca-cib.com` — clé `BANK-325|outlook|initial_email|jeanclaude.c@ca-cib.com` — `SENT_CONFIRMED` — preuve Outlook Envoyés `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpsoAAAA`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:47:00.000+02:00 — BANK-326 — Outlook `initial_email` — destinataire `jedidiamisanasolo@credit-agricole.net` — clé `BANK-326|outlook|initial_email|jedidiamisanasolo@credit-agricole.net` — `SENT_CONFIRMED` — preuve Outlook Envoyés `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpspAAAA`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:47:52.000+02:00 — BANK-327 — Outlook `initial_email` — destinataire `josephamuriel.mbom@ca-cib.com` — clé `BANK-327|outlook|initial_email|josephamuriel.mbom@ca-cib.com` — `SENT_CONFIRMED` — preuve Outlook Envoyés `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpsqAAAA`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:48:44.000+02:00 — BANK-329 — Outlook `initial_email` — destinataire `ludovicpruvost@credit-agricole.net` — clé `BANK-329|outlook|initial_email|ludovicpruvost@credit-agricole.net` — `SENT_CONFIRMED` — preuve Outlook Envoyés `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpsrAAAA`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:49:36.000+02:00 — BANK-332 — Outlook `initial_email` — destinataire `raquel@ca-cib.com` — clé `BANK-332|outlook|initial_email|raquel@ca-cib.com` — `SENT_CONFIRMED` — preuve Outlook Envoyés `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpssAAAA`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:50:35.000+02:00 — BANK-333 — Outlook `initial_email` — destinataire `stephane.coulomb@ca-cib.com` — clé `BANK-333|outlook|initial_email|stephane.coulomb@ca-cib.com` — `SENT_CONFIRMED` — preuve Outlook Envoyés `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpstAAAA`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:51:31.000+02:00 — BANK-334 — Outlook `initial_email` — destinataire `timothee.lejeune@ca-paris.fr` — clé `BANK-334|outlook|initial_email|timothee.lejeune@ca-paris.fr` — `SENT_CONFIRMED` — preuve Outlook Envoyés `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpsuAAAA`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:52:25.000+02:00 — BANK-401 — Outlook `initial_email` — destinataire `abass.atarigbe@socgen.com` — clé `BANK-401|outlook|initial_email|abass.atarigbe@socgen.com` — `SENT_CONFIRMED` — preuve Outlook Envoyés `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpsvAAAA`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:53:17.000+02:00 — BANK-402 — Outlook `initial_email` — destinataire `adnane.bekkali@socgen.com` — clé `BANK-402|outlook|initial_email|adnane.bekkali@socgen.com` — `SENT_CONFIRMED` — preuve Outlook Envoyés `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpswAAAA`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15T11:54:11.000+02:00 — BANK-403 — Outlook `initial_email` — destinataire `devalroger@societegenerale.fr` — clé `BANK-403|outlook|initial_email|devalroger@societegenerale.fr` — `SENT_CONFIRMED` — preuve Outlook Envoyés `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpsxAAAA`; règle d’éligibilité sans filtre Statut/Confiance.

- 2026-09-15 12:18 Europe/Paris — `REDIRECTION_MANUAL_AND_UNANSWERED_REQUEST_FOLLOWUP_2026_09_15` : seuls les refus humains explicites sans redirection déclenchent le remerciement automatique. Toute orientation vers une personne, un service, une équipe, une adresse ou un portail est classée `REDIRECTION_MANUAL_REQUIRED`, réservée à Yann et exclue de tout envoi automatique. Une demande explicite envoyée manuellement par Yann et restée sans réponse peut désormais recevoir une unique relance après deux jours ouvrés, via le modèle exact de `templates/follow_up_messages.md`; même boîte et même fil, aucune pièce jointe/CC/CCI, verrou `contact_id+email+manual_request_fu1+thread_id+source_message_id`, preuve Envoyés obligatoire. Politique, état et huit routines email synchronisés.


## Contrôle LinkedIn planifié — 2026-09-15T12:32:45+02:00

- Politique canonique relue intégralement sur `main` : `docs/AUTOMATION_POLICY_FINAL.md`, version 2.0 confirmée ; état d’exécution relu avant le contrôle.
- Mode appliqué : `READ_CLASSIFY_PREPARE` ; une seule page créée par ce contrôle, puis fermée ; aucun message, invitation ou autre action externe envoyé.
- Relations récentes : aucune nouvelle acceptation de campagne après BANK-066 — Yacine Seini. Anass Barrahhou reste classé hors campagne, sans action.
- Conversations : aucune nouvelle réponse humaine ni refus explicite. Les arrêts existants de BANK-115 et BANK-210 restent inchangés.
- BANK-066 — Yacine Seini : relation de premier niveau toujours visible ; composeur ciblé vide ; ouverture initiale toujours prête depuis `2026-09-15T08:03:31+02:00`.
- BANK-112 — David DIGRIDI : message initial confirmé le `2026-09-11T09:44:41.954Z` ; fil exact contrôlé sans réponse ; FU1 échue le `2026-09-15T11:44:41.954+02:00` et préparée depuis le modèle validé.
- BANK-215 — Dorian Beuscart : message initial confirmé le `2026-09-11T10:03:55.064Z` ; fil exact contrôlé sans réponse ; FU1 échue le `2026-09-15T12:03:55.064+02:00` et préparée depuis le modèle validé.
- BANK-236 — Souhaib MARZOUKI : message initial confirmé le `2026-09-11T10:21:18.632Z` ; fil exact contrôlé sans réponse ; FU1 échue le `2026-09-15T12:21:18.632+02:00` et préparée depuis le modèle validé.
- Les variables factuelles proviennent des messages initiaux visibles : transformation des processus bancaires, donnée et reporting de risque, parcours et opérations de paiement.
- Files prêtes, dans l’ordre : ouverture BANK-066, puis FU1 BANK-112, BANK-215 et BANK-236. Aucun verrou d’envoi acquis en mode planifié ; statut `READY_FOR_SUPERVISED_SEND` uniquement.
- Hajar Nakiri et Mehdi Quarmochi ne sont pas encore arrivés à leur échéance prudente au moment de ce contrôle. Aucun CAPTCHA, avertissement, restriction ou défaut d’authentification observé.


## Réconciliation Gmail et Outlook — 2026-09-15T12:44:04+02:00

- Politique canonique `docs/AUTOMATION_POLICY_FINAL.md` version 2.0 relue intégralement avant l’état et les boîtes ; aucun lien de vérification ouvert.
- Gmail : 13 nouveaux messages examinés depuis le curseur, dont 6 liés à la campagne et 7 hors campagne.
- `BANK-106` — Blaise Boucomont — message `1a0a48daecf49435` — `REDIRECTION_MANUAL_REQUIRED` — équipe sans recrutement, orientation vers les équipes IT transformation/data ; relances email et LinkedIn arrêtées ; aucune réponse automatique.
- `BANK-103` — Arnaud Poullaouec — message `1a0a438b77077233` — `REDIRECTION_MANUAL_REQUIRED` — orientation vers la RH via le site BPCE ; relances email et LinkedIn arrêtées ; traitement réservé à Yann.
- `BANK-009` — Kevin Khammy — message `1a0a443fe634393e` — `REFUS` — aucun poste externe ouvert ; relances multicanales arrêtées. Réponse de courtoisie automatique non envoyée : réponse personnelle déjà présente dans Envoyés sous `1a0a451c642370be`.
- `BANK-234` — Ronan Chambe — message `1a0a459d21a224b1` — absence automatique jusqu’au 15 septembre inclus ; reprise le 16 septembre.
- `BANK-113` — David GUILLAUMIN — message `1a0a438056bcb393` — absence automatique, retour le 21 septembre ; reprise le 22 septembre.
- `BANK-116` — Etienne CADO — message `1a0a438867257fa5` — `BOUNCE_TEMPORAIRE`, boîte pleine ; suspension 48 heures jusqu’au 17 septembre à 12 h 39, sans renvoi de l’initial.
- Outlook : 39 éléments fournisseur après curseur, dont 26 messages sortants exclus et 13 entrants examinés ; 12 liés à la campagne et 1 newsletter hors campagne.
- `BANK-319` — François Bourgade — message `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACARMAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BjsNAAAA` — `BOUNCE_DUR`, adresse introuvable ; email arrêté et file LinkedIn sans doublon.
- `BANK-326` — Jedidia Misanasolo — message `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACARMAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BjsUAAAA` — `BOUNCE_DUR`, adresse introuvable ; email arrêté et file LinkedIn sans doublon.
- `BANK-329` — Ludovic PRUVOST — message `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACARMAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BjsTAAAA` — `BOUNCE_DUR`, adresse introuvable ; email arrêté et file LinkedIn sans doublon.
- `BANK-321`, `BANK-323`, `BANK-325`, `BANK-327` et `BANK-332` — notifications CA-CIB demandant de réessayer — `BOUNCE_TEMPORAIRE` ; suspension 48 heures, sans invalidation.
- `BANK-316`, `BANK-402` et `BANK-403` — notifications Société Générale sans code SMTP ni mention d’adresse inexistante — `REBOND_INDETERMINE` ; relances suspendues et revue requise, aucune invalidation irréversible.
- `BANK-317` — Christophe JOURDAN — message `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BfDaAAAA` — absence automatique sans date ; contrôle après cinq jours ouvrés, le 23 septembre.
- Files vérifiées dans l’ordre : aucun remerciement de refus en attente ; aucune demande manuelle sans réponse en attente ; aucune FU1/FU2 de candidature due.
- Actions externes : aucun email initial, remerciement, relance manuelle, FU1 ou FU2 envoyé pendant ce passage. Aucun verrou d’envoi acquis.
- Registre CSV, état, métriques et preuves mis à jour de façon idempotente. Les trois rebonds permanents n’arrêtent que les adresses concernées ; aucune pause globale.


- 2026-09-15T13:22:41+02:00 — Contrôle email horaire : politique 2.0 et état relus ; 3 messages Gmail hors campagne, 0 message Outlook nouveau ; aucune réponse de remerciement, demande manuelle, FU1 ou FU2 due ; aucun envoi et aucun verrou acquis ; curseur Gmail avancé, compteurs inchangés.


- 2026-09-15T13:26:09+02:00 — Classification Outlook horaire : politique 2.0 et état relus ; aucun message après le curseur `2026-09-15T10:24:36Z` ; 100 éléments envoyés rapprochés, aucun message manuel admissible hors initiales/FU/remerciements ; aucune mutation de contact, aucun envoi et aucun verrou acquis.

- 2026-09-15T14:05:54+02:00 — BANK-404 / outlook / initial_email : SENT_CONFIRMED ; destinataire alexandre.segouin@socgen.com ; preuve message_id `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpsyAAAA` ; objet « Candidature spontanée – Risk Data Analyst – Yann-Emmanuel BROU ».

<!-- OUTLOOK_INITIAL_BANK-405_20260915 -->
- 2026-09-15T12:24:30Z — BANK-405 / outlook / initial_email : SENT_CONFIRMED ; destinataire angelique.lesourd@socgen.com ; objet « Candidature spontanée – Risk Data Analyst – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpszAAAA`.

<!-- OUTLOOK_INITIAL_BANK-407_20260915 -->
- 2026-09-15T12:25:17Z — BANK-407 / outlook / initial_email : SENT_CONFIRMED ; destinataire celine.alwardini@socgen.com ; objet « Candidature spontanée – Business Analyst Transformation & Opérations – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7Bps0AAAA`.

<!-- OUTLOOK_INITIAL_BANK-408_20260915 -->
- 2026-09-15T12:26:06Z — BANK-408 / outlook / initial_email : SENT_CONFIRMED ; destinataire christine.balan@socgen.com ; objet « Candidature spontanée – Risk Data Analyst – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7Bps1AAAA`.

<!-- OUTLOOK_INITIAL_BANK-409_20260915 -->
- 2026-09-15T12:26:55Z — BANK-409 / outlook / initial_email : SENT_CONFIRMED ; destinataire christine.lecart@socgen.com ; objet « Candidature spontanée – Risk Data Analyst – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7Bps2AAAA`.

<!-- OUTLOOK_INITIAL_BANK-410_20260915 -->
- 2026-09-15T12:27:44Z — BANK-410 / outlook / initial_email : SENT_CONFIRMED ; destinataire menard@societegenerale.fr ; objet « Candidature spontanée – Risk Data Analyst – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7Bps3AAAA`.

<!-- OUTLOOK_INITIAL_BANK-411_20260915 -->
- 2026-09-15T12:28:35Z — BANK-411 / outlook / initial_email : SENT_CONFIRMED ; destinataire sandra.cochet@socgen.com ; objet « Candidature spontanée – Risk Data Analyst – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7Bps4AAAA`.


<!-- EMAIL_FOLLOWUP_RECONCILIATION_20260915_1430 -->
- 2026-09-15T14:30:00+02:00 — Contrôle email horaire : politique 2.0 et état relus ; Gmail : 1 message hors campagne ; Outlook : 1 retour de campagne et 6 éléments sortants exclus après le curseur ; aucune réponse humaine.
- 2026-09-15T14:30:00+02:00 — BANK-410 / Outlook / `REBOND_INDETERMINE` — adresse `menard@societegenerale.fr` — source `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BfDdAAAA` — notification générique sans code SMTP ni mention explicite d’adresse inexistante ; `SUSPEND_REVIEW_REQUIRED`, aucune invalidation ni file LinkedIn.
- 2026-09-15T14:30:00+02:00 — Files vérifiées : 0 remerciement de refus, 0 demande manuelle et 0 FU1/FU2 dus ; aucun email envoyé, aucun verrou acquis ; prochaine échéance connue le 16 septembre 2026 à 12 h 31.


<!-- GMAIL_CLASSIFIER_20260915_143455 -->
- 2026-09-15T14:34:55+02:00 — Classification Gmail horaire : message `1a0a50e29333afd5` de `No_reply@gls-france.com`, objet « Votre colis arrive bientôt », classé hors campagne ; aucune action de séquence, aucun libellé de campagne et aucun envoi ; curseur avancé au `history_id 9097450`.


<!-- OUTLOOK_CLASSIFICATION_20260915_1525 -->
- 2026-09-15T15:25:17+02:00 — Classification Outlook : politique 2.0 et état relus ; 1 élément fournisseur après le curseur, exclu comme message sortant BANK-411 déjà confirmé ; 0 message entrant, 0 réponse humaine, 0 refus, 0 redirection, 0 rebond, 0 action externe. Les 100 derniers éléments envoyés ne contiennent aucune nouvelle demande manuelle admissible ; curseur avancé à `2026-09-15T12:28:35Z`.

<!-- OUTLOOK_CLASSIFICATION_20260915_154625 -->
## 2026-09-15 15:46 — Contrôle Outlook

- Politique v2.0 lue et compte `yann.brou222@outlook.com` vérifié.
- Curseur inchangé : `2026-09-15T12:28:35Z` / message `...H7Bps4AAAA`.
- Nouveaux messages après curseur : 0.
- Éléments envoyés inspectés : 100 ; nouveaux messages depuis le contrôle précédent : 0.
- Actions externes : 0 ; réponses de refus en attente : 0 ; demandes manuelles en attente : 0.
- Résultat : `NO_SIGNIFICANT_CHANGE`.


<!-- LINKEDIN_CONTROL_20260915_155210 -->
## 2026-09-15 15:52 — Contrôle LinkedIn

- Politique v2.0 et état relus avant le contrôle ; compte LinkedIn authentifié comme Yann-Emmanuel Brou, sans signal de sécurité.
- Connexions récentes : aucune nouvelle acceptation de campagne. Anass Barrahhou, connecté le 15 septembre, est déjà enregistré comme `OUTSIDE_CAMPAIGN_NO_ACTION`.
- `BANK-066` — Yacine Seini — relation de 1er niveau confirmée ; fil neuf vide ; ouverture toujours prête, sans saisie ni envoi.
- `BANK-112`, `BANK-215`, `BANK-236` — fils David DIGRIDI, Dorian Beuscart et Souhaib MARZOUKI vérifiés ; seul le message initial de Yann est visible, aucune réponse humaine ; FU1 toujours prêtes.
- `BANK-319` — François Bourgade — profil exact, 3e niveau, action « Inviter François Bourgade à rejoindre votre réseau » visible dans le menu Plus ; invitation sans note préparée.
- `BANK-329` — Ludovic PRUVOST — profil exact, 2e niveau, action « Inviter Ludovic PRUVOST à rejoindre votre réseau » visible ; invitation sans note préparée.
- `BANK-326` — Jedidia Misanasolo — profil exact, 3e niveau, action « Inviter Jedidia Misanasolo à rejoindre votre réseau » visible dans le menu Plus ; invitation sans note préparée.
- Rapprochement métrique : quatre invitations uniques confirmées aujourd’hui (BANK-144, BANK-002, BANK-006, BANK-447) ; compteur journalier corrigé de 2 à 4.
- Actions externes : 0 message, 0 invitation. Page ouverte par ce passage : 1 ; page refermée : 1. Résultat : `READY_BATCH_PREPARED`.

<!-- OUTLOOK_INITIAL_BANK-412_20260915 -->
- 2026-09-15T14:09:39Z — BANK-412 / outlook / initial_email : SENT_CONFIRMED ; destinataire dalia.khachab@socgen.com ; objet « Candidature spontanée – Risk Data Analyst – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7Bps5AAAA`.

<!-- OUTLOOK_INITIAL_BANK-414_20260915 -->
- 2026-09-15T14:10:30Z — BANK-414 / outlook / initial_email : SENT_CONFIRMED ; destinataire dekie.liu@socgen.com ; objet « Candidature spontanée – Risk Data Analyst – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7Bps6AAAA`.

<!-- OUTLOOK_INITIAL_BANK-416_20260915 -->
- 2026-09-15T14:11:16Z — BANK-416 / outlook / initial_email : SENT_CONFIRMED ; destinataire elitza.munera@socgen.com ; objet « Candidature spontanée – Risk Data Analyst – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7Bps7AAAA`.

<!-- OUTLOOK_INITIAL_BANK-417_20260915 -->
- 2026-09-15T14:12:03Z — BANK-417 / outlook / initial_email : SENT_CONFIRMED ; destinataire emmanuel.lebacon@socgen.com ; objet « Candidature spontanée – Business Analyst Transformation & Opérations – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7Bps8AAAA`.

<!-- OUTLOOK_INITIAL_BANK-419_20260915 -->
- 2026-09-15T14:12:57Z — BANK-419 / outlook / initial_email : SENT_CONFIRMED ; destinataire filipe.pereira@socgen.com ; objet « Candidature spontanée – Risk Data Analyst – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7Bps9AAAA`.

<!-- OUTLOOK_INITIAL_BANK-420_20260915 -->
- 2026-09-15T14:13:48Z — BANK-420 / outlook / initial_email : SENT_CONFIRMED ; destinataire duplessisvaidiere@societegenerale.fr ; objet « Candidature spontanée – Risk Data Analyst – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7Bps_AAAA`.

<!-- OUTLOOK_INITIAL_BANK-422_20260915 -->
- 2026-09-15T14:14:32Z — BANK-422 / outlook / initial_email : SENT_CONFIRMED ; destinataire frederic.laurent@socgen.com ; objet « Candidature spontanée – Business Analyst Transformation & Opérations – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7Bps-AAAA`.

<!-- OUTLOOK_INITIAL_BANK-423_20260915 -->
- 2026-09-15T14:15:25Z — BANK-423 / outlook / initial_email : SENT_CONFIRMED ; destinataire poels@societegenerale.fr ; objet « Candidature spontanée – Risk Data Analyst – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BptAAAAA`.

<!-- OUTLOOK_INITIAL_BANK-425_20260915 -->
- 2026-09-15T14:16:14Z — BANK-425 / outlook / initial_email : SENT_CONFIRMED ; destinataire karine.hazard@socgen.com ; objet « Candidature spontanée – Risk Data Analyst – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BptBAAAA`.

<!-- OUTLOOK_INITIAL_BANK-426_20260915 -->
- 2026-09-15T14:17:02Z — BANK-426 / outlook / initial_email : SENT_CONFIRMED ; destinataire laurence.voinier@socgen.com ; objet « Candidature spontanée – Risk Data Analyst – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BptCAAAA`.

<!-- OUTLOOK_INITIAL_BANK-427_20260915 -->
- 2026-09-15T14:17:51Z — BANK-427 / outlook / initial_email : SENT_CONFIRMED ; destinataire lilia.charrada@socgen.com ; objet « Candidature spontanée – Analyste Risques Opérationnels – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Risques_Operationnels.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BptDAAAA`.

<!-- OUTLOOK_INITIAL_BANK-428_20260915 -->
- 2026-09-15T14:18:43Z — BANK-428 / outlook / initial_email : SENT_CONFIRMED ; destinataire marie.lafleuriere@socgen.com ; objet « Candidature spontanée – Risk Data Analyst – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BptEAAAA`.

<!-- OUTLOOK_INITIAL_BANK-429_20260915 -->
- 2026-09-15T14:19:34Z — BANK-429 / outlook / initial_email : SENT_CONFIRMED ; destinataire nathalie.marques@socgen.com ; objet « Candidature spontanée – Risk Data Analyst – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BptFAAAA`.

<!-- OUTLOOK_INITIAL_BANK-430_20260915 -->
- 2026-09-15T14:20:24Z — BANK-430 / outlook / initial_email : SENT_CONFIRMED ; destinataire nazef@societegenerale.fr ; objet « Candidature spontanée – Risk Data Analyst – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BptGAAAA`.

<!-- OUTLOOK_INITIAL_BANK-431_20260915 -->
- 2026-09-15T14:21:13Z — BANK-431 / outlook / initial_email : SENT_CONFIRMED ; destinataire bouchet@societegenerale.fr ; objet « Candidature spontanée – Risk Data Analyst – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BptHAAAA`.

<!-- OUTLOOK_INITIAL_BANK-432_20260915 -->
- 2026-09-15T14:22:00Z — BANK-432 / outlook / initial_email : SENT_CONFIRMED ; destinataire tran@societegenerale.fr ; objet « Candidature spontanée – Risk Data Analyst – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BptIAAAA`.

<!-- OUTLOOK_INITIAL_BANK-433_20260915 -->
- 2026-09-15T14:22:51Z — BANK-433 / outlook / initial_email : SENT_CONFIRMED ; destinataire nicolas.contamine@socgen.com ; objet « Candidature spontanée – Risk Data Analyst – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BptJAAAA`.

<!-- OUTLOOK_INITIAL_BANK-434_20260915 -->
- 2026-09-15T14:23:41Z — BANK-434 / outlook / initial_email : SENT_CONFIRMED ; destinataire faucuit@societegenerale.fr ; objet « Candidature spontanée – Business Analyst Transformation & Opérations – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BptKAAAA`.

<!-- OUTLOOK_INITIAL_BANK-435_20260915 -->
- 2026-09-15T14:24:33Z — BANK-435 / outlook / initial_email : SENT_CONFIRMED ; destinataire pierre.boisseau@socgen.com ; objet « Candidature spontanée – Risk Data Analyst – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BptLAAAA`.

<!-- OUTLOOK_INITIAL_BANK-437_20260915 -->
- 2026-09-15T14:25:23Z — BANK-437 / outlook / initial_email : SENT_CONFIRMED ; destinataire emelyanov@societegenerale.fr ; objet « Candidature spontanée – Business Analyst Transformation & Opérations – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BptMAAAA`.

<!-- OUTLOOK_INITIAL_BANK-438_20260915 -->
- 2026-09-15T14:26:11Z — BANK-438 / outlook / initial_email : SENT_CONFIRMED ; destinataire sylvain.torchin@socgen.com ; objet « Candidature spontanée – Analyste Risques Opérationnels – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Risques_Operationnels.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BptNAAAA`.

<!-- OUTLOOK_INITIAL_BANK-440_20260915 -->
- 2026-09-15T14:27:01Z — BANK-440 / outlook / initial_email : SENT_CONFIRMED ; destinataire valerie.andries@socgen.com ; objet « Candidature spontanée – Risk Data Analyst – Yann-Emmanuel BROU » ; CV `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf` ; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BptOAAAA`.


<!-- GMAIL_CLASSIFIER_20260915_162759 -->
- 2026-09-15T16:27:59+02:00 — Classification Gmail horaire : 6 messages examinés après le curseur `1a0a50e29333afd5`, tous classés hors campagne (CBS Sports, Dr. Martens, Bolt, Lumosity, ASOS et How To Beast) ; aucune action de séquence, aucun libellé de campagne et aucun envoi ; curseur avancé à `1a0a56c69613b5f6`, history_id `9097783`.


### 2026-09-15T16:49:38.532+02:00 — BANK-441 — Outlook initial
- Destinataire vérifié : Valérie VERCOUTRE <valerie.vercoutre@socgen.com>
- Statut : SENT_CONFIRMED
- Objet : Candidature spontanée – Risk Data Analyst – Yann-Emmanuel BROU
- Pièce jointe vérifiée : CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf
- Preuve Outlook Envoyés : AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BptPAAAA
- Clé idempotente : BANK-441|outlook|initial_email|valerie.vercoutre@socgen.com


### 2026-09-15T16:50:24.155+02:00 — BANK-442 — Outlook initial
- Destinataire vérifié : Wannes Hubloux <wannes.hubloux@socgen.com>
- Statut : SENT_CONFIRMED
- Objet : Candidature spontanée – Business Analyst Transformation & Opérations – Yann-Emmanuel BROU
- Pièce jointe vérifiée : CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf
- Preuve Outlook Envoyés : AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BptQAAAA
- Clé idempotente : BANK-442|outlook|initial_email|wannes.hubloux@socgen.com


### 2026-09-15T16:51:08.969+02:00 — BANK-443 — Outlook initial
- Destinataire vérifié : Wiss Audrey <audrey.wiss@socgen.com>
- Statut : SENT_CONFIRMED
- Objet : Candidature spontanée – Risk Data Analyst – Yann-Emmanuel BROU
- Pièce jointe vérifiée : CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf
- Preuve Outlook Envoyés : AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BptRAAAA
- Clé idempotente : BANK-443|outlook|initial_email|audrey.wiss@socgen.com


### 2026-09-15T16:52:29.548+02:00 — Clôture quotidienne
- Politique : version 2.0, SHA 39facc550e4bc2749242d5e12dafb6166eb8947d.
- Emails initiaux : Gmail 50/50, Outlook 50/50, total 100/100, écart 0.
- Réconciliation finale : BANK-441, BANK-442 et BANK-443 confirmés dans Outlook Envoyés avec pièces jointes.
- Retours nouveaux : 0 campagne ; 1 promotion Gmail hors campagne ignorée (1a0a58630fd88d25).
- Files dues : 0 remerciement après refus, 0 demande manuelle, 0 FU1/FU2 email.
- LinkedIn planifié : 7 actions préparées, 0 action externe (1 ouverture, 3 FU1, 3 invitations).
- Compteur Outlook tous types corrigé de 59 à 60 par réconciliation des sous-compteurs.
- Résultat : DAILY_INITIAL_EMAIL_TARGET_COMPLETED_LINKEDIN_BATCH_PREPARED.


### 2026-09-15T16:54:27.054+02:00 — Réconciliation LinkedIn de clôture
- Compte authentifié : Yann-Emmanuel Brou.
- Nouvelles réponses humaines : 0.
- Nouvelles acceptations de campagne : 0.
- Relation récente déjà classée hors campagne : Anass Barrahhou.
- Lot inchangé : 1 ouverture, 3 FU1 et 3 invitations préparées.
- Actions externes LinkedIn : 0 (mode planifié en lecture/préparation).
- Page ouverte pour ce contrôle : fermée après lecture.


## 15 septembre 2026 — Activation du fallback Email 2

- Source : instruction explicite de Yann-Emmanuel BROU.
- Registre : 500 lignes préservées ; 4 colonnes ajoutées après `Email`.
- Candidats calculés : 117, dont 100 à confiance faible et 17 adresses Email 1 avec rebond permanent confirmé ; aucun chevauchement.
- Contrôles : 117 Email 2 uniques, toutes distinctes d’Email 1, aucune ligne sans candidat, aucun doublon généré.
- Preuves : domaines et patterns du même groupe observés dans les envois `SENT_CONFIRMED` sans rebond permanent connu ; exemples de noms composés prioritaires.
- Bascule LinkedIn : 14 séquences déjà engagées conservées ; BANK-319, BANK-326 et BANK-329 retirés du lot d’invitations prêt et placés en `EMAIL2_PENDING_BEFORE_LINKEDIN`.
- Envoi : aucun Email 2 envoyé pendant l’implémentation ; la fenêtre d’emails initiaux était déjà à 100/100. Premier créneau éligible enregistré : 16 septembre 2026 à 08:20 Europe/Paris.
- Automatisations mises à jour : classifications Gmail/Outlook, sessions email 08:30/09:30/10:30/11:30, relances email, contrôle LinkedIn et clôture.

| BANK-ID | Contact | Email 1 invalidé | Email 2 préparé | Effet LinkedIn |
|---|---|---|---|---|
| BANK-002 | Areta ELICE | ea@bnpparibas.com | areta.elice@bnpparibas.com | LinkedIn déjà engagé — continuer |
| BANK-006 | Gabriel Arnoux | ag@bnpparibas.com | gabriel.arnoux@bnpparibas.com | LinkedIn déjà engagé — continuer |
| BANK-023 | Nicole Zannotti Mangamba | nicole@bnpparibas.com | nicole.zannotti-mangamba@bnpparibas.com | LinkedIn déjà engagé — continuer |
| BANK-026 | Anne de Limerville | anne@bnpparibas.com | anne.de-limerville@bnpparibas.com | LinkedIn déjà engagé — continuer |
| BANK-030 | Aurélien CLEMENT | ac@bnpparibas.com | aurelien.clement@bnpparibas.com | LinkedIn déjà engagé — continuer |
| BANK-046 | Jean-Denis Theron | theron@bnpparibas.com | jeandenis.theron@bnpparibas.com | LinkedIn déjà engagé — continuer |
| BANK-047 | Jean-Milan Givadinovitch | jean@bnpparibas.com | jeanmilan.givadinovitch@bnpparibas.com | LinkedIn déjà engagé — continuer |
| BANK-052 | Mouhamadou Gueye | mouhamadou.gueye@bnpparibas.com | mouhamadou_gueye@bnpparibas.com | LinkedIn déjà engagé — continuer |
| BANK-054 | Nicolas Da Silva | nick@bnpparibas.com | nicolas.da-silva@bnpparibas.com | LinkedIn déjà engagé — continuer |
| BANK-066 | Yacine Seini | sy@bnpparibas.com | yacine.seini@bnpparibas.com | LinkedIn déjà engagé — continuer |
| BANK-085 | Luke Hill | hl@bnpparibas.com | luke.hill@bnpparibas.com | LinkedIn déjà engagé — continuer |
| BANK-090 | Olivier MENARD | olivier@bnpparibas.com | olivier.menard@bnpparibas.com | LinkedIn déjà engagé — continuer |
| BANK-144 | Amos .J. I. | amos.j@ens.psl.eu | amos.i@natixis.com | LinkedIn déjà engagé — continuer |
| BANK-319 | François Bourgade | francoisbourgade@credit-agricole.net | francois.bourgade@credit-agricole-sa.fr | LinkedIn non commencé — mise en attente |
| BANK-326 | Jedidia Misanasolo | jedidiamisanasolo@credit-agricole.net | jedidia.misanasolo@credit-agricole-sa.fr | LinkedIn non commencé — mise en attente |
| BANK-329 | Ludovic PRUVOST | ludovicpruvost@credit-agricole.net | ludovic.pruvost@credit-agricole-sa.fr | LinkedIn non commencé — mise en attente |
| BANK-447 | Abou NDIONGUE | abou.ndiongue@socgen.com | ndiongue@societegenerale.fr | LinkedIn déjà engagé — continuer |


<!-- GMAIL_CLASSIFIER_20260915_173521 -->
- 2026-09-15T17:35:21+02:00 — Classification Gmail après l’arrêt quotidien : 4 messages examinés après le curseur `1a0a58630fd88d25`, tous hors campagne (Data Elixir, Domino’s, Wing Girl et Carrefour) ; aucun rebond Email 1/Email 2, aucune action de séquence, aucun envoi ; curseur avancé à `1a0a5b0de65649b7`, history_id `9098268`.


## 15 septembre 2026 — Contrôle des relances à 17 h 44

- Politique canonique v2.0 relue et validée (`39a5904faf8a13aeef17ebcddfc683a616faf5db`).
- Gmail : 2 nouveaux messages après le curseur, tous deux hors campagne ; curseur avancé à `1a0a59a216d83d73`.
- Outlook : aucun nouveau message après le curseur.
- Réponses humaines, refus, redirections, rebonds et absences nouveaux : 0.
- Files dues : 0 remerciement après refus, 0 demande manuelle, 0 FU1/FU2.
- Prochaine relance connue : 16 septembre 2026 à 12 h 31 (Europe/Paris).
- Aucun envoi externe : contrôle effectué après la limite quotidienne de 17 h 30.


## 15 septembre 2026 — Contrôle LinkedIn à 18 h 14

- Politique canonique v2.0 relue et validée (`39a5904faf8a13aeef17ebcddfc683a616faf5db`).
- Session LinkedIn authentifiée au nom de Yann-Emmanuel Brou.
- Messagerie non lue : aucune conversation.
- Relations récentes : Raymond ZINGBE observé le 15 septembre, sans correspondance dans le registre ; classé `OUTSIDE_CAMPAIGN_NO_ACTION`.
- Nouvelles acceptations de campagne / réponses humaines / refus : 0 / 0 / 0.
- Actions prêtes inchangées : 1 ouverture (`BANK-066`) et 3 FU1 (`BANK-112`, `BANK-215`, `BANK-236`).
- Invitations préparables : 0. Trois contacts (`BANK-319`, `BANK-329`, `BANK-326`) restent retenus sous `EMAIL2_PENDING_BEFORE_LINKEDIN`.
- Aucun clic, message ou invitation effectué. Une page ouverte pour le contrôle, puis refermée.


## 15 septembre 2026 — Contrôle des relances à 18 h 26

- Politique canonique vérifiée : version 2.0, SHA `39a5904faf8a13aeef17ebcddfc683a616faf5db`.
- Gmail : 3 nouveaux messages depuis le curseur ; 2 messages hors campagne exclus et 1 réponse humaine de campagne classée.
- BANK-133 — Sébastien Boutin : refus humain explicite (« aucun recrutement actuellement ni en 2027 »), sans redirection ni opposition à tout contact. Toutes les relances email et LinkedIn sont fermées.
- Réponse de courtoisie : modèle exact préparé avec « Sébastien », même boîte et même fil ; action différée au 16 septembre 2026 à 08 h 20, car le contrôle intervient après la coupure quotidienne. Aucun envoi effectué.
- Outlook : 35 éléments depuis le curseur, dont 26 messages envoyés par Yann exclus et 9 notifications Société Générale génériques sans code SMTP ni preuve d’adresse inexistante.
- Les 9 retours (BANK-419, BANK-420, BANK-423, BANK-429, BANK-430, BANK-431, BANK-432, BANK-434 et BANK-437) sont classés `REBOND_INDETERMINE` et placés en revue ; leurs relances email sont suspendues.
- Aucune adresse invalidée, aucun Email 2 créé ou envoyé, et aucun ajout LinkedIn déclenché par ces notifications indéterminées.
- Aucune demande manuelle ni FU1/FU2 n’était due. Prochaine relance connue : 16 septembre 2026 à 12 h 31.
- Cursors Gmail et Outlook avancés ; état, métriques et preuves persistés. Messages externes envoyés : 0.


## 15 septembre 2026 — Classification Outlook à 18 h 38

- Politique canonique vérifiée : version 2.0, SHA `39a5904faf8a13aeef17ebcddfc683a616faf5db`.
- Un nouveau message Outlook depuis le curseur : newsletter edX/Georgia Tech, hors campagne, exclue.
- Aucun nouveau message envoyé à réconcilier, aucune réponse humaine, redirection, absence ou notification de livraison.
- Aucun statut Email 1/Email 2 ni aucune file LinkedIn modifié.
- Aucune demande manuelle détectée et aucun message externe envoyé.
- Curseur Outlook avancé à `2026-09-15T16:36:27Z`.


## 15 septembre 2026 — Classification Outlook à 19 h 08

- Politique canonique vérifiée : version 2.0, SHA `39a5904faf8a13aeef17ebcddfc683a616faf5db`.
- Un nouveau message Outlook depuis le curseur : notification Facebook, hors campagne, exclue.
- Aucun nouveau message envoyé à réconcilier, aucune réponse humaine, redirection, absence ou notification de livraison.
- Aucun statut Email 1/Email 2 ni aucune file LinkedIn modifié.
- Aucune demande manuelle détectée et aucun message externe envoyé.
- Curseur Outlook avancé à `2026-09-15T17:08:05Z`.


<!-- GMAIL_CLASSIFIER_20260915_192320 -->
- 2026-09-15T19:23:20+02:00 — Classification Gmail après l’arrêt quotidien : 5 messages examinés après le curseur `1a0a5d55e08347c0`, tous hors campagne (Hellowork, Bulk, deux alertes Indeed et PSG Academy) ; aucun rebond Email 1/Email 2, aucune action de séquence et aucun envoi ; curseur avancé à `1a0a614ad7d0d412`, history_id `9099103`.


## 15 septembre 2026 — Contrôle LinkedIn à 19 h 21

- Politique canonique vérifiée : version 2.0, SHA `39a5904faf8a13aeef17ebcddfc683a616faf5db`.
- Session LinkedIn authentifiée comme Yann-Emmanuel Brou ; aucune restriction, aucun CAPTCHA et aucune nouvelle réponse humaine.
- Nouvelle acceptation de campagne : BANK-144 — Amos .J. IDO. Profil exact et relation de premier niveau confirmés ; profil Natixis CIB ; composeur vide et aucun message existant.
- Heure d’acceptation inconnue : première observation enregistrée à 19 h 21, délai minimal calculé à 19 h 31. L’ouverture est préparée et différée au 16 septembre 2026 à 08 h 30, après la coupure quotidienne.
- Filipe De Oliveira apparaît aussi dans les relations récentes, mais aucune correspondance n’existe dans le registre : classé hors campagne, aucune action.
- File préparée : 5 actions — 1 ouverture déjà prête (BANK-066), 1 ouverture différée (BANK-144) et 3 FU1 prêtes (BANK-112, BANK-215, BANK-236).
- Trois invitations restent exclues et maintenues sous verrou Email 2 : BANK-319, BANK-329 et BANK-326.
- Aucun message ni invitation envoyé. La seule page ouverte pour le contrôle a été refermée.

## 15 septembre 2026 — Relances email à 19 h 32

- Politique canonique vérifiée : version 2.0, SHA `39a5904faf8a13aeef17ebcddfc683a616faf5db`.
- Gmail et Outlook réconciliés depuis leurs curseurs ; aucun nouveau message entrant et aucun nouvel envoi manuel confirmé.
- BANK-133 — Sébastien Boutin : fermeture multicanale conservée ; réponse de courtoisie unique toujours différée au 16 septembre à 08 h 20, sans nouveau verrou ni envoi.
- Aucune demande manuelle en attente et aucune FU1/FU2 due. Prochaine relance connue : 16 septembre 2026 à 12 h 31.
- File Email 2 lue mais non traitée conformément au périmètre de cette tâche.
- Exécution après la coupure quotidienne : aucun message externe envoyé.

## 15 septembre 2026 — Classification Outlook à 19 h 56

- Politique canonique vérifiée : version 2.0, SHA `39a5904faf8a13aeef17ebcddfc683a616faf5db`.
- Un nouveau message après le curseur : « Ne manquez pas la deuxième journée ! », expéditeur BiG DATA & Ai PARIS.
- Message classé hors campagne ; aucun effet sur les séquences, les files Email 2 ou les métriques de réponse.
- Aucun nouvel élément envoyé par Yann ; aucune demande manuelle créée.
- Aucun refus, redirection, rebond, absence ou message externe envoyé.
- Curseur Outlook avancé à `2026-09-15T17:42:42Z`, message `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BfDpAAAA`.


<!-- GMAIL_CLASSIFIER_20260915_202600 -->
- 2026-09-15T20:26:00+02:00 — Classification Gmail après l’arrêt quotidien : 3 messages examinés après le curseur `1a0a614ad7d0d412`, tous hors campagne (deux promotions Jean & Jody en spam et une newsletter Wing Girl) ; aucun rebond Email 1/Email 2, aucune action de séquence, aucun libellé de campagne et aucun envoi ; curseur avancé à `1a0a6481aac8c252`, history_id `9099213`.

## 15 septembre 2026 — Contrôle LinkedIn à 20 h 43

- Politique canonique vérifiée : version 2.0, SHA `39a5904faf8a13aeef17ebcddfc683a616faf5db`.
- Session LinkedIn authentifiée comme Yann-Emmanuel Brou ; aucune restriction, aucun CAPTCHA et aucune nouvelle réponse humaine.
- Relations récentes inchangées : aucune nouvelle acceptation de campagne depuis BANK-144.
- Messagerie contrôlée en lecture seule : aucun nouveau message entrant ; les conversations visibles restent au dernier message déjà enregistré.
- File préparée inchangée : 5 actions — BANK-066 et BANK-144 en ouverture, BANK-112, BANK-215 et BANK-236 en FU1.
- Trois invitations restent retenues par Email 2 : BANK-319, BANK-329 et BANK-326.
- Aucun message ni invitation envoyé. La seule page ouverte pour ce contrôle a été refermée.

## 15 septembre 2026 — Relances email à 20 h 47

- Politique canonique vérifiée intégralement : version 2.0, SHA `39a5904faf8a13aeef17ebcddfc683a616faf5db`.
- Gmail réconcilié depuis le curseur `1a0a6481aac8c252` : un nouveau message CBS News reçu à 20 h 33, classé hors campagne ; aucun effet sur les séquences. Curseur avancé à `1a0a658891fa41f3`.
- Outlook réconcilié depuis `2026-09-15T17:42:42Z` : aucun nouveau message entrant. Les dossiers Envoyés Gmail et Outlook ne contiennent aucun nouvel envoi après le dernier contrôle.
- BANK-133 — Sébastien Boutin : fermeture multicanale et verrou conservés ; réponse de courtoisie unique toujours différée au 16 septembre à 08 h 20.
- Aucune demande manuelle en attente et aucune FU1/FU2 due. Prochaine relance connue : 16 septembre 2026 à 12 h 31.
- File Email 2 lue mais non traitée conformément au périmètre de cette tâche.
- Exécution après la coupure quotidienne : aucun message externe envoyé.


<!-- GMAIL_CLASSIFIER_20260915_211812 -->
- 2026-09-15T21:18:12+02:00 — Classification Gmail après l’arrêt quotidien : un message auto-adressé par Yann (« Match réal ») examiné après le curseur `1a0a658891fa41f3`, classé `OUTSIDE_CAMPAIGN_NO_ACTION`. Simple partage de lien vers soi-même, sans demande explicite à un tiers : aucune entrée `pending_manual_request_followups`. Aucun rebond Email 1/Email 2, aucune action de séquence, aucun libellé de campagne et aucun envoi externe ; curseur avancé à `1a0a67febb590bd4`, history_id `9099574`.

## 15 septembre 2026 — Contrôle LinkedIn à 21 h 19

- Politique canonique vérifiée intégralement : version 2.0, SHA `39a5904faf8a13aeef17ebcddfc683a616faf5db`.
- Session LinkedIn authentifiée comme Yann-Emmanuel Brou ; aucune restriction et aucun CAPTCHA.
- Relations récentes inchangées : aucune nouvelle acceptation de campagne depuis BANK-144.
- Messagerie et filtre Non lus contrôlés en lecture seule : aucun nouveau message de campagne. Trois conversations non lues visibles sont anciennes et hors campagne ; aucun effet de séquence.
- File préparée inchangée : 5 actions — BANK-066 et BANK-144 en ouverture, BANK-112, BANK-215 et BANK-236 en FU1.
- Trois invitations restent retenues par Email 2 : BANK-319, BANK-329 et BANK-326.
- Aucun message ni invitation envoyé. La seule page ouverte pour ce contrôle a été refermée.


<!-- EMAIL_FOLLOWUPS_20260915_213436 -->
## 15 septembre 2026 — Relances email à 21 h 34

- Politique canonique vérifiée intégralement : version 2.0, SHA `39a5904faf8a13aeef17ebcddfc683a616faf5db`.
- Gmail et Outlook réconciliés depuis leurs curseurs : aucun nouveau message entrant et aucun nouvel envoi manuel confirmé.
- BANK-133 — Sébastien Boutin : fermeture multicanale et verrou conservés ; réponse de courtoisie unique toujours différée au 16 septembre à 08 h 20.
- Aucune demande manuelle en attente et aucune FU1/FU2 due. Prochaine relance connue : 16 septembre 2026 à 12 h 31.
- File Email 2 lue mais non traitée conformément au périmètre de cette tâche.
- Exécution après la coupure quotidienne : aucun message externe envoyé.


<!-- GMAIL_CLASSIFIER_20260915_221745 -->
- 2026-09-15T22:17:45+02:00 — Classification Gmail après l’arrêt quotidien : un message CBS Sports examiné après le curseur `1a0a67febb590bd4`, classé `OUTSIDE_CAMPAIGN_NO_ACTION` ; aucun rebond Email 1/Email 2, aucune réponse humaine, aucune demande manuelle, aucune action de séquence, aucun libellé de campagne et aucun envoi externe ; curseur avancé à `1a0a69ed374f045f`, history_id `9099725`.


<!-- OUTLOOK_CLASSIFIER_20260915_223019 -->
## 15 septembre 2026 — Classification Outlook à 22 h 30

- Politique canonique vérifiée intégralement : version 2.0, SHA `39a5904faf8a13aeef17ebcddfc683a616faf5db`.
- Aucun nouveau message reçu après le curseur `2026-09-15T17:42:42Z`.
- Aucun nouvel élément envoyé par Yann depuis le dernier rapprochement ; aucune demande manuelle créée.
- Aucun refus, redirection, rebond, absence ou retour Email 2 à classifier.
- Aucune catégorie, séquence ou file modifiée ; aucun message externe envoyé.


<!-- LINKEDIN_CONTROL_20260915_223525 -->
## Contrôle LinkedIn — 15 septembre 2026 à 22 h 35

- Politique 2.0 vérifiée intégralement avant contrôle ; mode planifié `READ_CLASSIFY_PREPARE` appliqué.
- Nouvelle acceptation de campagne : **BANK-052 — Mouhamadou Gueye** ; profil canonique BNP Paribas, relation de premier niveau et composeur vide confirmés.
- Heure d’acceptation non attestée : première observation à **22 h 35**, délai minimal atteint à **22 h 45**, puis report au **16 septembre 2026 à 08 h 30** conformément à la coupure quotidienne.
- Aucune nouvelle réponse humaine ni refus ; trois anciens messages non lus hors campagne restent sans effet.
- File préparée : **6 actions** — 1 ouverture prête, 2 ouvertures différées et 3 FU1. Trois invitations restent retenues par la règle Email 2.
- Aucun message, invitation ou clic d’envoi effectué. La page LinkedIn créée pour ce contrôle a été refermée.


<!-- OUTLOOK_CLASSIFIER_20260915_225212 -->
## Classification Outlook — 15 septembre 2026 à 22 h 52

- Politique 2.0 vérifiée intégralement avant contrôle.
- Un nouveau message après le curseur : notification Reddit `noreply@redditmail.com`, classée **hors campagne**.
- Aucun retour humain, refus, redirection, rebond, absence automatique ou retour Email 2.
- Aucun nouvel élément envoyé par Yann ; aucune demande manuelle à créer.
- Aucun message externe envoyé ; curseur avancé au message `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACARMAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BjsWAAAA` reçu à 19:17:07Z.


<!-- EMAIL_FOLLOWUPS_20260915_231030 -->
## 15 septembre 2026 — Relances email à 23 h 10

- Politique canonique vérifiée intégralement : version 2.0, SHA `39a5904faf8a13aeef17ebcddfc683a616faf5db`.
- Gmail réconcilié après le curseur `1a0a69ed374f045f` : quatre nouveaux messages classés hors campagne (SeLoger, Superprof, Facebook et Indeed) ; aucun effet sur les séquences. Curseur avancé à `1a0a6e7f98d18fb2`.
- Outlook réconcilié après `2026-09-15T19:17:07Z` : aucun nouveau message entrant. Aucun nouvel élément envoyé dans Gmail ou Outlook ; aucune demande manuelle créée.
- BANK-133 — Sébastien Boutin : fermeture multicanale et verrou conservés ; réponse de courtoisie unique toujours différée au 16 septembre à 08 h 20.
- Aucune demande manuelle en attente et aucune FU1/FU2 due. Prochaine relance connue : 16 septembre 2026 à 12 h 31.
- File Email 2 lue mais non traitée conformément au périmètre de cette tâche.
- Exécution après la coupure quotidienne : aucun message externe envoyé.


<!-- LINKEDIN_CONTROL_20260915_231639 -->
## Contrôle LinkedIn — 15 septembre 2026 à 23 h 16

- Politique canonique 2.0 vérifiée intégralement ; registre et amendement Email 2 relus avant contrôle.
- Session LinkedIn authentifiée comme Yann-Emmanuel Brou ; aucune restriction, aucun CAPTCHA et aucune nouvelle réponse humaine de campagne.
- Relations récentes inchangées : Mouhamadou Gueye, Amos .J. IDO et Yacine Seini restent les trois acceptations de campagne à traiter ; aucune acceptation supplémentaire.
- Messages non lus visibles : trois conversations humaines anciennes hors campagne, sans effet sur les séquences.
- File préparée inchangée : six actions — ouvertures BANK-066, BANK-144 et BANK-052 ; FU1 BANK-112, BANK-215 et BANK-236.
- Trois invitations restent retenues par Email 2 : BANK-319, BANK-329 et BANK-326.
- Aucun message, invitation ni clic d’envoi effectué. La seule page LinkedIn ouverte pour ce contrôle a été refermée.


<!-- GMAIL_CLASSIFIER_20260916_022110 -->
- 2026-09-16T02:21:10+02:00 — Classification Gmail nocturne : 3 messages examinés après le curseur `1a0a7230732f3574`, tous classés `OUTSIDE_CAMPAIGN_NO_ACTION` (alerte emploi Crédit Agricole, spam usurpant UPS et newsletter Wing Girl). Aucun rebond Email 1/Email 2, aucune réponse humaine, aucune demande manuelle, aucune action de séquence, aucun libellé de campagne et aucun envoi externe ; curseur avancé à `1a0a78d2463936dc`, history_id `9100287`.


<!-- GMAIL_CLASSIFIER_20260916_030415 -->
- 2026-09-16T03:04:15+02:00 — Classification Gmail nocturne : notification « Nouveau profil Marketing » examinée après le curseur `1a0a78d2463936dc`, classée `OUTSIDE_CAMPAIGN_NO_ACTION`. Aucun rebond Email 1/Email 2, aucune réponse humaine, aucune demande manuelle, aucune action de séquence, aucun libellé de campagne et aucun envoi externe ; curseur avancé à `1a0a7aec9a900553`, history_id `9100373`.


<!-- GMAIL_CLASSIFIER_20260916_041718 -->
- 2026-09-16T04:17:18+02:00 — Classification Gmail nocturne : spam/newsletter « A Life of Bliss » examiné après le curseur `1a0a7aec9a900553`, classé `OUTSIDE_CAMPAIGN_NO_ACTION`. Aucun rebond Email 1/Email 2, aucune réponse humaine, aucune demande manuelle, aucune action de séquence, aucun libellé de campagne et aucun envoi externe ; curseur avancé à `1a0a7c683d007e19`, history_id `9100445`.


<!-- LINKEDIN_CONTROL_20260916_041806 -->
- 2026-09-16T04:18:06+02:00 — Contrôle LinkedIn planifié en mode `READ_CLASSIFY_PREPARE` après validation de la politique v2.0 (SHA `39a5904faf8a13aeef17ebcddfc683a616faf5db`). Session authentifiée; messagerie de campagne et relations récentes vérifiées en lecture seule. Aucune nouvelle réponse humaine, acceptation de campagne, restriction ou refus. Six actions restent préparées (ouvertures BANK-066, BANK-144, BANK-052; FU1 BANK-112, BANK-215, BANK-236) et trois invitations restent suspendues pour Email 2 (BANK-319, BANK-329, BANK-326). Aucune action externe; l’unique page ouverte pour ce contrôle a été refermée.


<!-- EMAIL_FOLLOWUP_20260916_045434 -->
- 2026-09-16T04:54:34+02:00 — Contrôle des relances email après validation de la politique v2.0. Gmail, Outlook, dossiers Envoyés et registre réconciliés : aucun nouveau message de campagne après les curseurs, aucune réponse humaine, aucun nouvel envoi manuel et aucune FU1/FU2 échue. La réponse de courtoisie de BANK-133 reste différée jusqu’au créneau autorisé du 16 septembre à 08:20; prochaine relance de candidature connue à 12:31:35. Aucun verrou réservé et aucun message externe envoyé.


<!-- LINKEDIN_CONTROL_20260916_045831 -->
- 2026-09-16T04:58:31+02:00 — Contrôle LinkedIn planifié en mode `READ_CLASSIFY_PREPARE` après validation de la politique v2.0 (SHA `39a5904faf8a13aeef17ebcddfc683a616faf5db`). Session authentifiée; messagerie de campagne et relations récentes vérifiées en lecture seule. Aucune nouvelle réponse humaine, acceptation de campagne, restriction ou refus. Six actions restent préparées (ouvertures BANK-066, BANK-144, BANK-052; FU1 BANK-112, BANK-215, BANK-236) et trois invitations restent suspendues pour Email 2 (BANK-319, BANK-329, BANK-326). Aucune action externe; l’unique page ouverte pour ce contrôle a été refermée.


<!-- GMAIL_CLASSIFIER_20260916_050031 -->
- 2026-09-16T05:00:31+02:00 — Classification Gmail avant fenêtre : faux message promotionnel Decathlon/Quechua examiné après le curseur `1a0a7c683d007e19`, classé `OUTSIDE_CAMPAIGN_NO_ACTION`. Le message était déjà dans Spam. Aucun rebond Email 1/Email 2, aucune réponse humaine, aucune demande manuelle, aucune action de séquence, aucun libellé de campagne et aucun envoi externe ; curseur avancé à `1a0a805ab2d71e9f`, history_id `9100471`.


<!-- EMAIL_FOLLOWUP_20260916_052337 -->
## Contrôle des relances email — 16 septembre 2026 à 05:23:37 Europe/Paris

- Politique canonique vérifiée : version 2.0, SHA `39a5904faf8a13aeef17ebcddfc683a616faf5db`.
- Gmail : aucun message postérieur au curseur `1a0a805ab2d71e9f`; aucun nouvel envoi de campagne ou demande manuelle.
- Outlook : aucun message postérieur au curseur du 16 septembre 2026 à 01:05:53Z; aucun nouvel envoi manuel.
- Réponse de courtoisie BANK-133 : maintenue en attente jusqu'au premier créneau autorisé, le 16 septembre 2026 à 08:20 Europe/Paris.
- Relances de candidature dues : 0. Prochaine échéance connue : 16 septembre 2026 à 12:31:35 Europe/Paris.
- Action externe : aucune. Verrou d'idempotence réservé : aucun.
- Résultat : `NO_NEW_MESSAGES_NO_DUE_ACTIONS_BEFORE_AUTHORIZED_WINDOW`.


<!-- OUTLOOK_CLASSIFIER_20260916_053403 -->
## Classification Outlook — 16 septembre 2026 à 05:34:03 Europe/Paris

- Politique canonique vérifiée : version 2.0, SHA `39a5904faf8a13aeef17ebcddfc683a616faf5db`.
- Curseur contrôlé : `2026-09-16T01:05:53Z` / `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BfDqAAAA`.
- Nouveaux messages après le curseur : 0.
- Éléments envoyés depuis le dernier contrôle : 0 ; aucune demande manuelle à relancer.
- Réponse humaine, redirection, absence, rebond ou échec indéterminé nouveau : 0.
- Catégorie appliquée : aucune. Email 2 créé ou modifié : 0.
- Réponse de remerciement envoyée : 0. Action externe : aucune.
- Résultat : `NO_NEW_MESSAGES_AFTER_CURSOR`.


<!-- GMAIL_CLASSIFIER_20260916_055525 -->
- 2026-09-16T05:55:25+02:00 — Classification Gmail avant fenêtre : newsletter Petit Bateau examinée après le curseur `1a0a805ab2d71e9f`, classée `OUTSIDE_CAMPAIGN_NO_ACTION`. Aucun rebond Email 1/Email 2, aucune réponse humaine, aucune demande manuelle, aucune action de séquence, aucun libellé de campagne et aucun envoi externe ; curseur avancé à `1a0a846738cb687d`, history_id `9100492`.


<!-- LINKEDIN_CONTROL_20260916_061614 -->
## Contrôle LinkedIn — 16 septembre 2026 à 06:16:14 Europe/Paris

- Mode : `READ_CLASSIFY_PREPARE`; aucune action externe effectuée.
- Session authentifiée ; aucun CAPTCHA, restriction ou blocage.
- Nouvelles réponses humaines / refus : 0 / 0.
- Nouvelles acceptations de campagne : 0. La relation la plus récente reste BANK-052 — Mouhamadou Gueye, déjà enregistrée.
- Conversations non lues de campagne : 0 ; trois anciennes conversations non lues hors campagne restent exclues.
- Actions préparées : 6 — ouvertures BANK-066, BANK-144 et BANK-052 ; FU1 BANK-112, BANK-215 et BANK-236.
- Invitations suspendues pour Email 2 : BANK-319, BANK-329 et BANK-326.
- Réponse de courtoisie LinkedIn en attente : 0.
- Une page ouverte pour le contrôle et refermée ; aucune autre page manipulée.

<!-- OUTLOOK_CLASSIFIER_20260916_061946 -->
## Classification Outlook — 16 septembre 2026 à 06:19:46 Europe/Paris

- Politique canonique vérifiée : version 2.0, SHA `39a5904faf8a13aeef17ebcddfc683a616faf5db`.
- Curseur contrôlé : `2026-09-16T01:05:53Z` / `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BfDqAAAA`.
- Nouveaux messages après le curseur : 0.
- Éléments envoyés depuis le dernier contrôle : 0 ; aucune demande manuelle à relancer.
- Réponse humaine, redirection, absence, rebond ou échec indéterminé nouveau : 0.
- Catégorie appliquée : aucune. Email 2 créé ou modifié : 0.
- Réponse de remerciement envoyée : 0. Action externe : aucune.
- Résultat : `NO_NEW_MESSAGES_AFTER_CURSOR`.

<!-- EMAIL_FOLLOWUP_20260916_062706 -->
## Contrôle des relances email — 16 septembre 2026 à 06:27:06 Europe/Paris

- Politique canonique vérifiée : version 2.0, SHA `39a5904faf8a13aeef17ebcddfc683a616faf5db`.
- Gmail : aucun message postérieur au curseur `1a0a846738cb687d`; aucun nouvel envoi de campagne ou demande manuelle.
- Outlook : aucun message postérieur au curseur du 16 septembre 2026 à 01:05:53Z; aucun nouvel envoi manuel.
- Réponse de courtoisie BANK-133 : maintenue en attente jusqu'au premier créneau autorisé, le 16 septembre 2026 à 08:20 Europe/Paris.
- Demandes manuelles dues : 0.
- Relances de candidature dues : 0. Prochaine échéance connue : 16 septembre 2026 à 12:31:35 Europe/Paris.
- Action externe : aucune. Verrou d'idempotence réservé : aucun.
- Résultat : `NO_NEW_MESSAGES_NO_DUE_ACTIONS_BEFORE_AUTHORIZED_WINDOW`.

<!-- LINKEDIN_CONTROL_20260916_071252 -->
## Contrôle LinkedIn — 16 septembre 2026 à 07:12:52 Europe/Paris

- Mode : `READ_CLASSIFY_PREPARE`; aucune action externe effectuée.
- Session authentifiée ; aucun CAPTCHA, restriction ou blocage.
- Nouvelles réponses humaines / refus : 0 / 0.
- Nouvelles acceptations de campagne : 0. Les relations récentes restent BANK-052 — Mouhamadou Gueye et BANK-144 — Amos .J. IDO, déjà enregistrées.
- Conversations non lues de campagne : 0 ; trois anciennes conversations humaines non lues hors campagne restent exclues.
- Actions préparées : 6 — ouvertures BANK-066, BANK-144 et BANK-052 ; FU1 BANK-112, BANK-215 et BANK-236.
- Invitations suspendues pour Email 2 : BANK-319, BANK-329 et BANK-326.
- Réponse de courtoisie LinkedIn en attente : 0.
- Une page ouverte pour le contrôle et refermée ; aucune autre page manipulée.

<!-- OUTLOOK_CLASSIFIER_20260916_071942 -->
## Classification Outlook — 16 septembre 2026 à 07:19:42 Europe/Paris

- Politique canonique vérifiée : version 2.0, SHA `39a5904faf8a13aeef17ebcddfc683a616faf5db`.
- Curseur contrôlé : `2026-09-16T01:05:53Z` / `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BfDqAAAA`.
- Nouveaux messages après le curseur : 0.
- Éléments envoyés depuis le dernier contrôle : 0 ; aucune demande manuelle à relancer.
- Réponse humaine, refus, redirection, absence, rebond ou échec indéterminé nouveau : 0.
- Catégorie appliquée : aucune. Email 2 créé ou modifié : 0.
- Réponse de remerciement envoyée : 0. Action externe : aucune.
- Résultat : `NO_NEW_MESSAGES_AFTER_CURSOR`.

<!-- LINKEDIN_CONTROL_20260916_081032 -->
## Contrôle LinkedIn — 16 septembre 2026 à 08:10:32 Europe/Paris

- Politique canonique 2.0 vérifiée intégralement ; mode planifié `READ_CLASSIFY_PREPARE` appliqué.
- Session LinkedIn authentifiée ; aucune restriction ni CAPTCHA.
- Relations récentes inchangées : aucune nouvelle acceptation de campagne depuis BANK-052 — Mouhamadou Gueye.
- Messagerie et filtre Non lus contrôlés en lecture seule : aucune nouvelle réponse humaine ou refus de campagne ; trois anciennes conversations humaines non lues restent hors campagne.
- File préparée inchangée : six actions — ouvertures BANK-066, BANK-144 et BANK-052 ; FU1 BANK-112, BANK-215 et BANK-236. BANK-144 et BANK-052 restent différés jusqu’à 08:30.
- Trois invitations restent retenues par Email 2 : BANK-319, BANK-329 et BANK-326.
- Aucun message, invitation ou clic d’envoi effectué. La seule page ouverte pour ce contrôle a été refermée.


<!-- GMAIL_CLASSIFIER_20260916_081318 -->
- 2026-09-16T08:13:18+02:00 — Classification Gmail avant fenêtre : 8 messages examinés après le curseur `1a0a846738cb687d`, tous classés `OUTSIDE_CAMPAIGN_NO_ACTION` (L’Usine Digitale, Glassdoor, BNP Paribas/Trading Central, spam UPS, Medium, deux alertes Meetup et Lumosity). Aucun rebond Email 1/Email 2, aucune réponse humaine, aucune demande manuelle, aucune action de séquence, aucun libellé de campagne et aucun envoi externe ; curseur avancé à `1a0a8c0d7ab18f4a`, history_id `9101020`.


<!-- EMAIL_FOLLOWUP_20260916_081408 -->
### 2026-09-16 08:14:08 +02:00 — Réconciliation des relances email

- Politique appliquée : v2.0 (`39a5904faf8a13aeef17ebcddfc683a616faf5db`).
- Gmail : curseur déjà avancé à `1a0a8c0d7ab18f4a` par la classification de 08:13 ; aucun nouveau message de campagne ni envoi manuel dans Envoyés.
- Outlook : 1 nouveau message après curseur, newsletter edX « Build new skills and unlock more career opportunities », classée hors campagne ; curseur avancé à `2026-09-16T06:04:37Z`. Aucun envoi manuel dans Éléments envoyés.
- Réponses humaines, rebonds et absences automatiques : 0.
- `BANK-133` — Sébastien Boutin : réponse de courtoisie maintenue en attente jusqu'au premier créneau autorisé, le 16 septembre 2026 à 08:20 Europe/Paris. Aucun verrou réservé et aucun envoi avant le créneau.
- Relances de demandes manuelles : 0 en attente, 0 due.
- FU1/FU2 de candidature : 0 due ; prochaine échéance connue à 12:31:35 Europe/Paris.
- Email 2 : non traité, hors périmètre de cette tâche.
- Action externe : 0. Compteurs d'emails initiaux inchangés.


<!-- OUTLOOK_CLASSIFIER_20260916_081933 -->
### 2026-09-16 08:19:33 +02:00 — Classification Outlook

- Politique v2.0 vérifiée (`39a5904faf8a13aeef17ebcddfc683a616faf5db`).
- Réception contrôlée depuis `2026-09-16T06:04:37Z` : aucun message après le curseur. Le message edX portant exactement l'horodatage du curseur était déjà classé hors campagne.
- Éléments envoyés contrôlés depuis le curseur : aucun nouveau message rédigé par Yann.
- Réponse humaine, redirection, refus, rebond permanent/temporaire, absence automatique ou échec indéterminé : 0.
- Relance de demande manuelle créée : 0. Fallback Email 2 créé : 0.
- Réponse de courtoisie envoyée : 0. Action externe : 0. Curseur inchangé.


<!-- LINKEDIN_CONTROL_20260916_095256 -->
### 2026-09-16 09:52:56 +02:00 — Contrôle LinkedIn planifié

- Politique v2.0 vérifiée (`39a5904faf8a13aeef17ebcddfc683a616faf5db`) ; mode `READ_CLASSIFY_PREPARE`.
- Session LinkedIn authentifiée ; aucun CAPTCHA, avertissement ou restriction.
- Messagerie : 0 nouvelle conversation de campagne non lue, 0 nouvelle réponse humaine et 0 refus.
- Relations récentes : aucune nouvelle acceptation depuis Mouhamadou Gueye ; Amos .J. IDO et Mouhamadou Gueye restent confirmés comme relations de premier niveau.
- Ouvertures prêtes, fil neuf vide et délai écoulé : `BANK-066`, `BANK-144`, `BANK-052`.
- FU1 prêtes, seul le message initial de Yann étant visible : `BANK-112`, `BANK-215`, `BANK-236`.
- Invitations retenues par Email 2 : `BANK-319`, `BANK-329`, `BANK-326` ; aucune invitation préparée ou envoyée.
- Action externe : 0. La seule page ouverte pour ce contrôle a été refermée ; les pages préexistantes n'ont pas été manipulées.

## 2026-09-16 10:04 Europe/Paris — Préflight interactif LinkedIn avant envoi

- Compte authentifié vérifié : Yann-Emmanuel Brou ; aucune alerte LinkedIn, restriction ni CAPTCHA.
- Relations récentes et messagerie contrôlées : aucune nouvelle acceptation de campagne, réponse humaine ou refus depuis le dernier rapprochement.
- Ouvertures éligibles, identité/URL/relation de premier niveau/fil vide vérifiés : BANK-066 Yacine Seini, BANK-144 Amos .J. IDO, BANK-052 Mouhamadou Gueye.
- FU1 éligibles, identité/URL/fil exact/message initial seul/absence de réponse vérifiés : BANK-112 David DIGRIDI, BANK-215 Dorian Beuscart, BANK-236 Souhaib MARZOUKI.
- Invitations maintenues en attente d’Email 2 : BANK-319, BANK-329 et BANK-326 ; aucune invitation envoyée.
- Aucune saisie ni communication externe effectuée pendant ce préflight. Résultat : `READY_AWAITING_ACTION_TIME_CONFIRMATION`.
- État persistant : commit `518691641f4ec5fa54e95845ed67375e94587f41`.



<!-- EMAIL_FOLLOWUP_20260916_100602 -->
### 2026-09-16 10:08:49 +02:00 — Réconciliation des relances email

- Politique appliquée : v2.0 (`39a5904faf8a13aeef17ebcddfc683a616faf5db`).
- Gmail : 6 nouveaux messages après le curseur, tous classés `OUTSIDE_CAMPAIGN_NO_ACTION`; aucun nouveau retour humain, rebond ou message automatique de campagne. Curseur avancé à `1a0a938ff3e19687`, history_id `9101647`.
- Outlook : 2 nouveaux messages après le curseur, deux alertes emploi BPCE classées hors campagne ; aucun nouveau message dans Éléments envoyés. Curseur avancé à `2026-09-16T06:23:34Z`.
- `BANK-133` — Sébastien Boutin : réservation de 08:33 expirée sans preuve d’envoi. Contrôle direct du fil et d’Envoyés sans doublon, puis verrou `BANK-133|email|refusal_thanks|1a0a442bffcd829a` repris et persisté.
- Réponse de courtoisie envoyée une seule fois dans le fil Gmail existant, modèle validé, prénom vérifié, sans pièce jointe, CC ni CCI.
- Preuve Envoyés et fil : message `1a0a942ea33db767`, thread `1a0a442bffcd829a`, history_id `9101647`, statut `SENT_CONFIRMED`.
- Relances de demandes manuelles : 0 en attente, 0 due.
- FU1/FU2 de candidature : 0 due ; prochaine échéance connue à 12:31:35 Europe/Paris.
- Email 2 : non traité, hors périmètre de cette tâche.
- Compteurs d’emails initiaux inchangés ; la réponse de courtoisie est tracée séparément.
- État persistant : commit `dc21e1cf9d2eddaf257c541b637314888d42ea59`.


## 2026-09-16 10:10 Europe/Paris — Envoi LinkedIn confirmé BANK-066

- Destinataire exact : BANK-066 — Yacine Seini — https://www.linkedin.com/in/yacine-seini-753438a6/
- Étape : message initial LinkedIn.
- Contrôles immédiatement antérieurs : URL et identité exactes, relation de premier niveau, fil vide, aucune réponse humaine, aucune restriction/CAPTCHA.
- Preuve après action : message visible dans le fil exact ; éditeur vidé et bouton Envoyer désactivé. Aucune heure d’envoi lisible dans la preuve DOM, donc aucune heure LinkedIn inventée.
- Résultat : `SENT_CONFIRMED`. Action externe comptée une seule fois. État persistant : d0ba0613b61dbe1868460cf83fb5389e23299d2f.


## 2026-09-16 10:11 Europe/Paris — Envoi LinkedIn confirmé BANK-144

- Destinataire exact : BANK-144 — Amos .J. IDO — https://www.linkedin.com/in/amos-j-i-64821a87/
- Étape : message initial LinkedIn.
- Contrôles immédiatement antérieurs : URL et identité exactes, relation de premier niveau, fil vide, aucune réponse humaine, aucune restriction/CAPTCHA.
- Preuve après action : message visible dans le fil exact ; éditeur vidé et bouton Envoyer désactivé. Aucune heure d’envoi lisible dans la preuve DOM, donc aucune heure LinkedIn inventée.
- Résultat : `SENT_CONFIRMED`. Action externe comptée une seule fois. État persistant : bc7561c1b1f9ae7333fea4694b64b3cbf6af13ec.


## 2026-09-16 10:12 Europe/Paris — Envoi LinkedIn confirmé BANK-052

- Destinataire exact : BANK-052 — Mouhamadou Gueye — https://www.linkedin.com/in/mouhamadou-gueye-77657163/
- Étape : message initial LinkedIn.
- Contrôles immédiatement antérieurs : URL et identité exactes, relation de premier niveau, fil vide, aucune réponse humaine, aucune restriction/CAPTCHA.
- Preuve après action : message visible dans le fil exact ; éditeur vidé et bouton Envoyer désactivé. Aucune heure d’envoi lisible dans la preuve DOM, donc aucune heure LinkedIn inventée.
- Résultat : `SENT_CONFIRMED`. Action externe comptée une seule fois. État persistant : 21410e37c4946fb2020f64a2175b8cd8f6390aa7.


## 2026-09-16 10:13 Europe/Paris — Relance LinkedIn FU1 confirmée BANK-112

- Destinataire exact : BANK-112 — David DIGRIDI — https://www.linkedin.com/in/david-digridi/
- Contrôles immédiatement antérieurs : URL et identité exactes, fil exact, message initial seul, aucune réponse humaine/refus, échéance FU1 déjà atteinte, aucune restriction/CAPTCHA.
- Preuve après action : relance visible après le message initial ; éditeur vidé et bouton Envoyer désactivé. Aucune heure d’envoi lisible dans la preuve DOM, donc aucune heure LinkedIn inventée.
- Résultat : `SENT_CONFIRMED`. Action externe comptée une seule fois. État persistant : b3bb45ee6c55347f30e445ca91ac257f4ff8d9c3.


## 2026-09-16 10:14 Europe/Paris — Relance LinkedIn FU1 confirmée BANK-215

- Destinataire exact : BANK-215 — Dorian Beuscart — https://www.linkedin.com/in/dorian-beuscart-8197a250/
- Contrôles immédiatement antérieurs : URL et identité exactes, fil exact, message initial seul, aucune réponse humaine/refus, échéance FU1 déjà atteinte, aucune restriction/CAPTCHA.
- Preuve après action : relance visible après le message initial ; éditeur vidé et bouton Envoyer désactivé. Aucune heure d’envoi lisible dans la preuve DOM, donc aucune heure LinkedIn inventée.
- Résultat : `SENT_CONFIRMED`. Action externe comptée une seule fois. État persistant : b67b1c4a95ef57f3d5e75fe1a01088fc4aada8c9.


## 2026-09-16 10:14 Europe/Paris — Relance LinkedIn FU1 confirmée BANK-236

- Destinataire exact : BANK-236 — Souhaib MARZOUKI — https://www.linkedin.com/in/souhaib-marzouki-6ba4536a/
- Contrôles immédiatement antérieurs : URL et identité exactes, fil exact, message initial seul, aucune réponse humaine/refus, échéance FU1 déjà atteinte, aucune restriction/CAPTCHA.
- Preuve après action : relance visible après le message initial ; éditeur vidé et bouton Envoyer désactivé. Aucune heure d’envoi lisible dans la preuve DOM, donc aucune heure LinkedIn inventée.
- Résultat : `SENT_CONFIRMED`. Action externe comptée une seule fois. Le lot interactif est terminé à 6/6. État persistant : 40be444881eb95605ef1055066a95a9a943d6f8a.


<!-- EMAIL_FOLLOWUP_20260916_101646 -->
### 2026-09-16 10:16:46 +02:00 — Réconciliation des relances email

- Politique v2.0 vérifiée (`39a5904faf8a13aeef17ebcddfc683a616faf5db`).
- Gmail et Outlook rapprochés depuis leurs curseurs, Réception et Envoyés inclus : aucun nouveau message ni envoi manuel.
- Réponses de courtoisie en attente : 0. Demandes manuelles en attente ou dues : 0.
- FU1/FU2 dues : 0 ; prochaine échéance connue à 12:31:35 Europe/Paris.
- Email 2 non traité dans cette tâche. Aucun message externe envoyé.
- Compteurs d’emails initiaux inchangés.


<!-- EMAIL2_20260916_103207_BANK002 -->
### 2026-09-16 10:32:07 +02:00 — Email 2 confirmé BANK-002

- Destinataire exact : BANK-002 — Areta ELICE — `areta.elice@bnpparibas.com`.
- Déduplication Gmail, Outlook et GitHub : aucun envoi antérieur vers Email 2.
- Contenu et CV repris de l'Email 1 ; nouveau fil Gmail.
- Preuve : message `1a0a9583c0e61bdb`, libellé `SENT`, pièce jointe présente.
- Clé : `BANK-002|gmail|email2_fallback|areta.elice@bnpparibas.com`.
- Résultat : `SENT_CONFIRMED`. État persistant : `8f492a53fb5774c7983773f8d1d89bf1127d1749`.


<!-- EMAIL2_20260916_103355_BANK006 -->
### 2026-09-16 10:33:55 +02:00 — Email 2 confirmé BANK-006

- Déduplication Gmail, Outlook et GitHub effectuée ; aucune réponse humaine ou opposition.
- Destinataire : `gabriel.arnoux@bnpparibas.com` ; contenu et CV de l'Email 1, nouveau fil.
- Preuve Gmail Envoyés : `1a0a959e2d4121d4`, libellé `SENT`, pièce jointe présente.
- Clé : `BANK-006|email|email2_fallback|gabriel.arnoux@bnpparibas.com`. Résultat : `SENT_CONFIRMED`.
- État persistant : `c8c51dd1bc1ff758057c2008f99c3bb2170a452d`.


### 2026-09-16T10:36:56+02:00 — Email 2 confirmé BANK-023

- Première tentative sans preuve dans Envoyés ; réconciliation Gmail vide, puis une seule récupération autorisée.
- Seconde tentative confirmée par lecture directe du message `1a0a95c3778355cd`, libellé `SENT`, destinataire et pièce jointe exacts.
- Clé : `BANK-023|email|email2_fallback|nicole.zannotti-mangamba@bnpparibas.com`. État : `84101b919b11d61148993a7dc0776863cbc13879`.


### 2026-09-16T10:38:21+02:00 — Email 2 confirmé BANK-026

- Déduplication multiboîte et GitHub effectuée ; destinataire exact `anne.de-limerville@bnpparibas.com`.
- Preuve Gmail Envoyés : `1a0a95ded5dba29b`, libellé `SENT`, contenu et CV de l'Email 1.
- Clé : `BANK-026|email|email2_fallback|anne.de-limerville@bnpparibas.com`. État : `c4039687c9d1a00aae92ea02f8f444ff120e2ad1`.


### 2026-09-16T10:40:03+02:00 — Email 2 confirmé BANK-030

- Déduplication multiboîte et GitHub effectuée ; destinataire exact `aurelien.clement@bnpparibas.com`.
- Preuve Gmail Envoyés : `1a0a95f7b174d7f0`, libellé `SENT`, contenu et CV de l'Email 1.
- Clé : `BANK-030|email|email2_fallback|aurelien.clement@bnpparibas.com`. État : `0c704b2e3794c0efc2cc895c0026f5d915f5ff9d`.


### 2026-09-16T10:40:49+02:00 — Email 2 confirmé BANK-046

- Déduplication multiboîte et GitHub effectuée ; destinataire exact `jeandenis.theron@bnpparibas.com`.
- Preuve Gmail Envoyés : `1a0a9602c7befbad`, libellé `SENT`, contenu et CV de l'Email 1.
- Clé : `BANK-046|email|email2_fallback|jeandenis.theron@bnpparibas.com`. État : `394884c52c0da14bdeb90dbdb3d0d9ad4bc6fa7f`.


### 2026-09-16T10:41:34+02:00 — Email 2 confirmé BANK-047

- Déduplication multiboîte et GitHub effectuée ; destinataire exact `jeanmilan.givadinovitch@bnpparibas.com`.
- Preuve Gmail Envoyés : `1a0a960d92a6dd2e`, libellé `SENT`, contenu et CV de l'Email 1.
- Clé : `BANK-047|email|email2_fallback|jeanmilan.givadinovitch@bnpparibas.com`. État : `c4eb4d1d7357fad99906fc52a6553a4f2ff6866d`.


### 2026-09-16T10:42:18+02:00 — Email 2 confirmé BANK-052

- Déduplication multiboîte et GitHub effectuée ; destinataire exact `mouhamadou_gueye@bnpparibas.com`.
- Preuve Gmail Envoyés : `1a0a9618aaa748ad`, libellé `SENT`, contenu et CV de l'Email 1.
- Clé : `BANK-052|gmail|email2_fallback|mouhamadou_gueye@bnpparibas.com`. État : `fca6ba0166a6eaba82bdc5f42390561a7542ffbf`.


### 2026-09-16T10:43:04+02:00 — Email 2 confirmé BANK-054

- Déduplication multiboîte et GitHub effectuée ; destinataire exact `nicolas.da-silva@bnpparibas.com`.
- Preuve Gmail Envoyés : `1a0a9623f3726bd0`, libellé `SENT`, contenu et CV de l'Email 1.
- Clé : `BANK-054|gmail|email2_fallback|nicolas.da-silva@bnpparibas.com`. État : `5d0d96975c3b4735f0061765cc5a234ea875ba7c`.


### 2026-09-16T10:43:51+02:00 — Email 2 confirmé BANK-066

- Déduplication multiboîte et GitHub effectuée ; destinataire exact `yacine.seini@bnpparibas.com`.
- Preuve Gmail Envoyés : `1a0a962f583ad8a4`, libellé `SENT`, contenu et CV de l'Email 1.
- Clé : `BANK-066|gmail|email2_fallback|yacine.seini@bnpparibas.com`. État : `2b48c897660404acbdb1182efc77571cca3c019a`.


### 2026-09-16T10:44:35+02:00 — Email 2 confirmé BANK-085

- Déduplication multiboîte et GitHub effectuée ; destinataire exact `luke.hill@bnpparibas.com`.
- Preuve Gmail Envoyés : `1a0a963a35b32e8b`, libellé `SENT`, contenu et CV de l'Email 1.
- Clé : `BANK-085|gmail|email2_fallback|luke.hill@bnpparibas.com`. État : `8c671c273834692015b848d3dbde24c8d5dcb995`.


### 2026-09-16T10:45:19+02:00 — Email 2 confirmé BANK-090

- Déduplication multiboîte et GitHub effectuée ; destinataire exact `olivier.menard@bnpparibas.com`.
- Preuve Gmail Envoyés : `1a0a9644fd231381`, libellé `SENT`, contenu et CV de l'Email 1.
- Clé : `BANK-090|gmail|email2_fallback|olivier.menard@bnpparibas.com`. État : `d6b97a1584a0b07935959cce6989353750da20a2`.


### 2026-09-16T10:46:05+02:00 — Email 2 confirmé BANK-144

- Déduplication multiboîte et GitHub effectuée ; destinataire exact `amos.i@natixis.com`.
- Preuve Gmail Envoyés : `1a0a96500800f700`, libellé `SENT`, contenu et CV de l'Email 1.
- Clé : `BANK-144|gmail|email2_fallback|amos.i@natixis.com`. État : `2e2c5f743e879266a4526b8f4461bc8d4b356625`.


### 2026-09-16T10:46:09+02:00 — 13 rebonds permanents Email 2

- Politique v2.0 vérifiée : `b55aae9fccfa3b01ca73508fcd688911e7762ad6`.
- Notifications Gmail classées `BOUNCE_DUR_EMAIL2` et libellées `Campagne/Rebond permanent`.
- Preuves :
  - BANK-002 — `areta.elice@bnpparibas.com` — Gmail `1a0a958482cc08e3` — 550 5.1.x.
  - BANK-006 — `gabriel.arnoux@bnpparibas.com` — Gmail `1a0a959f207a3d15` — 550 5.1.x.
  - BANK-023 — `nicole.zannotti-mangamba@bnpparibas.com` — Gmail `1a0a95c448fb47ee` — 550 5.1.x.
  - BANK-026 — `anne.de-limerville@bnpparibas.com` — Gmail `1a0a95dfe36d7a1d` — 550 5.1.x.
  - BANK-030 — `aurelien.clement@bnpparibas.com` — Gmail `1a0a95f88e9599e8` — 550 5.1.x.
  - BANK-046 — `jeandenis.theron@bnpparibas.com` — Gmail `1a0a9603422142d1` — 550 5.1.x.
  - BANK-047 — `jeanmilan.givadinovitch@bnpparibas.com` — Gmail `1a0a960e7b7a3ff4` — 550 5.1.x.
  - BANK-052 — `mouhamadou_gueye@bnpparibas.com` — Gmail `1a0a9619608fa3ab` — 550 5.1.x.
  - BANK-054 — `nicolas.da-silva@bnpparibas.com` — Gmail `1a0a9624cfc9c2a6` — 550 5.1.x.
  - BANK-066 — `yacine.seini@bnpparibas.com` — Gmail `1a0a962ffe9c6958` — 550 5.1.x.
  - BANK-085 — `luke.hill@bnpparibas.com` — Gmail `1a0a963b34c25cfe` — 550 5.1.x.
  - BANK-090 — `olivier.menard@bnpparibas.com` — Gmail `1a0a964598003425` — 550 5.1.x.
  - BANK-144 — `amos.i@natixis.com` — Gmail `1a0a9650a8911792` — 550 5.1.x.
- Effet idempotent : Email 2 invalidé, séquence email close, LinkedIn autorisé ou poursuivi si déjà commencé ; aucune invitation dupliquée.
- Curseur Gmail avancé à `1a0a9650a8911792` / historique `9102870`.
- Aucun email envoyé.


### 2026-09-16T09:18:14Z — Initial Outlook confirmé BANK-064

- Destinataire résolu depuis le registre : Thomas Pavie — `thomas_pavie@bnpparibas.com`.
- Déduplication Gmail, Outlook et GitHub effectuée avant réservation.
- Clé : `BANK-064|outlook|initial_email|thomas_pavie@bnpparibas.com`.
- Preuve Outlook Éléments envoyés : `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BptWAAAA`, objet exact, pièce jointe présente.
- Politique v2.0 : `9647b0d5f407e85864773380d5972d1b54b699a5`.


### 2026-09-16T09:18:40Z — Initial Outlook confirmé BANK-065

- Destinataire résolu depuis le registre : Xavier L. — `xavier.lefort@bnpparibas.com`.
- Déduplication Gmail, Outlook et GitHub effectuée avant réservation.
- Clé : `BANK-065|outlook|initial_email|xavier.lefort@bnpparibas.com`.
- Preuve Outlook Éléments envoyés : `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BptXAAAA`, objet exact, pièce jointe présente.
- Politique v2.0 : `9647b0d5f407e85864773380d5972d1b54b699a5`.


### 2026-09-16T09:19:09Z — Initial Outlook confirmé BANK-072

- Destinataire résolu depuis le registre : Céline Khamly — `celine.khamly@bnpparibas.com`.
- Déduplication Gmail, Outlook et GitHub effectuée avant réservation.
- Clé : `BANK-072|outlook|initial_email|celine.khamly@bnpparibas.com`.
- Preuve Outlook Éléments envoyés : `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BptYAAAA`, objet exact, pièce jointe présente.
- Politique v2.0 : `9647b0d5f407e85864773380d5972d1b54b699a5`.


### 2026-09-16T09:19:39Z — Initial Outlook confirmé BANK-073

- Destinataire résolu depuis le registre : Corentin Herbinet — `corentin.herbinet@bnpparibas.com`.
- Déduplication Gmail, Outlook et GitHub effectuée avant réservation.
- Clé : `BANK-073|outlook|initial_email|corentin.herbinet@bnpparibas.com`.
- Preuve Outlook Éléments envoyés : `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BptZAAAA`, objet exact, pièce jointe présente.
- Politique v2.0 : `9647b0d5f407e85864773380d5972d1b54b699a5`.


### 2026-09-16T09:20:09Z — Initial Outlook confirmé BANK-074

- Envoi d’abord marqué incertain, puis retrouvé sans réexpédition dans Éléments envoyés.
- Destinataire : Fadoua EL HORFI — `fadoua.elhorfi@bnpparibas.com`; preuve `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BptaAAAA`; pièce jointe présente.
- Clé : `BANK-074|outlook|initial_email|fadoua.elhorfi@bnpparibas.com`. Aucun doublon créé.


### 2026-09-16T11:38:14+02:00 — Clôture des envois email et contrôle des réponses

- Règle compteur appliquée : toute adresse Email 1 ou Email 2 déjà invalidée et écartée avant envoi compte zéro ; tout message confirmé dans Envoyés reste compté même en cas de rebond ultérieur.
- Session 10h30 : 25 initiaux confirmés — 8 Email 1 et 17 Email 2 de repli. Les 13 Email 2 Gmail de BANK-002, BANK-006, BANK-023, BANK-026, BANK-030, BANK-046, BANK-047, BANK-052, BANK-054, BANK-066, BANK-085, BANK-090 et BANK-144 ont ensuite produit un rebond permanent ; les 4 Email 2 Outlook de BANK-319, BANK-326, BANK-329 et BANK-447 restent confirmés dans Envoyés sans rebond permanent observé à cette heure.
- Session 11h30 : 25 initiaux confirmés — Gmail 19 (BANK-067, BANK-068, BANK-069, BANK-070, BANK-071, BANK-077, BANK-078, BANK-079, BANK-080, BANK-081, BANK-082, BANK-083, BANK-084, BANK-087, BANK-088, BANK-091, BANK-093, BANK-094, BANK-096) ; Outlook 6 (BANK-064, BANK-065, BANK-072, BANK-073, BANK-074, BANK-076).
- BANK-071, BANK-074 et BANK-076 ont été réconciliés depuis Envoyés après interruption ou résultat incertain ; aucun doublon n'a été créé. Les identifiants de messages, destinataires, pièces jointes et horodatages sont conservés individuellement dans `config/campaign_runtime_state.json`.
- Lot de rattrapage : 15 initiaux confirmés — Email 1 : BANK-097, BANK-098, BANK-099, BANK-138, BANK-139, BANK-140, BANK-141 ; Email 2 utilisé comme adresse principale lorsque Email 1 était vide : BANK-089, BANK-114, BANK-120, BANK-127, BANK-169, BANK-180, BANK-203, BANK-204.
- Contrôle final Gmail et Outlook : aucune nouvelle réponse humaine de campagne exigeant un envoi ; aucune réponse automatique ou rebond nouveau lié à ce dernier lot au moment du contrôle.
- Cumul fenêtre 08h20–08h20 : Gmail 50, Outlook 15, combiné 65. Aucune adresse invalidée écartée avant envoi n'a consommé un compteur.
- LinkedIn : 3 ouvertures et 3 FU1 confirmées aujourd'hui ; réponse humaine neutre de BANK-236 classée, séquences futures arrêtées ; aucune autre action LinkedIn échue au contrôle.

<!-- GMAIL_CLASSIFICATION_20260916_1150 -->
### 2026-09-16T11:50:56+02:00 — Quatre rebonds permanents Gmail classés

- Politique v2.0 vérifiée : `9647b0d5f407e85864773380d5972d1b54b699a5`.
- BANK-077 — `ferry@bnpparibas.com` — Gmail `1a0a989e744726cc` — `550 5.1.10 RecipientNotFound`. Email 1 seulement invalidé ; Email 2 `gobi.jules-ferry@bnpparibas.com` créé, clé `BANK-077|gmail|email2_fallback|gobi.jules-ferry@bnpparibas.com`, statut `EMAIL2_PENDING_BEFORE_LINKEDIN`.
- BANK-089 — `mira.harfouche@bnpparibas.com` — Gmail `1a0a991b19768af6` — `550 5.1.0 Address rejected`. Email 2 invalidé ; LinkedIn autorisé et mis en file sans doublon.
- BANK-114 — `doha.el-abdi@natixis.com` — Gmail `1a0a991ed4c40745` — `550 5.1.0 Address rejected`. Email 2 invalidé ; LinkedIn autorisé et mis en file sans doublon.
- BANK-120 — `genevieve.filho@natixis.com` — Gmail `1a0a9922b83c9ad8` — `550 5.1.0 Address rejected`. Email 2 invalidé ; LinkedIn autorisé et mis en file sans doublon.
- Libellé `Campagne/Rebond permanent` appliqué aux quatre notifications.
- 37 messages Envoyés et 9 messages entrants examinés depuis le curseur ; les 5 autres entrants étaient hors campagne (spam, promotions ou newsletters).
- Curseur Gmail avancé à `1a0a9a191841133c`, historique `9105146`.
- Aucun email envoyé ; compteurs d'initiaux inchangés à Gmail 50, Outlook 15, combiné 65.

<!-- GMAIL_CLASSIFICATION_20260916_1256 -->
### 2026-09-16T12:56:28+02:00 — Douze rebonds permanents Email 2 Gmail

- Politique v2.0 vérifiée : `9647b0d5f407e85864773380d5972d1b54b699a5`.
- Notifications classées `BOUNCE_DUR_EMAIL2` et libellées `Campagne/Rebond permanent` :
  - BANK-077 — `gobi.jules-ferry@bnpparibas.com` — `1a0a9bf1af460501` — 550 5.1.0.
  - BANK-295 — `yassine.e@bpce.fr` — `1a0a9c0e1853e3bc` — 550 5.1.0.
  - BANK-314 — `caroline.l@credit-agricole-sa.fr` — `1a0a9c207404f1bf` — 554 5.7.1.
  - BANK-331 — `pierre.de-witte@credit-agricole-sa.fr` — `1a0a9c396fcc7e0d` — 554 5.7.1.
  - BANK-336 — `virginie.buile@ca-assurances.fr` — `1a0a9c2b2a660b01` — 550 5.1.10.
  - BANK-337 — `alexandre.stoll@credit-agricole-sa.fr` — `1a0a9c952f77c292` — 554 5.7.1.
  - BANK-343 — `cindy.klaiany@ca-cib.com` — `1a0a9c330df022f6` — 550 5.1.0.
  - BANK-352 — `farida.t@ca-cib.com` — `1a0a9c3625114e09` — 550 5.1.0.
  - BANK-356 — `flore.poughon@credit-agricole-sa.fr` — `1a0a9c707c21aa43` — 554 5.7.1.
  - BANK-358 — `gregory.boniface@ca-cib.com` — `1a0a9c467f16c9e8` — 550 5.1.0.
  - BANK-362 — `ibrahima.dieye@ca-cib.com` — `1a0a9c4823c979c3` — 550 5.1.0.
  - BANK-372 — `matteo.laguardia@ca-assurances.fr` — `1a0a9c4be236e9b0` — 550 5.1.10.
- Effet idempotent : Email 2 invalidé, séquence email close, file LinkedIn ouverte sans doublon ; BANK-077 sort de `EMAIL2_PENDING_BEFORE_LINKEDIN`.
- Les envois Gmail de BANK-356, BANK-358, BANK-362 et BANK-372 ont été retrouvés dans Envoyés avec le CV attendu, confirmés et persistés sans renvoi.
- 17 messages Envoyés et 17 entrants examinés ; 5 entrants hors campagne ignorés.
- Curseur Gmail avancé à `1a0a9dfd1b2fa591`, historique `9106576`.
- Aucun email envoyé par cette tâche ; aucune réponse humaine, aucun refus ni redirection.


<!-- OUTLOOK_CLASSIFICATION_20260916_140539 -->
### 2026-09-16T14:05:39+02:00 — Trois échecs de livraison Outlook en revue

- Politique v2.0 vérifiée intégralement avant traitement.
- BANK-447 — Abou NDIONGUE — `ndiongue@societegenerale.fr` — Email 2 — notification Société Générale sans code SMTP : `REBOND_INDETERMINE`.
- BANK-326 — Jedidia Misanasolo — `jedidia.misanasolo@credit-agricole-sa.fr` — Email 2 — `554 5.7.1 Access denied`, rejet de politique/sécurité : `REBOND_INDETERMINE`.
- BANK-302 — Adja SY - LAM — `adja.sy-lam@credit-agricole-sa.fr` — Email 2 utilisé comme adresse principale — `554 5.7.1 Access denied`, rejet de politique/sécurité : `REBOND_INDETERMINE`.
- Les deux copies Outlook déjà envoyées à BANK-302 pendant l'incident de doublon sont conservées comme preuves ; aucune nouvelle transmission n'a été effectuée.
- Effet idempotent : relances email suspendues pour revue ; aucune adresse invalidée, aucun Email 2 supplémentaire créé et aucune transition LinkedIn déclenchée. La séquence LinkedIn déjà engagée de BANK-447 reste indépendante.
- Deux newsletters Dropcontact classées hors campagne.
- Le registre CSV retournant un contenu vide, aucune mutation irréversible du registre n'a été effectuée. Les rapprochements reposent sur l'état GitHub, le manifeste de lot `e81ff2e1ebe9743c18e674c8d58c8c8af255a921` et les preuves Outlook.
- Curseur Outlook avancé au message `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BfDyAAAA` reçu le 16 septembre 2026 à 11:47:37Z.
- Aucun email envoyé par cette tâche.


<!-- GMAIL_WEBHOOK_1A0AA1B4F83E1C0C -->
### 2026-09-16T14:05:30+02:00 — Redirection humaine Gmail BANK-148

- Compte vérifié : `yannebrou@gmail.com` ; politique v2.0 : `9647b0d5f407e85864773380d5972d1b54b699a5`.
- Expéditrice : Carine Clémence — `carine.clemence@natixis.com` ; SPF, DKIM et DMARC validés.
- Preuve : message `1a0aa1b4f83e1c0c`, fil `1a0a9f247f6480dd`, en réponse directe à l’initial confirmé.
- Classification : `REDIRECTION_MANUAL_REQUIRED` — elle n’est pas en charge du recrutement, recommande une candidature en ligne et indique transmettre le CV à la RH.
- Effet : FU1/FU2 email et LinkedIn arrêtées pour BANK-148 ; aucune réponse de remerciement automatique, aucun contact automatique avec la RH.
- Libellé Gmail `Campagne/Redirection` appliqué ; clé d’idempotence `BANK-148|gmail|redirection|1a0aa1b4f83e1c0c`.

<!-- OUTLOOK_CLASSIFICATION_20260916_144619 -->
### 2026-09-16T14:46:19+02:00 — Contrôle Outlook sans message de campagne

- Politique v2.0 vérifiée intégralement avant traitement.
- Deux nouveaux messages classés hors campagne : communication marketing Boomi et notification contractuelle Qonto.
- Aucun message lié à la campagne, aucune réponse humaine, aucun refus, aucune redirection et aucun rebond.
- Aucun email envoyé et aucune mutation du registre nécessaire.
- Curseur Outlook avancé au message `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BfD0AAAA` reçu le 16 septembre 2026 à 12:34:55Z.


<!-- EMAIL_FOLLOWUP_20260916_145009 -->
### 2026-09-16T14:50:09+02:00 — Relances email bloquées par registre vide

- Politique v2.0, état d’exécution et modèle de relance lus intégralement avant contrôle.
- Six FU1 Gmail échues ont été réconciliées chez le fournisseur : BANK-021, BANK-022, BANK-024, BANK-025, BANK-028 et BANK-029.
- Chaque fil contient uniquement l’email initial confirmé dans Envoyés : aucune réponse humaine, aucun rebond et aucune relance déjà envoyée.
- Le registre faisant autorité `data/contacts_bancaires.csv` est vide (SHA `794748f7af06456955cf5b2ffff760cf3097c060`) ; aucune relance n’a donc été envoyée et aucun verrou d’envoi n’a été acquis.
- Les six actions sont persistées avec le statut `BLOCKED_REGISTRY_EMPTY_REVIEW_REQUIRED`.
- Le fil BANK-148 contient une demande manuelle envoyée après une redirection et deux réponses sortantes quasi identiques ; aucune relance automatique n’est programmée, cas placé en revue.


## 2026-09-16 15:01 — Contrôle LinkedIn horaire

- `BANK-215` — Dorian Beuscart : réponse humaine neutre observée à 12:12 dans le fil LinkedIn exact.
- Résumé : actuellement en mission comme indépendant sur un rôle de PO/PM Data & IA ; conserve le contact pour une éventuelle collaboration future comme indépendant.
- Réponse manuelle de Yann déjà visible à 12:14 ; aucune réponse automatique ajoutée.
- Effet : toutes les relances email et LinkedIn sont arrêtées pour BANK-215.
- Nouvelles acceptations de campagne : 0.
- Invitations/messages envoyés par ce contrôle : 0.
- Blocage : `data/contacts_bancaires.csv` est vide sur `main` (0 ligne), donc aucune nouvelle action externe n'est autorisée.
- Trace : `LINKEDIN_CONTROL_20260916_150152`.


## 2026-09-16 15:08 — Événement Gmail hors campagne

- Trace : `GMAIL_WEBHOOK_1a0aa553addb49af`.
- Message : `1a0aa553addb49af` ; fil : `1a0aa553addb49af`.
- Expéditeur : `contact@email.cbssports.com`.
- Objet : « NFL Week 2 picks, fantasy advice | Inside Lane Kiffin's highly anticipated return to Ole Miss ».
- Classification : `HORS_CAMPAGNE`.
- Effet sur les séquences et métriques de campagne : aucun.
- Action externe : aucune.


### REGISTRY_RESTORE_20260916_145009

- Résultat : registre officiel restauré et vérifié.
- Source : `data/Contacts_bancaires_consolides_2026-09-07.xlsx`.
- Sorties cohérentes : CSV + classeur, commit `fedc07dd33db11e6aa3076d6d363ceb0bccc9ccb`.
- Contrôles : 500 contacts, 56 colonnes, 0 ID dupliqué, 118 adresses Email 2 uniques avec métadonnées complètes.
- Blocage `AUTHORITATIVE_REGISTRY_EMPTY` clôturé ; six FU1 remises en file pour recontrôle fournisseur.
- Action externe : aucun email envoyé pendant la restauration.


## 2026-09-16 15:16 — Événement Gmail hors campagne

- Trace : `GMAIL_WEBHOOK_1a0aa5bf28ab8f83`.
- Message : `1a0aa5bf28ab8f83` ; fil : `1a0aa5bf28ab8f83`.
- Expéditeur : `Coursera@m.learn.coursera.org`.
- Objet : « [Event Invitation] This week’s business webinar digest ».
- Classification : `HORS_CAMPAGNE`.
- Effet sur les séquences et métriques de campagne : aucun.
- Action externe : aucune.


## 2026-09-16 16:01 — Événement Gmail hors campagne et blocage registre

- Trace : `GMAIL_WEBHOOK_1a0aa84f96073da2`.
- Message : `1a0aa84f96073da2` ; fil : `1a09b11cea44d332`.
- Expéditeur : `haroon@getprospect.com` ; objet : « Re: Your recent registration with GetProspect ».
- Classification : `HORS_CAMPAGNE` ; aucun effet sur une séquence et aucune action externe.
- Blocage détecté : `data/contacts_bancaires.csv` contient 0 ligne sur `main`, SHA `794748f7af06456955cf5b2ffff760cf3097c060`, malgré la restauration annoncée.
- Conséquence : toute écriture externe de campagne reste bloquée jusqu’à restauration stable du registre de 500 contacts.
- Webhook Gmail conservé actif.


## 2026-09-16 16:05 — Contrôle LinkedIn sans changement

- Trace : `LINKEDIN_CONTROL_20260916_160500`.
- Session LinkedIn authentifiée contrôlée en lecture seule.
- Réponses humaines : aucune nouvelle réponse de campagne ; seul un message sponsorisé est non lu.
- Acceptations : aucune nouvelle relation de campagne le 16 septembre ; les ajouts les plus récents restent ceux du 15 septembre déjà rapprochés.
- Relances FU1/FU2 dues : aucune nouvelle action due et validable.
- Invitations : aucune préparée ni envoyée.
- Blocage conservé : `data/contacts_bancaires.csv` est vide sur `main` (0 ligne, SHA `794748f7af06456955cf5b2ffff760cf3097c060`) ; aucune action externe n’a été tentée.


### EMAIL_FOLLOWUP_20260916_155853

- Réconciliation Gmail/Outlook terminée : aucune nouvelle réponse humaine ni rebond affectant les six contacts.
- FU1 Gmail envoyées et confirmées dans les fils existants : BANK-021, BANK-022, BANK-024, BANK-025, BANK-028 et BANK-029.
- Aucun objet nouveau, aucune pièce jointe, aucun CC/CCI.
- Intervalle minimal de 30 secondes respecté après confirmation dans Envoyés et persistance GitHub.
- Six FU2 programmées le 18 septembre 2026 entre 16:01 et 16:06, annulables dès toute réponse humaine.
- Compteur d’emails initiaux inchangé ; six relances tracées séparément.


## 2026-09-16 16:12 — Redirection humaine Gmail BANK-304

- Trace : `GMAIL_WEBHOOK_1a0aa8ef9dd7aa08`.
- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0aa8ef9dd7aa08:message_added`.
- Contact : `BANK-304` — Ana Catana — `ana.catana@ca-cib.com`.
- Message : `1a0aa8ef9dd7aa08` ; fil : `1a0a9c1383b6bd4a`.
- Classification : `REDIRECTION_MANUAL_REQUIRED` / `HUMAN_REPLY_REDIRECTION`.
- Preuve : réponse authentifiée SPF/DKIM/DMARC ; Ana indique ne pas pouvoir aider car les recrutements ne se font pas à son niveau et recommande de consulter les offres en ligne.
- Effet : toutes les relances email et LinkedIn de BANK-304 sont arrêtées.
- Action Gmail confirmée : libellé `Campagne/Redirection` appliqué.
- Réponse automatique : aucune, conformément à la politique des redirections.
- Action manuelle : Yann peut décider de candidater aux offres pertinentes publiées en ligne.
- Registre CSV : toujours vide sur `main` ; aucune mutation du registre n’a été possible.


## 2026-09-16 16:30 — Redirection humaine Gmail BANK-156

- Trace : `GMAIL_WEBHOOK_1a0aa9e188f28625`.
- Contact : `BANK-156` — Hélène Gonzalez — `helene.gonzalez@natixis.com`.
- Message : `1a0aa9e188f28625` ; fil : `1a0a9f3488dbe7f4`.
- BANK-ID rapproché avec le manifeste fournisseur du commit `e81ff2e1ebe9743c18e674c8d58c8c8af255a921`.
- Classification : `REDIRECTION_MANUAL_REQUIRED` / `HUMAN_REPLY_REDIRECTION`.
- Preuve : SPF, DKIM et DMARC valides ; aucun poste correspondant connu dans son périmètre et orientation vers les espaces de recrutement officiels Natixis/BPCE.
- Effet : toutes les relances email et LinkedIn de BANK-156 sont arrêtées.
- Action Gmail confirmée : libellé `Campagne/Redirection` appliqué.
- Réponse automatique : aucune.
- Brouillon manuel : un brouillon incomplet existait déjà ; il a été laissé intact et non envoyé.
- Registre CSV : toujours vide sur `main` ; aucune mutation du registre n’a été possible.

## 2026-09-16 16:32 — Événement Gmail hors campagne

- Trace : `GMAIL_WEBHOOK_1a0aaa23d84fdd99`.
- Message : `1a0aaa23d84fdd99` ; fil : `1a0aaa23d84fdd99`.
- Expéditeur : `info@email.meetup.com`.
- Objet : « 📅 Programmé à l'instant: 🌳🧺 Picnic Social (20-35 ans) 🌞 ».
- Classification : `HORS_CAMPAGNE`.
- Effet sur les séquences, files et métriques : aucun.
- Action externe : aucune.

## 2026-09-16 16:34 — Événement Gmail hors campagne

- Trace : `GMAIL_WEBHOOK_1a0aaa26cebd909f`.
- Message : `1a0aaa26cebd909f` ; fil : `1a0aaa26cebd909f`.
- Expéditeur : `info@email.meetup.com`.
- Objet : « 📅 Programmé à l'instant:  🎲 Apéro Jeux à Communale Saint-Ouen 🍹 ».
- Classification : `HORS_CAMPAGNE`.
- Effet sur les séquences, files et métriques : aucun.
- Action externe : aucune.

## 2026-09-16 16:34 — Événement Gmail hors campagne

- Trace : `GMAIL_WEBHOOK_1a0aaa281b728a7e`.
- Message : `1a0aaa281b728a7e` ; fil : `1a0aaa281b728a7e`.
- Expéditeur : `info@email.meetup.com`.
- Objet : « 📅 Programmé à l'instant:  🍰 Baking Social (20-35 ans) 😋 ».
- Classification : `HORS_CAMPAGNE`.
- Effet sur les séquences, files et métriques : aucun.
- Action externe : aucune.

## 2026-09-16 16:34 — Événement Gmail hors campagne

- Trace : `GMAIL_WEBHOOK_1a0aaa3f38581c71`.
- Message : `1a0aaa3f38581c71` ; fil : `1a0aaa3f38581c71`.
- Expéditeur : `events@info.n8n.io`.
- Objet : « A few more reasons to come to In The Loop ».
- Classification : `HORS_CAMPAGNE`.
- Effet sur les séquences, files et métriques : aucun.
- Action externe : aucune.



<!-- DAILY_CLOSURE_20260916_164355 -->
## 2026-09-16 16:43 Europe/Paris — Clôture quotidienne réconciliée

- Politique v2.0 lue intégralement avant contrôle.
- Preuves fournisseurs : Gmail Envoyés = 110 messages du jour ; Outlook Éléments envoyés = 185 messages du jour.
- Actions initiales uniques : Gmail 99, Outlook 100, combiné 199. Répartition : 130 Email 1, 18 Email 2 après rebond permanent d’Email 1, 51 Email 2 utilisés faute d’Email 1.
- Incident Outlook : 85 destinataires du manifeste backend ont chacun deux messages distincts dans Envoyés. 100 actions uniques Outlook correspondent donc à 185 copies fournisseur. Aucune nouvelle tentative n’a été effectuée.
- Sortants non initiaux Gmail : 6 FU1, 1 remerciement après refus et 4 réponses manuelles/personnelles. Ces messages sont exclus du quota des initiaux.
- Retours du jour : 3 réponses humaines email, toutes des redirections (BANK-148, BANK-304, BANK-156) ; 0 refus humain nouveau ; 0 absence automatique ; 29 rebonds permanents Gmail (1 Email 1, 28 Email 2) ; 3 échecs Outlook indéterminés (BANK-447, BANK-326, BANK-302), sans invalidation.
- LinkedIn : 0 invitation, 0 acceptation nouvelle, 3 ouvertures et 3 FU1 confirmées ; 2 réponses humaines (BANK-236, BANK-215) avec fermeture multicanale.
- Population : 421 personnes uniques approchées, 79 restant à joindre sur 500.
- Idempotence : 0 verrou RESERVED orphelin ; 0 doublon de clé GitHub. L’incident de copies Outlook est conservé séparément comme divergence fournisseur.
- Contrôle final : aucun nouveau message de campagne Gmail après 16:34 ; aucun nouvel Outlook après le curseur 12:34:55Z.
- Blocage de source : le connecteur GitHub retourne 0 caractère pour le CSV au blob `794748f7af06456955cf5b2ffff760cf3097c060`, malgré la restauration vérifiée antérieure de 500 contacts. La clôture est restée sans action externe.

## 2026-09-16 17:01 — Événement Gmail hors campagne

- Trace : `GMAIL_WEBHOOK_1a0aabbeb4d237c6`.
- Message : `1a0aabbeb4d237c6` ; fil : `1a0aabbeb4d237c6`.
- Expéditeur : `alec@entrepreneurs.com`.
- Objet : « Plus que quelques heures pour candidater à la Méthode Scaling ».
- Classification : `HORS_CAMPAGNE`.
- Effet sur les séquences, files et métriques : aucun.
- Action externe : aucune.

## 2026-09-16 17:08 — Événement Gmail hors campagne

- Trace : `GMAIL_WEBHOOK_1a0aac2b86517bda`.
- Message : `1a0aac2b86517bda` ; fil : `1a0aac2b86517bda`.
- Expéditeur : `contact@communication.libraires-ensemble.com`.
- Objet : « La Grande Librairie du 16 septembre ».
- Classification : `HORS_CAMPAGNE`.
- Effet sur les séquences, files et métriques : aucun.
- Action externe : aucune.

## 2026-09-16 17:10 — Événement Gmail hors campagne

- Trace : `GMAIL_WEBHOOK_1a0aac2c271d75a6`.
- Message : `1a0aac2c271d75a6` ; fil : `1a0aac2c271d75a6`.
- Expéditeur : `news@team.semrush.com`.
- Objet : « How Zero Networks outranked cybersecurity giants ».
- Classification : `HORS_CAMPAGNE`.
- Événement reçu hors ordre par rapport au curseur précédent ; dédupliqué par message, fil et clé d’idempotence.
- Effet sur les séquences, files et métriques : aucun.
- Action externe : aucune.

## 2026-09-16 17:10 — Événement Gmail hors campagne

- Trace : `GMAIL_WEBHOOK_1a0aac330f93a4aa`.
- Message : `1a0aac330f93a4aa` ; fil : `1a0aac330f93a4aa`.
- Expéditeur : `winggirl@winggirlmethod.com`.
- Objet : « She’s checking if you texted… ».
- Classification : `HORS_CAMPAGNE`.
- Effet sur les séquences, files et métriques : aucun.
- Action externe : aucune.

## 2026-09-16 17:16 — Événement Gmail hors campagne

- Trace : `GMAIL_WEBHOOK_1a0aac999f614eb0`.
- Message : `1a0aac999f614eb0` ; fil : `1a0aac999f614eb0`.
- Expéditeur : `support@ugenticai.com`.
- Objet : « Couldn’t be here live? We have something for you... ».
- Classification : `HORS_CAMPAGNE`.
- Effet sur les séquences, files et métriques : aucun.
- Action externe : aucune.

## 2026-09-16 17:27 — Événement Gmail hors campagne

- Trace : `GMAIL_WEBHOOK_1a0aad3faa728c7d`.
- Message : `1a0aad3faa728c7d` ; fil : `1a0aad3faa728c7d`.
- Expéditeur : `hello@e.instantly.ai`.
- Objet : « 2,000+ people are already in. 👀 ».
- Classification : `HORS_CAMPAGNE`.
- Effet sur les séquences, files et métriques : aucun.
- Action externe : aucune.

## 2026-09-16 17:33 — Réponse humaine Gmail

- Trace : `GMAIL_WEBHOOK_1a0aad978a69e4bc`.
- Contact : BANK-304 — Ana Catana — `ana.catana@ca-cib.com`.
- Message : `1a0aad978a69e4bc` ; fil : `1a0a9c1383b6bd4a`.
- Classification : `REPONSE_HUMAINE_POSITIVE` / `HUMAN_REPLY_REDIRECTION_CONFIRMED`.
- Preuve : Ana confirme avoir transmis la candidature à son responsable, qui recontactera Yann si le profil l’intéresse.
- Effet : les arrêts multicanaux existants sont maintenus ; aucune nouvelle relance automatique n’est créée.
- Action Gmail confirmée : libellé `Campagne/Redirection` appliqué.
- Réponse automatique : aucune.
- Action manuelle supplémentaire : aucune à ce stade ; attendre un éventuel retour du responsable.

## 2026-09-16 17:50 — Événement Gmail hors campagne

- Trace : `GMAIL_WEBHOOK_1a0aae98a852f827`.
- Message : `1a0aae98a852f827` ; fil : `1a0aae98a852f827`.
- Expéditeur : `momentum@libertywebi.com`.
- Objet : « on arrive chez toi dans 2h ».
- Classification : `HORS_CAMPAGNE`.
- Effet sur les séquences, files et métriques : aucun.
- Action externe : aucune.


### 2026-09-16 17:52:49 Europe/Paris — Gmail `1a0aaeada63562d4`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0aaeada63562d4:message_added`.
- Fil : `1a0aaeada63562d4` ; historique source : `9111136` ; observé à `2026-09-16T15:52:02.954679Z`.
- Expéditeur : `usine-nouvelle@b2b.infopro-digital.com` ; objet : « Un projet de gigafactory de batteries à l'arrêt ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0aaeada63562d4|1a0aaeada63562d4`.
- Preuve : message Gmail réel lu intégralement ; contenu de newsletter « Le Débrief » sans identité, fil ou retour lié à la campagne.
- Action : aucune action Gmail sortante, aucun lien ouvert, aucun effet multicanal. État persistant mis à jour par le commit `86c16b4fa39359d63151b947844ac1fa97547a78`.


### 2026-09-16 17:57:00 Europe/Paris — Gmail `1a0aaef429610c9c`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0aaef429610c9c:message_added`.
- Fil : `1a0aaef429610c9c` ; historique source : `9111204` ; observé à `2026-09-16T15:56:49.827727Z`.
- Expéditeur : `no-reply@m.send.coursera.org` ; objet : « Level Up Every Layer of Your Tech Stack This September ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0aaef429610c9c|1a0aaef429610c9c`.
- Preuve : message Gmail réel lu intégralement ; contenu marketing Edureka/Coursera sans identité, fil ou retour lié à la campagne.
- Action : aucune action Gmail sortante, aucun lien ouvert, aucun effet multicanal. État persistant mis à jour par le commit `c6e69c551d4c2dc37d98fc10e23f0f092c514ef9`.

## 2026-09-16 18:07 — Redirection humaine Outlook

- Trace : `OUTLOOK_CLASSIFIER_20260916_180742`.
- Contact : **BANK-249 — Ariane Attali** — `ariane.attali@bpce.fr`.
- Message : `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BfD1AAAA`, reçu le 16 septembre 2026 à 17:20:51 Europe/Paris.
- Classification : `REDIRECTION_MANUAL_REQUIRED`.
- Preuve : Ariane indique ne pas travailler dans les paiements et recommande le site du Groupe BPCE filtré sur **BPCE Payment Services**, avec les mots-clés « paiement » et « data ».
- Effet : toutes les relances email et LinkedIn de BANK-249 sont fermées ; la recommandation est conservée pour traitement manuel.
- Réponse automatique : aucune. Aucun lien ouvert et aucun message envoyé.
- Clé de déduplication : `BANK-249|outlook|redirection_manual_required|AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BfD1AAAA|ariane.attali@bpce.fr`.



### 2026-09-16 18:11:52 Europe/Paris — Gmail `1a0aafce9f0a56c4`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0aafce9f0a56c4:message_added`.
- Fil : `1a0aafce9f0a56c4` ; historique source : `9111448` ; observé à `2026-09-16T16:11:43.865706Z`.
- Expéditeur : `newsletter@mail1.les-investisseurs.com` ; objet : « Rejoignez le top 0,1 % des traders crypto ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0aafce9f0a56c4|1a0aafce9f0a56c4`.
- Preuve : message Gmail réel lu intégralement ; contenu promotionnel crypto sans identité, fil ou retour lié à la campagne.
- Action : aucune action Gmail sortante, aucun lien ouvert, aucun effet multicanal. État persistant mis à jour par le commit `b0276894d0287232007d318ba8b8d131edbee3a3`.


### 2026-09-16 18:16:08 Europe/Paris — Gmail `1a0ab00c42e911ac`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ab00c42e911ac:message_added`.
- Fil : `1a0ab00c42e911ac` ; historique source : `9111563` ; observé à `2026-09-16T16:15:57.058071Z`.
- Expéditeur : `france@rides-marketing.bolt.eu` ; objet : « Your rating can make a difference ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0ab00c42e911ac|1a0ab00c42e911ac`.
- Preuve : message Gmail réel lu intégralement ; sollicitation marketing Bolt sans identité, fil ou retour lié à la campagne.
- Action : aucune action Gmail sortante, aucun lien ouvert, aucun effet multicanal. État persistant mis à jour par le commit `d8bd019f255388a5cb7e29176744d690011b904c`.

### 2026-09-16 19:04:23 Europe/Paris — Gmail `1a0ab294ac32e43d`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ab294ac32e43d:message_added`.
- Fil : `1a0ab294ac32e43d` ; historique source : `9111703` ; observé à `2026-09-16T17:00:13.270437Z`.
- Expéditeur : `match@cofondateurauchomage.fr` ; objet : « 2 nouvelles visites de ton profil 👀 ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0ab294ac32e43d|1a0ab294ac32e43d`.
- Preuve : message Gmail réel lu intégralement ; notification de visites de profil sans identité, fil ou retour lié à la campagne bancaire.
- Action : aucune action Gmail sortante, aucun lien ouvert, aucun effet multicanal. État persistant mis à jour par le commit `c734ffa7f800c239829e497e39de8cc9b2fa98fa`.

### 2026-09-16 19:13:22 Europe/Paris — Gmail `1a0ab352b3af820f`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ab352b3af820f:message_added`.
- Fil : `1a0ab352b3af820f` ; historique source : `9111774` ; observé à `2026-09-16T17:13:10.411388Z`.
- Expéditeur : `info@infos.bouyguestelecom.fr` ; objet : « Précommandez dès maintenant l’iPhone 18 Pro pour un proche, Yann-Emmanuel ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0ab352b3af820f|1a0ab352b3af820f`.
- Preuve : message Gmail réel lu intégralement ; offre commerciale Bouygues Telecom sans identité, fil ou retour lié à la campagne bancaire.
- Action : aucune action Gmail sortante, aucun lien ouvert, aucun effet multicanal. État persistant mis à jour par le commit `31fc8634f599d24e2286fa82dea75c617d96ad4b`.

### 2026-09-16 19:21:48 Europe/Paris — Gmail `1a0ab3cdf8271e40`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ab3cdf8271e40:message_added`.
- Fil : `1a0ab3cdf8271e40` ; historique source : `9111844` ; observé à `2026-09-16T17:21:35.392393Z`.
- Expéditeur : `bulk_fr@news.bulk.com` ; objet : « Durée limitée : Économisez 20 € sur votre prochaine commande ! ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0ab3cdf8271e40|1a0ab3cdf8271e40`.
- Preuve : message Gmail réel lu intégralement ; offre promotionnelle Bulk sur des compléments alimentaires sans identité, fil ou retour lié à la campagne bancaire.
- Action : aucune action Gmail sortante, aucun lien ouvert, aucun effet multicanal. État persistant mis à jour par le commit `62dbfa6a998cedf6f143a4c6e7bda0a62f7ffc55`.

### 2026-09-16 19:26:11 Europe/Paris — Gmail `1a0ab40e43ace843`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ab40e43ace843:message_added`.
- Fil : `1a0ab40e43ace843` ; historique source : `9111908` ; observé à `2026-09-16T17:25:59.514536Z`.
- Expéditeur : `No_reply@gls-france.com` ; objet : « Donnez votre avis sur votre livraison ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0ab40e43ace843|1a0ab40e43ace843`.
- Preuve : message Gmail réel lu intégralement ; enquête GLS relative à une livraison personnelle sans identité, fil ou retour lié à la campagne bancaire.
- Action : aucune action Gmail sortante, aucun lien ouvert, aucun effet multicanal. État persistant mis à jour par le commit `a6321bed93eca3cbb7b86704e7395cad1d4b569b`.

### 2026-09-16 19:28:18 Europe/Paris — Gmail `1a0ab40fbda19f5e`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ab40fbda19f5e:message_added`.
- Fil : `1a0ab40fbda19f5e` ; historique source : `9111974` ; observé à `2026-09-16T17:25:59.514536Z`.
- Expéditeur : `No_reply@gls-france.com` ; objet : « Votre colis est livré ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0ab40fbda19f5e|1a0ab40fbda19f5e`.
- Preuve : message Gmail réel lu intégralement ; confirmation GLS d’une livraison personnelle sans identité, fil ou retour lié à la campagne bancaire.
- Action : aucune action Gmail sortante, aucun lien ouvert, aucun effet multicanal. État persistant mis à jour par le commit `2a1d4bdb2c13c94482135c04f33f7d0d13d0e59b`.

### 2026-09-16 19:42:40 Europe/Paris — Gmail `1a0ab4ffa319aeef`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ab4ffa319aeef:message_added`.
- Fil : `1a0ab4ffa319aeef` ; historique source : `9112037` ; observé à `2026-09-16T17:42:28.710042Z`.
- Expéditeur : `info@news.leboncoin.fr` ; objet : « Cabourg, Canet-en-Roussillon ou Nice pour vos prochaines vacances ? ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0ab4ffa319aeef|1a0ab4ffa319aeef`.
- Preuve : message Gmail réel lu intégralement ; newsletter Leboncoin sur des locations de vacances sans identité, fil ou retour lié à la campagne bancaire.
- Action : aucune action Gmail sortante, aucun lien ouvert, aucun effet multicanal. État persistant mis à jour par le commit `9f30c1ad5ceac6398144067b214680a212a304a8`.


<!-- LINKEDIN_CONTROL_20260916_194600 -->
### 2026-09-16 19:46:00 Europe/Paris — Contrôle LinkedIn

- Trace : `LINKEDIN_CONTROL_20260916_194600`.
- Politique lue intégralement : version `2.0`, SHA `9647b0d5f407e85864773380d5972d1b54b699a5`.
- Session LinkedIn authentifiée : oui ; aucun CAPTCHA ni avertissement de plateforme.
- Messagerie : aucun nouveau message humain de campagne ; seul un message sponsorisé reste non lu.
- Relations triées par ajouts récents : aucune nouvelle relation du 16 septembre 2026 ; les dernières relations restent celles du 15 septembre, déjà rapprochées.
- Résultat : `NO_CHANGE` ; nouvelles réponses `0`, nouvelles acceptations `0`, actions externes `0`.
- Fenêtre d’action : contrôle après 17 h 30 ; aucune relance, aucun message initial et aucune invitation autorisés.
- Blocage conservé : `AUTHORITATIVE_REGISTRY_CSV_EMPTY` ; le connecteur GitHub retourne le fichier `data/contacts_bancaires.csv` vide malgré le SHA `794748f7af06456955cf5b2ffff760cf3097c060`.
- État persistant : commit `bc2670df1973b3001027a00e0ce6f5829f788b57`.


<!-- GMAIL_WEBHOOK_1A0AB57E1A606042 -->
### 2026-09-16 19:51:23 Europe/Paris — Gmail `1a0ab57e1a606042`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ab57e1a606042:message_added`.
- Fil : `1a0ab57e1a606042` ; historique source : `9112108` ; observé à `2026-09-16T17:51:05.191898Z`.
- Expéditeur : `momentum@libertywebi.com` ; objet : « (LIVE) on démarre le jour 4 ! ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0ab57e1a606042|1a0ab57e1a606042`.
- Preuve : message Gmail réel et fil unique lus intégralement ; invitation marketing Momentum à rejoindre un live, sans identité, fil ou retour lié à la campagne bancaire.
- Action : aucune action Gmail sortante, aucun lien ouvert, aucun effet multicanal. État persistant mis à jour par le commit `215c63f651756591ee5352aeaea785866a0d6c58`.


<!-- GMAIL_WEBHOOK_1A0AB616F5164F17 -->
### 2026-09-16 20:01:48 Europe/Paris — Gmail `1a0ab616f5164f17`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ab616f5164f17:message_added`.
- Fil : `1a0ab616f5164f17` ; historique source : `9112131` ; observé à `2026-09-16T18:01:32.424653Z`.
- Expéditeur : `no-reply@canva.com` ; objet : « Action requise : votre paiement pour Équipe de Yann e Brou n’a pas pu être traité ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0ab616f5164f17|1a0ab616f5164f17`.
- Preuve : message Gmail réel et fil unique lus ; notification de facturation Canva sans identité, fil ni retour lié à la campagne bancaire.
- Action : aucune action Gmail sortante, aucun lien ouvert, aucun effet multicanal. État persistant mis à jour par le commit `f5ec45194c40268c1ecfab0367d0c4aeaa82b701`.


<!-- GMAIL_WEBHOOK_1A0AB665C97DA214 -->
### 2026-09-16 20:07:06 Europe/Paris — Gmail `1a0ab665c97da214`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ab665c97da214:message_added`.
- Fil : `1a0ab665c97da214` ; historique source : `9112192` ; observé à `2026-09-16T18:06:54.339773Z`.
- Expéditeur : `bulk_fr@news.bulk.com` ; objet : « Nous venons de lancer Pure Whey Protein + Collagen ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0ab665c97da214|1a0ab665c97da214`.
- Preuve : message Gmail réel et fil unique lus intégralement ; promotion Bulk pour une protéine enrichie en collagène, sans identité, fil ni retour lié à la campagne bancaire.
- Action : aucune action Gmail sortante, aucun lien ouvert, aucun effet multicanal. État persistant mis à jour par le commit `1fa1d413711760d9f8f90e26483c0e131e2187d4`.


<!-- GMAIL_WEBHOOK_1A0AB6924B1B3C98 -->
### 2026-09-16 20:10:11 Europe/Paris — Gmail `1a0ab6924b1b3c98`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ab6924b1b3c98:message_added`.
- Fil : `1a0ab6924b1b3c98` ; historique source : `9112323` ; observé à `2026-09-16T18:09:56.212226Z`.
- Expéditeur : `reply@email.cbsnews.com` ; objet : « Federal Reserve raises interest rates for the first time since 2023 ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0ab6924b1b3c98|1a0ab6924b1b3c98`.
- Preuve : message Gmail réel et fil unique lus intégralement ; alerte d’actualité CBS News sur une décision de taux de la Réserve fédérale, sans identité, fil ni retour lié à la campagne bancaire.
- Action : aucune action Gmail sortante, aucun lien ouvert, aucun effet multicanal. État persistant mis à jour par le commit `b0cad57eaacc402a52bb3102525a6275960ee19a`.


<!-- GMAIL_WEBHOOK_1A0AB677451B3DDC -->
### 2026-09-16 20:13:05 Europe/Paris — Gmail `1a0ab677451b3ddc`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ab677451b3ddc:message_added`.
- Fil : `1a0ab677451b3ddc` ; historique source : `9112257` ; observé à `2026-09-16T18:08:07.327963Z`.
- Expéditeur : `winggirl@winggirlmethod.com` ; objet : « What does “I’m fine” actually mean? ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0ab677451b3ddc|1a0ab677451b3ddc`.
- Preuve : message Gmail réel et fil unique lus intégralement ; contenu marketing Wing Girl Method sur les relations, sans identité, fil ni retour lié à la campagne bancaire.
- Ordonnancement : événement hors ordre (`9112257` < `9112323`) ; le curseur supérieur déjà persisté n’a pas été régressé.
- Action : aucune action Gmail sortante, aucun lien ouvert, aucun effet multicanal. État persistant mis à jour par le commit `1b4c1cdc5f3e97c9b73ea1416e6b2174b8aad60b`.


<!-- GMAIL_WEBHOOK_1A0AB6EE18EAB5C5 -->
### 2026-09-16 20:16:22 Europe/Paris — Gmail `1a0ab6ee18eab5c5`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ab6ee18eab5c5:message_added`.
- Fil : `1a0ab6ee18eab5c5` ; historique source : `9112389` ; observé à `2026-09-16T18:16:13.170667Z`.
- Expéditeur : `alec@entrepreneurs.com` ; objet : « La méthode IA que 99% des entreprises ignorent encore ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0ab6ee18eab5c5|1a0ab6ee18eab5c5`.
- Preuve : message Gmail réel et fil unique lus intégralement ; newsletter Entrepreneurs.com sur un épisode et un diagnostic IA, sans identité, fil ni retour lié à la campagne bancaire.
- Action : aucune action Gmail sortante, aucun lien ouvert, aucun effet multicanal. État persistant mis à jour par le commit `c0f8c10205e8f4bd8c5fc48a9880e15b05d4501c`.


<!-- OUTLOOK_CLASSIFIER_20260916_201634 -->
### 2026-09-16 20:16:34 Europe/Paris — Outlook hors campagne

- Message : `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BfD2AAAA`.
- Reçu à `2026-09-16T18:16:09Z` de `alec@entrepreneurs.com`.
- Objet : « La méthode IA que 99% des entreprises ignorent encore ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `outlook|outside_campaign|AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BfD2AAAA|alec@entrepreneurs.com`.
- Preuve : newsletter Entrepreneurs.com sur une méthode et un diagnostic IA, sans identité, fil ni retour lié à la campagne bancaire.
- Action : aucune action Outlook sortante, aucun effet multicanal ; curseur avancé au message traité.


<!-- GMAIL_WEBHOOK_1A0AB6EFB8087C8F -->
### 2026-09-16 20:18:29 Europe/Paris — Gmail `1a0ab6efb8087c8f`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ab6efb8087c8f:message_added`.
- Fil : `1a0ab6efb8087c8f` ; historique source : `9112470` ; observé à `2026-09-16T18:16:20.805986Z`.
- Expéditeur : `momentum@libertywebi.com` ; objet : « en retard ? ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0ab6efb8087c8f|1a0ab6efb8087c8f`.
- Preuve : message Gmail réel et fil unique lus intégralement ; invitation marketing Momentum à rejoindre un direct sur l’automatisation de business par l’IA, sans identité, fil ni retour lié à la campagne bancaire.
- Action : aucune action Gmail sortante, aucun lien ouvert, aucun effet multicanal. État persistant mis à jour par le commit `17ec18a2550f17b5ffe3474eb0bf97b0db99b477`.


<!-- GMAIL_WEBHOOK_1A0AB7BC00BC674E -->
### 2026-09-16 20:33:04 Europe/Paris — Gmail `1a0ab7bc00bc674e`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ab7bc00bc674e:message_added`.
- Fil : `1a0ab7bc00bc674e` ; historique source : `9112804` ; observé à `2026-09-16T18:30:16.475767Z`.
- Expéditeur : `alec@entrepreneurs.com` ; objet : « Fermeture définitive ⚠️ ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0ab7bc00bc674e|1a0ab7bc00bc674e`.
- Preuve : message Gmail réel et fil unique lus intégralement ; promotion Entrepreneurs.com pour une liste d’attente liée à la Semaine du Scaling, sans identité, fil ni retour lié à la campagne bancaire.
- Action : aucune action Gmail sortante, aucun lien ouvert, aucun effet multicanal. État persistant mis à jour par le commit `30f18668bf9211d52d99990bcff5a91b79dbda8a`.


<!-- LINKEDIN_CONTROL_20260916_204431 -->
### 2026-09-16 20:44:31 Europe/Paris — contrôle LinkedIn

- Politique : version 2.0, SHA `9647b0d5f407e85864773380d5972d1b54b699a5`.
- Session : LinkedIn authentifié comme Yann-Emmanuel Brou ; aucune restriction ou CAPTCHA observé.
- Messagerie : aucune nouvelle réponse humaine de campagne ; seul un message sponsorisé non lu est visible.
- Relations : aucune nouvelle relation datée du 16 septembre ; les plus récentes restent celles du 15 septembre déjà rapprochées.
- Rapprochement des FU1 :
  - `BANK-206` — Anouar KOUROUT — fil `2-OGM0NTNmNDgtN2I0MS00NDcyLTgyMDUtYWZkN2EyMDZlMjNmXzEwMA==` — initial confirmé le 14/09 à 16:32 — FU1 due le 16/09 à 16:32.
  - `BANK-213` — Divyanshu Gupta — fil `2-ZGZjZGZlMzktNGU3ZC00NTAxLThlOTktMzJmNWI2MDlkMTdlXzEwMA==` — initial confirmé le 14/09 à 16:33 — FU1 due le 16/09 à 16:33.
  - `BANK-175` — Mohamed YAKOUBOU — fil `2-NjJiOWU4MGUtZWE0OC00MTMzLWFlYzItMzU3NjlmMmE3ZTRlXzEwMA==` — initial confirmé le 14/09 à 17:01 — FU1 due le 16/09 à 17:01.
  - `BANK-235` — Sonia IMREK — fil `2-NTdjYTZkMWYtMzRlZS00ZmE2LTliMDEtYmE4NmE3ZWZmOTA0XzEwMA==` — initial confirmé le 14/09 à 17:02 — FU1 due le 16/09 à 17:02.
- Pour chacun, le fil réel ne contient qu’un message sortant initial et aucune réponse humaine ou relance existante ; le composeur est vide.
- Décision : `DEFERRED_TO_NEXT_DAY_0830` au 17 septembre 2026 à 08:30, selon l’arrêt quotidien de 17:30. Clés d’idempotence réservées dans l’état.
- Action externe : aucune. État persistant confirmé par le commit `7b27de225f74c4e192a466f1253478eb44eed935` ; métriques confirmées par le commit `5762d4266c67e68bc455ad85ed68ff8bc60415a0`.


<!-- GMAIL_WEBHOOK_1A0AB8F10247ED84 -->
### 2026-09-16 20:51:33 Europe/Paris — Gmail `1a0ab8f10247ed84`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ab8f10247ed84:message_added`.
- Fil : `1a0ab8f10247ed84` ; historique source : `9112935` ; observé à `2026-09-16T18:51:22.749098Z`.
- Expéditeur : `nepasrepondre@m.recrutement.bpce.fr` ; objet : « Confirmation de création de votre alerte BPCE ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0ab8f10247ed84|1a0ab8f10247ed84`.
- Preuve : message Gmail réel et fil unique lus intégralement ; confirmation automatique de création de l’alerte emploi BPCE « Analyst », sans identité, fil ni retour lié à la campagne d’approche.
- Action : aucune réponse, aucun lien ouvert, aucun effet multicanal. État persistant confirmé par le commit `afe0bb8b1ec9ef41321fe53b67bccc4b766323e6` ; métriques confirmées par le commit `2e0f8a72e6c8d672db7b6a64fe7bc425a2ec1f80`.

<!-- GMAIL_WEBHOOK_1A0AB92BD030815B -->
### 2026-09-16 20:55:30 Europe/Paris — Gmail `1a0ab92bd030815b`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ab92bd030815b:message_added`.
- Fil : `1a0ab92bd030815b` ; historique source et fournisseur : `9113107` ; observé à `2026-09-16T18:55:22.908850Z`.
- Expéditeur : `notifications@github.com` ; objet : « [yanx2014/Bank_Job_Reaseach] Run failed: Synchroniser le CSV vers Excel - main (dd7536b) ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0ab92bd030815b|1a0ab92bd030815b`.
- Preuve Gmail : message réel et fil unique lus intégralement ; notification automatique GitHub Actions sans identité, fil ni retour lié à un contact de campagne.
- Preuve GitHub : workflow `Synchroniser le CSV vers Excel`, run `35137339499`, job `sync` / `104932885201`, conclusion `failure`, commit `dd7536bed8b195e09a29fd7ebe2187183b941305`.
- Cause : l’étape `python scripts/migrate_message_template.py` a levé `ValueError: ID 1: corps de 11 mots, attendu entre 90 et 120`. Les étapes de synchronisation CSV vers Excel, de validation et de génération ont été ignorées.
- Action : aucune réponse Gmail, aucun lien du message ouvert, aucune séquence multicanale modifiée. Incident technique ouvert avec action manuelle requise.
- Persistance : état `7eefae0b05af1915115acfe7699a60c0e16d0954` ; métriques `5e23491b3e379a03f88b0f9268d3356f29df5c00`.

<!-- GMAIL_WEBHOOK_1A0AB957F27B2EB4 -->
### 2026-09-16 20:58:34 Europe/Paris — Gmail `1a0ab957f27b2eb4`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ab957f27b2eb4:message_added`.
- Fil : `1a0ab957f27b2eb4` ; historique source et fournisseur : `9113166` ; observé à `2026-09-16T18:58:23.325751Z`.
- Expéditeur : `no-reply@fatsomamail.com` ; objet : « London Toxic Party just announced an event ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0ab957f27b2eb4|1a0ab957f27b2eb4`.
- Preuve : message Gmail réel et fil unique lus intégralement ; annonce automatique d’un événement London Toxic Party, classée Promotions/Spam, sans identité, fil ni retour lié à la campagne bancaire.
- Action : aucune réponse, aucun lien ouvert, aucun effet multicanal.
- Persistance : état `579a79b5b114b50018c2d836303372af5d69f7c9` ; métriques `0eba5c99b8389aca205c1d72ef4856d76ab8c622`.

<!-- LINKEDIN_CONTROL_20260916_211415 -->
### 2026-09-16 21:14:15 Europe/Paris — contrôle LinkedIn

- Politique et modèles relus sur `main` avant le contrôle : `docs/AUTOMATION_POLICY_FINAL.md`, `config/campaign_runtime_state.json`, `templates/message_motivation.md` et `templates/refusal_thank_you.md`.
- Session authentifiée : Yann-Emmanuel Brou ; aucune restriction, alerte de plateforme ou CAPTCHA observé.
- Messagerie : aucun nouveau message humain de campagne. Le seul élément non lu récent est un message sponsorisé Clarisse Djomkam ; les fils Dorian Beuscart et Souhaib MARZOUKI restent clos par les réponses déjà enregistrées.
- Relations triées par Ajouts récents : aucune nouvelle relation datée du 16 septembre ; les plus récentes restent celles du 15 septembre déjà rapprochées.
- Les FU1 de `BANK-206`, `BANK-213`, `BANK-175` et `BANK-235` restent `DEFERRED_TO_NEXT_DAY_0830` au 17 septembre 2026 à 08:30.
- Action externe : aucune, l’arrêt quotidien de 17:30 étant dépassé.
- Persistance : état `b92238722d58ddbbe43e5cdbc885116e97009482` ; métriques `a73ef406acc4967f62320a1c7db32a658326e704`.


<!-- GMAIL_WEBHOOK_1A0ABA5C68E039F9 -->
### 2026-09-16 21:19:24 Europe/Paris — Gmail `1a0aba5c68e039f9`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0aba5c68e039f9:message_added`.
- Fil : `1a0aba5c68e039f9` ; historique source et fournisseur : `9113549` ; observé à `2026-09-16T19:16:11.048804Z`.
- Expéditeur : `info@allovoisins.com` ; objet : « Demande de ménage par Fabienne (à 8km, à Sèvres ) : Je suis en cours de création de ma conciergerie et je suis à la recherche de femmes de ménage sur le... ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0aba5c68e039f9|1a0aba5c68e039f9`.
- Preuve : message Gmail réel et fil unique lus intégralement ; alerte automatique AlloVoisins classée Updates/Spam, sans identité, fil ni retour lié à la campagne bancaire.
- Action : aucune réponse, aucun lien ouvert, aucun effet multicanal.
- Persistance : état `5e65e750051ae7f48ce1add6e7231f8a92200db8` ; métriques `56820f49308b6b3846e5e3511cdec5d833f9ee3a`.


<!-- GMAIL_WEBHOOK_1A0ABB4D05E32259 -->
### 2026-09-16 21:32:53 Europe/Paris — Gmail `1a0abb4d05e32259`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0abb4d05e32259:message_added`.
- Fil : `1a0abb4d05e32259` ; historique source et fournisseur : `9113572` ; observé à `2026-09-16T19:32:39.366230Z`.
- Expéditeur : `donotreply@match.indeed.com` ; objet : « Gérant Actif - Passif en Assurances Confirmé (H/F) – KOREGE ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0abb4d05e32259|1a0abb4d05e32259`.
- Preuve : message Gmail réel et fil unique lus intégralement ; suggestion automatique Indeed classée Updates, sans identité, fil ni retour lié à la campagne d’approche bancaire.
- Action : aucune réponse, aucun lien ouvert, aucun effet multicanal.
- Persistance : état `c1f23c4265e1fb65a156b554c90697c92264ba45` ; métriques `ca49a7a14ecdefb6bf2d2536dccc716f22f7f157`.


<!-- OUTLOOK_CLASSIFIER_20260916_213937 -->
### 2026-09-16 21:39:37 Europe/Paris — Outlook `AQMk…H7BjsqAAAA`

- Expéditeur : `noreply@redditmail.com` ; objet : « [HIRING] Remote Appointment Setter - High Earning Potential ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé de traitement : `outlook|outside_campaign|AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACARMAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BjsqAAAA`.
- Preuve : digest Reddit automatique reçu le `2026-09-16T19:09:05Z`, sans identité, fil ni retour lié à la campagne bancaire ; catégorie Outlook `HORS_CAMPAGNE` confirmée.
- Action : aucune réponse, aucun effet multicanal, aucun compteur de campagne modifié.
- Persistance : état `048743dd15eed8af5fc0764086536b51956fb84f` ; métriques `8f91a3e571030796d1454e5c89b7e5d9a9f372ea`.

<!-- GMAIL_WEBHOOK_1A0ABC1AD13E5EC6 -->
### 2026-09-16 21:46:50 Europe/Paris — Gmail `1a0abc1ad13e5ec6`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0abc1ad13e5ec6:message_added`.
- Fil : `1a0abc1ad13e5ec6` ; historique source et fournisseur : `9113646` ; observé à `2026-09-16T19:46:40.942987Z`.
- Expéditeur : `contact@email.cbssports.com` ; objet : « What to watch Wednesday: Marlins-Diamondbacks, Phillies-Nationals + more best bets ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0abc1ad13e5ec6|1a0abc1ad13e5ec6`.
- Preuve : message Gmail réel et fil unique lus intégralement ; newsletter sportive automatique CBS Sports classée Updates, sans identité, fil ni retour lié à la campagne bancaire.
- Action : aucune réponse, aucun lien ouvert, aucun effet multicanal.
- Persistance : état `1ea3a5a1107d1a74de64cf92ab26bbbea6afb701` ; métriques `9af0de1614f493b3436f7cc8b3208358104bb30c`.


<!-- GMAIL_WEBHOOK_1A0ABC6216A38673 -->
### 2026-09-16 21:51:50 Europe/Paris — Gmail `1a0abc6216a38673`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0abc6216a38673:message_added`.
- Fil : `1a0abc6216a38673` ; historique source et fournisseur : `9113715` ; observé à `2026-09-16T19:51:36.124531Z`.
- Expéditeur : `notifications@github.com` ; objet : « [yanx2014/Bank_Job_Reaseach] Run failed: Synchroniser le CSV vers Excel - main (19b460b) ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0abc6216a38673|1a0abc6216a38673`.
- Preuve Gmail : message réel et fil unique lus intégralement ; notification automatique GitHub Actions sans identité, fil ni retour lié à un contact de campagne.
- Preuve GitHub : workflow `Synchroniser le CSV vers Excel`, run `35142995309`, job `sync` / `104951891261`, conclusion `failure`, commit `19b460b3d979772643bbe5d692fce6df0917f3cc`.
- Cause : l’étape `python scripts/migrate_message_template.py` a levé `ValueError: ID 1: corps de 10 mots, attendu entre 90 et 120`. Les étapes de synchronisation CSV vers Excel, de validation et de génération ont été ignorées.
- Action : aucune réponse Gmail, aucun lien du message ouvert, aucune séquence multicanale modifiée. Incident technique ouvert avec action manuelle requise.
- Persistance : état `67572678107cce68d5efd5f8c82e85b80c7f2f36` ; métriques `4159820aea230c3751664df5d4b19fb8e6c889f5`.


<!-- EMAIL_FOLLOWUP_20260916_220712 -->
### 2026-09-16 22:07:12 Europe/Paris — Réconciliation des actions email

- Politique 2.0 et amendement `UNFAVORABLE_REPLY_2026_09_16` relus intégralement ; modèle `templates/refusal_thank_you.md` relu sur `main`.
- Registre autoritaire vérifié via le blob `794748f7af06456955cf5b2ffff760cf3097c060` : 500 contacts.
- Gmail : dernier message fournisseur identique au curseur `1a0abc6216a38673` ; six fils FU1 contrôlés, aucune réponse humaine et aucun rebond nouveau.
- Outlook : aucun message reçu après le curseur `2026-09-16T19:09:05Z`.
- Files : 0 réponse de courtoisie non envoyée, 0 demande manuelle échue, 0 FU1/FU2 échue. Prochaine échéance : `2026-09-18T16:01:02+02:00`.
- Action externe : aucune ; contrôle exécuté après l’arrêt quotidien de 17:30.
- Persistance : état `8b95fe2b94854a887e6904e7a4c5fe60841e14ca` ; métriques `7e1a240bc8eb1357cdd9e05e6892cd9040d9872f`.

<!-- GMAIL_WEBHOOK_1A0ABDA07B20F064 -->
### 2026-09-16 22:13:26 Europe/Paris — Gmail `1a0abda07b20f064`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0abda07b20f064:message_added`.
- Fil : `1a0abda07b20f064` ; historique source et fournisseur : `9113792` ; observé à `2026-09-16T20:13:15.887989Z`.
- Expéditeur : `channing@indiehackers.com` ; objet : « 🗞️ What's New: Four failed products to $12.5k/mo, pause signups to grow, one life-changing insight ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0abda07b20f064|1a0abda07b20f064`.
- Preuve : message Gmail réel et fil unique lus intégralement ; newsletter automatique Indie Hackers classée Updates, sans identité, fil ni retour lié à la campagne bancaire.
- Action : aucune réponse, aucun lien ouvert, aucun effet multicanal.
- Persistance : état `1a77a52a197f3363350b4b8c6eb64fe76f435a55` ; métriques `0416d58498a3fe2e6d9e884467b82871940e978d`.

<!-- GMAIL_WEBHOOK_1A0ABEE0B654DBD5 -->
### 2026-09-16 22:35:15 Europe/Paris — Gmail `1a0abee0b654dbd5`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0abee0b654dbd5:message_added`.
- Fil : `1a0abee0b654dbd5` ; historique source et fournisseur : `9113878` ; observé à `2026-09-16T20:35:06.902601Z`.
- Expéditeur : `close_friend_updates@facebookmail.com` ; objet : « 💬 Brou Narcisse a commenté : « Attention c'est iA » ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0abee0b654dbd5|1a0abee0b654dbd5`.
- Preuve : message Gmail réel et fil unique lus intégralement ; notification sociale automatique Facebook classée Social, sans identité, fil ni retour lié à la campagne bancaire.
- Action : aucune réponse, aucun lien ouvert, aucun effet multicanal.
- Persistance : état `1d2158e1444fd133351e369285668459e6b869bf` ; métriques `5f7eddaab691d6c8f9fba74a36e182acaeaab166`.

<!-- LINKEDIN_CONTROL_20260916_223717 -->
### 2026-09-16 22:37:17 Europe/Paris — contrôle LinkedIn

- Session authentifiée : Yann-Emmanuel Brou.
- Mode : `READ_CLASSIFY_ONLY_AFTER_DAILY_CUTOFF`.
- Messagerie : aucune nouvelle réponse humaine de campagne ; le seul non-lu récent visible est sponsorisé et hors campagne.
- Relations : aucune nouvelle acceptation datée du 16 septembre ; les connexions les plus récentes restent datées du 15 septembre.
- FU1 : BANK‑206, BANK‑213, BANK‑175 et BANK‑235 restent dues, sans réponse ni relance déjà envoyée, et reportées au 17 septembre à 08 h 30.
- Invitations : aucune préparée ou envoyée ; `data/contacts_bancaires.csv` retourne encore un contenu vide via le connecteur (blob `794748f7af06456955cf5b2ffff760cf3097c060`).
- Action externe : aucune.
- Persistance : état `b372efb9d4027eee7c99365b6848785c00a84e32` ; métriques `2c5528ac6cbee141fb93dc7592c11e01e122ca34`.

<!-- GMAIL_WEBHOOK_1A0AC2676B1FD521 -->
### 2026-09-16 23:36:58 Europe/Paris — Gmail `1a0ac2676b1fd521`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ac2676b1fd521:message_added`.
- Fil : `1a0ac2676b1fd521` ; historique source et fournisseur : `9113940` ; observé à `2026-09-16T21:36:45.104308Z`.
- Expéditeur : `donotreply@jobalert.indeed.com` ; objet : « Technicien support en solutions numériques dentaires en alternance à Ray France. 13 offres d'emploi supplémentaires réseau (Île-de-France) ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0ac2676b1fd521|1a0ac2676b1fd521`.
- Preuve : message Gmail réel et fil unique lus intégralement ; alerte automatique Indeed récapitulant des offres, classée Updates, sans identité, fil ni retour lié à la campagne bancaire.
- Action : aucune réponse, aucun lien ouvert, aucun effet multicanal.
- Persistance : état `1ace9099d81a766c1465a8a9ff461d1e4814f03a` ; métriques `657e46f4bb3f91503d4b1c4ec38f21eb17a95695`.


<!-- LINKEDIN_CONTROL_20260916_234037 -->
### 2026-09-16 23:40:37 Europe/Paris — contrôle LinkedIn

- Session authentifiée : Yann-Emmanuel Brou.
- Mode : `READ_CLASSIFY_ONLY_AFTER_DAILY_CUTOFF` ; arrêt quotidien dépassé, aucune communication externe autorisée.
- Messagerie : aucun nouveau message humain de campagne. La vue Non lus ne contient que des messages sponsorisés ou antérieurs à la campagne ; aucune réponse bancaire nouvelle.
- Relations : aucune nouvelle acceptation de campagne ; les relations les plus récentes restent celles du 15 septembre déjà classées, dont trois hors campagne.
- FU1 : les fils exacts de BANK‑206 (Anouar KOUROUT), BANK‑213 (Divyanshu Gupta), BANK‑175 (Mohamed YAKOUBOU) et BANK‑235 (Sonia IMREK) montrent toujours uniquement le message initial de Yann, sans réponse entrante ni FU1 déjà envoyée. Les quatre actions restent dédupliquées et reportées au 17 septembre à 08 h 30.
- Invitations : douze candidats autorisés après double rebond restent dans la file, sans action : BANK‑077, BANK‑295, BANK‑314, BANK‑331, BANK‑336, BANK‑337, BANK‑343, BANK‑352, BANK‑356, BANK‑358, BANK‑362 et BANK‑372. Les trois invitations déjà en attente ne sont pas réinsérées.
- Registre : le blob `794748f7af06456955cf5b2ffff760cf3097c060` de `data/contacts_bancaires.csv` est présent, mais la lecture du connecteur retourne encore un contenu de longueur zéro alors que l’état annonce 500 lignes. Aucune identité n’a été revalidée en vue d’une action externe.
- Action externe : aucune.
- Persistance : état `723e46998f9c162532b76d246898b4a2b2be245d` ; métriques `5c108242ccc7e73129878f9152598272ac813bcc`.


<!-- LINKEDIN_CONTROL_20260917_000440 -->
### 2026-09-17 00:04:40 Europe/Paris — contrôle LinkedIn

- Session authentifiée : Yann-Emmanuel Brou.
- Mode : `READ_CLASSIFY_ONLY_OUTSIDE_ACTION_WINDOW`.
- Messagerie : aucun nouveau message humain de campagne ; les non-lus restent sponsorisés ou antérieurs à la campagne.
- Relations : aucune acceptation de campagne datée du 16 ou du 17 septembre ; les connexions les plus récentes restent datées du 15 septembre et sont déjà classées.
- FU1 : BANK‑206, BANK‑213, BANK‑175 et BANK‑235 restent dédupliquées et reportées au 17 septembre à 08 h 30.
- Invitations : les douze candidats autorisés après double rebond restent en file, sans envoi et sans réintégration des trois invitations déjà en attente.
- Action externe : aucune.
- Persistance : état `c14311f80c43f50810234f4c3b32d28b2e9ac6e2` ; métriques `349e312e7464810659e63919ff7d551ab6bc0fbb`.


<!-- LINKEDIN_CONTROL_20260917_005223 -->
### 2026-09-17 00:52:23 Europe/Paris — contrôle LinkedIn

- Session authentifiée : Yann-Emmanuel Brou.
- Mode : `READ_CLASSIFY_ONLY_OUTSIDE_ACTION_WINDOW`.
- Messagerie : aucun nouveau message humain de campagne ; les non-lus sont sponsorisés ou antérieurs à la campagne.
- Relations : aucune acceptation de campagne datée du 16 ou du 17 septembre ; les connexions les plus récentes restent datées du 15 septembre et sont déjà classées.
- FU1 : BANK‑206, BANK‑213, BANK‑175 et BANK‑235 restent dédupliquées et reportées au 17 septembre à 08 h 30.
- Invitations : les douze candidats autorisés après double rebond restent en file, sans envoi ni réintégration des trois invitations déjà en attente.
- Action externe : aucune.
- Persistance : état `13908dff1a83be077850337df14a751b639fae39` ; métriques `3640a806648aecca68d5051b2829db86f44ca787`.


<!-- GMAIL_WEBHOOK_1A0ACAA1C23D0645 -->
### 2026-09-17 02:00:42 Europe/Paris — Gmail `1a0acaa1c23d0645`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0acaa1c23d0645:message_added`.
- Fil : `1a0acaa1c23d0645` ; historique fournisseur : `9114083` ; observé à `2026-09-17T00:00:32.960121Z`.
- Expéditeur : `no-reply@kaggle.com` ; objet : « Competition Launch: Enveda CASMI 2026 - Molecule ID From Mass Spectra ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0acaa1c23d0645|1a0acaa1c23d0645`.
- Preuve : message Gmail réel et fil unique lus intégralement ; annonce automatique Kaggle classée Updates, sans identité, fil ni retour lié à la campagne bancaire.
- Action : aucune réponse, aucun lien ouvert, aucun effet multicanal.


<!-- GMAIL_WEBHOOK_1A0ACAA69B0AAB4D -->
### 2026-09-17 02:02:43 Europe/Paris — Gmail `1a0acaa69b0aab4d`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0acaa69b0aab4d:message_added`.
- Fil : `1a0acaa69b0aab4d` ; historique fournisseur : `9114153` ; observé à `2026-09-17T00:00:51.485520Z`.
- Expéditeur : `momentum@libertywebi.com` ; objet : « on recherche 20 motivés ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0acaa69b0aab4d|1a0acaa69b0aab4d`.
- Preuve : message Gmail réel et fil unique lus intégralement ; email promotionnel Liberty Webi classé Updates/Spam, sans identité, fil ni retour lié à la campagne bancaire.
- Action : aucune réponse, aucun lien ouvert, aucun effet multicanal.
- Persistance commune : état `fcc88a320ccdaeb4df3160411902d44d08d88ea8` ; métriques `00ab000929eae8ab0c22fe5794abf3a6b51f03d3`.


<!-- LINKEDIN_CONTROL_20260917_021554 -->
### 2026-09-17 02:15:54 Europe/Paris — contrôle LinkedIn

- Session authentifiée : Yann-Emmanuel Brou.
- Mode : `READ_CLASSIFY_ONLY_OUTSIDE_ACTION_WINDOW`.
- Messagerie : aucun nouveau message humain de campagne ; les non-lus restent sponsorisés ou antérieurs à la campagne.
- Relations : aucune acceptation de campagne datée du 16 ou du 17 septembre ; les connexions les plus récentes restent datées du 15 septembre et sont déjà classées.
- FU1 : BANK‑206, BANK‑213, BANK‑175 et BANK‑235 restent dédupliquées et reportées au 17 septembre à 08 h 30.
- Invitations : les douze candidats autorisés après double rebond restent en file, sans envoi et sans réintégration des trois invitations déjà en attente.
- Action externe : aucune.
- Persistance : état `2f504f9dfbe29011d9fc007a5e99fe00a1b49657` ; métriques `d7ba0c172d9b803ad25d1d6e1c6d749c80ec942f`.


<!-- LINKEDIN_CONTROL_20260917_025201 -->
### 2026-09-17 02:52:01 Europe/Paris — contrôle LinkedIn

- Session authentifiée : Yann-Emmanuel Brou.
- Mode : `READ_CLASSIFY_ONLY_OUTSIDE_ACTION_WINDOW`.
- Messagerie : aucun nouveau message humain de campagne ; les non-lus restent sponsorisés ou antérieurs à la campagne.
- Relations : aucune acceptation de campagne datée du 16 ou du 17 septembre ; les connexions les plus récentes restent datées du 15 septembre et sont déjà classées.
- FU1 : BANK‑206, BANK‑213, BANK‑175 et BANK‑235 restent dédupliquées et reportées au 17 septembre à 08 h 30.
- Invitations : les douze candidats autorisés après double rebond restent en file, sans envoi et sans réintégration des trois invitations déjà en attente.
- Action externe : aucune.
- Persistance : état `be2a3dcb8270fcb3e86d47deda8a80d3704b263e` ; métriques `8d3521d34a86ab72036d7ddd32028b7a444b6460`.


<!-- GMAIL_WEBHOOK_1A0ACF03FF3FE28F -->
### 2026-09-17 03:17:18 Europe/Paris — Gmail `1a0acf03ff3fe28f`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0acf03ff3fe28f:message_added`.
- Fil : `1a0acf03ff3fe28f` ; historique fournisseur : `9114181` ; observé à `2026-09-17T01:17:08.895890Z`.
- Expéditeur : `topg@therealworldjoin.co` ; objet : « Violin Day ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0acf03ff3fe28f|1a0acf03ff3fe28f`.
- Preuve : message Gmail réel et fil unique lus intégralement ; newsletter automatique Andrew Tate / The Real World distribuée par Listmonk et classée Updates/Spam, sans identité, fil ni retour lié à la campagne bancaire.
- Action : aucune réponse, aucun lien ouvert, aucun effet multicanal.
- Persistance : état `26438b20e4d82de533fa5661974459aa168bc68f` ; métriques `760fc121aec7966afc3e990eb75ad6d1e9e9b962`.


<!-- GMAIL_WEBHOOK_1A0ACF57C4BEE91E -->
### 2026-09-17 03:26:05 Europe/Paris — Gmail `1a0acf57c4bee91e`

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0acf57c4bee91e:message_added`.
- Fil : `1a0acf57c4bee91e` ; historique fournisseur : `9114200` ; observé à `2026-09-17T01:22:53.957446Z`.
- Expéditeur : `groupecreditagricole@profils.org` ; objet : « Une nouvelle offre correspond à vos recherches ».
- Décision : `HORS_CAMPAGNE` / `OUTSIDE_CAMPAIGN`.
- Clé d’idempotence : `gmail|outside_campaign|1a0acf57c4bee91e|1a0acf57c4bee91e`.
- Preuve : message Gmail réel et fil unique lus intégralement ; alerte automatique Talentsoft listant des offres du Groupe Crédit Agricole, sans réponse, rebond ni fil lié à un contact de la campagne bancaire.
- Action : aucune réponse, aucun lien ouvert, aucun effet multicanal.
- Persistance : état `d142942b810bca7a53dcdcf9393ea9d9d8079130` ; métriques `6e7362b53450265874691cb0e1ede61f07e2bc06`.

<!-- LINKEDIN_CONTROL_20260917_042533 -->
## 2026-09-17 04:25 Europe/Paris — contrôle LinkedIn en lecture seule

- Trace : `LINKEDIN_CONTROL_20260917_042533`.
- Politique lue intégralement : `docs/AUTOMATION_POLICY_FINAL.md` (`127e16946aff0418635e783941a376a7e9e8ede4`).
- État et modèles lus intégralement avant contrôle : `config/campaign_runtime_state.json`, `templates/message_motivation.md`, `templates/refusal_thank_you.md`.
- Session fournisseur authentifiée : Yann-Emmanuel Brou.
- Messagerie non lue : aucune réponse nouvelle de la campagne ; uniquement des messages sponsorisés ou antérieurs à la campagne.
- Relations récentes : aucune acceptation datée du 16 ou du 17 septembre ; les plus récentes restent datées du 15 septembre et sont déjà classées.
- Quatre FU1 restent dédupliquées et reportées au 17 septembre à 08:30 : BANK-206, BANK-213, BANK-175, BANK-235.
- Douze invitations sans note restent dans la file autorisée et dédupliquée : BANK-077, BANK-295, BANK-314, BANK-331, BANK-336, BANK-337, BANK-343, BANK-352, BANK-356, BANK-358, BANK-362, BANK-372.
- Aucune action externe : contrôle exécuté hors créneau d’action.
- Résultat : `NO_CHANGE_FOUR_FU1_AND_TWELVE_INVITATIONS_RETAINED_FOR_0830`.
- Commit état : `9bbc552c3f9f0f8c1ab4a4fdf51a57a3a8d30939` ; blob : `8691954fed882bbe7c6ab48af95155342499d805`.
- Commit métriques : `e475c01339ad5932d3d6cdc99c3be8c3690deb66` ; blob : `c9378dedd26b4998ae3bfe0ddc099b333f15deb7`.

<!-- LINKEDIN_CONTROL_20260917_050944 -->
## 2026-09-17 05:09 Europe/Paris — contrôle LinkedIn en lecture seule

- Trace : `LINKEDIN_CONTROL_20260917_050944`.
- Politique, état et modèles lus intégralement avant contrôle depuis `main`.
- Session fournisseur authentifiée : Yann-Emmanuel Brou.
- Messagerie non lue : aucune réponse nouvelle de la campagne ; aucun des quatre contacts à relancer n’apparaît parmi les non-lus.
- Relations récentes : aucune acceptation datée du 16 ou du 17 septembre ; les plus récentes restent datées du 15 septembre et sont déjà classées.
- Quatre FU1 restent dédupliquées et reportées au 17 septembre à 08:30 : BANK-206, BANK-213, BANK-175, BANK-235.
- Douze invitations sans note restent dans la file autorisée et dédupliquée : BANK-077, BANK-295, BANK-314, BANK-331, BANK-336, BANK-337, BANK-343, BANK-352, BANK-356, BANK-358, BANK-362, BANK-372.
- Aucune action externe : contrôle exécuté hors créneau d’action.
- Résultat : `NO_CHANGE_FOUR_FU1_AND_TWELVE_INVITATIONS_RETAINED_FOR_0830`.
- Commit état : `2d1933ae8fad5c92a0d4f3c8b4834b3243de6529` ; blob : `d6d6b5e70e39886f63c7d0eea870222e2a411bb6`.
- Commit métriques : `866661a7b7118a9c2dd6d75ad10920b6a9a35cf3` ; blob : `9d09d820b354dcd8c33a56132b5b21c6d7ff6ead`.

<!-- GMAIL_WEBHOOK_20260917_060154 -->
## 2026-09-17 06:01 Europe/Paris — webhook Gmail hors campagne

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ad86e9f2ecba2:message_added`.
- Message et fil : `1a0ad86e9f2ecba2` ; historique fournisseur : `9114268`.
- Expéditeur : `klPsQpeT@bwyzhxe.us`, affiché comme « LIDL ».
- Objet : « Récupérez votre cadeau LIDL yannebrou !! Silvercrest Air Fryer ».
- Preuve fournisseur : Gmail classe le message dans `CATEGORY_PROMOTIONS` et `SPAM` ; le contenu promet une fausse récompense et pointe vers un domaine sans rapport avec LIDL.
- Classification : `HORS_CAMPAGNE`.
- Déduplication : événement, message, fil et clé `gmail|outside_campaign|1a0ad86e9f2ecba2|1a0ad86e9f2ecba2` absents avant écriture.
- Aucun lien ouvert, aucune réponse envoyée, aucune séquence arrêtée et aucun compteur de campagne modifié.
- Commit état : `757340b32e4940fab2eb754df93b701ab63c8cbb` ; blob : `cedcb1aad919239085c295dd3667eb15999f6512`.
- Commit métriques : `dfb05996c257a92f0cbd1154b55b8f9d5567d5db` ; blob : `375fb849880b8da732dae99c61a92d79f6d4c1ec`.

<!-- LINKEDIN_CONTROL_20260917_061841 -->
## 2026-09-17 06:18 Europe/Paris — contrôle LinkedIn en lecture seule

- Trace : `LINKEDIN_CONTROL_20260917_061841`.
- Politique, état et modèles lus intégralement avant contrôle depuis `main`.
- Session fournisseur authentifiée : Yann-Emmanuel Brou.
- Messagerie non lue : aucune réponse nouvelle de la campagne ; aucun des quatre contacts à relancer n’apparaît parmi les non-lus.
- Relations récentes : aucune acceptation datée du 16 ou du 17 septembre ; les plus récentes restent datées du 15 septembre et sont déjà classées.
- Quatre FU1 restent dédupliquées et reportées au 17 septembre à 08:30 : BANK-206, BANK-213, BANK-175, BANK-235.
- Douze invitations sans note restent dans la file autorisée et dédupliquée : BANK-077, BANK-295, BANK-314, BANK-331, BANK-336, BANK-337, BANK-343, BANK-352, BANK-356, BANK-358, BANK-362, BANK-372.
- Aucune action externe : contrôle exécuté hors créneau d’action.
- Résultat : `NO_CHANGE_FOUR_FU1_AND_TWELVE_INVITATIONS_RETAINED_FOR_0830`.
- Commit état : `1666eee8563f11f1bc1a5173c64734030007d3be` ; blob : `61157986a248dc8a2a21f781451105ce711bb745`.
- Commit métriques : `42ab9d47c393a8dac14843fca1a5c2820f997674` ; blob : `b8cafe49472be948cd070cc4f2ab4627e0625a7c`.

<!-- GMAIL_WEBHOOK_20260917_062355 -->
## 2026-09-17 06:23 Europe/Paris — webhook Gmail hors campagne

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ad9b0b3e0245c:message_added`.
- Message et fil : `1a0ad9b0b3e0245c` ; historique fournisseur : `9114288`.
- Expéditeur : `Apollo <hello@mail.apollo.io>`.
- Objet : « 90 days on Apollo—let's close this deal ».
- Preuve fournisseur : email commercial automatique classé `CATEGORY_PROMOTIONS` par Gmail, sans relation avec un contact ou un fil de la campagne bancaire.
- Classification : `HORS_CAMPAGNE`.
- Déduplication : événement, message, fil et clé `gmail|outside_campaign|1a0ad9b0b3e0245c|1a0ad9b0b3e0245c` absents avant écriture.
- Aucun lien ouvert, aucune réponse envoyée, aucune séquence arrêtée et aucun compteur de campagne modifié.
- Commit état : `d1c2c8571890c6bd32aadc478f854e2279e109a0` ; blob : `98655b66a4300a23646a1b64178ca89c7fd94e5e`.
- Commit métriques : `56ba1385c79a214f85f7cc3cf44cb215e1201a58` ; blob : `40728447d21650eee4fae2bdefe0794ef16120e4`.

<!-- GMAIL_WEBHOOK_20260917_064220 -->
## 2026-09-17 06:42 Europe/Paris — webhook Gmail hors campagne

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0adabfd3321dc0:message_added`.
- Message et fil : `1a0adabfd3321dc0` ; historique fournisseur : `9114364`.
- Expéditeur : `"Livraison UPS 🇫🇷" <UoAOAmsP@qnhzp0hx.us>`.
- Objet : « 🔶 Dernière chance de récupérer votre colis UPS ».
- Preuve fournisseur : message classé `CATEGORY_UPDATES` et `SPAM` par Gmail, expéditeur sans rapport avec UPS et contenu réclamant une confirmation de livraison.
- Classification : `HORS_CAMPAGNE`.
- Déduplication : événement, message, fil et clé `gmail|outside_campaign|1a0adabfd3321dc0|1a0adabfd3321dc0` absents avant écriture.
- Aucun lien ouvert, aucune réponse envoyée, aucune séquence arrêtée et aucun compteur de campagne modifié.
- Commit état : `d42171be4af7ec1b7215ce6071e340a8e19ca943` ; blob : `23477be90ef4d77ad35730c1a930b6994bb1b8b3`.
- Commit métriques : `852df8bc42593ddcd92c3978667068859b997e2d` ; blob : `3ad1726c7d6de193c156d2847d5cf799d9a43691`.

<!-- GMAIL_WEBHOOK_20260917_070527 -->
## 2026-09-17 07:05 Europe/Paris — webhook Gmail hors campagne

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0adc1239e826b3:message_added`.
- Message et fil : `1a0adc1239e826b3` ; historique fournisseur : `9114385`.
- Expéditeur : `Lumosity <info@notifications.lumosity.com>`.
- Objet : « Your Daily Training Reminder ».
- Preuve fournisseur : message automatique authentifié de Lumosity, classé `CATEGORY_UPDATES` par Gmail, consacré à un rappel d’entraînement personnel sans rapport avec la campagne bancaire.
- Classification : `HORS_CAMPAGNE`.
- Déduplication : événement, message, fil et clé `gmail|outside_campaign|1a0adc1239e826b3|1a0adc1239e826b3` absents avant écriture.
- Aucune réponse envoyée, aucune séquence arrêtée et aucun compteur de campagne modifié.
- Commit état : `d3d743ed9d8c237efa77b7db8e769a8fcc71b680` ; blob : `29e860dfa4efc76262ab421a7a464b7319fe2e27`.
- Commit métriques : `3f4d2b74a29ed2f9585934e1b8a84b2be94460e0` ; blob : `1daeae0c312611804ee3ed528278a3752b60a1b7`.

<!-- GMAIL_WEBHOOK_20260917_074027 -->
## 2026-09-17 07:40 Europe/Paris — webhook Gmail hors campagne

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ade10ef2f0d3b:message_added`.
- Message et fil : `1a0ade10ef2f0d3b` ; historique fournisseur : `9114462`.
- Expéditeur : `Medium Daily Digest <noreply@medium.com>`.
- Objet : « The Best Developer Is No Longer the One Who Writes the Best Code | Jaroslaw Wasowski in Level Up Coding ».
- Preuve fournisseur : newsletter quotidienne automatique Medium, classée `CATEGORY_UPDATES` par Gmail, sans rapport avec la campagne bancaire.
- Classification : `HORS_CAMPAGNE`.
- Déduplication : événement, message, fil et clé `gmail|outside_campaign|1a0ade10ef2f0d3b|1a0ade10ef2f0d3b` absents avant écriture.
- Aucune réponse envoyée, aucune séquence arrêtée et aucun compteur de campagne modifié.
- Commit état : `fab986a8fbd66dd4f086835c04e7a935a7754626` ; blob : `2bb778fc39d602d3fad8f3c26927ec10ce12088b`.
- Commit métriques : `03e25abe4913961b49b0944d16d5210c1bce7098` ; blob : `3db1756eb7641d38d6e1859aa77f22608437ee5b`.

<!-- GMAIL_WEBHOOK_20260917_074225 -->
## 2026-09-17 07:42 Europe/Paris — webhook Gmail hors campagne

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ade2fdd38ca55:message_added`.
- Message et fil : `1a0ade2fdd38ca55` ; historique fournisseur : `9114557`.
- Expéditeur : `Tekkit <contact-tekkit@tekkit.io>`.
- Objet : « L'actualité de votre métier sur Tekkit cette semaine ».
- Preuve fournisseur : newsletter hebdomadaire automatique Tekkit, classée `CATEGORY_UPDATES` par Gmail, sans rapport avec un fil de la campagne bancaire.
- Classification : `HORS_CAMPAGNE`.
- Déduplication : événement, message, fil et clé `gmail|outside_campaign|1a0ade2fdd38ca55|1a0ade2fdd38ca55` absents avant écriture.
- Aucune réponse envoyée, aucune séquence arrêtée et aucun compteur de campagne modifié.
- Commit état : `0b2c1e909ade07531f4fd5a66cdb9bf837cb8ba1` ; blob : `be014b409e57658b0531c130a4d2600bf9b69d67`.
- Commit métriques : `8664c80f8fbf664e08b5769e9a42e46c8a20c7ff` ; blob : `2d31596d62a4cc4f531b2e758f3513698c03982c`.

<!-- GMAIL_WEBHOOK_20260917_074835 -->
## 2026-09-17 07:48 Europe/Paris — webhook Gmail hors campagne

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ade89a99ce240:message_added`.
- Message et fil : `1a0ade89a99ce240` ; historique fournisseur : `9114631`.
- Expéditeur : `Newsletter BNP Paribas <newsletter+14@tradingcentral.com>`.
- Objet : « Morning Meeting | Soitec | Vallourec | Renault | Stellantis | Kering | Groupe ADP | LVMH | Eurazeo… jeudi 17 septembre 2026 ».
- Preuve fournisseur : bulletin quotidien financier automatique de Trading Central sous marque BNP Paribas, classé `CATEGORY_UPDATES` par Gmail, sans lien avec un fil de prospection.
- Classification : `HORS_CAMPAGNE`.
- Déduplication : événement, message, fil et clé `gmail|outside_campaign|1a0ade89a99ce240|1a0ade89a99ce240` absents avant écriture.
- Aucun lien ouvert, aucune réponse envoyée, aucune séquence arrêtée et aucun compteur de campagne modifié.
- Commit état : `c48f76d7486bd581575f880f2bf8bb93dfc58578` ; blob : `a27da08ca83b5f2a5a81171acceccc63ade50e4f`.
- Commit métriques : `e4b19fd9b3793ecb0bd2ea5a5c0c2b65f56757c7` ; blob : `6c3ed00bbdba40252275e1aef3997959f0c715fd`.

<!-- GMAIL_WEBHOOK_20260917_080655 -->
## 2026-09-17 08:06 Europe/Paris — webhook Gmail hors campagne

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0adf94d4382769:message_added`.
- Message et fil : `1a0adf94d4382769` ; historique fournisseur : `9114703`.
- Expéditeur : `Coursera <Coursera@m.learn.coursera.org>`.
- Objet : « 🎓 Ends soon: Save 40% on Coursera Plus today ».
- Preuve fournisseur : newsletter promotionnelle automatique Coursera, classée `CATEGORY_PROMOTIONS` par Gmail, proposant une remise sur Coursera Plus et des parcours de formation, sans lien avec un fil de prospection.
- Classification : `HORS_CAMPAGNE`.
- Déduplication : événement, message, fil et clé `gmail|outside_campaign|1a0adf94d4382769|1a0adf94d4382769` absents avant écriture.
- Aucun lien ouvert, aucune réponse envoyée, aucune séquence arrêtée et aucun compteur de campagne modifié.
- Commit état : `eca1d048b583b9ba6bf69e3679dc77cf7ea0913c` ; blob : `50a1934e121c0d7b6a36ef1cd88dd423653d17dd`.
- Commit métriques : `b1c95d8bbdb357d16f14c6b73706861a635d5979` ; blob : `286a7bd4c3a86dea011a072cf25907b0ef3b7ff1`.

<!-- GMAIL_WEBHOOK_20260917_081437 -->
## 2026-09-17 08:14 Europe/Paris — webhook Gmail hors campagne

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ae006f096a357:message_added`.
- Message et fil : `1a0ae006f096a357` ; historique fournisseur : `9114764`.
- Expéditeur : `Emplois Glassdoor <noreply@glassdoor.com>`.
- Objet : « Nouveaux emplois pour Paris. Postulez maintenant. ».
- Preuve fournisseur : alerte emploi automatique Glassdoor, classée `CATEGORY_UPDATES` par Gmail, sans lien avec un fil de prospection.
- Classification : `HORS_CAMPAGNE`.
- Déduplication : événement, message, fil et clé `gmail|outside_campaign|1a0ae006f096a357|1a0ae006f096a357` absents avant écriture.
- Aucun lien ouvert, aucune réponse envoyée, aucune séquence arrêtée et aucun compteur de campagne modifié.
- Commit état : `2bdb7257aa23ba4e7d192e11aa56239587f5b821` ; blob : `ede545f75293a88d90396a944366a607bf4347c6`.
- Commit métriques : `ab11e525d89c72f1411d680313ace60455c16387` ; blob : `1629756e2dee2416f876457ca19682f6d3627586`.

<!-- GMAIL_WEBHOOK_20260917_081637 -->
## 2026-09-17 08:16 Europe/Paris — webhook Gmail hors campagne

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ae021b87697b9:message_added`.
- Message et fil : `1a0ae021b87697b9` ; historique fournisseur : `9114868`.
- Expéditeur : `L'auto-école Ornikar <info@conduite.ornikar.com>`.
- Objet : « Ce soir à minuit : fin de l'offre de rentrée⚡️ ».
- Preuve fournisseur : newsletter promotionnelle automatique Ornikar, classée `CATEGORY_PROMOTIONS` par Gmail, sans lien avec un fil de prospection.
- Classification : `HORS_CAMPAGNE`.
- Déduplication : événement, message, fil et clé `gmail|outside_campaign|1a0ae021b87697b9|1a0ae021b87697b9` absents avant écriture.
- Aucun lien ouvert, aucune réponse envoyée, aucune séquence arrêtée et aucun compteur de campagne modifié.
- Commit état : `02d1c16f20bf3adbe54c1a15a158efa9737a1b46` ; blob : `e02253d24667d7c466198e93a9730fe5e415270c`.
- Commit métriques : `9b13b1ccb3fb0e989ef29624f3774e88c20aaee6` ; blob : `f5063db40583ab731b651b75ef0f542fb305fbc6`.


## 2026-09-17 08:39–08:48 — Premiers contacts Data Analyst

- Politique : version 2.0 ; fenêtre de quota 08:20–08:20.
- Modèle : `templates/message_motivation.md`, version finale validée le 16 septembre 2026.
- Objet exact : « Candidature spontanée – Data Analyst – Yann-Emmanuel BROU ».
- Résultat : 25 emails initiaux Gmail `SENT_CONFIRMED`, 0 Outlook, avec CV validé vérifié dans chaque message.
- Répartition : 3 adresses Email 1 et 22 adresses Email 2 utilisées comme adresse primaire lorsque Email 1 était vide ; aucun fallback Email 2 déclenché en attente.
- Contacts : BANK-011, BANK-012, BANK-112, BANK-115, BANK-206, BANK-210, BANK-213, BANK-218, BANK-220, BANK-223, BANK-225, BANK-226, BANK-227, BANK-229, BANK-230, BANK-232, BANK-233, BANK-235, BANK-240, BANK-243, BANK-173, BANK-175, BANK-189, BANK-248, BANK-250.
- Déduplication : GitHub, Gmail et Outlook contrôlés avant chaque réservation ; aucun doublon dans le lot.
- Espacement : minimum 12 secondes après confirmation et persistance du message précédent.
- Réconciliation : BANK-230 avait régressé de `SENT_CONFIRMED` à `RESERVED` après une écriture concurrente ; preuve Gmail Envoyés `1a0ae1c93a6acf67` retrouvée et confirmation restaurée sans renvoi.
- Registre : 500 lignes et 56 colonnes vérifiées directement dans le blob GitHub ; le diagnostic antérieur « registre vide » provenait de la troncature de lecture du connecteur.
- Compteurs initiaux de la fenêtre après clôture : Gmail 25, Outlook 0, combiné 25.


## Gmail — classification consolidée du 17 septembre 2026 à 08:49

Tous les retours ci-dessous sont des DSN fournisseur explicites « adresse introuvable » (550 5.1.0 ou 550 5.1.10). Aucune réponse automatique n’a été envoyée.

| Contact | Adresse | Étape | Effet |
|---|---|---|---|
| BANK-011 | eve@bnpparibas.com | Email 1 | Email 1 invalidé ; Email 2 en revue faute de nom de famille vérifié ; LinkedIn maintenu en attente |
| BANK-012 | filipe.oliveira@bnpparibas.com | Email 1 | Email 1 invalidé ; variante composée Email 2 préparée, en revue avant envoi |
| BANK-115 | essi.king@natixis.com | Email 2 | Séquence multicanal fermée ; réponse humaine LinkedIn préexistante |
| BANK-206 | anouar.kourout@bpce.fr | Email 2 | Séquence email fermée ; LinkedIn déjà engagé, aucune invitation créée |
| BANK-210 | brahim.atmani@bpce.fr | Email 2 | Séquence multicanal fermée ; réponse humaine LinkedIn préexistante |
| BANK-213 | divyanshu.gupta@bpce.fr | Email 2 | Séquence email fermée ; LinkedIn déjà engagé, aucune invitation créée |
| BANK-218 | hajar.nakiri@bpce.fr | Email 2 | Séquence email fermée ; LinkedIn déjà engagé, aucune invitation créée |
| BANK-220 | jean.yves-eboua@bpce.fr | Email 2 | Séquence email fermée ; ajouté à la file LinkedIn avec vérification de profil requise |
| BANK-223 | joel.todomey-koukpaki@bpce.fr | Email 2 | Séquence email fermée ; ajouté à la file LinkedIn avec vérification de profil requise |
| BANK-225 | julien.lebsir@bpce.fr | Email 2 | Séquence email fermée ; ajouté à la file LinkedIn avec vérification de profil requise |
| BANK-226 | karima.t@bpce.fr | Email 2 | Séquence email fermée ; ajouté à la file LinkedIn avec vérification de profil requise |
| BANK-227 | laura.amram@bpce.fr | Email 2 | Séquence email fermée ; ajouté à la file LinkedIn avec vérification de profil requise |
| BANK-229 | marine.langlois@bpce.fr | Email 2 | Séquence email fermée ; ajouté à la file LinkedIn avec vérification de profil requise |
| BANK-230 | nicolas.delin@bpce.fr | Email 2 | Envoi réconcilié dans Gmail, séquence email fermée ; ajouté à la file LinkedIn |
| BANK-232 | norden.dafir@bpce.fr | Email 2 | Séquence email fermée ; ajouté à la file LinkedIn avec vérification de profil requise |
| BANK-233 | patrick.phengsy@bpce.fr | Email 2 | Séquence email fermée ; ajouté à la file LinkedIn avec vérification de profil requise |
| BANK-235 | sonia.imrek@bpce.fr | Email 2 | Séquence email fermée ; LinkedIn déjà engagé, aucune invitation créée |
| BANK-243 | yamina.bruneau@bpce.fr | Email 2 | Séquence email fermée ; ajouté à la file LinkedIn avec vérification de profil requise |
| BANK-173 | mehdi.quarmochi@natixis.com | Email 2 | Séquence email fermée ; LinkedIn déjà engagé, aucune invitation créée |
| BANK-248 | anass.barrahhou@bpce.fr | Email 2 | Séquence email fermée ; ajouté à la file LinkedIn avec vérification de profil requise |
| BANK-250 | aymeric.lucas@bpce.fr | Email 2 | Séquence email fermée ; ajouté à la file LinkedIn avec vérification de profil requise |

Hors campagne : 1a0ae1cf21ac587e (Liberty Webi) et 1a0ae1db761ade88 (CV-Library), sans effet de séquence.

Incident 2026-09-17|gmail|BANK-115-BANK-210|initial_send_after_linkedin_human_reply : le lot initial a envoyé un email à BANK-115 et BANK-210 alors que leurs réponses humaines LinkedIn imposaient déjà un arrêt multicanal. Les envois ont rebondi ; des marqueurs terminaux tous canaux ont été persistés et aucune nouvelle action externe n’a été déclenchée.

<!-- GMAIL_WEBHOOK_20260917_093113 -->
## 2026-09-17 09:31 — Classification Gmail hors campagne

- Message : `1a0ae469c3f451fa` ; fil : `1a0ae469c3f451fa` ; historique fournisseur : `9116719`.
- Expéditeur : Journal du Net <actualite@ga.journaldunet.com>.
- Objet : « Claude le destructeur, AIO & AI Mode vs éditeurs, Réussir sa Série A, Pubs créées par IA, Supply chain... ».
- Classification : `HORS_CAMPAGNE` — newsletter automatique sans identité ni fil lié à la campagne bancaire.
- Déduplication : clé `gmail|outside_campaign|1a0ae469c3f451fa|1a0ae469c3f451fa` absente avant insertion.
- Effet : aucun arrêt ou démarrage de séquence ; aucun email, message LinkedIn ou invitation envoyé.

<!-- GMAIL_WEBHOOK_20260917_093320_EMAIL2_BOUNCES_BANK011_012 -->
## 2026-09-17 09:32–09:33 — Rebonds permanents Email 2 BANK-011 et BANK-012

| Contact | Adresse Email 2 | Message de rebond | Preuve | Effet |
|---|---|---|---|---|
| BANK-011 — Marie-Eve Lamartinière | marie-eve.lamartiniere@bnpparibas.com | `1a0ae47cbeb10f61` | `550 5.1.0 Address rejected` | Email 2 invalidé, séquence email fermée, ajout à la file LinkedIn avec vérification de profil requise |
| BANK-012 — Filipe De Oliveira | filipe.de-oliveira@bnpparibas.com | `1a0ae4898c2bf007` | `550 5.1.0 Address rejected` | Email 2 invalidé, séquence email fermée, LinkedIn déjà engagé ; aucune invitation dupliquée |

- Déduplication : messages, fils, contacts et clés d’idempotence contrôlés avant écriture.
- Registre CSV actualisé : Email 1 et Email 2 marqués invalides pour les deux contacts.
- Aucune réponse automatique ni autre action externe envoyée.


### GMAIL_WEBHOOK_20260917_094202_BATCH7

- Horodatage : 2026-09-17T09:42:02+02:00
- Messages : 1a0ae4cd460dce8e, 1a0ae4d0dbb0bb58, 1a0ae4d4e9f4e7e1, 1a0ae4d9608328f3, 1a0ae4e71c0f5897, 1a0ae4ff0ad6504f, 1a0ae503cc7d0606
- Rebonds 550 5.1.0 : BANK-413 (davina.von-buch@socgen.com); BANK-415 (djamel.s@socgen.com); BANK-421 (francis.w@socgen.com); BANK-439 (typhen.ndoungou@socgen.com); BANK-253 (catherine.guedon@bpce.fr); BANK-254 (christian.noumsi@bpce.fr).
- Effet : Email 2 invalidé, séquence email fermée, file LinkedIn ouverte sans action externe.
- Notification GitHub 1a0ae4cd460dce8e classée hors campagne; incident manuel enregistré pour le run 35195437388.
- Déduplication : contact_id, message_id, thread_id et clé d’idempotence vérifiés avant écriture.


<!-- FINISH_INITIAL_CONTACTS_20260917_0930 -->
## 2026-09-17 09:30–09:45 — Session de finalisation des premiers contacts

- Politique canonique 2.0, état, registre CSV, modèle final du 16 septembre et plafonds relus sur `main` avant toute action.
- Réconciliation initiale : 25 Gmail, 0 Outlook dans la fenêtre 08:20–08:20.
- Replis Email 2 prioritaires confirmés : BANK-011 et BANK-012, dans de nouveaux fils, avec reprise exacte du contenu et du CV du premier contact.
- Nouveaux contacts confirmés : 23, avec l’objet exact `Candidature spontanée – Data Analyst – Yann-Emmanuel BROU`, le modèle final validé et le CV correspondant.
- Chaque action a suivi : contrôle Gmail et Outlook, réservation individuelle persistée, envoi, lecture du message dans Envoyés, vérification du destinataire, de l’objet et de la pièce jointe, puis persistance GitHub avant le suivant.
- Espacement minimal de 12 secondes respecté après confirmation et persistance.
- Bilan fournisseur final : 50 Gmail, 0 Outlook, 50 combinés ; 50/50 messages Gmail possèdent une pièce jointe validée.
- Composition de la fenêtre : 15 Email 1, 33 Email 2 primaires et 2 replis Email 2.
- Contacts uniques approchés : 469 ; contacts restant à approcher : 31.
- Arrêt : plafond Gmail de 50 atteint ; aucun dépassement du plafond combiné.

| Contact | Destinataire | Source | Message Gmail |
|---|---|---|---|
| BANK-011 | marie-eve.lamartiniere@bnpparibas.com | Repli Email 2 | `1a0ae47bcfc305da` |
| BANK-012 | filipe.de-oliveira@bnpparibas.com | Repli Email 2 | `1a0ae488de8a1ca1` |
| BANK-302 | adja.sy-lam@credit-agricole-sa.fr | Email 2 primaire | `1a0ae4cb844cbb0b` |
| BANK-413 | davina.von-buch@socgen.com | Email 2 primaire | `1a0ae4cfe9cae452` |
| BANK-415 | djamel.s@socgen.com | Email 2 primaire | `1a0ae4d40e123d9f` |
| BANK-421 | francis.w@socgen.com | Email 2 primaire | `1a0ae4d89a64f927` |
| BANK-424 | hugo.ferre@socgen.com | Email 2 primaire | `1a0ae4dd3cccc168` |
| BANK-436 | romain.hertzog@socgen.com | Email 2 primaire | `1a0ae4e1fce55f99` |
| BANK-439 | typhen.ndoungou@socgen.com | Email 2 primaire | `1a0ae4e6469b00e5` |
| BANK-444 | xavier.chen@socgen.com | Email 2 primaire | `1a0ae4eabf2b9be5` |
| BANK-445 | xavier.lambillotte@socgen.com | Email 1 | `1a0ae4eef9eb0d88` |
| BANK-251 | bakari.bidanessy@bpce.fr | Email 1 | `1a0ae4f59dcb4a29` |
| BANK-252 | camille.coustal@bpce.fr | Email 1 | `1a0ae4f9f78b5720` |
| BANK-253 | catherine.guedon@bpce.fr | Email 2 primaire | `1a0ae4fe7d861a33` |
| BANK-254 | christian.noumsi@bpce.fr | Email 2 primaire | `1a0ae502db1d526c` |
| BANK-255 | dimitri.ghattas@bpce.fr | Email 1 | `1a0ae5075a5cd69b` |
| BANK-256 | emmanuel.hessemann@bpce.fr | Email 1 | `1a0ae50b996875df` |
| BANK-257 | fabien.andre@bpce.fr | Email 1 | `1a0ae50fea288edf` |
| BANK-258 | fabrice.remondelli@bpce.fr | Email 1 | `1a0ae5147c764fe5` |
| BANK-259 | farid.diaf@bpce.fr | Email 2 primaire | `1a0ae518d70c6cfe` |
| BANK-260 | faycel.cheurfa@bpce.fr | Email 1 | `1a0ae51d46d6359c` |
| BANK-261 | frederic.debats@bpce.fr | Email 1 | `1a0ae521dabf0aa9` |
| BANK-262 | frederic.virot@bpce.fr | Email 1 | `1a0ae52609701bb8` |
| BANK-263 | guillaume.godart@bpce.fr | Email 1 | `1a0ae52a918e3094` |
| BANK-264 | hajar.elkhalifi@bpce.fr | Email 1 | `1a0ae52f58cbc686` |


### GMAIL_WEBHOOK_20260917_094416_BATCH2

- Horodatage : 2026-09-17T09:44:16+02:00
- Messages : 1a0ae51a0ee8ee16, 1a0ae51c673d470e
- Preuves fournisseur : BANK-259 — 550 5.1.0 Address rejected; BANK-302 — 554 5.7.1 Recipient address rejected: Access denied; permanent fatal error.
- Effet : Email 2 invalidé, séquence email fermée, file LinkedIn ouverte sans action externe.
- Déduplication contact_id/message_id/thread_id/idempotence vérifiée avant écriture.


### GMAIL_WEBHOOK_20260917_094621_SYNC_ALERT

- Horodatage : 2026-09-17T09:46:21+02:00
- Message Gmail : 1a0ae53d4a701783
- Classification : HORS_CAMPAGNE (notification GitHub Actions).
- Incident : github_actions|sync-csv-to-xlsx|run_35196072747; correction manuelle requise.
- Action externe : aucune.


### GMAIL_WEBHOOK_20260917_094709_SYNC_ALERT

- Horodatage : 2026-09-17T09:47:09+02:00
- Message Gmail : 1a0ae55367fb6bf5
- Classification : HORS_CAMPAGNE (notification GitHub Actions).
- Incident : github_actions|sync-csv-to-xlsx|run_35196210121; correction manuelle requise.
- Action externe : aucune.


### GMAIL_WEBHOOK_20260917_095012_OUTSIDE

- Horodatage : 2026-09-17T09:50:12+02:00
- Message Gmail : 1a0ae580977d0b76
- Classification : HORS_CAMPAGNE.
- Motif : reçu Bolt personnel automatique, sans lien avec la campagne bancaire.
- Action externe : aucune.


### LINKEDIN_CONTROL_20260917_100544

- Horodatage : 2026-09-17T10:05:44+02:00
- Session LinkedIn authentifiée : oui ; aucun CAPTCHA ni avertissement de plateforme.
- Réponses humaines nouvelles : 0 ; acceptations de campagne nouvelles : 0.
- Les quatre fils exacts de BANK-206 (Anouar KOUROUT), BANK-213 (Divyanshu Gupta), BANK-175 (Mohamed YAKOUBOU) et BANK-235 (Sonia IMREK) contiennent uniquement le message initial ; aucune réponse humaine ni FU1 existante.
- Les quatre FU1 sont dues et préparées avec leurs clés d’idempotence existantes.
- File d’invitations dédupliquée : 12 profils restent prêts sans note — BANK-077, 295, 314, 331, 336, 337, 343, 352, 356, 358, 362 et 372.
- Invitations déjà en attente, exclues du lot : BANK-089, BANK-114 et BANK-120.
- Action externe : aucune. Le lot est en statut READY_AWAITING_ACTION_TIME_CONFIRMATION, conformément à la protection fournisseur imposant une confirmation immédiatement avant toute communication LinkedIn.
- État persistant : config/campaign_runtime_state.json mis à jour dans le commit da75994eef6cd9b64010cdd41eb418871da78ec7.


### GMAIL_WEBHOOK_20260917_104017_GUESS_OUTSIDE

- Horodatage : 2026-09-17T10:40:17+02:00
- Message Gmail : 1a0ae85d4b6eb4cf ; fil : 1a0ae85d4b6eb4cf ; historique fournisseur : 9118210.
- Expéditeur : GUESS <newsletter@official.guess.eu> ; objet : `-80€ spécialement pour vous`.
- Classification : HORS_CAMPAGNE — newsletter promotionnelle automatique sans lien avec la campagne bancaire.
- Preuve Gmail : label `Campagne/Hors campagne` appliqué et message marqué comme lu.
- Effet sur les séquences, la file LinkedIn et les quotas : aucun.
- Déduplication : message_id, thread_id, event_id et clé `gmail|outside_campaign|1a0ae85d4b6eb4cf|1a0ae85d4b6eb4cf` vérifiés.


<!-- FINISH_INITIAL_CONTACTS_20260917_1030 -->
## 2026-09-17 10:30–10:51 — Session de finalisation des premiers contacts Outlook

- Sources relues avant action : politique 2.0, état, registre CSV, modèle final du 16 septembre et plafonds sur `main`.
- Réconciliation d’ouverture : 50 emails initiaux Gmail, 0 Outlook, 50 combinés ; aucun repli Email 2 admissible en attente.
- Incident BANK-265 : une première recherche Outlook a renvoyé zéro résultat ; après l’envoi, l’inventaire exhaustif a retrouvé deux messages antérieurs du 16 septembre. Le nouveau message `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpwRAAAA` est tracé comme copie dupliquée, exclue des contacts uniques et du quota initial.
- Mesure corrective : arrêt immédiat, puis inventaire complet de 312 messages Outlook et 267 messages Gmail avant reprise.
- Nouveaux contacts uniques confirmés : **25** — BANK-371, BANK-373, BANK-374, BANK-377, BANK-378, BANK-379, BANK-380, BANK-381, BANK-382, BANK-383, BANK-385, BANK-386, BANK-387, BANK-388, BANK-389, BANK-390, BANK-391, BANK-392, BANK-393, BANK-394, BANK-395, BANK-396, BANK-397, BANK-398, BANK-399.
- Répartition : **21 Email 1** et **4 Email 2 primaires**.
- Pour chaque nouveau contact : absence d’historique fournisseur confirmée, verrou individuel persisté, envoi Outlook, contrôle du message dans Envoyés, vérification du nom exact du CV, puis persistance avant le suivant.
- Espacement minimal de 12 secondes respecté.
- Réconciliation finale : 50 Gmail + 25 Outlook = **75 emails initiaux uniques** ; 76 copies fournisseur en comptant la copie BANK-265.
- Tous les 26 messages Outlook au nouvel objet possèdent une pièce jointe.
- Contacts uniques approchés : **494** ; contacts restant à approcher : **6**.

### GMAIL_WEBHOOK_20260917_110406_LEHIBOU_OUTSIDE
- Horodatage : 2026-09-17T11:04:06+02:00
- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ae9a6b380bfc9:message_added`
- Message / fil / history : `1a0ae9a6b380bfc9` / `1a0ae9a6b380bfc9` / `9118364`
- Expéditeur : LeHibou 🦉 <p.totain@lehibou.com>
- Objet : Votre invitation personnelle à notre prochain Afterwork en compagnie de nos partenaires
- Classification : `HORS_CAMPAGNE` — invitation marketing automatisée à un afterwork partenaires, sans lien avec la campagne bancaire.
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué et message marqué comme lu.
- Effet séquence : aucun ; aucune réponse, relance, invalidation d’adresse ou mise en file LinkedIn.
- Clé d’idempotence : `gmail|outside_campaign|1a0ae9a6b380bfc9|1a0ae9a6b380bfc9`.

### GMAIL_WEBHOOK_20260917_110203_LEXIS_OUTSIDE
- Horodatage : 2026-09-17T11:02:03+02:00
- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0ae99b5501d01c:message_added`
- Message / fil / history : `1a0ae99b5501d01c` / `1a0ae99b5501d01c` / `9118344`
- Expéditeur : LexisNexis <information@communication.b2b-actualites.com>
- Objet : Professionnels du droit : découvrez l’IA juridique qui va plus loin que la recherche
- Classification : `HORS_CAMPAGNE` — newsletter commerciale sans lien avec la campagne bancaire.
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué et message marqué comme lu.
- Effet séquence : aucun.
- Clé d’idempotence : `gmail|outside_campaign|1a0ae99b5501d01c|1a0ae99b5501d01c`.

### GMAIL_WEBHOOK_20260917_112622_UBEREATS_OUTSIDE
- Horodatage : 2026-09-17T11:26:22+02:00
- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0aeaff6f16ed84:message_added`
- Message / fil / history : `1a0aeaff6f16ed84` / `1a0aeaff6f16ed84` / `9118489`
- Expéditeur : Uber Eats <uber@uber.com>
- Objet : Yann-emmanuel, you’ve got deals waiting
- Classification : `HORS_CAMPAGNE` — message promotionnel Uber Eats sans lien avec la campagne bancaire.
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué et message marqué comme lu.
- Effet séquence : aucun ; aucune réponse, relance, invalidation d’adresse ou mise en file LinkedIn.
- Clé d’idempotence : `gmail|outside_campaign|1a0aeaff6f16ed84|1a0aeaff6f16ed84`.

### GMAIL_WEBHOOK_20260917_113415_USBANK_OUTSIDE
- Horodatage : 2026-09-17T11:34:15+02:00
- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0aeb7272826770:message_added`
- Message / fil / history : `1a0aeb7272826770` / `1a0aeb7272826770` / `9118594`
- Expéditeur : U.S. Bank <opportunities@careeralerts.usbank.com>
- Objet : Hiring: Underwriters, analysts and lending professionals
- Classification : `HORS_CAMPAGNE` — alerte générique de recrutement américaine, sans lien avec la campagne bancaire française.
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué et message marqué comme lu.
- Effet séquence : aucun ; aucune réponse, relance, invalidation d’adresse ou mise en file LinkedIn.
- Clé d’idempotence : `gmail|outside_campaign|1a0aeb7272826770|1a0aeb7272826770`.



<!-- OUTLOOK_RECONCILIATION_20260917_1140 -->
## 2026-09-17 11:40 — Réconciliation des retours Outlook

- 12 rebonds permanents Email 1 : BANK-373, 374, 377, 379, 381, 382, 385, 387, 391, 392, 397 et 398.
- 3 rebonds permanents Email 2 : BANK-386, 394 et 399 ; séquences email closes, LinkedIn autorisé sans action automatique.
- 1 rejet 554 5.7.1 Access denied : BANK-380, classé indéterminé sans invalidation ni transition LinkedIn.
- 9 Email 2 dérivés sans ambiguïté et réservables ; BANK-374, 377 et 391 placés en revue requise.
- BANK-378 : absence automatique sans date, suspension cinq jours ouvrés ; redirection automatique non suivie.
- Compteurs initiaux inchangés : les rebonds restent des transmissions fournisseur.


<!-- EMAIL2_FALLBACK_BANK-373_20260917 -->
- BANK-373 : Email 2 melikakhelil@ca-cib.com envoyé via Outlook, nouveau fil AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpwrAAAA, contenu et CV CV_Yann_Emmanuel_Brou_Business_Analyst_Finance_Risques.pdf repris à l’identique ; preuve Envoyés et pièce jointe confirmées.


<!-- EMAIL2_FALLBACK_BANK-379_20260917 -->
- BANK-379 : Email 2 nakanicamara@ca-cib.com envoyé via Outlook, nouveau fil AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpwsAAAA, contenu et CV CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf repris à l’identique ; preuve Envoyés et pièce jointe confirmées.


<!-- EMAIL2_FALLBACK_BANK-381_20260917 -->
- BANK-381 : Email 2 omayma.ben-aboubou@ca-cib.com envoyé via Outlook, nouveau fil AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpwtAAAA, contenu et CV CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf repris à l’identique ; preuve Envoyés et pièce jointe confirmées.


<!-- GMAIL_WEBHOOK_20260917_114631_OUTSIDE_AND_SYNC_FAILURES -->
## Gmail — événements hors campagne et blocage CSV → Excel — 2026-09-17T11:46:31+02:00

- Événements classés : 6, tous `HORS_CAMPAGNE` ; aucune réponse humaine, absence automatique ou rebond de contact.
- Messages promotionnels : Tiege Hanley `1a0aec06e850e9ec` et Momentum `1a0aec1f562e2c1b`.
- Alertes GitHub Actions : `1a0aebf395cb0584`, `1a0aec08d1bc859a`, `1a0aec20784052df` et `1a0aec2747a6fbc2`.
- Runs vérifiés : [35206544648](https://github.com/yanx2014/Bank_Job_Reaseach/actions/runs/35206544648), [35206682286](https://github.com/yanx2014/Bank_Job_Reaseach/actions/runs/35206682286), [35206824971](https://github.com/yanx2014/Bank_Job_Reaseach/actions/runs/35206824971) et [35206873849](https://github.com/yanx2014/Bank_Job_Reaseach/actions/runs/35206873849).
- Cause identique confirmée dans chaque journal : `ValueError: ID 1: corps de 10 mots, attendu entre 90 et 120`.
- Impact : synchronisation CSV → Excel, validation et génération ignorées ; aucun message de campagne déclenché par ces alertes.
- Actions Gmail confirmées : libellé `Campagne/Hors campagne` appliqué et état lu sur les six messages.
- Effet sur les séquences, quotas et file LinkedIn : aucun.
- Incident maintenu `OPEN` et `manual_action_required=true` pour chaque run ; déduplication par `message_id`, `thread_id` et `github_actions|sync-csv-to-xlsx|run_<id>`.


### 2026-09-17T09:48:43Z — BANK-382 — EMAIL2_FALLBACK SENT_CONFIRMED
- Destinataire: `paulinkamhoua@ca-cib.com`
- Fournisseur: Outlook; message: `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpwuAAAA`
- Pièce jointe vérifiée: `CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf`
- Contenu et CV repris à l'identique du premier contact Email 1.


### 2026-09-17T09:49:18Z — BANK-385 — EMAIL2_FALLBACK SENT_CONFIRMED
- Destinataire: `raphaelsamama@ca-cib.com`
- Fournisseur: Outlook; message: `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpwvAAAA`
- Pièce jointe vérifiée: `CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf`
- Contenu et CV repris à l'identique du premier contact Email 1.


### 2026-09-17T09:49:52Z — BANK-387 — EMAIL2_FALLBACK SENT_CONFIRMED
- Destinataire: `rihab.bakkali-kasmi@ca-cib.com`
- Fournisseur: Outlook; message: `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpwwAAAA`
- Pièce jointe vérifiée: `CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf`
- Contenu et CV repris à l'identique du premier contact Email 1.


<!-- GMAIL_WEBHOOK_20260917_114942_SYNC_FAILURE -->
## Gmail — nouvelle alerte d’échec CSV → Excel — 2026-09-17T11:49:42+02:00

- Message `1a0aec550820d091`, fil `1a0aec550820d091`, history `9119122` ; classification `HORS_CAMPAGNE`.
- Run [35207155601](https://github.com/yanx2014/Bank_Job_Reaseach/actions/runs/35207155601), commit `a25108fff03b334584d30a1253afd4722514f4e4`.
- Cause confirmée : `ValueError: ID 1: corps de 10 mots, attendu entre 90 et 120`.
- Synchronisation CSV → Excel, validation et génération ignorées.
- Gmail : libellé `Campagne/Hors campagne` appliqué et message marqué comme lu.
- Aucun effet sur une séquence, un quota ou la file LinkedIn ; aucune réponse envoyée.


### 2026-09-17T09:50:57Z — BANK-392 — EMAIL2_FALLBACK SENT_CONFIRMED (réconcilié)
- Destinataire: `stephanie.salvin@ca-cib.com`
- Fournisseur: Outlook; message: `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpwxAAAA`
- Pièce jointe vérifiée: `CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf`
- Confirmation obtenue par réconciliation immédiate d’Envoyés; aucun renvoi.


<!-- GMAIL_WEBHOOK_20260917_115137_SYNC_FAILURE -->
## Gmail — sixième alerte d’échec CSV → Excel — 2026-09-17T11:51:37+02:00

- Message `1a0aec5df003f052`, fil `1a0aec5df003f052`, history `9119183` ; classification `HORS_CAMPAGNE`.
- Run [35207208059](https://github.com/yanx2014/Bank_Job_Reaseach/actions/runs/35207208059), commit `c7d77728d52e9f4cac1ae6ba203e0665bd319183`.
- Cause confirmée : `ValueError: ID 1: corps de 10 mots, attendu entre 90 et 120`.
- Synchronisation CSV → Excel, validation et génération ignorées.
- Gmail : libellé `Campagne/Hors campagne` appliqué et message marqué comme lu.
- Aucun effet sur une séquence, un quota ou la file LinkedIn ; aucune réponse envoyée.


<!-- GMAIL_WEBHOOK_20260917_115227_SYNC_FAILURE -->
## Gmail — septième alerte d’échec CSV → Excel — 2026-09-17T11:52:27+02:00

- Message `1a0aec7f1956e726`, fil `1a0aec7f1956e726`, history `9119310` ; classification `HORS_CAMPAGNE`.
- Run [35207405350](https://github.com/yanx2014/Bank_Job_Reaseach/actions/runs/35207405350), commit `aeaf9b56992b09261e893deafea2fab242b1e85d`.
- Cause confirmée : `ValueError: ID 1: corps de 10 mots, attendu entre 90 et 120`.
- Synchronisation CSV → Excel, validation et génération ignorées.
- Gmail : libellé `Campagne/Hors campagne` appliqué et message marqué comme lu.
- Aucun effet sur une séquence, un quota ou la file LinkedIn ; aucune réponse envoyée.


### 2026-09-17T09:52:37Z — BANK-397 — EMAIL2_FALLBACK SENT_CONFIRMED (réconcilié)
- Destinataire: `yannis.bideau@ca-cib.com`
- Message Outlook: `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpwyAAAA`; CV: `CV_Yann_Emmanuel_Brou_Business_Analyst_Finance_Risques.pdf` vérifié.
- Aucun renvoi; verrou reconstruit depuis la preuve exacte Envoyés après écriture concurrente.


### 2026-09-17T09:54:52Z — BANK-398 — EMAIL2_FALLBACK SENT_CONFIRMED
- Destinataire: `youneschiboub@ca-cib.com`
- Outlook: `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BpwzAAAA`; CV vérifié: `CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf`.
- Contenu et CV repris à l'identique du premier contact Email 1.


### 2026-09-17T09:55:00Z — BANK-452 — REVIEW_REQUIRED
- Profil et groupe: Société Générale.
- Adresse Email 1 renseignée: `azzalouati@credit-agricole.net`.
- Action externe bloquée pour incohérence d’identité; aucun envoi.


<!-- GMAIL_WEBHOOK_20260917_115445_SYNC_FAILURE -->
## Gmail — huitième alerte d’échec CSV → Excel — 2026-09-17T11:54:45+02:00

- Message `1a0aeca09390bcc6`, fil `1a0aeca09390bcc6`, history `9119404` ; classification `HORS_CAMPAGNE`.
- Run [35207612873](https://github.com/yanx2014/Bank_Job_Reaseach/actions/runs/35207612873), commit `484e73b2730d28b9aa767ff26410429fdf7d822e`.
- Cause confirmée : `ValueError: ID 1: corps de 10 mots, attendu entre 90 et 120`.
- Synchronisation CSV → Excel, validation et génération ignorées.
- Gmail : libellé `Campagne/Hors campagne` appliqué et message marqué comme lu.
- Aucun effet sur une séquence, un quota ou la file LinkedIn ; aucune réponse envoyée.


<!-- GMAIL_WEBHOOK_20260917_115646_SYNC_FAILURE -->
## Gmail — neuvième alerte d’échec CSV → Excel — 2026-09-17T11:56:46+02:00

- Message `1a0aecb112b12d9c`, history `9119498`, classification `HORS_CAMPAGNE`.
- Run [35207718340](https://github.com/yanx2014/Bank_Job_Reaseach/actions/runs/35207718340), commit `a288abf2e95e2935661a054b729d7149d714e6a6`.
- Cause : `ValueError: ID 1: corps de 10 mots, attendu entre 90 et 120`.
- Gmail étiqueté hors campagne et marqué comme lu ; aucun effet sur les séquences, quotas ou LinkedIn.


### 2026-09-17T09:57:55.258Z — BANK-446 — OUTLOOK PROVIDER_RESULT_UNKNOWN
- Destinataire: `bakhti@societegenerale.fr`.
- L’appel d’envoi s’est terminé, mais le message est absent d’Envoyés après les deux contrôles autorisés.
- Verrou conservé; aucun renvoi; aucune confirmation SENT_CONFIRMED; quota inchangé; exécution arrêtée.


<!-- GMAIL_WEBHOOK_20260917_115658_SYNC_FAILURE -->
## Gmail — dixième alerte d’échec CSV → Excel — 2026-09-17T11:56:58+02:00

- Message `1a0aecc15aa2ebf4`, history `9119559`, classification `HORS_CAMPAGNE`.
- Run [35207799738](https://github.com/yanx2014/Bank_Job_Reaseach/actions/runs/35207799738), commit `373c3b278bb572d43eed95f3f09ef9adca98cd54`.
- Cause : `ValueError: ID 1: corps de 10 mots, attendu entre 90 et 120`.
- Gmail étiqueté hors campagne et marqué comme lu ; aucun effet sur les séquences, quotas ou LinkedIn.


<!-- GMAIL_WEBHOOK_20260917_115859_SYNC_FAILURE -->
## Gmail — onzième alerte d’échec CSV → Excel — 2026-09-17T11:58:59+02:00

- Message `1a0aecdc7ec9212a`, history `9119686`, classification `HORS_CAMPAGNE`.
- Run [35207965930](https://github.com/yanx2014/Bank_Job_Reaseach/actions/runs/35207965930), commit `e145f4911180aa98bf170438d2ab0f4f8bca2134`.
- Cause : `ValueError: ID 1: corps de 10 mots, attendu entre 90 et 120`.
- Gmail étiqueté hors campagne et marqué comme lu ; aucun effet sur les séquences, quotas ou LinkedIn.


<!-- GMAIL_WEBHOOK_20260917_120139_SYNC_FAILURE -->
## Gmail — douzième alerte d’échec CSV → Excel — 2026-09-17T12:01:39+02:00

- Message `1a0aed044955b22f`, history `9119780`, classification `HORS_CAMPAGNE`.
- Run [35208219227](https://github.com/yanx2014/Bank_Job_Reaseach/actions/runs/35208219227), commit `8280b6e9f549533db170672d69b47d0cc7bce7cc`.
- Cause : `ValueError: ID 1: corps de 10 mots, attendu entre 90 et 120`.
- Synchronisation CSV → Excel, validation et génération ignorées.
- Gmail étiqueté hors campagne et marqué comme lu ; aucun effet sur les séquences, quotas ou LinkedIn.


<!-- GMAIL_WEBHOOK_20260917_120456_OUTSIDE -->
## Gmail — newsletter hors campagne — 2026-09-17T12:04:56+02:00

- Message `1a0aed3576849d48`, fil `1a0aed3576849d48`, history `9119874` ; classification `HORS_CAMPAGNE`.
- Expéditeur : `Arnold Schwarzenegger <updates@schwarzenegger.com>` ; objet : `the search for the muscle-building gene`.
- Newsletter de fitness et nutrition sans lien avec la campagne bancaire.
- Gmail : libellé `Campagne/Hors campagne` appliqué et message marqué comme lu.
- Aucun effet sur une séquence, un quota ou la file LinkedIn ; aucune réponse envoyée.


## Contrôle LinkedIn — 2026-09-17T12:14:44+02:00

<!-- LINKEDIN_CONTROL_20260917_121444 -->

- Politique, état et modèles relus sur `main` avant contrôle ; session LinkedIn authentifiée.
- Réponses humaines : aucune nouvelle réponse de campagne. Acceptations : aucune nouvelle acceptation nécessitant un premier message ; les connexions de campagne les plus récentes ont déjà un message initial confirmé.
- FU1 vérifiées dans leurs fils exacts, sans réponse humaine ni relance déjà envoyée : BANK-206 — Anouar KOUROUT ; BANK-213 — Divyanshu Gupta ; BANK-175 — Mohamed YAKOUBOU ; BANK-235 — Sonia IMREK.
- Invitations sans note vérifiées sur les profils exacts après échec permanent Email 1 puis Email 2 : BANK-398 — Younes CHIBOUB ; BANK-397 — Yannis BIDEAU ; BANK-392 — Stéphanie SALVIN ; BANK-387 — Rihab BAKKALI KASMI ; BANK-385 — Raphael Samama ; BANK-382 — Paulin kamhoua ; BANK-381 — Omayma BEN ABOUBOU ; BANK-379 — Nakani CAMARA ; BANK-373 — Melika KHELIL ; BANK-386 — Ricardo H. ; BANK-394 — Vanessa FONSECA ; BANK-399 — Zakaria El Jedoui.
- Preuve fournisseur : l’action « Se connecter » est disponible directement ou dans le menu « Plus » pour les 12 profils ; aucun état « En attente » et aucune relation de premier niveau n’ont été observés.
- Aucun texte saisi, aucune relance envoyée et aucune invitation envoyée. L’action représentative exige une confirmation au moment de l’envoi ; statut : `READY_AWAITING_ACTION_TIME_CONFIRMATION`.


## Événement Gmail — 2026-09-17T12:37:30+02:00

<!-- GMAIL_EVENT_20260917_123730_1a0aef1216d7dd24 -->

- Compte vérifié : `yannebrou@gmail.com`.
- Message Gmail `1a0aef1216d7dd24`, fil `1a0aef1216d7dd24`, history ID `9120458` ; expéditeur Equimmox `hello@equimmox.com` ; objet « Quels sont les meilleurs investissements immobiliers en 2026 ? ».
- Classification : `HORS_CAMPAGNE`. Motif : newsletter promotionnelle automatique sur l’investissement immobilier, sans relation avec les contacts ou séquences de la campagne bancaire.
- Déduplication : clé `gmail|outside_campaign|1a0aef1216d7dd24|1a0aef1216d7dd24`, absente avant traitement.
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué et libellé `UNREAD` retiré. Aucun message envoyé, aucune séquence arrêtée ou créée, aucune file LinkedIn modifiée.


## Événement Gmail — 2026-09-17T12:46:41+02:00

<!-- GMAIL_EVENT_20260917_124641_1a0aef98ad06a803 -->

- Compte vérifié : `yannebrou@gmail.com`.
- Message Gmail `1a0aef98ad06a803`, fil `1a0aef98ad06a803`, history ID `9120559` ; expéditeur Fnac Spectacles `newsletter@newsletter.fnacspectacles.com` ; objet « Paris vous réserve des sorties mémorables ! ».
- Classification : `HORS_CAMPAGNE`. Motif : newsletter promotionnelle automatique sur des sorties culturelles, sans relation avec les contacts ou séquences de la campagne bancaire.
- Déduplication : clé `gmail|outside_campaign|1a0aef98ad06a803|1a0aef98ad06a803`, absente avant traitement.
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué et libellé `UNREAD` retiré. Aucun message envoyé, aucune séquence arrêtée ou créée, aucune file LinkedIn modifiée.


## Événement Gmail — 2026-09-17T12:56:19+02:00

<!-- GMAIL_EVENT_20260917_125619_1a0af0244e84e5e6 -->

- Compte vérifié : `yannebrou@gmail.com`.
- Message Gmail `1a0af0244e84e5e6`, fil `1a0af0244e84e5e6`, history ID `9121145` ; expéditeur AlloVoisins Pro `info@allovoisins.com` ; objet relatif à une demande de ménage à Marly-le-Roi.
- Classification : `HORS_CAMPAGNE`. Motif : alerte automatique de services entre particuliers, sans relation avec les contacts ou séquences de la campagne bancaire.
- Déduplication : clé `gmail|outside_campaign|1a0af0244e84e5e6|1a0af0244e84e5e6`, absente avant traitement.
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué et libellé `UNREAD` retiré. Aucun message envoyé, aucune séquence arrêtée ou créée, aucune file LinkedIn modifiée.


## Événement Gmail — 2026-09-17T12:59:44+02:00

<!-- GMAIL_EVENT_20260917_125944_1a0af0583c926187 -->

- Compte vérifié : `yannebrou@gmail.com`.
- Message Gmail `1a0af0583c926187`, fil `1a0af0583c926187`, history ID `9121187` ; expéditeur Netflix `info@join.netflix.com` ; objet « The Gentlemen Season 2 is now here ».
- Classification : `HORS_CAMPAGNE`. Motif : promotion automatique invitant à reprendre un abonnement Netflix, sans relation avec les contacts ou séquences de la campagne bancaire.
- Déduplication : clé `gmail|outside_campaign|1a0af0583c926187|1a0af0583c926187`, absente avant traitement.
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué et libellé `UNREAD` retiré. Aucun message envoyé, aucune séquence arrêtée ou créée, aucune file LinkedIn modifiée.


## Événement Gmail — 2026-09-17T13:01:46+02:00

<!-- GMAIL_EVENT_20260917_130146_1a0af074c0db178b -->

- Compte vérifié : `yannebrou@gmail.com`.
- Message Gmail `1a0af074c0db178b`, fil `1a0af074c0db178b`, history ID `9121290` ; expéditeur KPRC 2 `kprc2@newsletters.click2houston.com` ; objet relatif à la météo et à un vote fiscal dans le comté de Harris.
- Classification : `HORS_CAMPAGNE`. Motif : newsletter d’actualité locale de Houston, sans relation avec les contacts ou séquences de la campagne bancaire.
- Déduplication : clé `gmail|outside_campaign|1a0af074c0db178b|1a0af074c0db178b`, absente avant traitement.
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué et libellé `UNREAD` retiré. Aucun message envoyé, aucune séquence arrêtée ou créée, aucune file LinkedIn modifiée.


## LINKEDIN_CONTROL_20260917_131452

- Contrôle effectué le 17 septembre 2026 à 13:20 Europe/Paris avec une session LinkedIn authentifiée.
- Messagerie : aucune nouvelle réponse humaine de campagne ; seul un message sponsorisé était non lu.
- Relations récentes : aucune nouvelle acceptation de campagne après le 15 septembre 2026.
- FU1 dues : BANK-206, BANK-213, BANK-175 et BANK-235 restent sans réponse humaine et sans FU1 visible ; aucune relance envoyée pendant ce contrôle.
- Réconciliation des invitations : LinkedIn affiche l’état `En attente` pour BANK-398, BANK-397, BANK-392, BANK-387, BANK-385, BANK-382, BANK-381, BANK-379, BANK-373, BANK-394 et BANK-399. La liste des invitations envoyées expose dix de ces profils avec des temps relatifs de 1 à 5 minutes ; le profil exact de BANK-399 expose aussi `En attente`. L’heure exacte n’a pas été inventée.
- BANK-386 (Ricardo H.) ne possède pas de preuve fournisseur confirmant une invitation envoyée et reste dans la file prête.
- Aucune action externe effectuée par cette exécution planifiée.
- Les quatre FU1 et l’invitation BANK-386 restent en attente d’une confirmation au moment de l’action.
- Persistance d’état : commit `09b08214614796329132b235a9a33d8a471fff16`.


## GMAIL_WEBHOOK_1a0af26b2a7e5613

- Événement observé le 17 septembre 2026 à 13:35:51 Europe/Paris ; classé à 13:36.
- Compte : yannebrou@gmail.com.
- Expéditeur : Spotlight by Semrush <news@team.semrush.com>.
- Objet : « Does AI trust your brand? ».
- Classification : `HORS_CAMPAGNE` (promotion automatique Semrush/Spotlight sans rapport avec la campagne bancaire).
- Action fournisseur confirmée : libellé `Campagne/Hors campagne` appliqué et statut non lu retiré.
- Réponse, rebond, redirection ou modification de séquence : aucune.
- État persistant : commit `a7d436456fcc2abca3b2ceb03cbb0f99a5f9efc6`.


## GMAIL_WEBHOOK_1a0af3030f659ac1

- Événement observé le 17 septembre 2026 à 13:46:13 Europe/Paris ; classé à 13:46.
- Compte : yannebrou@gmail.com.
- Expéditeur : The Guardian <info@editorial.theguardian.com>.
- Objet : « Reminder: Yann e, we will unsubscribe you soon ».
- Classification : `HORS_CAMPAGNE` (notification automatique de désinscription prochaine de newsletters).
- Action fournisseur confirmée : libellé `Campagne/Hors campagne` appliqué et statut non lu retiré.
- Réponse, rebond, redirection ou modification de séquence : aucune.
- État persistant : commit `48c42dd49ce2fb0c4da52869041789f810db2e6b`.


## GMAIL_WEBHOOK_1a0af38e466d66a7

- Événement observé le 17 septembre 2026 à 13:55:46 Europe/Paris ; classé à 13:55.
- Compte : yannebrou@gmail.com.
- Expéditeur : Hellowork notifications <notification@emails.hellowork.com>.
- Objet : « Yann Emmanuel, Finaïa recrute un Data Analyst H/F ».
- Classification : `HORS_CAMPAGNE` (alerte automatique d’offres, sans lien avec un contact ou un fil de prospection bancaire).
- Action fournisseur confirmée : libellé `Campagne/Hors campagne` appliqué et statut non lu retiré.
- Réponse, rebond, redirection ou modification de séquence : aucune.
- État persistant : commit `34356fc7f8d6218a56956007b22df37fcc5137ef`.

## GMAIL_WEBHOOK_1a0af4313cbcc39a

- Événement observé le 17 septembre 2026 à 14:06:51 Europe/Paris ; classé à 14:07.
- Compte : yannebrou@gmail.com.
- Expéditeur : Nicolas Boucher <hello@nicolasboucher.online>.
- Objet : « This CPA almost cried after automating 2 years of Amazon receipts (steal this) ».
- Classification : `HORS_CAMPAGNE` (newsletter promotionnelle automatique sur l’automatisation des rapprochements bancaires avec l’IA, sans lien avec un contact ou un fil de prospection bancaire).
- Déduplication : clé `gmail|outside_campaign|1a0af4313cbcc39a|1a0af4313cbcc39a`, absente avant traitement.
- Action fournisseur confirmée : libellé `Campagne/Hors campagne` appliqué et statut non lu retiré.
- Réponse, rebond, redirection ou modification de séquence : aucune.
- État persistant : commit `733757aa46bda00860b02a5dbde59b269047e88d`.

## GMAIL_WEBHOOK_1a0af441be358ec6

- Événement observé le 17 septembre 2026 à 14:07:58 Europe/Paris ; classé à 14:09.
- Compte : yannebrou@gmail.com.
- Expéditeur : Bolt <france@business-email.bolt.eu>.
- Objet : « 3 reasons to travel for work with Bolt ».
- Classification : `HORS_CAMPAGNE` (promotion automatique pour la création d’un profil professionnel Bolt, sans lien avec un contact ou un fil de prospection bancaire).
- Déduplication : clé `gmail|outside_campaign|1a0af441be358ec6|1a0af441be358ec6`, absente avant traitement.
- Action fournisseur confirmée : libellé `Campagne/Hors campagne` appliqué et statut non lu retiré.
- Réponse, rebond, redirection ou modification de séquence : aucune.
- État persistant : commit `44a9fbb75b6d33a50f384959bc81b63602e61b84`.

## GMAIL_WEBHOOK_1a0af638935454c6

- Événement observé le 17 septembre 2026 à 14:42:19 Europe/Paris ; classé à 14:42.
- Compte : yannebrou@gmail.com.
- Expéditeur : La Poste <laposte@info.laposte.fr>.
- Objet : « Permis, études, budget : aidez votre enfant dans ses projets ».
- Classification : `HORS_CAMPAGNE` (email promotionnel automatique sur des offres et conseils pour accompagner un enfant vers l’autonomie).
- Déduplication : clé `gmail|outside_campaign|1a0af638935454c6|1a0af638935454c6`, absente avant traitement.
- Action fournisseur confirmée : libellé `Campagne/Hors campagne` appliqué et statut non lu retiré.
- Réponse, rebond, redirection ou modification de séquence : aucune.
- État persistant : commit `bb64595a0a3835477b4c519bb968e0747992f7a0`.

## GMAIL_WEBHOOK_1a0af6c419885710

- Événement observé le 17 septembre 2026 à 14:51:54 Europe/Paris ; classé à 14:52.
- Compte : yannebrou@gmail.com.
- Expéditeur : « 𝐋𝐈𝐃𝐋 » <ZfceXEKT@plllchr.us>.
- Objet : « Récupérez votre cadeau LIDL yannebrou !! Silvercrest Air Fryer ».
- Classification : `HORS_CAMPAGNE` (courriel indésirable promotionnel annonçant un faux cadeau Silvercrest, sans lien avec la campagne bancaire).
- Déduplication : clé `gmail|outside_campaign|1a0af6c419885710|1a0af6c419885710`, absente avant traitement.
- Action fournisseur confirmée : libellé `Campagne/Hors campagne` appliqué et statut non lu retiré.
- Réponse, rebond, redirection ou modification de séquence : aucune.
- État persistant : commit `8f1906a0ea15d141b8ebcee8e8a61ea50b3c3185`.

## GMAIL_WEBHOOK_1a0af7ad5ca7e2db

- Événement observé le 17 septembre 2026 à 15:07:47 Europe/Paris ; classé à 15:08.
- Compte : yannebrou@gmail.com.
- Expéditeur : CBS Sports Staff <contact@email.cbssports.com>.
- Objet : « Previewing high-octane Bills-Lions matchup | LSU QB Sam Leavitt doubtful vs. Ole Miss ».
- Classification : `HORS_CAMPAGNE` (newsletter sportive automatique sur des actualités NFL et universitaires, sans lien avec la campagne bancaire).
- Déduplication : clé `gmail|outside_campaign|1a0af7ad5ca7e2db|1a0af7ad5ca7e2db`, absente avant traitement.
- Action fournisseur confirmée : libellé `Campagne/Hors campagne` appliqué et statut non lu retiré.
- Réponse, rebond, redirection ou modification de séquence : aucune.
- État persistant : commit `99fa53f935dba62d3bd64749691bdc8e396f9edb`.

## GMAIL_WEBHOOK_1a0af86ccd701b80

- Événement observé le 17 septembre 2026 à 15:20:49 Europe/Paris ; classé à 15:21.
- Compte : yannebrou@gmail.com.
- Expéditeur : Les investisseurs <newsletter@mail1.les-investisseurs.com>.
- Objet : « Panique crypto : Lucas se frotte les mains… ».
- Classification : `HORS_CAMPAGNE` (newsletter promotionnelle automatique sur une stratégie d’investissement crypto, sans lien avec la campagne bancaire).
- Déduplication : clé `gmail|outside_campaign|1a0af86ccd701b80|1a0af86ccd701b80`, absente avant traitement.
- Action fournisseur confirmée : libellé `Campagne/Hors campagne` appliqué et statut non lu retiré.
- Réponse, rebond, redirection ou modification de séquence : aucune.
- État persistant : commit `759f41e3c477f509d040cdec596026f3ea437162`.
## LINKEDIN_CONTROL_20260917_152537 — contrôle planifié en lecture seule

- Horodatage : 2026-09-17T15:25:37+02:00.
- Politique : v2.0, SHA `127e16946aff0418635e783941a376a7e9e8ede4` ; modèles LinkedIn et refus relus avant contrôle.
- Session : LinkedIn authentifié au nom de Yann-Emmanuel Brou.
- Réponses humaines nouvelles : 0. Refus humain nouveau : 0. Acceptations de campagne nouvelles : 0.
- Messagerie : aucun nouveau retour humain de campagne ; l’unique non-lu visible est sponsorisé.
- Invitations : le profil exact de BANK-386 — Ricardo H. affiche « En attente ». La file préparée du jour est donc entièrement réconciliée à 12 invitations confirmées, sans heure exacte inventée et sans action externe pendant ce contrôle.
- FU1 dues inchangées : BANK-206, BANK-213, BANK-175 et BANK-235. Aucune FU1 envoyée ; validation au moment de l’action toujours requise.
- Résultat : `NO_NEW_REPLY_OR_ACCEPTANCE_FINAL_INVITATION_PROVIDER_CONFIRMED_FOUR_FU1_REMAIN_AWAITING_CONFIRMATION`.
## GMAIL_WEBHOOK_20260917_154116 — message hors campagne

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0af995a2846eb7:message_added`.
- Message / fil : `1a0af995a2846eb7` ; historique fournisseur : `9122320` ; observation : 2026-09-17T13:41:05.569032Z.
- Expéditeur : `"Impôts Gouv" <help@gouvs-noreply.help>` ; objet : `RAPPELS : BROU YANN EMMANUEL – Dispositif d'aide au rouleur, clôture le 30 septembre 2026`.
- Classification : `HORS_CAMPAGNE`. Motif : courriel indésirable usurpant l’administration fiscale, déjà placé dans le spam par Gmail, provenant du domaine non officiel `gouvs-noreply.help`.
- Action Gmail confirmée : étiquette `Campagne/Hors campagne` appliquée et état non lu retiré. Aucun lien ouvert, aucune réponse ni autre action sortante.
- Clé d’idempotence : `gmail|outside_campaign|1a0af995a2846eb7|1a0af995a2846eb7`.
- Effet séquence : `NONE` ; compteurs de campagne inchangés.


<!-- OUTLOOK_RECONCILIATION_20260917_154501_INSEAD -->
## Contrôle Outlook — 17 septembre 2026 à 15 h 45

- Message `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQwAAAAKgGIAO5KxSIw3Hyrzl9l0AAH7BfEDAAAA` classé `HORS_CAMPAGNE`.
- Expéditeur : INSEAD Master in Management <mim.info@info.insead.edu>.
- Objet : « Reminder: Finalise your INSEAD MIM application by 6 October ».
- Nature : rappel marketing automatique relatif au Master in Management de l’INSEAD.
- Effet sur les séquences, les relances et les quotas : aucun.
- Réponse ou autre action externe : aucune.
## GMAIL_WEBHOOK_20260917_160038 — message hors campagne

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0afaafcee38bfd:message_added`.
- Message / fil : `1a0afaafcee38bfd` ; historique fournisseur : `9122351` ; observation : 2026-09-17T14:00:23.329401Z.
- Expéditeur : `GetProspect <support@getprospect.com>` ; objet : `Yann E, let's enrich your CSV file`.
- Classification : `HORS_CAMPAGNE`. Motif : communication promotionnelle automatique relative à l’enrichissement d’un CSV, sans lien avec une réponse ou un rebond de la campagne bancaire.
- Action Gmail confirmée : étiquette `Campagne/Hors campagne` appliquée et état non lu retiré. Aucune réponse envoyée.
- Clé d’idempotence : `gmail|outside_campaign|1a0afaafcee38bfd|1a0afaafcee38bfd`.
- Effet séquence : `NONE` ; compteurs de campagne inchangés.
## GMAIL_WEBHOOK_20260917_160426 — message hors campagne

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0afae7869b3617:message_added`.
- Message / fil : `1a0afae7869b3617` ; historique fournisseur : `9122480` ; observation : 2026-09-17T14:04:09.981899Z.
- Expéditeur : `AlloVoisins Pro <info@allovoisins.com>` ; objet : demande de ménage par Najoua au Vésinet.
- Classification : `HORS_CAMPAGNE`. Motif : alerte automatique sans lien avec une réponse ou un rebond de la campagne bancaire.
- Action Gmail confirmée : étiquette `Campagne/Hors campagne` appliquée et état non lu retiré. Aucune réponse envoyée.
- Clé d’idempotence : `gmail|outside_campaign|1a0afae7869b3617|1a0afae7869b3617`.
- Effet séquence : `NONE` ; compteurs de campagne inchangés.
## GMAIL_WEBHOOK_20260917_161656 — message hors campagne

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0afb9ffb1981bd:message_added`.
- Message / fil : `1a0afb9ffb1981bd` ; historique fournisseur : `9122513` ; observation : 2026-09-17T14:16:45.278610Z.
- Expéditeur : `Indeed <donotreply@match.indeed.com>` ; objet : `Assistant chef de produit H/F – FRANCAP Distribution`.
- Classification : `HORS_CAMPAGNE`. Motif : recommandation d’emploi automatique sponsorisée par Indeed, sans lien avec une réponse ou un rebond de la campagne bancaire.
- Action Gmail confirmée : étiquette `Campagne/Hors campagne` appliquée et état non lu retiré. Aucune réponse ou candidature envoyée.
- Clé d’idempotence : `gmail|outside_campaign|1a0afb9ffb1981bd|1a0afb9ffb1981bd`.
- Effet séquence : `NONE` ; compteurs de campagne inchangés.
## GMAIL_WEBHOOK_20260917_161902 — message hors campagne

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0afba8c48f0fad:message_added`.
- Message / fil : `1a0afba8c48f0fad` ; historique fournisseur : `9122648` ; observation : 2026-09-17T14:17:21.006372Z.
- Expéditeur : `Anik Singal - UgenticAI <support@ugenticai.com>` ; objet : `Here’s what you missed at the UgenticAI Summit...`.
- Classification : `HORS_CAMPAGNE`. Motif : communication promotionnelle automatique d’UgenticAI, sans lien avec une réponse ou un rebond de la campagne bancaire.
- Action Gmail confirmée : étiquette `Campagne/Hors campagne` appliquée et état non lu retiré. Aucune réponse envoyée.
- Clé d’idempotence : `gmail|outside_campaign|1a0afba8c48f0fad|1a0afba8c48f0fad`.
- Effet séquence : `NONE` ; compteurs de campagne inchangés.
## GMAIL_WEBHOOK_20260917_162926 — message hors campagne

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0afc5643d9e52b:message_added`.
- Message / fil : `1a0afc5643d9e52b` ; historique fournisseur : `9122704` ; observation : 2026-09-17T14:29:13.300304Z.
- Expéditeur : `Librairie Martelle <contact@communication.libraires-ensemble.com>` ; objet : `Un peu de réconfort...`.
- Classification : `HORS_CAMPAGNE`. Motif : newsletter promotionnelle sans lien avec une réponse ou un rebond de la campagne bancaire.
- Action Gmail confirmée : étiquette `Campagne/Hors campagne` appliquée et état non lu retiré. Aucune réponse envoyée.
- Clé d’idempotence : `gmail|outside_campaign|1a0afc5643d9e52b|1a0afc5643d9e52b`.
- Effet séquence : `NONE` ; compteurs de campagne inchangés.


<!-- DAILY_CLOSURE_20260917_1647 -->
## DAILY_CLOSURE_20260917_1647 — clôture réconciliée

- Sources lues avant action : politique v2.0, SHA `127e16946aff0418635e783941a376a7e9e8ede4` ; état d’exécution ; registre CSV ; dossiers Envoyés Gmail et Outlook ; dernières preuves LinkedIn.
- Fenêtre : journée civile du 17 septembre 2026, Europe/Paris, contrôle final à 16 h 47.
- Gmail Envoyés : 52 messages — 50 actions initiales avec pièce jointe et 2 réponses de courtoisie autorisées (BANK-207, BANK-209). Aucun doublon de destinataire constaté.
- Outlook Envoyés : 47 messages — 40 copies initiales représentant 39 actions uniques, 6 copies de la réponse inéligible à BANK-249 et 1 remerciement manuel à BANK-258.
- Répartition des 89 actions initiales uniques : 40 Email 1, 38 Email 2 principaux lorsque Email 1 était absent, 11 Email 2 de secours après rebond permanent d’Email 1.
- Écarts fournisseur–GitHub corrigés : BANK-400, BANK-448, BANK-449, BANK-450 et BANK-451 étaient visibles dans Envoyés mais pas encore marqués `SENT_CONFIRMED` dans le CSV. Registre corrigé, commit `6667b25a69970ed679393e8b3d9d0b49c4fb1a78`.
- Écart ouvert : BANK-446 demeure `PROVIDER_RESULT_UNKNOWN`. Aucun message n’est visible dans Outlook Envoyés après deux contrôles ; il n’est pas compté et ne doit jamais être renvoyé automatiquement.
- Retours du jour : 31 rebonds permanents Gmail et 24 Outlook, soit 55 événements concernant 44 contacts uniques ; 4 échecs Outlook indéterminés ; 1 absence automatique ; aucun rebond temporaire.
- Réponse humaine : BANK-258, classée `REDIRECTION_MANUAL_REQUIRED`, toutes relances fermées. Le remerciement manuel correspondant est confirmé dans Outlook Envoyés et ne crée aucune relance.
- LinkedIn : 12 invitations confirmées. BANK-381 et BANK-373 sont deux nouvelles acceptations, sans message ni réponse ; délai minimal jusqu’à 16 h 56 et premier contrôle horaire à 17 h 20. Quatre FU1 (BANK-206, BANK-213, BANK-175, BANK-235) restent `READY_AWAITING_ACTION_TIME_CONFIRMATION`.
- Doublons fournisseurs du jour : BANK-265, une copie initiale excédentaire ; BANK-249, cinq copies de réponse excédentaires et non conformes à la règle de redirection. Les deux incidents sont exclus des quotas uniques.
- Contrôle d’idempotence : 0 verrou `RESERVED` actif ou orphelin ; 0 clé d’état dupliquée dans les registres d’idempotence. Le champ de session obsolète de BANK-446 a été vidé tout en conservant le verrou terminal `PROVIDER_RESULT_UNKNOWN`.
- Population : 499 personnes uniques approchées ; 1 contact restant, BANK-446.
- Aucune action externe exécutée par cette clôture. Après le 17 septembre : aucun nouvel email initial et aucune nouvelle invitation ; classifications, réponses autorisées et relances seulement jusqu’au 30 septembre.
- État persisté : commit `d221693f6f8b25bdd908c411b8f1135210e61f7a`.

<!-- GMAIL_WEBHOOK_20260917_165427_1a0afdc65cc71f81 -->
## GMAIL_WEBHOOK_20260917_165427 — message hors campagne

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0afdc65cc71f81:message_added`.
- Message / fil : `1a0afdc65cc71f81` ; historique fournisseur : `9123127` ; observation : 2026-09-17T14:54:19.033948Z.
- Expéditeur : `yanx2014 <notifications@github.com>` ; objet : `[yanx2014/Bank_Job_Reaseach] Run failed: Synchroniser le CSV vers Excel - main (6667b25)`.
- Classification : `HORS_CAMPAGNE`. Motif : notification automatique GitHub Actions, sans lien avec une réponse, une absence ou un rebond d’un contact.
- Action Gmail confirmée : étiquette `Campagne/Hors campagne` appliquée et état non lu retiré. Aucun email envoyé.
- Preuve GitHub : run [35236624664](https://github.com/yanx2014/Bank_Job_Reaseach/actions/runs/35236624664), job `105254070390`, étape `python scripts/migrate_message_template.py`, erreur `ValueError: ID 1: corps de 10 mots, attendu entre 90 et 120`.
- Incident déjà connu et inchangé ; notification utilisateur supprimée pour éviter une alerte répétitive.
- Clé d’idempotence : `gmail|outside_campaign|1a0afdc65cc71f81|1a0afdc65cc71f81`.
- Effet séquence : `NONE` ; compteurs de campagne inchangés.

<!-- GMAIL_WEBHOOK_20260917_171048_1a0afeb4fa34d143 -->
## GMAIL_WEBHOOK_20260917_171048 — message hors campagne

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0afeb4fa34d143:message_added`.
- Message / fil : `1a0afeb4fa34d143` ; historique fournisseur : `9123222` ; observation : 2026-09-17T15:10:36.633525Z.
- Expéditeur : `"WeMeet - 20/30/40 ans (Paris & Nord France)" <info@email.meetup.com>` ; objet : `📅 Programmé à l'instant:  WeRoad Afterwork : La Rentrée en Ville - Quartier Latin`.
- Classification : `HORS_CAMPAGNE`. Motif : notification automatique Meetup annonçant un événement social, sans lien avec une réponse, une absence ou un rebond d’un contact.
- Action Gmail confirmée : étiquette `Campagne/Hors campagne` appliquée et état non lu retiré. Aucun email envoyé.
- Clé d’idempotence : `gmail|outside_campaign|1a0afeb4fa34d143|1a0afeb4fa34d143`.
- Effet séquence : `NONE` ; compteurs de campagne inchangés.


<!-- LINKEDIN_CONTROL_20260917_172305 -->
## LINKEDIN_CONTROL_20260917_172305 — vérification fournisseur et préparation

- Horodatage : 2026-09-17T17:23:05+02:00.
- Sources relues intégralement sur `main` : politique canonique, amendement `FOLLOWUP_EXECUTION_2026_09_17`, état d’exécution, registre CSV et trois modèles LinkedIn/refus.
- Capacité fournisseur : session LinkedIn authentifiée au nom de Yann-Emmanuel Brou ; pages Relations et Messagerie accessibles ; aucun CAPTCHA, avertissement, blocage ou reconnexion.
- Messagerie : aucun nouveau retour humain de campagne ; seul un élément sponsorisé est non lu.
- Nouvelle acceptation : BANK-385 — Raphael Samama, profil exact `https://www.linkedin.com/in/raphael-samama-3676a968/`, relation de premier niveau, composeur vide. `accepted_at` reste inconnu ; `first_observed_at=2026-09-17T17:16:25+02:00`, `eligible_at=2026-09-17T17:26:25+02:00`.
- Report : BANK-385 est `DEFERRED_TO_NEXT_DAY_0830` au 18 septembre 2026, l’échéance minimale tombant après 17 h 20. Le message préparé reprend exactement le modèle final avec les faits vérifiés Raphael / transformation des processus bancaires / Crédit Agricole CIB.
- Ouvertures dues : BANK-381 — Omayma BEN ABOUBOU et BANK-373 — Melika KHELIL. Profils exacts, relations de premier niveau, fils vides, aucune réponse humaine ni ouverture déjà confirmée.
- FU1 dues : BANK-206, BANK-213, BANK-175 et BANK-235. Les quatre fils exacts ont été ouverts : chacun contient uniquement le message initial de Yann, sans réponse humaine et sans FU1.
- Déduplication : BANK-ID, URL, relation, fil, historique et clés d’idempotence contrôlés ; aucun doublon à envoyer.
- Action externe : **0**. Les 2 ouvertures et 4 FU1 sont `AWAITING_REQUIRED_TOOL_CONFIRMATION` ; la confirmation imposée par l’outil n’a pas été contournée.
- Invitations : aucune nouvelle invitation due ; le lot précédent de 12 reste réconcilié.
- Persistance : état mis à jour sans écraser la révision concurrente, commit `23c51ee6f6f7dca8b89308595848db89f9cb8853`.


<!-- GMAIL_WEBHOOK_20260917_173415_1a0afffd8e86ac2c -->
## GMAIL_WEBHOOK_20260917_173415 — message hors campagne

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0afffd8e86ac2c:message_added`.
- Message / fil : `1a0afffd8e86ac2c` ; historique fournisseur : `9123341` ; observation : 2026-09-17T15:33:02.847401Z.
- Compte : `yannebrou@gmail.com`.
- Expéditeur : `"DeepLearning.AI" <no-reply@m.learn.coursera.org>` ; objet : `Agentic AI is now on Coursera`.
- Classification : `HORS_CAMPAGNE`. Motif : courriel promotionnel automatique annonçant un cours Coursera, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Déduplication : clé `gmail|outside_campaign|1a0afffd8e86ac2c|1a0afffd8e86ac2c`, absente avant traitement.
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué et état non lu retiré. Aucun email envoyé.
- Effet séquence : `NONE` ; files et compteurs de campagne inchangés.
- État persistant : commit `a49096ce84b2845e604ef9aebe02a73fa8d55e14`.


<!-- GMAIL_WEBHOOK_20260917_173912_1a0b0055f63e8f03 -->
## GMAIL_WEBHOOK_20260917_173912 — message hors campagne

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b0055f63e8f03:message_added`.
- Message / fil : `1a0b0055f63e8f03` ; historique fournisseur : `9123448` ; observation : 2026-09-17T15:39:04.408743Z.
- Compte : `yannebrou@gmail.com`.
- Expéditeur : `Kraken <no-reply@email.kraken.com>` ; objet : `How your xStocks can actually earn`.
- Classification : `HORS_CAMPAGNE`. Motif : courriel promotionnel automatique sur les rendements de produits xStocks, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Déduplication : clé `gmail|outside_campaign|1a0b0055f63e8f03|1a0b0055f63e8f03`, absente avant traitement.
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué et état non lu retiré. Aucun email envoyé.
- Effet séquence : `NONE` ; files et compteurs de campagne inchangés.
- État persistant : commit `51abae6bce7053a32001cb96342abe34b3695456`.


<!-- GMAIL_WEBHOOK_20260917_174117_1a0b0072836acc02 -->
## GMAIL_WEBHOOK_20260917_174117 — message hors campagne

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b0072836acc02:message_added`.
- Message / fil : `1a0b0072836acc02` ; historique fournisseur : `9123559` ; observation : 2026-09-17T15:41:01.835575Z.
- Compte : `yannebrou@gmail.com`.
- Expéditeur : `Davide at Clay <updates@clay.com>` ; objet : `Watch Grok Bot build and run a campaign from one prompt`.
- Classification : `HORS_CAMPAGNE`. Motif : invitation promotionnelle automatique à une démonstration de Grok Bot pour automatiser une campagne GTM, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Déduplication : clé `gmail|outside_campaign|1a0b0072836acc02|1a0b0072836acc02`, absente avant traitement.
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué et état non lu retiré. Aucun email envoyé.
- Effet séquence : `NONE` ; files et compteurs de campagne inchangés.
- État persistant : commit `96962129885a5b8c4350e9cf48e6e702506d6180`.

## GMAIL_WEBHOOK_20260917_174829_1a0b00ddfd0a4a2f

- Traité à : 2026-09-17T17:48:29+02:00
- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b00ddfd0a4a2f:message_added`
- Message / fil : `1a0b00ddfd0a4a2f` / `1a0b00ddfd0a4a2f`
- Historique fournisseur : `9123658`
- Expéditeur : Matthieu de Voyage-Langue <matthieu@voyage-langue.com>
- Objet : 🌴 3 séjours linguistiques au bord de l’eau
- Classification : **HORS_CAMPAGNE**
- Motif : Newsletter promotionnelle automatique de Voyage-Langue présentant des séjours linguistiques, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b00ddfd0a4a2f|1a0b00ddfd0a4a2f`
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué, `UNREAD` retiré.
- Effet séquence : aucun ; aucune mise en file ; aucun envoi.
- Persistance : état `d1bdcd7fe5482641c61ee0fcb9ee5a87d809c795`, métriques `fe5cc95307f66596671ac987934168e02520af32`.

## GMAIL_WEBHOOK_20260917_175116_1a0b010622fbd11a

- Traité à : 2026-09-17T17:51:16+02:00
- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b010622fbd11a:message_added`
- Message / fil : `1a0b010622fbd11a` / `1a0b010622fbd11a`
- Historique fournisseur : `9123688`
- Expéditeur : Jean & Jody <momentum@libertywebi.com>
- Objet : 🚨 2h avant le live final
- Classification : **HORS_CAMPAGNE**
- Motif : Courriel promotionnel automatique de Liberty Webi annonçant un live de formation commerciale, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b010622fbd11a|1a0b010622fbd11a`
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué, `UNREAD` retiré.
- Effet séquence : aucun ; aucune mise en file ; aucun envoi.
- Persistance : état `51fd58010b7a38de8098b7da41b6c0cb54ae3dcd`, métriques `3998fdb29e5559b519652e5fa926520fb4b0c45e`.

## GMAIL_WEBHOOK_20260917_175751_1a0b0166998b8fc5

- Traité à : 2026-09-17T17:57:51+02:00
- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b0166998b8fc5:message_added`
- Message / fil : `1a0b0166998b8fc5` / `1a0b0166998b8fc5`
- Historique fournisseur : `9123715`
- Expéditeur : leboncoin <info@news.leboncoin.fr>
- Objet : Disque SSD et autres biens les plus demandés 🔎 cette semaine
- Classification : **HORS_CAMPAGNE**
- Motif : Courriel promotionnel automatique de Leboncoin présentant les biens les plus demandés de la semaine, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b0166998b8fc5|1a0b0166998b8fc5`
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué, `UNREAD` retiré.
- Effet séquence : aucun ; aucune mise en file ; aucun envoi.
- Persistance : état `9d6c420db317e09df17f97c056e158a3092fc3ea`, métriques `85aede9208fa111fd51a4ad3e4efb5e92a1808a9`.

## GMAIL_WEBHOOK_20260917_181012_1a0b021b7b1a8d96

- Traité à : 2026-09-17T18:10:12+02:00
- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b021b7b1a8d96:message_added`
- Message / fil : `1a0b021b7b1a8d96` / `1a0b021b7b1a8d96`
- Historique fournisseur : `9123841`
- Expéditeur : Hellowork notifications <notification@emails.hellowork.com>
- Objet : Yann Emmanuel, Bee Engineering recrute un Ingénieur·e Data Analyst H/F
- Classification : **HORS_CAMPAGNE**
- Motif : Alerte automatique Hellowork présentant une offre d’emploi, sans lien avec une réponse, une absence ou un rebond de la campagne de prospection bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b021b7b1a8d96|1a0b021b7b1a8d96`
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué, `UNREAD` retiré.
- Effet séquence : aucun ; aucune mise en file ; aucun envoi.
- Persistance : état `eb98d0be16c0a26434675e8ff4b7f854f716f0ae`, métriques `71c6276050a47595e22a89b3156e35f724c6aef1`.

## GMAIL_WEBHOOK_20260917_181325_1a0b024a85d30ce1

- Traité à : 2026-09-17T18:13:25+02:00
- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b024a85d30ce1:message_added`
- Message / fil : `1a0b024a85d30ce1` / `1a0b024a85d30ce1`
- Historique fournisseur : `9123948`
- Expéditeur : Les investisseurs <newsletter@mail1.les-investisseurs.com>
- Objet : L'espace devient un champ de bataille
- Classification : **HORS_CAMPAGNE**
- Motif : Newsletter automatique d’actualité financière de Les Investisseurs, sans lien avec une réponse, une absence ou un rebond de la campagne de prospection bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b024a85d30ce1|1a0b024a85d30ce1`
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué, `UNREAD` retiré.
- Effet séquence : aucun ; aucune mise en file ; aucun envoi.
- Persistance : état `5cc17a3f6d0e8e7402cff0624f0c79f63f4cb117`, métriques `54f73138ce3e25e8ed57c5bf4c42730f2a75a293`.

## GMAIL_WEBHOOK_20260917_181728_1a0b0286b25fc2dc

- Traité à : 2026-09-17T18:17:28+02:00
- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b0286b25fc2dc:message_added`
- Message / fil : `1a0b0286b25fc2dc` / `1a0b0286b25fc2dc`
- Historique fournisseur : `9124056`
- Expéditeur : TF1 + <actu@info.tf1.fr>
- Objet : L'intégrale de la série phénomène est de retour sur TF1+
- Classification : **HORS_CAMPAGNE**
- Motif : Newsletter promotionnelle automatique de TF1+ présentant des programmes de divertissement, sans lien avec une réponse, une absence ou un rebond de la campagne de prospection bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b0286b25fc2dc|1a0b0286b25fc2dc`
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué, `UNREAD` retiré.
- Effet séquence : aucun ; aucune mise en file ; aucun envoi.
- Persistance : état `938a1d4568f68d0f502b508e9742888bdeac3106`, métriques `ebd09405f5092336d2ef057197cd8d35c7cfeffd`.

## GMAIL_WEBHOOK_20260917_182023_1a0b02b123622905

- Traité à : 2026-09-17T18:20:23+02:00
- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b02b123622905:message_added`
- Message / fil : `1a0b02b123622905` / `1a0b02b123622905`
- Historique fournisseur : `9124152`
- Expéditeur : cofondateurauchomage <nouveau-profil@cofondateurauchomage.fr>
- Objet : Nouveau profil Marketing, Growth
- Classification : **HORS_CAMPAGNE**
- Motif : Alerte automatique de cofondateurauchomage présentant un nouveau profil marketing/growth, sans lien avec une réponse, une absence ou un rebond de la campagne de prospection bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b02b123622905|1a0b02b123622905`
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué, `UNREAD` retiré.
- Effet séquence : aucun ; aucune mise en file ; aucun envoi.
- Persistance : état `a51754cc9441d2cfc0fb472902a0e6be00c20180`, métriques `6245833de545e0a914f0df88d13ea084d113aef2`.

## GMAIL_WEBHOOK_20260917_182224_1a0b02cbcdf6d4fa

- Traité à : 2026-09-17T18:22:24+02:00
- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b02cbcdf6d4fa:message_added`
- Message / fil : `1a0b02cbcdf6d4fa` / `1a0b02cbcdf6d4fa`
- Historique fournisseur : `9124261`
- Expéditeur : Le Débrief de L'Usine Nouvelle <usine-nouvelle@b2b.infopro-digital.com>
- Objet : De généraliste à spécialiste : Sanofi fait le tri dans ses usines
- Classification : **HORS_CAMPAGNE**
- Motif : Newsletter automatique d’actualité industrielle de L’Usine Nouvelle, sans lien avec une réponse, une absence ou un rebond de la campagne de prospection bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b02cbcdf6d4fa|1a0b02cbcdf6d4fa`
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué, `UNREAD` retiré.
- Effet séquence : aucun ; aucune mise en file ; aucun envoi.
- Persistance : état `3b2cfdb4c7947faa0a4bc5193a53b8f3b9fff1f6`, métriques `5ca18311cef77e5d5220f2b0cb9591170013e5f2`.


## GMAIL_WEBHOOK_20260917_184724_1a0b043c93805990

- Traité à : 2026-09-17T18:47:24+02:00
- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b043c93805990:message_added`
- Message / fil : `1a0b043c93805990` / `1a0b043c93805990`
- Historique fournisseur : `9124380`
- Expéditeur : Marni (Your Wing Girl) <winggirl@winggirlmethod.com>
- Objet : What’s pushing women away?
- Classification : **HORS_CAMPAGNE**
- Motif : Newsletter promotionnelle automatique proposant un quiz de séduction, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b043c93805990|1a0b043c93805990`
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué, `UNREAD` retiré.
- Effet séquence : aucun ; aucune mise en file ; aucun envoi.
- Persistance : état `22078caea6f44a45b9365ff1c008bcceb7be2b5c`, métriques `d8d8091cd168288e26620a410ad9df4f0ff3260e`.


## GMAIL_WEBHOOK_20260917_185555_1a0b04b967977bf9

- Traité à : 2026-09-17T18:55:55+02:00
- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b04b967977bf9:message_added`
- Message / fil : `1a0b04b967977bf9` / `1a0b04b967977bf9`
- Historique fournisseur : `9124478`
- Expéditeur : David at How To Beast <david@howtobeast.com>
- Objet : this is the end
- Classification : **HORS_CAMPAGNE**
- Motif : Newsletter automatique annonçant une vidéo personnelle, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b04b967977bf9|1a0b04b967977bf9`
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué, `UNREAD` retiré.
- Effet séquence : aucun ; aucune mise en file ; aucun envoi.
- Persistance : état `7019facf35ff063d13e62d397cb255061c14637c`, métriques `a16eeae9c27ff2b8beac63646632be3b7bcec18d`.


## GMAIL_WEBHOOK_20260917_192117_1a0b056325f3843b

- Traité à : 2026-09-17T19:21:17+02:00
- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b056325f3843b:message_added`
- Message / fil : `1a0b056325f3843b` / `1a0b056325f3843b`
- Historique fournisseur : `9124594`
- Expéditeur : Deliveroo <hello@announcements.deliveroo.com>
- Objet : 8 € offerts sur vos courses 🍋🧀🥖 avec le code MESCOURSES8 !
- Classification : **HORS_CAMPAGNE**
- Motif : Email promotionnel automatique de Deliveroo offrant 8 € sur une commande de courses, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b056325f3843b|1a0b056325f3843b`
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué, `UNREAD` retiré.
- Effet séquence : aucun ; aucune mise en file ; aucun envoi.
- Persistance : état `1c37deac7726a9ac7ef9fa2cf2c44398df4b213f`, métriques `45ddd1503967030ca2bafc9a4a1a9701ccb5b0fa`.


## LINKEDIN_CONTROL_20260917_193104

- Contrôlé à : 2026-09-17T19:31:04+02:00
- Capacité : navigateur LinkedIn authentifié opérationnel ; lecture de la page Relations et des fils exacts confirmée.
- Nouvelle acceptation : `BANK-399` — Zakaria El Jedoui — https://www.linkedin.com/in/zakaria-el-jedoui-73829329/
- Preuve d’acceptation : page Relations triée par ajouts récents, « Connexion le 17 septembre 2026 », relation de premier niveau ; première observation fiable à 19:31 ; heure exacte non attestée.
- Déduplication BANK-399 : correspondance exacte avec le registre ; invitation auparavant `INVITATION_SENT_CONFIRMED` ; recherche de messagerie exacte sans conversation existante, sans premier message et sans réponse humaine.
- Ouverture BANK-399 : modèle `templates/message_motivation.md` SHA `89e04e84dc9e94072ce0e8d27229e2b9c87dadab` ; variables vérifiées : Zakaria / les parcours et opérations de paiement / Crédit Agricole CIB ; clé `BANK-399|linkedin|initial_linkedin_message|new:ACoAAAXqGVwB0iaPRSxC1NBnezkVOX_Q1UZ3SRQ`.
- Ouvertures non envoyées et reportées au 18 septembre à 08:30 : BANK-381 Omayma BEN ABOUBOU, BANK-373 Melika KHELIL, BANK-385 Raphael Samama, BANK-399 Zakaria El Jedoui.
- Fils FU1 recontrôlés : BANK-206 Anouar KOUROUT (message initial 14:32 uniquement), BANK-213 Divyanshu Gupta (14:33 uniquement), BANK-175 Mohamed YAKOUBOU (15:01 uniquement), BANK-235 Sonia IMREK (15:02 uniquement). Aucune réponse humaine et aucune FU1 existante.
- Messagerie récente : aucune nouvelle réponse humaine ni proposition d’entretien de campagne ; Dorian Beuscart et Souhaib MARZOUKI restent des retours déjà traités.
- Action externe : aucune. Arrêt quotidien après 17:30 appliqué ; aucune invitation autorisée après l’échéance des nouveaux contacts.
- Prochain créneau autorisé : 2026-09-18T08:30:00+02:00.
- Persistance : état `2594a2854954a7f26e24258088bd3c07260af08b`, métriques `5af0fef1a7f7879da96494dedbc17e829b30b4b2`.


## GMAIL_WEBHOOK_20260917_195037_1a0b07da8d3c7c39

- Traité à : 2026-09-17T19:50:37+02:00
- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b07da8d3c7c39:message_added`
- Message / fil : `1a0b07da8d3c7c39` / `1a0b07da8d3c7c39`
- Historique fournisseur : `9124691`
- Expéditeur : Jean & Jody <momentum@libertywebi.com>
- Objet : 🔴 on est en LIVE
- Classification : **HORS_CAMPAGNE**
- Motif : Email promotionnel automatique annonçant un live Liberty Webi, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b07da8d3c7c39|1a0b07da8d3c7c39`
- Preuve fournisseur : message présent sous les libellés `SPAM`, `CATEGORY_UPDATES` et `UNREAD` avant traitement.
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué, `UNREAD` retiré ; le classement Spam est conservé.
- Effet séquence : aucun ; aucune mise en file ; aucun envoi.
- Persistance : état `bf08bda6ec2bf089d8c1743aa771a749ea16e6b5`, métriques `2e6fd22376c2a4f4f6f4e58d4a04e8b7f1468361`.


## Événement Gmail 1a0b090df63a2092

- Traité à : 2026-09-17T20:11:37+02:00
- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b090df63a2092:message_added`
- Message / fil : `1a0b090df63a2092` / `1a0b090df63a2092`
- Historique fournisseur : `9124721`
- Expéditeur : Jean & Jody <momentum@libertywebi.com>
- Objet : (urgent) on balance TOUT maintenant
- Classification : **HORS_CAMPAGNE**
- Motif : Email promotionnel automatique annonçant le live final Momentum de Liberty Webi, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b090df63a2092|1a0b090df63a2092`
- Preuve fournisseur : message présent sous les libellés `SPAM`, `CATEGORY_UPDATES` et `UNREAD` avant traitement.
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué, `UNREAD` retiré ; le classement Spam est conservé.
- Effet séquence : aucun ; aucune mise en file ; aucun envoi.
- Persistance : état `9288061fa29f1e67a4f56c454bb30aea36345e69`, métriques `fc459fef12358416b23f3ddac5af9eb0fa9c3925`.


## Contrôle LinkedIn 2026-09-17T20:13:55+02:00

- Trace : `LINKEDIN_CONTROL_20260917_201355`
- Capacité : navigateur LinkedIn authentifié confirmé ; aucune alerte, restriction ou CAPTCHA.
- Sources contrôlées : Relations triées par ajouts récents, liste de messagerie et fils exacts de BANK-206, BANK-213, BANK-175 et BANK-235.
- Acceptations déjà enregistrées sans ouverture confirmée : BANK-381, BANK-373, BANK-385 et BANK-399 restent relations de premier niveau ; `first_observed_at` conservés, sans réinitialisation.
- Réponses humaines / entretiens / refus nouveaux : aucun.
- FU1 : les quatre fils contrôlés contiennent uniquement le message initial du 14 septembre ; aucune réponse humaine ni FU1 déjà envoyée.
- Actions externes : aucune. Arrêt quotidien après 17 h 30 appliqué.
- Report conservé : 4 ouvertures et 4 FU1 au prochain contrôle autorisé, le 18 septembre 2026 à 08 h 30.
- Invitations : aucune file prête ; aucune nouvelle invitation après la limite du 17 septembre à 17 h 30.
- Persistance : état `151483dc0bea292c4b860657e3e407a2cd3ce9bf`, métriques `510c06ef3827726434a3996f7a5758de1d81745d`.


## Événement Gmail 1a0b0a28344aa03b

- Traité à : 2026-09-17T20:31:00+02:00
- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b0a28344aa03b:message_added`
- Message / fil : `1a0b0a28344aa03b` / `1a0b0a28344aa03b`
- Historique fournisseur : `9124751`
- Expéditeur : Anna <suzijamal3ug@hotmail.com>
- Objet : Des profils vous ont déjà liké
- Classification : **HORS_CAMPAGNE**
- Motif : courriel indésirable de type rencontre contenant des liens suspects vers `smartviewhub17`, sans lien avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b0a28344aa03b|1a0b0a28344aa03b`
- Preuve fournisseur : message présent sous les libellés `SPAM`, `CATEGORY_PERSONAL` et `UNREAD` avant traitement.
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué, `UNREAD` retiré ; le classement Spam est conservé. Aucun lien ouvert.
- Effet séquence : aucun ; aucune mise en file ; aucun envoi.
- Persistance : état `0adafdb9d0ad6f67f12bd8bb0be72a00d1e7ec90`, métriques `01e44fe53d47debdaf09cd536c05ac28d58e7790`.


## Contrôle LinkedIn 2026-09-17T21:23:31+02:00

- Trace : `LINKEDIN_CONTROL_20260917_212331`
- Capacité : navigateur LinkedIn authentifié confirmé ; aucune alerte, restriction ou CAPTCHA.
- Sources contrôlées : Relations triées par ajouts récents et boîte de réception récente.
- Acceptations déjà enregistrées sans ouverture confirmée : BANK-381, BANK-373, BANK-385 et BANK-399 restent les dernières acceptations de campagne ; leurs `first_observed_at` historiques sont conservés.
- Réponses humaines / entretiens / refus nouveaux : aucun.
- FU1 : les aperçus des quatre conversations restent limités au message initial ; aucune nouvelle réponse visible.
- Actions externes : aucune. Arrêt quotidien après 17 h 30 appliqué.
- Report conservé : 4 ouvertures et 4 FU1 au prochain contrôle autorisé, le 18 septembre 2026 à 08 h 30.
- Invitations : aucune nouvelle invitation autorisée après la limite du 17 septembre à 17 h 30.
- Persistance : état `6e0215fe71b21e931e8bddd95a593f1d645aeff4`, métriques `5435a34b3c5cd7ac2c24a5266d66c9f9eea5b44e`.


## Événement Gmail 1a0b0dc1d94f1318

- Traité à : 2026-09-17T21:33:46+02:00
- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b0dc1d94f1318:message_added`
- Message / fil : `1a0b0dc1d94f1318` / `1a0b0dc1d94f1318`
- Historique fournisseur : `9124937`
- Expéditeur : Token Terminal <hi@research.tokenterminal.com>
- Objet : The tokenization platforms onboarding TradFi asset managers
- Classification : **HORS_CAMPAGNE**
- Motif : newsletter automatique consacrée aux plateformes de tokenisation, aux nouveaux actifs et aux mises à jour produit, sans lien avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b0dc1d94f1318|1a0b0dc1d94f1318`
- Preuve fournisseur : message présent sous les libellés `SPAM`, `CATEGORY_UPDATES` et `UNREAD` avant traitement.
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué et `UNREAD` retiré ; Spam conservé.
- Effet séquence : aucun ; aucune mise en file ; aucun envoi.
- Persistance : état `fec06e281016623ad6ddaa721771fe3b127acff0`, métriques `5917e011684dadd68cc20cff324f4f154a7c5ab9`.


## Événement Gmail 1a0b0de229916e06

- Traité à : 2026-09-17T21:35:57+02:00
- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b0de229916e06:message_added`
- Message / fil : `1a0b0de229916e06` / `1a0b0de229916e06`
- Historique fournisseur : `9124962`
- Expéditeur : Marni (Your Wing Girl) <winggirl@winggirlmethod.com>
- Objet : She likes you. That’s the problem.
- Classification : **HORS_CAMPAGNE**
- Motif : email promotionnel automatique sur les relations amoureuses, sans lien avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b0de229916e06|1a0b0de229916e06`
- Preuve fournisseur : message présent sous les libellés `INBOX`, `CATEGORY_PROMOTIONS` et `UNREAD` avant traitement.
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué et `UNREAD` retiré.
- Effet séquence : aucun ; aucune mise en file ; aucun envoi.
- Persistance : état `ea1cd0304548b4078c6a2e19eaeaa8eba2fbd938`, métriques `b1a1b4cc937eef1d584f983a228cc3df2f130bbb`.


## Événement Gmail 1a0b0e70d16a1936

- Traité à : 2026-09-17T21:45:51+02:00
- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b0e70d16a1936:message_added`
- Message / fil : `1a0b0e70d16a1936` / `1a0b0e70d16a1936`
- Historique fournisseur : `9125078`
- Expéditeur : London Toxic Party <no-reply@fatsomamail.com>
- Objet : London Toxic Party just announced an event
- Classification : **HORS_CAMPAGNE**
- Motif : notification promotionnelle automatique annonçant un événement, sans lien avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b0e70d16a1936|1a0b0e70d16a1936`
- Preuve fournisseur : message présent sous les libellés `SPAM`, `CATEGORY_PROMOTIONS` et `UNREAD` avant traitement.
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué et `UNREAD` retiré ; Spam conservé.
- Effet séquence : aucun ; aucune mise en file ; aucun envoi.
- Persistance : état `88da32db4edb0b6b7bf158f5f8f5dfd552df3a23`, métriques `0be1c6b2f6ddc7dc672e63bb6a1b6439cfa5fcd4`.


## Événement Gmail 1a0b0e88a430b2c0

- Traité à : 2026-09-17T21:47:52+02:00
- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b0e88a430b2c0:message_added`
- Message / fil : `1a0b0e88a430b2c0` / `1a0b0e88a430b2c0`
- Historique fournisseur : `9125104`
- Expéditeur : CBS Sports Staff <contact@email.cbssports.com>
- Objet : What to watch Thursday: Lions face Bills on Thursday Night Football, MLB + more best bets
- Classification : **HORS_CAMPAGNE**
- Motif : newsletter sportive automatique sur les programmes et paris du jour, sans lien avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b0e88a430b2c0|1a0b0e88a430b2c0`
- Preuve fournisseur : message présent sous les libellés `INBOX`, `CATEGORY_UPDATES` et `UNREAD` avant traitement.
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué et `UNREAD` retiré.
- Effet séquence : aucun ; aucune mise en file ; aucun envoi.
- Persistance : état `aac1e389eca68209e4fd46291730eeaa4d55aa29`, métriques `e698f862e8f60214df5ede1a49ce4c83838a600b`.


## Événement Gmail 1a0b0f496c79be67

- Traité à : 2026-09-17T22:00:31+02:00
- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b0f496c79be67:message_added`
- Message / fil : `1a0b0f496c79be67` / `1a0b0f496c79be67`
- Historique fournisseur : `9125215`
- Expéditeur : SeLoger <annonces@alertes.seloger.com>
- Objet : 1 nouvelle annonce : Bezons
- Classification : **HORS_CAMPAGNE**
- Motif : alerte immobilière automatique, sans lien avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b0f496c79be67|1a0b0f496c79be67`
- Preuve fournisseur : message présent sous les libellés `INBOX`, `CATEGORY_UPDATES` et `UNREAD` avant traitement.
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué et `UNREAD` retiré.
- Effet séquence : aucun ; aucune mise en file ; aucun envoi.
- Persistance : état `a0759f5f3694c3b578e4acd79773d44677a6533a`, métriques `eb39fc353465149caebb03eeb1aeec93d506f13f`.

## Contrôle LinkedIn 2026-09-17T22:09:15+02:00

- Trace : `LINKEDIN_CONTROL_20260917_220915`
- Capacité : navigateur LinkedIn authentifié confirmé ; aucune alerte, restriction ou CAPTCHA.
- Sources contrôlées : Relations triées par ajouts récents, boîte de réception récente et fils exacts BANK-206, BANK-213, BANK-175 et BANK-235.
- Acceptations déjà enregistrées sans ouverture confirmée : BANK-381, BANK-373, BANK-385 et BANK-399 restent les dernières acceptations de campagne ; leurs `first_observed_at` historiques sont conservés.
- Réponses humaines / entretiens / refus nouveaux : aucun.
- FU1 : chaque fil exact contient toujours seulement le message initial du 14 septembre ; aucune réponse humaine ni relance déjà envoyée.
- Actions externes : aucune. Arrêt quotidien après 17 h 30 appliqué.
- Report conservé : 4 ouvertures et 4 FU1 au prochain contrôle autorisé, le 18 septembre 2026 à 08 h 30.
- Invitations : aucune nouvelle invitation autorisée après la limite du 17 septembre à 17 h 30.
- Persistance : état `ec1eccecccb56d7f9416ec059a51ee87e5d5d5a4`, métriques `faf6ade97439fc84382fae9f8423bd491becdade`.

## Événement Gmail 1a0b118915e90247

- Traité à : 2026-09-17T22:40:14+02:00
- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b118915e90247:message_added`
- Message / fil : `1a0b118915e90247` / `1a0b118915e90247`
- Historique fournisseur : `9125334`
- Expéditeur : Marie sur Facebook <close_friend_updates@facebookmail.com>
- Objet : par Marie Allouette Epse Assamoi : « J’essaie de retrouver la forme sans pression, ça s’intègre… »
- Classification : **HORS_CAMPAGNE**
- Motif : notification sociale automatique Facebook sur l’activité d’un contact, sans lien avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b118915e90247|1a0b118915e90247`
- Preuve fournisseur : message présent sous les libellés `INBOX`, `CATEGORY_SOCIAL` et `UNREAD` avant traitement.
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué et `UNREAD` retiré.
- Effet séquence : aucun ; aucune mise en file ; aucun envoi.
- Persistance : état `1c0bc01ce6925e9f177b789cb810cb471cf75b81`, métriques `a9af41b5dcff21b8d038a7f4f81f2e6cd4159348`.

## Événement Gmail 1a0b13075cd3c54d

- Traité à : 2026-09-17T23:05:54+02:00
- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b13075cd3c54d:message_added`
- Message / fil : `1a0b13075cd3c54d` / `1a0b13075cd3c54d`
- Historique fournisseur : `9125428`
- Expéditeur : Jean & Jody <momentum@libertywebi.com>
- Objet : re: ton appel avec Jean & Jody
- Classification : **HORS_CAMPAGNE**
- Motif : email promotionnel automatique envoyé via ActiveCampaign, sans lien avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b13075cd3c54d|1a0b13075cd3c54d`
- Preuve fournisseur : message présent sous les libellés `SPAM`, `CATEGORY_PROMOTIONS` et `UNREAD` avant traitement.
- Action Gmail confirmée : libellé `Campagne/Hors campagne` appliqué et `UNREAD` retiré ; Spam conservé.
- Effet séquence : aucun ; aucune mise en file ; aucun envoi.
- Persistance : état `f09833f49cbecaf18fb12bd827bac7ff14234146`, métriques `05eb4cba24e69d7aadfd6ee0d516529ef10a86c3`.

## Contrôle LinkedIn 2026-09-17T23:21:55+02:00

- Trace : `LINKEDIN_CONTROL_20260917_232155`
- Capacité : navigateur LinkedIn authentifié confirmé ; aucune alerte, restriction ou CAPTCHA.
- Sources contrôlées : Relations triées par ajouts récents, boîte de réception récente, fils exacts BANK-206, BANK-213, BANK-175 et BANK-235, puis composeurs exacts BANK-381, BANK-373, BANK-385 et BANK-399.
- Acceptations déjà enregistrées sans ouverture confirmée : BANK-381, BANK-373, BANK-385 et BANK-399 restent les dernières acceptations de campagne ; leurs `first_observed_at` historiques sont conservés.
- Réponses humaines / entretiens / refus nouveaux : aucun.
- FU1 : chaque fil exact contient toujours seulement le message initial du 14 septembre ; aucune réponse humaine ni relance déjà envoyée.
- Ouvertures : les quatre composeurs sont vides, les identités et relations de premier niveau sont confirmées ; aucun premier message déjà envoyé.
- Actions externes : aucune. Arrêt quotidien après 17 h 30 appliqué.
- Report conservé : 4 ouvertures et 4 FU1 au prochain contrôle autorisé, le 18 septembre 2026 à 08 h 30.
- Invitations : aucune nouvelle invitation autorisée après la limite du 17 septembre à 17 h 30.
- Persistance : état `b9347d254a1a72493e5339cc8974fc7b1ba31fc3`, métriques `3be45e6366ae28fd40138a620dc955d21ab0c8df`.

## Événement Gmail 1a0b148e1a4a90f2

- Traité à : `2026-09-17T23:32:36+02:00`.
- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b148e1a4a90f2:message_added`.
- Message / fil : `1a0b148e1a4a90f2` / `1a0b148e1a4a90f2`.
- History ID source : `9125455`.
- Expéditeur : `LinkedIn <updates-noreply@linkedin.com>`.
- Objet : `Coopérative U PDG recently posted`.
- Classification : `HORS_CAMPAGNE`.
- Motif : notification automatique LinkedIn concernant une publication du PDG de Coopérative U, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b148e1a4a90f2|1a0b148e1a4a90f2`.
- Preuve fournisseur avant action : `INBOX`, `CATEGORY_UPDATES`, `UNREAD`.
- Action vérifiée : libellé `Campagne/Hors campagne` appliqué (`Label_5`) et `UNREAD` retiré ; état final `INBOX`, `CATEGORY_UPDATES`, `Label_5`.
- Effet de séquence : aucun ; aucune file créée ; aucun envoi.
- Persistance : état `c5efc542c7d652dda403b6d7562e968c9c58095c`, métriques `7ec89b3534aabf1e01d8a7b8dcc410514c5a749d`.

## Événement Gmail 1a0b172a769cb5f0

- Traité à : `2026-09-18T00:18:15+02:00`.
- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b172a769cb5f0:message_added`.
- Message / fil : `1a0b172a769cb5f0` / `1a0b172a769cb5f0`.
- History ID source : `9125642`.
- Expéditeur : `Call of Duty <callofduty@comms.activision.com>`.
- Objet : `Everything Has Led Here. Prepare for Modern Warfare 4.`.
- Classification : `HORS_CAMPAGNE`.
- Motif : email promotionnel automatique Call of Duty / Activision annonçant Modern Warfare 4, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b172a769cb5f0|1a0b172a769cb5f0`.
- Preuve fournisseur avant action : `INBOX`, `CATEGORY_PROMOTIONS`, `UNREAD`.
- Action vérifiée : libellé `Campagne/Hors campagne` appliqué (`Label_5`) et `UNREAD` retiré ; état final `INBOX`, `CATEGORY_PROMOTIONS`, `Label_5`.
- Effet de séquence : aucun ; aucune file créée ; aucun envoi.
- Persistance : état `e8fab2dc8443d9d2357c3ee56c8f01e1dc38eec8`, métriques `59191d1feec2d34f5f9cac26914282a85db9c931`.

## Événement Gmail 1a0b187211d9a140

- Traité à : `2026-09-18T00:40:42+02:00`.
- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b187211d9a140:message_added`.
- Message / fil : `1a0b187211d9a140` / `1a0b187211d9a140`.
- History ID source : `9125784`.
- Expéditeur : `Indeed <donotreply@jobalert.indeed.com>`.
- Objet : `Alternant Support Applicatif POS - H/F à Zucchetti France. 13 offres d'emploi supplémentaires réseau (Île-de-France)`.
- Classification : `HORS_CAMPAGNE`.
- Motif : alerte automatique Indeed présentant des offres d’emploi en alternance dans le réseau et le support informatique, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b187211d9a140|1a0b187211d9a140`.
- Preuve fournisseur avant action : `INBOX`, `CATEGORY_UPDATES`, `UNREAD`.
- Action vérifiée : libellé `Campagne/Hors campagne` appliqué (`Label_5`) et `UNREAD` retiré ; état final `INBOX`, `CATEGORY_UPDATES`, `Label_5`.
- Effet de séquence : aucun ; aucune file créée ; aucun envoi.
- Persistance : état `c5d80b6a7354594e8f125d6216f8151084836c3c`, métriques `f58f640987f71a08dbfa4149c76e05752738d28e`.

## Événement Gmail 1a0b18a271413840

- Traité à : `2026-09-18T00:43:57+02:00`.
- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b18a271413840:message_added`.
- Message / fil : `1a0b18a271413840` / `1a0b0e70d16a1936`.
- History ID source : `9125885`.
- Expéditeur : `London Toxic Party <no-reply@fatsomamail.com>`.
- Objet : `London Toxic Party just announced an event`.
- Classification : `HORS_CAMPAGNE`.
- Motif : nouvelle notification promotionnelle automatique annonçant un événement London Toxic Party dans un fil déjà classé hors campagne, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b18a271413840|1a0b0e70d16a1936`.
- Preuve fournisseur avant action : `SPAM`, `CATEGORY_PROMOTIONS`, `UNREAD`.
- Correspondance historique : le fil `1a0b0e70d16a1936` contenait déjà le message `1a0b0e70d16a1936`, classé hors campagne ; le nouvel événement et son nouveau message ont été conservés séparément.
- Action vérifiée : libellé `Campagne/Hors campagne` appliqué (`Label_5`) et `UNREAD` retiré ; état final `SPAM`, `CATEGORY_PROMOTIONS`, `Label_5`.
- Effet de séquence : aucun ; aucune file créée ; aucun envoi.
- Persistance : état `e5eb25855f00c9ff532330c790a69ed567f27d09`, métriques `d86248e0c352d79dd358b5e926c53ed55fbe807e`.

## Contrôle LinkedIn 2026-09-18T01:23:52+02:00

- Trace : `LINKEDIN_CONTROL_20260918_012352`.
- Capacité : navigateur LinkedIn authentifié confirmé ; aucune alerte, restriction ou CAPTCHA.
- Sources contrôlées : Relations triées par ajouts récents, boîte de réception récente, fils exacts BANK-206, BANK-213, BANK-175 et BANK-235, puis composeurs exacts BANK-381, BANK-373, BANK-385 et BANK-399.
- Acceptations déjà enregistrées sans ouverture confirmée : BANK-381, BANK-373, BANK-385 et BANK-399 restent les dernières acceptations de campagne ; leurs `first_observed_at` historiques sont conservés.
- Réponses humaines / entretiens / refus nouveaux : aucun.
- FU1 : chaque fil exact contient uniquement le message initial du 14 septembre ; aucune réponse humaine ni FU1 déjà envoyée.
- Ouvertures : les quatre composeurs sont vides, les identités et relations de premier niveau sont confirmées ; aucun premier message déjà envoyé.
- Relation hors campagne : Mohamed Bellahcene reste correctement exclu, sans correspondance dans le registre et sans action.
- Actions externes : aucune. Arrêt quotidien après 17 h 30 appliqué ; prochain créneau autorisé le 18 septembre à 08 h 30.
- Report conservé : 4 ouvertures et 4 FU1.
- Incident technique : une expiration de session de contrôle, récupérée lors de la première reconnexion ; aucune perte d’état et aucun second essai requis.
- Persistance : état `a090de0ef8b832d082987ee7540a70f6c5864243`, métriques `842dd851354a364c682d2cf5b14fde3c2daf33cf`.

## Événement Gmail 1a0b1b6ba127f901

- Traité à : `2026-09-18T01:32:39+02:00`.
- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b1b6ba127f901:message_added`.
- Message / fil : `1a0b1b6ba127f901` / `1a0b1b6ba127f901`.
- History ID source : `9125925`.
- Expéditeur : `LinkedIn <messages-noreply@linkedin.com>`.
- Objet : `👤 You may know Pierre Monnet`.
- Classification : `HORS_CAMPAGNE`.
- Motif : notification automatique LinkedIn de suggestion de relation, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b1b6ba127f901|1a0b1b6ba127f901`.
- Preuve fournisseur avant action : `INBOX`, `CATEGORY_SOCIAL`, `UNREAD`.
- Action vérifiée : libellé `Campagne/Hors campagne` appliqué (`Label_5`) et `UNREAD` retiré ; état final `INBOX`, `CATEGORY_SOCIAL`, `Label_5`.
- Effet de séquence : aucun ; aucune file créée ; aucun envoi.
- Persistance : état `92a545c48c9a980d60de766ecb42f12be1415f7b`, métriques `614e86a64565709099349d0f5eecfcd15a4d0263`.


## Événement Gmail 1a0b1c13362f1624

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b1c13362f1624:message_added`
- Message / fil : `1a0b1c13362f1624` / `1a0b1c13362f1624`
- Historique source : `9126026`
- Expéditeur : `Groupe Crédit Agricole <groupecreditagricole@profils.org>`
- Objet : `Une nouvelle offre correspond à vos recherches`
- Classification : `HORS_CAMPAGNE`
- Motif : alerte automatique du site de recrutement Crédit Agricole annonçant plusieurs nouvelles offres, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b1c13362f1624|1a0b1c13362f1624`
- Libellés avant : `UNREAD`, `CATEGORY_UPDATES`, `INBOX`
- Libellés finaux : `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX`
- Action confirmée : libellé appliqué et message marqué comme lu.
- Effet campagne : aucun ; aucune file ou séquence modifiée, aucun envoi.
- Persistance d’état : `817285821727558fa34a77973e26e8be8351d9ce`


## Contrôle LinkedIn authentifié — 18 septembre 2026 à 01 h 51

- Capacité réellement testée : session LinkedIn authentifiée ; pages Relations et Messagerie accessibles.
- Relations triées par ajouts récents : aucune nouvelle acceptation de campagne après BANK-399 Zakaria El Jedoui. Mohamed Bellahcene reste hors campagne et déjà enregistré comme tel.
- Messagerie : aucun nouveau message humain de campagne ni entretien ; le seul non-lu visible est un message sponsorisé hors campagne.
- Ouvertures recontrôlées : BANK-381 Omayma BEN ABOUBOU, BANK-373 Melika KHELIL, BANK-385 Raphael Samama et BANK-399 Zakaria El Jedoui. Destinataires visibles, composeurs vides, boutons Envoyer désactivés, aucun message initial détecté.
- FU1 recontrôlées : BANK-206 Anouar KOUROUT, BANK-213 Divyanshu Gupta, BANK-175 Mohamed YAKOUBOU et BANK-235 Sonia IMREK. Chaque fil exact contient seulement le message initial du 14 septembre ; aucune réponse humaine et aucune FU1.
- Fenêtre : contrôle effectué après l’arrêt quotidien de 17 h 30 ; aucun envoi autorisé. Les huit actions restent reportées au 18 septembre à 08 h 30.
- Résultat : `NO_NEW_EVENT_FOUR_OPENINGS_AND_FOUR_FU1_RETAINED_FOR_0830`.
- Persistance : état `45fd293bd84780f280b63aac328d4c48dffed9b3`.


## Événement Gmail 1a0b1dc6adb47593

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b1dc6adb47593:message_added`
- Message / fil : `1a0b1dc6adb47593` / `1a0b1dc6adb47593`
- Historique source : `9126124`
- Expéditeur : `Votre Assurance Maladie <assurance-maladie@info.ameli.fr>`
- Objet : `Information de paiement`
- Classification : `HORS_CAMPAGNE`
- Motif : notification automatique personnelle de l’Assurance Maladie relative à un paiement ou remboursement, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b1dc6adb47593|1a0b1dc6adb47593`
- Libellés avant : `UNREAD`, `IMPORTANT`, `CATEGORY_UPDATES`, `INBOX`
- Libellés finaux : `IMPORTANT`, `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX`
- Action confirmée : libellé appliqué et message marqué comme lu.
- Effet campagne : aucun ; aucune file ou séquence modifiée, aucun envoi.
- Persistance d’état : `14120e6c87e4e997f20896916aab2915a5cc72b1`


## Contrôle LinkedIn 2026-09-18 03:25 Europe/Paris

- Mode : lecture et rapprochement authentifiés après l’arrêt quotidien ; aucune action externe autorisée à cette heure.
- Capacité : accès réel aux relations et à la messagerie LinkedIn confirmé.
- Relations récentes : aucune nouvelle acceptation de campagne après BANK-399 ; BANK-381, BANK-373, BANK-385 et BANK-399 restent les quatre ouvertures non envoyées.
- Messagerie : aucune nouvelle réponse humaine ni proposition d’entretien de campagne ; le seul non-lu visible reste un message sponsorisé hors campagne.
- Ouvertures : composeurs vides pour BANK-381, BANK-373, BANK-385 et BANK-399 ; bouton Envoyer désactivé ; aucune ouverture déjà envoyée détectée.
- FU1 : fils exacts BANK-206, BANK-213, BANK-175 et BANK-235 contrôlés ; seul le message initial du 14 septembre est visible, sans réponse ni FU1.
- Actions dues : 4 ouvertures et 4 FU1 conservées avec échéance reportée au 18 septembre 2026 à 08:30 Europe/Paris.
- Envois : 0 message, 0 relance, 0 invitation ; aucune réservation consommée.
- Récupérations techniques : 1, après chargement incomplet d’un composeur ; contrôle confirmé au second affichage.
- Résultat : `NO_NEW_EVENT_FOUR_OPENINGS_AND_FOUR_FU1_RETAINED_FOR_0830`.
- Persistance : état `968d60084aa2256a51f6c922fca2439d7e5b30ba` ; métriques `adad4b633202bdb62475ba1f66779e5049dbec02`.


## Contrôle LinkedIn 2026-09-18 04:43 Europe/Paris

- Mode : lecture et rapprochement authentifiés après l’arrêt quotidien ; aucune action externe autorisée à cette heure.
- Capacité : accès réel aux relations et à la messagerie LinkedIn confirmé.
- Relations récentes : aucune nouvelle acceptation de campagne après BANK-399 ; BANK-381, BANK-373, BANK-385 et BANK-399 restent les quatre ouvertures non envoyées.
- Messagerie : aucune nouvelle réponse humaine ni proposition d’entretien de campagne ; le seul non-lu visible reste un message sponsorisé hors campagne.
- Ouvertures : composeurs vides pour BANK-381, BANK-373, BANK-385 et BANK-399 ; bouton Envoyer désactivé ; aucune ouverture déjà envoyée détectée.
- FU1 : fils exacts BANK-206, BANK-213, BANK-175 et BANK-235 contrôlés ; seul le message initial du 14 septembre est visible, sans réponse ni FU1.
- Actions dues : 4 ouvertures et 4 FU1 conservées avec échéance reportée au 18 septembre 2026 à 08:30 Europe/Paris.
- Envois : 0 message, 0 relance, 0 invitation ; aucune réservation consommée.
- Récupérations techniques : 1, après chargement incomplet du composeur BANK-381 ; contrôle confirmé au second affichage.
- Résultat : `NO_NEW_EVENT_FOUR_OPENINGS_AND_FOUR_FU1_RETAINED_FOR_0830`.
- Persistance : état `a57278ad36b26868614181665f087889dac630aa` ; métriques `e8af49150d34b413f3bce97ba3d896c7fb55659b`.


## Événement Gmail 1a0b281c96600d8d

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b281c96600d8d:message_added`
- Message / fil : `1a0b281c96600d8d` / `1a0b281c96600d8d`
- Historique source : `9126243`
- Expéditeur : `PETIT BATEAU <no-reply@newsletters.crm-petitbateau.com>`
- Objet : `Des sous-vêtements tout doux pour tous les jours`
- Classification : `HORS_CAMPAGNE`
- Motif : newsletter promotionnelle automatique consacrée aux produits et au programme de fidélité Petit Bateau, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b281c96600d8d|1a0b281c96600d8d`
- Libellés avant : `UNREAD`, `CATEGORY_PROMOTIONS`, `INBOX`
- Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX`
- Action confirmée : libellé appliqué et message marqué comme lu.
- Effet campagne : aucun ; aucune file ou séquence modifiée, aucun envoi.
- Persistance d’état : `efef23fdc45fc515bfa430ed22ed4ed00310b3b5`
- Persistance métriques : `c139f586573708bff918d2e1ebc3bbb72d58cc05`


## Événement Gmail 1a0b29d9f33097e9

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b29d9f33097e9:message_added`
- Message / fil : `1a0b29d9f33097e9` / `1a0b29d9f33097e9`
- Historique source : `9126345`
- Expéditeur : `Ai Everything Abu Dhabi <newsletter@event.aieverythingglobal.com>`
- Objet : `World’s Largest AI-First Expo & Summit Puts Abu Dhabi at the Centre of AI`
- Classification : `HORS_CAMPAGNE`
- Motif : newsletter promotionnelle automatique consacrée à un événement sur l’intelligence artificielle à Abu Dhabi, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b29d9f33097e9|1a0b29d9f33097e9`
- Libellés avant : `UNREAD`, `CATEGORY_PROMOTIONS`, `SPAM`
- Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `SPAM`
- Action confirmée : libellé appliqué et message marqué comme lu.
- Effet campagne : aucun ; aucune file ou séquence modifiée, aucun envoi.
- Persistance d’état : `5756010e3c614f168114db590f38572ff0c5d858`
- Persistance métriques : `e7ae2eb086357692de2137a437a3bd6c790a0482`

## Événement Gmail 1a0b2b486fb91bea

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b2b486fb91bea:message_added`
- Message / fil : `1a0b2b486fb91bea` / `1a0b2b486fb91bea`
- Historique source : `9126374`
- Historique après action Gmail : `9126426`
- Expéditeur : `Microsoft <no-reply@m.learn.coursera.org>`
- Objet : `New: Microsoft Junior QA and Software Tester Certificate on Coursera`
- Classification : `HORS_CAMPAGNE`
- Motif : newsletter promotionnelle automatique annonçant une certification QA et test logiciel sur Coursera, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b2b486fb91bea|1a0b2b486fb91bea`
- Libellés avant : `UNREAD`, `CATEGORY_PROMOTIONS`, `INBOX`
- Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX`
- Action confirmée : libellé appliqué et message marqué comme lu.
- Effet campagne : aucun ; aucune file ou séquence modifiée, aucun envoi.
- Persistance d’état : `4489157e0d65f01ebfed3fde1acc4453d1a2ba9f`
- Persistance métriques : `d1fa7f84842e1b3a2a561cb65dcbf9eff0e513eb`

## Événement Gmail 1a0b2b8bedd38b26

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b2b8bedd38b26:message_added`
- Message / fil : `1a0b2b8bedd38b26` / `1a0b2b8bedd38b26`
- Historique source : `9126453`
- Historique après action Gmail : `9126481`
- Expéditeur : `Doctolib <cNNrsiHz@gzsnodmlr.us>`
- Objet : `yannebrou,   Votre Medicare Kit Doctolib vous attend`
- Classification : `HORS_CAMPAGNE`
- Motif : message promotionnel indésirable usurpant l’identité de Doctolib, provenant d’un domaine non officiel et sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b2b8bedd38b26|1a0b2b8bedd38b26`
- Libellés avant : `UNREAD`, `CATEGORY_PROMOTIONS`, `SPAM`
- Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `SPAM`
- Action confirmée : libellé appliqué et message marqué comme lu ; Spam conservé.
- Effet campagne : aucun ; aucune file ou séquence modifiée, aucun envoi.
- Persistance d’état : `a4025dbe9d41121891d9b82f66bef2f3619b8f11`
- Persistance métriques : `54030c7740f096b3a41c8a3264f9e4244c5ce7be`

## Contrôle LinkedIn 2026-09-18 06:19 Europe/Paris

- Mode : lecture et rapprochement authentifiés avant le créneau d’action de 08:30 ; aucune action externe effectuée.
- Capacité : accès réel aux relations et à la messagerie LinkedIn confirmé.
- Relations récentes : aucune nouvelle acceptation de campagne après BANK-399 ; BANK-381, BANK-373, BANK-385 et BANK-399 restent les quatre ouvertures non envoyées. Mohamed Bellahcene est observé hors campagne.
- Messagerie : aucune nouvelle réponse humaine ni proposition d’entretien de campagne ; le seul non-lu visible reste un message sponsorisé hors campagne.
- Ouvertures : composeurs exacts visibles et vides pour BANK-381, BANK-373, BANK-385 et BANK-399 ; bouton Envoyer désactivé ; aucune ouverture LinkedIn déjà envoyée détectée.
- FU1 : fils exacts BANK-206, BANK-213, BANK-175 et BANK-235 contrôlés ; seul le message initial du 14 septembre est visible, sans réponse ni FU1.
- Deux boîtes : aucune réponse entrante associée à ces huit contacts dans Gmail ou Outlook ; les résultats Outlook visibles sont uniquement des messages sortants déjà confirmés pour certains contacts.
- Actions dues : 4 ouvertures et 4 FU1 conservées avec échéance reportée au 18 septembre 2026 à 08:30 Europe/Paris.
- Envois : 0 message, 0 relance, 0 invitation ; aucune réservation consommée.
- Récupérations techniques : 1, après rendu incomplet du premier composeur ; les quatre composeurs ont ensuite été contrôlés et confirmés vides.
- Résultat : `NO_NEW_EVENT_FOUR_OPENINGS_AND_FOUR_FU1_RETAINED_FOR_0830`.
- Persistance : état `177242fac8e54d25f9a0e37ac8c14e80b101ff01` ; métriques `ab2409117cd64fb9209456f0a163d3c91f1b2d63`.

## Événement Gmail 1a0b2e38a15f7062

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b2e38a15f7062:message_added`
- Message / fil : `1a0b2e38a15f7062` / `1a0b2e38a15f7062`
- Historique source : `9126490`
- Historique après action Gmail : `9126592`
- Expéditeur : `"L'Usine Digitale" <usine-digitale@b2b.infopro-digital.com>`
- Objet : `Salesforce embrasse OpenAI et Anthropic, mais sans baisser sa garde`
- Classification : `HORS_CAMPAGNE`
- Motif : newsletter éditoriale automatique consacrée à Salesforce, OpenAI et Anthropic, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b2e38a15f7062|1a0b2e38a15f7062`
- Libellés avant : `UNREAD`, `CATEGORY_UPDATES`, `INBOX`
- Libellés finaux : `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX`
- Action confirmée : libellé appliqué et message marqué comme lu.
- Effet campagne : aucun ; aucune file ou séquence modifiée, aucun envoi.
- Persistance d’état : `d110f3ef3e61e0d037ab748e6de2c0a522c8ffe4`
- Persistance métriques : `4784372303cf37f8dce18b65df1e21573d510d4c`

## Événement Gmail 1a0b2e8f76d1e094

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b2e8f76d1e094:message_added`
- Message / fil : `1a0b2e8f76d1e094` / `1a0b2e8f76d1e094`
- Historique source : `9126626`
- Historique après action Gmail : `9126705`
- Expéditeur : `Lumosity <info@notifications.lumosity.com>`
- Objet : `Your Daily Training Reminder`
- Classification : `HORS_CAMPAGNE`
- Motif : rappel automatique invitant à effectuer l’entraînement quotidien Lumosity, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b2e8f76d1e094|1a0b2e8f76d1e094`
- Libellés avant : `UNREAD`, `CATEGORY_UPDATES`, `INBOX`
- Libellés finaux : `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX`
- Action confirmée : libellé appliqué et message marqué comme lu.
- Effet campagne : aucun ; aucune file ou séquence modifiée, aucun envoi.
- Persistance d’état : `07d97caf452a4524f0c0db12959f60f6ab1889ab`
- Persistance métriques : `95a9bf72e202c5576a5ca3edfc12dd92d4cf6f70`

## Contrôle LinkedIn 2026-09-18 07:23 Europe/Paris

- Mode : lecture et rapprochement authentifiés avant le créneau d’action de 08:30 ; aucune action externe effectuée.
- Capacité : accès réel aux relations et à la messagerie LinkedIn confirmé.
- Relations récentes : aucune nouvelle acceptation de campagne après BANK-399 ; BANK-381, BANK-373, BANK-385 et BANK-399 restent les quatre ouvertures non envoyées. Mohamed Bellahcene reste hors campagne.
- Messagerie : aucune nouvelle réponse humaine ni proposition d’entretien de campagne ; le seul non-lu visible reste un message sponsorisé hors campagne.
- FU1 : fils exacts BANK-206, BANK-213, BANK-175 et BANK-235 contrôlés ; seul le message initial du 14 septembre est visible, sans réponse ni FU1.
- Ouvertures : relations de premier niveau reconfirmées. Les preuves de composeurs vides du contrôle de 06:19 sont conservées ; les routes de composition n’ont pas exposé le panneau cible durant ce passage, donc une revalidation exacte reste obligatoire à 08:30 avant tout envoi.
- Deux boîtes : Gmail ne contient aucune réponse humaine entrante associée à ces huit contacts ; Outlook ne contient aucun message reçu le 18 septembre. Les résultats Gmail visibles sont des rebonds permanents déjà classés.
- Actions dues : 4 ouvertures et 4 FU1 conservées avec échéance reportée au 18 septembre 2026 à 08:30 Europe/Paris.
- Envois : 0 message, 0 relance, 0 invitation ; aucune réservation consommée.
- Récupérations techniques : 1 attente bornée après limitation transitoire Outlook, puis recherche terminée sans nouveau message.
- Résultat : `NO_NEW_EVENT_FOUR_OPENINGS_AND_FOUR_FU1_RETAINED_FOR_0830`.
- Persistance : état `05cd76c6366205ceefba7ebed7d2fc3fac95b6e1` ; métriques `a7e3e57fd5ce099173c0815ad89679e0087c53a9`.

## Événement Gmail 1a0b30052fbf8406

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b30052fbf8406:message_added`
- Message / fil : `1a0b30052fbf8406` / `1a0b30052fbf8406`
- Historique source : `9126750`
- Historique après action Gmail : `9126817`
- Expéditeur : `LinkedIn <messages-noreply@linkedin.com>`
- Objet : `Giorgia Meloni, Presidente del Consiglio dei Ministri della Repubblica Italiana, is popular in your network`
- Classification : `HORS_CAMPAGNE`
- Motif : notification automatique LinkedIn de recommandation de contenu et de personnalités populaires dans le réseau, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b30052fbf8406|1a0b30052fbf8406`
- Libellés avant : `UNREAD`, `CATEGORY_SOCIAL`, `INBOX`
- Libellés finaux : `CATEGORY_SOCIAL`, `Campagne/Hors campagne`, `INBOX`
- Action confirmée : libellé appliqué et message marqué comme lu.
- Effet campagne : aucun ; aucune file ou séquence modifiée, aucun envoi.
- Persistance d’état : `a553275ee7fb0344b647fd7c2a7dcbb843aabb9d`
- Persistance métriques : `ca7bd165e65a8bf463b34d5de90ac181fc0d73f6`


## Événement Gmail 1a0b30760d172560

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b30760d172560:message_added`
- Message / fil : `1a0b30760d172560` / `1a0b30760d172560`
- Historique source : `9126847`
- Historique après action Gmail : `9126922`
- Expéditeur : `Medium Daily Digest <noreply@medium.com>`
- Objet : `Stop Wasting Cash on These 10 Overpriced Modern Lifestyle Habits Today | Rahul K. in Activated Thinker`
- Classification : `HORS_CAMPAGNE`
- Motif : digest éditorial automatique de Medium proposant des articles recommandés, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b30760d172560|1a0b30760d172560`
- Libellés avant : `UNREAD`, `CATEGORY_UPDATES`, `INBOX`
- Libellés finaux : `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX`
- Action confirmée : libellé appliqué et message marqué comme lu.
- Effet campagne : aucun ; aucune file ou séquence modifiée, aucun envoi.
- Persistance d’état : `cc9c11f968983fd2ce2dacce3b29e25e44c7691f`
- Persistance métriques : `d4fe86467c89adaf54c50e2840951f801ff7b907`

## Événement Gmail 1a0b30b2cc45af1d

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b30b2cc45af1d:message_added`
- Message / fil : `1a0b30b2cc45af1d` / `1a0b30b2cc45af1d`
- Historique source : `9126954`
- Historique après action Gmail : `9127028`
- Expéditeur : `Newsletter BNP Paribas <newsletter+14@tradingcentral.com>`
- Objet : `Morning Meeting | Exosens | Sodexo | JCDecaux | Vinci | Bolloré vendredi 18 septembre 2026`
- Classification : `HORS_CAMPAGNE`
- Motif : newsletter financière automatique BNP Paribas / Trading Central présentant des perspectives de marché quotidiennes, sans lien avec une réponse, une absence ou un rebond de la campagne de candidature.
- Clé d’idempotence : `gmail|outside_campaign|1a0b30b2cc45af1d|1a0b30b2cc45af1d`
- Libellés avant : `UNREAD`, `CATEGORY_UPDATES`, `INBOX`
- Libellés finaux : `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX`
- Action confirmée : libellé appliqué et message marqué comme lu.
- Effet campagne : aucun ; aucune file ou séquence modifiée, aucun envoi.
- Persistance d’état : `563b39486f19f69ffcfc8742f00089da488736e7`
- Persistance métriques : `ade1d38550ca8e1d83029c7f813f664168294aad`

## Événement Gmail 1a0b31b503ae97c4

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b31b503ae97c4:message_added`
- Message / fil : `1a0b31b503ae97c4` / `1a0b31b503ae97c4`
- Historique source : `9127065`
- Historique après action Gmail : `9127132`
- Expéditeur : `Incubateur HEC Paris <contact@incubateur.hec.fr>`
- Objet : `[Webinar] your budget was built once. Then forgotten. 📉`
- Classification : `HORS_CAMPAGNE`
- Motif : invitation promotionnelle automatique à un webinaire budgétaire, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b31b503ae97c4|1a0b31b503ae97c4`
- Libellés avant : `CATEGORY_PROMOTIONS`, `UNREAD`, `INBOX`
- Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX`
- Action confirmée : libellé appliqué et message marqué comme lu.
- Effet campagne : aucun ; aucune file ou séquence modifiée, aucun envoi.
- Persistance d’état : `42e4d1dd6f274549dd5526b4f78d0942c532637f`
- Persistance métriques : `2ba43578addd063ac4be919fa620612c371a0121`

## Événement Gmail 1a0b33668d347c92

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b33668d347c92:message_added`
- Message / fil : `1a0b33668d347c92` / `1a0b33668d347c92`
- Historique source : `9127248`
- Historique après action Gmail : `9127317`
- Expéditeur : `"Jean & Jody" <momentum@libertywebi.com>`
- Objet : `on s’appelle ?`
- Classification : `HORS_CAMPAGNE`
- Motif : email promotionnel automatique invitant à réserver un appel commercial Liberty Webi et consulter des replays, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b33668d347c92|1a0b33668d347c92`
- Libellés avant : `UNREAD`, `CATEGORY_UPDATES`, `INBOX`
- Libellés finaux : `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX`
- Action confirmée : libellé appliqué et message marqué comme lu.
- Effet campagne : aucun ; aucune file ou séquence modifiée, aucun envoi.
- Persistance d’état : `56a22f21468e50d768b90c96ade6b89dab2cfe50`
- Persistance métriques : `4f18f852fb5477134bf9de4ce68889678ed4408b`

## Événement Gmail 1a0b3474bdc5a720

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b3474bdc5a720:message_added`
- Message / fil : `1a0b3474bdc5a720` / `1a0b3474bdc5a720`
- Historique source : `9127681`
- Historique après action Gmail : `9128037`
- Contact : `BANK-146` — Antoine Delestre — `antoine.delestre@natixis.com`
- Objet : `Réponse automatique : Candidature spontanée – Business Analyst Transformation & Opérations – Yann-Emmanuel BROU`
- Classification : `ABSENCE_AUTOMATIQUE`
- Motif : en-tête `Auto-Submitted: auto-generated` et texte « Out of office until September 22nd » ; les six personnes citées sont des contacts de continuité et ne doivent pas être contactées automatiquement.
- Clé d’idempotence : `BANK-146|gmail|automatic_absence|1a0b3474bdc5a720`
- Libellés avant : `UNREAD`, `CATEGORY_PERSONAL`, `INBOX`
- Libellés finaux : `Campagne/Absence automatique`, `Campagne/Redirection`, `CATEGORY_PERSONAL`, `INBOX`
- Action confirmée : deux libellés appliqués et message marqué comme lu.
- Effet séquence : FU1 reste `SENT_CONFIRMED` ; FU2 passe à `SUSPENDED_AUTOMATIC_ABSENCE`, reportée au 23 septembre 2026 à 08 h 49 (prochain jour ouvré après le retour annoncé).
- Réponse humaine : aucune. Courtoisie ou message envoyé : aucun. Action manuelle créée : aucune.
- Persistance d’état : `6b5ec921aba8c4da02cffe50f6cc97a6a17802ac`
- Persistance métriques : `28eb65f59c618525797120f9d2603e7fea3c0a0b`

## Contrôle LinkedIn 2026-09-18T08:59:42+02:00

- Capacité réelle : navigateur LinkedIn authentifié, lecture des relations et de la messagerie disponible ; envoi soumis à une confirmation obligatoire au moment de l’action.
- Relations récentes : Zakaria El Jedoui, Raphael Samama, Omayma BEN ABOUBOU et Melika KHELIL restent les quatre acceptations de campagne les plus récentes ; aucune nouvelle acceptation de campagne. Mohamed Bellahcene est observé mais reste hors registre de campagne.
- Boîte LinkedIn : aucune nouvelle réponse humaine ou proposition d’entretien ; un seul non-lu sponsorisé, exclu.
- Gmail : recherche complète des adresses enregistrées des huit contacts, 0 message entrant.
- Outlook : contrôle des messages reçus le 18 septembre après une reprise sur limitation transitoire ; 3 messages, tous hors campagne, 0 correspondant aux huit contacts.
- Ouvertures dues, relations de premier niveau et composeurs vides confirmés : `BANK-381`, `BANK-373`, `BANK-385`, `BANK-399`.
- FU1 dues, fils exacts avec un seul événement initial de Yann et aucune réponse/FU1 : `BANK-206`, `BANK-213`, `BANK-175`, `BANK-235`.
- Clés d’idempotence d’ouverture : `BANK-381|linkedin|initial_linkedin_message|new:ACoAAEF41tEBnXf9bh1YeQ0FD96XlNWLzzGrfic`, `BANK-373|linkedin|initial_linkedin_message|new:ACoAAA77d8sBib3grflQbl1HSsXU3sujwvegvBo`, `BANK-385|linkedin|initial_linkedin_message|new:ACoAAA5XML8BXQRdNuRfaQJM2YDWN7UFi5Cnduw`, `BANK-399|linkedin|initial_linkedin_message|new:ACoAAAXqGVwB0iaPRSxC1NBnezkVOX_Q1UZ3SRQ`.
- Clés d’idempotence FU1 : `BANK-206|linkedin|follow_up_1|2-OGM0NTNmNDgtN2I0MS00NDcyLTgyMDUtYWZkN2EyMDZlMjNmXzEwMA==`, `BANK-213|linkedin|follow_up_1|2-ZGZjZGZlMzktNGU3ZC00NTAxLThlOTktMzJmNWI2MDlkMTdlXzEwMA==`, `BANK-175|linkedin|follow_up_1|2-NjJiOWU4MGUtZWE0OC00MTMzLWFlYzItMzU3NjlmMmE3ZTRlXzEwMA==`, `BANK-235|linkedin|follow_up_1|2-NTdjYTZkMWYtMzRlZS00ZmE2LTliMDEtYmE4NmE3ZWZmOTA0XzEwMA==`.
- Statut des 8 actions : `AWAITING_REQUIRED_TOOL_CONFIRMATION` ; messages exacts conservés dans l’état, aucun texte saisi, aucun envoi tenté, aucun bouton Envoyer activé.
- Invitations : aucune, conformément à l’interdiction de nouvelle invitation après le 17 septembre à 17 h 30.
- Envois confirmés : 0.
- Persistance d’état : `ae342cc048f05eea506074f34904aed90c93cbef`.
- Persistance métriques : `5a86088a5c066ec92a7314b05d53417cb458f3a9`.

## Événement Gmail 1a0b371bc52be41f

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b371bc52be41f:message_added`
- Message / fil : `1a0b371bc52be41f` / `1a0b371bc52be41f`
- Historique source : `9128073`
- Historique après action Gmail : `9128147`
- Expéditeur : `TikTok <notification@service.tiktok.com>`
- Objet : `Restaurant le Manguier posted: crabe poilu tchiaaa 🤤🤤@Keane Donatienne...`
- Classification : `HORS_CAMPAGNE`
- Motif : notification automatique de réseau social signalant une nouvelle publication d’un compte suivi, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b371bc52be41f|1a0b371bc52be41f`
- Libellés avant : `UNREAD`, `CATEGORY_UPDATES`, `INBOX`
- Libellés finaux : `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX`
- Action confirmée : libellé appliqué et message marqué comme lu.
- Effet campagne : aucun ; aucune file ou séquence modifiée, aucun envoi.
- Persistance d’état : `0eb911ae3d185bc6d9e471dafea650b0e5c9b9c0`
- Persistance métriques : `e0d02f91e6b86e5bdcc59ae11a26f50c7e9011fc`

## Événement Gmail 1a0b388813a32b79

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b388813a32b79:message_added`
- Message / fil : `1a0b388813a32b79` / `1a0b388813a32b79`
- Historique source : `9128184`
- Historique après action Gmail : `9128246`
- Expéditeur : `"Dr. Martens" <hello@e.fr.drmartens.com>`
- Objet : `Dr. Martens x Rick Owens`
- Classification : `HORS_CAMPAGNE`
- Motif : newsletter promotionnelle automatique présentant la collaboration avec Rick Owens et de nouvelles silhouettes, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b388813a32b79|1a0b388813a32b79`
- Libellés avant : `CATEGORY_PROMOTIONS`, `UNREAD`, `INBOX`
- Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX`
- Action confirmée : libellé appliqué et message marqué comme lu.
- Effet campagne : aucun ; aucune file ou séquence modifiée, aucun envoi.
- Persistance d’état : `e08743de2fc5f978dd4e0964107d751e150453e4`
- Persistance métriques : `396e3273338f641955ad2083a7f53600f7a75887`


## Événement Gmail 1a0b38a6ef24c8e0

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b38a6ef24c8e0:message_added`
- Message / fil : `1a0b38a6ef24c8e0` / `1a0b38a6ef24c8e0`
- Historique source : `9128288`
- Historique après action Gmail : `9128314`
- Expéditeur : `Cash Converters <communication@siege.cashconverters.fr>`
- Objet : `50 boosters offerts pour les 30 ans de Pokémon — sam 26/09`
- Classification : `HORS_CAMPAGNE`
- Motif : newsletter promotionnelle automatique annonçant une journée Pokémon et des boosters offerts, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b38a6ef24c8e0|1a0b38a6ef24c8e0`
- Libellés avant : `CATEGORY_PROMOTIONS`, `UNREAD`, `SPAM`
- Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `SPAM`
- Action confirmée : libellé appliqué et message marqué comme lu ; Spam conservé.
- Effet campagne : aucun ; aucune file ou séquence modifiée, aucun envoi.
- Persistance d’état : `983846e2d35d571529d1cfcf1872d8e2e74ec8b5`
- Persistance métriques : `396e3273338f641955ad2083a7f53600f7a75887`

## Événement Gmail 1a0b38f475d87372

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b38f475d87372:message_added`
- Message / fil : `1a0b38f475d87372` / `1a0b38f475d87372`
- Historique source : `9128319`
- Historique après action Gmail : `9128385`
- Expéditeur : `"H&M" <newsletter@email.hm.com>`
- Objet : `Shoppez les looks du défilé`
- Classification : `HORS_CAMPAGNE`
- Motif : newsletter promotionnelle automatique présentant les looks d’un défilé, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b38f475d87372|1a0b38f475d87372`
- Libellés avant : `CATEGORY_PROMOTIONS`, `UNREAD`, `INBOX`
- Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX`
- Action confirmée : libellé appliqué et message marqué comme lu.
- Effet campagne : aucun ; aucune file ou séquence modifiée, aucun envoi.
- Persistance d’état : `5894d5fead7cfb3c802eb5bdad195c0f1630e9e0`
- Persistance métriques : `7db1f97bf46029efa747de499883278054eaa132`

## Événement Gmail 1a0b394bf3a6f79a

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b394bf3a6f79a:message_added`
- Message / fil : `1a0b394bf3a6f79a` / `1a0b394bf3a6f79a`
- Historique source : `9128416`
- Historique après action Gmail : `9128489`
- Expéditeur : `Stuart <newsletter@stuart.com>`
- Objet : `10 € offerts sur votre prochaine livraison`
- Classification : `HORS_CAMPAGNE`
- Motif : newsletter promotionnelle automatique proposant une réduction sur une prochaine livraison, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b394bf3a6f79a|1a0b394bf3a6f79a`
- Libellés avant : `CATEGORY_PROMOTIONS`, `UNREAD`, `INBOX`
- Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX`
- Action confirmée : libellé appliqué et message marqué comme lu.
- Effet campagne : aucun ; aucune file ou séquence modifiée, aucun envoi.
- Persistance d’état : `798099bf33edf0dfc4c7a3ff9f22ea6c6e3f85aa`
- Persistance métriques : `812107886181d17db8aa4cd84d7b57895b29e275`

## Événement Gmail 1a0b39634e2052eb

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b39634e2052eb:message_added`
- Message / fil : `1a0b39634e2052eb` / `1a0b39634e2052eb`
- Historique source : `9128523`
- Historique après action Gmail : `9128594`
- Expéditeur : `FlixBus <noreply@travel.mail.flixbus.com>`
- Objet : `Profitez de -15 % sur votre prochain voyage`
- Classification : `HORS_CAMPAGNE`
- Motif : newsletter promotionnelle automatique proposant une réduction sur un prochain voyage, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b39634e2052eb|1a0b39634e2052eb`
- Libellés avant : `CATEGORY_PROMOTIONS`, `UNREAD`, `INBOX`
- Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX`
- Action confirmée : libellé appliqué et message marqué comme lu.
- Effet campagne : aucun ; aucune file ou séquence modifiée, aucun envoi.
- Persistance d’état : `d0cfa3b1e8fcbf9064dc689179f3312324809831`
- Persistance métriques : `a5a2d958966a72732673d7c853d3bd09196756a9`

## Événement Gmail 1a0b39b5dda2d75f

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b39b5dda2d75f:message_added`
- Message / fil : `1a0b39b5dda2d75f` / `1a0b39b5dda2d75f`
- Historique source : `9128661`
- Historique après action Gmail : `9128736`
- Expéditeur : `La Poste <laposte@info.laposte.fr>`
- Objet : `Sécuriser la salle de bain, c'est protéger vos ainés`
- Classification : `HORS_CAMPAGNE`
- Motif : newsletter promotionnelle automatique consacrée aux services seniors et à l’installation d’une douche sécurisée, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b39b5dda2d75f|1a0b39b5dda2d75f`
- Libellés avant : `CATEGORY_PROMOTIONS`, `UNREAD`, `INBOX`
- Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX`
- Action confirmée : libellé appliqué et message marqué comme lu.
- Effet campagne : aucun ; aucune file ou séquence modifiée, aucun envoi.
- Persistance d’état : `3614c381788ca053ce487b65b1284483bdb57495`
- Persistance métriques : `7bb987ba5f0519a2f4f7b0b4627d0b108306d1da`

## Événement Gmail 1a0b3a0b94a3aa65

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b3a0b94a3aa65:message_added`
- Message / fil : `1a0b3a0b94a3aa65` / `1a0b3a0b94a3aa65`
- Historique source : `9128782`
- Historique après action Gmail : `9128857`
- Expéditeur : `Uber Eats <uber@uber.com>`
- Objet : `Satisfy your cravings`
- Classification : `HORS_CAMPAGNE`
- Motif : notification promotionnelle automatique Uber Eats recommandant des restaurants proches, sans lien avec une réponse, une absence ou un rebond de la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b3a0b94a3aa65|1a0b3a0b94a3aa65`
- Libellés avant : `UNREAD`, `CATEGORY_UPDATES`, `INBOX`
- Libellés finaux : `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX`
- Action confirmée : libellé appliqué et message marqué comme lu.
- Effet campagne : aucun ; aucune file ou séquence modifiée, aucun envoi.
- Persistance d’état : `5ac3650cb1fe68c496bb2c547ddd0b958c288f1c`
- Persistance métriques : `cebafbb667107fa4c0aed2fc9c0c7991689b8892`

## Contrôle LinkedIn LINKEDIN_CONTROL_20260918_104015

- Heure : `2026-09-18T10:40:15+02:00`.
- Sources : politique v2.0, amendement `FOLLOWUP_EXECUTION_2026_09_17`, état, registre, modèles actuels, LinkedIn authentifié, Gmail et Outlook.
- Relations : Zakaria, Raphael, Omayma et Melika restent les quatre acceptations de campagne les plus récentes sans ouverture confirmée ; aucune nouvelle acceptation de campagne.
- Messagerie : aucun nouveau message humain de campagne ; un non-lu sponsorisé ignoré.
- FU1 exactes : BANK-206, BANK-213, BANK-175 et BANK-235 contiennent seulement le message initial, sans réponse humaine ni FU1.
- Ouvertures : composeur exact BANK-399 vide et relation de premier niveau confirmée. BANK-381, BANK-373 et BANK-385 restent inchangés sur la preuve exacte de 08:59 ; leur relecture exacte a rencontré un délai d’attente technique, donc aucune saisie ni action n’a été tentée.
- Boîtes : aucun entrant correspondant aux huit contacts dans Gmail ou Outlook ; la limitation transitoire Outlook a été résolue après le délai fournisseur.
- Actions dues : 4 ouvertures et 4 FU1, toutes conservées `AWAITING_REQUIRED_TOOL_CONFIRMATION` avec leurs clés d’idempotence historiques.
- Actions externes : 0 ; aucun message saisi, aucun bouton Envoyer cliqué, aucune invitation.
- Récupérations techniques : 2 maximum atteint pour cette exécution.
- Persistance d’état : `48f06d781a2358cd622dcf3c9568087d9df92a44`.
- Persistance métriques : `7c132b1c8377e9e8d492792114c4bb11d4257f89`.

## Événements Gmail eFinancialCareers — 18 septembre 2026 à 11 h 07

### Message `1a0b3c33db213f73`

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b3c33db213f73:message_added`.
- Message / fil : `1a0b3c33db213f73`.
- Historique source : `9128895` ; historique après action : `9129033`.
- Expéditeur : `eFinancialCareers <no-reply@efinancialcareers.com>`.
- Objet : `Thank you for registering!`.
- Classification : `HORS_CAMPAGNE`.
- Motif : confirmation automatique de création de compte, sans lien avec une réponse, une absence ou un rebond de campagne.
- Clé d’idempotence : `gmail|outside_campaign|1a0b3c33db213f73|1a0b3c33db213f73`.
- Labels avant : `UNREAD`, `CATEGORY_UPDATES`, `INBOX`.
- Labels après : `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX`.
- Action confirmée : libellé appliqué et message marqué comme lu ; aucun lien ouvert.
- État : commit `779a7a6f9c5ac3b1f7b52dff044b732e103fd5a8`.

### Message `1a0b3c33a47ba3bf`

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b3c33a47ba3bf:message_added`.
- Message / fil : `1a0b3c33a47ba3bf`.
- Historique source : `9128962` ; historique après action : `9129070`.
- Expéditeur : `Google <noreply-accounts@google.com>`.
- Objet : `Vous avez partagé certaines données de votre compte Google avec efinancialcareers.fr`.
- Classification : `HORS_CAMPAGNE`.
- Motif : notification automatique de sécurité Google liée à une connexion efinancialcareers.fr, sans lien avec une réponse, une absence ou un rebond de campagne.
- Clé d’idempotence : `gmail|outside_campaign|1a0b3c33a47ba3bf|1a0b3c33a47ba3bf`.
- Labels avant : `UNREAD`, `CATEGORY_UPDATES`, `INBOX`.
- Labels après : `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX`.
- Action confirmée : libellé appliqué et message marqué comme lu ; aucun lien ouvert.
- État : commit `d438dfd1ea106d84d8b24232867570c3a50ec288`.

### Effet sur la campagne

- Aucun contact rapproché, aucune séquence arrêtée ou suspendue.
- Aucune file de courtoisie, de fallback ou de relance créée.
- Aucun email ni message LinkedIn envoyé.
- Journal métrique : commit `327b560f39f871a2d97bf9dc48f2fb59813743b9`.

## Événement Gmail JobLookup — 18 septembre 2026 à 11 h 10

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b3c80c7b65973:message_added`.
- Message / fil : `1a0b3c80c7b65973`.
- Historique source : `9129105` ; historique après action : `9129179`.
- Expéditeur : `Job Alert <noreply@joblookup.com>`.
- Objet : `✉️ Apply today for Software Engineer jobs or check out over 500 related opportunities`.
- Classification : `HORS_CAMPAGNE`.
- Motif : alerte automatique contenant des offres de Software Engineer à Londres, sans lien avec une réponse, une absence ou un rebond de campagne.
- Clé d’idempotence : `gmail|outside_campaign|1a0b3c80c7b65973|1a0b3c80c7b65973`.
- Labels avant : `UNREAD`, `CATEGORY_UPDATES`, `INBOX`.
- Labels après : `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX`.
- Action confirmée : libellé appliqué et message marqué comme lu ; aucun lien ouvert.
- Effet campagne : aucun contact rapproché, aucune séquence arrêtée ou suspendue, aucune file créée et aucun envoi.
- État : commit `0f7525a30aeec29d83df571915fa99bf966476b4`.
- Journal métrique : commit `cb4c333139c422d049571a48d037f16cc6b460ce`.

## Événements Gmail hors campagne — 18 septembre 2026 à 11 h 38

### Meetup

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b3d5cff44a9e4:message_added`.
- Message / fil : `1a0b3d5cff44a9e4`.
- Historique source : `9129264` ; historique après action : `9129602`.
- Expéditeur : `Meetup <info@email.meetup.com>`.
- Objet : `📣 Nouvelle suggestion de groupe :  British ex-pat Group`.
- Classification : `HORS_CAMPAGNE`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b3d5cff44a9e4|1a0b3d5cff44a9e4`.
- Labels après : `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX`.

### Les investisseurs

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b3e13d009dec1:message_added`.
- Message / fil : `1a0b3e13d009dec1`.
- Historique source : `9129529` ; historique après action : `9129605`.
- Expéditeur : `Les investisseurs <newsletter@mail1.les-investisseurs.com>`.
- Objet : `Le ralentissement de l'IA pourrait redistribuer les investissements`.
- Classification : `HORS_CAMPAGNE`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b3e13d009dec1|1a0b3e13d009dec1`.
- Labels après : `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX`.

### Contrôles communs

- Les expéditeurs et contenus ne correspondent pas à une alerte emploi BPCE officielle.
- Messages marqués comme lus ; aucun lien ouvert.
- Aucun rapprochement avec un contact, aucune séquence arrêtée ou suspendue, aucune file créée et aucun envoi.
- État : commit `55f76b6e73f5235111d06dc35a2c4402715b6bcd`.
- Journal métrique : commit `8e77bf3d714e1c8c3ccd833fe35952dfee013c16`.

## Événement Gmail Arnold’s Pump Club — 18 septembre 2026 à 12 h 04

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b3f8febee7983:message_added`.
- Message / fil : `1a0b3f8febee7983`.
- Historique source : `9129649` ; historique après action : `9129725`.
- Expéditeur : `Arnold Schwarzenegger <updates@schwarzenegger.com>`.
- Objet : `Weekly wisdom`.
- Classification : `HORS_CAMPAGNE`.
- Motif : newsletter automatique de santé et bien-être, sans lien avec une alerte BPCE ni avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b3f8febee7983|1a0b3f8febee7983`.
- Labels après : `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX`.
- Action confirmée : libellé appliqué et message marqué comme lu ; aucun lien ouvert.
- Effet campagne : aucun contact rapproché, aucune séquence arrêtée ou suspendue, aucune file créée et aucun envoi.
- État : commit `6df52c5246026de5a9536e293d16b058e4bb88fd`.
- Journal métrique : commit `51fb319060fafe4e571551022d3b1284c339b771`.

## Événements Gmail hors campagne — 18 septembre 2026 à 12 h 32

### Tiege Hanley

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b41130764d344:message_added`.
- Message / fil : `1a0b41130764d344`.
- Historique source : `9129763` ; historique après action : `9129854`.
- Expéditeur : `"🟩 TIEGE HANLEY" <info@tiege.com>`.
- Objet : `Winter Is Coming, Is Your Routine Ready?`.
- Classification : `HORS_CAMPAGNE`.
- Motif : newsletter promotionnelle consacrée à des produits de soin, sans lien avec une alerte BPCE ni avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b41130764d344|1a0b41130764d344`.
- Labels après : `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX`.
- État : commit `71112fdd74ad99afef381bfd8ba4fd8be0acb210`.

### CV-Library

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b4119ab3a4ce0:message_added`.
- Message / fil : `1a0b4119ab3a4ce0`.
- Historique source : `9129831` ; historique après action : `9129888`.
- Expéditeur : `CV-Library <Admin@careers.cv-library.co.uk>`.
- Objet : `20 new Cyber Security Trainee jobs in Croydon`.
- Classification : `HORS_CAMPAGNE`.
- Motif : alerte emploi CV-Library hors BPCE, hors Île-de-France et sans relation avec un retour de campagne.
- Clé d’idempotence : `gmail|outside_campaign|1a0b4119ab3a4ce0|1a0b4119ab3a4ce0`.
- Labels après : `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `SPAM`.
- État : commit `486a9a71df75a06853fd0ab946eac3201294225b`.

### Contrôles communs

- Les expéditeurs réels et les contenus ne correspondent pas à l’alerte officielle BPCE « Analyst ».
- Messages marqués comme lus ; aucun lien ouvert.
- Aucun rapprochement avec un contact, aucune séquence arrêtée ou suspendue, aucune file créée et aucun envoi.
- Journal métrique : commit `f4659e72fc912e29255074112aa761c2b11bde06`.

## Événement Gmail indésirable — 18 septembre 2026 à 12 h 34

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b414ec6de6ad6:message_added`.
- Message / fil : `1a0b414ec6de6ad6`.
- Historique source : `9129895` ; historique après action : `9129916`.
- Expéditeur déclaré : `"𝙎𝙥𝙤𝙩𝙞𝙛𝙮©" <Noreply-Uf7sZCw4@uf7szcw4uf7szcw4.ca>`.
- Objet : `Re: [ yannebrou ] ⏰ Dernière chance pour votre JBL PartyBox .`.
- Classification : `HORS_CAMPAGNE`.
- Motif : faux gain promotionnel Spotify/JBL probable, sans lien avec l’alerte BPCE ni avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b414ec6de6ad6|1a0b414ec6de6ad6`.
- Labels après : `CATEGORY_PERSONAL`, `Campagne/Hors campagne`, `SPAM`.
- Action confirmée : libellé appliqué et message marqué comme lu ; aucun lien ouvert.
- Effet campagne : aucun contact rapproché, aucune séquence arrêtée ou suspendue, aucune file créée et aucun envoi.
- État : commit `287a6c67578caa18470440e672f45d57846cc041`.
- Journal métrique : commit `5acf69aab8d1ddda8b559023511755a5324633b5`.


## Événement Gmail Caroline Merlet — 18 septembre 2026 à 12 h 44

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b41d0ba430e89:message_added`.
- Message / fil : `1a0b41d0ba430e89`.
- Historique source : `9130011` ; historique après action : `9130131`.
- Contact : `BANK-071` — Caroline Merlet.
- Expéditeur : `MERLET Caroline <caroline.merlet@bnpparibas.com>`.
- Objet : `Réponse automatique : [EXTERNAL] Candidature spontanée – Business Analyst Transformation & Opérations – Yann-Emmanuel BROU`.
- Classification : `ABSENCE_AUTOMATIQUE`.
- Clé d’idempotence : `BANK-071|gmail|automatic_absence|1a0b41d0ba430e89`.
- Libellés finaux : `Campagne/Absence automatique`, `CATEGORY_PERSONAL`, `INBOX`.
- Effet campagne : FU2 suspendu jusqu’au 5 octobre 2026 après le retour déclaré ; aucun message sortant par le classificateur.
- État : commit `7dc60a0a8e2ddc388146fee9e157c8a41cf51fa4`.
- Journal métrique : commit `bae79fdceb3401abe7978bc84572fa9f80aa16c9`.

## Événement Gmail Fnac Spectacles — 18 septembre 2026 à 12 h 46

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b41ff094fee3e:message_added`.
- Message / fil : `1a0b41ff094fee3e`.
- Historique source : `9130204` ; historique après action : `9130377`.
- Expéditeur : `Fnac Spectacles <newsletter@newsletter.fnacspectacles.com>`.
- Objet : `Ne passez pas à côté de ces concerts et de ces promos !`.
- Classification : `HORS_CAMPAGNE`.
- Motif : newsletter promotionnelle consacrée à des concerts et promotions, sans lien avec l’alerte BPCE ni avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b41ff094fee3e|1a0b41ff094fee3e`.
- Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX`.
- Action confirmée : libellé appliqué et message marqué comme lu ; aucun lien ouvert.
- Effet campagne : aucun contact rapproché, aucune séquence arrêtée ou suspendue, aucune file créée et aucun envoi.
- État : commit `f2c2152331ffb98b34ecececbe40cf217e701218`.
- Journal métrique : commit `0ba8c99b39577ffe887c213feb0806a1afd16768`.

## Événement Gmail KPRC 2 — 18 septembre 2026 à 13 h 04

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b42ec54134ba0:message_added`.
- Message / fil : `1a0b42ec54134ba0`.
- Historique source : `9130741` ; historique après action : `9130838`.
- Expéditeur : `KPRC 2 <kprc2@newsletters.click2houston.com>`.
- Objet : `2 Newsletter: Harris County approves largest property tax hike in county history`.
- Classification : `HORS_CAMPAGNE`.
- Motif : newsletter d’actualité locale sur Houston et le comté de Harris, sans lien avec l’alerte BPCE ni avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b42ec54134ba0|1a0b42ec54134ba0`.
- Libellés finaux : `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX`.
- Action confirmée : libellé appliqué et message marqué comme lu ; aucun lien ouvert.
- Effet campagne : aucun contact rapproché, aucune séquence arrêtée ou suspendue, aucune file créée et aucun envoi.
- État : commit `d4bd642d6f3c50580a5d767f6cfc4e20de2b38f9`.
- Journal métrique : commit `96b0438fdfa50ce16cce06ee10c82859437fe1bd`.

## Événement Gmail Deliveroo — 18 septembre 2026 à 13 h 15

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b43a16d693bcf:message_added`.
- Message / fil : `1a0b43a16d693bcf`.
- Historique source : `9130874` ; historique après action : `9130948`.
- Expéditeur : `Deliveroo <hello@announcements.deliveroo.com>`.
- Objet : `👀 Toujours pas profité de vos 7 x 7 € ?`.
- Classification : `HORS_CAMPAGNE`.
- Motif : newsletter promotionnelle proposant sept réductions de 7 €, sans lien avec l’alerte BPCE ni avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b43a16d693bcf|1a0b43a16d693bcf`.
- Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX`.
- Action confirmée : libellé appliqué et message marqué comme lu ; aucun lien ouvert.
- Effet campagne : aucun contact rapproché, aucune séquence arrêtée ou suspendue, aucune file créée et aucun envoi.
- État : commit `5f68ba9d71286f1ec021688d77ac5a747cb976ae`.
- Journal métrique : commit `1c63e948bf741d246b86d37e88196319dafa405a`.

## Événement Gmail easyJet — 18 septembre 2026 à 13 h 30

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b447e4a76d8b5:message_added`.
- Message / fil : `1a0b447e4a76d8b5`.
- Historique source : `9130983` ; historique après action : `9131122`.
- Expéditeur : `easyJet <donotreply@marketing.easyjet.com>`.
- Objet : `Just landed: price drops on beach holidays ⬇️`.
- Classification : `HORS_CAMPAGNE`.
- Motif : newsletter promotionnelle sur des vacances et vols, sans lien avec l’alerte BPCE ni avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b447e4a76d8b5|1a0b447e4a76d8b5`.
- Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX`.
- Action confirmée : libellé appliqué et message marqué comme lu ; aucun lien ouvert.
- Effet campagne : aucun contact rapproché, aucune séquence arrêtée ou suspendue, aucune file créée et aucun envoi.
- État : commit `cb5209e8e468155852cce390463785d746017179`.
- Journal métrique : commit `cc54f0bcaf1c3198eca4659cfadc09ca6504e0f5`.

## Événement Gmail HelloWork — 18 septembre 2026 à 13 h 32

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b4485a67e338b:message_added`.
- Message / fil : `1a0b4485a67e338b`.
- Historique source : `9131048` ; historique après action : `9131156`.
- Expéditeur : `Hellowork notifications <notification@emails.hellowork.com>`.
- Objet : `Yann Emmanuel, Atexis recrute un Ingénieur IA H/F`.
- Classification : `HORS_CAMPAGNE`.
- Motif : alerte emploi HelloWork hors branche BPCE et sans relation avec un retour de campagne.
- Clé d’idempotence : `gmail|outside_campaign|1a0b4485a67e338b|1a0b4485a67e338b`.
- Libellés finaux : `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX`.
- Action confirmée : libellé appliqué et message marqué comme lu ; aucun lien ouvert.
- Effet campagne : aucun contact rapproché, aucune séquence arrêtée ou suspendue, aucune file créée et aucun envoi.
- État : commit `87be410e52b0342728315327865d88a40c290443`.
- Journal métrique : commit `e6bc175d2a93a56b5e3bc509eba2c372601df0a5`.

## Événement Gmail UgenticAI — 18 septembre 2026 à 14 h 17

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b4735f88e9258:message_added`.
- Message / fil : `1a0b4735f88e9258`.
- Historique source : `9131196` ; historique après action : `9131261`.
- Expéditeur : `Anik Singal - UgenticAI <support@ugenticai.com>`.
- Objet : `Clone In A Day is coming to GMT+8 🌏`.
- Classification : `HORS_CAMPAGNE`.
- Motif : newsletter promotionnelle pour un événement en ligne sur un clone IA, sans lien avec l’alerte BPCE ni avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b4735f88e9258|1a0b4735f88e9258`.
- Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX`.
- Action confirmée : libellé appliqué et message marqué comme lu ; aucun lien ouvert.
- Effet campagne : aucun contact rapproché, aucune séquence arrêtée ou suspendue, aucune file créée et aucun envoi.
- État : commit `b4a965680f13d4012ec071e3d8eaa2a40906a514`.
- Journal métrique : commit `423bc4cdf5090c74262c9dae8317a1c2f72e4666`.

## Événement Gmail SeLoger — 18 septembre 2026 à 14 h 42

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b489c0c55ab57:message_added`.
- Message / fil : `1a0b489c0c55ab57`.
- Historique source : `9131297` ; historique après action : `9131369`.
- Expéditeur : `SeLoger <annonces@alertes.seloger.com>`.
- Objet : `1 nouvelle annonce : Hauts-de-Seine`.
- Classification : `HORS_CAMPAGNE`.
- Motif : alerte immobilière automatique, sans lien avec l’alerte BPCE ni avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b489c0c55ab57|1a0b489c0c55ab57`.
- Libellés finaux : `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX`.
- Action confirmée : libellé appliqué et message marqué comme lu ; aucun lien ouvert.
- Effet campagne : aucun contact rapproché, aucune séquence arrêtée ou suspendue, aucune file créée et aucun envoi.
- État : commit `6aad93a1efcd8100014545af54221a6ccc1a614c`.
- Journal métrique : commit `bf5ff7a839cb4695dad7916ac1533612cd7e8d8b`.

## Événement Gmail CBS Sports — 18 septembre 2026 à 14 h 45

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b48c4b527cdd6:message_added`.
- Message / fil : `1a0b48c4b527cdd6`.
- Historique source : `9131401` ; historique après action : `9131475`.
- Expéditeur : `CBS Sports Staff <contact@email.cbssports.com>`.
- Objet : `Bills trample Lions' hapless defense | College football Week 3 picks`.
- Classification : `HORS_CAMPAGNE`.
- Motif : newsletter d’actualité sportive consacrée au football américain, sans lien avec l’alerte BPCE ni avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b48c4b527cdd6|1a0b48c4b527cdd6`.
- Libellés finaux : `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX`.
- Action confirmée : libellé appliqué et message marqué comme lu ; aucun lien ouvert.
- Effet campagne : aucun contact rapproché, aucune séquence arrêtée ou suspendue, aucune file créée et aucun envoi.
- État : commit `1d81e768331b9045fcc4acd24e62e5ea458c9c1b`.
- Journal métrique : commit `e5d2dfa4f66af6c18a3023eb6a2e4b5b4e700f21`.

## LINKEDIN_FINAL_20260918_145522

- Contrôle authentifié LinkedIn à 2026-09-18T14:55:22+02:00.
- Projection complète : 7 FU1 dus (BANK-206, BANK-213, BANK-175, BANK-235, BANK-066, BANK-144, BANK-052) et 5 ouvertures (BANK-387, BANK-399, BANK-385, BANK-381, BANK-373).
- Rihab BAKKALI KASMI observée comme nouvelle relation ; composeur exact vide. Aucune nouvelle réponse humaine de campagne visible.
- Invitations : les profils BANK-295, BANK-314, BANK-331, BANK-337, BANK-343, BANK-352, BANK-358 et BANK-362 affichent l’action « Se connecter ». BANK-011, BANK-253, BANK-254, BANK-259 et BANK-302 sont déjà « En attente ». BANK-012 est déjà connecté. BANK-077, BANK-336, BANK-356 et BANK-372 restent ambigus et sont exclus. BANK-415 reste bloqué par l’exigence d’email LinkedIn sans adresse valide à utiliser.
- Aucune communication externe exécutée : le navigateur impose une confirmation au moment de l’action pour messages et invitations. État et projection persistés dans les commits `0f3a2df405248ca83615535f10549f9ce47ad7ba` et `be727bf7a8c56e8dbde68b268bf9836060a02ef1`.


## Événement Gmail GojiberryAI — 18 septembre 2026 à 15 h 44

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b4c2e02467e0c:message_added`.
- Message / fil : `1a0b4c2e02467e0c`.
- Historique source : `9131512` ; historique après action : `9131583`.
- Expéditeur : `Romàn @Gojiberry <hello@gojiberry-news.com>`.
- Objet : `How This AI Agent Got a 48% Reply Rate on LinkedIn`.
- Classification : `HORS_CAMPAGNE`.
- Motif : newsletter promotionnelle GojiberryAI consacrée à un cas d’usage de prospection LinkedIn, sans lien avec l’alerte BPCE ni avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b4c2e02467e0c|1a0b4c2e02467e0c`.
- Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX`.
- Action confirmée : libellé appliqué et message marqué comme lu ; aucun lien ouvert.
- Effet campagne : aucun contact rapproché, aucune séquence arrêtée ou suspendue, aucune file créée et aucun envoi.
- État : commit `c40c83844c3ca2c087b57eb0f448076b099236bd`.
- Journal métrique : commit `40311c67dfe0757767632475369b1fa30807c1f3`.


## Événement Gmail Wing Girl Method — 18 septembre 2026 à 15 h 57

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b4cefc68490b6:message_added`.
- Message / fil : `1a0b4cefc68490b6`.
- Historique source : `9131617` ; historique après action : `9131685`.
- Expéditeur : `Marni (Your Wing Girl) <winggirl@winggirlmethod.com>`.
- Objet : `She probably gave you the polite answer…`.
- Classification : `HORS_CAMPAGNE`.
- Motif : newsletter promotionnelle de coaching relationnel, sans lien avec l’alerte BPCE ni avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b4cefc68490b6|1a0b4cefc68490b6`.
- Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX`.
- Action confirmée : libellé appliqué et message marqué comme lu ; aucun lien ouvert.
- Effet campagne : aucun contact rapproché, aucune séquence arrêtée ou suspendue, aucune file créée et aucun envoi.
- État : commit `052538e4335622d321b9ecfba4e2b08d61b8ba7f`.
- Journal métrique : commit `18672649ebed45527b9b90d4034a5a7a62878292`.


## Réponse défavorable de Guillaume Roche — 18 septembre 2026 à 16 h 07

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b4d79eb06d629:message_added`.
- Contact : `BANK-078` — Guillaume Roche — `guillaume.roche@bnpparibas.com`.
- Message : `1a0b4d79eb06d629` ; fil Gmail : `1a0a9893b2c280d9`.
- Historique source : `9131726` ; historique après lecture : `9131796`.
- Objet : `RE: [EXTERNAL] Candidature spontanée – Business Analyst Paiements – Yann-Emmanuel BROU`.
- Classification : `REPONSE_HUMAINE_DEFAVORABLE`.
- Motif : Guillaume indique ne pouvoir donner une suite favorable et précise qu’aucun recrutement de prestataire n’est en cours dans son service ; aucune redirection ni demande de non-contact.
- Effet multicanal : FU2 email `BANK-078|gmail|follow_up_2|1a0a9893b2c280d9|guillaume.roche@bnpparibas.com` arrêté ; aucune action LinkedIn associée retrouvée dans l’état.
- Réconciliation : trois messages dans le fil Gmail, aucun message de Yann après le refus ; zéro correspondance Outlook ; aucune courtoisie antérieure.
- Courtoisie : `BANK-078|email|refusal_thanks|1a0a9893b2c280d9` mise en file `PENDING` avec le modèle actuel ; aucun envoi par cette routine.
- État : commit `26ba609549facb8735a1a3875cc0dc133f8c9963`.
- Journal métrique : commit `14a1f35fce1321da3731cac85a9e8473835ae6f1`.


## Événement Gmail Semrush — 18 septembre 2026 à 16 h 18

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b4e22a51a1751:message_added`.
- Message / fil : `1a0b4e22a51a1751`.
- Historique source : `9131831` ; historique après action : `9131896`.
- Expéditeur : `Semrush <news@team.semrush.com>`.
- Objet : `Webinar: Improve brand visibility across AI-powered search`.
- Classification : `HORS_CAMPAGNE`.
- Motif : invitation promotionnelle à un webinaire Adobe sur la visibilité des marques dans la recherche assistée par IA, sans lien avec l’alerte BPCE ni avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b4e22a51a1751|1a0b4e22a51a1751`.
- Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX`.
- Action confirmée : libellé appliqué et message marqué comme lu ; aucun lien ouvert.
- Effet campagne : aucun contact rapproché, aucune séquence arrêtée ou suspendue, aucune file créée et aucun envoi.
- État : commit `530d37d1a2f1db738ebfaa2147ca00bffb4cabcd`.
- Journal métrique : commit `c4585738b9fe87ea5364733b167a9bca672befad`.


## Événement Gmail How To Beast — 18 septembre 2026 à 16 h 31

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b4ed8051e4923:message_added`.
- Message / fil : `1a0b4ed8051e4923`.
- Historique source : `9131945` ; historique après action : `9132007`.
- Expéditeur : `David at How To Beast <david@howtobeast.com>`.
- Objet : `It's live`.
- Classification : `HORS_CAMPAGNE`.
- Motif : courriel promotionnel annonçant une collection de vêtements EDGE, sans lien avec l’alerte BPCE ni avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b4ed8051e4923|1a0b4ed8051e4923`.
- Libellés finaux : `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX`.
- Action confirmée : libellé appliqué et message marqué comme lu ; aucun lien ouvert.
- Effet campagne : aucun contact rapproché, aucune séquence arrêtée ou suspendue, aucune file créée et aucun envoi.
- État : commit `60334dc1285e04901957441e7e8acb98af3bdb25`.
- Journal métrique : commit `ee12c58f77232552d18c8b1828d2f5c7560af699`.


## Événement Gmail Digiposte — 18 septembre 2026 à 16 h 43

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b4f8565913823:message_added`.
- Message / fil : `1a0b4f8565913823`.
- Historique source : `9132039` ; historique après action : `9132111`.
- Expéditeur : `Digiposte <digiposte@mail.digiposte.fr>`.
- Objet : `Pour la rentrée, faites le point sur vos avantages salariés`.
- Classification : `HORS_CAMPAGNE`.
- Motif : courriel relationnel sur les avantages salariés et la conservation de justificatifs, sans lien avec l’alerte BPCE ni avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b4f8565913823|1a0b4f8565913823`.
- Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX`.
- Action confirmée : libellé appliqué et message marqué comme lu ; aucun lien ouvert.
- Effet campagne : aucun contact rapproché, aucune séquence arrêtée ou suspendue, aucune file créée et aucun envoi.
- État : commit `74c3cf6d0abf7f684ff17d16dff78360993ae68e`.
- Journal métrique : commit `10b53bb9e125fe6c32e55cfee991af6df2d1df78`.

## Événement Gmail Urban Sports Bar — 18 septembre 2026 à 17 h 16

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b5171c38e78d3:message_added`.
- Message / fil : `1a0b5171c38e78d3`.
- Historique source : `9132162` ; historique après action : `9132232`.
- Expéditeur : `Urban Sports Bar <urbansportsbar@info.urbansoccer.fr>`.
- Objet : `OM x PSG : le Classico se vit au Sports Bar ! 🔥`.
- Classification : `HORS_CAMPAGNE`.
- Motif : courriel promotionnel invitant à regarder le Classico OM–PSG et à réserver une table, sans lien avec l’alerte BPCE ni avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b5171c38e78d3|1a0b5171c38e78d3`.
- Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX`.
- Action confirmée : libellé appliqué et message marqué comme lu ; aucun lien ouvert.
- Effet campagne : aucun contact rapproché, aucune séquence arrêtée ou suspendue, aucune file créée et aucun envoi.
- État : commit `bc5bfb82182fa4a42b4d477a65695e0673759d51`.
- Journal métrique : commit `308bae43e9ee008409a47d70239c178a8be29008`.

## Événement Gmail Fitness Park — 18 septembre 2026 à 17 h 19

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b5196a13c2d59:message_added`.
- Message / fil : `1a0b5196a13c2d59`.
- Historique source : `9132278` ; historique après action : `9132342`.
- Expéditeur : `Fitness Park <no-reply@news.fitnesspark.fr>`.
- Objet : `Participe au challenge HelloFresh 💪`.
- Classification : `HORS_CAMPAGNE`.
- Motif : courriel promotionnel invitant à participer à un challenge HelloFresh, sans lien avec l’alerte BPCE ni avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b5196a13c2d59|1a0b5196a13c2d59`.
- Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX`.
- Action confirmée : libellé appliqué et message marqué comme lu ; aucun lien ouvert.
- Effet campagne : aucun contact rapproché, aucune séquence arrêtée ou suspendue, aucune file créée et aucun envoi.
- État : commit `6972f1330c39ec5286d9971a5d6b09a452777c2d`.
- Journal métrique : commit `4eeb07e8d35f8d0eaa3860b8af6749577d7cd897`.

## Événement Gmail Dataiku — 18 septembre 2026 à 17 h 36

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b52948d853c4f:message_added`.
- Message / fil : `1a0b52948d853c4f`.
- Historique source : `9132389` ; historique après action : `9132458`.
- Expéditeur : `Alivia Smith <alivia.smith@dataiku.com>`.
- Objet : `[Blog] Are your AI agents ready for the enterprise?`.
- Classification : `HORS_CAMPAGNE`.
- Motif : newsletter sur la préparation des agents d’IA pour l’entreprise, sans lien avec l’alerte BPCE ni avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b52948d853c4f|1a0b52948d853c4f`.
- Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX`.
- Action confirmée : libellé appliqué et message marqué comme lu ; aucun lien ouvert.
- Effet campagne : aucun contact rapproché, aucune séquence arrêtée ou suspendue, aucune file créée et aucun envoi.
- État : commit `2942b90a7689e0a33eb8ce3ebe721512731c4e85`.
- Journal métrique : commit `6432d8087799b19f4f465834406da41e971703a3`.

## Événement Gmail faux Lidl — 18 septembre 2026 à 17 h 43

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b52f867860053:message_added`.
- Message / fil : `1a0b52f867860053`.
- Historique source : `9132493` ; historique après action : `9132516`.
- Expéditeur : `LIDL <TQPcZfhe@psznoklkq.us>`.
- Objet : `yannebrou, Lidl vous offre un coffret d’outils Makita`.
- Classification : `HORS_CAMPAGNE`.
- Motif : courriel frauduleux usurpant Lidl et promettant un coffret d’outils Makita, déjà classé comme spam par Gmail, sans lien avec l’alerte BPCE ni avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b52f867860053|1a0b52f867860053`.
- Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `SPAM`.
- Action confirmée : libellé appliqué et message marqué comme lu ; statut spam conservé ; aucun lien ouvert.
- Effet campagne : aucun contact rapproché, aucune séquence arrêtée ou suspendue, aucune file créée et aucun envoi.
- État : commit `c14ad48f297efd38f5ec476b108220c91de914ce`.
- Journal métrique : commit `d56caac166bdf0b161cc2e0b393fa5230d697bfe`.

## Événement Gmail Codecademy — 18 septembre 2026 à 17 h 54

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b539708dcdce7:message_added`.
- Message / fil : `1a0b539708dcdce7`.
- Historique source : `9132525` ; historique après action : `9132590`.
- Expéditeur : `Codecademy <learn@itr.mail.codecademy.com>`.
- Objet : `Get back to growth with 50% off`.
- Classification : `HORS_CAMPAGNE`.
- Motif : courriel promotionnel proposant une remise sur l’abonnement Pro, sans lien avec l’alerte BPCE ni avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b539708dcdce7|1a0b539708dcdce7`.
- Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX`.
- Action confirmée : libellé appliqué et message marqué comme lu ; aucun lien ouvert.
- Effet campagne : aucun contact rapproché, aucune séquence arrêtée ou suspendue, aucune file créée et aucun envoi.
- État : commit `c65f6ff34e2f36613c738bd7a937756bc0f44bd8`.
- Journal métrique : commit `9a6107d043597cce7efc3a3225c1c40d6c9b0484`.

## Événement Gmail Liberty Webi — 18 septembre 2026 à 18 h 05

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b543d41c878bc:message_added`.
- Message / fil : `1a0b543d41c878bc`.
- Historique source : `9132627` ; historique après action : `9132693`.
- Expéditeur : `Jean & Jody <momentum@libertywebi.com>`.
- Objet : `ils ont changé de vie grâce à Liberty Webi`.
- Classification : `HORS_CAMPAGNE`.
- Motif : courriel promotionnel proposant un accompagnement pour lancer une activité en ligne, sans lien avec l’alerte BPCE ni avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b543d41c878bc|1a0b543d41c878bc`.
- Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX`.
- Action confirmée : libellé appliqué et message marqué comme lu ; aucun lien ouvert ; aucun message sortant après le coupe-circuit de 18 h 00.
- Effet campagne : aucun contact rapproché, aucune séquence arrêtée ou suspendue, aucune file créée et aucun envoi.
- État : commit `7147bb9474abfcc21c01e91280fb824328efc17f`.
- Journal métrique : commit `9ba4940b8c77ffe17c3cf659bdef218ca4ad41fe`.

## Événement Gmail Les Investisseurs — 18 septembre 2026 à 18 h 07

- Event ID : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b5456d7491244:message_added`.
- Message / fil : `1a0b5456d7491244`.
- Historique source : `9132736` ; historique après action : `9132808`.
- Expéditeur : `Les investisseurs <newsletter@mail1.les-investisseurs.com>`.
- Objet : `Le secret pour gagner +3’220 € quand tout s’effondre`.
- Classification : `HORS_CAMPAGNE`.
- Motif : newsletter promotionnelle financière promettant des gains en période de baisse, sans lien avec l’alerte BPCE ni avec la campagne bancaire.
- Clé d’idempotence : `gmail|outside_campaign|1a0b5456d7491244|1a0b5456d7491244`.
- Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX`.
- Action confirmée : libellé appliqué et message marqué comme lu ; aucun lien ouvert ; aucun message sortant après le coupe-circuit de 18 h 00.
- Effet campagne : aucun contact rapproché, aucune séquence arrêtée ou suspendue, aucune file créée et aucun envoi.
- État : commit `abaab1454e6a81357ba6e206ef49c5ad583e9e86`.
- Journal métrique : commit `de0e0f1251cf775f13df2ab08bf948fd49ef92b8`.

## Réconciliation de deux événements Gmail hors ordre — 2026-09-18T18:17:18+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b54c373770122:message_added` — message et fil `1a0b54c373770122` — observation `2026-09-18T16:14:34.239632Z` — historique source `9132851`.
- Expéditeur réel : `ᴠɪɴᴄɪ <vincifidelite-1100123321@mpjsw2r.mpjsw2r.mpjsw2r.fr>` ; objet : `Rᴇᴄᴜᴘᴇʀᴇʀ ᴠᴏᴛʀᴇ ɢʟᴀᴄɪᴇʀᴇ ᴠɪɴᴄɪ  yannebrou   !!`.
- Classement : `HORS_CAMPAGNE` ; courriel frauduleux usurpant VINCI, déjà classé comme spam par Gmail. Aucun lien ouvert.
- Action vérifiée : ajout de `Campagne/Hors campagne`, retrait de `UNREAD`, conservation de `SPAM` ; libellés finaux `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `SPAM` ; historique post-action `9132980`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b54c373770122|1a0b54c373770122`.

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b54cc0e5a3bf0:message_added` — message et fil `1a0b54cc0e5a3bf0` — observation `2026-09-18T16:15:09.570858Z` — historique source `9132872`.
- Expéditeur réel : `Hellowork notifications <notification@emails.hellowork.com>` ; objet : `Yann Emmanuel, L2C recrute un Consultant Servicenow - IA - Data Junior - Paris & Télétravail - 45 - 55 K€ H/F`.
- Classement : `HORS_CAMPAGNE` ; alerte d’offres générique ne provenant pas du domaine officiel de recrutement BPCE. Aucun lien ouvert.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9132947`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b54cc0e5a3bf0|1a0b54cc0e5a3bf0`.

- Réconciliation : les deux événements ont été inscrits sans doublon ; le curseur reste monotone sur le plus récent, historique source `9132872`, message `1a0b54cc0e5a3bf0`.
- Aucun effet sur les séquences, aucune file créée et aucun message sortant après 18 h 00.
- État consolidé : commit `02d8796c15a946258b2431f2dbe0de5c3a68db8b`.
- Métriques consolidées : commit `e658cc12f2ff99c64b673c3e22512d6edb3ce5a5`.

## Contrôle Gmail hors campagne — 2026-09-18T18:33:37+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b55d5dcb3da50:message_added` — message et fil `1a0b55d5dcb3da50` — observation `2026-09-18T16:33:17.655200Z` — historique source `9132991`.
- Expéditeur réel : `leboncoin <info@news.leboncoin.fr>` ; objet : `↘️ Les baisses de prix de la semaine en Décoration et Jeux & jouets`.
- Classement : `HORS_CAMPAGNE` ; alerte automatique de baisses de prix sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9133064`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b55d5dcb3da50|1a0b55d5dcb3da50`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant après 18 h 00.
- État consolidé : commit `720ef6b48b68ea4461fda9fa361bc90f8ce21f95`.
- Métriques consolidées : commit `be6d8161a037f58261d68a774e6969ebf64e93cd`.

## Contrôle Gmail hors campagne — 2026-09-18T18:35:29+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b55e7d0782e7a:message_added` — message et fil `1a0b55e7d0782e7a` — observation `2026-09-18T16:34:28.681310Z` — historique source `9133097`.
- Expéditeur réel : `Bouygues Telecom <info@infos.bouyguestelecom.fr>` ; objet : `Offrez-vous l’iPhone 18 Pro dès aujourd’hui, Yann-Emmanuel`.
- Classement : `HORS_CAMPAGNE` ; courriel promotionnel de téléphonie et de financement sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9133197`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b55e7d0782e7a|1a0b55e7d0782e7a`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant après 18 h 00.
- État consolidé : commit `bbcfc0f264879c544de429dd07461633947b6ae4`.
- Métriques consolidées : commit `3fd9e680d5f37fbadd6445b912637fef9d906778`.

## Contrôle Gmail hors campagne — 2026-09-18T18:36:25+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b5601e73a1356:message_added` — message et fil `1a0b5601e73a1356` — observation `2026-09-18T16:36:18.258960Z` — historique source `9133229`.
- Expéditeur réel : `Omio News <newsletter@news.omio.com>` ; objet : `Profitez de 10 % de réduction sur vos voyages de fin d’été`.
- Classement : `HORS_CAMPAGNE` ; newsletter promotionnelle de voyage sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9133294`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b5601e73a1356|1a0b5601e73a1356`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant après 18 h 00.
- État consolidé : commit `7253b28eac06a2727576c3e4a068591266547f13`.
- Métriques consolidées : commit `5dd9356d942c1e94bc5ebb022bade26a8adbde01`.

## Contrôle Gmail hors campagne — 2026-09-18T18:44:24+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b5674fec1fe53:message_added` — message et fil `1a0b5674fec1fe53` — observation `2026-09-18T16:44:08.819998Z` — historique source `9133325`.
- Expéditeur réel : `Emma from Bolt <france@rides-marketing.bolt.eu>` ; objet : `Last chance: Bolt Vineyards`.
- Classement : `HORS_CAMPAGNE` ; newsletter promotionnelle de transport et de tourisme sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9133389`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b5674fec1fe53|1a0b5674fec1fe53`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant après 18 h 00.
- État consolidé : commit `f91543bc902494f61fbd01c0c6cccf46ec4aacb6`.
- Métriques consolidées : commit `0bf72d50387ff1e39dadfba29853b6e740f12e66`.

## Contrôle Gmail hors campagne — 2026-09-18T18:48:35+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b56b114506b1c:message_added` — message et fil `1a0b56b114506b1c` — observation `2026-09-18T16:48:17.259744Z` — historique source `9133420`.
- Expéditeur réel : `ChitChat Language Exchange <info@email.meetup.com>` ; objet : `📅 Programmé à l'instant:  ChitChat International Night: Meet people, Make friends, Speak languages`.
- Classement : `HORS_CAMPAGNE` ; notification d’événement Meetup sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9133496`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b56b114506b1c|1a0b56b114506b1c`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant après 18 h 00.
- État consolidé : commit `a341e7410619aa3993a60fda3b64348f3393b988`.
- Métriques consolidées : commit `0e64286807dcbd7bbc961ba27c0ee50b0c2ee4ca`.

## Contrôle Gmail hors campagne — 2026-09-18T19:23:11+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b58641ebeb316:message_added` — message et fil `1a0b58641ebeb316` — observation `2026-09-18T17:19:50.850273Z` — historique source `9133533`.
- Expéditeur réel : `Indeed <donotreply@match.indeed.com>` ; objet : `CDD – Coordinateur Master Data Junior H/F/X – Clarins`.
- Classement : `HORS_CAMPAGNE` ; alerte emploi Indeed ne provenant pas du domaine officiel de recrutement BPCE, avec contrat CDD hors critère CDI.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9133608`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b58641ebeb316|1a0b58641ebeb316`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant après 18 h 00.
- État consolidé : commit `f84a936e5c8bbea20424327e81345ca563d406aa`.
- Métriques consolidées : commit `67ef1ee0e09d90275492380e96e1b5b35722493a`.

## Contrôle Gmail hors campagne — 2026-09-18T19:52:21+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b5a172bcf4aed:message_added` — message et fil `1a0b5a172bcf4aed` — observation `2026-09-18T17:47:39.177323Z` — historique source `9133640`.
- Expéditeur réel : `London Toxic Party <no-reply@fatsomamail.com>` ; objet : `London Toxic Party just announced an event`.
- Classement : `HORS_CAMPAGNE` ; notification promotionnelle d’événement, déjà classée comme spam par Gmail, sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; conservation de `SPAM` ; libellés finaux `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `SPAM` ; historique post-action `9133661`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b5a172bcf4aed|1a0b5a172bcf4aed`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant après 18 h 00.
- État consolidé : commit `2c9efeca975bec933f7c5e581b3b32afe36e9f7f`.
- Métriques consolidées : commit `5c0603315c165142a76f5e1b4d3c0b3158534802`.

## Contrôle Gmail hors campagne — 2026-09-18T20:06:25+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b5ae39c9dec51:message_added` — message et fil `1a0b5ae39c9dec51` — observation `2026-09-18T18:01:39.397602Z` — historique source `9133665`.
- Expéditeur réel : `Canva <no-reply@canva.com>` ; objet : `Action requise : votre paiement pour Équipe de Yann e Brou n’a pas pu être traité`.
- Classement : `HORS_CAMPAGNE` ; notification automatique de facturation sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9133731`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b5ae39c9dec51|1a0b5ae39c9dec51`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant après 18 h 00.
- État consolidé : commit `57d14f0fc67f3028b936c0f2016fa555c06e7bc5`.
- Métriques consolidées : commit `7add4318f96559927a88590b16d1350dbd1a4f0d`.

## Contrôle Gmail hors campagne — 2026-09-18T20:14:01+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b5b59cfd271e6:message_added` — message et fil `1a0b5b59cfd271e6` — observation `2026-09-18T18:07:49.637980Z` — historique source `9133759`.
- Expéditeur réel : `Uber Eats <uber@uber.com>` ; objet : `Order new and old favorites from Franprix`.
- Classement : `HORS_CAMPAGNE` ; courriel promotionnel de restauration et livraison sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9133894`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b5b59cfd271e6|1a0b5b59cfd271e6`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant après 18 h 00.
- État consolidé : commit `d6de1276ced80ab65a918513d202b156819f7e30`.
- Métriques consolidées : commit `0e8f5f78731fc91f0baadb5976c3c05fdf09e96f`.

## Contrôle Gmail hors campagne — 2026-09-18T20:17:53+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b5b9f37977d11:message_added` — message et fil `1a0b5b9f37977d11` — observation `2026-09-18T18:15:05.756945Z` — historique source `9133832`.
- Expéditeur réel : `Quincy Larson <quincy@freecodecamp.org>` ; objet : `Learn how to deploy your own full-stack app [Free 11-hour course on DevOps and cybersecurity]`.
- Classement : `HORS_CAMPAGNE` ; newsletter de formation technique sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9133928`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b5b9f37977d11|1a0b5b9f37977d11`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant après 18 h 00.
- État consolidé : commit `94e9c1530eb29216f00254ef32fb4509d75cb80d`.
- Métriques consolidées : commit `3c98baa9672a3aad12172b547d2c2bb29239c4b3`.

## Contrôle Gmail hors campagne — 2026-09-18T20:35:15+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b5ca05e7243c7:message_added` — message et fil `1a0b5ca05e7243c7` — observation `2026-09-18T18:31:57.509701Z` — historique source `9133963`.
- Expéditeur réel : `Canva <no-reply@canva.com>` ; objet : `Votre abonnement Canva Pro+ a expiré`.
- Classement : `HORS_CAMPAGNE` ; notification de facturation Canva sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9134026`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b5ca05e7243c7|1a0b5ca05e7243c7`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant après 18 h 00.
- État consolidé : commit `f6026b9da9744ca31f733be6a6bdc1090fce8dc2`.
- Métriques consolidées : commit `e58edd5860fac126a124d3ff369755b0168fc7e2`.

## Contrôle Gmail hors campagne — 2026-09-18T20:46:17+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b5d4115875d2f:message_added` — message et fil `1a0b5d4115875d2f` — observation `2026-09-18T18:43:39.771774Z` — historique source `9134055`.
- Expéditeur réel : `"🚚 UPS Livraison" <lebPZIII@rcrnw0iv.us>` ; objet : `📬 Votre colis est en attente depuis 48h`.
- Classement : `HORS_CAMPAGNE` ; courriel indésirable usurpant UPS et pointant vers un domaine non officiel, sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; classement `SPAM` conservé ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `SPAM` ; historique post-action `9134078`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b5d4115875d2f|1a0b5d4115875d2f`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant après 18 h 00.
- État consolidé : commit `d9128bc2024b9a01571ed662619e76af203afd96`.
- Métriques consolidées : commit `f9cfe7d0b766fc3a60dc8aa3a79e6390aeb21d58`.

## Contrôle Gmail hors campagne — 2026-09-18T20:49:46+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b5d98d5eb7da7:message_added` — message et fil `1a0b5d98d5eb7da7` — observation `2026-09-18T18:48:55.499944Z` — historique source `9134083`.
- Expéditeur réel : `SeLoger <annonces@alertes.seloger.com>` ; objet : `1 nouvelle annonce : Bezons`.
- Classement : `HORS_CAMPAGNE` ; alerte immobilière sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9134160`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b5d98d5eb7da7|1a0b5d98d5eb7da7`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant après 18 h 00.
- État consolidé : commit `ea08b61464ee09b53144f8c3f948b9f5b6a4c796`.
- Métriques consolidées : commit `9304aea9a26011f9e2b23f1782af5c26a57ea88d`.

## Contrôle Gmail hors campagne — 2026-09-18T21:23:06+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b5f8aeda4fed1:message_added` — message et fil `1a0b5f8aeda4fed1` — observation `2026-09-18T19:22:56.044266Z` — historique source `9134260`.
- Expéditeur réel : `"Sylvain (Meetup)" <meetup-group-crhpbopj-announce@email.meetup.com>` ; objet : `Théâtre d'impro par Improvibes: Dernier créneau 🔥`.
- Classement : `HORS_CAMPAGNE` ; annonce Meetup pour un cours de théâtre d’improvisation, sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9134328`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b5f8aeda4fed1|1a0b5f8aeda4fed1`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant après 18 h 00.
- État consolidé : commit `0ea79b47583810291f783896a6491449fc5767b9`.
- Métriques consolidées : commit `191d32c0998ea5cba967b317b6c70b65db93aebf`.

## Contrôle Gmail hors campagne — 2026-09-18T21:28:17+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b5fd58b30bd6c:message_added` — message `1a0b5fd58b30bd6c` — fil `1a0b5a172bcf4aed` — observation `2026-09-18T19:28:01.692867Z` — historique source `9134360`.
- Expéditeur réel : `London Toxic Party <no-reply@fatsomamail.com>` ; objet : `London Toxic Party just announced an event`.
- Classement : `HORS_CAMPAGNE` ; annonce promotionnelle Fatsoma pour une soirée à Londres, déjà classée comme indésirable, sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; classement `SPAM` conservé ; libellés finaux `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `SPAM` ; historique post-action `9134383`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b5fd58b30bd6c|1a0b5a172bcf4aed`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant après 18 h 00.
- État consolidé : commit `d404ca927d80fd378cef8a83e2bb053bfbaa36b5`.
- Métriques consolidées : commit `68ea249d596a39342cdb9f1ac930e94278fe9d3f`.

## Contrôle Gmail hors campagne — 2026-09-18T21:43:34+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b60b67a2555c4:message_added` — message et fil `1a0b60b67a2555c4` — observation `2026-09-18T19:43:22.533506Z` — historique source `9134391`.
- Expéditeur réel : `"Marni (Your Wing Girl)" <winggirl@winggirlmethod.com>` ; objet : `Before you even open your mouth…`.
- Classement : `HORS_CAMPAGNE` ; newsletter promotionnelle de coaching relationnel, sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9134459`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b60b67a2555c4|1a0b60b67a2555c4`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant après 18 h 00.
- État consolidé : commit `57191cfbb00098e46305523bfa9ef06302dbee28`.
- Métriques consolidées : commit `ac515305851793bac63ee41aa3bd5251e336218e`.

## Contrôle Gmail hors campagne — 2026-09-18T21:45:33+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b60cfb21c04b6:message_added` — message et fil `1a0b60cfb21c04b6` — observation `2026-09-18T19:45:06.110186Z` — historique source `9134489`.
- Expéditeur réel : `LinkedIn <updates-noreply@linkedin.com>` ; objet : `Unsolicited Advisory Founder & Forecaster recently posted`.
- Classement : `HORS_CAMPAGNE` ; notification automatique LinkedIn sur des publications du réseau, sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9134563`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b60cfb21c04b6|1a0b60cfb21c04b6`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant après 18 h 00.
- État consolidé : commit `49c3110714d042d775e509dc241feec4631afbad`.
- Métriques consolidées : commit `1940d7190c1c464b14696070d7881d79d1bd62d8`.

## Contrôle Gmail hors campagne — 2026-09-18T21:52:38+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b613b3794e7d0:message_added` — message et fil `1a0b613b3794e7d0` — observation `2026-09-18T19:52:26.968222Z` — historique source `9134595`.
- Expéditeur réel : `CBS Sports Staff <contact@email.cbssports.com>` ; objet : `What to watch Friday: Houston vs. Texas Tech in ranked Big 12 CFB clash, MLB + more best bets`.
- Classement : `HORS_CAMPAGNE` ; newsletter sportive CBS Sports consacrée aux pronostics et programmes de football américain et de baseball, sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9134669`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b613b3794e7d0|1a0b613b3794e7d0`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant après 18 h 00.
- État consolidé : commit `6d30bbd8f9d79eebc7fb368f7f1d08c60966bf09`.
- Métriques consolidées : commit `1635850087366dcdffcba30c9b7eb66d0d0f667b`.

## Contrôle Gmail hors campagne — 2026-09-18T22:07:25+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b62132bba25d1:message_added` — message et fil `1a0b62132bba25d1` — observation `2026-09-18T20:07:12.338498Z` — historique source `9134760`.
- Expéditeur réel : `Indeed <donotreply@jobalert.indeed.com>` ; objet : `Alternant Support Applicatif POS - H/F à Zucchetti France. 9 offres d'emploi supplémentaires réseau (Île-de-France)`.
- Classement : `HORS_CAMPAGNE` ; alerte Indeed de dix offres en alternance, dont une offre Natixis, ne provenant pas du domaine officiel de recrutement BPCE et hors critère CDI.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9134830`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b62132bba25d1|1a0b62132bba25d1`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant après 18 h 00.
- État consolidé : commit `03b05ede491331baa0d39dabb9a6c9308e446ae3`.
- Métriques consolidées : commit `e250d046a63f469e1d9d06d30647d820a20deb47`.

## Contrôle Gmail hors campagne — 2026-09-18T22:11:11+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b624bd2766ee3:message_added` — message `1a0b624bd2766ee3` — fil `1a0b489c0c55ab57` — observation `2026-09-18T20:11:02.785855Z` — historique source `9134862`.
- Expéditeur réel : `SeLoger <annonces@alertes.seloger.com>` ; objet : `1 nouvelle annonce : Hauts-de-Seine`.
- Classement : `HORS_CAMPAGNE` ; alerte immobilière SeLoger sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9134931`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b624bd2766ee3|1a0b489c0c55ab57`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant après 18 h 00.
- État consolidé : commit `03b05ede491331baa0d39dabb9a6c9308e446ae3`.
- Métriques consolidées : commit `e250d046a63f469e1d9d06d30647d820a20deb47`.

## Contrôle Gmail hors campagne — 2026-09-18T22:29:43+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b6359c3fab166:message_added` — message et fil `1a0b6359c3fab166` — observation `2026-09-18T20:29:29.089556Z` — historique source `9134968`.
- Expéditeur réel : `Pierre-Axel sur Facebook <friendupdates@facebookmail.com>` ; objet : `Pour vous : votre ami(e) Pierre-Axel Lavisse a partagé la publication de Albert Ancre Immo`.
- Classement : `HORS_CAMPAGNE` ; notification sociale automatique Facebook concernant une publication partagée, sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_SOCIAL`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9135031`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b6359c3fab166|1a0b6359c3fab166`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant après 18 h 00.
- État consolidé : commit `d5363237d623da11cb475a2e05b90d875d82f93e`.
- Métriques consolidées : commit `afdd30ecbc5b47d2557b93beb8ee753e058a7be8`.

## Contrôle Gmail hors campagne — 2026-09-19T00:35:12+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b6a879e63cdf6:message_added` — message et fil `1a0b6a879e63cdf6` — observation `2026-09-18T22:34:56.393064Z` — historique source `9135195`.
- Expéditeur réel : `OpenAI <noreply@email.openai.com>` ; objet : `GPT-6 Astra is now in the API`.
- Classement : `HORS_CAMPAGNE` ; newsletter produit OpenAI annonçant GPT-6 Astra dans l’API, sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9135263`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b6a879e63cdf6|1a0b6a879e63cdf6`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant.
- État consolidé : commit `3f018383f2a174630a50a891480f4d14d0fa4917`.
- Métriques consolidées : commit `293140c90bccc214bf39029b78a60328edd33dc6`.

## Contrôle Gmail hors campagne — 2026-09-19T00:41:15+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b6ae0d1455b57:message_added` — message `1a0b6ae0d1455b57` — fil `1a0b5a172bcf4aed` — observation `2026-09-18T22:41:01.999904Z` — historique source `9135295`.
- Expéditeur réel : `London Toxic Party <no-reply@fatsomamail.com>` ; objet : `London Toxic Party just announced an event`.
- Classement : `HORS_CAMPAGNE` ; annonce événementielle promotionnelle Fatsoma pour London Toxic Party, sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; classement `SPAM` conservé ; libellés finaux `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `SPAM` ; historique post-action `9135318`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b6ae0d1455b57|1a0b5a172bcf4aed`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant.
- État consolidé : commit `ab832372a2ef1773e25367134ac53262edc248fb`.
- Métriques consolidées : commit `a6e7cf98c52f6d68913c6fd403c82bf5f7ab8f9d`.

## Contrôle Gmail hors campagne — 2026-09-19T00:55:19+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b6baf2afe8f7b:message_added` — message et fil `1a0b6baf2afe8f7b` — observation `2026-09-18T22:55:07.451475Z` — historique source `9135332`.
- Expéditeur réel : `Santiment team <news@santiment.net>` ; objet : `📌 Santiment Weekly: Senate Blocks Clarity, Fed Hikes, Crypto Rallies`.
- Classement : `HORS_CAMPAGNE` ; newsletter hebdomadaire Santiment consacrée aux marchés des cryptoactifs, sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; classement `SPAM` conservé ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `SPAM` ; historique post-action `9135354`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b6baf2afe8f7b|1a0b6baf2afe8f7b`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant.
- État consolidé : commit `a2939114d386513b345341045ccd75c73f89f961`.
- Métriques consolidées : commit `d2f973dd4bf6d7d12cf6c4ee6cc1b035ff7b470d`.

## Contrôle Gmail hors campagne — 2026-09-19T01:05:28+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b6c43339bcea4:message_added` — message et fil `1a0b6c43339bcea4` — observation `2026-09-18T23:05:14.117694Z` — historique source `9135363`.
- Expéditeur réel : `Call of Duty <callofduty@comms.activision.com>` ; objet : `Modern Warfare 4 is changing how you play.`.
- Classement : `HORS_CAMPAGNE` ; message promotionnel Activision consacré au jeu Call of Duty: Modern Warfare 4, sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9135453`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b6c43339bcea4|1a0b6c43339bcea4`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant.
- État consolidé : commit `162d00db8067e4d193cc1cf786fff7ff433988d1`.
- Métriques consolidées : commit `5da29bcf4bba3b5babb792d75343fb1830e08e45`.

## Contrôle Gmail hors campagne — 2026-09-19T01:49:05+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b6ec23dde650b:message_added` — message et fil `1a0b6ec23dde650b` — observation `2026-09-18T23:48:50.830585Z` — historique source `9135502`.
- Expéditeur réel : `"Marni (Your Wing Girl)" <winggirl@winggirlmethod.com>` ; objet : `Put me in your pocket`.
- Classement : `HORS_CAMPAGNE` ; newsletter promotionnelle Wing Girl Academy consacrée au coaching relationnel, sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9135570`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b6ec23dde650b|1a0b6ec23dde650b`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant.
- État consolidé : commit `ca38794e4bda4b1f47b6659add53f51a90733d71`.
- Métriques consolidées : commit `9eba427126facb52db184fb1438fe0ff121b808e`.

## Contrôle Gmail hors campagne — 2026-09-19T02:34:42+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b715df7ed8ae6:message_added` — message et fil `1a0b715df7ed8ae6` — observation `2026-09-19T00:34:27.128827Z` — historique source `9135616`.
- Expéditeur réel : `Andrew Tate <topg@therealworldjoin.co>` ; objet : `Modern Life`.
- Classement : `HORS_CAMPAGNE` ; newsletter de citation attribuée à Andrew Tate, sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; classement `SPAM` conservé ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `SPAM` ; historique post-action `9135636`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b715df7ed8ae6|1a0b715df7ed8ae6`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant.
- État consolidé : commit `beec03a502b4cb3493caf9ccd7c5af4e9ef30dd6`.
- Métriques consolidées : commit `f7db19859547d95d1c7fb673baaaed957232f06f`.

## Contrôle Gmail hors campagne — 2026-09-19T03:52:16+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b75cdb894d2a2:message_added` — message et fil `1a0b75cdb894d2a2` — observation `2026-09-19T01:52:02.818308Z` — historique source `9135645`.
- Expéditeur réel : `Indie Hackers <channing@indiehackers.com>` ; objet : `🗞️ What's New: 5 days to a $5k app, get paid before usage, your single most important task`.
- Classement : `HORS_CAMPAGNE` ; newsletter Indie Hackers sur l’entrepreneuriat et des outils de développement, sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9135717`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b75cdb894d2a2|1a0b75cdb894d2a2`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant.
- État consolidé : commit `def65b568a608166781c2c90246098b9039f5e04`.
- Métriques consolidées : commit `c9d4a44180c6efc10f9459dc59ecb9257a7ad2ae`.

## Contrôle Gmail hors campagne — 2026-09-19T04:28:29+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b77e076a99279:message_added` — message et fil `1a0b77e076a99279` — observation `2026-09-19T02:28:14.290246Z` — historique source `9135768`.
- Expéditeur réel : `Groupe Crédit Agricole <groupecreditagricole@profils.org>` ; objet : `Une nouvelle offre correspond à vos recherches`.
- Classement : `HORS_CAMPAGNE` ; alerte emploi automatique Crédit Agricole S.A., distincte de l’alerte BPCE « Analyst » et sans lien avec la campagne de prospection bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9135832`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b77e076a99279|1a0b77e076a99279`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant.
- État consolidé : commit `562006bb2e2463c6507b14499b84f1d64b7b8a04`.
- Métriques consolidées : commit `98678458fc0b8fae2b46ffd0b9444c976613bbac`.

## Contrôle Gmail hors campagne — 2026-09-19T06:35:28+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b7f2468653025:message_added` — message et fil `1a0b7f2468653025` — observation `2026-09-19T04:35:10.735409Z` — historique source `9135930`.
- Expéditeur réel : `Livraison UPS 🇫🇷 <CKFWRmsu@apcbx0km.us>` ; objet : `🔔 Avis de passage UPS – colis en attente`.
- Classement : `HORS_CAMPAGNE` ; courriel frauduleux usurpant UPS, envoyé depuis un domaine non officiel et pointant vers un lien Google Cloud non UPS, sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; classement `SPAM` conservé ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `SPAM` ; historique post-action `9135950`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b7f2468653025|1a0b7f2468653025`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant.
- État consolidé : commit `b34c92aa284b7fe5ad6e123ac52924a271e5a5d8`.
- Métriques consolidées : commit `971f5d58ff1fb37eca5684e1866f53a77d897a0d`.

## Contrôle Gmail hors campagne — 2026-09-19T07:01:29+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b80a29250706f:message_added` — message et fil `1a0b80a29250706f` — observation `2026-09-19T05:01:17.044386Z` — historique source `9135958`.
- Expéditeur réel : `eFinancialCareers <emails@efinancialcareers.com>` ; objet : `The latest jobs picked for you!`.
- Classement : `HORS_CAMPAGNE` ; alerte d’offres personnalisée eFinancialCareers, ne provenant pas du domaine officiel de recrutement BPCE et sans lien avec la campagne de prospection bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9136027`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b80a29250706f|1a0b80a29250706f`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant.
- État consolidé : commit `3fd0b8b16a66a760cb1b46af1f32ff15a88f7c26`.
- Métriques consolidées : commit `4eaddc90316a0acde330d5558e7388aa352ee999`.

## Contrôle Gmail hors campagne — 2026-09-19T07:04:51+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b80d57d2fd577:message_added` — message et fil `1a0b80d57d2fd577` — observation `2026-09-19T05:04:44.314198Z` — historique source `9136061`.
- Expéditeur réel : `Lumosity <info@notifications.lumosity.com>` ; objet : `Your Daily Training Reminder`.
- Classement : `HORS_CAMPAGNE` ; rappel automatique d’entraînement Lumosity, sans lien avec l’alerte emploi BPCE ni avec la campagne de prospection bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9136140`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b80d57d2fd577|1a0b80d57d2fd577`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant.
- État consolidé : commit `b3270097a570cfecd9dc6ba45efab829c6ff6ccb`.
- Métriques consolidées : commit `3ef9453af33c44b9b1ea3fda49a659f38a28f3a9`.

## Contrôle Gmail hors campagne — 2026-09-19T07:08:53+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b810f696c444d:message_added` — message et fil `1a0b810f696c444d` — observation `2026-09-19T05:08:41.967670Z` — historique source `9136176`.
- Expéditeur réel : `Les investisseurs <newsletter@mail1.les-investisseurs.com>` ; objet : `🚨 Urgent : plus que quelques heures pour rejoindre Lucas Marchand`.
- Classement : `HORS_CAMPAGNE` ; newsletter promotionnelle d’investissement et de stratégie crypto, sans lien avec l’alerte emploi BPCE ni avec la campagne de prospection bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9136248`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b810f696c444d|1a0b810f696c444d`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant.
- État consolidé : commit `9b0070ff243edbfd58fb054f7daf16a2141f45ca`.
- Métriques consolidées : commit `894d6d1be00c7aae133a87ec64e9fa927ecd0468`.

## Contrôle Gmail hors campagne — 2026-09-19T07:40:23+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b82dc126be5f6:message_added` — message et fil `1a0b82dc126be5f6` — observation `2026-09-19T05:40:08.733701Z` — historique source `9136296`.
- Expéditeur réel : `Medium Daily Digest <noreply@medium.com>` ; objet : `The Boyfriend I Never Officially Had, and the Memories I Can’t Remove | Eki in Prism & Pen`.
- Classement : `HORS_CAMPAGNE` ; digest éditorial automatique Medium, sans lien avec l’alerte emploi BPCE ni avec la campagne de prospection bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9136367`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b82dc126be5f6|1a0b82dc126be5f6`.
- Aucun lien ouvert, aucune séquence modifiée, aucune file créée et aucun message sortant.
- État consolidé : commit `efdaf04f6df3a3d3879fa86ed1f157315bdf70b8`.
- Métriques consolidées : commit `fc966d3da95c47665f27059da6fe2c3fd8b3dd4a`.


## Contrôle Gmail hors campagne — 2026-09-19T08:06:06+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b8454628f4624:message_added` — message et fil `1a0b8454628f4624` — observation `2026-09-19T06:05:50.001962Z` — historique source `9136403`.
- Expéditeur réel : `Jean & Jody <momentum@libertywebi.com>` ; objet : `on recherche encore 10 motivés`.
- Classement : `HORS_CAMPAGNE` ; message promotionnel Momentum proposant un accompagnement commercial pour lancer un business en ligne, sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : libellé `Campagne/Hors campagne` ajouté et `UNREAD` retiré ; classement `SPAM` conservé. Libellés finaux : `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `SPAM` ; historique après action `9136424`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b8454628f4624|1a0b8454628f4624`.
- Sécurité : aucun lien commercial, de prise de rendez-vous ou de désabonnement ouvert ; aucune action sortante et aucun envoi.
- État consolidé : commit `4928af5597739247840a9f168a8531df6747a5b5`.
- Métriques consolidées : commit `201a2c8eab4e8c94a208246e551baa554e4b0201`.


## Contrôle LinkedIn bloqué — 2026-09-19T08:11:17+02:00

- Sources canoniques relues sur `main` : politiques et amendement d’exécution, réconciliation exhaustive, projection compacte, registre des 500 contacts, état et modèles validés.
- La projection précédente contient 5 ouvertures, 7 FU1 et 8 invitations, soit 20 actions candidates. Ces actions ne sont pas déclarées actuellement admissibles : elles nécessitent une nouvelle lecture fournisseur, la revalidation de chaque fil, des arrêts cross-canal et des quotas.
- Porte de couverture : `PARTIAL_RECONCILIATION`. Les 500 BANK-ID sont couverts par la dernière réconciliation complète, mais aucun delta LinkedIn ni état de fil n’a pu être lu pendant ce contrôle.
- Blocage : `BLOCKED_LINKEDIN_CAPABILITY` ; aucun moyen authentifié adapté n’était accessible dans cette exécution.
- Compteurs fournisseur du jour et sur 24 heures : inconnus, donc aucun calcul d’envoi n’a été présenté comme confirmé.
- Horaire : contrôle effectué avant 08 h 30 ; aucune ouverture, relance ou invitation anticipée.
- Résultat externe : 0 action ; aucun message saisi, aucun bouton d’envoi actionné, aucune invitation envoyée.
- Projection : commit `b328be181dbb14f2cada36e2f560a4728e9e79b0`.
- État et incident : commit `e157b18ac2773920eb127eb062f440cdecaf6cc6`.
- Métriques : commit `713dbbb09970dba25a09f0d4cf3249a233fb9bf8`.


## Contrôle Gmail hors campagne — 2026-09-19T08:30:46+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b85bed2abf81e:message_added` — message et fil `1a0b85bed2abf81e` — observation `2026-09-19T06:30:34.643847Z` — historique source `9136432`.
- Expéditeur réel : `Comptoir des Huiles <info@comptoirdeshuiles.com>` ; objet : `3 gouttes pas plus ?`.
- Classement : `HORS_CAMPAGNE` ; newsletter commerciale sur l’utilisation d’huiles végétales et des produits cosmétiques, sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : libellé `Campagne/Hors campagne` ajouté et `UNREAD` retiré. Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX` ; historique après action `9136573`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b85bed2abf81e|1a0b85bed2abf81e`.
- Sécurité : aucun lien commercial, de diagnostic, de fidélité ou de désabonnement ouvert ; aucune action sortante et aucun envoi.
- État consolidé : commit `a91991cadd543bae947bbaf756c67ea1cd011147`.
- Métriques consolidées : commit `8d60cba5caa3406723aa2ac247d821123951bb79`.


## Contrôle Gmail hors campagne — 2026-09-19T08:32:49+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b85c3cee7b643:message_added` — message et fil `1a0b85c3cee7b643` — observation `2026-09-19T06:30:54.799773Z` — historique source `9136499`.
- Expéditeur réel : `no_reply@efinancialcareers.com` ; objet : `Vote for your Ideal Employer and enter to win £1,250 / €1,450/ $1,650`.
- Classement : `HORS_CAMPAGNE` ; invitation promotionnelle à une enquête sur l’employeur idéal avec tirage au sort, sans offre d’emploi précise et sans lien avec l’alerte BPCE ni avec la campagne bancaire.
- Action vérifiée : libellé `Campagne/Hors campagne` ajouté et `UNREAD` retiré. Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX` ; historique après action `9136618`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b85c3cee7b643|1a0b85c3cee7b643`.
- Sécurité : aucun lien d’enquête, de préférences ou de désabonnement ouvert ; aucune action sortante et aucun envoi.
- État consolidé : commit `4deb4dfff75cfb01ec01566010d15617c81e1853`.
- Métriques consolidées : commit `1938b6a77cdca2fe6c88493804024e307928caef`.


## Contrôle Gmail hors campagne — 2026-09-19T08:50:04+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b86d83c88a914:message_added` — message et fil `1a0b86d83c88a914` — observation `2026-09-19T06:49:46.739139Z` — historique source `9136657`.
- Expéditeur réel : `Emergent <team@ship.emergent.sh>` ; objet : `Il te reste 10 crédits gratuits`.
- Classement : `HORS_CAMPAGNE` ; promotion de crédits gratuits et d’un pass d’essai pour créer un logiciel, sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : libellé `Campagne/Hors campagne` ajouté et `UNREAD` retiré. Libellés finaux : `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX` ; historique après action `9136726`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b86d83c88a914|1a0b86d83c88a914`.
- Sécurité : aucun lien commercial, communautaire, de préférences ou de désabonnement ouvert ; aucune action sortante et aucun envoi.
- État consolidé : commit `924f1d43593f056cd5f4225f5deea43ee917d24e`.
- Métriques consolidées : commit `7eab904a3f8a65d4b4ddcb4311395995a0a6ea3e`.

## Contrôle Gmail hors campagne — 2026-09-19T09:10:03+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b87fd66860924:message_added` — message et fil `1a0b87fd66860924` — observation `2026-09-19T07:09:48.501899Z` — historique source `9136765`.
- Expéditeur réel : `Katharine Viner <info@editorial.theguardian.com>` ; objet : `Just how bad is it? | Saturday Edition from the Guardian`.
- Classement : `HORS_CAMPAGNE` ; newsletter éditoriale sur l’actualité de l’intelligence artificielle, sans lien avec l’alerte emploi BPCE ni avec la campagne bancaire.
- Action vérifiée : libellé `Campagne/Hors campagne` ajouté et `UNREAD` retiré. Libellés finaux : `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX` ; historique après action `9136826`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b87fd66860924|1a0b87fd66860924`.
- Sécurité : aucun lien éditorial, commercial, de préférences ou de désabonnement ouvert ; aucune action sortante et aucun envoi.
- État consolidé : commit `ebe51410751be8372de2f5371926462e7fb39b56`.
- Métriques consolidées : commit `f80ae9596a237acf9461c031f24b0980e650028f`.


## Contrôle LinkedIn authentifié — 2026-09-19T09:26:57+02:00

- Sources canoniques relues sur `main` : politique, configuration LinkedIn v2.4, politique outreach v2.5, réconciliation, projection, registre des 500 BANK-ID, état et modèles validés.
- Accès fournisseur : session LinkedIn authentifiée opérationnelle ; l’incident `linkedin|capability_unavailable|2026-09-19` est classé `RESOLVED`.
- Relations et messagerie contrôlées en direct : aucune nouvelle acceptation de campagne ni réponse humaine.
- Cinq ouvertures revalidées sans conversation existante : BANK-387, BANK-399, BANK-385, BANK-381 et BANK-373.
- Sept FU1 revalidés sans réponse humaine ultérieure : BANK-206, BANK-213, BANK-175, BANK-235, BANK-066, BANK-144 et BANK-052.
- Huit invitations sans note revalidées sur les profils exacts, tous avec le signal `Se connecter` : BANK-295, BANK-314, BANK-331, BANK-337, BANK-343, BANK-352, BANK-358 et BANK-362.
- Vue des invitations envoyées : aucun envoi aujourd’hui ; un élément horodaté à 19 h et neuf éléments libellés « hier ». LinkedIn n’expose pas le total horodaté complet de la fenêtre glissante de 24 heures ; quota exact à recontrôler juste avant action.
- Horaire : précontrôle avant 09 h 30 ; aucune action anticipée.
- Blocage résiduel : `AWAITING_REQUIRED_TOOL_CONFIRMATION` au moment de toute communication représentative. Vingt actions conservées idempotemment.
- Résultat externe : 0 action ; aucun message saisi, aucun bouton d’envoi actionné, aucune invitation envoyée.
- Projection : commit `84f6f11807f2e97f1bd6a690960ca51b86f3c150`.
- État : commit `4cfd48d1a976a868b05fae73ddcbb5ecd8198d03`.


## Contrôle Gmail hors campagne — 2026-09-19T09:45:17+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b8a01ef98aab3:message_added` — message et fil `1a0b8a01ef98aab3` — observation `2026-09-19T07:45:03.851180Z` — historique source `9136898`.
- Expéditeur réel : `"'Lidl'" <UiPY0AB8xt136577698@1225uipy0ab8.us>` ; objet : `Félicitations, vous êtes le gagnant d'un Silvercrest airfryer, réclamez le maintenant`.
- Classement : `HORS_CAMPAGNE` ; courriel frauduleux usurpant Lidl, envoyé depuis un domaine non officiel et pointant vers un lien Google Cloud, sans lien avec l’alerte BPCE « Analyst » ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; classement `SPAM` conservé ; libellés finaux `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `SPAM` ; historique post-action `9136918`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b8a01ef98aab3|1a0b8a01ef98aab3`.
- Sécurité : aucun lien de gain, de désabonnement ou autre lien externe ouvert ; aucune action sortante et aucun envoi.
- État consolidé : commit `1f184edaed45b49fe99f7f47add09f42abfdda0f`.


## Contrôle Gmail hors campagne — 2026-09-19T09:57:22+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b8ab39499ed17:message_added` — message et fil `1a0b8ab39499ed17` — observation `2026-09-19T07:57:11.416534Z` — historique source `9136927`.
- Expéditeur réel : `Auchan <newsauchan@newsletters.auchan.fr>` ; objet : `Vos promos de semaine pro approchent…`.
- Classement : `HORS_CAMPAGNE` ; newsletter promotionnelle Auchan annonçant les promotions de la semaine suivante, sans lien avec l’alerte BPCE « Analyst » ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9136993`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b8ab39499ed17|1a0b8ab39499ed17`.
- Sécurité : aucun lien promotionnel, de compte, de préférences ou de désabonnement ouvert ; aucune action sortante et aucun envoi.
- État consolidé : commit `bb6e7c272b98404dced88eaefa0d8900ffa4d6bc`.


## Contrôle Gmail hors campagne — 2026-09-19T10:01:01+02:00

- Événement `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b8ae83c732569:message_added` — message et fil `1a0b8ae83c732569` — observation `2026-09-19T08:00:46.256037Z` — historique source `9137025`.
- Expéditeur réel : `"🟩 TIEGE HANLEY" <info@tiege.com>` ; objet : `Great Skin Doesn't Need More Guesswork`.
- Classement : `HORS_CAMPAGNE` ; newsletter commerciale sur une routine et des produits de soin de la peau, sans lien avec l’alerte BPCE « Analyst » ni avec la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9137099`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b8ae83c732569|1a0b8ae83c732569`.
- Sécurité : aucun lien commercial, de quiz, de compte ou de désabonnement ouvert ; aucune action sortante et aucun envoi.
- État consolidé : commit `7d76acd8ef71a824aab0a9b7d41736a8d0b18dcf`.


## Événement Gmail — 19 septembre 2026 à 10 h 04

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b8b13d482979f:message_added` ; message/fil `1a0b8b13d482979f` ; historique source `9137131`.
- Expéditeur vérifié : `CV-Library <Admin@careers.cv-library.co.uk>` ; objet : « 20 new Cyber Security Trainee jobs in Croydon ».
- Décision : `HORS_CAMPAGNE` — alerte automatique CV-Library pour des emplois Cyber Security Trainee à Croydon, étrangère à l’alerte BPCE « Analyst » et à la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `SPAM` ; historique post-action `9137156`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b8b13d482979f|1a0b8b13d482979f`.
- Sécurité : aucun lien d’offre, de compte ou de désabonnement ouvert ; aucune action sortante et aucun envoi.
- État consolidé : commit `4f334ca6c92067c1957b309166744576b2f1f1eb`.


## Événement Gmail — 19 septembre 2026 à 10 h 56

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b8e132f2dd8e7:message_added` ; message/fil `1a0b8e132f2dd8e7` ; historique source `9137193`.
- Expéditeur réel vérifié : `LIDL <cLAeqOYk@inmviocro.us>` ; objet : « yannebrou, Lidl vous offre un coffret d’outils Makita ».
- Décision : `HORS_CAMPAGNE` — usurpation Lidl probable : domaine expéditeur étranger à Lidl, chemin de retour opaque et liens Google Storage promettant une récompense ; aucun rapport avec BPCE ou la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `SPAM` ; historique post-action `9137238`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b8e132f2dd8e7|1a0b8e132f2dd8e7`.
- Sécurité : aucun lien de récompense ou de désabonnement ouvert ; aucune action sortante et aucun envoi.
- État consolidé : commit `509d3eb55be3564c0f0cbc63d512ca32906ba1ac`.


## Événement Gmail — 19 septembre 2026 à 11 h 01

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b8e5991391db7:message_added` ; message/fil `1a0b8e5991391db7` ; historique source `9137243`.
- Expéditeur vérifié : `"Loïc, Olga" <contact@invest-malin.com>` ; objet : « info utile Yann ».
- Décision : `HORS_CAMPAGNE` — newsletter Invest Malin consacrée aux upsells d’une conciergerie immobilière, étrangère à l’alerte BPCE « Analyst » et à la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9137314`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b8e5991391db7|1a0b8e5991391db7`.
- Sécurité : aucun lien éditorial ou de désabonnement ouvert ; aucune action sortante et aucun envoi.
- État consolidé : commit `4dade70878c0f0d982a890487272b8f0caf7ae43`.


## Événement Gmail — 19 septembre 2026 à 11 h 07

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b8eb471c0ce8b:message_added` ; message/fil `1a0b8eb471c0ce8b` ; historique source `9137351`.
- Expéditeur vérifié : `Cleor <info@mkt.cleor.com>` ; objet : « Faites rayonner votre automne 🍂 ».
- Décision : `HORS_CAMPAGNE` — newsletter commerciale de bijoux, étrangère à l’alerte BPCE « Analyst » et à la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9137423`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b8eb471c0ce8b|1a0b8eb471c0ce8b`.
- Sécurité : aucun lien commercial, de compte ou de désabonnement ouvert ; aucune action sortante et aucun envoi.
- État consolidé : commit `a55618bed4303b72b548fd36bff9cf98a13825b5`.


## Événement Gmail — 19 septembre 2026 à 11 h 26

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b8fc61c9b68f2:message_added` ; message/fil `1a0b8fc61c9b68f2` ; historique source `9137471`.
- Expéditeur vérifié : `Brawl Stars <no-reply@email.supercell.com>` ; objet : « La collab Brawl Stars x Duolingo est dispo ! ».
- Décision : `HORS_CAMPAGNE` — newsletter promotionnelle de jeu vidéo, étrangère à l’alerte BPCE « Analyst » et à la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9137533`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b8fc61c9b68f2|1a0b8fc61c9b68f2`.
- Sécurité : aucun lien promotionnel, de compte ou de désabonnement ouvert ; aucune action sortante et aucun envoi.
- État consolidé : commit `d73d0dfffeb06e463dc687e6f588bf0bcb818abc`.


## Événement Gmail — 19 septembre 2026 à 11 h 57

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b9197155b3c44:message_added` ; message/fil `1a0b9197155b3c44` ; historique source `9137568`.
- Expéditeur vérifié : `"L'Usine Digitale - Le Récap'" <usine-digitale@b2b.infopro-digital.com>` ; objet : « Le meilleur de la semaine : Agents autonomes, responsabilité introuvable ».
- Décision : `HORS_CAMPAGNE` — newsletter éditoriale sur l’IA et la cybersécurité, étrangère à l’alerte BPCE « Analyst » et à la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9137641`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b9197155b3c44|1a0b9197155b3c44`.
- Sécurité : aucun lien éditorial, publicitaire, de compte ou de désabonnement ouvert ; aucune action sortante et aucun envoi.
- État consolidé : commit `03b681b1b98c4d7b073e6a65aaaff5d1aa01dee3`.


## Contrôle LinkedIn — 2026-09-19T12:30:55+02:00

- Créneau : `12:30_REPLY_CHECK_AND_OUTREACH_BATCH` ; contrôle périodique et lot d’envoi autorisé, sans création d’un lot supplémentaire.
- Couverture fournisseur : session authentifiée ; boîte non lue vérifiée. Aucun message humain de campagne nouveau. Les non-lus visibles sont sponsorisés ou antérieurs et hors campagne.
- FU1 revalidés dans les fils exacts, sans réponse ni message ultérieur : `BANK-206`, `BANK-213`, `BANK-175`, `BANK-235`, `BANK-066`, `BANK-144`, `BANK-052`.
- Ouvertures revalidées sur les profils exacts comme relations de premier niveau avec action « Message » : `BANK-387`, `BANK-399`, `BANK-385`, `BANK-381`, `BANK-373`.
- Invitations revalidées sur les profils exacts avec action « Se connecter » : `BANK-295`, `BANK-314`, `BANK-331`, `BANK-337`, `BANK-343`, `BANK-352`, `BANK-358`, `BANK-362`.
- Formule messages : `min(20, 12 dus, 40 restants) = 12`. Formule invitations non finalisable : 8 candidates, 0 confirmée aujourd’hui, total exact glissant sur 24 h non exposé.
- Blocage : `AWAITING_REQUIRED_TOOL_CONFIRMATION_AND_EXACT_ROLLING_QUOTA_RECHECK`; même cause que le contrôle précédent, sans nouvelle notification.
- Résultat externe : 0. Aucun message saisi, aucun bouton d’envoi ou de connexion actionné, aucune invitation ni message envoyé.
- Récupération technique : 1 expiration de lecture en série ; session rétablie et contrôle des huit profils achevé au premier nouvel essai.
- Projection : commit `da8027da36cf06928fda41f79430e58da00038ee`.


## Événement Gmail — 2026-09-19T12:51:33+02:00

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b94ab3484c8ed:message_added` ; message/fil `1a0b94ab3484c8ed` ; observation `2026-09-19T10:51:22.712644Z` ; historique source `9137680`.
- Expéditeur réel vérifié : `YOOX PROMOTIONS <myoox@emails.yoox.com>` ; Reply-To `reply@emails.yoox.com` ; objet : « 🍁Vous avez bien lu : c’est le dernier jour ! Ne passez pas à côté de cette promo ».
- Authentification : DKIM, SPF et DMARC valides pour `emails.yoox.com`.
- Décision : `HORS_CAMPAGNE` — newsletter commerciale YOOX consacrée à une promotion, étrangère à l’alerte BPCE « Analyst » et à la campagne bancaire.
- Action vérifiée : ajout de `Campagne/Hors campagne` et retrait de `UNREAD` ; libellés finaux `CATEGORY_PROMOTIONS`, `Campagne/Hors campagne`, `INBOX` ; historique post-action `9137790`.
- Clé d’idempotence : `gmail|outside_campaign|1a0b94ab3484c8ed|1a0b94ab3484c8ed`.
- Sécurité : aucun lien promotionnel, de compte, de préférences ou de désabonnement ouvert ; aucune action sortante et aucun envoi.


## Événement Gmail — 2026-09-19T12:53:35+02:00

- Événement : `gmail:link_6a86ae1c16c481918a0c22b018cbab07:1a0b94bd2fb35544:message_added` ; message/fil `1a0b94bd2fb35544` ; observation `2026-09-19T10:52:36.754930Z` ; historique source `9137748`.
- Expéditeur réel vérifié : `PAIR Finance <service-client@pair-finance.fr>` ; Return-Path sur `ses.pair-finance.fr` ; objet : « Procédure de recouvrement en cours pour le compte de Klarna ».
- Authentification : DKIM, SPF et DMARC valides pour `pair-finance.fr` ; acheminement Amazon SES cohérent. Cela authentifie le domaine, pas la validité de la créance.
- Contenu : demande de règlement de 78,09 € au titre d’une facture Klarna de 2023, dossier `101001220587584`, avec lien de paiement et coordonnées bancaires.
- Décision campagne : `HORS_CAMPAGNE` avec `MANUAL_ATTENTION_REQUIRED`.
- Action vérifiée : ajout de `Campagne/Hors campagne` ; libellés finaux `UNREAD`, `CATEGORY_UPDATES`, `Campagne/Hors campagne`, `SPAM` ; historique post-action `9137825`. Le statut non lu et le classement Spam sont conservés pour éviter de masquer ou de légitimer automatiquement la demande.
- Clé d’idempotence : `gmail|outside_campaign_manual_attention|1a0b94bd2fb35544|1a0b94bd2fb35544`.
- Sécurité : aucun lien ouvert, aucun paiement, aucune réponse, aucun transfert et aucun effet sur les séquences de campagne.


## EMAIL_FOLLOWUPS_20260921_0830

- Préflight : politique et amendements relus sur `main`; registre de 500 contacts couvert ; Gmail, Outlook Réception/Envoyés et projection réconciliés.
- Résultat : 50 actions `SENT_CONFIRMED`, chacune réservée avant envoi, revalidée dans son fil, confirmée chez le fournisseur et persistée immédiatement.
- Séquencement : envoi unitaire, sans CC/CCI/pièce jointe, même boîte et même fil ; délai minimal de 12 secondes respecté après confirmation et persistance.
- Nouveaux messages hors campagne observés au préflight : six Gmail et une alerte emploi BPCE Outlook ; aucun nouveau retour humain de campagne ni demande manuelle.
- Reliquat : 49 FU1 et 6 FU2 restent dus ; aucune étape successive rattrapée le même jour pour un même contact.

- BANK-037 — outlook — refusal_thanks — `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH-1LpCAAAA` — 2026-09-21T06:40:18Z
- BANK-078 — gmail — refusal_thanks — `1a0c2b2f98e6294e` — 2026-09-21T06:41:43.000Z
- BANK-308 — outlook — refusal_thanks — `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH-1LpDAAAA` — 2026-09-21T06:43:37Z
- BANK-195 — gmail — refusal_thanks — `1a0c2b4ff4c6933b` — 2026-09-21T06:43:56.000Z
- BANK-042 — gmail — follow_up_1 — `1a0c2b549c1ef72f` — 2026-09-21T06:44:15.000Z
- BANK-369 — outlook — follow_up_1 — `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH-1LpEAAAA` — 2026-09-21T06:44:35Z
- BANK-375 — outlook — follow_up_1 — `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH-1LpFAAAA` — 2026-09-21T06:44:56Z
- BANK-376 — outlook — follow_up_1 — `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH-1LpGAAAA` — 2026-09-21T06:45:17Z
- BANK-384 — outlook — follow_up_1 — `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH-1LpHAAAA` — 2026-09-21T06:45:37Z
- BANK-406 — outlook — follow_up_1 — `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH-1LpIAAAA` — 2026-09-21T06:45:57Z
- BANK-418 — outlook — follow_up_1 — `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH-1LpJAAAA` — 2026-09-21T06:46:17Z
- BANK-463 — outlook — follow_up_1 — `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH-1LpKAAAA` — 2026-09-21T06:46:37Z
- BANK-468 — outlook — follow_up_1 — `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH-1LpLAAAA` — 2026-09-21T06:46:59Z
- BANK-478 — outlook — follow_up_1 — `AQMkADAwATM3ZmYBLTgxZGUtOGVmZS0wMAItMDAKAEYAAAN_a3C3nA4MQp3cOS7wcPvlBwAKgGIAO5KxSIw3Hyrzl9l0AAACAQkAAAAKgGIAO5KxSIw3Hyrzl9l0AAH-1LpMAAAA` — 2026-09-21T06:47:18Z
- BANK-493 — gmail — follow_up_1 — `1a0c2b86017da03a` — 2026-09-21T06:47:38.000Z
- BANK-496 — gmail — follow_up_1 — `1a0c2b8a882ae00d` — 2026-09-21T06:47:56.000Z
- BANK-102 — gmail — follow_up_1 — `1a0c2b8ee95d9e99` — 2026-09-21T06:48:14.000Z
- BANK-104 — gmail — follow_up_1 — `1a0c2b936745e43a` — 2026-09-21T06:48:33.000Z
- BANK-107 — gmail — follow_up_1 — `1a0c2b981695a7fd` — 2026-09-21T06:48:52.000Z
- BANK-108 — gmail — follow_up_1 — `1a0c2b9c7281ec1c` — 2026-09-21T06:49:10.000Z
- BANK-110 — gmail — follow_up_1 — `1a0c2ba11996de96` — 2026-09-21T06:49:28.000Z
- BANK-118 — gmail — follow_up_1 — `1a0c2ba59585505f` — 2026-09-21T06:49:47.000Z
- BANK-119 — gmail — follow_up_1 — `1a0c2baa164b33e8` — 2026-09-21T06:50:05.000Z
- BANK-121 — gmail — follow_up_1 — `1a0c2bae646cc17e` — 2026-09-21T06:50:23.000Z
- BANK-122 — gmail — follow_up_1 — `1a0c2bb36df29cf0` — 2026-09-21T06:50:44.000Z
- BANK-123 — gmail — follow_up_1 — `1a0c2bb8141832de` — 2026-09-21T06:51:03.000Z
- BANK-126 — gmail — follow_up_1 — `1a0c2bbc7b424afc` — 2026-09-21T06:51:21.000Z
- BANK-128 — gmail — follow_up_1 — `1a0c2bc100c3060e` — 2026-09-21T06:51:39.000Z
- BANK-129 — gmail — follow_up_1 — `1a0c2bc564ffd021` — 2026-09-21T06:51:58.000Z
- BANK-130 — gmail — follow_up_1 — `1a0c2bca2380af12` — 2026-09-21T06:52:17.000Z
- BANK-131 — gmail — follow_up_1 — `1a0c2bcebe1a4342` — 2026-09-21T06:52:35.000Z
- BANK-132 — gmail — follow_up_1 — `1a0c2bd3121cde49` — 2026-09-21T06:52:53.000Z
- BANK-134 — gmail — follow_up_1 — `1a0c2bd7855415a2` — 2026-09-21T06:53:12.000Z
- BANK-135 — gmail — follow_up_1 — `1a0c2bdc0c1359e1` — 2026-09-21T06:53:30.000Z
- BANK-137 — gmail — follow_up_1 — `1a0c2be09489c4f5` — 2026-09-21T06:53:49.000Z
- BANK-201 — gmail — follow_up_1 — `1a0c2be50e3645c6` — 2026-09-21T06:54:07.000Z
- BANK-202 — gmail — follow_up_1 — `1a0c2be94efc447c` — 2026-09-21T06:54:25.000Z
- BANK-205 — gmail — follow_up_1 — `1a0c2bedb45cc25f` — 2026-09-21T06:54:43.000Z
- BANK-208 — gmail — follow_up_1 — `1a0c2bf23d2f8b65` — 2026-09-21T06:55:01.000Z
- BANK-209 — gmail — follow_up_1 — `1a0c2bf6bfcfe077` — 2026-09-21T06:55:19.000Z
- BANK-211 — gmail — follow_up_1 — `1a0c2bfb635348b5` — 2026-09-21T06:55:39.000Z
- BANK-212 — gmail — follow_up_1 — `1a0c2bffd309b555` — 2026-09-21T06:55:57.000Z
- BANK-216 — gmail — follow_up_1 — `1a0c2c0457195e12` — 2026-09-21T06:56:15.000Z
- BANK-217 — gmail — follow_up_1 — `1a0c2c08c935aaa6` — 2026-09-21T06:56:33.000Z
- BANK-219 — gmail — follow_up_1 — `1a0c2c0d3736a0bf` — 2026-09-21T06:56:51.000Z
- BANK-221 — gmail — follow_up_1 — `1a0c2c11d7fa5a7a` — 2026-09-21T06:57:10.000Z
- BANK-224 — gmail — follow_up_1 — `1a0c2c16c484866e` — 2026-09-21T06:57:31.000Z
- BANK-237 — gmail — follow_up_1 — `1a0c2c1b2f07912d` — 2026-09-21T06:57:49.000Z
- BANK-238 — gmail — follow_up_1 — `1a0c2c1fe9331a65` — 2026-09-21T06:58:08.000Z
- BANK-241 — gmail — follow_up_1 — `1a0c2c24865d4f92` — 2026-09-21T06:58:27.000Z
