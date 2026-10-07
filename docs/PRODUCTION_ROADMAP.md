# Roadmap vers le système autonome de candidature en production

**Version :** 2026-10-07  
**Branche de travail :** `phase5-playwright-acceptance-gates`  
**Principe :** aucune phase n'est déclarée terminée tant que ses tests
d'acceptation et son pilote réel ne sont pas réussis.

## 1. Résultat final recherché

Le système doit pouvoir :

1. rechercher des offres selon une politique canonique et une cadence contrôlée ;
2. dédupliquer et qualifier chaque offre ;
3. préparer les bons documents dans la langue de l'offre ;
4. trouver, réutiliser, réinitialiser ou créer le compte ATS nécessaire ;
5. remplir la candidature, vérifier chaque valeur et gérer les pièces jointes ;
6. suspendre proprement les cas bloquants nécessitant une intervention humaine ;
7. soumettre une seule fois après l'autorisation applicable ;
8. confirmer techniquement le résultat sans nouvelle tentative ambiguë ;
9. enregistrer un historique secret-free ;
10. envoyer ensuite l'invitation LinkedIn personnalisée validée, si le recruteur
    exact a été identifié.

Le modèle cible est **human-on-the-loop** : le système exécute seul les actions
ordinaires autorisées par le mandat de campagne. Yann intervient uniquement pour
les informations inconnues, les décisions ambiguës, les CAPTCHA/MFA, les
changements de politique et les exceptions à risque.

## 2. État réel des capacités annoncées

| Capacité | État vérifié | Ce qui manque avant la production |
|---|---|---|
| Analyse et compatibilité de l'offre | **Implémenté et testé dans le cœur ; intégration LinkedIn partielle** | Prouver la lecture fiable de l'indicateur LinkedIn et son fallback complet sur un lot réel. |
| Sélection et téléversement du CV/Resume | **Implémenté dans le cœur navigateur** | Implémenter et tester la comparaison automatique avec la dernière version LinkedIn juste avant chaque candidature. |
| Lettre/message de motivation | **Règles et génération disponibles** | Intégrer la génération, le contrôle factuel, le format PDF si requis et le dépôt dans le bon champ ATS. |
| Invitation LinkedIn personnalisée | **Modèle validé ; automatisation non acceptée** | Identifier le recruteur exact, attendre la confirmation de candidature, contrôler les doublons et prouver l'envoi. |
| Remplissage des formulaires | **Partiel** | Compléter le profil candidat, les documents, les réponses réutilisables et les cas propres à chaque ATS. |
| Gestion des comptes ATS | **Construite et partiellement testée en réel sur CDPQ Workday** | Terminer les Gates Phase 5, puis tester réutilisation, création et reset sur les trois familles ATS. |
| Soumission autonome | **Cœur de sécurité testé ; pas encore validée de bout en bout en production** | Réussir les pilotes réels, la confirmation, la reprise et l'audit anti-secret. |

Le mot **OUI** signifie donc que la capacité existe au moins sous forme de règle ou
de code. Il ne signifie pas encore qu'elle est prête à fonctionner sans
surveillance sur toutes les offres.

# Programme I — Libération des candidatures ATS

## Phase 0 à Phase 4 — Fondations

**État : TERMINÉES ET TESTÉES**

Acquis principaux :

- registre, déduplication, états et journal d'événements ;
- qualification déterministe et sélection linguistique des documents ;
- inspection/remplissage Playwright avec readback ;
- checkpoints sans secrets ;
- isolation par origine ATS ;
- intégration locale 1Password et Outlook ;
- autorisations limitées et à usage unique ;
- MCP secret-free et comportement fail-closed.

Ces phases restent soumises aux tests de non-régression de chaque phase suivante.

## Phase 5 — Candidature ATS réelle de bout en bout

**État : EN COURS — priorité absolue**

### Déjà accompli

- support Workday/CDPQ ajouté ;
- résolution et création contrôlée du compte CDPQ ;
- authentification du compte confirmée ;
- Gate 11A reconcilié avec l'état local `authenticated` ;
- sécurité des transactions de création de compte testée ;
- préflight d'écriture/archivage 1Password réussi ;
- autorisation de campagne, approbations dérivées et révocation testées ;
- garde-fou provisoire racine `AGENTS.md` ajouté.
- contrat de suivi CSV normalisé ajouté avec validation, déduplication,
  compatibilité avec le registre historique et tests de non-régression.
- Gate 12A exécuté de nouveau le 7 octobre 2026 : `PASS` sur l'origine CDPQ
  exacte et la réquisition `R04871`, étape `my_information`, huit contrôles
  visibles inventoriés, aucune donnée personnelle saisie, aucun document
  téléversé et aucune soumission. Le rapport précédent a été préservé localement.
  Ce résultat ne résout pas l'incertitude du pilote de remplissage ultérieur.

