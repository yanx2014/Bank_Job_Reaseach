# Réponse unique après un retour humain défavorable

Modèle et périmètre autorisés par Yann-Emmanuel BROU le 16 septembre 2026.
Amendement : `UNFAVORABLE_REPLY_2026_09_16`.

## Texte exact : email et LinkedIn

Bonjour [Prénom],

Merci pour votre retour et pour le temps accordé à ma démarche.

Les offres publiées correspondant à ma recherche étant peu nombreuses, je souhaite également faire connaître ma candidature auprès des équipes susceptibles d’avoir des besoins actuels ou à venir.

Si vous connaissez, dans votre groupe ou votre réseau, une équipe recherchant un Data Analyst, notamment sur des sujets liés aux risques mais aussi sur d’autres fonctions, je vous serais reconnaissant de transmettre ma candidature à la personne concernée, si vous la jugez pertinente.

Bien cordialement,

Yann-Emmanuel BROU

## Déclencheurs

- Réponse humaine indiquant clairement qu’aucun poste ou recrutement correspondant n’est disponible.
- Refus humain explicite de la candidature ou de poursuivre l’échange.
- Autre retour humain clairement défavorable à une suite, sans proposition concrète en cours.
- Une absence de réponse, un simple remerciement, une formule neutre ou l’indisponibilité pour un seul créneau de rendez-vous ne constituent pas un retour défavorable.

## Règles d’utilisation

- Il s’agit d’une réponse de courtoisie unique, pas d’une nouvelle séquence de relances.
- Les redirections vers une personne, un service, une équipe, une adresse ou un portail restent `REDIRECTION_MANUAL_REQUIRED`. Même mêlée à une absence de poste ou à un refus, une redirection prévaut : aucune réponse automatique et aucun contact automatique de la cible recommandée.
- Une candidature transmise à un responsable, une demande d’information ou une proposition d’échange n’est pas un refus. Un cas ambigu reste `REVIEW_REQUIRED`, sans envoi.
- Email : répondre une seule fois depuis la même boîte et dans le même fil, sans modifier l’objet, sans pièce jointe, CC ni CCI.
- LinkedIn : répondre une seule fois dans le même fil, sans objet et sans pièce jointe, en respectant les confirmations imposées par l’environnement.
- Remplacer seulement `[Prénom]` par le prénom vérifié du destinataire.
- Fermer définitivement toutes les relances de candidature du contact sur tous les canaux avant l’envoi.
- Ne pas envoyer en cas de demande explicite de ne plus être contacté, d’opposition ferme à toute nouvelle sollicitation, de réponse automatique, de boîte `no-reply`, d’absence automatique, de rebond, d’identité ou de fil ambigu, d’état d’envoi incertain ou de persistance GitHub indisponible.
- Vérifier les deux boîtes et le fil LinkedIn : une réponse de courtoisie ou une demande de transmission déjà envoyée après ce retour, manuellement ou automatiquement, empêche un second envoi, même si le texte est différent.
- Une modification du modèle ne réinitialise aucune clé, aucun statut terminal et aucune preuve d’envoi. Aucun rattrapage rétroactif de fils déjà traités.
- Une réponse de courtoisie ne rouvre jamais la séquence et ne déclenche jamais une relance de demande manuelle, même si elle contient une demande de transmission.
- Clé d’idempotence conservée : `contact_id + channel + refusal_thanks + thread_id`. Une seule réponse après ce retour pour le contact, tous canaux confondus.
- Le statut `SENT_CONFIRMED` exige une preuve dans Envoyés/Éléments envoyés ou dans le fil LinkedIn.
- Respecter les créneaux d’action et les autres protections de la politique canonique. Hors créneau, conserver une action éligible non envoyée pour le prochain contrôle autorisé, sans envoi immédiat.

## Périmètre de cette modification

Le premier message d’approche email et LinkedIn et les modèles FU1/FU2 restent inchangés. Le nouveau premier message complet doit encore être présenté à Yann pour validation avant intégration.
