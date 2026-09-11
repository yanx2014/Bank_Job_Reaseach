# Bank Job Research

Dépôt de travail pour la recherche d’un poste junior dans les opérations bancaires, les risques, la data et la transformation.

## Données

- `data/contacts_bancaires.csv` est la source canonique des 500 contacts.
- `data/Contacts_bancaires_consolides_2026-09-07.xlsx` conserve le classeur complet et ses feuilles d’analyse.
- Toute modification poussée sur le CSV déclenche le workflow GitHub qui remplace les données de la feuille `Tous les contacts` dans le classeur Excel.
- Pour synchroniser localement : `python scripts/sync_contacts_csv_to_xlsx.py`.

Ne pas modifier directement la feuille `Tous les contacts` dans Excel : ses changements seraient écrasés lors de la prochaine synchronisation. Les autres feuilles du classeur sont préservées.

## Variantes de CV

| Clé | Cible | PDF |
|---|---|---|
| `paiements` | Opérations bancaires et paiements | `CV_Yann_Emmanuel_Brou_Business_Analyst_Paiements.pdf` |
| `risques_operationnels` | Risques opérationnels et contrôle permanent | `CV_Yann_Emmanuel_Brou_Risques_Operationnels.pdf` |
| `finance_risques` | Finance et gestion des risques | `CV_Yann_Emmanuel_Brou_Business_Analyst_Finance_Risques.pdf` |
| `risk_data` | Données et reporting risques | `CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf` |
| `transformation` | Transformation des opérations bancaires | `CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf` |

La sélection dépend des missions de l’offre, et non du seul intitulé LinkedIn du contact. Les règles sont dans `config/cv_variants.json`.

Exemple :

```bash
python scripts/select_cv_variant.py \
  --title "Business Analyst Moyens de paiement" \
  --description "Transformation des flux SEPA et paiements instantanés"
```

Le script renvoie le fichier PDF recommandé. La décision finale doit être vérifiée avec l’intitulé, les missions obligatoires et la verticale de l’équipe.

La source éditable des cinq variantes se trouve dans `cv/source/generate_cv_variants.py`. Définir `CV_VARIANT` avec l’une des cinq clés pour générer le DOCX correspondant ; les PDF validés restent dans `cv/pdf/`.

## Personnalisation des messages

- Le schéma des colonnes est documenté dans `docs/PERSONNALISATION_SCHEMA.md`.
- Le modèle unique est `templates/message_motivation.md`.
- Les deux relances et leur cadence en jours ouvrés sont définies dans
  `templates/follow_up_messages.md`.
- `scripts/calculate_follow_up_schedule.py` calcule leurs échéances en sautant
  le week-end, sans envoyer d'email.
- Le CSV ne contient aucun message assemblé. Chaque ligne fournit uniquement
  `variable1` à `variable6`, reliées aux placeholders correspondants.
- `scripts/generate_motivation_messages.py` assemble un message uniquement à
  la demande et impose trois paragraphes comprenant entre 90 et 120 mots. Le
  comptage exclut l'objet, la salutation et la signature.
- Les 500 profils ont été vérifiés individuellement ; les captures factuelles
  sont conservées dans `research/linkedin_facts/`.

`variable3` désigne le domaine réel du contact et `variable6` explique son
importance pour le groupe, sans reprendre l'intitulé exact du poste du
destinataire.

État : 500 jeux de variables, 87 emails à confiance forte, 311 à confiance
moyenne et 102 à confiance faible ou absents. Aucun message n'est stocké dans
le CSV et aucun envoi n'est autorisé sans génération, relecture et validation
humaine.

Exemple de génération contrôlée :

```bash
python scripts/generate_motivation_messages.py \
  --id 1 --id 2 \
  --output-dir build/drafts
```

Pour générer des fichiers Markdown séparés hors messagerie :

```bash
python scripts/generate_motivation_messages.py --output-dir build/drafts
```

Le manifeste JSON ne contient pas le texte des messages : il référence les
fichiers Markdown, le CV à joindre et le nombre de mots du corps. Le générateur ne
modifie jamais le CSV, ne crée rien dans une boîte mail et n'envoie rien. Un
contrôle global est disponible avec `python scripts/validate_campaign.py`.

## Lettres de motivation

- Le framework Business Analyst Finance & Risques est `templates/lettre_motivation_business_analyst.md`.
- Il suit la structure France Travail « Vous – Moi – Nous » et utilise les placeholders `[variable1]` à `[variable12]`.
- La partie consacrée au parcours reste stable à 75–85 %, tandis que l’entreprise, les besoins de l’offre, la preuve pertinente et la contribution sont personnalisés.
- Chaque offre doit être lue intégralement avant génération ; aucune lettre finale n’est stockée dans le CSV des contacts.

## Règles du workflow de candidature

La procédure canonique est documentée dans `docs/candidature_workflow/REGLES_CANDIDATURES_PERSONNALISEES.md`. Elle couvre la qualification des offres, l’adaptation du CV et de la lettre, la sécurité des connexions, les alertes et les validations obligatoires avant transmission et envoi.

## Préparation aux entretiens

La politique de recherche et la structure des dossiers sont définies dans `docs/INTERVIEW_RESEARCH_POLICY.md`. Les 25 PDF sont rangés dans `interview/` par périmètre bancaire et famille de métier.
