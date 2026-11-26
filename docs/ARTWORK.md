# Jaquettes carrées et noms affichés

L’installation de l’interface est indépendante des images. Une jaquette manquante n’empêche ni l’installation ni le lancement du jeu.

## Préparation groupée

Après l’analyse, **Préparer les jaquettes reconnues** traite la liste : réutilisation d’une image carrée locale, puis récupération d’une jaquette carrée quand le catalogue connaît le jeu. Ce catalogue initial contient 31 références issues de la bibliothèque de test ; il ne prétend pas reconnaître tous les jeux de chaque système. Une source en panne ou dont l’empreinte a changé est signalée, sans bloquer les autres jeux.

Le catalogue contient des URLs, dimensions et empreintes, pas les images elles-mêmes. Les requêtes sont envoyées aux sources choisies uniquement après un clic explicite. Aucune ROM, sauvegarde ou liste complète de fichiers n’est téléversée. Chaque téléchargement réussi enregistre sa source dans `system/switch-home/artwork-credits/` sur la carte.

## Importer une image

Dépose un **PNG, JPEG ou WebP carré** sur la ligne du jeu, ou utilise **Importer une image**. Maximum : 20 Mo et 25 millions de pixels. L’image est orientée selon ses métadonnées, vérifiée carrée, puis réduite si nécessaire à 512 × 512 et enregistrée en PNG. Elle n’est pas rognée pour fabriquer artificiellement un format carré.

Le champ `boxart` est mis à jour dans la liste KNULLI. L’image originale, les noms de fichiers ROM, les chemins et les sauvegardes restent inchangés. Le nom du nouveau fichier image est dérivé de son contenu, pas d’un titre susceptible de changer.

Le lien **Rechercher des images** ouvre une recherche SteamGridDB dans ton navigateur ; le titre recherché est transmis à ce site lorsque tu ouvres le lien. Télécharge l’image de ton choix puis importe-la. Cette recherche manuelle ne demande pas de stocker une clé API dans l’assistant.

## Titres

Le champ de titre propose le nom reconnu dans le catalogue ou le nom actuel. **Enregistrer le titre** change seulement le nom affiché. Les ajouts de langue tels que `(FR)` peuvent être retirés sans renommer le fichier ni toucher à sa traduction. L’assistant ne réécrit pas automatiquement des noms inconnus.

## Ajouter une référence au catalogue

Une entrée comprend le système, des alias de nom, le titre souhaité et une source d’image avec SHA-256 et dimensions identiques. Utiliser une URL HTTPS d’un fournisseur autorisé par le code, conserver le crédit de l’auteur et vérifier la vraie image. Ne pas soumettre de ROM, copie de jeu ou dossier personnel. Les images restent la propriété de leurs auteurs/éditeurs et ne sont pas ajoutées au dépôt.
