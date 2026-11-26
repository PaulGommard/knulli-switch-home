#!/bin/sh
# Both ELF files retain the basename emulationstation for KNULLI's normal pidof/killall.
base=/run/switch-home
control=/boot/switch-home
state=/run/switch-home/state
mkdir -p "$state" 2>/dev/null || exec "$base/original/emulationstation" "$@"
if [ -f "$control/DISABLED" ] || [ -f "$state/failed" ]; then
    exec "$base/original/emulationstation" "$@"
fi

stopping=0
child=
forward_term() {
    stopping=1
    [ -z "$child" ] || kill -TERM "$child" 2>/dev/null || :
}
trap forward_term TERM INT HUP
rm -f /tmp/emulationstation.ready
"$base/current/emulationstation" "$@" &
child=$!
(
    sleep 45
    if [ ! -f /tmp/emulationstation.ready ]; then
        touch "$state/failed" 2>/dev/null || :
        kill -TERM "$child" 2>/dev/null || :
    fi
) &
watchdog=$!
wait "$child"
result=$?
kill "$watchdog" 2>/dev/null || :
wait "$watchdog" 2>/dev/null || :
if [ "$stopping" -eq 1 ]; then
    wait "$child" 2>/dev/null || :
    exit 0
fi
if [ "$result" -eq 0 ]; then
    exit 0
fi

# A load/init failure or crash returns to the unchanged original for this boot.
touch "$state/failed" 2>/dev/null || :
logger -t switch-home "New menu failed ($result); falling back to original" 2>/dev/null || :
exec "$base/original/emulationstation" "$@"
