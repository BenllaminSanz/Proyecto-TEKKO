#!/usr/bin/env python3
"""Generador artesanal de pixel art isometrico 2:1 para los 10 muebles y assets
basicos del Cuarto 204 (dorm) de Slacker U, estilo Crazy Campus / DS.

- Paleta estricta oficial de 42 colores (slacker_u_paleta_42.hex), alfa binario {0,255}.
- Sin sombras semi-transparentes horneadas (van en floor_shadow de furniture_catalog.json).
- Escribe PNGs en modular_v1/furniture/<id>.png y metadatos en recipes/furniture_catalog.json.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Callable, List, Optional, Tuple

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
MOD_ROOT = ROOT / "modular_v1"
FURN_DIR = MOD_ROOT / "furniture"
RECIPES_DIR = MOD_ROOT / "recipes"
CATALOG_FILE = RECIPES_DIR / "furniture_catalog.json"
PALETTE_HEX = ROOT / "fase0_base" / "slacker_u_paleta_42.hex"

HALF_W = 32
HALF_H = 16


def load_palette() -> List[Tuple[int, int, int]]:
    colors: List[Tuple[int, int, int]] = []
    for line in PALETTE_HEX.read_text(encoding="utf-8").splitlines():
        s = line.strip().lstrip("#")
        if len(s) == 6:
            colors.append((int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)))
    if len(colors) != 42:
        raise ValueError(f"Se esperaban 42 colores, se leyeron {len(colors)}")
    return colors


class PalCanvas:
    """Lienzo indexado (-1 transparente, 0..41 paleta oficial 42)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.grid: List[List[int]] = [[-1] * w for _ in range(h)]

    def px(self, x: int, y: int, c: int) -> None:
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.grid[iy][ix] = c

    def get(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.grid[y][x]
        return -1

    def rect(self, x: int, y: int, w: int, h: int, c: int) -> None:
        for yy in range(int(y), int(y) + int(h)):
            for xx in range(int(x), int(x) + int(w)):
                self.px(xx, yy, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: int) -> None:
        x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def poly(self, pts: List[Tuple[float, float]], c: int) -> None:
        if len(pts) < 3:
            return
        min_y = max(0, int(math.floor(min(p[1] for p in pts))))
        max_y = min(self.h - 1, int(math.ceil(max(p[1] for p in pts))))
        n = len(pts)
        for y in range(min_y, max_y + 1):
            yf = y + 0.5
            xs: List[float] = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yf < y1) or (y1 <= yf < y0):
                    t = (yf - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                x_start = max(0, int(math.floor(xs[k])))
                x_end = min(self.w - 1, int(math.ceil(xs[k + 1])))
                for x in range(x_start, x_end + 1):
                    self.grid[y][x] = c

    def poly_fn(self, pts: List[Tuple[float, float]], fn: Callable[[int, int], int]) -> None:
        if len(pts) < 3:
            return
        min_y = max(0, int(math.floor(min(p[1] for p in pts))))
        max_y = min(self.h - 1, int(math.ceil(max(p[1] for p in pts))))
        n = len(pts)
        for y in range(min_y, max_y + 1):
            yf = y + 0.5
            xs: List[float] = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yf < y1) or (y1 <= yf < y0):
                    t = (yf - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                x_start = max(0, int(math.floor(xs[k])))
                x_end = min(self.w - 1, int(math.ceil(xs[k + 1])))
                for x in range(x_start, x_end + 1):
                    c = fn(x, y)
                    if c >= 0:
                        self.grid[y][x] = c

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: int) -> None:
        if rx <= 0 or ry <= 0:
            return
        for y in range(max(0, int(cy - ry - 1)), min(self.h, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 1)), min(self.w, int(cx + rx + 2))):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.grid[y][x] = c

    def blit(self, other: "PalCanvas", ox: int = 0, oy: int = 0) -> None:
        for y in range(other.h):
            for x in range(other.w):
                c = other.grid[y][x]
                if c >= 0:
                    self.px(x + ox, y + oy, c)

    def outline(self, c: int = 0) -> None:
        to_set: List[Tuple[int, int]] = []
        for y in range(self.h):
            for x in range(self.w):
                if self.grid[y][x] >= 0:
                    continue
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < self.w and 0 <= ny < self.h and self.grid[ny][nx] >= 0:
                        to_set.append((x, y))
                        break
        for x, y in to_set:
            self.grid[y][x] = c

    def iso_pts(self, cx: float, cy: float, gw: float, gd: float):
        dx_w, dy_w = gw * HALF_W * 0.5, gw * HALF_H * 0.5
        dx_d, dy_d = gd * HALF_W * 0.5, gd * HALF_H * 0.5
        n = (cx - dx_w + dx_d, cy - dy_w - dy_d)
        e = (cx + dx_w + dx_d, cy + dy_w - dy_d)
        s = (cx + dx_w - dx_d, cy + dy_w + dy_d)
        w = (cx - dx_w - dx_d, cy - dy_w + dy_d)
        return n, e, s, w

    def iso_box(
        self,
        cx: float,
        cy: float,
        gw: float,
        gd: float,
        h: int,
        top_c: int,
        sw_c: int,
        se_c: int,
        hi_c: Optional[int] = None,
        edge_c: Optional[int] = None,
        outline_c: Optional[int] = 0,
    ) -> Tuple[Tuple[float, float], Tuple[float, float], Tuple[float, float], Tuple[float, float]]:
        n, e, s, w = self.iso_pts(cx, cy, gw, gd)
        nt = (n[0], n[1] - h)
        et = (e[0], e[1] - h)
        st = (s[0], s[1] - h)
        wt = (w[0], w[1] - h)

        self.poly([nt, et, st, wt], top_c)
        self.poly([wt, st, s, w], sw_c)
        self.poly([st, et, e, s], se_c)

        if hi_c is not None:
            self.line(nt[0], nt[1], wt[0], wt[1], hi_c)
            self.line(wt[0], wt[1], st[0], st[1], hi_c)
        if edge_c is not None:
            self.line(st[0], st[1], et[0], et[1], edge_c)
            self.line(st[0], st[1], s[0], s[1], edge_c)
        if outline_c is not None:
            # Exterior contour in outline_c; interior seam stays softer if edge_c given
            self.line(nt[0], nt[1], et[0], et[1], outline_c)
            self.line(et[0], et[1], e[0], e[1], outline_c)
            self.line(e[0], e[1], s[0], s[1], outline_c)
            self.line(s[0], s[1], w[0], w[1], outline_c)
            self.line(w[0], w[1], wt[0], wt[1], outline_c)
            self.line(wt[0], wt[1], nt[0], nt[1], outline_c)
        return nt, et, st, wt

    def to_image(self, pal: List[Tuple[int, int, int]]) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        px = im.load()
        for y in range(self.h):
            row = self.grid[y]
            for x in range(self.w):
                c = row[x]
                if c >= 0:
                    r, g, b = pal[c]
                    px[x, y] = (r, g, b, 255)
        return im


