# Audit de progression et d’exécution — 14 septembre 2026

Contrôle commencé à 10:02 et point de situation à 10:07 Europe/Paris. Demande de Yann : vérifier l’avancement réel de l’automatisation par rapport à la progression attendue. Cet audit ne constitue pas une reprise des envois.

## Sources et périmètre

- État réel des automatisations obtenu directement auprès du service : is_enabled, calendrier et dernier déclenchement. Un dernier déclenchement ne prouve pas à lui seul une exécution complète.
- Lecture de config/outreach_policy.json, config/campaign_runtime_state.json, docs/OUTREACH_METRICS.md, docs/AUTOMATION_REGISTRY.md et docs/OUTREACH_TRACEABILITY.md.
- Vérification directe des messages envoyés dans Gmail et dans le dossier Éléments envoyés Outlook.
- Aucun accès direct aux fils LinkedIn dans cette session : aucune capacité de navigateur cloud n’a été trouvée lors de la recherche de capacités disponibles. Les compteurs LinkedIn ci-dessous correspondent donc au dernier état documenté, principalement le bilan du 13 septembre à 21:15:51 Europe/Paris. Un éventuel envoi manuel non journalisé n’est pas exclu.
- Aucune recherche nouvelle d’offres et aucune soumission de candidature pendant cet audit.

## Résultats vérifiés

| Indicateur | Résultat | Portée de la preuve |
|---|---:|---|
| Emails initiaux cumulés Gmail / Outlook | 20 / 10 | Recherche Gmail complète, 20 messages et aucune page suivante ; dossier Éléments envoyés Outlook, 10 messages depuis le début de campagne et aucune page suivante |
| Emails envoyés ce lundi Gmail / Outlook | 0 / 0 | Recherche Gmail in:sent after:2026/09/13 vide ; dossier Envoyés Outlook filtré sur sentDateTime >= 2026-09-13T22:00:00Z vide |
| Invitations LinkedIn cumulées | 50 | Dernier registre : 46 profils avec email vide et 4 adresses invalides déjà approchées par email |
| Acceptations / messages LinkedIn initiaux | 10 / 7 | Dernier contrôle LinkedIn documenté ; non revérifié en direct pendant cet audit |
| Personnes uniques approchées enregistrées | 76 / 500 = 15,2 % | 30 emails + 50 invitations - 4 doublons de routage |
| Contacts ayant reçu un message initial enregistrés | 37 / 500 = 7,4 % | 30 emails et 7 messages LinkedIn ; une invitation seule n’est pas un message |

La recherche Outlook par mots-clés a initialement renvoyé zéro résultat. Elle n’a pas été utilisée pour conclure à l’absence d’envois : la vérification a été effectuée directement dans le dossier Éléments envoyés identifié par le service.

## Comparaison au plan validé

Le plan initial comporte 418 contacts routés vers l’email et 82 vers LinkedIn. Les cumuls prévisionnels sont théoriques, avant réaffectations après rebond et restrictions de plateforme.

| Point de passage | Emails cumulés prévus Gmail / Outlook | Personnes prévues au plan initial | Personnes enregistrées comme approchées |
|---|---:|---:|---:|
| Dimanche 13 septembre, fin de journée | 70 / 70 | 222 | 76 |
| Lundi 14 septembre, après les créneaux de 08:20 et 09:20 | 90 / 90 | 262 | 76 |
| Lundi 14 septembre, fin de journée | 120 / 120 | 322 | Objectif non encore échu au moment du contrôle |

- Retard à la fin du dimanche : 110 emails initiaux, soit 50 Gmail et 60 Outlook, et 36 profils du routage initial LinkedIn non encore approchés ; écart de 146 personnes au plan initial.
- Les deux premiers créneaux du lundi prévoyaient chacun jusqu’à 10 Gmail et 10 Outlook, soit 40 emails supplémentaires ; aucun n’est visible comme envoyé ce lundi.
- Au point de passage de 09:20 : écart de 150 emails au plan théorique ; écart global de 186 personnes au plan initial, sur la base du dernier compteur LinkedIn documenté.
- L’objectif du lundi reste 50 / 50 emails pour la journée entière. Il ne faut pas présenter tous les créneaux futurs comme déjà échus.
- 36 profils avec email vide restent non approchés dans le compteur documenté. Trois rebonds supplémentaires sont en file LinkedIn (BANK-023, BANK-026, BANK-030) et ne représentent pas de nouvelles personnes uniques. L’éligibilité effective de chaque profil doit être revérifiée ; le registre mentionne notamment une exigence d’adresse email pour BANK-295.

## État réel des moteurs d’envoi

Les quatre routines suivantes ont is_enabled=false dans le service, malgré les mentions Active conservées dans l’ancienne version du registre :

| Routine | Identifiant | Dernier déclenchement enregistré, Europe/Paris |
|---|---|---|
| Invitations LinkedIn 8h30 | 6aa3bce9e81081919c2e1080572fba48 | 12 septembre, 08:36:26 |
| Suivi prioritaire LinkedIn | 6aa3b0916ed4819195e7d575d189e5a4 | 12 septembre, 09:19:48 |
| Lots email sécurisés | 6aa3de2344308191b6532d1d26753190 | 12 septembre, 10:59:20 |
| Reliquat LinkedIn 11h | 6aa3bcebcff48191810a47acefb3749b | 12 septembre, 11:06:38 |

