# Compatibilité et limites

## Console

Cible initiale : **Anbernic RG40XX H / Allwinner H700 / ARM64 / 640 × 480**. Firmware validé dans la préparation d’origine : **KNULLI Scarab 2026/05/11 00:09**. Le MD5 complet de l’image et l’empreinte du menu original sont contrôlés avant installation. Ces empreintes identifient une version de logiciel, pas une carte personnelle.

Le menu livré est le correctif natif v7. Son activation passe par `boot-custom.sh`, une copie des exécutables vers `/run` puis un bind-mount du lanceur à la place du programme lancé normalement. L’image SquashFS KNULLI n’est jamais modifiée. L’original est extrait du firmware de l’utilisateur, pas redistribué dans le paquet.

Cette version ne prend pas en charge une autre console, une autre version de firmware, une carte contenant déjà un hook inconnu ou une migration automatique depuis une installation personnelle antérieure. La limite protège la première version tant que d’autres combinaisons ne sont pas testées.

## Ordinateurs

| Système | Détection | Contrôle | Éjection |
| --- | --- | --- | --- |
| macOS | `diskutil`, support externe, UUID et point de montage | `diskutil verifyVolume` avant/après, copie relue | `diskutil eject` sur le disque entier |
| Windows | PowerShell Storage, bus USB/SD/MMC | `chkdsk` en lecture seule, copie relue | Éjection normale depuis l’Explorateur |
| Linux | `lsblk`, support USB/amovible, UUID | Identité et fichiers relus ; pas de `fsck` sur un volume monté | `udisksctl unmount`, sinon éjection du bureau |

Windows et Linux possèdent du code et une construction CI, mais l’assistant n’a pas encore été essayé sur leurs vrais lecteurs de cartes. Sur Linux, l’indicateur « propre » du système de fichiers n’est pas contrôlé au même niveau que sur macOS/Windows. Ces limites restent explicites dans cette release candidate.

## Ressources publiques

L’avatar Mario, la police Acre issue de l’archive personnelle, les sons Nintendo et le logo Nintendo Switch utilisés sur la console du créateur sont remplacés dans ce paquet par des ressources publiques distinctes. Le carrousel, les comportements et les fonctions restent issus du menu natif testé. Les dimensions de la nouvelle police doivent encore être vérifiées sur le matériel avant une release stable.
