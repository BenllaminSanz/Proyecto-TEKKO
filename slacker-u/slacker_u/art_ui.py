"""Iconos UI de HUD/PDA y logotipo principal del titulo."""
from __future__ import annotations

from .art_icons import _paint_icon_grid
from .art_surface import Color, PixelSurface, mix, shade


UI_ICON_KINDS: tuple[str, ...] = (
    "hud_dollar",
    "hud_phone",
    "tab_messages",
    "tab_stats",
    "tab_backpack",
    "tab_relations",
    "tab_map",
    "tab_jobs",
    "tab_options",
    "stat_energy",
    "stat_hunger",
    "stat_mood",
    "stat_hygiene",
    "stat_homework",
    "tribe_Slackers",
    "tribe_Nerds",
    "tribe_Hippies",
    "tribe_Populars",
    "star_full",
    "star_half",
    "star_empty",
    "heart_full",
    "heart_half",
    "heart_empty",
    "clock_mini",
)


def _draw_yellow_tile(w: int, h: int, border: Color = (20, 34, 88, 255)) -> PixelSurface:
    s = PixelSurface(w, h)
    # Fondo cuadrado con esquinas biseladas tipo insignia amarilla Crazy Campus
    s.fill_rect(1, 0, w - 2, h, border)
    s.fill_rect(0, 1, w, h - 2, border)
    s.fill_rect(2, 1, w - 4, h - 2, (250, 218, 86, 255))
    s.fill_rect(1, 2, w - 2, h - 4, (250, 218, 86, 255))
    # Brillo superior y sombra inferior
    s.fill_rect(2, 2, w - 4, h // 2 - 2, (255, 240, 146, 255))
    s.fill_rect(2, h - 4, w - 4, 2, (226, 174, 42, 255))
    s.fill_rect(2, h - 2, w - 4, 1, (192, 134, 24, 255))
    s.rect_outline(2, 2, w - 4, h - 4, (255, 248, 198, 255))
    return s


def _draw_star_icon(mode: str) -> PixelSurface:
    grid = (
        "......##......",
        ".....#LL#.....",
        ".....#LL#.....",
        "....#LLLL#....",
        ".####LLLL####.",
        "#LLLLLLLLLLLR#",
        ".#LLLLLLLLRR#.",
        "..#LLLLLLRR#..",
        "..#LLLRRRRR#..",
        ".#LLLLR#RRRR#.",
        ".#LLRR#.#RRR#.",
        ".#LRR#...#RR#.",
        "..###.....###.",
        "..............",
    )
    if mode == "full":
        pal = {
            "#": (24, 30, 68, 255),
            "L": (255, 224, 62, 255),
            "R": (224, 162, 28, 255),
        }
    elif mode == "empty":
        pal = {
            "#": (16, 20, 48, 255),
            "L": (42, 52, 92, 255),
            "R": (28, 34, 66, 255),
        }
    else:
        # Half star painted column-by-column
        s = PixelSurface(14, 14)
        for y, row in enumerate(grid):
            for x, ch in enumerate(row):
                if ch == "#":
                    s.px(x, y, (20, 26, 62, 255))
                elif ch in ("L", "R"):
                    if x < 7:
                        c = (255, 224, 62, 255) if ch == "L" else (232, 174, 36, 255)
                    else:
                        c = (42, 52, 92, 255)
                    s.px(x, y, c)
        return s
    return _paint_icon_grid(grid, pal)


def _draw_heart_icon(mode: str) -> PixelSurface:
    """Corazon pixel art 14x14 nitido (full | half | empty) para amistad personal."""
    grid = (
        "..............",
        "..###....###..",
        ".#HHH#..#RRR#.",
        "#HHFF####RRRR#",
        "#HFFFFRRRRRRR#",
        "#HFFFFRRRRRRD#",
        "#FFFFRRRRRRDD#",
        ".#FFRRRRRRDD#.",
        "..#RRRRRRDD#..",
        "...#RRRRDD#...",
        "....#RRDD#....",
        ".....#DD#.....",
        "......##......",
        "..............",
    )
    outline = (36, 16, 40, 255)
    if mode == "full":
        pal = {
            "#": outline,
            "H": (255, 128, 156, 255),
            "F": (236, 46, 86, 255),
            "R": (236, 46, 86, 255),
            "D": (178, 22, 58, 255),
        }
        return _paint_icon_grid(grid, pal)
    if mode == "empty":
        pal = {
            "#": outline,
            "H": (64, 58, 92, 255),
            "F": (54, 48, 78, 255),
            "R": (54, 48, 78, 255),
            "D": (38, 34, 60, 255),
        }
        return _paint_icon_grid(grid, pal)
    # Half heart painted column-by-column: left filled, right empty
    s = PixelSurface(14, 14)
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch == "#":
                s.px(x, y, outline)
            elif ch != ".":
                if x < 7:
                    if ch == "H":
                        c = (255, 128, 156, 255)
                    elif ch == "D":
                        c = (178, 22, 58, 255)
                    else:
                        c = (236, 46, 86, 255)
                else:
                    if ch == "D":
                        c = (38, 34, 60, 255)
                    else:
                        c = (54, 48, 78, 255)
                s.px(x, y, c)
    return s


def build_ui_icon(kind: str) -> PixelSurface:
    """Construye iconos pixel art nítidos 1:1 para el HUD y el menú de teléfono."""
    k = (20, 24, 42, 255)
    blue = (24, 52, 132, 255)

    if kind == "hud_dollar":
        grid = (
            "........######........",
            "........#YYYY#........",
            ".....####YYYY####.....",
            "...##YYYYYYYYYYYY##...",
            "..#YYBBBBBBBBBBBBYY#..",
            "..#YB############BY#..",
            ".#YYB#YY##YY##YY#BYY#.",
            ".#YYB#YYYYYYYYYY#BYY#.",
            ".#YYB#YY####YY##BY##..",
            "..#YYB#YYYYYYYY#YY#...",
            "...##YB####YYYYB##....",
            "....##YYYYYYYYBYY#....",
            "...#YY#YY##YYYY#BYY#..",
            "..#YYB#YYYYYYYY#BYY#..",
            "..#YYB####YY####BYY#..",
            "...##YY###YY###YY##...",
            ".....####YYYY####.....",
            "........#YYYY#........",
            "........#BBBB#........",
            "........######........",
            "......................",
            "......................",
        )
        # Reemplazar por glifo '$' simétrico limpio y nítido en 22x22
        s = PixelSurface(22, 22)
        s.fill_rect(9, 1, 4, 20, blue)
        s.fill_rect(5, 3, 12, 16, blue)
        s.fill_rect(3, 5, 16, 6, blue)
        s.fill_rect(3, 11, 16, 6, blue)
        s.fill_rect(10, 2, 2, 18, (255, 220, 56, 255))
        s.fill_rect(6, 4, 10, 3, (255, 232, 86, 255))
        s.fill_rect(4, 5, 4, 5, (255, 214, 48, 255))
        s.fill_rect(5, 9, 12, 3, (248, 198, 36, 255))
        s.fill_rect(14, 11, 4, 5, (240, 182, 28, 255))
        s.fill_rect(6, 15, 10, 3, (238, 178, 28, 255))
        s.fill_rect(4, 14, 4, 2, (238, 178, 28, 255))
        s.fill_rect(14, 6, 4, 2, (255, 232, 86, 255))
        # Brillo interno
        s.fill_rect(6, 5, 8, 1, (255, 250, 178, 255))
        s.fill_rect(6, 10, 8, 1, (255, 246, 150, 255))
        s.fill_rect(10, 3, 1, 2, (255, 250, 178, 255))
        return s

    if kind == "hud_phone":
        s = PixelSurface(24, 28)
        # Contorno exterior estilizado (sin antena, esquinas redondeadas 1px)
        s.fill_rect(5, 1, 14, 26, k)
        s.fill_rect(4, 2, 16, 24, k)
        # Botón lateral derecho (encendido / volumen)
        s.fill_rect(20, 8, 1, 4, k)
        s.fill_rect(20, 14, 1, 2, k)
        # Marco metálico titanio / plata
        s.fill_rect(5, 2, 14, 24, (132, 146, 168, 255))
        s.fill_rect(5, 2, 13, 1, (206, 218, 236, 255))
        s.fill_rect(5, 3, 1, 22, (186, 200, 222, 255))
        s.fill_rect(18, 3, 1, 22, (86, 100, 124, 255))
        s.fill_rect(6, 25, 12, 1, (76, 88, 112, 255))
        # Bisel negro de pantalla
        s.fill_rect(6, 3, 12, 22, (18, 22, 34, 255))
        # Pantalla edge-to-edge con degradado azul cielo -> índigo vibrante
        for py in range(4, 24):
            t = (py - 4) / 19.0
            row_col = mix((78, 198, 252, 255), (56, 78, 214, 255), t)
            s.fill_rect(6, py, 12, 1, row_col)
        # Dynamic Island / cámara superior centrada con brillo de lente
        s.fill_rect(10, 4, 4, 2, (14, 18, 28, 255))
        s.px(12, 4, (74, 142, 224, 255))
        # Reflejo diagonal sutil en el cristal
        for i in range(5):
            s.px(7 + i, 8 - i // 2, (192, 242, 255, 140))
            if i < 4:
                s.px(7 + i, 10 - i // 2, (172, 228, 255, 95))
        # Rejilla 3x2 de micro-iconos de apps coloridos (2x2 cada uno)
        app_colors = (
            ((64, 214, 118, 255), (252, 152, 54, 255), (238, 92, 148, 255)),
            ((72, 218, 232, 255), (250, 214, 68, 255), (168, 108, 242, 255)),
        )
        for r_idx, row_cols in enumerate(app_colors):
            ay = 9 + r_idx * 4
            for c_idx, ac in enumerate(row_cols):
                ax = 8 + c_idx * 3
                s.fill_rect(ax, ay, 2, 2, ac)
        # Mini tarjetas / dock inferior
        s.fill_rect(8, 18, 8, 3, (238, 246, 255, 165))
        s.fill_rect(9, 19, 2, 1, (48, 134, 224, 255))
        s.fill_rect(12, 19, 3, 1, (246, 174, 52, 255))
        # Barra gestual inferior blanca
        s.fill_rect(9, 23, 6, 1, (244, 248, 255, 255))
        return s

    if kind == "tab_messages":
        s = PixelSurface(22, 22)
        s.fill_rect(2, 5, 18, 13, blue)
        s.fill_rect(3, 6, 16, 11, (248, 250, 254, 255))
        # Solapa V del sobre
        for i in range(8):
            s.px(3 + i, 6 + i, blue)
            s.px(18 - i, 6 + i, blue)
            if i < 6:
                s.px(4 + i, 6 + i, (214, 226, 244, 255))
                s.px(17 - i, 6 + i, (214, 226, 244, 255))
        s.fill_rect(10, 12, 2, 2, blue)
        # Sello rojo pequeño
        s.fill_rect(13, 13, 4, 3, (226, 74, 72, 255))
        return s

    if kind == "tab_stats":
        s = PixelSurface(22, 22)
        s.fill_rect(2, 3, 18, 16, blue)
        s.fill_rect(3, 4, 16, 14, (28, 36, 56, 255))
        bars = [
            (5, 13, (64, 216, 96, 255)),
            (10, 9, (248, 204, 62, 255)),
            (15, 11, (238, 86, 86, 255)),
        ]
        for by, bw, col in bars:
            s.fill_rect(4, by, 14, 3, (14, 18, 28, 255))
            s.fill_rect(4, by, bw, 3, col)
            s.fill_rect(4, by, bw, 1, (255, 255, 255, 255))
        return s

    if kind == "tab_backpack":
        s = PixelSurface(22, 22)
        # Asa
        s.fill_rect(8, 2, 6, 4, k)
        s.fill_rect(9, 3, 4, 2, (234, 182, 58, 255))
        # Cuerpo mochila
        s.fill_rect(4, 5, 14, 15, k)
        s.fill_rect(3, 7, 16, 11, k)
        s.fill_rect(5, 6, 12, 13, (62, 122, 204, 255))
        s.fill_rect(4, 8, 14, 9, (48, 102, 178, 255))
        # Solapa y bolsillo frontal
        s.fill_rect(5, 6, 12, 5, (92, 156, 232, 255))
        s.fill_rect(5, 11, 12, 1, k)
        s.fill_rect(7, 13, 8, 5, k)
        s.fill_rect(8, 14, 6, 3, (234, 182, 58, 255))
        # Hebilla
        s.fill_rect(10, 10, 2, 3, (255, 226, 98, 255))
        return s

    if kind == "tab_relations":
        s = PixelSurface(22, 22)
        # Estrella amarilla arriba izquierda
        s.fill_rect(5, 3, 4, 4, k)
        s.fill_rect(3, 5, 8, 2, k)
        s.fill_rect(6, 4, 2, 4, (255, 228, 72, 255))
        s.fill_rect(4, 5, 6, 2, (255, 228, 72, 255))
        # Corazón rojo abajo derecha
        hgrid = (
            "....##..##....",
            "...#RR##RR#...",
            "..#RLRRRRRR#..",
            "..#RRRRRRRR#..",
            "..#RRRRRRDR#..",
            "...#RRRRDR#...",
            "....#RRDR#....",
            ".....#RR#.....",
            "......##......",
        )
        heart = _paint_icon_grid(hgrid, {"#": blue, "R": (238, 66, 96, 255), "L": (255, 168, 186, 255), "D": (182, 32, 62, 255)})
        s.blit(heart, 6, 9)
        return s

    if kind == "tab_map":
        s = PixelSurface(22, 22)
        # Mapa plegado de 3 paneles con camino y pin rojo
        s.fill_rect(2, 5, 18, 13, k)
        s.fill_rect(3, 6, 5, 11, (112, 206, 118, 255))
        s.fill_rect(8, 7, 6, 10, (242, 226, 178, 255))
        s.fill_rect(14, 6, 5, 11, (108, 188, 236, 255))
        s.fill_rect(5, 11, 11, 2, (218, 172, 92, 255))
        # Pin rojo arriba al centro
        s.fill_rect(8, 2, 6, 6, k)
        s.fill_rect(9, 3, 4, 4, (238, 66, 66, 255))
        s.fill_rect(10, 8, 2, 3, k)
        return s

    if kind == "tab_jobs":
        s = PixelSurface(22, 22)
        # Signo '$' verde/dorado vibrante tipo Crazy Campus
        s.fill_rect(9, 1, 4, 20, blue)
        s.fill_rect(5, 3, 12, 16, blue)
        s.fill_rect(3, 5, 16, 6, blue)
        s.fill_rect(3, 11, 16, 6, blue)
        s.fill_rect(10, 2, 2, 18, (88, 228, 118, 255))
        s.fill_rect(6, 4, 10, 3, (112, 242, 134, 255))
        s.fill_rect(4, 5, 4, 5, (64, 198, 92, 255))
        s.fill_rect(5, 9, 12, 3, (88, 228, 118, 255))
        s.fill_rect(14, 11, 4, 5, (52, 168, 78, 255))
        s.fill_rect(6, 15, 10, 3, (52, 168, 78, 255))
        s.fill_rect(14, 6, 4, 2, (112, 242, 134, 255))
        s.fill_rect(4, 14, 4, 2, (52, 168, 78, 255))
        return s

    if kind == "tab_options":
        s = PixelSurface(22, 22)
        # Martillo azul/gris estilo pestaña Options
        s.fill_rect(9, 9, 4, 11, k)
        s.fill_rect(10, 10, 2, 9, (186, 132, 74, 255))
        s.fill_rect(4, 3, 14, 6, k)
        s.fill_rect(5, 4, 12, 4, (78, 132, 208, 255))
        s.fill_rect(5, 4, 12, 2, (124, 180, 246, 255))
        s.fill_rect(15, 4, 3, 5, k)
        s.fill_rect(16, 5, 1, 3, (214, 226, 242, 255))
        return s

    if kind == "stat_energy":
        s = _draw_yellow_tile(24, 24)
        # Rayo azul/blanco + energía vibrante
        bolt = _paint_icon_grid(
            (
                ".....######.",
                "....#YYYYY#.",
                "...#YWWWW#..",
                "..#YWWW##...",
                ".#YWWWW####.",
                "#YYYYYYYYY#.",
                "####WWWWW#..",
                "...#WWWW#...",
                "..#YWWW#....",
                ".#YWW##.....",
                ".#YW#.......",
                "..##........",
            ),
            {"#": k, "Y": (42, 178, 232, 255), "W": (182, 242, 255, 255)},
        )
        s.blit(bolt, 6, 6)
        return s

    if kind == "stat_hunger":
        s = _draw_yellow_tile(24, 24)
        burger = _paint_icon_grid(
            (
                "...########...",
                ".##BBBBBBBB##.",
                "#BBLBBLBBBBBB#",
                "#BBBBBBBBBBBB#",
                "#GGGGGGGGGGGG#",
                "#YYYYYYYYYYYY#",
                "#MMMMMMMMMMMM#",
                "#DDDDDDDDDDDD#",
                ".##BBBBBBBB##.",
                "...########...",
            ),
            {
                "#": k,
                "B": (224, 148, 68, 255),
                "L": (255, 226, 152, 255),
                "G": (74, 198, 72, 255),
                "Y": (255, 214, 48, 255),
                "M": (122, 62, 36, 255),
                "D": (196, 118, 46, 255),
            },
        )
        s.blit(burger, 5, 7)
        return s

    if kind == "stat_mood":
        s = _draw_yellow_tile(24, 24)
        # Carita feliz vibrante
        s.fill_rect(6, 5, 12, 14, k)
        s.fill_rect(5, 6, 14, 12, k)
        s.fill_rect(7, 6, 10, 12, (255, 210, 62, 255))
        s.fill_rect(6, 7, 12, 10, (255, 210, 62, 255))
        s.fill_rect(7, 7, 4, 2, (255, 242, 168, 255))
        # Ojos y sonrisa
        s.fill_rect(9, 9, 2, 2, k)
        s.fill_rect(13, 9, 2, 2, k)
        s.fill_rect(8, 13, 1, 1, k)
        s.fill_rect(9, 14, 6, 1, k)
        s.fill_rect(15, 13, 1, 1, k)
        s.fill_rect(7, 12, 2, 1, (242, 118, 112, 255))
        s.fill_rect(15, 12, 2, 1, (242, 118, 112, 255))
        return s

    if kind == "stat_hygiene":
        s = _draw_yellow_tile(24, 24)
        # Gota celeste brillante + burbujas
        drop = _paint_icon_grid(
            (
                ".....##.....",
                "....#CC#....",
                "...#CWCC#...",
                "..#CWCCCC#..",
                ".#CWCCCCCC#.",
                ".#CCCCCCCC#.",
                ".#CDCCCCDC#.",
                "..#DDDDDD#..",
                "...######...",
            ),
            {"#": k, "C": (82, 206, 246, 255), "W": (222, 250, 255, 255), "D": (42, 152, 206, 255)},
        )
        s.blit(drop, 5, 7)
        s.fill_rect(16, 5, 3, 3, (222, 250, 255, 255))
        return s

    if kind == "stat_homework":
        s = _draw_yellow_tile(24, 24)
        # Hoja con líneas + lápiz rosa/amarillo
        s.fill_rect(5, 4, 12, 16, k)
        s.fill_rect(6, 5, 10, 14, (248, 250, 254, 255))
        s.fill_rect(7, 7, 7, 1, (82, 118, 178, 255))
        s.fill_rect(7, 10, 8, 1, (82, 118, 178, 255))
        s.fill_rect(7, 13, 6, 1, (82, 118, 178, 255))
        # Lápiz diagonal
        for i in range(6):
            s.fill_rect(13 + i // 2, 15 - i, 3, 2, k)
            s.fill_rect(14 + i // 2, 15 - i, 1, 1, (238, 104, 146, 255) if i < 2 else (255, 214, 64, 255))
        return s

    if kind == "tribe_Slackers":
        s = _draw_yellow_tile(26, 26)
        # Gorro rojo + Zz azul
        s.fill_rect(5, 10, 14, 10, k)
        s.fill_rect(7, 7, 10, 5, k)
        s.fill_rect(6, 11, 12, 8, (72, 158, 224, 255))
        s.fill_rect(8, 8, 8, 4, (216, 72, 66, 255))
        s.fill_rect(6, 15, 12, 3, (186, 54, 52, 255))
        # Pompón
        s.fill_rect(10, 5, 4, 3, (250, 250, 254, 255))
        return s

    if kind == "tribe_Nerds":
        s = _draw_yellow_tile(26, 26)
        # Lentes gruesos icónicos
        s.fill_rect(3, 8, 9, 10, k)
        s.fill_rect(14, 8, 9, 10, k)
        s.fill_rect(11, 10, 4, 3, k)
        s.fill_rect(5, 10, 5, 6, (158, 228, 250, 255))
        s.fill_rect(16, 10, 5, 6, (158, 228, 250, 255))
        s.fill_rect(5, 10, 2, 2, (242, 252, 255, 255))
        s.fill_rect(16, 10, 2, 2, (242, 252, 255, 255))
        return s

    if kind == "tribe_Hippies":
        s = _draw_yellow_tile(26, 26)
        # Símbolo de la paz verde brillante
        green = (48, 178, 72, 255)
        s.fill_rect(7, 4, 12, 18, k)
        s.fill_rect(4, 7, 18, 12, k)
        s.fill_rect(8, 5, 10, 16, green)
        s.fill_rect(5, 8, 16, 10, green)
        s.fill_rect(8, 8, 10, 10, (250, 218, 86, 255))
        s.fill_rect(12, 6, 2, 14, green)
        for i in range(5):
            s.fill_rect(12 - i, 12 + i, 2, 2, green)
            s.fill_rect(12 + i, 12 + i, 2, 2, green)
        return s

    if kind == "tribe_Populars":
        s = _draw_yellow_tile(26, 26)
        # Corona rosa/dorada
        s.fill_rect(4, 10, 18, 10, k)
        s.fill_rect(4, 7, 4, 4, k)
        s.fill_rect(11, 5, 4, 6, k)
        s.fill_rect(18, 7, 4, 4, k)
        s.fill_rect(5, 11, 16, 8, (232, 86, 146, 255))
        s.fill_rect(5, 8, 2, 4, (246, 124, 174, 255))
        s.fill_rect(12, 6, 2, 6, (246, 124, 174, 255))
        s.fill_rect(19, 8, 2, 4, (246, 124, 174, 255))
        s.fill_rect(5, 16, 16, 2, (255, 224, 86, 255))
        s.fill_rect(12, 12, 2, 2, (255, 244, 172, 255))
        return s

    if kind == "star_full":
        return _draw_star_icon("full")
    if kind == "star_half":
        return _draw_star_icon("half")
    if kind == "star_empty":
        return _draw_star_icon("empty")
    if kind == "heart_full":
        return _draw_heart_icon("full")
    if kind == "heart_half":
        return _draw_heart_icon("half")
    if kind == "heart_empty":
        return _draw_heart_icon("empty")

    if kind == "clock_mini":
        s = PixelSurface(14, 14)
        s.fill_rect(3, 1, 8, 12, blue)
        s.fill_rect(1, 3, 12, 8, blue)
        s.fill_rect(3, 2, 8, 10, (250, 250, 254, 255))
        s.fill_rect(2, 3, 10, 8, (250, 250, 254, 255))
        s.fill_rect(6, 3, 2, 5, k)
        s.fill_rect(7, 6, 4, 2, (226, 108, 42, 255))
        return s

    return _draw_yellow_tile(22, 22)


def build_title_logo() -> PixelSurface:
    """Logotipo varsity pixel art 1:1 de alta nitidez ('SLACKER U') para el Menú Principal."""
    w, h = 448, 78
    s = PixelSurface(w, h)

    # Máscaras geométricas gruesas (trazo 7-8px, alto 44px) diseñadas a mano en 1:1
    # Cada letra devuelve una lista de rectángulos (x, y, rw, rh) o polígonos en coordenadas locales
    letter_h = 44
    t = 8  # grosor de trazo

    def make_letter_mask(ch: str) -> PixelSurface:
        lw = 40 if ch == "K" else (38 if ch in ("A", "R", "U") else 34)
        m = PixelSurface(lw, letter_h)
        fill = (255, 255, 255, 255)
        if ch == "S":
            m.fill_rect(3, 0, lw - 5, t, fill)
            m.fill_rect(0, 3, t, 17, fill)
            m.fill_rect(3, 18, lw - 6, t, fill)
            m.fill_rect(lw - t, 22, t, 19, fill)
            m.fill_rect(2, letter_h - t, lw - 5, t, fill)
            # Biseles varsity 1-2px en esquinas exteriores
            m.fill_rect(0, 0, 3, 3, (0, 0, 0, 0))
            m.fill_rect(lw - 2, 0, 2, 3, (0, 0, 0, 0))
            m.fill_rect(0, 20, 3, 3, (0, 0, 0, 0))
            m.fill_rect(lw - 3, 18, 3, 3, (0, 0, 0, 0))
            m.fill_rect(lw - 3, letter_h - 3, 3, 3, (0, 0, 0, 0))
            m.fill_rect(0, letter_h - 3, 2, 3, (0, 0, 0, 0))
            # Detalle de serifas interiores
            m.fill_rect(lw - t, 3, t, 6, fill)
            m.fill_rect(0, letter_h - 13, t, 6, fill)
        elif ch == "L":
            m.fill_rect(0, 0, t, letter_h, fill)
            m.fill_rect(0, letter_h - t, lw - 2, t, fill)
            m.fill_rect(lw - 8, letter_h - 13, 6, 5, fill)
            m.fill_rect(lw - 4, letter_h - 3, 4, 3, (0, 0, 0, 0))
        elif ch == "A":
            m.fill_poly(((13, 0), (25, 0), (lw - 1, letter_h - 1), (lw - 10, letter_h - 1)), fill)
            m.fill_poly(((13, 0), (25, 0), (9, letter_h - 1), (0, letter_h - 1)), fill)
            m.fill_rect(8, 26, lw - 16, 7, fill)
            # Hueco triangular limpio en la parte superior
            m.fill_poly(((19, 10), (24, 26), (14, 26)), (0, 0, 0, 0))
            # Pies planos varsity
            m.fill_rect(0, letter_h - 6, 12, 6, fill)
            m.fill_rect(lw - 12, letter_h - 6, 12, 6, fill)
        elif ch == "C":
            m.fill_rect(4, 0, lw - 6, t, fill)
            m.fill_rect(0, 4, t, letter_h - 8, fill)
            m.fill_rect(4, letter_h - t, lw - 6, t, fill)
            m.fill_rect(lw - t, 4, t, 7, fill)
            m.fill_rect(lw - t, letter_h - 11, t, 7, fill)
            m.fill_rect(0, 0, 4, 4, (0, 0, 0, 0))
            m.fill_rect(0, letter_h - 4, 4, 4, (0, 0, 0, 0))
        elif ch == "K":
            m.fill_rect(0, 0, t, letter_h, fill)
            m.fill_poly(((t - 1, 19), (lw - 10, 0), (lw - 1, 0), (t + 8, 21)), fill)
            m.fill_poly(((t + 4, 18), (lw - 1, letter_h - 1), (lw - 11, letter_h - 1), (t - 1, 25)), fill)
            m.fill_rect(t - 1, 18, 6, 8, fill)
        elif ch == "E":
            m.fill_rect(0, 0, t, letter_h, fill)
            m.fill_rect(0, 0, lw - 2, t, fill)
            m.fill_rect(0, 18, lw - 8, t, fill)
            m.fill_rect(0, letter_h - t, lw - 2, t, fill)
            m.fill_rect(lw - 7, 4, 5, 5, fill)
            m.fill_rect(lw - 7, letter_h - 9, 5, 5, fill)
        elif ch == "R":
            m.fill_rect(0, 0, t, letter_h, fill)
            m.fill_rect(0, 0, lw - 7, t, fill)
            m.fill_rect(0, 18, lw - 7, t, fill)
            m.fill_rect(lw - 10, 3, 8, 19, fill)
            m.fill_poly(((lw - 15, 22), (lw - 6, 22), (lw - 1, letter_h - 1), (lw - 11, letter_h - 1)), fill)
            m.fill_rect(lw - 4, 0, 4, 3, (0, 0, 0, 0))
            m.fill_rect(lw - 4, 21, 4, 3, (0, 0, 0, 0))
        elif ch == "U":
            m.fill_rect(0, 0, t, letter_h - 8, fill)
            m.fill_rect(lw - t, 0, t, letter_h - 8, fill)
            m.fill_rect(4, letter_h - t, lw - 8, t, fill)
            m.fill_rect(0, letter_h - 11, 11, 8, fill)
            m.fill_rect(lw - 11, letter_h - 11, 11, 8, fill)
            m.fill_rect(0, letter_h - 3, 4, 3, (0, 0, 0, 0))
            m.fill_rect(lw - 4, letter_h - 3, 4, 3, (0, 0, 0, 0))
        return m

    # Componer posiciones de "SLACKER U" centrado
    text = "SLACKER U"
    gap = 8
    space_w = 24
    glyphs: list[tuple[str, PixelSurface, int]] = []
    cur_x = 0
    for ch in text:
        if ch == " ":
            cur_x += space_w
            continue
        gm = make_letter_mask(ch)
        glyphs.append((ch, gm, cur_x))
        cur_x += gm.w + gap
    total_w = cur_x - gap
    base_x = (w - total_w) // 2
    base_y = 22

    # Escudo / placa universitaria detrás de la 'U'
    u_ch, u_mask, u_rel_x = glyphs[-1]
    if u_ch == "U":
        ux = base_x + u_rel_x
        sx0, sy0, sw0, sh0 = ux - 9, base_y - 7, u_mask.w + 18, letter_h + 15
        # Sombra escudo
        s.fill_rect(sx0 + 3, sy0 + 4, sw0, sh0 - 8, (8, 12, 22, 220))
        # Borde exterior oscuro + marco dorado + relleno azul universidad
        s.fill_rect(sx0, sy0, sw0, sh0 - 8, (14, 22, 42, 255))
        s.fill_poly(((sx0, sy0 + sh0 - 10), (sx0 + sw0 - 1, sy0 + sh0 - 10), (sx0 + sw0 // 2, sy0 + sh0 + 4)), (14, 22, 42, 255))
        s.fill_rect(sx0 + 2, sy0 + 2, sw0 - 4, sh0 - 12, (248, 204, 72, 255))
        s.fill_poly(((sx0 + 2, sy0 + sh0 - 10), (sx0 + sw0 - 3, sy0 + sh0 - 10), (sx0 + sw0 // 2, sy0 + sh0 + 1)), (248, 204, 72, 255))
        s.fill_rect(sx0 + 5, sy0 + 5, sw0 - 10, sh0 - 16, (32, 74, 158, 255))
        s.fill_poly(((sx0 + 5, sy0 + sh0 - 11), (sx0 + sw0 - 6, sy0 + sh0 - 11), (sx0 + sw0 // 2, sy0 + sh0 - 2)), (32, 74, 158, 255))
        # Rayo superior sutil en el escudo
        s.fill_rect(sx0 + 6, sy0 + 6, sw0 - 12, 6, (56, 114, 212, 255))

    # Construir máscara combinada de las letras
    word_mask = PixelSurface(w, h)
    for _, gm, rx in glyphs:
        word_mask.blit(gm, base_x + rx, base_y)

    # Sombra proyectada dura (3px) y contorno marino oscuro de 2px
    outline_col = (12, 18, 34, 255)
    shadow_col = (8, 12, 22, 235)
    solid = bytearray(w * h)
    for y in range(h):
        row_off = y * w
        for x in range(w):
            if word_mask.buf[(row_off + x) * 4 + 3] > 0:
                solid[row_off + x] = 1

    for y in range(h):
        for x in range(w):
            if not solid[y * w + x]:
                continue
            sx, sy = x + 4, y + 4
            if 0 <= sx < w and 0 <= sy < h:
                s.px(sx, sy, shadow_col)

    for y in range(h):
        for x in range(w):
            if not solid[y * w + x]:
                continue
            for oy in range(-2, 3):
                ny = y + oy
                if not (0 <= ny < h):
                    continue
                for ox in range(-2, 3):
                    if ox * ox + oy * oy > 5:
                        continue
                    nx = x + ox
                    if 0 <= nx < w and not solid[ny * w + nx]:
                        s.px(nx, ny, outline_col)

    # Relleno con degradado vertical dorado-ámbar (o crema-blanco en la 'U' dentro del escudo)
    u_start_x = base_x + u_rel_x - 2
    for y in range(base_y, base_y + letter_h):
        t_v = (y - base_y) / max(1, letter_h - 1)
        if t_v < 0.45:
            gold = mix((255, 242, 146, 255), (250, 198, 54, 255), t_v / 0.45)
        else:
            gold = mix((250, 198, 54, 255), (212, 122, 22, 255), (t_v - 0.45) / 0.55)
        cream = mix((255, 254, 246, 255), (214, 228, 252, 255), t_v)
        for x in range(w):
            if not solid[y * w + x]:
                continue
            col = cream if x >= u_start_x else gold
            # Línea de brillo superior interior
            if y >= base_y + 1 and not solid[(y - 1) * w + x]:
                col = (255, 255, 232, 255)
            elif y >= base_y + 2 and not solid[(y - 2) * w + x]:
                col = mix(col, (255, 250, 204, 255), 0.55)
            # Sombra interior sutil inferior
            elif y + 1 < h and not solid[(y + 1) * w + x]:
                col = shade(col, 0.78)
            s.px(x, y, col)

    # Birrete de graduación inclinado sobre la esquina superior izquierda de la 'S'
    cap_x = base_x - 4
    cap_y = 6
    cap_pts = ((cap_x + 2, cap_y + 9), (cap_x + 20, cap_y), (cap_x + 40, cap_y + 8), (cap_x + 21, cap_y + 17))
    cap_dark = (14, 18, 30, 255)
    cap_top = (36, 48, 78, 255)
    cap_hi = (78, 102, 148, 255)
    # Contorno / copa
    s.fill_rect(cap_x + 12, cap_y + 12, 18, 8, cap_dark)
    s.fill_rect(cap_x + 14, cap_y + 13, 14, 6, (28, 38, 64, 255))
    s.fill_poly(tuple((px, py + 1) for px, py in cap_pts), cap_dark)
    s.fill_poly(tuple((px, py - 1) for px, py in cap_pts), cap_dark)
    s.fill_poly(cap_pts, cap_top)
    s.line(cap_x + 4, cap_y + 9, cap_x + 20, cap_y + 1, cap_hi)
    s.line(cap_x + 20, cap_y + 1, cap_x + 37, cap_y + 8, cap_hi)
    # Botón central y borla dorada cayendo a la izquierda
    s.fill_rect(cap_x + 19, cap_y + 6, 4, 3, (252, 214, 72, 255))
    s.line(cap_x + 20, cap_y + 8, cap_x + 4, cap_y + 11, (250, 206, 68, 255))
    s.fill_rect(cap_x + 3, cap_y + 11, 3, 11, (250, 206, 68, 255))
    s.fill_rect(cap_x + 2, cap_y + 20, 5, 4, (255, 232, 112, 255))
    s.fill_rect(cap_x + 3, cap_y + 24, 3, 1, (206, 138, 28, 255))

    return s


# ---------------------------------------------------------------------------
# Mapa General ilustrado del campus estilo Ciudad Universitaria (CU, UNAM)
# Paleta estricta de 42 colores oficiales (slacker_u_paleta_42.hex)
# ---------------------------------------------------------------------------

WORLD_MAP_BUILDING_IDS: tuple[str, ...] = (
    "residencia",
    "campus",
    "deportiva",
    "avenida",
    "bulevar",
)

# Colores de la paleta oficial de 42 colores para el mapa CU
_CU_OUT: Color = (16, 18, 28, 255)      # #10121C
_CU_DARK: Color = (44, 30, 49, 255)     # #2C1E31
_CU_SLATE: Color = (62, 59, 101, 255)   # #3E3B65
_CU_GRY1: Color = (94, 91, 140, 255)    # #5E5B8C
_CU_GRY2: Color = (140, 120, 165, 255)  # #8C78A5
_CU_GRY3: Color = (176, 167, 184, 255)  # #B0A7B8
_CU_GRY4: Color = (222, 206, 237, 255)  # #DECEED
_CU_CREAM: Color = (246, 232, 224, 255) # #F6E8E0
_CU_WHITE: Color = (255, 255, 255, 255) # #FFFFFF

_CU_GRN0: Color = (30, 64, 68, 255)     # #1E4044
_CU_GRN1: Color = (0, 101, 84, 255)     # #006554
_CU_GRN2: Color = (38, 133, 76, 255)    # #26854C
_CU_GRN3: Color = (90, 181, 82, 255)    # #5AB552
_CU_GRN4: Color = (157, 230, 78, 255)   # #9DE64E
_CU_SAGE1: Color = (98, 164, 119, 255)  # #62A477
_CU_SAGE2: Color = (166, 203, 150, 255) # #A6CB96

_CU_BRN0: Color = (77, 53, 51, 255)     # #4D3533
_CU_BRN1: Color = (110, 76, 48, 255)    # #6E4C30
_CU_BRN2: Color = (162, 109, 63, 255)   # #A26D3F
_CU_BRN3: Color = (206, 146, 72, 255)   # #CE9248
_CU_OCH1: Color = (218, 177, 99, 255)   # #DAB163
_CU_OCH2: Color = (232, 210, 130, 255)  # #E8D282
_CU_YEL: Color = (247, 243, 183, 255)   # #F7F3B7

_CU_RED0: Color = (107, 38, 67, 255)    # #6B2643
_CU_RED1: Color = (172, 40, 71, 255)    # #AC2847
_CU_RED2: Color = (236, 39, 63, 255)    # #EC273F
_CU_TERR: Color = (148, 73, 58, 255)    # #94493A
_CU_ORG1: Color = (222, 93, 58, 255)    # #DE5D3A
_CU_ORG2: Color = (233, 133, 55, 255)   # #E98537
_CU_GOLD: Color = (243, 168, 51, 255)   # #F3A833

_CU_BLU1: Color = (56, 89, 179, 255)    # #3859B3
_CU_BLU2: Color = (51, 136, 222, 255)   # #3388DE
_CU_CYAN: Color = (54, 197, 244, 255)   # #36C5F4
_CU_TEAL: Color = (0, 139, 139, 255)    # #008B8B
_CU_AQUA: Color = (109, 234, 214, 255)  # #6DEAD6
_CU_PUR1: Color = (154, 77, 118, 255)   # #9A4D76
_CU_PUR2: Color = (200, 120, 175, 255)  # #C878AF
_CU_LAV: Color = (204, 153, 255, 255)   # #CC99FF
_CU_PNK: Color = (250, 110, 121, 255)   # #FA6E79


def _desaturate_to_palette(surf: PixelSurface) -> PixelSurface:
    """Convierte un sprite a tonos grises/lavanda estrictamente de la paleta oficial."""
    out = PixelSurface(surf.w, surf.h)
    ramp = (_CU_OUT, _CU_DARK, _CU_SLATE, _CU_GRY1, _CU_GRY2, _CU_GRY3, _CU_GRY4)
    thresholds = (30, 58, 92, 130, 172, 214)
    for y in range(surf.h):
        for x in range(surf.w):
            r, g, b, a = surf.get_px(x, y)
            if a < 128:
                continue
            luma = (r * 30 + g * 59 + b * 11) // 100
            idx = 0
            for t in thresholds:
                if luma >= t:
                    idx += 1
                else:
                    break
            out.px(x, y, ramp[idx])
    return out


def _draw_cu_tree(surf: PixelSurface, cx: int, cy: int, size: int = 1) -> None:
    """Dibuja un arbol frondoso pixel art con sombra proyectada sobre Las Islas."""
    if size >= 2:
        # Arbol grande (16x18)
        surf.fill_ellipse(cx + 2, cy + 5, 7, 3, _CU_GRN1)
        surf.fill_rect(cx - 2, cy + 1, 4, 5, _CU_BRN1)
        surf.fill_rect(cx + 1, cy + 1, 1, 5, _CU_BRN0)
        surf.fill_ellipse(cx, cy - 3, 7, 6, _CU_OUT)
        surf.fill_ellipse(cx, cy - 3, 6, 5, _CU_GRN1)
        surf.fill_ellipse(cx - 1, cy - 4, 5, 4, _CU_GRN2)
        surf.fill_ellipse(cx - 2, cy - 5, 4, 3, _CU_GRN3)
        surf.fill_rect(cx - 4, cy - 7, 3, 2, _CU_GRN4)
        surf.fill_rect(cx - 1, cy - 6, 2, 1, _CU_GRN4)
    else:
        # Arbol compacto (12x14)
        surf.fill_ellipse(cx + 2, cy + 4, 5, 2, _CU_GRN1)
        surf.fill_rect(cx - 1, cy + 1, 3, 4, _CU_BRN1)
        surf.fill_rect(cx + 1, cy + 1, 1, 4, _CU_BRN0)
        surf.fill_ellipse(cx, cy - 2, 5, 4, _CU_OUT)
        surf.fill_ellipse(cx, cy - 2, 4, 3, _CU_GRN1)
        surf.fill_ellipse(cx - 1, cy - 3, 3, 2, _CU_GRN2)
        surf.fill_rect(cx - 3, cy - 4, 3, 2, _CU_GRN3)
        surf.fill_rect(cx - 2, cy - 5, 2, 1, _CU_GRN4)


def _draw_thick_walkway(
    surf: PixelSurface,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    radius: int = 5,
) -> None:
    """Traza un andador peatonal de piedra volcanica y losa clara entre dos puntos."""
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    # 1) Borde de piedra volcanica
    for i in range(steps + 1):
        t = i / steps
        px_ = int(round(x0 + (x1 - x0) * t))
        py_ = int(round(y0 + (y1 - y0) * t))
        surf.fill_ellipse(px_, py_, radius + 2, radius + 1, _CU_GRY1)
    # 2) Pavimento calido
    for i in range(steps + 1):
        t = i / steps
        px_ = int(round(x0 + (x1 - x0) * t))
        py_ = int(round(y0 + (y1 - y0) * t))
        surf.fill_ellipse(px_, py_, radius, max(1, radius - 1), _CU_OCH1)
    # 3) Franja central luminosa
    for i in range(0, steps + 1, 2):
        t = i / steps
        px_ = int(round(x0 + (x1 - x0) * t))
        py_ = int(round(y0 + (y1 - y0) * t))
        surf.fill_ellipse(px_, py_, max(1, radius - 2), max(1, radius - 2), _CU_CREAM)


def build_world_map_bg(w: int = 330, h: int = 274) -> PixelSurface:
    """Genera el fondo ilustrado del campus estilo Ciudad Universitaria (330x274)."""
    s = PixelSurface(w, h, _CU_GRN3)

    # 1) Explanada verde "Las Islas" con relieves organicos de cesped
    s.fill_rect(0, 0, w, 165, _CU_GRN3)
    lawn_patches = (
        (56, 36, 62, 26, _CU_SAGE1),
        (165, 34, 72, 28, _CU_SAGE1),
        (274, 38, 60, 26, _CU_SAGE1),
        (46, 128, 54, 24, _CU_GRN2),
        (284, 130, 52, 24, _CU_GRN2),
        (165, 118, 84, 38, _CU_SAGE1),
        (165, 62, 54, 20, _CU_SAGE2),
    )
    for lx, ly, rx, ry, col in lawn_patches:
        s.fill_ellipse(lx, ly, rx, ry, col)

    # Brotes sutiles de pasto (clusters limpios de 2-3 px)
    tufts = (
        (18, 120), (34, 142), (76, 136), (112, 148), (132, 28),
        (164, 22), (196, 26), (222, 142), (258, 132), (304, 120),
        (98, 118), (232, 116), (144, 44), (188, 42),
    )
    for tx, ty in tufts:
        s.fill_rect(tx, ty, 3, 1, _CU_GRN2)
        s.fill_rect(tx + 1, ty - 1, 2, 1, _CU_GRN4)

    # Piedras volcanicas del Pedregal en bordes norte
    for rx, ry, rw_p in ((6, 4, 14), (114, 6, 12), (206, 5, 14), (310, 6, 14), (8, 152, 12), (312, 152, 12)):
        s.fill_rect(rx, ry, rw_p, 4, _CU_SLATE)
        s.fill_rect(rx + 1, ry, rw_p - 2, 2, _CU_GRY1)

    # 2) Andadores peatonales curvos/diagonales estilo CU conectando zonas
    # Corredor superior bordeando Las Islas
    _draw_thick_walkway(s, 72, 52, 165, 42, radius=4)
    _draw_thick_walkway(s, 165, 42, 258, 52, radius=4)
    # Diagonales Residencia <-> Campus Central <-> Zona Deportiva
    _draw_thick_walkway(s, 62, 88, 136, 126, radius=5)
    _draw_thick_walkway(s, 268, 88, 194, 126, radius=5)
    # Accesos directos hacia los pasos peatonales de la avenida
    _draw_thick_walkway(s, 62, 92, 77, 165, radius=4)
    _draw_thick_walkway(s, 268, 92, 253, 165, radius=4)
    _draw_thick_walkway(s, 165, 124, 165, 165, radius=7)

    # Plaza central / Explanada frente a Biblioteca Central y Rectoria
    s.fill_ellipse(165, 132, 48, 22, _CU_GRY1)
    s.fill_ellipse(165, 132, 46, 20, _CU_OCH1)
    s.fill_ellipse(165, 132, 42, 17, _CU_CREAM)
    # Medallon geometrico sutil de la plaza
    s.fill_ellipse(165, 148, 11, 5, _CU_GRY2)
    s.fill_ellipse(165, 148, 8, 3, _CU_OCH2)
    s.fill_rect(163, 147, 4, 2, _CU_TERR)

    # Plataformas de piedra bajo Residencia y Deportiva
    s.fill_rect(14, 72, 94, 22, _CU_GRY1)
    s.fill_rect(16, 74, 90, 18, _CU_OCH1)
    s.fill_ellipse(270, 68, 46, 22, _CU_GRY1)
    s.fill_ellipse(270, 68, 44, 20, _CU_GRY3)

    # 3) Bosquecitos frondosos de Las Islas (con sombra)
    groves = (
        # Bosquecito norte sobre Las Islas
        (124, 18, 2), (140, 14, 1), (156, 16, 2), (176, 15, 2), (194, 14, 1), (208, 20, 2),
        # Flancos verdes entre edificios y avenida
        (16, 114, 2), (34, 124, 1), (22, 142, 2), (48, 148, 1), (98, 146, 1),
        (232, 146, 1), (282, 148, 1), (298, 124, 2), (314, 112, 1), (310, 142, 2),
        # Arboles junto a las esquinas superiores
        (6, 28, 1), (323, 28, 1),
    )
    for gx, gy, gsz in groves:
        _draw_cu_tree(s, gx, gy, gsz)

    # 4) Avenida principal estilo Insurgentes / Circuito Escolar (y=164..192)
    # Banqueta norte
    s.fill_rect(0, 164, w, 1, _CU_OUT)
    s.fill_rect(0, 165, w, 3, _CU_GRY3)
    s.fill_rect(0, 167, w, 1, _CU_GRY2)
    for bx in range(12, w, 18):
        s.fill_rect(bx, 165, 1, 2, _CU_GRY2)
    # Carriles de asfalto
    s.fill_rect(0, 168, w, 21, _CU_SLATE)
    s.fill_rect(0, 168, w, 2, _CU_DARK)
    s.fill_rect(0, 187, w, 2, _CU_DARK)
    # Camellon / linea divisoria amarilla con jardineritas
    s.fill_rect(0, 177, w, 3, _CU_DARK)
    for dx in range(6, w - 8, 20):
        s.fill_rect(dx, 178, 11, 1, _CU_GOLD)
    # Dos islotes verdes de camellon (izquierda y derecha de la avenida)
    for ix, iw in ((14, 44), (100, 44), (186, 46), (274, 44)):
        s.fill_rect(ix, 176, iw, 5, _CU_GRY2)
        s.fill_rect(ix + 1, 177, iw - 2, 3, _CU_GRN2)
        s.fill_rect(ix + 3, 177, iw - 6, 1, _CU_GRN3)
    # Pasos peatonales (3 cruces zebra)
    for cx0 in (68, 156, 244):
        s.fill_rect(cx0 - 1, 169, 20, 18, _CU_SLATE)
        for sy in range(170, 186, 4):
            s.fill_rect(cx0, sy, 18, 2, _CU_CREAM)
    # Banqueta sur
    s.fill_rect(0, 189, w, 3, _CU_GRY3)
    s.fill_rect(0, 189, w, 1, _CU_GRY4)
    s.fill_rect(0, 192, w, 1, _CU_OUT)
    for bx in range(10, w, 18):
        s.fill_rect(bx, 190, 1, 2, _CU_GRY2)

    # 5) Franja urbana sur: Avenida Comercial (izq) + Calle lateral + El Bulevar (der)
    # Lado izquierdo: banqueta comercial calida
    s.fill_rect(0, 193, 160, h - 193, _CU_GRY3)
    for ty in range(198, h, 12):
        s.fill_rect(0, ty, 160, 1, _CU_GRY2)
    for tx in range(16, 160, 20):
        s.fill_rect(tx, 193, 1, h - 193, _CU_GRY2)
    # Lado derecho: adoquinado urbano nocturno del Bulevar
    s.fill_rect(170, 193, w - 170, h - 193, _CU_GRY2)
    for ty in range(198, h, 10):
        s.fill_rect(170, ty, w - 170, 1, _CU_GRY1)
    for tx in range(182, w, 18):
        s.fill_rect(tx, 193, 1, h - 193, _CU_GRY1)
    # Calle transversal separando Avenida Comercial y El Bulevar
    s.fill_rect(160, 193, 10, h - 193, _CU_SLATE)
    s.fill_rect(160, 193, 1, h - 193, _CU_OUT)
    s.fill_rect(169, 193, 1, h - 193, _CU_OUT)
    for dy in range(198, h - 8, 14):
        s.fill_rect(164, dy, 2, 7, _CU_GOLD)

    # Arbolitos urbanos / maceteros en esquinas de la franja sur
    for ux, uy in ((6, 202), (152, 202), (176, 202), (322, 202)):
        s.fill_rect(ux - 2, uy, 5, 5, _CU_GRY1)
        s.fill_rect(ux - 1, uy + 1, 3, 3, _CU_GRN2)
        s.px(ux - 1, uy + 1, _CU_GRN4)

    return s


def _build_map_bldg_residencia() -> PixelSurface:
    """Residencia Estudiantil: bloque de dormitorios de 3 pisos en ladrillo y concreto (92x64)."""
    s = PixelSurface(92, 64)

    # Tinaco en azotea centro-derecha (deja libre esquina sup-izq para pin TU)
    s.fill_rect(44, 4, 14, 11, _CU_OUT)
    s.fill_rect(45, 5, 12, 9, _CU_GRY2)
    s.fill_rect(45, 5, 6, 9, _CU_GRY3)
    s.fill_rect(46, 5, 10, 2, _CU_GRY4)
    s.fill_rect(45, 10, 12, 1, _CU_GRY1)

    # Antena TV en azotea derecha
    s.fill_rect(65, 2, 1, 10, _CU_OUT)
    s.fill_rect(61, 4, 9, 1, _CU_OUT)
    s.fill_rect(63, 7, 5, 1, _CU_OUT)

    # Cuerpo principal de 3 pisos (fachada frontal + muro lateral derecho en 3/4)
    # Contorno exterior del bloque
    s.fill_rect(8, 12, 76, 47, _CU_OUT)
    # Azotea / pretil de concreto
    s.fill_rect(9, 13, 62, 5, _CU_GRY3)
    s.fill_rect(9, 13, 62, 2, _CU_GRY4)
    s.fill_rect(71, 13, 12, 5, _CU_GRY2)
    s.fill_rect(9, 18, 74, 1, _CU_OUT)

    # Fachada frontal de ladrillo terracota
    s.fill_rect(9, 19, 62, 39, _CU_TERR)
    # Iluminacion superior-izquierda en ladrillo
    s.fill_rect(9, 19, 20, 39, _CU_ORG1)
    # Textura limpia de ladrillo por hileras
    for by in range(21, 56, 4):
        s.fill_rect(10, by, 60, 1, _CU_BRN0)

    # Muro lateral derecho sombreado (profundidad 3/4)
    s.fill_rect(71, 19, 12, 39, _CU_BRN0)
    s.fill_rect(71, 19, 1, 39, _CU_OUT)
    # Ventanitas laterales
    for wy in (23, 35, 47):
        s.fill_rect(74, wy, 6, 6, _CU_OUT)
        s.fill_rect(75, wy + 1, 4, 4, _CU_SLATE)
        s.px(75, wy + 1, _CU_BLU1)

    # Losas horizontales de concreto y barandales entre pisos
    for fy in (30, 42):
        s.fill_rect(9, fy, 62, 3, _CU_GRY3)
        s.fill_rect(9, fy, 62, 1, _CU_CREAM)
        s.fill_rect(71, fy, 12, 3, _CU_GRY1)
        s.fill_rect(9, fy + 2, 74, 1, _CU_OUT)
        # Barandales de pasillo
        for rx in range(12, 68, 6):
            s.fill_rect(rx, fy - 2, 1, 2, _CU_SLATE)

    # Ventanas de dormitorios (pisos 3 y 2: 5 ventanas; piso 1: 2 + puerta central + 2)
    lit_windows = {(0, 1), (0, 3), (1, 0), (1, 4), (2, 1)}
    for row_i, wy in enumerate((21, 33, 46)):
        for col_i in range(5):
            if row_i == 2 and col_i == 2:
                continue
            wx = 13 + col_i * 11
            s.fill_rect(wx, wy, 8, 7, _CU_OUT)
            is_lit = (row_i, col_i) in lit_windows
            glass = _CU_YEL if is_lit else _CU_BLU2
            hi = _CU_WHITE if is_lit else _CU_CYAN
            s.fill_rect(wx + 1, wy + 1, 6, 5, glass)
            s.fill_rect(wx + 1, wy + 1, 2, 2, hi)
            s.fill_rect(wx + 1, wy + 5, 6, 1, _CU_CREAM)

    # Entrada principal con marquesina y escalones
    s.fill_rect(33, 44, 14, 15, _CU_OUT)
    s.fill_rect(34, 45, 12, 2, _CU_GRY4)  # marquesina
    s.fill_rect(35, 47, 10, 11, _CU_BRN1)
    s.fill_rect(36, 48, 4, 9, _CU_BLU2)
    s.fill_rect(41, 48, 4, 9, _CU_BLU1)
    s.px(37, 49, _CU_CYAN)
    # Escalones de entrada
    s.fill_rect(31, 58, 18, 4, _CU_OUT)
    s.fill_rect(32, 59, 16, 2, _CU_GRY3)
    s.fill_rect(32, 59, 16, 1, _CU_CREAM)

    # Base de concreto
    s.fill_rect(8, 57, 24, 2, _CU_GRY2)
    s.fill_rect(48, 57, 36, 2, _CU_GRY1)
    s.fill_rect(8, 59, 76, 1, _CU_OUT)

    return s


def _build_map_bldg_campus() -> PixelSurface:
    """Campus Central: Biblioteca Central (mural O'Gorman) + Rectoria y escalinata (94x84)."""
    s = PixelSurface(94, 84)

    # 1) Ala baja de Rectoria / Sala de lectura (derecha y base)
    s.fill_rect(46, 36, 44, 34, _CU_OUT)
    # Techo del ala baja
    s.fill_rect(47, 37, 36, 4, _CU_CREAM)
    s.fill_rect(83, 37, 6, 4, _CU_GRY2)
    s.fill_rect(47, 41, 42, 1, _CU_OUT)
    # Fachada acristalada moderna estilo CU
    s.fill_rect(47, 42, 36, 27, _CU_CREAM)
    s.fill_rect(83, 42, 6, 27, _CU_GRY1)
    s.fill_rect(83, 42, 1, 27, _CU_OUT)
    # Bandas de ventanales horizontales con parteluces claros
    for wy in (44, 54):
        s.fill_rect(48, wy, 34, 7, _CU_BLU1)
        s.fill_rect(48, wy, 34, 3, _CU_BLU2)
        s.fill_rect(48, wy, 12, 2, _CU_CYAN)
        for mx_ in range(53, 81, 6):
            s.fill_rect(mx_, wy, 1, 7, _CU_CREAM)
    # Portico inferior con columnas
    s.fill_rect(48, 63, 34, 6, _CU_SLATE)
    for cx_ in (52, 60, 68, 76):
        s.fill_rect(cx_, 62, 2, 7, _CU_CREAM)

    # 2) Torre iconica de la Biblioteca Central (izquierda-centro)
    # Base / basamento de piedra volcanica
    s.fill_rect(6, 52, 48, 18, _CU_OUT)
    s.fill_rect(7, 53, 38, 16, _CU_GRY2)
    s.fill_rect(7, 53, 38, 3, _CU_GRY3)
    s.fill_rect(45, 53, 8, 16, _CU_SLATE)
    # Ventanales del basamento (planta baja acristalada)
    for vx in range(10, 42, 8):
        s.fill_rect(vx, 58, 6, 8, _CU_OUT)
        s.fill_rect(vx + 1, 59, 4, 6, _CU_BLU2)
        s.fill_rect(vx + 1, 59, 2, 2, _CU_CYAN)

    # Torre rectangular principal (con el mural de Juan O'Gorman)
    s.fill_rect(8, 4, 44, 50, _CU_OUT)
    # Remate / cornisa superior
    s.fill_rect(9, 5, 34, 4, _CU_CREAM)
    s.fill_rect(9, 5, 34, 2, _CU_WHITE)
    s.fill_rect(43, 5, 8, 4, _CU_GRY2)
    s.fill_rect(9, 9, 42, 1, _CU_OUT)

    # Cara lateral derecha sombreada de la torre
    s.fill_rect(43, 10, 8, 43, _CU_SLATE)
    s.fill_rect(43, 10, 1, 43, _CU_OUT)
    # Franjas sutiles del mural lateral
    for my_ in (14, 22, 30, 38, 46):
        s.fill_rect(45, my_, 5, 3, _CU_GRY1)
        s.fill_rect(45, my_ + 1, 3, 1, _CU_OCH1)

    # Fachada frontal del MURAL GEOMETRICO O'GORMAN (x=9..42, y=10..52)
    s.fill_rect(9, 10, 34, 43, _CU_OCH1)
    # Marco de piedra del mural
    s.rect_outline(9, 10, 34, 43, _CU_BRN0)
    # Banda superior: cielo cosmico azul/turquesa con sol dorado y luna crema
    s.fill_rect(10, 11, 32, 11, _CU_BLU1)
    s.fill_rect(10, 11, 16, 11, _CU_TEAL)
    s.fill_ellipse(17, 16, 4, 4, _CU_GOLD)
    s.fill_ellipse(17, 16, 2, 2, _CU_YEL)
    s.fill_ellipse(34, 16, 3, 3, _CU_CREAM)
    s.fill_rect(24, 13, 4, 6, _CU_RED2)
    s.fill_rect(25, 14, 2, 4, _CU_GOLD)
    # Banda media superior: grecas escalonadas rojas, ocres y crema
    s.fill_rect(10, 22, 32, 9, _CU_TERR)
    for gx in range(11, 40, 6):
        s.fill_rect(gx, 23, 4, 3, _CU_CREAM)
        s.fill_rect(gx + 1, 24, 2, 2, _CU_RED2)
        s.fill_rect(gx + 2, 27, 3, 3, _CU_GOLD)
    # Banda central: emblema solar y columnas azules/verdes
    s.fill_rect(10, 31, 32, 11, _CU_BRN2)
    s.fill_rect(11, 32, 8, 9, _CU_BLU2)
    s.fill_rect(33, 32, 8, 9, _CU_GRN2)
    s.fill_rect(21, 32, 10, 9, _CU_RED1)
    s.fill_rect(23, 34, 6, 5, _CU_GOLD)
    s.fill_rect(25, 35, 2, 3, _CU_CREAM)
    s.fill_rect(13, 34, 4, 5, _CU_CYAN)
    s.fill_rect(35, 34, 4, 5, _CU_GRN4)
    # Banda inferior: motivos prehispanicos ocre, rojo y obsidiana
    s.fill_rect(10, 42, 32, 10, _CU_OCH2)
    for gx in range(11, 40, 5):
        s.fill_rect(gx, 43, 3, 4, _CU_RED1)
        s.fill_rect(gx + 1, 48, 3, 3, _CU_SLATE)
    s.fill_rect(10, 47, 32, 1, _CU_BRN0)

    # 3) Escalinata monumental hacia la explanada de Las Islas
    s.fill_rect(16, 69, 60, 12, _CU_OUT)
    s.fill_rect(17, 70, 58, 10, _CU_GRY3)
    for sy in (70, 73, 76, 79):
        s.fill_rect(17, sy, 58, 1, _CU_CREAM)
        if sy + 2 <= 80:
            s.fill_rect(17, sy + 2, 58, 1, _CU_GRY2)
    # Muretes laterales de piedra volcanica de la escalinata
    s.fill_rect(14, 68, 5, 13, _CU_OUT)
    s.fill_rect(15, 69, 3, 11, _CU_GRY1)
    s.fill_rect(73, 68, 5, 13, _CU_OUT)
    s.fill_rect(74, 69, 3, 11, _CU_GRY1)

    return s


def _build_map_bldg_deportiva() -> PixelSurface:
    """Zona Deportiva: Estadio Olimpico Universitario ovalado (94x64)."""
    s = PixelSurface(94, 64)
    cx, cy = 47, 34

    # 1) Base / muro exterior ovalado en piedra volcanica y concreto
    s.fill_ellipse(cx, cy + 4, 44, 23, _CU_OUT)
    s.fill_ellipse(cx, cy + 3, 43, 22, _CU_SLATE)
    s.fill_ellipse(cx, cy + 1, 43, 21, _CU_GRY1)
    # Arcos de acceso en la fachada inferior del estadio
    for ax in (24, 34, 44, 54, 64):
        s.fill_rect(ax, cy + 16, 5, 6, _CU_OUT)
        s.fill_rect(ax + 1, cy + 17, 3, 5, _CU_DARK)

    # 2) Borde superior iluminado / corona asimetrica estilo Estadio Olimpico
    s.fill_ellipse(cx, cy - 2, 43, 21, _CU_OUT)
    s.fill_ellipse(cx, cy - 2, 42, 20, _CU_GRY2)
    s.fill_ellipse(cx - 2, cy - 3, 40, 19, _CU_GRY3)
    # Visera / tribuna elevada poniente (lado superior-izquierdo)
    s.fill_ellipse(cx - 10, cy - 11, 22, 8, _CU_OUT)
    s.fill_ellipse(cx - 10, cy - 11, 21, 7, _CU_CREAM)
    s.fill_ellipse(cx - 10, cy - 10, 18, 5, _CU_BLU1)
    s.fill_ellipse(cx - 10, cy - 11, 16, 4, _CU_CREAM)

    # 3) Gradas escalonadas interiores
    s.fill_ellipse(cx, cy - 1, 35, 16, _CU_OUT)
    s.fill_ellipse(cx, cy - 1, 34, 15, _CU_GRY2)
    s.fill_ellipse(cx, cy - 1, 31, 13, _CU_OCH1)
    s.fill_ellipse(cx, cy - 1, 28, 11, _CU_GRY3)

    # 4) Pista de atletismo en terracota / ladrillo
    s.fill_ellipse(cx, cy, 25, 10, _CU_OUT)
    s.fill_ellipse(cx, cy, 24, 9, _CU_TERR)
    s.fill_ellipse(cx, cy, 22, 8, _CU_ORG1)

    # 5) Cancha interior de cesped con lineas blancas
    s.fill_ellipse(cx, cy, 18, 6, _CU_GRN2)
    s.fill_rect(cx - 14, cy - 4, 28, 9, _CU_GRN3)
    # Franjas de corte de pasto
    for gx in range(cx - 12, cx + 12, 6):
        s.fill_rect(gx, cy - 4, 3, 9, _CU_GRN2)
    # Lineas de cancha
    s.rect_outline(cx - 14, cy - 4, 28, 9, _CU_WHITE)
    s.fill_rect(cx, cy - 4, 1, 9, _CU_WHITE)
    s.fill_rect(cx - 14, cy - 2, 4, 5, _CU_WHITE)
    s.fill_rect(cx - 13, cy - 1, 2, 3, _CU_GRN3)
    s.fill_rect(cx + 10, cy - 2, 4, 5, _CU_WHITE)
    s.fill_rect(cx + 11, cy - 1, 2, 3, _CU_GRN3)

    # 6) Pebetero olimpico iconico en el borde izquierdo-superior (deja libre sup-der para CAP. 2+)
    s.fill_rect(cx - 34, cy - 23, 8, 10, _CU_OUT)
    s.fill_rect(cx - 33, cy - 22, 6, 8, _CU_GRY3)
    s.fill_rect(cx - 32, cy - 22, 4, 2, _CU_CREAM)
    # Llama dorada sobre el pebetero
    s.fill_rect(cx - 32, cy - 27, 4, 4, _CU_ORG1)
    s.fill_rect(cx - 31, cy - 28, 2, 3, _CU_GOLD)
    s.fill_rect(cx - 31, cy - 27, 2, 1, _CU_YEL)

    return s


def _build_map_bldg_avenida() -> PixelSurface:
    """Avenida Comercial: Tienda de Baratijas (toldo rayado) + Local Friki (132x52)."""
    s = PixelSurface(132, 52)

    # --- Edificio izquierdo: TIENDA DE BARATIJAS ---
    # Letrero en azotea
    s.fill_rect(18, 2, 36, 9, _CU_OUT)
    s.fill_rect(19, 3, 34, 7, _CU_GOLD)
    s.fill_rect(20, 4, 32, 5, _CU_RED1)
    for lx in range(22, 49, 4):
        s.fill_rect(lx, 5, 2, 3, _CU_YEL)

    # Fachada principal ocre/crema
    s.fill_rect(8, 10, 56, 38, _CU_OUT)
    s.fill_rect(9, 11, 54, 4, _CU_TERR)
    s.fill_rect(9, 11, 54, 2, _CU_ORG1)
    s.fill_rect(9, 15, 54, 32, _CU_OCH2)
    s.fill_rect(55, 15, 8, 32, _CU_OCH1)

    # Ventanas superiores de la tienda
    for wx in (14, 29, 44):
        s.fill_rect(wx, 17, 10, 6, _CU_OUT)
        s.fill_rect(wx + 1, 18, 8, 4, _CU_BLU2)
        s.fill_rect(wx + 1, 18, 3, 2, _CU_CYAN)

    # Toldo rayado naranja / crema (sello de Baratijas)
    s.fill_rect(6, 25, 60, 10, _CU_OUT)
    for sx_ in range(7, 65, 6):
        is_org = ((sx_ - 7) // 6) % 2 == 0
        c_top = _CU_ORG2 if is_org else _CU_CREAM
        c_bot = _CU_ORG1 if is_org else _CU_OCH2
        w_s = min(6, 65 - sx_)
        s.fill_rect(sx_, 26, w_s, 5, c_top)
        s.fill_rect(sx_, 31, w_s, 3, c_bot)

    # Escaparate con detalles de baratijas + puerta
    s.fill_rect(12, 36, 28, 11, _CU_OUT)
    s.fill_rect(13, 37, 26, 9, _CU_BLU2)
    s.fill_rect(13, 37, 10, 4, _CU_CYAN)
    # Mini objetos de aparador (patineta, cajas, poster)
    s.fill_rect(16, 42, 6, 3, _CU_GOLD)
    s.fill_rect(24, 41, 4, 4, _CU_RED2)
    s.fill_rect(31, 40, 6, 5, _CU_GRN4)
    # Puerta de madera
    s.fill_rect(44, 36, 12, 12, _CU_OUT)
    s.fill_rect(45, 37, 10, 10, _CU_BRN2)
    s.fill_rect(47, 38, 6, 5, _CU_YEL)

    # --- Farol callejero entre ambos locales ---
    s.fill_rect(67, 20, 2, 28, _CU_OUT)
    s.fill_rect(65, 16, 6, 5, _CU_OUT)
    s.fill_rect(66, 17, 4, 3, _CU_YEL)
    s.px(67, 18, _CU_WHITE)

    # --- Edificio derecho: LOCAL FRIKI / ARCADE ---
    s.fill_rect(72, 12, 52, 36, _CU_OUT)
    s.fill_rect(73, 13, 44, 4, _CU_BLU1)
    s.fill_rect(117, 13, 6, 34, _CU_DARK)
    s.fill_rect(73, 17, 44, 30, _CU_SLATE)
    # Marquesina neon cian / magenta
    s.fill_rect(75, 18, 40, 9, _CU_OUT)
    s.fill_rect(76, 19, 38, 7, _CU_DARK)
    s.rect_outline(76, 19, 38, 7, _CU_CYAN)
    for nx in range(79, 111, 5):
        s.fill_rect(nx, 21, 3, 3, _CU_PUR2 if (nx % 2 == 0) else _CU_AQUA)
    # Ventanal arcade con brillos neon + puerta
    s.fill_rect(76, 31, 22, 14, _CU_OUT)
    s.fill_rect(77, 32, 20, 12, _CU_BLU1)
    s.fill_rect(78, 33, 6, 9, _CU_PUR2)
    s.fill_rect(86, 33, 6, 9, _CU_CYAN)
    s.fill_rect(93, 35, 3, 7, _CU_GOLD)
    s.fill_rect(101, 33, 12, 14, _CU_OUT)
    s.fill_rect(102, 34, 10, 13, _CU_GRY1)
    s.fill_rect(104, 36, 6, 5, _CU_AQUA)

    # Base / escalon continuo de banqueta
    s.fill_rect(6, 47, 120, 2, _CU_OUT)
    s.fill_rect(7, 48, 118, 1, _CU_GRY3)

    return s


def _build_map_bldg_bulevar() -> PixelSurface:
    """El Bulevar: Bar 'El Sotano' con arcos de ladrillo + edificio con terraza urbana (132x52)."""
    s = PixelSurface(132, 52)

    # --- Edificio izquierdo: BAR "EL SOTANO" ---
    # Letrero neon nocturno en fachada superior
    s.fill_rect(16, 4, 42, 8, _CU_OUT)
    s.fill_rect(17, 5, 40, 6, _CU_DARK)
    s.rect_outline(17, 5, 40, 6, _CU_PUR2)
    for nx in range(20, 54, 4):
        s.fill_rect(nx, 7, 2, 2, _CU_LAV)

    # Cuerpo de ladrillo guinda / terracota oscura
    s.fill_rect(8, 12, 58, 36, _CU_OUT)
    s.fill_rect(9, 13, 50, 4, _CU_BRN0)
    s.fill_rect(59, 13, 6, 34, _CU_DARK)
    s.fill_rect(9, 17, 50, 30, _CU_RED0)
    for by in range(19, 45, 4):
        s.fill_rect(10, by, 48, 1, _CU_TERR)

    # Balcon de herreria en planta alta
    s.fill_rect(12, 20, 44, 8, _CU_OUT)
    s.fill_rect(13, 21, 42, 6, _CU_DARK)
    for wx in (16, 28, 40):
        s.fill_rect(wx, 21, 8, 5, _CU_ORG2)
        s.fill_rect(wx + 1, 22, 6, 3, _CU_YEL)
    for rx in range(14, 54, 4):
        s.fill_rect(rx, 24, 1, 4, _CU_GRY2)

    # 3 Arcos de ladrillo en planta baja con luz calida interior
    for ax in (13, 29, 45):
        s.fill_rect(ax, 33, 11, 14, _CU_OUT)
        s.fill_rect(ax + 2, 31, 7, 2, _CU_OUT)
        s.fill_rect(ax + 1, 34, 9, 13, _CU_ORG1)
        s.fill_rect(ax + 2, 32, 7, 15, _CU_ORG2)
        s.fill_rect(ax + 3, 35, 5, 11, _CU_YEL)
        if ax == 29:
            # Puerta central entreabierta
            s.fill_rect(ax + 3, 36, 5, 11, _CU_BRN0)
            s.fill_rect(ax + 4, 37, 3, 4, _CU_GOLD)

    # --- Farol urbano ---
    s.fill_rect(68, 20, 2, 28, _CU_OUT)
    s.fill_rect(66, 16, 6, 5, _CU_OUT)
    s.fill_rect(67, 17, 4, 3, _CU_YEL)
    s.px(68, 18, _CU_WHITE)

    # --- Edificio derecho: EDIFICIO URBANO CON TERRAZA ---
    # Pergola y guirnalda de focos en la terraza
    s.fill_rect(76, 6, 2, 10, _CU_OUT)
    s.fill_rect(114, 6, 2, 10, _CU_OUT)
    s.fill_rect(75, 5, 42, 3, _CU_OUT)
    s.fill_rect(76, 6, 40, 1, _CU_BRN2)
    for lx in range(80, 113, 6):
        s.fill_rect(lx, 9, 2, 2, _CU_YEL)

    # Bloque principal urbano gris-morado
    s.fill_rect(74, 14, 50, 34, _CU_OUT)
    s.fill_rect(75, 15, 42, 3, _CU_GRY2)
    s.fill_rect(117, 15, 6, 32, _CU_DARK)
    s.fill_rect(75, 18, 42, 29, _CU_SLATE)
    # Ventanales altos urbanos
    for wy in (21, 34):
        for wx in (79, 91, 103):
            s.fill_rect(wx, wy, 8, 9, _CU_OUT)
            is_warm = (wx + wy) % 2 == 0
            s.fill_rect(wx + 1, wy + 1, 6, 7, _CU_GOLD if is_warm else _CU_PUR1)
            s.fill_rect(wx + 1, wy + 1, 3, 3, _CU_YEL if is_warm else _CU_LAV)

    # Base de banqueta
    s.fill_rect(6, 47, 120, 2, _CU_OUT)
    s.fill_rect(7, 48, 118, 1, _CU_GRY2)

    return s


def build_world_map_building(zone_id: str, locked: bool = False) -> PixelSurface:
    """Genera el sprite pixel art de uno de los 5 edificios del Mapa General."""
    builders = {
        "residencia": _build_map_bldg_residencia,
        "campus": _build_map_bldg_campus,
        "deportiva": _build_map_bldg_deportiva,
        "avenida": _build_map_bldg_avenida,
        "bulevar": _build_map_bldg_bulevar,
    }
    builder = builders.get(zone_id)
    if builder is None:
        raise ValueError(f"Zona de mapa desconocida: {zone_id!r}")
    surf = builder()
    if locked:
        return _desaturate_to_palette(surf)
    return surf
