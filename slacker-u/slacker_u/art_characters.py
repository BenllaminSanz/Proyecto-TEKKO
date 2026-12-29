"""Sprites de personajes estilo Habbo, retratos y vista previa de cuerpo entero."""
from __future__ import annotations

from .art_surface import OUTLINE, SHADOW_COL, PixelSurface, mix, rgba, shade


def _walk_offsets(walk_frame: int) -> tuple[int, int, int, int, int]:
    """Devuelve (bob, l_leg_dy, r_leg_dy, l_arm_dy, r_arm_dy) para 4 cuadros."""
    if walk_frame == 1:  # paso izquierdo
        return (0, -2, 1, 1, -1)
    if walk_frame == 2:  # paso medio con bob suave
        return (-1, 0, 0, 0, 0)
    if walk_frame == 3:  # paso derecho
        return (0, 1, -2, -1, 1)
    return (0, 0, 0, 0, 0)  # idle


def _draw_habbo_front_se(app: dict, walk_frame: int) -> PixelSurface:
    """Personaje estilo Habbo mirando SE (frente-derecha, vista clásica 3/4).

    Canvas 38x68, pies apoyados alrededor de (19, 60).
    """
    surf = PixelSurface(38, 68)
    body = PixelSurface(38, 68)

    skin = rgba(tuple(app.get("skin", (244, 200, 162))))
    skin_sh = shade(skin, 0.84)
    skin_hi = shade(skin, 1.07)
    hair = rgba(tuple(app.get("hair_color", (66, 44, 30))))
    hair_hi = shade(hair, 1.24)
    hair_sh = shade(hair, 0.72)
    shirt = rgba(tuple(app.get("shirt_color", (74, 144, 218))))
    shirt_sh = shade(shirt, 0.76)
    shirt_hi = shade(shirt, 1.16)
    accent = rgba(tuple(app.get("accent_color", (245, 224, 96))))
    pants = rgba(tuple(app.get("pants_color", (52, 68, 102))))
    pants_sh = shade(pants, 0.76)
    shoes = rgba(tuple(app.get("shoe_color", (235, 238, 244))))
    shoes_sh = shade(shoes, 0.72)
    hair_style = app.get("hair_style", "messy")
    outfit = app.get("outfit", "hoodie")
    glasses = bool(app.get("glasses", False))

    # Bob de caminar sutil estilo Habbo (4 cuadros)
    bob, l_leg_dy, r_leg_dy, l_arm_dy, r_arm_dy = _walk_offsets(walk_frame)

    # Sombra en el piso (va directa en surf, sin contorno negro)
    surf.fill_ellipse(19, 61, 10, 4, SHADOW_COL)

    # --- PIERNAS Y TENIS (estilo chunky Habbo) ---
    # Pierna izquierda (más atrás)
    lx = 13
    ly = 45 + l_leg_dy
    body.fill_rect(lx, ly, 5, 10, pants_sh)
    body.fill_rect(lx, ly, 2, 10, pants)
    # Tenis izquierdo
    body.fill_rect(lx, ly + 10, 6, 4, shoes)
    body.fill_rect(lx, ly + 13, 6, 1, shoes_sh)
    body.fill_rect(lx + 4, ly + 11, 2, 2, accent)

    # Pierna derecha (más adelante)
    rx = 20
    ry = 46 + r_leg_dy
    body.fill_rect(rx, ry, 5, 10, pants)
    body.fill_rect(rx + 3, ry, 2, 10, pants_sh)
    # Tenis derecho (un poco más adelantado en isométrico SE)
    body.fill_rect(rx, ry + 10, 7, 4, shoes)
    body.fill_rect(rx, ry + 13, 7, 1, shoes_sh)
    body.fill_rect(rx + 5, ry + 11, 2, 2, accent)

    # --- BRAZO TRASERO (izquierdo en pantalla) ---
    by = 30 + bob
    body.fill_rect(9, by + 2 + l_arm_dy, 4, 10, shirt_sh)
    body.fill_rect(9, by + 11 + l_arm_dy, 4, 4, skin_sh)

    # --- TORSO ---
    body.fill_rect(12, by, 14, 16, shirt)
    # Sombreado lateral derecho y borde inferior
    body.fill_rect(22, by, 4, 16, shirt_sh)
    body.fill_rect(12, by + 14, 14, 2, shirt_sh)
    body.fill_rect(13, by + 1, 4, 11, shirt_hi)

    if outfit == "hoodie":
        # Capucha/cordones + bolsillo canguro
        body.fill_rect(15, by, 8, 2, shirt_sh)
        body.fill_rect(17, by + 2, 1, 5, accent)
        body.fill_rect(21, by + 2, 1, 5, accent)
        body.fill_rect(15, by + 10, 8, 4, shirt_sh)
    elif outfit == "varsity":
        # Chamarra universitaria con mangas de color acento y franja
        body.fill_rect(9, by + 2 + l_arm_dy, 4, 9, accent)
        body.fill_rect(18, by + 1, 2, 13, accent)
        body.fill_rect(14, by + 4, 3, 3, accent)
    elif outfit == "apron":
        # Delantal de barista
        body.fill_rect(14, by + 3, 10, 13, accent)
        body.fill_rect(15, by + 1, 1, 3, accent)
        body.fill_rect(22, by + 1, 1, 3, accent)
        body.fill_rect(16, by + 7, 6, 3, shade(accent, 0.85))
    elif outfit == "sweater":
        # Suéter preppy con cuello camisa
        body.fill_rect(16, by, 6, 3, (245, 246, 250))
        body.fill_rect(18, by + 2, 2, 2, accent)
        body.fill_rect(12, by + 13, 14, 2, accent)
    else:
        # Camiseta con franja gráfica
        body.fill_rect(13, by + 5, 12, 4, accent)

    # --- BRAZO DELANTERO (derecho en pantalla, sobre torso) ---
    arm_col = accent if outfit == "varsity" else shirt
    body.fill_rect(24, by + 2 + r_arm_dy, 4, 10, arm_col)
    body.fill_rect(26, by + 2 + r_arm_dy, 2, 10, shade(arm_col, 0.78))
    body.fill_rect(24, by + 11 + r_arm_dy, 4, 4, skin)

    # --- CUELLO ---
    hy = 10 + bob
    body.fill_rect(16, hy + 18, 6, 3, skin_sh)

    # --- CABEZA HABBO (grande, redondeada, muy expresiva) ---
    # Base redondeada 18x19
    body.fill_rect(11, hy + 2, 16, 15, skin)
    body.fill_rect(13, hy + 1, 12, 17, skin)
    body.fill_rect(10, hy + 4, 18, 11, skin)
    # Volumen facial Habbo (luz arriba-izquierda, sombra derecha y mentón)
    body.fill_rect(13, hy + 2, 7, 4, skin_hi)
    body.fill_rect(24, hy + 4, 4, 11, skin_sh)
    body.fill_rect(13, hy + 16, 12, 2, skin_sh)
    # Oreja izquierda visible en vista 3/4 SE
    body.fill_rect(9, hy + 9, 2, 4, skin)
    body.fill_rect(9, hy + 11, 2, 2, skin_sh)

    # Ojos icónicos estilo Habbo (dos ojos verticales 2x3 con brillo, orientados 3/4 derecha)
    eye_col = (24, 26, 36, 255)
    body.fill_rect(16, hy + 9, 2, 3, eye_col)
    body.fill_rect(22, hy + 9, 2, 3, eye_col)
    if app.get("gender") == "mujer":
        body.px(15, hy + 9, eye_col)
        body.px(24, hy + 9, eye_col)
    body.px(16, hy + 9, (255, 255, 255))
    body.px(22, hy + 9, (255, 255, 255))
    # Mejillas suaves y sonrisa / expresión
    blush = mix(skin, (235, 110, 115), 0.35)
    body.fill_rect(14, hy + 12, 2, 1, blush)
    body.fill_rect(24, hy + 12, 2, 1, blush)
    body.fill_rect(18, hy + 14, 4, 1, shade(skin, 0.58))
    body.px(22, hy + 13, shade(skin, 0.58))

    if glasses:
        gl = (30, 34, 46, 255)
        lens = (180, 225, 245, 170)
        body.fill_rect(14, hy + 8, 5, 5, gl)
        body.fill_rect(15, hy + 9, 3, 3, lens)
        body.fill_rect(21, hy + 8, 5, 5, gl)
        body.fill_rect(22, hy + 9, 3, 3, lens)
        body.fill_rect(19, hy + 9, 2, 1, gl)
        # Re-dibujar pupilas visibles tras lentes
        body.fill_rect(16, hy + 9, 2, 2, eye_col)
        body.fill_rect(22, hy + 9, 2, 2, eye_col)

    # --- PEINADO ESTILO HABBO ---
    if hair_style == "messy":
        body.fill_rect(10, hy, 18, 6, hair)
        body.fill_rect(12, hy - 2, 13, 3, hair)
        body.fill_rect(9, hy + 2, 3, 8, hair)
        body.fill_rect(25, hy + 2, 3, 5, hair_sh)
        # Mechones desordenados
        body.fill_rect(11, hy - 3, 3, 2, hair_hi)
        body.fill_rect(16, hy - 3, 4, 2, hair_hi)
        body.fill_rect(22, hy - 2, 3, 2, hair)
        body.fill_rect(13, hy + 5, 3, 2, hair)
        body.fill_rect(18, hy + 5, 4, 2, hair)
    elif hair_style == "bob":
        body.fill_rect(9, hy - 1, 20, 7, hair)
        body.fill_rect(11, hy - 2, 16, 3, hair_hi)
        body.fill_rect(8, hy + 3, 4, 13, hair)
        body.fill_rect(26, hy + 3, 3, 12, hair_sh)
        body.fill_rect(12, hy + 5, 13, 2, hair)
        body.fill_rect(13, hy + 1, 7, 2, hair_hi)
    elif hair_style == "beanie":
        hat = rgba(tuple(app.get("hat_color", (215, 76, 68))))
        hat_sh = shade(hat, 0.76)
        hat_hi = shade(hat, 1.18)
        body.fill_rect(10, hy - 2, 18, 8, hat)
        body.fill_rect(12, hy - 4, 14, 3, hat_hi)
        body.fill_rect(9, hy + 3, 20, 3, hat_sh)
        # Mechones saliendo del gorro
        body.fill_rect(9, hy + 6, 3, 5, hair)
        body.fill_rect(25, hy + 6, 3, 4, hair_sh)
    elif hair_style == "ponytail":
        body.fill_rect(10, hy - 1, 18, 6, hair)
        body.fill_rect(12, hy - 2, 14, 3, hair_hi)
        body.fill_rect(9, hy + 2, 3, 7, hair)
        body.fill_rect(14, hy + 4, 10, 2, hair)
        # Coleta lateral izquierda
        body.fill_rect(5, hy + 4, 5, 11, hair)
        body.fill_rect(4, hy + 8, 4, 8, hair_sh)
        body.fill_rect(8, hy + 4, 2, 3, accent)
    elif hair_style == "spiky":
        body.fill_rect(10, hy, 18, 6, hair)
        body.fill_rect(9, hy + 2, 3, 7, hair)
        for sx in (11, 15, 19, 23):
            body.fill_rect(sx, hy - 4, 3, 5, hair)
            body.px(sx + 1, hy - 5, hair_hi)
        body.fill_rect(13, hy + 1, 9, 2, hair_hi)
    else:
        body.fill_rect(10, hy - 1, 18, 6, hair)
        body.fill_rect(9, hy + 2, 3, 7, hair)

    # Contorno negro 1px característico de Habbo sobre todo el cuerpo
    body.outline(OUTLINE)
    surf.blit(body, 0, 0)
    return surf


