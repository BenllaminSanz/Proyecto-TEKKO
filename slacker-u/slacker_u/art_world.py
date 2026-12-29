"""Muebles isometricos y renderizador pre-horneado de salas estilo Habbo."""
from __future__ import annotations

from .art_surface import (
    HALF_H,
    HALF_W,
    OUTLINE,
    SHADOW_COL,
    SLAB_H,
    WALL_H,
    PixelSurface,
    draw_iso_box,
    draw_iso_diamond,
    grid_to_iso,
    mix,
    rgba,
    shade,
)


def build_furniture_sprite(kind: str) -> tuple[PixelSurface, int, int]:
    """Devuelve (PixelSurface, anchor_x, anchor_y) donde anchor coincide con el centro del tile base."""
    from .art_modular import build_modular_furniture_sprite

    custom = build_modular_furniture_sprite(kind)
    if custom is not None:
        return custom

    if kind == "bed":
        s = PixelSurface(104, 88)
        cx, cy = 52, 62
        # Orden atrás -> adelante: cabecera NW, base de madera, colchón/cobija, almohada
        draw_iso_box(s, cx - 32, cy - 16, 0.16, 0.92, 32, (148, 98, 58), (120, 78, 44), (96, 62, 34))
        draw_iso_box(s, cx, cy, 1.85, 0.92, 14, (165, 118, 76), (132, 92, 58), (105, 72, 44))
        draw_iso_box(s, cx + 6, cy - 12, 1.35, 0.84, 9, (74, 134, 198), (58, 108, 165), (46, 86, 136))
        draw_iso_box(s, cx - 22, cy - 23, 0.45, 0.72, 8, (242, 244, 248), (212, 216, 226), (190, 196, 210))
        return s, cx, cy

    if kind == "desk":
        s = PixelSurface(92, 84)
        cx, cy = 46, 60
        # Patas / cajonera
        draw_iso_box(s, cx - 12, cy - 2, 0.45, 0.72, 22, (150, 110, 74))
        draw_iso_box(s, cx + 14, cy + 8, 0.35, 0.72, 22, (150, 110, 74))
        # Cubierta del escritorio
        draw_iso_box(s, cx, cy - 18, 1.35, 0.80, 6, (192, 146, 98), (156, 116, 74), (128, 92, 58))
        # Laptop brillante + pila de libros sin leer
        draw_iso_box(s, cx - 2, cy - 25, 0.46, 0.34, 3, (175, 184, 198))
        draw_iso_box(s, cx - 8, cy - 28, 0.08, 0.34, 14, (78, 86, 102), (96, 204, 238), (64, 72, 88))
        # Libros apilados
        draw_iso_box(s, cx + 16, cy - 17, 0.32, 0.28, 5, (214, 76, 72))
        draw_iso_box(s, cx + 16, cy - 22, 0.30, 0.26, 4, (74, 168, 108))
        return s, cx, cy

    if kind == "fridge":
        s = PixelSurface(64, 78)
        cx, cy = 32, 58
        draw_iso_box(s, cx, cy, 0.74, 0.74, 38, (226, 234, 240), (196, 208, 218), (168, 182, 196))
        # Línea de congelador y stickers de colores
        s.line(cx, cy - 12, cx + 22, cy - 23, OUTLINE)
        s.fill_rect(cx + 6, cy - 28, 5, 4, (240, 192, 62))
        s.fill_rect(cx + 12, cy - 22, 4, 4, (220, 82, 92))
        s.fill_rect(cx + 5, cy - 19, 3, 7, (110, 120, 134))
        return s, cx, cy

    if kind == "vending":
        s = PixelSurface(76, 102)
        cx, cy = 38, 80
        draw_iso_box(s, cx, cy, 0.88, 0.72, 60, (216, 62, 68), (184, 44, 52), (144, 32, 40))
        # Vitrina iluminada en cara derecha (SE)
        s.fill_poly(
            [(cx + 4, cy - 52), (cx + 22, cy - 61), (cx + 22, cy - 24), (cx + 4, cy - 15)],
            (184, 234, 248),
        )
        # Filas de latas coloridas
        for row_y, col in ((-44, (242, 198, 56)), (-35, (84, 206, 118)), (-26, (72, 152, 235))):
            s.line(cx + 6, cy + row_y, cx + 20, cy + row_y - 7, col)
            s.line(cx + 6, cy + row_y + 1, cx + 20, cy + row_y - 6, col)
        # Ranura dispensadora oscura
        s.fill_poly(
            [(cx + 6, cy - 12), (cx + 20, cy - 19), (cx + 20, cy - 9), (cx + 6, cy - 2)],
            (32, 36, 46),
        )
        return s, cx, cy

    if kind == "couch":
        s = PixelSurface(104, 82)
        cx, cy = 52, 58
        # Orden atrás -> adelante: respaldo trasero (NE, -gy), descansabrazos lejano (-gx),
        # asiento acolchado, descansabrazos delantero (+gx)
        draw_iso_box(s, cx + 10, cy - 5, 1.78, 0.24, 30, (206, 108, 70), (168, 80, 50), (136, 62, 38))
        draw_iso_box(s, cx - 24, cy - 12, 0.26, 0.86, 22, (212, 118, 78), (174, 88, 56), (142, 68, 42))
        draw_iso_box(s, cx - 2, cy + 1, 1.32, 0.72, 16, (196, 98, 62), (162, 76, 46), (132, 58, 36))
        # División sutil entre los 2 cojines del asiento (eje +gy)
        s.line(cx + 8, cy - 20, cx - 12, cy - 10, (148, 68, 42))
        draw_iso_box(s, cx + 24, cy + 12, 0.26, 0.86, 22, (212, 118, 78), (174, 88, 56), (142, 68, 42))
        return s, cx, cy

    if kind == "cafe_table":
        s = PixelSurface(80, 74)
        cx, cy = 40, 54
        # Pedestal central
        draw_iso_box(s, cx, cy, 0.24, 0.24, 20, (92, 98, 112))
        # Tablero redondo/cuadrado de cafetería
        draw_iso_box(s, cx, cy - 18, 0.96, 0.96, 5, (238, 224, 198), (196, 178, 152), (164, 146, 122))
        # Taza de café y dona encima
        draw_iso_box(s, cx - 6, cy - 23, 0.16, 0.16, 6, (248, 248, 250), (218, 222, 232), (186, 190, 204))
        s.fill_rect(cx + 5, cy - 26, 7, 4, (222, 134, 168))
        s.px(cx + 8, cy - 25, (238, 224, 198))
        return s, cx, cy

    if kind == "coffee_counter":
        s = PixelSurface(112, 92)
        cx, cy = 56, 66
        draw_iso_box(s, cx, cy, 1.90, 0.78, 28, (132, 86, 54), (104, 66, 40), (82, 50, 30))
        draw_iso_box(s, cx, cy - 26, 1.96, 0.84, 5, (236, 226, 210), (200, 188, 170), (170, 158, 140))
        # Cafetera espresso cromada
        draw_iso_box(s, cx - 14, cy - 32, 0.44, 0.40, 16, (198, 208, 220), (156, 168, 182), (126, 138, 154))
        s.fill_rect(cx - 12, cy - 42, 6, 3, (230, 74, 66))
        # Vitrina de panecillos
        draw_iso_box(s, cx + 16, cy - 18, 0.56, 0.42, 12, (206, 238, 246), (174, 216, 230), (146, 194, 212))
        return s, cx, cy

    if kind == "bench":
        s = PixelSurface(92, 66)
        cx, cy = 46, 46
        draw_iso_box(s, cx - 16, cy - 6, 0.18, 0.50, 10, (70, 76, 86))
        draw_iso_box(s, cx + 16, cy + 10, 0.18, 0.50, 10, (70, 76, 86))
        draw_iso_box(s, cx, cy - 8, 1.45, 0.52, 5, (186, 134, 78), (150, 104, 58), (122, 84, 46))
        draw_iso_box(s, cx + 8, cy - 16, 1.45, 0.14, 11, (196, 144, 86), (158, 112, 64), (128, 88, 50))
        return s, cx, cy

    if kind == "tree":
        s = PixelSurface(84, 112)
        cx, cy = 42, 92
        s.fill_ellipse(cx, cy + 2, 22, 10, SHADOW_COL)
        # Tronco
        draw_iso_box(s, cx, cy, 0.30, 0.30, 34, (132, 88, 54), (108, 70, 42), (86, 54, 32))
        # Copa frondosa pixel art (bloques suaves con contorno)
        canopy = PixelSurface(84, 112)
        canopy.fill_ellipse(cx, cy - 46, 24, 18, (64, 158, 84))
        canopy.fill_ellipse(cx - 12, cy - 38, 16, 13, (56, 144, 76))
        canopy.fill_ellipse(cx + 12, cy - 36, 16, 13, (46, 122, 64))
        canopy.fill_ellipse(cx - 5, cy - 54, 16, 12, (92, 192, 104))
        canopy.fill_ellipse(cx + 6, cy - 48, 12, 9, (74, 174, 92))
        canopy.outline(OUTLINE)
        s.blit(canopy, 0, 0)
        return s, cx, cy

    if kind == "board":
        s = PixelSurface(72, 86)
        cx, cy = 36, 66
        # Postes de madera del tablón del campus
        draw_iso_box(s, cx - 14, cy - 4, 0.14, 0.14, 24, (132, 90, 56))
        draw_iso_box(s, cx + 14, cy + 10, 0.14, 0.14, 24, (132, 90, 56))
        # Tablero de corcho con volantes
        draw_iso_box(s, cx, cy - 22, 1.15, 0.16, 26, (162, 112, 66), (198, 152, 98), (140, 96, 56))
        # Volantes de colores pegados
        s.fill_rect(cx - 12, cy - 40, 8, 9, (246, 242, 198))
        s.fill_rect(cx - 2, cy - 36, 8, 9, (246, 194, 198))
        s.fill_rect(cx + 7, cy - 31, 7, 8, (194, 232, 248))
        return s, cx, cy

    if kind == "plant":
        s = PixelSurface(48, 64)
        cx, cy = 24, 48
        draw_iso_box(s, cx, cy, 0.44, 0.44, 14, (186, 104, 68), (154, 82, 52), (126, 66, 42))
        leaves = PixelSurface(48, 64)
        leaves.fill_ellipse(cx, cy - 22, 12, 10, (62, 166, 88))
        leaves.fill_ellipse(cx - 6, cy - 18, 8, 6, (82, 192, 106))
        leaves.fill_ellipse(cx + 6, cy - 17, 8, 6, (48, 134, 70))
        leaves.outline(OUTLINE)
        s.blit(leaves, 0, 0)
        return s, cx, cy

    if kind == "bed_pro":
        s = PixelSurface(104, 92)
        cx, cy = 52, 66
        # Cabecera tapizada alta con botones
        draw_iso_box(s, cx - 32, cy - 16, 0.18, 0.94, 38, (64, 72, 94), (48, 56, 76), (36, 42, 58))
        for by_o in (-42, -32):
            s.px(cx - 26, cy + by_o, (196, 206, 224))
            s.px(cx - 35, cy + by_o + 5, (196, 206, 224))
        # Base elegante oscura + colchón ortopédico grueso
        draw_iso_box(s, cx, cy, 1.88, 0.94, 12, (82, 62, 48), (64, 48, 36), (48, 36, 28))
        draw_iso_box(s, cx, cy - 10, 1.84, 0.90, 9, (242, 244, 248), (218, 222, 232), (192, 198, 212))
        # Edredón azul marino con doblez crema
        draw_iso_box(s, cx + 8, cy - 16, 1.28, 0.86, 8, (46, 84, 148), (34, 66, 122), (24, 50, 96))
        draw_iso_box(s, cx - 8, cy - 21, 0.34, 0.86, 5, (248, 240, 218), (226, 214, 188), (198, 184, 158))
        # Dos almohadas mullidas
        draw_iso_box(s, cx - 22, cy - 25, 0.42, 0.42, 8, (250, 250, 254), (216, 222, 234), (190, 198, 214))
        draw_iso_box(s, cx - 14, cy - 21, 0.40, 0.40, 8, (236, 242, 252), (204, 212, 228), (180, 188, 206))
        return s, cx, cy

    if kind == "desk_pro":
        s = PixelSurface(96, 88)
        cx, cy = 48, 62
        # Patas metálicas oscuras con acento LED cian
        draw_iso_box(s, cx - 14, cy - 2, 0.38, 0.74, 22, (48, 54, 68), (38, 42, 54), (28, 32, 42))
        draw_iso_box(s, cx + 15, cy + 8, 0.34, 0.74, 22, (48, 54, 68), (38, 42, 54), (28, 32, 42))
        # Cubierta gamer negra + tira LED cian/magenta frontal
        draw_iso_box(s, cx, cy - 18, 1.38, 0.82, 6, (44, 48, 60), (32, 36, 46), (22, 26, 34))
        s.line(cx - 22, cy - 20, cx, cy - 9, (74, 228, 246))
        s.line(cx, cy - 9, cx + 22, cy - 20, (226, 84, 198))
        # Monitor panorámico dual con pantalla RGB
        draw_iso_box(s, cx - 6, cy - 26, 0.12, 0.54, 20, (52, 58, 72), (82, 224, 212), (42, 48, 60))
        draw_iso_box(s, cx + 8, cy - 24, 0.10, 0.34, 16, (52, 58, 72), (218, 92, 196), (42, 48, 60))
        # Teclado iluminado + audífonos
        draw_iso_box(s, cx + 4, cy - 22, 0.36, 0.22, 2, (36, 40, 52), (112, 236, 178), (28, 32, 42))
        s.fill_rect(cx + 16, cy - 24, 6, 4, (224, 82, 152))
        return s, cx, cy

    if kind == "shower":
        s = PixelSurface(78, 106)
        cx, cy = 39, 82
        # Plato base de cerámica con rejilla de desagüe
        draw_iso_box(s, cx, cy, 0.86, 0.86, 9, (238, 246, 250), (186, 210, 224), (154, 180, 196))
        s.fill_rect(cx - 2, cy - 8, 5, 3, (112, 126, 140))
        # Pared azulejo trasera (NW) + mampara vidrio lateral (NE) con reflejos
        draw_iso_box(s, cx - 14, cy - 12, 0.14, 0.82, 54, (224, 238, 246), (176, 214, 232), (144, 188, 208))
        draw_iso_box(s, cx + 12, cy - 16, 0.82, 0.14, 54, (216, 240, 250), (168, 222, 244), (132, 190, 216))
        s.line(cx - 2, cy - 58, cx + 10, cy - 42, (236, 250, 255))
        s.line(cx + 2, cy - 54, cx + 14, cy - 38, (236, 250, 255))
        # Grifería cromada + llaves fría/caliente + jabonera rosa
        s.fill_rect(cx - 10, cy - 36, 6, 4, (198, 208, 220))
        s.px(cx - 10, cy - 35, (72, 152, 236))
        s.px(cx - 5, cy - 35, (226, 78, 72))
        s.fill_rect(cx - 10, cy - 26, 7, 3, (236, 242, 248))
        s.fill_rect(cx - 9, cy - 28, 4, 2, (236, 128, 168))
        # Tubo vertical + alcachofa plateada + chorros de agua/burbujas
        s.fill_rect(cx - 6, cy - 56, 2, 22, (198, 208, 220))
        s.fill_rect(cx - 6, cy - 58, 11, 3, (214, 222, 232))
        s.fill_rect(cx + 2, cy - 55, 6, 4, (142, 216, 246))
        for dx, dy in ((0, -47), (4, -42), (7, -45), (1, -35), (5, -30), (3, -22), (7, -18)):
            s.fill_rect(cx + dx, cy + dy, 2, 4, (104, 206, 246))
        s.fill_rect(cx - 2, cy - 12, 3, 3, (226, 248, 255))
        return s, cx, cy

    if kind == "sink":
        s = PixelSurface(74, 96)
        cx, cy = 37, 72
        # Mueble base con cajones y tiradores plateados
        draw_iso_box(s, cx, cy, 0.82, 0.72, 24, (206, 216, 226), (166, 182, 198), (134, 152, 168))
        s.line(cx + 2, cy - 11, cx + 22, cy - 21, (108, 124, 140))
        s.fill_rect(cx + 10, cy - 19, 3, 2, (236, 242, 248))
        s.fill_rect(cx + 10, cy - 9, 3, 2, (236, 242, 248))
        # Cubierta porcelana + poza azulada + llave cromada
        draw_iso_box(s, cx, cy - 22, 0.84, 0.74, 5, (246, 250, 254), (214, 226, 238), (186, 202, 216))
        s.fill_rect(cx - 6, cy - 29, 13, 5, (106, 198, 236))
        s.fill_rect(cx - 4, cy - 28, 6, 2, (176, 232, 252))
        s.fill_rect(cx - 2, cy - 35, 3, 6, (198, 208, 220))
        # Vaso con cepillo y jabón líquido
        s.fill_rect(cx + 9, cy - 33, 4, 6, (88, 184, 156))
        s.fill_rect(cx + 10, cy - 37, 2, 4, (236, 98, 136))
        # Espejo con marco metálico + destellos diagonales
        draw_iso_box(s, cx - 8, cy - 36, 0.74, 0.10, 30, (214, 228, 240), (168, 214, 242), (124, 174, 206))
        s.line(cx - 4, cy - 58, cx + 6, cy - 46, (242, 252, 255))
        s.line(cx + 2, cy - 60, cx + 10, cy - 50, (242, 252, 255))
        return s, cx, cy

    if kind == "bookshelf":
        s = PixelSurface(92, 108)
        cx, cy = 46, 84
        # Estructura de madera alta con cornisa
        draw_iso_box(s, cx, cy, 1.35, 0.65, 62, (158, 106, 66), (126, 82, 50), (96, 62, 36))
        draw_iso_box(s, cx, cy - 60, 1.40, 0.70, 4, (178, 124, 78), (140, 94, 58), (108, 70, 42))
        # Cara izquierda (SW, de w->s) tiene vector (+gx) = (+22, +11) -> 4 repisas oscuras con libros encajados
        book_cols = ((216, 74, 72), (74, 168, 108), (74, 134, 206), (242, 198, 66), (182, 92, 162), (224, 132, 62))
        for shelf_idx, oy in enumerate((-52, -39, -26, -13)):
            sx0, sy0 = cx - 29, cy + oy + 8
            sx1, sy1 = cx + 8, cy + oy + 26
            s.line(sx0, sy0, sx1, sy1, (58, 38, 24))
            for i in range(7):
                t = i / 7.0
                bx = int(sx0 + (sx1 - sx0) * t) + 1
                by = int(sy0 + (sy1 - sy0) * t) - 7
                bh = 6 + ((shelf_idx + i) % 3)
                bc = book_cols[(shelf_idx * 2 + i) % len(book_cols)]
                s.fill_rect(bx, by + (8 - bh), 4, bh, bc)
                if (shelf_idx + i) % 2 == 0:
                    s.fill_rect(bx, by + 4, 4, 1, (248, 224, 112))
        # Globo/trofeo en la cima
        draw_iso_box(s, cx + 6, cy - 64, 0.24, 0.24, 8, (98, 178, 224), (72, 148, 196), (54, 116, 158))
        return s, cx, cy

    if kind == "shop_counter":
        s = PixelSurface(112, 96)
        cx, cy = 56, 70
        # Base con franja rayada estilo bazar retro rojo/crema
        draw_iso_box(s, cx, cy, 1.84, 0.80, 26, (206, 126, 62), (168, 94, 42), (134, 72, 30))
        for stripe_i in range(0, 6, 2):
            sx0 = cx + 2 + stripe_i * 5
            sy0 = cy - 2 - stripe_i * 2
            s.fill_rect(sx0, sy0 - 18, 4, 16, (218, 72, 66))
        draw_iso_box(s, cx, cy - 24, 1.90, 0.86, 5, (248, 232, 196), (218, 198, 158), (188, 168, 130))
        # Caja registradora con pantalla verde
        draw_iso_box(s, cx - 16, cy - 30, 0.42, 0.36, 13, (88, 98, 114), (68, 76, 92), (52, 58, 72))
        s.fill_rect(cx - 14, cy - 39, 7, 4, (112, 238, 148))
        # Vitrina de cristal con mini patineta + cartucho retro + trofeo
        draw_iso_box(s, cx + 16, cy - 16, 0.62, 0.44, 14, (208, 240, 250), (174, 218, 234), (144, 192, 212))
        s.fill_rect(cx + 9, cy - 22, 8, 3, (236, 96, 68))  # mini patineta
        s.fill_rect(cx + 18, cy - 26, 6, 6, (108, 86, 186))  # cartucho
        s.fill_rect(cx + 12, cy - 28, 4, 5, (250, 210, 68))  # trofeo
        return s, cx, cy

    if kind == "wardrobe":
        s = PixelSurface(74, 102)
        cx, cy = 37, 78
        # Ropero de madera cálida con cornisa superior, paneles rebajados, bisagras y caja arriba
        draw_iso_box(s, cx, cy, 0.76, 0.86, 54, (168, 118, 74), (134, 90, 54), (106, 70, 40))
        draw_iso_box(s, cx, cy - 52, 0.82, 0.92, 5, (192, 138, 88), (150, 102, 62), (120, 80, 46))
        # Caja decorativa encima del ropero
        draw_iso_box(s, cx - 2, cy - 58, 0.42, 0.36, 9, (214, 166, 112), (182, 138, 88), (152, 112, 70))
        # División vertical de puertas y paneles rebajados en cara SE
        s.line(cx + 12, cy - 42, cx + 12, cy + 1, OUTLINE)
        s.line(cx + 4, cy - 37, cx + 10, cy - 40, (78, 50, 28))
        s.line(cx + 4, cy - 8, cx + 10, cy - 11, (78, 50, 28))
        s.line(cx + 15, cy - 42, cx + 21, cy - 45, (78, 50, 28))
        s.line(cx + 15, cy - 13, cx + 21, cy - 16, (78, 50, 28))
        # Bisagras + manijas doradas sombreadas
        s.fill_rect(cx + 2, cy - 36, 2, 3, (198, 198, 208))
        s.fill_rect(cx + 2, cy - 14, 2, 3, (198, 198, 208))
        s.fill_rect(cx + 9, cy - 24, 2, 4, (248, 210, 76))
        s.fill_rect(cx + 14, cy - 26, 2, 4, (248, 210, 76))
        return s, cx, cy

    if kind == "wardrobe_pro":
        s = PixelSurface(74, 102)
        cx, cy = 37, 78
        draw_iso_box(s, cx, cy, 0.76, 0.86, 54, (74, 82, 102), (56, 62, 78), (42, 48, 62))
        draw_iso_box(s, cx, cy - 52, 0.82, 0.92, 5, (92, 102, 126), (68, 76, 94), (50, 56, 72))
        # Espejo de cuerpo entero con focos LED alrededor
        s.fill_poly([(cx + 3, cy - 42), (cx + 21, cy - 51), (cx + 21, cy - 8), (cx + 3, cy + 1)], (152, 214, 242))
        s.line(cx + 5, cy - 34, cx + 18, cy - 18, (238, 250, 255))
        for ly_off in (-40, -30, -20, -10):
            s.fill_rect(cx + 1, cy + ly_off, 2, 2, (254, 244, 182))
            s.fill_rect(cx + 22, cy + ly_off - 9, 2, 2, (254, 244, 182))
        s.fill_rect(cx + 19, cy - 26, 2, 4, (248, 210, 76))
        return s, cx, cy

    if kind == "trash_bin":
        s = PixelSurface(58, 70)
        cx, cy = 29, 52
        draw_iso_box(s, cx, cy, 0.48, 0.48, 22, (74, 82, 96), (118, 128, 144), (90, 98, 114))
        # Nervaduras metálicas laterales
        for rx_o, ry_o in ((-7, -4), (-3, -2), (5, -4), (9, -6)):
            s.line(cx + rx_o, cy - 18 + ry_o, cx + rx_o, cy - 4 + ry_o, (68, 76, 88))
        # Bolsa negra doblada en el borde + papel/lata asomando
        draw_iso_box(s, cx, cy - 20, 0.54, 0.54, 5, (38, 42, 52), (28, 32, 40), (20, 22, 30))
        s.fill_rect(cx - 5, cy - 28, 5, 5, (236, 238, 242))  # bola de papel
        s.fill_rect(cx + 1, cy - 27, 4, 4, (216, 72, 72))    # lata
        return s, cx, cy

    if kind == "tekko_console":
        s = PixelSurface(76, 86)
        cx, cy = 38, 62
        # Mesita retro con estante inferior y cartuchos
        draw_iso_box(s, cx, cy, 0.66, 0.58, 15, (142, 98, 64), (112, 74, 48), (86, 56, 36))
        s.fill_rect(cx + 4, cy - 8, 4, 5, (226, 78, 72))
        s.fill_rect(cx + 9, cy - 10, 4, 5, (82, 186, 128))
        s.fill_rect(cx + 14, cy - 12, 4, 5, (246, 206, 72))
        # TV CRT retro + antenas + mini escena pixelada brillante
        draw_iso_box(s, cx - 3, cy - 17, 0.52, 0.40, 22, (84, 92, 110), (66, 74, 88), (50, 56, 70))
        s.line(cx - 6, cy - 39, cx - 12, cy - 49, (186, 194, 208))
        s.line(cx - 4, cy - 39, cx + 3, cy - 50, (186, 194, 208))
        s.fill_poly([(cx - 1, cy - 33), (cx + 14, cy - 40), (cx + 14, cy - 25), (cx - 1, cy - 18)], (72, 186, 232))
        s.fill_rect(cx + 2, cy - 27, 4, 5, (250, 224, 82))
        s.fill_rect(cx + 8, cy - 32, 3, 4, (112, 228, 134))
        # Consola portátil TEKKO al frente
        draw_iso_box(s, cx + 10, cy - 12, 0.28, 0.20, 4, (58, 62, 76), (42, 46, 58), (30, 34, 44))
        s.px(cx + 9, cy - 15, (226, 72, 72))
        s.px(cx + 12, cy - 16, (98, 228, 134))
        return s, cx, cy

    if kind == "clutter_cans":
        s = PixelSurface(56, 46)
        cx, cy = 28, 30
        s.fill_ellipse(cx, cy + 2, 14, 6, SHADOW_COL)
        for ox, oy, col in ((-8, 0, (218, 68, 68)), (6, -3, (68, 148, 228)), (0, 4, (86, 202, 114))):
            draw_iso_box(s, cx + ox, cy + oy, 0.22, 0.22, 8, (236, 240, 246), col, shade(col, 0.70))
            s.px(cx + ox, cy + oy - 8, (186, 194, 208))  # anilla
            s.fill_rect(cx + ox - 2, cy + oy - 5, 1, 3, (252, 252, 255))  # brillo
        return s, cx, cy

    if kind == "clutter_clothes":
        s = PixelSurface(58, 46)
        cx, cy = 29, 30
        s.fill_ellipse(cx, cy + 2, 16, 7, SHADOW_COL)
        blob = PixelSurface(58, 46)
        blob.fill_ellipse(cx - 6, cy, 10, 5, (72, 126, 186))
        blob.fill_ellipse(cx + 6, cy + 1, 9, 5, (218, 96, 116))
        blob.fill_ellipse(cx, cy - 4, 8, 4, (242, 228, 172))
        # Calcetín blanco suelto con franja roja
        blob.fill_rect(cx + 12, cy + 2, 5, 3, (244, 244, 248))
        blob.px(cx + 13, cy + 2, (214, 72, 72))
        blob.outline(OUTLINE)
        s.blit(blob, 0, 0)
        return s, cx, cy

    if kind == "clutter_box":
        s = PixelSurface(60, 48)
        cx, cy = 30, 32
        s.fill_ellipse(cx, cy + 2, 17, 8, SHADOW_COL)
        draw_iso_box(s, cx, cy, 0.60, 0.48, 5, (216, 182, 128), (182, 146, 98), (150, 116, 74))
        # Tapa entreabierta + rebanada de queso y pepperoni visible
        s.fill_poly([(cx - 10, cy - 8), (cx + 2, cy - 14), (cx + 10, cy - 10), (cx - 2, cy - 4)], (246, 206, 76))
        s.px(cx - 2, cy - 9, (198, 58, 48))
        s.px(cx + 2, cy - 10, (198, 58, 48))
        s.line(cx - 12, cy - 6, cx, cy - 15, (186, 148, 98))
        return s, cx, cy

    if kind == "dog":
        s = PixelSurface(60, 58)
        cx, cy = 30, 44
        s.fill_ellipse(cx, cy + 2, 13, 5, SHADOW_COL)
        pet = PixelSurface(60, 58)
        # Cuerpo caramelo/crema Habbo + patitas + colita alegre
        pet.fill_rect(cx - 13, cy - 15, 4, 7, (192, 136, 78))
        pet.fill_ellipse(cx - 2, cy - 8, 9, 7, (214, 158, 96))
        pet.fill_ellipse(cx + 1, cy - 6, 5, 4, (244, 224, 188))
        pet.fill_rect(cx - 8, cy - 5, 4, 8, (186, 132, 76))
        pet.fill_rect(cx + 1, cy - 4, 4, 8, (226, 174, 114))
        # Collar rojo con plaquita dorada
        pet.fill_rect(cx + 1, cy - 15, 11, 3, (218, 58, 58))
        pet.fill_rect(cx + 7, cy - 13, 3, 3, (250, 214, 72))
        # Cabecita, orejas caídas sombreadas, ojitos con brillo y lengüita rosa
        pet.fill_ellipse(cx + 6, cy - 21, 8, 6, (224, 168, 108))
        pet.fill_rect(cx + 0, cy - 25, 4, 8, (148, 96, 50))
        pet.fill_rect(cx + 11, cy - 25, 4, 8, (148, 96, 50))
        pet.fill_rect(cx + 6, cy - 22, 2, 2, (24, 24, 34))
        pet.px(cx + 6, cy - 22, (255, 255, 255))
        pet.fill_rect(cx + 10, cy - 22, 2, 2, (24, 24, 34))
        pet.px(cx + 10, cy - 22, (255, 255, 255))
        pet.fill_rect(cx + 9, cy - 19, 3, 2, (28, 24, 24))
        pet.fill_rect(cx + 9, cy - 17, 2, 2, (238, 108, 136))
        pet.outline(OUTLINE)
        s.blit(pet, 0, 0)
        return s, cx, cy

    # Fallback genérico
    s = PixelSurface(64, 64)
    draw_iso_box(s, 32, 46, 0.7, 0.7, 22, (160, 165, 178))
    return s, 32, 46


