# Bank Job Research

Dépôt de travail de Yann-Emmanuel BROU pour une recherche de CDI junior en Île-de-France dans la data, les risques, les opérations bancaires et la transformation.

## Deux périmètres strictement séparés

### 1. Candidature aux offres

Toute la veille, la qualification, les alertes, les CV, les lettres, les messages courts pour une offre, les dossiers de candidature et la préparation aux entretiens sont regroupés dans [`recherche_emploi/`](recherche_emploi/README.md).

Sources canoniques :

- [règles de candidature](recherche_emploi/regles/REGLES_CANDIDATURES.md) ;
- [règles de CV](recherche_emploi/regles/REGLES_CV.md) ;
- [règles de lettre](recherche_emploi/regles/REGLES_LETTRES_MOTIVATION.md) ;
- [règles du message pour une offre](recherche_emploi/regles/REGLES_MESSAGES_MOTIVATION_OFFRE.md) ;
- [méthode France Travail](recherche_emploi/regles/METHODE_FRANCE_TRAVAIL.md).

La [roadmap de production](docs/PRODUCTION_ROADMAP.md) distingue les capacités
déjà testées, les Gates Phase 5 encore nécessaires, la mémoire des réponses,
l'architecture Supabase, l'orchestration ATS, l'adaptateur LinkedIn Easy Apply et
les travaux d'analytics prévus ultérieurement.

Le socle d'automatisation ATS est documenté dans
[`docs/ATS_AUTOMATION_IMPLEMENTATION.md`](docs/ATS_AUTOMATION_IMPLEMENTATION.md).
Il fournit un état SQLite local, une déduplication déterministe, un journal
d'événements, des contrôles anti-secret, une qualification automatique des offres,
une préparation en navigateur pour Greenhouse et SuccessFactors, des points de
reprise sans secrets, une authentification locale via 1Password et Microsoft Graph,
et une autorisation à usage unique avant toute soumission.

### 2. Prospection directe par email et LinkedIn

La campagne conserve séparément ses 500 contacts, ses variables de personnalisation, son modèle de premier message, ses relances, ses quotas, ses journaux et ses scripts. Le modèle validé `templates/message_motivation.md` reste inchangé.

## Principe de vérité

Aucun document ou message ne doit inventer une compétence, une expérience, une responsabilité, un résultat ou un contexte d'entreprise. L'offre officielle, les sources officielles de l'employeur et les preuves validées du parcours sont les seules sources admises.