def _draw_habbo_back_ne(app: dict, walk_frame: int) -> PixelSurface:
    """Personaje estilo Habbo mirando NE (espalda-derecha)."""
    surf = PixelSurface(38, 68)
    body = PixelSurface(38, 68)

    skin = rgba(tuple(app.get("skin", (244, 200, 162))))
    skin_sh = shade(skin, 0.84)
    hair = rgba(tuple(app.get("hair_color", (66, 44, 30))))
    hair_hi = shade(hair, 1.20)
    hair_sh = shade(hair, 0.72)
    shirt = rgba(tuple(app.get("shirt_color", (74, 144, 218))))
    shirt_sh = shade(shirt, 0.76)
    shirt_hi = shade(shirt, 1.12)
    accent = rgba(tuple(app.get("accent_color", (245, 224, 96))))
    pants = rgba(tuple(app.get("pants_color", (52, 68, 102))))
    pants_sh = shade(pants, 0.76)
    shoes = rgba(tuple(app.get("shoe_color", (235, 238, 244))))
    shoes_sh = shade(shoes, 0.72)
    hair_style = app.get("hair_style", "messy")
    outfit = app.get("outfit", "hoodie")

    bob, l_leg_dy, r_leg_dy, l_arm_dy, r_arm_dy = _walk_offsets(walk_frame)

    surf.fill_ellipse(19, 61, 10, 4, SHADOW_COL)

    # Piernas
    lx, ly = 13, 46 + l_leg_dy
    body.fill_rect(lx, ly, 5, 10, pants)
    body.fill_rect(lx, ly + 10, 6, 4, shoes)
    body.fill_rect(lx, ly + 13, 6, 1, shoes_sh)

    rx, ry = 20, 45 + r_leg_dy
    body.fill_rect(rx, ry, 5, 10, pants_sh)
    body.fill_rect(rx, ry + 10, 6, 4, shoes)
    body.fill_rect(rx, ry + 13, 6, 1, shoes_sh)

    by = 30 + bob
    # Brazos
    arm_col = accent if outfit == "varsity" else shirt
    body.fill_rect(9, by + 2 + l_arm_dy, 4, 10, arm_col)
    body.fill_rect(9, by + 11 + l_arm_dy, 4, 4, skin)
    body.fill_rect(25, by + 2 + r_arm_dy, 4, 10, shade(arm_col, 0.78))
    body.fill_rect(25, by + 11 + r_arm_dy, 4, 4, skin_sh)

    # Espalda del torso
    body.fill_rect(12, by, 14, 16, shirt)
    body.fill_rect(22, by, 4, 16, shirt_sh)
    body.fill_rect(13, by + 1, 5, 12, shirt_hi)
    if outfit == "hoodie":
        # Capucha colgando atrás
        body.fill_rect(14, by, 10, 5, shirt_sh)
        body.fill_rect(15, by + 1, 7, 3, shirt_hi)
    elif outfit == "varsity":
        body.fill_rect(15, by + 4, 8, 6, accent)

    # Cabeza vista trasera (casi cubierta de cabello)
    hy = 10 + bob
    body.fill_rect(16, hy + 18, 6, 3, skin_sh)
    body.fill_rect(11, hy + 2, 16, 16, hair)
    body.fill_rect(10, hy + 4, 18, 12, hair)
    body.fill_rect(13, hy + 1, 12, 17, hair)
    body.fill_rect(13, hy + 2, 7, 5, hair_hi)
    body.fill_rect(23, hy + 4, 5, 12, hair_sh)
    # Nuca visible abajo
    body.fill_rect(14, hy + 15, 10, 3, skin_sh)

    if hair_style == "beanie":
        hat = rgba(tuple(app.get("hat_color", (215, 76, 68))))
        body.fill_rect(10, hy - 2, 18, 10, hat)
        body.fill_rect(12, hy - 4, 14, 3, shade(hat, 1.15))
        body.fill_rect(9, hy + 5, 20, 3, shade(hat, 0.76))
    elif hair_style == "bob":
        body.fill_rect(9, hy + 10, 20, 8, hair)
        body.fill_rect(23, hy + 10, 6, 8, hair_sh)
    elif hair_style == "ponytail":
        body.fill_rect(15, hy + 8, 7, 11, hair_sh)
        body.fill_rect(16, hy + 7, 5, 2, accent)
    elif hair_style == "spiky":
        for sx in (11, 15, 19, 23):
            body.fill_rect(sx, hy - 4, 3, 5, hair)

    body.outline(OUTLINE)
    surf.blit(body, 0, 0)
    return surf


