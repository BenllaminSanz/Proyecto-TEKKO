#!/bin/sh
# Test de diagnostico fisico para USB-C OTG y segunda ranura TF2 (TEKKO ONE / R36S GA36-MB V1.2)
# 100% solo lectura sobre el hardware: no formatea ni modifica particiones del sistema.
# Solo escribe test-otg-tf2.log y RESUMEN.txt en su propia carpeta.
set -u

APP_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
LOG="$APP_DIR/test-otg-tf2.log"
RESUMEN="$APP_DIR/RESUMEN.txt"
TMP_DIR=$(mktemp -d /tmp/test-otg-tf2.XXXXXX 2>/dev/null || printf '/tmp/test-otg-tf2.%s' "$$")
mkdir -p "$TMP_DIR" 2>/dev/null || true

cleanup() {
    rm -rf -- "$TMP_DIR" 2>/dev/null || true
    sync 2>/dev/null || true
}
trap cleanup EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

# Mostrar mensajes en la consola framebuffer si esta visible
say_tty() {
    printf '%s\n' "$1" >/dev/tty0 2>/dev/null || true
    printf '%s\n' "$1" >/dev/tty1 2>/dev/null || true
}

# Lectura segura de un archivo sysfs en una sola linea
read_val() {
    if [ -r "$1" ]; then
        tr '\n\r' '  ' <"$1" 2>/dev/null | sed 's/[[:space:]]*$//'
    else
        printf '(no legible)'
    fi
}

# Fotografia de dispositivos clave para detectar hotplug
take_snapshot() {
    out="$1"
    {
        printf '[MMC_HOSTS]\n'
        ls -1 /sys/class/mmc_host 2>/dev/null | sort
        printf '[MMC_DEVICES]\n'
        ls -1 /sys/bus/mmc/devices 2>/dev/null | sort
        printf '[BLOCK_DEVS]\n'
        ls -1 /dev/mmcblk* /dev/sd* 2>/dev/null | sort
        printf '[USB_DEVICES]\n'
        ls -1 /sys/bus/usb/devices 2>/dev/null | sort
        printf '[INPUT_EVENTS]\n'
        ls -1 /dev/input/event* 2>/dev/null | sort
        printf '[NET_IFACES]\n'
        ls -1 /sys/class/net 2>/dev/null | sort
    } >"$out"
}

