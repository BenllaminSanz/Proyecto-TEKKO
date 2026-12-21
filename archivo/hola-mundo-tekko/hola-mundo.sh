#!/bin/sh
# Lanzador para EmulationStation. Rutas de destino en la partición de ROMs.
set -u

APP_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
BIN_SOURCE="$APP_DIR/hola_mundo_armhf"
RUN_DIR=$(mktemp -d /tmp/hola-mundo.XXXXXX 2>/dev/null) || {
    printf 'ERROR: no se pudo crear un directorio temporal en /tmp\n' >&2
    exit 1
}
BIN="$RUN_DIR/hola_mundo_armhf"
LOG="$APP_DIR/hola-mundo.log"

umask 022
if ! : >>"$LOG" 2>/dev/null; then
    printf 'ERROR: no se puede escribir el log: %s\n' "$LOG" >&2
    rm -rf -- "$RUN_DIR"
    exit 1
fi
exec >>"$LOG" 2>&1
cleanup() {
    rm -rf -- "$RUN_DIR"
}
trap cleanup EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

printf '\n===== Hola Mundo start: %s =====\n' "$(date '+%Y-%m-%d %H:%M:%S' 2>/dev/null || date)"
printf 'launcher_pid=%s\n' "$$"
printf 'app_dir=%s\nbinary_source=%s\nbinary_runtime=%s\n' "$APP_DIR" "$BIN_SOURCE" "$BIN"
printf '\n--- environment ---\n'
env | sort | awk '
    {
        eq = index($0, "=")
        if (!eq) { print; next }
        key = substr($0, 1, eq - 1)
        upper = toupper(key)
        if (upper ~ /(TOKEN|PASS|SECRET|AUTH|CREDENTIAL|PRIVATE.?KEY)/)
            print key "=[REDACTED]"
        else
            print
    }
'

printf '\n--- system / ABI ---\n'
uname -a 2>&1 || true
getconf LONG_BIT 2>&1 || true
printf 'LD_LIBRARY_PATH=%s\n' "${LD_LIBRARY_PATH-}"

printf '\n--- SDL and graphics shared-library files ---\n'
for lib in /usr/lib/libSDL2*.so* /usr/lib/*/libSDL2*.so* /lib/libSDL2*.so* \
           /usr/lib/libEGL*.so* /usr/lib/libGLES*.so* /usr/lib/libgbm*.so* \
           /usr/lib/libdrm*.so* /lib/libEGL*.so* /lib/libGLES*.so*; do
    [ -e "$lib" ] && ls -l "$lib" 2>&1
done
printf '\n--- framebuffer / DRM nodes ---\n'
ls -l /dev/fb* /dev/dri/* 2>&1 || true

if [ ! -f "$BIN_SOURCE" ]; then
    printf 'ERROR: falta el binario ARMHF: %s\n' "$BIN_SOURCE"
    printf '===== Hola Mundo exit: 127 =====\n'
    exit 127
fi
if ! cp -- "$BIN_SOURCE" "$BIN"; then
    printf 'ERROR: no se pudo copiar el binario a /tmp\n'
    printf '===== Hola Mundo exit: 126 =====\n'
    exit 126
fi
if ! mountpoint -q /tmp 2>/dev/null && grep -q ' /tmp ' /proc/mounts 2>/dev/null; then
    printf 'ERROR: /tmp parece estar montado noexec; no se ejecuta\n'
    printf '===== Hola Mundo exit: 126 =====\n'
    exit 126
fi
chmod 700 "$BIN" || exit 126

printf '\n--- binary details ---\n'
file "$BIN" 2>&1 || true
if command -v ldd >/dev/null 2>&1; then
    ldd "$BIN" 2>&1 || true
else
    printf 'ldd no disponible\n'
fi

printf '\n--- input devices ---\n'
cat /proc/bus/input/devices 2>&1 || true

printf '\n--- launch with SDL loader diagnostics ---\n'
set +e
LD_DEBUG=libs "$BIN"
rc=$?
set -e
printf '\napp_exit_code=%s\n' "$rc"
printf '===== Hola Mundo end: %s rc=%s =====\n' "$(date '+%Y-%m-%d %H:%M:%S' 2>/dev/null || date)" "$rc"
exit "$rc"
