#!/usr/bin/env python3
"""Generador artesanal de pixel art isometrico 2:1 para muebles, props y assets
del resto del Capitulo 1 (Pasillo, Bano, Explanada, Biblioteca, Baratijas,
Cafeteria) y el perrito (dog) de Slacker U, estilo Crazy Campus / DS.

Orientacion isometrica (art_surface.py):
  +gx -> SE (abajo-derecha) | +gy -> SW (abajo-izquierda)
  - Muebles apoyados en Pared Norte (gy=-0.5) miran hacia SW (cara wt-st-s-w).
  - Muebles apoyados en Pared Oeste (gx=-0.5) miran hacia SE (cara st-et-e-s).
  - Paleta oficial estricta de 42 colores, alfa binario {0,255}.
  - Sin sombras semi-transparentes horneadas (van en floor_shadow).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Callable, List, Optional, Tuple

MOD_ROOT = Path(__file__).resolve().parent
if str(MOD_ROOT) not in sys.path:
    sys.path.insert(0, str(MOD_ROOT))

from build_dorm_furniture import (  # noqa: E402
    CATALOG_FILE,
    FURN_DIR,
    HALF_H,
    HALF_W,
    RECIPES_DIR,
    PalCanvas,
    load_palette,
)

Pt = Tuple[float, float]


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def _lerp_pt(p0: Pt, p1: Pt, t: float) -> Pt:
    return (_lerp(p0[0], p1[0], t), _lerp(p0[1], p1[1], t))


def _face_quad(p_bl: Pt, p_br: Pt, p_tr: Pt, p_tl: Pt, u0: float, u1: float, v0: float, v1: float) -> List[Pt]:
    """Sub-cuadrilatero parametrico en una cara isometrica (u: izq->der, v: abajo->arriba)."""
    b0 = _lerp_pt(p_bl, p_br, u0)
    b1 = _lerp_pt(p_bl, p_br, u1)
    t0 = _lerp_pt(p_tl, p_tr, u0)
    t1 = _lerp_pt(p_tl, p_tr, u1)
    return [
        _lerp_pt(b0, t0, v0),
        _lerp_pt(b1, t1, v0),
        _lerp_pt(b1, t1, v1),
        _lerp_pt(b0, t0, v1),
    ]


def _face_px_line(
    c: PalCanvas,
    p_bl: Pt,
    p_br: Pt,
    p_tr: Pt,
    p_tl: Pt,
    u0: float,
    u1: float,
    v: float,
    col: int,
) -> None:
    q = _face_quad(p_bl, p_br, p_tr, p_tl, u0, u1, v, v)
    c.line(q[0][0], q[0][1], q[1][0], q[1][1], col)


def _box_faces(c: PalCanvas, cx: float, cy: float, gw: float, gd: float, h: int):
    """Devuelve (nt, et, st, wt, n, e, s, w) para dibujar detalles alineados a caras."""
    n, e, s, w = c.iso_pts(cx, cy, gw, gd)
    nt, et, st, wt = (n[0], n[1] - h), (e[0], e[1] - h), (s[0], s[1] - h), (w[0], w[1] - h)
    return nt, et, st, wt, n, e, s, w


def _add_sw_rect(c: PalCanvas, cx: float, cy: float, gw: float, gd: float, h: int, u0: float, u1: float, v0: float, v1: float, col: int) -> None:
    _nt, _et, st, wt, _n, _e, s, w = _box_faces(c, cx, cy, gw, gd, h)
    c.poly(_face_quad(w, s, st, wt, u0, u1, v0, v1), col)


def _add_se_rect(c: PalCanvas, cx: float, cy: float, gw: float, gd: float, h: int, u0: float, u1: float, v0: float, v1: float, col: int) -> None:
    _nt, et, st, _wt, _n, e, s, _w = _box_faces(c, cx, cy, gw, gd, h)
    c.poly(_face_quad(s, e, et, st, u0, u1, v0, v1), col)


def _add_sw_outline(c: PalCanvas, cx: float, cy: float, gw: float, gd: float, h: int, u0: float, u1: float, v0: float, v1: float, col: int) -> None:
    _nt, _et, st, wt, _n, _e, s, w = _box_faces(c, cx, cy, gw, gd, h)
    pts = _face_quad(w, s, st, wt, u0, u1, v0, v1)
    for i in range(4):
        c.line(pts[i][0], pts[i][1], pts[(i + 1) % 4][0], pts[(i + 1) % 4][1], col)


def _add_se_outline(c: PalCanvas, cx: float, cy: float, gw: float, gd: float, h: int, u0: float, u1: float, v0: float, v1: float, col: int) -> None:
    _nt, et, st, _wt, _n, e, s, _w = _box_faces(c, cx, cy, gw, gd, h)
    pts = _face_quad(s, e, et, st, u0, u1, v0, v1)
    for i in range(4):
        c.line(pts[i][0], pts[i][1], pts[(i + 1) % 4][0], pts[(i + 1) % 4][1], col)


def _iso_slab_detail(c: PalCanvas, cx: float, cy: float, gw: float, gd: float, col: int) -> None:
    n, e, s, w = c.iso_pts(cx, cy, gw, gd)
    c.poly([n, e, s, w], col)


def _clean_interior_edges(c: PalCanvas, outline_c: int = 0) -> None:
    """Asegura contorno exterior nitido solo si se desea."""
    c.outline(outline_c)


# ===========================================================================
# 1. BOARD (Tablon de anuncios — mira hacia SW, apoyado en pared Norte / patio)
# ===========================================================================
def build_board() -> PalCanvas:
    c = PalCanvas(72, 86)
    cx, cy = 36, 66
    # Postes de madera con zapata oscura
    c.iso_box(cx - 15, cy - 6, 0.14, 0.16, 26, 12, 10, 9, hi_c=13, edge_c=9)
    c.iso_box(cx + 15, cy + 9, 0.14, 0.16, 26, 12, 10, 9, hi_c=13, edge_c=9)
    # Travesano inferior pegado bajo el marco
    c.iso_box(cx, cy - 19, 1.08, 0.12, 4, 12, 10, 9, hi_c=13, edge_c=9)
    # Marco del tablero de corcho (orientado a SW)
    c.iso_box(cx, cy - 24, 1.24, 0.18, 28, 12, 11, 9, hi_c=13, edge_c=9)
    # Fondo de corcho calido en cara SW
    _add_sw_rect(c, cx, cy - 24, 1.24, 0.18, 28, 0.08, 0.92, 0.12, 0.88, 13)
    # Textura sutil de corcho
    _nt, _et, st, wt, _n, _e, s, w = _box_faces(c, cx, cy - 24, 1.24, 0.18, 28)
    for u, v in ((0.18, 0.25), (0.42, 0.72), (0.68, 0.30), (0.82, 0.68), (0.30, 0.50)):
        pt = _face_quad(w, s, st, wt, u, u, v, v)[0]
        c.px(pt[0], pt[1], 12)
    # Header/tejadillo verde campus
    c.iso_box(cx, cy - 52, 1.32, 0.26, 4, 18, 17, 16, hi_c=19, edge_c=16)
    # 4 volantes con tachuelas rojas/azules
    flyers = [
        (0.13, 0.34, 0.42, 0.80, 15, 4),   # crema + pin rojo
        (0.39, 0.60, 0.48, 0.84, 39, 27),  # rosado + pin azul
        (0.66, 0.86, 0.34, 0.76, 24, 4),   # menta + pin rojo
        (0.28, 0.52, 0.18, 0.40, 40, 8),   # blanco + pin dorado
    ]
    for u0, u1, v0, v1, fc, pc in flyers:
        _add_sw_rect(c, cx, cy - 24, 1.24, 0.18, 28, u0, u1, v0, v1, fc)
        _add_sw_outline(c, cx, cy - 24, 1.24, 0.18, 28, u0, u1, v0, v1, 10)
        _face_px_line(c, w, s, st, wt, u0 + 0.03, u1 - 0.03, v1 - 0.12, 31)
        _face_px_line(c, w, s, st, wt, u0 + 0.03, u1 - 0.05, v1 - 0.20, 32)
        pin = _face_quad(w, s, st, wt, (u0 + u1) * 0.5, (u0 + u1) * 0.5, v1 - 0.04, v1 - 0.04)[0]
        c.px(pin[0], pin[1], pc)
    # Sombra interior superior en marco
    _face_px_line(c, w, s, st, wt, 0.08, 0.92, 0.87, 10)
    return c


# ===========================================================================
# 2. STORAGE_LOCKER (Puerta/closet de bodega de limpieza — mira SW, pared Norte)
# ===========================================================================
def build_storage_locker() -> PalCanvas:
    c = PalCanvas(68, 100)
    cx, cy = 34, 76
    # Gabinete/closet metalico alto de limpieza
    c.iso_box(cx, cy, 0.88, 0.36, 58, 32, 31, 30, hi_c=33, edge_c=25)
    # Cornisa superior oscura
    c.iso_box(cx, cy - 58, 0.92, 0.40, 4, 33, 31, 25, hi_c=41, edge_c=25)
    # Puerta hundida SW
    _add_sw_rect(c, cx, cy, 0.88, 0.36, 58, 0.10, 0.90, 0.05, 0.92, 32)
    _add_sw_outline(c, cx, cy, 0.88, 0.36, 58, 0.10, 0.90, 0.05, 0.92, 25)
    _nt, _et, st, wt, _n, _e, s, w = _box_faces(c, cx, cy, 0.88, 0.36, 58)
    # Franja de peligro amarilla/negra arriba
    _add_sw_rect(c, cx, cy, 0.88, 0.36, 58, 0.14, 0.86, 0.80, 0.88, 8)
    for u in (0.18, 0.34, 0.50, 0.66):
        _add_sw_rect(c, cx, cy, 0.88, 0.36, 58, u, u + 0.08, 0.80, 0.88, 1)
    # Rejillas de ventilacion arriba y abajo
    for v in (0.64, 0.69, 0.74, 0.14, 0.19, 0.24):
        _face_px_line(c, w, s, st, wt, 0.22, 0.78, v, 25)
    # Manija + candado dorado grueso (Cap. 3+)
    _add_sw_rect(c, cx, cy, 0.88, 0.36, 58, 0.68, 0.80, 0.42, 0.47, 25)
    _add_sw_rect(c, cx, cy, 0.88, 0.36, 58, 0.69, 0.83, 0.36, 0.44, 8)
    _add_sw_outline(c, cx, cy, 0.88, 0.36, 58, 0.69, 0.83, 0.36, 0.44, 9)
    # Destello metalico en puerta
    _add_sw_rect(c, cx, cy, 0.88, 0.36, 58, 0.14, 0.20, 0.30, 0.60, 33)
    # Escoba/etiqueta roja
    _add_sw_rect(c, cx, cy, 0.88, 0.36, 58, 0.28, 0.58, 0.48, 0.57, 4)
    _face_px_line(c, w, s, st, wt, 0.31, 0.55, 0.525, 41)
    return c


# ===========================================================================
# 3. HALL_LOCKERS (3 casilleros estudiantiles — mira SW, pared Norte)
# ===========================================================================
def build_hall_lockers() -> PalCanvas:
    c = PalCanvas(96, 100)
    cx, cy = 48, 76
    # Zocalo oscuro
    c.iso_box(cx, cy, 1.54, 0.54, 5, 30, 25, 1, hi_c=31, edge_c=0)
    # Cuerpo de 3 casilleros azul campus
    c.iso_box(cx, cy - 5, 1.54, 0.54, 54, 28, 27, 26, hi_c=40, edge_c=25)
    # Tapa superior
    c.iso_box(cx, cy - 59, 1.58, 0.58, 3, 33, 28, 26, hi_c=41, edge_c=25)
    _nt, _et, st, wt, _n, _e, s, w = _box_faces(c, cx, cy - 5, 1.54, 0.54, 54)
    # 3 puertas individuales en cara SW
    for i in range(3):
        u0 = 0.04 + i * 0.31
        u1 = u0 + 0.28
        # Panel
        _add_sw_rect(c, cx, cy - 5, 1.54, 0.54, 54, u0, u1, 0.05, 0.94, 27)
        if i == 0:
            _add_sw_rect(c, cx, cy - 5, 1.54, 0.54, 54, u0 + 0.02, u0 + 0.07, 0.12, 0.88, 28)
        _add_sw_outline(c, cx, cy - 5, 1.54, 0.54, 54, u0, u1, 0.05, 0.94, 25)
        # Rejillas
        for v in (0.76, 0.81, 0.86):
            _face_px_line(c, w, s, st, wt, u0 + 0.05, u1 - 0.05, v, 25)
        # Placa numerica
        _add_sw_rect(c, cx, cy - 5, 1.54, 0.54, 54, u0 + 0.08, u1 - 0.08, 0.65, 0.71, 40)
        # Sticker o nota en puerta central
        if i == 1:
            _add_sw_rect(c, cx, cy - 5, 1.54, 0.54, 54, u0 + 0.05, u0 + 0.14, 0.34, 0.48, 8)
            _add_sw_rect(c, cx, cy - 5, 1.54, 0.54, 54, u0 + 0.12, u0 + 0.21, 0.22, 0.30, 38)
        elif i == 2:
            _add_sw_rect(c, cx, cy - 5, 1.54, 0.54, 54, u0 + 0.06, u0 + 0.18, 0.38, 0.47, 19)
        # Manija + candado
        _add_sw_rect(c, cx, cy - 5, 1.54, 0.54, 54, u1 - 0.07, u1 - 0.03, 0.43, 0.52, 33)
        if i != 1:
            _add_sw_rect(c, cx, cy - 5, 1.54, 0.54, 54, u1 - 0.08, u1 - 0.02, 0.38, 0.44, 8)
    # Mochila azul olvidada en la cima del casillero izquierdo
    c.iso_box(cx - 12, cy - 62, 0.36, 0.28, 10, 4, 3, 2, hi_c=37, edge_c=1)
    return c


def _iso_pos(cx: float, cy: float, gx: float, gy: float, z: float = 0.0) -> Tuple[float, float]:
    """Posicion de pantalla para un desplazamiento isometrico (gx, gy) y altura z."""
    return (cx + (gx - gy) * HALF_W, cy + (gx + gy) * HALF_H - z)


# ===========================================================================
# 4. SHOWER (Regadera compartida — espalda en pared Norte, cortina con pliegues)
# ===========================================================================
def build_shower() -> PalCanvas:
    c = PalCanvas(78, 106)
    cx, cy = 39, 82
    # Plato de ceramica con borde suave
    c.iso_box(cx, cy, 0.90, 0.90, 8, 41, 33, 32, hi_c=41, edge_c=30)
    # Interior del plato (borde azulado)
    _iso_slab_detail(c, cx, cy - 8, 0.72, 0.72, 33)
    # Desague central
    c.rect(cx - 2, cy - 9, 5, 3, 30)
    c.px(cx, cy - 8, 0)
    # Pared trasera de azulejos asentada flush sobre borde NE (-gy)
    c.iso_box(cx + 12, cy - 13, 0.88, 0.14, 56, 40, 33, 29, hi_c=41, edge_c=21)
    # Lineas de azulejo en cara SW de la pared trasera
    _nt, _et, st, wt, _n, _e, s, w = _box_faces(c, cx + 12, cy - 13, 0.88, 0.14, 56)
    for v in (0.18, 0.36, 0.54, 0.72, 0.88):
        _face_px_line(c, w, s, st, wt, 0.04, 0.96, v, 29)
    for u in (0.25, 0.50, 0.75):
        p0 = _face_quad(w, s, st, wt, u, u, 0.0, 1.0)
        c.line(p0[0][0], p0[0][1], p0[3][0], p0[3][1], 29)
    # Tubo y regadera cromada montada en pared trasera mirando hacia SW
    _add_sw_rect(c, cx + 12, cy - 13, 0.88, 0.14, 56, 0.44, 0.52, 0.34, 0.78, 32)
    # Llaves azul (fria) y roja (caliente) + jabonera con shampoo coral
    _add_sw_rect(c, cx + 12, cy - 13, 0.88, 0.14, 56, 0.34, 0.62, 0.34, 0.40, 33)
    p_cold = _face_quad(w, s, st, wt, 0.38, 0.38, 0.37, 0.37)[0]
    p_hot = _face_quad(w, s, st, wt, 0.58, 0.58, 0.37, 0.37)[0]
    c.px(p_cold[0], p_cold[1], 27)
    c.px(p_hot[0], p_hot[1], 4)
    # Repisa con shampoo
    _add_sw_rect(c, cx + 12, cy - 13, 0.88, 0.14, 56, 0.14, 0.34, 0.24, 0.29, 41)
    _add_sw_rect(c, cx + 12, cy - 13, 0.88, 0.14, 56, 0.17, 0.26, 0.29, 0.40, 37)
    # Brazo y alcachofa saliendo hacia SW (despejado del poste para maxima legibilidad)
    c.line(cx + 10, cy - 58, cx + 2, cy - 53, 32)
    c.rect(cx - 1, cy - 54, 7, 4, 33)
    c.line(cx - 1, cy - 51, cx + 5, cy - 51, 28)
    # Gotitas de agua cayendo hacia el plato
    for gx_o, gy_o in ((0, -46), (3, -42), (6, -44), (-1, -35), (2, -31), (5, -33), (0, -24), (4, -21), (1, -14)):
        c.rect(cx + gx_o, cy + gy_o, 2, 3, 28)
        c.px(cx + gx_o, cy + gy_o, 41)
    # Poste cromado de esquina uniendo pared trasera y mampara
    c.rect(cx - 2, cy - 72, 3, 56, 32)
    c.line(cx - 2, cy - 72, cx - 2, cy - 17, 41)
    # Mampara de vidrio translucido lateral NW (-gx) asentada flush sobre el plato
    c.iso_box(cx - 12, cy - 13, 0.14, 0.84, 54, 41, 29, 28, hi_c=41, edge_c=21)
    # Brillos diagonales en mampara
    c.line(cx - 20, cy - 50, cx - 8, cy - 32, 41)
    c.line(cx - 17, cy - 54, cx - 7, cy - 39, 40)

    # --- Barra metalica superior en L (frente SW + retorno SE a pared trasera) ---
    p_w = _iso_pos(cx, cy, -0.42, 0.42, 57)   # anclaje en borde delantero mampara NW
    p_s = _iso_pos(cx, cy, 0.42, 0.42, 57)    # esquina delantera SW/SE
    p_e = _iso_pos(cx, cy, 0.42, -0.38, 57)   # anclaje en pared trasera de azulejos

    # Retorno SE de la barra (p_s -> p_e)
    for dy_r, col in ((-1, 0), (2, 0), (0, 41), (1, 32)):
        c.line(p_s[0], p_s[1] + dy_r, p_e[0], p_e[1] + dy_r, col)
    # Frente SW de la barra (p_w -> p_s)
    for dy_r, col in ((-1, 0), (2, 0), (0, 41), (1, 32)):
        c.line(p_w[0], p_w[1] + dy_r, p_s[0], p_s[1] + dy_r, col)
    # Soportes cromados en los extremos y codo frontal
    for sx_p, sy_p in (p_w, p_s, p_e):
        c.rect(int(round(sx_p)) - 1, int(round(sy_p)) - 1, 3, 4, 30)
        c.px(int(round(sx_p)), int(round(sy_p)), 41)

    # --- Cortina de bano recogida/semiabierta hacia el costado izquierdo (SW) ---
    # Ocupa t=0.05..0.62 de la barra SW, dejando abierta la zona central/derecha
    # para ver la regadera, el agua y los azulejos interiores.
    curt = PalCanvas(78, 106)
    n_pleats = 5
    t_start, t_end = 0.04, 0.64
    for i in range(n_pleats):
        u0 = t_start + (t_end - t_start) * (i / n_pleats)
        u1 = t_start + (t_end - t_start) * ((i + 1) / n_pleats)
        # En la parte inferior la cortina se recoge suavemente hacia la izquierda
        b0 = t_start + (t_end - t_start) * 0.80 * (i / n_pleats)
        b1 = t_start + (t_end - t_start) * 0.80 * ((i + 1) / n_pleats)
        top0 = _lerp_pt(p_w, p_s, u0)
        top1 = _lerp_pt(p_w, p_s, u1)
        bot0_base = _lerp_pt(p_w, p_s, b0)
        bot1_base = _lerp_pt(p_w, p_s, b1)
        # Altura de la cortina (cuelga hasta el borde del plato con dobladillo ondulado)
        h_drop = 48 + (1 if i % 2 == 0 else -1)
        q = [
            (top0[0], top0[1] + 2),
            (top1[0], top1[1] + 2),
            (bot1_base[0], bot1_base[1] + h_drop),
            (bot0_base[0], bot0_base[1] + h_drop),
        ]
        # Alternar tonos de pliegue: crema claro (40/41) y sombra lavanda suave (33/32)
        base_col = 40 if i % 2 == 0 else 33
        curt.poly(q, base_col)
        # Pliegue vertical de luz en el borde izquierdo del gajo par y sombra en el impar
        if i % 2 == 0:
            curt.line(q[0][0] + 1, q[0][1] + 1, q[3][0] + 1, q[3][1] - 1, 41)
        else:
            curt.line(q[1][0], q[1][1] + 1, q[2][0], q[2][1] - 1, 32)
        # Dos franjas decorativas horizontales (menta + coral suave) en bloques limpios
        for v_stripe, col_even, col_odd in ((0.22, 23, 22), (0.75, 38, 37)):
            s_tl = _lerp_pt(q[0], q[3], v_stripe)
            s_tr = _lerp_pt(q[1], q[2], v_stripe)
            s_bl = _lerp_pt(q[0], q[3], v_stripe + 0.06)
            s_br = _lerp_pt(q[1], q[2], v_stripe + 0.06)
            curt.poly([s_tl, s_tr, s_br, s_bl], col_even if i % 2 == 0 else col_odd)

    # Cinta/lazo lateral recogiendo la cortina a media altura
    tie_l = _lerp_pt(p_w, p_s, 0.04)
    tie_r = _lerp_pt(p_w, p_s, 0.56)
    curt.line(tie_l[0], tie_l[1] + 28, tie_r[0], tie_r[1] + 26, 21)
    curt.line(tie_l[0], tie_l[1] + 29, tie_r[0], tie_r[1] + 27, 29)

    # Contorno exterior limpio de la cortina y composicion
    curt.outline(0)
    c.blit(curt, 0, 0)

    # Anillos cromados abrazando la barra superior (sobre cortina + 2 sueltos en tramo abierto)
    for idx in range(n_pleats + 1):
        u_ring = t_start + (t_end - t_start) * (idx / n_pleats)
        rx, ry = _lerp_pt(p_w, p_s, u_ring)
        ix, iy = int(round(rx)), int(round(ry))
        c.rect(ix - 1, iy - 1, 2, 4, 0)
        c.px(ix, iy - 1, 41)
        c.px(ix, iy + 1, 33)
    for u_open in (0.78, 0.90):
        rx, ry = _lerp_pt(p_w, p_s, u_open)
        ix, iy = int(round(rx)), int(round(ry))
        c.px(ix, iy - 1, 41)
        c.px(ix, iy + 2, 32)
    return c


# ===========================================================================
# 5. SINK (Lavabo y espejo — CORREGIDO! Espejo y cajones miran AMBOS hacia SW)
# ===========================================================================
def build_sink() -> PalCanvas:
    c = PalCanvas(74, 96)
    cx, cy = 37, 72
    # Gabinete base apoyado en pared Norte (mira hacia SW)
    c.iso_box(cx, cy, 0.86, 0.62, 24, 33, 32, 30, hi_c=41, edge_c=25)
    _nt, _et, st, wt, _n, _e, s, w = _box_faces(c, cx, cy, 0.86, 0.62, 24)
    # 2 puertas/cajones en cara SW con tiradores cromados
    _add_sw_rect(c, cx, cy, 0.86, 0.62, 24, 0.08, 0.46, 0.12, 0.84, 33)
    _add_sw_rect(c, cx, cy, 0.86, 0.62, 24, 0.54, 0.92, 0.12, 0.84, 33)
    _add_sw_outline(c, cx, cy, 0.86, 0.62, 24, 0.08, 0.46, 0.12, 0.84, 30)
    _add_sw_outline(c, cx, cy, 0.86, 0.62, 24, 0.54, 0.92, 0.12, 0.84, 30)
    _add_sw_rect(c, cx, cy, 0.86, 0.62, 24, 0.36, 0.42, 0.48, 0.66, 41)
    _add_sw_rect(c, cx, cy, 0.86, 0.62, 24, 0.58, 0.64, 0.48, 0.66, 41)
    # Encimera blanca porcelana
    c.iso_box(cx, cy - 24, 0.90, 0.66, 5, 41, 33, 31, hi_c=41, edge_c=25)
    # Poza azulada del lavabo en la encimera
    _iso_slab_detail(c, cx - 1, cy - 28, 0.52, 0.34, 29)
    _iso_slab_detail(c, cx - 1, cy - 27, 0.42, 0.24, 28)
    # Desague
    c.px(cx - 1, cy - 28, 25)
    # Espejo montado en borde trasero (pared Norte, -gy) mirando EXACTAMENTE hacia SW!
    c.iso_box(cx + 8, cy - 33, 0.84, 0.12, 32, 33, 29, 30, hi_c=41, edge_c=25)
    _add_sw_rect(c, cx + 8, cy - 33, 0.84, 0.12, 32, 0.08, 0.92, 0.10, 0.90, 29)
    _nt2, _et2, st2, wt2, _n2, _e2, s2, w2 = _box_faces(c, cx + 8, cy - 33, 0.84, 0.12, 32)
    # Destellos diagonales en el espejo mirando SW
    d0 = _face_quad(w2, s2, st2, wt2, 0.18, 0.18, 0.24, 0.24)[0]
    d1 = _face_quad(w2, s2, st2, wt2, 0.46, 0.46, 0.82, 0.82)[0]
    c.line(d0[0], d0[1], d1[0], d1[1], 41)
    d2 = _face_quad(w2, s2, st2, wt2, 0.42, 0.42, 0.18, 0.18)[0]
    d3 = _face_quad(w2, s2, st2, wt2, 0.68, 0.68, 0.72, 0.72)[0]
    c.line(d2[0], d2[1], d3[0], d3[1], 41)
    # Grifo cromado frente al espejo
    c.rect(cx + 2, cy - 37, 3, 7, 32)
    c.rect(cx, cy - 37, 5, 2, 41)
    # Vaso de cepillo + jabon liquido en la esquina
    c.rect(cx - 11, cy - 34, 4, 5, 21)
    c.rect(cx - 10, cy - 38, 2, 4, 37)
    c.rect(cx + 10, cy - 26, 4, 5, 23)
    c.px(cx + 11, cy - 27, 41)
    return c


# ===========================================================================
# 6. TOILET (Cubiculo/cabina de bano universitario — pared Oeste, mira SE!)
# ===========================================================================
def build_toilet() -> PalCanvas:
    c = PalCanvas(64, 82)
    cx, cy = 32, 60

    # --- 1. Mampara divisoria trasera NE (gy = -0.48, se une sin escalon con la SW vecina) ---
    # Dos patas metalicas cortas en la base (estilo bano universitario)
    for gx_leg in (-0.36, 0.34):
        lx, ly = _iso_pos(cx, cy, gx_leg, -0.48, 0)
        c.iso_box(lx, ly, 0.07, 0.07, 7, 33, 32, 30, hi_c=41, edge_c=25)
    # Panel divisorio NE elevado 6px sobre el piso (gx in [-0.47..+0.41], centro -0.03)
    nx_p, ny_p = _iso_pos(cx, cy, -0.03, -0.48, 6)
    c.iso_box(nx_p, ny_p, 0.88, 0.06, 36, 33, 21, 17, hi_c=41, edge_c=16)
    # Junta horizontal discreta en cara interior SW de la mampara NE
    _nt, _et, st, wt, _n, _e, s, w = _box_faces(c, nx_p, ny_p, 0.88, 0.06, 36)
    _face_px_line(c, w, s, st, wt, 0.04, 0.96, 0.50, 17)
    # Portarrollos de papel higienico montado en la mampara NE interior
    tpx, tpy = _iso_pos(cx, cy, 0.04, -0.39, 17)
    c.iso_box(tpx, tpy, 0.14, 0.14, 6, 41, 40, 33, hi_c=41, edge_c=30)

    # --- 2. Inodoro de porcelana blanca dentro de la cabina (mira hacia SE) ---
    # Base/pedestal de porcelana
    px0, py0 = _iso_pos(cx, cy, -0.04, 0.02, 0)
    c.iso_box(px0, py0, 0.42, 0.36, 10, 40, 32, 33, hi_c=41, edge_c=30)
    # Taza saliendo hacia SE (+gx)
    bx0, by0 = _iso_pos(cx, cy, 0.04, 0.02, 9)
    c.iso_box(bx0, by0, 0.50, 0.42, 7, 41, 32, 33, hi_c=41, edge_c=25)
    # Tapa/asiento blanco contrastado
    _iso_slab_detail(c, bx0, by0 - 7, 0.42, 0.34, 33)
    _iso_slab_detail(c, bx0, by0 - 7, 0.30, 0.24, 41)
    # Tanque pegado a la pared Oeste (-gx)
    tx0, ty0 = _iso_pos(cx, cy, -0.28, 0.02, 12)
    c.iso_box(tx0, ty0, 0.22, 0.44, 20, 41, 32, 33, hi_c=41, edge_c=25)
    # Tapa del tanque
    c.iso_box(tx0, ty0 - 20, 0.26, 0.48, 3, 41, 33, 32, hi_c=41, edge_c=25)
    # Manija cromada en cara SE del tanque
    _add_se_rect(c, tx0, ty0, 0.22, 0.44, 20, 0.68, 0.88, 0.72, 0.84, 32)

    # --- 3. Frente SE de la cabina (pilastras + puerta entreabierta + riel superior) ---
    # Pilastra frontal NE (esquina derecha)
    pne_x, pne_y = _iso_pos(cx, cy, 0.38, -0.44, 6)
    c.iso_box(pne_x, pne_y, 0.07, 0.14, 36, 33, 21, 17, hi_c=41, edge_c=16)

    # Puerta frontal entreabierta (cubre ~42% NE del vano, deja ver claramente el inodoro!)
    # Elevada 8px del piso (hueco tipico de cubiculo universitario) y 3px bajo el riel
    dx_d, dy_d = _iso_pos(cx, cy, 0.38, -0.17, 8)
    c.iso_box(dx_d, dy_d, 0.06, 0.40, 31, 22, 22, 21, hi_c=29, edge_c=16)
    # Marco rebajado sutil en la cara SE de la puerta
    _add_se_outline(c, dx_d, dy_d, 0.06, 0.40, 31, 0.14, 0.86, 0.12, 0.88, 17)
    # Bisagras cromadas en borde NE (u cerca de 1.0)
    _add_se_rect(c, dx_d, dy_d, 0.06, 0.40, 31, 0.84, 0.96, 0.18, 0.26, 33)
    _add_se_rect(c, dx_d, dy_d, 0.06, 0.40, 31, 0.84, 0.96, 0.74, 0.82, 33)
    # Manija / pestillo metalico con detalle oscuro en borde libre SW (u cerca de 0.12)
    _add_se_rect(c, dx_d, dy_d, 0.06, 0.40, 31, 0.08, 0.26, 0.44, 0.56, 33)
    _add_se_rect(c, dx_d, dy_d, 0.06, 0.40, 31, 0.10, 0.22, 0.49, 0.54, 41)
    _add_se_rect(c, dx_d, dy_d, 0.06, 0.40, 31, 0.12, 0.18, 0.45, 0.48, 0)

    # Pata metalica + pilastra frontal SW (esquina izquierda del vano)
    lsw_x, lsw_y = _iso_pos(cx, cy, 0.38, 0.45, 0)
    c.iso_box(lsw_x, lsw_y, 0.07, 0.07, 7, 33, 32, 30, hi_c=41, edge_c=25)
    psw_x, psw_y = _iso_pos(cx, cy, 0.38, 0.44, 6)
    c.iso_box(psw_x, psw_y, 0.07, 0.14, 36, 33, 21, 17, hi_c=41, edge_c=16)

    # Riel metalico superior uniendo todo el frente SE (amarra las 3 cabinas en fila!)
    rh_x, rh_y = _iso_pos(cx, cy, 0.38, 0.0, 40)
    c.iso_box(rh_x, rh_y, 0.07, 1.00, 3, 41, 33, 32, hi_c=41, edge_c=30)

    # --- 4. Mampara divisoria frontal SW (gy = +0.48, se fusiona con la NE de la siguiente cabina) ---
    # Pata metalica trasera SW
    lb_x, lb_y = _iso_pos(cx, cy, -0.36, 0.48, 0)
    c.iso_box(lb_x, lb_y, 0.07, 0.07, 7, 33, 32, 30, hi_c=41, edge_c=25)
    # Panel divisorio SW elevado 6px sobre el piso
    sx_p, sy_p = _iso_pos(cx, cy, -0.03, 0.48, 6)
    c.iso_box(sx_p, sy_p, 0.88, 0.06, 36, 33, 21, 17, hi_c=41, edge_c=16)
    _nt2, _et2, st2, wt2, _n2, _e2, s2, w2 = _box_faces(c, sx_p, sy_p, 0.88, 0.06, 36)
    _face_px_line(c, w2, s2, st2, wt2, 0.04, 0.96, 0.50, 17)
    return c


# ===========================================================================
# 7. TOWEL_RACK (Toallero y cesto de bano — mira SW, pared Norte)
# ===========================================================================
def build_towel_rack() -> PalCanvas:
    c = PalCanvas(52, 72)
    cx, cy = 26, 52
    # Cesto de mimbre/lavanda abajo
    c.iso_box(cx, cy, 0.52, 0.44, 18, 14, 12, 11, hi_c=15, edge_c=9)
    for v in (0.28, 0.54, 0.78):
        _nt, _et, st, wt, _n, _e, s, w = _box_faces(c, cx, cy, 0.52, 0.44, 18)
        _face_px_line(c, w, s, st, wt, 0.08, 0.92, v, 10)
    # Toalla enrollada arriba del cesto
    c.iso_box(cx - 3, cy - 18, 0.26, 0.24, 5, 24, 22, 21, hi_c=41, edge_c=16)
    c.iso_box(cx + 4, cy - 16, 0.22, 0.22, 5, 39, 38, 37, hi_c=41, edge_c=3)
    # Poste vertical de pared detras del cesto y barra metalica con toalla colgada (conectada!)
    c.iso_box(cx + 8, cy - 14, 0.10, 0.10, 26, 33, 32, 30, hi_c=41, edge_c=25)
    c.iso_box(cx + 5, cy - 38, 0.62, 0.10, 3, 33, 32, 30, hi_c=41, edge_c=25)
    c.iso_box(cx + 4, cy - 23, 0.38, 0.12, 16, 29, 21, 17, hi_c=41, edge_c=16)
    _nt, _et, st, wt, _n, _e, s, w = _box_faces(c, cx + 4, cy - 23, 0.38, 0.12, 16)
    _face_px_line(c, w, s, st, wt, 0.08, 0.92, 0.22, 24)
    _face_px_line(c, w, s, st, wt, 0.08, 0.92, 0.35, 17)
    return c


# ===========================================================================
# 8. TREE (Arbol del patio estilo Crazy Campus / DS — shadow en metadata!)
# ===========================================================================
def build_tree() -> PalCanvas:
    c = PalCanvas(84, 112)
    cx, cy = 42, 92
    # Raices y matitas de pasto en la base
    c.ellipse(cx - 8, cy + 1, 5, 2, 18)
    c.ellipse(cx + 8, cy + 1, 4, 2, 17)
    # Tronco con corteza escalonada
    c.iso_box(cx, cy, 0.32, 0.32, 36, 11, 11, 10, hi_c=12, edge_c=9, outline_c=0)
    c.line(cx - 4, cy - 26, cx - 4, cy - 4, 9)
    c.line(cx + 1, cy - 20, cx + 1, cy - 2, 12)
    c.line(cx + 5, cy - 28, cx + 5, cy - 6, 9)
    # Ramita visible
    c.line(cx + 4, cy - 28, cx + 12, cy - 36, 10)
    # Copa frondosa en clusters (sin contorno hasta el final)
    can = PalCanvas(84, 112)
    can.ellipse(cx, cy - 46, 25, 19, 17)       # sombra base
    can.ellipse(cx - 12, cy - 39, 15, 12, 18)  # lobulo izq
    can.ellipse(cx + 12, cy - 38, 15, 12, 17)  # lobulo der
    can.ellipse(cx - 4, cy - 48, 21, 15, 18)   # masa central
    can.ellipse(cx - 9, cy - 55, 15, 11, 19)   # luz sup-izq
    can.ellipse(cx + 6, cy - 52, 13, 10, 19)   # luz media
    can.ellipse(cx - 11, cy - 60, 8, 6, 20)    # highlight lima
    can.ellipse(cx - 1, cy - 57, 6, 4, 20)
    # Pequeños grupos de hojas oscuras para dar profundidad DS
    for hx, hy in ((10, -34), (16, -42), (-2, -33), (6, -38), (-15, -35)):
        can.ellipse(cx + hx, cy + hy, 4, 3, 16)
    # Manzanitas / brotes decorativos sutiles
    for ax, ay in ((-10, -45), (9, -46), (2, -55)):
        can.px(cx + ax, cy + ay, 23)
    can.outline(0)
    c.blit(can, 0, 0)
    return c


# ===========================================================================
# 9. BENCH (Banca del campus mirando SW)
# ===========================================================================
def build_bench() -> PalCanvas:
    c = PalCanvas(92, 66)
    cx, cy = 46, 46
    # Patas de hierro fundido
    c.iso_box(cx - 18, cy - 7, 0.16, 0.54, 10, 30, 25, 1, hi_c=32, edge_c=0)
    c.iso_box(cx + 18, cy + 11, 0.16, 0.54, 10, 30, 25, 1, hi_c=32, edge_c=0)
    # Asiento de tablones de roble (mira SW)
    c.iso_box(cx - 2, cy - 7, 1.48, 0.50, 5, 13, 11, 10, hi_c=14, edge_c=9)
    # Divisiones entre los 3 tablones
    _nt, _et, _st, wt, _n, _e, _s, _w = _box_faces(c, cx - 2, cy - 7, 1.48, 0.50, 5)
    for t in (0.33, 0.66):
        p0 = _lerp_pt(_nt, wt, t)
        p1 = _lerp_pt(_et, _st, t)
        c.line(p0[0], p0[1], p1[0], p1[1], 10)
    # Respaldo en borde NE (-gy)
    c.iso_box(cx + 8, cy - 15, 1.48, 0.14, 12, 13, 12, 10, hi_c=14, edge_c=9)
    _nt2, _et2, st2, wt2, _n2, _e2, s2, w2 = _box_faces(c, cx + 8, cy - 15, 1.48, 0.14, 12)
    _face_px_line(c, w2, s2, st2, wt2, 0.03, 0.97, 0.50, 10)
    # Reposabrazos laterales
    c.iso_box(cx - 19, cy - 15, 0.12, 0.44, 4, 31, 25, 1, hi_c=33, edge_c=0)
    c.iso_box(cx + 18, cy + 3, 0.12, 0.44, 4, 31, 25, 1, hi_c=33, edge_c=0)
    return c


# ===========================================================================
# 10. BENCH_SE (Banca del campus mirando SE — para lado Oeste del camino!)
# ===========================================================================
def build_bench_se() -> PalCanvas:
    c = PalCanvas(92, 66)
    cx, cy = 46, 46
    # Patas de hierro fundido
    c.iso_box(cx + 17, cy - 7, 0.54, 0.16, 10, 30, 1, 25, hi_c=32, edge_c=0)
    c.iso_box(cx - 17, cy + 10, 0.54, 0.16, 10, 30, 1, 25, hi_c=32, edge_c=0)
    # Asiento (mira SE)
    c.iso_box(cx + 2, cy - 7, 0.50, 1.48, 5, 13, 10, 11, hi_c=14, edge_c=9)
    _nt, et, st, _wt, _n, _e, _s, _w = _box_faces(c, cx + 2, cy - 7, 0.50, 1.48, 5)
    for t in (0.33, 0.66):
        p0 = _lerp_pt(_nt, et, t)
        p1 = _lerp_pt(_wt, st, t)
        c.line(p0[0], p0[1], p1[0], p1[1], 10)
    # Respaldo en borde NW (-gx)
    c.iso_box(cx - 8, cy - 15, 0.14, 1.48, 12, 13, 10, 12, hi_c=14, edge_c=9)
    _nt2, et2, st2, _wt2, _n2, e2, s2, _w2 = _box_faces(c, cx - 8, cy - 15, 0.14, 1.48, 12)
    _face_px_line(c, s2, e2, et2, st2, 0.03, 0.97, 0.50, 10)
    # Reposabrazos
    c.iso_box(cx + 18, cy - 15, 0.44, 0.12, 4, 31, 1, 25, hi_c=33, edge_c=0)
    c.iso_box(cx - 17, cy + 3, 0.44, 0.12, 4, 31, 1, 25, hi_c=33, edge_c=0)
    return c


# ===========================================================================
# 11. LAMP_POST (Farol de campus — para Explanada)
# ===========================================================================
def build_lamp_post() -> PalCanvas:
    c = PalCanvas(52, 108)
    cx, cy = 26, 88
    # Base octagonal de hierro
    c.iso_box(cx, cy, 0.42, 0.42, 9, 30, 25, 1, hi_c=32, edge_c=0)
    c.iso_box(cx, cy - 9, 0.28, 0.28, 6, 30, 25, 1, hi_c=32, edge_c=0)
    # Poste fino oscuro
    c.rect(cx - 2, cy - 60, 4, 47, 25)
    c.line(cx - 2, cy - 60, cx - 2, cy - 14, 30)
    c.line(cx + 1, cy - 60, cx + 1, cy - 14, 0)
    c.line(cx - 3, cy - 60, cx - 3, cy - 14, 0)
    c.line(cx + 2, cy - 60, cx + 2, cy - 14, 0)
    # Collar ornamental
    c.rect(cx - 4, cy - 58, 8, 3, 30)
    # Farol con cristal calido mantequilla
    c.iso_box(cx, cy - 60, 0.44, 0.44, 15, 15, 14, 8, hi_c=41, edge_c=25)
    # Bombilla central brillante
    c.rect(cx - 2, cy - 72, 4, 7, 41)
    # Gorro/techo de hierro del farol
    c.iso_box(cx, cy - 75, 0.54, 0.54, 4, 30, 25, 1, hi_c=32, edge_c=0)
    c.iso_box(cx, cy - 79, 0.24, 0.24, 4, 31, 25, 1, hi_c=33, edge_c=0)
    return c


# ===========================================================================
# 12. BUSH (Arbusto podado con florecitas — para Explanada)
# ===========================================================================
def build_bush() -> PalCanvas:
    c = PalCanvas(62, 58)
    cx, cy = 31, 42
    can = PalCanvas(62, 58)
    can.ellipse(cx, cy - 8, 17, 10, 17)
    can.ellipse(cx - 9, cy - 7, 10, 7, 18)
    can.ellipse(cx + 9, cy - 6, 10, 7, 17)
    can.ellipse(cx - 3, cy - 12, 13, 8, 18)
    can.ellipse(cx - 6, cy - 15, 8, 5, 19)
    can.ellipse(cx + 4, cy - 13, 7, 4, 19)
    can.ellipse(cx - 7, cy - 16, 4, 2, 20)
    # Flores de colores (rosa, mantequilla, blanco)
    for fx, fy, fc in ((-8, -10, 38), (-7, -10, 15), (4, -12, 41), (10, -8, 38), (-2, -8, 15), (7, -5, 41)):
        can.px(cx + fx, cy + fy, fc)
    can.outline(0)
    c.blit(can, 0, 0)
    return c


# ===========================================================================
# 13. BOOKSHELF (Librero alto — libros mirando SW, apoyado en pared Norte)
# ===========================================================================
def build_bookshelf() -> PalCanvas:
    c = PalCanvas(92, 108)
    cx, cy = 46, 84
    # Zocalo inferior
    c.iso_box(cx, cy, 1.38, 0.62, 4, 10, 9, 9, hi_c=11, edge_c=0)
    # Cuerpo de madera calida
    c.iso_box(cx, cy - 4, 1.38, 0.62, 60, 12, 11, 10, hi_c=13, edge_c=9)
    # Cornisa superior
    c.iso_box(cx, cy - 64, 1.44, 0.68, 5, 13, 12, 10, hi_c=14, edge_c=9)
    _nt, _et, st, wt, _n, _e, s, w = _box_faces(c, cx, cy - 4, 1.38, 0.62, 60)
    # 4 repisas oscuras con libros coloridos variados en cara SW
    book_cols = [4, 18, 27, 8, 34, 6, 21, 3, 26, 19, 37, 14]
    for s_idx, (v0, v1) in enumerate(((0.08, 0.25), (0.30, 0.47), (0.52, 0.69), (0.74, 0.91))):
        _add_sw_rect(c, cx, cy - 4, 1.38, 0.62, 60, 0.06, 0.94, v0, v1, 9)
        u = 0.08
        b_i = 0
        while u < 0.87:
            bw = 0.08 if (s_idx + b_i) % 3 != 0 else 0.11
            bh = v1 - (0.01 if (s_idx * 2 + b_i) % 2 == 0 else 0.04)
            col = book_cols[(s_idx * 5 + b_i) % len(book_cols)]
            u_end = min(0.92, u + bw - 0.01)
            _add_sw_rect(c, cx, cy - 4, 1.38, 0.62, 60, u, u_end, v0 + 0.01, bh, col)
            if (s_idx + b_i) % 2 == 0:
                _face_px_line(c, w, s, st, wt, u + 0.01, u_end - 0.01, (v0 + bh) * 0.52, 15)
            u += bw
            b_i += 1
    # Madera lateral SE panelada
    _add_se_outline(c, cx, cy - 4, 1.38, 0.62, 60, 0.14, 0.86, 0.08, 0.92, 9)
    # Globo terraqueo + pila chiquita de libros en la cima
    c.iso_box(cx - 10, cy - 69, 0.26, 0.24, 5, 4, 3, 2, hi_c=37, edge_c=1)
    c.iso_box(cx + 8, cy - 69, 0.18, 0.18, 4, 8, 12, 10, hi_c=15, edge_c=9)
    c.ellipse(cx + 8, cy - 77, 5, 5, 27)
    c.ellipse(cx + 7, cy - 78, 3, 3, 28)
    c.px(cx + 9, cy - 76, 19)
    c.px(cx + 8, cy - 78, 19)
    c.px(cx + 6, cy - 79, 41)
    return c


# ===========================================================================
# 14. STUDY_TABLE (Mesa de estudio/tutoria de Biblioteca con lampara verde + silla!)
# ===========================================================================
def build_study_table() -> PalCanvas:
    c = PalCanvas(98, 86)
    cx, cy = 49, 62
    # Patas mesa (sin caja suelta detras)
    c.iso_box(cx - 14, cy - 10, 0.18, 0.66, 20, 11, 10, 9, hi_c=12, edge_c=9)
    c.iso_box(cx + 15, cy + 6, 0.18, 0.66, 20, 11, 10, 9, hi_c=12, edge_c=9)
    # Tablero de roble
    c.iso_box(cx + 2, cy - 19, 1.32, 0.78, 5, 13, 11, 10, hi_c=14, edge_c=9)
    # Tapete verde de biblioteca
    _iso_slab_detail(c, cx + 1, cy - 24, 0.64, 0.42, 17)
    # Libro abierto con paginas crema
    c.iso_box(cx + 1, cy - 25, 0.36, 0.24, 2, 41, 33, 32, hi_c=41, edge_c=9)
    c.line(cx + 1, cy - 29, cx + 1, cy - 25, 10)
    # Pila de libros
    c.iso_box(cx + 16, cy - 17, 0.30, 0.24, 4, 26, 25, 1, hi_c=28, edge_c=0)
    c.iso_box(cx + 16, cy - 21, 0.26, 0.22, 4, 3, 2, 1, hi_c=37, edge_c=0)
    # Lampara bancaria clasica verde + brillo calido (poste bien conectado!)
    c.iso_box(cx - 12, cy - 25, 0.18, 0.18, 3, 8, 12, 10, hi_c=15, edge_c=9)
    c.rect(cx - 13, cy - 38, 2, 12, 8)
    c.px(cx - 13, cy - 38, 15)
    c.iso_box(cx - 12, cy - 37, 0.30, 0.20, 5, 19, 18, 17, hi_c=20, edge_c=16)
    c.px(cx - 10, cy - 32, 15)
    # Silla de biblioteca delante-SW mirando HACIA la mesa (respaldo lado SW/abajo!)
    c.iso_box(cx - 6, cy + 12, 0.38, 0.38, 10, 12, 10, 9, hi_c=13, edge_c=9)
    c.iso_box(cx - 10, cy + 8, 0.38, 0.10, 14, 12, 11, 9, hi_c=13, edge_c=9)
    return c


# ===========================================================================
# 15. BOOK_CART (Carrito de biblioteca con libros — mira SW)
# ===========================================================================
def build_book_cart() -> PalCanvas:
    c = PalCanvas(72, 80)
    cx, cy = 36, 58
    # Rueditas oscuras
    for ox, oy in ((-14, -2), (10, 10), (17, 5), (-7, -7)):
        c.ellipse(cx + ox, cy + oy, 3, 2, 1)
    # Marco trasero metalico teal
    c.iso_box(cx - 14, cy - 8, 0.12, 0.46, 34, 22, 21, 17, hi_c=23, edge_c=16)
    # Base inferior metalica azulada/teal
    c.iso_box(cx, cy - 2, 0.96, 0.48, 4, 22, 21, 17, hi_c=23, edge_c=16)
    # Libros inclinados en bandeja inferior
    for i, col in enumerate((4, 8, 27, 19, 34)):
        c.iso_box(cx - 10 + i * 5, cy - 6 + i * 2, 0.14, 0.30, 10, col, col, 1, hi_c=40, edge_c=0)
    # Bandeja superior
    c.iso_box(cx, cy - 20, 0.96, 0.48, 4, 22, 21, 17, hi_c=23, edge_c=16)
    # Libros coloridos en bandeja superior
    for i, col in enumerate((26, 37, 14, 18, 7, 35)):
        c.iso_box(cx - 11 + i * 4.5, cy - 24 + i * 2.2, 0.14, 0.30, 12, col, col, 1, hi_c=40, edge_c=0)
    # Marco frontal lateral conectado entre ambas bandejas + asa de empuje
    c.iso_box(cx + 15, cy + 5, 0.12, 0.46, 34, 22, 21, 17, hi_c=23, edge_c=16)
    c.line(cx - 17, cy - 42, cx - 23, cy - 38, 32)
    c.line(cx - 15, cy - 42, cx - 21, cy - 38, 41)
    return c


# ===========================================================================
# 16. SHOP_COUNTER (Mostrador retro de Baratijas — frente rayado mirando SW!)
# ===========================================================================
def build_shop_counter() -> PalCanvas:
    c = PalCanvas(112, 96)
    cx, cy = 56, 70
    # Base de madera con franjas retro rojo/crema en la cara SW!
    c.iso_box(cx, cy, 1.88, 0.80, 26, 12, 11, 10, hi_c=13, edge_c=9)
    for i in range(0, 7, 2):
        u0 = 0.04 + i * 0.13
        _add_sw_rect(c, cx, cy, 1.88, 0.80, 26, u0, u0 + 0.09, 0.10, 0.88, 4)
        if u0 + 0.13 < 0.94:
            _add_sw_rect(c, cx, cy, 1.88, 0.80, 26, u0 + 0.09, u0 + 0.13, 0.10, 0.88, 15)
    # Encimera crema/mantequilla
    c.iso_box(cx, cy - 26, 1.94, 0.86, 5, 40, 14, 12, hi_c=41, edge_c=9)
    # Caja registradora vintage (lado izq) mirando SW
    c.iso_box(cx - 18, cy - 31, 0.44, 0.36, 14, 32, 31, 30, hi_c=41, edge_c=25)
    _add_sw_rect(c, cx - 18, cy - 31, 0.44, 0.36, 14, 0.14, 0.86, 0.56, 0.86, 16)
    _add_sw_rect(c, cx - 18, cy - 31, 0.44, 0.36, 14, 0.22, 0.78, 0.64, 0.78, 20)
    # Teclas
    _add_sw_rect(c, cx - 18, cy - 31, 0.44, 0.36, 14, 0.20, 0.80, 0.18, 0.40, 40)
    # Vitrina de cristal con cachivaches (lado der) mirando SW
    c.iso_box(cx + 14, cy - 22, 0.72, 0.44, 15, 41, 29, 28, hi_c=41, edge_c=21)
    # Mini patineta roja, cartucho morado y trofeo dorado dentro de vitrina
    c.rect(cx + 5, cy - 27, 9, 3, 4)
    c.px(cx + 6, cy - 24, 1)
    c.px(cx + 12, cy - 24, 1)
    c.rect(cx + 15, cy - 32, 6, 7, 36)
    c.px(cx + 16, cy - 30, 15)
    c.rect(cx + 22, cy - 33, 5, 6, 8)
    c.rect(cx + 23, cy - 28, 3, 2, 12)
    # Brillo diagonal cristal
    c.line(cx + 8, cy - 34, cx + 14, cy - 26, 41)
    return c


# ===========================================================================
# 17. ARCADE_CABINET (Maquinita retro coin-op — mira SW, pared Norte)
# ===========================================================================
def build_arcade_cabinet() -> PalCanvas:
    c = PalCanvas(72, 108)
    cx, cy = 36, 84
    # Gabinete principal morado oscuro retro
    c.iso_box(cx, cy, 0.78, 0.68, 56, 25, 34, 1, hi_c=35, edge_c=0)
    # Lateral con franja magenta/cian neon
    _add_se_rect(c, cx, cy, 0.78, 0.68, 56, 0.15, 0.25, 0.10, 0.90, 28)
    _add_se_rect(c, cx, cy, 0.78, 0.68, 56, 0.30, 0.38, 0.15, 0.85, 8)
    # Marquesina superior iluminada SW
    c.iso_box(cx + 2, cy - 52, 0.80, 0.44, 11, 25, 8, 1, hi_c=15, edge_c=0)
    _add_sw_rect(c, cx + 2, cy - 52, 0.80, 0.44, 11, 0.08, 0.92, 0.16, 0.84, 15)
    _add_sw_rect(c, cx + 2, cy - 52, 0.80, 0.44, 11, 0.20, 0.80, 0.36, 0.66, 4)
    # Pantalla CRT brillante en cara SW
    _add_sw_rect(c, cx, cy, 0.78, 0.68, 56, 0.10, 0.90, 0.50, 0.84, 0)
    _add_sw_rect(c, cx, cy, 0.78, 0.68, 56, 0.15, 0.85, 0.54, 0.80, 27)
    _nt, _et, st, wt, _n, _e, s, w = _box_faces(c, cx, cy, 0.78, 0.68, 56)
    _add_sw_rect(c, cx, cy, 0.78, 0.68, 56, 0.24, 0.44, 0.62, 0.72, 20)
    _add_sw_rect(c, cx, cy, 0.78, 0.68, 56, 0.56, 0.72, 0.58, 0.66, 15)
    _add_sw_rect(c, cx, cy, 0.78, 0.68, 56, 0.35, 0.52, 0.74, 0.77, 41)
    # Repisa de controles (joystick + botones) sobresaliendo a SW
    c.iso_box(cx - 6, cy - 24, 0.76, 0.30, 5, 30, 25, 1, hi_c=35, edge_c=0)
    c.line(cx - 10, cy - 30, cx - 10, cy - 34, 33)
    c.ellipse(cx - 10, cy - 35, 2, 2, 4)
    c.px(cx - 2, cy - 28, 20)
    c.px(cx + 2, cy - 26, 8)
    # Ranura de monedas iluminada
    _add_sw_rect(c, cx, cy, 0.78, 0.68, 56, 0.36, 0.64, 0.14, 0.34, 1)
    _add_sw_rect(c, cx, cy, 0.78, 0.68, 56, 0.42, 0.49, 0.21, 0.29, 4)
    _add_sw_rect(c, cx, cy, 0.78, 0.68, 56, 0.53, 0.60, 0.21, 0.29, 4)
    return c


# ===========================================================================
# 18. THRIFT_TABLE (Mesa de saldos retro — vinilos, camara, caja roja)
# ===========================================================================
def build_thrift_table() -> PalCanvas:
    c = PalCanvas(88, 78)
    cx, cy = 44, 54
    # Patas
    c.iso_box(cx - 14, cy - 6, 0.16, 0.56, 18, 11, 10, 9, hi_c=12, edge_c=9)
    c.iso_box(cx + 15, cy + 8, 0.16, 0.56, 18, 11, 10, 9, hi_c=12, edge_c=9)
    # Tablero de madera gastada
    c.iso_box(cx, cy - 17, 1.24, 0.72, 5, 13, 11, 10, hi_c=14, edge_c=9)
    # Caja de vinilos (lado izq)
    c.iso_box(cx - 11, cy - 24, 0.40, 0.36, 9, 4, 3, 2, hi_c=37, edge_c=1)
    c.line(cx - 14, cy - 31, cx - 7, cy - 34, 15)
    c.line(cx - 12, cy - 29, cx - 5, cy - 32, 41)
    # Camara vintage / radio (centro-frente, con aire)
    c.iso_box(cx + 5, cy - 19, 0.30, 0.22, 8, 32, 30, 25, hi_c=41, edge_c=0)
    c.ellipse(cx + 5, cy - 22, 3, 3, 0)
    c.px(cx + 4, cy - 23, 28)
    # Mini lampara de lava decorativa (esquina derecha)
    c.iso_box(cx + 16, cy - 18, 0.16, 0.16, 4, 30, 25, 1, hi_c=33, edge_c=0)
    c.rect(cx + 14, cy - 32, 5, 11, 6)
    c.px(cx + 15, cy - 29, 15)
    c.px(cx + 17, cy - 25, 8)
    c.rect(cx + 14, cy - 34, 5, 2, 32)
    # Cartel de oferta "$5"
    c.iso_box(cx - 16, cy - 17, 0.18, 0.08, 9, 15, 15, 8, hi_c=41, edge_c=9)
    c.px(cx - 16, cy - 22, 4)
    return c


# ===========================================================================
# 19. COFFEE_COUNTER (Barra de espresso — mira SW, pared Norte)
# ===========================================================================
def build_coffee_counter() -> PalCanvas:
    c = PalCanvas(112, 92)
    cx, cy = 56, 66
    # Zocalo oscuro
    c.iso_box(cx, cy, 1.92, 0.78, 4, 9, 9, 1, hi_c=10, edge_c=0)
    # Base de listones de madera calida
    c.iso_box(cx, cy - 4, 1.92, 0.78, 25, 11, 11, 10, hi_c=12, edge_c=9)
    _nt, _et, st, wt, _n, _e, s, w = _box_faces(c, cx, cy - 4, 1.92, 0.78, 25)
    for i in range(1, 11):
        u = i / 11.0
        p = _face_quad(w, s, st, wt, u, u, 0.06, 0.94)
        c.line(p[0][0], p[0][1], p[3][0], p[3][1], 9)
    # Placa frontal verde cafeteria con taza crema
    _add_sw_rect(c, cx, cy - 4, 1.92, 0.78, 25, 0.34, 0.66, 0.30, 0.72, 17)
    _add_sw_outline(c, cx, cy - 4, 1.92, 0.78, 25, 0.34, 0.66, 0.30, 0.72, 16)
    _add_sw_rect(c, cx, cy - 4, 1.92, 0.78, 25, 0.44, 0.56, 0.40, 0.62, 40)
    # Encimera de marmol crema
    c.iso_box(cx, cy - 29, 1.98, 0.84, 5, 40, 33, 32, hi_c=41, edge_c=10)
    # Maquina de espresso cromada (izq) mirando SW
    c.iso_box(cx - 14, cy - 34, 0.50, 0.42, 18, 33, 32, 30, hi_c=41, edge_c=25)
    _add_sw_rect(c, cx - 14, cy - 34, 0.50, 0.42, 18, 0.14, 0.86, 0.18, 0.52, 25)
    _add_sw_rect(c, cx - 14, cy - 34, 0.50, 0.42, 18, 0.22, 0.44, 0.66, 0.82, 4)
    _add_sw_rect(c, cx - 14, cy - 34, 0.50, 0.42, 18, 0.58, 0.76, 0.66, 0.82, 19)
    # Tazita blanca saliendo del portafiltro + vapor
    c.rect(cx - 16, cy - 37, 4, 4, 41)
    c.px(cx - 15, cy - 41, 33)
    c.px(cx - 13, cy - 44, 41)
    # Pila de vasitos para llevar
    c.iso_box(cx - 2, cy - 31, 0.18, 0.18, 8, 41, 40, 32, hi_c=41, edge_c=25)
    # Vitrina de cristal con croissants y muffins (der)
    c.iso_box(cx + 17, cy - 21, 0.64, 0.44, 14, 41, 29, 28, hi_c=41, edge_c=21)
    c.ellipse(cx + 12, cy - 23, 4, 3, 12)
    c.ellipse(cx + 21, cy - 27, 4, 3, 13)
    c.ellipse(cx + 17, cy - 21, 3, 2, 38)
    c.line(cx + 9, cy - 31, cx + 15, cy - 23, 41)
    return c


# ===========================================================================
# 20. VENDING (Maquina Fizz-O-Matic — CORREGIDA! Frente de cristal mira SW!)
# ===========================================================================
def build_vending() -> PalCanvas:
    c = PalCanvas(76, 102)
    cx, cy = 38, 80
    # Cuerpo rojo retro de la maquina
    c.iso_box(cx, cy, 0.90, 0.72, 62, 4, 4, 3, hi_c=37, edge_c=2)
    # Tapa/cornisa superior crema/blanca
    c.iso_box(cx, cy - 62, 0.92, 0.74, 3, 37, 4, 2, hi_c=41, edge_c=2)
    # Vitrina iluminada en la CARA SW (frente al interior de la cafeteria!)
    _add_sw_rect(c, cx, cy, 0.90, 0.72, 62, 0.08, 0.68, 0.28, 0.88, 29)
    _add_sw_outline(c, cx, cy, 0.90, 0.72, 62, 0.08, 0.68, 0.28, 0.88, 2)
    _nt, _et, st, wt, _n, _e, s, w = _box_faces(c, cx, cy, 0.90, 0.72, 62)
    # 4 estantes con latas de colores bien alineadas
    shelf_cols = [(8, 7, 15, 8), (19, 18, 20, 19), (27, 28, 26, 27), (38, 4, 37, 38)]
    for si, (vs, cols) in enumerate(zip((0.73, 0.59, 0.45, 0.31), shelf_cols)):
        _face_px_line(c, w, s, st, wt, 0.10, 0.66, vs, 25)
        for ci, col in enumerate(cols):
            u0 = 0.13 + ci * 0.13
            _add_sw_rect(c, cx, cy, 0.90, 0.72, 62, u0, u0 + 0.09, vs + 0.015, vs + 0.11, col)
    # Brillo diagonal en el vidrio
    g0 = _face_quad(w, s, st, wt, 0.16, 0.16, 0.42, 0.42)[0]
    g1 = _face_quad(w, s, st, wt, 0.44, 0.44, 0.84, 0.84)[0]
    c.line(g0[0], g0[1], g1[0], g1[1], 41)
    # Panel derecho de monedas y botones (en cara SW)
    _add_sw_rect(c, cx, cy, 0.90, 0.72, 62, 0.74, 0.92, 0.30, 0.86, 25)
    _add_sw_rect(c, cx, cy, 0.90, 0.72, 62, 0.78, 0.88, 0.74, 0.81, 20)  # pantalla "OK"
    _add_sw_rect(c, cx, cy, 0.90, 0.72, 62, 0.79, 0.87, 0.54, 0.65, 33)  # teclado
    _add_sw_rect(c, cx, cy, 0.90, 0.72, 62, 0.81, 0.85, 0.38, 0.47, 8)   # ranura
    # Dispensador oscuro abajo (en cara SW)
    _add_sw_rect(c, cx, cy, 0.90, 0.72, 62, 0.12, 0.68, 0.07, 0.21, 1)
    _face_px_line(c, w, s, st, wt, 0.15, 0.65, 0.19, 31)
    # Logo blanco sutil en el costado SE
    _add_se_rect(c, cx, cy, 0.90, 0.72, 62, 0.22, 0.78, 0.58, 0.74, 40)
    _add_se_rect(c, cx, cy, 0.90, 0.72, 62, 0.30, 0.70, 0.62, 0.70, 28)
    return c


# ===========================================================================
# 21. CAFE_TABLE (Mesita bistro CON 2 sillas mirando hacia la mesa!)
# ===========================================================================
def build_cafe_table() -> PalCanvas:
    c = PalCanvas(88, 82)
    cx, cy = 44, 58
    # Silla trasera NW mirando hacia la mesa (SE)
    c.iso_box(cx - 21, cy - 10, 0.10, 0.36, 22, 11, 10, 9, hi_c=12, edge_c=9)
    c.iso_box(cx - 17, cy - 8, 0.34, 0.36, 11, 12, 11, 9, hi_c=13, edge_c=9)
    # Pedestal de hierro central
    c.iso_box(cx, cy + 2, 0.38, 0.38, 3, 25, 1, 0, hi_c=31, edge_c=0)
    c.iso_box(cx, cy, 0.20, 0.20, 20, 30, 25, 1, hi_c=32, edge_c=0)
    # Tablero redondo/octagonal crema de cafeteria
    c.iso_box(cx, cy - 18, 0.92, 0.92, 5, 40, 14, 13, hi_c=41, edge_c=10)
    # Taza de espresso humeante + plato + dona rosa
    c.iso_box(cx - 5, cy - 23, 0.22, 0.22, 2, 33, 32, 30, hi_c=41, edge_c=25)
    c.iso_box(cx - 5, cy - 25, 0.14, 0.14, 5, 41, 40, 32, hi_c=41, edge_c=25)
    c.px(cx - 5, cy - 29, 10)  # cafe
    c.ellipse(cx + 8, cy - 23, 4, 2, 38)
    c.px(cx + 8, cy - 23, 14)
    # Silla frontal SE mirando hacia la mesa (respaldo al lado SE/abajo!)
    c.iso_box(cx + 17, cy + 8, 0.34, 0.36, 11, 12, 10, 9, hi_c=13, edge_c=9)
    c.iso_box(cx + 21, cy + 10, 0.10, 0.36, 20, 11, 10, 9, hi_c=12, edge_c=9)
    return c


# ===========================================================================
# 22. COUCH (Sofa mullido mirando SW — para pared Norte)
# ===========================================================================
def build_couch() -> PalCanvas:
    c = PalCanvas(104, 82)
    cx, cy = 52, 58
    # Patitas de madera
    c.iso_box(cx - 24, cy - 8, 0.18, 0.18, 4, 10, 9, 9, hi_c=11, edge_c=0)
    c.iso_box(cx + 22, cy + 14, 0.18, 0.18, 4, 10, 9, 9, hi_c=11, edge_c=0)
    # Respaldo alto en borde NE (-gy)
    c.iso_box(cx + 10, cy - 7, 1.76, 0.28, 30, 6, 6, 5, hi_c=7, edge_c=2)
    # Reposabrazos izquierdo (-gx)
    c.iso_box(cx - 24, cy - 14, 0.28, 0.86, 22, 7, 6, 5, hi_c=37, edge_c=2)
    # Base + 2 cojines mullidos
    c.iso_box(cx - 1, cy - 2, 1.32, 0.72, 15, 6, 5, 3, hi_c=7, edge_c=2)
    # Cojin izquierdo y derecho + division
    _nt, _et, _st, wt, _n, _e, _s, _w = _box_faces(c, cx - 1, cy - 2, 1.32, 0.72, 15)
    p0 = _lerp_pt(_nt, _et, 0.50)
    p1 = _lerp_pt(wt, _st, 0.50)
    c.line(p0[0], p0[1], p1[0], p1[1], 3)
    # Cojin decorativo crema/mostaza acurrucado en esquina trasera-izquierda
    c.iso_box(cx - 11, cy - 21, 0.26, 0.16, 8, 14, 13, 12, hi_c=15, edge_c=9)
    # Reposabrazos derecho (+gx)
    c.iso_box(cx + 24, cy + 10, 0.28, 0.86, 22, 7, 6, 5, hi_c=37, edge_c=2)
    return c


# ===========================================================================
# 23. COUCH_SE (Sofa mullido mirando SE — apoyado en pared Oeste en Cafeteria!)
# ===========================================================================
def build_couch_se() -> PalCanvas:
    c = PalCanvas(104, 82)
    cx, cy = 52, 58
    # Patitas de madera
    c.iso_box(cx + 24, cy - 8, 0.18, 0.18, 4, 10, 9, 9, hi_c=11, edge_c=0)
    c.iso_box(cx - 22, cy + 14, 0.18, 0.18, 4, 10, 9, 9, hi_c=11, edge_c=0)
    # Respaldo alto en borde NW (-gx) — mira SE hacia el centro de la sala!
    c.iso_box(cx - 10, cy - 7, 0.28, 1.76, 30, 6, 5, 6, hi_c=7, edge_c=2)
    # Reposabrazos lejano (-gy)
    c.iso_box(cx + 24, cy - 14, 0.86, 0.28, 22, 7, 5, 6, hi_c=37, edge_c=2)
    # Base + 2 cojines mullidos
    c.iso_box(cx + 1, cy - 2, 0.72, 1.32, 15, 6, 3, 5, hi_c=7, edge_c=2)
    _nt, et, st, _wt, _n, _e, _s, _w = _box_faces(c, cx + 1, cy - 2, 0.72, 1.32, 15)
    p0 = _lerp_pt(_nt, _wt, 0.50)
    p1 = _lerp_pt(et, st, 0.50)
    c.line(p0[0], p0[1], p1[0], p1[1], 3)
    # Cojin decorativo crema/mostaza acurrucado en esquina trasera-derecha
    c.iso_box(cx + 11, cy - 21, 0.16, 0.26, 8, 14, 12, 13, hi_c=15, edge_c=9)
    # Reposabrazos cercano (+gy)
    c.iso_box(cx - 24, cy + 10, 0.86, 0.28, 22, 7, 5, 6, hi_c=37, edge_c=2)
    return c


# ===========================================================================
# 24. MENU_AFRAME (Pizarra caballete de especialidades del cafe — mira SW)
# ===========================================================================
def build_menu_aframe() -> PalCanvas:
    c = PalCanvas(56, 72)
    cx, cy = 28, 54
    # Patitas traseras abiertas (A-frame claro)
    c.iso_box(cx - 7, cy - 7, 0.50, 0.12, 26, 11, 10, 9, hi_c=12, edge_c=9)
    # Travesano conector
    c.line(cx - 6, cy - 12, cx + 2, cy - 8, 10)
    # Tablero principal pizarra oscura mirando SW
    c.iso_box(cx + 3, cy + 1, 0.56, 0.14, 30, 12, 16, 10, hi_c=13, edge_c=9)
    _add_sw_rect(c, cx + 3, cy + 1, 0.56, 0.14, 30, 0.10, 0.90, 0.12, 0.88, 16)
    _nt, _et, st, wt, _n, _e, s, w = _box_faces(c, cx + 3, cy + 1, 0.56, 0.14, 30)
    # Dibujito de taza + lineas de menu con gis crema/amarillo
    _add_sw_rect(c, cx + 3, cy + 1, 0.56, 0.14, 30, 0.36, 0.64, 0.56, 0.74, 40)
    _face_px_line(c, w, s, st, wt, 0.20, 0.80, 0.44, 15)
    _face_px_line(c, w, s, st, wt, 0.20, 0.70, 0.32, 40)
    _face_px_line(c, w, s, st, wt, 0.20, 0.76, 0.22, 38)
    # Remache/bisagra dorada arriba
    c.px(cx - 1, cy - 29, 8)
    return c


# ===========================================================================
# 25. DOG (El perrito del martes — remasterizado 42 colores, editable en Personajes!)
# ===========================================================================
def build_dog() -> PalCanvas:
    c = PalCanvas(60, 58)
    cx, cy = 30, 44
    pet = PalCanvas(60, 58)
    # Colita alegre levantada (atras-izquierda)
    pet.ellipse(cx - 12, cy - 13, 3, 5, 11)
    pet.ellipse(cx - 13, cy - 16, 2, 3, 13)
    pet.px(cx - 13, cy - 17, 14)
    # Patita trasera suave (profundidad)
    pet.rect(cx - 8, cy - 4, 4, 7, 11)
    pet.rect(cx - 8, cy + 1, 5, 3, 14)
    # Cuerpo caramelo/crema compacto estilo Crazy Campus / DS
    pet.ellipse(cx - 3, cy - 8, 9, 7, 12)
    pet.ellipse(cx - 4, cy - 10, 7, 4, 13)  # lomo iluminado
    pet.ellipse(cx + 1, cy - 6, 5, 4, 14)   # pechito crema
    # Mancha caramelo suave en el lomo
    pet.ellipse(cx - 5, cy - 10, 3, 2, 11)
    # Patitas delanteras con deditos crema
    pet.rect(cx - 6, cy - 3, 4, 7, 11)
    pet.rect(cx - 6, cy + 2, 4, 2, 14)
    pet.rect(cx + 1, cy - 3, 4, 8, 12)
    pet.rect(cx + 2, cy + 3, 4, 2, 14)
    pet.px(cx + 4, cy + 4, 12)
    # Collar rojo brillante con cascabel/plaquita dorada
    pet.rect(cx + 0, cy - 15, 11, 3, 4)
    pet.line(cx + 0, cy - 15, cx + 10, cy - 15, 37)
    pet.rect(cx + 6, cy - 13, 4, 3, 8)
    pet.px(cx + 7, cy - 12, 15)
    # Cabecita redonda expresiva (3/4 SE)
    pet.ellipse(cx + 5, cy - 21, 8, 7, 12)
    pet.ellipse(cx + 4, cy - 24, 6, 4, 13)
    pet.ellipse(cx + 6, cy - 26, 3, 1, 14)  # brillo frente
    # Hocico crema redondeado
    pet.ellipse(cx + 9, cy - 19, 4, 3, 14)
    pet.ellipse(cx + 10, cy - 18, 3, 2, 40)
    # Orejas caidas marrones limpias (sin pixeles sueltos)
    pet.rect(cx - 3, cy - 24, 4, 7, 10)
    pet.rect(cx - 2, cy - 25, 2, 1, 10)
    pet.rect(cx - 2, cy - 22, 2, 4, 9)
    pet.rect(cx + 11, cy - 24, 3, 7, 10)
    pet.rect(cx + 12, cy - 25, 1, 1, 10)
    # Ojitos grandes oscuros con brillo blanco (legibles en 1x!)
    pet.rect(cx + 4, cy - 23, 2, 3, 0)
    pet.px(cx + 4, cy - 23, 41)
    pet.rect(cx + 9, cy - 23, 2, 3, 0)
    pet.px(cx + 9, cy - 23, 41)
    # Nariz negrita brillante + lenguita rosa bajo sonrisa
    pet.rect(cx + 9, cy - 20, 3, 2, 0)
    pet.px(cx + 9, cy - 20, 32)
    pet.rect(cx + 8, cy - 18, 2, 2, 37)
    pet.px(cx + 9, cy - 17, 38)
    # Contorno exterior limpio #10121C
    pet.outline(0)
    c.blit(pet, 0, 0)
    return c


# ===========================================================================
# CATALOGO DE ITEMS DEL CAPITULO 1
# (id, nombre, room, category, anchor, tiles, floor_shadow, builder, hidden_in_furniture)
# ===========================================================================
CAMPUS_ITEMS: List[Tuple[str, str, str, str, Tuple[int, int], List[int], Optional[List[int]], Callable[[], PalCanvas], bool]] = [
    # --- Remasterizados existentes ---
    ("board", "Tablón de anuncios", "quad", "prop", (36, 66), [1, 1], None, build_board, False),
    ("shower", "Regadera compartida", "bathroom", "furniture", (39, 82), [1, 1], None, build_shower, False),
    ("sink", "Lavabo y espejo", "bathroom", "furniture", (37, 72), [1, 1], None, build_sink, False),
    ("tree", "Árbol del patio", "quad", "decor", (42, 92), [1, 1], [22, 10, 0, 2], build_tree, False),
    ("bench", "Banca (vista SW)", "quad", "furniture", (46, 46), [2, 1], None, build_bench, False),
    ("bookshelf", "Estante de libros", "library", "furniture", (46, 84), [2, 1], None, build_bookshelf, False),
    ("shop_counter", "Mostrador de baratijas", "baratijas", "furniture", (56, 70), [2, 1], None, build_shop_counter, False),
    ("coffee_counter", "Barra de espresso", "cafe", "furniture", (56, 66), [2, 1], None, build_coffee_counter, False),
    ("vending", "Máquina Fizz-O-Matic", "cafe", "prop", (38, 80), [1, 1], None, build_vending, False),
    ("cafe_table", "Mesa bistro con sillas", "cafe", "furniture", (44, 58), [1, 1], None, build_cafe_table, False),
    ("couch", "Sofá (vista SW)", "cafe", "furniture", (52, 58), [2, 1], None, build_couch, False),
    ("dog", "Perrito del campus", "quad", "prop", (30, 44), [1, 1], [13, 5, 0, 2], build_dog, True),
    # --- Nuevos muebles y props con personalidad y orientacion logica ---
    ("storage_locker", "Puerta de bodega", "hallway", "prop", (34, 76), [1, 1], None, build_storage_locker, False),
    ("hall_lockers", "Casilleros del pasillo", "hallway", "furniture", (48, 76), [2, 1], None, build_hall_lockers, False),
    ("toilet", "Inodoro (vista SE)", "bathroom", "furniture", (32, 60), [1, 1], None, build_toilet, False),
    ("towel_rack", "Toallero y cesto", "bathroom", "prop", (26, 52), [1, 1], None, build_towel_rack, False),
    ("bench_se", "Banca (vista SE)", "quad", "furniture", (46, 46), [1, 2], None, build_bench_se, False),
    ("lamp_post", "Farol del patio", "quad", "decor", (26, 88), [1, 1], [10, 4, 0, 2], build_lamp_post, False),
    ("bush", "Arbusto con flores", "quad", "decor", (31, 42), [1, 1], [16, 7, 0, 2], build_bush, False),
    ("study_table", "Mesa de estudio con lámpara", "library", "furniture", (49, 62), [2, 1], None, build_study_table, False),
    ("book_cart", "Carrito de libros", "library", "prop", (36, 58), [1, 1], None, build_book_cart, False),
    ("arcade_cabinet", "Maquinita arcade retro", "baratijas", "prop", (36, 84), [1, 1], None, build_arcade_cabinet, False),
    ("thrift_table", "Mesa de saldos retro", "baratijas", "furniture", (44, 54), [2, 1], None, build_thrift_table, False),
    ("couch_se", "Sofá (vista SE)", "cafe", "furniture", (52, 58), [1, 2], None, build_couch_se, False),
    ("menu_aframe", "Pizarra caballete", "cafe", "decor", (28, 54), [1, 1], [12, 5, 0, 2], build_menu_aframe, False),
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Genera muebles y assets remasterizados del Capitulo 1 + perrito.")
    parser.add_argument("--only", help="Lista separada por comas de IDs a generar.")
    parser.add_argument("--write-catalog", action="store_true", help="Actualiza recipes/furniture_catalog.json.")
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
    for fid, name, room, category, anchor, tiles, floor_shadow, fn, hidden in CAMPUS_ITEMS:
        if only_set is not None and fid not in only_set:
            continue
        canvas = fn()
        im = canvas.to_image(pal)
        out = FURN_DIR / f"{fid}.png"
        im.save(out, format="PNG")
        print(f"[OK] {fid:18s} -> {out.name} ({im.width}x{im.height} @{anchor[0]},{anchor[1]})")
        if args.write_catalog or fid not in items_map:
            entry = {
                "name": name,
                "room": room,
                "category": category,
                "anchor": [int(anchor[0]), int(anchor[1])],
                "tiles": [int(tiles[0]), int(tiles[1])],
                "floor_shadow": list(floor_shadow) if floor_shadow is not None else None,
            }
            if hidden:
                entry["hidden_in_furniture"] = True
            items_map[fid] = entry

    if args.write_catalog or not CATALOG_FILE.is_file():
        CATALOG_FILE.write_text(
            json.dumps({"version": 1, "items": items_map}, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        print(f"[OK] Catalogo actualizado: {CATALOG_FILE} ({len(items_map)} items)")


if __name__ == "__main__":
    main()
