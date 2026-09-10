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
| Pont parcours | Expérience Safran ou Technfirms réellement pertinente pour ce contact. |
| Pourquoi cette équipe | Phrase qui relie le poste ciblé, l’équipe et l’enjeu concret. |
| Angle message | Angle rédactionnel choisi : enjeu métier, transfert de compétences ou compréhension du périmètre. |
| Preuve LinkedIn brute | Extrait factuel conservé depuis la page Expérience publique. |
| Statut vérification profil | Résultat du contrôle de la page source. |
| Identifiant brouillon | Identifiant stable `BANK-001` à `BANK-500`. |
| Sources | URL du groupe et URL du profil ou d’une publication professionnelle. |
| Confiance | `Fort`, `Moyen` ou `Faible`. Une confiance faible bloque la génération. |
| Statut email | `À vérifier`, `Vérifié`, `Catch-all`, `Invalide` ou `Absent`. |
| Confiance email | `Fort`, `Moyen`, `Faible` ou vide. Seul `Fort` avec le statut `Vérifié` autorise la préparation à l’envoi. |

## Règles du message

- Candidature spontanée : objet `Candidature spontanée – [fonction ciblée] – Yann-Emmanuel BROU`.
- 120 mots maximum dans le corps.
- Deux ou trois paragraphes courts.
- Ligne vide après la salutation, entre les paragraphes et avant la signature.
- Première phrase centrée sur l’activité réelle de l’équipe ou du contact.
- Aucun compliment générique, aucune expérience inventée et aucune variable non résolue.
- Le CTA demande un échange de quinze minutes, sans exiger une réponse ni présumer un recrutement.
- Le CV choisi doit correspondre aux missions recherchées dans l’équipe.
- La génération d’un brouillon et l’autorisation d’envoi sont deux contrôles distincts.
- Une ligne de contact ne prouve pas l'existence d'une offre active ; le champ `Motif fallback` le rappelle explicitement.

## États

- `À analyser` : recherche non commencée.
- `En cours` : sources en cours de vérification.
- `BLOQUÉ` : preuve insuffisante, email absent ou variable manquante.
- `Prêt à relire` : message généré et contrôles automatiques réussis.
- `Validé humainement` : texte relu avant préparation de l’envoi.

## Barrières avant envoi

Une ligne peut passer à `Prêt à relire` lorsque son message est complet, sourcé et inférieur à 120 mots. Elle ne peut passer à `Prêt à envoyer` que si le message a été validé humainement, que l’email est marqué `Vérifié` et que sa confiance est `Fort`. Aucun script du dépôt n’envoie d’email automatiquement.