### Étapes Phase 5, dans cet ordre

1. **Gate 12A — inventaire authentifié : TERMINÉ**
   - ouvrir `My Information` avec le Login 1Password exact-origin ;
   - inventorier les contrôles visibles ;
   - ne saisir aucune donnée et ne pas avancer.

2. **Complétude du profil candidat**
   - inventorier toutes les informations et pièces demandées ;
   - classer chaque donnée en : connue, à demander, dérivable avec preuve ou
     interdite ;
   - ajouter les informations et documents manquants dans un stockage privé.

3. **Gate de remplissage et readback**
   - remplir chaque étape Workday avec les données approuvées ;
   - vérifier la valeur réellement affichée après saisie ;
   - bloquer tout champ obligatoire inconnu ou toute valeur discordante.

4. **Gate documents**
   - verrouiller la langue originale de l'offre ;
   - vérifier la dernière version LinkedIn du CV/Resume ;
   - téléverser uniquement le document canonique synchronisé ;
   - générer et joindre une lettre seulement si elle est utile ou obligatoire.

5. **Gate Review**
   - vérifier toutes les réponses et pièces jointes ;
   - détecter exactement une action finale ;
   - produire un checkpoint `prepared` sans cliquer sur Submit.

6. **Gate de soumission**
   - dériver une autorisation job-bound depuis le mandat de campagne ;
   - consommer l'autorisation une seule fois ;
   - cliquer une seule fois ;
   - enregistrer une preuve technique secret-free.

7. **Reprise et cas bloquants**
   - CAPTCHA/MFA : préserver la session, notifier Yann, attendre, puis reprendre ;
   - erreur ambiguë : état terminal de revue manuelle et aucune nouvelle tentative
     automatique ;
   - redémarrage : reprendre au dernier checkpoint vérifié.

8. **Pilotes multi-ATS**
   - Workday/CDPQ ;
   - Greenhouse ;
   - SAP SuccessFactors ;
   - au moins un cas de compte existant, un reset, une création, un CAPTCHA/MFA,
     un redémarrage et une confirmation de soumission.

9. **Audit final Phase 5**
   - suite complète verte ;
   - absence de doublons ;
   - scan Git, SQLite, rapports, événements et logs pour les secrets ;
   - panne 1Password/Outlook testée en fail-closed ;
   - revue explicite avant fusion.

### Critère de sortie Phase 5

Une candidature ATS réelle et éligible traverse toutes les étapes jusqu'à la
confirmation, sans secret exposé, sans double soumission et sans intervention
humaine hors événements explicitement bloquants.

## Phase 6 — Mémoire des réponses et profil candidat

**État : À FAIRE**

### 6A. Enregistreur Power Automate Desktop

Créer un enregistreur local des réponses saisies manuellement dans les formulaires
LinkedIn et ATS.

Pipeline :

1. capturer le libellé, le type de champ, la réponse et le contexte ATS ;
2. exclure immédiatement mots de passe, codes, liens, tokens, cookies et données
   de session ;
3. placer les nouvelles réponses dans une zone locale chiffrée de quarantaine ;
4. normaliser les champs équivalents ;
5. demander une validation uniquement pour une nouvelle réponse ou un conflit ;
6. promouvoir la réponse validée vers le catalogue réutilisable ;
7. enregistrer la provenance, la date et la version de la réponse.

### 6B. Profil candidat complet

Ajouter les catégories manquantes :

- identité et coordonnées ;
- autorisation de travail et sponsoring par pays ;
- formation ;
- expériences ;
- compétences ;
- disponibilité et prétentions ;
- réponses diversité/consentements lorsqu'elles sont autorisées ;
- documents français et anglais ;
- réponses propres à un employeur ou à une juridiction.

### Tests d'acceptation Phase 6

- aucun secret capturé ou synchronisé ;
- une question identique réutilise la réponse validée ;
- une réponse contradictoire bloque l'automatisation ;
- toute donnée sensible a une classification et une politique de rétention ;
- les données inconnues ne sont jamais inventées.

## Phase 7 — Règles canoniques et cerveau du dépôt

**État : PARTIEL**

### 7A. Résoudre les contradictions actuelles

Avant toute automatisation de masse, aligner :

- CDI/Île-de-France contre Temps plein/Contrat et cinq pays ;
- ancien chemin `CV_Yann-Emmanuel_BROU_EN.pdf` contre
  `Resume_Yann-Emmanuel_BROU.pdf` ;
- modèle anglais d'invitation présent dans le dépôt contre le modèle validé le
  plus récent ;
