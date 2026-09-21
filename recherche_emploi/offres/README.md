# Registres de veille et file de candidatures

## Fichiers

- `offres_analysees.csv` : journal chronologique des offres détectées et de leur verdict selon les cinq portes de qualification.
- `offres_a_postuler.csv` : file d’exécution explicite des candidatures à préparer ou à soumettre après validation.

## Clés de déduplication

1. référence officielle de l’offre ;
2. à défaut, identifiant stable de la plateforme ;
3. à défaut, URL canonique.

Une offre ne doit apparaître qu’une fois dans `offres_a_postuler.csv`. Une nouvelle analyse de la même offre peut rester dans `offres_analysees.csv` lorsqu’une republication ou une modification réelle justifie un nouveau verdict.

## Statuts de la file

- `A_PREPARER` : CV et lettre à produire ;
- `DOCUMENTS_PRETS` : documents générés et vérifiés ;
- `VALIDATION_REQUISE` : dossier prêt, validation de Yann requise ;
- `SOUMISE` : candidature envoyée et confirmation enregistrée ;
- `ABANDONNEE` : candidature retirée avec motif.

## Dérogations

Une instruction explicite de Yann peut placer une offre rejetée par les portes de qualification dans la file. L’historique d’analyse ne doit pas être réécrit. La colonne `qualification_status` utilise alors `USER_OVERRIDE_AFTER_G5_REJECTION`, et les écarts obligatoires restent visibles dans `qualification_context`.

Aucune présence dans cette file n’autorise une soumission automatique. Le CV et la lettre doivent suivre les règles de `docs/candidature_workflow/`, puis la candidature doit être validée avant envoi.
