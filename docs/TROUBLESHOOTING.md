# Dépannage

**Aucune carte détectée.** Éjecter puis rebrancher le lecteur et cliquer sur Actualiser. Sélectionner une partition montée de la carte, pas un dossier copié sur le disque interne. Les volumes internes sont refusés. La carte JEUX doit avoir été initialisée par KNULLI et contenir `roms` et `system`.

**Version non compatible.** La première version accepte uniquement l’image exacte indiquée dans COMPATIBILITY.md. Le firmware n’est pas téléchargé ou remplacé automatiquement. Ne pas modifier l’empreinte attendue pour contourner le contrôle.

**Contrôle du système de fichiers en erreur.** La copie s’arrête. Éjecter la carte et contrôler son état avec l’utilitaire disque du système après sauvegarde des fichiers importants. L’assistant ne lance jamais une réparation ou un formatage automatique.

**Hook de démarrage déjà présent.** Conserver cette personnalisation et sa procédure de restauration. L’assistant ne sait pas combiner deux hooks arbitraires. Une copie propre du système peut être nécessaire, mais le projet ne la flashe pas.

**Le nouveau menu ne démarre pas.** Le lanceur tente le programme original en cas d’échec ou de démarrage trop long. Pour le désactiver manuellement, créer un fichier vide `switch-home/DISABLED` sur la partition OS, console éteinte. Une restauration depuis l’assistant reste possible si la sauvegarde de cet ordinateur est présente.

**Jaquette refusée.** Vérifier qu’elle est réellement carrée, qu’elle fait moins de 20 Mo et qu’il s’agit d’un PNG/JPEG/WebP. Les rectangles ne sont pas recadrés. Si la source distante est inaccessible ou a changé, importer une image manuellement.

**Restauration refusée.** La sauvegarde doit correspondre à cette carte. Une modification ultérieure de ses réglages ou de ses fichiers peut empêcher une restauration automatique. Annuler les opérations les plus récentes d’abord et conserver le dossier Backups ; ne pas éditer son journal pour forcer l’opération.

**Application Mac bloquée à l’ouverture.** Utiliser la procédure d’ouverture normale d’une application de développeur non identifié, après avoir vérifié l’archive et son origine. La version de revue est signée localement sans notarisation Apple ; elle n’installe aucune extension système. Aucune désactivation globale de Gatekeeper n’est demandée.
