#!/bin/bash
# Lanzador directo para la carpeta ports_scripts, ya presente en la ROMS.
set -u

SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
SOURCE_BIN="$SCRIPT_DIR/hola_mundo_armhf"
RUN_DIR="$(mktemp -d /tmp/hola-mundo.XXXXXX 2>/dev/null)" || exit 1
RUN_BIN="$RUN_DIR/hola_mundo_armhf"
trap 'rm -rf -- "$RUN_DIR"' EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

if [ ! -f "$SOURCE_BIN" ]; then
    echo "Hola Mundo: falta $SOURCE_BIN" >&2
    exit 2
fi
cp -- "$SOURCE_BIN" "$RUN_BIN" || exit 3
if ! mountpoint -q /tmp 2>/dev/null && grep -q ' /tmp ' /proc/mounts 2>/dev/null; then
    echo "Hola Mundo: /tmp parece estar montado noexec" >&2
    exit 4
fi
chmod 700 "$RUN_BIN" || exit 5
"$RUN_BIN"
exit "$?"
