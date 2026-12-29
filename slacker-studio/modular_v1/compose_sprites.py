#!/usr/bin/env python3
"""Compositor modular a partir de receta JSON para Slacker U.

Lee recipes/hombre_base_se_sw.json, ensambla f0..f3 para SE y SW
(sin sombra para auditoria y *_shadow.png para vista previa), y valida:
  1. SE f0 (sin sombra) == hombre_hijo2_base_40x72.png con 0 px diff.
  2. Todos los modulos y frames sin sombra usan solo paleta 42 y alfa binario {0,255}.
  3. Cada frame de SW es exactamente el espejo horizontal (x -> W-1-x) de SE.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
MOD_ROOT = ROOT / "modular_v1"
MODULES_DIR = MOD_ROOT / "modules"
RECIPE_PATH = MOD_ROOT / "recipes" / "hombre_base_se_sw.json"
PALETTE_HEX_FILE = ROOT / "fase0_base" / "slacker_u_paleta_42.hex"


def load_palette() -> set[Tuple[int, int, int]]:
    pal: set[Tuple[int, int, int]] = set()
    for line in PALETTE_HEX_FILE.read_text(encoding="utf-8").splitlines():
        s = line.strip().lstrip("#")
        if len(s) == 6:
            pal.add((int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)))
    return pal


def compose_frame(
    layers: List[dict],
    size: Tuple[int, int],
    include_shadow: bool,
    cache: Dict[str, Image.Image],
) -> Image.Image:
    w, h = size
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for entry in layers:
        rel = entry["module"]
        is_shadow = "shadow" in rel
        if is_shadow and not include_shadow:
            continue
        if rel not in cache:
            cache[rel] = Image.open(MODULES_DIR / rel).convert("RGBA")
        im = cache[rel]
        if entry.get("flip_x", False):
            im = ImageOps.mirror(im)
        alpha_ov = entry.get("alpha")
        if alpha_ov is not None and alpha_ov < 255:
            r, g, b, a = im.split()
            a = a.point(lambda v: int(round(v * alpha_ov / 255.0)))
            im = Image.merge("RGBA", (r, g, b, a))
        dx = int(entry.get("dx", 0))
        dy = int(entry.get("dy", 0))
        layer_buf = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        layer_buf.paste(im, (dx, dy))
        canvas = Image.alpha_composite(canvas, layer_buf)
    return canvas


def count_diffs(a: Image.Image, b: Image.Image) -> List[Tuple[int, int, tuple, tuple]]:
    diffs = []
    for y in range(a.height):
        for x in range(a.width):
            pa = a.getpixel((x, y))
            pb = b.getpixel((x, y))
            if pa != pb:
                diffs.append((x, y, pa, pb))
    return diffs


def check_strict(im: Image.Image, pal: set[Tuple[int, int, int]], label: str) -> None:
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = im.getpixel((x, y))
            if a not in (0, 255):
                raise AssertionError(f"{label}: alfa no binario {a} en ({x},{y})")
            if a == 255 and (r, g, b) not in pal:
                raise AssertionError(f"{label}: color fuera de paleta {(r,g,b)} en ({x},{y})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Compositor modular de Slacker U.")
    parser.add_argument(
        "--character",
        choices=("hombre_base", "mujer_base"),
        default="hombre_base",
        help="Personaje modular a ensamblar (default: hombre_base).",
    )
    parser.add_argument(
        "--recipe",
        choices=("se_sw", "ne_nw"),
        default="se_sw",
        help="Par diagonal a ensamblar (default: se_sw).",
    )
    parser.add_argument(
        "--allow-ref-diff",
        action="store_true",
        help="Permite diferencias entre SE f0 y la imagen de referencia HIJO 2.",
    )
    args = parser.parse_args()

    recipe_path = MOD_ROOT / "recipes" / f"{args.character}_{args.recipe}.json"
    if args.recipe == "ne_nw":
        primary_dir, mirror_dir = "NE", "NW"
    else:
        primary_dir, mirror_dir = "SE", "SW"

    recipe = json.loads(recipe_path.read_text(encoding="utf-8"))
    pal = load_palette()
    w, h = recipe["canvas"]
    char_id = recipe["character"]
    cache: Dict[str, Image.Image] = {}

    assembled: Dict[str, Dict[str, Image.Image]] = {primary_dir: {}, mirror_dir: {}}

    for direction in (primary_dir, mirror_dir):
        out_dir = MOD_ROOT / "assembled" / char_id / direction.lower()
        out_dir.mkdir(parents=True, exist_ok=True)
        for fname, layers in recipe["frames"][direction].items():
            body = compose_frame(layers, (w, h), include_shadow=False, cache=cache)
            check_strict(body, pal, f"{direction}/{fname}")
            body.save(out_dir / f"{fname}.png")
            assembled[direction][fname] = body

            with_sh = compose_frame(layers, (w, h), include_shadow=True, cache=cache)
            with_sh.save(out_dir / f"{fname}_shadow.png")

    # 1. Validacion exacta SE f0 vs referencia HIJO 2 (solo para se_sw)
    if args.recipe == "se_sw":
        ref = Image.open(ROOT / recipe["source_ref"]).convert("RGBA")
        diffs_f0 = count_diffs(assembled["SE"]["f0"], ref)
        if diffs_f0 and args.allow_ref_diff:
            print(
                f"[CHECK] SE f0 vs HIJO 2 ref: {len(diffs_f0)} px diff "
                "(permitido por --allow-ref-diff)"
            )
        else:
            print(f"[CHECK] SE f0 vs HIJO 2 ref: {len(diffs_f0)} px diff")
            if diffs_f0:
                for d in diffs_f0[:20]:
                    print("  DIFF:", d)
                raise SystemExit(1)

    # 2. Validacion espejo exacto mirror_dir vs mirror(primary_dir)
    for fname in recipe["frames"][primary_dir].keys():
        expected_mirror = ImageOps.mirror(assembled[primary_dir][fname])
        d_mir = count_diffs(assembled[mirror_dir][fname], expected_mirror)
        print(f"[CHECK] {mirror_dir} {fname} vs mirror({primary_dir} {fname}): {len(d_mir)} px diff")
        if d_mir:
            raise SystemExit(1)

    # 3. Validar todos los modulos usados
    for rel, mod in sorted(cache.items()):
        check_strict(mod, pal, f"module:{rel}")
    print(f"[CHECK] {len(cache)} modulos unicos verificados (paleta 42, alfa binario).")
    print(f"[OK] Ensamblado {primary_dir} y {mirror_dir} completado.")


if __name__ == "__main__":
    main()
