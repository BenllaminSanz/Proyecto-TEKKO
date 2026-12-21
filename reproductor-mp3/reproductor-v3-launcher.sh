#!/bin/bash
# Launcher aislado de Reproductor MP3 v3: misma ruta ALSA temporal ya probada en v1/v2.
set -u
APP_DIR=/storage/roms/ports_scripts/reproductor-v3
APP="$APP_DIR/reproductor-v3.py"
LOG="$APP_DIR/reproductor-v3.log"
MUSIC_DIR=/storage/roms/music
TTY=/dev/tty1
umask 022
mkdir -p "$APP_DIR" 2>/dev/null || true
if ! : >>"$LOG" 2>/dev/null; then printf 'ERROR: no se puede escribir %s\n' "$LOG" >&2; exit 1; fi
exec >>"$LOG" 2>&1
log() { printf '[launcher %s] %s\n' "$(date '+%Y-%m-%d %H:%M:%S' 2>/dev/null || date)" "$*"; }
show() { printf '\033c%s\n' "$1" >"$TTY" 2>/dev/null || true; }
log '===== Reproductor MP3 v3 start ====='
log "app=$APP music_dir=$MUSIC_DIR"
log "python=$(command -v python3 2>/dev/null || true)"
python3 --version 2>&1 || true
log '--- ALSA mixer state before app ---'
if ! command -v amixer >/dev/null 2>&1; then log 'ERROR amixer unavailable'; show 'Falta amixer'; exit 3; fi
amixer -c 0 scontrols 2>&1 || true
amixer -c 0 sget Master 2>&1 || true
amixer -c 0 sget 'Speaker Function' 2>&1 || true
amixer -c 0 sget 'Audio speaker out' 2>&1 || true
amixer -c 0 sget 'Audio speaker out left' 2>&1 || true
amixer -c 0 sget 'Audio headphone out' 2>&1 || true
amixer -c 0 sget 'Audio headphone out left' 2>&1 || true
master=$(amixer -c 0 sget Master 2>/dev/null | sed -n 's/.*\[\([0-9][0-9]*%\)\].*/\1/p' | head -n 1)
speaker=$(amixer -c 0 sget 'Audio speaker out' 2>/dev/null | sed -n 's/.*\[\(on\|off\)\].*/\1/p' | head -n 1)
speaker_left=$(amixer -c 0 sget 'Audio speaker out left' 2>/dev/null | sed -n 's/.*\[\(on\|off\)\].*/\1/p' | head -n 1)
function=$(amixer -c 0 sget 'Speaker Function' 2>/dev/null | sed -n "s/.*Item0: '\([^']*\)'.*/\1/p" | head -n 1)
if [[ -z "$function" ]]; then function=$(amixer -c 0 sget 'Speaker Function' 2>/dev/null | sed -n "s/.*\[\([^]]*\)\].*/\1/p" | head -n 1); fi
if [[ -z "$master" || -z "$speaker" || -z "$speaker_left" || -z "$function" ]]; then
    log 'ERROR cannot snapshot ALSA route; refusing changes/playback'
    show 'No se pudo leer ALSA'
    exit 4
