#!/bin/bash
# Launcher aislado de Slacker U para TEKKO ONE (EmuELEC 4.7, ARM 32-bit armhf).
# Sigue las reglas del Parche Audio v3.1 (Allwinner A33): nunca toca los 4 switches ALSA
# y restaura limpiamente la salida de EmulationStation al terminar.
set -u
APP_DIR=/storage/roms/ports_scripts/slacker-u
APP="$APP_DIR/slacker-u.py"
LOG="$APP_DIR/slacker-u.log"
TTY=/dev/tty1
VOL_HELPER=/storage/.config/tekko-audio-vol.sh
H2W_FILE=/sys/class/switch/h2w/state

umask 022
mkdir -p "$APP_DIR/saves" 2>/dev/null || true
if ! : >>"$LOG" 2>/dev/null; then
    printf 'ERROR: no se puede escribir %s\n' "$LOG" >&2
    exit 1
fi
exec >>"$LOG" 2>&1

log() { printf '[slacker-u %s] %s\n' "$(date '+%Y-%m-%d %H:%M:%S' 2>/dev/null || date)" "$*"; }
show() { printf '\033c%s\n' "$1" >"$TTY" 2>/dev/null || true; }

restore_on_exit() {
    # Re-disparar Speaker Function tras devolver foco a EmulationStation
    (
        sleep 0.6
        if [[ -r "$H2W_FILE" ]]; then
            st=$(cat "$H2W_FILE" 2>/dev/null | tr -d '\r\n')
            case "$st" in
                1|2)
                    amixer -c 0 cset name='Speaker Function' headset >/dev/null 2>&1 || true
                    amixer -c 0 cset name='Speaker Function' spk >/dev/null 2>&1 || true
                    ;;
                0)
                    amixer -c 0 cset name='Speaker Function' headset >/dev/null 2>&1 || true
                    ;;
            esac
        fi
        if [[ -x "$VOL_HELPER" ]]; then
            "$VOL_HELPER" restore >/dev/null 2>&1 || true
        fi
    ) </dev/null >/dev/null 2>&1 &
}
trap restore_on_exit EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

log '===== Slacker U start ====='
log "app=$APP python=$(command -v python3 2>/dev/null || true)"
python3 --version 2>&1 || true
if [[ ! -f "$APP" ]]; then
    log "ERROR missing $APP"
    show 'Falta slacker-u.py'
    exit 1
fi

python3 "$APP" --backend tekko --fps 30
rc=$?
show ''
log "app_exit_code=$rc"
log '===== Slacker U end ====='
exit "$rc"
