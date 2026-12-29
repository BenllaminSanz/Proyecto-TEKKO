"""Renderizador modular puro en Python para los protagonistas remasterizados de Slacker U.

Lee slacker_u/data/modular_chars.json (paleta oficial de 42 colores, modulos 40x72,
recetas SE/SW/NE/NW, bustos originales 96x112 y minis 12x14 con mascaras de zona).
Sin dependencias externas (sin PIL en runtime): 100% compatible con TEKKO ONE (ARM32, Py 3.11).
"""
from __future__ import annotations

import base64
import json
import zlib
from pathlib import Path
from typing import Any

from .art_surface import SHADOW_COL, PixelSurface

_DATA_FILE = Path(__file__).resolve().parent / "data" / "modular_chars.json"
_PACK: dict[str, Any] | None = None

# Zonas semanticas de bustos y minis (deben coincidir con export_to_game.py)
_ZONE_FIXED = 0
_ZONE_SKIN = 1
_ZONE_HAIR = 2
_ZONE_TOP = 3
_ZONE_INNER = 4
_ZONE_BOTTOM = 5
_ZONE_SHOES = 6

# Rampas de piel (lightest -> shadow -> deep_occlusion), estrictamente en paleta 42.
# Indice 0: natural original de cada base (0 px diff).
# Indice 1: intercambia calido <-> rosado para que ambos generos tengan ambas pieles claras.
_WARM_SKIN = (40, 14, 13, 12, 11)
_PINK_SKIN = (40, 39, 38, 5, 2)
MODULAR_SKIN_RAMPS: dict[str, tuple[tuple[int, int, int, int, int], ...]] = {
    "hombre_base": (
        _WARM_SKIN,
        _PINK_SKIN,
        (14, 13, 12, 11, 10),   # Trigüeno
        (13, 12, 11, 10, 9),    # Moreno
        (12, 11, 10, 9, 1),     # Oscuro
    ),
    "mujer_base": (
        _PINK_SKIN,
        _WARM_SKIN,
        (14, 13, 12, 11, 10),   # Trigüeno
        (13, 12, 11, 10, 9),    # Moreno
        (12, 11, 10, 9, 1),     # Oscuro
    ),
}

# Rampas de cabello: (hi, light, base, mid, dark, deep)
MODULAR_HAIR_RAMPS: tuple[tuple[int, int, int, int, int, int], ...] = (
    (14, 12, 11, 10, 9, 1),     # 0: Castaño (original)
    (31, 30, 25, 1, 1, 0),      # 1: Negro
    (15, 14, 13, 12, 11, 9),    # 2: Rubio
    (8, 7, 6, 5, 2, 1),         # 3: Pelirrojo
    (28, 28, 27, 26, 25, 1),    # 4: Azul Indie
    (39, 38, 35, 34, 2, 1),     # 5: Rosa Pop
    (20, 19, 18, 17, 16, 0),    # 6: Verde Punk
    (36, 35, 31, 30, 25, 1),    # 7: Morado Emo
    (41, 33, 32, 31, 30, 25),   # 8: Canoso / Gris Plateado
)

# Rampas de chamarra/top: (hi, base, shade, dark)
_GREEN_TOP = (19, 18, 17, 16)
_CORAL_TOP = (37, 6, 3, 2)
MODULAR_TOP_RAMPS: tuple[tuple[int, int, int, int], ...] = (
    _GREEN_TOP,                 # 0: Original (se sobreescribe por base en _resolve_top_ramp)
    (19, 18, 17, 16),           # 1: Verde Campus
    (37, 6, 3, 2),              # 2: Coral Pop
    (28, 27, 26, 25),           # 3: Azul Varsity
    (7, 4, 3, 2),               # 4: Rojo Urbano
    (35, 34, 2, 1),             # 5: Vino Preppy
    (39, 38, 35, 34),           # 6: Rosa Pastel
    (36, 31, 30, 25),           # 7: Morado Retro
    (12, 11, 10, 9),            # 8: Cafe Tweed
    (37, 35, 34, 2),            # 9: Rosa Pop / Fucsia
)

# Rampas de pantalon/falda: (hi, base, shade, dark)
_DENIM_BOT = (31, 26, 25, 1)
_INDIGO_BOT = (34, 30, 25, 1)
MODULAR_BOTTOM_RAMPS: tuple[tuple[int, int, int, int], ...] = (
    _DENIM_BOT,                 # 0: Original (se sobreescribe por base)
    (27, 26, 25, 1),            # 1: Mezclilla Azul
    (34, 30, 25, 1),            # 2: Indigo Oscuro
    (31, 30, 1, 0),             # 3: Negro / Carbon
    (13, 12, 10, 9),            # 4: Khaki / Cafe
    (37, 3, 2, 1),              # 5: Vino / Borgoña
    (11, 10, 9, 1),             # 6: Cafe Oscuro / Tierra
)


def _decode_z(b64_str: str) -> bytes:
    return zlib.decompress(base64.b64decode(b64_str.encode("ascii")))


