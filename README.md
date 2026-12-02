# KNULLI Switch Home

Français · [English](README.en.md)

Un accueil inspiré de la Switch pour la **RG40XX H** : tes jeux réunis dans un carrousel, une bibliothèque complète et des paramètres visuellement cohérents.

<p align="center">
  <img src="docs/screenshots/rg40xx-h.jpg" alt="KNULLI Switch Home sur une RG40XX H, avec le carrousel de jeux et les boutons Paramètres et Arrêt" width="640">
</p>

*Photo de la configuration personnelle à l’origine du projet.*

**Première version : `0.1.0-rc1`, candidate à tester.** Le menu natif provient de la version v7 utilisée sur une console personnelle. Le paquet public utilise une autre police, un avatar neutre et des sons originaux ; son installation complète sur une nouvelle console reste à valider. Aucun jeu, BIOS, jaquette, son ou logo Nintendo n’est fourni.

## Installer

L’assistant fonctionne sur ton ordinateur et s’ouvre dans ton navigateur. Il ne nécessite ni compte ni service en ligne pour installer le menu et le thème. [Voir l’assistant d’installation](docs/screenshots/assistant.png).

1. Sur **Mac Apple Silicon**, télécharge le paquet de la [version `0.1.0-rc1`](https://github.com/PaulGommard/knulli-switch-home/releases/tag/v0.1.0-rc1), décompresse-le et ouvre **KNULLI Switch Home.app**. Pour les autres ordinateurs, utilise le [mode sources](#lancer-depuis-les-sources) ci-dessous.
2. Éteins complètement la console. Branche la **carte OS dans l’ordinateur**, puis choisis **Le menu → Installer le menu**.
3. Après le message de réussite, éjecte la carte OS. Branche la **carte JEUX**, puis choisis **Le thème → Installer le thème**.
4. Dans **Les jaquettes**, lance l’analyse. Le bouton **Préparer les jaquettes reconnues** réutilise les images carrées existantes et récupère celles disponibles dans le catalogue. Les autres jeux peuvent recevoir une image par glisser-déposer.
5. Éjecte la carte JEUX. Console éteinte, remets **OS dans TF1** et **JEUX dans TF2**, puis démarre.

Le menu et le thème sont sauvegardés avant remplacement. L’image KNULLI n’est pas réécrite ; le menu original est extrait de ta propre carte et conservé pour le secours. Les fichiers ROM et les sauvegardes de partie ne sont ni renommés ni déplacés. **Restaurer** permet de revenir aux réglages précédents depuis les sauvegardes gardées sur ton ordinateur.

Les paquets autonomes embarquent Python : aucune installation de Python n’est nécessaire pour les utiliser. Leur construction doit être effectuée sur chaque système. Voir [l’installation détaillée](docs/INSTALLATION.md) et [l’état de validation](docs/VALIDATION.md).

## Compatibilité de cette première version

| Élément | Cible |
| --- | --- |
| Console | Anbernic RG40XX H, écran 640 × 480 |
| Système | KNULLI Scarab `2026/05/11 00:09`, image exacte contrôlée avant installation |
| Stockage | Deux cartes déjà initialisées par KNULLI ; OS avec partition FAT32, JEUX avec partition exFAT montée sur l’ordinateur |
| Menu | Programme ARM64 personnalisé ; un thème seul ne suffit pas pour le carrousel et la barre fonctionnelle |
| Ordinateur | Paquet autonome disponible pour Mac Apple Silicon ; mode sources pour les autres ordinateurs, validation réelle à compléter |

Une autre version de KNULLI ou une personnalisation de démarrage déjà présente est refusée sans écrasement. L’assistant ne formate pas et ne répare pas automatiquement une carte signalée comme défectueuse. [Détails de compatibilité](docs/COMPATIBILITY.md).

## Des jaquettes carrées sans tout refaire

- **Image déjà carrée :** l’assistant peut la réutiliser, même si elle était enregistrée comme image et non comme jaquette.
- **Jeu reconnu :** un catalogue initial de **31 jeux** fournit une référence de jaquette carrée et un titre proposé. Le téléchargement est explicite, sans clé API.
- **Autre jeu :** ouvre la recherche d’images ou dépose un PNG, JPEG ou WebP carré sur sa ligne. Une image rectangulaire est refusée, sans recadrage forcé.
- **Pas d’image disponible :** le jeu reste utilisable avec une tuile provisoire. Tu peux terminer l’installation et compléter plus tard.

Les jaquettes sont téléchargées directement depuis leur source au moment où tu le demandes. Leur provenance est conservée sur la carte. Elles ne sont pas redistribuées dans ce dépôt. La recherche automatique n’identifie pas toutes les ROMs existantes : les correspondances incertaines restent manuelles. [Guide des jaquettes](docs/ARTWORK.md).

## Lancer depuis les sources

Python **3.9 ou plus récent** est requis. Depuis le dossier du projet :

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python launch.py
```

Sous Windows, utilise `py -m venv .venv`, puis `.venv\Scripts\python.exe` à la place de `.venv/bin/python`. L’assistant écoute seulement sur `127.0.0.1` ; ses accès aux cartes sont déclenchés par les boutons d’installation. Les tests utilisent des cartes fictives.

```sh
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python scripts/check_public.py
```

Pour construire les paquets autonomes ou recompiler le menu : [développement](docs/DEVELOPMENT.md).

## Crédits

Projet personnel indépendant de Nintendo, KNULLI et Anbernic. Structure du thème adaptée du travail de **Fercho**, avec les crédits **Lilbud, Jetup13 et Grila** conservés. Menu basé sur **EmulationStation / KNULLI**. Police **Jost** sous OFL ; icône d’engrenage **Lucide** sous ISC/MIT. Les fonds, l’avatar neutre et les courts sons publics sont créés pour ce projet.

Les outils sont sous [MIT](LICENSE). Le thème adapté conserve les crédits et le périmètre **CC-BY-NC-SA** annoncé par sa source ; les licences tierces restent séparées. Voir [THIRD_PARTY.md](THIRD_PARTY.md).
