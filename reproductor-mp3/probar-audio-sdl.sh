#!/bin/sh
# Prueba SDL2_mixer de una sola pista desde /storage/roms/music.
# Invocación desde play.sh o directamente con una ruta MP3.
set -u
MUSIC_DIR=/storage/roms/music
BIN="$MUSIC_DIR/sdl-audio-probe"
LOG="$MUSIC_DIR/sdl-audio-probe.log"
SONG=${1:-}

say() {
  printf '\033c%s\n' "$1" >/dev/tty1 2>/dev/null || true
}

if [ -z "$SONG" ] || [ ! -f "$SONG" ]; then
  echo "ERROR: no hay pista válida" >>"$LOG"
  say "No encuentro la canción."
  sleep 2
  exit 2
fi
if [ ! -f "$BIN" ]; then
  echo "ERROR: falta $BIN" >>"$LOG"
  say "Falta el prototipo SDL.\nNo se reprodujo audio."
  sleep 2
  exit 3
fi
if [ ! -x "$BIN" ]; then
  chmod +x "$BIN" 2>>"$LOG" || true
fi
if [ ! -x "$BIN" ]; then
  echo "ERROR: el prototipo SDL no es ejecutable" >>"$LOG"
  say "No se puede ejecutar el prototipo.\nNo se inició audio."
  sleep 2
  exit 3
fi

# Snapshot exact mixer state; no route/control is changed until the low volume
# and both output switches can be read back and verified.
master=$(amixer -c 0 sget Master 2>/dev/null | sed -n 's/.*\[\([0-9][0-9]*%\)\].*/\1/p' | head -n 1)
speaker=$(amixer -c 0 sget 'Audio speaker out' 2>/dev/null | sed -n 's/.*\[\(on\|off\)\].*/\1/p' | head -n 1)
speaker_left=$(amixer -c 0 sget 'Audio speaker out left' 2>/dev/null | sed -n 's/.*\[\(on\|off\)\].*/\1/p' | head -n 1)
function=$(amixer -c 0 sget 'Speaker Function' 2>/dev/null | sed -n "s/.*Item0: '\([^']*\)'.*/\1/p" | head -n 1)

if [ -z "$master" ] || [ -z "$speaker" ] || [ -z "$speaker_left" ] || [ -z "$function" ]; then
  echo "ERROR: cannot snapshot mixer safely" >>"$LOG"
  say "No pude leer el mezclador.\nNo se inició el audio."
  sleep 2
  exit 4
fi

restore() {
  amixer -c 0 sset 'Audio speaker out left' "$speaker_left" >>"$LOG" 2>&1 || true
  amixer -c 0 sset 'Audio speaker out' "$speaker" >>"$LOG" 2>&1 || true
  amixer -c 0 sset 'Speaker Function' "$function" >>"$LOG" 2>&1 || true
  amixer -c 0 sset Master "$master" >>"$LOG" 2>&1 || true
}
trap restore EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

printf '\n=== SDL2_mixer smoke test %s ===\n' "$(date 2>/dev/null)" >>"$LOG"
echo "song=$SONG mixer_before: Master=$master speaker=$speaker left=$speaker_left function=$function" >>"$LOG"
amixer -c 0 sset Master 10% >>"$LOG" 2>&1 || exit 5
now=$(amixer -c 0 sget Master 2>/dev/null | sed -n 's/.*\[\([0-9][0-9]*%\)\].*/\1/p' | head -n 1)
if [ "$now" != 10% ]; then
  echo "ERROR: safe volume verification failed: $now" >>"$LOG"
  exit 6
fi
amixer -c 0 sset 'Speaker Function' spk >>"$LOG" 2>&1 || exit 7
amixer -c 0 sset 'Audio speaker out' on >>"$LOG" 2>&1 || exit 7
amixer -c 0 sset 'Audio speaker out left' on >>"$LOG" 2>&1 || exit 7

say "Prueba de audio SDL\nVolumen ALSA: 10 %\nDuración máxima: 5 s"
"$BIN" "$SONG" >>"$LOG" 2>&1
rc=$?
echo "probe_rc=$rc" >>"$LOG"
if [ "$rc" -eq 0 ]; then
  say "Prueba SDL finalizada.\nConsulta sdl-audio-probe.log"
else
  say "SDL no pudo completar la prueba.\nNo repitas. Revisa el registro."
fi
sleep 3
exit "$rc"
