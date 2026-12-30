#!/bin/bash
# Launcher aislado de Reproductor MP3 v4: integrado con Parche Audio v3.1 (Allwinner A33).
# - Nunca toca los 4 switches ALSA (Audio speaker/headphone out*).
# - Respeta Speaker Function en vivo segun /sys/class/switch/h2w/state (altavoz <-> audifonos).
# - Sincroniza y restaura Master via /storage/.config/tekko-audio-vol.sh (con fallback standalone).
set -u
APP_DIR=/storage/roms/ports_scripts/reproductor-v4
APP="$APP_DIR/reproductor-v4.py"
LOG="$APP_DIR/reproductor-v4.log"
CONTEXT="$APP_DIR/contexto-consola.log"
MUSIC_DIR=/storage/roms/music
TTY=/dev/tty1
VOL_HELPER=/storage/.config/tekko-audio-vol.sh
TARGET_FILE=/run/tekko-audio.target
H2W_FILE=/sys/class/switch/h2w/state
LCD_BL_FILE=/sys/devices/virtual/disp/disp/attr/lcd_bl
SESSION_LOCK=/tmp/tekko-mp3.lock
SESSION_ID="$$"
printf '%s\n' "$SESSION_ID" >"$SESSION_LOCK" 2>/dev/null || true
umask 022
mkdir -p "$APP_DIR" 2>/dev/null || true
if ! : >>"$LOG" 2>/dev/null; then printf 'ERROR: no se puede escribir %s\n' "$LOG" >&2; exit 1; fi
exec >>"$LOG" 2>&1
log() { printf '[launcher %s] %s\n' "$(date '+%Y-%m-%d %H:%M:%S' 2>/dev/null || date)" "$*"; }
show() { printf '\033c%s\n' "$1" >"$TTY" 2>/dev/null || true; }

read_master_pct() {
    amixer -c 0 sget Master 2>/dev/null | sed -n 's/.*\[\([0-9][0-9]*%\)\].*/\1/p' | head -n 1
}

read_master_raw() {
    amixer -c 0 cget name='Master Playback Volume' 2>/dev/null | sed -n 's/.*: values=\([0-9][0-9]*\).*/\1/p' | head -n 1
}

read_spk_func() {
    local fn
    fn=$(amixer -c 0 sget 'Speaker Function' 2>/dev/null | sed -n "s/.*Item0: '\([^']*\)'.*/\1/p" | head -n 1)
    if [[ -z "$fn" ]]; then
        fn=$(amixer -c 0 sget 'Speaker Function' 2>/dev/null | sed -n "s/.*\[\([^]]*\)\].*/\1/p" | head -n 1)
    fi
    printf '%s' "$fn"
}

read_switch_ro() {
    amixer -c 0 sget "$1" 2>/dev/null | sed -n 's/.*\[\(on\|off\)\].*/\1/p' | head -n 1
}

read_h2w_state() {
    local st=""
    if [[ -r "$H2W_FILE" ]]; then
        st=$(cat "$H2W_FILE" 2>/dev/null | tr -d '\r\n')
    fi
    printf '%s' "$st"
}

sync_route_from_h2w() {
    local st desired current
    st=$(read_h2w_state)
    case "$st" in
        0) desired="headset" ;;
        1|2) desired="spk" ;;
        *) return 0 ;;
    esac
    current=$(read_spk_func)
    if [[ "$current" != "$desired" ]]; then
        log "Aligning Speaker Function to h2w=$st: ${current:-?} -> $desired"
        amixer -c 0 cset name='Speaker Function' "$desired" >>"$LOG" 2>&1 || log "WARN failed setting Speaker Function=$desired"
    fi
}