def build_dog_anim_frames() -> dict[str, list[tuple[PixelSurface, int, int]]]:
    """Carga los 4 frames editables del perrito (dog, dog_f1..f3) en SE y SW desde modular_chars.json.

    Si algún frame no existe en el pack modular, cae al generador procedural desde dog.
    """
    from .art_modular import build_modular_furniture_sprite

    custom_frames: list[tuple[PixelSurface, int, int]] = []
    for fid in ("dog", "dog_f1", "dog_f2", "dog_f3"):
        sp = build_modular_furniture_sprite(fid)
        if sp is None:
            custom_frames = []
            break
        custom_frames.append(sp)

    if len(custom_frames) == 4:
        sw_custom = [
            (surf.flip_h(), surf.w - 1 - ax, ay)
            for surf, ax, ay in custom_frames
        ]
        return {"SE": custom_frames, "SW": sw_custom}

    base, ax, ay = build_furniture_sprite("dog")
    w, h = base.w, base.h

    # Separar sombra suave del suelo (fija) y silueta opaca del perrito
    shadow = PixelSurface(w, h)
    body_pixels: list[tuple[int, int, tuple[int, int, int, int]]] = []
    buf = base.buf
    for y in range(h):
        for x in range(w):
            i = (y * w + x) * 4
            a = buf[i + 3]
            if a == 0:
                continue
            col = (buf[i], buf[i + 1], buf[i + 2], a)
            if a < 255:
                shadow.px(x, y, col)
            else:
                body_pixels.append((x, y, col))

    # 4 poses continuas sin cortes internos:
    # f0: reposo | f1: saltito alegre (cuerpo entero dy=-1, punta de cola +1px arriba)
    # f2: reposo | f3: meneo de cola + cabeza 1px adelante (cuello continuo)
    specs = (
        (0, 0, 0),
        (-1, 1, 0),
        (0, 0, 0),
        (0, -1, 0),
    )
    se_frames: list[tuple[PixelSurface, int, int]] = []
    sw_frames: list[tuple[PixelSurface, int, int]] = []
    for body_dy, tail_dx, tail_dy in specs:
        if body_dy == 0 and tail_dx == 0 and tail_dy == 0:
            surf = base
        else:
            surf = PixelSurface(w, h)
            surf.blit(shadow, 0, 0)
            # 1) Primero el cuerpo completo (sin la punta superior de la cola) con desplazamiento uniforme
            for x, y, col in body_pixels:
                if x <= 17 and y <= 34:
                    continue
                ny = y + body_dy
                if 0 <= ny < h:
                    surf.px(x, ny, col)
            # 2) Luego la punta de la cola anclada a su base (sin huecos en la unión)
            for x, y, col in body_pixels:
                if not (x <= 17 and y <= 34):
                    continue
                # Desplazamiento progresivo: 0 en la base (y=34), completo en la punta (y<=28)
                t = max(0.0, min(1.0, (34 - y) / 6.0))
                nx = x + int(round(tail_dx * t))
                ny = y + body_dy + int(round(tail_dy * t))
                if 0 <= nx < w and 0 <= ny < h:
                    surf.px(nx, ny, col)
        se_frames.append((surf, ax, ay))
        fsurf = surf.flip_h()
        sw_frames.append((fsurf, w - 1 - ax, ay))

    return {"SE": se_frames, "SW": sw_frames}


