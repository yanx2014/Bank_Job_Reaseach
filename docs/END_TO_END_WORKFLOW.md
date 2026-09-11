# Workflow de candidature — de la donnée au brouillon

## 1. Source canonique

`data/contacts_bancaires.csv` contient 500 lignes. Toute
correction doit d'abord être faite dans ce CSV, puis synchronisée vers la feuille
`Tous les contacts` du classeur Excel. Les autres feuilles restent des sources
d'enrichissement et d'audit.

## 2. Preuves et personnalisation

Chaque contact possède une URL LinkedIn, un rôle observé, une preuve brute, une
verticale, un enjeu, deux sources datées et un niveau de confiance. Six
colonnes, `variable1` à `variable6`, portent les seuls éléments destinés au
template. Aucun message complet n'est conservé dans le CSV.

## 3. Choix du CV

Une des cinq variantes est sélectionnée selon les mots-clés du rôle et du
périmètre : Finance & Risques, Paiements, Risk Data, Risques opérationnels ou
Transformation des opérations. Le nom du PDF est inscrit dans chaque ligne.

## 4. Message

`templates/message_motivation.md` contient les placeholders `[variable1]` à
`[variable6]`. Le générateur remplace les placeholders à la demande et impose
entre 90 et 120 mots dans les trois paragraphes du corps. L'objet, la salutation
et la signature ne sont pas comptés. Il contrôle le CV et interdit toute variable
non résolue. Le premier paragraphe associe le domaine réel du contact à son
importance pour le groupe sans citer son poste exact. La commande suivante crée
des fichiers Markdown séparés, sans
interaction avec une messagerie :

```bash
python scripts/generate_motivation_messages.py --output-dir build/drafts
```

## 5. Barrière d'envoi

`Variables prêtes` ne signifie pas `Prêt à envoyer`. L'envoi demeure bloqué
tant que le message n'a pas été généré et validé humainement et que l'adresse
n'est pas à la fois `Vérifié` et `Fort`. Le dépôt ne contient aucun code
d'envoi automatique.

## 6. Entretien

Le champ `Dossier entretien` désigne un des 25 PDF de `interview/`. Une question
n'est marquée « rapportée » que si une source publique l'associe suffisamment à
la banque et au métier ; sinon elle reste explicitement un secours général.

## 7. Contrôle

```bash
python scripts/validate_campaign.py
```

Le contrôle vérifie les 500 ID, les champs obligatoires, le nombre de mots, les
CV, les dossiers d'entretien, les variables non résolues, l'absence du poste
exact dans l'introduction et la barrière d'envoi.
