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
| Variante CV | Une des cinq clés définies dans `config/cv_variants.json`. |
| Fait groupe vérifié | Information utile sur le groupe ou l’entité. |
| Fait profil vérifié | Élément public et factuel sur l’activité du contact. |
| Enjeu concret vérifié | Problème ou responsabilité lié à l’activité, sans supposition présentée comme un fait. |
| Sources | URL du groupe et URL du profil ou d’une publication professionnelle. |
| Confiance | `Fort`, `Moyen` ou `Faible`. Une confiance faible bloque la génération. |

## Règles du message

- Candidature spontanée : objet `Candidature spontanée – [fonction ciblée] – Yann-Emmanuel BROU`.
- 120 mots maximum dans le corps.
- Deux ou trois paragraphes courts.
- Ligne vide après la salutation, entre les paragraphes et avant la signature.
- Première phrase centrée sur l’activité réelle de l’équipe ou du contact.
- Aucun compliment générique, aucune expérience inventée et aucune variable non résolue.
- Le CTA demande un échange de quinze minutes, sans exiger une réponse ni présumer un recrutement.
- Le CV choisi doit correspondre aux missions recherchées dans l’équipe.

## États

- `À analyser` : recherche non commencée.
- `En cours` : sources en cours de vérification.
- `BLOQUÉ` : preuve insuffisante, email absent ou variable manquante.
- `Prêt à relire` : message généré et contrôles automatiques réussis.
- `Validé humainement` : texte relu avant préparation de l’envoi.
