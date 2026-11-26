# Travail dans ce dépôt

- Dépôt public autonome. Ne pas copier les sauvegardes, journaux, images de jeux, ressources Nintendo, ROMs, BIOS, UUID réels de cartes ni chemins personnels d’un projet privé.
- Ne jamais formater, flasher une image ou changer une carte réelle depuis les tests. Les tests utilisent exclusivement des dossiers temporaires et un adaptateur de volumes fictifs.
- Le menu ARM64 livré vise RG40XX H / Scarab 2026-05-11 et l’image exacte de frontend/compatibility.json. Ne pas élargir la compatibilité sans essai et preuve.
- Conserver les crédits et licences des composants tiers. Le thème et les outils n’ont pas le même périmètre de licence.
- L’installation réelle est une action explicite depuis l’assistant. Vérifier support externe, identité de volume, image KNULLI, sauvegarde et relecture. Toute erreur de contrôle système arrête sans réparation automatique.
- Préserver les chemins ROMs, saves et statistiques ; restauration XML par champs, pas remplacement aveugle d’une ancienne liste.
- Après modification : python -m unittest discover -s tests -v ; python scripts/check_public.py. Construire le paquet sur chaque OS avec PyInstaller avant d’annoncer sa disponibilité.
- Le travail de publication en cours n’autorise pas de push tant que le propriétaire n’a pas revu le contenu préparé.
