#!/usr/bin/env python3
"""Comprueba ABI/GLIBC del ELF frente al rootfs objetivo extraído."""
from __future__ import annotations

import argparse
import pathlib
import re
import subprocess


def run(*args: str) -> str:
    return subprocess.check_output(args, text=True, stderr=subprocess.STDOUT)


def versions(text: str) -> set[tuple[int, ...]]:
    return {tuple(map(int, item.split(".")))
            for item in re.findall(r"GLIBC_(\d+(?:\.\d+)+)", text)}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary", required=True, type=pathlib.Path)
    parser.add_argument("--rootfs", required=True, type=pathlib.Path)
    parser.add_argument("--report", required=True, type=pathlib.Path)
    args = parser.parse_args()
    binary, root = args.binary.resolve(), args.rootfs.resolve()
    libc = root / "usr/lib/libc.so.6"
    sdl = root / "usr/lib/libSDL2-2.0.so.0.9.0"
    for path in (binary, libc, sdl):
        if not path.is_file():
            raise SystemExit(f"Falta para la verificación: {path}")

    readelf = "arm-linux-gnueabihf-readelf"
    elf_h = run(readelf, "-h", str(binary))
    elf_a = run(readelf, "-A", str(binary))
    elf_l = run(readelf, "-l", str(binary))
    elf_d = run(readelf, "-d", str(binary))
    requested = versions(run(readelf, "--version-info", str(binary)))
    libc_versions = versions(run(readelf, "--version-info", str(libc)))
    sdl_versions = versions(run(readelf, "--version-info", str(sdl)))
    interpreter_match = re.search(r"Requesting program interpreter: ([^]]+)", elf_l)
    interpreter = interpreter_match.group(1) if interpreter_match else "(missing)"
    needed = re.findall(r"Shared library: \[([^]]+)\]", elf_d)
    if "ld-linux-armhf.so.3" in needed:
        needed.remove("ld-linux-armhf.so.3")
    unsupported = sorted(requested - libc_versions)

    checks = {
        "ELF clase/máquina: ARM ELF32": "ELF32" in elf_h and "ARM" in elf_h,
        "ABI EABI hard-float VFP": "hard-float ABI" in elf_h and "Tag_ABI_VFP_args: VFP registers" in elf_a,
        "CPU mínimo ARMv7-A/Cortex-A7": "Tag_CPU_arch: v7" in elf_a,
        "Cargador /usr/lib/ld-linux-armhf.so.3": interpreter == "/usr/lib/ld-linux-armhf.so.3",
        "Dependencias SDL2/libc presentes": "libSDL2-2.0.so.0" in needed and "libc.so.6" in needed,
        "Versiones GLIBC disponibles en libc del rootfs": not unsupported,
        "El cargador del rootfs existe": (root / interpreter.lstrip("/")).is_file(),
    }
    file_info = run("file", str(binary)).strip()
    report = [
        "Hola Mundo Tekko — verificación ELF",
        f"Ejecutable: {binary}",
        f"Rootfs: {root}",
        f"file: {file_info}",
        f"Interpreter: {interpreter}",
        "DT_NEEDED: " + ", ".join(needed),
        "GLIBC requeridas: " + (", ".join("GLIBC_" + ".".join(map(str, v)) for v in sorted(requested)) or "ninguna"),
        "GLIBC no disponibles: " + (", ".join("GLIBC_" + ".".join(map(str, v)) for v in unsupported) or "ninguna"),
        "",
        "Pruebas:",
    ]
    report.extend(f"{'OK' if ok else 'FALLO'} — {name}" for name, ok in checks.items())
    args.report.write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
