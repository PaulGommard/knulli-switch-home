#!/bin/sh
# Reconstruct the optional native menu from the pinned public upstream and patch.
# Run inside an ARM64 Ubuntu 24.04 build environment; output is never written to a card.
set -eu
root=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
work="$root/build/native"
if [ -e "$work" ]; then
    echo 'build/native already exists. Move it aside before a fresh build.' >&2
    exit 1
fi
mkdir -p "$work"
git clone --no-checkout https://github.com/knulli-cfw/batocera-emulationstation.git "$work/source"
git -C "$work/source" checkout --detach f7c5ae103815761ccd34bc55b021c6e150442c96
git -C "$work/source" apply "$root/frontend/patches/switch-home-v7.patch"
cmake -S "$work/source" -B "$work/objects" -G Ninja \
 -DCMAKE_BUILD_TYPE=Release -DBATOCERA=ON -DKNULLI=ON \
 -DGL=OFF -DGLES2=ON -DCEC=OFF -DDISABLE_KODI=ON \
 -DENABLE_PULSE=ON -DENABLE_TTS=ON -DUSE_SYSTEM_PUGIXML=ON \
 -DCMAKE_CXX_FLAGS=-DH700
ninja -C "$work/objects" -j2 emulationstation
strip "$work/source/emulationstation"
cp "$work/source/emulationstation" "$root/frontend/payload/emulationstation"
python3 "$root/scripts/package_manifest.py"
printf '%s\n' 'Native menu rebuilt. Validate against target console libraries before distributing.'
