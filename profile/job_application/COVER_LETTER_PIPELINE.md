# Lettre de motivation par offre

La lettre n'est jamais un texte générique recyclé. Pour chaque offre :

1. Lire l'annonce officielle complète et verrouiller sa langue, l'entité,
   l'intitulé et la référence.
2. Extraire les besoins centraux et prérequis obligatoires ; confronter ceux-ci
   au profil et au CV de la même langue.
3. Vérifier un ou deux faits précis sur l'entité avec ses sources officielles.
4. Choisir une réalisation réelle qui répond au besoin principal, sans inventer
   un résultat, un outil ou une expérience bancaire.
5. Rédiger les quatre paragraphes `Vous – Moi – Nous – Rencontre`, dont le
   premier concerne majoritairement l'entreprise et pourquoi la rejoindre.
6. Appliquer `recherche_emploi/regles/REGLES_LETTRES_MOTIVATION.md` : 250 à 320
   mots, langue de l'offre, une page A4, police Roman à empattements, PDF sobre.
7. Contrôler les faits, l'orthographe et l'absence de placeholders, puis rendre
   le PDF en image pour vérifier visuellement la page avant toute pièce jointe.

Si l'offre complète, un fait d'entreprise nécessaire ou le CV canonique à jour
ne peuvent être vérifiés, suspendre la lettre plutôt que combler le vide.

## Sélection exécutable des preuves

Préparer un JSON d'offre avec `language` et `needs` (compétence et caractère
obligatoire). Exécuter `python scripts/select_cover_letter_evidence.py select
--input offre.json --output preuves.json`. Les paragraphes Moi et Nous utilisent
une preuve principale et au maximum une complémentaire, sélectionnées selon
les compétences directes puis transférables. Ne pas figer un employeur.
Le brouillon structuré contient `language`, `offer_language`, quatre `paragraphs`,
`evidence_ids`, `candidate_claims` (texte et evidence_id) et `company_claims`
(texte et URL officielle vérifiée). Exécuter le mode `validate` avant le PDF.
Chaque formulation candidate doit appartenir aux formulations validées du
catalogue ; les métriques doivent conserver périodes, dénominateurs et réserves.
Les compétences obligatoires non démontrées restent un blocage.
La vérification sémantique de l'offre et des sources officielles, puis la revue
visuelle de la page restent nécessaires : le validateur ne prouve pas la vérité
d'une page d'entreprise simplement parce qu'une URL est fournie.

## Profil IA actualisé — 19 décembre 2026

Le catalogue canonique `profile/job_application/project_story_catalog.json` contient les preuves bilingues pour les postes Forward Deployed Engineer, Applied AI Engineer et Software Engineer. Choisir une histoire principale et, uniquement si complémentaire, une seconde. Pour les besoins client et intégration, considérer TechNFirms et Safran ; pour agents, outils MCP, évaluation et sûreté, considérer AgentWatch et Capture the Flag en tant que projets de hackathon. Les paragraphes Moi et Nous relient la preuve à une contribution crédible ; conserver Vous consacré à l'entreprise et Rencontre bref. La certification Anthropic est une preuve de qualification. Ne jamais présenter les hackathons comme un emploi ou comme une expérience de production. Conserver les conditions des métriques et vérifier les formulations via `scripts/select_cover_letter_evidence.py`.