dump_usb_devices() {
    found=0
    for d in /sys/bus/usb/devices/*; do
        [ -d "$d" ] || continue
        base=$(basename "$d")
        # Omitir interfaces (ej. 1-1:1.0) para no ensuciar; listar solo dispositivos/hubs
        case "$base" in
            *:*) continue ;;
        esac
        found=1
        vid=$(read_val "$d/idVendor")
        pid=$(read_val "$d/idProduct")
        cls=$(read_val "$d/bDeviceClass")
        spd=$(read_val "$d/speed")
        bus=$(read_val "$d/busnum")
        dev=$(read_val "$d/devnum")
        mfg=$(read_val "$d/manufacturer")
        prd=$(read_val "$d/product")
        printf '  %s | bus=%s dev=%s speed=%s class=%s VID:PID=%s:%s | mfg="%s" prod="%s"\n' \
            "$base" "$bus" "$dev" "$spd" "$cls" "$vid" "$pid" "$mfg" "$prd"
    done
    if [ "$found" -eq 0 ]; then
        printf '  (ningun dispositivo/hub en /sys/bus/usb/devices)\n'
    fi
}

dump_mmc_info() {
    printf '--- /sys/class/mmc_host ---\n'
    if ls -ld /sys/class/mmc_host/* >/dev/null 2>&1; then
        ls -l /sys/class/mmc_host/ 2>&1
    else
        printf '  (vacio)\n'
    fi

    printf '\n--- /sys/bus/mmc/devices ---\n'
    mmc_dev_found=0
    for m in /sys/bus/mmc/devices/*; do
        [ -d "$m" ] || continue
        mmc_dev_found=1
        mb=$(basename "$m")
        mtype=$(read_val "$m/type")
        mname=$(read_val "$m/name")
        mdate=$(read_val "$m/date")
        mmanf=$(read_val "$m/manfid")
        printf '  %s | type=%s name="%s" manfid=%s date=%s\n' "$mb" "$mtype" "$mname" "$mmanf" "$mdate"
    done
    [ "$mmc_dev_found" -eq 0 ] && printf '  (ningun dispositivo MMC detectado)\n'

    printf '\n--- Controladores MMC en plataforma ---\n'
    ls -ld /sys/bus/platform/devices/*mmc* /sys/bus/platform/devices/*sdc* /sys/bus/platform/devices/*sdhci* 2>/dev/null || printf '  (sin coincidencias en /sys/bus/platform/devices)\n'

    printf '\n--- /proc/partitions ---\n'
    cat /proc/partitions 2>&1 || true

    printf '\n--- /dev/mmcblk* y /dev/sd* ---\n'
    ls -l /dev/mmcblk* /dev/sd* 2>/dev/null || printf '  (sin nodos adicionales)\n'

    printf '\n--- lsblk (si disponible) ---\n'
    if command -v lsblk >/dev/null 2>&1; then
        lsblk -o NAME,SIZE,TYPE,FSTYPE,LABEL,MOUNTPOINT 2>&1 || lsblk 2>&1 || true
    else
        printf '  (lsblk no disponible)\n'
    fi

    printf '\n--- blkid (si disponible) ---\n'
    if command -v blkid >/dev/null 2>&1; then
        blkid 2>&1 || true
    else
        printf '  (blkid no disponible)\n'
    fi

    printf '\n--- /proc/mounts (mmc / sd / media / storage) ---\n'
    grep -E 'mmc|sd[a-z]|media|storage|roms' /proc/mounts 2>/dev/null || cat /proc/mounts 2>&1 || true
}

dump_usb_and_otg_info() {
    printf '--- Controladores USB / OTG en plataforma ---\n'
    ls -ld /sys/bus/platform/devices/*usb* /sys/bus/platform/devices/*ehci* \
           /sys/bus/platform/devices/*ohci* /sys/bus/platform/devices/*musb* \
           /sys/bus/platform/devices/*otg* /sys/bus/platform/devices/*udc* 2>/dev/null \
           || printf '  (sin coincidencias USB/OTG en /sys/bus/platform/devices)\n'

    printf '\n--- /sys/class/udc y USB Gadget ---\n'
    ls -l /sys/class/udc/ 2>/dev/null || printf '  (/sys/class/udc no existe o esta vacio)\n'
    ls -l /sys/class/android_usb/ 2>/dev/null || true
    ls -l /sys/kernel/config/usb_gadget/ 2>/dev/null || true

    printf '\n--- Nodos de estado OTG / sunxi / role / vbus ---\n'
    otg_nodes_found=0
    for p in /sys/devices/platform/usbc0/* \
             /sys/devices/platform/sunxi_usb_udc/* \
             /sys/devices/soc*/usbc0/* \
             /sys/devices/soc*/*usb*/* \
             /sys/bus/platform/devices/*usb*/* \
             /sys/bus/platform/devices/*otg*/* \
             /sys/class/usb_role/*/*; do
        [ -f "$p" ] || continue
        case "$(basename "$p")" in
            *role*|*mode*|*vbus*|*otg*|*host*|*device*|*state*|*id*|*status*|*usb_null*|*hw_scan*)
                otg_nodes_found=1
                printf '  %s = %s\n' "$p" "$(read_val "$p")"
                ;;
        esac
    done
    [ "$otg_nodes_found" -eq 0 ] && printf '  (no se encontraron nodos sysfs de estado OTG/role)\n'

    printf '\n--- Power supply / VBUS ---\n'
    for ps in /sys/class/power_supply/*; do
        [ -d "$ps" ] || continue
        psn=$(basename "$ps")
        printf '  %s: type=%s online=%s status=%s present=%s\n' \
            "$psn" "$(read_val "$ps/type")" "$(read_val "$ps/online")" \
            "$(read_val "$ps/status")" "$(read_val "$ps/present")"
    done

    printf '\n--- Dispositivos en /sys/bus/usb/devices ---\n'
    dump_usb_devices

    printf '\n--- lsusb (si disponible) ---\n'
    if command -v lsusb >/dev/null 2>&1; then
        lsusb 2>&1 || true
    else
        printf '  (lsusb no disponible)\n'
    fi

    printf '\n--- Entrada / red / HID ---\n'
    ls -l /dev/input/event* /dev/hidraw* 2>/dev/null || true
    ls -1 /sys/class/net 2>/dev/null | sed 's/^/  net: /' || true

    printf '\n--- Modulos kernel relacionados (USB / MMC) ---\n'
    if [ -r /proc/modules ]; then
        grep -iE 'usb|otg|ehci|ohci|musb|hid|mmc|sdhci|sunxi|scsi|storage|gadget|cdc|rndis' /proc/modules 2>/dev/null \
            || printf '  (sin modulos cargables coincidentes; pueden estar compilados built-in)\n'
    fi
}

# Iniciar log con separador (conserva corridas anteriores)
if ! : >>"$LOG" 2>/dev/null; then
    say_tty "ERROR: No se pudo escribir el log en $LOG"
    sleep 3
    exit 1
fi

say_tty "========================================"
say_tty "  TEST HARDWARE TEKKO ONE: OTG + TF2"
say_tty "========================================"
say_tty "[1/3] Capturando estado inicial..."

{
    printf '\n====================================================================\n'
    printf '===== TEST HARDWARE OTG + TF2 | %s =====\n' "$(date '+%Y-%m-%d %H:%M:%S' 2>/dev/null || date)"
    printf '====================================================================\n'
    printf 'app_dir=%s\n' "$APP_DIR"
    printf 'uname=%s\n' "$(uname -a 2>&1 || true)"
    printf 'uptime=%s\n' "$(cat /proc/uptime 2>/dev/null || true)"
    printf 'cmdline=%s\n' "$(cat /proc/cmdline 2>/dev/null || true)"

    printf '\n==================== FASE 1: ESTADO INICIAL (TF2 / MMC) ====================\n'
    dump_mmc_info

    printf '\n==================== FASE 1: ESTADO INICIAL (USB / OTG) ====================\n'
    dump_usb_and_otg_info

    printf '\n==================== DMESG INICIAL (FILTRADO MMC/USB/OTG) ==================\n'
    if command -v dmesg >/dev/null 2>&1; then
        dmesg 2>&1 | grep -iE 'mmc|sdc|sdhci|usb|otg|musb|ehci|ohci|vbus|udc|gadget|scsi|hid|sunxi-mmc|usbc' | tail -n 120 || true
    else
        printf '  (dmesg no disponible)\n'
    fi
} >>"$LOG" 2>&1

# Preparar vigilancia en vivo (hotplug 15 s)
SNAP_BEFORE="$TMP_DIR/snap_before.txt"
SNAP_AFTER="$TMP_DIR/snap_after.txt"
DMESG_BEFORE="$TMP_DIR/dmesg_before.txt"
DMESG_AFTER="$TMP_DIR/dmesg_after.txt"

take_snapshot "$SNAP_BEFORE"
dmesg >"$DMESG_BEFORE" 2>/dev/null || : >"$DMESG_BEFORE"
DMESG_LINES_BEFORE=$(wc -l <"$DMESG_BEFORE" 2>/dev/null | tr -d ' ')
[ -n "$DMESG_LINES_BEFORE" ] || DMESG_LINES_BEFORE=0

say_tty "[2/3] Vigilancia HOTPLUG (15 segundos)..."
say_tty "      Puedes conectar/desconectar OTG o TF2 ahora."

i=15
while [ "$i" -gt 0 ]; do
    say_tty "      Restan ${i}s..."
    sleep 1
    i=$((i - 1))
done

say_tty "[3/3] Analizando cambios y guardando RESUMEN.txt..."

take_snapshot "$SNAP_AFTER"
dmesg >"$DMESG_AFTER" 2>/dev/null || : >"$DMESG_AFTER"

{
    printf '\n==================== FASE 2: CAMBIOS HOTPLUG (15 SEGUNDOS) =================\n'
    printf '--- Diferencias en dispositivos (antes vs despues) ---\n'
    if command -v diff >/dev/null 2>&1; then
        diff -u "$SNAP_BEFORE" "$SNAP_AFTER" 2>&1 || true
    else
        printf '--- ANTES ---\n'
        cat "$SNAP_BEFORE"
        printf '--- DESPUES ---\n'
        cat "$SNAP_AFTER"
    fi

    printf '\n--- Estado final /sys/bus/usb/devices ---\n'
    dump_usb_devices

    printf '\n--- Lineas nuevas en dmesg durante los 15 s ---\n'
    NEXT_LINE=$((DMESG_LINES_BEFORE + 1))
    NEW_DMESG=$(tail -n +"$NEXT_LINE" "$DMESG_AFTER" 2>/dev/null || true)
    if [ -n "$NEW_DMESG" ]; then
        printf '%s\n' "$NEW_DMESG"
    else
        printf '  (ninguna linea nueva en dmesg durante los 15 s)\n'
    fi
} >>"$LOG" 2>&1

# Construir veredicto automatico en RESUMEN.txt y al final del log
MMC_HOSTS=$(ls -1 /sys/class/mmc_host 2>/dev/null | tr '\n' ' ' | sed 's/[[:space:]]*$//')
MMC_HOST_COUNT=$(ls -1 /sys/class/mmc_host 2>/dev/null | wc -l | tr -d ' ')
HAS_MMCBLK1=0
[ -b /dev/mmcblk1 ] && HAS_MMCBLK1=1
MMC_DEV_COUNT=$(ls -1 /sys/bus/mmc/devices 2>/dev/null | wc -l | tr -d ' ')

# Contar dispositivos USB que NO sean root hub (1d6b:xxxx) ni usb1/usb2
USB_NON_HUB=0
USB_ROOT_HUBS=0
for d in /sys/bus/usb/devices/*; do
    [ -d "$d" ] || continue
    base=$(basename "$d")
    case "$base" in
        *:*) continue ;;
    esac
    vid=$(read_val "$d/idVendor")
    case "$base" in
        usb*)
            USB_ROOT_HUBS=$((USB_ROOT_HUBS + 1))
            ;;
        *)
            if [ "$vid" != "1d6b" ] && [ "$vid" != "(no legible)" ] && [ -n "$vid" ]; then
                USB_NON_HUB=$((USB_NON_HUB + 1))
            fi
            ;;
    esac
done
UDC_LIST=$(ls -1 /sys/class/udc 2>/dev/null | tr '\n' ' ' | sed 's/[[:space:]]*$//')

if [ "$HAS_MMCBLK1" -eq 1 ] || [ "$MMC_DEV_COUNT" -ge 2 ]; then
    TF2_VERDICT="FUNCIONA (se detecto una segunda tarjeta MMC/SD: /dev/mmcblk1)"
elif [ "$MMC_HOST_COUNT" -ge 2 ]; then
    TF2_VERDICT="CONTROLADOR PRESENTE SIN TARJETA (hosts: $MMC_HOSTS, pero sin /dev/mmcblk1)"
else
    TF2_VERDICT="NO DETECTADA / SIN CONTROLADOR TF2 (solo existe: ${MMC_HOSTS:-ninguno})"
fi

if [ "$USB_NON_HUB" -ge 1 ]; then
    OTG_VERDICT="FUNCIONA EN MODO HOST (se detectaron $USB_NON_HUB dispositivo(s) USB externos)"
elif [ "$USB_ROOT_HUBS" -ge 1 ]; then
    OTG_VERDICT="HOST USB EN KERNEL PERO SIN PERIFERICO DETECTADO (root hubs: $USB_ROOT_HUBS; revisa 5V VBUS / adaptador OTG)"
elif [ -n "$UDC_LIST" ]; then
    OTG_VERDICT="SOLO CONTROLADOR DEVICE/UDC ($UDC_LIST), SIN HOST USB ACTIVO"
else
    OTG_VERDICT="SIN ACTIVIDAD USB HOST NI DEVICE DETECTADA"
fi

{
    printf '=== RESUMEN TEST HARDWARE TEKKO ONE (OTG + TF2) ===\n'
    printf 'Fecha: %s\n\n' "$(date '+%Y-%m-%d %H:%M:%S' 2>/dev/null || date)"
    printf '1) RANURA TF2:\n'
    printf '   Veredicto : %s\n' "$TF2_VERDICT"
    printf '   MMC hosts : %s (total=%s)\n' "${MMC_HOSTS:-ninguno}" "$MMC_HOST_COUNT"
    printf '   MMC devs  : %s\n' "$(ls -1 /sys/bus/mmc/devices 2>/dev/null | tr '\n' ' ')"
    printf '   /dev/mmc* : %s\n\n' "$(ls -1 /dev/mmcblk* 2>/dev/null | tr '\n' ' ')"
    printf '2) PUERTO USB-C OTG:\n'
    printf '   Veredicto : %s\n' "$OTG_VERDICT"
    printf '   Root hubs : %s | Dispositivos externos: %s\n' "$USB_ROOT_HUBS" "$USB_NON_HUB"
    printf '   UDC       : %s\n' "${UDC_LIST:-ninguno}"
    printf '   /dev/sd*  : %s\n\n' "$(ls -1 /dev/sd* 2>/dev/null | tr '\n' ' ')"
    printf 'Consulta el detalle completo (incluyendo dmesg y hotplug) en:\n'
    printf '  %s\n' "$LOG"
} >"$RESUMEN"

{
    printf '\n==================== RESUMEN EJECUTIVO =====================================\n'
    cat "$RESUMEN"
    printf '===== FIN TEST HARDWARE OTG + TF2 =====\n'
} >>"$LOG" 2>&1

sync 2>/dev/null || true

say_tty "----------------------------------------"
say_tty "TF2: $TF2_VERDICT"
say_tty "OTG: $OTG_VERDICT"
say_tty "----------------------------------------"
say_tty "Log guardado en test-otg-tf2.log"
say_tty "Volviendo a EmulationStation en 3s..."
sleep 3
exit 0
