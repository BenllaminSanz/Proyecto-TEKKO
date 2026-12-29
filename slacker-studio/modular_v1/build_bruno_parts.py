#!/usr/bin/env python3
"""Generador modular nativo (40x72 y busto 96x112, paleta oficial 42 colores)
para variantes reutilizables de cuerpo/ropa y el NPC Bruno (Barista Hippie).

Produce bajo modular_v1/modules/hombre_base/variants/:
  - torso_apron/{se,ne}/{se,ne}_torso.png          (camisa crema + delantal recoloreable)
  - arm_rolled/{se,ne}/{se,ne}_arm_*.png          (12 poses manga arremangada + antebrazo piel)
  - leg_baggy/{se,ne}/{se,ne}_leg_*.png           (12 poses pantalon holgado recoloreable)
  - shoe_boots/{se,ne}/{se,ne}_shoe_*.png         (6 poses botas/zapatos cuero cafe)
  - hair_hippie/{se,ne}/{se,ne}_hair.png          (melena hippie ondulada + bandana terracota)
  - facial_goatee/se/se_facial_hair.png           (chivita/barba corta + bigote sutil)
  - busts/bruno_busto_96x112.png                  (busto artesanal sobre hombre_base_busto)

Reglas:
  - Alfa estrictamente binario {0, 255}.
  - 100% colores dentro de fase0_base/slacker_u_paleta_42.hex.
  - Cero downscale: construccion nativa pixel a pixel.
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

# Tokens -> indice de paleta oficial 42
TOK: Dict[str, int] = {
    "#": 0,   # #10121C outline principal
    "@": 1,   # #2C1E31 sombra profunda / suela / cuero muy oscuro
    "K": 2,   # #6B2643 sombra bandana / vino oscuro
    "R": 3,   # #AC2847 sombra media bandana
    "=": 5,   # #94493A acento calido cabello / boca
    "C": 6,   # #DE5D3A bandana base terracota
    "E": 7,   # #E98537 bandana luz naranja quemado
    "Y": 8,   # #F3A833 brillo dorado puntual
    "%": 9,   # #4D3533 sombra cabello / cuero oscuro
    "&": 10,  # #6E4C30 base cabello / cuero cuerpo
    "+": 11,  # #A26D3F luz cabello / cuero luz / oclusion piel calida
    "o": 12,  # #CE9248 piel calida sombra profunda / brillo cuero
    ":": 13,  # #DAB163 piel calida sombra media
    "*": 14,  # #E8D282 piel calida base
    ";": 16,  # #1E4044 delantal/top sombra profunda
    "-": 17,  # #006554 delantal/top sombra media
    "~": 18,  # #26854C delantal/top base
    "g": 19,  # #5AB552 delantal/top luz
    ">": 25,  # #3E3B65 pantalon sombra
    "X": 26,  # #3859B3 pantalon base
    "^": 30,  # #5E5B8C pantalon medio
    "v": 31,  # #8C78A5 pantalon luz
    "!": 32,  # #B0A7B8 camisa sombra media
    "x": 33,  # #DECEED camisa sombra suave
    "<": 40,  # #F6E8E0 camisa crema base / luz piel (NO usar en piel de brazos!)
    "O": 41,  # #FFFFFF blanco puro brillo camisa / ojo
}


def px(idx: int) -> RGBA:
    r, g, b = PAL[idx]
    return (r, g, b, 255)


def new_canvas(w: int = W, h: int = H) -> Image.Image:
    return Image.new("RGBA", (w, h), TRANSPARENT)


def paint_grid(im: Image.Image, x0: int, y0: int, rows: List[str]) -> None:
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                nx, ny = x0 + dx, y0 + dy
                if 0 <= nx < im.width and 0 <= ny < im.height:
                    im.putpixel((nx, ny), px(TOK[ch]))


def validate_and_save(im: Image.Image, path: Path) -> None:
    assert im.mode == "RGBA", f"{path}: modo invalido {im.mode}"
    opaque = 0
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = im.getpixel((x, y))
            assert a in (0, 255), f"{path}: alfa no binario {a} en ({x},{y})"
            if a == 255:
                assert (r, g, b) in PAL_SET, f"{path}: fuera de paleta {(r,g,b)} en ({x},{y})"
                opaque += 1
    assert opaque > 0, f"{path}: imagen vacia"
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


def add_outline(im: Image.Image, col_idx: int = 0) -> Image.Image:
    """Agrega contorno exterior 4-conectado de 1px sin tocar pixeles opacos existentes."""
    out = im.copy()
    w, h = im.size
    src = im.load()
    dst = out.load()
    ocol = px(col_idx)
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] == 255:
                        dst[x, y] = ocol
                        break
    return out


# ---------------------------------------------------------------------------
# 1. TORSO: Camisa crema + delantal de barista (recoloreable con top_color_idx)
# ---------------------------------------------------------------------------
def build_torso_apron() -> None:
    # SE torso: alineado a hombre_base se_torso (x=11..28, y=20..41),
    # con faldon del delantal cayendo hasta y=47 para cubrir la union con el pantalon
    # incluso durante bob -1 en f2.
    # Camisa interior: 41(O), 40(<), 33(x), 32(!) -> fija, NO se altera con top_color_idx.
    # Delantal: 19(g), 18(~), 17(-), 16(;) -> 100% recoloreable con top_color_idx.
    se = new_canvas()
    paint_grid(
        se,
        11,
        20,
        [
            "....#!!...........",  # y=20
            "..##!x!!!!!!!!##..",  # y=21 cuello camisa crema
            ".#!!!x!!<<<<!!x!#.",  # y=22
            "#!!x!x!-<OO<-!xx!#",  # y=23 cuello + tirantes del delantal
            ".!<<<<!-;OO;-<<<!.",  # y=24
            ".!<<<<;-;<<;-<<<!.",  # y=25
            ".#<<<x;~~~~~~;xx!.",  # y=26 borde superior peto
            ".#<<x!;~gggg~;x<!.",  # y=27 peto delantal con luz arriba-izq
            ".#<<x!;~~gg~~;-<!.",  # y=28
            ".#<x!!;~~~~~~;-<!.",  # y=29
            ".#x!!!;~~~~~~;-x!.",  # y=30
            ".#x!!!;~~~~~~;-x!.",  # y=31
            ".#x!!-;~~~~~~;--!.",  # y=32
            ".#;---;;;;;;;;;;-#",  # y=33 cintura delantal (sombra superior)
            ".#;;;;----------;#",  # y=34 banda de cintura
            ".#;~~~~~~~~~~~~~;#",  # y=35 inicio faldon delantal
            ".#;~~g~~~~~~~~~~;#",  # y=36
            ".#;~~gg~------~~;#",  # y=37 borde superior bolsillo frontal
            ".#;~~~~~;~~~~-~~;#",  # y=38 bolsillo frontal
            ".#;~~~~~;~~~--~~;#",  # y=39
            ".#;~~~~~;----~~~;#",  # y=40 sombra inferior bolsillo
            ".#;~~~~~~~~~~~~-;#",  # y=41
            "..#;~~~~~~~~~~~-;#",  # y=42
            "..#;~~~~~~-----;;#",  # y=43
            "..#;~~~--------;;#",  # y=44
            "..#;----;;;;;;;###",  # y=45
            "...#############..",  # y=46 dobladillo inferior delantal
        ],
    )
    # Limpiar bordes ocultos tras brazo izquierdo (se_arm_near cubre x<=13 en idle)
    # para que en f1/f3 no queden huecos en el hombro ni costado.
    for y in range(24, 33):
        if se.getpixel((12, y))[3] == 0:
            se.putpixel((12, y), px(TOK["#"]))
        if se.getpixel((13, y))[3] == 0:
            se.putpixel((13, y), px(TOK["x"]))
    # Relleno tras cuello (invisible en f0, protege bob f2)
    for y in range(21, 24):
        for x in range(18, 24):
            if se.getpixel((x, y))[3] == 0:
                se.putpixel((x, y), px(TOK["<"] if y == 23 else TOK["!"]))
    # Cerrar borde derecho del faldon en x=26..27 limpio y sin pixeles sueltos
    for y in range(35, 45):
        se.putpixel((27, y), px(TOK["#"]))
    # En y=41..46 el costado derecho es mas estrecho que la cintura para mostrar pierna trasera
    se.putpixel((26, 45), px(TOK["#"]))
    se.putpixel((27, 45), TRANSPARENT)
    se.putpixel((27, 44), px(TOK["#"]))
    # Dobladillo del bolsillo + paño de barista limpio a la derecha del bolsillo
    se.putpixel((20, 36), px(TOK["~"]))
    se.putpixel((21, 36), px(TOK["~"]))
    se.putpixel((20, 37), px(TOK["-"]))
    se.putpixel((22, 36), px(TOK["<"]))
    se.putpixel((23, 36), px(TOK["<"]))
    se.putpixel((22, 37), px(TOK["x"]))
    se.putpixel((23, 37), px(TOK["x"]))
    se.putpixel((23, 38), px(TOK["!"]))
    validate_and_save(se, VAR_DIR / "torso_apron" / "se" / "se_torso.png")

    # NE torso: espalda de camisa crema + tira al cuello + cinta horizontal y lazo del delantal
    ne = new_canvas()
    paint_grid(
        ne,
        12,
        22,
        [
            "...##!!...!!#...",  # y=22
            "..#x<!;-;-;!<#..",  # y=23 tira cuello delantal
            ".#<<<x;~~~;x<<#.",  # y=24
            "#!<<<<!;--;<<<<#",  # y=25
            ".!<<<<<;;;;<<<<<",  # y=26
            "..<<<<<<!!<<<<<!",  # y=27 espalda camisa crema
            "..<<<<<x!!<<<<<!",  # y=28
            "..!<<<<x!!<<<<<!",  # y=29
            ".!-<<<<x!!<<<<!#",  # y=30
            ".!-<<<<x!!<<<x!#",  # y=31
            "..#;<<xx!!<<xx#.",  # y=32
            "..#;<<<x!!<<xx#.",  # y=33
            "..#;~~~~~~~~~~#.",  # y=34 banda cintura delantal
            "..#;~~gggg~~~~#.",  # y=35
            "..#;----~~----#.",  # y=36
            "..#;~~~;gg;~~~#.",  # y=37 nudo central del lazo
            "..#;~~;;--;~~~#.",  # y=38
            "..#;~~;~--;~~~#.",  # y=39
            ".#;;;;;~;;~;;;;#",  # y=40 cintas del lazo cayendo sobre faldon
            ".#;~~~;;..;;~~;#",  # y=41
            "..#;~~;####;~~;#",  # y=42
            "..#;--;####;--;#",  # y=43
            "...###......###.",  # y=44
        ],
    )
    # Cerrar abertura interior entre cintas como faldon oscuro del delantal
    for y in (41, 42, 43):
        for x in (18, 19, 20, 21):
            ne.putpixel((x, y), px(TOK["-"] if y == 41 else TOK[";"]))
    # Asegurar lazo limpio en centro y espalda de faldon continua hasta y=44
    paint_grid(
        ne,
        14,
        34,
        [
            "#;~~~~~~~~~~#",  # y=34 banda cintura
            "#;-~gg~~~~--#",  # y=35
            "#;;;----;;;;#",  # y=36
            "#;~~;~~;~~--#",  # y=37 nudo
            "#;~;~;;~;--~#",  # y=38
            "#;~;~--~;--~#",  # y=39
            "#;~;-;;-;---#",  # y=40
            "#;~;;;;;;---#",  # y=41
            "#;~~~-----;;#",  # y=42
            "#;--;;;;;;--#",  # y=43
            ".###########.",  # y=44
        ],
    )
    validate_and_save(ne, VAR_DIR / "torso_apron" / "ne" / "ne_torso.png")


# ---------------------------------------------------------------------------
# 2. BRAZOS: Manga arremangada de camisa crema + antebrazo piel calida
#    IMPORTANTE: En brazos masculinos art_modular.py remapea (11,12,13,14) como piel.
#    La manga usa (32, 33, 40) que NO esta en tp_map -> camisa crema constante.
# ---------------------------------------------------------------------------
def _make_rolled_arm(src_path: Path, cuff_y: int) -> Image.Image:
    src = Image.open(src_path).convert("RGBA")
    out = new_canvas()
    w, h = src.size
    jacket_idx = {16, 17, 18, 19}
    skin_idx = {11, 12, 13, 14}

    for y in range(h):
        for x in range(w):
            r, g, b, a = src.getpixel((x, y))
            if a == 0:
                continue
            ci = P2I[(r, g, b)]
            if ci == 0:
                out.putpixel((x, y), px(0))
            elif ci in skin_idx:
                out.putpixel((x, y), px(ci))
            elif ci in jacket_idx:
                if y < cuff_y:
                    # Manga camisa crema con sombreado direccional (luz izq/arriba)
                    if ci == 18:
                        out.putpixel((x, y), px(40))  # crema base
                    elif ci == 17:
                        out.putpixel((x, y), px(33))  # sombra suave
                    elif ci == 19:
                        out.putpixel((x, y), px(41))
                    else:
                        out.putpixel((x, y), px(32))  # sombra media / doblez
                elif y == cuff_y:
                    # Doblez/puno arremangado nitido (contraste 1px)
                    out.putpixel((x, y), px(41 if ci == 18 else 32))
                elif y == cuff_y + 1:
                    # Sombra de oclusion bajo el doblez sobre el antebrazo
                    out.putpixel((x, y), px(11 if ci in (16, 17) else 12))
                else:
                    # Antebrazo descubierto (100% rampa piel calida 11..14)
                    if ci == 18:
                        out.putpixel((x, y), px(14))
                    elif ci == 17:
                        out.putpixel((x, y), px(13))
                    elif ci == 19:
                        out.putpixel((x, y), px(14))
                    else:
                        out.putpixel((x, y), px(12))
            else:
                out.putpixel((x, y), px(ci))
    return out


def build_arms_rolled() -> None:
    poses = (
        ("se", "se_arm_far_idle.png", 32),
        ("se", "se_arm_far_fwd.png", 31),
        ("se", "se_arm_far_back.png", 31),
        ("se", "se_arm_near_idle.png", 32),
        ("se", "se_arm_near_fwd.png", 32),
        ("se", "se_arm_near_back.png", 31),
        ("ne", "ne_arm_far_idle.png", 32),
        ("ne", "ne_arm_far_fwd.png", 31),
        ("ne", "ne_arm_far_back.png", 32),
        ("ne", "ne_arm_near_idle.png", 33),
        ("ne", "ne_arm_near_fwd.png", 32),
        ("ne", "ne_arm_near_back.png", 32),
    )
    for d_low, fname, cuff_y in poses:
        im = _make_rolled_arm(BASE_MOD_DIR / d_low / fname, cuff_y)
        validate_and_save(im, VAR_DIR / "arm_rolled" / d_low / fname)


# ---------------------------------------------------------------------------
# 3. PIERNAS: Pantalon holgado / relajado (recoloreable con bottom_color_idx)
#    Usa la misma rampa que hombre_base: 31(v), 26(X), 30(^), 25(>), 1(@), 0(#)
# ---------------------------------------------------------------------------
def _widen_baggy_leg(src_path: Path, widen_side: str, is_near: bool) -> Image.Image:
    """Ensancha limpiamente la pierna de hombre_base (+1px exterior, ligero doblez abajo)
    manteniendo cintura oculta y union exacta del tobillo con el zapato."""
    src = Image.open(src_path).convert("RGBA")
    w, h = src.size
    bb = src.getbbox()
    assert bb is not None
    _, y0, _, y1 = bb

    # 1. Extraer nucleo interior (sin contorno exterior #)
    core = new_canvas()
    for y in range(h):
        for x in range(w):
            r, g, b, a = src.getpixel((x, y))
            if a == 0:
                continue
            ci = P2I[(r, g, b)]
            if ci != 0:
                core.putpixel((x, y), px(ci))

    # 2. Ensanchar +1px hacia el exterior (evitando fusionar ambas piernas en la entrepierna)
    widened = core.copy()
    dx_ext = 1 if widen_side == "right" else -1
    for y in range(y0 + 1, y1 - 1):
        xs = [x for x in range(w) if core.getpixel((x, y))[3] == 255]
        if not xs:
            continue
        if dx_ext > 0:
            edge_x = xs[-1]
            fill_idx = 25 if y >= y1 - 5 else 30  # mas sombra en pliegue del tobillo
            if edge_x + 1 < w:
                widened.putpixel((edge_x + 1, y), px(fill_idx))
        else:
            edge_x = xs[0]
            fill_idx = 26 if (is_near and y < y1 - 6) else 30
            if edge_x - 1 >= 0:
                widened.putpixel((edge_x - 1, y), px(fill_idx))

        # Sutil caida extra de tela sobre rodilla/pantorrilla en poses relajadas
        if y1 - 12 <= y <= y1 - 4:
            if dx_ext > 0 and edge_x - 1 >= 0:
                # conservar tono medio en borde interno
                pass
            elif dx_ext < 0 and edge_x + 1 < w and core.getpixel((edge_x, y))[3] == 255:
                pass

    # 3. En la zona del tobillo (ultimas 3 filas), anadir pequeño pliegue/doblez holgado
    cuff_row = y1 - 3
    if y0 + 8 < cuff_row < h:
        xs = [x for x in range(w) if widened.getpixel((x, cuff_row))[3] == 255]
        for x in xs:
            widened.putpixel((x, cuff_row), px(31 if (is_near and x == xs[0]) else (30 if x < xs[-1] else 25)))
        if cuff_row + 1 < h:
            for x in xs:
                widened.putpixel((x, cuff_row + 1), px(1 if x == xs[-1] else 25))

    # Suavizar 1px pico en cadera alta de poses NE
    if y0 + 5 < h and not is_near and "ne_" in src_path.name and "fwd" in src_path.name:
        for yy in range(y0 + 2, y0 + 6):
            xs = [x for x in range(w) if widened.getpixel((x, yy))[3] == 255]
            if xs and xs[0] <= 12:
                widened.putpixel((xs[0], yy), TRANSPARENT)

    # 4. Restaurar cintura superior original si el contorno # superior fue quitado
    for y in range(y0, min(y0 + 2, h)):
        for x in range(w):
            p = src.getpixel((x, y))
            if p[3] == 255 and P2I[p[:3]] != 0 and widened.getpixel((x, y))[3] == 0:
                widened.putpixel((x, y), p)

    # 5. Reaplicar contorno exterior limpio #10121C
    outlined = add_outline(widened, col_idx=0)
    return outlined


def build_legs_baggy() -> None:
    specs = (
        # SE: near es izq, far es der -> ensanchar hacia afuera
        ("se", "se_leg_far_idle.png", "right", False),
        ("se", "se_leg_far_fwd.png", "right", False),
        ("se", "se_leg_far_back.png", "right", False),
        ("se", "se_leg_near_idle.png", "left", True),
        ("se", "se_leg_near_fwd.png", "left", True),
        ("se", "se_leg_near_back.png", "left", True),
        # NE: far es izq, near es der -> ensanchar hacia afuera
        ("ne", "ne_leg_far_idle.png", "left", False),
        ("ne", "ne_leg_far_fwd.png", "left", False),
        ("ne", "ne_leg_far_back.png", "left", False),
        ("ne", "ne_leg_near_idle.png", "right", True),
        ("ne", "ne_leg_near_fwd.png", "right", True),
        ("ne", "ne_leg_near_back.png", "right", True),
    )
    for d_low, fname, side, is_near in specs:
        im = _widen_baggy_leg(BASE_MOD_DIR / d_low / fname, side, is_near)
        validate_and_save(im, VAR_DIR / "leg_baggy" / d_low / fname)


# ---------------------------------------------------------------------------
# 4. CALZADO: Botas / zapatos casuales de cuero cafe (fijos, paleta 42)
#    Tonos: 12(o) brillo, 11(+) luz cuero, 10(&) cuerpo, 9(%) sombra, 1(@) suela, 0(#) borde
# ---------------------------------------------------------------------------
def build_shoes_boots() -> None:
    se_far = new_canvas()
    paint_grid(
        se_far,
        21,
        62,
        [
            "....%%%##..",  # y=62
            ".%&++&&&&#.",  # y=63
            ".&++o&&+%@#",  # y=64
            "#%&&&&&&&%#",  # y=65
            ".####@@@@@#",  # y=66 suela oscura gruesa
            ".....#####.",  # y=67
        ],
    )
    validate_and_save(se_far, VAR_DIR / "shoe_boots" / "se" / "se_shoe_far.png")

    se_near = new_canvas()
    paint_grid(
        se_near,
        10,
        65,
        [
            "#%+&&&%#",  # y=65
            "#&+o+&&%",  # y=66
            "#&+oo+&#",  # y=67
            "#%&+&&%#",  # y=68
            ".#@@@@#.",  # y=69 suela
            "..####..",  # y=70
        ],
    )
    # Cerrar contorno derecho en y=66
    se_near.putpixel((17, 66), px(TOK["#"]))
    validate_and_save(se_near, VAR_DIR / "shoe_boots" / "se" / "se_shoe_near.png")

    ne_far = new_canvas()
    paint_grid(
        ne_far,
        10,
        61,
        [
            ".......###.",  # y=61
            "......##&##",  # y=62
            "...####+&&&",  # y=63 cuero solido (sin brillo excesivo en talon)
            ".###%&&&&##",  # y=64
            "##%&+&&%##.",  # y=65
            "#%&+&&%##..",  # y=66
            "##@@@@##...",  # y=67
            ".#####.....",  # y=68
        ],
    )
    ne_far.putpixel((20, 63), px(TOK["#"]))
    validate_and_save(ne_far, VAR_DIR / "shoe_boots" / "ne" / "ne_shoe_far.png")

    ne_near = new_canvas()
    paint_grid(
        ne_near,
        22,
        63,
        [
            "......####",  # y=63
            ".....##&&&",  # y=64
            "..###&&+&#",  # y=65
            "###%&++&%#",  # y=66
            "#%&+&&%&#.",  # y=67
            "#%&+&&###.",  # y=68
            "###@@##...",  # y=69
            "..####....",  # y=70
        ],
    )
    ne_near.putpixel((31, 64), px(TOK["#"]))
    validate_and_save(ne_near, VAR_DIR / "shoe_boots" / "ne" / "ne_shoe_near.png")

    ne_fwd = new_canvas()
    paint_grid(
        ne_fwd,
        25,
        59,
        [
            "......###.",  # y=59
            ".....##&&#",  # y=60
            "...###&&+#",  # y=61
            ".##%&++&%#",  # y=62
            "#%&+&&%&#.",  # y=63
            "#%+&&&##..",  # y=64
            ".#@@@@#...",  # y=65
            ".#####....",  # y=66
        ],
    )
    validate_and_save(ne_fwd, VAR_DIR / "shoe_boots" / "ne" / "ne_shoe_step_fwd.png")

    ne_back = new_canvas()
    paint_grid(
        ne_back,
        11,
        62,
        [
            "..####.....",  # y=62
            ".#%+&o#....",  # y=63
            ".#&%%&%#...",  # y=64
            "#%@@@@%##..",  # y=65 suela trasera visible
            "#%@@@@@%+O#",  # y=66 -> sin blanco puro: usar +
            "##@@@@@@@@#",  # y=67
            "..#########",  # y=68
        ],
    )
    ne_back.putpixel((20, 66), px(TOK["%"]))
    validate_and_save(ne_back, VAR_DIR / "shoe_boots" / "ne" / "ne_shoe_step_back.png")


# ---------------------------------------------------------------------------
# 5. PEINADO: Melena hippie media-larga ondulada + bandana terracota
#    Cabello en rampa estandar (14,12,11,10,9,5,2,1) -> hereda hair_color_idx.
#    Bandana en terracota (7=E, 6=C, 3=R) -> conserva color fijo al recolorar pelo.
# ---------------------------------------------------------------------------
def build_hair_hippie() -> None:
    # SE: ojo izq x=20..21 y=16..17, ojo der x=24..25 y=16..17, boca x=22..23 y=19.
    # Bandana en y=11..13, fleco abierto en los lados, melena ondulada en x=11..15 hasta y=24.
    se = new_canvas()
    paint_grid(
        se,
        11,
        4,
        [
            ".....#######........",  # y=4  coronilla redondeada
            "...##&&&&&&&##......",  # y=5  clusters limpios
            "..#&&+++++&&&&#.....",  # y=6
            ".#&&&+++++&&&&%#....",  # y=7  luz superior izq
            ".#&&&&&&&&&&&&%%#...",  # y=8
            "#%&&&&&&&&&&&%%%#...",  # y=9
            "#%&&&&&&&&&&&%%%##..",  # y=10
            "#EEEEEEEECCCCCCCC#..",  # y=11 bandana superior (cluster limpio)
            "#EECCCCCCCCCCCRRR#..",  # y=12 bandana centro
            "#CRRRRRRRRRRRRRRR#..",  # y=13 bandana sombra sobre cejas
            "#%%&&&&&..&&..&%&#..",  # y=14 frente/cejas despejadas
            "#%%&&&&&..%...&&%#..",  # y=15
            "#%%&&..........&%#..",  # y=16
            "#%&&&...........&#..",  # y=17
            "#%%&&..........#&%..",  # y=18 mechones laterales largos sobre hombro
            "#%&&&#..........#...",  # y=19
            "#%&&%#..............",  # y=20
            "#%%%%#..............",  # y=21
            ".#%%%#..............",  # y=22
            ".#%%%#..............",  # y=23
            "..###...............",  # y=24
        ],
    )
    # Asegurar que el area facial interior (cejas/ojos/nariz) quede 100% despejada
    # (y=14..18, x=18..26) y cerrar contorno derecho de la bandana
    for y in range(14, 19):
        for x in range(18, 27):
            se.putpixel((x, y), TRANSPARENT)
    # Mecha lateral derecha sutil (x=27..28, y=13..17) sin tocar ojo derecho (x=24..25)
    for (x, y, ch) in (
        (27, 13, "R"), (28, 13, "#"),
        (27, 14, "%"), (28, 14, "#"),
        (27, 15, "%"), (28, 15, "#"),
        (27, 16, "%"), (28, 16, "#"),
        (27, 17, "#"),
    ):
        se.putpixel((x, y), px(TOK[ch]))
    # Patillas cortas en sien izquierda (x=16..18, y=14..15)
    for (x, y, ch) in (
        (16, 14, "&"), (17, 14, "%"), (18, 14, "%"),
        (16, 15, "&"), (17, 15, "%"),
        (26, 14, "%"),
    ):
        se.putpixel((x, y), px(TOK[ch]))
    se.putpixel((11, 14), px(TOK["#"]))
    se.putpixel((28, 11), px(TOK["#"]))
    se.putpixel((28, 12), px(TOK["#"]))
    se.putpixel((28, 13), px(TOK["#"]))
    validate_and_save(se, VAR_DIR / "hair_hippie" / "se" / "se_hair.png")

    # NE: vista trasera completa con melena ondulada hasta hombros (y=24)
    # y bandana terracota limpia con nudo + 2 colas definidas.
    ne = new_canvas()
    paint_grid(
        ne,
        11,
        4,
        [
            ".....#######........",  # y=4
            "...##&&&&&&&##......",  # y=5
            "..#&&+++++&&&&#.....",  # y=6
            ".#&&&+++++&&&&%#....",  # y=7
            ".#&&&&&&&&&&&&%%#...",  # y=8
            "#%&&&&&&&&&&&%%%#...",  # y=9
            "#%&&&&&&&&&&&%%%##..",  # y=10
            "#EEEEEEEECCCCCCCC#..",  # y=11 bandana trasera limpia
            "#EECCCCCEECCRRRRR#..",  # y=12 nudo central marcado
            "#CRRRRRREERCRRRRR#..",  # y=13 inicio colas
            "#%%&&&&CRRCR&&%%%#..",  # y=14 colas separadas limpias
            "#%&&&&&CK%KR&&%%%#..",  # y=15
            "#%&&&&&%%%%%&&%%%#..",  # y=16
            "#%&&&&&&&&&&&&%%%#..",  # y=17
            "#%&&&&&&&&&&&&%%%#..",  # y=18
            "#%%&&&&&&&&&&&%%%#..",  # y=19
            "#%%&&&&&&&&&&%%%%#..",  # y=20
            ".#%%&&&&&&&&%%%%#...",  # y=21 melena larga sobre espalda/cuello
            ".#%%%%&&&&&%%%%#....",  # y=22
            "..#%%%%%%%%%%%#.....",  # y=23
            "...###%%%%###.......",  # y=24
        ],
    )
    ne.putpixel((28, 11), px(TOK["#"]))
    ne.putpixel((28, 12), px(TOK["#"]))
    ne.putpixel((28, 13), px(TOK["#"]))
    validate_and_save(ne, VAR_DIR / "hair_hippie" / "ne" / "ne_hair.png")


# ---------------------------------------------------------------------------
# 6. VELLO FACIAL: Chivita / barba corta hippie + bigote sutil (SE)
#    Usa indices de cabello (10=&, 9=%, 1=@) para heredar hair_color_idx.
# ---------------------------------------------------------------------------
def build_facial_goatee() -> None:
    se = new_canvas()
    # Chivita hippie limpia en barbilla (sin oscurecer mejillas ni boca en x=22..23, y=19)
    paint_grid(
        se,
        20,
        19,
        [
            ".....",  # y=19 boca despejada y legible
            ".%%%.",  # y=20 chivita compacta bajo labio
            "..%..",  # y=21 punta sutil barbilla
        ],
    )
    validate_and_save(se, VAR_DIR / "facial_goatee" / "se" / "se_facial_hair.png")


# ---------------------------------------------------------------------------
# 7. BUSTO ARTESANAL 96x112 DE BRUNO (paleta oficial 42, alfa binario)
#    Base: fase0_base/hombre_base_busto_96x112.png
#    Transformaciones pixel a pixel:
#      - Piel morena calida (skin_idx=3: 14->13, 13->12, 12->11, 11->10, 40->13)
#      - Melena hippie ondulada tras orejas/cuello en tonos castaño (9,10,11,1)
#      - Bandana terracota cruzando la frente (7,6,3,2)
#      - Chivita / barba candado + bigote sutil en tonos cabello (9,10,1)
#      - Camisa crema (40,33,32) + tirantes y peto de delantal verde barista (19,18,17,16)
# ---------------------------------------------------------------------------
def build_bruno_bust() -> None:
    base = Image.open(BASE_BUST_PATH).convert("RGBA")
    w, h = base.size  # 96x112
    im = base.copy()

    # 1. Primero identificar zonas originales antes de recolorear
    orig_grid = [[-1] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            r, g, b, a = base.getpixel((x, y))
            if a == 255:
                orig_grid[y][x] = P2I[(r, g, b)]

    # 2. Recolorear piel -> morena calida (skin_idx=3), manteniendo ojos/esclerotica
    skin_remap = {14: 13, 13: 12, 12: 11, 11: 10, 40: 13}
    for y in range(h):
        for x in range(w):
            ci = orig_grid[y][x]
            if ci < 0:
                continue
            # Esclerotica/brillo de ojos fijos
            if (48 <= x <= 55 or 63 <= x <= 71) and 49 <= y <= 54 and ci in (9, 10, 40, 41):
                continue
            # Zona de piel (no cabello y no chamarra)
            if y < 84 and ci in (11, 12, 13, 14):
                # Evitar tocar cabello en coronilla (y < 46 si toca indice 9/10)
                if y < 46 and ci == 11:
                    nb_hair = sum(
                        1 for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                        if 0 <= x + dx < w and 0 <= y + dy < h and orig_grid[y + dy][x + dx] in (9, 10)
                    )
                    if nb_hair >= 2:
                        continue
                im.putpixel((x, y), px(skin_remap[ci]))
            elif y >= 84 and ci in (11, 12, 13, 14) and x < 67:
                im.putpixel((x, y), px(skin_remap[ci]))

    # 3. Reemplazar ropa (y >= 72 donde habia chamarra verde 16..19 o camiseta 40/32)
    #    por camisa crema (40, 33, 32) + peto y tirantes de delantal verde barista (19,18,17,16)
    for y in range(72, h):
        for x in range(w):
            ci = orig_grid[y][x]
            if ci in (16, 17, 18, 19):
                # Chamarra base -> camisa crema de barista
                if ci == 19:
                    im.putpixel((x, y), px(41))
                elif ci == 18:
                    im.putpixel((x, y), px(40))
                elif ci == 17:
                    im.putpixel((x, y), px(33))
                else:
                    im.putpixel((x, y), px(32))
            elif y >= 82 and ci in (40, 41, 32):
                # Mantener camiseta interior crema (con leve ajuste)
                im.putpixel((x, y), px(40 if ci != 32 else 33))

    # Pintar tirantes del delantal sobre los hombros/cuello y peto frontal
    for y in range(74, h):
        # Tirante izquierdo (baja diagonal desde x=31..39 hasta el peto en x=34..43)
        t_prog = (y - 74) / float(h - 74)
        lx0 = int(32 + t_prog * 2)
        lx1 = lx0 + 6
        if y >= 78:
            for x in range(lx0, lx1):
                if orig_grid[y][x] in (16, 17, 18, 19, 32, 40, 41):
                    col = 0 if x == lx0 else (16 if x == lx1 - 1 else (19 if x == lx0 + 1 and y < 98 else 18))
                    im.putpixel((x, y), px(col))
        # Tirante derecho (x=66..73)
        rx0 = int(66 + t_prog * 1)
        rx1 = rx0 + 6
        if y >= 78:
            for x in range(rx0, rx1):
                if orig_grid[y][x] in (16, 17, 18, 19, 32, 40, 41):
                    col = 16 if x == rx0 else (0 if x == rx1 - 1 else (17 if x >= rx1 - 2 else 18))
                    im.putpixel((x, y), px(col))
        # Peto frontal del delantal (y >= 92, x=34..72)
        if y >= 92:
            for x in range(34, 72):
                if orig_grid[y][x] < 0:
                    continue
                if y == 92:
                    im.putpixel((x, y), px(0))
                elif y == 93:
                    im.putpixel((x, y), px(19 if x < 58 else 17))
                elif x in (34, 71):
                    im.putpixel((x, y), px(0))
                elif x >= 66:
                    im.putpixel((x, y), px(17))
                elif x <= 38 and y < 104:
                    im.putpixel((x, y), px(18 if y % 2 else 19))
                else:
                    im.putpixel((x, y), px(18))
    # Hebilla / boton dorado sutil donde se unen tirantes y peto
    for bx in (36, 68):
        im.putpixel((bx, 95), px(8))
        im.putpixel((bx + 1, 95), px(8))
        im.putpixel((bx, 96), px(7))
        im.putpixel((bx + 1, 96), px(7))

    # 4. Melena hippie ondulada detras de la oreja izquierda y nuca (sin tapar cara/camisa frontal)
    hair_back = new_canvas(w, h)
    # Bloque izq (x=21..39, y=46..84) detras de oreja/cuello
    locks_left = [
        (46, 26, 36), (47, 25, 36), (48, 25, 35), (49, 24, 34),
        (50, 24, 34), (51, 24, 34), (52, 23, 34), (53, 23, 34),
        (54, 23, 35), (55, 22, 35), (56, 22, 35), (57, 22, 36),
        (58, 21, 36), (59, 21, 37), (60, 21, 38), (61, 21, 38),
        (62, 20, 39), (63, 20, 39), (64, 20, 40), (65, 21, 41),
        (66, 22, 41), (67, 23, 41), (68, 23, 42), (69, 24, 42),
        (70, 24, 41), (71, 25, 41), (72, 25, 40), (73, 26, 39),
        (74, 27, 38), (75, 28, 37), (76, 29, 36), (77, 30, 35),
        (78, 31, 34), (79, 32, 34),
    ]
    for y, x0, x1 in locks_left:
        for x in range(x0, x1):
            # Clusters organicos suaves (sin rayas diagonales tipo cebra)
            if x <= x0 + 2 or y >= 74:
                ci = 9
            elif x <= x0 + 6 and 52 <= y <= 66:
                ci = 11 if (y % 6 < 3 and x >= x0 + 3) else 10
            elif x >= x1 - 3:
                ci = 9
            else:
                ci = 10
            hair_back.putpixel((x, y), px(ci))
    # Bloque derecho (x=72..83, y=42..72) tras sien/mandibula derecha
    locks_right = [
        (42, 74, 80), (44, 74, 81), (46, 74, 82), (48, 73, 82),
        (50, 73, 82), (52, 72, 82), (54, 72, 81), (56, 71, 81),
        (58, 70, 80), (60, 69, 79), (62, 69, 78), (64, 68, 78),
        (66, 68, 77), (68, 69, 76), (70, 70, 75),
    ]
    for y0, x0, x1 in locks_right:
        for dy in (0, 1):
            yy = y0 + dy
            for x in range(x0, x1):
                ci = 9 if x >= x1 - 3 else 10
                hair_back.putpixel((x, yy), px(ci))
    hair_back = add_outline(hair_back, 0)

    # Componer melena DETRAS del busto base (y mantener cabello/cuello frontal encima)
    final_im = new_canvas(w, h)
    final_im.alpha_composite(hair_back)
    final_im.alpha_composite(im)
    # Suavizar mechones delanteros sobre hombro izquierdo (y=68..76, x=26..35)
    for y in range(68, 77):
        x0 = 26 + (y - 68) // 2
        for x in range(x0, x0 + 5):
            if orig_grid[y][x] < 0:
                continue
            final_im.putpixel((x, y), px(0 if x == x0 + 4 else (9 if x >= x0 + 2 else 10)))

    # 5. Bandana terracota cruzando la frente (y=34..42, siguiendo curva natural de la cabeza)
    for x in range(30, 79):
        # Curva suave inclinada ligeramente hacia abajo a la derecha
        curve = int(0.06 * (x - 48) - ((x - 54) ** 2) * 0.0025)
        y_top = 34 + curve
        # Solo dibujar dentro de la silueta del busto
        for dy in range(0, 8):
            yy = y_top + dy
            if not (0 <= yy < h):
                continue
            if final_im.getpixel((x, yy))[3] == 0:
                continue
            if dy in (0, 7):
                col = 0
            elif dy == 1:
                col = 7 if x < 56 else 6
            elif dy in (2, 3):
                # Franja hippie tejida limpia (clusters de 2px en lugar de puntos sueltos)
                if dy == 3 and ((x - 38) % 10 in (0, 1)) and 38 <= x <= 70:
                    col = 7
                else:
                    col = 6
            elif dy in (4, 5):
                col = 6 if (x < 60 and dy == 4) else 3
            else:
                col = 2
            final_im.putpixel((x, yy), px(col))

    # 6. Chivita / barba candado y bigote fino de Bruno (sobre barbilla y labio superior)
    #    En hombre_base_busto: ojos y=49..54, nariz y=60..63, boca y=67..69, barbilla y=72..75.
    for x in range(53, 66):
        # Bigote fino y ligeramente caido en comisuras (y=64..65)
        if x in (53, 54, 64, 65):
            final_im.putpixel((x, 65), px(9))
            final_im.putpixel((x, 66), px(10))
        else:
            final_im.putpixel((x, 64), px(9))
            final_im.putpixel((x, 65), px(10))
    # Chivita en barbilla (x=54..66, y=71..76), respetando contorno mandibula
    goatee_rows = [
        (71, 56, 63),
        (72, 54, 65),
        (73, 54, 65),
        (74, 55, 64),
        (75, 56, 63),
        (76, 58, 62),
    ]
    for y, x0, x1 in goatee_rows:
        for x in range(x0, x1):
            if x == x0 or x == x1 - 1 or y == 76:
                ci = 9
            elif (x + y) % 3 == 0:
                ci = 10
            else:
                ci = 9
            final_im.putpixel((x, y), px(ci))
    # Comisuras del candado conectando bigote con chivita de forma sutil
    for (x, y) in ((53, 67), (53, 68), (53, 69), (53, 70), (54, 71), (65, 67), (65, 68), (65, 69), (65, 70), (64, 71)):
        final_im.putpixel((x, y), px(9))

    validate_and_save(final_im, VAR_DIR / "busts" / "bruno_busto_96x112.png")


def main() -> None:
    build_torso_apron()
    build_arms_rolled()
    build_legs_baggy()
    build_shoes_boots()
    build_hair_hippie()
    build_facial_goatee()
    build_bruno_bust()
    files = sorted(VAR_DIR.rglob("*.png"))
    print(f"[OK] Generados {len(files)} modulos de variantes/busto en {VAR_DIR}")


if __name__ == "__main__":
    main()
