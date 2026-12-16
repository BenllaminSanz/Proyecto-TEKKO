#!/bin/bash
# Lanzador para EmulationStation: el binario se copia desde FAT32 a /tmp,
# donde sí se puede marcar como ejecutable.
set -u

SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
SOURCE_BIN="$SCRIPT_DIR/hola_mundo_armhf"
RUN_DIR="$(mktemp -d /tmp/hola-mundo.XXXXXX 2>/dev/null)" || {
    echo "Hola Mundo: no se pudo crear un directorio temporal en /tmp" >&2
    exit 1
}
RUN_BIN="$RUN_DIR/hola_mundo_armhf"

cleanup() {
    rm -rf -- "$RUN_DIR"
}
trap cleanup EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

if [ ! -f "$SOURCE_BIN" ]; then
    echo "Hola Mundo: falta el ejecutable junto al lanzador: $SOURCE_BIN" >&2
    exit 2
fi
if ! cp -- "$SOURCE_BIN" "$RUN_BIN"; then
    echo "Hola Mundo: no se pudo copiar el ejecutable a /tmp" >&2
    exit 3
fi
if ! mountpoint -q /tmp 2>/dev/null && grep -q ' /tmp ' /proc/mounts 2>/dev/null; then
    echo "Hola Mundo: /tmp parece estar montado noexec; no se ejecutó" >&2
    exit 4
fi
chmod 700 "$RUN_BIN" || exit 4

"$RUN_BIN"
result=$?
exit "$result"
