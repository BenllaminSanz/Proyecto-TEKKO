"""Widgets UI reutilizables y constantes de layout para Slacker U."""

from __future__ import annotations

from typing import Any, Callable

from .constants import (
    BUBBLE_BG,
    BUBBLE_BORDER,
    SCREEN_W,
    UI_CYAN,
    UI_MUTED,
)
from .ui_font import ui_line_height, ui_text_width, ui_wrap_text

HUD_H = 42


def draw_habbo_speech_bubble(
    backend: Any,
    anchor_x: int,
    anchor_y: int,
    text: str,
    max_w: int = 360,
    min_y: int = 58,
) -> None:
    """Dibuja un globo de diálogo ambiental estilo Habbo sobre una posición en pantalla."""
    lines = ui_wrap_text(text, max_w, size="md")[:2]
    line_h = ui_line_height("md") + 2
    bw = max((ui_text_width(ln, "md") for ln in lines), default=0) + 18
    bh = max(24, len(lines) * line_h + 10)
    bx = max(8, min(SCREEN_W - bw - 8, anchor_x - bw // 2))
    by = max(min_y, anchor_y - bh)
    backend.fill_rect(bx, by, bw, bh, BUBBLE_BG, 245)
    backend.rect_outline(bx, by, bw, bh, BUBBLE_BORDER)
    px_tip = max(bx + 8, min(bx + bw - 10, anchor_x))
    backend.fill_rect(px_tip - 2, by + bh, 5, 3, BUBBLE_BG, 245)
    backend.fill_rect(px_tip - 1, by + bh + 3, 3, 2, BUBBLE_BORDER, 245)
    ly = by + 5
    for ln in lines:
        backend.draw_ui_text(ln, bx + 9, ly, BUBBLE_BORDER, size="md", max_x=bx + bw - 6)
        ly += line_h


def draw_character_preview_trio(
    backend: Any,
    tex_size_fn: Callable[[Any], tuple[int, int]],
    panel_x: int,
    top_y: int,
    preview_tex: Any | None,
    bust_tex: Any | None,
    mini_2x_tex: Any | None,
) -> None:
    """Dibuja el trío estándar de preview: sprite 2x (80x144) + busto 96x112 + mini 2x."""
    sp_x, sp_y = panel_x + 14, top_y
    backend.fill_rect(sp_x + 2, sp_y + 138, 76, 10, (42, 58, 86))
    backend.rect_outline(sp_x + 2, sp_y + 138, 76, 10, UI_CYAN)
    if preview_tex is not None:
        pw_s, ph_s = tex_size_fn(preview_tex)
        backend.blit_texture(preview_tex, sp_x + (80 - pw_s) // 2, sp_y + max(0, (144 - ph_s) // 2))

    bu_x, bu_y = panel_x + 112, top_y
    backend.fill_rect(bu_x - 2, bu_y - 2, 100, 116, (30, 40, 58))
    backend.rect_outline(bu_x - 2, bu_y - 2, 100, 116, UI_CYAN)
    if bust_tex is not None:
        backend.blit_texture(bust_tex, bu_x, bu_y)

    backend.fill_rect(bu_x - 2, bu_y + 120, 100, 34, (24, 32, 48))
    backend.rect_outline(bu_x - 2, bu_y + 120, 100, 34, (68, 86, 114))
    if mini_2x_tex is not None:
        backend.blit_texture(mini_2x_tex, bu_x + 8, bu_y + 123)
    backend.draw_ui_text("MINI", bu_x + 42, bu_y + 124, UI_MUTED, size="sm")
    backend.draw_ui_text("MAPA", bu_x + 42, bu_y + 138, UI_CYAN, size="sm")