# ---------------------------------------------------------------------------
# Paleta indices (0-based):
#  0:#10121C outline   1:#2C1E31 dark      2:#6B2643 wine      3:#AC2847 red-dk
#  4:#EC273F red       5:#94493A terra-dk  6:#DE5D3A terra     7:#E98537 orange
#  8:#F3A833 gold      9:#4D3533 wood-dk  10:#6E4C30 wood-sh  11:#A26D3F wood
# 12:#CE9248 wood-lt  13:#DAB163 wood-hi  14:#E8D282 cream-y  15:#F7F3B7 butter
# 16:#1E4044 grn-dp   17:#006554 grn-dk   18:#26854C grn      19:#5AB552 grn-lt
# 20:#9DE64E lime     21:#008B8B teal     22:#62A477 sage     23:#A6CB96 mint
# 24:#D3EED3 mint-hi  25:#3E3B65 navy     26:#3859B3 blue-dk  27:#3388DE blue
# 28:#36C5F4 cyan     29:#6DEAD6 aqua     30:#5E5B8C slate    31:#8C78A5 gray-lt
# 32:#B0A7B8 silver   33:#DECEED ice      34:#9A4D76 plum     35:#C878AF pink-md
# 36:#CC99FF lilac    37:#FA6E79 coral    38:#FFA2AC pink     39:#FFD1D5 blush
# 40:#F6E8E0 cream    41:#FFFFFF white
# ---------------------------------------------------------------------------


def build_bed() -> PalCanvas:
    """Cama universitaria 104x88 @ (52, 62): roble calido, cobija azul y almohada mullida."""
    s = PalCanvas(104, 88)
    cx, cy = 52, 62

    # Cabecera alta de roble con postes y travesaño superior
    nt_h, et_h, st_h, wt_h = s.iso_box(
        cx - 26, cy - 12, 0.22, 0.94, 34, 13, 12, 10, hi_c=14, edge_c=9, outline_c=0
    )
    # Panel rebajado en cara SE de la cabecera
    s.line(cx - 23, cy - 41, cx - 9, cy - 48, 9)
    s.line(cx - 23, cy - 26, cx - 9, cy - 33, 12)
    s.line(cx - 23, cy - 41, cx - 23, cy - 26, 9)
    s.line(cx - 9, cy - 48, cx - 9, cy - 33, 12)
    # Bolitas/remates redondeados en esquinas de cabecera
    for rx, ry in ((int(wt_h[0]) + 1, int(wt_h[1]) - 1), (int(et_h[0]) - 2, int(et_h[1]) - 1)):
        s.rect(rx - 1, ry - 2, 4, 3, 13)
        s.px(rx, ry - 2, 14)
        s.px(rx - 2, ry - 1, 0)
        s.px(rx + 3, ry - 1, 0)
        s.px(rx, ry - 3, 0)
        s.px(rx + 1, ry - 3, 0)

    # Patas oscuras alineadas bajo las esquinas del marco
    _nt_bp, et_bp, st_bp, wt_bp = s.iso_pts(cx, cy, 1.86, 0.94)
    for lx, ly, lw, lh in (
        (int(wt_bp[0]) + 1, int(wt_bp[1]) - 2, 5, 4),
        (int(st_bp[0]) - 2, int(st_bp[1]) - 2, 5, 4),
        (int(et_bp[0]) - 5, int(et_bp[1]) - 2, 4, 4),
    ):
        s.rect(lx, ly, lw, lh, 9)
        s.line(lx, ly, lx, ly + lh - 1, 0)
        s.line(lx + lw - 1, ly, lx + lw - 1, ly + lh - 1, 0)
        s.line(lx, ly + lh - 1, lx + lw - 1, ly + lh - 1, 0)

    # Base de madera del somier (con vetas horizontales)
    nt_b, et_b, st_b, wt_b = s.iso_box(
        cx, cy, 1.86, 0.94, 13, 13, 11, 10, hi_c=14, edge_c=9, outline_c=0
    )
    # Vetas suaves en costado SW y piecera SE
    s.line(wt_b[0] + 4, wt_b[1] + 5, st_b[0] - 4, st_b[1] + 5, 10)
    s.line(wt_b[0] + 8, wt_b[1] + 9, st_b[0] - 8, st_b[1] + 9, 12)
    s.line(st_b[0] + 3, st_b[1] + 6, et_b[0] - 4, et_b[1] + 6, 9)
    # Zoclo / sombra bajo colchon
    s.line(wt_b[0] + 1, wt_b[1] + 1, st_b[0], st_b[1] + 1, 9)
    s.line(st_b[0], st_b[1] + 1, et_b[0] - 1, et_b[1] + 1, 1)

    # Colchon / sabana crema debajo
    s.iso_box(cx - 1, cy - 11, 1.76, 0.86, 7, 40, 33, 32, hi_c=41, edge_c=31, outline_c=0)

    # Cobija azul universitaria con pliegues y borde doblado crema
    nt_c, et_c, st_c, wt_c = s.iso_box(
        cx + 8, cy - 13, 1.28, 0.88, 9, 27, 26, 25, hi_c=28, edge_c=1, outline_c=0
    )
    # Pliegues diagonales organicos sobre la cobija
    s.line(cx - 3, cy - 29, cx + 10, cy - 22, 26)
    s.line(cx + 1, cy - 26, cx + 14, cy - 19, 28)
    s.line(cx + 11, cy - 28, cx + 25, cy - 21, 26)
    s.line(cx + 14, cy - 25, cx + 28, cy - 18, 28)
    s.line(cx + 3, cy - 16, cx + 18, cy - 9, 26)
    # Doblez superior crema de la sabana sobre la cobija
    fold_pts = [
        (wt_c[0], wt_c[1]),
        (nt_c[0], nt_c[1]),
        (nt_c[0] + 7, nt_c[1] + 3),
        (wt_c[0] + 7, wt_c[1] + 4),
    ]
    s.poly(fold_pts, 40)
    s.line(wt_c[0] + 1, wt_c[1], nt_c[0] - 1, nt_c[1], 41)
    s.line(wt_c[0] + 7, wt_c[1] + 4, nt_c[0] + 7, nt_c[1] + 3, 25)
    # Doblez lateral en costado SW (arrugado suave)
    s.line(wt_c[0], wt_c[1] + 1, wt_c[0], wt_c[1] + 8, 32)
    s.line(wt_c[0] + 1, wt_c[1] + 1, wt_c[0] + 6, wt_c[1] + 4, 33)
    s.px(wt_c[0] + 3, wt_c[1] + 4, 40)
    s.px(wt_c[0] + 4, wt_c[1] + 5, 33)
    # Pespunte luminoso en la piecera
    s.line(st_c[0] + 2, st_c[1] + 4, et_c[0] - 2, et_c[1] + 4, 26)

    # Almohada mullida redondeada (en capas para contorno suave)
    pil = PalCanvas(104, 88)
    px0, py0 = cx - 19, cy - 29
    pil.poly([
        (px0 - 11, py0 + 3), (px0 - 2, py0 - 6),
        (px0 + 11, py0 - 1), (px0 + 12, py0 + 4),
        (px0 + 2, py0 + 11), (px0 - 10, py0 + 6),
    ], 40)
    pil.poly([
        (px0 - 10, py0 + 3), (px0 - 1, py0 - 5),
        (px0 + 9, py0 - 1), (px0 + 1, py0 + 6),
    ], 41)
    # Hundimiento / pliegue de cabeza + cara inferior sombreada
    pil.line(px0 - 3, py0 + 1, px0 + 3, py0 + 2, 33)
    pil.line(px0 - 10, py0 + 6, px0 + 2, py0 + 11, 32)
    pil.line(px0 + 2, py0 + 11, px0 + 12, py0 + 5, 31)
    pil.line(px0 - 9, py0 + 5, px0 + 2, py0 + 9, 33)
    pil.outline(0)
    s.blit(pil)
    return s


