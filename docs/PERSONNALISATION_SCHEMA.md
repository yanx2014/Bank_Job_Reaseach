# Schéma de personnalisation des candidatures

Chaque ligne représente un contact distinct. L’analyse reste individuelle, même si le traitement opérationnel est organisé par lots de 25 contacts.

## Données à établir avant génération

| Champ | Règle |
|---|---|
| Prénom d’appel | Vérifier le prénom ; ne pas déduire une civilité ou un genre. |
| Verticale ou activité | Activité précise du contact dans son groupe. |
| Équipe ou périmètre | Équipe, direction ou programme vérifié. |
| Fonction ciblée | Poste que Yann recherche dans cette équipe, pas le poste du destinataire. |
| Domaine ciblé | Domaine naturel utilisé dans le deuxième paragraphe. |
| CV canonique | CV français ou anglais déterminé uniquement par la langue. Pour cette campagne en français : `CV_Yann-Emmanuel_BROU.pdf`. |
| Fait groupe vérifié | Information utile sur le groupe ou l’entité. |
| Fait profil vérifié | Élément public et factuel sur l’activité du contact. |
| Enjeu concret vérifié | Problème ou responsabilité lié à l’activité, sans supposition présentée comme un fait. |
| Angle message | Angle rédactionnel choisi : intérêt, compétences transférables et invitation. |
| Preuve LinkedIn brute | Extrait factuel conservé depuis la page Expérience publique. |
| Statut vérification profil | Résultat du contrôle de la page source. |
| Identifiant brouillon | Identifiant stable `BANK-001` à `BANK-500`. |
| Sources | URL du groupe et URL du profil ou d’une publication professionnelle. |
| Confiance | `Fort`, `Moyen` ou `Faible`. Une confiance faible bloque la génération. |
| Statut email | `À vérifier`, `Vérifié`, `Catch-all`, `Invalide` ou `Absent`. |
| Confiance email | `Fort`, `Moyen`, `Faible` ou vide. Seul `Fort` avec le statut `Vérifié` autorise la préparation à l’envoi. |
| variable1 | Fonction ciblée utilisée dans l’objet. |
| variable2 | Prénom d’appel vérifié. |
| variable3 | Domaine réel sur lequel travaille le contact, sans citer son poste exact. |
| variable4 | Compétences transférables issues de Safran et Technfirms. |
| variable5 | Invitation humaine à un échange de quinze minutes. |
| variable6 | Rôle clé du domaine pour la banque ou le groupe concerné. |

## Règles du message

- Le texte validé de `templates/message_motivation.md` reste inchangé.
- Le template unique est `templates/message_motivation.md` et contient
  exclusivement les placeholders `[variable1]` à `[variable6]`.
- Candidature spontanée : objet `Candidature spontanée – [variable1] – Yann-Emmanuel BROU`.
- Le corps des trois paragraphes doit comprendre entre 90 et 120 mots.
- L'objet, la salutation et la signature sont exclus du comptage.
- Exactement trois paragraphes courts dans le corps.
- Ligne vide après la salutation, entre les paragraphes et avant la signature.
- Premier paragraphe centré sur l’activité réelle du contact, son groupe et
  l’intérêt sincère de Yann pour son travail.
- L'intitulé exact du poste du destinataire n'apparaît jamais dans le premier
  paragraphe.
- Deuxième paragraphe : Safran et Technfirms, uniquement à travers les
  compétences transférables pertinentes.
- Troisième paragraphe : invitation courte à un échange.
- Aucun compliment générique, aucune expérience inventée et aucune variable non résolue.
- Le CTA demande un échange de quinze minutes, sans exiger une réponse ni présumer un recrutement.
- Le CV ne varie pas selon les missions recherchées. Seul le CV canonique correspondant à la langue peut être joint.
- La génération d’un brouillon et l’autorisation d’envoi sont deux contrôles distincts.
- Une ligne de contact ne prouve pas l'existence d'une offre active ; le champ `Motif fallback` le rappelle explicitement.

## États

- `À analyser` : recherche non commencée.
- `En cours` : sources en cours de vérification.
- `BLOQUÉ` : preuve insuffisante, email absent ou variable manquante.
- `Variables prêtes` : les six variables sont renseignées, sans message
  assemblé dans le CSV.
- `Prêt à relire` : message généré hors CSV et contrôles automatiques réussis.
- `Validé humainement` : texte relu avant préparation de l’envoi.

## Barrières avant envoi

Une ligne peut passer à `Variables prêtes` lorsque les six variables sont
complètes et sourcées. Le générateur assemble ensuite le message hors du CSV et
vérifie la plage de 90 à 120 mots dans le corps. Elle ne peut passer à `Prêt à envoyer` que si
le message a été validé humainement, que l’email est marqué `Vérifié` et que
sa confiance est `Fort`. Aucun script du dépôt n’envoie d’email
automatiquement.
