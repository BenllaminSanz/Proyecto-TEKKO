#!/usr/bin/env python3
"""Generador modular nativo (40x72 y busto 96x112, paleta oficial 42 colores)
para Maya Castellanos (rediseño sobre los assets artesanales base).

Base de referencia directa:
  - Rostro y busto 96x112: editados directamente desde fase0_base/mujer_base_busto_96x112.png
    (conservando ojos, nariz, labios, oreja, cuello y hombros femeninos originales).
  - Piernas (pantalon recto) y zapatos (mocasines): clonados directamente de los modulos
    artesanales de hombre_base (hombre_base/{se,ne}/{se,ne}_leg_* y shoe_dress).
  - Torso cardigan, brazos y cabello chongo: editados directamente desde mujer_base.

Reglas:
  - Alfa estrictamente binario {0, 255}.
  - 100% colores dentro de fase0_base/slacker_u_paleta_42.hex.
  - Cero pixeles aislados 1x1.
"""
from __future__ import annotations

from collections import deque
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image

W, H = 40, 72
ROOT = Path(__file__).resolve().parent.parent
PALETTE_HEX_FILE = ROOT / "fase0_base" / "slacker_u_paleta_42.hex"
FEMALE_MOD_DIR = ROOT / "modular_v1" / "modules" / "mujer_base"
MALE_MOD_DIR = ROOT / "modular_v1" / "modules" / "hombre_base"
VAR_DIR = FEMALE_MOD_DIR / "variants"
BASE_BUST_PATH = ROOT / "fase0_base" / "mujer_base_busto_96x112.png"

RGB = Tuple[int, int, int]
RGBA = Tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def load_palette() -> List[RGB]:
    colors: List[RGB] = []
    for line in PALETTE_HEX_FILE.read_text(encoding="utf-8").splitlines():
        s = line.strip().lstrip("#")
        if len(s) == 6:
            colors.append((int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)))
    if len(colors) != 42:
        raise ValueError(f"Se esperaban 42 colores, se leyeron {len(colors)}")
    return colors


PAL = load_palette()
PAL_SET = set(PAL)
P2I: Dict[RGB, int] = {c: i for i, c in enumerate(PAL)}


def px(idx: int) -> RGBA:
    r, g, b = PAL[idx]
    return (r, g, b, 255)


def new_canvas(w: int = W, h: int = H) -> Image.Image:
    return Image.new("RGBA", (w, h), TRANSPARENT)


def img_to_idx(im: Image.Image) -> List[List[int]]:
    im = im.convert("RGBA")
    p = im.load()
    return [
        [-1 if p[x, y][3] == 0 else P2I[p[x, y][:3]] for x in range(im.width)]
        for y in range(im.height)
    ]


def validate_and_save(im: Image.Image, path: Path) -> None:
    assert im.mode == "RGBA", f"{path}: modo invalido {im.mode}"
    w, h = im.size
    p = im.load()
    opaque = 0
    isolated: List[Tuple[int, int]] = []
    for y in range(h):
        for x in range(w):
            r, g, b, a = p[x, y]
            assert a in (0, 255), f"{path}: alfa no binario {a} en ({x},{y})"
            if a == 255:
                assert (r, g, b) in PAL_SET, f"{path}: fuera de paleta {(r,g,b)} en ({x},{y})"
                opaque += 1
                nb = sum(
                    1
                    for dx in (-1, 0, 1)
                    for dy in (-1, 0, 1)
                    if (dx or dy)
                    and 0 <= x + dx < w
                    and 0 <= y + dy < h
                    and p[x + dx, y + dy][3] == 255
                )
                if nb == 0:
                    isolated.append((x, y))
    assert opaque > 0, f"{path}: imagen vacia"
    assert not isolated, f"{path}: pixeles aislados 1x1 detectados: {isolated}"
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, format="PNG")


def remove_isolated(im: Image.Image) -> None:
    w, h = im.size
    p = im.load()
    for y in range(h):
        for x in range(w):
            if p[x, y][3] == 255:
                nb = sum(
                    1
                    for dx in (-1, 0, 1)
                    for dy in (-1, 0, 1)
                    if (dx or dy)
                    and 0 <= x + dx < w
                    and 0 <= y + dy < h
                    and p[x + dx, y + dy][3] == 255
                )
                if nb == 0:
                    p[x, y] = TRANSPARENT


