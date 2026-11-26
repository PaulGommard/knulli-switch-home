#!/bin/sh
cd -- "$(dirname "$0")" || exit 1
if [ -x .venv/bin/python ]; then
    exec .venv/bin/python launch.py
fi
printf '%s\n' 'Mode sources : préparer un environnement Python selon README.md.' 'Pour une installation sans Python, utiliser l’application des Releases.'
read -r answer