def build_desk() -> PalCanvas:
    """Escritorio de estudio 92x84 @ (46, 60) con cajonera, laptop abierta, libros y taza."""
    s = PalCanvas(92, 84)
    cx, cy = 46, 60

    # Pata izquierda maciza (con zoclo oscuro y sombra interior)
    s.iso_box(cx - 14, cy - 4, 0.24, 0.72, 23, 12, 11, 9, hi_c=13, edge_c=9, outline_c=0)
    # Panel trasero discreto bajo tablero
    s.iso_box(cx + 2, cy - 10, 0.96, 0.14, 14, 10, 9, 1, outline_c=0)

    # Cajonera derecha (2 cajones con bisel y jaladeras doradas)
    nt_d, et_d, st_d, wt_d = s.iso_box(
        cx + 12, cy + 7, 0.44, 0.72, 23, 12, 11, 10, hi_c=13, edge_c=9, outline_c=0
    )
    # Frentes de cajon en cara SE (derecha) con 2 jaladeras doradas bien separadas
    s.line(st_d[0] + 2, st_d[1] + 11, et_d[0] - 2, et_d[1] + 11, 9)
    s.line(st_d[0] + 2, st_d[1] + 12, et_d[0] - 2, et_d[1] + 12, 12)
    s.line(st_d[0] + 2, st_d[1] + 20, et_d[0] - 2, et_d[1] + 20, 9)
    for dy_o in (5, 15):
        hx = int((st_d[0] + et_d[0]) * 0.5) - 2
        hy = int((st_d[1] + et_d[1]) * 0.5) + dy_o
        s.rect(hx, hy, 4, 2, 8)
        s.px(hx, hy, 14)
        s.px(hx + 3, hy + 1, 11)

    # Tablero superior de roble con bisel grueso iluminado
    nt_t, et_t, st_t, wt_t = s.iso_box(
        cx, cy - 18, 1.40, 0.84, 6, 13, 12, 10, hi_c=14, edge_c=9, outline_c=0
    )
    # Vetas sutiles de madera en el tablero
    s.line(cx - 16, cy - 26, cx + 10, cy - 13, 12)
    s.line(cx - 6, cy - 30, cx + 18, cy - 18, 12)
    # Sombra bajo el labio frontal SW/SE
    s.line(wt_t[0] + 1, wt_t[1] + 6, st_t[0], st_t[1] + 6, 9)
    s.line(st_t[0], st_t[1] + 6, et_t[0] - 1, et_t[1] + 6, 1)

    # Laptop abierta (base gris plata + teclado + pantalla brillante cian)
    nt_l, et_l, st_l, wt_l = s.iso_box(
        cx - 3, cy - 24, 0.44, 0.34, 2, 33, 31, 30, hi_c=41, edge_c=25, outline_c=0
    )
    # Teclas sutiles en la base
    for ki in range(3):
        kx = int(cx - 8 + ki * 4)
        ky = int(cy - 26 + ki * 1)
        s.px(kx, ky, 25)
        s.px(kx + 2, ky - 1, 25)
    # Pantalla levantada (con marco oscuro y brillo diagonal)
    nt_sc, et_sc, st_sc, wt_sc = s.iso_box(
        cx - 8, cy - 26, 0.08, 0.34, 15, 31, 25, 30, hi_c=33, edge_c=25, outline_c=0
    )
    scr_pts = [
        (st_sc[0] + 1, st_sc[1] + 2),
        (et_sc[0] - 1, et_sc[1] + 2),
        (et_sc[0] - 1, et_sc[1] + 12),
        (st_sc[0] + 1, st_sc[1] + 12),
    ]
    s.poly(scr_pts, 28)
    s.line(st_sc[0] + 2, st_sc[1] + 3, et_sc[0] - 2, et_sc[1] + 3, 29)
    # Mini lineas de texto en pantalla (tarea/apuntes)
    s.line(st_sc[0] + 2, st_sc[1] + 6, st_sc[0] + 7, st_sc[1] + 3, 41)
    s.line(st_sc[0] + 2, st_sc[1] + 9, st_sc[0] + 6, st_sc[1] + 7, 41)
    s.px(st_sc[0] + 9, st_sc[1] + 6, 15)

    # Pila de 2 libros (rojo abajo, verde arriba) con hojas crema
    s.iso_box(cx + 15, cy - 18, 0.34, 0.28, 5, 4, 3, 2, hi_c=37, edge_c=1, outline_c=0)
    s.line(cx + 16, cy - 18, cx + 22, cy - 21, 40)  # canto hojas libro rojo
    s.line(cx + 16, cy - 17, cx + 22, cy - 20, 32)
    s.iso_box(cx + 14, cy - 23, 0.30, 0.24, 4, 19, 18, 17, hi_c=20, edge_c=16, outline_c=0)
    s.line(cx + 15, cy - 23, cx + 20, cy - 26, 40)  # canto hojas libro verde

    # Taza de cafe en la esquina izquierda
    s.iso_box(cx - 19, cy - 25, 0.14, 0.14, 6, 40, 33, 32, hi_c=41, edge_c=31, outline_c=0)
    s.rect(cx - 20, cy - 32, 3, 2, 9)  # cafe oscuro dentro
    s.px(cx - 17, cy - 29, 32)  # asa
    s.px(cx - 17, cy - 28, 31)
    return s


def build_fridge() -> PalCanvas:
    """Mini-refri esmaltado 64x78 @ (32, 58) con brillo, manijas y notas magneticas."""
    s = PalCanvas(64, 78)
    cx, cy = 32, 58

    # Patas niveladoras oscuras
    s.rect(cx - 2, cy + 11, 4, 2, 0)
    s.rect(cx - 21, cy + 2, 4, 2, 0)
    s.rect(cx + 17, cy + 2, 4, 2, 0)

    # Cuerpo principal esmaltado blanco-crema/lavanda
    nt, et, st, wt = s.iso_box(
        cx, cy, 0.76, 0.76, 40, 41, 33, 32, hi_c=41, edge_c=31, outline_c=0
    )
    # Brillo vertical esmaltado en cara SW (izquierda) y sombra sutil abajo
    s.line(wt[0] + 4, wt[1] + 5, wt[0] + 4, wt[1] + 28, 40)
    s.line(wt[0] + 5, wt[1] + 5, wt[0] + 5, wt[1] + 28, 40)
    s.line(wt[0] + 1, wt[1] + 37, st[0] - 1, st[1] + 37, 32)
    s.line(st[0] - 2, st[1] + 3, st[0] - 2, st[1] + 36, 31)
    s.line(st[0] + 2, st[1] + 3, st[0] + 2, st[1] + 36, 33)

    # Division congelador / puerta principal (eje +gy)
    s.line(st[0] + 1, st[1] + 14, et[0] - 1, et[1] + 14, 25)
    s.line(st[0] + 1, st[1] + 15, et[0] - 1, et[1] + 15, 40)

    # Rejilla de ventilacion inferior en cara SW
    for gi in range(3):
        gx0 = int(wt[0] + 5)
        gy0 = int(wt[1] + 31 + gi * 2)
        s.line(gx0, gy0, gx0 + 13, gy0 + 6, 30)

    # Manijas cromadas verticales (con sombra)
    s.rect(cx + 4, cy - 35, 2, 7, 30)
    s.rect(cx + 5, cy - 36, 2, 7, 41)
    s.px(cx + 6, cy - 30, 31)
    s.rect(cx + 4, cy - 23, 2, 9, 30)
    s.rect(cx + 5, cy - 24, 2, 9, 41)
    s.px(cx + 6, cy - 16, 31)

    # Post-it amarillo en puerta superior SE
    s.rect(cx + 12, cy - 38, 6, 6, 14)
    s.rect(cx + 12, cy - 38, 6, 1, 15)
    s.line(cx + 13, cy - 35, cx + 16, cy - 36, 11)
    s.px(cx + 14, cy - 39, 4)  # iman rojo arriba

    # Polaroid / sticker universitario en puerta inferior SE
    s.rect(cx + 10, cy - 23, 7, 8, 41)
    s.rect(cx + 11, cy - 22, 5, 4, 28)
    s.px(cx + 12, cy - 20, 19)
    s.px(cx + 14, cy - 21, 15)
    s.rect(cx + 18, cy - 27, 3, 3, 19)  # iman verde
    s.px(cx + 19, cy - 27, 20)
    s.rect(cx + 14, cy - 12, 4, 3, 4)  # sticker rojo abajo
    s.px(cx + 15, cy - 11, 37)
    return s