# ---------------------------------------------------------------------------
# 1. PIERNAS: clonadas de los modulos artesanales de hombre_base
#    Remapeo al esquema bottom de mujer_base: {0:0, 1:1, 25:25, 30:25, 26:30, 31:34}
#    Con bottom_color_idx=3 en Maya (31, 30, 1, 0) -> pantalon sastre oscuro limpio.
# ---------------------------------------------------------------------------
def build_legs_slacks() -> None:
    remap = {0: 0, 1: 1, 25: 25, 30: 25, 26: 30, 31: 34}
    for d_low in ("se", "ne"):
        for pose in (
            "leg_far_idle",
            "leg_far_fwd",
            "leg_far_back",
            "leg_near_idle",
            "leg_near_fwd",
            "leg_near_back",
        ):
            src = MALE_MOD_DIR / d_low / f"{d_low}_{pose}.png"
            im = Image.open(src).convert("RGBA")
            p = im.load()
            for y in range(H):
                for x in range(W):
                    r, g, b, a = p[x, y]
                    if a == 255:
                        ci = P2I[(r, g, b)]
                        p[x, y] = px(remap.get(ci, ci))
            validate_and_save(im, VAR_DIR / "leg_slacks" / d_low / f"{d_low}_{pose}.png")


# ---------------------------------------------------------------------------
# 2. ZAPATOS: clonados directamente de hombre_base/variants/shoe_dress
# ---------------------------------------------------------------------------
def build_shoes_loafers() -> None:
    for d_low in ("se", "ne"):
        src_dir = MALE_MOD_DIR / "variants" / "shoe_dress" / d_low
        for sp in sorted(src_dir.glob(f"{d_low}_shoe_*.png")):
            im = Image.open(sp).convert("RGBA")
            validate_and_save(im, VAR_DIR / "shoe_loafers" / d_low / sp.name)


# ---------------------------------------------------------------------------
# 3. TORSO: parte superior artesanal de mujer_base (cardigan abierto + blusa crema)
#    + cinturon discreto + pretina corta que empalma limpiamente sobre leg_slacks
#    (hombre_base leg inicia en y=40 SE / y=42 NE).
# ---------------------------------------------------------------------------
def build_torso_cardigan() -> None:
    # SE: partir de mujer_base/se/se_torso.png
    se_src = Image.open(FEMALE_MOD_DIR / "se" / "se_torso.png").convert("RGBA")
    se_grid = img_to_idx(se_src)
    se = new_canvas()
    ps = se.load()

    # Copiar parte superior y=21..35 conservando toda la forma femenina artesanal
    for y in range(21, 36):
        for x in range(W):
            ci = se_grid[y][x]
            if ci < 0:
                continue
            # Limpiar 34 dentro de la zona blusa (se remapea con bt_map -> se usa 33/40/41)
            if y >= 26 and y <= 34 and ci == 34:
                ps[x, y] = px(33 if x <= 21 else 40)
            elif y == 34 and ci in (30, 31):
                ps[x, y] = px(33)
            else:
                ps[x, y] = px(ci)

    # Limpiar centro de blusa en y=26..34 (blanco/crema nitido, sin ruido)
    for y in range(26, 35):
        for x in range(21, 24):
            if se_grid[y][x] in (31, 33, 34, 40, 41):
                ps[x, y] = px(41 if x <= 22 else 40)

    # Doble boton dorado discreto en borde del cardigan izquierdo (x=19)
    ps[19, 28] = px(8)
    ps[19, 31] = px(8)

    # Cinturon cafe (y=35) con hebilla dorada (x=21..22) sobre la cintura femenina
    for x in range(14, 27):
        if se_grid[35][x] >= 0:
            if x == 14 or x == 26:
                ps[x, 35] = px(0)
            elif x in (21, 22):
                ps[x, 35] = px(8)
            elif x in (15, 16):
                ps[x, 35] = px(2)  # borde del cardigan abierto
            elif x == 25:
                ps[x, 35] = px(2)
            else:
                ps[x, 35] = px(10 if x < 21 else 9)

    # Remate corto y=36..41: bordes del cardigan (y=36..38) + pretina de pantalon
    # (34/30/25/1) que cubre holgadamente el inicio de leg_slacks (y=40) incluso con dy=-1 en f2.
    rows_se = [
        (36, 13, 27, "#DD##QPPPQQ##D#"),
        (37, 13, 27, "#DD#QPPPPPQQ#D#"),
        (38, 13, 27, "#D##QPPPPPQQQ##"),
        (39, 13, 27, ".#QPPPPPPQQQ@#."),
        (40, 13, 27, ".#QPPPPPQQQQ@#."),
        (41, 13, 27, "..#QQQQ#.#QQ#.."),
    ]
    rmap = {"#": 0, "@": 1, "D": 2, "P": 30, "Q": 25}
    for y, x0, _x1, pat in rows_se:
        for i, ch in enumerate(pat):
            if ch != ".":
                ps[x0 + i, y] = px(rmap[ch])
    # Alinear bordes superiores en y=36 con la cintura de se_torso (x=13 contorno)
    ps[13, 35] = px(0)
    ps[27, 35] = px(0)
    # Limpiar posible columna izquierda abierta en y=34..35
    if ps[13, 34][3] == 0:
        ps[13, 34] = px(0)
    validate_and_save(se, VAR_DIR / "torso_cardigan" / "se" / "se_torso.png")

    # NE: partir de mujer_base/ne/ne_torso.png conservando y=22..35
    ne_src = Image.open(FEMALE_MOD_DIR / "ne" / "ne_torso.png").convert("RGBA")
    ne_grid = img_to_idx(ne_src)
    ne = new_canvas()
    pn = ne.load()
    for y in range(22, 36):
        for x in range(W):
            ci = ne_grid[y][x]
            if ci >= 0:
                pn[x, y] = px(ci)
    # Cinturon cafe discreto en y=35
    for x in range(13, 26):
        if x in (13, 25):
            pn[x, 35] = px(0)
        elif x in (14, 24):
            pn[x, 35] = px(2)
        else:
            pn[x, 35] = px(10 if x < 19 else 9)
    # Dobladillo cardigan (y=36..38) + pretina pantalon (y=39..43) alineada a hombre_base ne_leg (y=42)
    rows_ne = [
        (36, 12, "#DSSSSSSSSSSSD#"),
        (37, 12, "#DDDDDDDDDDDDD#"),
        (38, 12, "#QPPPPPPPPPQQ@#"),
        (39, 12, "#QPPPPPPPPQQQ@#"),
        (40, 12, "#QPPPPPPPQQQQ@#"),
        (41, 12, "#QPPPPPPQQQQQ@#"),
        (42, 12, ".#QQQQQ@QQQQ@#."),
        (43, 12, "..#QQQ#.#QQQ#.."),
    ]
    rmap_ne = {"#": 0, "@": 1, "D": 2, "S": 3, "P": 30, "Q": 25}
    for y, x0, pat in rows_ne:
        for i, ch in enumerate(pat):
            if ch != ".":
                pn[x0 + i, y] = px(rmap_ne[ch])
    validate_and_save(ne, VAR_DIR / "torso_cardigan" / "ne" / "ne_torso.png")


