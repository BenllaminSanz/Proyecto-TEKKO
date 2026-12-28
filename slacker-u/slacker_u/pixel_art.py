"""Motor de pixel art isométrico 2:1 estilo Habbo (sin dependencias externas).

Genera superficies RGBA en memoria que se suben una sola vez como SDL_Texture
(en TEKKO ONE) o PIL.Image (en Windows), manteniendo 30-60 FPS en Allwinner A33.
"""
from __future__ import annotations

from typing import Iterable

Color = tuple[int, int, int, int]
RGB = tuple[int, int, int]

TILE_W = 64
TILE_H = 32
HALF_W = TILE_W // 2
HALF_H = TILE_H // 2
WALL_H = 74
SLAB_H = 12

OUTLINE: Color = (20, 22, 30, 255)
SOFT_OUTLINE: Color = (38, 42, 56, 255)
SHADOW_COL: Color = (10, 12, 20, 95)


def rgba(color: RGB | Color, alpha: int = 255) -> Color:
    if len(color) == 4:
        return color  # type: ignore[return-value]
    return (color[0], color[1], color[2], alpha)


def shade(color: RGB | Color, factor: float) -> Color:
    c = rgba(color)
    return (
        max(0, min(255, int(c[0] * factor))),
        max(0, min(255, int(c[1] * factor))),
        max(0, min(255, int(c[2] * factor))),
        c[3],
    )


def mix(c1: RGB | Color, c2: RGB | Color, t: float) -> Color:
    a, b = rgba(c1), rgba(c2)
    return (
        int(a[0] + (b[0] - a[0]) * t),
        int(a[1] + (b[1] - a[1]) * t),
        int(a[2] + (b[2] - a[2]) * t),
        int(a[3] + (b[3] - a[3]) * t),
    )


