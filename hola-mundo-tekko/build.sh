#!/bin/bash
set -euo pipefail

PROJECT_DIR="$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ROOTFS="${TEKKO_ROOTFS:-$HOME/tekko_reversing/rootfs_extraido}"
OUTPUT_DIR="$PROJECT_DIR/paquete-ROMS/options"
SDL_HEADER="$PROJECT_DIR/include/SDL2/SDL.h"
SDL_CONFIG="$PROJECT_DIR/include/SDL2/SDL_config.h"
SDL_CONFIG_MIN="$PROJECT_DIR/include/SDL2/SDL_config_minimal.h"
SDL_LIBRARY="$ROOTFS/usr/lib/libSDL2-2.0.so.0.9.0"
COMPILER="${CROSS_COMPILE:-arm-linux-gnueabihf-gcc}"

for required in "$ROOTFS/usr/lib/libc.so.6" "$ROOTFS/usr/lib/ld-linux-armhf.so.3" "$SDL_LIBRARY" "$SDL_HEADER" "$SDL_CONFIG" "$SDL_CONFIG_MIN"; do
    [[ -f "$required" ]] || { printf 'Falta: %s\n' "$required" >&2; exit 1; }
done
command -v "$COMPILER" >/dev/null || { printf 'No encuentro %s\n' "$COMPILER" >&2; exit 1; }
mkdir -p "$OUTPUT_DIR"
"$COMPILER" \
    -std=c11 -O2 -Wall -Wextra -Werror \
    -mcpu=cortex-a7 -mfpu=neon-vfpv4 -mfloat-abi=hard \
    -D_REENTRANT -I"$PROJECT_DIR/include" \
    -U_FORTIFY_SOURCE -D_FORTIFY_SOURCE=0 -fno-stack-protector \
    -Wl,--hash-style=both \
    -Wl,--no-as-needed -Wl,--no-undefined \
    "$PROJECT_DIR/src/hola_mundo.c" "$SDL_LIBRARY" -lm \
    -Wl,-rpath-link,"$ROOTFS/usr/lib" \
    -Wl,--dynamic-linker=/usr/lib/ld-linux-armhf.so.3 \
    -o "$OUTPUT_DIR/hola_mundo_armhf"
python3 "$PROJECT_DIR/verify_binary.py" \
    --binary "$OUTPUT_DIR/hola_mundo_armhf" --rootfs "$ROOTFS" \
    --report "$PROJECT_DIR/VERIFICACION.txt"
printf 'Binario listo: %s\n' "$OUTPUT_DIR/hola_mundo_armhf"
