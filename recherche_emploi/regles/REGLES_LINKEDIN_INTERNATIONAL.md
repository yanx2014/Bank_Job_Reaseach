# Règles LinkedIn internationales / International LinkedIn rules

Validation : 30 septembre 2026  
Propriétaire : Yann-Emmanuel BROU

## Périmètre canonique / Canonical scope

Cette règle couvre uniquement la recherche et les alertes LinkedIn internationales. Elle remplace, pour ce canal, les anciennes contraintes « Île-de-France uniquement », « CDI uniquement » et « cinq groupes bancaires uniquement ». Elle ne modifie pas la campagne de prospection directe par email/LinkedIn.

La configuration exploitable par l’automatisation est dans `../config/linkedin_search_criteria.yaml`.

| Filtre | Français | English |
|---|---|---|
| Mot-clé / Keyword | analyst | analyst |
| Type de résultats | Emplois | Jobs |
| Date | La semaine dernière | Past week |
| Expérience | Premier emploi | Entry level |
| Type de contrat | Temps plein + Contrat | Full-time + Contract |
| Secteurs | Dans la chaîne V2 uniquement ; aucun filtre graphique de secteur | In the V2 string only; no native industry filter |
| Taille de l’entreprise | 501 employés minimum, imposé par V2 puis vérifié avant candidature | Minimum 501 employees, required by V2 then verified before application |
| Candidature simplifiée | Désactivée par défaut | Disabled by default |
| Pays | France, Royaume-Uni, États-Unis, Luxembourg, Suisse | France, United Kingdom, United States, Luxembourg, Switzerland |

Une seule alerte doit exister par pays, soit cinq alertes au total.

## Filtres LinkedIn V1

La V1 utilise uniquement les filtres natifs LinkedIn Jobs suivants :

- type de résultats : **Emplois** ;
- date : **La semaine passée** ;
- niveau d’expérience : **Premier emploi** ;
- types d’emploi : **Temps plein** et **Contrat**.

Ne pas activer les filtres graphiques de secteur, notamment **Finance**, **Services bancaires**, **Services d’investissement**, **Fintech** ou **Capital-investissement**. Les secteurs restent exclusivement dans la chaîne V2.

Le filtre **Candidature simplifiée** est désactivé par défaut et ne fait pas partie de la configuration canonique enregistrée dans GitHub.

## Chaîne de recherche V2

Toujours utiliser cette chaîne exacte en plus des filtres V1 :

> analyst contrat ou Temps plein ou CDI ou CDD au sein d'entreprise de 501 employés ou plus publié au cours de la semaine écoulée secteur service financiers ou banques d'investissement ou banques

La chaîne commence par **analyst**, car le filtre V1 ajoute déjà **Premier emploi**. Cela évite le début dupliqué et incorrect « premier emploi Premier empli analyst ».

La taille minimale de 501 employés et les secteurs présents dans V2 restent des critères obligatoires à vérifier sur chaque offre : la recherche sémantique LinkedIn n’est pas un filtre dur.

## Compatibilité de l’offre fournie par LinkedIn

Lorsque LinkedIn affiche une évaluation native de compatibilité pour une offre et que cette évaluation est lisible, non ambiguë et rattachée à l’offre en cours, elle devient la source principale pour l’analyse de compatibilité entre le profil de Yann-Emmanuel et l’offre.

Normalisation bilingue obligatoire :

| Valeur LinkedIn | Décision de compatibilité |
|---|---|
| **Low / Faible** | Rejeter l’offre et ne pas candidater |
| **Medium / Moyen** | Compatibilité acceptée ; poursuivre le workflow |
| **High / Élevé** | Compatibilité acceptée ; poursuivre le workflow |

Avec une valeur **Medium / Moyen** ou **High / Élevé**, ne pas recalculer l’adéquation détaillée à partir du nombre de compétences correspondantes ou des années d’expérience. L’objectif est d’utiliser l’évaluation déjà fournie par LinkedIn et d’éviter une seconde analyse coûteuse.

Cette simplification ne supprime pas les contrôles objectifs indépendants de la compatibilité : offre active, pays et période autorisés, type de contrat autorisé, entreprise comptant au moins 501 employés, exclusion des stages, langue obligatoire maîtrisée, exigences indispensables explicitement absentes, droit au travail ou sponsoring, informations obligatoires disponibles et absence de doublon.

### Règle éliminatoire de taille d’entreprise

Cette règle s’applique à la V1 :

- **501 employés ou plus** : le contrôle de taille est réussi ;
- **moins de 501 employés** : rejeter l’offre, ne pas candidater et ne pas inviter le recruteur pour cette offre ;
- **effectif inconnu ou non vérifiable** : ne pas supposer que l’entreprise est admissible. Enregistrer `NEEDS_COMPANY_SIZE_VERIFICATION` et suspendre la candidature jusqu’à obtention d’une preuve fiable.

Utiliser en priorité la taille affichée sur la page LinkedIn officielle de l’entreprise. Si elle est absente, utiliser une source officielle de l’entreprise. Ne jamais déduire l’effectif à partir de la notoriété, du chiffre d’affaires ou du nombre d’abonnés.

Fallback obligatoire : si la fonctionnalité LinkedIn disparaît, n’est pas affichée, ne peut pas être lue, renvoie une valeur inconnue ou ne peut pas être reliée avec certitude à l’offre en cours, appliquer l’intégralité des anciennes règles de qualification, notamment l’analyse des compétences, de l’expérience et des exigences indispensables. Ne jamais déduire ou inventer une note de compatibilité.

