# AMENDEMENT PRIORITAIRE — RÈGLES FU1/FU2 ET RÉPONSES PERSONNALISÉES TERMINALES (2026-09-24)

Clé : `FOLLOWUP_TERMINAL_REPLY_VARIANTS_2026_09_24`. Cet amendement, validé explicitement par Yann-Emmanuel BROU le 24 septembre 2026, prévaut sur toute règle antérieure contradictoire concernant les absences, les FU1/FU2 et les réponses après absence de poste.

1. **Absence sans date de retour exploitable** : retirer et annuler toutes les FU1/FU2 et toute autre action automatique non envoyée. Statut `OOO_NO_RETURN_DATE_STOPPED`, `next_followup_at=null`. Aucun recontrôle ni réactivation par l’écoulement du temps ; seule une nouvelle instruction explicite de Yann peut lever l’arrêt.
2. **Absence avec date de retour explicite R** : la prochaine étape encore due devient admissible à R + deux jours ouvrés, à la même heure locale connue, puis au premier lot autorisé. Si aucune FU1 n’a été envoyée, cette étape est la FU1 ; si la FU1 est déjà confirmée, cette étape est la FU2. Aucun envoi pendant l’absence ni le jour du retour.
3. **Aucune réponse** : poursuivre la séquence normale FU1 puis FU2, chacune à deux jours ouvrés de l’envoi confirmé précédent, sous réserve de tous les contrôles.
4. **Après FU2** : fermer définitivement la séquence. Aucune FU3, aucune relance manuelle créée automatiquement et aucun autre contact de rattrapage.
5. **Yann a déjà répondu après le retour du contact** : fermer définitivement toutes les actions automatiques de suivi sur email et LinkedIn. Le message manuel de Yann est terminal pour l’automatisation.
6. **Aucune place dans l’équipe** : fermer immédiatement les FU1/FU2 puis autoriser au plus une réponse personnalisée terminale demandant si le contact connaît une équipe ou une personne recrutant un profil de data analyst et, le cas échéant, une mise en relation ou une transmission de candidature. Cette réponse n’est pas une FU et ne crée aucune suite.
7. **Choix de la variante** :
   - si le contact conseille explicitement de consulter le site d’offres ou le site carrières, utiliser la variante `CAREERS_SITE_ADVICE`, qui conserve la phrase sur la consultation des offres ;
   - si le contact indique seulement qu’il n’y a pas de place dans son équipe, sans conseil relatif au site d’offres, utiliser la variante `NO_TEAM_VACANCY`, sans passage sur les offres ;
   - si les deux éléments sont présents, `CAREERS_SITE_ADVICE` prévaut ;
   - un conseil générique de consulter le site carrières n’est pas une redirection manuelle. Une redirection vers une personne, une équipe, un service, une adresse précise ou une démarche spécifique reste `REDIRECTION_MANUAL_REQUIRED`.
8. **Sécurité et terminalité** : toute réponse humaine ferme d’abord les FU1/FU2. Au plus un des deux messages personnalisés peut ensuite être envoyé, uniquement au prospect externe vérifié, dans le même fil et par le même canal/compte, sans pièce jointe, CC ni CCI. Dédupliquer sur tous les canaux et toutes les versions de texte. Après `SENT_CONFIRMED`, statut `TERMINAL_PERSONALIZED_REPLY_SENT` et aucune action ultérieure. En cas d’identité, de fil, d’intention ou d’état d’envoi incertain : `REVIEW_REQUIRED` et aucun envoi.

Textes exacts et règles de sélection : `templates/refusal_thank_you.md`.

# AMENDEMENT PRIORITAIRE — DESTINATAIRE DES RELANCES EMAIL (2026-09-21)

Clé : `FOLLOWUP_EXTERNAL_RECIPIENT_GUARD_2026_09_21`. Cette section prévaut sur toute ancienne interprétation ambiguë du destinataire.

- Toute relance email de la campagne bancaire est destinée au prospect bancaire ciblé, dans le fil source vérifié, depuis la même boîte et sous le même objet.
- Ne jamais envoyer une relance de campagne à Yann, notamment à `yannebrou@gmail.com` ou `yann.brou222@outlook.com`, et ne jamais le mettre en CC/CCI.
- Les comptes rendus destinés à Yann restent dans ChatGPT et les journaux internes ; ils ne sont jamais une relance email et ne sont jamais inclus dans le corps externe.
- Avant chaque envoi, vérifier que le destinataire résolu est le contact du registre et qu'il n'est pas un compte ou alias de Yann. Si cette preuve manque, `RECIPIENT_SELF_ADDRESS_GUARD` et aucun envoi.
- Les règles d'absence restent obligatoires : sans date exploitable, arrêt définitif sans reprise automatique ; avec retour explicite R, premier envoi admissible à R + 2 jours ouvrés, dans un lot autorisé.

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

# Politique finale d’automatisation — campagne bancaire