def build_wardrobe() -> PalCanvas:
    """Ropero de madera calida 74x102 @ (37, 78) con paneles rebajados, jaladeras y caja."""
    s = PalCanvas(74, 102)
    cx, cy = 37, 78

    # Zoclo oscuro inferior
    s.iso_box(cx, cy, 0.78, 0.88, 5, 10, 9, 1, outline_c=0)

    # Cuerpo principal de roble calido
    nt, et, st, wt = s.iso_box(
        cx, cy - 4, 0.76, 0.86, 51, 12, 11, 10, hi_c=13, edge_c=9, outline_c=0
    )

    # Cornisa superior escalonada
    s.iso_box(cx, cy - 53, 0.84, 0.94, 5, 13, 12, 10, hi_c=14, edge_c=9, outline_c=0)

    # Vetas verticales discretas contenidas dentro del panel SW
    for ox in (7, 13, 19):
        x = int(wt[0] + ox)
        y_top = int(wt[1] + ox * 0.5 + 9)
        y_bot = int(wt[1] + ox * 0.5 + 40)
        s.line(x, y_top, x, y_bot, 10)
    # Panel decorativo en costado SW
    s.line(wt[0] + 5, wt[1] + 8, st[0] - 5, st[1] + 8, 9)
    s.line(wt[0] + 5, wt[1] + 42, st[0] - 5, st[1] + 42, 12)
    s.line(wt[0] + 5, wt[1] + 8, wt[0] + 5, wt[1] + 42, 9)
    s.line(st[0] - 5, st[1] + 8, st[0] - 5, st[1] + 42, 12)

    # Puertas dobles en cara SE (derecha)
    mid_x = int((st[0] + et[0]) * 0.5)
    mid_y = int((st[1] + et[1]) * 0.5)
    s.line(mid_x, mid_y + 2, mid_x, mid_y + 49, 0)
    s.line(mid_x + 1, mid_y + 2, mid_x + 1, mid_y + 49, 12)

    # Paneles rebajados superior e inferior en ambas puertas
    for dx0, dx1, dy_fix in ((st[0] + 3, mid_x - 3, 0), (mid_x + 4, et[0] - 3, 0)):
        for py_off, ph in ((6, 17), (27, 17)):
            y0 = int(st[1] + (dx0 - st[0]) * -0.5) + py_off + dy_fix
            y1 = int(st[1] + (dx1 - st[0]) * -0.5) + py_off + dy_fix
            s.line(dx0, y0, dx1, y1, 9)           # arriba sombra
            s.line(dx0, y0, dx0, y0 + ph, 9)      # izq sombra
            s.line(dx0, y0 + ph, dx1, y1 + ph, 12)  # abajo luz
            s.line(dx1, y1, dx1, y1 + ph, 12)     # der luz

    # Bisagras metalicas en puerta izquierda y derecha
    for by in (12, 37):
        s.rect(int(st[0]) + 1, int(st[1]) + by, 2, 3, 32)
        s.px(int(st[0]) + 1, int(st[1]) + by, 33)
        s.rect(int(et[0]) - 3, int(et[1]) + by, 2, 3, 31)

    # Manijas doradas centrales
    s.rect(mid_x - 3, mid_y + 23, 2, 5, 8)
    s.px(mid_x - 3, mid_y + 23, 14)
    s.rect(mid_x + 2, mid_y + 21, 2, 5, 8)
    s.px(mid_x + 2, mid_y + 21, 14)

    # Caja de carton cerrada encima con cinta adhesiva crema
    nt_b, et_b, st_b, wt_b = s.iso_box(
        cx - 1, cy - 59, 0.48, 0.40, 10, 13, 12, 11, hi_c=14, edge_c=9, outline_c=0
    )
    # Cinta de embalaje alineada al centro del techo de la caja
    c_top_x = int((wt_b[0] + et_b[0]) * 0.5)
    c_top_y = int((nt_b[1] + st_b[1]) * 0.5)
    s.line(wt_b[0] + 7, wt_b[1] - 2, et_b[0] - 7, et_b[1] + 2, 40)
    s.line(wt_b[0] + 8, wt_b[1] - 2, et_b[0] - 6, et_b[1] + 2, 15)
    s.line(c_top_x + 4, c_top_y + 2, c_top_x + 4, c_top_y + 8, 33)
    return s


def build_plant() -> PalCanvas:
    """Planta sobreviviente 48x64 @ (24, 48): maceta terracota conica y hojas organicas."""
    s = PalCanvas(48, 64)
    cx, cy = 24, 48

    # Maceta de terracota conica con borde superior sobresaliente
    pot = PalCanvas(48, 64)
    pot.poly([
        (cx - 10, cy - 11), (cx + 10, cy - 11),
        (cx + 7, cy + 4), (cx - 7, cy + 4),
    ], 6)
    pot.poly([
        (cx, cy - 11), (cx + 10, cy - 11),
        (cx + 7, cy + 4), (cx, cy + 4),
    ], 5)
    # Borde superior curvo
    pot.ellipse(cx, cy - 11, 11, 5, 7)
    pot.ellipse(cx, cy - 12, 9, 4, 9)   # tierra oscura
    pot.px(cx - 4, cy - 12, 10)
    pot.px(cx + 2, cy - 11, 10)
    # Base redondeada + reflejo terracota izq + sombra der
    pot.line(cx - 6, cy + 4, cx + 6, cy + 4, 5)
    pot.line(cx - 8, cy - 6, cx - 6, cy + 2, 7)
    pot.line(cx - 10, cy - 7, cx + 10, cy - 7, 5)
    pot.outline(0)
    s.blit(pot)

    # Tallo central + copa de hojas frondosas esculpidas en clusters
    s.rect(cx - 1, cy - 18, 2, 7, 17)
    leaves = PalCanvas(48, 64)
    # Hojas inferiores (sombra verde oscuro)
    leaves.ellipse(cx - 9, cy - 20, 7, 4, 17)
    leaves.ellipse(cx + 9, cy - 19, 7, 4, 16)
    leaves.ellipse(cx - 1, cy - 17, 6, 4, 17)
    # Cuerpo central de hojas (verde medio)
    leaves.ellipse(cx - 7, cy - 26, 7, 5, 18)
    leaves.ellipse(cx + 7, cy - 25, 7, 5, 17)
    leaves.ellipse(cx, cy - 22, 8, 5, 18)
    leaves.ellipse(cx, cy - 29, 7, 6, 19)
    # Puntas de hojas hacia afuera para romper silueta redonda
    for lx, ly, lc in (
        (cx - 14, cy - 22, 18), (cx - 13, cy - 21, 19),
        (cx + 13, cy - 21, 17), (cx + 14, cy - 20, 16),
        (cx - 11, cy - 29, 19), (cx + 10, cy - 28, 18),
        (cx - 2, cy - 35, 20), (cx - 1, cy - 36, 20), (cx + 1, cy - 35, 19),
    ):
        leaves.px(lx, ly, lc)
    # Brillos de luz superior izquierda
    leaves.ellipse(cx - 5, cy - 28, 4, 3, 20)
    leaves.ellipse(cx - 1, cy - 32, 3, 2, 20)
    leaves.px(cx + 4, cy - 27, 19)
    leaves.px(cx - 8, cy - 21, 19)
    leaves.px(cx + 1, cy - 22, 19)
    leaves.outline(0)
    s.blit(leaves)
    return s


