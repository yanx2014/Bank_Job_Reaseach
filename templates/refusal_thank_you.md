# Réponses personnalisées terminales après retour humain défavorable

Validées explicitement par Yann-Emmanuel BROU le 24 septembre 2026.  
Amendement prioritaire : `FOLLOWUP_TERMINAL_REPLY_VARIANTS_2026_09_24`.

## Variante 1 — `CAREERS_SITE_ADVICE`

Déclencheur : le contact conseille explicitement de consulter le site d’offres ou le site carrières de l’entreprise ou du groupe.

Bonjour [Prénom],

Merci pour votre retour et pour votre conseil.

Je vais consulter les offres actuellement disponibles au sein de [entreprise ou groupe]. Si vous avez connaissance d’une équipe susceptible de recruter un profil de data analyst, ou d’une personne avec laquelle il serait pertinent d’échanger, je vous serais reconnaissant de bien vouloir nous mettre en relation.

Cordialement,  
Yann-Emmanuel BROU

## Variante 2 — `NO_TEAM_VACANCY`

Déclencheur : le contact indique qu’il n’y a pas de place ou de poste disponible dans son équipe, sans conseiller de consulter le site d’offres.

Bonjour [Prénom],

Merci pour votre retour.

Je sais que, dans les grands groupes, la majorité des postes sont d’abord proposés en interne et que le recrutement externe intervient lorsqu’aucun profil interne ne permet de répondre au besoin.

Même si votre équipe ne recrute pas actuellement, connaissez-vous, au sein du groupe ou dans votre réseau, une personne susceptible de recruter un profil de data analyst ?

Si oui, je vous serais reconnaissant de bien vouloir me mettre en relation avec elle ou de lui transmettre ma candidature.

Cordialement,  
Yann

## Sélection et terminalité

- Si le contact mentionne à la fois l’absence de place et le site d’offres, utiliser `CAREERS_SITE_ADVICE`.
- Le conseil générique de consulter le site d’offres ou le site carrières n’est pas une redirection manuelle.
- Une redirection vers une personne, une équipe, un service, une adresse précise ou une démarche spécifique reste `REDIRECTION_MANUAL_REQUIRED` : aucune réponse automatique.
- Avant de préparer l’un de ces messages, fermer toutes les FU1/FU2 de candidature sur email et LinkedIn.
- Au plus un message personnalisé terminal est autorisé pour le même retour, tous canaux et toutes versions de texte confondus.
- Après son envoi confirmé, la situation est terminée : aucune FU1, FU2, relance de demande manuelle, Email 2, invitation ou message LinkedIn supplémentaire.
- Email : même boîte, même fil et même objet, sans pièce jointe, CC ni CCI.
- LinkedIn : même fil, sans pièce jointe.
- Remplacer uniquement les variables vérifiées `[Prénom]` et `[entreprise ou groupe]`. Ne rien inventer.
- Ne pas envoyer après une opposition, une demande de ne plus être contacté, une candidature déjà transmise, une proposition d’échange, une réponse ambiguë, une identité ou un fil incertain, ou si Yann a déjà répondu.
- En cas d’incertitude : `REVIEW_REQUIRED`, aucune action prête.
- Clé d’idempotence : `contact_id + channel + terminal_personalized_reply + thread_id`.
- Statut final après preuve fournisseur : `TERMINAL_PERSONALIZED_REPLY_SENT`.
- Une modification ultérieure du modèle ne réinitialise aucun verrou, aucune preuve ni aucun statut terminal.
