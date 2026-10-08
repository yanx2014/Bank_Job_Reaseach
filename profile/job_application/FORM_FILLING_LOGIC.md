# Résolution intelligente des formulaires

1. Verrouiller la langue originale de l'offre, l'origine HTTPS exacte de l'ATS
   et l'identité de l'offre avant de remplir quoi que ce soit.
2. Extraire uniquement les métadonnées des champs : libellé, type, obligation,
   section, options et attribut `autocomplete` ; ne pas enregistrer les valeurs
   de mot de passe ou de vérification.
3. Faire correspondre le champ à une clé sémantique. Une correspondance ambiguë
   bloque, au lieu de choisir au hasard.
4. Résoudre dans cet ordre : profil vérifié et dans sa portée, réponse privée
   validée pour l'origine, transformation déterministe autorisée, puis inconnu.
5. Appliquer `AUTO` si la valeur exacte est vérifiée ; `OMIT` si le champ est
   facultatif et sans valeur ; `ASK` seulement pour une donnée obligatoire
   manquante ; `BLOCK` en cas de conflit, d'origine erronée ou de lecture de
   contrôle discordante.
6. Remplir puis relire chaque champ. Les checkpoints et rapports ne contiennent
   que clés, statuts, empreintes et dates, jamais les réponses personnelles.

`Nanterre, France` peut remplir un champ de localisation générale. Pour un champ
`Street Name and Type`, la rue actuelle est inconnue : si le champ est
facultatif, `OMIT` ; s'il devient obligatoire, `ASK` via le terminal privé.
La ville et le code postal ont leurs propres champs et valeurs vérifiées.

Les conversions autorisées sont limitées aux formats demandés (date ISO vers
format affiché, téléphone international/national avec indicatif explicite) et
aux règles de droit au travail par pays. Le modèle ne déduit pas salaire,
disponibilité, mobilité, consentement ou réponses de diversité.

Pour les expériences professionnelles, le CV canonique dans la langue retenue
fait foi pour les intitulés, lieux et descriptions, sans enrichissement depuis
LinkedIn ou la base de connaissances. Instruction utilisateur du 8 octobre 2026 :
en français comme en anglais, renseigner comme intitulé uniquement le texte
avant la première virgule, sans traduction ni ajout. Sans virgule, conserver
l'intitulé entier. Ne pas appliquer cette coupure aux lieux ou descriptions.
Cette règle de saisie ne modifie pas les PDF sources.

Après le pilote, l'enregistreur Power Automate Desktop collectera les libellés,
réponses et pièces utilisés par Yann localement. Un filtre exclura d'emblée les
secrets ; les nouvelles réponses seront normalisées, confrontées au profil,
validées une fois et promues uniquement dans leur portée. Les conflits restent
en quarantaine et ne sont jamais écrasés automatiquement.