# ---------------------------------------------------------------------------
# 4. BRAZOS: manga larga cardigan (tp_map) + puno fino blanco (41/33, SIN 40!)
# ---------------------------------------------------------------------------
def build_arms_cardigan() -> None:
    sleeve_idxs = {2, 3, 6, 37}
    skin_idxs = {38, 39, 40}
    for d_low in ("se", "ne"):
        for pose in (
            "arm_far_idle",
            "arm_far_fwd",
            "arm_far_back",
            "arm_near_idle",
            "arm_near_fwd",
            "arm_near_back",
        ):
            src = FEMALE_MOD_DIR / d_low / f"{d_low}_{pose}.png"
            im = Image.open(src).convert("RGBA")
            grid = img_to_idx(im)
            out = im.copy()
            op = out.load()

            hand_mask = [[False] * W for _ in range(H)]
            for y in range(H):
                for x in range(W):
                    ci = grid[y][x]
                    if ci in skin_idxs:
                        hand_mask[y][x] = True
                    elif ci == 5:
                        near_hand = y >= 41
                        if not near_hand:
                            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                                nx, ny = x + dx, y + dy
                                if 0 <= nx < W and 0 <= ny < H and grid[ny][nx] in skin_idxs:
                                    near_hand = True
                                    break
                        hand_mask[y][x] = near_hand

            for y in range(H):
                for x in range(W):
                    ci = grid[y][x]
                    if ci not in sleeve_idxs or hand_mask[y][x]:
                        continue
                    touches_hand = False
                    if y + 1 < H and hand_mask[y + 1][x]:
                        touches_hand = True
                    elif y + 1 < H and (
                        (x > 0 and hand_mask[y + 1][x - 1])
                        or (x + 1 < W and hand_mask[y + 1][x + 1])
                    ):
                        touches_hand = True
                    if touches_hand:
                        op[x, y] = px(41 if ci in (6, 37) else 33)

            validate_and_save(out, VAR_DIR / "arm_cardigan" / d_low / f"{d_low}_{pose}.png")