def build_trash_bin() -> PalCanvas:
    """Bote de basura metalico 58x70 @ (29, 52) con bolsa doblada, papel y lata."""
    s = PalCanvas(58, 70)
    cx, cy = 29, 52

    # Cuerpo ligeramente conico de acero/pizarra
    bin_c = PalCanvas(58, 70)
    bin_c.poly([
        (cx - 12, cy - 20), (cx, cy - 14),
        (cx, cy + 8), (cx - 9, cy + 3),
    ], 31)
    bin_c.poly([
        (cx, cy - 14), (cx + 12, cy - 20),
        (cx + 9, cy + 3), (cx, cy + 8),
    ], 30)
    # Nervaduras verticales recortadas estrictamente dentro del cuerpo conico
    for dx in (-8, -4):
        x_top = cx + dx
        y_top = cy - 17 + int((dx + 12) * 0.5)
        y_bot = cy + 3 + int((dx + 9) * 0.55) - 2
        if y_bot > y_top:
            bin_c.line(x_top, y_top, x_top + 1, min(y_bot, cy + 4), 30)
    bin_c.line(cx - 10, cy - 16, cx - 8, cy + 1, 32)
    for dx in (4, 8):
        x_top = cx + dx
        y_top = cy - 14 - int(dx * 0.5) + 2
        y_bot = cy + 8 - int(dx * 0.55) - 2
        if y_bot > y_top:
            bin_c.line(x_top, y_top, x_top - 1, min(y_bot, cy + 5), 25)
    # Bolsa negra doblada en el borde superior
    bin_c.poly([
        (cx - 13, cy - 22), (cx, cy - 28),
        (cx + 13, cy - 22), (cx, cy - 15),
    ], 25)
    bin_c.poly([
        (cx - 13, cy - 22), (cx, cy - 15),
        (cx, cy - 10), (cx - 12, cy - 16),
    ], 1)
    bin_c.poly([
        (cx, cy - 15), (cx + 13, cy - 22),
        (cx + 12, cy - 16), (cx, cy - 10),
    ], 0)
    # Pliegues de la bolsa
    bin_c.line(cx - 9, cy - 17, cx - 2, cy - 13, 30)
    bin_c.line(cx + 3, cy - 14, cx + 9, cy - 17, 25)
    bin_c.outline(0)
    s.blit(bin_c)

    # Interior oscuro
    s.poly([(cx - 10, cy - 22), (cx, cy - 27), (cx + 10, cy - 22), (cx, cy - 17)], 0)

    # Bola de papel arrugado asomando
    paper = PalCanvas(58, 70)
    paper.ellipse(cx - 4, cy - 25, 4, 4, 40)
    paper.ellipse(cx - 5, cy - 26, 2, 2, 41)
    paper.px(cx - 2, cy - 23, 32)
    paper.px(cx - 5, cy - 24, 33)
    paper.outline(0)
    s.blit(paper)

    # Lata roja ladeada asomando
    can = PalCanvas(58, 70)
    can.poly([(cx + 1, cy - 28), (cx + 6, cy - 26), (cx + 4, cy - 20), (cx - 1, cy - 22)], 4)
    can.line(cx + 4, cy - 26, cx + 3, cy - 21, 3)
    can.line(cx + 1, cy - 28, cx + 6, cy - 26, 33)
    can.outline(0)
    s.blit(can)
    return s


def build_tekko_console() -> PalCanvas:
    """Estacion retro CRT + consola portatil TEKKO ONE 76x86 @ (38, 62)."""
    s = PalCanvas(76, 86)
    cx, cy = 38, 62

    # Mesita retro de madera con estante abierto y 3 cartuchos/cajas
    nt_m, et_m, st_m, wt_m = s.iso_box(
        cx, cy, 0.72, 0.62, 16, 13, 11, 10, hi_c=14, edge_c=9, outline_c=0
    )
    # Nicho oscuro en cara SE + 3 cartuchos contenidos limpiamente dentro del nicho
    s.poly([
        (st_m[0] + 2, st_m[1] + 4), (et_m[0] - 2, et_m[1] + 4),
        (et_m[0] - 2, et_m[1] + 13), (st_m[0] + 2, st_m[1] + 13),
    ], 9)
    for ci, (cc, ch) in enumerate(((4, 37), (19, 20), (8, 15))):
        bx = int(st_m[0]) + 4 + ci * 5
        by_bot = int(st_m[1] + 12 - (bx - st_m[0]) * 0.5)
        s.rect(bx, by_bot - 6, 3, 6, cc)
        s.px(bx, by_bot - 6, ch)

    # Antenas de conejo detras de la TV CRT
    s.line(cx - 8, cy - 41, cx - 16, cy - 53, 32)
    s.line(cx - 6, cy - 41, cx + 1, cy - 54, 33)
    s.px(cx - 16, cy - 53, 41)
    s.px(cx + 1, cy - 54, 41)

    # TV CRT retro (contorno continuo limpio sin esquinas rotas)
    nt_t, et_t, st_t, wt_t = s.iso_box(
        cx - 4, cy - 17, 0.54, 0.44, 24, 31, 30, 25, hi_c=33, edge_c=1, outline_c=0
    )

    # Pantalla luminosa CRT con escena pixel art (cielo, colina verde, personaje, brillo)
    scr = [
        (st_t[0] + 1, st_t[1] + 3),
        (et_t[0] - 4, et_t[1] + 3),
        (et_t[0] - 4, et_t[1] + 18),
        (st_t[0] + 1, st_t[1] + 18),
    ]
    s.poly(scr, 27)
    s.line(st_t[0] + 2, st_t[1] + 4, et_t[0] - 5, et_t[1] + 4, 28)
    s.line(st_t[0] + 2, st_t[1] + 15, et_t[0] - 5, et_t[1] + 15, 18)  # suelo verde
    s.line(st_t[0] + 2, st_t[1] + 14, st_t[0] + 6, st_t[1] + 12, 19)
    s.rect(int(st_t[0]) + 4, int(st_t[1]) + 9, 3, 4, 15)  # heroe mini
    s.px(int(st_t[0]) + 9, int(st_t[1]) + 6, 41)  # nube/estrella
    # Reflejo diagonal cristal
    s.line(st_t[0] + 2, st_t[1] + 6, st_t[0] + 5, st_t[1] + 4, 29)

    # Panel lateral derecho de la TV: diales + LED rojo
    s.px(int(et_t[0]) - 2, int(et_t[1]) + 6, 32)
    s.px(int(et_t[0]) - 2, int(et_t[1]) + 10, 32)
    s.px(int(et_t[0]) - 2, int(et_t[1]) + 15, 4)

    # Consola portatil TEKKO ONE descansando al frente
    tk = PalCanvas(76, 86)
    tk.iso_box(cx + 12, cy - 13, 0.32, 0.22, 4, 25, 1, 0, hi_c=31, edge_c=0, outline_c=0)
    tk.rect(cx + 10, cy - 19, 5, 3, 28)
    tk.px(cx + 10, cy - 19, 29)
    tk.px(cx + 8, cy - 17, 32)   # cruceta
    tk.px(cx + 16, cy - 18, 4)   # boton A rojo
    tk.px(cx + 15, cy - 16, 19)  # boton B verde
    s.blit(tk)
    return s