**Statut : AUTORITAIRE**  
**Version : 2.0**  
**Entrée en vigueur : 14 septembre 2026**  
**Fuseau : Europe/Paris**  
**Source canonique : `docs/AUTOMATION_POLICY_FINAL.md`**  
**Amendements : 15 septembre 2026 — redirections manuelles, demandes sortantes sans réponse et fallback `Email 2` ; 16 septembre 2026 — intervalle de 12 secondes et reprise immédiate après réconciliation ; réponse unique après absence de poste ou retour humain défavorable**

**Clés d’amendement : `EMAIL2_FALLBACK_2026_09_15`, `PACING_12S_AND_NO_FIXED_RECOVERY_WAIT_2026_09_16`, `UNFAVORABLE_REPLY_2026_09_16`**

Cette politique gouverne les automatisations Gmail, Outlook, LinkedIn, les relances, la classification des retours, la veille d’offres et la persistance GitHub du projet `yanx2014/Bank_Job_Reaseach`.
## Amendement prioritaire — coupe-circuits et report quotidien (18 septembre 2026)

Clé : `DAILY_CUTOFFS_AND_CARRYOVER_2026_09_18`. Cette section prévaut sur toute ancienne règle d’arrêt quotidien contradictoire.

- Fuseau obligatoire : **Europe/Paris**.
- À partir de **17:30 inclus**, aucun outreach email ou LinkedIn : email initial, Email 2, invitation, premier message après acceptation, FU1, FU2 ou relance de demande manuelle.
- Les réponses et courtoisies consécutives à une réponse humaine restent autorisées uniquement **avant 18:00**. Elles ne comptent dans aucun quota journalier d’email ou de messages LinkedIn.
- À partir de **18:00 inclus**, aucun message sortant email ou LinkedIn, y compris réponse ou courtoisie.
- Toute action due ou détectée après sa limite est classifiée puis persistée, sans envoi, dans la file de report de `config/campaign_runtime_state.json`.
- Chaque entrée reportée conserve au minimum : `contact_id`, `channel`, `sequence_step`, `thread_id`, `due_at`, `deferred_at`, `cutoff_reason`, `original_priority` et la clé d’idempotence.
- Les reports sont repris au **premier lot autorisé du lendemain, normalement 08:30**, dans l’ordre de priorité initial, après revalidation du fil, des réponses, de l’absence, du quota, de l’identité et des doublons. Le report ne réinitialise jamais l’échéance.
- Une réponse humaine ferme les follow-ups automatiques sur les deux canaux. Si Yann a déjà envoyé un message après cette réponse, aucun follow-up automatique supplémentaire n’est autorisé. Après une réponse défavorable, une seule courtoisie validée peut être envoyée, puis la séquence reste fermée.

## Amendement prioritaire — lots de relances et absences (18 septembre 2026)

Clé : `RELANCES_BATCH_2026_09_18`. Cette section prévaut sur toute fréquence horaire ou règle d'absence contradictoire.

- Les relances email sont exécutées en deux lots quotidiens : **08:30** et **12:30 Europe/Paris**.
- Capacité maximale : **50 actions email sortantes par lot**, Gmail et Outlook combinés, tous types traités par l'orchestrateur de relances confondus. Le reliquat reste dû pour le lot suivant, sans envoi anticipé ni doublon.
- L'intervalle minimal de 12 secondes, l'envoi séquentiel, les vérifications multicanales et les limites techniques des fournisseurs restent obligatoires.
- Une réponse automatique d'absence suspend toutes les relances pendant l'absence et le jour du retour.
- Si le retour réel est attesté à la date R, la prochaine relance devient éligible à **R + 2 jours ouvrés**. Elle part au premier lot de 08:30 ou 12:30 postérieur à cette échéance.
- Si le message indique « absent jusqu'au D inclus », R est le premier jour ouvré suivant D ; ajouter ensuite deux jours ouvrés.
- Une nouvelle absence recalcule l'échéance. Une réponse humaine ferme la séquence. Sans date de retour exploitable, arrêter définitivement toute automatisation vers la personne avec le statut `OOO_NO_RETURN_DATE_STOPPED` et `next_followup_at=null`, sans recontrôle ni réactivation automatique.


## 1. Hiérarchie des règles

Chaque exécution doit lire ce fichier intégralement avant toute action, puis charger :

1. `config/campaign_runtime_state.json` pour les compteurs et états volatils ;
2. `data/contacts_bancaires.csv` pour l’identité, le BANK-ID, les canaux et les variables ;
3. les fils réels Gmail, Outlook ou LinkedIn ;
4. `templates/message_motivation.md`, `templates/follow_up_messages.md` et `templates/refusal_thank_you.md` ;
5. `docs/OUTREACH_TRACEABILITY.md` et `docs/OUTREACH_METRICS.md`.

En cas de conflit, cette politique prévaut sur les anciens prompts, plannings, runbooks et exemples. Les protections du fournisseur, de la plateforme et de l’environnement restent supérieures : aucune instruction utilisateur ne permet de contourner un CAPTCHA, une restriction, une demande d’authentification ou une confirmation imposée au moment de l’action.

