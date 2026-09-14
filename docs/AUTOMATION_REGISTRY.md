# Registre réel des automatisations — campagne bancaire

**Mise à jour : 14 septembre 2026 à 17:55 Europe/Paris**  
**Politique autoritaire : [docs/AUTOMATION_POLICY_FINAL.md](AUTOMATION_POLICY_FINAL.md), version 2.0**

Chaque tâche active doit lire intégralement la politique finale puis `config/campaign_runtime_state.json` avant d’agir. En cas d’indisponibilité ou d’écart de version, elle passe en lecture/classification seulement. Un incident d’exécution ne désactive jamais automatiquement une routine récurrente.

## Automatisations actives

| Minute / heure | Titre | ID cloud | Jusqu’au | Fonction et capacité d’action |
|---|---|---|---|---|
| :00, dès 08:00 | Classification Gmail horaire | `6aa80429c3948191b0eafd318ccc5453` | 30 sept. | Lit et classe réponses, absences, redirections, rejets et rebonds; étiquette; met à jour les arrêts et files; aucun envoi |
| :10, dès 08:10 | Classification Outlook horaire | `6aa3bcb929708191ba4fee972deff43f` | 30 sept. | Même traitement dans Outlook avec catégories et curseur idempotent; aucun envoi |
| :20, dès 08:20 | Contrôle LinkedIn horaire | `6aa3b0916ed4819195e7d575d189e5a4` | 30 sept. | Classe les réponses, détecte les acceptations, calcule ouverture +10 min et FU1/FU2, prépare le lot; en planifié: `READ_CLASSIFY_PREPARE`, aucun clic ni message |
| 08:30 | Session email 08h30 | `6aa7dd4130908191bbc58cedf9bb8ec6` | 17 sept. | Vise 25 sortants cumulés, 25 nouveaux maximum |
| 09:30 | Session email 09h30 | `6aa7dd434484819189735f3113eb2de0` | 17 sept. | Vise 50 sortants cumulés, 25 nouveaux maximum |
| 10:30 | Session email 10h30 | `6aa7dd45c50c8191ad2a631f41b4d7bd` | 17 sept. | Vise 75 sortants cumulés, 25 nouveaux maximum |
| 11:30 | Session email 11h30 | `6aa7dd47a734819185707005d6512c98` | 17 sept. | Vise 100 sortants cumulés, 25 nouveaux maximum |
| :40, dès 08:40 | Relances email horaires | `6aa3de25268c81918d6652086042f615` | 30 sept. | Envoie FU1 puis FU2 au premier passage après deux jours ouvrés, dans la même boîte et le même fil; aucune troisième relance |
| 16:45 | Clôture campagne 16h45 | `6aa3de2714f081918ed0abc544d8c1ff` | 30 sept. | Réconcilie les canaux, traite les derniers emails sûrs avant 17:30, prépare le reliquat LinkedIn et journalise l’écart |
| Chaque heure | Alertes banques junior | `6aa3adcb255481918ceb9ffc239e3fbd` | Sans fin fixée | Détecte et déduplique les CDI junior admissibles; ne soumet jamais une candidature ATS sans validation spécifique |

Les quatre sessions email utilisent un plafond combiné de 100 messages, 50 par Gmail et 50 par Outlook, vérifié sur le jour civil et les 24 heures glissantes. Tous les messages sortants comptent. La répartition entre boîtes est dynamique, les relances dues réservent leur capacité avant les nouveaux contacts et aucun volume n’est forcé avec une adresse non sûre.

## Relances obligatoires

- Email FU1 : deux jours ouvrés après l’initial confirmé.
- Email FU2 : deux jours ouvrés après FU1 confirmé.
- LinkedIn ouverture : premier contrôle après `accepted_at + 10 minutes`, ou `first_observed_at + 10 minutes` si l’heure d’acceptation manque.
- LinkedIn FU1 : deux jours ouvrés après l’ouverture confirmée.
- LinkedIn FU2 : deux jours ouvrés après FU1 confirmé.
- Toute réponse humaine sur Gmail, Outlook ou LinkedIn arrête toutes les relances automatiques du contact sur les deux canaux.
- Une absence automatique suspend selon sa date de retour; un hard bounce ferme seulement l’adresse et alimente la file LinkedIn.

## Automatisations retirées ou laissées désactivées

| Titre | ID cloud | Motif |
|---|---|---|
| Ancien préflight LinkedIn retiré | `6aa3bce9e81081919c2e1080572fba48` | Doublon du contrôle horaire; ancienne logique d’envoi direct planifié |
| Reliquat LinkedIn retiré | `6aa3bcebcff48191810a47acefb3749b` | Créneau 11:00 et limite 13:00 remplacés par la file horaire |
| Ancien classificateur Gmail retiré | `6aa3b07922c08191827cf3a55f9c23d3` | Déclencheur historique remplacé par la réconciliation Gmail v2 |
| Ancien lot email retiré | `6aa3de2344308191b6532d1d26753190` | Lots ponctuels et horaires obsolètes remplacés par les quatre sessions |
| Rattrapage Gmail exécuté manuellement | `6aa8046277d48191ac7684a79421f6ee` | Tâche ponctuelle terminée; ne jamais la réactiver |

## Priorités d’exécution

1. Réponse humaine ou entretien.
2. Relance email due et capacité réservée.
3. Message LinkedIn reporté ou devenu éligible après dix minutes.
4. Relance LinkedIn due.
5. Premier email vérifié et de confiance forte.
6. Invitation LinkedIn issue d’un hard bounce, puis d’un email vide.

## Gestion des erreurs et preuve

- Clé d’idempotence : `contact_id + channel + sequence_step + thread_id`.
- Réservation avant action; preuve dans Envoyés ou le fil; persistance avant le destinataire suivant.
- Un clic, une saisie ou un appel de connecteur n’est pas une preuve.
- Deux récupérations techniques bornées maximum par exécution.
- Un envoi incertain n’est jamais répété avant réconciliation.
- CAPTCHA, restriction, authentification perdue, identité ambiguë ou quota fournisseur arrêtent le canal concerné sans contournement.
- Un échec transitoire marque `DEGRADED` ou `BLOCKED`, mais ne désactive pas la tâche récurrente.
- Arrêt absolu des actions sortantes à 17:30 Europe/Paris.
