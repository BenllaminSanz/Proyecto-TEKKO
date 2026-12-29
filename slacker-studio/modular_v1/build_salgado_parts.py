#!/usr/bin/env python3
"""Generador modular nativo (40x72 y busto 96x112, paleta oficial 42 colores)
para el Prof. Salgado - Opcion B (Veterano de Biblioteca) y variantes reutilizables.

Produce bajo modular_v1/modules/hombre_base/variants/:
  - torso_tweed/{se,ne}/{se,ne}_torso.png       (saco tweed recoloreable + camisa crema + chaleco vino + pluma roja)
  - arm_suit/{se,ne}/{se,ne}_arm_*.png          (12 poses clonadas de hombre_base con puno de camisa crema)
  - shoe_dress/{se,ne}/{se,ne}_shoe_*.png       (6 poses zapatos de vestir cafe oscuro)
  - hair_professor/{se,ne}/{se,ne}_hair.png     (cabello canoso/clasico compacto con entradas sutiles)
  - facial_mustache/se/se_facial_hair.png       (bigote recortado alineado a se_head_bald)
  - busts/salgado_busto_96x112.png              (busto artesanal sobre hombre_base_busto_96x112)

Reglas:
  - Alfa estrictamente binario {0, 255}.
  - 100% colores dentro de fase0_base/slacker_u_paleta_42.hex.
  - Cero pixeles aislados 1x1.
"""
from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image

W, H = 40, 72
ROOT = Path(__file__).resolve().parent.parent
PALETTE_HEX_FILE = ROOT / "fase0_base" / "slacker_u_paleta_42.hex"
BASE_MOD_DIR = ROOT / "modular_v1" / "modules" / "hombre_base"
VAR_DIR = BASE_MOD_DIR / "variants"
BASE_BUST_PATH = ROOT / "fase0_base" / "hombre_base_busto_96x112.png"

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
    grid: List[List[int]] = []
    for y in range(im.height):
        row: List[int] = []
        for x in range(im.width):
            r, g, b, a = p[x, y]
            if a == 0:
                row.append(-1)
            else:
                row.append(P2I[(r, g, b)])
        grid.append(row)
    return grid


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
                nb = 0
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        if dx == 0 and dy == 0:
                            continue
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < w and 0 <= ny < h and p[nx, ny][3] == 255:
                            nb += 1
                if nb == 0:
                    isolated.append((x, y))
    assert opaque > 0, f"{path}: imagen vacia"
    assert not isolated, f"{path}: pixeles aislados 1x1 detectados: {isolated}"
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, format="PNG")


