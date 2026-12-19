# Recherche d'emploi — candidature aux offres

Ce dossier est la source de vérité pour toute la recherche d'emploi **hors prospection directe par email ou LinkedIn**.

## CV canoniques par langue

Les deux seuls CV à utiliser pour postuler sont :

- français : `cv/pdf/CV_Yann-Emmanuel_BROU.pdf` ;
- anglais : `cv/pdf/CV_Yann-Emmanuel_BROU_EN.pdf`.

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

Ces règles spécifiques priment sur les anciennes contraintes France/Île-de-France/CDI/cinq banques uniquement pour la recherche LinkedIn internationale.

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

## Construction des CV canoniques

Les sources LaTeX se trouvent dans `cv/source/`. Exécuter `python cv/source/build_canonical_cvs.py` pour reconstruire les deux PDF. L'ancien script `generate_cv_variants.py` reste uniquement comme point d'entrée compatible et appelle ce générateur canonique.