- seuils, secteurs exclus, taille d'entreprise et règles de sponsoring ;
- politique CAPTCHA/MFA et degré réel d'autonomie.

### 7B. Finaliser les cinq fichiers AGENTS.md

1. racine : mission, priorité, autorité et sécurité ;
2. `src/ats_automation/AGENTS.md` : architecture et invariants runtime ;
3. `recherche_emploi/AGENTS.md` : recherche, qualification, documents et messages ;
4. `scripts/AGENTS.md` : Gates Windows, diagnostics et absence de retry aveugle ;
5. `tests/AGENTS.md` : exigences de régression et d'acceptation.

Leur version définitive attend l'analyse de la conversation externe manquante.

### Tests d'acceptation Phase 7

- une seule règle canonique par sujet ;
- toutes les règles métier ont une représentation exécutable ou un test ;
- les anciens documents sont marqués remplacés ;
- des prompts de test prouvent les décisions AUTO, ASK, BLOCK et RESUME.

## Phase 8 — Base de données Supabase

**État : À FAIRE — après stabilisation des contrats de données**

Supabase remplace progressivement la dispersion entre SQLite local et registres
CSV/JSON pour les métadonnées de production. SQLite reste utilisable comme cache
local et journal de reprise tant que la synchronisation n'est pas prouvée.

### Préparation du contrat de données — réalisée le 7 octobre 2026

- sept tables CSV publiques et normalisées : offres, évaluations, candidatures,
  recherches, événements, documents et actions recruteur ;
- modèle privé séparé pour les réponses de formulaires, sans valeur personnelle
  versionnée dans GitHub ;
- schéma JSON, règles de collecte par étape et validateur exécutable ;
- déduplication rétrocompatible avec `data/job_application_registry.csv` ;
- colonnes conçues pour une migration directe vers des tables Supabase.

Cette préparation ne vaut pas démarrage de la Phase 8 : le schéma Postgres, les
migrations, la RLS et la synchronisation restent à construire et à accepter.

### Données candidates

- entreprises et groupes ;
- offres et sources ;
- décisions de qualification ;
- candidatures et étapes ;
- catalogue de réponses validées ;
- documents et empreintes ;
- checkpoints sans valeurs secrètes ;
- événements, autorisations et preuves ;
- recruteurs, invitations et statuts ;
- quotas et exécutions planifiées.

### Frontières de sécurité

- mots de passe et secrets : **1Password uniquement** ;
- tokens et sessions navigateur : **stockage local sécurisé uniquement** ;
- documents personnels : bucket privé ou stockage local approuvé, jamais bucket
  public ;
- code et politiques : GitHub ;
- Supabase : métadonnées et données candidat strictement autorisées.

### Exigences de mise en œuvre

- migrations versionnées ;
- environnements développement, staging et production ;
- RLS sur toutes les tables exposées ;
- politiques de moindre privilège testées en autorisation et refus ;
- aucune clé `service_role` dans le navigateur ou GitHub ;
- journal d'audit et sauvegardes ;
- tests de synchronisation et de reprise avant abandon d'une source existante.

### Tests d'acceptation Phase 8

- isolation stricte des données ;
- tests RLS pour SELECT/INSERT/UPDATE/DELETE ;
- migrations rejouables ;
- import idempotent de l'historique ;
- aucun secret ou doublon ;
- reprise après coupure réseau sans perte ni double action.

Références de mise en œuvre :

- https://supabase.com/docs/guides/database/postgres/row-level-security
- https://supabase.com/docs/guides/deployment/going-into-prod
- https://supabase.com/docs/guides/deployment/database-migrations

## Phase 9 — Recherche automatisée et orchestration de production

**État : PARTIELLEMENT SPÉCIFIÉ — exécution de masse après les Phases 6 à 8**

### Paramètres désormais verrouillés

- requête LinkedIn canonique exacte : `analyst secteur services bancaires banque
  d'investissement services financiers entreprises de 501 employés ou plus` ;
- filtres communs : mois écoulé, premier emploi, temps plein et contrat ;
- deux modes : classique et Candidature simplifiée, cette dernière ajoutant
  uniquement le filtre Easy Apply ;
- ordre des marchés : New York, Londres, Suisse, Île-de-France ;
- finir les résultats exacts d'un marché avant de passer au suivant ;
- arrêter au message LinkedIn signalant les résultats approximatifs et consigner
  la frontière dans `search_runs.csv` sans enregistrer les offres situées après ;
- compatibilité faible : enregistrer le rejet, ne pas postuler ni inviter, puis
  masquer l'offre ; compatibilité moyenne/élevée : appliquer toutes les règles
  d'éligibilité ; compatibilité absente ou ambiguë : qualification complète ;
