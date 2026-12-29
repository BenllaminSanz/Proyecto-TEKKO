#!/usr/bin/env python3
"""Generador modular nativo (40x72 y busto 96x112, paleta oficial 42 colores)
para Valeria Del Valle - Opcion A (It-Girl Coleta Alta rubia + Top Y2K Rosa Pop
+ falda indigo oscuro + acentos dorados) y variantes reutilizables.

Produce bajo modular_v1/modules/mujer_base/variants/:
  - hair_ponytail/{se,ne}/{se,ne}_hair.png    (coleta alta con volumen + coletero dorado inmune)
  - torso_pop_top/{se,ne}/{se,ne}_torso.png    (top pop cerrado + escote + collar/cinturon dorado + falda indigo)
  - arm_short/{se,ne}/{se,ne}_arm_*.png        (12 poses manga corta + brazos en piel rosada + pulsera dorada)
  - busts/valeria_busto_96x112.png             (busto artesanal editado directamente sobre mujer_base_busto_96x112)

Reglas de seguridad de recoloreo (art_modular.py):
  - En hair_ponytail: indices 14,12,11,10,9,5,2,1 se remapean con _hair_map (hair_color_idx=2 -> rubio).
    Coletero dorado usa SOLO indices inmunes: 8 (#F3A833), 7 (#E98537), 6 (#DE5D3A), 0 (#10121C).
  - En torso_pop_top: top=(37,6,3,2), falda=(30,25,1) (SIN 34 para no teñir magenta), piel=(38,39),
    dorado inmune=(8,7) (NO usar 6 en detalles dorados fijos!).
  - En arm_short: manga=(37,6,3,2) (NO usar 40 en tela), brazo descubierto piel rosada=(40,39,38),
    pulsera dorada inmune=(8,7). Evitar indice 5 fuera de la mano para no teñir piel por tp_map.
  - Piel rosada consistente: JAMAS usar #DAB163 (13) ni #CE9248 (12) en piel.
  - Alfa estrictamente binario {0, 255}, 100% paleta 42, cero pixeles aislados 1x1.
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
# 1. HAIR PONYTAIL: coleta alta rubia (recoloreable) + coletero dorado inmune
# ---------------------------------------------------------------------------
def build_hair_ponytail() -> None:
    tok = {
        ".": -1,
        "#": 0,   # #10121C contorno
        # Cabello (recoloreable por _hair_map; con hair_color_idx=2 -> rubio dorado)
        "@": 1,   # sombra profunda
        "%": 9,   # sombra oscura
        "&": 10,  # base media
        "+": 11,  # luz calida
        "o": 12,  # brillo alto
        "e": 14,  # brillo punta
        # Coletero dorado (100% inmune a _hair_map)
        "g": 8,   # #F3A833 dorado claro
        "d": 7,   # #E98537 dorado medio
        "w": 6,   # #DE5D3A dorado sombra
    }

    def paint(im: Image.Image, x0: int, y0: int, rows: List[str]) -> None:
        p = im.load()
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                ci = tok[ch]
                if ci >= 0:
                    p[x0 + dx, y0 + dy] = px(ci)

    # SE: coronilla compacta, fleco lateral continuo sobre frente (ojos y=16..17 libres),
    # patillas estilizadas y coleta alta voluminosa unida al coletero dorado.
    se = new_canvas()
    paint(
        se,
        6,
        3,
        [
            "..........######............",  # y=3
            "........##++++++#...........",  # y=4
            ".......#++oooooo++#.........",  # y=5 coronilla luminosa limpia
            "......#++oeeeeoo++&#........",  # y=6
            "....###++ooeeooo++&&#.......",  # y=7 coleta nace pegada al craneo
            "...#gd#++ooooooo++&%#.......",  # y=8 coletero dorado sujeto firme
            "..#+dg#+&&+++o++&&&%##......",  # y=9
            ".#&+dw#&&&&+++&&&%%%&#......",  # y=10 fleco lateral continuo
            ".#++o+&#&&&&&%..&&&&%#......",  # y=11 sin canal central alto
            "#&++oo&#&&&%%...%%&&&#......",  # y=12 despeja cejas/ojos
            "#&+++&%#&&%........%&#......",  # y=13
            "#%&&&&%##%.........%&#......",  # y=14 patillas limpias
            "#%%&&&%..#..........##......",  # y=15 ojos y=16..17 libres
            "#%&+&&%.............#.......",  # y=16
            ".#%&&%......................",  # y=17
            ".#%%%#......................",  # y=18 coleta redondeada
            "..#%%#......................",  # y=19
            "...##.......................",  # y=20 punta estilizada
        ],
    )
    validate_and_save(se, VAR_DIR / "hair_ponytail" / "se" / "se_hair.png")

    # NE: cobertura craneal redondeada completa (sin orejas pelonas laterales!)
    # con coletero dorado ancho y coleta con volumen suave cayendo sobre la nuca
    ne = new_canvas()
    paint(
        ne,
        10,
        3,
        [
            ".......######.......",  # y=3
            ".....##++++++##.....",  # y=4
            "....#++oooooo++#....",  # y=5
            "...#++oeeeeoo++&#...",  # y=6
            "..#+++ooooooo++&&#..",  # y=7 cobertura total de lados
            "..#&++oo#gg#oo+&%#..",  # y=8 coletero dorado centrado
            ".#&&&+o#gddg#o+&&%#.",  # y=9
            ".#%&&&+#gddg#+&&&%#.",  # y=10
            ".#%&&&+o++++o+&&&%#.",  # y=11 coleta alta superpuesta
            ".#%&&&+oooooo+&&%%#.",  # y=12 brillo limpio centro-izq
            ".#%%&&++oooo++&&%%#.",  # y=13
            ".#%%&&++++++++&&%%#.",  # y=14
            "..#%%&&&&&&&&&&%%#..",  # y=15
            "..#%%%&&&++&&&%%%#..",  # y=16 coleta abombada
            "...#%%%&&++&&%%%#...",  # y=17
            "...##%%%&&&&%%%##...",  # y=18
            ".....#%%%&&%%%#.....",  # y=19 nuca estilizada
            "......#%%&&%%#......",  # y=20
            ".......######.......",  # y=21
        ],
    )
    validate_and_save(ne, VAR_DIR / "hair_ponytail" / "ne" / "ne_hair.png")


# ---------------------------------------------------------------------------
# 2. TORSO POP TOP + FALDA INDIGO: top cerrado con escote y acentos dorados
#    (top: 37,6,3,2 | falda: 30,25,1 SIN 34 | piel: 38,39 | oro inmune: 8,7)
# ---------------------------------------------------------------------------
def build_torso_pop_top() -> None:
    def clean_skirt_magenta(im: Image.Image) -> None:
        p = im.load()
        for y in range(35, H):
            for x in range(W):
                r, g, b, a = p[x, y]
                if a == 255 and P2I[(r, g, b)] == 34:
                    p[x, y] = px(30)

    # SE: partimos de mujer_base/se/se_torso.png
    se_base = Image.open(FEMALE_MOD_DIR / "se" / "se_torso.png").convert("RGBA")
    se = se_base.copy()
    sp = se.load()

    # Rellenar playera blanca (y=26..34) con top pop cerrado y escote limpio en piel rosada
    for y in range(24, 35):
        for x in range(13, 27):
            if sp[x, y][3] == 255:
                ci = P2I[sp[x, y][:3]]
                # Convertir bordes de chaqueta abierta + camisa blanca a top pop limpio
                if y <= 26 and 19 <= x <= 24:
                    # Escote en U abierto mostrando piel rosada
                    if y == 24 or (y == 25 and 19 <= x <= 23) or (y == 26 and 20 <= x <= 22):
                        sp[x, y] = px(38 if x >= 22 else 39)
                    else:
                        sp[x, y] = px(37 if x <= 20 else 6)
                elif ci in (41, 40, 33, 32, 30, 31, 25, 5):
                    if x <= 18:
                        sp[x, y] = px(37 if y <= 30 else 6)
                    elif x >= 23:
                        sp[x, y] = px(2 if y >= 32 else 3)
                    else:
                        sp[x, y] = px(6 if y <= 31 else 3)

    # Collarcito dorado sutil (inmune: 8, 7) sobre escote
    for x, y, ci in [(20, 26, 7), (21, 26, 8), (22, 26, 7)]:
        sp[x, y] = px(ci)

    # Cinturon negro/indigo con hebilla dorada limpia (y=34..35)
    for x in range(14, 25):
        if sp[x, 34][3] == 255:
            sp[x, 34] = px(0 if x in (14, 24) else 1)
    sp[20, 34] = px(8)
    sp[21, 34] = px(7)

    # Suavizar cuerpo superior del top pop en clusters limpios (y=27..33)
    for y in range(27, 34):
        for x in range(14, 25):
            if sp[x, y][3] == 255 and P2I[sp[x, y][:3]] != 0:
                if x <= 18 and y <= 29:
                    sp[x, y] = px(37)
                elif x >= 23:
                    sp[x, y] = px(2 if y >= 31 else 3)
                elif y >= 32:
                    sp[x, y] = px(3)
                else:
                    sp[x, y] = px(6)

    clean_skirt_magenta(se)
    # Limpiar posibles pixeles 5 sueltos de sombra en cuello
    for y in range(22, 26):
        for x in range(16, 26):
            if sp[x, y][3] == 255 and P2I[sp[x, y][:3]] == 5:
                sp[x, y] = px(38)

    # Enfasis sutil de contorno exterior inferior derecho del top
    sp[13, 34] = px(0)
    validate_and_save(se, VAR_DIR / "torso_pop_top" / "se" / "se_torso.png")

    # NE: espalda limpia del top pop con escote trasero y cinturon dorado
    ne_base = Image.open(FEMALE_MOD_DIR / "ne" / "ne_torso.png").convert("RGBA")
    ne = ne_base.copy()
    np = ne.load()

    # Escote trasero sutil y limpieza de espalda (clusters suaves, sin parche vertical!)
    for x in range(17, 22):
        if np[x, 23][3] == 255:
            np[x, 23] = px(39 if x <= 19 else 38)
    for y in range(24, 34):
        for x in range(12, 26):
            if np[x, y][3] == 255 and P2I[np[x, y][:3]] != 0:
                if y <= 26 and x <= 19:
                    np[x, y] = px(37)
                elif y == 27 and x <= 17:
                    np[x, y] = px(37)
                elif x >= 22 or y >= 32:
                    np[x, y] = px(3 if x <= 23 else 2)
                else:
                    np[x, y] = px(6)

    # Cinturon oscuro trasero con pequeño detalle dorado centrado
    for x in range(14, 25):
        if np[x, 34][3] == 255:
            np[x, 34] = px(0 if x in (14, 24) else 1)
    np[19, 34] = px(8)
    np[20, 34] = px(7)

    clean_skirt_magenta(ne)
    # Limpiar posibles 30 -> 25 para mantener contraste de pliegues en falda
    validate_and_save(ne, VAR_DIR / "torso_pop_top" / "ne" / "ne_torso.png")


# ---------------------------------------------------------------------------
# 3. BRAZOS MANGA CORTA: 12 poses con manga corta pop + brazo en piel rosada
#    (SIN usar 40 en tela ni 5 fuera de la mano!)
# ---------------------------------------------------------------------------
def build_arms_short() -> None:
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

            # Calcular y_min/y_max del brazo para cortar la manga en el tercio superior (hombro -> bicep)
            ys = [y for y in range(H) for x in range(W) if grid[y][x] >= 0]
            y_top = min(ys)
            sleeve_end = y_top + 6  # manga corta estilizada

            for y in range(H):
                for x in range(W):
                    ci = grid[y][x]
                    if ci < 0 or ci == 0:
                        continue
                    # Si ya es piel original de mano (38, 39, 40), respetar intacto
                    if ci in (38, 39, 40):
                        continue
                    # Reconvertir indice 5 de mano/borde inferior a 38 para no teñir con tp_map
                    if y > sleeve_end:
                        if ci in (2, 3, 5, 6, 37, 1):
                            # Pulsera dorada sutil en muneca cercana SE
                            is_wrist = (
                                d_low == "se"
                                and pose.startswith("arm_near")
                                and y == 40
                                and x >= 9
                            )
                            if is_wrist:
                                op[x, y] = px(8 if x <= 11 else 7)
                            else:
                                # Piel rosada consistente (sombra lado derecho / inferior)
                                is_light = ci in (37, 6)
                                op[x, y] = px(39 if is_light else 38)
                    else:
                        # Manga corta: limpiar indice 5 a 3/6 y borde de manga a 2/3
                        if y == sleeve_end:
                            op[x, y] = px(2)
                        elif ci == 5:
                            op[x, y] = px(3)

            # En poses 'arm_near' SE, asegurar contorno limpio junto a piel sin motas
            remove_isolated(out)
            validate_and_save(out, VAR_DIR / "arm_short" / d_low / f"{d_low}_{pose}.png")


# ---------------------------------------------------------------------------
# 4. BUSTO ARTESANAL: Valeria Del Valle (96x112 sobre mujer_base_busto_96x112)
# ---------------------------------------------------------------------------
def build_valeria_bust() -> None:
    base = Image.open(BASE_BUST_PATH).convert("RGBA")
    bw, bh = base.size
    assert (bw, bh) == (96, 112)
    orig = img_to_idx(base)

    # 1. Flood-fill de la chaqueta coral original (desde base y >= 80)
    is_jacket = [[False] * bw for _ in range(bh)]
    q: deque[Tuple[int, int]] = deque()
    for y in range(86, bh):
        for x in range(bw):
            if orig[y][x] in (3, 6):
                is_jacket[y][x] = True
                q.append((x, y))
    while q:
        x, y = q.popleft()
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < bw and 70 <= ny < bh and not is_jacket[ny][nx]:
                nc = orig[ny][nx]
                if nc in (2, 3, 6, 37) or (ny >= 84 and nc == 5):
                    is_jacket[ny][nx] = True
                    q.append((nx, ny))

    # 2. Cajas estrictas de ojos, labios, rubor y cejas originales (mujer_base)
    def in_eye(x: int, y: int) -> bool:
        return (23 <= x <= 31 or 40 <= x <= 51) and (39 <= y <= 46)

    def in_mouth(x: int, y: int) -> bool:
        return 32 <= x <= 42 and 58 <= y <= 61

    def in_blush(x: int, y: int) -> bool:
        return (23 <= x <= 27 or 46 <= x <= 51) and (49 <= y <= 51)

    def in_brow(x: int, y: int) -> bool:
        return (24 <= x <= 31 or 40 <= x <= 49) and (35 <= y <= 38)

    # 3. Clasificar cabello original (sin tocar ojos, boca, chaqueta ni blusa)
    is_hair = [[False] * bw for _ in range(bh)]
    for y in range(bh):
        for x in range(bw):
            ci = orig[y][x]
            if ci < 0 or is_jacket[y][x] or in_eye(x, y) or in_mouth(x, y):
                continue
            if y >= 84 and ci in (41, 33, 40):
                continue
            if ci in (2, 5, 9, 10, 11, 12):
                # Proteger sombra nasal / oreja interna / cuello
                if 31 <= x <= 35 and 52 <= y <= 55:
                    continue
                if 54 <= x <= 64 and 42 <= y <= 54 and ci in (11, 12):
                    continue
                if 36 <= x <= 54 and 64 <= y <= 86 and ci in (11, 12):
                    continue
                is_hair[y][x] = True
            elif ci in (13, 14) and y < 78 and (x < 24 or x > 56):
                is_hair[y][x] = True

    # Recoger la melena baja del bob (manteniendo coronilla, fleco lateral y patillas)
    def is_bob_tail(x: int, y: int) -> bool:
        if not is_hair[y][x]:
            return False
        if x < 18 and y >= 38:
            return True
        if x < 21 and y >= 46:
            return True
        if x < 25 and y >= 50:
            return True
        if x < 33 and y >= 62:
            return True
        if x > 68 and y >= 38:
            return True
        if x > 64 and y >= 46:
            return True
        if x > 62 and y >= 52:
            return True
        if x > 55 and y >= 60:
            return True
        if 33 <= x <= 55 and y >= 72:
            return True
        return False

    # Rampas: Rosa Pop/Fucsia (37, 35, 34, 2) y Rubio dorado (15, 14, 13, 12, 11)
    top_map = {37: 37, 6: 35, 3: 34, 2: 2, 5: 34}
    blonde_map = {11: 15, 10: 14, 5: 13, 9: 12, 2: 11, 12: 13, 13: 14, 14: 15}
    # Limpiar posibles sombras ocres (13/14) sobre piel rosada de cara/cuello -> rosa suave!
    pink_shadow_fix = {14: 39, 13: 38, 12: 38, 11: 5}

    out = new_canvas(bw, bh)
    p = out.load()

    for y in range(bh):
        for x in range(bw):
            ci = orig[y][x]
            if ci < 0:
                continue
            if is_bob_tail(x, y):
                continue

            if is_jacket[y][x]:
                # Suavizar las dos tiras verticales claras (#FA6E79) del cardigan original
                # dejando la luz suave solo en la parte superior del hombro izquierdo
                if ci == 37 and not (y <= 92 and x <= 24):
                    p[x, y] = px(35 if x <= 58 else 34)
                else:
                    p[x, y] = px(top_map.get(ci, 35))
            elif y >= 84 and ci in (41, 33, 40):
                # Reemplazar camiseta blanca por top Y2K Rosa Pop con escote en U abierto
                dist_u = ((x - 38) / 13.0) ** 2 + ((y - 84) / 11.5) ** 2
                if dist_u <= 0.92:
                    p[x, y] = px(39 if y <= 90 else 38)
                elif dist_u <= 1.18:
                    p[x, y] = px(34)  # borde del escote
                else:
                    p[x, y] = px(35 if x < 42 else 34)
            elif in_eye(x, y) or in_mouth(x, y) or in_blush(x, y):
                p[x, y] = px(ci)
            elif in_brow(x, y):
                # Cejas rubio oscuro definidas (sin perder contraste contra piel rosada)
                p[x, y] = px(10 if ci in (9, 2, 0) else 11)
            elif is_hair[y][x]:
                p[x, y] = px(blonde_map.get(ci, 13))
            elif ci in (39, 38, 40):
                p[x, y] = px(ci)
            elif ci in (13, 14, 12, 11):
                # Piel rosada limpia en sombra facial/cuello/oreja (nunca ocre!)
                p[x, y] = px(pink_shadow_fix.get(ci, 38))
            elif ci == 0:
                # NO copiar contorno exterior del bob recortado: se regenera limpio al final
                if y >= 32 and (x <= 24 or x >= 58):
                    continue
                p[x, y] = px(0)
            else:
                p[x, y] = px(ci)

    # 3b. Limpiar cualquier pixel oscuro/borde flotante heredado fuera de la silueta
    #     conservando solo la componente conectada principal del cuerpo+cabeza!
    visited = [[False] * bw for _ in range(bh)]
    best_comp: List[Tuple[int, int]] = []
    for sy in range(bh):
        for sx in range(bw):
            if p[sx, sy][3] == 255 and not visited[sy][sx]:
                comp: List[Tuple[int, int]] = []
                dq = deque([(sx, sy)])
                visited[sy][sx] = True
                while dq:
                    cx, cy = dq.popleft()
                    comp.append((cx, cy))
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = cx + dx, cy + dy
                        if 0 <= nx < bw and 0 <= ny < bh and not visited[ny][nx] and p[nx, ny][3] == 255:
                            visited[ny][nx] = True
                            dq.append((nx, ny))
                if len(comp) > len(best_comp):
                    best_comp = comp
    keep = set(best_comp)
    for y in range(bh):
        for x in range(bw):
            if p[x, y][3] == 255 and (x, y) not in keep:
                p[x, y] = TRANSPARENT

    # Quitar el pequeno punto negro sobrante justo debajo del menton (x=36..40, y=73..76)
    for y in range(72, 77):
        for x in range(34, 42):
            if p[x, y][3] == 255 and P2I[p[x, y][:3]] == 0:
                # Reemplazar por sombra de cuello rosada suave
                p[x, y] = px(38)

    # 3c. Quitar residuos finos de contorno negro (grosor 1px con <=1 vecino no-negro)
    #     en zonas laterales recortadas del bob (x<26 o x>58, y=38..80)
    for _ in range(3):
        to_clear: List[Tuple[int, int]] = []
        for y in range(38, 82):
            for x in range(bw):
                if (x < 26 or x > 58) and p[x, y][3] == 255 and P2I[p[x, y][:3]] == 0:
                    color_nb = sum(
                        1
                        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                        if 0 <= x + dx < bw
                        and 0 <= y + dy < bh
                        and p[x + dx, y + dy][3] == 255
                        and P2I[p[x + dx, y + dy][:3]] != 0
                    )
                    if color_nb == 0:
                        to_clear.append((x, y))
        for x, y in to_clear:
            p[x, y] = TRANSPARENT

    # 4. Rellenar hombros del top Rosa Pop donde el bob cubria el cuello/hombro original (y=78..92)
    for y in range(79, 92):
        for x in range(13, 68):
            if p[x, y][3] == 0:
                if y >= 84 and (13 <= x <= 26 or 52 <= x <= 68):
                    p[x, y] = px(35 if x < 40 else 34)
                elif y >= 80 and (20 <= x <= 26 or 54 <= x <= 62):
                    p[x, y] = px(37 if x < 24 else (35 if x < 40 else 34))

    # 5. Collarcito fino dorado con pequeño dije centrado sobre el escote rosado (y=86..92)
    for x, y, ci in [
        (30, 86, 7), (31, 87, 8), (32, 88, 7), (33, 89, 8),
        (34, 90, 7), (35, 90, 8), (36, 91, 8), (37, 91, 8),
        (38, 91, 8), (39, 91, 8), (40, 91, 7), (41, 90, 8),
        (42, 90, 7), (43, 89, 7), (44, 88, 7), (45, 87, 7), (46, 86, 7),
        # Dije corazon/gota dorada
        (37, 92, 8), (38, 92, 8), (39, 92, 7),
        (38, 93, 7),
    ]:
        if 0 <= x < bw and 0 <= y < bh and p[x, y][3] == 255:
            p[x, y] = px(ci)

    # 6. Arete dorado discreto en oreja derecha (x=59..62, y=50..53)
    for x, y, ci in [(59, 51, 8), (60, 51, 8), (59, 52, 7), (60, 52, 7)]:
        if p[x, y][3] == 255:
            p[x, y] = px(ci)

    # 7. Coletero dorado (8, 7, 6, 0) + coleta alta rubia voluminosa cayendo atras-derecha
    # Base del coletero detras/lado derecho de la coronilla (x=66..73, y=19..28)
    tail = new_canvas(bw, bh)
    tp = tail.load()
    # Volumen ondulado de coleta cayendo hasta y=68
    tail_rows = [
        (16, 68, 76),
        (17, 68, 79),
        (18, 69, 81),
        (19, 69, 83),
        (20, 70, 84),
        (21, 70, 85),
        (22, 71, 86),
        (23, 71, 87),
        (24, 71, 87),
        (25, 72, 88),
        (26, 72, 88),
        (27, 72, 89),
        (28, 73, 89),
        (29, 73, 89),
        (30, 73, 90),
        (31, 74, 90),
        (32, 74, 90),
        (33, 74, 90),
        (34, 75, 90),
        (35, 75, 89),
        (36, 75, 89),
        (37, 75, 89),
        (38, 75, 88),
        (39, 75, 88),
        (40, 75, 88),
        (41, 74, 87),
        (42, 74, 87),
        (43, 74, 86),
        (44, 74, 86),
        (45, 73, 85),
        (46, 73, 84),
        (47, 73, 84),
        (48, 73, 83),
        (49, 73, 82),
        (50, 74, 82),
        (51, 74, 81),
        (52, 75, 81),
        (53, 75, 80),
        (54, 76, 80),
        (55, 76, 79),
        (56, 77, 79),
        (57, 77, 78),
        (58, 78, 79),
    ]
    for y, x0, x1 in tail_rows:
        for x in range(x0, x1 + 1):
            rel_x = (x - x0) / max(1, (x1 - x0))
            if y < 22 and rel_x < 0.65:
                tp[x, y] = px(15)
            elif y < 34 and rel_x < 0.50:
                tp[x, y] = px(14)
            elif rel_x > 0.78 or y > 50:
                tp[x, y] = px(11 if rel_x > 0.88 else 12)
            elif (y in (28, 29, 30, 39, 40, 41)) and 0.35 <= rel_x <= 0.72:
                tp[x, y] = px(13)  # onda sutil
            else:
                tp[x, y] = px(14 if rel_x < 0.6 else 13)

    # Contorno exterior 4-conectado de la coleta
    t_mask = [[tp[x, y][3] == 255 for x in range(bw)] for y in range(bh)]
    for y in range(1, bh - 1):
        for x in range(1, bw - 1):
            if t_mask[y][x]:
                if not (t_mask[y - 1][x] and t_mask[y + 1][x] and t_mask[y][x - 1] and t_mask[y][x + 1]):
                    tp[x, y] = px(0)

    # Componer coleta DETRAS del busto principal (asi el rostro y coronilla mandan)
    merged = new_canvas(bw, bh)
    merged.alpha_composite(tail)
    merged.alpha_composite(out)
    mp = merged.load()

    # Dibujar coletero dorado ENCIMADO en el nace de la coleta (x=66..73, y=17..26)
    for y in range(17, 27):
        x0 = 67 - (y - 17) // 5
        x1 = 72 - (y - 17) // 4
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y in (17, 26):
                mp[x, y] = px(0)
            elif y <= 20:
                mp[x, y] = px(8)
            elif y <= 23:
                mp[x, y] = px(7)
            else:
                mp[x, y] = px(6)

    # 8. Garantizar contorno exterior limpio en zonas recortadas del cabello y cuello
    m_mask = [[mp[x, y][3] == 255 for x in range(bw)] for y in range(bh)]
    for y in range(1, bh - 1):
        for x in range(1, bw - 1):
            if m_mask[y][x] and not (
                m_mask[y - 1][x] and m_mask[y + 1][x] and m_mask[y][x - 1] and m_mask[y][x + 1]
            ):
                # No oscurecer borde inferior del torso (y == bh - 1) ni interior ya en piel
                if y < bh - 1:
                    mp[x, y] = px(0)

    remove_isolated(merged)
    validate_and_save(merged, VAR_DIR / "busts" / "valeria_busto_96x112.png")


def main() -> None:
    build_hair_ponytail()
    build_torso_pop_top()
    build_arms_short()
    build_valeria_bust()
    count = sum(
        len(list((VAR_DIR / sub).rglob("*.png")))
        for sub in ("hair_ponytail", "torso_pop_top", "arm_short")
    ) + 1
    print(f"[OK] Generados {count} assets modulares/busto de Valeria en {VAR_DIR}")


if __name__ == "__main__":
    main()