prime_route_from_h2w() {
    local st
    st=$(read_h2w_state)
    case "$st" in
        1|2)
            log "Priming speaker route for h2w=$st: headset -> spk"
            amixer -c 0 cset name='Speaker Function' headset >>"$LOG" 2>&1 || log "WARN failed setting Speaker Function=headset"
            amixer -c 0 cset name='Speaker Function' spk >>"$LOG" 2>&1 || log "WARN failed setting Speaker Function=spk"
            ;;
        0)
            amixer -c 0 cset name='Speaker Function' headset >>"$LOG" 2>&1 || log "WARN failed setting Speaker Function=headset"
            ;;
        *)
            return 0
            ;;
    esac
}

read_system_target_raw() {
    local t=""
    if [[ -r "$TARGET_FILE" ]]; then
        t=$(cat "$TARGET_FILE" 2>/dev/null | tr -d '\r\n')
    fi
    if [[ ! "$t" =~ ^[0-9]+$ ]] && [[ -x "$VOL_HELPER" ]]; then
        t=$("$VOL_HELPER" status 2>/dev/null | sed -n 's/.*target=\([0-9][0-9]*\).*/\1/p' | head -n 1)
    fi
    if [[ "$t" =~ ^[0-9]+$ ]]; then
        printf '%s' "$t"
    fi
}

log_alsa_summary() {
    local label="$1" m_pct m_raw fn spk spkl hp hpl h2w
    m_pct=$(read_master_pct)
    m_raw=$(read_master_raw)
    fn=$(read_spk_func)
    spk=$(read_switch_ro 'Audio speaker out')
    spkl=$(read_switch_ro 'Audio speaker out left')
    hp=$(read_switch_ro 'Audio headphone out')
    hpl=$(read_switch_ro 'Audio headphone out left')
    h2w=$(read_h2w_state)
    log "ALSA[$label]: h2w=${h2w:-?} Master=${m_pct:-?} (raw=${m_raw:-?}) Func=${fn:-?} SPK=${spk:-?}/${spkl:-?} HP=${hp:-?}/${hpl:-?}"
}

log '===== Reproductor MP3 v4 start ====='
log "app=$APP music_dir=$MUSIC_DIR"
log "python=$(command -v python3 2>/dev/null || true)"
python3 --version 2>&1 || true
if ! command -v amixer >/dev/null 2>&1; then log 'ERROR amixer unavailable'; show 'Falta amixer'; exit 3; fi

HAS_AUDIO_PATCH=0
if [[ -x "$VOL_HELPER" ]]; then
    HAS_AUDIO_PATCH=1
    log "Audio patch active: $("$VOL_HELPER" status 2>/dev/null || echo 'status unavailable')"
else
    log 'Audio patch helper not found; using standalone fallback mode'
fi

log_alsa_summary 'before'
prior_master=$(read_master_pct)
prior_function=$(read_spk_func)
prior_lcd_bl=""
if [[ -r "$LCD_BL_FILE" ]]; then
    prior_lcd_bl=$(cat "$LCD_BL_FILE" 2>/dev/null | tr -d '\r\n')
fi
if [[ -z "$prior_master" || -z "$prior_function" ]]; then
    log 'ERROR cannot read ALSA Master/Speaker Function; refusing launch'
    show 'No se pudo leer ALSA'
    exit 4
fi

