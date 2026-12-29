#!/usr/bin/env python3
"""Generador modular nativo (40x72 y busto 96x112, paleta oficial 42 colores)
para Leo "El Siesta" Paredes - Opcion A (Beanie rojo urbano + Hoodie Azul Varsity)
y variantes reutilizables.

Produce bajo modular_v1/modules/hombre_base/variants/:
  - hair_beanie/{se,ne}/{se,ne}_hair.png        (beanie rojo urbano inmune a hair_color_idx + mechones)
  - torso_hoodie/{se,ne}/{se,ne}_torso.png      (hoodie cerrado recoloreable + cordones crema + canguro)
  - arm_hoodie/{se,ne}/{se,ne}_arm_*.png        (12 poses clonadas de hombre_base con puno de sudadera)
  - busts/leo_busto_96x112.png                  (busto artesanal sobre hombre_base_busto_96x112)

Reglas de seguridad de recoloreo (art_modular.py):
  - En hair_beanie: NO usar indices 2 ni 5 en el gorro (se remapean con hair_color_idx).
    Solo usar 4 (#EC273F), 3 (#AC2847), 6 (#DE5D3A), 37 (#FA6E79) y 0 (#10121C) para el beanie.
    Los mechones castanos usan 12, 11, 10, 9, 1 para seguir recoloreando bien.
  - En torso_hoodie: usar 19, 18, 17, 16 (recoloreables por top_color_idx; 3 = Azul Varsity).
    NO usar 25 ni 30 (se remapean por bottom_color_idx). Cordones crema en 41, 40, 33, 32.
  - En arm_hoodie: manos en 11..14 (sk_map), mangas en 16..19 (tp_map).
  - Alfa estrictamente binario {0, 255}, 100% paleta 42, cero pixeles aislados 1x1.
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


# ---------------------------------------------------------------------------
# 1. HAIR + BEANIE: gorro beanie rojo urbano caido + mechones castanos
#    (Inmune a hair_color_idx en el gorro: solo usa 0, 3, 4, 6, 37)
# ---------------------------------------------------------------------------
def build_hair_beanie() -> None:
    tok = {
        ".": -1,
        "#": 0,   # #10121C outline / pliegue
        "r": 3,   # #AC2847 rojo sombra / acanalado
        "R": 4,   # #EC273F rojo base beanie
        "h": 37,  # #FA6E79 brillo superior beanie
        "w": 6,   # #DE5D3A matiz calido transicion
        # Cabello castano (recoloreable por hair_color_idx)
        "@": 1,   # #2C1E31 sombra profunda cabello
        "%": 9,   # #4D3533 sombra cabello
        "&": 10,  # #6E4C30 base cabello
        "+": 11,  # #A26D3F luz cabello
    }

    def paint(im: Image.Image, x0: int, y0: int, rows: List[str]) -> None:
        p = im.load()
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                ci = tok[ch]
                if ci >= 0:
                    p[x0 + dx, y0 + dy] = px(ci)

    # SE: copa roja caida ligeramente atras-izquierda, borde doblado en clusters limpios 2px,
    # mechones castanos en frente (y=11..13) y sienes/patillas (ojos y=16..17 libres)
    se = new_canvas()
    paint(
        se,
        10,
        2,
        [
            ".......#######......",  # y=2
            ".....##hhRRRrr#.....",  # y=3 copa con cluster de luz arriba-izq
            "....#hhRRRRRrr##....",  # y=4
            "...#hhRRRRRRRRrr#...",  # y=5 slouch suave hacia izq-atras
            "..#rRRRRRRRRRRrr##..",  # y=6
            "..#rrrrRRRRRRRrrr#..",  # y=7 costura continua sin muesca negra
            "..#RRrrRRrrRRrrRR#..",  # y=8 borde acanalado en clusters de 2px
            "..#RRrrRRrrRRrrRR#..",  # y=9
            "..##rrrrrrrrrrrr##..",  # y=10 base del gorro
            "...#&++&&%%&&&%%#...",  # y=11 fleco castano limpio en clusters
            "...#&&&+%%%&&&%%#...",  # y=12 mechones despeinados sobre frente
            "...#&&&%..&...&%#...",  # y=13 deja despejada la frente/cejas
            "...#&%&%.......##...",  # y=14 patilla izq
            "....#%@%........#...",  # y=15 ojos y=16..17 completamente libres
            "....#%@%............",  # y=16
            ".....##.............",  # y=17
        ],
    )
    validate_and_save(se, VAR_DIR / "hair_beanie" / "se" / "se_hair.png")

    # NE: vista trasera con caida del beanie rojo en clusters 2px y mechones nuca
    ne = new_canvas()
    paint(
        ne,
        11,
        2,
        [
            "......#######......",  # y=2
            "....##hhRRRrr#.....",  # y=3
            "...#hhRRRRRRrr#....",  # y=4
            "..#hhRRRRRRRrrr#...",  # y=5
            "..#hRRRRRRRRrrr#...",  # y=6
            "..#rRRRRRRRRrrr#...",  # y=7
            ".#rrRRRRRRRRrrrr#..",  # y=8 bolsa trasera del beanie
            ".#rrRRRRRRRRrrrr#..",  # y=9
            ".##rrrrrrrrrrrrr##.",  # y=10 costura continua del borde doblado
            ".#RRrrRRrrRRrrRRR#.",  # y=11 borde acanalado en clusters de 2px
            ".#RRrrRRrrRRrrRRR#.",  # y=12
            ".##rrrrrrrrrrrrr##.",  # y=13 base del gorro
            "..#%&&++&&&&&%%%#..",  # y=14 cabello nuca
            "..#%&&&++&&&%%%%#..",  # y=15
            "..#%%%&&&&&%%%%%#..",  # y=16
            "...#%%&&&%%%%%%#...",  # y=17
            "...#%%%@%%%%%%%#...",  # y=18
            "....#%%@@%@@%%#....",  # y=19
            ".....##%%..%%#.....",  # y=20 mechones sueltos nuca
            ".......##..##......",  # y=21
        ],
    )
    validate_and_save(ne, VAR_DIR / "hair_beanie" / "ne" / "ne_hair.png")


# ---------------------------------------------------------------------------
# 2. TORSO HOODIE: sudadera cerrada recoloreable + cuello capucha + cordones crema + canguro
#    (Solo usa 16..19 para top recoloreable; NO usa 25 ni 30; crema en 41,40,33,32)
# ---------------------------------------------------------------------------
def build_torso_hoodie() -> None:
    def scrub_forbidden(im: Image.Image) -> None:
        """Elimina indices 25/30/31 heredados de hombre_base_torso (remapeables por bottom)."""
        p = im.load()
        for y in range(H):
            for x in range(W):
                r, g, b, a = p[x, y]
                if a == 255:
                    ci = P2I[(r, g, b)]
                    if ci in (25, 30, 31):
                        p[x, y] = px(16 if y <= 24 or y >= 39 else 17)

    # SE: editar directamente desde hombre_base/se/se_torso.png para empalmes exactos
    se_base = Image.open(BASE_MOD_DIR / "se" / "se_torso.png").convert("RGBA")
    se = se_base.copy()
    sp = se.load()

    # Rellenar el pecho blanco abierto (playera interior) con cuerpo de sudadera
    for y in range(23, 41):
        for x in range(19, 26):
            if sp[x, y][3] == 255:
                ci = P2I[sp[x, y][:3]]
                if ci in (40, 41, 33, 32, 30, 31, 25):
                    # Sombra hacia la derecha, luz hacia el pecho central/izq
                    if x >= 24:
                        sp[x, y] = px(17)
                    elif x <= 21 and 27 <= y <= 33:
                        sp[x, y] = px(19)
                    else:
                        sp[x, y] = px(18)

    # Cuello grueso de capucha relajada (y=22..26)
    collar_px: List[Tuple[int, int, int]] = [
        # Borde superior alrededor del cuello
        (17, 22, 19), (18, 22, 19), (19, 22, 18), (20, 22, 18), (21, 22, 17), (22, 22, 17), (23, 22, 16),
        (16, 23, 19), (17, 23, 19), (18, 23, 18), (19, 23, 17), (20, 23, 16), (21, 23, 16), (22, 23, 16), (23, 23, 17), (24, 23, 16),
        # Base doblada de la capucha al frente con abertura en V corta
        (17, 24, 18), (18, 24, 19), (19, 24, 17), (20, 24, 16), (21, 24, 17), (22, 24, 17), (23, 24, 16), (24, 24, 16),
        (18, 25, 17), (19, 25, 18), (20, 25, 16), (21, 25, 16), (22, 25, 16), (23, 25, 17), (24, 25, 16),
        (19, 26, 17), (20, 26, 17), (21, 26, 16), (22, 26, 17), (23, 26, 17),
        # Luz limpia hombro/pecho izquierdo
        (13, 26, 19), (14, 26, 19), (15, 26, 19),
        (14, 27, 19), (15, 27, 19), (16, 27, 19),
        (14, 28, 19), (15, 28, 19),
        (17, 27, 18), (18, 27, 18),
    ]
    for x, y, ci in collar_px:
        if sp[x, y][3] == 255 or (17 <= x <= 23 and y == 22):
            sp[x, y] = px(ci)

    # Dos cordones crema fijos (41, 40, 33) con ojales discretos (0)
    drawstring_px: List[Tuple[int, int, int]] = [
        # Cordon izquierdo
        (19, 25, 0),
        (19, 26, 41),
        (19, 27, 40),
        (19, 28, 40),
        (19, 29, 33),
        (19, 30, 33),
        # Cordon derecho (ligeramente mas corto/asimetrico = look relajado)
        (22, 25, 0),
        (22, 26, 40),
        (22, 27, 40),
        (22, 28, 33),
        (22, 29, 32),
    ]
    for x, y, ci in drawstring_px:
        sp[x, y] = px(ci)

    # Costura suave de bolsillo canguro frontal (y=32..37, x=14..24)
    # Linea superior horizontal limpia
    for x in range(15, 24):
        sp[x, 32] = px(17 if x < 22 else 16)
    # Cuerpo iluminado del canguro
    for y in range(33, 38):
        for x in range(15, 24):
            if sp[x, y][3] == 255:
                if x == 15 or x == 23:
                    sp[x, y] = px(16)
                elif y == 33 and x <= 20:
                    sp[x, y] = px(19)
                elif x >= 22:
                    sp[x, y] = px(17)
                else:
                    sp[x, y] = px(18)
    # Aberturas laterales inclinadas del canguro
    sp[14, 33] = px(16)
    sp[14, 34] = px(16)
    sp[14, 35] = px(16)
    sp[14, 36] = px(17)
    sp[24, 33] = px(16)
    sp[24, 34] = px(16)
    sp[24, 35] = px(16)
    # Linea inferior del bolsillo
    for x in range(15, 24):
        sp[x, 37] = px(16)

    # Pretina elastica acanalada en clusters limpios (y=38..40)
    for x in range(13, 25):
        rib_col = 18 if (x in (14, 15, 18, 19)) else 17
        if sp[x, 38][3] == 255 and P2I[sp[x, 38][:3]] != 0:
            sp[x, 38] = px(rib_col)
        if sp[x, 39][3] == 255 and P2I[sp[x, 39][:3]] != 0:
            sp[x, 39] = px(17 if x in (14, 15, 18, 19) else 16)
        if sp[x, 40][3] == 255 and P2I[sp[x, 40][:3]] != 0:
            sp[x, 40] = px(16)
    # Cerrar borde inferior limpio en y=41 (no dejar muesca central de chamarra abierta)
    for x in range(19, 25):
        if sp[x, 41][3] == 0:
            sp[x, 41] = px(16)

    scrub_forbidden(se)
    validate_and_save(se, VAR_DIR / "torso_hoodie" / "se" / "se_torso.png")

    # NE: capucha doblada descansando sobre espalda superior (y=22..30) + pretina limpia
    ne_base = Image.open(BASE_MOD_DIR / "ne" / "ne_torso.png").convert("RGBA")
    ne = ne_base.copy()
    np = ne.load()

    # Capucha trasera en V redondeada (clusters limpios)
    hood_back: List[Tuple[int, int, int]] = [
        # Borde cuello
        (16, 23, 19), (17, 23, 19), (18, 23, 18), (19, 23, 18), (20, 23, 17), (21, 23, 17), (22, 23, 16),
        # Cuerpo superior de capucha
        (14, 24, 18), (15, 24, 19), (16, 24, 19), (17, 24, 19), (18, 24, 18), (19, 24, 18), (20, 24, 18), (21, 24, 17), (22, 24, 17), (23, 24, 16),
        (14, 25, 17), (15, 25, 19), (16, 25, 19), (17, 25, 18), (18, 25, 18), (19, 25, 18), (20, 25, 17), (21, 25, 17), (22, 25, 16), (23, 25, 16),
        (15, 26, 17), (16, 26, 18), (17, 26, 18), (18, 26, 18), (19, 26, 17), (20, 26, 17), (21, 26, 17), (22, 26, 16),
        (15, 27, 16), (16, 27, 17), (17, 27, 18), (18, 27, 18), (19, 27, 17), (20, 27, 17), (21, 27, 16), (22, 27, 16),
        (16, 28, 16), (17, 28, 16), (18, 28, 17), (19, 28, 16), (20, 28, 16), (21, 28, 16),
        (17, 29, 16), (18, 29, 16), (19, 29, 16), (20, 29, 16),
        # Costura central sutil de la capucha
        (18, 25, 17), (18, 26, 17), (18, 27, 16), (18, 28, 16),
    ]
    for x, y, ci in hood_back:
        if np[x, y][3] == 255 or (17 <= x <= 21 and y == 23):
            np[x, y] = px(ci)

    # Sombra bajo la capucha para darle volumen
    for x in range(16, 22):
        if np[x, 30][3] == 255:
            np[x, 30] = px(17)

    # Pretina elastica trasera limpia en clusters (y=39..41)
    for x in range(14, 26):
        is_hi = x in (15, 16, 19, 20, 23)
        if np[x, 39][3] == 255 and P2I[np[x, 39][:3]] != 0:
            np[x, 39] = px(18 if is_hi else 17)
        if np[x, 40][3] == 255 and P2I[np[x, 40][:3]] != 0:
            np[x, 40] = px(17 if is_hi else 16)
        if np[x, 41][3] == 255 and P2I[np[x, 41][:3]] != 0:
            np[x, 41] = px(16)

    scrub_forbidden(ne)
    validate_and_save(ne, VAR_DIR / "torso_hoodie" / "ne" / "ne_torso.png")


# ---------------------------------------------------------------------------
# 3. BRAZOS HOODIE: 12 poses clonadas de hombre_base con puno elastico de sudadera
# ---------------------------------------------------------------------------
def build_arms_hoodie() -> None:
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
                    touches_skin = (
                        (y + 1 < H and grid[y + 1][x] in skin_idxs)
                        or (y + 2 < H and grid[y + 2][x] in skin_idxs and grid[y + 1][x] in sleeve_idxs)
                    )
                    if touches_skin:
                        # Puno elastico solido de sudadera (sin dithering)
                        on_wrist = y + 1 < H and grid[y + 1][x] in skin_idxs
                        op[x, y] = px(16 if on_wrist else 17)
            validate_and_save(out, VAR_DIR / "arm_hoodie" / d_low / f"{d_low}_{pose}.png")


# ---------------------------------------------------------------------------
# 4. BUSTO ARTESANAL: Leo "El Siesta" Paredes (96x112 sobre hombre_base_busto_96x112)
# ---------------------------------------------------------------------------
def build_leo_bust() -> None:
    base = Image.open(BASE_BUST_PATH).convert("RGBA")
    w, h = base.size
    assert (w, h) == (96, 112)
    orig = img_to_idx(base)
    out = base.copy()
    p = out.load()

    # 1. Reemplazar chamarra verde (16..19) por hoodie Azul Varsity (25..28)
    varsity_map = {19: 28, 18: 27, 17: 26, 16: 25}
    for y in range(h):
        for x in range(w):
            ci = orig[y][x]
            if ci in varsity_map:
                p[x, y] = px(varsity_map[ci])

    # 2. Rellenar camiseta blanca interior y cualquier resto beige/crema lateral (y >= 84)
    for y in range(84, h):
        for x in range(36, 78):
            ci = orig[y][x]
            if ci in (40, 41, 32, 33, 14, 13):
                # No tocar piel real del cuello superior
                if y < 91 and ci in (14, 13) and 48 <= x <= 64:
                    continue
                if x <= 46:
                    p[x, y] = px(27 if x >= 41 else 26)
                elif x >= 66:
                    p[x, y] = px(25 if x >= 70 else 26)
                else:
                    p[x, y] = px(27 if y < 104 else 26)

    # 3. Cuello de capucha relajado doblado sobre claviculas y hombros (clusters suaves)
    collar_pts: List[Tuple[int, int, int]] = []
    for y in range(80, 96):
        lx = 38 - (y - 80) // 4
        rx = 71 + (y - 80) // 4
        if y <= 89:
            for x in range(lx, 49 + (y - 80) // 2):
                if 0 <= x < w and orig[y][x] >= 0:
                    if x == lx:
                        col = 0
                    elif y <= 83 and x <= lx + 4:
                        col = 28
                    elif x <= lx + 5:
                        col = 27
                    else:
                        col = 26
                    collar_pts.append((x, y, col))
            for x in range(65 - (y - 80) // 2, rx + 1):
                if 0 <= x < w and orig[y][x] >= 0:
                    col = 0 if x == rx else (25 if x > rx - 3 else 26)
                    collar_pts.append((x, y, col))
        else:
            for x in range(44, 70):
                if orig[y][x] >= 0:
                    if y == 90:
                        col = 25 if 49 <= x <= 64 else 26
                    elif y == 91:
                        col = 27 if x < 63 else 26
                    elif y == 92:
                        col = 27 if x < 58 else 26
                    else:
                        col = 26 if x < 63 else 25
                    collar_pts.append((x, y, col))
    for x, y, ci in collar_pts:
        p[x, y] = px(ci)

    # Sombra interior de la capucha junto al cuello
    for y in range(82, 91):
        for x in (42, 43, 66, 67):
            if orig[y][x] >= 0 and P2I[p[x, y][:3]] in (26, 27, 28):
                p[x, y] = px(25)

    # Limpiar franja crema residual junto al cordon derecho en y=96..111
    for y in range(96, h):
        for x in range(64, 74):
            if orig[y][x] in (13, 14, 40, 41, 32, 33):
                p[x, y] = px(26 if x < 69 else 25)

    # Dos cordones crema fijos (41, 40, 33, 32) saliendo de ojales en y=92
    for ojal_x in (49, 64):
        for dy in (0, 1):
            for dx in (0, 1):
                p[ojal_x + dx, 92 + dy] = px(0)
    # Cordon izquierdo (mas largo)
    for y in range(94, 110):
        off = 0 if y < 100 else (-1 if y < 106 else -1)
        cx = 49 + off
        p[cx - 1, y] = px(0)
        p[cx, y] = px(41 if y < 101 else 40)
        p[cx + 1, y] = px(33 if y < 105 else 32)
        p[cx + 2, y] = px(0)
    # Aglet crema/oscuro punta izq
    for dx in (0, 1):
        p[48 + dx, 109] = px(41 if dx == 0 else 32)
        p[48 + dx, 110] = px(0)
    # Cordon derecho (mas corto = asimetria relajada)
    for y in range(94, 107):
        off = 0 if y < 101 else 1
        cx = 64 + off
        p[cx - 1, y] = px(0)
        p[cx, y] = px(40 if y < 101 else 33)
        p[cx + 1, y] = px(32)
        p[cx + 2, y] = px(0)
    for dx in (0, 1):
        p[65 + dx, 106] = px(40 if dx == 0 else 32)
        p[65 + dx, 107] = px(0)

    # 4. Expresion "El Siesta" sobre ojos, cejas y boca originales
    # Parpados superiores ligeramente caidos (sin tapar pupila ni brillo 1px!)
    # Ojo izq original: iris/esclerotica en x=47..56, y=50..53
    for x in range(47, 56):
        p[x, 50] = px(13 if x <= 51 else 12)
        p[x, 51] = px(0 if x in (48, 49, 50, 51, 52, 53) else 11)
    # Restaurar esclerotica + pupila + brillo nitido debajo del parpado
    p[48, 52] = px(40)
    p[49, 52] = px(0)
    p[50, 52] = px(0)
    p[51, 52] = px(9)
    p[52, 52] = px(41)  # brillo 1px
    p[53, 52] = px(40)
    p[49, 53] = px(40)
    p[50, 53] = px(9)
    p[51, 53] = px(10)
    p[52, 53] = px(40)
    # Ojo derecho original: x=62..70, y=50..53
    for x in range(62, 71):
        p[x, 50] = px(13 if x <= 66 else 12)
        p[x, 51] = px(0 if x in (63, 64, 65, 66, 67, 68) else 11)
    p[63, 52] = px(40)
    p[64, 52] = px(0)
    p[65, 52] = px(0)
    p[66, 52] = px(9)
    p[67, 52] = px(41)  # brillo 1px
    p[68, 52] = px(40)
    p[64, 53] = px(40)
    p[65, 53] = px(9)
    p[66, 53] = px(10)
    p[67, 53] = px(40)

    # Sombra sutil de ojeras "me acabo de despertar"
    for x in range(48, 53):
        p[x, 54] = px(13)
    for x in range(64, 68):
        p[x, 54] = px(13)
    p[49, 55] = px(13)
    p[50, 55] = px(13)
    p[65, 55] = px(13)
    p[66, 55] = px(13)

    # Cejas ligeramente mas relajadas / bajas y asimetricas (media ceja confiada)
    for x in range(47, 56):
        p[x, 46] = px(9)
        p[x, 47] = px(10 if x >= 52 else 9)
    for x in range(62, 71):
        p[x, 46] = px(9)
        p[x, 47] = px(9)

    # Sonrisa ladeada confiada ("cero estres"), conectada sin pixel flotante
    for x in range(55, 64):
        p[x, 66] = px(14)
    p[56, 66] = px(11)
    p[57, 66] = px(11)
    p[58, 66] = px(12)
    p[59, 66] = px(12)
    p[60, 66] = px(12)
    p[61, 65] = px(12)
    p[62, 65] = px(11)
    p[63, 65] = px(12)

    # 5. Gorro Beanie rojo urbano ajustado (y=15..38) para caber entero en retrato 64x64
    #    Reemplaza las puntas superiores del pelo dejando mechones castanos naturales.
    for y in range(12, 35):
        for x in range(25, 86):
            if orig[y][x] in (0, 1, 9, 10, 11):
                p[x, y] = TRANSPARENT

    # Silueta ajustada del beanie rojo (caida sutil atras-izquierda, menos "domo")
    beanie_rows: List[Tuple[int, int, int]] = [
        (15, 44, 62),
        (16, 41, 65),
        (17, 38, 68),
        (18, 36, 70),
        (19, 34, 72),
        (20, 33, 73),
        (21, 32, 74),
        (22, 31, 75),
        (23, 30, 76),
        (24, 30, 76),
        (25, 30, 76),
        (26, 29, 77),
        (27, 29, 77),
        (28, 29, 77),
        (29, 30, 77),
        (30, 30, 77),
        (31, 30, 77),
        (32, 30, 77),
        (33, 31, 77),
        (34, 31, 76),
        (35, 32, 76),
        (36, 33, 75),
        (37, 34, 74),
    ]
    for y, x0, x1 in beanie_rows:
        for x in range(x0, x1 + 1):
            base_limit = 37 - max(0, (x - 42) // 6)
            if y > base_limit:
                continue
            if y == 15 or x == x0 or x == x1 or y == base_limit:
                p[x, y] = px(0)
                continue
            cuff_top = 29 - max(0, (x - 44) // 7)
            if y == cuff_top:
                p[x, y] = px(0)
            elif y > cuff_top:
                # Borde doblado de tejido suave (clusters de 3px, luz sutil)
                rib = (x // 3) % 2
                if y == cuff_top + 1:
                    p[x, y] = px(4 if rib == 0 else 3)
                    if rib == 0 and 38 <= x <= 52:
                        p[x, y] = px(37)
                elif y >= base_limit - 1:
                    p[x, y] = px(2 if rib == 1 else 3)
                else:
                    p[x, y] = px(4 if rib == 0 else 3)
            else:
                # Copa de tela mate con media luna de luz suave arriba-izq (sin aspecto plastico)
                dx = (x - 46) / 10.0
                dy = (y - 20) / 4.2
                dist = dx * dx + dy * dy
                if dist < 0.72 and y <= 22 and x <= 53:
                    p[x, y] = px(37)
                elif x >= 68 or (x >= 62 and y >= 24):
                    p[x, y] = px(2 if x >= 72 else 3)
                elif (y in (22, 23) and 32 <= x <= 40) or (y in (25, 26) and 31 <= x <= 38):
                    p[x, y] = px(3)
                else:
                    p[x, y] = px(4)

    # Sombra del gorro sobre mechones frontales / ceja derecha
    for x in range(44, 72):
        by = 37 - max(0, (x - 42) // 6) + 1
        if 0 <= by < h and p[x, by][3] == 255:
            ci = P2I[p[x, by][:3]]
            if ci == 14:
                p[x, by] = px(13)
            elif ci == 10:
                p[x, by] = px(9)

    # Limpiar posibles pixeles de cabello sueltos a la derecha del gorro (x >= 77, y <= 37)
    for y in range(12, 39):
        for x in range(77, 88):
            if p[x, y][3] == 255 and P2I[p[x, y][:3]] in (0, 1, 9, 10, 11):
                if y >= 35 and x <= 78:
                    continue
                p[x, y] = TRANSPARENT

    # Restaurar contorno exterior limpio donde el beanie se corto arriba en diagonal
    mask = [[p[x, y][3] == 255 for x in range(w)] for y in range(h)]
    for y in range(14, 30):
        for x in range(28, 79):
            if mask[y][x]:
                if (
                    not mask[y - 1][x]
                    or not mask[y + 1][x]
                    or not mask[y][x - 1]
                    or not mask[y][x + 1]
                ):
                    p[x, y] = px(0)

    # Asegurar cero pixeles aislados 1x1 tras el recorte del cabello
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if p[x, y][3] == 255:
                nb = sum(
                    1
                    for dx in (-1, 0, 1)
                    for dy in (-1, 0, 1)
                    if (dx or dy) and p[x + dx, y + dy][3] == 255
                )
                if nb == 0:
                    p[x, y] = TRANSPARENT

    validate_and_save(out, VAR_DIR / "busts" / "leo_busto_96x112.png")


def main() -> None:
    build_hair_beanie()
    build_torso_hoodie()
    build_arms_hoodie()
    build_leo_bust()
    count = sum(
        len(list((VAR_DIR / sub).rglob("*.png")))
        for sub in ("hair_beanie", "torso_hoodie", "arm_hoodie")
    ) + 1
    print(f"[OK] Generados {count} assets modulares/busto de Leo en {VAR_DIR}")


if __name__ == "__main__":
    main()