L’ancienne tâche ponctuelle Envoyer lot Outlook 10 est également désactivée, mais cela est attendu : le lot BANK-011 à BANK-020 a déjà été envoyé. Elle ne doit pas être réactivée ni recomptée comme un incident de production.

Restent activées : classification Gmail, classification Outlook, relances email, bilan quotidien et alertes banques junior. Ces contrôles ne remplacent pas les routines de premiers envois.

## Actions LinkedIn signalées comme échues

| Contact | Échéance de reprise enregistrée | Situation documentaire |
|---|---|---|
| BANK-206 — Anouar KOUROUT | 12 septembre à 08:30 | Message initial toujours non envoyé dans le registre |
| BANK-213 — Divyanshu Gupta | 12 septembre à 08:30 | Message initial toujours non envoyé dans le registre |
| BANK-235 — Sonia IMREK | 14 septembre à 08:30 | Report de la veille désormais échu |

Les vérifications antérieures de fil et d’identité ne remplacent pas un nouveau contrôle immédiatement avant l’envoi.

## Causes documentées et limites du diagnostic

- Les journaux attribuent le blocage LinkedIn à une confirmation demandée au moment de la communication, malgré l’autorisation permanente déjà enregistrée. Ce motif historique n’a pas été reproduit pendant cet audit et ne doit pas être présenté comme une exigence intrinsèque de LinkedIn vérifiée aujourd’hui.
- Le dernier incident Outlook documenté concerne BANK-031 : l’autorisation de transmettre le CV et le numéro n’a pas été reconnue lors de cette tentative. BANK-032 à BANK-040 ont ensuite été suspendus. Aucun nouvel essai pendant cet audit.
- Gmail et Outlook sont accessibles en lecture aujourd’hui. Cela ne prouve pas que toute tentative d’envoi serait acceptée.
- Le seuil global de rebonds est bien désactivé. Le canal email OPEN est une permission de campagne, pas une preuve de routine d’envoi active.
- L’incertitude de quota LinkedIn enregistrée le samedi concernait cinq invitations de référence du vendredi. Ce motif ancien doit être recalculé ; il ne démontre pas à lui seul une indisponibilité du quota le lundi.

## Incohérences supplémentaires

1. docs/AUTOMATION_REGISTRY.md présentait les quatre moteurs d’envoi comme actifs ; correction documentaire dans le cadre de cet audit, sans activation des tâches.
2. config/outreach_policy.json contient encore des états LinkedIn annonçant des automatisations activées ; ces champs descriptifs sont obsolètes face à l’état réel du service et du runtime.
3. La section today de config/campaign_runtime_state.json porte encore la date du 13 septembre, malgré un updated_at au 14 septembre. Elle ne doit pas être interprétée comme un compteur complet du lundi.
4. Le prompt réel de l’alerte emploi inclut CDI ou CDD, alors que la consigne enregistrée de Yann est CDI uniquement. Aucun changement du prompt pendant cet audit. Crédit Mutuel Arkéa est bien inclus, aux côtés de BNP Paribas, Natixis, BPCE, Groupe Crédit Agricole et Société Générale.
5. Le calendrier des lots initiaux s’arrête au 16 septembre. Le 17 septembre est une journée tampon dans le plan, mais aucun créneau email de rattrapage n’y est actuellement programmé dans cette routine.

## Relances, réponses et échéance

Les premières échéances de relance enregistrées sont au 15 septembre pour les envois du vendredi. L’absence de relance envoyée le lundi matin n’est donc pas, à elle seule, un retard. Le registre du lundi comptabilise une redirection email, deux personnes répondantes LinkedIn et un appel avec Essi King fixé au 14 septembre à 11:00 ; le rendez-vous n’a pas été revérifié dans le fil ni dans un calendrier pendant cet audit.

L’échéance des premiers contacts reste le jeudi 17 septembre 2026 à 16:00 Europe/Paris. Il reste 424 personnes non approchées selon le registre, dont 388 du routage email et 36 du routage initial LinkedIn. L’atteinte des 500 n’est pas garantie par la configuration actuelle. Un rattrapage exige une capacité d’envoi réellement vérifiée, la reprise séquentielle des lots non envoyés, le recalcul des fenêtres glissantes et un calendrier révisé, sans dépasser les plafonds ni contourner de restriction.

## Actions effectuées pendant cet audit

- Lecture des sources et vérification directe des emails envoyés.
- Enregistrement de cet audit et correction documentaire du registre des automatisations.
- Aucun email, invitation, message LinkedIn, relance ou candidature envoyé.
- Aucun is_enabled, calendrier, quota, autorisation ou règle de sécurité modifié dans le service d’automatisations.
- Aucun compteur LinkedIn ou curseur de réponse avancé sans preuve directe.

Conclusion : campagne en retard ; surveillance encore activée, mais moteurs de premiers contacts désactivés. Une correction de registre ne constitue pas un rattrapage de production.
