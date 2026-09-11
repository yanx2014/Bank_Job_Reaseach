# Registre des automatisations de campagne

Mise à jour : 11 septembre 2026 — Europe/Paris.

| Routine | Déclenchement | État | Rôle |
|---|---|---|---|
| Classifier retours Gmail | Événement nouvel email Gmail | Active | Classer, arrêter/suspendre les relances, basculer les rebonds définitifs vers LinkedIn et tracer |
| Classifier retours Outlook | Toutes les heures | Active | Même traitement pour Outlook, avec curseur anti-doublon |
| Suivi prioritaire LinkedIn | Toutes les heures | Active | Acceptations, messages initiaux, réponses et relances ; aucun quota d’invitations |
| Invitations LinkedIn midi | 12 h 15 du 12 au 17 septembre | Active | Messages échus d’abord, puis invitations éligibles |
| Reliquat LinkedIn 14 h | 14 h du 11 au 17 septembre | Active | Compléter avant 15 h sans dépasser 50/24 h |
| Lots email sécurisés | Créneaux approuvés du 12 au 16 septembre | Active mais verrouillée | Envoyer les lots initiaux seulement si `email_send_gate=OPEN` |
| Relances email dues | Toutes les heures à partir du 14 septembre | Active | Relancer dans le fil, avec arrêt sur réponse/rebond/absence |
| Bilan campagne quotidien | 21 h 15 jusqu’au 30 septembre | Active | Réconcilier les canaux et mettre à jour les métriques |

## Priorités

1. Réponse humaine ou entretien.
2. Message LinkedIn dû après acceptation.
3. Relance due sans réponse.
4. Nouvelle invitation LinkedIn avant 15 h.
5. Nouvel email initial si et seulement si le verrou email est ouvert.

## Verrous

- Clé d’idempotence : `contact_id + channel + sequence_step + thread_id`.
- Réservation atomique avant action, confirmation après preuve dans Envoyés ou dans le fil LinkedIn.
- Arrêt immédiat si GitHub ne peut pas enregistrer l’action.
- Arrêt LinkedIn sur CAPTCHA, avertissement, limite ou perte de session.
- Arrêt email sur limite fournisseur, pièce jointe non confirmée ou seuil de rebond.
- Aucun premier contact après le 17 septembre 2026 à 16 h Europe/Paris.

## Dépendance externe restante

Une intégration de données de prospection a été proposée pour enrichir et contrôler les adresses restantes. Sa capacité exacte de vérification d’existence devra être confirmée après connexion. Tant qu’aucune source équivalente n’est connectée, le verrou des nouveaux emails reste fermé ; cela n’empêche pas Gmail/Outlook de classer les retours ni LinkedIn de poursuivre ses actions.