def build_clutter_cans() -> PalCanvas:
    """3 latas cilindricas/aplastadas 56x46 @ (28, 30) sin sombra baked."""
    s = PalCanvas(56, 46)
    cx, cy = 28, 30

    # Lata verde acostada atras-izquierda
    gcan = PalCanvas(56, 46)
    gcan.poly([(cx - 14, cy - 2), (cx - 4, cy - 7), (cx - 1, cy - 2), (cx - 11, cy + 3)], 18)
    gcan.line(cx - 13, cy - 2, cx - 4, cy - 7, 20)  # brillo superior
    gcan.line(cx - 11, cy + 2, cx - 2, cy - 2, 17)
    gcan.ellipse(cx - 12, cy + 1, 2, 3, 33)         # tapa metalica izq
    gcan.px(cx - 12, cy + 1, 30)
    gcan.outline(0)
    s.blit(gcan)

    # Lata azul inclinada/abollada al centro-derecha
    bcan = PalCanvas(56, 46)
    bcan.poly([(cx + 1, cy - 11), (cx + 9, cy - 10), (cx + 7, cy + 1), (cx - 1, cy)], 27)
    bcan.line(cx + 2, cy - 10, cx + 1, cy - 1, 28)   # brillo vertical
    bcan.line(cx + 7, cy - 9, cx + 6, cy, 26)
    bcan.px(cx + 4, cy - 5, 25)                     # abolladura
    bcan.px(cx + 5, cy - 4, 25)
    bcan.ellipse(cx + 5, cy - 11, 4, 2, 33)
    bcan.px(cx + 4, cy - 11, 41)
    bcan.px(cx + 6, cy - 11, 30)
    bcan.outline(0)
    s.blit(bcan)

    # Lata roja vertical adelante
    rcan = PalCanvas(56, 46)
    rcan.rect(cx - 5, cy - 5, 8, 9, 4)
    rcan.line(cx - 4, cy - 4, cx - 4, cy + 3, 37)   # reflejo
    rcan.line(cx + 1, cy - 4, cx + 1, cy + 3, 3)    # sombra derecha
    rcan.line(cx + 2, cy - 4, cx + 2, cy + 3, 2)
    rcan.ellipse(cx - 1, cy - 5, 4, 2, 33)
    rcan.px(cx - 2, cy - 5, 41)
    rcan.px(cx, cy - 5, 30)
    rcan.line(cx - 4, cy + 4, cx + 1, cy + 4, 31)   # borde metalico inferior
    rcan.outline(0)
    s.blit(rcan)
    return s


def build_clutter_clothes() -> PalCanvas:
    """Monton organico de ropa sucia 58x46 @ (29, 30) con pliegues y calcetin suelto."""
    s = PalCanvas(58, 46)
    cx, cy = 29, 30

    pile = PalCanvas(58, 46)
    # Pantalon mezclilla en base izquierda
    pile.ellipse(cx - 7, cy + 1, 9, 5, 26)
    pile.ellipse(cx - 9, cy - 1, 6, 3, 27)
    pile.line(cx - 13, cy + 2, cx - 4, cy + 4, 25)
    # Playera coral/rosa arrugada derecha
    pile.ellipse(cx + 5, cy + 1, 8, 5, 37)
    pile.ellipse(cx + 7, cy + 3, 6, 3, 3)
    pile.line(cx + 1, cy, cx + 8, cy + 2, 2)
    pile.px(cx + 3, cy - 2, 38)
    # Sueter crema/amarillo doblado encima
    pile.ellipse(cx - 1, cy - 4, 7, 4, 14)
    pile.ellipse(cx - 3, cy - 5, 4, 2, 15)
    pile.line(cx - 6, cy - 2, cx + 4, cy - 1, 12)
    pile.outline(0)
    s.blit(pile)

    # Calcetin blanco suelto con franja roja
    sock = PalCanvas(58, 46)
    sock.poly([(cx + 9, cy + 4), (cx + 16, cy + 2), (cx + 17, cy + 5), (cx + 10, cy + 7)], 40)
    sock.line(cx + 10, cy + 4, cx + 15, cy + 3, 41)
    sock.line(cx + 10, cy + 7, cx + 16, cy + 5, 32)
    sock.px(cx + 12, cy + 4, 4)
    sock.px(cx + 12, cy + 5, 4)
    sock.outline(0)
    s.blit(sock)
    return s


def build_clutter_box() -> PalCanvas:
    """Caja de pizza vieja entreabierta 60x48 @ (30, 32) con rebanada visible."""
    s = PalCanvas(60, 48)
    cx, cy = 30, 32

    # Base de carton de la caja
    nt_b, et_b, st_b, wt_b = s.iso_box(
        cx, cy + 1, 0.68, 0.54, 4, 12, 11, 10, hi_c=13, edge_c=9, outline_c=0
    )
    # Interior sombreado de la caja abierta
    s.poly([
        (nt_b[0], nt_b[1] + 1), (et_b[0] - 2, et_b[1] + 1),
        (st_b[0], st_b[1] - 1), (wt_b[0] + 2, wt_b[1] + 1),
    ], 9)

    # Rebanada triangular de pizza con queso derretido y pepperonis
    s.poly([(cx - 8, cy - 5), (cx + 3, cy - 9), (cx + 7, cy - 3)], 14)
    s.line(cx - 7, cy - 5, cx + 3, cy - 9, 15)  # brillo queso
    s.line(cx - 8, cy - 5, cx + 7, cy - 3, 12)  # orilla dorada
    s.px(cx - 1, cy - 6, 4)  # pepperoni 1
    s.px(cx + 3, cy - 5, 3)  # pepperoni 2
    s.px(cx + 1, cy - 7, 4)  # pepperoni 3

    # Tapa entreabierta anclada a ras en la arista trasera (wt_b -> nt_b)
    lid = PalCanvas(60, 48)
    lid.poly([
        (wt_b[0] + 1, wt_b[1]), (nt_b[0], nt_b[1]),
        (nt_b[0] - 2, nt_b[1] - 10), (wt_b[0] - 1, wt_b[1] - 9),
    ], 13)
    lid.line(wt_b[0], wt_b[1] - 9, nt_b[0] - 2, nt_b[1] - 10, 14)
    lid.line(wt_b[0] + 4, wt_b[1] - 4, nt_b[0] - 5, nt_b[1] - 5, 4)   # sello pizzeria
    lid.px(wt_b[0] + 7, wt_b[1] - 4, 19)
    lid.line(wt_b[0] + 1, wt_b[1], nt_b[0], nt_b[1], 9)
    lid.outline(0)
    s.blit(lid)
    return s