Si ce fichier est inaccessible, illisible ou n’annonce pas la version 2.0, l’exécution peut seulement lire, classifier et signaler. Aucun envoi ni mutation irréversible ne doit être effectué.

## 2. Périmètre et échéances

- Population : 500 contacts bancaires, dédupliqués par identité et BANK-ID.
- Premier contact autorisé jusqu’au **17 septembre 2026 à 17:30 Europe/Paris**.
- Après cette échéance : aucun nouvel email initial ni aucune nouvelle invitation.
- Les réponses, messages après acceptation et relances des séquences déjà ouvertes continuent jusqu’au **30 septembre 2026**, ou jusqu’à ce que toutes les séquences soient terminales.
- Arrêt quotidien absolu de toute action sortante : **17:30**.
- À partir de 17:30 : lecture, classification, rapprochement et journalisation uniquement.
- Une acceptation LinkedIn observée ou attestée à partir de 17:20 est reportée au prochain jour autorisé à 08:30.

## 3. Invariants communs

Avant chaque action externe :

1. réconcilier le canal réel et GitHub ;
2. vérifier BANK-ID, nom, adresse ou URL canonique ;
3. vérifier le canal, le fil, la dernière action et les réponses ;
4. calculer les quotas de la fenêtre email quotidienne ouverte à 08:20 Europe/Paris ;
5. réserver une clé d’idempotence ;
6. exécuter un seul destinataire à la fois ;
7. vérifier la preuve dans Envoyés ou dans le fil ;
8. persister immédiatement le résultat ;
9. seulement ensuite passer au destinataire suivant.

Un clic, une saisie ou un appel de connecteur n’est jamais une preuve d’envoi. Seule la présence attestée dans Envoyés, Éléments envoyés ou le fil LinkedIn permet le statut `SENT_CONFIRMED`.

Clé d’idempotence : `contact_id + channel + sequence_step + thread_id`.  
Un résultat incertain interdit toute répétition tant que le fil ou le dossier Envoyés n’a pas été réconcilié.

Lorsqu’une exécution paraît bloquée ou qu’un état global reste `IN_PROGRESS`, aucune attente fixe de dix minutes n’est imposée. Réconcilier immédiatement le dossier Envoyés du fournisseur et le verrou individuel du destinataire. Reprendre seulement si l’absence du message dans Envoyés est attestée et qu’aucune réservation individuelle active ou aucun résultat incertain n’existe. Une réservation active reste prioritaire et ne doit jamais être doublée.

## 4. Éligibilité d’un premier email

Un email initial est autorisé seulement si :

- le BANK-ID et l’identité correspondent au registre ;
- une adresse email non vide et de format syntaxiquement valide est renseignée dans le registre, ou l’adresse exacte provient d’une redirection humaine explicite et vérifiable ;
- les colonnes `Statut email` et `Confiance email` ne constituent aucun filtre d’envoi : les niveaux fort, moyen, faible, « à vérifier » ou équivalents sont tous admissibles ;
- aucune réponse humaine, opposition, séquence fermée ou invalidation déjà confirmée de cette adresse n’existe ;
- aucun email initial n’est déjà confirmé pour cette personne et cette adresse ;
- le message et le CV adapté sont validés ;
- les quotas et la capacité réservée aux relances le permettent.

Une adresse non vide n’est exclue qu’en présence d’une invalidation déjà confirmée, d’un doublon, d’une opposition, d’une séquence fermée ou d’une incohérence d’identité. Le volume de rebonds ne déclenche aucune pause globale ; chaque rebond permanent arrête seulement l’adresse concernée.

Une adresse de redirection ne doit jamais être devinée. Si une réponse humaine fournit une personne ou une adresse exacte, créer un enregistrement lié à la source, vérifier l’identité et la déduplication, puis traiter comme un nouveau destinataire autorisé. En cas d’ambiguïté, classer `REVIEW_REQUIRED`.

### Adresse de secours `Email 2`

Le registre comporte les colonnes `Email 2`, `Statut email 2`, `Confiance email 2` et `Source email 2`. Une adresse `Email 2` est calculée pour toute ligne dont la confiance email est faible, pour toute ligne sans adresse `Email 1`, et pour toute adresse `Email 1` ayant reçu un rebond permanent, sans exception. Sa construction utilise exclusivement des domaines et des formats locaux observés sur des messages `SENT_CONFIRMED` du même groupe sans rebond permanent connu. Les preuves issues de noms composés sont prioritaires pour déterminer les points, tirets, suppressions d’espaces et autres séparateurs. `Email 2` doit être syntaxiquement valide, distincte d’`Email 1`, unique dans le registre et ne jamais avoir été invalidée.

Pour un contact à confiance faible dont `Email 1` n’a pas échoué, `Email 2` reste une solution de secours et n’est pas envoyée. Lorsqu’un rebond permanent d’`Email 1` est confirmé, l’automatisation ferme uniquement cette adresse, réserve la clé `contact_id + channel + email2_fallback + email2`, puis place `Email 2` dans `pending_email2_fallbacks`. Le message reprend exactement le contenu et la pièce jointe du premier contact, depuis la même boîte, mais constitue un nouveau fil à l’adresse alternative. Il faut contrôler Envoyés avant `SENT_CONFIRMED` et classifier tout retour de livraison.

