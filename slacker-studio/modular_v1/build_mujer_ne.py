#!/usr/bin/env python3
"""Generador modular nativo (40x72, paleta oficial 42 colores) para Mujer BASE NE (espalda 3/4).

Produce:
  - modules/mujer_base/ne/*.png (19 modulos NE, incluye 4 tenis dedicados NE)
  - recipes/mujer_base_ne_nw.json (recetas f0..f3 NE y espejo NW)

Reglas:
  - Misma subpaleta exacta de 22 colores que mujer_base SE.
  - Piel rosada estricta (<, p, s, =, m, #) en cabeza/cuello, manos y piernas.
  - Tonos ocre (o, *) unicamente como brillo puntual en el cabello.
  - Alfa estrictamente binario {0, 255}.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image

W, H = 40, 72
ANCHOR = (20, 68)

ROOT = Path(__file__).resolve().parent.parent
PALETTE_HEX_FILE = ROOT / "fase0_base" / "slacker_u_paleta_42.hex"
OUT_ROOT = ROOT / "modular_v1"
SHARED_DIR = OUT_ROOT / "modules" / "shared"
MOD_NE_DIR = OUT_ROOT / "modules" / "mujer_base" / "ne"
RECIPE_PATH = OUT_ROOT / "recipes" / "mujer_base_ne_nw.json"

RGB = Tuple[int, int, int]
RGBA = Tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)

# Misma subpaleta oficial exacta de 22 colores que Mujer BASE SE
TOK: Dict[str, RGB] = {
    "#": (16, 18, 28),     # #10121C outline principal
    "@": (44, 30, 49),     # #2C1E31 sombra profunda / falda / cabello
    "%": (77, 53, 51),     # #4D3533 sombra cabello
    "&": (110, 76, 48),    # #6E4C30 base cabello
    "=": (148, 73, 58),    # #94493A cabello cobrizo / oclusion piel rosada
    "+": (162, 109, 63),   # #A26D3F luz cabello
    "o": (206, 146, 72),   # #CE9248 brillo cabello (NO usar en piel)
    "*": (232, 210, 130),  # #E8D282 brillo maximo cabello (NO usar en piel)
    "b": (107, 38, 67),    # #6B2643 sombra profunda chaqueta coral
    "r": (172, 40, 71),    # #AC2847 rojo carmesi chaqueta
    "c": (222, 93, 58),    # #DE5D3A coral base chaqueta
    "k": (250, 110, 121),  # #FA6E79 brillo coral / rosa chaqueta
    "m": (154, 77, 118),   # #9A4D76 sombra rosa-violeta tenis / oclusion
    "s": (255, 162, 172),  # #FFA2AC sombra piel rosada
    "p": (255, 209, 213),  # #FFD1D5 base piel rosada
    "<": (246, 232, 224),  # #F6E8E0 luz piel rosada / blanco calido
    "O": (255, 255, 255),  # #FFFFFF blanco puro brillo tenis / cuello
    "x": (222, 206, 237),  # #DECEED blanco lavanda tenis
    "!": (176, 167, 184),  # #B0A7B8 gris tenis
    "v": (140, 120, 165),  # #8C78A5 lavanda sombra tenis
    "^": (94, 91, 140),    # #5E5B8C indigo medio falda / tenis
    ">": (62, 59, 101),    # #3E3B65 indigo base falda
}


def load_palette() -> set[RGB]:
    pal: set[RGB] = set()
    for line in PALETTE_HEX_FILE.read_text(encoding="utf-8").splitlines():
        s = line.strip().lstrip("#")
        if len(s) == 6:
            pal.add((int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)))
    return pal


OFFICIAL_PAL = load_palette()


def new_canvas() -> Image.Image:
    return Image.new("RGBA", (W, H), TRANSPARENT)


def set_tok(im: Image.Image, x: int, y: int, ch: str) -> None:
    if 0 <= x < W and 0 <= y < H:
        im.putpixel((x, y), (*TOK[ch], 255))


def paint_grid(im: Image.Image, x0: int, y0: int, rows: List[str]) -> None:
    """Pinta una rejilla ASCII sobre im; '.' deja transparente/intacto."""
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                set_tok(im, x0 + dx, y0 + dy, ch)


def validate_module(im: Image.Image, name: str) -> None:
    assert im.mode == "RGBA" and im.size == (W, H), f"{name}: modo/tamano invalido"
    opaque = 0
    for y in range(H):
        for x in range(W):
            r, g, b, a = im.getpixel((x, y))
            assert a in (0, 255), f"{name}: alfa no binario {a} en ({x},{y})"
            if a == 255:
                assert (r, g, b) in OFFICIAL_PAL, (
                    f"{name}: color fuera de paleta {(r, g, b)} en ({x},{y})"
                )
                opaque += 1
    assert opaque > 0, f"{name}: modulo vacio"


def save_module(im: Image.Image, path: Path) -> None:
    validate_module(im, path.name)
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


def build_head_and_hair() -> Dict[str, Image.Image]:
    """Cabeza trasera 3/4 NE (piel rosada) y melena ondulada castana-cobriza igual a SE."""
    head = new_canvas()
    paint_grid(
        head,
        13,
        7,
        [
            "....#######...",  # y=7
            "..###<<ppp##..",  # y=8
            "..#<<<ppppp##.",  # y=9
            "##<<pppppppps#",  # y=10
            "#<<ppppppppps#",  # y=11
            "#<pppppppppps#",  # y=12
            "#ppppppppppps#",  # y=13
            "#spppppppppps#",  # y=14
            "#spppppppppps#",  # y=15
            "#spppppppppps#",  # y=16  oreja derecha integrada
            "#spppppppppps#",  # y=17
            "##sppppppppps#",  # y=18
            ".##sppppppp=#.",  # y=19
            "..##sppppps#..",  # y=20
            "...#sppppps#..",  # y=21  cuello piel rosada
            "...#spppps#...",  # y=22
            "....#spps#....",  # y=23
            ".....#ss#.....",  # y=24
        ],
    )

    # Melena ondulada vista por detras (mismo volumen x=9..30, y=3..23 que SE)
    hair = new_canvas()
    paint_grid(
        hair,
        9,
        3,
        [
            "........######........",  # y=3  coronilla exacta como SE
            "......##%%%@&%##......",  # y=4
            ".....#%%==&&&=%%#.....",  # y=5
            "....#%==++++&&==&##...",  # y=6
            "...#&&o==++==&&==%%#..",  # y=7  luz superior izquierda
            "...#%+++====&&%=%=%#..",  # y=8
            "..#%===+=++==%&&%%+%#.",  # y=9
            "..#%===++++===%&&&+%#.",  # y=10
            "..#@&&=++===&&%&&&=%#.",  # y=11
            "..#@&&===&&==&&&%%=%#.",  # y=12
            "..#@&&==&&==&&==&%&&%#",  # y=13
            ".#%%==%&&==&&&==&&&&%#",  # y=14
            "#%%==&+&&==&&&==&&&&%#",  # y=15  onda izquierda/derecha
            "#%=%&&=++==&&==&&&%%=#",  # y=16
            "#&%&&&==&&==&&==&&%%=#",  # y=17
            "#%%+&%&&==&&==&&&%%%=#",  # y=18
            "#@&=+&=%&&==&&==&&%%=#",  # y=19
            ".#%&%==+&%&&==&&%%&=#.",  # y=20
            "#%%%%&%&&%=&&==%%%&%#.",  # y=21  ondas inferiores sobre nuca
            ".#%%@%%==&&==&&&&%%%#.",  # y=22
            "..##%%==%%..%%==%%##..",  # y=23  deja ver cuello piel rosada
        ],
    )
    return {"ne_head_bald": head, "ne_hair": hair}


def build_torso() -> Image.Image:
    """Espalda 3/4 NE: chaqueta coral/roja (y=22..35) + falda indigo (y=35..47) con bordes '#'."""
    torso = new_canvas()
    paint_grid(
        torso,
        11,
        22,
        [
            ".....###xO###...",  # y=22  cuello chaqueta + camiseta blanca
            "....#brr<Orrb#..",  # y=23
            "...#rcccrrcrrb#.",  # y=24
            "..#rcccccrccrrb#",  # y=25  hombros chaqueta coral (luz sup-izq)
            ".#rckccccrccrrb#",  # y=26
            ".#rckcccrcccrrb#",  # y=27
            ".#rckcccrccrrrb#",  # y=28
            ".#rccccrrccrrrb#",  # y=29
            ".#rccccrrrrrrrb#",  # y=30
            ".#bcccrrrrrrrbb#",  # y=31  sombra natural espalda baja
            ".#brccrrrrrrrbb#",  # y=32
            ".#brrrrrrrrrbbb#",  # y=33
            ".#brrrrrrrrrbbb#",  # y=34  borde inferior chaqueta
            ".#b@>>>^^>>>@@b#",  # y=35  cintura falda indigo
            ".#@>>>>^^>>>>@@#",  # y=36
            ".#@>>>@>>@>>>>@#",  # y=37
            ".#@>>>@>>@>>>>@#",  # y=38
            ".#>>>>@>>@>>>>@#",  # y=39
            ".#>>>>@>>@>>>>@#",  # y=40
            ".#>>>@@>>@@>>>@#",  # y=41
            "#>>>>@>>>>@>>>>#",  # y=42
            "#>>>>@>>>>@>>>>#",  # y=43
            "#>>>>@>>>>@>>>>#",  # y=44
            "#@>>>@>>>>@>>>@#",  # y=45
            ".#@@@@>>>>@@@@#.",  # y=46  dobladillo cerrado
            "..############..",  # y=47
        ],
    )
    return torso


def build_shoes() -> Dict[str, Image.Image]:
    """4 modulos de tenis NE redondeados en paleta lavanda/blanco/indigo de Mujer BASE SE.

    - ne_shoe_far       (idle/pass, izq): talon/cana detras de ne_leg_far_idle.
    - ne_shoe_near      (idle/pass, der): talon/cana detras de ne_leg_near_idle.
    - ne_shoe_step_fwd  (pie adelantado hacia NE): detras de pierna delantera.
    - ne_shoe_step_back (pie atrasado despegando hacia SW, suela/talon): delante del tobillo.
    """
    shoe_far = new_canvas()
    paint_grid(
        shoe_far,
        10,
        61,
        [
            "..####....",  # y=61  tobillo entra en x=12..16
            ".#xO<##...",  # y=62
            ".#xx<v###.",  # y=63
            "#!mxx<<v##",  # y=64
            "#vmx<<xxv#",  # y=65
            "#v!mx<xx##",  # y=66
            "##^^^^###.",  # y=67
            ".######...",  # y=68
        ],
    )

    shoe_near = new_canvas()
    paint_grid(
        shoe_near,
        22,
        63,
        [
            "..####...",  # y=63  tobillo entra en x=24..28
            ".#<Ox##..",  # y=64
            ".#v<xx##.",  # y=65
            "#v<xx!!##",  # y=66
            "#vxx<mxv#",  # y=67
            "##x<xm!v#",  # y=68
            ".###^^##.",  # y=69
            "..#####..",  # y=70
        ],
    )

    shoe_step_fwd = new_canvas()
    paint_grid(
        shoe_step_fwd,
        25,
        59,
        [
            "...####..",  # y=59  tobillo entra en x=27..31
            "..#<Ox##.",  # y=60
            ".#v<xx##.",  # y=61
            "#v<xx!m##",  # y=62
            "#vxx<mxv#",  # y=63
            "##x<xm!#.",  # y=64
            ".##^^^^#.",  # y=65
            "..#####..",  # y=66
        ],
    )

    shoe_step_back = new_canvas()
    paint_grid(
        shoe_step_back,
        11,
        62,
        [
            "..####....",  # y=62
            ".#!x<O#...",  # y=63
            ".#xm!x!#..",  # y=64
            "#v^>>^x##.",  # y=65  suela/talon visible
            "#v>>>>>!O#",  # y=66
            "##^^^^^^^#",  # y=67
            "..########",  # y=68
        ],
    )
    return {
        "ne_shoe_far": shoe_far,
        "ne_shoe_near": shoe_near,
        "ne_shoe_step_fwd": shoe_step_fwd,
        "ne_shoe_step_back": shoe_step_back,
    }


def build_arms() -> Dict[str, Image.Image]:
    """6 modulos de brazo NE en postura natural abierta (chaqueta coral + mano piel rosada)."""
    arms: Dict[str, Image.Image] = {}

    # ne_arm_far_idle (f0, f2, izq)
    af_idle = new_canvas()
    paint_grid(
        af_idle,
        10,
        25,
        [
            "...##",  # y=25
            "..#cc",  # y=26
            ".#rck",  # y=27
            ".#rcc",  # y=28
            "#brcc",  # y=29
            "#brcc",  # y=30
            "#brcr",  # y=31
            "#brrr",  # y=32
            "#brrr",  # y=33
            "#brcr",  # y=34
            "#brrr",  # y=35
            "#brrb",  # y=36
            "#brrb",  # y=37
            "#bbbb",  # y=38
            "#=ps=",  # y=39 mano piel rosada
            "#spp<",  # y=40
            ".#sps",  # y=41
            ".#ss=",  # y=42
            "..###",  # y=43
        ],
    )
    arms["ne_arm_far_idle"] = af_idle

    # ne_arm_far_fwd (f3, izq pegado adelante)
    af_fwd = new_canvas()
    paint_grid(
        af_fwd,
        11,
        26,
        [
            ".####",  # y=26
            "#brcr",  # y=27
            "#brcr",  # y=28
            "#brrr",  # y=29
            "#brrr",  # y=30
            "#brcr",  # y=31
            "#brrb",  # y=32
            "#brrb",  # y=33
            "#brrb",  # y=34
            "#bbbb",  # y=35
            "#=ps=",  # y=36
            "#spp<",  # y=37
            ".#sps",  # y=38
            ".###.",  # y=39
        ],
    )
    arms["ne_arm_far_fwd"] = af_fwd

    # ne_arm_far_back (f1, izq balanceo atras-izq)
    af_back = new_canvas()
    paint_grid(
        af_back,
        6,
        26,
        [
            ".....####",  # y=26
            "....#brcc",  # y=27
            "...#brcc#",  # y=28
            "...#brrc#",  # y=29
            "..#brrc#.",  # y=30
            "..#brrb#.",  # y=31
            ".#brcb#..",  # y=32
            ".#brrb#..",  # y=33
            "#brrb#...",  # y=34
            "#bkrb#...",  # y=35
            "#bbbb#...",  # y=36
            "#=pp=#...",  # y=37 mano piel rosada
            "#spp<#...",  # y=38
            "#=ss=#...",  # y=39
            ".###.....",  # y=40
        ],
    )
    arms["ne_arm_far_back"] = af_back

    # ne_arm_near_idle (f0, f2, der)
    an_idle = new_canvas()
    paint_grid(
        an_idle,
        26,
        25,
        [
            "#r#..",  # y=25
            "rcr#.",  # y=26
            "rck#.",  # y=27
            "rcc#.",  # y=28
            "rcc#.",  # y=29
            "rcr#.",  # y=30
            "rrr#.",  # y=31
            "brr#.",  # y=32
            "brr#.",  # y=33
            "brc#.",  # y=34
            "brb#.",  # y=35
            "brb#.",  # y=36
            "brb#.",  # y=37
            "bbb#.",  # y=38
            "#=pp#",  # y=39 mano piel rosada
            "#sp<#",  # y=40
            "#sps#",  # y=41
            "#=s=#",  # y=42
            ".###.",  # y=43
        ],
    )
    arms["ne_arm_near_idle"] = an_idle

    # ne_arm_near_fwd (f1, der balanceo adelante-der)
    an_fwd = new_canvas()
    paint_grid(
        an_fwd,
        25,
        25,
        [
            "##r#.....",  # y=25
            "rccr#....",  # y=26  hombro ligeramente mas lleno
            "rckr#....",  # y=27
            ".rccr#...",  # y=28
            ".rcrr#...",  # y=29
            "..rcr#...",  # y=30
            "..rkr#...",  # y=31
            "..brr#...",  # y=32
            "...brr#..",  # y=33
            "...brb#..",  # y=34
            "...bcr#..",  # y=35
            "....bbb#.",  # y=36
            "....#=pp#",  # y=37 mano piel rosada
            "....#sp<#",  # y=38
            "....#sps#",  # y=39
            "....#=s=#",  # y=40
            ".....###.",  # y=41
        ],
    )
    arms["ne_arm_near_fwd"] = an_fwd

    # ne_arm_near_back (f3, der balanceo atras-izq)
    an_back = new_canvas()
    paint_grid(
        an_back,
        23,
        26,
        [
            "...#rc#",  # y=26
            "..#rcc#",  # y=27
            "..#rck#",  # y=28
            "..#rcr#",  # y=29
            ".#brcr#",  # y=30
            ".#brrr#",  # y=31
            ".#brrb#",  # y=32
            "#brrb#.",  # y=33
            "#bkrb#.",  # y=34
            "#brrb#.",  # y=35
            "#bbbb#.",  # y=36
            "#=pp=#.",  # y=37 mano piel rosada
            "#spp<#.",  # y=38
            "#=ss=#.",  # y=39
            ".###...",  # y=40
        ],
    )
    arms["ne_arm_near_back"] = an_back

    return arms


def build_legs() -> Dict[str, Image.Image]:
    """6 modulos de pierna descubierta NE en piel rosada estricta (<, p, s, =, #).

    Muslos superiores (y=45..47) ocultos detras de la falda para proteger f2 (bob -1).
    """
    legs: Dict[str, Image.Image] = {}

    # ne_leg_far_idle (izq) -> postura natural mas recta sobre ne_shoe_far (x=12..17, y=61..63)
    lf_idle = new_canvas()
    paint_grid(
        lf_idle,
        12,
        45,
        [
            ".#=sppp#",  # y=45 oculto tras falda
            ".#=sppp#",  # y=46 oculto tras falda
            ".#=sppp#",  # y=47 oculto tras falda
            ".#sspp=#",  # y=48
            ".#sp<p=#",  # y=49
            ".#spps=#",  # y=50
            ".#spps=#",  # y=51
            ".#sp<p=#",  # y=52
            ".#spps=#",  # y=53
            "#spps=#.",  # y=54
            "#spp=#..",  # y=55
            "#spp=#..",  # y=56
            "#spp=#..",  # y=57
            "#spps#..",  # y=58
            "#spps#..",  # y=59
            "#spps#..",  # y=60
            "#sss=#..",  # y=61  encaja con ne_shoe_far (y=61..68)
            "#sss=#..",  # y=62
            "#sss=#..",  # y=63
        ],
    )
    legs["ne_leg_far_idle"] = lf_idle

    # ne_leg_near_idle (der) -> postura natural sobre ne_shoe_near (x=23..28, y=63..66)
    ln_idle = new_canvas()
    paint_grid(
        ln_idle,
        21,
        45,
        [
            "#=sppp=#",  # y=45 oculto tras falda
            "#=sppp=#",  # y=46 oculto tras falda
            "#=sppp=#",  # y=47 oculto tras falda
            "#ssppps#",  # y=48
            "#sp<ps=#",  # y=49
            ".#spps=#",  # y=50
            ".#spps=#",  # y=51
            ".#sp<p=#",  # y=52
            ".#spps=#",  # y=53
            ".#spps=#",  # y=54
            "..#spp=#",  # y=55
            "..#spp=#",  # y=56
            "..#spp=#",  # y=57
            "..#spps#",  # y=58
            "..#spps#",  # y=59
            "..#spps#",  # y=60
            "..#sss=#",  # y=61
            "..#sss=#",  # y=62
            "..#sss=#",  # y=63  encaja con ne_shoe_near (y=63..70)
            "..#sss=#",  # y=64
            "..#sss=#",  # y=65
        ],
    )
    legs["ne_leg_near_idle"] = ln_idle

    # ne_leg_far_fwd (f1) -> adelante-derecha hacia ne_shoe_step_fwd (dx=0,dy=0 -> x=25..33, y=59..66)
    lf_fwd = new_canvas()
    paint_grid(
        lf_fwd,
        19,
        45,
        [
            "#=sppp=#.....",  # y=45
            "#=sppp=#.....",  # y=46
            "#=sppp=#.....",  # y=47
            ".#ssppps#....",  # y=48
            "..#sp<ps#....",  # y=49
            "...#sppps#...",  # y=50
            "...#sppps#...",  # y=51
            "....#sp<p#...",  # y=52
            ".....#spps#..",  # y=53
            ".....#spps#..",  # y=54
            "......#spp=#.",  # y=55
            "......#spp=#.",  # y=56
            ".......#sss#.",  # y=57
            ".......#sss#.",  # y=58
            ".......#sss#.",  # y=59  encaja con ne_shoe_step_fwd (y=59..66)
            ".......#sss#.",  # y=60
            ".......#sss#.",  # y=61
        ],
    )
    legs["ne_leg_far_fwd"] = lf_fwd

    # ne_leg_near_back (f1) -> atras-izquierda detras de ne_shoe_step_back (dx=0,dy=0 -> x=11..20, y=62..68)
    ln_back = new_canvas()
    paint_grid(
        ln_back,
        12,
        45,
        [
            ".....#=sppp#",  # y=45
            ".....#=sppp#",  # y=46
            ".....#=sppp#",  # y=47
            "....#sspp=#.",  # y=48
            "...#sp<p=#..",  # y=49
            "...#spps=#..",  # y=50
            "..#sppps=#..",  # y=51
            "..#sp<p=#...",  # y=52
            ".#spps=#....",  # y=53
            ".#spps=#....",  # y=54
            ".#spp=#.....",  # y=55
            "#spp=#......",  # y=56
            "#spp=#......",  # y=57
            "#spps#......",  # y=58
            "#sss=#......",  # y=59
            "#sss=#......",  # y=60
            "#sss=#......",  # y=61
            "#sss=#......",  # y=62  entra detras de ne_shoe_step_back (capa 6 > 5)
            "#sss=#......",  # y=63
        ],
    )
    legs["ne_leg_near_back"] = ln_back

    # ne_leg_far_back (f3) -> adelante-derecha hacia ne_shoe_step_fwd (dx=+1,dy=0 -> x=26..34, y=59..66)
    lf_back = new_canvas()
    paint_grid(
        lf_back,
        20,
        45,
        [
            "#=sppp=#.....",  # y=45
            "#=sppp=#.....",  # y=46
            "#=sppp=#.....",  # y=47
            ".#ssppps#....",  # y=48
            "..#sp<ps#....",  # y=49
            "...#sppps#...",  # y=50
            "...#sppps#...",  # y=51
            "....#sp<p#...",  # y=52
            ".....#spps#..",  # y=53
            ".....#spps#..",  # y=54
            "......#spp=#.",  # y=55
            "......#spp=#.",  # y=56
            ".......#sss#.",  # y=57
            ".......#sss#.",  # y=58
            ".......#sss#.",  # y=59  encaja con ne_shoe_step_fwd (+1, 0)
            ".......#sss#.",  # y=60
            ".......#sss#.",  # y=61
        ],
    )
    legs["ne_leg_far_back"] = lf_back

    # ne_leg_near_fwd (f3) -> atras-izquierda detras de ne_shoe_step_back (dx=-3,dy=-1 -> x=8..17, y=61..67)
    ln_fwd = new_canvas()
    paint_grid(
        ln_fwd,
        9,
        45,
        [
            ".....#=sppp#",  # y=45
            ".....#=sppp#",  # y=46
            ".....#=sppp#",  # y=47
            "....#sspp=#.",  # y=48
            "...#sp<p=#..",  # y=49
            "...#spps=#..",  # y=50
            "..#sppps=#..",  # y=51
            "..#sp<p=#...",  # y=52
            ".#spps=#....",  # y=53
            ".#spps=#....",  # y=54
            ".#spp=#.....",  # y=55
            "#spp=#......",  # y=56
            "#spp=#......",  # y=57
            "#spps#......",  # y=58
            "#sss=#......",  # y=59
            "#sss=#......",  # y=60
            "#sss=#......",  # y=61  entra detras de ne_shoe_step_back (-3, -1)
            "#sss=#......",  # y=62
        ],
    )
    legs["ne_leg_near_fwd"] = ln_fwd

    return legs


def build_recipe() -> dict:
    ne_frames = {
        "f0": [
            {"module": "shared/shadow_base.png", "dx": 0, "dy": 0, "flip_x": False, "alpha": 120},
            {"module": "mujer_base/ne/ne_arm_far_idle.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/ne/ne_shoe_far.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/ne/ne_leg_far_idle.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/ne/ne_shoe_near.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/ne/ne_leg_near_idle.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/ne/ne_torso.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/ne/ne_arm_near_idle.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/ne/ne_head_bald.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/ne/ne_hair.png", "dx": 0, "dy": 0, "flip_x": False},
        ],
        "f1": [
            {"module": "shared/shadow_base.png", "dx": 0, "dy": 0, "flip_x": False, "alpha": 120},
            {"module": "mujer_base/ne/ne_arm_far_back.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/ne/ne_shoe_step_fwd.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/ne/ne_leg_far_fwd.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/ne/ne_leg_near_back.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/ne/ne_shoe_step_back.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/ne/ne_torso.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/ne/ne_arm_near_fwd.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/ne/ne_head_bald.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/ne/ne_hair.png", "dx": 0, "dy": 0, "flip_x": False},
        ],
        "f2": [
            {"module": "shared/shadow_base.png", "dx": 0, "dy": 0, "flip_x": False, "alpha": 120},
            {"module": "mujer_base/ne/ne_arm_far_idle.png", "dx": 0, "dy": -1, "flip_x": False},
            {"module": "mujer_base/ne/ne_shoe_far.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/ne/ne_leg_far_idle.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/ne/ne_shoe_near.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/ne/ne_leg_near_idle.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/ne/ne_torso.png", "dx": 0, "dy": -1, "flip_x": False},
            {"module": "mujer_base/ne/ne_arm_near_idle.png", "dx": 0, "dy": -1, "flip_x": False},
            {"module": "mujer_base/ne/ne_head_bald.png", "dx": 0, "dy": -1, "flip_x": False},
            {"module": "mujer_base/ne/ne_hair.png", "dx": 0, "dy": -1, "flip_x": False},
        ],
        "f3": [
            {"module": "shared/shadow_base.png", "dx": 0, "dy": 0, "flip_x": False, "alpha": 120},
            {"module": "mujer_base/ne/ne_arm_far_fwd.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/ne/ne_shoe_step_fwd.png", "dx": 1, "dy": 0, "flip_x": False},
            {"module": "mujer_base/ne/ne_leg_far_back.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/ne/ne_leg_near_fwd.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/ne/ne_shoe_step_back.png", "dx": -3, "dy": -1, "flip_x": False},
            {"module": "mujer_base/ne/ne_torso.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/ne/ne_arm_near_back.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/ne/ne_head_bald.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/ne/ne_hair.png", "dx": 0, "dy": 0, "flip_x": False},
        ],
    }

    nw_frames = {
        fname: [
            {
                **layer,
                "dx": -layer["dx"],
                "flip_x": True,
            }
            for layer in layers
        ]
        for fname, layers in ne_frames.items()
    }

    return {
        "character": "mujer_base",
        "direction_pair": ["NE", "NW"],
        "source_ref": "assembled/mujer_base/se/f0.png",
        "palette": "fase0_base/slacker_u_paleta_42.hex",
        "canvas": [W, H],
        "anchor": [ANCHOR[0], ANCHOR[1]],
        "z_order": [
            "shadow",
            "arm_far",
            "shoe_far_or_step_fwd",
            "leg_far",
            "shoe_near_idle",
            "leg_near",
            "shoe_step_back",
            "torso",
            "arm_near",
            "head_bald",
            "hair",
        ],
        "frames": {
            "NE": ne_frames,
            "NW": nw_frames,
        },
        "animations": {
            "idle": ["f0"],
            "walk": ["f1", "f2", "f3", "f2"],
            "step_ms": 110,
        },
    }


def main() -> None:
    shadow_path = SHARED_DIR / "shadow_base.png"
    assert shadow_path.is_file(), f"Falta sombra compartida: {shadow_path}"
    validate_module(Image.open(shadow_path).convert("RGBA"), "shadow_base.png")

    all_mods: Dict[str, Image.Image] = {}
    all_mods.update(build_head_and_hair())
    all_mods["ne_torso"] = build_torso()
    all_mods.update(build_shoes())
    all_mods.update(build_arms())
    all_mods.update(build_legs())

    for name, im in all_mods.items():
        save_module(im, MOD_NE_DIR / f"{name}.png")

    recipe = build_recipe()
    RECIPE_PATH.parent.mkdir(parents=True, exist_ok=True)
    RECIPE_PATH.write_text(json.dumps(recipe, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"Generados {len(all_mods)} modulos NE de mujer_base (RGBA 40x72, paleta 42, alfa binario).")
    print(f"Receta escrita en: {RECIPE_PATH}")


if __name__ == "__main__":
    main()