# ---------------------------------------------------------------------------
# 1. TORSO: Saco tweed (recoloreable) + camisa crema + chaleco vino + pluma roja
# ---------------------------------------------------------------------------
def build_torso_tweed() -> None:
    se_base = Image.open(BASE_MOD_DIR / "se" / "se_torso.png").convert("RGBA")
    se = se_base.copy()
    p = se.load()

    overrides_se: List[Tuple[int, int, int]] = [
        # Cuello camisa crema en V (y=23..26) y pequeno nudo de corbata vino
        (19, 23, 33), (20, 23, 40), (21, 23, 41), (22, 23, 40),
        (19, 24, 16), (20, 24, 40), (21, 24, 41), (22, 24, 40), (23, 24, 16),
        (20, 25, 33), (21, 25, 41), (22, 25, 40), (23, 25, 33), (24, 25, 16),
        # Solapas del saco y abertura en V sobre chaleco vino
        (19, 26, 17), (20, 26, 40), (21, 26, 3),  (22, 26, 40), (23, 26, 17), (24, 26, 17),
        (19, 27, 17), (20, 27, 34), (21, 27, 41), (22, 27, 34), (23, 27, 2),  (24, 27, 17),
        (19, 28, 17), (20, 28, 34), (21, 28, 3),  (22, 28, 3),  (23, 28, 2),  (24, 28, 17),
        (19, 29, 17), (20, 29, 34), (21, 29, 3),  (22, 29, 3),  (23, 29, 2),  (24, 29, 17),
        (19, 30, 17), (20, 30, 34), (21, 30, 3),  (22, 30, 3),  (23, 30, 2),  (24, 30, 17),
        # Boton dorado 1 (y=31)
        (19, 31, 17), (20, 31, 34), (21, 31, 8),  (22, 31, 3),  (23, 31, 2),  (24, 31, 17),
        (19, 32, 17), (20, 32, 34), (21, 32, 3),  (22, 32, 3),  (23, 32, 2),  (24, 32, 17),
        (19, 33, 17), (20, 33, 34), (21, 33, 3),  (22, 33, 3),  (23, 33, 2),  (24, 33, 17),
        (19, 34, 17), (20, 34, 34), (21, 34, 3),  (22, 34, 3),  (23, 34, 2),  (24, 34, 17),
        # Boton dorado 2 (y=35)
        (19, 35, 17), (20, 35, 34), (21, 35, 8),  (22, 35, 3),  (23, 35, 2),  (24, 35, 17),
        (19, 36, 17), (20, 36, 34), (21, 36, 3),  (22, 36, 3),  (23, 36, 2),  (24, 36, 17),
        (19, 37, 17), (20, 37, 34), (21, 37, 3),  (22, 37, 3),  (23, 37, 2),  (24, 37, 17),
        (19, 38, 17), (20, 38, 34), (21, 38, 3),  (22, 38, 3),  (23, 38, 2),  (24, 38, 17),
        (19, 39, 16), (20, 39, 3),  (21, 39, 2),  (22, 39, 2),  (23, 39, 2),  (24, 39, 16),
        # Bajo del saco / cinturon oscuro
        (19, 40, 16), (20, 40, 2),  (21, 40, 2),  (22, 40, 2),  (23, 40, 2),  (24, 40, 16),
        (25, 40, 16),
        # Solapa iluminada izquierda (cluster limpio tweed)
        (14, 24, 19), (15, 25, 19), (14, 26, 19), (15, 26, 19),
        (14, 27, 18), (15, 27, 18),
        # Bolsillo izquierdo del pecho con pluma roja ("El Filtro")
        (14, 28, 4),  (15, 28, 41), (16, 28, 41),
        (14, 29, 16), (15, 29, 16), (16, 29, 16),
        # Luz suave en pecho izquierdo y costura inferior
        (13, 27, 19), (13, 28, 19), (13, 29, 18),
        (14, 35, 17), (15, 35, 17), (16, 35, 17),
    ]
    for x, y, ci in overrides_se:
        p[x, y] = px(ci)

    for y in range(H):
        for x in range(W):
            r, g, b, a = p[x, y]
            if a == 255 and P2I[(r, g, b)] in (30, 31):
                p[x, y] = px(16 if y <= 25 or y >= 39 else 17)

    for y in (27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38):
        if p[18, y][3] == 255 and P2I[p[18, y][:3]] in (18, 17):
            p[18, y] = px(19 if y in (27, 28, 29) else 18)

    validate_and_save(se, VAR_DIR / "torso_tweed" / "se" / "se_torso.png")

    # NE: espalda limpia de saco tweed con cuello crema discreto y abertura trasera
    ne_base = Image.open(BASE_MOD_DIR / "ne" / "ne_torso.png").convert("RGBA")
    ne = ne_base.copy()
    np = ne.load()
    overrides_ne: List[Tuple[int, int, int]] = [
        (17, 23, 33), (18, 23, 40), (19, 23, 40), (20, 23, 40), (21, 23, 33),
        (17, 24, 16), (18, 24, 16), (19, 24, 16), (20, 24, 16), (21, 24, 16),
        (19, 27, 17), (19, 28, 17), (19, 29, 17), (19, 30, 17),
        (19, 31, 17), (19, 32, 17), (19, 33, 17), (19, 34, 17),
        (19, 35, 16), (19, 36, 16), (19, 37, 16), (19, 38, 16), (19, 39, 16), (19, 40, 16),
        (15, 25, 19), (16, 25, 19), (15, 26, 19), (16, 26, 19),
    ]
    for x, y, ci in overrides_ne:
        if np[x, y][3] == 255 or (17 <= x <= 21 and y == 23):
            np[x, y] = px(ci)

    validate_and_save(ne, VAR_DIR / "torso_tweed" / "ne" / "ne_torso.png")


