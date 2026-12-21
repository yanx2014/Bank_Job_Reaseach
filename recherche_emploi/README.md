# Recherche d'emploi — candidature aux offres

Ce dossier est la source de vérité pour toute la recherche d'emploi **hors prospection directe par email ou LinkedIn**.

## CV canoniques par langue

Les deux seuls CV à utiliser pour postuler sont :

- français : `cv/pdf/CV_Yann-Emmanuel_BROU.pdf` ;
- anglais : `cv/pdf/Resume_Yann-Emmanuel_BROU.pdf` (Resume).

La langue de l'offre détermine automatiquement lequel joindre. Les anciens PDF sont rangés dans `cv/pdf/archive/` et ne doivent pas être joints à une candidature. La personnalisation par offre concerne le message et, si nécessaire, la lettre de motivation — jamais le CV.

## Périmètre

- `alertes/` : collecte, filtres, état et liste des offres.
- `offres/` : registre des offres à traiter.
- `candidatures/` : dossiers produits par groupe et référence.
- `cv/` : CV canoniques français et anglais, ainsi que les archives historiques.
- `regles/` : règles canoniques de qualification et de rédaction.
- `modeles/` : trames de travail pour une candidature à une offre.
- `config/` : paramètres de recherche et références des CV par langue.
- `scripts/` : outils de traitement des candidatures.
- `entretiens/` : préparation aux entretiens.

## Recherche LinkedIn internationale

Le nouveau périmètre LinkedIn international est défini par :

- `config/linkedin_search_criteria.yaml` : critères bilingues et paramètres exploitables par l'automatisation ;
- `regles/REGLES_LINKEDIN_INTERNATIONAL.md` : méthode hybride alertes + recherches périodiques et chaîne de candidature.

Les critères approuvés le 20 décembre 2026 ciblent les USA (entreprises américaines de toute taille), la France et le Royaume-Uni (entreprises américaines comptant au moins 1 000 salariés dans le monde), les métiers Forward Deployed Engineer, Applied AI Engineer et Software Engineer, à temps plein, 0–1 an (les fourchettes 0–3, 1–3 et 1–5 ans passent le filtre) et un salaire annuel de base de 120 000 USD aux États-Unis, 48 000 EUR en France et 48 000 GBP au Royaume-Uni. Recherche quotidienne multicanal.

## Séparation obligatoire

La campagne de prospection conserve séparément ses contacts, messages email/LinkedIn, relances, quotas, journaux et scripts. Le modèle validé `templates/message_motivation.md` n'est pas modifié par les règles présentes ici.

## Sources canoniques

1. `regles/REGLES_CANDIDATURES.md`
2. `regles/REGLES_LINKEDIN_INTERNATIONAL.md`
3. `config/linkedin_search_criteria.yaml`
4. `regles/REGLES_CV.md`
5. `regles/REGLES_LETTRES_MOTIVATION.md`
6. `regles/REGLES_MESSAGES_MOTIVATION_OFFRE.md`
7. `regles/METHODE_FRANCE_TRAVAIL.md`

En cas de contradiction, l'instruction explicite la plus récente de Yann-Emmanuel BROU prime, puis la règle propre au canal concerné. Les anciens modèles déplacés dans `modeles/archive/` sont conservés uniquement comme historique et ne doivent pas piloter une nouvelle rédaction.

## Sources et automatisation actuelles

Voir `docs/CANDIDATE_UPDATE_2026-10-09.md`, le profil bilingue, le catalogue par
`evidence_id` et la stratégie de recherche active générée depuis la politique canonique. Les PDF canoniques sont validés par
Yann ; les variantes sont historiques. Toute soumission confirmée exige la
capture CSV et le contrôle du push GitHub. Les CSV de contacts et de recruteurs
restent exclusivement dans `runtime/private/`.
