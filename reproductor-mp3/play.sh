#!/bin/bash
# Lanzador de prueba para el prototipo propio basado en SDL2_mixer.
# No cambia el volumen, las rutas ALSA ni controles del mezclador.

MUSIC_DIR=/storage/roms/music
LOG="$MUSIC_DIR/play.log"
TTY=/dev/tty1
PROBE="$MUSIC_DIR/probar-audio-sdl.sh"
KEY_CONFIG="$MUSIC_DIR/mpg123.gptk"
exec 9>>"$LOG" || exit 1
log() { printf '%s %s\n' "$(date '+%F %T' 2>/dev/null || date)" "$*" >&9; }

SONG=${1:-}
if [[ ${#SONG} -ge 2 && ${SONG:0:1} == '"' && ${SONG: -1} == '"' ]]; then
  SONG=${SONG:1:${#SONG}-2}
fi
log "SDL launcher song=[$SONG] argc=$#"

if [[ -z "$SONG" || ! -f "$SONG" ]]; then
  log "ERROR: selected path missing"
  printf '\033cNo encuentro la canción.\n' >"$TTY" 2>/dev/null || true
  sleep 2
  exit 1
fi
if [[ "$(basename "$SONG")" == "00_DIAGNOSTICO_AUDIO.mp3" ]]; then
  log "ignored diagnostic marker"
  printf '\033cArchivo marcador; no se reproduce.\n' >"$TTY" 2>/dev/null || true
  sleep 2
  exit 0
fi
if [[ ! -f "$PROBE" ]]; then
  log "ERROR: SDL probe script missing"
  printf '\033cFalta la prueba SDL.\nNo se inició el audio.\n' >"$TTY" 2>/dev/null || true
  sleep 2
  exit 1
fi

# The probe owns its short five-second audio test; it does not launch mpg123.
cleanup() {
  printf '\033c' >"$TTY" 2>/dev/null || true
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
/bin/sh "$PROBE" "$SONG"
rc=$?
log "sdl_probe_rc=$rc"
exit "$rc"
