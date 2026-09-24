# Relances de campagne — modèles autorisés

## Barrières prioritaires avant toute FU1/FU2

Amendement : `FOLLOWUP_TERMINAL_REPLY_VARIANTS_2026_09_24`.

1. Absence sans date exploitable : `OOO_NO_RETURN_DATE_STOPPED`, aucune FU1/FU2, aucune réactivation automatique.
2. Absence avec retour explicite R : prochaine étape encore due à R + deux jours ouvrés ; aucun envoi pendant l’absence ni le jour du retour.
3. Sans réponse humaine : FU1 puis FU2 selon la cadence normale.
4. Après FU2 confirmée : fermeture définitive, aucune troisième relance.
5. Si Yann a répondu après le retour du contact : fermeture définitive des suivis automatiques.
6. Une réponse « aucune place dans l’équipe » ou « consultez le site carrières » ferme les FU1/FU2 et peut déclencher une seule réponse personnalisée terminale selon `templates/refusal_thank_you.md`.
7. Après cette réponse personnalisée confirmée : aucune action ultérieure.
8. Toute identité, intention, adresse, fil ou preuve incertaine bloque l’action : `REVIEW_REQUIRED` ou `RECIPIENT_SELF_ADDRESS_GUARD`, sans envoi.

Source de règles : `docs/AUTOMATION_POLICY_FINAL.md` version 2.0.

## Cadence commune

- Relance 1 : deux jours ouvrés après l’envoi initial confirmé.
- Relance 2 : deux jours ouvrés après la relance 1 confirmée.
- Lundi à vendredi ; samedi et dimanche exclus.
- Même boîte et même fil pour les emails.
- Première vérification du fil et des réponses sur tous les canaux.
- Toute réponse humaine arrête les FU1/FU2 de candidature.
- Une demande explicite envoyée manuellement après une réponse humaine peut ouvrir une séquence distincte : une seule relance après deux jours ouvrés sans réponse.
- Une redirection est traitée manuellement par Yann et ne déclenche jamais le remerciement de refus.
- Aucune troisième relance.

| Envoi précédent | Prochaine relance |
|---|---|
| Lundi | Mercredi, même heure |
| Mardi | Jeudi, même heure |
| Mercredi | Vendredi, même heure |
| Jeudi | Lundi suivant, même heure |
| Vendredi | Mardi suivant, même heure |

## Email — relance 1

Répondre dans le fil existant ; ne pas créer un nouvel objet.

Bonjour [variable2],

Je me permets de revenir vers vous concernant mon précédent message. Votre activité autour de [variable3] m’intéresse toujours et je serais ravi d’échanger brièvement avec vous si vous avez un créneau.

Bien cordialement,

Yann-Emmanuel BROU  
07 63 74 88 36

## Email — relance 2

Répondre dans le fil existant ; ne pas créer un nouvel objet.

Bonjour [variable2],

Je me permets une dernière relance au sujet de ma candidature spontanée. Si mon profil peut être utile à votre équipe, je serais ravi d’échanger quelques minutes avec vous. Dans le cas contraire, merci d’avoir pris le temps de me lire.

Bien cordialement,

Yann-Emmanuel BROU  
07 63 74 88 36

## Email — relance d’une demande manuelle restée sans réponse

Répondre dans le fil existant ; ne pas créer un nouvel objet. Une seule relance est autorisée pour cette séquence distincte. Ne joindre aucun fichier et ne mettre aucun destinataire en CC ou CCI.

Bonjour [variable2],

Je me permets de revenir vers vous au sujet de la demande formulée dans mon précédent message. Auriez-vous eu l’occasion d’en prendre connaissance ?

Merci par avance pour votre retour lorsque vous aurez un moment.

Bien cordialement,

Yann-Emmanuel BROU  
07 63 74 88 36

## LinkedIn — relance 1

Bonjour [variable2],

Je me permets de revenir vers vous concernant mon précédent message. Votre activité autour de [variable3] m’intéresse toujours. Si vous avez quinze minutes dans les prochains jours, je serais ravi d’échanger.

Bien cordialement,  
Yann-Emmanuel

## LinkedIn — relance 2

Bonjour [variable2],

Je me permets un dernier message au sujet de ma démarche. Si mon profil peut être utile à votre équipe ou à un collègue, je serais ravi d’échanger quelques minutes. Dans le cas contraire, merci d’avoir pris le temps de me lire.

Bien cordialement,  
Yann-Emmanuel

## Variables

- `[variable2]` : prénom vérifié du destinataire.
- `[variable3]` : domaine réel du destinataire, sans inventer son poste.

Les relances sont assemblées au moment de l’action. Elles ne sont pas ajoutées au CSV. Le script `scripts/calculate_follow_up_schedule.py` calcule les échéances mais n’envoie rien.
