#!/usr/bin/env python3
"""Generador modular nativo (40x72, paleta oficial 42 colores) para Hombre BASE (GEN 2 HIJO 2).

Produce:
  - modules/shared/shadow_base.png
  - modules/hombre_base/se/*.png (17 modulos originales SE)
  - recipes/hombre_base_se_sw.json (recetas f0..f3 SE y espejo SW)

Reglas:
  - Alfa estrictamente binario {0, 255} en todos los PNG fuente.
  - Cero colores fuera de slacker_u_paleta_42.hex.
  - Descomposicion 1:1 de f0 para reconstruccion exacta (0 px diff vs HIJO 2).
  - Poses de caminata dibujadas nativamente pixel a pixel (cero downscale).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

from PIL import Image

W, H = 40, 72
ANCHOR = (20, 68)

ROOT = Path(__file__).resolve().parent.parent
BASE_REF = ROOT / "gen2_hijo2_base" / "hombre_hijo2_base_40x72.png"
PALETTE_HEX_FILE = ROOT / "fase0_base" / "slacker_u_paleta_42.hex"
OUT_ROOT = ROOT / "modular_v1"
SHARED_DIR = OUT_ROOT / "modules" / "shared"
MOD_SE_DIR = OUT_ROOT / "modules" / "hombre_base" / "se"
RECIPE_PATH = OUT_ROOT / "recipes" / "hombre_base_se_sw.json"

RGB = Tuple[int, int, int]
RGBA = Tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)

# Tokens de paleta oficial usada por Hombre HIJO 2
TOK: Dict[str, RGB] = {
    "#": (16, 18, 28),     # #10121C outline principal
    "@": (44, 30, 49),     # #2C1E31 sombra profunda / denim / sombra piso
    "%": (77, 53, 51),     # #4D3533 sombra cabello
    "&": (110, 76, 48),    # #6E4C30 base cabello
    "=": (148, 73, 58),    # #94493A acento cabello / boca
    "+": (162, 109, 63),   # #A26D3F luz cabello / sombra piel calida
    "o": (206, 146, 72),   # #CE9248 oclusion piel calida
    ":": (218, 177, 99),   # #DAB163 sombra piel calida / nariz
    "*": (232, 210, 130),  # #E8D282 base piel calida
    ";": (30, 64, 68),     # #1E4044 sombra profunda chamarra
    "-": (0, 101, 84),     # #006554 sombra media chamarra
    "~": (38, 133, 76),    # #26854C verde base chamarra
    "g": (90, 181, 82),    # #5AB552 brillo puntual chamarra (opcional)
    ">": (62, 59, 101),    # #3E3B65 denim oscuro
    "^": (94, 91, 140),    # #5E5B8C denim medio / sombra tenis
    "v": (140, 120, 165),  # #8C78A5 sombra lavanda tenis / camiseta
    "X": (56, 89, 179),    # #3859B3 denim azul luz
    "!": (176, 167, 184),  # #B0A7B8 gris tenis
    "x": (222, 206, 237),  # #DECEED blanco lavanda tenis / camiseta
    "<": (246, 232, 224),  # #F6E8E0 blanco calido camiseta / piel luz
    "O": (255, 255, 255),  # #FFFFFF blanco puro esclerotica / camiseta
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


def copy_px(dst: Image.Image, src: Image.Image, x: int, y: int) -> None:
    if 0 <= x < W and 0 <= y < H:
        p = src.getpixel((x, y))
        if p[3] == 255:
            dst.putpixel((x, y), p)


def copy_pixels(dst: Image.Image, src: Image.Image, coords: Iterable[Tuple[int, int]]) -> None:
    for x, y in coords:
        copy_px(dst, src, x, y)


def paint_grid(im: Image.Image, x0: int, y0: int, rows: List[str]) -> None:
    """Pinta una rejilla de tokens ASCII sobre im; '.' deja intacto."""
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
                assert (r, g, b) in OFFICIAL_PAL, f"{name}: color fuera de paleta {(r,g,b)} en ({x},{y})"
                opaque += 1
    assert opaque > 0, f"{name}: modulo vacio"


def save_module(im: Image.Image, path: Path) -> None:
    validate_module(im, path.name)
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


def build_shadow() -> Image.Image:
    """Elipse limpia bajo ancla (20, 68), color oficial #2C1E31, sin contorno negro."""
    im = new_canvas()
    # cx=20, cy=67.5, rx=9.2, ry=3.0 (cubre x=11..29, y=65..70)
    cx, cy = 20.0, 67.5
    rx, ry = 9.0, 2.8
    for y in range(64, 72):
        for x in range(9, 32):
            nx = (x + 0.5 - cx) / rx
            ny = (y + 0.5 - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                set_tok(im, x, y, "@")
    return im


def assign_f0_partition(ref: Image.Image) -> Dict[Tuple[int, int], str]:
    """Asigna cada pixel opaco de hombre_hijo2_base_40x72.png a exactamente 1 capa base.

    Capas validas:
      hair, head_bald, torso, arm_far_idle, arm_near_idle,
      leg_far_idle, leg_near_idle, shoe_far, shoe_near
    """
    owner: Dict[Tuple[int, int], str] = {}

    for y in range(H):
        for x in range(W):
            if ref.getpixel((x, y))[3] != 255:
                continue

            layer: Optional[str] = None

            # 1. Cabeza y cabello (y=3..23)
            if y <= 13:
                layer = "hair"
            elif y == 14:
                layer = "head_bald" if x == 23 else "hair"
            elif y == 15:
                layer = "head_bald" if x in (21, 22) else "hair"
            elif y == 16:
                if x in (13, 14, 15, 17, 26, 27):
                    layer = "hair"
                else:
                    layer = "head_bald"
            elif y == 17:
                if x in (14, 15, 17, 27):
                    layer = "hair"
                else:
                    layer = "head_bald"
            elif y == 18:
                if x in (15, 16, 17):
                    layer = "hair"
                else:
                    layer = "head_bald"
            elif y == 19:
                layer = "hair" if x in (15, 16, 17) else "head_bald"
            elif y == 20:
                layer = "torso" if x <= 17 else "head_bald"
            elif y == 21:
                layer = "head_bald" if 18 <= x <= 23 else "torso"
            elif y == 22:
                layer = "head_bald" if 18 <= x <= 22 else "torso"
            elif y == 23:
                layer = "head_bald" if 19 <= x <= 23 else "torso"

            # 2. Torso y brazos (y=24..47)
            elif 24 <= y <= 40:
                if y == 24:
                    if x <= 13:
                        layer = "arm_near_idle"
                    elif x >= 27:
                        layer = "arm_far_idle"
                    else:
                        layer = "torso"
                elif y == 25:
                    if x <= 13:
                        layer = "arm_near_idle"
                    elif x >= 27:
                        layer = "arm_far_idle"
                    else:
                        layer = "torso"
                elif y == 26:
                    if x <= 13:
                        layer = "arm_near_idle"
                    elif x >= 27:
                        layer = "arm_far_idle"
                    else:
                        layer = "torso"
                elif y == 27:
                    if x <= 13:
                        layer = "arm_near_idle"
                    elif x >= 27:
                        layer = "arm_far_idle"
                    else:
                        layer = "torso"
                elif 28 <= y <= 32:
                    if x <= 12:
                        layer = "arm_near_idle"
                    elif x >= 27:
                        layer = "arm_far_idle"
                    else:
                        layer = "torso"
                elif 33 <= y <= 39:
                    if x <= 12:
                        layer = "arm_near_idle"
                    elif x >= 27:
                        layer = "arm_far_idle"
                    else:
                        layer = "torso"
                else:  # y == 40
                    if x <= 12:
                        layer = "arm_near_idle"
                    elif x >= 27:
                        layer = "arm_far_idle"
                    else:
                        layer = "torso"

            elif y == 41:
                if x <= 12:
                    layer = "arm_near_idle"
                elif 13 <= x <= 19:
                    layer = "torso"
                elif 20 <= x <= 21:
                    layer = "leg_near_idle"
                elif 22 <= x <= 25:
                    layer = "leg_far_idle"
                elif x == 26:
                    layer = "torso"
                else:
                    layer = "arm_far_idle"

            elif y == 42:
                if x <= 13:
                    layer = "arm_near_idle"
                elif 14 <= x <= 20:
                    layer = "leg_near_idle"
                elif 21 <= x <= 26:
                    layer = "leg_far_idle"
                else:
                    layer = "arm_far_idle"

            elif 43 <= y <= 45:
                if x <= 14:
                    layer = "arm_near_idle"
                elif 15 <= x <= 20:
                    layer = "leg_near_idle"
                elif 21 <= x <= 26:
                    layer = "leg_far_idle"
                else:
                    layer = "arm_far_idle"

            elif y == 46:
                if x <= 13:
                    layer = "arm_near_idle"
                elif 14 <= x <= 20:
                    layer = "leg_near_idle"
                elif 21 <= x <= 26:
                    layer = "leg_far_idle"
                else:
                    layer = "arm_far_idle"

            elif y == 47:
                if x <= 13:
                    layer = "arm_near_idle"
                elif 14 <= x <= 20:
                    layer = "leg_near_idle"
                else:
                    layer = "leg_far_idle"

            # 3. Piernas y tenis (y=48..70)
            elif 48 <= y <= 61:
                layer = "leg_near_idle" if x <= 20 else "leg_far_idle"
            elif y == 62:
                if x <= 19:
                    layer = "leg_near_idle"
                elif x <= 24:
                    layer = "leg_far_idle"
                else:
                    layer = "shoe_far"
            elif y == 63:
                if x <= 19:
                    layer = "leg_near_idle"
                elif x <= 21:
                    layer = "leg_far_idle"
                else:
                    layer = "shoe_far"
            elif y == 64:
                if x <= 19:
                    layer = "leg_near_idle"
                elif x <= 21:
                    layer = "leg_far_idle"
                else:
                    layer = "shoe_far"
            elif y == 65:
                layer = "shoe_near" if x <= 19 else "shoe_far"
            else:  # y >= 66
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

    # --- Completar partes ocultas de cada modulo base (invisibles en f0 por Z-order) ---

    # 1. se_head_bald: cabeza pelona 100% completa y redondeada (coronilla y=6, sin mollera sumida ni mancha frontal)
    #    Solo rellena pixeles cubiertos por se_hair en f0 -> garantiza 0 px diff al ensamblar.
    skull_bg = new_canvas()
    # x=14..27, y=6..19
    paint_grid(
        skull_bg,
        14,
        6,
        [
            "....######....",  # y=6  coronilla alta redondeada
            "..##<<****##..",  # y=7  luz superior izquierda
            ".#<<<******#..",  # y=8  domo suave sin hundimiento
            ".#<<********#.",  # y=9  frente superior derecha llena
            "#<<*********:#",  # y=10
            "#<**********o#",  # y=11
            "#***********o#",  # y=12 frente uniforme (sin mancha vertical)
            "#o**********o#",  # y=13
            "#o*********:o#",  # y=14 sien derecha/izquierda
            "#o*********:o#",  # y=15
            ".#o********:o#",  # y=16 cierra contorno tras ojo derecho (x=26..27)
            ".#o*********:#",  # y=17 une oreja (x=16) con mejilla y sien derecha
            "..#o******o#..",  # y=18 cierra mandibula izquierda
            "...#o*o**o#...",  # y=19 une contorno inferior mandibula (tapado por se_hair x=15..17)
        ],
    )
    hair = mods["se_hair"]
    head = mods["se_head_bald"]
    for y in range(6, 20):
        for x in range(13, 28):
            if head.getpixel((x, y))[3] == 0 and hair.getpixel((x, y))[3] == 255:
                p = skull_bg.getpixel((x, y))
                if p[3] == 255:
                    head.putpixel((x, y), p)
    # Cierre limpio de sien derecha detras del ojo (x=26..27), todo cubierto por se_hair en f0
    if head.getpixel((26, 16))[3] == 0 and hair.getpixel((26, 16))[3] == 255:
        set_tok(head, 26, 16, ":")
    if head.getpixel((27, 16))[3] == 0 and hair.getpixel((27, 16))[3] == 255:
        set_tok(head, 27, 16, "#")
    if head.getpixel((27, 17))[3] == 0 and hair.getpixel((27, 17))[3] == 255:
        set_tok(head, 27, 17, "#")
    # Pequeña sombra interna de cuello hacia arriba bajo se_head_bald no hace falta; ya esta en f0.

    # 2. se_torso: cerrar bordes laterales y hombro izquierdo/derecho ocultos tras brazos
    #    para que NUNCA queden huecos cuando los brazos oscilan en f1 y f3.
    torso = mods["se_torso"]
    # Columna oculta detras de se_arm_near_idle (x=12..13, y=24..40)
    for y in range(24, 41):
        # Si ya tiene pixel de torso, dejarlo intacto (preserva f0 exacto!)
        if torso.getpixel((13, y))[3] == 0:
            set_tok(torso, 13, y, "~" if y < 38 else "-")
        if torso.getpixel((12, y))[3] == 0:
            set_tok(torso, 12, y, "#" if y >= 26 else ";")
    # Costura superior detras de hombro cercano (y=24..26, x=13)
    # Borde derecho de se_torso (x<=26): se_arm_far va DETRAS de se_torso (capa 2 < capa 7),
    # por lo que se_torso NO debe pintar x=27..28 o taparia el brazo lejano en f0/f1/f3.
    # Relleno detras del cuello (y=21..23, x=18..23) -> invisible en f0 pero protege bob
    for y in range(21, 24):
        for x in range(18, 24):
            if torso.getpixel((x, y))[3] == 0:
                set_tok(torso, x, y, "<" if (y == 23 and 20 <= x <= 22) else ";")

    # 3. se_arm_far_idle: anclaje hombro detras del torso (x=25..27, y=24..29)
    af = mods["se_arm_far_idle"]
    for y in range(24, 30):
        for x in (25, 26):
            if af.getpixel((x, y))[3] == 0:
                set_tok(af, x, y, "-" if x == 26 else ";")

    # 4. se_arm_near_idle: redondear hombro oculto sobre el torso
    #    (Cuidado: se_arm_near se dibuja ENCIMA de se_torso, asi que NO anadir pixeles que tapen torso en f0!)
    #    La silueta de se_arm_near_idle ya encaja exacto en x=8..13, y=24..47.

    # 5. Cintura oculta de piernas (y=40, invisible detras de se_torso en f0/f1/f3, evita hueco en f2 bob -1!)
    leg_n = mods["se_leg_near_idle"]
    leg_f = mods["se_leg_far_idle"]
    for x in range(14, 21):
        if leg_n.getpixel((x, 40))[3] == 0:
            set_tok(leg_n, x, 40, "#" if x == 14 else ">")
        if leg_n.getpixel((x, 41))[3] == 0:
            set_tok(leg_n, x, 41, "#" if x == 14 else ">")
    for x in range(21, 27):
        if leg_f.getpixel((x, 40))[3] == 0:
            set_tok(leg_f, x, 40, "#" if x == 26 else ">")
        if leg_f.getpixel((x, 41))[3] == 0:
            set_tok(leg_f, x, 41, "#" if x == 26 else ">")

    # 6. Puente tobillo oculto dentro de zapatos (invisible en f0 por Z-order: shoe se dibuja encima de leg)
    #    Garantiza union limpia incluso si el zapato oscila 1 px mas.
    for x in range(11, 17):
        if leg_n.getpixel((x, 65))[3] == 0:
            set_tok(leg_n, x, 65, "#" if x in (11, 16) else ">")
    for x in range(21, 26):
        if leg_f.getpixel((x, 63))[3] == 0:
            set_tok(leg_f, x, 63, "#" if x == 21 else ">")
        if leg_f.getpixel((x, 64))[3] == 0:
            set_tok(leg_f, x, 64, "#" if x == 21 else ">")

    # 7. Refuerzo de contorno oculto en cadera/mano para f2 (bob -1):
    #    - En f0 queda 100% tapado por arm_near_idle (capa 8) o es el mismo '#' (arm_far_idle y=46 x=27).
    #    - En f2 elimina el hueco de 1px en (14,45) y cierra el contorno de la pierna derecha en (27,46).
    for hx, hy in ((14, 45), (13, 46), (13, 47)):
        if leg_n.getpixel((hx, hy))[3] == 0:
            set_tok(leg_n, hx, hy, "#")
    if leg_f.getpixel((27, 46))[3] == 0:
        set_tok(leg_f, 27, 46, "#")

    return mods


def build_walk_arms() -> Dict[str, Image.Image]:
    """Dibuja nativamente las 4 poses de brazo para caminata SE en pendulo natural.

    Evita quiebres de 90 grados ("manita de T-Rex"):
      - Largo completo (~21-23 px), similar a idle (22-23 px).
      - Balanceo suave en diagonal (~15-20 deg) desde el hombro.
      - Mano relajada abajo, solo 1-2 px mas arriba que idle.
    """
    arms: Dict[str, Image.Image] = {}

    # se_arm_far_fwd (f3): detras del torso (capa 2 < 7); pendulo suave hacia adelante-derecha (+X), largo completo
    af_fwd = new_canvas()
    paint_grid(
        af_fwd,
        25,
        24,
        [
            ";;;;#...",  # y=24 hombro
            "-~-~;#..",  # y=25
            "-~~-;#..",  # y=26
            "-~~-;#..",  # y=27
            "-~~;;#..",  # y=28
            "-~~~;;#.",  # y=29 diagonal suave hacia +X (sin quiebre 90 deg)
            "-~~~;;#.",  # y=30
            "-~;;~;#.",  # y=31
            "-~;;~~;#",  # y=32
            "-~;;~~;#",  # y=33
            "-~;;;~;#",  # y=34
            "-~;;;~;#",  # y=35
            "-~;;~~;#",  # y=36
            "-~;;~~;#",  # y=37
            ".#;;~~;#",  # y=38
            ".##;~~;#",  # y=39
            "..#oo++#",  # y=40 mano relajada a largo natural
            "..#o:++#",  # y=41
            "..#+::+#",  # y=42
            "..#++++#",  # y=43
            "...####.",  # y=44
        ],
    )
    # Cerrar contorno '#' en el borde derecho del torso en (26,38..39) y (27,39) para cero hueco en f3
    set_tok(af_fwd, 26, 38, ";")
    set_tok(af_fwd, 26, 39, "#")
    set_tok(af_fwd, 27, 39, "#")
    arms["se_arm_far_fwd"] = af_fwd

    # se_arm_far_back (f1): hombro anclado en x=25..29, y=24..28; largo natural hasta y=43, retrasado tras torso
    af_back = new_canvas()
    paint_grid(
        af_back,
        25,
        24,
        [
            ";;;;##",  # y=24
            "-~-~;#",  # y=25
            "-~~-;#",  # y=26
            "-~~;;#",  # y=27
            "-~;;;#",  # y=28
            "-~;;-#",  # y=29
            "-~;-;#",  # y=30
            "-~;-;#",  # y=31
            "-~;;-#",  # y=32
            "-~;;;#",  # y=33
            "-~;;;#",  # y=34
            "-;;;-#",  # y=35
            "-;;;;#",  # y=36
            "-~;;-#",  # y=37
            "-;;;;#",  # y=38
            "#oo++#",  # y=39
            "#o:++#",  # y=40
            "#+:++#",  # y=41
            "#++++#",  # y=42
            ".####.",  # y=43
        ],
    )
    arms["se_arm_far_back"] = af_back

    # se_arm_near_fwd (f1): pendulo suave hacia adelante-derecha (+X), ancho 4-5px y largo completo (y=24..46)
    an_fwd = new_canvas()
    paint_grid(
        an_fwd,
        9,
        24,
        [
            ".##~~~#...",  # y=24 hombro (x=10..14)
            "#;~~~~;#..",  # y=25
            "#;~~~~;#..",  # y=26
            "#;~~~~;#..",  # y=27
            "#;~~~~;#..",  # y=28
            "#;~~~~;#..",  # y=29 diagonal suave (sin panza ni codo 90 deg)
            "#;~~~~;#..",  # y=30
            ".#;~~~~;#.",  # y=31
            ".#;~~~~;#.",  # y=32
            ".#;~~~~;#.",  # y=33
            "..#;~~~;#.",  # y=34
            "..#;~~~;#.",  # y=35
            "..#;~~~~;#",  # y=36
            "...#;~~~;#",  # y=37
            "...#;~~~;#",  # y=38
            "...#;;~~;#",  # y=39
            "...#;~~~;#",  # y=40
            "...#+o+++#",  # y=41 mano relajada a largo natural (y=41..46)
            "...#+**+o#",  # y=42
            "...#+**+o#",  # y=43
            "...#+o:++#",  # y=44
            "....#+++#.",  # y=45
            ".....###..",  # y=46
        ],
    )
    arms["se_arm_near_fwd"] = an_fwd

    # se_arm_near_back (f3): hombro pegado al torso (x=9..14), balanceo atras-izquierda recto y natural (sin codo al frente)
    an_back = new_canvas()
    paint_grid(
        an_back,
        6,
        24,
        [
            "...##;~~~#",  # y=24
            "..##;~~~~#",  # y=25
            "..#;~~~~;#",  # y=26
            ".#;~~~~;##",  # y=27
            ".#;~~~~;#.",  # y=28
            ".#;~~~;;#.",  # y=29
            "#;~~~~;##.",  # y=30
            "#;~~~;;#..",  # y=31
            "#;~~~;;#..",  # y=32
            "#;~~~;#...",  # y=33
            "#;~~~;#...",  # y=34
            "#;~~;;#...",  # y=35
            "#;~~;;#...",  # y=36
            "#;;~;#....",  # y=37
            "#;~~;#....",  # y=38
            "#;;;;#....",  # y=39
            "#+o+++#...",  # y=40
            "#+**+o#...",  # y=41
            "#+**+o#...",  # y=42
            "#+o:++#...",  # y=43
            ".#+++#....",  # y=44
            "..###.....",  # y=45
        ],
    )
    arms["se_arm_near_back"] = an_back

    return arms


def build_walk_legs() -> Dict[str, Image.Image]:
    """Dibuja nativamente las 4 poses de pierna para caminata SE.

    Cadera fija en (0, 0). Los tobillos coinciden con las recetas de zapatos:
      f1 (step_a): shoe_far (+2, +1), shoe_near (-2, -1)
      f3 (step_b): shoe_far (-2, -1), shoe_near (+2, +1)
    """
    legs: Dict[str, Image.Image] = {}

    # se_leg_far_fwd (f1): cadera x=21..26, y=40..47 -> tobillo en (+2, +1) => x=22..28, y=62..65
    lf_fwd = new_canvas()
    paint_grid(
        lf_fwd,
        20,
        40,
        [
            ".>>>>>##..",  # y=40 (cintura oculta)
            ".>>>>>##..",  # y=41
            ".>^X>>^#..",  # y=42
            ".^^^X^>#..",  # y=43
            ".>>^X^^#..",  # y=44
            ".>>XXX^#..",  # y=45
            ".>>XXX^#..",  # y=46
            ".>^XXX^#..",  # y=47
            ".@>>XX^#..",  # y=48
            ".@>>XX^#..",  # y=49
            "..@>>XX^#.",  # y=50
            "..@>>XX^#.",  # y=51
            "..@>>XX>#.",  # y=52
            "..@>>X^>#.",  # y=53
            "...@>>>>@#",  # y=54
            "...@>>>>@#",  # y=55
            "...#>>>>>#",  # y=56
            "...#>>>>@#",  # y=57
            "...#@>>>>#",  # y=58
            "...@>>^>@#",  # y=59
            "...#>>>>@#",  # y=60
            "...#@>>>>#",  # y=61
            "...#>>>>>#",  # y=62
            "...#>>>>>#",  # y=63  (encaja con shoe_far +2,+1 en y=63..68, x=24..33)
            "...#>>>>>#",  # y=64
            "...#>>>>>#",  # y=65
        ],
    )
    legs["se_leg_far_fwd"] = lf_fwd

    # se_leg_far_back (f3): cadera fija x=21..26, y=40..47; rodilla flexionada y tobillo levantado
    # para encajar con se_shoe_far en (-2, -3) => shoe en x=19..29, y=59..64 (Z = +2 px sobre piso)
    lf_back = new_canvas()
    paint_grid(
        lf_back,
        18,
        40,
        [
            "...>>>>>##",  # y=40 (cintura oculta)
            "...>>>>>##",  # y=41
            "...>^X>>^#",  # y=42
            "...^^^X^>#",  # y=43
            "...>>^X^^#",  # y=44
            "...>>XXX^#",  # y=45
            "...>>XXX^#",  # y=46
            "...>^XXX^#",  # y=47
            "...@>>XX^#",  # y=48
            "...@>>XX>#",  # y=49
            "..#@>>XX>#",  # y=50 ligera flexion de rodilla adelante
            "..#@>>X^>#",  # y=51
            "..#@>>>>>#",  # y=52
            "..#>>>>@##",  # y=53
            ".#@>>>>#..",  # y=54
            ".#@>>>>#..",  # y=55
            ".#>>>>>@..",  # y=56
            ".#@>>>>#..",  # y=57
            ".#>>>>>#..",  # y=58  (tobillo x=19..24)
            ".#>>>>>#..",  # y=59  (encaja con shoe_far -2,-3 en y=59..64, x=19..29)
            ".#>>>>>#..",  # y=60  (oculto tras shoe_far)
            ".#>>>>>#..",  # y=61  (oculto tras shoe_far)
        ],
    )
    legs["se_leg_far_back"] = lf_back

    # se_leg_near_fwd (f3): puente cadera x=14..21, y=40..47 -> tobillo en (+2, +1) => x=12..19, y=64..66
    ln_fwd = new_canvas()
    paint_grid(
        ln_fwd,
        12,
        40,
        [
            "..#>>>>>>>",  # y=40 (cintura oculta)
            "..#>>>>>>>",  # y=41
            "..#>>>>>@^",  # y=42
            "..#>>^^^^X",  # y=43
            "..#>^XX^^@",  # y=44
            "..#>XXXX>@",  # y=45
            "..#>XXXX>@",  # y=46
            "..#>XXXX>@",  # y=47
            "..#>>XXX^@",  # y=48
            "..#>^XXX>#",  # y=49
            "..#>^XXX@#",  # y=50
            "..#>>XXX@#",  # y=51
            "..#>>XXX@#",  # y=52
            "..#@>^XX>#",  # y=53
            "..#>>>X>>#",  # y=54
            "..#>>>>>@#",  # y=55
            "..#@>>>>@#",  # y=56
            "..#@>>>^@#",  # y=57
            "..#@>>>^@#",  # y=58
            ".#@>X^>@#.",  # y=59
            ".#@>^X>#..",  # y=60
            ".#@>>X>#..",  # y=61
            ".#@>^^>>#.",  # y=62
            ".#@>>>>>#.",  # y=63
            "#>>^v^^#..",  # y=64 -> wait shift right (+2)
        ],
    )
    # Reemplazar se_leg_near_fwd con progresion diagonal limpia hacia (+2, +1)
    ln_fwd = new_canvas()
    paint_grid(
        ln_fwd,
        12,
        40,
        [
            "..#>>>>>>>",  # y=40 (cintura oculta)
            "..#>>>>>>>",  # y=41
            "..#>>>>>@^",  # y=42
            "..#>>^^^^X",  # y=43
            "..#>^XX^^@",  # y=44
            "..#>XXXX>@",  # y=45
            "..#>XXXX>@",  # y=46
            "..#>XXXX>@",  # y=47
            "..#>>XXX^@",  # y=48
            "..#>^XXX>#",  # y=49
            "..#>^XXX@#",  # y=50
            "..#>>XXX@#",  # y=51
            "..#>>XXX@#",  # y=52
            "..#@>^XX>#",  # y=53
            "..#>>>X>>#",  # y=54
            "..#>>>>>@#",  # y=55
            "..#@>>>>@#",  # y=56
            "..#@>>>^@#",  # y=57
            "..#@>>>^@#",  # y=58
            ".#@>X^>>#.",  # y=59
            ".#@>^X>>#.",  # y=60
            ".#@>>X>>#.",  # y=61
            "#@>>^^>>#.",  # y=62
            "#@>>>>>#..",  # y=63
            "#>>^v^^#..",  # y=64
            "#>>>>>>#..",  # y=65 (bajo shoe_near en +2,+1: x=12..19, y=66..71)
        ],
    )
    # Ajuste real del tobillo para x=12..19 (sin sobresalir por la izquierda, y centrado sobre shoe_near +2,+1)
    ln_fwd = new_canvas()
    paint_grid(
        ln_fwd,
        12,
        40,
        [
            "..#>>>>>>>",  # y=40 (cintura oculta)
            "..#>>>>>>>",  # y=41
            "..#>>>>>@^",  # y=42
            "..#>>^^^^X",  # y=43
            "..#>^XX^^@",  # y=44
            "..#>XXXX>@",  # y=45
            "..#>XXXX>@",  # y=46
            "..#>XXXX>@",  # y=47
            "..#>>XXX^@",  # y=48
            "..#>^XXX>#",  # y=49
            "..#>^XXX@#",  # y=50
            "..#>>XXX@#",  # y=51
            "..#>>XXX@#",  # y=52
            "..#@>^XX>#",  # y=53
            "..#>>>X>>#",  # y=54
            "..#>>>>>@#",  # y=55
            "..#@>>>>@#",  # y=56
            "..#@>>>^@#",  # y=57
            "..#@>>>^@#",  # y=58
            "..#@>X^>#.",  # y=59
            "..#@>^X>#.",  # y=60
            "..#@>>X>#.",  # y=61
            "..#>^^>>#.",  # y=62
            ".#@>>>>>#.",  # y=63
            ".#>>>>>>#.",  # y=64
            "#>>^v^^#..",  # y=65 -> centrar en x=12..19
        ],
    )
    # Version final limpia: muslo x=14..20, espinilla desciende hacia x=12..19, y=65
    ln_fwd = new_canvas()
    paint_grid(
        ln_fwd,
        12,
        40,
        [
            "..#>>>>>>>",  # y=40 (cintura oculta)
            "..#>>>>>>>",  # y=41
            "..#>>>>>@^",  # y=42
            "..#>>^^^^X",  # y=43
            "..#>^XX^^@",  # y=44
            "..#>XXXX>@",  # y=45
            "..#>XXXX>@",  # y=46
            "..#>XXXX>@",  # y=47
            "..#>>XXX^@",  # y=48
            "..#>^XXX>#",  # y=49
            "..#>^XXX@#",  # y=50
            "..#>>XXX@#",  # y=51
            "..#>>XXX@#",  # y=52
            "..#@>^XX>#",  # y=53
            "..#>>>X>>#",  # y=54
            "..#>>>>>@#",  # y=55
            "..#@>>>>@#",  # y=56
            "..#@>>>^@#",  # y=57
            "..#@>>>^@#",  # y=58
            "..#@>X^>>#",  # y=59
            "..#@>^X>>#",  # y=60
            "..#@>>X>>#",  # y=61
            "..#>^^>>>#",  # y=62
            "..#>>>>>>#",  # y=63
            "..#>>>>>>#",  # y=64
            "#>>^v^^#..",  # y=65 -> usar x=12..19 exactamente
        ],
    )
    # Limpiar fila 65 para alinear exacto sobre shoe_near (+2, +1): shoe_near ocupa x=12..19, y=66..71
    ln_fwd_rows = [
        "..#>>>>>>>",  # y=40
        "..#>>>>>>>",  # y=41
        "..#>>>>>@^",  # y=42
        "..#>>^^^^X",  # y=43
        "..#>^XX^^@",  # y=44
        "..#>XXXX>@",  # y=45
        "..#>XXXX>@",  # y=46
        "..#>XXXX>@",  # y=47
        "..#>>XXX^@",  # y=48
        "..#>^XXX>#",  # y=49
        "..#>^XXX@#",  # y=50
        "..#>>XXX@#",  # y=51
        "..#>>XXX@#",  # y=52
        "..#@>^XX>#",  # y=53
        "..#>>>X>>#",  # y=54
        "..#>>>>>@#",  # y=55
        "..#@>>>>@#",  # y=56
        "..#@>>>^@#",  # y=57
        "..#@>>>^@#",  # y=58
        "..#@>X^>>#",  # y=59
        "..#@>^X>>#",  # y=60
        "..#@>>X>>#",  # y=61
        "..#>^^>>>#",  # y=62
        "..#>>>>>>#",  # y=63
        "..#>>>>>>#",  # y=64
        "..#>>^v^##",  # y=65 -> x=14..21? No, x0=12 -> 2+12=14..21!
    ]
    # Ojo! x0=12: shoe_near idle es x=10..17 -> con dx=+2 pasa a x=12..19!
    # Entonces la columna 0..7 en x0=12 ES x=12..19.
    ln_fwd = new_canvas()
    paint_grid(
        ln_fwd,
        12,
        40,
        [
            "..#>>>>>>>",  # y=40 (x=14..21)
            "..#>>>>>>>",  # y=41
            "..#>>>>>@^",  # y=42
            "..#>>^^^^X",  # y=43
            "..#>^XX^^@",  # y=44
            "..#>XXXX>@",  # y=45
            "..#>XXXX>@",  # y=46
            "..#>XXXX>@",  # y=47
            "..#>>XXX^@",  # y=48
            "..#>^XXX>#",  # y=49
            "..#>^XXX@#",  # y=50
            ".#>>XXX^@#",  # y=51
            ".#>>XXX>@#",  # y=52
            ".#@>^XX>>#",  # y=53
            ".#>>>X>>@#",  # y=54
            ".#>>>>>@##",  # y=55
            ".#@>>>>#..",  # y=56
            ".#@>>>^#..",  # y=57
            ".#@>>>^#..",  # y=58
            ".#@>X^>#..",  # y=59
            ".#@>^X>#..",  # y=60
            ".#@>>X>#..",  # y=61
            ".#>^^>>#..",  # y=62
            "#>>>>>>#..",  # y=63  (x=12..19)
            "#>>>>>>#..",  # y=64  (x=12..19)
            "#>>^v^^#..",  # y=65  (x=12..19 -> encaja exacto con shoe_near +2,+1 en y=66..71, x=12..19!)
        ],
    )
    legs["se_leg_near_fwd"] = ln_fwd

    # se_leg_near_back (f1): puente cadera x=14..21, y=40..47; rodilla flexionada y tobillo levantado
    # para encajar con se_shoe_near en (-2, -3) => shoe en x=8..15, y=62..67 (Z = +2 px sobre piso)
    ln_back = new_canvas()
    paint_grid(
        ln_back,
        8,
        40,
        [
            "......#>>>>>>>",  # y=40 (x=14..21)
            "......#>>>>>>>",  # y=41
            "......#>>>>>@^",  # y=42
            "......#>>^^^^X",  # y=43
            "......#>^XX^^@",  # y=44
            "......#>XXXX>@",  # y=45
            "......#>XXXX>@",  # y=46
            "......#>XXXX>@",  # y=47
            ".....#>>XXX^@@",  # y=48
            ".....#>^XXX>##",  # y=49
            "....#>^XXX@#..",  # y=50 ligera flexion de rodilla
            "....#>>XXX@#..",  # y=51
            "...#>>XXX>@#..",  # y=52
            "...#@>^XX>#...",  # y=53
            "..#>>>X>>@#...",  # y=54
            "..#>>>>>@#....",  # y=55
            ".#@>>>>@#.....",  # y=56
            ".#@>>>^#......",  # y=57
            "#@>X^>@#......",  # y=58
            "#@>^X>#.......",  # y=59
            "#>^^>>#.......",  # y=60  (tobillo x=8..14)
            "#>>^v^^#......",  # y=61  (x=8..15 -> encaja con shoe_near -2,-3 en y=62..67, x=8..15!)
            "#>>>>>>#......",  # y=62  (oculto tras shoe_near)
        ],
    )
    legs["se_leg_near_back"] = ln_back

    return legs


def build_recipe() -> dict:
    se_frames = {
        "f0": [
            {"module": "shared/shadow_base.png", "dx": 0, "dy": 0, "flip_x": False, "alpha": 120},
            {"module": "hombre_base/se/se_arm_far_idle.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/se/se_leg_far_idle.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/se/se_shoe_far.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/se/se_leg_near_idle.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/se/se_shoe_near.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/se/se_torso.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/se/se_arm_near_idle.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/se/se_head_bald.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/se/se_hair.png", "dx": 0, "dy": 0, "flip_x": False},
        ],
        "f1": [
            {"module": "shared/shadow_base.png", "dx": 0, "dy": 0, "flip_x": False, "alpha": 120},
            {"module": "hombre_base/se/se_arm_far_back.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/se/se_leg_far_fwd.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/se/se_shoe_far.png", "dx": 2, "dy": 1, "flip_x": False},
            {"module": "hombre_base/se/se_leg_near_back.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/se/se_shoe_near.png", "dx": -2, "dy": -3, "flip_x": False},
            {"module": "hombre_base/se/se_torso.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/se/se_arm_near_fwd.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/se/se_head_bald.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/se/se_hair.png", "dx": 0, "dy": 0, "flip_x": False},
        ],
        "f2": [
            {"module": "shared/shadow_base.png", "dx": 0, "dy": 0, "flip_x": False, "alpha": 120},
            {"module": "hombre_base/se/se_arm_far_idle.png", "dx": 0, "dy": -1, "flip_x": False},
            {"module": "hombre_base/se/se_leg_far_idle.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/se/se_shoe_far.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/se/se_leg_near_idle.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/se/se_shoe_near.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/se/se_torso.png", "dx": 0, "dy": -1, "flip_x": False},
            {"module": "hombre_base/se/se_arm_near_idle.png", "dx": 0, "dy": -1, "flip_x": False},
            {"module": "hombre_base/se/se_head_bald.png", "dx": 0, "dy": -1, "flip_x": False},
            {"module": "hombre_base/se/se_hair.png", "dx": 0, "dy": -1, "flip_x": False},
        ],
        "f3": [
            {"module": "shared/shadow_base.png", "dx": 0, "dy": 0, "flip_x": False, "alpha": 120},
            {"module": "hombre_base/se/se_arm_far_fwd.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/se/se_leg_far_back.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/se/se_shoe_far.png", "dx": -2, "dy": -3, "flip_x": False},
            {"module": "hombre_base/se/se_leg_near_fwd.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/se/se_shoe_near.png", "dx": 2, "dy": 1, "flip_x": False},
            {"module": "hombre_base/se/se_torso.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/se/se_arm_near_back.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/se/se_head_bald.png", "dx": 0, "dy": 0, "flip_x": False},
            {"module": "hombre_base/se/se_hair.png", "dx": 0, "dy": 0, "flip_x": False},
        ],
    }

    # SW es espejo horizontal exacto de SE: flip_x=True e invertimos dx -> -dx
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
        "character": "hombre_base",
        "source_ref": "gen2_hijo2_base/hombre_hijo2_base_40x72.png",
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

    # 1. Sombra compartida
    shadow = build_shadow()
    save_module(shadow, SHARED_DIR / "shadow_base.png")

    # 2. Modulos base descompuestos 1:1 de HIJO 2
    base_mods = build_base_modules(ref)
    for name, im in base_mods.items():
        save_module(im, MOD_SE_DIR / f"{name}.png")

    # 3. Poses de caminata nativas (brazos + piernas)
    walk_arms = build_walk_arms()
    for name, im in walk_arms.items():
        save_module(im, MOD_SE_DIR / f"{name}.png")

    walk_legs = build_walk_legs()
    for name, im in walk_legs.items():
        save_module(im, MOD_SE_DIR / f"{name}.png")

    # 4. Receta JSON
    recipe = build_recipe()
    RECIPE_PATH.parent.mkdir(parents=True, exist_ok=True)
    RECIPE_PATH.write_text(json.dumps(recipe, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    total = 1 + len(base_mods) + len(walk_arms) + len(walk_legs)
    print(f"Generados {total} modulos RGBA 40x72 validos (paleta 42, alfa binario).")
    print(f"Receta escrita en: {RECIPE_PATH}")


if __name__ == "__main__":
    main()
