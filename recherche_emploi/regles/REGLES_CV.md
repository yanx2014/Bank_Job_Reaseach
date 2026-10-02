# Règles canoniques — CV français et Resume anglais

Validation : 2 octobre 2026  
Propriétaire : Yann-Emmanuel BROU

## Références actives

Les deux seuls documents de candidature autorisés sont :

- offre en français : CV `cv/pdf/CV_Yann-Emmanuel_BROU.pdf` ;
- offre en anglais : Resume `cv/pdf/Resume_Yann-Emmanuel_BROU.pdf`.

La langue originale de l'offre contrôle la sélection du CV et de tous les autres éléments de candidature.

## Source de vérité LinkedIn

La dernière version mise à jour sur LinkedIn, dans la langue de l'offre, est la source de vérité du document à envoyer.

Cette règle s'applique avant chaque candidature, sans exception :

- candidature simplifiée LinkedIn ;
- candidature effectuée sur un ATS ou le site carrière de l'employeur.

Le contrôle doit être effectué juste avant la préparation de la pièce jointe :

1. déterminer et verrouiller la langue originale de l'offre ;
2. identifier sur LinkedIn le document le plus récemment mis à jour dans cette langue ;
3. comparer son empreinte SHA-256 avec celle du fichier canonique local correspondant ;
4. si les empreintes correspondent, utiliser le fichier canonique ;
5. si elles diffèrent, récupérer la dernière version LinkedIn sans modifier son contenu, remplacer la référence canonique de la langue concernée, recalculer son empreinte, puis utiliser cette version ;
6. enregistrer uniquement les métadonnées non secrètes de traçabilité : langue, nom canonique, empreinte SHA-256, date du contrôle, source `linkedin_latest` et canal de candidature.

Le français et l'anglais restent deux références distinctes. Une version française ne remplace jamais le Resume anglais, et inversement.

Si la dernière version LinkedIn ne peut pas être identifiée, récupérée ou vérifiée de façon certaine, la candidature automatique doit s'arrêter avant l'envoi. Elle passe en revue manuelle ; aucun ancien fichier ne doit être utilisé par défaut.

## Utilisation

- Livrable : PDF uniquement.
- Toujours joindre le CV français ou le Resume anglais correspondant à la langue de l'offre.
- Ne pas créer, sélectionner, fusionner ou adapter une variante selon l'offre.
- Ne modifier ni le titre, ni l'introduction, ni les compétences, ni les expériences pour une offre particulière.
- Toute évolution du CV ou du Resume exige une demande explicite de Yann-Emmanuel BROU ou provient de la dernière version validée sur LinkedIn ; elle remplace ensuite la référence active dans la langue concernée.
- Les anciens documents conservés dans `cv/pdf/archive/` sont des archives et ne doivent jamais être utilisés pour postuler.

## Contrôle avant envoi

- détecter et verrouiller la langue de l'offre ;
- prouver la synchronisation avec la dernière version LinkedIn de cette langue ;
- vérifier que le nom du fichier est exactement `CV_Yann-Emmanuel_BROU.pdf` pour le CV français ou `Resume_Yann-Emmanuel_BROU.pdf` pour le Resume anglais ;
- vérifier qu'il s'agit d'une page et que le texte reste sélectionnable ;
- vérifier que le lien LinkedIn est exact, bleu, souligné et cliquable ;
- vérifier que le fichier joint provient du chemin canonique correspondant ;
- recalculer l'empreinte du fichier effectivement joint et vérifier qu'elle correspond à l'empreinte validée.

L'adaptation à une offre porte uniquement sur le message ou la lettre de motivation, jamais sur le CV français ni sur le Resume anglais.