Un envoi à `Email 2` consomme les plafonds Gmail, Outlook et combiné des emails initiaux de la fenêtre 08:20–08:20, mais n’ajoute pas une seconde personne à la métrique des contacts uniques. Aucune FU1/FU2 ne part tant qu’`Email 2` n’est pas confirmée envoyée et qu’aucun rebond permanent ultérieur n’a été observé.

La file LinkedIn n’est ouverte qu’après le rebond permanent d’`Email 2`. Si le contact se trouvait seulement dans une file LinkedIn préparée et qu’aucun clic d’invitation, invitation en attente, acceptation ou message n’a eu lieu, l’élément est placé en attente d’`Email 2` et retiré du lot LinkedIn prêt. Si une action LinkedIn a déjà commencé, la séquence LinkedIn continue même si `Email 2` est ensuite délivrée. L’historique n’est jamais supprimé : les retraits sont matérialisés par un statut et une preuve.

Si aucune preuve de domaine du même groupe n’existe, générer le candidat dans le registre mais le classer `REVIEW_REQUIRED_NO_GROUP_DELIVERY_EVIDENCE`; aucun envoi ne part sur une adresse inventée sans preuve. Les rebonds temporaires et indéterminés ne déclenchent pas `Email 2`.

## 5. Quotas et sessions email

Plafonds absolus de premiers contacts par fenêtre quotidienne de quota :

- Gmail : 50 emails initiaux par fenêtre ;
- Outlook : 50 emails initiaux par fenêtre ;
- combiné : 100 emails initiaux par fenêtre.

La fenêtre email est réinitialisée chaque jour à **08:20 Europe/Paris** et court jusqu’à 08:20 le lendemain. Il n’existe pas de compteur civil ou glissant supplémentaire pour les emails.

Seuls les emails initiaux consomment ces plafonds et alimentent les objectifs cumulés des sessions. Les FU1/FU2, réponses de remerciement après refus, réponses personnelles, copies et autres messages restent tracés dans des compteurs séparés, mais sont exclus des compteurs journaliers d’emails initiaux. Les limites techniques imposées directement par Gmail ou Outlook restent toujours applicables.

Une adresse `Email 1` ou `Email 2` déjà confirmée invalide et exclue avant toute action externe n’incrémente ni le compteur du lot ni le cumul journalier. Seuls les messages attestés `SENT_CONFIRMED` dans Envoyés consomment les compteurs d’emails initiaux. Un message réellement présent dans Envoyés puis suivi d’un rebond permanent reste compté comme envoi fournisseur ; le rebond affecte la délivrabilité et la séquence, pas le compteur de transmission.

Sessions d’emails initiaux :

| Heure | Objectif sortant cumulé maximal | Maximum nouveau dans la session |
|---|---:|---:|
| 08:30 | 25 | 25 |
| 09:30 | 50 | 25 |
| 10:30 | 75 | 25 |
| 11:30 | 100 | 25 |

Les objectifs portent uniquement sur les emails initiaux, combinés Gmail + Outlook. L’allocation entre boîtes est dynamique selon leur capacité réelle et le stock éligible. `25` n’est jamais un quota par boîte.

Au premier contrôle du matin, calculer toutes les relances pouvant devenir dues avant 17:30 et réserver leur capacité par boîte. Les sessions initiales ne peuvent pas consommer cette réserve. Une relance déjà due est prioritaire sur un premier email.

La croissance quotidienne est une cible de montée jusqu’à 100, pas une obligation aveugle. Une fois 100 atteint, la cible suivante reste 100. Un manque de stock qualifié, une capacité réduite dans la fenêtre courante ou une réserve de relances justifie un total inférieur ; aucune adresse douteuse et aucun doublon ne doivent être utilisés pour gonfler le volume.

Aucun envoi concurrent sur une même boîte. Deux automatisations ne doivent jamais envoyer simultanément.

Respecter un délai minimum de **12 secondes entre deux emails sortants**, toutes boîtes et tous types d’envoi confondus. Le délai commence après la confirmation du message précédent dans Envoyés et sa persistance GitHub.

## 6. Séquence email et relances

Machine d’état :

`READY → RESERVED → INITIAL_SENT → FU1_DUE → FU1_SENT → FU2_DUE → FU2_SENT → CLOSED_NO_REPLY`

- Relance 1 : deux jours ouvrés après l’envoi initial, à la même heure locale.
- Relance 2 : deux jours ouvrés après la relance 1, à la même heure locale.
- Jours ouvrés : lundi à vendredi. Les samedis et dimanches ne comptent pas. Les jours fériés ne sont exclus que s’ils sont explicitement fournis au calendrier.
- Une relance part obligatoirement de la même boîte, dans le même fil et sous l’objet existant.
- Aucun nouveau CV n’est joint à une relance sauf demande explicite du destinataire.
- L’échéance est une borne minimale. Le départ se fait au premier passage autorisé après l’échéance, jamais avant.
- Si l’échéance tombe après la fenêtre d’action ou si la capacité est épuisée, reporter au prochain jour ouvré à 08:30, en priorité.
- Après la deuxième relance sans réponse, fermer la séquence. Aucune troisième relance.
- Les modèles exacts se trouvent dans `templates/follow_up_messages.md`.

