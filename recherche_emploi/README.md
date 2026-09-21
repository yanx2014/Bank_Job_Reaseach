# Recherche d'emploi — candidature aux offres

Ce dossier est la source de vérité pour toute la recherche d'emploi **hors prospection directe par email ou LinkedIn**.

## Périmètre

- `alertes/` : collecte, filtres, état et liste des offres.
- `offres/` : registre des offres à traiter.
- `candidatures/` : dossiers produits par groupe et référence.
- `cv/` : CV de référence, variantes PDF et générateurs.
- `regles/` : règles canoniques de qualification et de rédaction.
- `modeles/` : trames de travail pour une candidature à une offre.
- `config/` : paramètres de recherche, familles de métiers et sélection des CV.
- `scripts/` : génération et sélection des documents.
- `entretiens/` : préparation aux entretiens.

## Séparation obligatoire

La campagne de prospection conserve séparément ses contacts, messages email/LinkedIn, relances, quotas, journaux et scripts. Le modèle validé `templates/message_motivation.md` n'est pas modifié par les règles présentes ici.

## Sources canoniques

1. `regles/REGLES_CANDIDATURES.md`
2. `regles/REGLES_CV.md`
3. `regles/REGLES_LETTRES_MOTIVATION.md`
4. `regles/REGLES_MESSAGES_MOTIVATION_OFFRE.md`
5. `regles/METHODE_FRANCE_TRAVAIL.md`

En cas de contradiction, l'instruction explicite la plus récente de Yann-Emmanuel BROU prime, puis ces cinq fichiers. Les anciens modèles déplacés dans `modeles/archive/` sont conservés uniquement comme historique et ne doivent pas piloter une nouvelle rédaction.