def _load_pack() -> dict[str, Any]:
    global _PACK
    if _PACK is not None:
        return _PACK
    raw = json.loads(_DATA_FILE.read_text(encoding="utf-8"))
    pal_rgba = [(int(c[0]), int(c[1]), int(c[2]), 255) for c in raw["palette"]]
    modules: dict[str, tuple[int, int, bytes]] = {}
    for rel, entry in raw["modules"].items():
        modules[rel] = (int(entry["w"]), int(entry["h"]), _decode_z(entry["z"]))
    busts: dict[str, tuple[int, int, bytes, bytes]] = {}
    for ch, entry in raw["busts"].items():
        busts[ch] = (
            int(entry["w"]),
            int(entry["h"]),
            _decode_z(entry["z"]),
            _decode_z(entry["zones"]),
        )
    minis: dict[str, tuple[int, int, bytes, bytes]] = {}
    for ch, entry in raw["minis"].items():
        minis[ch] = (
            int(entry["w"]),
            int(entry["h"]),
            _decode_z(entry["z"]),
            _decode_z(entry["zones"]),
        )
    furniture: dict[str, tuple[int, int, bytes, tuple[int, int], tuple[int, int, int, int] | None]] = {}
    for fid, entry in raw.get("furniture", {}).items():
        anc = entry.get("anchor", [int(entry["w"]) // 2, int(entry["h"]) // 2])
        fsh_raw = entry.get("floor_shadow")
        fsh = (
            (int(fsh_raw[0]), int(fsh_raw[1]), int(fsh_raw[2]), int(fsh_raw[3]))
            if isinstance(fsh_raw, list) and len(fsh_raw) == 4
            else None
        )
        furniture[str(fid)] = (
            int(entry["w"]),
            int(entry["h"]),
            _decode_z(entry["z"]),
            (int(anc[0]), int(anc[1])),
            fsh,
        )
    _PACK = {
        "palette": pal_rgba,
        "canvas": (int(raw["canvas"][0]), int(raw["canvas"][1])),
        "anchor": (int(raw["anchor"][0]), int(raw["anchor"][1])),
        "recipes": raw["recipes"],
        "modules": modules,
        "busts": busts,
        "minis": minis,
        "portrait_crops": dict(raw.get("portrait_crops", {})),
        "wardrobe_catalog": dict(raw.get("wardrobe_catalog", {})),
        "furniture": furniture,
    }
    return _PACK


def build_modular_furniture_sprite(kind: str) -> tuple[PixelSurface, int, int] | None:
    """Devuelve (PixelSurface, ax, ay) desde modular_chars.json si el mueble fue remasterizado."""
    pack = _load_pack()
    entry = pack.get("furniture", {}).get(kind)
    if entry is None:
        return None
    w, h, data, (ax, ay), fsh = entry
    pal = pack["palette"]
    surf = PixelSurface(w, h)
    if fsh is not None:
        rx, ry, sdx, sdy = fsh
        surf.fill_ellipse(ax + sdx, ay + sdy, rx, ry, SHADOW_COL)
    buf = surf.buf
    for i, v in enumerate(data):
        if v == 0:
            continue
        r, g, b, _a = pal[v - 1]
        bi = i * 4
        buf[bi] = r
        buf[bi + 1] = g
        buf[bi + 2] = b
        buf[bi + 3] = 255
    return surf, ax, ay


def reload_pack() -> dict[str, Any]:
    """Limpia la cache interna y recarga modular_chars.json desde disco."""
    global _PACK
    _PACK = None
    return _load_pack()


def get_wardrobe_catalog() -> dict[str, Any]:
    """Devuelve el catalogo de ropa y accesorios empaquetado en modular_chars.json."""
    return dict(_load_pack().get("wardrobe_catalog", {}))


def list_player_components(base: str, category: str | None = None) -> list[dict[str, Any]]:
    """Lista los componentes habilitados para el jugador en la base (y categoria opcional)."""
    cat_data = get_wardrobe_catalog()
    comps = cat_data.get("components", {})
    out: list[dict[str, Any]] = []
    if not isinstance(comps, dict):
        return out
    prefix = f"{base}:"
    for key, meta in sorted(comps.items()):
        if not isinstance(meta, dict) or not str(key).startswith(prefix):
            continue
        if not meta.get("player_enabled", False):
            continue
        parts = str(key).split(":")
        if len(parts) != 3:
            continue
        _b, cat, slug = parts
        if category is not None and cat != category:
            continue
        entry = dict(meta)
        entry["key"] = str(key)
        entry["base"] = _b
        entry["category"] = cat
        entry["slug"] = slug
        out.append(entry)
    return out


def _clamp_idx(val: Any, count: int) -> int:
    try:
        i = int(val)
    except (TypeError, ValueError):
        return 0
    return max(0, min(count - 1, i))


def _resolve_params(appearance: dict[str, Any]) -> tuple[str, int, str, int, int, int, int]:
    base = str(appearance.get("modular_base", "hombre_base"))
    if base not in ("hombre_base", "mujer_base"):
        base = "mujer_base" if str(appearance.get("gender", "hombre")) == "mujer" else "hombre_base"
    skin_idx = _clamp_idx(appearance.get("skin_idx", 0), len(MODULAR_SKIN_RAMPS[base]))
    hair_style = str(appearance.get("hair_style", "bob" if base == "mujer_base" else "messy"))
    if hair_style not in ("messy", "bob", "spiky", "beanie", "ponytail", "hippie", "professor", "bun"):
        dyn_cand = f"{base}/variants/hair_{hair_style}/se/se_hair.png"
        if dyn_cand not in _load_pack()["modules"]:
            hair_style = "bob" if base == "mujer_base" else "messy"
    hair_color_idx = _clamp_idx(appearance.get("hair_color_idx", 0), len(MODULAR_HAIR_RAMPS))
    top_color_idx = _clamp_idx(appearance.get("top_color_idx", 0), len(MODULAR_TOP_RAMPS))
    bottom_color_idx = _clamp_idx(appearance.get("bottom_color_idx", 0), len(MODULAR_BOTTOM_RAMPS))
    if "accessory_idx" in appearance:
        acc_idx = _clamp_idx(appearance.get("accessory_idx", 0), 3)
    else:
        acc_idx = 1 if appearance.get("glasses", False) else 0
    return base, skin_idx, hair_style, hair_color_idx, top_color_idx, bottom_color_idx, acc_idx


def _resolve_variant_params(appearance: dict[str, Any]) -> tuple[str, str, str, str, str, str | None]:
    torso_style = str(appearance.get("torso_style", "default"))
    arm_style = str(appearance.get("arm_style", "rolled" if torso_style == "apron" else "default"))
    bottom_style = str(appearance.get("bottom_style", "default"))
    shoe_style = str(appearance.get("shoe_style", "default"))
    facial_hair = str(appearance.get("facial_hair", "none"))
    bust_raw = appearance.get("bust_id")
    bust_id = str(bust_raw) if bust_raw else None
    return torso_style, arm_style, bottom_style, shoe_style, facial_hair, bust_id


def _resolve_variant_rel(
    rel: str,
    role: str,
    target_base: str,
    d_low: str,
    torso_style: str,
    arm_style: str,
    bottom_style: str,
    shoe_style: str,
) -> str:
    style_map = {
        "torso": ("torso", torso_style),
        "arm": ("arm", arm_style),
        "leg": ("leg", bottom_style),
        "waist": ("leg", bottom_style),
        "shoe": ("shoe", shoe_style),
    }
    spec = style_map.get(role)
    if spec is None:
        return rel
    prefix, style = spec
    if not style or style == "default":
        return rel
    fname = rel.rsplit("/", 1)[-1]
    cand = f"{target_base}/variants/{prefix}_{style}/{d_low}/{fname}"
    if cand in _load_pack()["modules"]:
        return cand
    return rel


def _skin_map(src_base: str, target_base: str, skin_idx: int) -> dict[int, int]:
    if skin_idx == 0 and src_base == target_base:
        return {}
    s_hi, s_base, s_sh, s_occ, s_deep = MODULAR_SKIN_RAMPS[target_base][skin_idx]
    if src_base == "hombre_base":
        return {40: s_hi, 14: s_base, 13: s_sh, 12: s_occ, 11: s_deep, 5: s_deep, 9: s_deep}
    # mujer_base
    return {40: s_hi, 39: s_base, 38: s_sh, 5: s_occ, 11: s_occ, 2: s_deep, 3: s_deep, 13: s_sh, 14: s_base}


def _hair_map(src_base: str, hair_color_idx: int) -> dict[int, int]:
    if hair_color_idx == 0:
        return {}
    h_hi, h_lt, h_base, h_mid, h_dark, h_deep = MODULAR_HAIR_RAMPS[hair_color_idx]
    if src_base == "hombre_base":
        return {14: h_hi, 12: h_lt, 11: h_lt, 10: h_base, 9: h_mid, 5: h_dark, 2: h_dark, 1: h_deep}
    return {14: h_hi, 12: h_lt, 11: h_lt, 10: h_base, 9: h_mid, 5: h_base, 2: h_dark, 1: h_deep}


def _top_map(src_base: str, top_color_idx: int) -> dict[int, int]:
    if top_color_idx == 0:
        return {}
    t_hi, t_base, t_sh, t_dark = MODULAR_TOP_RAMPS[top_color_idx]
    if src_base == "hombre_base":
        return {19: t_hi, 18: t_base, 17: t_sh, 16: t_dark}
    return {37: t_hi, 6: t_base, 5: t_sh, 3: t_sh, 2: t_dark}


def _bottom_map(src_base: str, bottom_color_idx: int) -> dict[int, int]:
    if bottom_color_idx == 0:
        return {}
    b_hi, b_base, b_sh, b_dark = MODULAR_BOTTOM_RAMPS[bottom_color_idx]
    if src_base == "hombre_base":
        return {31: b_hi, 26: b_base, 25: b_sh, 30: b_sh, 1: b_dark}
    return {34: b_hi, 30: b_base, 25: b_sh, 1: b_dark}


def _module_role(rel: str) -> str:
    name = rel.rsplit("/", 1)[-1]
    if "shadow" in name:
        return "shadow"
    if "head_bald" in name:
        return "head"
    if "glasses" in name:
        return "glasses"
    if "/variants/acc_" in rel:
        return "acc"
    if "facial_hair" in name:
        return "facial_hair"
    if "hair" in name:
        return "hair"
    if "waist" in name:
        return "waist"
    if "torso" in name:
        return "torso"
    if "arm" in name:
        return "arm"
    if "leg" in name:
        return "leg"
    if "shoe" in name:
        return "shoe"
    return "other"


def _resolve_accessory_layer(
    appearance: dict[str, Any] | None,
    target_base: str,
    d_low: str,
    acc_idx: int,
    accessory_id: str | None = None,
) -> tuple[str | None, str, str]:
    """Resuelve (rel_png, layer_anchor, recolor_mode) para el accesorio activo."""
    raw_id = accessory_id if accessory_id is not None else (appearance.get("accessory_id") if appearance else None)
    if raw_id is not None and str(raw_id).strip():
        acc_id = str(raw_id).strip().lower()
    elif acc_idx == 1:
        acc_id = "glasses"
    elif acc_idx == 2:
        acc_id = "shades"
    else:
        acc_id = "none"

    if not acc_id or acc_id == "none":
        return None, "head", "none"

    modules = _load_pack()["modules"]
    candidates = [
        f"{target_base}/variants/acc_{acc_id}/{d_low}/{d_low}_{acc_id}.png",
        f"{target_base}/variants/acc_{acc_id}/{d_low}/{d_low}_acc.png",
    ]
    if acc_id == "glasses":
        candidates.append(f"hombre_base/variants/acc_glasses/{d_low}/{d_low}_glasses.png")

    rel: str | None = None
    for cand in candidates:
        if cand in modules:
            rel = cand
            break
    if rel is None:
        return None, "head", "none"

    comps = _load_pack().get("wardrobe_catalog", {}).get("components", {})
    meta = comps.get(f"{target_base}:acc:{acc_id}", {}) if isinstance(comps, dict) else {}
    layer_anchor = str(meta.get("layer_anchor", "head")) if isinstance(meta, dict) else "head"
    if layer_anchor not in ("head", "over_hair", "torso"):
        layer_anchor = "head"
    recolor_mode = str(meta.get("recolor_mode", "none")) if isinstance(meta, dict) else "none"
    if recolor_mode not in ("none", "top", "hair", "bottom"):
        recolor_mode = "none"
    return rel, layer_anchor, recolor_mode


def _render_module_surface(
    rel: str,
    target_base: str,
    skin_idx: int,
    hair_color_idx: int,
    top_color_idx: int,
    bottom_color_idx: int,
    alpha_override: int | None = None,
    recolor_mode: str | None = None,
) -> PixelSurface:
    pack = _load_pack()
    pal = pack["palette"]
    w, h, data = pack["modules"][rel]
    role = _module_role(rel)
    src_base = "mujer_base" if rel.startswith("mujer_base/") else "hombre_base"
    surf = PixelSurface(w, h)

    if role == "shadow":
        a = int(alpha_override) if alpha_override is not None else 120
        sh_col = (16, 18, 28, a)
        for i, v in enumerate(data):
            if v:
                surf.buf[i * 4 : i * 4 + 4] = bytes(sh_col)
        return surf

    sk_map = _skin_map(src_base, target_base, skin_idx)
    hr_map = _hair_map(src_base, hair_color_idx)
    tp_map = _top_map(src_base, top_color_idx)
    bt_map = _bottom_map(src_base, bottom_color_idx)

    # Pre-calcular si el pixel 5 en brazos de mujer_base pertenece a mano (piel) o manga (top)
    is_mujer_arm = (src_base == "mujer_base" and role == "arm")
    buf = surf.buf
    for y in range(h):
        row_off = y * w
        for x in range(w):
            pos = row_off + x
            v = data[pos]
            if v == 0:
                continue
            ci = v - 1
            if ci == 0:
                col = pal[0]
            elif role == "head":
                if ci == 41:
                    col = pal[41]  # esclerotica fija
                elif ci in sk_map:
                    col = pal[sk_map[ci]]
                else:
                    col = pal[ci]
            elif role in ("hair", "facial_hair"):
                col = pal[hr_map.get(ci, ci)]
            elif role == "torso":
                if src_base == "hombre_base":
                    if ci in tp_map:
                        col = pal[tp_map[ci]]
                    elif ci in (25, 30) and ci in bt_map:
                        col = pal[bt_map[ci]]
                    else:
                        col = pal[ci]
                else:
                    # mujer_base torso: falda (1,25,30,31,34), top (2,3,5,6,37), piel cuello (38,39)
                    if ci in (1, 25, 30, 31, 34):
                        col = pal[bt_map.get(ci, ci)]
                    elif ci in (2, 3, 5, 6, 37):
                        col = pal[tp_map.get(ci, ci)]
                    elif ci in (38, 39):
                        col = pal[sk_map.get(ci, ci)]
                    else:
                        col = pal[ci]
            elif role == "arm":
                if is_mujer_arm:
                    if ci in (38, 39, 40):
                        col = pal[sk_map.get(ci, ci)]
                    elif ci == 5:
                        near_hand = y >= 41
                        if not near_hand:
                            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                                nx, ny = x + dx, y + dy
                                if 0 <= nx < w and 0 <= ny < h:
                                    nv = data[ny * w + nx]
                                    if nv in (39, 40, 41):  # 38,39,40 + 1
                                        near_hand = True
                                        break
                        if near_hand:
                            col = pal[sk_map.get(ci, ci)]
                        else:
                            col = pal[tp_map.get(ci, ci)]
                    else:
                        col = pal[tp_map.get(ci, ci)]
                else:
                    if ci in (11, 12, 13, 14):
                        col = pal[sk_map.get(ci, ci)]
                    else:
                        col = pal[tp_map.get(ci, ci)]
            elif role == "waist":
                if src_base == "hombre_base":
                    col = pal[bt_map.get(ci, ci)]
                elif ci in (1, 25, 30, 31, 34):
                    col = pal[bt_map.get(ci, ci)]
                elif ci in (38, 39, 40):
                    col = pal[sk_map.get(ci, ci)]
                else:
                    col = pal[ci]
            elif role == "leg":
                if src_base == "hombre_base":
                    col = pal[bt_map.get(ci, ci)]
                elif ci in (1, 25, 30, 31, 34):
                    col = pal[bt_map.get(ci, ci)]
                else:
                    col = pal[sk_map.get(ci, ci)]
            elif role in ("acc", "glasses"):
                if recolor_mode == "top":
                    col = pal[tp_map.get(ci, ci)]
                elif recolor_mode == "hair":
                    col = pal[hr_map.get(ci, ci)]
                elif recolor_mode == "bottom":
                    col = pal[bt_map.get(ci, ci)]
                else:
                    col = pal[ci]
            else:
                # shoe / other: mantener paleta limpia
                col = pal[ci]

            bi = pos * 4
            buf[bi] = col[0]
            buf[bi + 1] = col[1]
            buf[bi + 2] = col[2]
            buf[bi + 3] = 255
    return surf


def _hair_ramp_colors(hair_color_idx: int) -> tuple[tuple[int, int, int, int], ...]:
    pal = _load_pack()["palette"]
    h_hi, h_lt, h_base, h_mid, h_dark, h_deep = MODULAR_HAIR_RAMPS[hair_color_idx]
    return (pal[h_hi], pal[h_lt], pal[h_base], pal[h_mid], pal[h_dark], pal[h_deep], pal[0])


def _draw_hair_layer(
    direction: str,
    target_base: str,
    hair_style: str,
    hair_color_idx: int,
    top_color_idx: int,
) -> PixelSurface:
    """Construye la capa de peinado 40x72 para SE o NE (espejable exactamente a SW/NW)."""
    d_low = "se" if direction == "SE" else "ne"
    if hair_style == "messy":
        return _render_module_surface(f"hombre_base/{d_low}/{d_low}_hair.png", target_base, 0, hair_color_idx, 0, 0)
    if hair_style == "bob":
        return _render_module_surface(f"mujer_base/{d_low}/{d_low}_hair.png", target_base, 0, hair_color_idx, 0, 0)
    if hair_style in ("hippie", "professor", "bun"):
        modules = _load_pack()["modules"]
        cand = f"{target_base}/variants/hair_{hair_style}/{d_low}/{d_low}_hair.png"
        if cand not in modules:
            cand_f = f"mujer_base/variants/hair_{hair_style}/{d_low}/{d_low}_hair.png"
            cand_m = f"hombre_base/variants/hair_{hair_style}/{d_low}/{d_low}_hair.png"
            cand = cand_f if cand_f in modules else cand_m
        return _render_module_surface(cand, target_base, 0, hair_color_idx, 0, 0)

    if hair_style not in ("spiky", "beanie", "ponytail"):
        cand_dyn = f"{target_base}/variants/hair_{hair_style}/{d_low}/{d_low}_hair.png"
        if cand_dyn in _load_pack()["modules"]:
            return _render_module_surface(cand_dyn, target_base, 0, hair_color_idx, 0, 0)

    h_hi, h_lt, h_base, h_mid, h_dark, h_deep, outl = _hair_ramp_colors(hair_color_idx)
    pal = _load_pack()["palette"]

    if hair_style == "spiky":
        cand_sp = f"{target_base}/variants/hair_spiky/{d_low}/{d_low}_hair.png"
        if cand_sp in _load_pack()["modules"]:
            return _render_module_surface(cand_sp, target_base, 0, hair_color_idx, 0, 0)
        surf = _render_module_surface(f"hombre_base/{d_low}/{d_low}_hair.png", target_base, 0, hair_color_idx, 0, 0)
        # Esculpir crestas triangulares conectadas a la coronilla (y=1..5)
        if direction == "SE":
            spikes = [
                # Cresta izq
                (14, 3, h_base), (15, 2, h_lt), (15, 3, h_base), (15, 4, h_base),
                (16, 3, h_mid), (16, 4, h_base),
                # Cresta centro
                (18, 3, h_lt), (19, 2, h_lt), (19, 3, h_base), (19, 4, h_base),
                (20, 2, h_hi), (20, 3, h_base), (20, 4, h_mid), (21, 3, h_mid),
                # Cresta der
                (23, 3, h_lt), (24, 2, h_hi), (24, 3, h_base), (24, 4, h_base),
                (25, 3, h_mid), (25, 4, h_mid), (26, 4, h_dark),
            ]
        else:
            spikes = [
                (14, 3, h_mid), (15, 2, h_base), (15, 3, h_base), (15, 4, h_mid),
                (16, 3, h_mid),
                (19, 3, h_base), (20, 2, h_lt), (20, 3, h_base), (20, 4, h_base),
                (21, 2, h_base), (21, 3, h_mid), (21, 4, h_mid),
                (24, 3, h_base), (25, 2, h_lt), (25, 3, h_mid), (25, 4, h_dark),
                (26, 4, h_dark),
            ]
        for sx, sy, col in spikes:
            surf.px(sx, sy, col)
        # Contorno exterior solo en pixeles vacios adyacentes a las puntas altas (y <= 3)
        for sx, sy, _ in spikes:
            if sy > 3:
                continue
            for dx, dy in ((-1, 0), (1, 0), (0, -1)):
                nx, ny = sx + dx, sy + dy
                if 0 <= nx < 40 and 0 <= ny < 72 and surf.get_px(nx, ny)[3] == 0:
                    surf.px(nx, ny, outl)
        return surf

    if hair_style == "beanie":
        cand = f"{target_base}/variants/hair_beanie/{d_low}/{d_low}_hair.png"
        if cand in _load_pack()["modules"]:
            return _render_module_surface(cand, target_base, 0, hair_color_idx, 0, 0)
        # Fallback procedural (p. ej. mujer_base)
        base_rel = f"{target_base}/{d_low}/{d_low}_hair.png"
        surf = _render_module_surface(base_rel, target_base, 0, hair_color_idx, 0, 0)
        for y in range(0, 9):
            for x in range(40):
                i = (y * 40 + x) * 4
                surf.buf[i + 3] = 0
                surf.buf[i] = surf.buf[i + 1] = surf.buf[i + 2] = 0
        # Color del gorro armonizado: rojo clasico en hombre, morado/rosa en mujer, o sigue el top
        if top_color_idx > 0:
            t_hi, t_base, t_sh, t_dark = MODULAR_TOP_RAMPS[top_color_idx]
        elif target_base == "mujer_base":
            t_hi, t_base, t_sh, t_dark = (36, 35, 34, 2)
        else:
            t_hi, t_base, t_sh, t_dark = (7, 4, 3, 2)
        c_hi, c_base, c_sh, c_dark = pal[t_hi], pal[t_base], pal[t_sh], pal[t_dark]

        beanie_buf = PixelSurface(40, 72)
        # Cupula del gorro (y=2..9) alineada a la cabeza x=12..28
        rows = [
            (2, 17, 23, c_hi),
            (3, 15, 25, c_hi),
            (4, 14, 26, c_base),
            (5, 13, 27, c_base),
            (6, 12, 28, c_base),
            (7, 12, 28, c_sh),
            (8, 12, 28, c_sh),
            (9, 12, 28, c_dark),
        ]
        for y, x0, x1, col in rows:
            for x in range(x0, x1 + 1):
                if y == 4 and x <= x0 + 3:
                    beanie_buf.px(x, y, c_hi)
                elif y in (5, 6) and x >= x1 - 3:
                    beanie_buf.px(x, y, c_sh)
                elif y == 8 and (x % 2 == 0):
                    beanie_buf.px(x, y, c_base)
                else:
                    beanie_buf.px(x, y, col)
        # Pompon sutil arriba
        beanie_buf.fill_rect(19, 1, 2, 1, c_hi)
        beanie_buf.outline(outl)
        surf.blit(beanie_buf, 0, 0)
        return surf

    # ponytail: usar variante modular artesanal si existe; si no, fallback procedural
    cand_pt = f"{target_base}/variants/hair_ponytail/{d_low}/{d_low}_hair.png"
    if cand_pt in _load_pack()["modules"]:
        return _render_module_surface(cand_pt, target_base, 0, hair_color_idx, 0, 0)
    base_rel = f"hombre_base/{d_low}/{d_low}_hair.png"
    surf = _render_module_surface(base_rel, target_base, 0, hair_color_idx, 0, 0)
    if direction == "SE":
        # Despejar ligeramente el fleco en y=14..16 para mantener ojos bien visibles
        for y in range(14, 17):
            for x in range(19, 27):
                i = (y * 40 + x) * 4
                surf.buf[i] = surf.buf[i + 1] = surf.buf[i + 2] = surf.buf[i + 3] = 0
    tie_col = pal[8] if target_base == "hombre_base" else pal[37]
    if top_color_idx > 0:
        tie_col = pal[MODULAR_TOP_RAMPS[top_color_idx][0]]
    tail = PixelSurface(40, 72)
    if direction == "SE":
        # Coleta cayendo atras-izquierda (x=6..13, y=9..21)
        tail.fill_rect(11, 9, 3, 3, tie_col)
        tail.fill_rect(8, 10, 4, 4, h_base)
        tail.fill_rect(7, 13, 5, 4, h_mid)
        tail.fill_rect(6, 16, 5, 4, h_dark)
        tail.fill_rect(7, 20, 3, 2, h_deep)
        # Brillo superior
        tail.fill_rect(9, 11, 2, 2, h_lt)
        tail.px(8, 14, h_base)
        tail.outline(outl)
        # Poner coleta detras del cabello principal
        merged = PixelSurface(40, 72)
        merged.blit(tail, 0, 0)
        merged.blit(surf, 0, 0)
        return merged
    # NE: coleta cayendo en espalda-centro (x=17..23, y=13..25)
    tail.fill_rect(18, 12, 4, 2, tie_col)
    tail.fill_rect(17, 14, 6, 4, h_base)
    tail.fill_rect(18, 18, 5, 4, h_mid)
    tail.fill_rect(18, 22, 4, 3, h_dark)
    tail.fill_rect(19, 15, 2, 3, h_lt)
    tail.outline(outl)
    surf.blit(tail, 0, 0)
    return surf


def _draw_glasses_overlay(surf: PixelSurface, direction: str, acc_idx: int) -> None:
    """Superpone lentes (1) o lentes oscuros (2) estilizados sobre ojos 40x72."""
    if acc_idx <= 0:
        return
    pal = _load_pack()["palette"]
    frame = pal[0]
    if acc_idx == 1:
        # Lentes de pasta finos: solo marco superior/puente/patilla + cristal translucido cian
        lens = (222, 206, 237, 175)
        glint = pal[41]
        rim = pal[25]
    else:
        # Lentes oscuros retro con reflejo brillante
        lens = pal[1]
        glint = pal[28]
        rim = pal[0]

    if direction == "SE":
        # Patilla izquierda discreta
        for x in range(16, 19):
            surf.px(x, 16, frame)
        # Barra superior fina sobre ojos (y=15)
        for x in range(19, 27):
            surf.px(x, 15, frame)
        # Cristal izquierdo (x=19..21, y=16..17)
        surf.fill_rect(19, 16, 3, 2, lens)
        surf.px(19, 16, glint)
        surf.fill_rect(19, 18, 3, 1, rim)
        # Puente central (x=22..23)
        surf.px(22, 16, frame)
        surf.px(23, 16, frame)
        # Cristal derecho (x=24..26, y=16..17)
        surf.fill_rect(24, 16, 3, 2, lens)
        surf.px(24, 16, glint)
        surf.fill_rect(24, 18, 3, 1, rim)
    else:
        surf.px(14, 16, frame)
        surf.px(26, 16, frame)


def _draw_bust_glasses(surf: PixelSurface, base: str, acc_idx: int) -> None:
    """Superpone lentes o lentes oscuros proporcionales en el busto 96x112."""
    if acc_idx <= 0:
        return
    pal = _load_pack()["palette"]
    frame = pal[0]
    lens = (222, 206, 237, 105) if acc_idx == 1 else pal[1]
    glint = pal[41] if acc_idx == 1 else pal[28]
    if base == "hombre_base":
        eyes = ((45, 47, 14, 9), (61, 47, 14, 9))
        bridge = (59, 50, 2, 2)
        temple = (36, 49, 9, 2)
    else:
        eyes = ((21, 38, 13, 9), (39, 38, 13, 9))
        bridge = (34, 41, 5, 2)
        temple = (52, 40, 8, 2)
    surf.fill_rect(*temple, frame)
    surf.fill_rect(*bridge, frame)
    for ex, ey, ew, eh in eyes:
        surf.fill_rect(ex + 2, ey + 2, ew - 4, eh - 4, lens)
        surf.rect_outline(ex, ey, ew, eh, frame)
        surf.rect_outline(ex + 1, ey + 1, ew - 2, eh - 2, frame)
        surf.fill_rect(ex + 2, ey + 2, 3, 2, glint)


def _compose_directional_frame(
    direction: str,
    frame_name: str,
    target_base: str,
    skin_idx: int,
    hair_style: str,
    hair_color_idx: int,
    top_color_idx: int,
    bottom_color_idx: int,
    acc_idx: int,
    torso_style: str = "default",
    arm_style: str = "default",
    bottom_style: str = "default",
    shoe_style: str = "default",
    facial_hair: str = "none",
    accessory_id: str | None = None,
) -> PixelSurface:
    """Ensambla un frame 40x72 para SE o NE con todos los modulos y personalizacion."""
    pack = _load_pack()
    w, h = pack["canvas"]
    d_low = "se" if direction == "SE" else "ne"
    layers = pack["recipes"][target_base][direction][frame_name]
    canvas = PixelSurface(w, h)
    hair_base_surf: PixelSurface | None = None
    facial_surf: PixelSurface | None = None
    acc_surf: PixelSurface | None = None
    acc_rel, acc_anchor, acc_recolor = _resolve_accessory_layer(
        None, target_base, d_low, acc_idx, accessory_id=accessory_id
    )

    for entry in layers:
        rel = str(entry["module"])
        dx = int(entry.get("dx", 0))
        dy = int(entry.get("dy", 0))
        alpha_ov = entry.get("alpha")
        role = _module_role(rel)
        rel = _resolve_variant_rel(rel, role, target_base, d_low, torso_style, arm_style, bottom_style, shoe_style)

        if role == "hair":
            if hair_base_surf is None:
                hair_base_surf = _draw_hair_layer(
                    direction, target_base, hair_style, hair_color_idx, top_color_idx
                )
            mod_surf = hair_base_surf
        else:
            mod_surf = _render_module_surface(
                rel,
                target_base,
                skin_idx,
                hair_color_idx,
                top_color_idx,
                bottom_color_idx,
                alpha_override=int(alpha_ov) if alpha_ov is not None else None,
            )
            if role == "head" and acc_idx > 0 and acc_rel is None and (accessory_id is None or accessory_id in ("glasses", "shades")):
                _draw_glasses_overlay(mod_surf, direction, acc_idx)

        if entry.get("flip_x", False):
            mod_surf = mod_surf.flip_h()
        canvas.blit(mod_surf, dx, dy)

        if acc_rel is not None and role == acc_anchor_to_role(acc_anchor):
            if acc_surf is None:
                acc_surf = _render_module_surface(
                    acc_rel,
                    target_base,
                    skin_idx,
                    hair_color_idx,
                    top_color_idx,
                    bottom_color_idx,
                    recolor_mode=acc_recolor,
                )
            a_draw = acc_surf.flip_h() if entry.get("flip_x", False) else acc_surf
            canvas.blit(a_draw, dx, dy)

        if role == "head" and direction == "SE" and facial_hair != "none":
            if facial_surf is None:
                f_rel = f"{target_base}/variants/facial_{facial_hair}/se/se_facial_hair.png"
                if f_rel not in pack["modules"]:
                    f_rel = f"hombre_base/variants/facial_{facial_hair}/se/se_facial_hair.png"
                if f_rel in pack["modules"]:
                    facial_surf = _render_module_surface(
                        f_rel, target_base, skin_idx, hair_color_idx, top_color_idx, bottom_color_idx
                    )
            if facial_surf is not None:
                f_draw = facial_surf.flip_h() if entry.get("flip_x", False) else facial_surf
                canvas.blit(f_draw, dx, dy)
    return canvas


def acc_anchor_to_role(anchor: str) -> str:
    if anchor == "over_hair":
        return "hair"
    if anchor == "torso":
        return "torso"
    return "head"


def build_modular_character_sprites(appearance: dict[str, Any]) -> dict[str, list[PixelSurface]]:
    """Genera las 8 direcciones (4 frames 40x72 c/u) usando SE/NE y sus espejos SW/NW."""
    base, skin_idx, hair_style, hair_color_idx, top_color_idx, bottom_color_idx, acc_idx = _resolve_params(appearance)
    torso_style, arm_style, bottom_style, shoe_style, facial_hair, _bust_id = _resolve_variant_params(appearance)
    accessory_id = str(appearance["accessory_id"]) if appearance.get("accessory_id") else None
    frame_names = ("f0", "f1", "f2", "f3")
    se = [
        _compose_directional_frame(
            "SE", fn, base, skin_idx, hair_style, hair_color_idx, top_color_idx, bottom_color_idx, acc_idx,
            torso_style=torso_style, arm_style=arm_style, bottom_style=bottom_style, shoe_style=shoe_style,
            facial_hair=facial_hair, accessory_id=accessory_id,
        )
        for fn in frame_names
    ]
    sw = [f.flip_h() for f in se]
    ne = [
        _compose_directional_frame(
            "NE", fn, base, skin_idx, hair_style, hair_color_idx, top_color_idx, bottom_color_idx, acc_idx,
            torso_style=torso_style, arm_style=arm_style, bottom_style=bottom_style, shoe_style=shoe_style,
            facial_hair=facial_hair, accessory_id=accessory_id,
        )
        for fn in frame_names
    ]
    nw = [f.flip_h() for f in ne]
    return {
        "N": ne,
        "NE": ne,
        "E": se,
        "SE": se,
        "S": se,
        "SW": sw,
        "W": sw,
        "NW": nw,
    }


def build_modular_preview(appearance: dict[str, Any], facing: str = "SE", walk_frame: int = 0) -> PixelSurface:
    """Vista previa 2x (80x144) del sprite modular en la direccion y frame pedidos."""
    base, skin_idx, hair_style, hair_color_idx, top_color_idx, bottom_color_idx, acc_idx = _resolve_params(appearance)
    torso_style, arm_style, bottom_style, shoe_style, facial_hair, _bust_id = _resolve_variant_params(appearance)
    accessory_id = str(appearance["accessory_id"]) if appearance.get("accessory_id") else None
    fn = f"f{max(0, min(3, int(walk_frame)))}"
    f = facing if facing in ("N", "NE", "E", "SE", "S", "SW", "W", "NW") else "SE"
    kw = dict(
        torso_style=torso_style,
        arm_style=arm_style,
        bottom_style=bottom_style,
        shoe_style=shoe_style,
        facial_hair=facial_hair,
        accessory_id=accessory_id,
    )
    if f in ("NE", "N"):
        raw = _compose_directional_frame(
            "NE", fn, base, skin_idx, hair_style, hair_color_idx, top_color_idx, bottom_color_idx, acc_idx, **kw
        )
    elif f == "NW":
        raw = _compose_directional_frame(
            "NE", fn, base, skin_idx, hair_style, hair_color_idx, top_color_idx, bottom_color_idx, acc_idx, **kw
        ).flip_h()
    elif f in ("SW", "W"):
        raw = _compose_directional_frame(
            "SE", fn, base, skin_idx, hair_style, hair_color_idx, top_color_idx, bottom_color_idx, acc_idx, **kw
        ).flip_h()
    else:
        raw = _compose_directional_frame(
            "SE", fn, base, skin_idx, hair_style, hair_color_idx, top_color_idx, bottom_color_idx, acc_idx, **kw
        )
    return raw.scale_nearest(2)


def _recolor_zoned_asset(
    w: int,
    h: int,
    idx_raw: bytes,
    zone_raw: bytes,
    base: str,
    skin_idx: int,
    hair_color_idx: int,
    top_color_idx: int,
    bottom_color_idx: int,
    is_mini: bool = False,
) -> PixelSurface:
    pal = _load_pack()["palette"]
    sk_map = _skin_map(base, base, skin_idx)
    hr_map = _hair_map(base, hair_color_idx)
    tp_map = _top_map(base, top_color_idx)
    bt_map = _bottom_map(base, bottom_color_idx)
    shoe_col = pal[MODULAR_TOP_RAMPS[top_color_idx][0]] if (is_mini and top_color_idx > 0 and base == "mujer_base") else None

    surf = PixelSurface(w, h)
    buf = surf.buf
    for pos, v in enumerate(idx_raw):
        if v == 0:
            continue
        ci = v - 1
        z = zone_raw[pos]
        if z == _ZONE_SKIN:
            col = pal[sk_map.get(ci, ci)]
        elif z == _ZONE_HAIR:
            col = pal[hr_map.get(ci, ci)]
        elif z == _ZONE_TOP:
            col = pal[tp_map.get(ci, ci)]
        elif z == _ZONE_BOTTOM:
            col = pal[bt_map.get(ci, ci)]
        elif z == _ZONE_SHOES and shoe_col is not None and ci == 37:
            col = shoe_col
        else:
            col = pal[ci]
        bi = pos * 4
        buf[bi] = col[0]
        buf[bi + 1] = col[1]
        buf[bi + 2] = col[2]
        buf[bi + 3] = 255
    return surf


def build_modular_bust(appearance: dict[str, Any]) -> PixelSurface:
    """Busto original 96x112 recoloreado por mascaras semanticas (y lentes opcionales)."""
    pack = _load_pack()
    base, skin_idx, _hair_style, hair_color_idx, top_color_idx, bottom_color_idx, acc_idx = _resolve_params(appearance)
    bust_id = appearance.get("bust_id")
    key = str(bust_id) if (bust_id and str(bust_id) in pack["busts"]) else base
    w, h, idx_raw, zone_raw = pack["busts"][key]
    surf = _recolor_zoned_asset(w, h, idx_raw, zone_raw, base, skin_idx, hair_color_idx, top_color_idx, bottom_color_idx)
    if acc_idx > 0 and key not in ("salgado", "maya"):
        _draw_bust_glasses(surf, base, acc_idx)
    return surf


def build_modular_portrait(appearance: dict[str, Any]) -> PixelSurface:
    """Retrato enmarcado 1:1 (cero downscale) del busto 96x112 usando portrait_crops."""
    pack = _load_pack()
    bust = build_modular_bust(appearance)
    base = str(appearance.get("modular_base", "hombre_base"))
    bust_id = str(appearance.get("bust_id") or "")
    key = bust_id if (bust_id and bust_id in pack["busts"]) else base
    crop = pack.get("portrait_crops", {}).get(key)
    if crop and len(crop) == 4:
        cw = max(48, min(68, int(crop[2])))
        ch = max(48, min(68, int(crop[3])))
        cx = max(0, min(bust.w - cw, int(crop[0])))
        cy = max(0, min(bust.h - ch, int(crop[1])))
    elif key == "bruno":
        cx, cy, cw, ch = 25, 19, 60, 60
    elif key == "mujer_base":
        cx, cy, cw, ch = 8, 10, 60, 60
    else:
        cx, cy, cw, ch = 26, 17, 60, 60
    head = bust.crop(cx, cy, cw, ch)
    pw, ph = cw + 4, ch + 4
    port = PixelSurface(pw, ph, (32, 42, 58, 255))
    port.fill_rect(2, 2, cw, ch, (46, 62, 84, 255))
    port.fill_rect(2, 2, cw, ch // 3 + 2, (58, 78, 106, 255))
    port.blit(head, 2, 2)
    port.rect_outline(0, 0, pw, ph, (20, 22, 30, 255))
    port.rect_outline(1, 1, pw - 2, ph - 2, (130, 185, 210, 255))
    return port


def build_modular_mini(appearance: dict[str, Any]) -> PixelSurface:
    """Mini original 12x14 recoloreado por mascaras semanticas (para Mapa y UI)."""
    pack = _load_pack()
    base, skin_idx, _hair_style, hair_color_idx, top_color_idx, bottom_color_idx, _acc_idx = _resolve_params(appearance)
    w, h, idx_raw, zone_raw = pack["minis"][base]
    return _recolor_zoned_asset(
        w, h, idx_raw, zone_raw, base, skin_idx, hair_color_idx, top_color_idx, bottom_color_idx, is_mini=True
    )