# ---------------------------------------------------------------------------
# 2. BRAZOS: clon exacto de hombre_base con puno de camisa crema en muneca
# ---------------------------------------------------------------------------
def build_arms_suit() -> None:
    sleeve_idxs = {16, 17, 18, 19}
    skin_idxs = {11, 12, 13, 14}
    for d_low in ("se", "ne"):
        for pose in (
            "arm_far_idle",
            "arm_far_fwd",
            "arm_far_back",
            "arm_near_idle",
            "arm_near_fwd",
            "arm_near_back",
        ):
            src = BASE_MOD_DIR / d_low / f"{d_low}_{pose}.png"
            im = Image.open(src).convert("RGBA")
            grid = img_to_idx(im)
            out = im.copy()
            op = out.load()
            for y in range(H):
                for x in range(W):
                    ci = grid[y][x]
                    if ci not in sleeve_idxs:
                        continue
                    touches_skin = False
                    if y + 1 < H and grid[y + 1][x] in skin_idxs:
                        touches_skin = True
                    elif (
                        (x > 0 and grid[y][x - 1] in skin_idxs)
                        or (x + 1 < W and grid[y][x + 1] in skin_idxs)
                    ):
                        touches_skin = True
                    if touches_skin:
                        op[x, y] = px(40 if ci in (18, 19) else 33)
            validate_and_save(out, VAR_DIR / "arm_suit" / d_low / f"{d_low}_{pose}.png")


# ---------------------------------------------------------------------------
# 3. ZAPATOS: clon exacto de hombre_base recoloreados a cuero cafe oscuro
# ---------------------------------------------------------------------------
def build_shoes_dress() -> None:
    remap = {
        41: 11,
        40: 10,
        33: 10,
        32: 9,
        31: 9,
        30: 9,
        26: 9,
        25: 1,
        1: 1,
        0: 0,
    }
    for d_low in ("se", "ne"):
        for sp in sorted((BASE_MOD_DIR / d_low).glob(f"{d_low}_shoe_*.png")):
            im = Image.open(sp).convert("RGBA")
            p = im.load()
            for y in range(H):
                for x in range(W):
                    r, g, b, a = p[x, y]
                    if a == 255:
                        ci = P2I[(r, g, b)]
                        p[x, y] = px(remap.get(ci, ci))
            validate_and_save(im, VAR_DIR / "shoe_dress" / d_low / sp.name)


