# Workflow de candidature — source, personnalisation et exécution

## Source canonique

`data/contacts_bancaires.csv` contient les 500 contacts. Toute correction d’identité, d’adresse, de fonction, d’URL ou de variable est d’abord appliquée à cette source.

## Qualification

Les contacts et offres doivent respecter la taxonomie, l’Île-de-France, le CDI et l’expérience compatible. Une offre active doit dater ou avoir été republiée depuis quatorze jours maximum et ne comporter aucune compétence obligatoire majeure absente du parcours réel.

## Personnalisation

Les variables `variable1` à `variable6` et les cinq variantes de CV sont les seules sources autorisées pour générer les messages. `templates/message_motivation.md` fournit le message initial ; `templates/follow_up_messages.md` fournit les quatre variantes de relance email/LinkedIn.

## Barrière d’envoi

La politique autoritaire est `docs/AUTOMATION_POLICY_FINAL.md` version 2.0. Une adresse non vide n’est plus suffisante : un premier email exige un statut vérifié et une confiance forte, ou une redirection humaine exacte. Le taux global de rebond ne ferme pas la campagne ; chaque rebond permanent ferme uniquement l’adresse concernée et déclenche la file LinkedIn.

Avant toute action : identité, canal, fil, réponse, modèle, CV, quota, réserve de relances et idempotence doivent être vérifiés.

## Automatisations

Le registre réel se trouve dans `docs/AUTOMATION_REGISTRY.md`. Gmail, Outlook et LinkedIn sont contrôlés à des minutes différentes afin d’éviter les écritures concurrentes. Les quatre sessions initiales sont à 08:30, 09:30, 10:30 et 11:30. Les relances sont calculées et envoyées au premier passage autorisé après leur échéance. Toute action confirmée est immédiatement inscrite dans l’état, les métriques et la traçabilité.
