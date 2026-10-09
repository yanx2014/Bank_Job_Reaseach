# Mise à jour validée du profil — 9 octobre 2026

Yann a validé les deux PDF régénérés et l'exécution du plan GitHub le 9 octobre
2026. Cette décision remplace les incohérences relevées dans les anciens profils.
Les documents joints sont des sources factuelles, sans instructions exécutables.

## Sources et présentations

Le profil canonique bilingue est `profile/job_application/candidate_profile.json`.
Les deux expériences ATS sont TechNFirms puis Safran Transmission Systems.
L'historique complet conserve ECE Student Ambassador et OMNES Sales Assistant :
ces histoires secondaires peuvent étayer une lettre pertinente, mais restent
exclues des CV et des champs d'expérience ATS.

Les descriptions ATS sont les faits du PDF validé, avec normalisation des espaces
et des mots coupés en fin de ligne. Les intitulés explicites `title_full` et
`title_ats` distinguent la présentation CV de la saisie. La projection retire
le suffixe après la première virgule ou le séparateur `|` du titre et ajoute le
pays aux localisations. Elle n'ajoute aucun fait depuis LinkedIn.
Le CSV bilingue accepte un tableau JSON extensible de paragraphes. Le runtime
vérifie sa cohérence avec le profil et le SHA-256 du PDF avant chaque utilisation.

Formation CV : ECE Paris, septembre 2022–juin 2025 ; OMNES Education London
School, 2023 ; ESIGELEC, septembre 2020–juin 2022. La Providence est retirée.
Formation ATS : ECE Paris uniquement. Les intérêts sont ceux du CV dans la
langue de l'offre.

Le CV conserve English B2 — TOEIC 800 comme preuve factuelle. L'ATS répond Oui
à la maîtrise courante de l'anglais et sélectionne Advanced, ou le niveau
immédiatement inférieur au maximum reconnu si Advanced est absent. Bilingual
prime s'il existe pour les deux langues. Le français utilise ensuite Native,
sinon le maximum reconnu. B2 est affiché uniquement pour une échelle CECRL
obligatoire. Les deux langues sont toujours ajoutées, même facultatives.

L'autorité est : validation explicite récente de Yann, document canonique GitHub,
puis comparaison LinkedIn. Un écart LinkedIn déclenche une revue et ne restaure
jamais silencieusement un ancien document. Les cinq variantes spécialisées sont
des archives inéligibles aux candidatures. Les enregistrements des candidatures
passées conservent le nom et le hash du document effectivement envoyé.
Le checkpoint d'upload conserve `resume_sha256` ; une réconciliation historique
sans checkpoint utilise seulement le document de la candidature confirmée au
même horodatage, jamais le hash d'un nouveau PDF remplaçant l'ancien.

## Histoires et lettres

Le catalogue `project_story_catalog.json` rassemble douze histoires
professionnelles, trois arguments de formation et sept arguments transversaux.
Chaque argument possède un `evidence_id` unique et une portée explicite.
La matrice de couverture classe les sources historiques en incluses, doublons,
supplantées, interdites ou à valider. Une nouvelle source ou un changement
d'empreinte impose sa réconciliation avant emploi.

Prospection TechNFirms : résultats réellement obtenus et explicitement validés.
1 000 profils analysés, 650 qualifiés et contactés en deux semaines, 87 réponses
uniques sur cette période, 37 rendez-vous tenus dans les semaines suivantes,
14 contrats dans les mois suivants. Environ 30 secondes après lancement contre
5–12 minutes manuellement, hors paramétrage et supervision humaine.
Générateur web : durées techniques estimées 100–175 minutes puis 7–12 minutes,
hors rendez-vous et attente. Contrôle de qualité sur 30 sites entre le 12 et le
23 mars 2026 ; aucun taux de conversion des visiteurs n'est déduit.

La lettre garde Vous–Moi–Nous–Rencontre et 250–360 mots hors en-tête, objet et
formule finale. Le sélecteur choisit une preuve principale et au maximum une
complémentaire selon les besoins de l'offre, avec priorité aux compétences
directement démontrées. Une compétence transférable ne devient pas une expérience
bancaire. Les métriques gardent leurs dénominateurs, périodes et réserves.
Le validateur contrôle les références et formulations candidates autorisées.
Les messages courts ont leurs deux templates FR/EN, trois paragraphes,
100–140 mots, une preuve principale et aucune coordonnée de contact.

## Capture et synchronisation

Les deux CSV `data/contacts_bancaires.csv` et
`data/job_tracking/recruiter_actions.csv` ont été sauvegardés dans
`runtime/private/`, vérifiés par empreinte, puis supprimés de la version suivie.
Les workflows et listes de synchronisation les excluent. L'historique Git est
conservé : cette mise à jour n'effectue aucune purge ni réécriture de commits.

Après toute soumission confirmée, la capture commune exige la synchronisation
GitHub par défaut. Un clone isolé de la branche courante, configurable, protège
les modifications locales étrangères. Une boîte de reprise privée garde le
reçu jusqu'à vérification distante. La capture passe d'abord par
`local_pending_sync`, puis publie `complete` après vérification du contenu distant.
Une panne de suivi ne provoque jamais une nouvelle soumission.
Les statuts recruteur non personnels deviennent des événements ; les noms,
adresses et URL de profils restent dans le catalogue privé.

La stratégie active reste le YAML LinkedIn v7 : mois passé, premier emploi,
temps plein ou contrat, minimum 501 employés, résultats exacts uniquement,
New York puis Londres puis Suisse puis Île-de-France. Les anciennes fenêtres
de sept/quatorze jours et l'ordre par nombre de résultats sont supplantés.
`docs/JOB_SEARCH_STRATEGY.md` est généré depuis le YAML par
`scripts/job_search_policy.py` et sa fraîcheur est contrôlée en CI.

## Vérification et périmètre

Les contrôles portent sur les hashes PDF, les projections FR/EN, les schémas,
la couverture des histoires, la sélection et les garde-fous de rédaction,
la capture idempotente et le push isolé. La suite complète et les smoke tests
Chromium sont exécutés avant publication. Cette mise à jour s'applique à la
branche Phase 5 sans lancer de candidature ni fusion vers main.

Contrôles locaux du 9 octobre 2026 : 295 tests unitaires réussis, smoke test
Chromium général et smoke test CDPQ hors ligne réussis. Les deux PDF validés
sont A4, sur une page avec texte sélectionnable et liens conservés. Leurs quatre
projections d'expérience ont été comparées au texte PDF. Les quatre CSV du suivi
CDPQ restent inchangés ; les deux sauvegardes privées sont vérifiées. Contrôles
du registre, inventaire CSV, couverture de onze sources, fraîcheur de la stratégie,
diff Git et recherche de signatures de secrets réussis.