Avant chaque relance de candidature, contrôler les deux boîtes, le fil LinkedIn associé et GitHub. Toute réponse humaine sur n’importe quel canal ferme les FU1/FU2 automatiques de candidature de cette personne. Une demande explicite envoyée manuellement après cette réponse peut toutefois ouvrir la séquence distincte `MANUAL_REQUEST_AWAITING_REPLY` décrite en section 7.

## 7. Classification et effet des retours

| Catégorie | Effet obligatoire |
|---|---|
| Réponse humaine positive | Arrêt de toutes les relances ; notification prioritaire ; action humaine suivante |
| Entretien / proposition d’appel | Arrêt de toutes les relances ; notification immédiate |
| Réponse humaine neutre | Arrêt de toutes les relances ; classification et notification |
| Absence de poste, refus explicite ou autre retour humain clairement défavorable, sans redirection | Fermeture définitive multicanale ; réponse de courtoisie unique dans le même fil sur email ou LinkedIn selon `templates/refusal_thank_you.md`, sauf opposition à tout nouveau contact ou réponse déjà traitée |
| Redirection humaine vers une personne, un service, une équipe, une adresse ou un portail | Arrêt de la séquence automatique initiale ; classement `REDIRECTION_MANUAL_REQUIRED` ; traitement réservé à Yann ; aucune réponse de refus ni prise de contact automatique avec la cible indiquée |
| Retour défavorable et redirection mêlés ou ambigus | La redirection prévaut par prudence : classement `REDIRECTION_MANUAL_REQUIRED`, aucune réponse automatique et notification à Yann |
| Absence automatique avec date | Prochaine étape encore due à la date de retour explicite + 2 jours ouvrés, jamais pendant l’absence ni le jour du retour |
| Absence automatique sans date | Arrêt définitif `OOO_NO_RETURN_DATE_STOPPED`, `next_followup_at=null`, sans réactivation automatique |
| Accusé automatique | Ne compte pas comme réponse humaine ; séquence maintenue |
| Rejet automatique du processus | Fermeture de la séquence concernée |
| Rebond permanent 5.1.1/5.1.10 ou adresse inexistante | Arrêt d’Email 1 ; test unique d’Email 2 ; file LinkedIn seulement après échec permanent d’Email 2, sauf séquence LinkedIn déjà engagée |
| Rebond temporaire | Suspension 48 heures ; ne pas renvoyer l’initial ; attendre le statut final |
| Boîte non surveillée | Arrêt du canal email ; LinkedIn seulement si l’invalidité de l’adresse est explicite |
| Vérification antispam | Ne cliquer sur aucun lien ; bloquer le canal et signaler |
| Hors campagne | Aucun effet sur la séquence ni les métriques |
| Indéterminé | Aucune action irréversible ; revue requise |

Une réponse automatique ou un rebond ne compte jamais comme réponse humaine. Le taux global de rebond ne suspend pas la campagne, mais il doit être mesuré et signalé. Les autres contacts ne continuent que s’ils satisfont individuellement la règle d’adresse vérifiée.

### Réponse unique après un retour humain défavorable par email ou LinkedIn

Amendement `UNFAVORABLE_REPLY_2026_09_16`, autorisé le 16 septembre 2026. Les déclencheurs sont une réponse humaine indiquant clairement qu’aucun poste ou recrutement correspondant n’est disponible, un refus explicite de la candidature ou de poursuivre l’échange, ou un autre retour humain clairement défavorable à une suite sans proposition concrète en cours. Une absence de réponse, une réponse neutre, un simple remerciement ou l’indisponibilité pour un seul créneau de rendez-vous ne suffisent pas. Une candidature transmise à un responsable, une demande d’information ou une proposition d’échange n’est pas un refus. Tout cas ambigu reste `REVIEW_REQUIRED`.

Après un retour éligible reçu par email ou LinkedIn, toutes les relances automatiques de candidature restent définitivement arrêtées. Traiter néanmoins une seule réponse de courtoisie dans le même fil, après les contrôles ci-dessous. Pour un email, utiliser la même boîte et l’objet existant, sans pièce jointe, CC ni CCI. Cette réponse est tracée séparément et ne consomme pas le quota quotidien d’emails initiaux réinitialisé à 08:20. Pour LinkedIn, répondre dans le même fil, sans objet ni pièce jointe. Les créneaux d’action restent applicables ; hors créneau, conserver une action éligible non envoyée pour le prochain contrôle autorisé.

