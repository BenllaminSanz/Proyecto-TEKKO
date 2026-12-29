#!/usr/bin/env python3
"""Generador modular nativo (40x72, paleta oficial 42 colores) para Hombre BASE NE (espalda 3/4).

Pulido Pass 6 — corte final Hombre BASE (NE) aprobado por el usuario:
  - 10 modulos finales integrados desde D:/Descargas/hombre_base_ne_edits.json.
  - Cerrado el unico hueco en f1 (14,33) y los bordes '#' de hombro derecho/cintura izquierda.
  - 4 modulos dedicados de zapato NE para caminata vista desde atras:
      ne_shoe_far / ne_shoe_near (apoyo idle/pass, detras de las piernas)
      ne_shoe_step_fwd (pie adelantado pisando hacia NE, detras de la pierna)
      ne_shoe_step_back (pie atrasado despegando hacia SW con suela/talon, delante del tobillo)
  - Misma subpaleta exacta de 20 colores que SE (0 px de #5AB552 / 'g').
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
MOD_NE_DIR = OUT_ROOT / "modules" / "hombre_base" / "ne"
RECIPE_PATH = OUT_ROOT / "recipes" / "hombre_base_ne_nw.json"

RGB = Tuple[int, int, int]
RGBA = Tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)

# Exactamente los mismos 20 colores usados por Hombre BASE SE (GEN 2 HIJO 2)
TOK: Dict[str, RGB] = {
    "#": (16, 18, 28),     # #10121C outline exterior
    "@": (44, 30, 49),     # #2C1E31 sombra profunda / cabello / pliegues denim
    "%": (77, 53, 51),     # #4D3533 sombra cabello
    "&": (110, 76, 48),    # #6E4C30 base cabello
    "=": (148, 73, 58),    # #94493A acento calido cabello
    "+": (162, 109, 63),   # #A26D3F luz cabello / oclusion piel calida
    "o": (206, 146, 72),   # #CE9248 sombra piel calida
    ":": (218, 177, 99),   # #DAB163 tono medio-sombra piel calida
    "*": (232, 210, 130),  # #E8D282 base piel calida
    ";": (30, 64, 68),     # #1E4044 sombra profunda chamarra / costuras suaves
    "-": (0, 101, 84),     # #006554 sombra media chamarra
    "~": (38, 133, 76),    # #26854C verde base chamarra
    ">": (62, 59, 101),    # #3E3B65 denim oscuro
    "^": (94, 91, 140),    # #5E5B8C denim medio / sombra tenis
    "v": (140, 120, 165),  # #8C78A5 sombra lavanda tenis
    "X": (56, 89, 179),    # #3859B3 denim azul luz
    "!": (176, 167, 184),  # #B0A7B8 gris tenis
    "x": (222, 206, 237),  # #DECEED blanco lavanda tenis
    "<": (246, 232, 224),  # #F6E8E0 blanco calido / piel luz / playera
    "O": (255, 255, 255),  # #FFFFFF blanco puro brillo tenis / playera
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
                    f"{name}: color fuera de paleta {(r, g, b)} en ({x}, {y})"
                )
                opaque += 1
    assert opaque > 0, f"{name}: modulo vacio"


def save_module(im: Image.Image, path: Path) -> None:
    validate_module(im, path.name)
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


def build_head_and_hair() -> Dict[str, Image.Image]:
    """Cabeza trasera 3/4 NE con oreja derecha integrada y cabello con mechones calidos tipo SE."""
    head = new_canvas()
    paint_grid(
        head,
        13,
        7,
        [
            "....#######....",  # y=7
            "..###<<***##...",  # y=8
            "..#<<<*****##..",  # y=9
            "##<<********:#.",  # y=10
            "#<<*********o#.",  # y=11
            "#<**********o:#",  # y=12
            "#***********o:#",  # y=13
            "#o**********o:#",  # y=14
            "#o*********:o:#",  # y=15
            "#o*********:o:#",  # y=16
            "#o*********::*#",  # y=17
            "##o*******oo::#",  # y=18
            ".##o*****oo:::#",  # y=19
            "..##o***oo:::#.",  # y=20
            "...#oo:::o::#..",  # y=21
            "....#o:::::#...",  # y=22
            ".....+::::#....",  # y=23
            "......++::.....",  # y=24
        ],
    )

    hair = new_canvas()
    paint_grid(
        hair,
        11,
        4,
        [
            ".....#......##.....",  # y=4
            "....#%######%%#....",  # y=5
            "...#%%&&+++&%%####.",  # y=6
            "..#&&&++++&&&%%%#..",  # y=7
            ".#&&&+++==&&&%%@#..",  # y=8
            ".#&&&++===&&&&%%%#.",  # y=9
            "#%%&&++++&&==&&%%@#",  # y=10
            "#%++++&&&+++&&&%%#.",  # y=11
            "#&+++&&%%%&&++&&%#.",  # y=12
            "#%&&&%%&&&%%+&&%%#.",  # y=13
            "#%%&&%%&&==&&&%%%#.",  # y=14
            "##%%&&&&&==&&%%%#..",  # y=15
            ".#%%&&&&&&++&&%#...",  # y=16
            ".#%%%&&&%%&&&%%....",  # y=17
            "..#%%%&&%%%&&%.....",  # y=18
            "...##%%&%%&%%%.....",  # y=19
            "....#%%%%%%%.......",  # y=20
            ".....#%%%%%%.......",  # y=21
            "......%%..%........",  # y=22
        ],
    )
    return {"ne_head_bald": head, "ne_hair": hair}


def build_torso() -> Image.Image:
    """Espalda 3/4 NE final del usuario con hueco f1 (14,33) y bordes '#' cerrados."""
    torso = new_canvas()
    paint_grid(
        torso,
        12,
        22,
        [
            "...##;-...;-#...",  # y=22 '#' en x=24
            "..#~~;.....;;#..",  # y=23 '#' en x=25
            ".#~~~;;---~;;;#.",  # y=24 '#' en x=26
            "#;~~~;;;;;;;;~~#",  # y=25 '#' en x=27
            ".;~~~~;;;;;;~~~~",  # y=26 '~' en x=27 (cerrado por brazo x=28)
            "..~~~~~~~~~~~~;.",  # y=27
            "..~~~~~~~~~~~~;.",  # y=28
            "..;~~~~~~~~~~~;;",  # y=29
            ".;-~~~~~~~~~~~;#",  # y=30
            ".;-~~~~~~~~~~~;#",  # y=31
            "..#;~~~~~~~~~~#.",  # y=32 '#' en x=14
            "..#;~~~~~~~~~~#.",  # y=33 '#' en x=14 (cierra hueco f1)
            "..#;~~~~~~~~~~#.",  # y=34 '#' en x=14
            "..#;~~~~~~~~~~#.",  # y=35 '#' en x=14
            "..#;-~~~~~~~--#.",  # y=36 '#' en x=14
            "..#;--~-~~~~--#.",  # y=37
            "..#;---------;#.",  # y=38
            "..#;;--------;#.",  # y=39
            ".#;;;;-----;;;#.",  # y=40
            ".#;;;;;;;;;;;;#.",  # y=41
            "..#;;;;;;;;;;;#.",  # y=42
            "....;;;;;;;;;;..",  # y=43
        ],
    )
    return torso


def build_shoes() -> Dict[str, Image.Image]:
    """4 modulos de tenis NE para caminata vista desde atras.

    - ne_shoe_far       (idle/pass, izq): detras de ne_leg_far_idle.
    - ne_shoe_near      (idle/pass, der): detras de ne_leg_near_idle.
    - ne_shoe_step_fwd  (pie adelantado hacia NE): detras de la pierna delantera.
    - ne_shoe_step_back (pie atrasado despegando hacia SW, suela/talon): delante del tobillo.
    """
    shoe_far = new_canvas()
    paint_grid(
        shoe_far,
        10,
        61,
        [
            ".......###.",  # y=61
            "......##<##",  # y=62
            "...####xO<#",  # y=63
            ".###!!xx<##",  # y=64
            "##v!xx<<##.",  # y=65
            "#v!x<<x##..",  # y=66
            "##^^^^##...",  # y=67
            ".#####.....",  # y=68
        ],
    )

    shoe_near = new_canvas()
    paint_grid(
        shoe_near,
        22,
        63,
        [
            "......####",  # y=63
            ".....##<O#",  # y=64
            "..###x<OO#",  # y=65
            "###!!xx<x#",  # y=66
            "#v!x<<xx#.",  # y=67
            "#v!x<x###.",  # y=68
            "###^^##...",  # y=69
            "..####....",  # y=70
        ],
    )

    shoe_step_fwd = new_canvas()
    paint_grid(
        shoe_step_fwd,
        25,
        59,
        [
            "......###.",  # y=59
            ".....##<O#",  # y=60
            "...###x<O#",  # y=61
            ".##!!xx<x#",  # y=62
            "#v!x<<xx#.",  # y=63
            "#!x<<x##..",  # y=64
            ".#^^^^#...",  # y=65
            ".#####....",  # y=66
        ],
    )

    shoe_step_back = new_canvas()
    paint_grid(
        shoe_step_back,
        11,
        62,
        [
            "..####.....",  # y=62
            ".#!x<O#....",  # y=63
            ".#x!!x!#...",  # y=64
            "#v^>>^x##..",  # y=65
            "#v>>>>>!O#.",  # y=66
            "##^^^^^^^^#",  # y=67
            "..#########",  # y=68
        ],
    )
    return {
        "ne_shoe_far": shoe_far,
        "ne_shoe_near": shoe_near,
        "ne_shoe_step_fwd": shoe_step_fwd,
        "ne_shoe_step_back": shoe_step_back,
    }


def build_arms() -> Dict[str, Image.Image]:
    """6 modulos de brazo NE en postura natural abierta en "A" (igual que SE).

    - En idle (f0/f2) ambos brazos caen ligeramente abiertos desde el hombro diagonal,
      despegandose de la cintura en antebrazo/mano para romper la rigidez vertical.
    - Borde izquierdo de arm_near en hombro usa ';'/'-' (suave sobre torso); en codo/mano
      se separa naturalmente con contorno limpio '#'.
    """
    arms: Dict[str, Image.Image] = {}

    # ne_arm_far_idle (f0, f2): edicion del usuario con contorno '#' cerrado en (11,27)
    af_idle = new_canvas()
    paint_grid(
        af_idle,
        10,
        24,
        [
            "....#",  # y=24
            "..#~-",  # y=25
            ".#~~-",  # y=26
            ".#~~-",  # y=27 '#' en x=11
            "#;~~-",  # y=28
            "#;~~-",  # y=29
            "#;~~-",  # y=30
            "#;~~~",  # y=31
            "#;~~~",  # y=32
            "#;~~~",  # y=33
            "#;~~-",  # y=34
            "#;~~-",  # y=35
            "#;~--",  # y=36
            "#;---",  # y=37
            "#;---",  # y=38
            "#;;--",  # y=39
            "#;;;#",  # y=40
            "#o+*o",  # y=41
            "#+:*+",  # y=42
            ".#+o:",  # y=43
            ".#++#",  # y=44
            "..##.",  # y=45
        ],
    )
    arms["ne_arm_far_idle"] = af_idle

    # ne_arm_far_fwd (f3): corte final del usuario
    af_fwd = new_canvas()
    paint_grid(
        af_fwd,
        11,
        26,
        [
            ".####",  # y=26
            "#;~~-",  # y=27
            "#;~~-",  # y=28
            "#;~~-",  # y=29
            "#;~~-",  # y=30
            "#;~~-",  # y=31
            "#;~~-",  # y=32
            "#;~~-",  # y=33
            "#;~~-",  # y=34
            "#;~--",  # y=35
            "#;---",  # y=36
            "#;;--",  # y=37
            "##;;#",  # y=38
            ".#;;#",  # y=39
            ".#;;#",  # y=40
            ".#;;#",  # y=41
            ".##;#",  # y=42
            "..###",  # y=43
        ],
    )
    arms["ne_arm_far_fwd"] = af_fwd

    # ne_arm_far_back (f1): respeta exacto el balanceo del usuario (x=5, y=26)
    af_back = new_canvas()
    paint_grid(
        af_back,
        5,
        26,
        [
            "......####",  # y=26
            ".....#;~~-",  # y=27
            "....#;~~~-",  # y=28
            "....#;~~~-",  # y=29
            "...#;~~~-#",  # y=30
            "...#;~~~-#",  # y=31
            "..#;~~~-#.",  # y=32
            "..#;~~~-#.",  # y=33
            ".#;~~~-#..",  # y=34
            ".#;~~--#..",  # y=35
            "#;~~~--#..",  # y=36
            "#;~~--#...",  # y=37
            "#;~---#...",  # y=38
            "#;;--#....",  # y=39
            "#o+*o#....",  # y=40 mano redondeada
            "#+:*+#....",  # y=41
            "#+o:+#....",  # y=42
            ".#++#.....",  # y=43
            "..##......",  # y=44
        ],
    )
    arms["ne_arm_far_back"] = af_back

    # ne_arm_near_idle (f0, f2): edicion exacta del usuario
    an_idle = new_canvas()
    paint_grid(
        an_idle,
        26,
        25,
        [
            "..#....",  # y=25
            "..~#...",  # y=26
            "~~~;#..",  # y=27
            "~~~;#..",  # y=28
            "~~~~;#.",  # y=29
            "~~~~;#.",  # y=30
            "~~~;;#.",  # y=31
            ";~~~;#.",  # y=32
            ";~~~;#.",  # y=33
            ";~~~;#.",  # y=34
            "#~~~;#.",  # y=35
            "#~~;;#.",  # y=36
            "#~~-;#.",  # y=37
            "#---;#.",  # y=38
            "#---;#.",  # y=39
            "#;;;;#.",  # y=40
            ".#;;;;#",  # y=41
            ".#o**+#",  # y=42
            ".#o:*o#",  # y=43
            ".#+:oo#",  # y=44
            ".#++oo#",  # y=45
            "..#++#.",  # y=46
            "...##..",  # y=47
        ],
    )
    arms["ne_arm_near_idle"] = an_idle

    # ne_arm_near_fwd (f1): edicion del usuario con huecos de muneca y bordes '#' cerrados
    an_fwd = new_canvas()
    paint_grid(
        an_fwd,
        25,
        24,
        [
            ".#...........",  # y=24
            "~~...........",  # y=25
            "~~~#.........",  # y=26
            "~~~~#........",  # y=27 '#' en x=29
            "~~~~#........",  # y=28
            ".~~~~#.......",  # y=29
            ";~~~~#.......",  # y=30
            ";-~~~##......",  # y=31
            ";-~~~~#......",  # y=32
            ".--~~~#......",  # y=33
            ".;--~~#......",  # y=34
            ".;--~~#......",  # y=35
            "..#;-~~#.....",  # y=36
            "..#;--~##....",  # y=37
            "..#;;-~~~#...",  # y=38 '#' en x=34
            "...#;--~~###.",  # y=39
            "...#;;;-;:::#",  # y=40 rellena hueco (33,40) con ';'
            "....#;;;#**o#",  # y=41 rellena hueco (33,41) con '#'
            ".....#;;ooo+#",  # y=42 '#' en x=37
            "......##++++#",  # y=43
            "........####.",  # y=44
        ],
    )
    arms["ne_arm_near_fwd"] = an_fwd

    # ne_arm_near_back (f3): corte final del usuario
    an_back = new_canvas()
    paint_grid(
        an_back,
        22,
        26,
        [
            "....~~#.",  # y=26
            "...;~~~#",  # y=27
            "...;~~~#",  # y=28
            "...;~~~#",  # y=29
            "..;;~~~#",  # y=30
            "..;--~~#",  # y=31
            ".;;--~~#",  # y=32
            ".;;-~~~#",  # y=33
            ".;;-~~#.",  # y=34
            ".;--~~#.",  # y=35
            ";;-~~#..",  # y=36
            ";--~~#..",  # y=37
            ";--~~~#.",  # y=38
            ";-~~~~#.",  # y=39
            ";;~~~~#.",  # y=40
            ".#o+*o#.",  # y=41
            ".#o**++#",  # y=42
            "..#:*o+#",  # y=43
            "..#:oo+#",  # y=44
            "...####.",  # y=45
        ],
    )
    arms["ne_arm_near_back"] = an_back

    return arms


def build_legs() -> Dict[str, Image.Image]:
    """6 modulos de pierna NE con postura base abierta en "A" (hueco limpio 3-6 px igual a SE).

    Anclajes exactos sobre los nuevos zapatos abiertos:
      - f0 / f2 idle:
          ne_shoe_far  (0,0)   -> x=9..17,  y=61..67  | tobillo x=10..15, y=61..62
          ne_shoe_near (0,0)   -> x=21..29, y=64..70  | tobillo x=22..27, y=64..65
      - f1 step_a:
          ne_shoe_far  (+2,-1) -> x=11..19, y=60..66  | tobillo x=12..17, y=60..61
          ne_shoe_near (-2,-1) -> x=19..27, y=63..69  | tobillo x=20..25, y=63..64
      - f3 step_b:
          ne_shoe_far  (-2,-1) -> x=7..15,  y=60..66  | tobillo x=8..13,  y=60..61
          ne_shoe_near (+2,-1) -> x=23..31, y=63..69  | tobillo x=24..29, y=63..64
    """
    legs: Dict[str, Image.Image] = {}

    # ne_leg_far_idle (izq): corte final del usuario
    lf_idle = new_canvas()
    paint_grid(
        lf_idle,
        10,
        42,
        [
            "...#>vvvvv",  # y=42
            "...#>vvv>>",  # y=43
            "...#>Xvv>@",  # y=44
            "...#XXX^>@",  # y=45
            "...#XX^^>@",  # y=46
            "...#>X^X>@",  # y=47
            "...#^^XX>@",  # y=48
            "..#>>^>>>#",  # y=49
            "..#>>>>>>#",  # y=50
            "..#>>>>>#.",  # y=51
            "..#>^^^>#.",  # y=52
            ".#@>XX>#..",  # y=53
            ".#>^^X>#..",  # y=54
            ".#>X^^>#..",  # y=55
            ".#>XX>>#..",  # y=56
            "#>XXX>#...",  # y=57
            "#>XXX>#...",  # y=58
            "#>>X>>#...",  # y=59
            "#>>>>>#...",  # y=60
            "#>>>>@#...",  # y=61
            "#>>>>@#...",  # y=62
            "#>>>>@#...",  # y=63
            "#>>>>@#...",  # y=64
        ],
    )
    legs["ne_leg_far_idle"] = lf_idle

    # ne_leg_far_fwd (f1): corte final del usuario
    lf_fwd = new_canvas()
    paint_grid(
        lf_fwd,
        13,
        40,
        [
            "..>>.#######.......",  # y=40
            "#>>>>>>XXXX#.......",  # y=41
            "#>>>>>>XXXX#.......",  # y=42
            "#>>>>>>>XXX#.......",  # y=43
            "#>>>>>>>>XXX#......",  # y=44
            "#>>>>>>>>XXX#......",  # y=45
            ".#>>>>>>>XXX#......",  # y=46
            "..#>>>>>>>XX##.....",  # y=47
            "...#>>>>>>XXX#.....",  # y=48
            "......>>>>>XX#.....",  # y=49
            "........#>>XX#.....",  # y=50
            "........#>>>X##....",  # y=51
            "........#>>>XX#....",  # y=52
            ".........#>>XX#....",  # y=53
            ".........#@>XX#....",  # y=54
            ".........#@>>Xv#...",  # y=55
            "..........#@>XX#...",  # y=56
            "..........#@@>Xv#..",  # y=57
            "...........#@>XXv#.",  # y=58
            "...........##@>Xv#.",  # y=59
            "............#@>>Xv#",  # y=60
            "............#@>>>v#",  # y=61
            "............#@@>###",  # y=62
            ".............##....",  # y=63
        ],
    )
    legs["ne_leg_far_fwd"] = lf_fwd

    # ne_leg_far_back (f3): edicion del usuario con contorno '#' cerrado en (25,59)
    lf_back = new_canvas()
    paint_grid(
        lf_back,
        14,
        41,
        [
            "###########........",  # y=41
            ">>>>>>>>vvv#.......",  # y=42
            ".>>>>>>>>vv#.......",  # y=43
            ".>>>>>>>>>>v#......",  # y=44
            "..XXX>>>>>>v#......",  # y=45
            "...XXXX>>>>>v#.....",  # y=46
            "..^^XXXX>>>>>#.....",  # y=47
            "...^^^XXX>>>>#.....",  # y=48
            "....^^^XXX>>>v#....",  # y=49
            "......##^X>>>>#....",  # y=50
            ".......#^^X>>>#....",  # y=51
            "........#^XX>>>#...",  # y=52
            "........#^^X>>>#...",  # y=53
            ".........##XX>>#...",  # y=54
            "..........#^X>>v#..",  # y=55
            "..........#^X>>>>#.",  # y=56
            "...........#^X>>v#.",  # y=57
            "...........#^X>>>v#",  # y=58
            "...........#^^X>>>#",  # y=59 '#' en x=25
            "............#^X>>>#",  # y=60
            "............#^^>>>#",  # y=61
            ".............#^>>##",  # y=62
            ".............####..",  # y=63
        ],
    )
    legs["ne_leg_far_back"] = lf_back

    # ne_leg_near_idle (der): corte final del usuario
    ln_idle = new_canvas()
    paint_grid(
        ln_idle,
        18,
        42,
        [
            "..>>>>>>>#.",  # y=42
            "..>^^^^>>#.",  # y=43
            "XXXvvvv^>#.",  # y=44
            "XXXXXXX^>#.",  # y=45
            ".^XXXX@>>#.",  # y=46
            ".^^XXXX^>#.",  # y=47
            ".^^^XXX^>#.",  # y=48
            "..@^XXX^>#.",  # y=49
            "..#@^XX^>#.",  # y=50
            "...#>XX^>#.",  # y=51
            "...#>^X^>>#",  # y=52
            "...#>@@>>@#",  # y=53
            "...#>^XX>>#",  # y=54
            "...#>^XXX>#",  # y=55
            "...#>^XXX>#",  # y=56
            "....#>^XX>#",  # y=57
            "....#>^X>>#",  # y=58
            "....#>^^>>#",  # y=59
            "....#>>^>>#",  # y=60
            "....#>>>>>@",  # y=61
            "....#>>>>>@",  # y=62
            "....#>>>>@#",  # y=63
            "....#>>>>@#",  # y=64
            "....#>>>>@#",  # y=65
            "....#>>>>@#",  # y=66
            "....#>>>>@#",  # y=67
        ],
    )
    legs["ne_leg_near_idle"] = ln_idle

    # ne_leg_near_fwd (f3): edicion del usuario con contorno '#' cerrado en (12,44)
    ln_fwd = new_canvas()
    paint_grid(
        ln_fwd,
        9,
        41,
        [
            "...####.....",  # y=41
            "...#XXX.....",  # y=42
            "...#>XX.....",  # y=43
            "...#>>>.....",  # y=44 '#' en x=12
            "....#>>.....",  # y=45
            "....#>>>#...",  # y=46
            "....#^>>>#..",  # y=47
            ".....#^>>>##",  # y=48
            ".....#^>>>>#",  # y=49
            "....#>^^>>#.",  # y=50
            "....#>>^^>#.",  # y=51
            "...#>>^X>>#.",  # y=52
            "...#>>XX>#..",  # y=53
            "...#>XXX>#..",  # y=54
            "...#>^XX#...",  # y=55
            "..#>>^^X#...",  # y=56
            "..#>XX>>#...",  # y=57
            "..#>XX>#....",  # y=58
            "..#>XX>#....",  # y=59
            ".#>>X>>#....",  # y=60
            "#>>>>>##....",  # y=61
            "#>>>>##.....",  # y=62
            "#>>>>#......",  # y=63
            ".####.......",  # y=64
        ],
    )
    legs["ne_leg_near_fwd"] = ln_fwd

    # ne_leg_near_back (f1): corte final del usuario
    ln_back = new_canvas()
    paint_grid(
        ln_back,
        13,
        42,
        [
            "...>>>>>vvvv>@.",  # y=42
            "...>>>XXXXXX>@#",  # y=43
            "...#>>XXXXXX>@#",  # y=44
            "....#>>XXXXX>@#",  # y=45
            "....#>>>XXXX>@#",  # y=46
            "....#>>>XXX>>#.",  # y=47
            "....##>vXX>>##.",  # y=48
            ".....#>vX>>>#..",  # y=49
            ".....#>vX>>#...",  # y=50
            "....#>^XX>#....",  # y=51
            "....#>^XX>#....",  # y=52
            "...#>^XX>>#....",  # y=53
            "...#>^XX>#.....",  # y=54
            "...#>^X>>#.....",  # y=55
            "..#>^XX>>#.....",  # y=56
            "..#>^^>>#......",  # y=57
            "..#>^^>>#......",  # y=58
            "..#>>>>#.......",  # y=59
            "..#>>>>#.......",  # y=60
            ".#>>>>>#.......",  # y=61
            "#@>>>>##.......",  # y=62
            "#@@>>##........",  # y=63
            "#@@@@#.........",  # y=64
            ".####..........",  # y=65
        ],
    )
    legs["ne_leg_near_back"] = ln_back

    return legs


def build_recipe() -> dict:
    ne_frames = {
        "f0": [
            {"module": "shared/shadow_base.png", "dx": 0, "dy": 0, "flip_x": False, "alpha": 120},
            {"module": "hombre_base/ne/ne_arm_far_idle.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/ne/ne_shoe_far.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/ne/ne_leg_far_idle.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/ne/ne_shoe_near.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/ne/ne_leg_near_idle.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/ne/ne_torso.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/ne/ne_arm_near_idle.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/ne/ne_head_bald.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/ne/ne_hair.png", "dx": 0, "dy": 0, "flip_x": False},
        ],
        "f1": [
            {"module": "shared/shadow_base.png", "dx": 0, "dy": 0, "flip_x": False, "alpha": 120},
            {"module": "hombre_base/ne/ne_arm_far_back.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/ne/ne_shoe_step_fwd.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/ne/ne_leg_far_fwd.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/ne/ne_leg_near_back.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/ne/ne_shoe_step_back.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/ne/ne_torso.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/ne/ne_arm_near_fwd.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/ne/ne_head_bald.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/ne/ne_hair.png", "dx": 0, "dy": 0, "flip_x": False},
        ],
        "f2": [
            {"module": "shared/shadow_base.png", "dx": 0, "dy": 0, "flip_x": False, "alpha": 120},
            {"module": "hombre_base/ne/ne_arm_far_idle.png", "dx": 0, "dy": -1, "flip_x": False},
            {"module": "hombre_base/ne/ne_shoe_far.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/ne/ne_leg_far_idle.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/ne/ne_shoe_near.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/ne/ne_leg_near_idle.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/ne/ne_torso.png", "dx": 0, "dy": -1, "flip_x": False},
            {"module": "hombre_base/ne/ne_arm_near_idle.png", "dx": 0, "dy": -1, "flip_x": False},
            {"module": "hombre_base/ne/ne_head_bald.png", "dx": 0, "dy": -1, "flip_x": False},
            {"module": "hombre_base/ne/ne_hair.png", "dx": 0, "dy": -1, "flip_x": False},
        ],
        "f3": [
            {"module": "shared/shadow_base.png", "dx": 0, "dy": 0, "flip_x": False, "alpha": 120},
            {"module": "hombre_base/ne/ne_arm_far_fwd.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/ne/ne_shoe_step_fwd.png", "dx": 1, "dy": 0, "flip_x": False},
            {"module": "hombre_base/ne/ne_leg_far_back.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/ne/ne_leg_near_fwd.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/ne/ne_shoe_step_back.png", "dx": -3, "dy": -1, "flip_x": False},
            {"module": "hombre_base/ne/ne_torso.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/ne/ne_arm_near_back.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/ne/ne_head_bald.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/ne/ne_hair.png", "dx": 0, "dy": 0, "flip_x": False},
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
        "character": "hombre_base",
        "direction_pair": ["NE", "NW"],
        "source_ref": "assembled/hombre_base/se/f0.png",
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
    assert (SHARED_DIR / "shadow_base.png").is_file(), "Falta shared/shadow_base.png"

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

    print(f"Generados {len(all_mods)} modulos NE RGBA 40x72 validos (paleta 42, alfa binario).")
    print(f"Receta escrita en: {RECIPE_PATH}")


if __name__ == "__main__":
    main()
