#!/usr/bin/env python3
"""Exporta los protagonistas modulares (40x72), bustos (96x112) y minis (12x14)
al paquete compacto sin dependencias externas:
  ../slacker-u/slacker_u/data/modular_chars.json

Tambien genera una lamina de verificacion visual de zonas para bustos y minis:
  validation/test_bust_mini_zones.png
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import subprocess
import sys
import zlib
from collections import deque
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image

MOD_ROOT = Path(__file__).resolve().parent
if str(MOD_ROOT) not in sys.path:
    sys.path.insert(0, str(MOD_ROOT))

import char_history  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FASE0_DIR = ROOT / "fase0_base"
MODULES_DIR = MOD_ROOT / "modules"
FURNITURE_DIR = MOD_ROOT / "furniture"
RECIPES_DIR = MOD_ROOT / "recipes"
FURNITURE_CATALOG_PATH = RECIPES_DIR / "furniture_catalog.json"
ASSEMBLED_DIR = MOD_ROOT / "assembled"
PALETTE_HEX_FILE = FASE0_DIR / "slacker_u_paleta_42.hex"
OUT_JSON = ROOT.parent / "slacker-u" / "slacker_u" / "data" / "modular_chars.json"
OUT_CHECK_PNG = MOD_ROOT / "validation" / "test_bust_mini_zones.png"

# Zonas semanticas de recoloreo para bustos y minis:
# 0 = fixed (outline, ojos, brillos, labios/rubor)
# 1 = skin
# 2 = hair
# 3 = top (chamarra)
# 4 = inner_shirt (camiseta interior)
# 5 = bottom (pantalon / falda)
# 6 = shoes (tenis)
ZONE_FIXED = 0
ZONE_SKIN = 1
ZONE_HAIR = 2
ZONE_TOP = 3
ZONE_INNER = 4
ZONE_BOTTOM = 5
ZONE_SHOES = 6


def load_palette() -> List[Tuple[int, int, int]]:
    colors: List[Tuple[int, int, int]] = []
    for line in PALETTE_HEX_FILE.read_text(encoding="utf-8").splitlines():
        s = line.strip().lstrip("#")
        if len(s) == 6:
            colors.append((int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)))
    if len(colors) != 42:
        raise ValueError(f"Se esperaban 42 colores, se leyeron {len(colors)}")
    return colors


def encode_bytes_z(raw: bytes) -> str:
    return base64.b64encode(zlib.compress(raw, level=9)).decode("ascii")


def encode_module_image(path: Path, pal_map: Dict[Tuple[int, int, int], int], is_shadow: bool) -> Dict:
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    out = bytearray(w * h)
    for y in range(h):
        for x in range(w):
            r, g, b, a = im.getpixel((x, y))
            if a == 0:
                continue
            if is_shadow:
                out[y * w + x] = 1
                continue
            if a != 255:
                raise ValueError(f"{path}: alfa no binario {a} en ({x},{y})")
            idx = pal_map.get((r, g, b))
            if idx is None:
                raise ValueError(f"{path}: color fuera de paleta {(r, g, b)} en ({x},{y})")
            out[y * w + x] = idx + 1  # 1..42
    return {"w": w, "h": h, "z": encode_bytes_z(bytes(out))}


def image_to_grid(path: Path, pal_map: Dict[Tuple[int, int, int], int]) -> Tuple[int, int, List[List[int]]]:
    """Devuelve (w, h, grid) con -1 para transparente y 0..41 para indice de paleta."""
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    grid: List[List[int]] = []
    for y in range(h):
        row: List[int] = []
        for x in range(w):
            r, g, b, a = im.getpixel((x, y))
            if a == 0:
                row.append(-1)
            else:
                if a != 255:
                    raise ValueError(f"{path}: alfa no binario {a} en ({x},{y})")
                idx = pal_map.get((r, g, b))
                if idx is None:
                    raise ValueError(f"{path}: color fuera de paleta {(r, g, b)} en ({x},{y})")
                row.append(idx)
        grid.append(row)
    return w, h, grid


def classify_hombre_bust(w: int, h: int, grid: List[List[int]]) -> bytearray:
    zones = bytearray(w * h)
    # 1. Asignacion base por indice de color y banda vertical
    for y in range(h):
        for x in range(w):
            c = grid[y][x]
            if c < 0:
                continue
            pos = y * w + x
            if c == 0:
                zones[pos] = ZONE_FIXED
            elif 48 <= x <= 55 and 49 <= y <= 54 and c in (9, 10, 40, 41):
                # Ojo izquierdo fijo (iris/esclerotica/brillo)
                zones[pos] = ZONE_FIXED
            elif 63 <= x <= 71 and 49 <= y <= 54 and c in (9, 10, 40, 41):
                # Ojo derecho fijo (iris/esclerotica/brillo)
                zones[pos] = ZONE_FIXED
            elif c in (16, 17, 18, 19):
                zones[pos] = ZONE_TOP
            elif c in (40, 41, 32) and y >= 82:
                zones[pos] = ZONE_INNER
            elif c in (40, 41) and y < 70:
                # Esclerotica y brillo de ojo
                zones[pos] = ZONE_FIXED
            elif c in (9, 10):
                # Cabello y cejas (sincronizados con pelo)
                zones[pos] = ZONE_HAIR
            elif c in (11, 12, 13, 14):
                if y >= 95 and x >= 67:
                    zones[pos] = ZONE_TOP
                else:
                    zones[pos] = ZONE_SKIN
            else:
                zones[pos] = ZONE_FIXED

    # 2. Refinar indice 11 tocando cabello superior (y < 46) -> cabello
    # (sin tocar contorno facial inferior/oreja/cuello)
    for y in range(min(h, 46)):
        for x in range(w):
            if grid[y][x] != 11:
                continue
            hair_nb = 0
            skin_nb = 0
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h:
                    nc = grid[ny][nx]
                    if nc in (9, 10):
                        hair_nb += 1
                    elif nc in (12, 13, 14):
                        skin_nb += 1
            if hair_nb > 0 and hair_nb >= skin_nb:
                zones[y * w + x] = ZONE_HAIR
    return zones


def classify_mujer_bust(w: int, h: int, grid: List[List[int]]) -> bytearray:
    zones = bytearray(w * h)
    # Flood-fill de la chamarra desde la base (y >= 88, idx en 3, 6)
    is_jacket = [[False] * w for _ in range(h)]
    q: deque[Tuple[int, int]] = deque()
    for y in range(86, h):
        for x in range(w):
            if grid[y][x] in (3, 6):
                is_jacket[y][x] = True
                q.append((x, y))
    while q:
        x, y = q.popleft()
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 70 <= ny < h and not is_jacket[ny][nx]:
                nc = grid[ny][nx]
                if nc in (2, 3, 6, 37) or (ny >= 84 and nc == 5):
                    is_jacket[ny][nx] = True
                    q.append((nx, ny))

    for y in range(h):
        for x in range(w):
            c = grid[y][x]
            if c < 0:
                continue
            pos = y * w + x
            if c == 0:
                zones[pos] = ZONE_FIXED
            elif 23 <= x <= 31 and 39 <= y <= 46 and c in (5, 9, 10, 40, 41):
                # Ojo izquierdo fijo (iris/esclerotica/brillo)
                zones[pos] = ZONE_FIXED
            elif 41 <= x <= 50 and 39 <= y <= 46 and c in (5, 9, 10, 40, 41):
                # Ojo derecho fijo (iris/esclerotica/brillo)
                zones[pos] = ZONE_FIXED
            elif is_jacket[y][x]:
                zones[pos] = ZONE_TOP
            elif y >= 84 and c in (41, 33, 40):
                zones[pos] = ZONE_INNER
            elif y < 68 and c in (40, 41):
                # Esclerotica y brillo de ojo
                zones[pos] = ZONE_FIXED
            elif y < 68 and c in (37, 38):
                # Rubor y labios
                zones[pos] = ZONE_FIXED
            elif c in (2, 5, 9, 10, 11, 12):
                zones[pos] = ZONE_HAIR
            elif c in (39, 38, 13, 14):
                # Nota: en y>=84, 13/14 aislados pegados a chamarra son sombra de chamarra
                if y >= 92 and (x < 22 or x > 56):
                    zones[pos] = ZONE_TOP
                elif c in (13, 14) and y < 78 and (x < 24 or x > 56):
                    zones[pos] = ZONE_HAIR
                else:
                    zones[pos] = ZONE_SKIN
            else:
                zones[pos] = ZONE_FIXED

    # Limpieza: si un pixel 13/14 esta rodeado de chamarra en y >= 80 -> chamarra
    for y in range(78, h):
        for x in range(w):
            if grid[y][x] in (13, 14) and zones[y * w + x] == ZONE_SKIN:
                j_nb = 0
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and is_jacket[ny][nx]:
                        j_nb += 1
                if j_nb >= 2:
                    zones[y * w + x] = ZONE_TOP

    # En la parte superior de los ojos/cejas de mujer (y=36..58, x=20..56),
    # asegurar que los pixeles 39/40 de esclerotica no se confundan y 41 quede fijo.
    return zones


def classify_hombre_mini(w: int, h: int, grid: List[List[int]]) -> bytearray:
    zones = bytearray(w * h)
    for y in range(h):
        for x in range(w):
            c = grid[y][x]
            if c < 0:
                continue
            pos = y * w + x
            if c in (0, 1):
                zones[pos] = ZONE_FIXED
            elif y <= 3 and c in (9, 10, 11):
                zones[pos] = ZONE_HAIR
            elif 4 <= y <= 6 and c == 14:
                zones[pos] = ZONE_SKIN
            elif 7 <= y <= 9 and c == 18:
                zones[pos] = ZONE_TOP
            elif 7 <= y <= 9 and c == 40:
                zones[pos] = ZONE_INNER
            elif 10 <= y <= 11 and c == 26:
                zones[pos] = ZONE_BOTTOM
            elif y == 12 and c == 41:
                zones[pos] = ZONE_SHOES
            else:
                zones[pos] = ZONE_FIXED
    return zones


def classify_mujer_mini(w: int, h: int, grid: List[List[int]]) -> bytearray:
    zones = bytearray(w * h)
    for y in range(h):
        for x in range(w):
            c = grid[y][x]
            if c < 0:
                continue
            pos = y * w + x
            if c in (0, 1):
                zones[pos] = ZONE_FIXED
            elif y <= 6 and c in (2, 5):
                zones[pos] = ZONE_HAIR
            elif 3 <= y <= 6 and c == 40:
                zones[pos] = ZONE_SKIN
            elif 7 <= y <= 8 and c == 6:
                zones[pos] = ZONE_TOP
            elif 7 <= y <= 8 and c == 41:
                zones[pos] = ZONE_INNER
            elif 9 <= y <= 10 and c in (25, 30):
                zones[pos] = ZONE_BOTTOM
            elif y == 11 and c == 40:
                zones[pos] = ZONE_SKIN
            elif y == 12 and c in (37, 41):
                zones[pos] = ZONE_SHOES
            else:
                zones[pos] = ZONE_FIXED
    return zones


def classify_fixed(w: int, h: int, grid: List[List[int]]) -> bytearray:
    """Todas las zonas fijas (0 px recolor) para bustos artesanales de NPC."""
    return bytearray(w * h)


def encode_zoned_asset(path: Path, pal_map: Dict[Tuple[int, int, int], int], classifier) -> Dict:
    w, h, grid = image_to_grid(path, pal_map)
    idx_bytes = bytearray(w * h)
    for y in range(h):
        for x in range(w):
            c = grid[y][x]
            if c >= 0:
                idx_bytes[y * w + x] = c + 1
    zones = classifier(w, h, grid)
    return {
        "w": w,
        "h": h,
        "z": encode_bytes_z(bytes(idx_bytes)),
        "zones": encode_bytes_z(bytes(zones)),
    }


def render_zone_check_sheet(pal: List[Tuple[int, int, int]], busts: dict, minis: dict) -> None:
    """Genera lamina de auditoria visual: original + mapa de zonas + 3 recoloreos de prueba."""
    from PIL import ImageDraw

    zone_colors = {
        ZONE_FIXED: (30, 32, 42, 255),
        ZONE_SKIN: (255, 210, 140, 255),
        ZONE_HAIR: (220, 70, 200, 255),
        ZONE_TOP: (50, 200, 90, 255),
        ZONE_INNER: (240, 240, 255, 255),
        ZONE_BOTTOM: (60, 130, 240, 255),
        ZONE_SHOES: (255, 110, 80, 255),
    }

    # Test recolor maps (simple index remaps to stress-test bleeding)
    test_presets = [
        ("ORIGINAL", None),
        ("ZONES", "zones"),
        ("OSC+AZUL+MOR", {"skin": {40: 12, 39: 11, 38: 10, 14: 12, 13: 11, 12: 10, 11: 9, 5: 9},
                          "hair": {12: 28, 11: 27, 10: 26, 9: 25, 5: 26, 2: 25},
                          "top": {19: 36, 18: 31, 17: 30, 16: 25, 6: 31, 3: 30, 2: 25, 37: 36},
                          "bottom": {26: 10, 25: 9, 30: 10},
                          "shoes": {41: 8, 37: 6}}),
        ("TRIG+RUB+ROJ", {"skin": {40: 14, 39: 13, 38: 12, 14: 13, 13: 12, 12: 11, 11: 10, 5: 10},
                          "hair": {12: 15, 11: 14, 10: 13, 9: 12, 5: 13, 2: 11},
                          "top": {19: 8, 18: 4, 17: 3, 16: 2, 6: 4, 3: 3, 2: 2, 37: 37},
                          "bottom": {26: 2, 25: 1, 30: 2},
                          "shoes": {41: 29, 37: 27}}),
    ]

    def decode(entry):
        idx_raw = zlib.decompress(base64.b64decode(entry["z"]))
        z_raw = zlib.decompress(base64.b64decode(entry["zones"]))
        return entry["w"], entry["h"], idx_raw, z_raw

    def make_im(entry, mode):
        w, h, idx_raw, z_raw = decode(entry)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        px = im.load()
        for y in range(h):
            for x in range(w):
                pos = y * w + x
                v = idx_raw[pos]
                if v == 0:
                    continue
                ci = v - 1
                z = z_raw[pos]
                if mode == "zones":
                    px[x, y] = zone_colors[z]
                elif mode is None:
                    r, g, b = pal[ci]
                    px[x, y] = (r, g, b, 255)
                else:
                    if z == ZONE_SKIN and ci in mode["skin"]:
                        ci = mode["skin"][ci]
                    elif z == ZONE_HAIR and ci in mode["hair"]:
                        ci = mode["hair"][ci]
                    elif z == ZONE_TOP and ci in mode["top"]:
                        ci = mode["top"][ci]
                    elif z == ZONE_BOTTOM and ci in mode["bottom"]:
                        ci = mode["bottom"][ci]
                    elif z == ZONE_SHOES and ci in mode["shoes"]:
                        ci = mode["shoes"][ci]
                    r, g, b = pal[ci]
                    px[x, y] = (r, g, b, 255)
        return im

    cell_w = 128
    sheet = Image.new("RGBA", (cell_w * 4 + 40, 380), (26, 32, 46, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((16, 8), "SLACKER U - AUDITORIA ZONAS BUSTOS (96x112) Y MINIS (12x14)", fill=(248, 204, 72, 255))

    for col_i, (label, mode) in enumerate(test_presets):
        cx = 20 + col_i * cell_w
        draw.text((cx + 8, 28), label, fill=(220, 230, 245, 255))
        # Hombre bust
        hb = make_im(busts["hombre_base"], mode)
        sheet.alpha_composite(hb, (cx + 10, 48))
        # Hombre mini 3x
        hm = make_im(minis["hombre_base"], mode).resize((36, 42), Image.NEAREST)
        sheet.alpha_composite(hm, (cx + 40, 166))
        # Mujer bust
        mb = make_im(busts["mujer_base"], mode)
        sheet.alpha_composite(mb, (cx + 10, 214))
        # Mujer mini 3x
        mm = make_im(minis["mujer_base"], mode).resize((36, 42), Image.NEAREST)
        sheet.alpha_composite(mm, (cx + 40, 330))

    OUT_CHECK_PNG.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT_CHECK_PNG)
    print(f"[CHECK] Lamina zonas guardada en: {OUT_CHECK_PNG}")


def _maybe_recompose_bases() -> List[str]:
    """Re-ensambla assembled/<ch>/<dir> si algun PNG base es mas nuevo que f0.png."""
    recomposed: List[str] = []
    for ch in ("hombre_base", "mujer_base"):
        for rk, d_low in (("se_sw", "se"), ("ne_nw", "ne")):
            ref_out = ASSEMBLED_DIR / ch / d_low / "f0.png"
            out_mtime = ref_out.stat().st_mtime if ref_out.is_file() else -1.0
            newest_src = -1.0
            for sub in (d_low, "shared"):
                sdir = MODULES_DIR / ch / sub
                if sdir.is_dir():
                    for p in sdir.glob("*.png"):
                        newest_src = max(newest_src, p.stat().st_mtime)
            recipe_file = RECIPES_DIR / f"{ch}_{rk}.json"
            if recipe_file.is_file():
                newest_src = max(newest_src, recipe_file.stat().st_mtime)
            if newest_src > out_mtime:
                cmd = [
                    sys.executable,
                    str(MOD_ROOT / "compose_sprites.py"),
                    "--character",
                    ch,
                    "--recipe",
                    rk,
                ]
                if rk == "se_sw":
                    cmd.append("--allow-ref-diff")
                res = subprocess.run(cmd, cwd=str(MOD_ROOT), capture_output=True, text=True)
                if res.returncode != 0:
                    raise RuntimeError(
                        f"Error en compose_sprites ({ch}/{rk}): {res.stderr or res.stdout}"
                    )
                recomposed.append(f"{ch}/{rk}")
    return recomposed


def parse_args(argv: List[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Publica personajes modulares al juego con respaldo, limpieza e historico."
    )
    parser.add_argument("--source", default="export", help="Origen para el registro historico (cli, studio, auto_launch...).")
    parser.add_argument("--note", default="", help="Nota opcional para el historico si hay cambios.")
    parser.add_argument("--no-recompose", action="store_true", help="Omite auto-recompose de bases.")
    parser.add_argument("--no-validation", action="store_true", help="Omite regeneracion de hojas/capturas de validacion.")
    parser.add_argument("--no-ingame-shots", action="store_true", help="Regenera hojas pero omite capturas headless del juego.")
    parser.add_argument("--force-validation", action="store_true", help="Regenera validacion de todos los NPCs modulares.")
    parser.add_argument("--rollback", action="store_true", help="Restaura backups/latest_prev_game/modular_chars.json al juego.")
    return parser.parse_args(argv)


def main(argv: List[str] | None = None) -> None:
    args = parse_args(argv)

    if args.rollback:
        info = char_history.rollback_previous_game_pack()
        print(
            f"[ROLLBACK] Restaurado {info['target']} ({info['size_bytes'] / 1024:.1f} KB) "
            f"desde {info['restored_from']}"
        )
        if info["purged"]:
            print(f"[CLEAN] Eliminados residuos en juego: {', '.join(info['purged'])}")
        return

    if not args.no_recompose:
        recomposed = _maybe_recompose_bases()
        if recomposed:
            print(f"[RECOMPOSE] Bases actualizadas: {', '.join(recomposed)}")

    pal = load_palette()
    pal_map = {c: i for i, c in enumerate(pal)}

    recipes_out: Dict[str, Dict[str, dict]] = {}
    used_modules: set[str] = set()

    for ch in ("hombre_base", "mujer_base"):
        recipes_out[ch] = {}
        for rk in ("se_sw", "ne_nw"):
            rpath = RECIPES_DIR / f"{ch}_{rk}.json"
            data = json.loads(rpath.read_text(encoding="utf-8"))
            for d_name, frames in data["frames"].items():
                recipes_out[ch][d_name] = frames
                for _, layers in frames.items():
                    for entry in layers:
                        used_modules.add(entry["module"])

    modules_out: Dict[str, dict] = {}
    for ch in ("hombre_base", "mujer_base"):
        var_root = MODULES_DIR / ch / "variants"
        if var_root.is_dir():
            for p in sorted(var_root.rglob("*.png")):
                rel_parts = p.relative_to(MODULES_DIR).parts
                if "busts" in rel_parts:
                    continue
                used_modules.add("/".join(rel_parts))

    for rel in sorted(used_modules):
        mpath = MODULES_DIR / rel
        if not mpath.is_file():
            raise FileNotFoundError(f"Modulo faltante: {mpath}")
        is_shadow = "shadow" in rel
        modules_out[rel] = encode_module_image(mpath, pal_map, is_shadow=is_shadow)

    busts_out = {
        "hombre_base": encode_zoned_asset(
            FASE0_DIR / "hombre_base_busto_96x112.png", pal_map, classify_hombre_bust
        ),
        "mujer_base": encode_zoned_asset(
            FASE0_DIR / "mujer_base_busto_96x112.png", pal_map, classify_mujer_bust
        ),
    }
    for ch in ("hombre_base", "mujer_base"):
        busts_dir = MODULES_DIR / ch / "variants" / "busts"
        if busts_dir.is_dir():
            for bp in sorted(busts_dir.glob("*_busto_96x112.png")):
                key = bp.stem.removesuffix("_busto_96x112")
                if key:
                    busts_out[key] = encode_zoned_asset(bp, pal_map, classify_fixed)
    minis_out = {
        "hombre_base": encode_zoned_asset(
            FASE0_DIR / "hombre_base_mini_12x14.png", pal_map, classify_hombre_mini
        ),
        "mujer_base": encode_zoned_asset(
            FASE0_DIR / "mujer_base_mini_12x14.png", pal_map, classify_mujer_mini
        ),
    }

    portrait_crops_path = RECIPES_DIR / "portrait_crops.json"
    portrait_crops: Dict[str, list] = {}
    if portrait_crops_path.is_file():
        portrait_crops = json.loads(portrait_crops_path.read_text(encoding="utf-8"))

    wardrobe_catalog_path = RECIPES_DIR / "wardrobe_catalog.json"
    wardrobe_catalog: Dict = {}
    if wardrobe_catalog_path.is_file():
        wardrobe_catalog = json.loads(wardrobe_catalog_path.read_text(encoding="utf-8"))

    furniture_out: Dict[str, dict] = {}
    furn_meta_map: Dict[str, dict] = {}
    if FURNITURE_CATALOG_PATH.is_file():
        raw_fc = json.loads(FURNITURE_CATALOG_PATH.read_text(encoding="utf-8"))
        if isinstance(raw_fc, dict) and isinstance(raw_fc.get("items"), dict):
            furn_meta_map = raw_fc["items"]
    if FURNITURE_DIR.is_dir():
        for fp in sorted(FURNITURE_DIR.glob("*.png")):
            fid = fp.stem
            enc = encode_module_image(fp, pal_map, is_shadow=False)
            meta = furn_meta_map.get(fid, {}) if isinstance(furn_meta_map.get(fid), dict) else {}
            raw_anchor = meta.get("anchor")
            if isinstance(raw_anchor, list) and len(raw_anchor) == 2:
                anchor = [int(raw_anchor[0]), int(raw_anchor[1])]
            else:
                anchor = [enc["w"] // 2, int(enc["h"] * 0.72)]
            enc["anchor"] = anchor
            fsh = meta.get("floor_shadow")
            if isinstance(fsh, list) and len(fsh) == 4:
                enc["floor_shadow"] = [int(v) for v in fsh]
            furniture_out[fid] = enc

    payload = {
        "version": 1,
        "palette": [list(c) for c in pal],
        "canvas": [40, 72],
        "anchor": [20, 68],
        "recipes": recipes_out,
        "modules": modules_out,
        "busts": busts_out,
        "minis": minis_out,
        "portrait_crops": portrait_crops,
        "wardrobe_catalog": wardrobe_catalog,
        "furniture": furniture_out,
    }

    text = json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
    raw_bytes = text.encode("utf-8")

    # 1. Respaldar version anterior fuera del juego antes de reemplazarla
    bkp = char_history.backup_previous_game_pack(raw_bytes)
    if bkp["backed_up"]:
        print(f"[BACKUP] Version anterior guardada en: {bkp['path']}")

    # 2. Reemplazo atomico del archivo activo y limpieza de residuos en el juego
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    tmp_json = OUT_JSON.with_suffix(".json.tmp")
    tmp_json.write_bytes(raw_bytes)
    os.replace(tmp_json, OUT_JSON)
    purged = char_history.purge_stale_game_char_files()
    if purged:
        print(f"[CLEAN] Residuos eliminados de slacker_u/data/: {', '.join(purged)}")
    else:
        print("[CLEAN] slacker_u/data/ limpio (solo modular_chars.json activo).")

    print(
        f"[OK] Exportado {OUT_JSON} ({len(raw_bytes) / 1024:.1f} KB, "
        f"{len(modules_out)} modulos, {len(busts_out)} bustos, {len(minis_out)} minis, {len(furniture_out)} muebles)"
    )

    # 3. Registro historico incremental de evolucion
    hist = char_history.record_evolution(source=args.source, note=args.note)
    if hist["bumped"]:
        parts = [f"{cid}={entry['label']}" for cid, entry in sorted(hist["bumped"].items())]
        print(f"[HIST] Nuevas versiones registradas: {', '.join(parts)}")
    else:
        print(f"[HIST] Sin cambios visuales ({', '.join(hist['unchanged'])}); no se duplicaron versiones.")

    # 4. Regeneracion limpia de validacion visual (fuera del juego)
    if not args.no_validation:
        render_zone_check_sheet(pal, busts_out, minis_out)
        if args.force_validation:
            targets = [c["id"] for c in char_history.discover_modular_characters() if c["is_npc"]]
        else:
            targets = [cid for cid in sorted(hist["bumped"].keys()) if cid not in ("hombre_base", "mujer_base")]
        if targets:
            val_res = char_history.refresh_character_validation(
                targets, ingame_shots=not args.no_ingame_shots
            )
            for cid, files in val_res.items():
                print(f"[VAL] {cid}: {len(files)} PNG regenerados ({', '.join(files)})")


if __name__ == "__main__":
    main()