Ne pas déclencher cette réponse sur une réponse neutre, automatique, une absence ou un rebond. Ne pas l’envoyer si le destinataire demande explicitement à ne plus être contacté, si le ton constitue une opposition ferme à toute nouvelle sollicitation, si l’adresse email est automatisée ou `no-reply`, si le fil ou l’identité est ambigu, si une réponse à ce retour a déjà été traitée, si l’état d’envoi est incertain ou si la persistance GitHub n’est pas disponible. Toute redirection reste manuelle et prévaut sur le caractère négatif du retour.

Vérifier les deux boîtes et le fil LinkedIn : une réponse de courtoisie ou une demande de transmission déjà envoyée après ce retour, manuellement ou automatiquement, empêche un second envoi, même si le texte est différent. Une modification du modèle ne réinitialise aucune clé, aucun statut terminal et aucune preuve d’envoi. Aucun rattrapage rétroactif des fils déjà traités. Une réponse de courtoisie ne rouvre jamais la séquence et ne déclenche jamais une relance de demande manuelle, même si elle contient une demande de transmission.

Le texte exact commun aux deux canaux, autorisé le 16 septembre 2026, est conservé uniquement dans `templates/refusal_thank_you.md`, à lire sur `main` au moment de préparer la réponse. Remplacer seulement `[Prénom]` par le prénom vérifié. Ne pas utiliser l’ancien texte copié dans un prompt ou un brouillon en attente ; reconstruire uniquement les actions encore non envoyées et toujours éligibles.

Clé d’idempotence conservée : `contact_id + channel + refusal_thanks + thread_id`. Une seule réponse après ce retour pour le contact, tous canaux confondus. Le statut `SENT_CONFIRMED` exige une preuve fournisseur.

Cet amendement ne modifie ni le premier message d’approche email/LinkedIn ni les modèles FU1/FU2. La nouvelle accroche proposée pour le premier message reste hors déploiement tant que Yann n’a pas validé le message complet présenté.

### Redirections à traiter manuellement

Les absences de poste, refus explicites et autres retours humains clairement défavorables ne déclenchent la réponse de courtoisie que sans instruction de contacter une autre personne, un autre service, une autre équipe, une autre adresse ou un portail. Tout message qui oriente vers un autre interlocuteur ou canal est classé `REDIRECTION_MANUAL_REQUIRED`, y compris lorsqu’il contient aussi une formule négative telle que « je ne suis pas la bonne personne » ou « nous n’avons pas de poste dans mon équipe ».

Pour une redirection, fermer la séquence automatique du contact initial, conserver la preuve et notifier Yann avec la recommandation exacte. Ne jamais envoyer automatiquement la réponse de refus, ne jamais contacter automatiquement la personne ou le service recommandé, et ne jamais transformer la redirection en nouvel email initial. Le traitement de la redirection appartient à Yann.

### Relance d’une demande manuelle restée sans réponse

Après une réponse humaine ou une redirection, un message envoyé manuellement par Yann peut ouvrir une nouvelle attente uniquement si ce message formule une demande explicite nécessitant une réponse. Exemples de signaux admissibles : question directe ou formulations telles que « pourriez-vous », « pouvez-vous », « serait-il possible », « auriez-vous », « pourriez-vous me transmettre/m’indiquer/communiquer ». Un simple remerciement, accusé de réception, message informatif, réponse de courtoisie après refus, confirmation ou formule de politesse n’ouvre jamais cette attente.

Classer `MANUAL_REQUEST_AWAITING_REPLY` seulement si le message sortant est confirmé dans Envoyés, appartient à un contact identifié, constitue le dernier message humain significatif du fil et qu’aucune réponse humaine ultérieure n’existe. En cas d’ambiguïté sur l’existence d’une demande, classer `REVIEW_REQUIRED` et ne rien envoyer.

La relance devient due deux jours ouvrés après l’envoi manuel confirmé, à la même heure locale. Elle part de la même boîte, dans le même fil et sous l’objet existant, sans pièce jointe, CC ni CCI. Une seule relance dédiée est autorisée ; aucune deuxième relance de demande manuelle. Toute réponse reçue avant l’échéance ou avant l’envoi annule l’action.

Utiliser exactement le modèle « Email — relance d’une demande manuelle restée sans réponse » de `templates/follow_up_messages.md`. Clé d’idempotence : `contact_id + email + manual_request_fu1 + thread_id + source_message_id`. Vérifier Envoyés avant `SENT_CONFIRMED`, persister la preuve et tracer cette relance séparément des emails initiaux et des FU1/FU2 de candidature.

## 8. LinkedIn

### Invitations

- Maximum : 50 invitations par jour civil et par 24 heures glissantes.
- Invitation sans note.
- Les messages et relances ne consomment pas ce compteur d’invitations.
- Éligibles : email littéralement vide sans `Email 2` exploitable, ou adresse `Email 2` confirmée inexistante par une preuve permanente. Un rebond permanent d’`Email 1` seul place d’abord le contact en attente d’`Email 2`.
- Une confiance email faible ne suffit pas.
- Exclure les personnes déjà invitées, en attente, déjà en relation, ayant répondu ou déjà approchées avec succès par email.
- Objectif souple : terminer les invitations avant 13:00.
- Rattrapage autorisé jusqu’à 17:30 si le stock, le quota et la plateforme le permettent.

