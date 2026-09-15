# Réponse unique après un refus humain

Modèle validé par Yann-Emmanuel BROU le 15 septembre 2026.

## Texte exact — email et LinkedIn

Bonjour [Prénom],

Merci pour votre retour et pour le temps accordé à ma démarche.

Si vous connaissez, dans votre groupe ou votre réseau, une équipe recherchant un Data Analyst, principalement sur des sujets liés aux risques mais également sur d’autres fonctions, je vous serais reconnaissant de lui transmettre mon profil si vous le jugez pertinent.

Bien cordialement,

Yann-Emmanuel BROU

## Règles d’utilisation

- Déclencheur : refus humain explicite, jamais une réponse neutre, automatique, une absence ou un rebond.
- Email : répondre une seule fois depuis la même boîte et dans le même fil, sans modifier l’objet, sans pièce jointe, CC ni CCI.
- LinkedIn : répondre une seule fois dans le même fil, sans objet et sans pièce jointe.
- Remplacer seulement `[Prénom]` par le prénom vérifié du destinataire.
- Fermer définitivement toutes les relances du contact sur tous les canaux avant l’envoi.
- Ne pas envoyer si le destinataire demande explicitement à ne plus être contacté, si le ton constitue une opposition ferme à toute nouvelle sollicitation, si l’identité ou le fil est ambigu, si un message identique existe déjà, si l’état d’envoi est incertain ou si la persistance GitHub n’est pas disponible.
- Une réponse de courtoisie ne rouvre jamais la séquence.
- Clé d’idempotence : `contact_id + channel + refusal_thanks + thread_id`.
- Le statut `SENT_CONFIRMED` exige une preuve dans Envoyés/Éléments envoyés ou dans le fil LinkedIn.
