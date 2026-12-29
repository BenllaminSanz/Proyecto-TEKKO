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