def _poster_base(
    w: int,
    h: int,
    cx: int,
    side: str,
    hw: int,
    top_y: int,
    bot_y: int,
    frame_c: int,
    frame_hi: int,
    tape_c: Optional[int],
    draw_inner: Callable[[PalCanvas, int, int, int, int, int], None],
) -> PalCanvas:
    """Base de poster isometrico 2:1 en pared north (pendiente +) o west (pendiente -)."""
    s = PalCanvas(w, h)
    dy = hw // 2 if side == "north" else -(hw // 2)
    # Esquinas del poster sobre la pared
    tl = (cx - hw, top_y - dy)
    tr = (cx + hw, top_y + dy)
    br = (cx + hw, bot_y + dy)
    bl = (cx - hw, bot_y - dy)

    # Papel / marco exterior con contorno
    base = PalCanvas(w, h)
    base.poly([tl, tr, br, bl], frame_c)
    base.line(tl[0], tl[1], tr[0], tr[1], frame_hi)
    # Relleno interior usando una funcion con coordenadas locales (u in [0..1], v in [0..1])
    min_x = max(0, cx - hw + 1)
    max_x = min(w - 1, cx + hw - 1)
    for x in range(min_x, max_x + 1):
        t = (x - (cx - hw)) / float(max(1, 2 * hw))
        y_slope = (top_y - dy) + t * (2 * dy)
        y_min = int(round(y_slope)) + 1
        y_max = int(round(y_slope + (bot_y - top_y))) - 1
        if x == cx - hw + 1 or x == cx + hw - 1:
            continue
        for y in range(y_min + 1, y_max):
            u = (x - (cx - hw + 2)) / float(max(1, 2 * hw - 4))
            v = (y - (y_min + 1)) / float(max(1, (y_max - 1) - (y_min + 1)))
            if 0 <= u <= 1 and 0 <= v <= 1:
                draw_inner(base, x, y, int(round(u * 100)), int(round(v * 100)), 0)

    # Cinta adhesiva en esquinas superiores (opcional)
    if tape_c is not None:
        base.line(tl[0] - 1, tl[1] + 1, tl[0] + 2, tl[1] - 1, tape_c)
        base.line(tl[0], tl[1] + 2, tl[0] + 2, tl[1], tape_c)
        base.line(tr[0] - 2, tr[1] - 1, tr[0] + 1, tr[1] + 1, tape_c)
        base.line(tr[0] - 2, tr[1], tr[0], tr[1] + 2, tape_c)

    base.outline(0)
    s.blit(base)
    return s


def build_poster_hombre_north() -> PalCanvas:
    """Poster gamer/arcade rojo-naranja en pared norte (32x64 @16,62)."""
    def inner(c: PalCanvas, x: int, y: int, u: int, v: int, _k: int) -> None:
        # Cielo/fondo atardecer arcade
        if v < 30:
            col = 3 if (x + y) % 3 else 4
        elif v < 56:
            col = 6 if v < 44 else 7
        elif v < 74:
            col = 8
        else:
            col = 25
        c.px(x, y, col)
        # Franja titulo arriba
        if 14 <= v <= 22 and 16 <= u <= 84:
            c.px(x, y, 15 if v < 19 else 14)
        # Emblema central (control / nave pixel retro)
        du = abs(u - 50)
        if 38 <= v <= 64 and du <= 26:
            if (v >= 46 and v <= 56 and du <= 22) or (v >= 39 and v < 46 and du <= 12):
                c.px(x, y, 0)
            if 48 <= v <= 54 and 28 <= u <= 38:
                c.px(x, y, 28)  # cruceta/visor cyan
            if 49 <= v <= 53 and 60 <= u <= 66:
                c.px(x, y, 4)   # boton A
            if 46 <= v <= 50 and 66 <= u <= 72:
                c.px(x, y, 15)  # boton B
            if 41 <= v <= 44 and 46 <= u <= 54:
                c.px(x, y, 41)  # brillo
        # Lineas inferiores estilo flyer
        if 82 <= v <= 86 and 20 <= u <= 80:
            c.px(x, y, 14)
        if 90 <= v <= 93 and 30 <= u <= 70:
            c.px(x, y, 39)

    return _poster_base(32, 64, 16, "north", 10, 12, 46, 40, 41, 15, inner)


def build_poster_hombre_west() -> PalCanvas:
    """Poster cohete sci-fi azul-cyan en pared oeste (32x64 @16,62)."""
    def inner(c: PalCanvas, x: int, y: int, u: int, v: int, _k: int) -> None:
        if v < 36:
            col = 25
        elif v < 72:
            col = 26
        else:
            col = 27
        c.px(x, y, col)
        # Estrellas
        if (u, v) in ((20, 18), (78, 22), (30, 62), (76, 48), (22, 78)):
            c.px(x, y, 15)
        # Orbita diagonal cyan
        if abs((u - 50) * 0.55 + (v - 48)) < 6 and 16 <= u <= 84:
            c.px(x, y, 28 if u % 2 else 29)
        # Cohete blanco + flama naranja
        du = abs(u - 50)
        if 20 <= v <= 60 and du <= (12 if v >= 32 else max(2, int((v - 18) * 0.85))):
            c.px(x, y, 41 if u <= 50 else 32)
            if 34 <= v <= 42 and du <= 4:
                c.px(x, y, 28)
        if 61 <= v <= 74 and du <= max(1, int((76 - v) * 0.65)):
            c.px(x, y, 8 if v < 67 else 7)
        if 82 <= v <= 86 and 18 <= u <= 82:
            c.px(x, y, 29)

    return _poster_base(32, 64, 16, "west", 10, 12, 46, 33, 41, 14, inner)