### Acceptations et message d’ouverture

Ordre de priorité LinkedIn :

1. réponses humaines et entretiens ;
2. réponses uniques de courtoisie après un retour LinkedIn défavorable éligible ;
3. messages reportés de la veille ;
4. messages d’ouverture devenus éligibles ;
5. relances dues ;
6. invitations issues de rebonds permanents ;
7. invitations pour emails vides.

Utiliser `accepted_at` uniquement s’il est attesté. Sinon enregistrer `first_observed_at` et attendre dix minutes après cette première observation. Ne jamais inventer l’heure d’acceptation.

Le message part au premier contrôle horaire après l’expiration du délai minimal. Un contrôle horaire ne garantit donc pas un envoi exactement à +10 minutes.

Avant envoi : URL, nom, BANK-ID, relation de premier niveau, fil, absence de message identique et absence de réponse humaine doivent être vérifiés.

### Réponse après un retour LinkedIn défavorable

Une absence de poste, un refus explicite ou un autre retour humain clairement défavorable ferme immédiatement la séquence sur tous les canaux. Appliquer les déclencheurs, exclusions et contrôles de la section 7 et de `templates/refusal_thank_you.md`. Une redirection reste manuelle ; une réponse neutre ou ambiguë n’est pas un refus ; aucune réponse automatique après une demande de ne plus être contacté. Pour un retour éligible non encore traité, préparer une seule réponse avec le texte exact de ce modèle, dans le même fil et sans objet. Vérifier le BANK-ID, l’URL canonique, le fil, le prénom, l’absence de réponse déjà envoyée après ce retour sur tous les canaux et acquérir la clé d’idempotence conservée avant l’action.

Après l’action, vérifier la présence du message dans le fil avant `SENT_CONFIRMED`, puis persister la classification, l’arrêt multicanal, la tentative, la preuve ou le report dans GitHub. Une exécution planifiée prépare seulement la réponse ; une exécution interactive autorisée peut la traiter si les confirmations imposées par l’environnement sont disponibles.

### Relances LinkedIn

- Relance 1 : deux jours ouvrés après le message d’ouverture confirmé.
- Relance 2 : deux jours ouvrés après la relance 1 confirmée.
- Première vérification du fil avant chaque relance.
- Aucune relance après une réponse humaine, un refus ou une proposition d’échange.
- Après la deuxième relance sans réponse : fermeture.
- Utiliser uniquement les variantes LinkedIn de `templates/follow_up_messages.md`.

### Limite des exécutions planifiées

Les exécutions planifiées du navigateur cloud peuvent détecter, classifier, calculer les échéances et préparer une file idempotente. Elles ne peuvent pas contourner une confirmation imposée au moment d’une communication externe.

Ainsi, une exécution planifiée LinkedIn reste en mode `READ_CLASSIFY_PREPARE`. Une exécution interactive autorisée traite en une seule fois tout le lot prêt, sans redemander le texte ou les destinataires, mais après les contrôles d’identité et de fil.

## 9. Architecture horaire

| Minute | Routine | Fonction |
|---|---|---|
| :00 | Contrôle Gmail | Lire, classifier, étiqueter et persister |
| :10 | Contrôle Outlook | Lire, classifier, catégoriser et persister |
| :20 | Contrôle LinkedIn | Réponses, acceptations, échéances et file prête |
| :30 à 08:30–11:30 | Sessions email | Relances dues d’abord, puis premiers emails dans la capacité restante |
| :40 | Orchestrateur des relances email | Envoyer les relances devenues dues et maintenir les réserves |
| 16:45 | Clôture | Réconcilier, rattraper les emails sûrs et reporter le reliquat |
| 17:30 | Arrêt | Plus aucune action sortante |

Les contrôles et relances restent actifs jusqu’au 30 septembre. Les quatre sessions de premiers contacts s’arrêtent après le 17 septembre.

## 10. Persistance GitHub

Toute mutation utilise la dernière révision de `main`. Après une action confirmée :

- écrire immédiatement l’événement avec l’identifiant fournisseur, l’heure, le destinataire et la preuve ;
- mettre à jour `config/campaign_runtime_state.json`, `docs/OUTREACH_METRICS.md` et `docs/OUTREACH_TRACEABILITY.md` ;
- relire la branche après écriture ;
- ne jamais écraser une mise à jour concurrente.

Si l’écriture GitHub échoue après un envoi confirmé, retenter uniquement la persistance avec la même clé d’idempotence. Ne jamais répéter l’envoi. Après deux échecs de persistance, arrêter l’exécution et signaler le blocage.

## 11. Gestion des erreurs

