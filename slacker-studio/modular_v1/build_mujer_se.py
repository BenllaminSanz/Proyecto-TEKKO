#!/usr/bin/env python3
"""Generador modular nativo (40x72, paleta oficial 42 colores) para Mujer BASE (GEN 2 HIJO 2).

Produce:
  - modules/mujer_base/se/*.png (17 modulos originales SE)
  - recipes/mujer_base_se_sw.json (recetas f0..f3 SE y espejo SW)

Reglas:
  - Alfa estrictamente binario {0, 255} en todos los PNG fuente.
  - Cero colores fuera de slacker_u_paleta_42.hex.
  - Descomposicion 1:1 de f0 para reconstruccion exacta (0 px diff vs HIJO 2).
  - Piel rosada estricta: nunca usar tonos ocre (#CE9248 / #E8D282) en cara, cuello,
    manos ni piernas (en f0 solo existen en el cabello).
  - Poses de caminata dibujadas nativamente pixel a pixel (cero downscale).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from PIL import Image

W, H = 40, 72
ANCHOR = (20, 68)

ROOT = Path(__file__).resolve().parent.parent
BASE_REF = ROOT / "gen2_hijo2_base" / "mujer_hijo2_base_40x72.png"
PALETTE_HEX_FILE = ROOT / "fase0_base" / "slacker_u_paleta_42.hex"
OUT_ROOT = ROOT / "modular_v1"
SHARED_DIR = OUT_ROOT / "modules" / "shared"
MOD_SE_DIR = OUT_ROOT / "modules" / "mujer_base" / "se"
RECIPE_PATH = OUT_ROOT / "recipes" / "mujer_base_se_sw.json"

RGB = Tuple[int, int, int]
RGBA = Tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)

# Subpaleta oficial exacta de 22 colores usada por Mujer BASE (HIJO 2)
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
    "O": (255, 255, 255),  # #FFFFFF blanco puro camiseta / esclerotica
    "x": (222, 206, 237),  # #DECEED blanco lavanda camiseta / tenis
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
    """Pinta una rejilla ASCII sobre im; '.' deja intacto."""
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


def assign_f0_partition(ref: Image.Image) -> Dict[Tuple[int, int], str]:
    """Asigna cada pixel opaco de mujer_hijo2_base_40x72.png a exactamente 1 capa base."""
    owner: Dict[Tuple[int, int], str] = {}

    for y in range(H):
        for x in range(W):
            if ref.getpixel((x, y))[3] != 255:
                continue

            layer: Optional[str] = None

            # 1. Cabeza y cabello (y=3..23)
            if y <= 9:
                layer = "hair"
            elif y == 10:
                layer = "head_bald" if x == 23 else "hair"
            elif y == 11:
                layer = "head_bald" if 22 <= x <= 24 else "hair"
            elif 12 <= y <= 14:
                layer = "head_bald" if 22 <= x <= 23 else "hair"
            elif y == 15:
                layer = "head_bald" if 21 <= x <= 23 else "hair"
            elif 16 <= y <= 18:
                layer = "head_bald" if 18 <= x <= 25 else "hair"
            elif y == 19:
                layer = "head_bald" if 19 <= x <= 24 else "hair"
            elif y == 20:
                layer = "head_bald" if 20 <= x <= 23 else "hair"
            elif y == 21:
                layer = "head_bald" if 19 <= x <= 21 else "hair"
            elif y == 22:
                if 19 <= x <= 21:
                    layer = "head_bald"
                elif 22 <= x <= 24:
                    layer = "torso"
                else:
                    layer = "hair"
            elif y == 23:
                if x <= 14:
                    layer = "hair"
                elif 17 <= x <= 22:
                    layer = "head_bald"
                else:
                    layer = "torso"

            # 2. Torso (chaqueta + camiseta + falda) y brazos (y=24..47)
            elif y == 24:
                layer = "torso"
            elif y == 25:
                layer = "arm_near_idle" if x <= 14 else "torso"
            elif 26 <= y <= 36:
                if x <= 14:
                    layer = "arm_near_idle"
                elif x >= 27:
                    layer = "arm_far_idle"
                else:
                    layer = "torso"
            elif 37 <= y <= 38:
                if x <= 13:
                    layer = "arm_near_idle"
                elif x >= 27:
                    layer = "arm_far_idle"
                else:
                    layer = "torso"
            elif y == 39:
                if x <= 14:
                    layer = "arm_near_idle"
                elif x >= 27:
                    layer = "arm_far_idle"
                else:
                    layer = "torso"
            elif y == 40:
                if x <= 13:
                    layer = "arm_near_idle"
                elif x >= 28:
                    layer = "arm_far_idle"
                else:
                    layer = "torso"
            elif y == 41:
                if x <= 14:
                    layer = "arm_near_idle"
                elif x >= 28:
                    layer = "arm_far_idle"
                else:
                    layer = "torso"
            elif 42 <= y <= 43:
                if x <= 13:
                    layer = "arm_near_idle"
                elif x >= 28:
                    layer = "arm_far_idle"
                else:
                    layer = "torso"
            elif y == 44:
                if x <= 14:
                    layer = "arm_near_idle"
                elif x >= 28:
                    layer = "arm_far_idle"
                else:
                    layer = "torso"
            elif y == 45:
                layer = "arm_near_idle" if x <= 14 else "torso"
            elif 46 <= y <= 47:
                layer = "arm_near_idle" if x <= 13 else "torso"

            # 3. Piernas descubiertas (y=48..60)
            #    En y=54..60 la columna x=20 es el borde izquierdo de la pierna lejana (far).
            elif 48 <= y <= 53:
                layer = "leg_near_idle" if x <= 20 else "leg_far_idle"
            elif 54 <= y <= 60:
                layer = "leg_near_idle" if x <= 19 else "leg_far_idle"

            # 4. Tenis (y=61..70)
            else:
                layer = "shoe_near" if x <= 19 else "shoe_far"

            assert layer is not None, f"Pixel sin asignar en ({x},{y})"
            owner[(x, y)] = layer

    return owner


def build_base_modules(ref: Image.Image) -> Dict[str, Image.Image]:
    owner = assign_f0_partition(ref)
    names = [
        "se_hair",
        "se_head_bald",
        "se_torso",
        "se_arm_far_idle",
        "se_arm_near_idle",
        "se_leg_far_idle",
        "se_leg_near_idle",
        "se_shoe_far",
        "se_shoe_near",
    ]
    mods = {n: new_canvas() for n in names}

    for (x, y), lname in owner.items():
        mods[f"se_{lname}"].putpixel((x, y), ref.getpixel((x, y)))

    # --- Completar partes ocultas en f0 (100% cubiertas por capas superiores -> 0 px diff) ---

    # 1. se_head_bald: craneo pelon redondeado en piel rosada estricta (#, <, p, s, =)
    #    Solo rellena pixeles donde se_hair es opaco en f0.
    skull_bg = new_canvas()
    paint_grid(
        skull_bg,
        14,
        6,
        [
            "....######...",  # y=6  coronilla redondeada
            "..##<<ppp##..",  # y=7  luz superior izquierda
            ".#<<<ppppp#..",  # y=8
            ".#<<pppppp##.",  # y=9
            "#<<pppppppp#.",  # y=10
            "#<ppppppppps#",  # y=11
            "#pppppppppps#",  # y=12
            "#sppppppppps#",  # y=13
            "#sppppppppps#",  # y=14
            "#sppppppppps#",  # y=15
            "#sppppppppps#",  # y=16 cierra sienes detras de cabello/ojos
            "#sppppppppps#",  # y=17
            ".#sppppppps#.",  # y=18
            "..#sppppps#..",  # y=19
            "...#sppps#...",  # y=20
            "....#sss#....",  # y=21 cierra base cuello
        ],
    )
    hair = mods["se_hair"]
    head = mods["se_head_bald"]
    for y in range(6, 22):
        for x in range(14, 27):
            if head.getpixel((x, y))[3] == 0 and hair.getpixel((x, y))[3] == 255:
                p = skull_bg.getpixel((x, y))
                if p[3] == 255:
                    head.putpixel((x, y), p)

    # 2. se_torso: completar costado izquierdo de chaqueta/falda oculto tras se_arm_near_idle
    #    (evita huecos cuando el brazo cercano se balancea en f1 y f3)
    torso = mods["se_torso"]
    torso_fill = {
        # y: [(x, tok), ...]  -- solo escribe si torso esta vacio y arm_near lo tapa en f0
        25: [(13, "#"), (14, "c")],
        26: [(13, "#"), (14, "c")],
        27: [(13, "#"), (14, "c")],
        28: [(13, "#"), (14, "c")],
        29: [(13, "#"), (14, "r")],
        30: [(13, "#"), (14, "r")],
        31: [(13, "#"), (14, "b")],
        32: [(13, "#"), (14, "b")],
        33: [(13, "#"), (14, "b")],
        34: [(13, "#"), (14, "b")],
        35: [(13, "#"), (14, "@")],
        36: [(13, "#"), (14, "@")],
        37: [(13, "#")],
        38: [(13, "#")],
        39: [(13, "#"), (14, ">")],
        40: [(13, "#")],
        41: [(13, "#"), (14, "@")],
        42: [(13, "#")],
        43: [(13, "#")],
        44: [(13, "#"), (14, "@")],
        45: [(13, "#"), (14, "@")],
        46: [(13, "#")],
    }
    arm_near = mods["se_arm_near_idle"]
    for y, pairs in torso_fill.items():
        for x, tok in pairs:
            if torso.getpixel((x, y))[3] == 0 and arm_near.getpixel((x, y))[3] == 255:
                set_tok(torso, x, y, tok)
    # Cuello oculto tras se_head_bald (protege bob f2 dy=-1)
    for y in range(21, 24):
        for x in range(18, 23):
            if torso.getpixel((x, y))[3] == 0 and head.getpixel((x, y))[3] == 255:
                set_tok(torso, x, y, "p" if y == 23 else "s")

    # 3. se_arm_far_idle: anclaje hombro oculto tras se_torso (x=25..26, y=25..31)
    af = mods["se_arm_far_idle"]
    for y in range(25, 32):
        for x in (25, 26):
            if af.getpixel((x, y))[3] == 0 and torso.getpixel((x, y))[3] == 255:
                set_tok(af, x, y, "r" if x == 26 else "b")
    # Cierre superior de manga/brazo oculto en y=32..39 x=26..27
    for y in range(32, 40):
        for x in (26, 27):
            if af.getpixel((x, y))[3] == 0 and torso.getpixel((x, y))[3] == 255:
                set_tok(af, x, y, "r" if x == 27 else "b")

    # 4. se_leg_near_idle y se_leg_far_idle:
    #    - Muslos superiores ocultos detras de falda (y=45..47) para proteger bob f2 (dy=-1).
    #    - Puentes de tobillo ocultos detras de tenis (y=61..62).
    leg_n = mods["se_leg_near_idle"]
    leg_f = mods["se_leg_far_idle"]
    for y in (45, 46, 47):
        for x, tok in ((13, "#"), (14, "="), (15, "s"), (16, "s"), (17, "p"), (18, "p"), (19, "="), (20, "#")):
            if leg_n.getpixel((x, y))[3] == 0 and torso.getpixel((x, y))[3] == 255:
                set_tok(leg_n, x, y, tok)
        for x, tok in ((20, "#"), (21, "="), (22, "s"), (23, "p"), (24, "p"), (25, "s"), (26, "="), (27, "#")):
            if leg_f.getpixel((x, y))[3] == 0 and torso.getpixel((x, y))[3] == 255:
                set_tok(leg_f, x, y, tok)

    shoe_n = mods["se_shoe_near"]
    shoe_f = mods["se_shoe_far"]
    for y in (61, 62):
        for x, tok in ((12, "#"), (13, "s"), (14, "p"), (15, "s"), (16, "#")):
            if leg_n.getpixel((x, y))[3] == 0 and shoe_n.getpixel((x, y))[3] == 255:
                set_tok(leg_n, x, y, tok)
        for x, tok in ((21, "#"), (22, "s"), (23, "p"), (24, "s"), (25, "#")):
            if leg_f.getpixel((x, y))[3] == 0 and shoe_f.getpixel((x, y))[3] == 255:
                set_tok(leg_f, x, y, tok)

    return mods


def build_walk_arms() -> Dict[str, Image.Image]:
    """4 poses de brazo SE en pendulo natural (chaqueta coral + mano piel rosada)."""
    arms: Dict[str, Image.Image] = {}

    # se_arm_far_fwd (f3): detras del torso (capa 2 < 7), pendulo suave adelante-derecha (+X)
    af_fwd = new_canvas()
    paint_grid(
        af_fwd,
        25,
        25,
        [
            "bbb##...",  # y=25 hombro
            "brcr#...",  # y=26
            "brcr#...",  # y=27
            "brcb#...",  # y=28
            "brccb#..",  # y=29
            "brcrb#..",  # y=30
            "brkrb#..",  # y=31
            "brrcb#..",  # y=32
            "brrcb##.",  # y=33
            ".brrcb#.",  # y=34
            ".brrkb#.",  # y=35
            ".brrcb#.",  # y=36
            "..brrb#.",  # y=37
            "..bbbb#.",  # y=38
            "..#ps=#.",  # y=39 mano piel rosada redondeada
            "..#pp<#",  # y=40
            "..#pps#",  # y=41
            "..#ss=#",  # y=42
            "...###.",  # y=43
        ],
    )
    arms["se_arm_far_fwd"] = af_fwd

    # se_arm_far_back (f1): retrasado detras del torso derecho (asoma 1-2px para profundidad)
    af_back = new_canvas()
    paint_grid(
        af_back,
        25,
        25,
        [
            "bbb##.",  # y=25
            "brcr#.",  # y=26
            "brcr#.",  # y=27
            "brrb#.",  # y=28
            "brrb#.",  # y=29
            "brrb#.",  # y=30
            "brbb#.",  # y=31
            "brrb#.",  # y=32
            ".bkrb#",  # y=33
            ".brrb#",  # y=34
            ".brbb#",  # y=35
            ".bbbb#",  # y=36
            ".#ps=#",  # y=37 mano piel rosada
            ".#pp<#",  # y=38
            ".#pps#",  # y=39
            ".#ss=#",  # y=40
            "..###.",  # y=41
        ],
    )
    arms["se_arm_far_back"] = af_back

    # se_arm_near_fwd (f1): pendulo suave adelante-derecha (+X), largo armonizado con idle
    an_fwd = new_canvas()
    paint_grid(
        an_fwd,
        10,
        25,
        [
            ".##cc#....",  # y=25 hombro
            "#rcck#....",  # y=26
            "#rcck#....",  # y=27
            "#rckc#....",  # y=28
            "#bccc#....",  # y=29
            ".#bckc#...",  # y=30
            ".#bkkc#...",  # y=31
            ".#brcr#...",  # y=32
            "..#bckr#..",  # y=33
            "..#brcr#..",  # y=34
            "..#brkr#..",  # y=35
            "...#brr#..",  # y=36
            "...#bcr#..",  # y=37
            "...#bcr#..",  # y=38
            "...#bbb#..",  # y=39
            "...#=pp=#.",  # y=40 mano piel rosada redondeada
            "...#sp<s#.",  # y=41
            "...#spps#.",  # y=42
            "...#=ss=#.",  # y=43
            "....###...",  # y=44
        ],
    )
    arms["se_arm_near_fwd"] = an_fwd

    # se_arm_near_back (f3): balanceo atras-izquierda, hombro suave unido al torso
    an_back = new_canvas()
    paint_grid(
        an_back,
        7,
        25,
        [
            "....#cc#",  # y=25 hombro unido
            "...#rcc#",  # y=26
            "...#rcc#",  # y=27
            "..#bccc#",  # y=28
            "..#bckc#",  # y=29
            "..#bkkc#",  # y=30
            ".#bckc#.",  # y=31
            ".#brcr#.",  # y=32
            ".#brrb#.",  # y=33
            "#bckr#..",  # y=34
            "#brrb#..",  # y=35
            "#bkrb#..",  # y=36
            "#brrb#..",  # y=37
            "#brrb#..",  # y=38
            "#bbbb#..",  # y=39
            "#=pp=#..",  # y=40 mano piel rosada redondeada
            "#sp<s#..",  # y=41
            "#spps#..",  # y=42
            "#=ss=#..",  # y=43
            ".###....",  # y=44
        ],
    )
    arms["se_arm_near_back"] = an_back

    return arms


def build_walk_legs() -> Dict[str, Image.Image]:
    """4 poses de pierna descubierta SE (piel rosada estricta: <, p, s, =, #).

    Alineacion exacta con recetas de tenis:
      f1 (step_a): se_shoe_far  (+2, +1) -> tobillo x=22..28, y=62
                   se_shoe_near (-2, -3) -> tobillo x=10..14, y=58
      f3 (step_b): se_shoe_far  (-2, -3) -> tobillo x=18..24, y=58
                   se_shoe_near (+2, +1) -> tobillo x=14..18, y=62
    """
    legs: Dict[str, Image.Image] = {}

    # se_leg_far_fwd (f1): muslo bajo falda x=20..26, y=45..47 -> tobillo x=22..27, y=62
    lf_fwd = new_canvas()
    paint_grid(
        lf_fwd,
        20,
        45,
        [
            "#=sppp=#..",  # y=45 (oculto tras falda)
            "#=sppp=#..",  # y=46 (oculto tras falda)
            "#=sppp=#..",  # y=47 (oculto tras falda)
            "#sspps=#..",  # y=48
            "#sps<s=#..",  # y=49
            "#sp<ps=#..",  # y=50
            ".#sppp=#..",  # y=51
            ".#sp<p=#..",  # y=52
            ".#spps=#..",  # y=53
            ".#spps=#..",  # y=54
            "..#spp=#..",  # y=55
            "..#spp=#..",  # y=56
            "..#spp=#..",  # y=57
            "..#spp=#..",  # y=58
            "..#spps#..",  # y=59
            "..#spps#..",  # y=60
            "..#sss=#..",  # y=61
            "..#sps=#..",  # y=62  (encaja con se_shoe_far +2,+1 en y=62..68, x=22..31)
            "..#sss=#..",  # y=63  (oculto tras shoe_far)
        ],
    )
    legs["se_leg_far_fwd"] = lf_fwd

    # se_leg_far_back (f3): muslo bajo falda x=20..26 -> rodilla atras y tobillo levantado x=19..24, y=58
    lf_back = new_canvas()
    paint_grid(
        lf_back,
        18,
        45,
        [
            "..#=sppp=#",  # y=45 (oculto tras falda)
            "..#=sppp=#",  # y=46 (oculto tras falda)
            "..#=sppp=#",  # y=47 (oculto tras falda)
            "..#sspps=#",  # y=48
            "..#sps<s=#",  # y=49
            "..#sp<ps=#",  # y=50
            "..#sppp=#.",  # y=51
            "..#sp<p=#.",  # y=52
            ".#spps=#..",  # y=53
            ".#spps=#..",  # y=54
            ".#spp=#...",  # y=55
            ".#sss=#...",  # y=56
            ".#sss=#...",  # y=57
            ".#sss=#...",  # y=58  (encaja con se_shoe_far -2,-3 en y=58..64, x=18..27)
            ".#sss=#...",  # y=59  (oculto tras shoe_far)
        ],
    )
    legs["se_leg_far_back"] = lf_back

    # se_leg_near_fwd (f3): muslo bajo falda x=13..20 -> tobillo x=14..18, y=62
    ln_fwd = new_canvas()
    paint_grid(
        ln_fwd,
        12,
        45,
        [
            ".#=spppp=#",  # y=45 (oculto tras falda)
            ".#=spppp=#",  # y=46 (oculto tras falda)
            ".#=spppp=#",  # y=47 (oculto tras falda)
            ".#ssppps=#",  # y=48
            ".#ssp<ps=#",  # y=49
            ".#sspps=#.",  # y=50
            ".#sspps=#.",  # y=51
            ".#sppps=#.",  # y=52
            ".#s<ps=#..",  # y=53
            "..#s<<=#..",  # y=54
            "..#pp<=#..",  # y=55
            "..#pps=#..",  # y=56
            "..#pps=#..",  # y=57
            "..#pps=#..",  # y=58
            "..#pps=#..",  # y=59
            "..#sps=#..",  # y=60
            "..#sss=#..",  # y=61
            "..#sps=#..",  # y=62  (encaja con se_shoe_near +2,+1 en y=62..71, x=12..19)
            "..#sss=#..",  # y=63  (oculto tras shoe_near)
        ],
    )
    legs["se_leg_near_fwd"] = ln_fwd

    # se_leg_near_back (f1): muslo bajo falda x=13..20 -> curva suave hacia tobillo levantado x=10..14, y=58
    ln_back = new_canvas()
    paint_grid(
        ln_back,
        9,
        45,
        [
            "....#=spppp=#",  # y=45 (oculto tras falda)
            "....#=spppp=#",  # y=46 (oculto tras falda)
            "....#=spppp=#",  # y=47 (oculto tras falda)
            "....#ssppps=#",  # y=48
            "....#ssp<p=#.",  # y=49
            "...#sspps=#..",  # y=50
            "...#sppps=#..",  # y=51
            "..#sp<ps=#...",  # y=52
            "..#s<<p=#....",  # y=53
            ".#spp<=#.....",  # y=54
            ".#spps=#.....",  # y=55
            ".#sps=#......",  # y=56
            ".#sss=#......",  # y=57
            ".#sps=#......",  # y=58  (encaja con se_shoe_near -2,-3 en y=58..67, x=8..15)
            ".#sss=#......",  # y=59  (oculto tras shoe_near)
        ],
    )
    legs["se_leg_near_back"] = ln_back

    return legs


def build_recipe() -> dict:
    se_frames = {
        "f0": [
            {"module": "shared/shadow_base.png", "dx": 0, "dy": 0, "flip_x": False, "alpha": 120},
            {"module": "mujer_base/se/se_arm_far_idle.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/se/se_leg_far_idle.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/se/se_shoe_far.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/se/se_leg_near_idle.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/se/se_shoe_near.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/se/se_torso.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/se/se_arm_near_idle.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/se/se_head_bald.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/se/se_hair.png", "dx": 0, "dy": 0, "flip_x": False},
        ],
        "f1": [
            {"module": "shared/shadow_base.png", "dx": 0, "dy": 0, "flip_x": False, "alpha": 120},
            {"module": "mujer_base/se/se_arm_far_back.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/se/se_leg_far_fwd.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/se/se_shoe_far.png", "dx": 2, "dy": 1, "flip_x": False},
            {"module": "mujer_base/se/se_leg_near_back.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/se/se_shoe_near.png", "dx": -2, "dy": -3, "flip_x": False},
            {"module": "mujer_base/se/se_torso.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/se/se_arm_near_fwd.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/se/se_head_bald.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/se/se_hair.png", "dx": 0, "dy": 0, "flip_x": False},
        ],
        "f2": [
            {"module": "shared/shadow_base.png", "dx": 0, "dy": 0, "flip_x": False, "alpha": 120},
            {"module": "mujer_base/se/se_arm_far_idle.png", "dx": 0, "dy": -1, "flip_x": False},
            {"module": "mujer_base/se/se_leg_far_idle.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/se/se_shoe_far.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/se/se_leg_near_idle.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/se/se_shoe_near.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/se/se_torso.png", "dx": 0, "dy": -1, "flip_x": False},
            {"module": "mujer_base/se/se_arm_near_idle.png", "dx": 0, "dy": -1, "flip_x": False},
            {"module": "mujer_base/se/se_head_bald.png", "dx": 0, "dy": -1, "flip_x": False},
            {"module": "mujer_base/se/se_hair.png", "dx": 0, "dy": -1, "flip_x": False},
        ],
        "f3": [
            {"module": "shared/shadow_base.png", "dx": 0, "dy": 0, "flip_x": False, "alpha": 120},
            {"module": "mujer_base/se/se_arm_far_fwd.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/se/se_leg_far_back.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/se/se_shoe_far.png", "dx": -2, "dy": -3, "flip_x": False},
            {"module": "mujer_base/se/se_leg_near_fwd.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/se/se_shoe_near.png", "dx": 2, "dy": 1, "flip_x": False},
            {"module": "mujer_base/se/se_torso.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/se/se_arm_near_back.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/se/se_head_bald.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "mujer_base/se/se_hair.png", "dx": 0, "dy": 0, "flip_x": False},
        ],
    }

    sw_frames = {
        fname: [
            {
                **layer,
                "dx": -layer["dx"],
                "flip_x": True,
            }
            for layer in layers
        ]
        for fname, layers in se_frames.items()
    }

    return {
        "character": "mujer_base",
        "source_ref": "gen2_hijo2_base/mujer_hijo2_base_40x72.png",
        "palette": "fase0_base/slacker_u_paleta_42.hex",
        "canvas": [W, H],
        "anchor": [ANCHOR[0], ANCHOR[1]],
        "z_order": [
            "shadow",
            "arm_far",
            "leg_far",
            "shoe_far",
            "leg_near",
            "shoe_near",
            "torso",
            "arm_near",
            "head_bald",
            "hair",
        ],
        "frames": {
            "SE": se_frames,
            "SW": sw_frames,
        },
        "animations": {
            "idle": ["f0"],
            "walk": ["f1", "f2", "f3", "f2"],
            "step_ms": 110,
        },
    }


def main() -> None:
    ref = Image.open(BASE_REF).convert("RGBA")
    assert ref.size == (W, H)

    shadow_path = SHARED_DIR / "shadow_base.png"
    assert shadow_path.is_file(), f"Falta sombra compartida: {shadow_path}"
    validate_module(Image.open(shadow_path).convert("RGBA"), "shadow_base.png")

    base_mods = build_base_modules(ref)
    for name, im in base_mods.items():
        save_module(im, MOD_SE_DIR / f"{name}.png")

    walk_arms = build_walk_arms()
    for name, im in walk_arms.items():
        save_module(im, MOD_SE_DIR / f"{name}.png")

    walk_legs = build_walk_legs()
    for name, im in walk_legs.items():
        save_module(im, MOD_SE_DIR / f"{name}.png")

    recipe = build_recipe()
    RECIPE_PATH.parent.mkdir(parents=True, exist_ok=True)
    RECIPE_PATH.write_text(json.dumps(recipe, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    total = len(base_mods) + len(walk_arms) + len(walk_legs)
    print(f"Generados {total} modulos SE de mujer_base (RGBA 40x72, paleta 42, alfa binario).")
    print(f"Receta escrita en: {RECIPE_PATH}")


if __name__ == "__main__":
    main()