Pour chaque décision, journaliser uniquement les métadonnées non sensibles : valeur brute affichée, valeur normalisée, source LinkedIn, date de lecture et choix entre `linkedin_native_match` et `legacy_full_qualification_fallback`.

## Méthode hybride / Hybrid method

1. Collecter les résultats des alertes LinkedIn et ceux de recherches LinkedIn relancées périodiquement.
2. Fusionner les deux flux et dédupliquer par identifiant LinkedIn de l’offre.
3. Rejeter les offres hors pays, hors période, hors niveau, hors contrats, hors secteurs ou provenant d’une entreprise vérifiée à moins de 501 employés.
4. Appliquer d’abord la règle de compatibilité LinkedIn ci-dessus. Utiliser les anciennes règles détaillées de compétences et d’expérience uniquement lorsque le fallback est déclenché.
5. Vérifier l’offre complète, son statut actif, les contrôles objectifs obligatoires et le droit au travail avant de candidater.
6. Prioriser les offres les plus récentes, puis celles qui exposent Yann-Emmanuel à des problèmes métier concrets.
7. Enregistrer chaque offre et son statut dans le dépôt avant candidature.
8. Ne jamais candidater deux fois à la même offre.

La cadence d’une heure est recommandée pour la réactivité. La cadence de quatre heures reste l’option plus légère. Le choix final sera arrêté après la candidature pilote et l’observation du volume/bruit.

## Invitation LinkedIn au recruteur d’une offre

Après validation de l’éligibilité d’une offre, rechercher si l’offre ou LinkedIn identifie explicitement une personne chargée du recrutement ou membre de l’équipe de recrutement pour cette offre.

Une invitation personnalisée ne peut être préparée que si les éléments suivants sont vérifiés :

1. le profil LinkedIn exact de la personne est accessible ;
2. son identité et son employeur concordent ;
3. son lien avec le recrutement ou avec l’offre est explicite ;
4. l’offre a une compatibilité **Medium / Moyen** ou **High / Élevé**, ou a passé le fallback complet ;
5. aucune invitation identique, invitation en attente ou prise de contact initiale n’existe déjà pour cette personne et cette offre.

L’invitation doit faire référence à l’offre exacte et utiliser uniquement des informations vérifiées : prénom du recruteur, entreprise et intitulé court ou référence de l’offre.

### Langue du message

1. utiliser en priorité la langue principale officielle du profil LinkedIn du recruteur ;
2. si cette langue est absente ou ambiguë, utiliser la langue de l’offre ;
3. si le profil utilise une autre langue, traduire fidèlement le sens du modèle validé dans cette langue ;
4. conserver l’intitulé officiel de l’offre dans sa langue originale ;
5. ne jamais mélanger deux langues dans la même invitation.

### Modèle validé

Version française :

> Bonjour [Prénom], je viens de candidater au poste de [Intitulé court]. En découvrant votre rôle chez [Entreprise], j’ai eu envie de vous contacter. Au plaisir d’échanger avec vous !

Version anglaise :

> Hello [First name], I have just applied for the [Short title] role. After learning about your role at [Company], I wanted to reach out. I would be glad to connect!

Le modèle est validé le 29 septembre 2026. La note finale doit rester dans une limite de 200 caractères. Si l’intitulé complet dépasse cette limite, utiliser un intitulé court non ambigu ou la référence vérifiée de l’offre.

Parce que le message affirme que Yann-Emmanuel vient de candidater, aucune invitation ne peut être envoyée avant la confirmation technique de la candidature. Avant cette confirmation, enregistrer l’action avec le statut `WAITING_FOR_CONFIRMED_APPLICATION`.

Règles d’envoi :

- respecter le quota LinkedIn actif et les fenêtres horaires applicables ;
- revalider le profil exact immédiatement avant l’action ;
- empêcher tout doublon par personne et par offre ;
- confirmer techniquement l’envoi réel ; un statut « prêt » ou « préparé » ne constitue jamais une preuve d’envoi ;
- enregistrer uniquement des métadonnées non sensibles et la preuve technique de résultat ;
- si la personne est déjà connectée, ne pas envoyer une nouvelle invitation et appliquer la règle de contact existante.

Une offre **Low / Faible**, ou une entreprise vérifiée à moins de 501 employés, ne déclenche ni candidature ni invitation au recruteur pour cette offre.

## Candidature autonome / Autonomous application

Ordre d’accès aux candidatures externes :

1. candidature par email seul si disponible ;
2. réutilisation d’un compte employeur existant ;
3. réinitialisation du mot de passe via Gmail ou Outlook si nécessaire ;
4. création d’un nouveau compte employeur seulement si aucun compte réutilisable n’existe et si la candidature par email seul est impossible ;
5. récupération du code de vérification dans Gmail ou Outlook, puis reprise de la candidature.

Pour une offre en français, utiliser `recherche_emploi/cv/pdf/CV_Yann-Emmanuel_BROU.pdf`. Pour une offre en anglais, utiliser `recherche_emploi/cv/pdf/CV_Yann-Emmanuel_BROU_EN.pdf`. Tous les documents, réponses de formulaire, messages et questions posées à Yann doivent suivre la langue de l'offre.

Ne jamais inventer une compétence, une expérience, un résultat, un droit au travail ou une information personnelle. Une candidature nécessitant une information inconnue reste bloquée jusqu’à obtention de cette information.