# ---------------------------------------------------------------------------
# 4. CABELLO: Profesor clasico compacto con raya lateral y entradas sutiles
# ---------------------------------------------------------------------------
def build_hair_professor() -> None:
    # Rampa estandar de cabello (14, 12, 11, 10, 9, 1, 0) -> con hair_color_idx=8
    # se recolorea a gris plateado (41, 33, 32, 31, 30, 25, 0).
    tok = {".": -1, "#": 0, "@": 1, "%": 9, "&": 10, "+": 11, "o": 12}

    def paint(im: Image.Image, x0: int, y0: int, rows: List[str]) -> None:
        p = im.load()
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                ci = tok[ch]
                if ci >= 0:
                    p[x0 + dx, y0 + dy] = px(ci)

    # SE: frente despejada equilibrada (sin parecer calvo) con mechon lateral pulcro
    se = new_canvas()
    paint(
        se,
        13,
        4,
        [
            ".....######.....",  # y=4
            "...##%%&&&%##...",  # y=5 coronilla compacta
            "..#%%&&&&+&&%#..",  # y=6
            ".#%&&+++++&&%#..",  # y=7 luz suave lateral
            ".#%&&++oo++&&%#.",  # y=8
            "#%&&++&&&++%%%#.",  # y=9 fleco/raya lateral suave sobre frente izq
            "#%&&&+%%&&..%%#.",  # y=10 entrada derecha discreta
            "#%&&&%%.....%%#.",  # y=11
            "#%&+&&%......%#.",  # y=12 sienes prolijas
            "#%&&&%........#.",  # y=13
            "#%&%..........#.",  # y=14 patilla izquierda limpia
            "#%&%..........#.",  # y=15 sin tapar lentes
            ".#%#............",  # y=16
            ".##.............",  # y=17
        ],
    )
    validate_and_save(se, VAR_DIR / "hair_professor" / "se" / "se_hair.png")

    # NE: vista trasera limpia con volumen organico y nuca recortada
    ne = new_canvas()
    paint(
        ne,
        12,
        4,
        [
            "......######......",  # y=4
            "....##%%&&&%##....",  # y=5
            "...#%%&&&&&&&%#...",  # y=6
            "..#%&&+++++&&&%#..",  # y=7
            ".#%&&++oo++&&&%%#.",  # y=8
            ".#%&&++o+++&&&%%#.",  # y=9
            ".#%&&&++++&&&&%%#.",  # y=10
            ".#%&&&++++&&&%%%#.",  # y=11
            ".#%&&&&&&&%&&%%%#.",  # y=12
            ".#%&&&&&&&&%%%%%#.",  # y=13
            "..#%&&&&&&&%%%%#..",  # y=14
            "..#%%&&&&&%%%%%#..",  # y=15
            "...#%%&&&%%%%%#...",  # y=16
            "...#%%%&%%%%%%#...",  # y=17
            "....#%%%%@%%%#....",  # y=18
            ".....##%@%%##.....",  # y=19 nuca pulcra
            ".......####.......",  # y=20
        ],
    )
    validate_and_save(ne, VAR_DIR / "hair_professor" / "ne" / "ne_hair.png")


# ---------------------------------------------------------------------------
# 5. BIGOTE: recortado limpio sobre labio superior (recoloreable)
# ---------------------------------------------------------------------------
def build_facial_mustache() -> None:
    se = new_canvas()
    p = se.load()
    for x, ci in ((20, 9), (21, 10), (22, 11), (23, 10), (24, 9)):
        p[x, 18] = px(ci)
    p[20, 19] = px(1)
    p[24, 19] = px(1)
    validate_and_save(se, VAR_DIR / "facial_mustache" / "se" / "se_facial_hair.png")


