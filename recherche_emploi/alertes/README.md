# Alertes offres emploi — Yann

> Référence de la veille bancaire historique. Pour la recherche active IA, appliquer les [critères actuels](../config/linkedin_search_criteria.yaml) (0 à 1 an d’expérience obligatoire au maximum).

**Règles dédiées du 18 septembre 2026.** Ce dossier gouverne la veille d'offres, indépendamment de la campagne de contacts. Il remplace, pour cette veille seulement, les anciens mots-clés et critères contradictoires. Les plafonds d'emails, listes de prospects et échéances de septembre de la campagne ne s'appliquent pas ici.

## Deux entrées, une seule liste

**BPCE : événement Gmail existant.** À réception d'un email de l'alerte « Analyst », lire le message réel, extraire les offres, vérifier les fiches officielles et notifier dans ChatGPT. Conserver le déclencheur existant, sans le remplacer par une interrogation périodique de Gmail. Une confirmation d'abonnement n'est pas une offre. La veille ne peut signaler une offre BPCE avant l'arrivée de l'email correspondant.

**Sites carrière : contrôle horaire demandé.** Crédit Agricole, Société Générale et BNP Paribas selon les captures ; Arkéa reste inclus à la suite de son ajout antérieur. Effectuer séparément une recherche **data** et une recherche **analyste**, avec la variante anglaise **analyst** lorsque nécessaire. Réinitialiser le mot-clé entre les recherches, conserver les filtres propres au site, puis réunir et dédupliquer les résultats. SG et Société Générale sont une seule source.

| Source | Contrat | Localisation et expérience |
|---|---|---|
| Crédit Agricole | **CDD + CDI**, comme dans la capture | **0–2 ans** visible ; Île-de-France repris du critère antérieur, car la région sélectionnée est masquée |
| Société Générale | **CDI / Permanent contract** | **France** visible ; qualification finale Île-de-France et junior/expérience compatible selon les critères antérieurs |
| BNP Paribas | **CDI** | **Île-de-France** visible ; métier et niveau d'expérience sélectionnés masqués : ne pas inventer ces deux valeurs |
| Crédit Mutuel Arkéa | **CDI** | Île-de-France, junior/expérience compatible ; critères antérieurs, sans capture nouvelle |
| BPCE | Présélection de l'alerte puis qualification **CDI** | Île-de-France, junior/expérience compatible ; détail des filtres sauvegardés non vérifié |

Pour BNP, « Transformation numérique & data » est une **suggestion visible**, pas une sélection confirmée. Dans l'attente de la valeur exacte, ne pas imposer un filtre caché : rechercher avec les critères confirmés et qualifier les missions et l'expérience dans la fiche. Aucun niveau d'études supplémentaire n'est ajouté d'après une rubrique simplement repliée.

## Qualification

Lire la fiche complète : missions, prérequis, contrat, lieu, niveau et date. La cible est **Data Analyst**, y compris des intitulés différents si les missions sont réellement centrées sur l'analyse de données, la BI, les indicateurs, la qualité des données ou l'automatisation analytique. Le mot « analyste » ne suffit pas. **Les risques sont une préférence, pas une condition.** Les autres domaines restent ouverts.

Profil de référence : ingénieur informatique ECE, deux ans de Data Analyst en alternance chez Safran, Python/SQL/Excel/Power BI/automatisation et un an de projet entrepreneurial. Ne pas inventer d'expérience bancaire, d'anglais certifié ou de compétence non attestée. Distinguer obligatoire et souhaitable ; une information inconnue n'est pas automatiquement une compétence absente.

Conserver le critère antérieur de fraîcheur de **14 jours**, sur une offre active. La réception de l'email ou la découverte d'une page n'est pas sa date de publication. Une date manquante ou une incertitude utile est signalée **À VÉRIFIER**, sans prétendre que tous les critères sont validés. Une incompatibilité certaine est écartée avec un motif court. Une dérogation manuelle antérieure de Yann n'est jamais annulée par cette veille.

## Fichiers légers

- [offres.md](offres.md) : seules offres retenues ou à vérifier, avec lien officiel et résumé exploitable.
- [config.json](config.json) : sources, filtres, provenance et identifiants des deux automatisations.
- [etat.json](etat.json) : clés de déduplication, curseurs, décisions courtes, notifications et dernier incident par source.

Ne conserver aucune description intégrale ni copie d'email, aucun CV, cookie, secret ou fichier de contacts dans ce dossier. Les anciennes candidatures et la campagne restent intactes.

## Exécution et preuves

Le moteur d'exécution est l'automatisation ChatGPT avec ses outils réellement disponibles ; **ces fichiers ne sont pas un robot GitHub Actions autonome**. Lire ce README, la configuration et l'état sur `main` avant chaque passage. Une tâche activée ne prouve pas que les filtres ont été appliqués ni que la notification a été reçue.

Utiliser en priorité le moteur officiel avec un outil permettant réellement la navigation et la saisie. Une URL de filtre n'est considérée comme validée que si les paramètres et le résultat ont été vérifiés. Si le moteur dynamique est illisible, un index public peut aider à découvrir des fiches officielles, mais ce mode doit être marqué **couverture partielle** et ne remplace pas la preuve d'une recherche filtrée complète. Ne pas contourner connexion, CAPTCHA ou restriction ; ne pas prétendre qu'un outil de lecture sait cliquer ou remplir un formulaire.

Parcourir les pages nécessaires et conserver le point de reprise en cas de limite. Ne réanalyser une offre déjà traitée que si le contenu, la date ou les critères ont changé, ou si une vérification manquante devient disponible. Dédupliquer par groupe et référence, sinon URL canonique, entre mots-clés, emails et passages. Consulter en lecture seule l'ancienne liste `data/job_search_records/offres_a_postuler.csv` pour ne pas annoncer de nouveau un choix déjà connu.

Relire les SHA avant écriture ; fusionner les changements concurrents et conserver les éditions de Yann. Réserver dans l'état un lot stable avant de compléter `offres.md`. Réconcilier un lot interrompu avec les fiches et l'historique disponible ; ne pas répéter une notification d'état incertain. Une fiche contient sa référence et un identifiant de lot discret pour permettre la reprise. Distinguer préparation du message, production de la réponse et réception effective : aucun accusé ChatGPT n'est à inventer.

Les emails BPCE sont traités **avant** toute branche de campagne. L'ancien `config/bpce_job_alert_state.json` devient un pointeur de compatibilité vers ce dossier ; ne pas maintenir deux états BPCE concurrents. Préserver et fusionner tout reliquat d'état ancien apparu pendant la migration.

## Notifications et état initial

Un message français groupé contient les nouvelles offres : intitulé, entité, ville, contrat, expérience, date connue, lien officiel, correspondance et réserves. Même contenu essentiel dans GitHub. Aucun message répétitif lorsqu'il n'y a rien de nouveau ; un incident nouveau ou modifié est signalé une fois, puis son état reste visible dans GitHub.

Au contrôle initial du 18 septembre : seule la confirmation de création BPCE est disponible ; l'acheminement d'une vraie offre n'a donc pas été testé. Les pages publiques Crédit Agricole, BNP et Arkéa sont lisibles, mais leurs deux recherches filtrées ne sont pas encore validées. Le moteur Société Générale ne restitue pas ses résultats au lecteur public. Les valeurs cachées des filtres BNP restent à confirmer. **Il ne s'agit pas d'un inventaire exhaustif et il ne faut pas conclure à zéro offre compatible.**

Aucune réponse aux alertes, aucun email à un recruteur, aucune invitation LinkedIn et aucune soumission de candidature ne sont autorisés par cette veille.