def _draw_habbo_south(app: dict, walk_frame: int) -> PixelSurface:
    """Personaje estilo Habbo mirando S (frente directo hacia la cámara)."""
    surf = PixelSurface(38, 68)
    body = PixelSurface(38, 68)

    skin = rgba(tuple(app.get("skin", (244, 200, 162))))
    skin_sh = shade(skin, 0.84)
    skin_hi = shade(skin, 1.07)
    hair = rgba(tuple(app.get("hair_color", (66, 44, 30))))
    hair_hi = shade(hair, 1.24)
    hair_sh = shade(hair, 0.72)
    shirt = rgba(tuple(app.get("shirt_color", (74, 144, 218))))
    shirt_sh = shade(shirt, 0.76)
    shirt_hi = shade(shirt, 1.16)
    accent = rgba(tuple(app.get("accent_color", (245, 224, 96))))
    pants = rgba(tuple(app.get("pants_color", (52, 68, 102))))
    pants_sh = shade(pants, 0.76)
    shoes = rgba(tuple(app.get("shoe_color", (235, 238, 244))))
    shoes_sh = shade(shoes, 0.72)
    hair_style = app.get("hair_style", "messy")
    outfit = app.get("outfit", "hoodie")
    glasses = bool(app.get("glasses", False))

    bob, l_leg_dy, r_leg_dy, l_arm_dy, r_arm_dy = _walk_offsets(walk_frame)
    surf.fill_ellipse(19, 61, 10, 4, SHADOW_COL)

    # Piernas simétricas de frente
    lx, ly = 13, 46 + l_leg_dy
    body.fill_rect(lx, ly, 5, 10, pants)
    body.fill_rect(lx + 3, ly, 2, 10, pants_sh)
    body.fill_rect(lx - 1, ly + 10, 6, 4, shoes)
    body.fill_rect(lx - 1, ly + 13, 6, 1, shoes_sh)
    body.fill_rect(lx, ly + 11, 2, 2, accent)

    rx, ry = 20, 46 + r_leg_dy
    body.fill_rect(rx, ry, 5, 10, pants)
    body.fill_rect(rx + 3, ry, 2, 10, pants_sh)
    body.fill_rect(rx, ry + 10, 6, 4, shoes)
    body.fill_rect(rx, ry + 13, 6, 1, shoes_sh)
    body.fill_rect(rx + 3, ry + 11, 2, 2, accent)

    # Brazos simétricos
    by = 30 + bob
    arm_col = accent if outfit == "varsity" else shirt
    body.fill_rect(8, by + 2 + l_arm_dy, 4, 10, arm_col)
    body.fill_rect(8, by + 2 + l_arm_dy, 1, 10, shade(arm_col, 1.12))
    body.fill_rect(8, by + 11 + l_arm_dy, 4, 4, skin)

    body.fill_rect(26, by + 2 + r_arm_dy, 4, 10, shade(arm_col, 0.82))
    body.fill_rect(28, by + 2 + r_arm_dy, 2, 10, shade(arm_col, 0.72))
    body.fill_rect(26, by + 11 + r_arm_dy, 4, 4, skin_sh)

    # Torso frontal
    body.fill_rect(12, by, 14, 16, shirt)
    body.fill_rect(22, by, 4, 16, shirt_sh)
    body.fill_rect(12, by + 14, 14, 2, shirt_sh)
    body.fill_rect(13, by + 1, 4, 11, shirt_hi)

    if outfit == "hoodie":
        body.fill_rect(15, by, 8, 2, shirt_sh)
        body.fill_rect(17, by + 2, 1, 5, accent)
        body.fill_rect(20, by + 2, 1, 5, accent)
        body.fill_rect(15, by + 10, 8, 4, shirt_sh)
    elif outfit == "varsity":
        body.fill_rect(18, by + 1, 2, 13, accent)
        body.fill_rect(14, by + 4, 3, 3, accent)
    elif outfit == "apron":
        body.fill_rect(14, by + 3, 10, 13, accent)
        body.fill_rect(15, by + 1, 1, 3, accent)
        body.fill_rect(22, by + 1, 1, 3, accent)
        body.fill_rect(16, by + 7, 6, 3, shade(accent, 0.85))
    elif outfit == "sweater":
        body.fill_rect(16, by, 6, 3, (245, 246, 250))
        body.fill_rect(18, by + 2, 2, 2, accent)
        body.fill_rect(12, by + 13, 14, 2, accent)
    else:
        body.fill_rect(13, by + 5, 12, 4, accent)

    # Cuello y cabeza frontal
    hy = 10 + bob
    body.fill_rect(16, hy + 18, 6, 3, skin_sh)
    body.fill_rect(11, hy + 2, 16, 15, skin)
    body.fill_rect(13, hy + 1, 12, 17, skin)
    body.fill_rect(10, hy + 4, 18, 11, skin)
    body.fill_rect(12, hy + 2, 7, 4, skin_hi)
    body.fill_rect(25, hy + 4, 3, 11, skin_sh)
    body.fill_rect(13, hy + 16, 12, 2, skin_sh)
    # Ambas orejas visibles
    body.fill_rect(8, hy + 9, 2, 4, skin)
    body.fill_rect(28, hy + 9, 2, 4, skin_sh)

    # Ojos frontales simétricos
    eye_col = (24, 26, 36, 255)
    body.fill_rect(14, hy + 9, 2, 3, eye_col)
    body.fill_rect(22, hy + 9, 2, 3, eye_col)
    if app.get("gender") == "mujer":
        body.px(13, hy + 9, eye_col)
        body.px(24, hy + 9, eye_col)
    body.px(14, hy + 9, (255, 255, 255))
    body.px(22, hy + 9, (255, 255, 255))
    blush = mix(skin, (235, 110, 115), 0.35)
    body.fill_rect(12, hy + 12, 2, 1, blush)
    body.fill_rect(24, hy + 12, 2, 1, blush)
    body.fill_rect(17, hy + 14, 4, 1, shade(skin, 0.58))
    body.px(21, hy + 13, shade(skin, 0.58))

    if glasses:
        gl = (30, 34, 46, 255)
        lens = (180, 225, 245, 170)
        body.fill_rect(12, hy + 8, 5, 5, gl)
        body.fill_rect(13, hy + 9, 3, 3, lens)
        body.fill_rect(21, hy + 8, 5, 5, gl)
        body.fill_rect(22, hy + 9, 3, 3, lens)
        body.fill_rect(17, hy + 9, 4, 1, gl)
        body.fill_rect(14, hy + 9, 2, 2, eye_col)
        body.fill_rect(22, hy + 9, 2, 2, eye_col)

    # Peinados de frente
    if hair_style == "messy":
        body.fill_rect(10, hy, 18, 6, hair)
        body.fill_rect(12, hy - 2, 14, 3, hair)
        body.fill_rect(9, hy + 2, 2, 7, hair)
        body.fill_rect(27, hy + 2, 2, 7, hair_sh)
        body.fill_rect(11, hy - 3, 3, 2, hair_hi)
        body.fill_rect(16, hy - 3, 4, 2, hair_hi)
        body.fill_rect(22, hy - 2, 3, 2, hair)
        body.fill_rect(12, hy + 5, 3, 2, hair)
        body.fill_rect(17, hy + 5, 4, 2, hair)
        body.fill_rect(23, hy + 5, 3, 2, hair_sh)
    elif hair_style == "bob":
        body.fill_rect(9, hy - 1, 20, 7, hair)
        body.fill_rect(11, hy - 2, 16, 3, hair_hi)
        body.fill_rect(8, hy + 3, 3, 13, hair)
        body.fill_rect(27, hy + 3, 3, 13, hair_sh)
        body.fill_rect(12, hy + 5, 14, 2, hair)
    elif hair_style == "beanie":
        hat = rgba(tuple(app.get("hat_color", (215, 76, 68))))
        hat_sh = shade(hat, 0.76)
        hat_hi = shade(hat, 1.18)
        body.fill_rect(10, hy - 2, 18, 8, hat)
        body.fill_rect(12, hy - 4, 14, 3, hat_hi)
        body.fill_rect(9, hy + 3, 20, 3, hat_sh)
        body.fill_rect(9, hy + 6, 2, 5, hair)
        body.fill_rect(27, hy + 6, 2, 5, hair_sh)
    elif hair_style == "ponytail":
        body.fill_rect(10, hy - 1, 18, 6, hair)
        body.fill_rect(12, hy - 2, 14, 3, hair_hi)
        body.fill_rect(9, hy + 2, 2, 6, hair)
        body.fill_rect(27, hy + 2, 2, 6, hair_sh)
        body.fill_rect(13, hy + 4, 12, 2, hair)
        body.fill_rect(6, hy + 6, 3, 9, hair_sh)
        body.fill_rect(8, hy + 5, 2, 2, accent)
    elif hair_style == "spiky":
        body.fill_rect(10, hy, 18, 6, hair)
        body.fill_rect(9, hy + 2, 2, 6, hair)
        body.fill_rect(27, hy + 2, 2, 6, hair_sh)
        for sx in (11, 15, 19, 23):
            body.fill_rect(sx, hy - 4, 3, 5, hair)
            body.px(sx + 1, hy - 5, hair_hi)
    else:
        body.fill_rect(10, hy - 1, 18, 6, hair)
        body.fill_rect(9, hy + 2, 2, 6, hair)
        body.fill_rect(27, hy + 2, 2, 6, hair_sh)

    body.outline(OUTLINE)
    surf.blit(body, 0, 0)
    return surf


