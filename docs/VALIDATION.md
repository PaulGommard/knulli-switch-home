# État de validation — 0.1.0-rc1

| Élément | État |
| --- | --- |
| Binaire natif v7 | Issu d’un programme utilisé sur RG40XX H ; le propriétaire a donné un retour positif avant cette préparation publique |
| Police/visuels/sons du paquet public | Sources contrôlées, fichiers et schéma du thème vérifiés ; essai réel sur console à effectuer |
| Lecture du menu original | Extraction en lecture seule depuis une sauvegarde locale du firmware exact, empreinte vérifiée avec les dépendances du paquet public |
| Installation OS | Tests sur firmware et carte fictifs : compatibilité, original, activation en dernier et retour arrière |
| Installation JEUX | Tests sur dossiers fictifs : réglages, sauvegarde, copie, contrôle et retour arrière |
| Restauration | Fusion des champs XML ; statistiques et réglages non concernés conservés ; arrêt si fichiers modifiés entre-temps |
| Jaquettes | Images carrées, import, conservation des métadonnées, titre seul, réutilisation, refus de sources distantes modifiées |
| Assistant HTTP | Session, origine, hôte, chemins et accès aux cartes fictives testés |
| macOS ARM64 | Paquet autonome construit ; signature ad hoc contrôlée ; démarrage et navigation testés dans Chromium. Application non notarifiée |
| Windows / Linux | Adaptateurs testés avec des métadonnées fictives ; builds et essais sur lecteurs réels à compléter |
| Installation complète sur carte réelle vierge | Non effectuée avec le paquet public ; aucune carte physique modifiée pendant sa préparation |

Le banc Linux ARM64 destiné à une nouvelle capture native n’a pas pu être terminé faute d’espace temporaire sur la machine de préparation. La VM et son cache ont été supprimés. Ce point ne constitue pas une validation native des nouvelles ressources publiques ; les captures d’assistant et les illustrations sont étiquetées comme telles.

Vérifications locales : **33 tests unitaires réussis**. Le parcours de navigateur sur carte fictive couvre installation, import de jaquette, modification de titre et restauration. La navigation sans carte, les boutons d’installation désactivés et la largeur mobile ont également été contrôlés.

Ne pas annoncer une compatibilité universelle ou une release stable à partir de ces seuls tests. L’objectif de cette candidate est une revue puis un essai ciblé sur la combinaison documentée.