# ---------------------------------------------------------------------------
# 5. CABELLO: chongo alto editado directamente sobre mujer_base/{se,ne}_hair.png
#    Indices fijos del lapiz (inmunes a _hair_map): 8, 7, 37, 33, 0
# ---------------------------------------------------------------------------
def _draw_sprite_bun_pencil(im: Image.Image, bun_cx: int, bun_cy: int, is_se: bool) -> None:
    p = im.load()
    # Chongo redondo compacto arriba-atras (rampa cabello mujer_base: 12/11/10/9/5/1)
    for y in range(max(0, bun_cy - 3), min(H, bun_cy + 4)):
        for x in range(max(0, bun_cx - 4), min(W, bun_cx + 5)):
            dx = (x - bun_cx) / 3.8
            dy = (y - bun_cy) / 3.0
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d > 0.62:
                    p[x, y] = px(0)
                elif dy < -0.15 and dx < 0.15:
                    p[x, y] = px(11)
                elif dx > 0.35 or dy > 0.35:
                    p[x, y] = px(9)
                else:
                    p[x, y] = px(10)
    # Lapiz amarillo/dorado diagonal (inmune a _hair_map!)
    if is_se:
        pts = [
            (bun_cx - 4, bun_cy + 2, 0),
            (bun_cx - 3, bun_cy + 1, 8),
            (bun_cx - 3, bun_cy + 2, 7),
            (bun_cx + 3, bun_cy - 1, 8),
            (bun_cx + 3, bun_cy, 7),
            (bun_cx + 4, bun_cy - 2, 33),
            (bun_cx + 4, bun_cy - 1, 33),
            (bun_cx + 5, bun_cy - 2, 37),
            (bun_cx + 5, bun_cy - 3, 0),
            (bun_cx + 6, bun_cy - 2, 0),
            (bun_cx + 5, bun_cy - 1, 0),
        ]
    else:
        pts = [
            (bun_cx - 4, bun_cy + 1, 0),
            (bun_cx - 3, bun_cy + 1, 8),
            (bun_cx - 3, bun_cy + 2, 7),
            (bun_cx + 3, bun_cy - 1, 8),
            (bun_cx + 3, bun_cy, 7),
            (bun_cx + 4, bun_cy - 2, 33),
            (bun_cx + 4, bun_cy - 1, 33),
            (bun_cx + 5, bun_cy - 2, 37),
            (bun_cx + 5, bun_cy - 3, 0),
            (bun_cx + 6, bun_cy - 2, 0),
            (bun_cx + 5, bun_cy - 1, 0),
        ]
    for x, y, ci in pts:
        if 0 <= x < W and 0 <= y < H:
            p[x, y] = px(ci)


def _add_outer_outline_4(im: Image.Image) -> None:
    w, h = im.size
    src = im.copy().load()
    dst = im.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0:
                if any(
                    0 <= x + dx < w and 0 <= y + dy < h and src[x + dx, y + dy][3] == 255
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                ):
                    dst[x, y] = px(0)


