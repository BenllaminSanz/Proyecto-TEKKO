#!/usr/bin/env python3
"""Build a tiny SDL2_mixer MP3 probe using libraries from a TEKKO image.

Run on a Linux host with GCC and mount/extract the console's FAT-visible system
libraries, or provide an SDK/sysroot. This intentionally is not the player UI.
"""
from __future__ import annotations

import argparse
import pathlib
import subprocess


SOURCE = r'''#include <SDL.h>
#include <SDL_mixer.h>
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv) {
    if (argc != 2) {
        fprintf(stderr, "Uso: sdl-audio-probe <archivo.mp3>\n");
        return 2;
    }
    if (SDL_Init(SDL_INIT_AUDIO | SDL_INIT_TIMER) != 0) {
        fprintf(stderr, "SDL_Init: %s\n", SDL_GetError());
        return 10;
    }
    int codecs = Mix_Init(MIX_INIT_MP3);
    fprintf(stderr, "SDL_mixer codecs: 0x%x\n", codecs);
    if (!(codecs & MIX_INIT_MP3)) {
        fprintf(stderr, "No hay decodificador MP3: %s\n", Mix_GetError());
        SDL_Quit();
        return 11;
    }
    if (Mix_OpenAudio(44100, AUDIO_S16SYS, 2, 4096) != 0) {
        fprintf(stderr, "Mix_OpenAudio: %s\n", Mix_GetError());
        Mix_Quit();
        SDL_Quit();
        return 12;
    }
    int freq = 0, channels = 0;
    Uint16 format = 0;
    Mix_QuerySpec(&freq, &format, &channels);
    fprintf(stderr, "Audio opened: %d Hz, format=0x%x, channels=%d\n", freq, format, channels);
    Mix_Music *music = Mix_LoadMUS(argv[1]);
    if (!music) {
        fprintf(stderr, "Mix_LoadMUS: %s\n", Mix_GetError());
        Mix_CloseAudio();
        Mix_Quit();
        SDL_Quit();
        return 13;
    }
    /* Keep this smoke test short and make sure the device can submit buffers. */
    if (Mix_PlayMusic(music, 0) != 0) {
        fprintf(stderr, "Mix_PlayMusic: %s\n", Mix_GetError());
        Mix_FreeMusic(music);
        Mix_CloseAudio();
        Mix_Quit();
        SDL_Quit();
        return 14;
    }
    Uint32 started = SDL_GetTicks();
    while (Mix_PlayingMusic() && SDL_GetTicks() - started < 5000) SDL_Delay(50);
    if (Mix_PlayingMusic()) Mix_HaltMusic();
    fprintf(stderr, "SDL2_mixer probe completed after %u ms\n", SDL_GetTicks() - started);
    Mix_FreeMusic(music);
    Mix_CloseAudio();
    Mix_Quit();
    SDL_Quit();
    return 0;
}
'''


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sysroot", required=True, type=pathlib.Path)
    ap.add_argument("--cc", required=True, help="target compiler, e.g. arm-linux-gnueabihf-gcc")
    ap.add_argument("--output", type=pathlib.Path, default=pathlib.Path("sdl-audio-probe"))
    args = ap.parse_args()
    root = args.sysroot.resolve()

    def locate(relatives: tuple[str, ...], label: str) -> pathlib.Path:
        for rel in relatives:
            p = root / rel
            if p.exists():
                return p
        raise SystemExit(f"No encuentro {label} bajo sysroot {root}")

    include = locate(("usr/include/SDL2", "usr/include"), "cabeceras SDL2")
    sdl_inc = include
    mixer_inc = include
    if not (sdl_inc / "SDL.h").exists():
        sdl_inc = locate(("usr/include/SDL2",), "SDL.h")
    if not (mixer_inc / "SDL_mixer.h").exists():
        mixer_inc = locate(("usr/include/SDL2",), "SDL_mixer.h")

    lib_dirs = [root / p for p in ("usr/lib", "lib", "usr/lib/arm-linux-gnueabihf", "usr/lib/arm-linux-gnueabi") if (root / p).is_dir()]
    mixer_lib = next((d / n for d in lib_dirs for n in ("libSDL2_mixer.so", "libSDL2_mixer.so.0", "libSDL2_mixer-2.0.so.0", "libSDL2_mixer-2.0.so.0.700.0") if (d / n).exists()), None)
    if mixer_lib is None:
        mixer_lib = next((p for d in lib_dirs for p in d.glob("libSDL2_mixer*.so.*") if p.is_file()), None)
    sdl_lib = next((d / n for d in lib_dirs for n in ("libSDL2.so", "libSDL2-2.0.so", "libSDL2-2.0.so.0", "libSDL2-2.0.so.0.9.0") if (d / n).exists()), None)
    if sdl_lib is None:
        sdl_lib = next((p for d in lib_dirs for p in d.glob("libSDL2-2.0.so.*") if p.is_file()), None)
    if mixer_lib is None or sdl_lib is None:
        raise SystemExit("Faltan libSDL2_mixer o libSDL2 linkeables en el sysroot; hacen falta sus enlaces .so/.so.0")

    source = args.output.with_suffix(".c")
    source.write_text(SOURCE)
    cmd = [args.cc, f"-I{sdl_inc}", f"-I{mixer_inc}", str(source), str(mixer_lib), str(sdl_lib), "-lm", "-ldl", "-lpthread", "-o", str(args.output)]
    print("Compilando:", " ".join(cmd))
    subprocess.run(cmd, check=True)
    print(f"Prototipo compilado: {args.output.resolve()}")
    print("Instálalo solo en la microSD de pruebas; el nombre de salida debe quedar exactamente sdl-audio-probe")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