def render_room_background(room: dict) -> tuple[PixelSurface, int, int]:
    """Pre-renderiza suelo, losa flotante, paredes, ventanas, pósters y puertas.

    Devuelve (PixelSurface 640x480, origin_x, origin_y).
    """
    w = int(room["width"])
    h = int(room["height"])
    has_walls = bool(room.get("has_walls", True))
    bg_col = rgba(tuple(room.get("bg_color", (24, 30, 44))))

    iso_w = (w + h) * HALF_W + 128
    iso_h = (w + h) * HALF_H + (WALL_H if has_walls else 24) + 160
    surf_w = max(640, iso_w)
    surf_h = max(480, iso_h)
    surf = PixelSurface(surf_w, surf_h, bg_col)

    # Fondo sutil con franjas diagonales/degradado suave (como lobby Habbo oscuro)
    top_tint = shade(bg_col, 1.25)
    for y in range(0, 220, 4):
        t = 1.0 - (y / 220.0)
        surf.fill_rect(0, y, surf_w, 4, mix(bg_col, top_tint, t * 0.55))

    # Centrar sala isométrica dejando aire arriba para HUD (44px) y paredes
    total_h = (w + h) * HALF_H
    origin_x = surf_w // 2 + int((h - w) * HALF_W * 0.5)
    if surf_w == 640 and surf_h == 480:
        origin_y = 258 - total_h // 2 + 28
    else:
        origin_y = (surf_h - total_h) // 2 + (36 if has_walls else 16)
    wall_col = rgba(tuple(room.get("wall_color", (222, 214, 196))))
    wall_n = shade(wall_col, 0.94)
    wall_w = shade(wall_col, 0.80)
    wall_top = shade(wall_col, 1.08)
    trim_col = rgba(tuple(room.get("trim_color", (134, 98, 66))))

    # 1) PAREDES CORTADAS ESTILO HABBO (borde norte gy=0 y borde oeste gx=0)
    if has_walls:
        thickness = 10
        # Pared Norte (a lo largo de gx = 0..w-1, borde gy = 0)
        p_nw = grid_to_iso(-0.5, -0.5, origin_x, origin_y)
        p_ne = grid_to_iso(w - 0.5, -0.5, origin_x, origin_y)
        p_sw = grid_to_iso(-0.5, h - 0.5, origin_x, origin_y)

        # Cara interior pared Norte (va de p_nw a p_ne)
        surf.fill_poly(
            [
                (p_nw[0], p_nw[1] - WALL_H),
                (p_ne[0], p_ne[1] - WALL_H),
                p_ne,
                p_nw,
            ],
            wall_n,
        )
        # Rodapié pared Norte
        surf.fill_poly(
            [
                (p_nw[0], p_nw[1] - 8),
                (p_ne[0], p_ne[1] - 8),
                p_ne,
                p_nw,
            ],
            shade(trim_col, 0.96),
        )
        # Grosor superior pared Norte
        surf.fill_poly(
            [
                (p_nw[0] - thickness, p_nw[1] - WALL_H - thickness // 2),
                (p_ne[0] - thickness, p_ne[1] - WALL_H - thickness // 2),
                (p_ne[0], p_ne[1] - WALL_H),
                (p_nw[0], p_nw[1] - WALL_H),
            ],
            wall_top,
        )

        # Cara interior pared Oeste (va de p_nw a p_sw)
        surf.fill_poly(
            [
                (p_sw[0], p_sw[1] - WALL_H),
                (p_nw[0], p_nw[1] - WALL_H),
                p_nw,
                p_sw,
            ],
            wall_w,
        )
        # Rodapié pared Oeste
        surf.fill_poly(
            [
                (p_sw[0], p_sw[1] - 8),
                (p_nw[0], p_nw[1] - 8),
                p_nw,
                p_sw,
            ],
            shade(trim_col, 0.80),
        )
        # Grosor superior pared Oeste
        surf.fill_poly(
            [
                (p_sw[0] - thickness, p_sw[1] - WALL_H - thickness // 2),
                (p_nw[0] - thickness, p_nw[1] - WALL_H - thickness // 2),
                (p_nw[0], p_nw[1] - WALL_H),
                (p_sw[0], p_sw[1] - WALL_H),
            ],
            wall_top,
        )
        # Borde lateral izquierdo cortado de pared Oeste
        surf.fill_poly(
            [
                (p_sw[0] - thickness, p_sw[1] - WALL_H - thickness // 2),
                (p_sw[0], p_sw[1] - WALL_H),
                p_sw,
                (p_sw[0] - thickness, p_sw[1] - thickness // 2),
            ],
            shade(wall_w, 0.72),
        )

        # Decoración de paredes (ventanas, pósters, reloj)
        for deco in room.get("wall_decos", []):
            side = deco.get("side", "north")
            pos = float(deco.get("pos", 1.5))
            dkind = deco.get("kind", "poster")
            if side == "north":
                bx, by = grid_to_iso(pos, -0.5, origin_x, origin_y)
                dx_u, dy_u = 18, 9
            else:
                bx, by = grid_to_iso(-0.5, pos, origin_x, origin_y)
                dx_u, dy_u = -18, 9
            if dkind == "window":
                # Ventana isométrica con cielo soleado
                pts = [
                    (bx - dx_u, by - 56 - dy_u),
                    (bx + dx_u, by - 56 + dy_u),
                    (bx + dx_u, by - 20 + dy_u),
                    (bx - dx_u, by - 20 - dy_u),
                ]
                surf.fill_poly(pts, (132, 206, 244))
                # Marco
                for i in range(4):
                    surf.line(*pts[i], *pts[(i + 1) % 4], trim_col)
                surf.line(bx, by - 56, bx, by - 20, trim_col)
                surf.line(bx - dx_u, by - 38 - dy_u, bx + dx_u, by - 38 + dy_u, trim_col)
            elif dkind == "poster" or dkind == "poster_gender":
                custom_poster = None
                if dkind == "poster_gender":
                    from .art_modular import build_modular_furniture_sprite

                    gender = room.get("_player_gender", "hombre")
                    custom_poster = build_modular_furniture_sprite(f"poster_{gender}_{side}")
                if custom_poster is not None:
                    p_surf, p_ax, p_ay = custom_poster
                    surf.blit(p_surf, bx - p_ax, by - p_ay)
                    continue
                if dkind == "poster_gender":
                    gender = room.get("_player_gender", "hombre")
                    if gender == "mujer":
                        pcol = (196, 78, 152, 255) if side == "north" else (68, 174, 186, 255)
                        stripe_col = (252, 232, 206, 255)
                        accent_col = (248, 146, 198, 255)
                    else:
                        pcol = (218, 76, 68, 255) if side == "north" else (52, 116, 214, 255)
                        stripe_col = (254, 224, 96, 255)
                        accent_col = (250, 156, 72, 255)
                else:
                    pcol = rgba(tuple(deco.get("color", (222, 86, 82))))
                    stripe_col = (248, 232, 122)
                    accent_col = shade(pcol, 1.25)
                pts = [
                    (bx - dx_u // 2, by - 55 - dy_u // 2),
                    (bx + dx_u // 2, by - 55 + dy_u // 2),
                    (bx + dx_u // 2, by - 23 + dy_u // 2),
                    (bx - dx_u // 2, by - 23 - dy_u // 2),
                ]
                surf.fill_poly(pts, pcol)
                # Silueta gráfica central distintiva según género
                surf.fill_rect(bx - 3, by - 45, 7, 10, accent_col)
                surf.fill_rect(bx - 2, by - 48, 5, 4, stripe_col)
                surf.line(bx - dx_u // 3, by - 31 - dy_u // 3, bx + dx_u // 3, by - 31 + dy_u // 3, stripe_col)
                for i in range(4):
                    surf.line(*pts[i], *pts[(i + 1) % 4], OUTLINE)
            elif dkind == "menu_board":
                pts = [
                    (bx - dx_u, by - 56 - dy_u),
                    (bx + dx_u, by - 56 + dy_u),
                    (bx + dx_u, by - 26 + dy_u),
                    (bx - dx_u, by - 26 - dy_u),
                ]
                surf.fill_poly(pts, (34, 58, 46))
                for i in range(4):
                    surf.line(*pts[i], *pts[(i + 1) % 4], trim_col)
                for off in (-48, -40, -33):
                    surf.line(bx - dx_u + 4, by + off - dy_u + 2, bx + dx_u - 4, by + off + dy_u - 2, (238, 236, 212))

        # Decorativos evolutivos del Cuarto 204 (según mejoras compradas)
        owned_up = room.get("_owned_upgrades", [])
        if room.get("id") == "dorm" and owned_up:
            if "poster_retro" in owned_up:
                from .art_modular import build_modular_furniture_sprite

                bx, by = grid_to_iso(3.5, -0.5, origin_x, origin_y)
                custom_pr = build_modular_furniture_sprite("poster_retro")
                if custom_pr is not None:
                    pr_surf, pr_ax, pr_ay = custom_pr
                    surf.blit(pr_surf, bx - pr_ax, by - pr_ay)
                else:
                    pts = [(bx - 10, by - 55), (bx + 10, by - 45), (bx + 10, by - 16), (bx - 10, by - 26)]
                    surf.fill_poly(pts, (56, 98, 178))
                    for i in range(4):
                        surf.line(*pts[i], *pts[(i + 1) % 4], (248, 208, 72))
                    surf.fill_rect(bx - 4, by - 44, 8, 8, (252, 224, 92))
                    surf.fill_rect(bx - 2, by - 42, 4, 4, (226, 78, 82))
            if "lampara_lava" in owned_up:
                lx, ly = grid_to_iso(0.0, 0.0, origin_x, origin_y)
                surf.fill_ellipse(lx + 10, ly - 24, 20, 20, (250, 128, 56, 65))
                surf.fill_rect(lx + 6, ly - 35, 8, 16, (242, 118, 48))
                surf.fill_rect(lx + 8, ly - 32, 4, 4, (254, 232, 96))
                surf.fill_rect(lx + 7, ly - 25, 3, 3, (254, 214, 72))
                surf.fill_rect(lx + 5, ly - 19, 10, 6, (88, 96, 112))
                surf.fill_rect(lx + 6, ly - 37, 8, 2, (118, 128, 144))

        # Contornos nítidos de paredes
        surf.line(p_nw[0], p_nw[1] - WALL_H, p_nw[0], p_nw[1], OUTLINE)
        surf.line(p_nw[0], p_nw[1] - WALL_H, p_ne[0], p_ne[1] - WALL_H, OUTLINE)
        surf.line(p_nw[0], p_nw[1] - WALL_H, p_sw[0], p_sw[1] - WALL_H, OUTLINE)
        surf.line(p_ne[0], p_ne[1] - WALL_H, p_ne[0], p_ne[1], OUTLINE)
        surf.line(p_sw[0], p_sw[1] - WALL_H, p_sw[0], p_sw[1], OUTLINE)

        # Marcos de puerta en paredes Norte (gy==0) y Oeste (gx==0) para salidas conectadas
        for door in room.get("doors", []):
            dx_d, dy_d = int(door["x"]), int(door["y"])
            if dy_d == 0:
                bx, by = grid_to_iso(dx_d, -0.5, origin_x, origin_y)
                pts = [(bx - 16, by - 58 - 8), (bx + 16, by - 58 + 8), (bx + 16, by + 8), (bx - 16, by - 8)]
                surf.fill_poly(pts, shade(trim_col, 0.62))
                inner = [(bx - 12, by - 53 - 6), (bx + 12, by - 53 + 6), (bx + 12, by + 6), (bx - 12, by - 6)]
                surf.fill_poly(inner, (28, 22, 30, 255))
                for i in range(4):
                    surf.line(*pts[i], *pts[(i + 1) % 4], OUTLINE)
                # Pomo dorado sutil en puerta
                surf.fill_rect(bx + 6, by - 24, 3, 3, (243, 168, 51, 255))
            elif dx_d == 0:
                bx, by = grid_to_iso(-0.5, dy_d, origin_x, origin_y)
                pts = [(bx - 16, by - 58 + 8), (bx + 16, by - 58 - 8), (bx + 16, by - 8), (bx - 16, by + 8)]
                surf.fill_poly(pts, shade(trim_col, 0.56))
                inner = [(bx - 12, by - 53 + 6), (bx + 12, by - 53 - 6), (bx + 12, by - 6), (bx - 12, by + 6)]
                surf.fill_poly(inner, (24, 18, 28, 255))
                for i in range(4):
                    surf.line(*pts[i], *pts[(i + 1) % 4], OUTLINE)
                surf.fill_rect(bx - 8, by - 24, 3, 3, (243, 168, 51, 255))

    # 2) SUELO ISOMÉTRICO + LOSA FLOTANTE HABBO
    floor_style = room.get("floor_style", "wood")
    c_a = rgba(tuple(room.get("floor_color_a", (202, 166, 118))))
    c_b = rgba(tuple(room.get("floor_color_b", (188, 152, 106))))
    path_tiles = {tuple(p) for p in room.get("path_tiles", [])}
    door_tiles = {(int(d["x"]), int(d["y"])): d for d in room.get("doors", [])}

    for gy in range(h):
        for gx in range(w):
            cx, cy = grid_to_iso(gx, gy, origin_x, origin_y)
            if (gx, gy) in path_tiles:
                col = (196, 192, 178, 255) if (gx + gy) % 2 == 0 else (182, 178, 164, 255)
            elif floor_style == "checker":
                col = c_a if (gx + gy) % 2 == 0 else c_b
            elif floor_style == "grass":
                col = c_a if (gx * 3 + gy * 5) % 2 == 0 else c_b
            else:  # wood
                col = c_a if gx % 2 == 0 else c_b

            seam = shade(col, 0.84)
            draw_iso_diamond(surf, cx, cy, col, seam)

            # Tapete de puerta iluminado
            if (gx, gy) in door_tiles:
                draw_iso_diamond(surf, cx, cy, (242, 196, 74, 255), (156, 110, 28, 255), w=46, h=23)
                draw_iso_diamond(surf, cx, cy, (252, 224, 128, 255), None, w=26, h=13)

            # Grosor de losa en bordes frontales (gy == h-1 y gx == w-1)
            if gy == h - 1:
                surf.fill_poly(
                    [(cx - HALF_W, cy), (cx, cy + HALF_H), (cx, cy + HALF_H + SLAB_H), (cx - HALF_W, cy + SLAB_H)],
                    shade(col, 0.62),
                )
                surf.line(cx - HALF_W, cy + SLAB_H, cx, cy + HALF_H + SLAB_H, OUTLINE)
            if gx == w - 1:
                surf.fill_poly(
                    [(cx, cy + HALF_H), (cx + HALF_W, cy), (cx + HALF_W, cy + SLAB_H), (cx, cy + HALF_H + SLAB_H)],
                    shade(col, 0.46),
                )
                surf.line(cx, cy + HALF_H + SLAB_H, cx + HALF_W, cy + SLAB_H, OUTLINE)

    return surf, origin_x, origin_y
