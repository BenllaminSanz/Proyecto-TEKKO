#!/bin/bash
# Launcher temporal para la PoC Hola Audio desde EmulationStation/Música.
set -u

APP_DIR=/storage/roms/ports_scripts/hola-audio
APP="$APP_DIR/hola-audio.py"
LOG="$APP_DIR/hola-audio.log"
TTY=/dev/tty1
SELECTED=${1:-}

umask 022
mkdir -p "$APP_DIR" 2>/dev/null || true
if ! : >>"$LOG" 2>/dev/null; then
  printf 'ERROR: no se puede escribir %s\n' "$LOG" >&2
  exit 1
fi
exec >>"$LOG" 2>&1

log() { printf '[launcher %s] %s\n' "$(date '+%Y-%m-%d %H:%M:%S' 2>/dev/null || date)" "$*"; }
show() { printf '\033c%s\n' "$1" >"$TTY" 2>/dev/null || true; }

log '===== Hola Audio start ====='
log "selected_path=[$SELECTED]"
log "python=$(command -v python3 2>/dev/null || true)"
python3 --version 2>&1 || true
log "env SDL_AUDIODRIVER=[${SDL_AUDIODRIVER-}]"
log "env SDL_AUDIO_DEVICE_NAME=[${SDL_AUDIO_DEVICE_NAME-}]"
log "env ALSA_CARD=[${ALSA_CARD-}]"
log "env PULSE_SERVER=[${PULSE_SERVER-}]"
log "env SDL_GAMECONTROLLERCONFIG_FILE=[${SDL_GAMECONTROLLERCONFIG_FILE-}]"
log "env LD_LIBRARY_PATH=[${LD_LIBRARY_PATH-}]"
log '--- ALSA cards/PCM names (read-only) ---'
cat /proc/asound/cards /proc/asound/pcm 2>&1 || true
if command -v aplay >/dev/null 2>&1; then
  aplay -L 2>&1 || true
fi
log '--- ALSA mixer controls (read-only; no levels changed) ---'
if command -v amixer >/dev/null 2>&1; then
  log 'amixer scontrols'
  amixer scontrols 2>&1 || true
  log 'amixer contents'
  amixer contents 2>&1 || true
  log 'amixer (human-readable controls and current levels)'
  amixer 2>&1 || true
else
  log 'WARN amixer not installed'
fi
log '--- sound device nodes ---'
ls -l /dev/snd 2>&1 || true
log '--- PulseAudio process snapshot ---'
ps 2>&1 | grep -i '[p]ulseaudio' || true

if [[ ! -f "$APP" ]]; then
  log "ERROR: missing $APP"
  show "Falta hola-audio.py"
  sleep 3
  exit 1
fi

# Always prefer the named test track. If absent, choose the first MP3 in the
# music folder (the selected Ports path itself is not a music track).
MUSIC_DIR=/storage/roms/music
TRACK="$MUSIC_DIR/test.mp3"
if [[ ! -f "$TRACK" ]]; then
  FALLBACK=$(find "$MUSIC_DIR" -maxdepth 1 -type f -iname '*.mp3' -print 2>>"$LOG" | LC_ALL=C sort | head -n 1)
  if [[ -n "$FALLBACK" ]]; then
    TRACK="$FALLBACK"
    log "WARN test.mp3 absent; fallback to first MP3 in music folder"
  else
    log "ERROR: add test.mp3 or another MP3 to $MUSIC_DIR"
    show "Pon test.mp3 en la carpeta Música"
    sleep 3
    exit 2
  fi
fi
log "track=[$TRACK]"

# Optional backend override for later controlled comparisons. Leave unset for
# the first run to see which driver SDL2 selects naturally.
if [[ -n "${TEKKO_SDL_AUDIO_DRIVER:-}" ]]; then
  export SDL_AUDIODRIVER="$TEKKO_SDL_AUDIO_DRIVER"
  log "explicit SDL_AUDIODRIVER=$SDL_AUDIODRIVER"
fi

python3 "$APP" "$TRACK"
rc=$?
show ''
log "app_exit_code=$rc"
log '===== Hola Audio end ====='
exit "$rc"