- Incident technique transitoire : maximum deux récupérations bornées dans l’exécution.
- Envoi incertain : contrôler Envoyés ou le fil avant toute nouvelle tentative.
- Session LinkedIn périmée : fermer uniquement les pages créées par l’exécution, réouvrir le fil authentifié et relire GitHub.
- CAPTCHA, avertissement, restriction ou authentification humaine : arrêter l’action ; ne pas contourner.
- Limite fournisseur ou quota : arrêter le canal concerné et reporter.
- Identité ou destinataire ambigu : aucune action externe.
- Une routine récurrente ne doit jamais s’auto-désactiver après un simple incident. Elle reste active, marque le canal `DEGRADED` ou `BLOCKED`, puis réessaie la lecture au passage suivant.
- Seul l’utilisateur, la fin planifiée de la campagne ou une suppression administrative peut désactiver définitivement une automatisation.
- Les erreurs et récupérations sont toujours journalisées.

## 12. Notifications

Notifier Yann uniquement pour :

- réponse humaine, entretien ou redirection ;
- rejet, rebond permanent ou ambiguïté nécessitant une décision ;
- CAPTCHA, restriction, reconnexion ou échec de persistance ;
- quota non atteint à 16:45 avec cause exacte ;
- achèvement d’un lot ou bilan quotidien significatif.

Si aucun changement significatif n’existe, ne pas envoyer de notification.

## 13. Veille d’offres

Banques suivies : BNP Paribas, BPCE, Natixis, Groupe Crédit Agricole, Société Générale et Crédit Mutuel Arkéa.

Garde-fous :

- CDI uniquement ;
- Île-de-France ;
- offre active ou republiée depuis quatorze jours maximum ;
- environ 0 à 3 ans d’expérience dans le cadre historique de cette campagne bancaire ; pour la recherche active IA, appliquer [la politique actuelle](../recherche_emploi/config/linkedin_search_criteria.yaml), maximum 1 an d’expérience obligatoire ;
- familles Business Analyst Risk/Finance, Risk IT/MOA Risques, Risk Data/Reporting ou Process/Transformation Risk-Finance-Operations ;
- aucune compétence obligatoire majeure absente du parcours réel ;
- documents personnalisés et vérifiés ;
- aucune soumission ATS sans validation spécifique de la candidature.

## 14. Règles supprimées ou remplacées

Sont obsolètes :

- les limites LinkedIn de 16:00 ou 16:40 ;
- les acceptations reportées dès 15:50 ou 16:30 ;
- les lots email du soir ou du week-end après 17:30 ;
- `25 par boîte` au lieu de 25 combinés ;
- l’obligation d’augmenter au-delà du plafond de 100 ;
- l’envoi à toute adresse simplement non vide ;
- la pause globale déclenchée par le taux de rebond ;
- le comptage d’un clic comme preuve d’envoi ;
- la désactivation automatique d’une routine après un incident transitoire ;
- les routines ponctuelles remplacées par l’architecture :00/:10/:20/:30/:40.

## 15. Critère de fin d’exécution

Une exécution est complète uniquement si elle a :

1. réconcilié les sources nécessaires ;
2. classé tous les nouveaux événements observés ;
3. exécuté ou reporté explicitement chaque action due ;
4. vérifié chaque résultat ;
5. persisté l’état et les métriques ;
6. laissé une cause précise pour tout reliquat.

« Aucun envoi » n’est pas un succès si des actions sûres étaient dues et réalisables.
## Autorisation permanente d’envoi LinkedIn — 18 septembre 2026

Clé : `LINKEDIN_STANDING_SEND_2026_09_18`.

Pour les premiers messages après acceptation et les FU1/FU2 couverts par les modèles validés, Yann accorde une autorisation métier permanente. Quand l’identité, le BANK-ID, l’URL canonique, la relation de premier niveau, l’échéance, le fil, l’absence de réponse/opposition/doublon et la persistance concordent, l’automatisation exécute sans redemander une validation du texte, du destinataire ou du lot. Cette autorisation ne contourne aucune confirmation réellement imposée au moment de l’action par le navigateur, LinkedIn ou l’environnement, ni CAPTCHA, restriction, authentification expirée, ambiguïté ou état d’envoi incertain.

## Lots de messages et rattrapage final — 18 septembre 2026

Clé : `OUTREACH_BATCHES_0830_1230_1430_2026_09_18`. Cette section prévaut sur les anciennes fréquences horaires.

- Lots normaux : **08:30** et **12:30 Europe/Paris**.
- Email : maximum **50 actions sortantes par lot**, plafond journalier **100** pour l’orchestrateur de relances, Gmail et Outlook combinés.
- LinkedIn : maximum **20 messages par lot**, plafond journalier **40** pour les ouvertures et FU1/FU2, hors invitations.
- Lot final à **14:30** uniquement s’il reste des actions dues et si le plafond journalier du canal n’a pas été atteint.
- Le lot final possède la même capacité technique, mais ne peut envoyer que le nombre nécessaire pour atteindre le plafond quotidien : il n’ajoute aucun quota supplémentaire.
- Les reliquats restent dus, ordonnés et idempotents. Aucun envoi ne part avant son échéance.
- L’autorisation métier permanente des ouvertures et relances LinkedIn reste active ; seules les protections externes réellement imposées demeurent applicables.
