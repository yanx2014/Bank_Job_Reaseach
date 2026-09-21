# Incident Outlook — relances adressées au compte de Yann (21 septembre 2026)

Clé : `OUTLOOK_SELF_RECIPIENT_INCIDENT_2026_09_21`.

## Preuve fournisseur

Le 21 septembre 2026, 21 messages de relance ont été envoyés depuis et vers `yann.brou222@outlook.com` entre 10:41:11Z et 10:47:34Z. Ils contenaient des salutations destinées aux prospects suivants : Caroline, Christophe, Hervé, Stephane, Timothée, Abass, Alexandre, Angélique, Celine, Christine (deux messages distincts), Cochet, Dalia, Dekie, Elitza, Emmanuel, Frédéric, Karine, Laurence, Lilia et Marie.

Ces messages n'ont pas été délivrés aux prospects nommés. Ils ne constituent donc jamais une preuve de FU1/FU2 livré au prospect, ne ferment aucune étape et ne doivent pas faire avancer la séquence du prospect.

## Traitement obligatoire

- Classer chaque message `MISROUTED_SELF_RECIPIENT_NOT_PROSPECT_DELIVERY`.
- Conserver les identifiants et preuves Outlook pour audit ; ne pas les supprimer ni les réétiqueter comme livraison prospect.
- Ne pas les compter dans le quota fonctionnel d'outreach confirmé. Ils peuvent toutefois consommer la capacité technique réelle du fournisseur ; la vérifier avant tout nouvel envoi.
- Pour chaque prospect concerné, retrouver l'envoi initial réellement confirmé, le BANK-ID, l'adresse externe vérifiée et le fil source. Réévaluer réponse humaine, refus, opposition, rebond, absence et échéance.
- Absence sans date exploitable : `OOO_NO_RETURN_DATE_STOPPED`, aucune relance.
- Retour explicite R : aucune relance avant R + deux jours ouvrés et le premier lot autorisé.
- Si le prospect reste admissible et que la capacité fournisseur est disponible, la relance correctement adressée reste due au premier lot autorisé. Ne jamais répondre au message auto-adressé pour tenter de corriger.
- Si l'identité, l'adresse, le fil, l'éligibilité ou la capacité ne sont pas vérifiables, `RECIPIENT_SELF_ADDRESS_GUARD` et aucun envoi.
- Avant toute relance corrective, contrôler qu'aucun message correct n'a déjà été envoyé au prospect par Gmail, Outlook ou LinkedIn.

Cette correction prévaut sur toute projection ou journal qui aurait pris ces 21 messages auto-adressés pour des relances prospect confirmées.