fi
restore_mixer() {
    log "Restoring prior ALSA state: Master=$master speaker=$speaker left=$speaker_left function=$function"
    amixer -c 0 sset 'Audio speaker out left' "$speaker_left" >>"$LOG" 2>&1 || log 'ERROR restoring speaker left failed'
    amixer -c 0 sset 'Audio speaker out' "$speaker" >>"$LOG" 2>&1 || log 'ERROR restoring speaker output failed'
    amixer -c 0 sset 'Speaker Function' "$function" >>"$LOG" 2>&1 || log 'ERROR restoring Speaker Function failed'
    amixer -c 0 sset Master "$master" >>"$LOG" 2>&1 || log 'ERROR restoring Master failed'
    restored_master=$(amixer -c 0 sget Master 2>/dev/null | sed -n 's/.*\[\([0-9][0-9]*%\)\].*/\1/p' | head -n 1)
    restored_speaker=$(amixer -c 0 sget 'Audio speaker out' 2>/dev/null | sed -n 's/.*\[\(on\|off\)\].*/\1/p' | head -n 1)
    restored_left=$(amixer -c 0 sget 'Audio speaker out left' 2>/dev/null | sed -n 's/.*\[\(on\|off\)\].*/\1/p' | head -n 1)
    restored_function=$(amixer -c 0 sget 'Speaker Function' 2>/dev/null | sed -n "s/.*Item0: '\([^']*\)'.*/\1/p" | head -n 1)
    if [[ -z "$restored_function" ]]; then restored_function=$(amixer -c 0 sget 'Speaker Function' 2>/dev/null | sed -n "s/.*\[\([^]]*\)\].*/\1/p" | head -n 1); fi
    log "ALSA restore readback Master=$restored_master speaker=$restored_speaker left=$restored_left function=$restored_function"
    if [[ "$restored_master" != "$master" || "$restored_speaker" != "$speaker" || "$restored_left" != "$speaker_left" || "$restored_function" != "$function" ]]; then log 'ERROR ALSA restore readback differs'; fi
}
trap restore_mixer EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
log "Applying known SDL smoke-test route; saved Master=$master speaker=$speaker left=$speaker_left function=$function"
if ! amixer -c 0 sset Master 10% >>"$LOG" 2>&1; then log 'ERROR setting Master 10%'; exit 5; fi
now=$(amixer -c 0 sget Master 2>/dev/null | sed -n 's/.*\[\([0-9][0-9]*%\)\].*/\1/p' | head -n 1)
if [[ "$now" != '10%' ]]; then log "ERROR Master readback=$now, expected 10%"; exit 6; fi
if ! amixer -c 0 sset 'Speaker Function' spk >>"$LOG" 2>&1 || ! amixer -c 0 sset 'Audio speaker out' on >>"$LOG" 2>&1 || ! amixer -c 0 sset 'Audio speaker out left' on >>"$LOG" 2>&1; then log 'ERROR enabling speaker route'; exit 7; fi
speaker_now=$(amixer -c 0 sget 'Audio speaker out' 2>/dev/null | sed -n 's/.*\[\(on\|off\)\].*/\1/p' | head -n 1)
left_now=$(amixer -c 0 sget 'Audio speaker out left' 2>/dev/null | sed -n 's/.*\[\(on\|off\)\].*/\1/p' | head -n 1)
function_now=$(amixer -c 0 sget 'Speaker Function' 2>/dev/null | sed -n "s/.*Item0: '\([^']*\)'.*/\1/p" | head -n 1)
if [[ -z "$function_now" ]]; then function_now=$(amixer -c 0 sget 'Speaker Function' 2>/dev/null | sed -n "s/.*\[\([^]]*\)\].*/\1/p" | head -n 1); fi
if [[ "$speaker_now" != on || "$left_now" != on || "$function_now" != spk ]]; then log "ERROR route readback function=$function_now speaker=$speaker_now left=$left_now"; exit 8; fi
log "ALSA route enabled and read back: Master=$now function=$function_now speaker=$speaker_now left=$left_now"
if [[ ! -f "$APP" ]]; then log "ERROR missing $APP"; show 'Falta reproductor-v3.py'; exit 1; fi
if [[ ! -d "$MUSIC_DIR" ]]; then log "ERROR missing music directory $MUSIC_DIR"; show 'No existe carpeta Musica'; exit 2; fi
log 'Starting player v3; library opens first. ALSA speaker route and prior master are restored on exit.'
python3 "$APP" "$MUSIC_DIR"
rc=$?
show ''
log "app_exit_code=$rc"
log '===== Reproductor MP3 v3 end ====='
exit "$rc"