def build_hair_bun() -> None:
    # SE: partir de mujer_base/se/se_hair.png (coronilla y fleco organico!)
    se_src = Image.open(FEMALE_MOD_DIR / "se" / "se_hair.png").convert("RGBA")
    se = se_src.copy()
    ps = se.load()

    # Recortar las ondas bajas del bob (y>=16) dejando patilla corta limpia sobre sien
    for y in range(15, H):
        for x in range(W):
            if y >= 17:
                ps[x, y] = TRANSPARENT
            elif y == 16:
                if x < 12 or x > 15:
                    ps[x, y] = TRANSPARENT
                else:
                    ps[x, y] = px(0)
            elif y == 15:
                if x < 11:
                    ps[x, y] = TRANSPARENT
                elif x >= 26:
                    ps[x, y] = TRANSPARENT

    # Suavizar raya central demasiado alta en la frente (y=10..11, x=21..22)
    for (fx, fy, fci) in ((21, 10, 10), (22, 10, 10), (22, 11, 9), (23, 11, 9)):
        ps[fx, fy] = px(fci)

    # Redondear y cerrar contorno izquierdo en y=12..15 para que no quede borde abierto
    for y in range(12, 16):
        xs = [x for x in range(18) if ps[x, y][3] == 255]
        if xs:
            ps[min(xs), y] = px(0)
    # Suavizar pequena esquina derecha debajo de sien (x=25..28, y=14)
    if ps[28, 14][3] == 255:
        ps[28, 14] = px(0)
    # Recoger ligeramente volumen lateral bajo izq (x=9..10 en y=13..15)
    for y in range(13, 16):
        ps[9, y] = TRANSPARENT
        ps[10, y] = px(0) if ps[11, y][3] == 255 else TRANSPARENT

    # Agregar chongo alto + lapiz arriba-izquierda/atras (centro (14, 3))
    _draw_sprite_bun_pencil(se, 14, 3, is_se=True)
    # Asegurar contorno limpio alrededor del fleco y chongo
    for (x, y) in ((12, 15), (13, 15), (14, 15), (15, 15)):
        if ps[x, y][3] == 255:
            ps[x, y] = px(0)
    remove_isolated(se)
    validate_and_save(se, VAR_DIR / "hair_bun" / "se" / "se_hair.png")

    # NE: partir de mujer_base/ne/ne_hair.png conservando espalda organica y recortando vuelo bob
    ne_src = Image.open(FEMALE_MOD_DIR / "ne" / "ne_hair.png").convert("RGBA")
    ne = ne_src.copy()
    pn = ne.load()
    for y in range(20, H):
        for x in range(W):
            pn[x, y] = TRANSPARENT
    # Estrechar suavemente la nuca en y=17..19 para look recogido
    for y, x0, x1 in ((17, 11, 28), (18, 12, 27), (19, 13, 26)):
        for x in range(W):
            if x < x0 or x > x1:
                pn[x, y] = TRANSPARENT
            elif x == x0 or x == x1 or y == 19:
                pn[x, y] = px(0)
    # Recoger volumen lateral bajo en y=15..16
    for y in (15, 16):
        pn[9, y] = TRANSPARENT
        pn[30, y] = TRANSPARENT
        pn[10, y] = px(0)
        pn[29, y] = px(0)

    # Agregar chongo alto + lapiz arriba (centro (20, 3))
    _draw_sprite_bun_pencil(ne, 20, 3, is_se=False)
    remove_isolated(ne)
    validate_and_save(ne, VAR_DIR / "hair_bun" / "ne" / "ne_hair.png")


# ---------------------------------------------------------------------------
# 6. LENTES: Montura fina editable calibrada a mujer_base se_head_bald
#    Ojos SE mujer_base en y=16..17: izq x=20..21, puente x=22..23, der x=24..25
# ---------------------------------------------------------------------------
def build_glasses_module() -> None:
    se = new_canvas()
    ps = se.load()
    for x in (19, 20, 21, 24, 25, 26):
        ps[x, 15] = px(0)
    for x in (16, 17, 18):
        ps[x, 16] = px(0)
    ps[19, 16] = px(0)
    ps[19, 17] = px(25)
    ps[22, 16] = px(0)
    ps[23, 16] = px(0)
    ps[26, 16] = px(0)
    ps[26, 17] = px(25)
    validate_and_save(se, VAR_DIR / "acc_glasses" / "se" / "se_glasses.png")

    ne = new_canvas()
    pn = ne.load()
    for x in (13, 14, 25, 26):
        pn[x, 16] = px(0)
    validate_and_save(ne, VAR_DIR / "acc_glasses" / "ne" / "ne_glasses.png")


