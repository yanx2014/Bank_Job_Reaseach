# Relances après une candidature spontanée

## Cadence

- Fuseau horaire : `Europe/Paris`.
- Jours pris en compte : du lundi au vendredi.
- Relance 1 : 48 heures ouvrées après l’envoi initial.
- Relance 2 : 48 heures ouvrées après la relance 1.
- L’heure d’envoi initiale est conservée.
- Les heures du samedi et du dimanche ne sont pas comptabilisées.
- La séquence s’arrête immédiatement si le destinataire répond.

| Envoi initial | Relance 1 | Relance 2 |
|---|---|---|
| Lundi | Mercredi | Vendredi |
| Mardi | Jeudi | Lundi suivant |
| Mercredi | Vendredi | Mardi suivant |
| Jeudi | Lundi suivant | Mercredi suivant |
| Vendredi | Mardi suivant | Jeudi suivant |

## Relance 1

**Objet :** Re: Candidature spontanée – [variable1] – Yann-Emmanuel BROU

Bonjour [variable2],

Je me permets de revenir vers vous concernant mon précédent message. Votre activité autour de [variable3] m’intéresse toujours et je serais ravi d’échanger brièvement avec vous si vous avez un créneau.

Bien cordialement,

Yann-Emmanuel BROU  
07 63 74 88 36

## Relance 2

**Objet :** Re: Candidature spontanée – [variable1] – Yann-Emmanuel BROU

Bonjour [variable2],

Je me permets une dernière relance au sujet de ma candidature spontanée. Si mon profil peut être utile à votre équipe, je serais ravi d’échanger quelques minutes avec vous. Dans le cas contraire, merci d’avoir pris le temps de me lire.

Bien cordialement,

Yann-Emmanuel BROU  
07 63 74 88 36

## Variables utilisées

- `[variable1]` : fonction ciblée par Yann.
- `[variable2]` : prénom du destinataire.
- `[variable3]` : domaine réel du destinataire, sans mention de son poste exact.

Ces relances ne sont jamais ajoutées au CSV. Elles sont assemblées au moment de
préparer la séquence, comme le message initial.

Les échéances peuvent être calculées avec :

```bash
python scripts/calculate_follow_up_schedule.py \
  --sent-at 2026-09-14T09:00:00+02:00
```

Le script calcule uniquement les dates. Il ne crée aucun brouillon et n’envoie
aucun email.