restore_mixer() {
    if [[ -w "$LCD_BL_FILE" ]]; then
        local cur_bl=""
        cur_bl=$(cat "$LCD_BL_FILE" 2>/dev/null | tr -d '\r\n')
        if [[ "$cur_bl" == "0" ]]; then
            local restore_bl="${prior_lcd_bl:-179}"
            [[ "$restore_bl" =~ ^[0-9]+$ && "$restore_bl" -gt 0 ]] || restore_bl=179
            log "Restoring LCD backlight from 0 -> $restore_bl"
            printf '%s\n' "$restore_bl" >"$LCD_BL_FILE" 2>/dev/null || log 'WARN failed restoring LCD backlight'
        fi
    fi
    prime_route_from_h2w
    if [[ "$HAS_AUDIO_PATCH" -eq 1 ]]; then
        local sys_target
        sys_target=$(read_system_target_raw)
        if [[ -n "$sys_target" ]]; then
            log "Restoring system Master raw=$sys_target (4 switches untouched)"
            amixer -c 0 cset name='Master Playback Volume' "$sys_target" >>"$LOG" 2>&1 || log 'ERROR restoring system Master raw'
        elif [[ -n "$prior_master" && "$prior_master" != '0%' ]]; then
            log "WARN system target unavailable; restoring prior Master=$prior_master"
            amixer -c 0 sset Master "$prior_master" >>"$LOG" 2>&1 || log 'ERROR restoring prior Master'
        fi
    else
        log "Restoring prior standalone Master=$prior_master (4 switches untouched)"
        amixer -c 0 sset Master "$prior_master" >>"$LOG" 2>&1 || log 'ERROR restoring prior Master'
    fi
    log_alsa_summary 'after_restore'
    # Re-disparar Speaker Function tras devolver el foco a EmulationStation para despertar la BGM.
    # Solo se ejecuta si no se inició otra sesión del reproductor durante la pausa.
    (
        sleep 0.8
        cur_session=$(cat "$SESSION_LOCK" 2>/dev/null | tr -d '\r\n')
        if [[ -n "$cur_session" && "$cur_session" != "$SESSION_ID" ]]; then
            exit 0
        fi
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
        if [[ "$HAS_AUDIO_PATCH" -eq 1 && -x "$VOL_HELPER" ]]; then
            "$VOL_HELPER" restore >/dev/null 2>&1 || true
        fi
    ) </dev/null >/dev/null 2>&1 &
}
trap restore_mixer EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

# Alinear Speaker Function con h2w solo si difiere (nunca tocar los 4 switches).
sync_route_from_h2w

if [[ "$HAS_AUDIO_PATCH" -eq 0 ]]; then
    if ! amixer -c 0 sset Master 10% >>"$LOG" 2>&1; then
        log 'ERROR setting fallback Master 10%'
        exit 5
    fi
fi
log_alsa_summary 'ready_for_app'

if [[ ! -f "$APP" ]]; then log "ERROR missing $APP"; show 'Falta reproductor-v4.py'; exit 1; fi
if [[ ! -d "$MUSIC_DIR" ]]; then log "ERROR missing music directory $MUSIC_DIR"; show 'No existe carpeta Musica'; exit 2; fi
{
    echo '===== contexto consola ====='
    date '+%Y-%m-%d %H:%M:%S' 2>/dev/null || date
    uname -a 2>/dev/null || true
    python3 --version 2>&1 || true
    echo "python=$(command -v python3 2>/dev/null || true)"
    echo "music_dir=$MUSIC_DIR"
    echo "music_mp3=$(find "$MUSIC_DIR" -type f -name '*.mp3' 2>/dev/null | wc -l)"
    echo "music_dirs=$(find "$MUSIC_DIR" -mindepth 1 -maxdepth 1 -type d 2>/dev/null | wc -l)"
    echo "audio_patch=$HAS_AUDIO_PATCH"
    ls -l /usr/lib/libSDL2-2.0.so.0 /usr/lib/libSDL2_mixer-2.0.so.0 /usr/lib/libSDL2_image-2.0.so.0 /usr/lib/libturbojpeg.so.0 /usr/lib/libjpeg.so.8 /usr/lib/libpng16.so.16 2>&1 || true
    echo "sdl_rwseek=$(nm -D /usr/lib/libSDL2-2.0.so.0 2>/dev/null | grep -c ' SDL_RWseek' || true)"
    echo "fb0=$(ls -l /dev/fb0 2>&1 || true)"
    echo "joystick=$(ls /dev/input/js* /dev/input/event* 2>/dev/null | tr '\n' ' ')"
} >"$CONTEXT" 2>/dev/null || log "WARN context log not written"
log "context=$CONTEXT"
log 'Starting player v4; system audio hot-plug and Master restoration active.'
python3 "$APP" "$MUSIC_DIR"
rc=$?
show ''
log "app_exit_code=$rc"
log '===== Reproductor MP3 v4 end ====='
exit "$rc"
