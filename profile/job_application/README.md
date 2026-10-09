# Profil de candidature

Ce dossier est la source structurée des réponses réutilisables. Les faits
proviennent de `profile/APPLICATION_KNOWLEDGE_BASE.md` et des décisions
explicites de Yann. Les valeurs du profil ne sont utilisables que dans la portée
indiquée ; elles ne remplacent jamais la vérification du formulaire affiché.

- `candidate_profile.json` : faits candidats et réponses de formulaire vérifiés.
- `reusable_form_answers.csv` : règles de réponse non secrètes dont Yann a
  explicitement demandé la conservation sur GitHub le 8 octobre 2026. Le type
  de téléphone, la règle d'historique professionnel exhaustif, les refus des
  choix facultatifs non factuels et promotionnels, et les acquittements
  obligatoires y sont réutilisables dans leur portée exacte. Les langues à
  toujours ajouter et la règle d'affichage conditionnel du niveau y figurent aussi.
- `FORM_FILLING_LOGIC.md` : décisions AUTO, OMIT, ASK et BLOCK.
- `COVER_LETTER_PIPELINE.md` : analyse de l'offre et génération de la lettre.

Ne jamais placer ici de mots de passe, codes, liens de vérification, jetons,
cookies ou sessions. Les réponses volontaires sensibles et les données propres
à un ATS sont conservées dans le catalogue privé local, jamais dans ce dossier.
Après chaque candidature, promouvoir dans le CSV chaque réponse non secrète et
réutilisable. Conserver les réponses sensibles, temporelles ou propres à une
candidature dans le catalogue privé ignoré. Les questions factuelles,
d'éligibilité, les déclarations légales et la diversité ne reçoivent jamais un
`Oui` ou `Non` par défaut : elles exigent une réponse vérifiée.

Une adresse de rue n'est **pas** connue. `Nanterre, France` est une localisation,
pas une rue ; un champ de rue facultatif est laissé vide.

## Mise à jour validée le 9 octobre 2026

`candidate_profile.json` distingue faits canoniques, historique et présentations
FR/EN. `canonical_experience_records.csv` projette les deux expériences dans les
deux langues avec des paragraphes extensibles et les hashes des PDF validés.
`validated_documents.json` fige leurs empreintes. `project_story_catalog.json`
contient tous les arguments classés par `evidence_id` et une matrice de sources.
Contrôles : `python scripts/candidate_sources.py` puis
`python scripts/select_cover_letter_evidence.py coverage`.
Voir `docs/CANDIDATE_UPDATE_2026-10-09.md` pour les décisions réconciliées.