# ---------------------------------------------------------------------------
# 7. BUSTO ARTESANAL 96x112: editado DIRECTAMENTE sobre mujer_base_busto_96x112.png
#    Conserva intacto el rostro, ojos, nariz, labios, oreja, cuello y hombros originales!
# ---------------------------------------------------------------------------
def build_maya_bust() -> None:
    base = Image.open(BASE_BUST_PATH).convert("RGBA")
    bw, bh = base.size
    assert (bw, bh) == (96, 112)
    DX, DY = 6, 10  # deja espacio arriba/derecha para el chongo alto y el lapiz

    # Desplazar busto original y extender suavemente los ultimos 10 px inferiores del torso
    shifted = Image.new("RGBA", (bw, bh), TRANSPARENT)
    shifted.alpha_composite(base, (DX, DY))
    orig = img_to_idx(shifted)
    # Rellenar y=102..111 con la ultima fila desplazada (y=101 -> original y=91..101)
    # Mejor: replicar las filas y=100..111 del original desplazadas solo horizontalmente
    # para conservar la inclinacion natural de los hombros!
    raw_orig = img_to_idx(base)
    # En realidad shifted tiene filas originales y=0..101 en destino y=10..111!
    # Asi que NO hace falta rellenar nada abajo: el busto ya llena hasta y=111!

    # 1. Clasificar chaqueta (flood-fill igual que classify_mujer_bust)
    is_jacket = [[False] * bw for _ in range(bh)]
    q: deque[Tuple[int, int]] = deque()
    for y in range(96, bh):
        for x in range(bw):
            if orig[y][x] in (3, 6):
                is_jacket[y][x] = True
                q.append((x, y))
    while q:
        x, y = q.popleft()
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < bw and 80 <= ny < bh and not is_jacket[ny][nx]:
                nc = orig[ny][nx]
                if nc in (2, 3, 6, 37) or (ny >= 94 and nc == 5):
                    is_jacket[ny][nx] = True
                    q.append((nx, ny))

    # 2. Cajas estrictas de ojos y labios originales (desplazadas +DX, +DY)
    def in_left_eye(x: int, y: int) -> bool:
        return (23 + DX) <= x <= (31 + DX) and (39 + DY) <= y <= (46 + DY)

    def in_right_eye(x: int, y: int) -> bool:
        return (41 + DX) <= x <= (51 + DX) and (39 + DY) <= y <= (46 + DY)

    def in_eye(x: int, y: int) -> bool:
        return in_left_eye(x, y) or in_right_eye(x, y)

    def in_mouth(x: int, y: int) -> bool:
        return (32 + DX) <= x <= (42 + DX) and (58 + DY) <= y <= (61 + DY)

    def in_blush(x: int, y: int) -> bool:
        return ((23 + DX) <= x <= (27 + DX) or (46 + DX) <= x <= (51 + DX)) and (49 + DY) <= y <= (51 + DY)

    def in_brow(x: int, y: int) -> bool:
        return ((24 + DX) <= x <= (31 + DX) or (40 + DX) <= x <= (49 + DX)) and (35 + DY) <= y <= (38 + DY)

    # 3. Clasificar cabello original (fuera de ojos, boca, chaqueta y blusa)
    is_hair = [[False] * bw for _ in range(bh)]
    for y in range(bh):
        for x in range(bw):
            ci = orig[y][x]
            if ci < 0 or is_jacket[y][x] or in_eye(x, y) or in_mouth(x, y):
                continue
            if y >= 94 and ci in (41, 33, 40):
                continue
            if ci in (2, 5, 9, 10, 11, 12):
                # Excluir sombra nasal / nariz (x=31..35, y=52..54 orig) y oreja interna
                if (31 + DX) <= x <= (35 + DX) and (52 + DY) <= y <= (55 + DY):
                    continue
                if (54 + DX) <= x <= (64 + DX) and (42 + DY) <= y <= (54 + DY) and ci in (11, 12):
                    continue
                # Excluir sombra facial bajo barbilla / cuello (x=36..54, y=64..86 orig)
                if (36 + DX) <= x <= (54 + DX) and (64 + DY) <= y <= (86 + DY) and ci in (11, 12):
                    continue
                is_hair[y][x] = True
            elif ci in (13, 14) and y < 88 and (x < 24 + DX or x > 56 + DX):
                is_hair[y][x] = True

    # Identificar si un pixel pertenece a la melena baja del bob que queremos RECOGER
    # (conservando coronilla, frente, sienes y patilla junto a oreja).
    # Nota: en lado izquierdo (x < 29+DX) recogemos a partir de y >= 50+DY (dejando mejilla limpia);
    #       en lado derecho (x > 58+DX) recogemos a partir de y >= 56+DY (debajo de oreja).
    def is_bob_tail(x: int, y: int) -> bool:
        if not is_hair[y][x]:
            return False
        oy = y - DY
        ox = x - DX
        # Recortar alas/volumen del bob suelto a ambos lados para silueta recogida hacia el chongo
        if ox < 18 and oy >= 34:
            return True
        if ox < 21 and oy >= 42:
            return True
        if ox < 25 and oy >= 46:
            return True
        if ox < 33 and oy >= 58:
            return True
        if ox > 68 and oy >= 36:
            return True
        if ox > 64 and oy >= 44:
            return True
        if ox > 62 and oy >= 50:
            return True
        if ox > 55 and oy >= 58:
            return True
        if 33 <= ox <= 55 and oy >= 72:
            return True
        return False

    # 4. Construir salida conservando toda la maestria del busto original
    out = new_canvas(bw, bh)
    p = out.load()

    jacket_map = {37: 19, 6: 18, 3: 17, 2: 16, 5: 17}
    warm_skin_map = {39: 14, 40: 40, 14: 13, 13: 12, 12: 11, 11: 11}

    for y in range(bh):
        for x in range(bw):
            ci = orig[y][x]
            if ci < 0:
                continue
            if is_bob_tail(x, y):
                # Si cae sobre el area de los hombros/cardigan (oy >= 80), rellenar luego con cardigan!
                continue
            if ci == 0:
                # Borrar contornos exteriores que solo rodeaban la melena recortada
                oy = y - DY
                ox = x - DX
                if (ox < 18 and oy >= 33) or (ox < 24 and oy >= 45) or (ox > 68 and oy >= 35) or (ox > 62 and oy >= 49):
                    continue
                p[x, y] = px(0)
            elif is_jacket[y][x]:
                p[x, y] = px(jacket_map.get(ci, 17))
            elif y >= 94 and ci in (41, 33, 40):
                p[x, y] = px(ci)
            elif in_eye(x, y):
                # Conservar 100% intactos los ojos femeninos originales (esclerotica, iris cafe, brillo)
                p[x, y] = px(ci)
            elif in_mouth(x, y):
                # Conservar la sonrisa femenina exacta en tonos naturales calidos
                if ci == 37:
                    p[x, y] = px(3)
                elif ci == 38:
                    p[x, y] = px(5)
                elif ci == 39:
                    p[x, y] = px(14)
                else:
                    p[x, y] = px(warm_skin_map.get(ci, ci))
            elif in_brow(x, y) and ci in (9, 10, 5):
                p[x, y] = px(1 if ci in (9, 5) else 25)
            elif is_hair[y][x]:
                # Recolorear cabello original -> negro azulado organico (31/30/25/1)
                ox = x - DX
                oy = y - DY
                if ci in (14, 12) and oy < 36 and ox < 52:
                    p[x, y] = px(31)
                elif ci in (11, 13) and oy < 44 and ox < 58:
                    p[x, y] = px(30)
                elif ci == 2 or (ox >= 58 and oy >= 34):
                    p[x, y] = px(1)
                elif ci in (9, 5) and (oy >= 42 or ox >= 50):
                    p[x, y] = px(1 if oy >= 50 else 25)
                else:
                    p[x, y] = px(25 if ci in (9, 10, 5) else 30)
            elif in_blush(x, y) and ci == 38:
                p[x, y] = px(14)  # quitar rubor rosa -> piel clara calida limpia
            elif ci in warm_skin_map:
                p[x, y] = px(warm_skin_map[ci])
            elif ci == 38:
                p[x, y] = px(13)
            elif ci == 37:
                p[x, y] = px(5)
            elif ci == 5 and y >= 70:
                p[x, y] = px(11)
            else:
                p[x, y] = px(ci)

    # 5. Limpiar posibles contornos huerfanos (0) que quedaron flotando donde estaba el bob
    #    (fuera de la silueta del rostro/oreja/hombros)
    for y in range(bh):
        for x in range(bw):
            if p[x, y] == px(0):
                non_out = sum(
                    1
                    for dx in (-1, 0, 1)
                    for dy in (-1, 0, 1)
                    if (dx or dy)
                    and 0 <= x + dx < bw
                    and 0 <= y + dy < bh
                    and p[x + dx, y + dy][3] == 255
                    and p[x + dx, y + dy] != px(0)
                )
                if non_out == 0:
                    p[x, y] = TRANSPARENT

    # 6. Completar suavemente la linea superior de hombros del cardigan donde antes caia la melena
    #    (rellenando cualquier hueco entre cuello/hombro izquierdo y hombro derecho)
    for y in range(90, bh):
        for x in range(14, 86):
            if p[x, y][3] == 0:
                # Si tiene cardigan debajo o a los lados, cerrar como cardigan verde
                has_below = y + 3 < bh and any(p[x, yy] in (px(16), px(17), px(18), px(19)) for yy in range(y + 1, min(bh, y + 10)))
                has_left = any(p[xx, y] in (px(16), px(17), px(18), px(19)) for xx in range(max(0, x - 12), x))
                has_right = any(p[xx, y] in (px(16), px(17), px(18), px(19)) for xx in range(x + 1, min(bw, x + 12)))
                if has_below and (has_left or has_right):
                    p[x, y] = px(18 if x < 48 else 17)
    # Borde izquierdo del cuello/hombro sobre camisa (solapa curva limpia + 2 botones dorados)
    for (bx, by) in ((32, 102), (32, 103), (33, 102), (33, 103), (31, 108), (31, 109), (32, 108), (32, 109)):
        if p[bx, by][3] == 255:
            p[bx, by] = px(8 if bx in (31, 32) and by in (102, 108) else 7)

    # 7. Anadir contorno oscuro exterior 4-conectado limpio en rostro, mandibula, cuello y hombros recortados
    snap = out.copy().load()
    for y in range(1, bh - 1):
        for x in range(1, bw - 1):
            if snap[x, y][3] == 0:
                # Solo en zonas donde habia rostro/bob/hombro (evitar engrosar otras zonas)
                nb_solid = any(
                    snap[x + dx, y + dy][3] == 255 and snap[x + dx, y + dy] != px(0)
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if nb_solid and y < bh - 1:
                    p[x, y] = px(0)

    # 8. CHONGO ALTO + LAPIZ DORADO detras/arriba de la coronilla original (centro (64, 21))
    def draw_bun_behind(cx: float, cy: float, rx: float, ry: float) -> None:
        for y in range(max(0, int(cy - ry - 1)), min(bh, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 1)), min(bw, int(cx + rx + 2))):
                if p[x, y][3] == 255:
                    continue  # respetar la coronilla/fleco original!
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                d = nx * nx + ny * ny
                if d <= 1.0:
                    if d > 0.80:
                        p[x, y] = px(0)
                    elif ny < -0.25 and nx < 0.20:
                        p[x, y] = px(31)
                    elif ny < 0.25 and nx < 0.40:
                        p[x, y] = px(30)
                    elif ny > 0.45 or nx > 0.55:
                        p[x, y] = px(1)
                    else:
                        p[x, y] = px(25)

    draw_bun_behind(66, 17, 13.5, 11.0)
    # Brillo suave dentro del chongo (solo si esta sobre el chongo)
    for (hx, hy) in ((60, 11), (61, 11), (62, 11), (61, 12)):
        if p[hx, hy] == px(31):
            p[hx, hy] = px(32)

    # Lapiz dorado diagonal atravesando el chongo (arriba-der (83,6) -> abajo-izq (54,25))
    def draw_thick_seg(x0: float, y0: float, x1: float, y1: float, r: float, col: int) -> None:
        steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for i in range(steps + 1):
            t = i / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            for yy in range(int(cy - r - 1), int(cy + r + 2)):
                for xx in range(int(cx - r - 1), int(cx + r + 2)):
                    if 0 <= xx < bw and 0 <= yy < bh and (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                        p[xx, yy] = px(col)

    draw_thick_seg(53, 25, 83, 6, 2.3, 0)
    draw_thick_seg(56, 23, 78, 9, 1.45, 7)
    draw_thick_seg(56, 22, 77, 8, 0.85, 8)
    draw_thick_seg(77, 10, 80, 8, 1.55, 32)
    draw_thick_seg(77, 9, 79, 8, 0.85, 33)
    draw_thick_seg(80, 8, 83, 6, 1.55, 3)
    draw_thick_seg(80, 7, 82, 6, 0.95, 37)
    draw_thick_seg(54, 24, 56, 23, 1.1, 13)
    p[52, 25] = px(0)
    p[53, 25] = px(0)

    # 9. LENTES FINOS OSCUROS calibrados exactamente a los ojos originales desplazados:
    #    Ojo izq: x=29..37, y=49..56  -> marco (27, 48, 12, 10)
    #    Ojo der: x=47..57, y=49..56  -> marco (45, 48, 13, 10)
    frame = px(0)
    rim_in = px(25)
    # Puente fino entre lentes
    for x in range(39, 45):
        p[x, 51] = frame
        p[x, 52] = rim_in
    # Patilla hacia la oreja original derecha (x=58..63)
    for x in range(58, 63):
        p[x, 51] = frame
        p[x, 52] = rim_in
    for ex, ey, ew, eh in ((27, 48, 12, 10), (45, 48, 13, 10)):
        for x in range(ex, ex + ew):
            p[x, ey] = frame
            p[x, ey + eh - 1] = rim_in
        for y in range(ey, ey + eh):
            p[ex, y] = frame
            p[ex + ew - 1, y] = frame
        # Destello sutil 1px en esquina sup-izq del cristal (sin chocar con brillo del iris)
        p[ex + 1, ey + 1] = px(33)

    # Limpieza final de pixeles aislados
    remove_isolated(out)
    validate_and_save(out, VAR_DIR / "busts" / "maya_busto_96x112.png")


def main() -> None:
    build_legs_slacks()
    build_shoes_loafers()
    build_torso_cardigan()
    build_arms_cardigan()
    build_hair_bun()
    build_glasses_module()
    build_maya_bust()
    count = sum(
        len(list((VAR_DIR / sub).rglob("*.png")))
        for sub in ("torso_cardigan", "arm_cardigan", "leg_slacks", "shoe_loafers", "hair_bun", "acc_glasses")
    ) + 1
    print(f"[OK] Generados {count} assets modulares/busto de Maya en {VAR_DIR}")


if __name__ == "__main__":
    main()