def _draw_habbo_north(app: dict, walk_frame: int) -> PixelSurface:
    """Personaje estilo Habbo mirando N (espalda directa)."""
    surf = PixelSurface(38, 68)
    body = PixelSurface(38, 68)

    skin = rgba(tuple(app.get("skin", (244, 200, 162))))
    skin_sh = shade(skin, 0.84)
    hair = rgba(tuple(app.get("hair_color", (66, 44, 30))))
    hair_hi = shade(hair, 1.20)
    hair_sh = shade(hair, 0.72)
    shirt = rgba(tuple(app.get("shirt_color", (74, 144, 218))))
    shirt_sh = shade(shirt, 0.76)
    shirt_hi = shade(shirt, 1.12)
    accent = rgba(tuple(app.get("accent_color", (245, 224, 96))))
    pants = rgba(tuple(app.get("pants_color", (52, 68, 102))))
    pants_sh = shade(pants, 0.76)
    shoes = rgba(tuple(app.get("shoe_color", (235, 238, 244))))
    shoes_sh = shade(shoes, 0.72)
    hair_style = app.get("hair_style", "messy")
    outfit = app.get("outfit", "hoodie")

    bob, l_leg_dy, r_leg_dy, l_arm_dy, r_arm_dy = _walk_offsets(walk_frame)
    surf.fill_ellipse(19, 61, 10, 4, SHADOW_COL)

    # Piernas simétricas de espalda
    lx, ly = 13, 46 + l_leg_dy
    body.fill_rect(lx, ly, 5, 10, pants)
    body.fill_rect(lx + 3, ly, 2, 10, pants_sh)
    body.fill_rect(lx - 1, ly + 10, 6, 4, shoes)
    body.fill_rect(lx - 1, ly + 13, 6, 1, shoes_sh)

    rx, ry = 20, 46 + r_leg_dy
    body.fill_rect(rx, ry, 5, 10, pants)
    body.fill_rect(rx + 3, ry, 2, 10, pants_sh)
    body.fill_rect(rx, ry + 10, 6, 4, shoes)
    body.fill_rect(rx, ry + 13, 6, 1, shoes_sh)

    # Brazos y espalda del torso
    by = 30 + bob
    arm_col = accent if outfit == "varsity" else shirt
    body.fill_rect(8, by + 2 + l_arm_dy, 4, 10, arm_col)
    body.fill_rect(8, by + 11 + l_arm_dy, 4, 4, skin)
    body.fill_rect(26, by + 2 + r_arm_dy, 4, 10, shade(arm_col, 0.78))
    body.fill_rect(26, by + 11 + r_arm_dy, 4, 4, skin_sh)

    body.fill_rect(12, by, 14, 16, shirt)
    body.fill_rect(22, by, 4, 16, shirt_sh)
    body.fill_rect(12, by + 14, 14, 2, shirt_sh)
    body.fill_rect(13, by + 1, 5, 12, shirt_hi)

    if outfit == "hoodie":
        body.fill_rect(14, by, 10, 5, shirt_sh)
        body.fill_rect(15, by + 1, 7, 3, shirt_hi)
    elif outfit == "varsity":
        body.fill_rect(15, by + 4, 8, 6, accent)
    elif outfit == "apron":
        body.fill_rect(16, by, 6, 2, accent)
        body.fill_rect(13, by + 8, 12, 2, accent)
    elif outfit == "sweater":
        body.fill_rect(16, by, 6, 2, (245, 246, 250))
        body.fill_rect(12, by + 13, 14, 2, accent)
    else:
        body.fill_rect(13, by + 5, 12, 4, accent)

    # Cabeza trasera directa
    hy = 10 + bob
    body.fill_rect(16, hy + 18, 6, 3, skin_sh)
    body.fill_rect(8, hy + 9, 2, 4, skin)
    body.fill_rect(28, hy + 9, 2, 4, skin_sh)
    body.fill_rect(11, hy + 2, 16, 16, hair)
    body.fill_rect(10, hy + 4, 18, 12, hair)
    body.fill_rect(13, hy + 1, 12, 17, hair)
    body.fill_rect(12, hy + 2, 7, 5, hair_hi)
    body.fill_rect(24, hy + 4, 4, 12, hair_sh)
    body.fill_rect(14, hy + 15, 10, 3, skin_sh)

    if hair_style == "beanie":
        hat = rgba(tuple(app.get("hat_color", (215, 76, 68))))
        body.fill_rect(10, hy - 2, 18, 10, hat)
        body.fill_rect(12, hy - 4, 14, 3, shade(hat, 1.15))
        body.fill_rect(9, hy + 5, 20, 3, shade(hat, 0.76))
    elif hair_style == "bob":
        body.fill_rect(9, hy + 10, 20, 8, hair)
        body.fill_rect(24, hy + 10, 5, 8, hair_sh)
    elif hair_style == "ponytail":
        body.fill_rect(16, hy + 8, 6, 12, hair)
        body.fill_rect(19, hy + 9, 3, 11, hair_sh)
        body.fill_rect(16, hy + 7, 6, 2, accent)
    elif hair_style == "spiky":
        for sx in (11, 15, 19, 23):
            body.fill_rect(sx, hy - 4, 3, 5, hair)
            body.px(sx + 1, hy - 5, hair_hi)
    elif hair_style == "messy":
        body.fill_rect(11, hy - 3, 3, 3, hair_hi)
        body.fill_rect(17, hy - 3, 4, 3, hair)
        body.fill_rect(22, hy - 2, 3, 2, hair_sh)

    body.outline(OUTLINE)
    surf.blit(body, 0, 0)
    return surf


