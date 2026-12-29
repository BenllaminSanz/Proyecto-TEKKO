#!/usr/bin/env python3
"""Nucleo compartido del Estudio Unificado de Pixel Art de Slacker U.

Centraliza:
  - Carga de paleta oficial (42 colores) y deteccion automatica de personajes
    (hombre_base, mujer_base y NPCs modulares en npcs.json).
  - Resolucion de recetas efectivas SE/SW y NE/NW con variantes reutilizables
    y LUTs de recoloreo exactas (usando art_modular.py como fuente de verdad).
  - Validacion estricta, respaldo automatico y guardado de modulos 40x72 y
    bustos 96x112, con sincronizacion inmediata hacia modular_chars.json.
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
FASE0_DIR = ROOT / "fase0_base"
MOD_ROOT = ROOT / "modular_v1"
MODULES_DIR = MOD_ROOT / "modules"
FURNITURE_DIR = MOD_ROOT / "furniture"
RECIPES_DIR = MOD_ROOT / "recipes"
ASSEMBLED_DIR = MOD_ROOT / "assembled"
BACKUPS_DIR = MOD_ROOT / "backups"
PALETTE_HEX_FILE = FASE0_DIR / "slacker_u_paleta_42.hex"
PORTRAIT_CROPS_FILE = RECIPES_DIR / "portrait_crops.json"
WARDROBE_CATALOG_FILE = RECIPES_DIR / "wardrobe_catalog.json"
FURNITURE_CATALOG_FILE = RECIPES_DIR / "furniture_catalog.json"

FURNITURE_ROOMS: List[Tuple[str, str]] = [
    ("dorm", "Cuarto 204"),
    ("hallway", "Pasillo"),
    ("bathroom", "Baños"),
    ("quad", "Explanada"),
    ("library", "Biblioteca"),
    ("baratijas", "Baratijas"),
    ("cafe", "Cafetería"),
    ("shared", "Compartido"),
]
FURNITURE_CATEGORIES: List[Tuple[str, str]] = [
    ("furniture", "Mueble"),
    ("prop", "Prop / Asset"),
    ("clutter", "Basura / Clutter"),
    ("decor", "Decoración"),
]
_VALID_FURN_ROOMS = frozenset(r for r, _ in FURNITURE_ROOMS)
_VALID_FURN_CATS = frozenset(c for c, _ in FURNITURE_CATEGORIES)

GAME_ROOT = ROOT.parent / "slacker-u"
GAME_DATA_DIR = GAME_ROOT / "slacker_u" / "data"
GAME_NPCS_JSON = GAME_DATA_DIR / "npcs.json"
GAME_ROOMS_JSON = GAME_DATA_DIR / "rooms.json"
GAME_MODULAR_JSON = GAME_DATA_DIR / "modular_chars.json"

SPRITE_SIZE = (40, 72)
BUST_SIZE = (96, 112)
FORMAT_V2 = "slacker_u_studio_edits_v2"
FORMAT_LEGACY_V1 = "slacker_u_modular_edits_v1"

VALID_BASES: Tuple[str, ...] = ("hombre_base", "mujer_base")
RESERVED_SLUGS = frozenset({"default", "none", "busts", "shared"})
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9_]{0,31}$")
ALLOWED_ANCHORS: Tuple[str, ...] = ("head", "over_hair", "torso")
ALLOWED_RECOLORS: Tuple[str, ...] = ("none", "top", "hair", "bottom")

COMPONENT_SPECS: Dict[str, Dict[str, Any]] = {
    "hair": {
        "prefix": "hair",
        "label": "Cabello / Gorro",
        "role": "hair",
        "has_ne": True,
        "se_files": ["se_hair.png"],
        "ne_files": ["ne_hair.png"],
        "default_anchor": "hair",
        "default_recolor": "hair",
        "copy_from_base": True,
    },
    "acc": {
        "prefix": "acc",
        "label": "Accesorio",
        "role": "acc",
        "has_ne": True,
        "se_files": [],  # dinamico: se_{slug}.png
        "ne_files": [],  # dinamico: ne_{slug}.png
        "default_anchor": "head",
        "default_recolor": "none",
        "copy_from_base": False,
    },
    "facial": {
        "prefix": "facial",
        "label": "Vello facial",
        "role": "facial_hair",
        "has_ne": False,
        "se_files": ["se_facial_hair.png"],
        "ne_files": [],
        "default_anchor": "head",
        "default_recolor": "hair",
        "copy_from_base": False,
    },
    "torso": {
        "prefix": "torso",
        "label": "Ropa superior / Torso",
        "role": "torso",
        "has_ne": True,
        "se_files": ["se_torso.png"],
        "ne_files": ["ne_torso.png"],
        "default_anchor": "torso",
        "default_recolor": "top",
        "copy_from_base": True,
    },
    "arm": {
        "prefix": "arm",
        "label": "Brazos / Mangas",
        "role": "arm",
        "has_ne": True,
        "se_files": [
            "se_arm_far_idle.png",
            "se_arm_far_fwd.png",
            "se_arm_far_back.png",
            "se_arm_near_idle.png",
            "se_arm_near_fwd.png",
            "se_arm_near_back.png",
        ],
        "ne_files": [
            "ne_arm_far_idle.png",
            "ne_arm_far_fwd.png",
            "ne_arm_far_back.png",
            "ne_arm_near_idle.png",
            "ne_arm_near_fwd.png",
            "ne_arm_near_back.png",
        ],
        "default_anchor": "arm",
        "default_recolor": "top",
        "copy_from_base": True,
    },
    "leg": {
        "prefix": "leg",
        "label": "Piernas / Pantalón / Falda",
        "role": "leg",
        "has_ne": True,
        "se_files": [
            "se_leg_far_idle.png",
            "se_leg_far_fwd.png",
            "se_leg_far_back.png",
            "se_leg_near_idle.png",
            "se_leg_near_fwd.png",
            "se_leg_near_back.png",
        ],
        "ne_files": [
            "ne_leg_far_idle.png",
            "ne_leg_far_fwd.png",
            "ne_leg_far_back.png",
            "ne_leg_near_idle.png",
            "ne_leg_near_fwd.png",
            "ne_leg_near_back.png",
        ],
        "default_anchor": "leg",
        "default_recolor": "bottom",
        "copy_from_base": True,
    },
    "shoe": {
        "prefix": "shoe",
        "label": "Calzado / Zapatos",
        "role": "shoe",
        "has_ne": True,
        "se_files": ["se_shoe_far.png", "se_shoe_near.png"],
        "ne_files": [
            "ne_shoe_far.png",
            "ne_shoe_near.png",
            "ne_shoe_step_fwd.png",
            "ne_shoe_step_back.png",
        ],
        "default_anchor": "shoe",
        "default_recolor": "none",
        "copy_from_base": True,
    },
}

DEFAULT_WARDROBE_SEED: Dict[str, Dict[str, Any]] = {
    "hombre_base:acc:glasses": {"name": "Lentes de pasta", "player_enabled": True, "layer_anchor": "head", "recolor_mode": "none"},
    "hombre_base:acc:shades": {"name": "Lentes Oscuros", "player_enabled": True, "layer_anchor": "head", "recolor_mode": "none"},
    "hombre_base:hair:spiky": {"name": "Puntas / Pinchos", "player_enabled": True, "layer_anchor": "hair", "recolor_mode": "hair"},
    "hombre_base:hair:ponytail": {"name": "Coleta", "player_enabled": True, "layer_anchor": "hair", "recolor_mode": "hair"},
    "hombre_base:hair:beanie": {"name": "Gorro Beanie", "player_enabled": True, "layer_anchor": "hair", "recolor_mode": "hair"},
    "hombre_base:hair:hippie": {"name": "Melena Hippie", "player_enabled": True, "layer_anchor": "hair", "recolor_mode": "hair"},
    "hombre_base:hair:professor": {"name": "Corte Profesor", "player_enabled": False, "layer_anchor": "hair", "recolor_mode": "hair"},
    "hombre_base:facial:goatee": {"name": "Barba de candado", "player_enabled": True, "layer_anchor": "head", "recolor_mode": "hair"},
    "hombre_base:facial:mustache": {"name": "Bigote clásico", "player_enabled": True, "layer_anchor": "head", "recolor_mode": "hair"},
    "hombre_base:torso:hoodie": {"name": "Sudadera Hoodie", "player_enabled": True, "layer_anchor": "torso", "recolor_mode": "top", "paired_arm": "hoodie"},
    "hombre_base:torso:apron": {"name": "Mandil Cafetería", "player_enabled": True, "layer_anchor": "torso", "recolor_mode": "top", "paired_arm": "rolled"},
    "hombre_base:torso:tweed": {"name": "Saco Tweed", "player_enabled": False, "layer_anchor": "torso", "recolor_mode": "top", "paired_arm": "suit"},
    "hombre_base:arm:hoodie": {"name": "Mangas Hoodie", "player_enabled": True, "layer_anchor": "arm", "recolor_mode": "top"},
    "hombre_base:arm:rolled": {"name": "Mangas arremangadas", "player_enabled": True, "layer_anchor": "arm", "recolor_mode": "top"},
    "hombre_base:arm:suit": {"name": "Mangas de saco", "player_enabled": False, "layer_anchor": "arm", "recolor_mode": "top"},
    "hombre_base:leg:baggy": {"name": "Pantalón Baggy", "player_enabled": True, "layer_anchor": "leg", "recolor_mode": "bottom"},
    "hombre_base:shoe:boots": {"name": "Botas urbanas", "player_enabled": True, "layer_anchor": "shoe", "recolor_mode": "none"},
    "hombre_base:shoe:dress": {"name": "Zapatos formales", "player_enabled": False, "layer_anchor": "shoe", "recolor_mode": "none"},
    "mujer_base:acc:glasses": {"name": "Lentes de pasta", "player_enabled": True, "layer_anchor": "head", "recolor_mode": "none"},
    "mujer_base:acc:shades": {"name": "Lentes Oscuros", "player_enabled": True, "layer_anchor": "head", "recolor_mode": "none"},
    "mujer_base:hair:spiky": {"name": "Puntas / Pinchos", "player_enabled": True, "layer_anchor": "hair", "recolor_mode": "hair"},
    "mujer_base:hair:beanie": {"name": "Gorro Beanie", "player_enabled": True, "layer_anchor": "hair", "recolor_mode": "hair"},
    "mujer_base:hair:bun": {"name": "Chongo / Moño", "player_enabled": True, "layer_anchor": "hair", "recolor_mode": "hair"},
    "mujer_base:hair:ponytail": {"name": "Coleta Alta", "player_enabled": True, "layer_anchor": "hair", "recolor_mode": "hair"},
    "mujer_base:torso:cardigan": {"name": "Cárdigan Club", "player_enabled": True, "layer_anchor": "torso", "recolor_mode": "top", "paired_arm": "cardigan"},
    "mujer_base:torso:pop_top": {"name": "Top Pop", "player_enabled": True, "layer_anchor": "torso", "recolor_mode": "top", "paired_arm": "short"},
    "mujer_base:arm:cardigan": {"name": "Mangas Cárdigan", "player_enabled": True, "layer_anchor": "arm", "recolor_mode": "top"},
    "mujer_base:arm:short": {"name": "Mangas cortas", "player_enabled": True, "layer_anchor": "arm", "recolor_mode": "top"},
    "mujer_base:leg:slacks": {"name": "Pantalón de vestir", "player_enabled": True, "layer_anchor": "leg", "recolor_mode": "bottom"},
    "mujer_base:shoe:loafers": {"name": "Mocasines", "player_enabled": True, "layer_anchor": "shoe", "recolor_mode": "none"},
}

_SKIN_LABELS = ("Natural", "Claro Alt.", "Trigueño", "Moreno", "Oscuro")
_HAIR_LABELS = (
    "Castaño (original)",
    "Negro",
    "Rubio",
    "Pelirrojo",
    "Azul Indie",
    "Rosa Pop",
    "Verde Punk",
    "Morado Emo",
    "Canoso / Plateado",
)
_TOP_LABELS = (
    "Original",
    "Verde Campus",
    "Coral Pop",
    "Azul Varsity",
    "Rojo Urbano",
    "Vino Preppy",
    "Rosa Pastel",
    "Morado Retro",
    "Café Tweed",
    "Rosa Pop / Fucsia",
)
_BOTTOM_LABELS = (
    "Original",
    "Mezclilla Azul",
    "Índigo Oscuro",
    "Negro / Carbón",
    "Khaki / Café",
    "Vino / Borgoña",
    "Café Oscuro",
)

if str(GAME_ROOT) not in sys.path:
    sys.path.insert(0, str(GAME_ROOT))

from slacker_u import art_modular as _am  # noqa: E402

RGB = Tuple[int, int, int]


def load_palette() -> Tuple[List[str], List[RGB], Dict[RGB, int]]:
    hex_list: List[str] = []
    rgb_list: List[RGB] = []
    rgb_to_idx: Dict[RGB, int] = {}
    for line in PALETTE_HEX_FILE.read_text(encoding="utf-8").splitlines():
        s = line.strip().lstrip("#").upper()
        if len(s) == 6:
            rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
            hex_list.append(f"#{s}")
            rgb_list.append(rgb)
            rgb_to_idx[rgb] = len(hex_list)  # 1-based (0 = transparente)
    if len(hex_list) != 42:
        raise ValueError(f"Se esperaban 42 colores, se leyeron {len(hex_list)}")
    return hex_list, rgb_list, rgb_to_idx


def encode_image(
    path: Path,
    expected_size: Tuple[int, int],
    rgb_to_idx: Dict[RGB, int],
    label: str,
) -> List[int]:
    if not path.is_file():
        raise FileNotFoundError(f"Falta asset: {path}")
    im = Image.open(path).convert("RGBA")
    if im.size != expected_size:
        raise ValueError(f"{label}: tamano {im.size}, esperado {expected_size}")
    w, h = expected_size
    out: List[int] = []
    for y in range(h):
        for x in range(w):
            r, g, b, a = im.getpixel((x, y))
            if a == 0:
                out.append(0)
            elif a == 255:
                idx = rgb_to_idx.get((r, g, b))
                if idx is None:
                    raise ValueError(f"{label}: color fuera de paleta {(r, g, b)} en ({x},{y})")
                out.append(idx)
            else:
                raise ValueError(f"{label}: alfa no binario {a} en ({x},{y})")
    return out


def pixels_to_image(pixels: List[int], size: Tuple[int, int], rgb_list: List[RGB]) -> Image.Image:
    w, h = size
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for i, v in enumerate(pixels):
        if v == 0:
            continue
        r, g, b = rgb_list[v - 1]
        px[i % w, i // w] = (r, g, b, 255)
    return im


def count_image_diffs(a: Image.Image, b: Image.Image) -> int:
    if a.size != b.size:
        return a.width * a.height
    diffs = 0
    pa = a.load()
    pb = b.load()
    for y in range(a.height):
        for x in range(a.width):
            if pa[x, y] != pb[x, y]:
                diffs += 1
    return diffs


def _role_group_label(rel: str, role: str, d_low: str) -> Tuple[str, str, str]:
    name = Path(rel).stem
    is_var = "/variants/" in rel
    tag = " · Var" if is_var else ""
    nice = name
    for pfx in (f"{d_low}_", "shared_"):
        if nice.startswith(pfx):
            nice = nice[len(pfx) :]
    label_map = {
        "head_bald": "Cabeza pelona",
        "glasses": "Lentes",
        "hair": "Cabello",
        "facial_hair": "Vello facial",
        "waist": "Cintura / Falda",
        "torso": "Torso",
        "arm_far_idle": "Brazo lejos · idle",
        "arm_far_fwd": "Brazo lejos · frente",
        "arm_far_back": "Brazo lejos · atrás",
        "arm_near_idle": "Brazo cerca · idle",
        "arm_near_fwd": "Brazo cerca · frente",
        "arm_near_back": "Brazo cerca · atrás",
        "leg_far_idle": "Pierna lejos · idle",
        "leg_far_fwd": "Pierna lejos · frente",
        "leg_far_back": "Pierna lejos · atrás",
        "leg_near_idle": "Pierna cerca · idle",
        "leg_near_fwd": "Pierna cerca · frente",
        "leg_near_back": "Pierna cerca · atrás",
        "shoe_far": "Zapato lejos",
        "shoe_near": "Zapato cerca",
        "shoe_step_fwd": "Zapato paso · frente",
        "shoe_step_back": "Zapato paso · atrás",
        "shadow_base": "Sombra base",
    }
    group_map = {
        "head": "Cabeza",
        "hair": "Cabeza",
        "glasses": "Cabeza",
        "facial_hair": "Cabeza",
        "torso": "Torso",
        "arm": "Brazos",
        "waist": "Piernas",
        "leg": "Piernas",
        "shoe": "Zapatos",
        "shadow": "Sombra",
    }
    group = group_map.get(role, "Otros")
    label = label_map.get(nice, nice.replace("_", " ")) + tag
    mod_id = Path(rel).stem
    return mod_id, group, label


def _build_recolor_luts(src_base: str, target_base: str, appearance: dict) -> Optional[Dict[str, List[int]]]:
    """Devuelve LUTs 1-based (longitud 43: indice 0..42) por rol si el personaje usa recoloreo."""
    _base, skin_idx, _hs, hair_color_idx, top_color_idx, bottom_color_idx, _acc = _am._resolve_params(appearance)
    if skin_idx == 0 and hair_color_idx == 0 and top_color_idx == 0 and bottom_color_idx == 0 and src_base == target_base:
        return None
    sk_map = _am._skin_map(src_base, target_base, skin_idx)
    hr_map = _am._hair_map(src_base, hair_color_idx)
    tp_map = _am._top_map(src_base, top_color_idx)
    bt_map = _am._bottom_map(src_base, bottom_color_idx)

    def make_lut(fn) -> List[int]:
        lut = [0]
        for ci in range(42):
            lut.append(fn(ci) + 1)
        return lut

    luts: Dict[str, List[int]] = {
        "head": make_lut(lambda ci: 41 if ci == 41 else sk_map.get(ci, ci)),
        "hair": make_lut(lambda ci: hr_map.get(ci, ci)),
        "facial_hair": make_lut(lambda ci: hr_map.get(ci, ci)),
        "torso": make_lut(
            lambda ci: (
                tp_map[ci] if ci in tp_map else (bt_map[ci] if (ci in (25, 30) and ci in bt_map) else ci)
            )
            if src_base == "hombre_base"
            else (
                bt_map.get(ci, ci)
                if ci in (1, 25, 30, 31, 34)
                else (tp_map.get(ci, ci) if ci in (2, 3, 5, 6, 37) else (sk_map.get(ci, ci) if ci in (38, 39) else ci))
            )
        ),
        "arm": make_lut(
            lambda ci: (sk_map.get(ci, ci) if ci in (11, 12, 13, 14) else tp_map.get(ci, ci))
            if src_base == "hombre_base"
            else (sk_map.get(ci, ci) if ci in (38, 39, 40) else tp_map.get(ci, ci))
        ),
        "waist": make_lut(
            lambda ci: bt_map.get(ci, ci)
            if src_base == "hombre_base"
            else (
                bt_map.get(ci, ci)
                if ci in (1, 25, 30, 31, 34)
                else (sk_map.get(ci, ci) if ci in (38, 39, 40) else ci)
            )
        ),
        "leg": make_lut(
            lambda ci: bt_map.get(ci, ci)
            if src_base == "hombre_base"
            else (bt_map.get(ci, ci) if ci in (1, 25, 30, 31, 34) else sk_map.get(ci, ci))
        ),
        "shoe": list(range(43)),
        "glasses": list(range(43)),
        "shadow": list(range(43)),
    }
    return luts


def _resolve_module_for_view(
    rel: str,
    role: str,
    base: str,
    d_low: str,
    hair_style: str,
    torso_style: str,
    arm_style: str,
    bottom_style: str,
    shoe_style: str,
) -> str:
    if role == "hair":
        if hair_style in ("hippie", "professor", "bun", "beanie", "ponytail", "spiky"):
            cand = f"{base}/variants/hair_{hair_style}/{d_low}/{d_low}_hair.png"
            if (MODULES_DIR / cand).is_file():
                return cand
            if hair_style not in ("beanie", "ponytail", "spiky"):
                for fb in ("mujer_base", "hombre_base"):
                    cand2 = f"{fb}/variants/hair_{hair_style}/{d_low}/{d_low}_hair.png"
                    if (MODULES_DIR / cand2).is_file():
                        return cand2
        elif hair_style == "bob":
            cand = f"mujer_base/{d_low}/{d_low}_hair.png"
            if (MODULES_DIR / cand).is_file():
                return cand
        elif hair_style == "messy":
            cand = f"hombre_base/{d_low}/{d_low}_hair.png"
            if (MODULES_DIR / cand).is_file():
                return cand
        return rel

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
    cand = f"{base}/variants/{prefix}_{style}/{d_low}/{fname}"
    if (MODULES_DIR / cand).is_file():
        return cand
    return rel


def load_portrait_crops() -> Dict[str, List[int]]:
    if PORTRAIT_CROPS_FILE.is_file():
        raw = json.loads(PORTRAIT_CROPS_FILE.read_text(encoding="utf-8"))
        return {str(k): [int(v[0]), int(v[1]), int(v[2]), int(v[3])] for k, v in raw.items() if isinstance(v, list) and len(v) == 4}
    return {}


def save_portrait_crops(crops: Dict[str, List[int]]) -> None:
    PORTRAIT_CROPS_FILE.parent.mkdir(parents=True, exist_ok=True)
    PORTRAIT_CROPS_FILE.write_text(json.dumps(crops, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _component_spec_files(category: str, slug: str, base: Optional[str] = None) -> Tuple[List[str], List[str]]:
    spec = COMPONENT_SPECS[category]
    if category == "acc":
        return [f"se_{slug}.png"], [f"ne_{slug}.png"]
    se_files = list(spec["se_files"])
    ne_files = list(spec["ne_files"])
    if category == "leg" and base == "mujer_base":
        se_files = ["se_waist.png"] + se_files
        ne_files = ["ne_waist.png"] + ne_files
    return se_files, ne_files


def _parse_variant_folder(folder_name: str) -> Optional[Tuple[str, str]]:
    if folder_name == "busts":
        return None
    for cat, spec in COMPONENT_SPECS.items():
        pfx = spec["prefix"] + "_"
        if folder_name.startswith(pfx) and len(folder_name) > len(pfx):
            return cat, folder_name[len(pfx) :]
    return None


def _default_component_meta(base: str, category: str, slug: str) -> Dict[str, Any]:
    key = f"{base}:{category}:{slug}"
    seed = DEFAULT_WARDROBE_SEED.get(key)
    spec = COMPONENT_SPECS[category]
    if seed is not None:
        return {
            "name": str(seed["name"]),
            "player_enabled": bool(seed.get("player_enabled", True)),
            "layer_anchor": str(seed.get("layer_anchor", spec["default_anchor"])),
            "recolor_mode": str(seed.get("recolor_mode", spec["default_recolor"])),
            "paired_arm": seed.get("paired_arm"),
        }
    return {
        "name": slug.replace("_", " ").title(),
        "player_enabled": True,
        "layer_anchor": str(spec["default_anchor"]),
        "recolor_mode": str(spec["default_recolor"]),
        "paired_arm": None,
    }


def load_wardrobe_catalog() -> Dict[str, Any]:
    """Carga recipes/wardrobe_catalog.json; si no existe, lo inicializa desde DEFAULT_WARDROBE_SEED."""
    if WARDROBE_CATALOG_FILE.is_file():
        raw = json.loads(WARDROBE_CATALOG_FILE.read_text(encoding="utf-8"))
        if isinstance(raw, dict) and isinstance(raw.get("components"), dict):
            return raw
    comps: Dict[str, Dict[str, Any]] = {}
    for key, val in DEFAULT_WARDROBE_SEED.items():
        comps[key] = dict(val)
    data: Dict[str, Any] = {"version": 1, "components": comps}
    save_wardrobe_catalog(data)
    return data


def save_wardrobe_catalog(data: Dict[str, Any]) -> None:
    WARDROBE_CATALOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    WARDROBE_CATALOG_FILE.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def _backup_wardrobe_catalog(tag: str) -> Optional[Path]:
    if not WARDROBE_CATALOG_FILE.is_file():
        return None
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    bp = BACKUPS_DIR / f"{tag}_{stamp}" / "recipes" / "wardrobe_catalog.json"
    bp.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(WARDROBE_CATALOG_FILE, bp)
    return bp


def _detect_npc_component_users() -> Dict[str, List[str]]:
    """Devuelve mapa 'base:category:slug' -> lista de nombres de NPC que lo usan."""
    users: Dict[str, List[str]] = {}
    if not GAME_NPCS_JSON.is_file():
        return users
    npcs_cfg = json.loads(GAME_NPCS_JSON.read_text(encoding="utf-8"))

    def add_use(key: str, npc_name: str) -> None:
        lst = users.setdefault(key, [])
        if npc_name not in lst:
            lst.append(npc_name)

    for npc in npcs_cfg.get("npcs", []):
        app = npc.get("appearance", {})
        base = app.get("modular_base")
        if base not in VALID_BASES:
            continue
        npc_name = str(npc.get("name", npc.get("id", "NPC")))
        hs = str(app.get("hair_style", ""))
        if hs and hs not in ("messy", "bob"):
            add_use(f"{base}:hair:{hs}", npc_name)
        ts = str(app.get("torso_style", "default"))
        if ts and ts != "default":
            add_use(f"{base}:torso:{ts}", npc_name)
        arms = str(app.get("arm_style", "rolled" if ts == "apron" else "default"))
        if arms and arms != "default":
            add_use(f"{base}:arm:{arms}", npc_name)
        bs = str(app.get("bottom_style", "default"))
        if bs and bs != "default":
            add_use(f"{base}:leg:{bs}", npc_name)
        ss = str(app.get("shoe_style", "default"))
        if ss and ss != "default":
            add_use(f"{base}:shoe:{ss}", npc_name)
        fh = str(app.get("facial_hair", "none"))
        if fh and fh != "none":
            add_use(f"{base}:facial:{fh}", npc_name)
        acc_id = app.get("accessory_id")
        if acc_id and str(acc_id) != "none":
            add_use(f"{base}:acc:{acc_id}", npc_name)
        elif app.get("accessory_idx") == 1:
            add_use(f"{base}:acc:glasses", npc_name)
        elif app.get("accessory_idx") == 2:
            add_use(f"{base}:acc:shades", npc_name)
    return users


def _build_recolor_presets() -> Dict[str, Any]:
    """Exporta mapas exactos de recoloreo desde art_modular.py para el Probador de Maniqui."""
    def _str_map(raw: Dict[int, int]) -> Dict[str, int]:
        # indices 1-based para coincidir con el canvas del editor (0=transparente)
        return {str(k + 1): int(v + 1) for k, v in raw.items()}

    bases_out: Dict[str, Any] = {}
    for base in VALID_BASES:
        skin_entries = []
        for i in range(len(_am.MODULAR_SKIN_RAMPS[base])):
            lbl = _SKIN_LABELS[i] if i < len(_SKIN_LABELS) else f"Piel {i}"
            skin_entries.append({"idx": i, "label": lbl, "map": _str_map(_am._skin_map(base, base, i))})
        hair_entries = []
        for i in range(len(_am.MODULAR_HAIR_RAMPS)):
            lbl = _HAIR_LABELS[i] if i < len(_HAIR_LABELS) else f"Pelo {i}"
            hair_entries.append({"idx": i, "label": lbl, "map": _str_map(_am._hair_map(base, i))})
        top_entries = []
        for i in range(len(_am.MODULAR_TOP_RAMPS)):
            lbl = _TOP_LABELS[i] if i < len(_TOP_LABELS) else f"Top {i}"
            top_entries.append({"idx": i, "label": lbl, "map": _str_map(_am._top_map(base, i))})
        bottom_entries = []
        for i in range(len(_am.MODULAR_BOTTOM_RAMPS)):
            lbl = _BOTTOM_LABELS[i] if i < len(_BOTTOM_LABELS) else f"Pantalón {i}"
            bottom_entries.append({"idx": i, "label": lbl, "map": _str_map(_am._bottom_map(base, i))})
        bases_out[base] = {
            "skin": skin_entries,
            "hair": hair_entries,
            "top": top_entries,
            "bottom": bottom_entries,
        }
    return bases_out


def _scan_wardrobe_components(
    rgb_to_idx: Dict[RGB, int],
    assets_modules: Dict[str, List[int]],
) -> List[dict]:
    catalog_data = load_wardrobe_catalog()
    meta_map = catalog_data.get("components", {})
    npc_users = _detect_npc_component_users()
    cat_order = {c: i for i, c in enumerate(("hair", "acc", "facial", "torso", "arm", "leg", "shoe"))}

    items: List[dict] = []
    for base in VALID_BASES:
        var_root = MODULES_DIR / base / "variants"
        if not var_root.is_dir():
            continue
        for entry in sorted(var_root.iterdir()):
            if not entry.is_dir():
                continue
            parsed = _parse_variant_folder(entry.name)
            if parsed is None:
                continue
            cat, slug = parsed
            spec = COMPONENT_SPECS[cat]
            key = f"{base}:{cat}:{slug}"
            raw_meta = meta_map.get(key)
            meta = dict(_default_component_meta(base, cat, slug))
            if isinstance(raw_meta, dict):
                meta.update({k: v for k, v in raw_meta.items() if v is not None or k == "paired_arm"})

            files_se: List[dict] = []
            files_ne: List[dict] = []
            for d_low, out_list in (("se", files_se), ("ne", files_ne)):
                ddir = entry / d_low
                if not ddir.is_dir():
                    continue
                for p in sorted(ddir.glob("*.png")):
                    rel = f"{base}/variants/{entry.name}/{d_low}/{p.name}"
                    if rel not in assets_modules:
                        assets_modules[rel] = encode_image(p, SPRITE_SIZE, rgb_to_idx, rel)
                    raw_role = _am._module_role(rel)
                    file_role = spec["role"] if raw_role == "other" else raw_role
                    mod_id, _grp, lbl = _role_group_label(rel, file_role, d_low)
                    out_list.append(
                        {
                            "rel": rel,
                            "id": mod_id,
                            "label": lbl.replace(" · Var", ""),
                            "role": file_role,
                        }
                    )
                out_list.sort(key=lambda item: (0 if item["role"] == "waist" else 1, item["id"]))

            if not files_se and not files_ne:
                continue
            items.append(
                {
                    "key": key,
                    "base": base,
                    "category": cat,
                    "slug": slug,
                    "folder": entry.name,
                    "name": str(meta["name"]),
                    "player_enabled": bool(meta["player_enabled"]),
                    "layer_anchor": str(meta["layer_anchor"]),
                    "recolor_mode": str(meta["recolor_mode"]),
                    "paired_arm": meta.get("paired_arm") or None,
                    "has_ne": bool(spec["has_ne"] and len(files_ne) > 0),
                    "npc_users": list(npc_users.get(key, [])),
                    "files": {"se_sw": files_se, "ne_nw": files_ne},
                }
            )

    items.sort(key=lambda c: (0 if c["base"] == "hombre_base" else 1, cat_order.get(c["category"], 9), c["name"].lower()))
    return items


def _ensure_base_modules_loaded(
    recipes: Dict[Tuple[str, str], dict],
    rgb_to_idx: Dict[RGB, int],
    assets_modules: Dict[str, List[int]],
) -> None:
    for base in VALID_BASES:
        for rk in ("se_sw", "ne_nw"):
            data = recipes[(base, rk)]
            for _d_name, frames_dict in data.get("frames", {}).items():
                for _f_name, layers in frames_dict.items():
                    for entry in layers:
                        rel = entry["module"]
                        if rel not in assets_modules:
                            assets_modules[rel] = encode_image(MODULES_DIR / rel, SPRITE_SIZE, rgb_to_idx, rel)


def _default_crop_for(bust_id: str, base: str) -> List[int]:
    if bust_id == "bruno":
        return [25, 19, 60, 60]
    if bust_id == "maya":
        return [18, 17, 60, 60]
    if bust_id == "mujer_base" or base == "mujer_base":
        return [8, 10, 60, 60]
    return [26, 17, 60, 60]


def _find_bust_rel(bust_id: str, base: str) -> Tuple[str, List[int]]:
    """Devuelve (rel_desde_ROOT, portrait_crop [cx, cy, cw, ch])."""
    crops = load_portrait_crops()
    crop = list(crops.get(bust_id) or _default_crop_for(bust_id, base))
    if bust_id == "hombre_base":
        return "fase0_base/hombre_base_busto_96x112.png", crop
    if bust_id == "mujer_base":
        return "fase0_base/mujer_base_busto_96x112.png", crop
    for ch in (base, "hombre_base", "mujer_base"):
        rel = f"modular_v1/modules/{ch}/variants/busts/{bust_id}_busto_96x112.png"
        if (ROOT / rel).is_file():
            return rel, crop
    fallback = f"fase0_base/{base}_busto_96x112.png"
    return fallback, crop


def _build_view_entry(
    base: str,
    recipe_key: str,
    recipe_data: dict,
    appearance: dict,
    is_npc: bool,
    rgb_to_idx: Dict[RGB, int],
    assets_modules: Dict[str, List[int]],
    shared_counts: Dict[str, int],
) -> dict:
    primary_dir = "NE" if recipe_key == "ne_nw" else "SE"
    mirror_dir = "NW" if recipe_key == "ne_nw" else "SW"
    d_low = primary_dir.lower()

    _base, _skin, hair_style, _hc, _tc, _bc, acc_idx = _am._resolve_params(appearance)
    torso_style, arm_style, bottom_style, shoe_style, facial_hair, _bust_id = _am._resolve_variant_params(appearance)

    # Resolver frames efectivos (sustituye variantes e inserta lentes y vello facial tras cabeza)
    eff_frames: Dict[str, Dict[str, List[dict]]] = {}
    used_rels: List[str] = []
    seen_rels: set[str] = set()
    rel_roles: Dict[str, str] = {}

    g_rel: Optional[str] = None
    if acc_idx in (1, 2):
        acc_slug = "glasses" if acc_idx == 1 else "shades"
        for ch in (base, "hombre_base"):
            cand = f"{ch}/variants/acc_{acc_slug}/{d_low}/{d_low}_{acc_slug}.png"
            if (MODULES_DIR / cand).is_file():
                g_rel = cand
                break

    f_rel: Optional[str] = None
    if primary_dir == "SE" and facial_hair and facial_hair != "none":
        for ch in (base, "hombre_base"):
            cand = f"{ch}/variants/facial_{facial_hair}/se/se_facial_hair.png"
            if (MODULES_DIR / cand).is_file():
                f_rel = cand
                break

    for d_name, frames_dict in recipe_data["frames"].items():
        eff_frames[d_name] = {}
        for f_name, layers in frames_dict.items():
            new_layers: List[dict] = []
            for entry in layers:
                orig_rel = entry["module"]
                role = _am._module_role(orig_rel)
                eff_rel = _resolve_module_for_view(
                    orig_rel, role, base, d_low, hair_style, torso_style, arm_style, bottom_style, shoe_style
                )
                if eff_rel not in assets_modules:
                    assets_modules[eff_rel] = encode_image(MODULES_DIR / eff_rel, SPRITE_SIZE, rgb_to_idx, eff_rel)
                rel_roles[eff_rel] = role
                if d_name == primary_dir and eff_rel not in seen_rels:
                    seen_rels.add(eff_rel)
                    used_rels.append(eff_rel)
                item = dict(entry)
                item["module"] = eff_rel
                item["role"] = role
                new_layers.append(item)

                if role == "head" and g_rel is not None:
                    if g_rel not in assets_modules:
                        assets_modules[g_rel] = encode_image(MODULES_DIR / g_rel, SPRITE_SIZE, rgb_to_idx, g_rel)
                    rel_roles[g_rel] = "glasses"
                    if d_name == primary_dir and g_rel not in seen_rels:
                        seen_rels.add(g_rel)
                        used_rels.append(g_rel)
                    new_layers.append(
                        {
                            "module": g_rel,
                            "dx": int(entry.get("dx", 0)),
                            "dy": int(entry.get("dy", 0)),
                            "flip_x": bool(entry.get("flip_x", False)),
                            "role": "glasses",
                        }
                    )

                if role == "head" and f_rel is not None:
                    if f_rel not in assets_modules:
                        assets_modules[f_rel] = encode_image(MODULES_DIR / f_rel, SPRITE_SIZE, rgb_to_idx, f_rel)
                    rel_roles[f_rel] = "facial_hair"
                    if d_name == primary_dir and f_rel not in seen_rels:
                        seen_rels.add(f_rel)
                        used_rels.append(f_rel)
                    new_layers.append(
                        {
                            "module": f_rel,
                            "dx": int(entry.get("dx", 0)),
                            "dy": int(entry.get("dy", 0)),
                            "flip_x": bool(entry.get("flip_x", False)),
                            "role": "facial_hair",
                        }
                    )
            eff_frames[d_name][f_name] = new_layers

    # Ordenar lista de modulos por grupo logico
    group_order = {"Cabeza": 0, "Torso": 1, "Brazos": 2, "Piernas": 3, "Zapatos": 4, "Sombra": 5, "Otros": 6}
    mod_items: List[dict] = []
    for rel in used_rels:
        role = rel_roles[rel]
        mod_id, group, label = _role_group_label(rel, role, d_low)
        shared_counts[rel] = shared_counts.get(rel, 0) + 1
        mod_items.append(
            {
                "rel": rel,
                "id": mod_id,
                "group": group,
                "label": label,
                "role": role,
                "is_variant": "/variants/" in rel,
            }
        )
    mod_items.sort(key=lambda m: (group_order.get(m["group"], 9), m["label"]))

    luts = _build_recolor_luts(base, base, appearance) if is_npc else None
    per_mod_luts: Optional[Dict[str, List[int]]] = None
    if luts is not None:
        per_mod_luts = {}
        for m in mod_items:
            role = m["role"]
            if role in luts:
                per_mod_luts[m["rel"]] = luts[role]

    return {
        "recipe_key": recipe_key,
        "primary_dir": primary_dir,
        "mirror_dir": mirror_dir,
        "z_order": recipe_data.get("z_order", []),
        "animations": recipe_data.get("animations", {"walk": ["f1", "f2", "f3", "f2"], "step_ms": 110}),
        "frames": eff_frames,
        "modules": mod_items,
        "has_recolor": luts is not None,
        "recolor_luts": per_mod_luts,
    }


def build_studio_catalog() -> dict:
    palette_hex, _rgb_list, rgb_to_idx = load_palette()

    recipes: Dict[Tuple[str, str], dict] = {}
    for ch in ("hombre_base", "mujer_base"):
        for rk in ("se_sw", "ne_nw"):
            rp = RECIPES_DIR / f"{ch}_{rk}.json"
            recipes[(ch, rk)] = json.loads(rp.read_text(encoding="utf-8"))

    # Recopilar personajes: protagonistas base + todos los NPCs modulares en npcs.json
    raw_chars: List[dict] = [
        {
            "id": "hombre_base",
            "name": "Hombre BASE",
            "subtitle": "Protagonista masculino",
            "base": "hombre_base",
            "is_npc": False,
            "appearance": {
                "modular_base": "hombre_base",
                "skin_idx": 0,
                "hair_style": "messy",
                "hair_color_idx": 0,
                "top_color_idx": 0,
                "bottom_color_idx": 0,
            },
            "bust_id": "hombre_base",
        },
        {
            "id": "mujer_base",
            "name": "Mujer BASE",
            "subtitle": "Protagonista femenina",
            "base": "mujer_base",
            "is_npc": False,
            "appearance": {
                "modular_base": "mujer_base",
                "skin_idx": 0,
                "hair_style": "bob",
                "hair_color_idx": 0,
                "top_color_idx": 0,
                "bottom_color_idx": 0,
            },
            "bust_id": "mujer_base",
        },
    ]

    if GAME_NPCS_JSON.is_file():
        npcs_cfg = json.loads(GAME_NPCS_JSON.read_text(encoding="utf-8"))
        for npc in npcs_cfg.get("npcs", []):
            app = npc.get("appearance", {})
            mbase = app.get("modular_base")
            if mbase in ("hombre_base", "mujer_base"):
                nid = str(npc["id"])
                role = str(npc.get("role", "NPC"))
                tribe = str(npc.get("tribe", ""))
                raw_chars.append(
                    {
                        "id": nid,
                        "name": str(npc.get("name", nid)),
                        "subtitle": f"{role} ({tribe})" if tribe else role,
                        "base": mbase,
                        "is_npc": True,
                        "appearance": dict(app),
                        "bust_id": str(app.get("bust_id") or nid),
                    }
                )

    assets_modules: Dict[str, List[int]] = {}
    assets_busts: Dict[str, List[int]] = {}
    bust_entries: List[dict] = []
    seen_bust_rels: set[str] = set()
    shared_counts: Dict[str, int] = {}
    characters_out: List[dict] = []

    for rc in raw_chars:
        base = rc["base"]
        app = rc["appearance"]
        se_view = _build_view_entry(
            base, "se_sw", recipes[(base, "se_sw")], app, rc["is_npc"], rgb_to_idx, assets_modules, shared_counts
        )
        ne_view = _build_view_entry(
            base, "ne_nw", recipes[(base, "ne_nw")], app, rc["is_npc"], rgb_to_idx, assets_modules, shared_counts
        )

        bust_rel, portrait_crop = _find_bust_rel(rc["bust_id"], base)
        if bust_rel not in assets_busts:
            assets_busts[bust_rel] = encode_image(ROOT / bust_rel, BUST_SIZE, rgb_to_idx, bust_rel)
        if bust_rel not in seen_bust_rels:
            seen_bust_rels.add(bust_rel)
            bust_entries.append(
                {
                    "id": rc["bust_id"],
                    "rel": bust_rel,
                    "label": rc["name"],
                    "char_id": rc["id"],
                    "w": BUST_SIZE[0],
                    "h": BUST_SIZE[1],
                    "portrait_crop": portrait_crop,
                }
            )

        characters_out.append(
            {
                "id": rc["id"],
                "name": rc["name"],
                "subtitle": rc["subtitle"],
                "base": base,
                "is_npc": rc["is_npc"],
                "views": {
                    "se_sw": se_view,
                    "ne_nw": ne_view,
                },
                "bust": {
                    "id": rc["bust_id"],
                    "rel": bust_rel,
                    "label": f"{rc['name']} ({BUST_SIZE[0]}x{BUST_SIZE[1]})",
                    "w": BUST_SIZE[0],
                    "h": BUST_SIZE[1],
                    "portrait_crop": portrait_crop,
                },
            }
        )

    # Escanear todos los componentes de ropa/accesorios (y asegurar modulos base en assets_modules)
    _ensure_base_modules_loaded(recipes, rgb_to_idx, assets_modules)
    wardrobe_components = _scan_wardrobe_components(rgb_to_idx, assets_modules)
    component_categories = [
        {
            "id": cat,
            "label": spec["label"],
            "prefix": spec["prefix"],
            "role": spec["role"],
            "has_ne": bool(spec["has_ne"]),
            "default_anchor": spec["default_anchor"],
            "default_recolor": spec["default_recolor"],
            "copy_from_base": bool(spec["copy_from_base"]),
        }
        for cat, spec in COMPONENT_SPECS.items()
    ]
    base_recipes_out = {
        base: {
            "se_sw": recipes[(base, "se_sw")],
            "ne_nw": recipes[(base, "ne_nw")],
        }
        for base in VALID_BASES
    }
    recolor_presets = _build_recolor_presets()

    # Escanear muebles y assets isometricos (modular_v1/furniture/)
    assets_furniture: Dict[str, List[int]] = {}
    furniture_items = _scan_furniture_items(rgb_to_idx, assets_furniture, include_hidden=False)
    hidden_furn_items = [
        it for it in _scan_furniture_items(rgb_to_idx, assets_furniture, include_hidden=True)
        if it.get("hidden_in_furniture")
    ]
    hidden_by_id = {it["id"]: it for it in hidden_furn_items}
    pet_items = [it for it in hidden_furn_items if not it.get("pet_frame_of")]
    for pet in pet_items:
        raw_pframes = pet.get("pet_frames") if isinstance(pet.get("pet_frames"), list) else []
        resolved_frames: List[dict] = []
        for entry in raw_pframes:
            if isinstance(entry, dict) and entry.get("id"):
                fid = str(entry["id"])
                lbl = str(entry.get("label") or fid)
            elif isinstance(entry, str) and entry:
                fid = entry
                lbl = fid
            else:
                continue
            fit = hidden_by_id.get(fid)
            if not fit:
                continue
            resolved_frames.append(
                {
                    "id": fit["id"],
                    "label": lbl,
                    "name": fit["name"],
                    "w": fit["w"],
                    "h": fit["h"],
                    "anchor": fit["anchor"],
                    "tiles": fit["tiles"],
                    "floor_shadow": fit["floor_shadow"],
                    "room": fit["room"],
                    "category": fit["category"],
                    "rel": fit["rel"],
                    "is_pet": True,
                    "pet_parent": pet["id"],
                }
            )
        if not resolved_frames:
            resolved_frames = [
                {
                    "id": pet["id"],
                    "label": "f0 · Reposo",
                    "name": pet["name"],
                    "w": pet["w"],
                    "h": pet["h"],
                    "anchor": pet["anchor"],
                    "tiles": pet["tiles"],
                    "floor_shadow": pet["floor_shadow"],
                    "room": pet["room"],
                    "category": pet["category"],
                    "rel": pet["rel"],
                    "is_pet": True,
                    "pet_parent": pet["id"],
                }
            ]
        subtitle = (
            f"Mascota animada ({len(resolved_frames)} frames editables)"
            if len(resolved_frames) > 1
            else "Mascota del campus (editable)"
        )
        characters_out.append(
            {
                "id": pet["id"],
                "name": pet["name"],
                "subtitle": subtitle,
                "base": "pet",
                "is_npc": False,
                "is_pet": True,
                "furn_id": pet["id"],
                "w": pet["w"],
                "h": pet["h"],
                "anchor": pet["anchor"],
                "tiles": pet["tiles"],
                "floor_shadow": pet["floor_shadow"],
                "room": pet["room"],
                "category": pet["category"],
                "rel": pet["rel"],
                "pet_frames": resolved_frames,
            }
        )

    # Marcar modulos compartidos por mas de 1 vista/personaje (informativo en UI)
    for ch in characters_out:
        if ch.get("is_pet") or "views" not in ch:
            continue
        for vk in ("se_sw", "ne_nw"):
            for m in ch["views"][vk]["modules"]:
                m["shared"] = shared_counts.get(m["rel"], 0) > 1

    # Frames de referencia ensamblados para Calca/Ref
    ref_frames: List[dict] = []
    for base_id, base_lbl in (("hombre_base", "Hombre BASE"), ("mujer_base", "Mujer BASE")):
        for d_low in ("se", "ne"):
            fdir = ASSEMBLED_DIR / base_id / d_low
            for fn in ("f0", "f1", "f2", "f3"):
                fp = fdir / f"{fn}.png"
                if fp.is_file():
                    ref_frames.append(
                        {
                            "id": f"ref_{base_id}_{d_low}_{fn}",
                            "group": f"{base_lbl} · {d_low.upper()}",
                            "label": f"{base_lbl} {d_low.upper()} {fn}",
                            "pixels": encode_image(fp, SPRITE_SIZE, rgb_to_idx, f"assembled/{base_id}/{d_low}/{fn}.png"),
                        }
                    )

    hash_src = json.dumps(
        {
            "m": sorted(assets_modules.keys()),
            "b": sorted(assets_busts.keys()),
            "c": [c["id"] for c in characters_out],
            "w": [w["key"] for w in wardrobe_components],
            "f": [f["id"] for f in furniture_items],
        },
        separators=(",", ":"),
    ).encode("utf-8")
    build_hash = hashlib.sha1(hash_src).hexdigest()[:8]

    return {
        "format": "slacker_u_studio_catalog_v2",
        "build_hash": build_hash,
        "canvas": [SPRITE_SIZE[0], SPRITE_SIZE[1]],
        "bust_canvas": [BUST_SIZE[0], BUST_SIZE[1]],
        "anchor": [20, 68],
        "palette": palette_hex,
        "characters": characters_out,
        "busts_list": bust_entries,
        "assets_modules": assets_modules,
        "assets_busts": assets_busts,
        "ref_frames": ref_frames,
        "wardrobe_components": wardrobe_components,
        "component_categories": component_categories,
        "base_recipes": base_recipes_out,
        "recolor_presets": recolor_presets,
        "furniture_items": furniture_items,
        "assets_furniture": assets_furniture,
        "furniture_rooms": [{"id": rid, "label": rlbl} for rid, rlbl in FURNITURE_ROOMS],
        "furniture_categories": [{"id": cid, "label": clbl} for cid, clbl in FURNITURE_CATEGORIES],
        "rooms_studio": load_rooms_studio_data() if GAME_ROOMS_JSON.is_file() else None,
    }


def _validate_pixel_array(pixels: Any, expected_len: int, label: str) -> None:
    if not isinstance(pixels, list) or len(pixels) != expected_len:
        raise ValueError(f"{label}: longitud invalida (esperada {expected_len})")
    for i, v in enumerate(pixels):
        if type(v) is not int or v < 0 or v > 42:
            raise ValueError(f"{label}: indice de paleta invalido {v!r} en posicion {i}")


def apply_studio_edits(
    payload: dict,
    dry_run: bool = False,
    rebuild_html: bool = True,
) -> dict:
    """Valida y aplica cambios de modulos 40x72 y/o bustos 96x112 al disco y al juego."""
    fmt = payload.get("format")
    if fmt not in (FORMAT_V2, FORMAT_LEGACY_V1):
        raise ValueError(f"Formato invalido: {fmt!r} (esperado {FORMAT_V2!r} o {FORMAT_LEGACY_V1!r})")

    _hex, rgb_list, _r2i = load_palette()
    modules_in = payload.get("modules") or {}
    busts_in = payload.get("busts") or {}
    crops_in = payload.get("portrait_crops") or {}
    furn_in = payload.get("furniture") or {}
    furn_meta_in = payload.get("furniture_meta") or {}
    if not all(isinstance(x, dict) for x in (modules_in, busts_in, crops_in, furn_in, furn_meta_in)):
        raise ValueError("'modules', 'busts', 'portrait_crops', 'furniture' y 'furniture_meta' deben ser diccionarios.")
    if not modules_in and not busts_in and not crops_in and not furn_in and not furn_meta_in:
        raise ValueError("No se recibieron modulos, bustos, encuadres ni muebles para guardar.")

    mod_root_resolved = MODULES_DIR.resolve()
    fase0_resolved = FASE0_DIR.resolve()
    mod_len = SPRITE_SIZE[0] * SPRITE_SIZE[1]
    bust_len = BUST_SIZE[0] * BUST_SIZE[1]

    validated_mods: Dict[str, Tuple[Path, Image.Image, int]] = {}
    for rel, pixels in modules_in.items():
        norm = str(rel).replace("\\", "/")
        if norm.startswith("/") or ".." in Path(norm).parts:
            raise ValueError(f"Ruta de modulo invalida: {rel}")
        target = (MODULES_DIR / norm).resolve()
        if not str(target).startswith(str(mod_root_resolved)):
            raise ValueError(f"Ruta de modulo fuera de modules/: {rel}")
        if not target.is_file():
            raise ValueError(f"Modulo desconocido (no existe en disco): {rel}")
        _validate_pixel_array(pixels, mod_len, norm)
        new_im = pixels_to_image(pixels, SPRITE_SIZE, rgb_list)
        old_im = Image.open(target).convert("RGBA")
        validated_mods[norm] = (target, new_im, count_image_diffs(old_im, new_im))

    validated_busts: Dict[str, Tuple[Path, Image.Image, int]] = {}
    for rel, pixels in busts_in.items():
        norm = str(rel).replace("\\", "/")
        if norm.startswith("/") or ".." in Path(norm).parts:
            raise ValueError(f"Ruta de busto invalida: {rel}")
        target = (ROOT / norm).resolve()
        in_fase0 = str(target).startswith(str(fase0_resolved))
        in_mods = str(target).startswith(str(mod_root_resolved))
        if not (in_fase0 or in_mods):
            raise ValueError(f"Ruta de busto fuera de carpetas permitidas: {rel}")
        if not target.is_file():
            raise ValueError(f"Busto desconocido (no existe en disco): {rel}")
        _validate_pixel_array(pixels, bust_len, norm)
        new_im = pixels_to_image(pixels, BUST_SIZE, rgb_list)
        old_im = Image.open(target).convert("RGBA")
        validated_busts[norm] = (target, new_im, count_image_diffs(old_im, new_im))

    changed_mods = {r: info for r, info in validated_mods.items() if info[2] > 0}
    changed_busts = {r: info for r, info in validated_busts.items() if info[2] > 0}

    existing_crops = load_portrait_crops()
    validated_crops: Dict[str, List[int]] = {}
    changed_crops: Dict[str, List[int]] = {}
    for bid, raw_c in crops_in.items():
        if not isinstance(raw_c, list) or len(raw_c) != 4 or not all(type(v) is int for v in raw_c):
            raise ValueError(f"portrait_crops[{bid}]: formato invalido (esperado [cx, cy, cw, ch] enteros)")
        cx, cy, cw, ch = raw_c
        if cw != ch or not (48 <= cw <= 68):
            raise ValueError(f"portrait_crops[{bid}]: tamano invalido {cw}x{ch} (cuadrado 48..68)")
        if not (0 <= cx <= BUST_SIZE[0] - cw and 0 <= cy <= BUST_SIZE[1] - ch):
            raise ValueError(f"portrait_crops[{bid}]: fuera de rango 96x112: {raw_c}")
        validated_crops[str(bid)] = [cx, cy, cw, ch]
        if existing_crops.get(str(bid)) != [cx, cy, cw, ch]:
            changed_crops[str(bid)] = [cx, cy, cw, ch]

    furn_root_resolved = FURNITURE_DIR.resolve()
    validated_furn: Dict[str, Tuple[Path, Image.Image, int]] = {}
    for fid, pixels in furn_in.items():
        fid_s = str(fid).strip()
        if not SLUG_RE.match(fid_s):
            raise ValueError(f"ID de mueble invalido: {fid!r}")
        target = (FURNITURE_DIR / f"{fid_s}.png").resolve()
        if not str(target).startswith(str(furn_root_resolved)) or not target.is_file():
            raise ValueError(f"Mueble desconocido (no existe en disco): {fid_s}")
        old_im = Image.open(target).convert("RGBA")
        _validate_pixel_array(pixels, old_im.width * old_im.height, f"furniture/{fid_s}.png")
        new_im = pixels_to_image(pixels, old_im.size, rgb_list)
        validated_furn[fid_s] = (target, new_im, count_image_diffs(old_im, new_im))
    changed_furn = {fid: info for fid, info in validated_furn.items() if info[2] > 0}

    furn_cat = load_furniture_catalog()
    furn_items_map = furn_cat.setdefault("items", {})
    changed_furn_meta: Dict[str, dict] = {}
    for fid, raw_m in furn_meta_in.items():
        fid_s = str(fid).strip()
        target = (FURNITURE_DIR / f"{fid_s}.png").resolve()
        if not SLUG_RE.match(fid_s) or not target.is_file() or not isinstance(raw_m, dict):
            raise ValueError(f"furniture_meta[{fid_s}]: invalido")
        im_sz = Image.open(target).size
        cur = dict(furn_items_map.get(fid_s) or {"name": fid_s, "room": "dorm", "category": "furniture", "anchor": [im_sz[0] // 2, im_sz[1] // 2], "tiles": [1, 1], "floor_shadow": None})
        nxt = dict(cur)
        if "anchor" in raw_m:
            anc = raw_m["anchor"]
            if not isinstance(anc, list) or len(anc) != 2 or not all(type(v) is int for v in anc):
                raise ValueError(f"furniture_meta[{fid_s}].anchor invalido: {anc!r}")
            if not (0 <= anc[0] <= im_sz[0] and 0 <= anc[1] <= im_sz[1]):
                raise ValueError(f"furniture_meta[{fid_s}].anchor fuera de {im_sz}: {anc!r}")
            nxt["anchor"] = [anc[0], anc[1]]
        if nxt != cur:
            changed_furn_meta[fid_s] = nxt

    result: Dict[str, Any] = {
        "ok": True,
        "dry_run": dry_run,
        "validated_modules": len(validated_mods),
        "validated_busts": len(validated_busts),
        "validated_furniture": len(validated_furn),
        "changed_modules": {r: info[2] for r, info in sorted(changed_mods.items())},
        "changed_busts": {r: info[2] for r, info in sorted(changed_busts.items())},
        "changed_crops": dict(sorted(changed_crops.items())),
        "changed_furniture": {fid: info[2] for fid, info in sorted(changed_furn.items())},
        "changed_furniture_meta": sorted(changed_furn_meta.keys()),
        "backup_dir": None,
        "game_json_kb": round(GAME_MODULAR_JSON.stat().st_size / 1024.0, 1) if GAME_MODULAR_JSON.is_file() else 0.0,
    }

    if dry_run or (not changed_mods and not changed_busts and not changed_crops and not changed_furn and not changed_furn_meta):
        return result

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = BACKUPS_DIR / f"studio_{stamp}"
    for rel, (target, new_im, _) in sorted(changed_mods.items()):
        bp = backup_dir / "modules" / rel
        bp.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(target, bp)
        new_im.save(target, format="PNG")
    for rel, (target, new_im, _) in sorted(changed_busts.items()):
        bp = backup_dir / "busts" / rel
        bp.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(target, bp)
        new_im.save(target, format="PNG")
    for fid, (target, new_im, _) in sorted(changed_furn.items()):
        bp = backup_dir / "furniture" / f"{fid}.png"
        bp.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(target, bp)
        new_im.save(target, format="PNG")
    if changed_crops:
        if PORTRAIT_CROPS_FILE.is_file():
            bp = backup_dir / "recipes" / "portrait_crops.json"
            bp.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(PORTRAIT_CROPS_FILE, bp)
        merged_crops = dict(existing_crops)
        merged_crops.update(changed_crops)
        save_portrait_crops(merged_crops)
    if changed_furn_meta:
        if FURNITURE_CATALOG_FILE.is_file():
            bp = backup_dir / "recipes" / "furniture_catalog.json"
            bp.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(FURNITURE_CATALOG_FILE, bp)
        for fid, nxt in changed_furn_meta.items():
            furn_items_map[fid] = nxt
        save_furniture_catalog(furn_cat)
    result["backup_dir"] = str(backup_dir)

    py = sys.executable
    # Re-ensamblar recetas base si se editaron modulos base (no variantes)
    recompose_targets: set[Tuple[str, str]] = set()
    for rel in changed_mods:
        parts = rel.split("/")
        if len(parts) >= 3 and parts[0] in ("hombre_base", "mujer_base") and parts[1] in ("se", "ne"):
            rk = "se_sw" if parts[1] == "se" else "ne_nw"
            recompose_targets.add((parts[0], rk))
    for ch, rk in sorted(recompose_targets):
        cmd = [py, str(MOD_ROOT / "compose_sprites.py"), "--character", ch, "--recipe", rk]
        if rk == "se_sw":
            cmd.append("--allow-ref-diff")
        res = subprocess.run(cmd, cwd=str(MOD_ROOT), capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Error en compose_sprites ({ch}/{rk}): {res.stderr or res.stdout}")

    # Exportar paquete compacto del juego (modular_chars.json) con respaldo e historico
    res_exp = subprocess.run(
        [py, str(MOD_ROOT / "export_to_game.py"), "--source", "studio"],
        cwd=str(MOD_ROOT),
        capture_output=True,
        text=True,
    )
    if res_exp.returncode != 0:
        raise RuntimeError(f"Error en export_to_game.py: {res_exp.stderr or res_exp.stdout}")
    if res_exp.stdout.strip():
        result["history_log"] = res_exp.stdout.strip()
    if GAME_MODULAR_JSON.is_file():
        result["game_json_kb"] = round(GAME_MODULAR_JSON.stat().st_size / 1024.0, 1)

    if rebuild_html:
        res_html = subprocess.run([py, str(MOD_ROOT / "build_pixel_editor.py")], cwd=str(MOD_ROOT), capture_output=True, text=True)
        if res_html.returncode != 0:
            raise RuntimeError(f"Error en build_pixel_editor.py: {res_html.stderr or res_html.stdout}")

    return result


def _run_export_and_rebuild(source_tag: str) -> None:
    py = sys.executable
    res_exp = subprocess.run(
        [py, str(MOD_ROOT / "export_to_game.py"), "--source", source_tag, "--no-validation"],
        cwd=str(MOD_ROOT),
        capture_output=True,
        text=True,
    )
    if res_exp.returncode != 0:
        raise RuntimeError(f"Error en export_to_game.py: {res_exp.stderr or res_exp.stdout}")
    res_html = subprocess.run(
        [py, str(MOD_ROOT / "build_pixel_editor.py")],
        cwd=str(MOD_ROOT),
        capture_output=True,
        text=True,
    )
    if res_html.returncode != 0:
        raise RuntimeError(f"Error en build_pixel_editor.py: {res_html.stderr or res_html.stdout}")


def _write_blank_png(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGBA", SPRITE_SIZE, (0, 0, 0, 0)).save(path, format="PNG")


def _materialize_component_files(
    base: str,
    category: str,
    slug: str,
    template: str,
    clone_src: Optional[Tuple[str, str, str]],
) -> List[str]:
    spec = COMPONENT_SPECS[category]
    folder_name = f"{spec['prefix']}_{slug}"
    dest_dir = MODULES_DIR / base / "variants" / folder_name
    se_files, ne_files = _component_spec_files(category, slug, base=base)
    created_paths: List[str] = []

    for d_low, fnames in (("se", se_files), ("ne", ne_files)):
        if not fnames:
            continue
        for fname in fnames:
            dst = dest_dir / d_low / fname
            dst.parent.mkdir(parents=True, exist_ok=True)
            if template == "empty":
                _write_blank_png(dst)
            elif template == "base":
                src = MODULES_DIR / base / d_low / fname
                if src.is_file():
                    shutil.copy2(src, dst)
                else:
                    _write_blank_png(dst)
            elif clone_src is not None:
                c_base, c_cat, c_slug = clone_src
                c_pfx = COMPONENT_SPECS[c_cat]["prefix"]
                src_dir = MODULES_DIR / c_base / "variants" / f"{c_pfx}_{c_slug}" / d_low
                src_name = f"{d_low}_{c_slug}.png" if category == "acc" else fname
                src = src_dir / src_name
                if not src.is_file() and category == "acc":
                    cands = sorted(src_dir.glob("*.png")) if src_dir.is_dir() else []
                    src = cands[0] if cands else src
                if src.is_file():
                    shutil.copy2(src, dst)
                else:
                    _write_blank_png(dst)
            else:
                _write_blank_png(dst)
            created_paths.append(str(dst))
    return created_paths


def create_wardrobe_component(payload: dict) -> dict:
    """Crea un nuevo componente (vacio, copia de base o clonado) en una o ambas bases."""
    category = str(payload.get("category", "")).strip().lower()
    if category not in COMPONENT_SPECS:
        raise ValueError(f"Categoria invalida: {category!r}")
    slug = str(payload.get("slug", "")).strip().lower()
    if not SLUG_RE.match(slug) or slug in RESERVED_SLUGS:
        raise ValueError(f"ID/slug invalido: {slug!r} (usa a-z, 0-9 y _, sin nombres reservados)")
    name = str(payload.get("name", "")).strip()
    if not name:
        raise ValueError("El nombre visible no puede estar vacio.")
    raw_bases = payload.get("bases")
    if not isinstance(raw_bases, list) or not raw_bases:
        raise ValueError("Debes elegir al menos una base (hombre_base o mujer_base).")
    bases = [str(b) for b in raw_bases if str(b) in VALID_BASES]
    if not bases:
        raise ValueError("Ninguna base valida seleccionada.")
    # Deduplicar manteniendo orden
    bases = list(dict.fromkeys(bases))

    template = str(payload.get("template", "empty")).strip()
    clone_src: Optional[Tuple[str, str, str]] = None
    if template.startswith("clone:"):
        ref_key = template[len("clone:") :]
        parts = ref_key.split(":")
        if len(parts) != 3 or parts[0] not in VALID_BASES or parts[1] != category:
            raise ValueError(f"Origen de clonacion invalido: {ref_key!r}")
        src_folder = MODULES_DIR / parts[0] / "variants" / f"{COMPONENT_SPECS[category]['prefix']}_{parts[2]}"
        if not src_folder.is_dir():
            raise ValueError(f"No existe la variante origen: {ref_key}")
        clone_src = (parts[0], parts[1], parts[2])
    elif template not in ("empty", "base"):
        raise ValueError(f"Plantilla invalida: {template!r}")

    spec = COMPONENT_SPECS[category]
    layer_anchor = str(payload.get("layer_anchor", spec["default_anchor"])).strip()
    recolor_mode = str(payload.get("recolor_mode", spec["default_recolor"])).strip()
    if category == "acc":
        if layer_anchor not in ALLOWED_ANCHORS:
            raise ValueError(f"Anclaje invalido para accesorio: {layer_anchor!r}")
        if recolor_mode not in ALLOWED_RECOLORS:
            raise ValueError(f"Modo de recoloreo invalido: {recolor_mode!r}")
    else:
        layer_anchor = spec["default_anchor"]
        recolor_mode = spec["default_recolor"]

    player_enabled = bool(payload.get("player_enabled", True))
    create_paired_arm = bool(payload.get("create_paired_arm", False)) and category == "torso"
    paired_arm_in = payload.get("paired_arm")
    paired_arm: Optional[str] = str(paired_arm_in).strip().lower() if paired_arm_in else None

    folder_name = f"{spec['prefix']}_{slug}"
    for base in bases:
        dest_dir = MODULES_DIR / base / "variants" / folder_name
        if dest_dir.exists():
            raise ValueError(f"Ya existe '{folder_name}' en {base}.")
        if create_paired_arm:
            arm_dir = MODULES_DIR / base / "variants" / f"arm_{slug}"
            if arm_dir.exists():
                raise ValueError(f"Ya existe 'arm_{slug}' en {base}; desmarca crear brazos emparejados.")

    cat_data = load_wardrobe_catalog()
    comps = cat_data.setdefault("components", {})
    _backup_wardrobe_catalog("create_comp")

    created_keys: List[str] = []
    for base in bases:
        arm_link = paired_arm
        if create_paired_arm:
            arm_clone_src: Optional[Tuple[str, str, str]] = None
            arm_tpl = "base"
            if clone_src is not None:
                src_key = f"{clone_src[0]}:{clone_src[1]}:{clone_src[2]}"
                src_paired = comps.get(src_key, {}).get("paired_arm")
                if src_paired and (MODULES_DIR / clone_src[0] / "variants" / f"arm_{src_paired}").is_dir():
                    arm_tpl = "clone"
                    arm_clone_src = (clone_src[0], "arm", str(src_paired))
            _materialize_component_files(base, "arm", slug, arm_tpl, arm_clone_src)
            arm_key = f"{base}:arm:{slug}"
            comps[arm_key] = {
                "name": f"Mangas {name}",
                "player_enabled": player_enabled,
                "layer_anchor": "arm",
                "recolor_mode": "top",
                "paired_arm": None,
            }
            arm_link = slug

        _materialize_component_files(base, category, slug, template, clone_src)
        key = f"{base}:{category}:{slug}"
        comps[key] = {
            "name": name,
            "player_enabled": player_enabled,
            "layer_anchor": layer_anchor,
            "recolor_mode": recolor_mode,
            "paired_arm": arm_link if category == "torso" else None,
        }
        created_keys.append(key)

    save_wardrobe_catalog(cat_data)
    _run_export_and_rebuild("studio_create")
    return {"ok": True, "created_keys": created_keys, "catalog": build_studio_catalog()}


def update_wardrobe_component(payload: dict) -> dict:
    """Actualiza metadatos (nombre, player_enabled, layer_anchor, recolor_mode, paired_arm) de un componente."""
    key = str(payload.get("key", "")).strip()
    parts = key.split(":")
    if len(parts) != 3 or parts[0] not in VALID_BASES or parts[1] not in COMPONENT_SPECS:
        raise ValueError(f"Clave de componente invalida: {key!r}")
    base, category, slug = parts
    folder = MODULES_DIR / base / "variants" / f"{COMPONENT_SPECS[category]['prefix']}_{slug}"
    if not folder.is_dir():
        raise ValueError(f"No existe el componente en disco: {key}")

    cat_data = load_wardrobe_catalog()
    comps = cat_data.setdefault("components", {})
    cur = dict(_default_component_meta(base, category, slug))
    if isinstance(comps.get(key), dict):
        cur.update(comps[key])

    if "name" in payload:
        new_name = str(payload["name"]).strip()
        if not new_name:
            raise ValueError("El nombre no puede estar vacio.")
        cur["name"] = new_name
    if "player_enabled" in payload:
        cur["player_enabled"] = bool(payload["player_enabled"])
    if category == "acc":
        if "layer_anchor" in payload:
            anc = str(payload["layer_anchor"]).strip()
            if anc not in ALLOWED_ANCHORS:
                raise ValueError(f"Anclaje invalido: {anc!r}")
            cur["layer_anchor"] = anc
        if "recolor_mode" in payload:
            rcm = str(payload["recolor_mode"]).strip()
            if rcm not in ALLOWED_RECOLORS:
                raise ValueError(f"Modo de recoloreo invalido: {rcm!r}")
            cur["recolor_mode"] = rcm
    if category == "torso" and "paired_arm" in payload:
        pa = payload["paired_arm"]
        if pa in (None, "", "none"):
            cur["paired_arm"] = None
        else:
            pa_slug = str(pa).strip().lower()
            arm_dir = MODULES_DIR / base / "variants" / f"arm_{pa_slug}"
            if not arm_dir.is_dir():
                raise ValueError(f"No existe la variante de brazos 'arm_{pa_slug}' en {base}.")
            cur["paired_arm"] = pa_slug

    _backup_wardrobe_catalog("update_comp")
    comps[key] = cur
    save_wardrobe_catalog(cat_data)
    _run_export_and_rebuild("studio_meta")
    return {"ok": True, "key": key, "catalog": build_studio_catalog()}


def delete_wardrobe_component(payload: dict) -> dict:
    """Mueve un componente a backups/deleted_TIMESTAMP/ si no lo usa ningun NPC."""
    key = str(payload.get("key", "")).strip()
    parts = key.split(":")
    if len(parts) != 3 or parts[0] not in VALID_BASES or parts[1] not in COMPONENT_SPECS:
        raise ValueError(f"Clave de componente invalida: {key!r}")
    base, category, slug = parts
    npc_users = _detect_npc_component_users().get(key, [])
    if npc_users:
        raise ValueError(f"No se puede eliminar '{key}': esta en uso por NPC(s): {', '.join(npc_users)}.")

    folder_name = f"{COMPONENT_SPECS[category]['prefix']}_{slug}"
    src_dir = (MODULES_DIR / base / "variants" / folder_name).resolve()
    mod_root_resolved = MODULES_DIR.resolve()
    if not str(src_dir).startswith(str(mod_root_resolved)):
        raise ValueError(f"Ruta fuera de modules/: {key}")
    if not src_dir.is_dir():
        raise ValueError(f"No existe el componente en disco: {key}")

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = BACKUPS_DIR / f"deleted_{stamp}"
    dst_dir = backup_dir / base / "variants" / folder_name
    dst_dir.parent.mkdir(parents=True, exist_ok=True)
    if WARDROBE_CATALOG_FILE.is_file():
        bp_cat = backup_dir / "recipes" / "wardrobe_catalog.json"
        bp_cat.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(WARDROBE_CATALOG_FILE, bp_cat)

    shutil.move(str(src_dir), str(dst_dir))

    cat_data = load_wardrobe_catalog()
    comps = cat_data.setdefault("components", {})
    comps.pop(key, None)
    if category == "arm":
        for ck, cval in comps.items():
            if ck.startswith(f"{base}:torso:") and cval.get("paired_arm") == slug:
                cval["paired_arm"] = None
    save_wardrobe_catalog(cat_data)
    _run_export_and_rebuild("studio_delete")
    return {
        "ok": True,
        "deleted_key": key,
        "backup_dir": str(backup_dir),
        "catalog": build_studio_catalog(),
    }


def load_furniture_catalog() -> Dict[str, Any]:
    if FURNITURE_CATALOG_FILE.is_file():
        raw = json.loads(FURNITURE_CATALOG_FILE.read_text(encoding="utf-8"))
        if isinstance(raw, dict) and isinstance(raw.get("items"), dict):
            return raw
    return {"version": 1, "items": {}}


def save_furniture_catalog(data: Dict[str, Any]) -> None:
    FURNITURE_CATALOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    FURNITURE_CATALOG_FILE.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def _backup_furniture_catalog(tag: str) -> Optional[Path]:
    if not FURNITURE_CATALOG_FILE.is_file():
        return None
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    bp = BACKUPS_DIR / f"{tag}_{stamp}" / "recipes" / "furniture_catalog.json"
    bp.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(FURNITURE_CATALOG_FILE, bp)
    return bp


def _scan_furniture_items(
    rgb_to_idx: Dict[RGB, int],
    assets_furniture: Dict[str, List[int]],
    include_hidden: bool = False,
) -> List[dict]:
    if not FURNITURE_DIR.is_dir():
        return []
    cat_data = load_furniture_catalog()
    meta_map = cat_data.get("items", {})
    room_order = {r: i for i, (r, _) in enumerate(FURNITURE_ROOMS)}
    cat_order = {c: i for i, (c, _) in enumerate(FURNITURE_CATEGORIES)}
    items: List[dict] = []
    for p in sorted(FURNITURE_DIR.glob("*.png")):
        fid = p.stem
        raw_m = meta_map.get(fid) if isinstance(meta_map.get(fid), dict) else {}
        is_hidden = bool(raw_m.get("hidden_in_furniture", False))
        if is_hidden and not include_hidden:
            continue
        im = Image.open(p).convert("RGBA")
        w, h = im.size
        assets_furniture[fid] = encode_image(p, (w, h), rgb_to_idx, f"furniture/{p.name}")
        raw_anc = raw_m.get("anchor")
        anchor = [int(raw_anc[0]), int(raw_anc[1])] if isinstance(raw_anc, list) and len(raw_anc) == 2 else [w // 2, int(h * 0.72)]
        raw_tiles = raw_m.get("tiles")
        tiles = [int(raw_tiles[0]), int(raw_tiles[1])] if isinstance(raw_tiles, list) and len(raw_tiles) == 2 else [1, 1]
        raw_sh = raw_m.get("floor_shadow")
        fsh = [int(v) for v in raw_sh] if isinstance(raw_sh, list) and len(raw_sh) == 4 else None
        room = str(raw_m.get("room", "dorm"))
        if room not in _VALID_FURN_ROOMS:
            room = "shared"
        category = str(raw_m.get("category", "furniture"))
        if category not in _VALID_FURN_CATS:
            category = "furniture"
        item_obj = {
            "id": fid,
            "name": str(raw_m.get("name", fid.replace("_", " ").title())),
            "room": room,
            "category": category,
            "w": w,
            "h": h,
            "anchor": anchor,
            "tiles": tiles,
            "floor_shadow": fsh,
            "rel": f"furniture/{p.name}",
        }
        if is_hidden:
            item_obj["hidden_in_furniture"] = True
        if raw_m.get("pet_frame_of"):
            item_obj["pet_frame_of"] = str(raw_m["pet_frame_of"])
        if isinstance(raw_m.get("pet_frames"), list):
            item_obj["pet_frames"] = raw_m["pet_frames"]
        items.append(item_obj)
    items.sort(key=lambda x: (room_order.get(x["room"], 99), cat_order.get(x["category"], 99), x["name"].lower()))
    return items


def _parse_floor_shadow(raw: Any) -> Optional[List[int]]:
    if raw in (None, "", []):
        return None
    if not isinstance(raw, list) or len(raw) != 4:
        raise ValueError("floor_shadow debe ser [rx, ry, dx, dy] o null.")
    vals = [int(v) for v in raw]
    if vals[0] <= 0 or vals[1] <= 0 or vals[0] > 80 or vals[1] > 40:
        raise ValueError("floor_shadow: rx (1..80) y ry (1..40) fuera de rango.")
    return vals


def create_furniture_item(payload: dict) -> dict:
    """Crea un nuevo mueble/asset (vacio WxH o clonado de uno existente)."""
    fid = str(payload.get("slug", "")).strip().lower()
    if not SLUG_RE.match(fid) or fid in RESERVED_SLUGS:
        raise ValueError(f"ID/slug invalido: {fid!r} (usa a-z, 0-9 y _)")
    name = str(payload.get("name", "")).strip()
    if not name:
        raise ValueError("El nombre visible no puede estar vacio.")
    room = str(payload.get("room", "dorm")).strip().lower()
    if room not in _VALID_FURN_ROOMS:
        raise ValueError(f"Sala invalida: {room!r}")
    category = str(payload.get("category", "furniture")).strip().lower()
    if category not in _VALID_FURN_CATS:
        raise ValueError(f"Categoria invalida: {category!r}")
    dst = (FURNITURE_DIR / f"{fid}.png").resolve()
    FURNITURE_DIR.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        raise ValueError(f"Ya existe el mueble/asset '{fid}'.")

    template = str(payload.get("template", "empty")).strip()
    if template.startswith("clone:"):
        src_id = template[6:].strip()
        src_path = (FURNITURE_DIR / f"{src_id}.png").resolve()
        if not SLUG_RE.match(src_id) or not src_path.is_file():
            raise ValueError(f"Mueble a clonar no encontrado: {src_id!r}")
        shutil.copy2(src_path, dst)
        im_sz = Image.open(dst).size
        w, h = im_sz
        src_meta = load_furniture_catalog().get("items", {}).get(src_id, {})
        default_anc = list(src_meta.get("anchor", [w // 2, int(h * 0.72)]))
        default_tiles = list(src_meta.get("tiles", [1, 1]))
        default_sh = src_meta.get("floor_shadow")
    else:
        w = int(payload.get("w", 64))
        h = int(payload.get("h", 72))
        if not (16 <= w <= 160 and 16 <= h <= 160):
            raise ValueError(f"Tamano fuera de rango (16..160): {w}x{h}")
        Image.new("RGBA", (w, h), (0, 0, 0, 0)).save(dst, format="PNG")
        default_anc = [w // 2, int(h * 0.72)]
        default_tiles = [1, 1]
        default_sh = None

    raw_anc = payload.get("anchor")
    anchor = [int(raw_anc[0]), int(raw_anc[1])] if isinstance(raw_anc, list) and len(raw_anc) == 2 else default_anc
    if not (0 <= anchor[0] <= w and 0 <= anchor[1] <= h):
        raise ValueError(f"Ancla fuera de rango {w}x{h}: {anchor}")
    raw_tiles = payload.get("tiles")
    tiles = [max(1, min(4, int(raw_tiles[0]))), max(1, min(4, int(raw_tiles[1])))] if isinstance(raw_tiles, list) and len(raw_tiles) == 2 else default_tiles
    fsh = _parse_floor_shadow(payload["floor_shadow"]) if "floor_shadow" in payload else default_sh

    _backup_furniture_catalog("create_furn")
    cat_data = load_furniture_catalog()
    cat_data.setdefault("items", {})[fid] = {
        "name": name,
        "room": room,
        "category": category,
        "anchor": anchor,
        "tiles": tiles,
        "floor_shadow": fsh,
    }
    save_furniture_catalog(cat_data)
    _run_export_and_rebuild("studio_furn_create")
    return {"ok": True, "created_id": fid, "catalog": build_studio_catalog()}


def update_furniture_item(payload: dict) -> dict:
    """Actualiza metadatos de un mueble/asset en furniture_catalog.json."""
    fid = str(payload.get("id", "")).strip().lower()
    target = (FURNITURE_DIR / f"{fid}.png").resolve()
    if not SLUG_RE.match(fid) or not target.is_file():
        raise ValueError(f"No existe el mueble/asset en disco: {fid!r}")
    w, h = Image.open(target).size
    cat_data = load_furniture_catalog()
    items = cat_data.setdefault("items", {})
    cur = dict(items.get(fid) or {"name": fid, "room": "dorm", "category": "furniture", "anchor": [w // 2, int(h * 0.72)], "tiles": [1, 1], "floor_shadow": None})

    if "name" in payload:
        nm = str(payload["name"]).strip()
        if not nm:
            raise ValueError("El nombre no puede estar vacio.")
        cur["name"] = nm
    if "room" in payload:
        rm = str(payload["room"]).strip().lower()
        if rm not in _VALID_FURN_ROOMS:
            raise ValueError(f"Sala invalida: {rm!r}")
        cur["room"] = rm
    if "category" in payload:
        ct = str(payload["category"]).strip().lower()
        if ct not in _VALID_FURN_CATS:
            raise ValueError(f"Categoria invalida: {ct!r}")
        cur["category"] = ct
    if "anchor" in payload:
        anc = payload["anchor"]
        if not isinstance(anc, list) or len(anc) != 2:
            raise ValueError("Ancla invalida (esperado [ax, ay]).")
        ax, ay = int(anc[0]), int(anc[1])
        if not (0 <= ax <= w and 0 <= ay <= h):
            raise ValueError(f"Ancla fuera de {w}x{h}: {[ax, ay]}")
        cur["anchor"] = [ax, ay]
    if "tiles" in payload:
        tl = payload["tiles"]
        if not isinstance(tl, list) or len(tl) != 2:
            raise ValueError("tiles invalido (esperado [tw, td]).")
        cur["tiles"] = [max(1, min(4, int(tl[0]))), max(1, min(4, int(tl[1])))]
    if "floor_shadow" in payload:
        cur["floor_shadow"] = _parse_floor_shadow(payload["floor_shadow"])

    _backup_furniture_catalog("update_furn")
    items[fid] = cur
    save_furniture_catalog(cat_data)
    _run_export_and_rebuild("studio_furn_meta")
    return {"ok": True, "id": fid, "catalog": build_studio_catalog()}


def delete_furniture_item(payload: dict) -> dict:
    """Mueve un mueble/asset a backups/deleted_furn_TIMESTAMP/ y lo quita del catalogo."""
    fid = str(payload.get("id", "")).strip().lower()
    src = (FURNITURE_DIR / f"{fid}.png").resolve()
    furn_root_resolved = FURNITURE_DIR.resolve()
    if not SLUG_RE.match(fid) or not str(src).startswith(str(furn_root_resolved)) or not src.is_file():
        raise ValueError(f"No existe el mueble/asset en disco: {fid!r}")

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = BACKUPS_DIR / f"deleted_furn_{stamp}"
    dst = backup_dir / "furniture" / f"{fid}.png"
    dst.parent.mkdir(parents=True, exist_ok=True)
    if FURNITURE_CATALOG_FILE.is_file():
        bp_cat = backup_dir / "recipes" / "furniture_catalog.json"
        bp_cat.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(FURNITURE_CATALOG_FILE, bp_cat)
    shutil.move(str(src), str(dst))

    cat_data = load_furniture_catalog()
    cat_data.setdefault("items", {}).pop(fid, None)
    save_furniture_catalog(cat_data)
    _run_export_and_rebuild("studio_furn_delete")
    return {
        "ok": True,
        "deleted_id": fid,
        "backup_dir": str(backup_dir),
        "catalog": build_studio_catalog(),
    }


def _ensure_game_on_path() -> None:
    gstr = str(GAME_ROOT)
    if gstr not in sys.path:
        sys.path.insert(0, gstr)


def _fmt_minutes_hhmm(mins: int) -> str:
    m = max(0, min(1440, int(mins)))
    return f"{m // 60:02d}:{m % 60:02d}"


def load_rooms_studio_data() -> Dict[str, Any]:
    """Carga rooms.json, footprints AABB y placements editables de NPCs para el editor de habitaciones."""
    if not GAME_ROOMS_JSON.is_file():
        raise ValueError(f"No se encontró rooms.json en {GAME_ROOMS_JSON}")
    rooms_cfg = json.loads(GAME_ROOMS_JSON.read_text(encoding="utf-8"))

    _ensure_game_on_path()
    from slacker_u.constants import FURNITURE_FOOTPRINTS  # noqa: E402

    footprints = {k: [float(v[0]), float(v[1])] for k, v in FURNITURE_FOOTPRINTS.items()}

    npc_placements: List[Dict[str, Any]] = []
    if GAME_NPCS_JSON.is_file():
        npcs_cfg = json.loads(GAME_NPCS_JSON.read_text(encoding="utf-8"))
        for npc in npcs_cfg.get("npcs", []):
            nid = str(npc.get("id", ""))
            nname = str(npc.get("name", nid))
            sched = npc.get("schedule")
            if isinstance(sched, list) and len(sched) > 0:
                for idx, slot in enumerate(sched):
                    s_min = int(slot.get("start", 0))
                    e_min = int(slot.get("end", 1440))
                    npc_placements.append(
                        {
                            "key": f"{nid}:sched:{idx}",
                            "npc_id": nid,
                            "name": nname,
                            "slot_idx": idx,
                            "time_label": f"{_fmt_minutes_hhmm(s_min)}-{_fmt_minutes_hhmm(e_min)}",
                            "room": str(slot.get("room", npc.get("room", ""))),
                            "x": float(slot.get("x", npc.get("x", 0.0))),
                            "y": float(slot.get("y", npc.get("y", 0.0))),
                            "facing": str(slot.get("facing", npc.get("facing", "SE"))).upper(),
                        }
                    )
            else:
                npc_placements.append(
                    {
                        "key": f"{nid}:base",
                        "npc_id": nid,
                        "name": nname,
                        "slot_idx": None,
                        "time_label": "Todo el día",
                        "room": str(npc.get("room", "")),
                        "x": float(npc.get("x", 0.0)),
                        "y": float(npc.get("y", 0.0)),
                        "facing": str(npc.get("facing", "SE")).upper(),
                    }
                )

    return {
        "ok": True,
        "rooms_cfg": rooms_cfg,
        "footprints": footprints,
        "npc_placements": npc_placements,
    }


def render_room_background_b64(room_id: str, room_override: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Renderiza el fondo isométrico exacto de una sala usando art_world.render_room_background."""
    if room_override is not None:
        room = room_override
    else:
        if not GAME_ROOMS_JSON.is_file():
            raise ValueError(f"No se encontró rooms.json en {GAME_ROOMS_JSON}")
        rooms_cfg = json.loads(GAME_ROOMS_JSON.read_text(encoding="utf-8"))
        room = rooms_cfg.get("rooms", {}).get(room_id)
        if not isinstance(room, dict):
            raise ValueError(f"Habitación desconocida: {room_id!r}")

    _ensure_game_on_path()
    from slacker_u.art_world import render_room_background  # noqa: E402

    surf, ox, oy = render_room_background(room)
    img = Image.frombytes("RGBA", (surf.w, surf.h), bytes(surf.buf))
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return {
        "ok": True,
        "room_id": str(room.get("id", room_id)),
        "ox": int(ox),
        "oy": int(oy),
        "width": int(surf.w),
        "height": int(surf.h),
        "png_b64": f"data:image/png;base64,{b64}",
    }


