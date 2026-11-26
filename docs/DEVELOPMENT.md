# Développement et construction

Python 3.9+ pour le code source. Les dépendances d’exécution sont Pillow, PySquashfsImage et certifi. Le serveur repose sur la bibliothèque standard, écoute uniquement sur `127.0.0.1`, vérifie Host/Origin et exige un jeton aléatoire pour l’API. Les sauvegardes et les sessions ne sont jamais placées dans le dépôt.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python scripts/check_public.py
.venv/bin/python scripts/build_app.py
```

Construire sur chaque système cible. PyInstaller ne produit pas un exécutable Windows depuis macOS. La construction locale crée une archive dans `dist/`, sans publication et sans accès aux cartes. L’application Mac peut nécessiter une signature/notarisation pour une distribution large ; la version locale n’est pas notarifiée.

## Menu natif

Le commit officiel et les empreintes se trouvent dans `frontend/compatibility.json`. `frontend/patches/switch-home-v7.patch` contient l’intégralité des modifications par rapport au commit officiel KNULLI. `frontend/payload/emulationstation` est le binaire réduit testé du menu personnel v7. Le menu original n’est pas embarqué : il est extrait de la carte de l’utilisateur pour le secours.

Pour reconstruire, utiliser Ubuntu 24.04 ARM64 avec les dépendances de compilation EmulationStation (SDL2/Mixer, FreeImage, Freetype, curl, VLC, udev, ALSA, PulseAudio, espeak, EGL/GLES2, pugixml, gettext, CMake et Ninja). Exécuter `scripts/build_frontend.sh`. Vérifier le chargeur et les symboles requis contre les bibliothèques de la console avant de remplacer le binaire distribué. Une reconstruction peut produire une empreinte différente et ne constitue pas à elle seule une validation matérielle.

## Ressources

`python scripts/generate_assets.py` crée les sources vectorielles et les sons originaux. `scripts/render_assets.mjs` transforme les SVG en PNG avec Playwright/Chromium, dépendance de maintenance facultative. Les PNG sont versionnés pour éviter cette étape aux utilisateurs. Jost conserve son fichier OFL. Les ressources héritées du thème conservent leurs crédits séparés.

Après tout changement du payload ou du thème : `python scripts/package_manifest.py`, tests, puis audit public. Ne jamais inclure de dossiers de sauvegarde, rapports de carte réels, clés, ROMs, jaquettes téléchargées ou ressources Nintendo.

## Publication

Les workflows CI testent le code et peuvent préparer des archives. Le workflow de paquet est déclenché manuellement et téléverse des artefacts de construction ; il ne crée pas une release publique automatiquement. La publication des sources et des fichiers de release est une étape distincte, à effectuer après revue du contenu et validation de la candidate.