def _draw_habbo_east(app: dict, walk_frame: int) -> PixelSurface:
    """Personaje estilo Habbo mirando E (perfil lateral derecho)."""
    surf = PixelSurface(38, 68)
    body = PixelSurface(38, 68)

    skin = rgba(tuple(app.get("skin", (244, 200, 162))))
    skin_sh = shade(skin, 0.84)
    skin_hi = shade(skin, 1.07)
    hair = rgba(tuple(app.get("hair_color", (66, 44, 30))))
    hair_hi = shade(hair, 1.24)
    hair_sh = shade(hair, 0.72)
    shirt = rgba(tuple(app.get("shirt_color", (74, 144, 218))))
    shirt_sh = shade(shirt, 0.76)
    shirt_hi = shade(shirt, 1.16)
    accent = rgba(tuple(app.get("accent_color", (245, 224, 96))))
    pants = rgba(tuple(app.get("pants_color", (52, 68, 102))))
    pants_sh = shade(pants, 0.76)
    shoes = rgba(tuple(app.get("shoe_color", (235, 238, 244))))
    shoes_sh = shade(shoes, 0.72)
    hair_style = app.get("hair_style", "messy")
    outfit = app.get("outfit", "hoodie")
    glasses = bool(app.get("glasses", False))

    if walk_frame == 1:  # paso izq (pierna lejana adelante)
        bob = 0
        f_leg_dx, f_leg_dy = 3, -1
        n_leg_dx, n_leg_dy = -3, 0
        f_arm_dx, f_arm_dy = -2, 1
        n_arm_dx, n_arm_dy = 2, -1
    elif walk_frame == 2:  # paso medio con bob suave
        bob = -1
        f_leg_dx, f_leg_dy = 1, 0
        n_leg_dx, n_leg_dy = -1, 0
        f_arm_dx, f_arm_dy = 0, 0
        n_arm_dx, n_arm_dy = 0, 0
    elif walk_frame == 3:  # paso der (pierna cercana adelante)
        bob = 0
        f_leg_dx, f_leg_dy = -3, 0
        n_leg_dx, n_leg_dy = 3, -1
        f_arm_dx, f_arm_dy = 2, -1
        n_arm_dx, n_arm_dy = -2, 1
    else:
        bob = 0
        f_leg_dx, f_leg_dy = 0, 0
        n_leg_dx, n_leg_dy = 0, 0
        f_arm_dx, f_arm_dy = 0, 0
        n_arm_dx, n_arm_dy = 0, 0

    surf.fill_ellipse(19, 61, 9, 4, SHADOW_COL)

    # Pierna lejana (atrás en profundidad)
    fx, fy = 16 + f_leg_dx, 46 + f_leg_dy
    body.fill_rect(fx, fy, 5, 10, pants_sh)
    body.fill_rect(fx, fy + 10, 7, 4, shoes_sh)

    # Pierna cercana
    nx, ny = 17 + n_leg_dx, 46 + n_leg_dy
    body.fill_rect(nx, ny, 5, 10, pants)
    body.fill_rect(nx, ny, 2, 10, shade(pants, 1.10))
    body.fill_rect(nx, ny + 10, 7, 4, shoes)
    body.fill_rect(nx, ny + 13, 7, 1, shoes_sh)
    body.fill_rect(nx + 5, ny + 11, 2, 2, accent)

    # Brazo lejano
    by = 30 + bob
    arm_col = accent if outfit == "varsity" else shirt
    body.fill_rect(18 + f_arm_dx, by + 2 + f_arm_dy, 4, 10, shade(arm_col, 0.72))
    body.fill_rect(18 + f_arm_dx, by + 11 + f_arm_dy, 4, 4, skin_sh)

    # Torso perfil derecho
    body.fill_rect(14, by, 11, 16, shirt)
    body.fill_rect(14, by, 3, 16, shirt_sh)
    body.fill_rect(14, by + 14, 11, 2, shirt_sh)
    body.fill_rect(21, by + 1, 3, 11, shirt_hi)

    if outfit == "hoodie":
        body.fill_rect(12, by, 4, 5, shirt_sh)
        body.fill_rect(23, by + 2, 1, 5, accent)
        body.fill_rect(20, by + 10, 5, 4, shirt_sh)
    elif outfit == "varsity":
        body.fill_rect(23, by + 1, 2, 13, accent)
    elif outfit == "apron":
        body.fill_rect(20, by + 3, 5, 13, accent)
        body.fill_rect(14, by + 8, 6, 2, accent)
    elif outfit == "sweater":
        body.fill_rect(17, by, 6, 3, (245, 246, 250))
        body.fill_rect(14, by + 13, 11, 2, accent)
    else:
        body.fill_rect(15, by + 5, 10, 4, accent)

    # Brazo cercano
    body.fill_rect(17 + n_arm_dx, by + 2 + n_arm_dy, 4, 10, arm_col)
    body.fill_rect(17 + n_arm_dx, by + 2 + n_arm_dy, 2, 10, shade(arm_col, 1.12))
    body.fill_rect(17 + n_arm_dx, by + 11 + n_arm_dy, 4, 4, skin)

    # Cuello y cabeza perfil derecho
    hy = 10 + bob
    body.fill_rect(16, hy + 18, 5, 3, skin_sh)
    body.fill_rect(12, hy + 2, 14, 15, skin)
    body.fill_rect(14, hy + 1, 10, 17, skin)
    body.fill_rect(11, hy + 4, 16, 11, skin)
    body.px(27, hy + 10, skin)
    body.px(27, hy + 11, skin)
    body.px(27, hy + 12, skin_sh)
    body.fill_rect(15, hy + 2, 7, 4, skin_hi)
    body.fill_rect(13, hy + 16, 11, 2, skin_sh)

    # Oreja en perfil
    body.fill_rect(15, hy + 9, 3, 4, skin_sh)
    body.px(16, hy + 10, skin)

    # Ojo, mejilla y sonrisa de perfil
    eye_col = (24, 26, 36, 255)
    body.fill_rect(22, hy + 9, 2, 3, eye_col)
    if app.get("gender") == "mujer":
        body.px(24, hy + 9, eye_col)
    body.px(22, hy + 9, (255, 255, 255))
    blush = mix(skin, (235, 110, 115), 0.35)
    body.fill_rect(21, hy + 12, 2, 1, blush)
    body.fill_rect(23, hy + 14, 3, 1, shade(skin, 0.58))

    if glasses:
        gl = (30, 34, 46, 255)
        lens = (180, 225, 245, 170)
        body.fill_rect(17, hy + 9, 4, 1, gl)
        body.fill_rect(21, hy + 8, 5, 5, gl)
        body.fill_rect(22, hy + 9, 3, 3, lens)
        body.fill_rect(22, hy + 9, 2, 2, eye_col)

    # Peinados en perfil derecho
    if hair_style == "messy":
        body.fill_rect(11, hy, 15, 6, hair)
        body.fill_rect(12, hy - 2, 12, 3, hair)
        body.fill_rect(10, hy + 2, 5, 12, hair_sh)
        body.fill_rect(12, hy + 2, 3, 9, hair)
        body.fill_rect(12, hy - 3, 3, 2, hair_hi)
        body.fill_rect(17, hy - 3, 4, 2, hair_hi)
        body.fill_rect(21, hy + 4, 5, 2, hair)
    elif hair_style == "bob":
        body.fill_rect(10, hy - 1, 16, 7, hair)
        body.fill_rect(12, hy - 2, 12, 3, hair_hi)
        body.fill_rect(9, hy + 3, 8, 13, hair)
        body.fill_rect(9, hy + 3, 3, 13, hair_sh)
        body.fill_rect(19, hy + 4, 7, 2, hair)
    elif hair_style == "beanie":
        hat = rgba(tuple(app.get("hat_color", (215, 76, 68))))
        hat_sh = shade(hat, 0.76)
        hat_hi = shade(hat, 1.18)
        body.fill_rect(10, hy - 2, 16, 8, hat)
        body.fill_rect(12, hy - 4, 12, 3, hat_hi)
        body.fill_rect(9, hy + 3, 18, 3, hat_sh)
        body.fill_rect(10, hy + 6, 4, 7, hair_sh)
    elif hair_style == "ponytail":
        body.fill_rect(10, hy - 1, 16, 6, hair)
        body.fill_rect(12, hy - 2, 12, 3, hair_hi)
        body.fill_rect(10, hy + 2, 5, 9, hair)
        body.fill_rect(19, hy + 4, 7, 2, hair)
        # Coleta atrás
        body.fill_rect(5, hy + 5, 5, 10, hair)
        body.fill_rect(4, hy + 9, 4, 7, hair_sh)
        body.fill_rect(9, hy + 5, 2, 3, accent)
    elif hair_style == "spiky":
        body.fill_rect(11, hy, 15, 6, hair)
        body.fill_rect(10, hy + 2, 5, 11, hair_sh)
        for sx in (12, 16, 20, 24):
            body.fill_rect(sx, hy - 4, 3, 5, hair)
            body.px(sx + 1, hy - 5, hair_hi)
    else:
        body.fill_rect(10, hy - 1, 16, 6, hair)
        body.fill_rect(10, hy + 2, 5, 10, hair)

    body.outline(OUTLINE)
    surf.blit(body, 0, 0)
    return surf