def save_rooms_studio_data(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Valida, respalda y guarda cambios de habitaciones en slacker_u/data/rooms.json."""
    rooms_cfg = payload.get("rooms_cfg")
    dry_run = bool(payload.get("dry_run", False))
    if not isinstance(rooms_cfg, dict) or not isinstance(rooms_cfg.get("rooms"), dict):
        raise ValueError("Payload inválido: falta rooms_cfg.rooms.")

    if not GAME_ROOMS_JSON.is_file():
        raise ValueError(f"No se encontró rooms.json en {GAME_ROOMS_JSON}")
    orig_cfg = json.loads(GAME_ROOMS_JSON.read_text(encoding="utf-8"))
    orig_rooms = orig_cfg.get("rooms", {})
    new_rooms = rooms_cfg["rooms"]

    if set(new_rooms.keys()) != set(orig_rooms.keys()):
        raise ValueError("El conjunto de habitaciones no coincide con rooms.json.")

    total_furn = 0
    for rid, room in new_rooms.items():
        if not isinstance(room, dict):
            raise ValueError(f"Sala inválida: {rid}")
        rw = int(room.get("width", 1))
        rh = int(room.get("height", 1))
        furn_list = room.get("furniture", [])
        if not isinstance(furn_list, list):
            raise ValueError(f"furniture inválido en sala {rid}")
        seen_ids: set[str] = set()
        for f in furn_list:
            if not isinstance(f, dict):
                raise ValueError(f"Elemento furniture inválido en sala {rid}")
            fid = str(f.get("id", "")).strip()
            kind = str(f.get("kind", "")).strip()
            if not fid or not kind:
                raise ValueError(f"Mueble sin id o kind en sala {rid}")
            if fid in seen_ids:
                raise ValueError(f"ID de mueble duplicado en sala {rid}: {fid}")
            seen_ids.add(fid)
            fx = round(float(f.get("x", 0.0)), 2)
            fy = round(float(f.get("y", 0.0)), 2)
            if not (-0.5 <= fx <= rw + 0.5 and -0.5 <= fy <= rh + 0.5):
                raise ValueError(f"Mueble {fid} fuera de límites en {rid}: ({fx}, {fy})")
            f["x"] = fx
            f["y"] = fy
            if f.get("flip_x"):
                f["flip_x"] = True
            else:
                f.pop("flip_x", None)
            total_furn += 1

    npc_placements = payload.get("npc_placements")
    updated_npcs = 0
    npcs_cfg_to_save: Optional[Dict[str, Any]] = None
    if isinstance(npc_placements, list) and GAME_NPCS_JSON.is_file():
        npcs_cfg = json.loads(GAME_NPCS_JSON.read_text(encoding="utf-8"))
        npc_by_id = {str(n.get("id", "")): n for n in npcs_cfg.get("npcs", [])}
        valid_facings = {"SE", "SW", "NE", "NW"}
        for pl in npc_placements:
            if not isinstance(pl, dict):
                continue
            nid = str(pl.get("npc_id", "")).strip()
            npc = npc_by_id.get(nid)
            if npc is None:
                continue
            rid = str(pl.get("room", "")).strip()
            if rid not in new_rooms:
                raise ValueError(f"Sala inválida para NPC {nid}: {rid!r}")
            rinfo = new_rooms[rid]
            rw, rh = int(rinfo.get("width", 1)), int(rinfo.get("height", 1))
            nx = round(float(pl.get("x", 0.0)), 2)
            ny = round(float(pl.get("y", 0.0)), 2)
            if not (-0.45 <= nx <= rw - 0.35 and -0.45 <= ny <= rh - 0.35):
                raise ValueError(f"NPC {nid} fuera de límites en {rid}: ({nx}, {ny})")
            fac = str(pl.get("facing", "SE")).upper()
            if fac not in valid_facings:
                fac = "SE"
            slot_idx = pl.get("slot_idx")
            if slot_idx is None:
                npc["room"] = rid
                npc["x"] = nx
                npc["y"] = ny
                npc["facing"] = fac
            else:
                sched = npc.get("schedule")
                sidx = int(slot_idx)
                if isinstance(sched, list) and 0 <= sidx < len(sched):
                    sched[sidx]["room"] = rid
                    sched[sidx]["x"] = nx
                    sched[sidx]["y"] = ny
                    sched[sidx]["facing"] = fac
                    if sidx == 0:
                        npc["room"] = rid
                        npc["x"] = nx
                        npc["y"] = ny
                        npc["facing"] = fac
            updated_npcs += 1
        npcs_cfg_to_save = npcs_cfg

    if dry_run:
        return {
            "ok": True,
            "dry_run": True,
            "rooms_count": len(new_rooms),
            "furniture_count": total_furn,
            "npcs_updated": updated_npcs,
        }

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = BACKUPS_DIR / f"rooms_{stamp}"
    backup_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(GAME_ROOMS_JSON, backup_dir / "rooms.json")
    if npcs_cfg_to_save is not None and GAME_NPCS_JSON.is_file():
        shutil.copy2(GAME_NPCS_JSON, backup_dir / "npcs.json")

    GAME_ROOMS_JSON.write_text(
        json.dumps(rooms_cfg, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    if npcs_cfg_to_save is not None:
        GAME_NPCS_JSON.write_text(
            json.dumps(npcs_cfg_to_save, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    return {
        "ok": True,
        "backup_dir": str(backup_dir),
        "rooms_count": len(new_rooms),
        "furniture_count": total_furn,
        "npcs_updated": updated_npcs,
    }