class PixelSurface:
    """Superficie RGBA cruda (bytes R,G,B,A) para construir sprites y salas."""

    __slots__ = ("w", "h", "buf")

    def __init__(self, w: int, h: int, fill: Color = (0, 0, 0, 0)) -> None:
        self.w = int(w)
        self.h = int(h)
        if fill == (0, 0, 0, 0):
            self.buf = bytearray(self.w * self.h * 4)
        else:
            self.buf = bytearray(bytes(fill) * (self.w * self.h))

    def copy(self) -> PixelSurface:
        out = PixelSurface(self.w, self.h)
        out.buf[:] = self.buf
        return out

    def get_px(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 4
            return (self.buf[i], self.buf[i + 1], self.buf[i + 2], self.buf[i + 3])
        return (0, 0, 0, 0)

    def px(self, x: int, y: int, color: RGB | Color) -> None:
        ix, iy = int(x), int(y)
        if not (0 <= ix < self.w and 0 <= iy < self.h):
            return
        r, g, b, a = rgba(color)
        if a == 0:
            return
        i = (iy * self.w + ix) * 4
        if a == 255 or self.buf[i + 3] == 0:
            self.buf[i] = r
            self.buf[i + 1] = g
            self.buf[i + 2] = b
            self.buf[i + 3] = a
            return
        # Alpha blend sobre el píxel existente
        inv = 255 - a
        da = self.buf[i + 3]
        out_a = a + (da * inv) // 255
        if out_a <= 0:
            return
        self.buf[i] = (r * a + self.buf[i] * da * inv // 255) // out_a
        self.buf[i + 1] = (g * a + self.buf[i + 1] * da * inv // 255) // out_a
        self.buf[i + 2] = (b * a + self.buf[i + 2] * da * inv // 255) // out_a
        self.buf[i + 3] = out_a

    def fill_rect(self, x: int, y: int, w: int, h: int, color: RGB | Color) -> None:
        c = rgba(color)
        x0 = max(0, int(x))
        y0 = max(0, int(y))
        x1 = min(self.w, int(x + w))
        y1 = min(self.h, int(y + h))
        if x0 >= x1 or y0 >= y1 or c[3] == 0:
            return
        if c[3] == 255:
            row_bytes = bytes(c) * (x1 - x0)
            stride = self.w * 4
            for py in range(y0, y1):
                start = py * stride + x0 * 4
                self.buf[start : start + len(row_bytes)] = row_bytes
        else:
            for py in range(y0, y1):
                for px_ in range(x0, x1):
                    self.px(px_, py, c)

    def rect_outline(self, x: int, y: int, w: int, h: int, color: RGB | Color) -> None:
        self.fill_rect(x, y, w, 1, color)
        self.fill_rect(x, y + h - 1, w, 1, color)
        self.fill_rect(x, y, 1, h, color)
        self.fill_rect(x + w - 1, y, 1, h, color)

    def fill_ellipse(self, cx: int, cy: int, rx: int, ry: int, color: RGB | Color) -> None:
        c = rgba(color)
        if rx <= 0 or ry <= 0:
            return
        rx2 = rx * rx
        ry2 = ry * ry
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                if dx * dx * ry2 + dy * dy * rx2 <= rx2 * ry2:
                    self.px(cx + dx, cy + dy, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: RGB | Color) -> None:
        c = rgba(color)
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def fill_poly(self, points: Iterable[tuple[int, int]], color: RGB | Color) -> None:
        pts = [(int(px_), int(py)) for px_, py in points]
        if len(pts) < 3:
            return
        c = rgba(color)
        min_y = max(0, min(p[1] for p in pts))
        max_y = min(self.h - 1, max(p[1] for p in pts))
        n = len(pts)
        for y in range(min_y, max_y + 1):
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if y1 == y2:
                    continue
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = max(0, int(round(xs[i])))
                xb = min(self.w - 1, int(round(xs[i + 1])))
                if xa <= xb:
                    self.fill_rect(xa, y, xb - xa + 1, 1, c)

    def outline(self, color: Color = OUTLINE) -> None:
        """Agrega contorno pixel art 1px alrededor de píxeles opacos (sello Habbo)."""
        w, h = self.w, self.h
        src = bytes(self.buf)
        to_mark: list[tuple[int, int]] = []
        for y in range(h):
            row = y * w
            for x in range(w):
                if src[(row + x) * 4 + 3] > 180:
                    continue
                # Revisar 4 vecinos ortogonales para contorno limpio 1px
                hit = False
                if x > 0 and src[(row + x - 1) * 4 + 3] > 180:
                    hit = True
                elif x + 1 < w and src[(row + x + 1) * 4 + 3] > 180:
                    hit = True
                elif y > 0 and src[((y - 1) * w + x) * 4 + 3] > 180:
                    hit = True
                elif y + 1 < h and src[((y + 1) * w + x) * 4 + 3] > 180:
                    hit = True
                if hit:
                    to_mark.append((x, y))
        for x, y in to_mark:
            self.px(x, y, color)

    def flip_h(self) -> PixelSurface:
        out = PixelSurface(self.w, self.h)
        w, h = self.w, self.h
        src, dst = self.buf, out.buf
        for y in range(h):
            row_s = y * w * 4
            for x in range(w):
                si = row_s + x * 4
                di = row_s + (w - 1 - x) * 4
                dst[di : di + 4] = src[si : si + 4]
        return out

    def blit(self, other: PixelSurface, dx: int, dy: int) -> None:
        for y in range(other.h):
            ty = dy + y
            if not (0 <= ty < self.h):
                continue
            for x in range(other.w):
                tx = dx + x
                if not (0 <= tx < self.w):
                    continue
                si = (y * other.w + x) * 4
                a = other.buf[si + 3]
                if a:
                    self.px(tx, ty, (other.buf[si], other.buf[si + 1], other.buf[si + 2], a))

    def crop(self, x: int, y: int, w: int, h: int) -> PixelSurface:
        out = PixelSurface(w, h)
        for py in range(h):
            sy = y + py
            if not (0 <= sy < self.h):
                continue
            for px_ in range(w):
                sx = x + px_
                if not (0 <= sx < self.w):
                    continue
                si = (sy * self.w + sx) * 4
                di = (py * w + px_) * 4
                out.buf[di : di + 4] = self.buf[si : si + 4]
        return out

    def scale_nearest(self, factor: int) -> PixelSurface:
        if factor <= 1:
            return self.copy()
        out = PixelSurface(self.w * factor, self.h * factor)
        for y in range(self.h):
            for x in range(self.w):
                c = self.get_px(x, y)
                if c[3]:
                    out.fill_rect(x * factor, y * factor, factor, factor, c)
        return out


# ---------------------------------------------------------------------------
# Proyección isométrica 2:1
# ---------------------------------------------------------------------------

def grid_to_iso(gx: float, gy: float, origin_x: int, origin_y: int) -> tuple[int, int]:
    """Convierte coordenadas de grilla (gx, gy) a centro superior del tile en píxeles."""
    sx = origin_x + int(round((gx - gy) * HALF_W))
    sy = origin_y + int(round((gx + gy) * HALF_H))
    return sx, sy


def draw_iso_diamond(
    surf: PixelSurface,
    cx: int,
    cy: int,
    top_color: RGB | Color,
    border_color: RGB | Color | None = None,
    w: int = TILE_W,
    h: int = TILE_H,
) -> None:
    hw, hh = w // 2, h // 2
    pts = [(cx, cy - hh), (cx + hw, cy), (cx, cy + hh), (cx - hw, cy)]
    surf.fill_poly(pts, top_color)
    if border_color is not None:
        surf.line(cx, cy - hh, cx + hw, cy, border_color)
        surf.line(cx + hw, cy, cx, cy + hh, border_color)
        surf.line(cx, cy + hh, cx - hw, cy, border_color)
        surf.line(cx - hw, cy, cx, cy - hh, border_color)


def draw_iso_box(
    surf: PixelSurface,
    cx: int,
    cy: int,
    w_tiles: float,
    d_tiles: float,
    height_px: int,
    top_col: RGB | Color,
    left_col: RGB | Color | None = None,
    right_col: RGB | Color | None = None,
    edge_col: RGB | Color = OUTLINE,
) -> None:
    """Dibuja un prisma isométrico (base centrada en cx, cy) con luz Habbo top-left."""
    lc = left_col if left_col is not None else shade(top_col, 0.80)
    rc = right_col if right_col is not None else shade(top_col, 0.62)

    # 4 esquinas de la base en proyección 2:1
    wx = int(round(w_tiles * HALF_W))
    wy = int(round(w_tiles * HALF_H))
    dx = int(round(d_tiles * HALF_W))
    dy = int(round(d_tiles * HALF_H))

    # Norte (arriba), Este (derecha), Sur (abajo), Oeste (izquierda)
    b_n = (cx + (wx - dx) // 2 - wx + dx, cy)  # placeholder replaced below
    # Forma exacta centrada en el centro del tile (cx, cy):
    # Vector +gx = (+HALF_W, +HALF_H), vector +gy = (-HALF_W, +HALF_H)
    hx_x = int(round(w_tiles * HALF_W * 0.5))
    hx_y = int(round(w_tiles * HALF_H * 0.5))
    hy_x = int(round(d_tiles * HALF_W * 0.5))
    hy_y = int(round(d_tiles * HALF_H * 0.5))

    b_n = (cx - hx_x + hy_x, cy - hx_y - hy_y)
    b_e = (cx + hx_x + hy_x, cy + hx_y - hy_y)
    b_s = (cx + hx_x - hy_x, cy + hx_y + hy_y)
    b_w = (cx - hx_x - hy_x, cy - hx_y + hy_y)

    t_n = (b_n[0], b_n[1] - height_px)
    t_e = (b_e[0], b_e[1] - height_px)
    t_s = (b_s[0], b_s[1] - height_px)
    t_w = (b_w[0], b_w[1] - height_px)

    # Cara izquierda (SW) y derecha (SE)
    surf.fill_poly([t_w, t_s, b_s, b_w], lc)
    surf.fill_poly([t_s, t_e, b_e, b_s], rc)
    # Tapa superior
    surf.fill_poly([t_n, t_e, t_s, t_w], top_col)

    # Aristas nítidas estilo Habbo
    surf.line(*t_n, *t_e, edge_col)
    surf.line(*t_e, *t_s, edge_col)
    surf.line(*t_s, *t_w, edge_col)
    surf.line(*t_w, *t_n, edge_col)
    surf.line(*t_w, *b_w, edge_col)
    surf.line(*t_s, *b_s, edge_col)
    surf.line(*t_e, *b_e, edge_col)
    surf.line(*b_w, *b_s, edge_col)
    surf.line(*b_s, *b_e, edge_col)
    # Highlight interior en la arista superior frontal
    hi = shade(top_col, 1.15)
    surf.line(t_w[0] + 1, t_w[1], t_s[0], t_s[1] - 1, hi)


# ---------------------------------------------------------------------------
# Generador de personajes estilo HABBO HOTEL
# ---------------------------------------------------------------------------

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
    """Genera las 8 direcciones estilo Habbo (N, NE, E, SE, S, SW, W, NW) × 4 frames."""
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
    """Retrato pixel art 48x48 para la caja de diálogo a partir de la cabeza Habbo."""
    base = _draw_habbo_front_se(appearance, 0)
    head = base.crop(5, 4, 28, 28)
    zoom = head.scale_nearest(2)  # 56x56
    port = PixelSurface(56, 56, (32, 42, 58, 255))
    # Fondo con degradado sutil
    port.fill_rect(2, 2, 52, 52, (46, 62, 84, 255))
    port.fill_rect(2, 2, 52, 20, (58, 78, 106, 255))
    port.blit(zoom, 0, 2)
    port.rect_outline(0, 0, 56, 56, (20, 22, 30, 255))
    port.rect_outline(1, 1, 54, 54, (130, 185, 210, 255))
    return port


# ---------------------------------------------------------------------------
# Muebles y utilería isométrica estilo Habbo
# ---------------------------------------------------------------------------

def build_furniture_sprite(kind: str) -> tuple[PixelSurface, int, int]:
    """Devuelve (PixelSurface, anchor_x, anchor_y) donde anchor coincide con el centro del tile base."""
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

    # Fallback genérico
    s = PixelSurface(64, 64)
    draw_iso_box(s, 32, 46, 0.7, 0.7, 22, (160, 165, 178))
    return s, 32, 46


# ---------------------------------------------------------------------------
# Renderizador pre-horneado de salas isométricas estilo Habbo
# ---------------------------------------------------------------------------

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
            elif dkind == "poster":
                pcol = rgba(tuple(deco.get("color", (222, 86, 82))))
                pts = [
                    (bx - dx_u // 2, by - 54 - dy_u // 2),
                    (bx + dx_u // 2, by - 54 + dy_u // 2),
                    (bx + dx_u // 2, by - 24 + dy_u // 2),
                    (bx - dx_u // 2, by - 24 - dy_u // 2),
                ]
                surf.fill_poly(pts, pcol)
                for i in range(4):
                    surf.line(*pts[i], *pts[(i + 1) % 4], OUTLINE)
                # Franja gráfica interior del póster
                surf.line(bx - dx_u // 3, by - 39 - dy_u // 3, bx + dx_u // 3, by - 39 + dy_u // 3, (248, 232, 122))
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

        # Contornos nítidos de paredes
        surf.line(p_nw[0], p_nw[1] - WALL_H, p_nw[0], p_nw[1], OUTLINE)
        surf.line(p_nw[0], p_nw[1] - WALL_H, p_ne[0], p_ne[1] - WALL_H, OUTLINE)
        surf.line(p_nw[0], p_nw[1] - WALL_H, p_sw[0], p_sw[1] - WALL_H, OUTLINE)
        surf.line(p_ne[0], p_ne[1] - WALL_H, p_ne[0], p_ne[1], OUTLINE)
        surf.line(p_sw[0], p_sw[1] - WALL_H, p_sw[0], p_sw[1], OUTLINE)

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


# ---------------------------------------------------------------------------
# Iconos pixel art estilo Habbo (Fase 3: Barista e Inventario)
# ---------------------------------------------------------------------------

BARISTA_ICON_KINDS: tuple[str, ...] = ("coffee", "milk", "donut", "ice")
ITEM_ICON_KINDS: tuple[str, ...] = (
    "pizza_fria",
    "cafe_gourmet",
    "refresco",
    "pizza_snack",
    "apuntes",
    "ensayo_reciclado",
    "pase_vip",
)

_ICON_OUTLINE: Color = (26, 22, 30, 255)


def _paint_icon_grid(rows: tuple[str, ...], palette: dict[str, Color]) -> PixelSurface:
    h = len(rows)
    w = len(rows[0]) if h else 0
    surf = PixelSurface(w, h)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            col = palette.get(ch)
            if col is not None:
                surf.px(x, y, col)
    return surf


_BARISTA_GRIDS: dict[str, tuple[tuple[str, ...], dict[str, Color]]] = {
    "coffee": (
        (
            "................................",
            "................................",
            "..........t.......t.............",
            ".........s.......s..............",
            ".........s..t....s....t.........",
            "..........s.s.....s..s..........",
            "..........t.s.....t..s..........",
            ".........s..t....s..t...........",
            ".........t.......t..............",
            ".......################.........",
            "......#WWCCCCCCCCCCCCSS#........",
            ".....#WW#MMKKKKKKKKKK#SS#.......",
            ".....#W#KKKKEMMMMMMKKK#S#.......",
            ".....#WW#KKKKKKKKKKKK#SS#.......",
            "......#WWCCCCCCCCCCCCSS#####....",
            "......#WWCCCCCCCCCCCCSD#WWCS#...",
            "......#WWCCCCCCCCCCCSSD#.#CSS#..",
            "......#WWCCCCCCCCCCCSSD#.#CSS#..",
            ".......#WWCCCCCCCCCCSD##.#SSD#..",
            ".......#WWCCCCCCCCCCSD#..#SSD#..",
            "........#WWCCCCCCCCSSD#.#SSD#...",
            "........#WWCCCCCCCCSD####SD#....",
            ".........#WWCCCCCCSSSD#DDD#.....",
            ".........#WWCCCCCCSSSD####......",
            "..........#WWCCCCCSSD#..........",
            "......#####WWCCCCCSSD#####......",
            "....##PPPPPPPPPPPPPPPPPPPP##....",
            "....#PPPPPPQQQQQQQQQQQQQQQQ#....",
            ".....######################.....",
            "................................",
            "................................",
            "................................",
        ),
        {
            "#": _ICON_OUTLINE,
            "s": (255, 255, 255, 195),
            "t": (228, 238, 248, 130),
            "W": (254, 252, 246, 255),
            "C": (238, 230, 216, 255),
            "S": (196, 184, 168, 255),
            "D": (152, 138, 124, 255),
            "K": (56, 28, 16, 255),
            "E": (92, 48, 24, 255),
            "M": (168, 108, 56, 255),
            "P": (222, 214, 202, 255),
            "Q": (166, 156, 142, 255),
        },
    ),
    "milk": (
        (
            "................................",
            "................................",
            "...........######...............",
            ".........##FFFFFF##.............",
            "........#FFFFFFFFFF#............",
            ".......#FFFFFFFFFFCC#...........",
            ".......#FFFFFFFFFCCC#...........",
            "......#FFFFFFFFFFCCCC#..........",
            "......#FFFFFFFFFCCCCC#..........",
            "....###FFFFFFFFCCCCCC#####......",
            "...#WWF##############SSSSS##....",
            "...#WWBIIIIIIIIIIIIIIISSSSSS#...",
            "....##BWWIIIIIIIIIIIIISSS#SS#...",
            "......#WWIIIMMMMMMMMMMSS#.#SS#..",
            "......#WWIIIMMMMMMMMMMSS#.#SS#..",
            "......#WWIIIMMMMMMMMMMDD#.#SD#..",
            ".....#WWIIIIMMMMMMMMMMDD#.#SD#..",
            ".....#WWIIIIMMMMMMMMMMDD#.#SD#..",
            ".....#WWIIIIMMMMMMMMMMDD#.#SD#..",
            ".....#WWIIIIMMMMMMMMMMDD#.#SD#..",
            "....#WWIIIIIMMMMMMMMMMDD###SD#..",
            "....#WWIIIIIMMMMMMMMMMDDDDDD#...",
            "....#WWIIIIIMMMMMMMMMMDDDD##....",
            "....#WWIIIIIMMMMMMMMMMDDD#......",
            "....#WWIIIIIMMMMMMMMMMDDD#......",
            ".....#WIIIIIMMMMMMMMMMDD#.......",
            ".....#BIIIIIMMMMMMMMMMDD#.......",
            "......##################........",
            "................................",
            "................................",
            "................................",
            "................................",
        ),
        {
            "#": _ICON_OUTLINE,
            "F": (255, 253, 248, 255),
            "C": (232, 234, 242, 255),
            "W": (255, 255, 255, 255),
            "B": (214, 236, 252, 255),
            "I": (176, 214, 242, 255),
            "M": (124, 170, 208, 255),
            "S": (92, 134, 174, 255),
            "D": (66, 102, 138, 255),
        },
    ),
    "donut": (
        (
            "................................",
            "................................",
            "................................",
            "................................",
            "..........############..........",
            "........##PPPPPPPPPPPP##........",
            "......##PPPHHHPPPPPYPPPP##......",
            ".....#PPHHHPPPPPPPPPYYPPPP#.....",
            "....#PPHHPPPCCPPPPPPPPPPPPD#....",
            "....#PPPPPPCCPPPPWWPPPPPPDD#....",
            "...#PPPPPPPPPPPPWWPPCCPPPDDD#...",
            "...#PPYYPPPP######PPCCPPPDDD#...",
            "...#PPPYPPP#GGGGGG#PPPPPPDDD#...",
            "...#PPPPPP#GBBBBBBG#PPYYPDDD#...",
            "...#PPCCPP#G######G#PPPYDDDD#...",
            "...#PPCCPPP#......#PPPPPDDDD#...",
            "...#GPPPDDPP######PPPPDDDDDG#...",
            "....#GGPPDDDDDDDDDDDDDDDDGG#....",
            "....#GGGGPDDDDDDDDDDDDGGGG#.....",
            ".....#GGGGGGPPPPPPPPGGGGG#......",
            "......#GGGGGGGGGGGGGGGGG#.......",
            ".......##GGGGGGGGGGGGGG#........",
            "........#BBBBBBBBBBBBBB#........",
            ".........##BBBBBBBBBB##.........",
            "...........##########...........",
            "................................",
            "................................",
            "................................",
            "................................",
            "................................",
            "................................",
            "................................",
        ),
        {
            "#": _ICON_OUTLINE,
            "P": (248, 108, 168, 255),
            "H": (255, 178, 216, 255),
            "D": (204, 64, 128, 255),
            "G": (228, 164, 80, 255),
            "B": (176, 108, 42, 255),
            "Y": (255, 226, 68, 255),
            "C": (64, 228, 246, 255),
            "W": (255, 255, 255, 255),
        },
    ),
    "ice": (
        (
            "................................",
            "................................",
            "........BBBBBBBB................",
            ".......BEEEEEEEEB...............",
            "......BEIIWWIIIIEB..............",
            ".....BEIIWWIIIIIIEB.............",
            ".....BIIWWIIIIIIIMB..BBBBBBB....",
            ".....BIIIIIIIIIIIMB.BEEEEEEEB...",
            ".....BIIMMMMWWWDDDD.BEIIWWIIEB..",
            ".....BIIMMMWWWDDDDDBEIWWIIIIEB..",
            ".....BIIMMWWWDDDDDDBIWWIIIIIMB..",
            ".....BMMDDDDDDDDDDDBIIIIIIIIMB..",
            "......BDDDDDDDDDDDBBIIIIIMMMDB..",
            ".......BBBDDDDDDBEEEEEEEEEMMDB..",
            ".........BBBBBBBEEIIWWIIIIEBDB..",
            "........BEIIWWIIEEIWWIIIIIEBDB..",
            "........BIIWWIIIIIIWWIIIIIMBDB..",
            "........BIWWIIIIIIIIIIIIIMMDDB..",
            "........BIIIIIIIIIIIIIIIIMMDDB..",
            "........BIIEEEEEIIEEEEEIIMMMD...",
            "........BIIMMMMWWWMMMMMMMDDDB...",
            "........BIIMMMWWWMMMMMMMMDDDB...",
            "........BIIMMWWWMMMMMMMMDDDDB...",
            "........BIIMMMMMMMMMMMMMDDDDB...",
            "........BMMMDDDDDDDDDDDDDDDDB...",
            "........BMMMDDDDDDDDDDDDDDDDB...",
            ".........BDDDDDDDDDDDDDDDDDB....",
            "..........BBBBBBBBBBBBBBBBB.....",
            "................................",
            "................................",
            "................................",
            "................................",
        ),
        {
            "B": (24, 52, 108, 255),
            "E": (224, 246, 255, 242),
            "I": (172, 228, 252, 225),
            "M": (116, 192, 238, 225),
            "D": (74, 148, 208, 232),
            "W": (255, 255, 255, 255),
        },
    ),
}

_BARISTA_FALLBACK_GRID: tuple[tuple[str, ...], dict[str, Color]] = (
    (
        "................................",
        "................................",
        "................................",
        "................................",
        ".............######.............",
        "...........##YYYYYY##...........",
        ".........##YYYYYYYYYY##.........",
        ".......##YYYYYYYYYYYYYY##.......",
        ".....##YYYYYYYYYYYYYYYYYY##.....",
        "....#YYYYYYYYYYYYYYYYYYYYYY#....",
        "....#BCCCCCCCCCCCCCCCCCCCCD#....",
        "....#BC##################CD#....",
        "....#BC#YYYYYYYYYYYYYYYY#CD#....",
        "....#BC#YYYYYYWWWWYYYYYY#CD#....",
        "....#BC#YYYYYWW##WWYYYYY#CD#....",
        "....#BC#YYYYYWW##WWYYYYY#CD#....",
        "....#BC#YYYYYYYYWWYYYYYY#CD#....",
        "....#BC#YYYYYYYWWYYYYYYY#CD#....",
        "....#BC#YYYYYYYWWYYYYYYY#CD#....",
        "....#BC#YYYYYYYYYYYYYYYY#CD#....",
        "....#BC#YYYYYYYWWYYYYYYY#CD#....",
        "....#BC#YYYYYYYWWYYYYYYY#CD#....",
        "....#BC##################CD#....",
        "....#BDDDDDDDDDDDDDDDDDDDDD#....",
        ".....##DDDDDDDDDDDDDDDDDD##.....",
        ".......##DDDDDDDDDDDDDD##.......",
        ".........##DDDDDDDDDD##.........",
        "...........##DDDDDD##...........",
        ".............######.............",
        "................................",
        "................................",
        "................................",
    ),
    {
        "#": _ICON_OUTLINE,
        "Y": (244, 198, 72, 255),
        "C": (228, 178, 54, 255),
        "D": (176, 126, 36, 255),
        "B": (255, 232, 138, 255),
        "W": (255, 252, 240, 255),
    },
)


def build_barista_icon(kind: str) -> PixelSurface:
    """Construye un icono 32x32 pixel art estilo Habbo para el minijuego Barista."""
    rows, palette = _BARISTA_GRIDS.get(kind, _BARISTA_FALLBACK_GRID)
    return _paint_icon_grid(rows, palette)


_ITEM_GRIDS: dict[str, tuple[tuple[str, ...], dict[str, Color]]] = {
    "pizza_fria": (
        (
            "........................",
            "........................",
            "......############......",
            "....##LLLLLLLLLLLL##....",
            "...#LLBBBBBBBBBBBBLL#...",
            "..#LBBDDDDDDDDDDDDBBL#..",
            "..#LB#CCCCCCCCCCCC#BL#..",
            "..#LB#CHHHHHHHHHHC#BL#..",
            "..#LB##CCCCCCCCCC##BL#..",
            "..#LBD#YYPYYYYPYY#DBL#..",
            "..#LBD#YPRRYYPRRY#DBL#..",
            "..#LBD##PYYYYYYP##DBL#..",
            "...#LBD#YYPYYYYY#DBL#...",
            "...#LBD#YPRRYYYO#DBL#...",
            "....#LBD#YYYYYY#DBL#....",
            "....#LBD##YYYY##DBL#....",
            ".....#LBD#YYYY#DBL#.....",
            ".....#LBD##YY##DBL#.....",
            "......#LBD#YY#DBL#......",
            "......#LBB####BBL#......",
            ".......#LLLLLLLL#.......",
            "........########........",
            "........................",
            "........................",
        ),
        {
            "#": _ICON_OUTLINE,
            "L": (176, 214, 244, 255),
            "B": (108, 168, 224, 255),
            "D": (68, 118, 178, 255),
            "C": (204, 150, 82, 255),
            "H": (232, 182, 112, 255),
            "Y": (244, 214, 108, 255),
            "O": (212, 174, 72, 255),
            "R": (198, 56, 62, 255),
            "P": (146, 36, 44, 255),
        },
    ),
    "cafe_gourmet": (
        (
            "........................",
            ".......##########.......",
            "......#WWWWWWWWCC#......",
            ".....#WWWWWWWWWWCC#.....",
            "....################....",
            "....#WWWWWWWWWWWWCC#....",
            ".....##############.....",
            ".....#WWWWCCCCCCSS#.....",
            ".....#WWWCCCCCCCCS#.....",
            "......############......",
            "......#BBMMMMMMMS#......",
            "......#GGGGGGGGGG#......",
            "......#GGGYYYYGGG#......",
            "......#GGYYWWYYGG#......",
            "......#GGGYYYYGGG#......",
            "......#DDDDDDDDDD#......",
            "......#BBMMMMMMMS#......",
            "......############......",
            ".......#WWCCCCCCS#......",
            ".......#WWCCCCCCS#......",
            ".......#WWCCCCCCS#......",
            "........##########......",
            "........................",
            "........................",
        ),
        {
            "#": _ICON_OUTLINE,
            "W": (254, 252, 246, 255),
            "C": (228, 220, 206, 255),
            "S": (182, 172, 158, 255),
            "B": (184, 122, 68, 255),
            "M": (146, 88, 44, 255),
            "G": (244, 196, 62, 255),
            "Y": (255, 232, 124, 255),
            "D": (196, 142, 34, 255),
        },
    ),
    "refresco": (
        (
            "........................",
            "........................",
            ".......##########.......",
            "......#GGGGWWGGGG#......",
            ".....#GGGGGGGGGGGG#.....",
            ".....##############.....",
            ".....#BWWBBBBBBBBB#.....",
            ".....#BWWBBBBBBBBB#.....",
            ".....#BWWBBBBYYBBB#.....",
            ".....#BWWBBBYYBBBB#.....",
            ".....#BWWBBYYYYRRR#.....",
            ".....#BWWBBBYYRRRR#.....",
            ".....#BWWBBYYRRRRD#.....",
            ".....#BWWBYYRRRRRD#.....",
            ".....#BWWBRRRRRRRD#.....",
            ".....#BWWBRRRRRRRD#.....",
            ".....#BWWBRRRRRRRD#.....",
            ".....#BWWBRRRRRRRD#.....",
            ".....##############.....",
            ".....#GGGGSSSSSSGG#.....",
            "......############......",
            "........................",
            "........................",
            "........................",
        ),
        {
            "#": _ICON_OUTLINE,
            "G": (206, 214, 226, 255),
            "S": (148, 158, 174, 255),
            "W": (255, 255, 255, 255),
            "B": (44, 138, 234, 255),
            "R": (228, 52, 68, 255),
            "D": (168, 30, 44, 255),
            "Y": (255, 228, 68, 255),
        },
    ),
    "pizza_snack": (
        (
            "........................",
            "........................",
            ".......##########.......",
            ".....##CCCCCCCCCC##.....",
            "....#CCHHHHHHCCCCCC#....",
            "...#CCHCCCCCCCCCBBBB#...",
            "...#B##############B#...",
            "....#YYPYYYYYYYYYYOO#...",
            "....#YPRRPYYYYPYYYYO#...",
            ".....#PRRPYYYPRRPYO#....",
            ".....#YYYYYYYPRRPYO#....",
            "......#YYYPYYYYPYO#.....",
            "......#YYPRRPYYYY#......",
            ".......#YPRRPYYYO#......",
            ".......#YYPYYYYY#.......",
            "........#YYYYYYO#.......",
            "........#YYYYYY#........",
            ".........#YYYYO#........",
            ".........#YYYY#.........",
            "..........#YY#..........",
            "..........#YY#..........",
            "...........##...........",
            "........................",
            "........................",
        ),
        {
            "#": _ICON_OUTLINE,
            "C": (222, 152, 66, 255),
            "H": (246, 188, 98, 255),
            "B": (174, 106, 38, 255),
            "Y": (254, 216, 72, 255),
            "O": (232, 166, 40, 255),
            "R": (224, 46, 52, 255),
            "P": (162, 26, 32, 255),
        },
    ),
    "apuntes": (
        (
            "........................",
            "...............####.....",
            ".....###########GG#.....",
            "....#SSWWWWWWWW#GG#.....",
            "...#SS#WWWWWWWWWWWW#....",
            "....#S#WWBBBBBBBBWW#....",
            "...#SS#WWWWWWWWWWWW#....",
            "....#S#WWBBBBBBBBWW#YY#.",
            "...#SS#WWWWWWWWWWWW#YY#.",
            "....#S#WWBBBBBBBBWW#YY#.",
            "...#SS#WWWWWWWWWWWW###..",
            "....#S#WWBBBBBBBBWW#....",
            "...#SS#WWWWWWWWWWWW#....",
            "....#S#WWBBBBWWWBWW#....",
            "...#SS#WWWWWWWWWWWW#....",
            "....#S#WWWWWWWWWWCC#....",
            "...#SS#WWWWWWWWWCCC#....",
            "....#S#WWWWWWWWCCCC#....",
            ".....#WWWWWWWWCCCCC#....",
            ".....###############....",
            "........................",
            "........................",
            "........................",
            "........................",
        ),
        {
            "#": _ICON_OUTLINE,
            "S": (176, 186, 202, 255),
            "W": (252, 252, 248, 255),
            "C": (214, 216, 224, 255),
            "B": (72, 138, 224, 255),
            "G": (82, 204, 106, 255),
            "Y": (248, 212, 62, 255),
        },
    ),
    "ensayo_reciclado": (
        (
            "........................",
            "........................",
            "......###...............",
            ".....#SSS#..............",
            "....#S###S#..######.....",
            "...###S#S#####WWWW#.....",
            "..#MM#S#S#WWWWWWWW#.....",
            "..#MM#S#S##########.....",
            "..#MMM###MMMMMMMMMM#....",
            "..#MMMMMMMMMMMMMMMM#....",
            "..#MMMMMMMMMMMMMMMM#....",
            "..#MMBBBBBBBBBBMMMM#....",
            "..#MMMMMMMMMMMMMMMM#....",
            "..#MMBBBBBBMMM###MM#....",
            "..#MMMMMMMMMM#RRR#M#....",
            "..#MMMMMMMMMM#RRR#M#....",
            "..#MMMMMMMMMMM###MM#....",
            "..#DDDDDDDDDDDDDDDD#....",
            "..#DDDDDDDDDDDDDDDD#....",
            "...################.....",
            "........................",
            "........................",
            "........................",
            "........................",
        ),
        {
            "#": _ICON_OUTLINE,
            "S": (216, 224, 236, 255),
            "W": (252, 252, 246, 255),
            "M": (242, 202, 92, 255),
            "D": (204, 158, 54, 255),
            "B": (146, 128, 96, 255),
            "R": (216, 48, 56, 255),
        },
    ),
    "pase_vip": (
        (
            "........................",
            ".......###....###.......",
            "......#MM#....#MM#......",
            ".......#MM#..#MM#.......",
            "........#MM##MM#........",
            ".........#SSSS#.........",
            "..####################..",
            "..#GGGGGGGGGGGGGGGGGG#..",
            "..#GMMMMMWWMMMMMMMMMG#..",
            "..#GMMMMWWMMMMMMMMMMG#..",
            "..#GMMMWWMMYYMMMMMMMG#..",
            "..#GMMWWYYYYYYMWWWWWG#..",
            "..#GMWWMMYYYYMMMMMMMG#..",
            "..#GWWMMYYMMYYMWWWWWG#..",
            "..#GMMMYYMMMMYYMMMMMG#..",
            "..#GDDDDDDDDDDDDDDDDG#..",
            "..#GGGGGGGGGGGGGGGGGG#..",
            "..####################..",
            "........................",
            "........................",
            "........................",
            "........................",
            "........................",
            "........................",
        ),
        {
            "#": _ICON_OUTLINE,
            "S": (204, 214, 228, 255),
            "G": (248, 202, 62, 255),
            "M": (214, 46, 148, 255),
            "D": (154, 28, 108, 255),
            "Y": (255, 232, 92, 255),
            "W": (255, 246, 252, 255),
        },
    ),
}

_ITEM_FALLBACK_GRID: tuple[tuple[str, ...], dict[str, Color]] = (
    (
        "........................",
        "........................",
        "........................",
        "........########........",
        "......##YYYYYYYY##......",
        ".....#YYYYYYYYYYYY#.....",
        "....#YBBBBBBBBBBBBY#....",
        "....#YB##########BY#....",
        "....#YB#BBWWWWBB#BY#....",
        "....#YB#BWW##WWB#BY#....",
        "....#YB#BBBBWWBB#BY#....",
        "....#YB#BBBWWBBB#BY#....",
        "....#YB#BBBBBBBB#BY#....",
        "....#YB#BBBWWBBB#BY#....",
        "....#YB##########BY#....",
        "....#YBBBBBBBBBBBBY#....",
        ".....#DDDDDDDDDDDD#.....",
        "......##DDDDDDDD##......",
        "........########........",
        "........................",
        "........................",
        "........................",
        "........................",
        "........................",
    ),
    {
        "#": _ICON_OUTLINE,
        "Y": (244, 198, 72, 255),
        "B": (208, 158, 48, 255),
        "D": (164, 118, 32, 255),
        "W": (255, 252, 240, 255),
    },
)


def build_item_icon(item_id: str) -> PixelSurface:
    """Construye un icono 24x24 pixel art estilo Habbo para inventario/objetos."""
    rows, palette = _ITEM_GRIDS.get(item_id, _ITEM_FALLBACK_GRID)
    return _paint_icon_grid(rows, palette)