# ---------------------------------------------------------------------------
# 6. BUSTO ARTESANAL: Prof. Salgado (96x112 sobre hombre_base_busto_96x112)
# ---------------------------------------------------------------------------
def build_salgado_bust() -> None:
    base = Image.open(BASE_BUST_PATH).convert("RGBA")
    w, h = base.size
    assert (w, h) == (96, 112)
    orig = img_to_idx(base)
    out = base.copy()
    p = out.load()

    # 1. Identificar region de cabello (flood-fill desde pixels 9/10 en y < 44)
    #    para no dejar pecas marrones (11/12/13) sueltas dentro del cabello canoso.
    is_hair = [[False] * w for _ in range(h)]
    stack: List[Tuple[int, int]] = []
    for y in range(18, 44):
        for x in range(30, 82):
            if orig[y][x] in (9, 10):
                is_hair[y][x] = True
                stack.append((x, y))
    while stack:
        x, y = stack.pop()
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 17 <= ny < 66 and not is_hair[ny][nx]:
                nc = orig[ny][nx]
                if nc in (9, 10):
                    is_hair[ny][nx] = True
                    stack.append((nx, ny))
    # Absorber pixeles 11/12/13 atrapados dentro del cabello (al menos 3 vecinos de pelo)
    for _ in range(2):
        to_add: List[Tuple[int, int]] = []
        for y in range(18, 56):
            for x in range(30, 82):
                if not is_hair[y][x] and orig[y][x] in (11, 12, 13):
                    hnb = 0
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < w and 0 <= ny < h and is_hair[ny][nx]:
                            hnb += 1
                    if hnb >= 3:
                        to_add.append((x, y))
        for x, y in to_add:
            is_hair[y][x] = True

    # 2. Pintar cabello plateado canoso con clusters organicos (sin cortes rectos!)
    #    y chaqueta verde -> cafe tweed (12, 11, 10, 9).
    for y in range(h):
        for x in range(w):
            ci = orig[y][x]
            if ci < 0:
                continue
            in_eye = (47 <= x <= 56 or 62 <= x <= 71) and (49 <= y <= 54)
            if is_hair[y][x] and not in_eye:
                # Curva organica de luz arriba-izq (sigue volumen del craneo)
                dist_hi = ((x - 49) * 0.85) ** 2 + ((y - 28) * 1.15) ** 2
                dist_mid = ((x - 53) * 0.72) ** 2 + ((y - 34) * 0.9) ** 2
                if dist_hi < 130 and ci == 10:
                    p[x, y] = px(33)
                elif dist_hi < 185:
                    p[x, y] = px(33 if (ci == 10 and x < 50 and y < 32) else 32)
                elif dist_mid < 420 and x < 68 and y < 48:
                    p[x, y] = px(32 if ci == 10 else 31)
                elif x >= 70 or y >= 50:
                    p[x, y] = px(25 if ci == 9 else 30)
                else:
                    p[x, y] = px(31 if ci == 10 else 30)
            elif ci in (16, 17, 18, 19):
                tweed_map = {19: 12, 18: 11, 17: 10, 16: 9}
                p[x, y] = px(tweed_map[ci])
            elif y >= 82 and ci in (40, 41, 32):
                p[x, y] = px(41 if ci == 41 else (40 if ci == 40 else 33))

    # 3. Entradas sutiles en la frente (curva suave y natural)
    for y in range(33, 41):
        for x in range(52, 67):
            if not is_hair[y][x]:
                continue
            dx = (x - 59.5) / 6.2
            dy = (y - 39.5) / 5.5
            if dx * dx + dy * dy <= 1.05:
                p[x, y] = px(14 if y >= 37 and x <= 63 else 13)

    # 4. Cejas canosas marcadas y serias (y=44..46)
    for x in range(46, 56):
        p[x, 45] = px(31 if x >= 52 else 30)
        p[x, 46] = px(25)
        if x <= 53:
            p[x, 44] = px(32)
    for x in range(62, 71):
        p[x, 45] = px(30)
        p[x, 46] = px(25)
        if x >= 64:
            p[x, 44] = px(31)

    # 5. Lineas sutiles de expresion/edad (clusters suaves junto a ojos/mejilla)
    for (x, y) in ((44, 52), (44, 53), (45, 55), (56, 58), (57, 59)):
        p[x, y] = px(12)

    # 6. Camisa crema, corbata vino, chaleco vino limpio con solapas diagonales suaves
    for y in range(82, h):
        for x in range(w):
            ci = orig[y][x]
            if ci < 0 or ci not in (40, 41, 32):
                continue
            # Abertura central V
            if y <= 94 and 46 <= x <= 62:
                if y >= 87 and 52 <= x <= 56:
                    p[x, y] = px(4 if (y <= 91 and 53 <= x <= 55) else 3)
                else:
                    p[x, y] = px(41 if x <= 54 else 40)
            elif y >= 91 and 41 <= x <= 68:
                if x in (41, 68):
                    p[x, y] = px(0)
                elif x >= 63:
                    p[x, y] = px(2)
                elif x <= 46:
                    p[x, y] = px(34)
                else:
                    p[x, y] = px(3)
            else:
                p[x, y] = px(40)

    # Botones dorados del chaleco
    for by in (98, 105):
        for dy in (0, 1):
            for dx in (0, 1):
                p[53 + dx, by + dy] = px(8 if (dx == 0 and dy == 0) else 7)

    # Solapas oscuras tweed bordeando suavemente la V (sin dientes)
    for y in range(84, h):
        if y < 94:
            lx = 46 - (y - 84) // 2
            rx = 62 + (y - 84) // 2
        else:
            lx = 41
            rx = 68
        for dx in (0, 1, 2):
            xx = lx - dx
            if 0 <= xx < w and orig[y][xx] >= 0:
                p[xx, y] = px(9 if dx == 0 else 10)
        for dx in (0, 1):
            xx = rx + dx
            if 0 <= xx < w and orig[y][xx] >= 0:
                p[xx, y] = px(9)

    # Bolsillo superior del pecho (lado derecho en pantalla) + pluma roja
    for x in range(72, 83):
        if orig[98][x] >= 0:
            p[x, 98] = px(9)
        if orig[99][x] >= 0:
            p[x, 99] = px(33 if x < 79 else 32)
        if orig[100][x] >= 0:
            p[x, 100] = px(0)
    for px_x, px_y, ci in [
        (77, 92, 8), (78, 92, 8),
        (76, 93, 4), (77, 93, 4),
        (76, 94, 4), (77, 94, 3),
        (75, 95, 4), (76, 95, 3),
        (75, 96, 4), (76, 96, 3),
        (74, 97, 4), (75, 97, 3),
        (74, 98, 2), (75, 98, 2),
    ]:
        if orig[px_y][px_x] >= 0:
            p[px_x, px_y] = px(ci)

    # 7. Bigote canoso recortado (mas plateado y limpio)
    mustache_rows = [
        (63, 55, 64),
        (64, 53, 66),
        (65, 52, 67),
        (66, 51, 68),
        (67, 51, 68),
        (68, 51, 55),
    ]
    for y, x0, x1 in mustache_rows:
        for x in range(x0, x1):
            if y == 63 or (y == 64 and x in (54, 55, 56, 57, 58)):
                p[x, y] = px(33)
            elif y == 67 or x == x1 - 1 or x == x0:
                p[x, y] = px(25 if y >= 67 else 30)
            else:
                p[x, y] = px(32 if x < 61 else 31)
    for x in range(64, 68):
        p[x, 68] = px(25)
    for x in range(56, 63):
        p[x, 69] = px(11)
        p[x, 70] = px(13)

    # 8. Lentes rectangulares finos de profesor (sin tapar pupilas)
    frame = px(0)
    rim_in = px(25)
    glint = px(41)
    for x in range(36, 46):
        p[x, 49] = frame
        p[x, 50] = rim_in
    for x in range(58, 61):
        p[x, 50] = frame
        p[x, 51] = rim_in
    for ex, ey, ew, eh in ((45, 47, 13, 9), (61, 47, 13, 9)):
        for x in range(ex, ex + ew):
            p[x, ey] = frame
            p[x, ey + eh - 1] = rim_in
        for y in range(ey, ey + eh):
            p[ex, y] = frame
            p[ex + ew - 1, y] = frame
        p[ex + 2, ey + 1] = glint
        p[ex + 3, ey + 1] = glint

    validate_and_save(out, VAR_DIR / "busts" / "salgado_busto_96x112.png")


def main() -> None:
    build_torso_tweed()
    build_arms_suit()
    build_shoes_dress()
    build_hair_professor()
    build_facial_mustache()
    build_salgado_bust()
    count = sum(
        len(list((VAR_DIR / sub).rglob("*.png")))
        for sub in ("torso_tweed", "arm_suit", "shoe_dress", "hair_professor", "facial_mustache")
    ) + 1
    print(f"[OK] Generados {count} assets modulares/busto de Prof. Salgado en {VAR_DIR}")


if __name__ == "__main__":
    main()