- minimum 501 employés et maximum deux candidatures confirmées par entité légale.

### Paramètres restant à définir explicitement

- méthodes de recherche : LinkedIn, alertes, sites carrière et autres sources
  approuvées ;
- ordre des pays ;
- fréquence de nouvelle candidature par entreprise et par groupe ;
- plafond quotidien global et par pays ;
- cadence de recherche et heures d'exécution ;
- stratégie de réessai ;
- quotas LinkedIn ;
- arrêt lorsque les résultats ne correspondent plus exactement ;
- priorité des offres et répartition par canal.

### Cycle de production

`rechercher → dédupliquer → qualifier → préparer → résoudre le compte → remplir
→ vérifier → soumettre → confirmer → inviter → journaliser`.

### Tests d'acceptation Phase 9

- dry-run d'une journée complète ;
- quotas et caps toujours respectés ;
- maximum par entreprise/groupe respecté ;
- aucun emploi déjà traité réanalysé inutilement ;
- aucun doublon de candidature ou d'invitation ;
- arrêt/résumé corrects après erreur ;
- notification claire de tous les blocages ;
- redémarrage sans répétition d'action externe.

### Définition de « système ATS fonctionnel »

Le système est fonctionnel uniquement quand il peut exécuter ce cycle sur les trois
familles ATS validées pendant plusieurs lots contrôlés, avec Yann en supervision
et non en opérateur de chaque formulaire.

# Programme II — Paresse ultime : LinkedIn Easy Apply

## Phase 10 — Adaptateur Playwright pour les candidatures simplifiées

**État : À FAIRE APRÈS LA MISE EN PRODUCTION ATS**

Réutiliser le même cœur de qualification, de réponses, de documents,
d'autorisation, de déduplication et d'audit. Ne pas créer un second système
indépendant.

### Étapes

1. inventaire des variantes Easy Apply ;
2. adaptateur Playwright multi-étapes ;
3. classification automatique des champs ;
4. réutilisation du catalogue de réponses ;
5. upload du CV/Resume synchronisé ;
6. readback de chaque étape ;
7. gestion des questions nouvelles ;
8. checkpoint et reprise ;
9. revue et action finale unique ;
10. confirmation, fermeture de l'onglet et passage à l'offre suivante.

### Pilotes obligatoires

- formulaire simple ;
- formulaire multi-étapes ;
- upload de document ;
- questions obligatoires ;
- question inconnue ;
- erreur réseau ;
- CAPTCHA/MFA ;
- résultat ambigu ;
- redémarrage après checkpoint.

### Critère de sortie

Yann ne remplit plus manuellement les candidatures simplifiées ordinaires. Il
intervient uniquement pour les informations inconnues, les challenges manuels et
les exceptions de politique.

# Programme III — Excellence

Ce programme est **parallèle** au développement du système. Il ne doit pas bloquer
les Gates de production.

## Certifications prioritaires

1. IELTS General ;
2. certification Financial Markets ;
3. certification AI Agents with Claude.

## Cadence

- avec CDI : **1 h 30 par jour** ;
- sans CDI : cadence à redéfinir selon le volume de candidatures et la date cible
  de chaque examen.

Pour chaque certification, créer séparément : objectif de score, date cible,
programme officiel, diagnostic initial, calendrier, examens blancs et critère de
réussite.

# Programme IV — Analytics

**État : PLUS TARD**

À commencer seulement après stabilisation de la collecte de données.

Indicateurs futurs :

- offres trouvées, qualifiées, rejetées et soumises ;
- conversion par pays, entreprise, source et ATS ;
- délais par étape ;
- causes de blocage ;
- taux de réponse et d'entretien ;
- efficacité des invitations recruteurs ;
- erreurs, reprises et interventions humaines ;
- version du CV/Resume et documents utilisés.

# Ordre d'exécution retenu

1. Gate 12A terminé ; rapprochement CDPQ en lecture seule effectué : les 11
   contrôles sont actuellement vides/non sélectionnés, mais l'échec précédent
   demeure ambigu. Examiner manuellement le verrou avant tout nouveau remplissage ;
2. terminer tous les Gates Phase 5 ;
3. construire l'enregistreur Power Automate Desktop et le profil candidat ;
4. réconcilier les règles et finaliser les cinq AGENTS.md ;
5. construire puis sécuriser Supabase ;
6. définir quotas, fréquences et nouvelles méthodes de recherche ;
7. lancer les lots ATS supervisés et valider la production ;
8. construire l'adaptateur LinkedIn Easy Apply ;
9. ajouter les analytics ;
10. poursuivre le programme de certifications en parallèle.
