#!/bin/sh
# Switch Home: optional, reversible menu override. Firmware image is untouched.
if [ "${1:-}" = start ] && [ -f /boot/switch-home/ENABLED ] &&
   [ ! -f /boot/switch-home/DISABLED ] &&
   [ -f /boot/switch-home/current/emulationstation ] &&
   [ -f /boot/switch-home/original/emulationstation ]; then
    # Run from executable RAM storage, independently of FAT mount permission flags.
    runtime=/run/switch-home
    if mkdir -p "$runtime/current" "$runtime/original" &&
       cp /boot/switch-home/current/emulationstation "$runtime/current/emulationstation" &&
       cp /boot/switch-home/original/emulationstation "$runtime/original/emulationstation" &&
       cp /boot/switch-home/launcher.sh "$runtime/launcher.sh" &&
       chmod 755 "$runtime/current/emulationstation" "$runtime/original/emulationstation" "$runtime/launcher.sh" &&
       mount --bind "$runtime/launcher.sh" /usr/bin/emulationstation; then
        logger -t switch-home 'Optional menu override mounted' 2>/dev/null || :
    else
        logger -t switch-home 'Override unavailable; original menu retained' 2>/dev/null || :
    fi
fi
exit 0