def build_poster_mujer_north() -> PalCanvas:
    """Poster city-pop magenta/atardecer en pared norte (32x64 @16,62)."""
    def inner(c: PalCanvas, x: int, y: int, u: int, v: int, _k: int) -> None:
        if v < 36:
            col = 34
        elif v < 64:
            col = 35
        else:
            col = 36
        c.px(x, y, col)
        # Sol grande coral/crema con rayas
        dist2 = (u - 50) ** 2 + ((v - 44) * 1.15) ** 2
        if dist2 <= 28 ** 2:
            if v < 46:
                c.px(x, y, 15 if v < 34 else 39)
            elif (v // 5) % 2 == 0:
                c.px(x, y, 38)
            else:
                c.px(x, y, 37)
        # Horizonte ciudad oscura + ondas
        if v >= 70:
            if 18 <= u <= 32 and v >= 68:
                c.px(x, y, 1)
            elif 40 <= u <= 58 and v >= 62:
                c.px(x, y, 1)
            elif 66 <= u <= 82 and v >= 72:
                c.px(x, y, 1)
            else:
                c.px(x, y, 25 if v < 84 else 2)
        if 10 <= v <= 16 and 20 <= u <= 80:
            c.px(x, y, 40)

    return _poster_base(32, 64, 16, "north", 10, 12, 46, 40, 41, 39, inner)


def build_poster_mujer_west() -> PalCanvas:
    """Poster lo-fi botanico/luna verde-turquesa en pared oeste (32x64 @16,62)."""
    def inner(c: PalCanvas, x: int, y: int, u: int, v: int, _k: int) -> None:
        c.px(x, y, 16 if v < 48 else 21)
        # Luna llena pastel
        if (u - 50) ** 2 + (v - 28) ** 2 <= 18 ** 2:
            c.px(x, y, 15 if (u - 46) ** 2 + (v - 24) ** 2 <= 13 ** 2 else 24)
        # Tallo y hojas isometricas
        if 40 <= v <= 88 and abs(u - 50) <= 3:
            c.px(x, y, 18)
        if 46 <= v <= 56 and 28 <= u <= 48 and abs((v - 51) + (u - 38) * 0.4) < 5:
            c.px(x, y, 20 if v < 51 else 19)
        if 56 <= v <= 66 and 52 <= u <= 74 and abs((v - 61) - (u - 63) * 0.4) < 5:
            c.px(x, y, 23 if v < 61 else 19)
        if 68 <= v <= 78 and 30 <= u <= 48 and abs((v - 73) + (u - 39) * 0.4) < 5:
            c.px(x, y, 19)
        # Acento floral rosa
        if 84 <= v <= 90 and 24 <= u <= 76:
            c.px(x, y, 39 if u % 2 else 38)

    return _poster_base(32, 64, 16, "west", 10, 12, 46, 24, 41, 38, inner)


def build_poster_retro() -> PalCanvas:
    """Poster coleccionable con marco dorado (mejora poster_retro, 36x64 @18,62)."""
    def inner(c: PalCanvas, x: int, y: int, u: int, v: int, _k: int) -> None:
        # Fondo azul real con rayos starburst
        ang_bin = int((math.atan2(v - 48, u - 50) + math.pi) / (math.pi / 6))
        c.px(x, y, 26 if ang_bin % 2 == 0 else 27)
        # Rayo / estrella dorada central
        dist2 = (u - 50) ** 2 + ((v - 46) * 1.1) ** 2
        if dist2 <= 26 ** 2:
            c.px(x, y, 15 if dist2 <= 18 ** 2 else 8)
        # Consola / cartucho retro TEKKO
        if 32 <= v <= 62 and 34 <= u <= 66:
            c.px(x, y, 4 if v < 40 else 41)
            if 42 <= v <= 52 and 39 <= u <= 61:
                c.px(x, y, 28 if v < 48 else 29)
            if 55 <= v <= 59 and 42 <= u <= 48:
                c.px(x, y, 0)
            if 55 <= v <= 58 and 56 <= u <= 60:
                c.px(x, y, 4)
        # Banda titulo inferior dorada
        if 76 <= v <= 88 and 14 <= u <= 86:
            c.px(x, y, 14 if v < 82 else 8)
        if 80 <= v <= 84 and 24 <= u <= 76 and (u // 8) % 2 == 0:
            c.px(x, y, 4)

    return _poster_base(36, 64, 18, "north", 12, 10, 48, 12, 14, None, inner)


DORM_ITEMS = [
    ("bed", "Cama sin tender", "dorm", "furniture", (52, 62), [2, 1], None, build_bed),
    ("desk", "Escritorio y laptop", "dorm", "furniture", (46, 60), [2, 1], None, build_desk),
    ("fridge", "Mini-refri", "dorm", "furniture", (32, 58), [1, 1], None, build_fridge),
    ("wardrobe", "Armario", "dorm", "furniture", (37, 78), [1, 1], None, build_wardrobe),
    ("plant", "Planta sobreviviente", "dorm", "decor", (24, 48), [1, 1], None, build_plant),
    ("trash_bin", "Bote de basura", "dorm", "prop", (29, 52), [1, 1], None, build_trash_bin),
    ("tekko_console", "Consola TEKKO", "dorm", "prop", (38, 62), [1, 1], None, build_tekko_console),
    ("clutter_cans", "Latas aplastadas", "dorm", "clutter", (28, 30), [1, 1], [15, 6, 0, 2], build_clutter_cans),
    ("clutter_clothes", "Ropa tirada", "dorm", "clutter", (29, 30), [1, 1], [16, 7, 0, 2], build_clutter_clothes),
    ("clutter_box", "Caja de pizza vieja", "dorm", "clutter", (30, 32), [1, 1], [17, 8, 0, 2], build_clutter_box),
    ("poster_hombre_north", "Póster Hombre (Norte)", "dorm", "decor", (16, 62), [1, 1], None, build_poster_hombre_north),
    ("poster_hombre_west", "Póster Hombre (Oeste)", "dorm", "decor", (16, 62), [1, 1], None, build_poster_hombre_west),
    ("poster_mujer_north", "Póster Mujer (Norte)", "dorm", "decor", (16, 62), [1, 1], None, build_poster_mujer_north),
    ("poster_mujer_west", "Póster Mujer (Oeste)", "dorm", "decor", (16, 62), [1, 1], None, build_poster_mujer_west),
    ("poster_retro", "Póster Coleccionable", "dorm", "decor", (18, 62), [1, 1], None, build_poster_retro),
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Genera sprites remasterizados de muebles basicos del Cuarto 204.")
    parser.add_argument("--write-catalog", action="store_true", help="Sobrescribe/actualiza recipes/furniture_catalog.json.")
    parser.add_argument("--only", help="Lista separada por comas de IDs a generar (sin sobrescribir los demas).")
    args = parser.parse_args()
    only_set = {x.strip() for x in args.only.split(",") if x.strip()} if args.only else None

    pal = load_palette()
    FURN_DIR.mkdir(parents=True, exist_ok=True)
    RECIPES_DIR.mkdir(parents=True, exist_ok=True)

    existing: dict = {"version": 1, "items": {}}
    if CATALOG_FILE.is_file():
        raw = json.loads(CATALOG_FILE.read_text(encoding="utf-8"))
        if isinstance(raw, dict) and isinstance(raw.get("items"), dict):
            existing = raw

    items_map = dict(existing.get("items", {}))
    for fid, name, room, category, anchor, tiles, floor_shadow, fn in DORM_ITEMS:
        if only_set is not None and fid not in only_set:
            continue
        canvas = fn()
        im = canvas.to_image(pal)
        out = FURN_DIR / f"{fid}.png"
        im.save(out, format="PNG")
        print(f"[OK] {fid:20s} -> {out.name} ({im.width}x{im.height} @{anchor[0]},{anchor[1]})")
        if args.write_catalog or fid not in items_map:
            items_map[fid] = {
                "name": name,
                "room": room,
                "category": category,
                "anchor": [int(anchor[0]), int(anchor[1])],
                "tiles": [int(tiles[0]), int(tiles[1])],
                "floor_shadow": list(floor_shadow) if floor_shadow is not None else None,
            }

    if args.write_catalog or not CATALOG_FILE.is_file():
        CATALOG_FILE.write_text(
            json.dumps({"version": 1, "items": items_map}, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        print(f"[OK] Catalogo escrito en: {CATALOG_FILE} ({len(items_map)} items)")


if __name__ == "__main__":
    main()