def build_character_sprites(appearance: dict) -> dict[str, list[PixelSurface]]:
    """Genera las 8 direcciones (N, NE, E, SE, S, SW, W, NW) × 4 frames.

    Si el personaje tiene modular_base ('hombre_base' / 'mujer_base'), usa los sprites
    remasterizados 40x72 con recolor modular; si no, mantiene el estilo Habbo 38x68.
    """
    if appearance.get("modular_base") in ("hombre_base", "mujer_base"):
        from .art_modular import build_modular_character_sprites

        return build_modular_character_sprites(appearance)
    frames = (0, 1, 2, 3)
    se = [_draw_habbo_front_se(appearance, f) for f in frames]
    sw = [frame.flip_h() for frame in se]
    ne = [_draw_habbo_back_ne(appearance, f) for f in frames]
    nw = [frame.flip_h() for frame in ne]
    s = [_draw_habbo_south(appearance, f) for f in frames]
    n = [_draw_habbo_north(appearance, f) for f in frames]
    e = [_draw_habbo_east(appearance, f) for f in frames]
    w = [frame.flip_h() for frame in e]
    return {
        "N": n,
        "NE": ne,
        "E": e,
        "SE": se,
        "S": s,
        "SW": sw,
        "W": w,
        "NW": nw,
    }


