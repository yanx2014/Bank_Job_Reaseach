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

Pour les choix binaires non factuels, une question facultative de consentement,
de préférence ou de communication promotionnelle reçoit `Non` par défaut,
sauf réponse explicite validée pour cette question. Toute offre, newsletter ou
sollicitation promotionnelle est refusée. Une condition obligatoire ou une case
d'acquittement indispensable à la candidature reçoit `Oui` après lecture de son
libellé. Cette règle ne s'applique jamais aux faits candidats, à l'éligibilité,
aux déclarations légales, au droit au travail, au parrainage, à la diversité ou
au handicap : ces réponses doivent rester vérifiées et ne sont pas déduites du
caractère obligatoire du champ.

Après chaque candidature, les réponses non secrètes réellement utilisées sont
promues dans `reusable_form_answers.csv` si elles sont réutilisables. Les réponses
sensibles, temporelles ou propres à l'offre restent dans le catalogue privé
ignoré ; aucun secret ni matériel de vérification n'est enregistré.

Après une confirmation de soumission, le remplissage n'est terminé qu'après
l'exécution réussie de `scripts/post_application_capture.py`. Cette étape commune
à tous les canaux projette l'offre, la candidature, l'événement et les documents
dans les CSV normalisés. Un échec bloque uniquement la clôture du suivi et se
réconcilie depuis le reçu sûr; il n'autorise jamais un nouveau clic de soumission.

La section Languages est traitée comme obligatoire par politique utilisateur,
même lorsqu'elle est facultative dans l'ATS : ajouter toujours French et
English. Si `Bilingual` est proposé pour les deux langues, le sélectionner pour
les deux. Sinon, choisir `Native language` pour le français lorsqu'il existe,
ou le niveau français reconnu le plus élevé proposé. Pour l'anglais, choisir
`Advanced` lorsqu'il existe ; à défaut, choisir le niveau reconnu situé
immédiatement sous le niveau maximal proposé. Si et seulement si l'ATS exige un
niveau CECRL A1-C2, renseigner English `B2`. Ne pas ajouter le score TOEIC sauf
demande explicite d'un test ou score. Ne pas convertir le niveau français en
CECRL ; si un niveau A1-C2 français est obligatoire, classer la réponse `ASK`.

Après le pilote, l'enregistreur Power Automate Desktop collectera les libellés,
réponses et pièces utilisés par Yann localement. Un filtre exclura d'emblée les
secrets ; les nouvelles réponses seront normalisées, confrontées au profil,
validées une fois et promues uniquement dans leur portée. Les conflits restent
en quarantaine et ne sont jamais écrasés automatiquement.
