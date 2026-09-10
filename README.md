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
- Le modèle validé se trouve dans `templates/message_motivation.txt`.
- `scripts/generate_motivation_messages.py` assemble les messages et bloque les lignes sans preuves, avec une confiance faible, un CV absent, plus de 120 mots ou une variable non résolue.
- Les recherches sont menées individuellement, par lots opérationnels de 25 contacts.
- Les preuves de chaque lot sont conservées dans `research/batches/`.
- Le générateur peut aussi produire un manifeste de brouillons. Il ne réalise aucun envoi.

État du pilote au 10 septembre 2026 : 25 profils BNP vérifiés individuellement,
25 messages prêts à relire, 6 emails à confiance forte et 19 emails à confiance
moyenne. Les 25 envois restent bloqués jusqu'à validation humaine ; les 475
autres profils restent à analyser.

Exemple de génération contrôlée :

```bash
python scripts/generate_motivation_messages.py \
  --id 1 --id 2 \
  --output-dir build/drafts
```

Le manifeste contient le texte, le CV à joindre et le statut d'envoi. Il ne crée
pas de message dans une boîte mail et n'envoie rien.

## Préparation aux entretiens

La politique de recherche et la structure des dossiers sont définies dans `docs/INTERVIEW_RESEARCH_POLICY.md`. Les PDF sont rangés dans `interview/` par périmètre bancaire et famille de métier. Le pilote BNP Paribas contient cinq dossiers vérifiés visuellement.