def build_character_portrait(appearance: dict) -> PixelSurface:
    """Retrato pixel art 64x64 para la caja de diálogo y relaciones."""
    if appearance.get("modular_base") in ("hombre_base", "mujer_base"):
        from .art_modular import build_modular_portrait

        return build_modular_portrait(appearance)
    base = _draw_habbo_front_se(appearance, 0)
    head = base.crop(4, 3, 30, 30)
    zoom = head.scale_nearest(2)  # 60x60
    port = PixelSurface(64, 64, (32, 42, 58, 255))
    # Fondo con degradado sutil
    port.fill_rect(2, 2, 60, 60, (46, 62, 84, 255))
    port.fill_rect(2, 2, 60, 22, (58, 78, 106, 255))
    port.blit(zoom, 2, 2)
    port.rect_outline(0, 0, 64, 64, (20, 22, 30, 255))
    port.rect_outline(1, 1, 62, 62, (130, 185, 210, 255))
    return port


def build_player_full_preview(
    appearance: dict,
    facing: str = "SE",
    walk_frame: int = 0,
) -> PixelSurface:
    """Vista previa de cuerpo entero del jugador escalada 2x nítida en cualquiera de las 8 direcciones."""
    if appearance.get("modular_base") in ("hombre_base", "mujer_base"):
        from .art_modular import build_modular_preview

        return build_modular_preview(appearance, facing=facing, walk_frame=walk_frame)
    wf = max(0, min(3, int(walk_frame)))
    f = facing if facing in ("N", "NE", "E", "SE", "S", "SW", "W", "NW") else "SE"
    if f == "SE":
        base = _draw_habbo_front_se(appearance, wf)
    elif f == "SW":
        base = _draw_habbo_front_se(appearance, wf).flip_h()
    elif f == "NE":
        base = _draw_habbo_back_ne(appearance, wf)
    elif f == "NW":
        base = _draw_habbo_back_ne(appearance, wf).flip_h()
    elif f == "S":
        base = _draw_habbo_south(appearance, wf)
    elif f == "N":
        base = _draw_habbo_north(appearance, wf)
    elif f == "E":
        base = _draw_habbo_east(appearance, wf)
    else:
        base = _draw_habbo_east(appearance, wf).flip_h()
    return base.scale_nearest(2)


def build_player_bust(appearance: dict) -> PixelSurface:
    """Busto original 96x112 recoloreado para creador de personaje y armario."""
    from .art_modular import build_modular_bust

    return build_modular_bust(appearance)


def build_player_mini(appearance: dict) -> PixelSurface:
    """Mini original 12x14 recoloreado para Mapa General y vistas compactas."""
    from .art_modular import build_modular_mini

    return build_modular_mini(appearance)
