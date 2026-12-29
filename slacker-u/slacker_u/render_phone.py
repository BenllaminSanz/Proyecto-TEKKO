"""Renderizado de la interfaz PDA/telefono (6 pestanas y cuadricula de mochila)."""
from __future__ import annotations

from .constants import (
    ATTR_LABELS,
    BACKPACK_COLS,
    BACKPACK_ROWS,
    BARISTA_MAX_PAY_PER_SHIFT,
    BARISTA_MAX_SHIFTS_PER_DAY,
    DEADLINE_DAY,
    HUD_ORANGE_BOT,
    HUD_ORANGE_DARK,
    HUD_ORANGE_MID,
    HUD_ORANGE_TOP,
    LOW_HUNGER_THRESHOLD,
    LOW_HYGIENE_THRESHOLD,
    LOW_MOOD_THRESHOLD,
    MAX_PLAYER_SNACKS,
    PDA_BEZEL_LIGHT,
    PDA_BEZEL_MID,
    PDA_BEZEL_OUT,
    PDA_BEZEL_SH,
    PDA_BLUE,
    PDA_BLUE_DARK,
    PDA_CARD_BG,
    PDA_CARD_BORDER,
    PDA_HEADER_PINK,
    PDA_HEADER_SLATE,
    PDA_INK,
    PDA_INK_SOFT,
    PDA_ORANGE_CARD,
    PDA_ORANGE_CARD_SEL,
    PDA_SCREEN_BG,
    PDA_TAB_BG,
    PHONE_TABS,
    PHONE_TAB_ICONS,
    PHONE_TAB_TITLES,
    SCREEN_H,
    SCREEN_W,
    UI_ACCENT,
    UI_CYAN,
    UI_GREEN,
    UI_MUTED,
    UI_ORANGE,
    UI_RED,
    UI_WHITE,
    WORLD_MAP_ZONES,
)
from .ui_font import ui_line_height, ui_text_width, ui_wrap_text


class RenderPhoneMixin:
    """Mixin de SlackerUGame: Renderizado de la interfaz PDA/telefono (6 pestanas y cuadricula de mochila)."""

    def _render_phone_overlay(self) -> None:
        b = self.backend
        is_pc = getattr(self.backend, "input_profile", "tekko") == "pc"
        # Sombra sutil sobre el mundo isometrico
        b.fill_rect(0, 42, SCREEN_W, SCREEN_H - 42, (12, 16, 26), 145)

        # Marco PDA / Telefono centrado estilo Crazy Campus (592x426)
        fx, fy, fw, fh = 24, 46, 592, 426
        b.fill_rect(fx, fy, fw, fh, PDA_BEZEL_OUT)
        b.fill_rect(fx + 2, fy + 2, fw - 4, fh - 4, PDA_BEZEL_LIGHT)
        b.fill_rect(fx + 5, fy + 5, fw - 10, fh - 10, PDA_BEZEL_MID)
        b.rect_outline(fx + 5, fy + 5, fw - 10, fh - 10, PDA_BEZEL_SH)
        b.rect_outline(fx + 9, fy + 9, fw - 18, fh - 18, PDA_BEZEL_OUT)

        # Pantalla interior
        sx, sy, sw = fx + 10, fy + 10, fw - 20  # x=34, w=572
        # 1) Barra de estado interna (blanca)
        b.fill_rect(sx, sy, sw, 18, (250, 251, 254))
        for i in range(6):
            bar_h = 4 + i * 1
            col = (44, 186, 86) if i < 5 else (178, 186, 200)
            b.fill_rect(sx + 10 + i * 6, sy + 14 - bar_h, 4, bar_h, col)
        brand_mid = "SLACKER U  •  CAPÍTULO 1"
        b.draw_ui_text(brand_mid, sx + (sw - ui_text_width(brand_mid, "sm")) // 2, sy + 3, PDA_INK_SOFT, size="sm")
        sigla = "TEKKO"
        b.draw_ui_text(sigla, sx + sw - 12 - ui_text_width(sigla, "sm"), sy + 3, PDA_INK, size="sm")
        b.fill_rect(sx, sy + 17, sw, 1, (192, 198, 212))

        # 2) Barra de 6 pestañas con iconos pixel art 22x22
        tab_bar_y = sy + 18  # y=74
        tab_bar_h = 34
        b.fill_rect(sx, tab_bar_y, sw, tab_bar_h, PDA_TAB_BG)
        b.fill_rect(sx, tab_bar_y + tab_bar_h - 1, sw, 1, PDA_BLUE_DARK)

        l_lbl = "[Q]" if is_pc else "[L1]"
        r_lbl = "[E]" if is_pc else "[R1]"
        b.fill_rect(sx + 6, tab_bar_y + 7, 36, 20, (214, 208, 188))
        b.rect_outline(sx + 6, tab_bar_y + 7, 36, 20, PDA_CARD_BORDER)
        b.draw_ui_text(l_lbl, sx + 6 + (36 - ui_text_width(l_lbl, "sm")) // 2, tab_bar_y + 11, PDA_INK, size="sm")

        b.fill_rect(sx + sw - 42, tab_bar_y + 7, 36, 20, (214, 208, 188))
        b.rect_outline(sx + sw - 42, tab_bar_y + 7, 36, 20, PDA_CARD_BORDER)
        b.draw_ui_text(r_lbl, sx + sw - 42 + (36 - ui_text_width(r_lbl, "sm")) // 2, tab_bar_y + 11, PDA_INK, size="sm")

        tabs_area_x = sx + 54
        tab_w = 74
        tab_gap = 4
        unread = self._unread_message_count()
        for idx, ic_kind in enumerate(PHONE_TAB_ICONS):
            tx = tabs_area_x + idx * (tab_w + tab_gap)
            active = idx == self.phone_tab
            if active:
                b.fill_rect(tx, tab_bar_y + 2, tab_w, tab_bar_h - 2, PDA_BLUE)
                b.fill_rect(tx, tab_bar_y + 2, tab_w, 2, (112, 162, 255))
                b.fill_rect(tx, tab_bar_y + 2, 2, tab_bar_h - 2, PDA_BLUE_DARK)
                b.fill_rect(tx + tab_w - 2, tab_bar_y + 2, 2, tab_bar_h - 2, PDA_BLUE_DARK)
            else:
                b.fill_rect(tx + 2, tab_bar_y + 6, tab_w - 4, tab_bar_h - 8, (220, 214, 194))
                b.rect_outline(tx + 2, tab_bar_y + 6, tab_w - 4, tab_bar_h - 8, (186, 178, 156))
            ic = self._get_ui_icon(ic_kind)
            if ic is not None:
                b.blit_texture(ic, tx + (tab_w - 22) // 2, tab_bar_y + (5 if active else 7))
            # Puntito indicador en Mensajes si hay no leidos
            if idx == 0 and unread > 0 and not active:
                b.fill_rect(tx + tab_w - 15, tab_bar_y + 6, 8, 8, (224, 52, 52))
                b.rect_outline(tx + tab_w - 15, tab_bar_y + 6, 8, 8, (255, 250, 240))
            # Puntito indicador en Estado si hay alerta baja
            if idx == 1 and self._has_low_need_alert() and not active:
                b.fill_rect(tx + tab_w - 15, tab_bar_y + 6, 8, 8, (224, 52, 52))
                b.rect_outline(tx + tab_w - 15, tab_bar_y + 6, 8, 8, (255, 250, 240))

        # 3) Barra de titulo azul (se conecta visualmente con la pestana activa)
        title_y = tab_bar_y + tab_bar_h  # y=108
        title_h = 26
        b.fill_rect(sx, title_y, sw, title_h, PDA_BLUE)
        b.fill_rect(sx, title_y + title_h - 2, sw, 2, PDA_BLUE_DARK)
        tab_title = PHONE_TAB_TITLES[self.phone_tab]
        b.draw_ui_text(tab_title, sx + 14, title_y + 4, UI_WHITE, size="lg", shadow=PDA_BLUE_DARK)

        right_tag = self._phone_header_right_tag()
        if right_tag:
            b.draw_ui_text(right_tag, sx + sw - 14 - ui_text_width(right_tag, "sm"), title_y + 7, (214, 232, 255), size="sm")

        # 4) Area de contenido clara tipo PDA
        cy = title_y + title_h  # y=134
        ch = 294  # termina en y=428
        b.fill_rect(sx, cy, sw, ch, PDA_SCREEN_BG)

        tab_id = PHONE_TABS[self.phone_tab]
        if tab_id == "messages":
            self._render_phone_messages(sx, cy, sw, ch)
        elif tab_id == "stats":
            self._render_phone_stats(sx, cy, sw, ch)
        elif tab_id == "backpack":
            self._render_phone_backpack(sx, cy, sw, ch, is_pc)
        elif tab_id == "relations":
            self._render_phone_relations(sx, cy, sw, ch)
        elif tab_id == "map":
            self._render_phone_map(sx, cy, sw, ch, is_pc)
        elif tab_id == "jobs":
            self._render_phone_jobs(sx, cy, sw, ch)
        elif tab_id == "options":
            self._render_phone_options(sx, cy, sw, ch)

        # 5) Barra inferior naranja del telefono (estilo Crazy Campus)
        foot_y = cy + ch  # y=428
        foot_h = 34
        b.fill_rect(sx, foot_y, sw, 4, HUD_ORANGE_TOP)
        b.fill_rect(sx, foot_y + 4, sw, foot_h - 8, HUD_ORANGE_MID)
        b.fill_rect(sx, foot_y + foot_h - 4, sw, 4, HUD_ORANGE_BOT)

        # Boton blanco escalonado VOLVER a la derecha
        back_lbl = "[X/C] VOLVER" if is_pc else "[B/X] VOLVER"
        back_w = ui_text_width(back_lbl, "md") + 24
        back_x = sx + sw - back_w - 4
        b.fill_rect(back_x - 3, foot_y + 2, back_w + 5, foot_h - 4, PDA_BLUE_DARK)
        b.fill_rect(back_x - 1, foot_y + 4, back_w + 1, foot_h - 8, (250, 214, 72))
        b.fill_rect(back_x + 1, foot_y + 5, back_w - 3, foot_h - 10, (252, 252, 255))
        b.draw_ui_text(back_lbl, back_x + 11, foot_y + 9, PDA_INK, size="md")

        # Estado modal o ayuda contextual a la izquierda
        max_foot_x = back_x - 12
        if self.modal_status_ttl > 0 and self.modal_status_text:
            b.fill_rect(sx + 8, foot_y + 6, max_foot_x - (sx + 8), 22, (26, 28, 38))
            b.draw_ui_text(self.modal_status_text, sx + 14, foot_y + 9, self.modal_status_color, size="sm", max_x=max_foot_x - 4)
        else:
            foot_hint = self._phone_footer_hint(is_pc)
            b.draw_ui_text(foot_hint, sx + 12, foot_y + 10, PDA_INK, size="sm", max_x=max_foot_x, shadow=(255, 192, 108))

    def _phone_header_right_tag(self) -> str:
        tab_id = PHONE_TABS[self.phone_tab]
        if tab_id == "messages":
            return f"{len(self._build_phone_messages())} msgs"
        if tab_id == "stats":
            rem = self.minutes_until_deadline()
            return "TAREA LISTA" if self.stats["homework"] >= 100 else f"Quedan {rem // 60}h {rem % 60:02d}m"
        if tab_id == "backpack":
            return f"{self.backpack_used_cells()}/24 celdas"
        if tab_id == "relations":
            return f"Tribu {self.phone_rel_tribe_idx + 1}/{len(self.tribes_meta)}"
        if tab_id == "map":
            return "5 zonas • Cap. 1 activo"
        if tab_id == "jobs":
            shifts_used = int(self.flags.get("daily_uses", {}).get(f"{self.day_index}:barista_shift", 0))
            left = max(0, BARISTA_MAX_SHIFTS_PER_DAY - shifts_used)
            return f"Barista: {left}/2 hoy"
        return f"Ranura {self.active_slot} • Finales: {len(self.slot_endings_unlocked)}/5"

    def _phone_footer_hint(self, is_pc: bool) -> str:
        tab_id = PHONE_TABS[self.phone_tab]
        if tab_id == "messages":
            return "Arr/Abj: leer mensaje  •  Q/E: pestaña" if is_pc else "Cruceta Arr/Abj: mensaje  •  L1/R1: pestaña"
        if tab_id == "stats":
            return "Q/E: cambiar pestaña  •  Esc/P: pausa" if is_pc else "L1/R1: cambiar pestaña  •  START: cerrar"
        if tab_id == "backpack":
            if self.bp_holding is not None:
                return "V/C: rotar  •  Z: soltar  •  X: cancelar" if is_pc else "Y/X: rotar  •  A: soltar  •  B: cancelar"
            return "Z: usar  •  V: mover  •  P: ordenar" if is_pc else "A: usar  •  Y: mover  •  ST: ordenar"
        if tab_id == "relations":
            return "Izq/Der: grupo  •  Arr/Abj: personaje" if is_pc else "Cruceta Izq/Der: grupo  •  Arr/Abj: NPC"
        if tab_id == "map":
            return "Izq/Der: zona • Arr/Abj: área • Z: viajar" if is_pc else "Izq/Der: zona • Arr/Abj: área • A: viajar"
        if tab_id == "jobs":
            return "Arr/Abj: ver trabajo  •  Q/E: pestaña" if is_pc else "Cruceta Arr/Abj: trabajo  •  L1/R1: pestaña"
        return "Z: elegir opción  •  Arr/Abj: mover" if is_pc else "A: elegir opción  •  Cruceta Arr/Abj: mover"

    def _render_phone_messages(self, sx: int, cy: int, sw: int, ch: int) -> None:
        b = self.backend
        msgs = self._build_phone_messages()
        self.phone_msg_cursor = max(0, min(len(msgs) - 1, self.phone_msg_cursor))

        # Columna izquierda: bandeja de entrada
        lx, ly, lw, lh = sx + 10, cy + 10, 192, ch - 20
        b.fill_rect(lx, ly, lw, lh, (226, 230, 238))
        b.rect_outline(lx, ly, lw, lh, PDA_CARD_BORDER)
        b.draw_ui_text("BANDEJA", lx + 10, ly + 6, PDA_INK_SOFT, size="sm")
        if len(msgs) > 5:
            pos_lbl = f"{self.phone_msg_cursor + 1}/{len(msgs)}"
            b.draw_ui_text(pos_lbl, lx + lw - 10 - ui_text_width(pos_lbl, "sm"), ly + 6, PDA_BLUE_DARK, size="sm")

        win_size = 5
        if len(msgs) <= win_size:
            win_start = 0
        else:
            win_start = max(0, min(len(msgs) - win_size, self.phone_msg_cursor - win_size + 1))
            if self.phone_msg_cursor < win_start:
                win_start = self.phone_msg_cursor
        ry = ly + 24
        for idx in range(win_start, min(len(msgs), win_start + win_size)):
            m = msgs[idx]
            sel = idx == self.phone_msg_cursor
            row_bg = PDA_ORANGE_CARD_SEL if sel else PDA_CARD_BG
            row_brd = PDA_BLUE if sel else PDA_CARD_BORDER
            b.fill_rect(lx + 6, ry, lw - 12, 46, row_bg)
            b.rect_outline(lx + 6, ry, lw - 12, 46, row_brd)
            b.draw_ui_text(m["sender"], lx + 12, ry + 6, PDA_INK, size="sm", max_x=lx + lw - 60)
            # Badge derecha
            badge = str(m["badge"])
            b_col = (204, 42, 42) if badge == "ALERTA" else (34, 134, 62) if badge == "LISTA" else PDA_BLUE
            bw_b = ui_text_width(badge, "sm") + 8
            b.fill_rect(lx + lw - 10 - bw_b, ry + 5, bw_b, 15, b_col)
            b.draw_ui_text(badge, lx + lw - 6 - bw_b, ry + 6, UI_WHITE, size="sm")
            b.draw_ui_text(m["subject"], lx + 12, ry + 24, PDA_INK if sel else PDA_INK_SOFT, size="md", max_x=lx + lw - 12)
            ry += 50

        # Columna derecha: tarjeta del mensaje estilo Crazy Campus
        rx, rw = lx + lw + 10, sw - lw - 30
        sel_m = msgs[self.phone_msg_cursor]
        b.fill_rect(rx, ly, rw, lh, PDA_CARD_BG)
        b.rect_outline(rx, ly, rw, lh, PDA_CARD_BORDER)

        # Cabecera gris-azulada con remitente y estrellas si es NPC
        hdr_col = PDA_HEADER_PINK if sel_m.get("gender") == "F" else PDA_HEADER_SLATE
        b.fill_rect(rx + 8, ly + 10, rw - 16, 34, hdr_col)
        b.rect_outline(rx + 8, ly + 10, rw - 16, 34, PDA_INK)
        b.draw_ui_text(sel_m["sender"], rx + 18, ly + 17, UI_WHITE, size="lg", max_x=rx + rw - 110, shadow=PDA_INK)
        npc_id = sel_m.get("npc_id")
        if npc_id and npc_id in self.npcs:
            self._draw_hearts(b, rx + rw - 92, ly + 20, self._npc_stars_score(npc_id), gap=15)
        else:
            sub_tag = str(sel_m["subject"]).upper()
            b.draw_ui_text(sub_tag, rx + rw - 18 - ui_text_width(sub_tag, "sm"), ly + 21, (255, 238, 168), size="sm")

        # Globo blanco con texto del mensaje nitido
        bx_t, by_t, bw_t, bh_t = rx + 10, ly + 52, rw - 20, lh - 64
        b.fill_rect(bx_t, by_t, bw_t, bh_t, (255, 255, 255))
        b.rect_outline(bx_t, by_t, bw_t, bh_t, (192, 198, 212))
        ty = by_t + 12
        lh_md = ui_line_height("md") + 2
        for line in ui_wrap_text(str(sel_m["body"]), bw_t - 24, size="md")[:11]:
            if line:
                b.draw_ui_text(line, bx_t + 12, ty, PDA_INK, size="md", max_x=bx_t + bw_t - 10)
            ty += lh_md

    def _render_phone_stats(self, sx: int, cy: int, sw: int, ch: int) -> None:
        b = self.backend
        # Columna izquierda: placa naranja + personaje de cuerpo entero (estilo Crazy Campus)
        lx, ly, lw, lh = sx + 12, cy + 12, 174, ch - 24
        b.fill_rect(lx, ly, lw, lh, PDA_CARD_BG)
        b.rect_outline(lx, ly, lw, lh, PDA_CARD_BORDER)

        # Placa naranja superior con nombre
        b.fill_rect(lx - 2, ly + 6, lw + 4, 28, HUD_ORANGE_MID)
        b.rect_outline(lx - 2, ly + 6, lw + 4, 28, HUD_ORANGE_DARK)
        p_name = (self.player_name or "TÚ").upper()
        b.draw_ui_text(p_name, lx + (lw - ui_text_width(p_name, "md")) // 2, ly + 12, UI_WHITE, size="md", shadow=HUD_ORANGE_DARK)

        # Sprite de cuerpo entero escalado 2x
        if self._player_preview_tex is not None:
            pw_s, ph_s = self._tex_size(self._player_preview_tex)
            b.blit_texture(self._player_preview_tex, lx + (lw - pw_s) // 2, ly + 46 + max(0, (146 - ph_s) // 2))

        # Resumen de plazo y finales al pie del retrato
        b.fill_rect(lx + 10, ly + 196, lw - 20, 2, PDA_CARD_BORDER)
        hw = self.stats["homework"]
        rem = self.minutes_until_deadline()
        dl_txt = "¡Lista para entregar!" if hw >= 100 else f"Plazo: {rem // 60}h {rem % 60:02d}m"
        dl_col = (26, 134, 58) if hw >= 100 else ((196, 56, 26) if self.day_index == DEADLINE_DAY else PDA_INK)
        b.draw_ui_text(dl_txt, lx + (lw - ui_text_width(dl_txt, "sm")) // 2, ly + 206, dl_col, size="sm")
        fin_txt = f"Finales Ranura {self.active_slot}: {len(self.slot_endings_unlocked)}/5"
        b.draw_ui_text(fin_txt, lx + (lw - ui_text_width(fin_txt, "sm")) // 2, ly + 226, PDA_INK_SOFT, size="sm")
        day_txt = f"{self.format_clock()}  •  ${self.stats['money']}"
        b.draw_ui_text(day_txt, lx + (lw - ui_text_width(day_txt, "sm")) // 2, ly + 246, PDA_BLUE_DARK, size="sm")

        # Columna derecha: 4 necesidades + barra Tarea + 4 atributos (Sims ligero)
        rx, rw = lx + lw + 14, sw - lw - 38
        rows = [
            ("ENERGÍA", "stat_energy", self.stats["energy"], (46, 178, 224), True),
            ("HAMBRE", "stat_hunger", self.stats["hunger"], (62, 198, 78), True),
            ("ÁNIMO", "stat_mood", self.stats["mood"], (244, 186, 46), True),
            ("HIGIENE", "stat_hygiene", self.stats.get("hygiene", 85), (88, 206, 232), True),
        ]
        ry = cy + 12
        for label, ic_kind, val, base_col, low_alert in rows:
            is_low = low_alert and val <= (LOW_HYGIENE_THRESHOLD if ic_kind == "stat_hygiene" else 25)
            bar_col = (224, 52, 52) if is_low else base_col
            b.fill_rect(rx, ry, rw, 38, PDA_CARD_BG)
            b.rect_outline(rx, ry, rw, 38, (214, 52, 52) if is_low else PDA_CARD_BORDER)

            ic = self._get_ui_icon(ic_kind)
            if ic is not None:
                b.blit_texture(ic, rx + 8, ry + 7)

            b.draw_ui_text(label, rx + 40, ry + 4, (186, 28, 28) if is_low else PDA_INK, size="sm")
            val_s = f"{val}/100"
            b.draw_ui_text(val_s, rx + rw - 10 - ui_text_width(val_s, "sm"), ry + 4, (186, 28, 28) if is_low else PDA_INK, size="sm")

            bx_b, by_b, bw_b, bh_b = rx + 40, ry + 21, rw - 50, 11
            b.fill_rect(bx_b, by_b, bw_b, bh_b, (14, 18, 28))
            b.rect_outline(bx_b, by_b, bw_b, bh_b, (48, 56, 72))
            fw_b = max(0, min(bw_b - 4, int((bw_b - 4) * max(0, min(100, val)) / 100)))
            if fw_b > 0:
                b.fill_rect(bx_b + 2, by_b + 2, fw_b, bh_b - 4, bar_col)
                b.fill_rect(bx_b + 2, by_b + 2, fw_b, 2, (255, 255, 255), 80)
            ry += 42

        # Barra de Tarea Cap. 1 compacta
        hw_val = self.stats["homework"]
        b.fill_rect(rx, ry, rw, 34, PDA_CARD_BG)
        b.rect_outline(rx, ry, rw, 34, PDA_CARD_BORDER)
        hw_ic = self._get_ui_icon("stat_homework")
        if hw_ic is not None:
            b.blit_texture(hw_ic, rx + 8, ry + 5)
        b.draw_ui_text("TAREA CAP. 1", rx + 40, ry + 3, PDA_INK, size="sm")
        hw_s = f"{hw_val}%"
        b.draw_ui_text(hw_s, rx + rw - 10 - ui_text_width(hw_s, "sm"), ry + 3, (28, 128, 54) if hw_val >= 100 else PDA_INK, size="sm")
        bx_b, by_b, bw_b, bh_b = rx + 40, ry + 19, rw - 50, 10
        b.fill_rect(bx_b, by_b, bw_b, bh_b, (14, 18, 28))
        fw_hw = max(0, min(bw_b - 4, int((bw_b - 4) * max(0, min(100, hw_val)) / 100)))
        if fw_hw > 0:
            b.fill_rect(bx_b + 2, by_b + 2, fw_hw, bh_b - 4, (44, 206, 86) if hw_val >= 100 else (228, 86, 146))
        ry += 39

        # Fila de los 4 atributos (Intelecto, Carisma, Colmillo, Fitness)
        chip_gap = 6
        chip_w = (rw - chip_gap * 3) // 4
        for idx, (akey, ashort, acol) in enumerate(ATTR_LABELS):
            cx_a = rx + idx * (chip_w + chip_gap)
            aval = int(self.attributes.get(akey, 1))
            b.fill_rect(cx_a, ry, chip_w, 34, PDA_CARD_BG)
            b.rect_outline(cx_a, ry, chip_w, 34, acol)
            b.fill_rect(cx_a + 1, ry + 1, chip_w - 2, 12, acol)
            b.draw_ui_text(ashort, cx_a + (chip_w - ui_text_width(ashort, "sm")) // 2, ry, UI_WHITE, size="sm")
            lvl_s = f"Lv.{aval}"
            b.draw_ui_text(lvl_s, cx_a + (chip_w - ui_text_width(lvl_s, "sm")) // 2, ry + 16, PDA_INK, size="sm")
        ry += 40

        # Banner de estado inferior
        alerts: list[str] = []
        if self.stats["energy"] <= 25:
            alerts.append("Energía")
        if self.stats["hunger"] <= LOW_HUNGER_THRESHOLD:
            alerts.append("Hambre")
        if self.stats["mood"] <= LOW_MOOD_THRESHOLD:
            alerts.append("Ánimo")
        if self.stats.get("hygiene", 100) <= LOW_HYGIENE_THRESHOLD:
            alerts.append("Higiene")
        if alerts:
            b.fill_rect(rx, ry, rw, 26, (252, 224, 224))
            b.rect_outline(rx, ry, rw, 26, (214, 52, 52))
            b.draw_ui_text("ALERTA: " + " • ".join(alerts), rx + 10, ry + 5, (164, 24, 24), size="sm", max_x=rx + rw - 8)
        else:
            b.fill_rect(rx, ry, rw, 26, (226, 246, 232))
            b.rect_outline(rx, ry, rw, 26, (56, 168, 86))
            b.draw_ui_text("Estado óptimo: listo para el campus.", rx + 10, ry + 5, (28, 108, 48), size="sm", max_x=rx + rw - 8)

    def _render_phone_map(self, sx: int, cy: int, sw: int, ch: int, is_pc: bool) -> None:
        b = self.backend
        # Panel izquierdo: mapa ilustrado del campus estilo CU (330x274) cacheado
        mx, my, mw, mh = sx + 10, cy + 10, 330, ch - 20
        if getattr(self, "_world_map_bg_tex", None) is not None:
            b.blit_texture(self._world_map_bg_tex, mx, my)
        else:
            b.fill_rect(mx, my, mw, mh, (90, 181, 82))
        b.rect_outline(mx, my, mw, mh, PDA_BEZEL_OUT)

        cur_zi, _ = self._find_map_location_for_room(self.room_id)
        bldg_cache = getattr(self, "_world_map_bldg_cache", {})
        for zi, zone in enumerate(WORLD_MAP_ZONES):
            zx_r, zy_r, zw_r, zh_r = zone["rect"]
            zx, zy = mx + zx_r, my + zy_r
            all_locked = all(int(a.get("unlock_chapter", 1)) > 1 for a in zone["areas"])
            is_sel = zi == self.map_zone_idx

            # Edificio pixel art cacheado (normal o locked gris) con sombra suave al suelo
            entry = bldg_cache.get((zone["id"], all_locked))
            if entry is not None:
                btex, bw, bh = entry
                bx = zx + (zw_r - bw) // 2
                by = zy + max(2, (zh_r - 16 - bh) // 2)
                # Sombra proyectada suave al suelo bajo la base del edificio
                b.fill_rect(bx + 6, by + bh - 5, max(8, bw - 8), 6, (16, 18, 28), 95)
                b.blit_texture(btex, bx, by)
            else:
                fill = (140, 120, 165) if all_locked else zone["color"]
                b.fill_rect(zx + 4, zy + 4, zw_r - 8, zh_r - 20, fill)
                b.rect_outline(zx + 4, zy + 4, zw_r - 8, zh_r - 20, PDA_BEZEL_OUT)

            # Indicador elegante de seleccion activa (esquinas doradas-naranja + puntero superior)
            if is_sel:
                arm = 11
                col_out = HUD_ORANGE_MID
                col_in = (255, 224, 92)
                # 4 esquinas exteriores en L (no tapan el centro del edificio)
                for cx0, cy0, dx_s, dy_s in (
                    (zx - 1, zy - 1, 1, 1),
                    (zx + zw_r, zy - 1, -1, 1),
                    (zx - 1, zy + zh_r, 1, -1),
                    (zx + zw_r, zy + zh_r, -1, -1),
                ):
                    hx = cx0 if dx_s > 0 else cx0 - arm
                    hy = cy0 if dy_s > 0 else cy0 - 1
                    vx = cx0 if dx_s > 0 else cx0 - 1
                    vy = cy0 if dy_s > 0 else cy0 - arm
                    b.fill_rect(hx, hy, arm, 2, col_out)
                    b.fill_rect(vx, vy, 2, arm, col_out)
                    # Borde interior dorado brillante
                    ihx = (cx0 + 1) if dx_s > 0 else (cx0 - arm + 1)
                    ihy = (cy0 + 1) if dy_s > 0 else (cy0 - 1)
                    ivx = (cx0 + 1) if dx_s > 0 else (cx0 - 1)
                    ivy = (cy0 + 1) if dy_s > 0 else (cy0 - arm + 1)
                    b.fill_rect(ihx, ihy, max(2, arm - 2), 1, col_in)
                    b.fill_rect(ivx, ivy, 1, max(2, arm - 2), col_in)
                # Flecha / puntero dorado superior centrado (nitido a 1x en 3.5")
                mid_x = zx + zw_r // 2
                arr_y = max(my + 1, zy - 7)
                b.fill_rect(mid_x - 6, arr_y, 13, 2, PDA_BEZEL_OUT)
                b.fill_rect(mid_x - 5, arr_y + 1, 11, 2, col_in)
                b.fill_rect(mid_x - 4, arr_y + 2, 9, 2, col_out)
                b.fill_rect(mid_x - 3, arr_y + 3, 7, 2, col_in)
                b.fill_rect(mid_x - 2, arr_y + 4, 5, 2, col_out)
                b.fill_rect(mid_x - 1, arr_y + 5, 3, 2, PDA_BEZEL_OUT)
                b.fill_rect(mid_x - 1, arr_y + 5, 3, 1, col_out)

            # Pildora compacta de nombre al pie del edificio
            lbl = zone["short"].upper()
            tw = ui_text_width(lbl, "sm")
            pill_w = min(zw_r, tw + 12)
            pill_x = zx + (zw_r - pill_w) // 2
            pill_y = zy + zh_r - 16
            if is_sel:
                pill_bg = (243, 168, 51)
                pill_bd = PDA_BEZEL_OUT
                txt_col = PDA_BEZEL_OUT
                txt_sh = None
            elif all_locked:
                pill_bg = (62, 59, 101)
                pill_bd = (16, 18, 28)
                txt_col = (222, 206, 237)
                txt_sh = (16, 18, 28)
            else:
                pill_bg = (24, 34, 62)
                pill_bd = (16, 18, 28)
                txt_col = UI_WHITE
                txt_sh = (16, 18, 28)
            b.fill_rect(pill_x, pill_y, pill_w, 15, pill_bg)
            b.rect_outline(pill_x, pill_y, pill_w, 15, pill_bd)
            if is_sel:
                b.fill_rect(pill_x + 1, pill_y + 1, pill_w - 2, 1, (255, 240, 168))
            b.draw_ui_text(
                lbl,
                pill_x + (pill_w - tw) // 2,
                pill_y + 1,
                txt_col,
                size="sm",
                max_x=pill_x + pill_w - 2,
                shadow=txt_sh,
            )

            # Etiqueta discreta CAP. 2+ / CAP. 3+ en esquina superior derecha (sin tapar el edificio)
            if all_locked:
                min_cap = min(int(a.get("unlock_chapter", 2)) for a in zone["areas"])
                tag = f"CAP. {min_cap}+"
                tag_w = ui_text_width(tag, "sm") + 8
                tag_x = zx + zw_r - tag_w - 1
                tag_y = max(my + 2, zy - 2)
                b.fill_rect(tag_x, tag_y, tag_w, 14, (44, 30, 49))
                b.rect_outline(tag_x, tag_y, tag_w, 14, (176, 167, 184))
                b.draw_ui_text(tag, tag_x + 4, tag_y + 1, (222, 206, 237), size="sm")

            # Pin verde "TÚ" con mini 12x14 del jugador en esquina superior izquierda
            if zi == cur_zi:
                if self._player_mini_tex is not None:
                    b.fill_rect(zx + 2, zy + 2, 40, 16, (58, 222, 104))
                    b.rect_outline(zx + 2, zy + 2, 40, 16, PDA_BEZEL_OUT)
                    b.blit_texture(self._player_mini_tex, zx + 4, zy + 3)
                    b.draw_ui_text("TÚ", zx + 18, zy + 4, PDA_BEZEL_OUT, size="sm")
                else:
                    b.fill_rect(zx + 2, zy + 2, 26, 14, (58, 222, 104))
                    b.rect_outline(zx + 2, zy + 2, 26, 14, PDA_BEZEL_OUT)
                    b.draw_ui_text("TÚ", zx + 7, zy + 3, PDA_BEZEL_OUT, size="sm")

            # Badge amarillo '!' si hay evento/mision en esquina superior derecha
            if not all_locked and self._map_zone_has_event(zone):
                b.fill_rect(zx + zw_r - 17, zy + 2, 14, 14, (255, 224, 92))
                b.rect_outline(zx + zw_r - 17, zy + 2, 14, 14, HUD_ORANGE_DARK)
                b.draw_ui_text("!", zx + zw_r - 12, zy + 2, (176, 32, 16), size="sm")

        # Panel derecho: selector de áreas de la zona seleccionada
        px, py, pw, ph = mx + mw + 10, cy + 10, sw - mw - 30, ch - 20
        zone = WORLD_MAP_ZONES[self.map_zone_idx]
        b.fill_rect(px, py, pw, ph, PDA_CARD_BG)
        b.rect_outline(px, py, pw, ph, PDA_CARD_BORDER)
        b.fill_rect(px, py, pw, 24, PDA_BLUE_DARK)
        b.draw_ui_text(zone["short"].upper(), px + 8, py + 4, UI_WHITE, size="md", max_x=px + pw - 8)

        ay = py + 30
        areas = zone["areas"]
        for ai, area in enumerate(areas):
            is_sel_a = ai == self.map_area_idx
            cap = int(area.get("unlock_chapter", 1))
            unlocked = cap == 1 and bool(area.get("room_id"))
            is_here = area.get("room_id") == self.room_id
            bg = (255, 176, 58) if (is_sel_a and unlocked) else ((196, 204, 216) if is_sel_a else ((246, 248, 252) if unlocked else (222, 226, 234)))
            b.fill_rect(px + 6, ay, pw - 12, 28, bg)
            b.rect_outline(px + 6, ay, pw - 12, 28, HUD_ORANGE_DARK if is_sel_a else PDA_CARD_BORDER)
            b.draw_ui_text(area["name"], px + 11, ay + 6, PDA_INK if unlocked else PDA_INK_SOFT, size="sm", max_x=px + pw - 52)
            if not unlocked:
                rtag, rbg = f"C{cap}+", (108, 116, 132)
            elif is_here:
                rtag, rbg = "AQUÍ", (34, 138, 62)
            else:
                rtag, rbg = f"{self.get_map_travel_minutes(zone['id'], area['id'])}m", PDA_BLUE
            tw_r = ui_text_width(rtag, "sm") + 8
            b.fill_rect(px + pw - 10 - tw_r, ay + 6, tw_r, 16, rbg)
            b.draw_ui_text(rtag, px + pw - 6 - tw_r, ay + 6, UI_WHITE, size="sm")
            ay += 32

        # Ficha inferior del área seleccionada
        sel_area = areas[self.map_area_idx % len(areas)]
        sel_cap = int(sel_area.get("unlock_chapter", 1))
        sel_unlocked = sel_cap == 1 and bool(sel_area.get("room_id"))
        sel_here = sel_area.get("room_id") == self.room_id
        dbox_y = py + ph - 98
        b.fill_rect(px + 6, dbox_y, pw - 12, 58, (236, 240, 248))
        b.rect_outline(px + 6, dbox_y, pw - 12, 58, PDA_CARD_BORDER)
        ty = dbox_y + 5
        for line in ui_wrap_text(str(sel_area.get("desc", "")), pw - 22, size="sm")[:3]:
            b.draw_ui_text(line, px + 11, ty, PDA_INK, size="sm", max_x=px + pw - 10)
            ty += 15

        btn_y = py + ph - 34
        act_key = "Z" if is_pc else "A"
        if not sel_unlocked:
            b.fill_rect(px + 6, btn_y, pw - 12, 26, (148, 156, 170))
            b.rect_outline(px + 6, btn_y, pw - 12, 26, PDA_BEZEL_OUT)
            lbl_b = f"BLOQUEADO (CAP. {sel_cap}+)"
        elif sel_here:
            b.fill_rect(px + 6, btn_y, pw - 12, 26, (76, 184, 106))
            b.rect_outline(px + 6, btn_y, pw - 12, 26, PDA_BEZEL_OUT)
            lbl_b = "ESTÁS AQUÍ"
        else:
            mins = self.get_map_travel_minutes(zone["id"], sel_area["id"])
            b.fill_rect(px + 6, btn_y, pw - 12, 26, (44, 172, 74))
            b.rect_outline(px + 6, btn_y, pw - 12, 26, PDA_BEZEL_OUT)
            lbl_b = f"[{act_key}] VIAJAR (-{mins}m)"
        b.draw_ui_text(lbl_b, px + (pw - ui_text_width(lbl_b, "sm")) // 2, btn_y + 5, UI_WHITE if (sel_unlocked and not sel_here) else PDA_BEZEL_OUT, size="sm")

    def _render_phone_backpack(self, sx: int, cy: int, sw: int, ch: int, is_pc: bool) -> None:
        b = self.backend
        snack_cnt = self.backpack_snack_count()
        used_cells = self.backpack_used_cells()

        b.draw_ui_text(
            f"Bocadillos: {snack_cnt}/{MAX_PLAYER_SNACKS}",
            sx + 18,
            cy + 10,
            (28, 128, 56) if snack_cnt < MAX_PLAYER_SNACKS else (196, 86, 16),
            size="md",
        )
        b.draw_ui_text(f"Celdas ocupadas: {used_cells}/24", sx + 170, cy + 10, PDA_BLUE_DARK, size="md")

        # Cuadricula 6x4 nitida estilo Mochila Escolar
        cell_px = 46
        gx = sx + 22
        gy = cy + 50
        self._render_backpack_grid(gx, gy, cell_px, focused=True)

        # Panel derecho: ficha del objeto seleccionado o en mano
        rx = gx + BACKPACK_COLS * cell_px + 22
        ry = cy + 12
        rw = sx + sw - 12 - rx
        rh = ch - 24
        b.fill_rect(rx, ry, rw, rh, PDA_CARD_BG)
        b.rect_outline(rx, ry, rw, rh, PDA_CARD_BORDER)

        active_entry = self.bp_holding if self.bp_holding is not None else self._backpack_item_at(self.bp_cx, self.bp_cy)
        if active_entry is not None:
            iid = str(active_entry["item_id"])
            item = self.items_by_id.get(iid, {})
            b.fill_rect(rx + 8, ry + 8, rw - 16, 42, (232, 238, 248))
            b.rect_outline(rx + 8, ry + 8, rw - 16, 42, PDA_BLUE)
            b.blit_texture(self._get_item_icon(iid), rx + 14, ry + 17)
            b.draw_ui_text(str(item.get("name", iid)), rx + 46, ry + 12, PDA_INK, size="lg", max_x=rx + rw - 14)
            sz_lbl = f"{active_entry['w']}x{active_entry['h']} celdas"
            b.draw_ui_text(f"{item.get('tag', '')}  •  {sz_lbl}", rx + 46, ry + 32, PDA_INK_SOFT, size="sm", max_x=rx + rw - 14)

            ty = ry + 60
            for line in ui_wrap_text(str(item.get("description", "")), rw - 24, size="md")[:4]:
                b.draw_ui_text(line, rx + 12, ty, PDA_INK, size="md", max_x=rx + rw - 12)
                ty += ui_line_height("md") + 1

            if iid in ("ensayo_reciclado", "pase_vip"):
                kmsg, _ = self._key_item_status_message(iid)
                b.fill_rect(rx + 10, ry + 136, rw - 20, 56, (254, 244, 212))
                b.rect_outline(rx + 10, ry + 136, rw - 20, 56, (206, 146, 36))
                ky = ry + 143
                for line in ui_wrap_text(kmsg, rw - 32, size="sm")[:3]:
                    b.draw_ui_text(line, rx + 16, ky, (112, 72, 12), size="sm", max_x=rx + rw - 16)
                    ky += 15
            elif item.get("consumable"):
                eff_str = self._format_effects_summary(item.get("effects", {}))
                if eff_str:
                    b.fill_rect(rx + 10, ry + 138, rw - 20, 44, (226, 246, 232))
                    b.rect_outline(rx + 10, ry + 138, rw - 20, 44, (56, 168, 86))
                    ey = ry + 145
                    for line in ui_wrap_text(eff_str, rw - 32, size="sm")[:2]:
                        b.draw_ui_text(line, rx + 16, ey, (24, 102, 46), size="sm", max_x=rx + rw - 16)
                        ey += 16

            # Botones de accion
            ay = ry + 202
            b.fill_rect(rx + 10, ay - 6, rw - 20, 1, PDA_CARD_BORDER)
            if self.bp_holding is not None:
                lines = [
                    ("MOVIENDO OBJETO", (196, 88, 18), "sm"),
                    ("WASD/Flechas: mover" if is_pc else "Cruceta: mover", PDA_INK, "sm"),
                    ("V/C: rotar  •  Z: soltar" if is_pc else "Y/X: rotar  •  A: soltar", PDA_BLUE_DARK, "sm"),
                    ("X: cancelar" if is_pc else "B: cancelar", PDA_INK_SOFT, "sm"),
                ]
            else:
                act_txt = ("Z: usar objeto" if item.get("consumable") else "Z: ver pista") if is_pc else ("A: usar objeto" if item.get("consumable") else "A: ver pista")
                lines = [
                    (act_txt, (24, 128, 52), "md"),
                    ("V: mover / rotar" if is_pc else "Y: mover / rotar", PDA_BLUE_DARK, "sm"),
                    ("P: auto-ordenar" if is_pc else "START: auto-ordenar", PDA_INK_SOFT, "sm"),
                ]
            for txt, col, sz in lines:
                b.draw_ui_text(txt, rx + 14, ay, col, size=sz, max_x=rx + rw - 12)
                ay += ui_line_height(sz) + 2
        else:
            b.draw_ui_text("MOCHILA ESCOLAR", rx + 14, ry + 16, PDA_BLUE_DARK, size="lg")
            msg = (
                "Tu mochila 6x4 está vacía.\n\nCompra apuntes en la Cafetería o saca snacks del Mini-refri del Dormi 204."
                if not self.backpack_items
                else "Mueve el cursor sobre un bloque para usarlo o reorganizar el espacio."
            )
            ty = ry + 48
            for line in ui_wrap_text(msg, rw - 28, size="md")[:6]:
                if line:
                    b.draw_ui_text(line, rx + 14, ty, PDA_INK, size="md", max_x=rx + rw - 14)
                ty += ui_line_height("md") + 2
            b.draw_ui_text(
                "P: auto-ordenar bloques" if is_pc else "START: auto-ordenar bloques",
                rx + 14,
                ry + rh - 30,
                PDA_BLUE_DARK,
                size="sm",
            )

    def _render_phone_relations(self, sx: int, cy: int, sw: int, ch: int) -> None:
        b = self.backend
        tribes = list(self.tribes_meta.keys())
        if not tribes:
            return
        self.phone_rel_tribe_idx = self.phone_rel_tribe_idx % len(tribes)
        tribe_name = tribes[self.phone_rel_tribe_idx]
        t_meta = self.tribes_meta[tribe_name]
        t_col = tuple(t_meta["color"])
        t_rep = max(0, min(100, int(self.tribe_rep.get(tribe_name, 0))))

        # Cabecera combinada de Aceptacion de Tribu (con selector < grupo >)
        hx, hy, hw, hh = sx + 12, cy + 10, sw - 24, 58
        b.fill_rect(hx, hy, hw, hh, PDA_CARD_BG)
        b.rect_outline(hx, hy, hw, hh, PDA_BLUE)

        # Flechas izq/der de paginas de tribu
        b.fill_rect(hx + 6, hy + 14, 24, 30, (226, 232, 244))
        b.rect_outline(hx + 6, hy + 14, 24, 30, PDA_BLUE)
        b.draw_ui_text("<", hx + 13, hy + 20, PDA_BLUE_DARK, size="lg")

        b.fill_rect(hx + hw - 30, hy + 14, 24, 30, (226, 232, 244))
        b.rect_outline(hx + hw - 30, hy + 14, 24, 30, PDA_BLUE)
        b.draw_ui_text(">", hx + hw - 23, hy + 20, PDA_BLUE_DARK, size="lg")

        t_ic = self._get_ui_icon(f"tribe_{tribe_name}")
        if t_ic is not None:
            b.blit_texture(t_ic, hx + 42, hy + 16)

        tier_name, tier_lvl = self.get_tribe_tier(tribe_name)
        b.draw_ui_text(f"GRUPO: {tribe_name.upper()}", hx + 78, hy + 6, PDA_INK, size="lg")
        tier_col = (206, 146, 28) if tier_lvl == 2 else ((34, 134, 62) if tier_lvl == 1 else PDA_INK_SOFT)
        t_badge = f"[{tier_name.upper()}]"
        b.draw_ui_text(t_badge, hx + 272, hy + 10, tier_col, size="sm")
        rep_txt = f"{t_rep}%"
        b.draw_ui_text(rep_txt, hx + hw - 44 - ui_text_width(rep_txt, "md"), hy + 8, PDA_BLUE_DARK, size="md")

        # Barra de aceptacion de la tribu + ventaja pasiva
        bx_b, by_b, bw_b, bh_b = hx + 78, hy + 29, hw - 122, 11
        b.fill_rect(bx_b, by_b, bw_b, bh_b, (14, 18, 28))
        b.rect_outline(bx_b, by_b, bw_b, bh_b, (56, 66, 84))
        fw_b = max(0, min(bw_b - 4, int((bw_b - 4) * t_rep / 100)))
        if fw_b > 0:
            b.fill_rect(bx_b + 2, by_b + 2, fw_b, bh_b - 4, t_col)
        perk_txt = self._tribe_perk_desc(tribe_name, tier_lvl)
        b.draw_ui_text(perk_txt, hx + 78, hy + 42, PDA_INK_SOFT, size="sm", max_x=hx + hw - 36)

        # Tarjetas de NPCs pertenecientes a la tribu seleccionada
        t_npcs = [n for n in self.npcs.values() if n["tribe"] == tribe_name]
        ny = hy + hh + 12
        for idx, npc in enumerate(t_npcs):
            sel = idx == self.phone_rel_npc_cursor
            nid = npc["id"]
            aff = max(0, min(100, int(self.npc_affinity.get(nid, 0))))
            room_name = self.rooms[npc["room"]]["short_name"]
            talked_today = bool(self.flags.get("npc_talked_days", {}).get(f"{self.day_index}:{nid}"))
            is_fem = nid in ("maya", "valeria")
            row_col = PDA_HEADER_PINK if is_fem else PDA_HEADER_SLATE

            card_h = 122
            b.fill_rect(hx, ny, hw, card_h, PDA_CARD_BG)
            b.rect_outline(hx, ny, hw, card_h, HUD_ORANGE_MID if sel else PDA_CARD_BORDER)
            if sel:
                b.rect_outline(hx + 1, ny + 1, hw - 2, card_h - 2, HUD_ORANGE_TOP)

            # Retrato pixel art (64x64 por defecto, adaptable a crop)
            port = self._portrait_cache.get(nid)
            pw, ph = self._portrait_sizes.get(nid, (64, 64))
            if port is not None:
                b.blit_texture(port, hx + 16, ny + 14)

            # Banda superior coloreada con nombre y 5 corazones
            band_x = hx + 16 + pw + 10
            band_w = hw - (band_x - hx) - 14
            b.fill_rect(band_x, ny + 14, band_w, 30, row_col)
            b.rect_outline(band_x, ny + 14, band_w, 30, PDA_INK)
            b.draw_ui_text(npc["name"].upper(), band_x + 12, ny + 19, UI_WHITE, size="lg", shadow=PDA_INK)
            self._draw_hearts(b, band_x + band_w - 134, ny + 22, self._npc_stars_score(nid), gap=15)
            aff_s = f"{aff}%"
            b.draw_ui_text(aff_s, band_x + band_w - 10 - ui_text_width(aff_s, "md"), ny + 21, (255, 238, 128), size="md", shadow=PDA_INK)

            # Detalles: rol, ubicacion y estado del dia
            b.draw_ui_text(f"Rol: {npc.get('role', 'Estudiante')}", band_x + 4, ny + 54, PDA_INK, size="md")
            b.draw_ui_text(f"Ubicación: {room_name}", band_x + 4, ny + 76, PDA_BLUE_DARK, size="md")
            st_lbl = "Ya charlaste hoy" if talked_today else "Disponible para charlar"
            st_col = PDA_INK_SOFT if talked_today else (24, 134, 58)
            b.draw_ui_text(f"Estado: {st_lbl}", band_x + 4, ny + 96, st_col, size="sm")

            # Frase rapida abajo izquierda bajo el retrato
            b.draw_ui_text("En el campus", hx + 12, ny + 14 + ph + 8, PDA_INK_SOFT, size="sm")
            ny += card_h + 10

        # Mini-indicadores de paginas + nota de amigos externos
        dots_y = cy + ch - 46
        b.fill_rect(hx, dots_y, hw, 34, (226, 230, 238))
        b.rect_outline(hx, dots_y, hw, 34, PDA_CARD_BORDER)
        dx = hx + 12
        for i, tname in enumerate(tribes):
            active = i == self.phone_rel_tribe_idx
            pill_w = ui_text_width(tname, "sm") + 16
            b.fill_rect(dx, dots_y + 7, pill_w, 20, PDA_BLUE if active else PDA_CARD_BG)
            b.rect_outline(dx, dots_y + 7, pill_w, 20, PDA_BLUE_DARK if active else PDA_CARD_BORDER)
            b.draw_ui_text(tname, dx + 8, dots_y + 11, UI_WHITE if active else PDA_INK_SOFT, size="sm")
            dx += pill_w + 6
        note = "Amigos externos: próximamente"
        b.draw_ui_text(note, hx + hw - 12 - ui_text_width(note, "sm"), dots_y + 11, PDA_INK_SOFT, size="sm")

    def _render_phone_jobs(self, sx: int, cy: int, sw: int, ch: int) -> None:
        b = self.backend
        shifts_used = int(self.flags.get("daily_uses", {}).get(f"{self.day_index}:barista_shift", 0))
        shifts_left = max(0, BARISTA_MAX_SHIFTS_PER_DAY - shifts_used)

        jobs = [
            {
                "name": "BARISTA EXPRÉS",
                "place": "Cafetería • Habla con Bruno o la barra",
                "pay": f"$3-$4 + prop. (máx ${BARISTA_MAX_PAY_PER_SHIFT})",
                "time": "60 min",
                "status": f"{shifts_left}/2 hoy" if shifts_left > 0 else "Agotado hoy",
                "active": True,
                "tip": "Sirve pedidos rápidos con las teclas/cruceta. Coste: -18 Energía, -10 Hambre. ¡Ideal para juntar dinero de apuntes o el Ensayo Reciclado ($48)!",
            },
            {
                "name": "TUTORÍA NERD",
                "place": "Biblioteca (Próximos capítulos)",
                "pay": "$ ???",
                "time": "???",
                "status": "Bloqueado",
                "active": False,
                "tip": "Vacante disponible en capítulos futuros del campus.",
            },
            {
                "name": "REPARTO CAMPUS",
                "place": "Patio Central (Próximos capítulos)",
                "pay": "$ ???",
                "time": "???",
                "status": "Bloqueado",
                "active": False,
                "tip": "Vacante disponible en capítulos futuros del campus.",
            },
        ]
        self.phone_job_cursor = max(0, min(len(jobs) - 1, self.phone_job_cursor))

        clock_ic = self._get_ui_icon("clock_mini")
        ry = cy + 16
        rx, rw = sx + 16, sw - 32
        for idx, job in enumerate(jobs):
            sel = idx == self.phone_job_cursor
            if job["active"]:
                c_bg = PDA_ORANGE_CARD_SEL if sel else PDA_ORANGE_CARD
                c_brd = PDA_BLUE_DARK if sel else PDA_BLUE
                name_col = PDA_INK
            else:
                c_bg = (214, 218, 226) if sel else (228, 232, 238)
                c_brd = PDA_BLUE if sel else PDA_CARD_BORDER
                name_col = PDA_INK_SOFT

            # Tarjeta izquierda: nombre + ubicacion
            b.fill_rect(rx, ry, 274, 52, c_bg)
            b.rect_outline(rx, ry, 274, 52, c_brd)
            if sel:
                b.rect_outline(rx + 1, ry + 1, 272, 50, PDA_BLUE_DARK)
            b.draw_ui_text(("> " if sel else "") + job["name"], rx + 12, ry + 8, name_col, size="lg", max_x=rx + 266)
            b.draw_ui_text(job["place"], rx + 12, ry + 30, PDA_INK if job["active"] else PDA_INK_SOFT, size="sm", max_x=rx + 266)

            # Tarjeta centro: paga estilo Crazy Campus
            px_b = rx + 282
            b.fill_rect(px_b, ry, 166, 52, c_bg)
            b.rect_outline(px_b, ry, 166, 52, c_brd)
            b.draw_ui_text(job["pay"], px_b + (166 - ui_text_width(job["pay"], "sm")) // 2, ry + 10, PDA_INK if job["active"] else PDA_INK_SOFT, size="sm", max_x=px_b + 162)
            st_col = (22, 114, 42) if (job["active"] and shifts_left > 0) else ((154, 42, 32) if job["active"] else PDA_INK_SOFT)
            b.draw_ui_text(job["status"], px_b + (166 - ui_text_width(job["status"], "sm")) // 2, ry + 30, st_col, size="sm")

            # Columna derecha: duracion + icono reloj
            tx_b = px_b + 174
            b.fill_rect(tx_b, ry, 84, 52, PDA_CARD_BG)
            b.rect_outline(tx_b, ry, 84, 52, c_brd)
            if clock_ic is not None:
                b.blit_texture(clock_ic, tx_b + 35, ry + 10)
            b.draw_ui_text(job["time"], tx_b + (84 - ui_text_width(job["time"], "sm")) // 2, ry + 30, PDA_INK if job["active"] else PDA_INK_SOFT, size="sm")

            ry += 62

        # Panel inferior con detalle del trabajo seleccionado
        sel_job = jobs[self.phone_job_cursor]
        dx_b, dy_b, dw_b, dh_b = rx, cy + 208, rw, 72
        b.fill_rect(dx_b, dy_b, dw_b, dh_b, PDA_CARD_BG)
        b.rect_outline(dx_b, dy_b, dw_b, dh_b, PDA_BLUE if sel_job["active"] else PDA_CARD_BORDER)
        b.draw_ui_text(f"DETALLE: {sel_job['name']}", dx_b + 14, dy_b + 8, PDA_BLUE_DARK, size="md")
        ty = dy_b + 29
        for line in ui_wrap_text(sel_job["tip"], dw_b - 28, size="sm")[:2]:
            b.draw_ui_text(line, dx_b + 14, ty, PDA_INK, size="sm", max_x=dx_b + dw_b - 14)
            ty += 15

    def _render_phone_options(self, sx: int, cy: int, sw: int, ch: int) -> None:
        b = self.backend
        opts = self._pause_options()
        self.phone_opt_cursor = max(0, min(len(opts) - 1, self.phone_opt_cursor))

        card_w = 340
        ox = sx + (sw - card_w) // 2
        oy = cy + 20
        for idx, label in enumerate(opts):
            sel = idx == self.phone_opt_cursor
            if sel:
                b.fill_rect(ox, oy, card_w, 30, HUD_ORANGE_MID)
                b.rect_outline(ox, oy, card_w, 30, HUD_ORANGE_DARK)
                txt = f"▸ {label.upper()}"
                b.draw_ui_text(txt, ox + (card_w - ui_text_width(txt, "lg")) // 2, oy + 6, PDA_INK, size="lg")
            else:
                txt = label.upper()
                b.draw_ui_text(txt, ox + (card_w - ui_text_width(txt, "md")) // 2, oy + 7, PDA_INK, size="md")
            oy += 36

        if self.phone_opt_confirm is not None:
            mx, my, mw, mh = sx + (sw - 380) // 2, cy + 72, 380, 144
            b.fill_rect(mx, my, mw, mh, PDA_CARD_BG)
            b.rect_outline(mx, my, mw, mh, (214, 48, 48))
            b.rect_outline(mx + 1, my + 1, mw - 2, mh - 2, (214, 48, 48))
            b.fill_rect(mx + 2, my + 2, mw - 4, 30, (214, 48, 48))
            q_txt = f"¿Seguro: {self.phone_opt_confirm}?"
            b.draw_ui_text(q_txt, mx + (mw - ui_text_width(q_txt, "lg")) // 2, my + 7, UI_WHITE, size="lg")
            sub_txt = "Perderás el progreso no guardado."
            b.draw_ui_text(sub_txt, mx + (mw - ui_text_width(sub_txt, "md")) // 2, my + 56, PDA_INK, size="md")
            is_pc_c = getattr(self.backend, "input_profile", "tekko") == "pc"
            btn_txt = "[Z] Sí    •    [X] No" if is_pc_c else "[A] Sí    •    [B] No"
            b.draw_ui_text(btn_txt, mx + (mw - ui_text_width(btn_txt, "md")) // 2, my + 100, PDA_BLUE_DARK, size="md")

    def _backpack_item_colors(self, item_id: str) -> tuple[tuple[int, int, int], tuple[int, int, int]]:
        cat = str(self.items_by_id.get(item_id, {}).get("category", "snack"))
        if cat == "key":
            return (126, 78, 34), UI_ACCENT
        if cat == "study":
            return (44, 86, 142), UI_CYAN
        if cat == "trash":
            return (96, 82, 68), UI_ORANGE
        return (40, 108, 78), UI_GREEN

    def _render_backpack_grid(self, gx: int, gy: int, cell_px: int, focused: bool) -> None:
        b = self.backend
        gw = BACKPACK_COLS * cell_px
        gh = BACKPACK_ROWS * cell_px

        # Lona azul oscura de mochila escolar + costuras + cremallera dorada
        b.fill_rect(gx - 8, gy - 16, gw + 16, gh + 24, (28, 46, 78))
        b.rect_outline(gx - 8, gy - 16, gw + 16, gh + 24, (78, 114, 168))
        # Costuras punteadas
        for sx in range(gx - 4, gx + gw + 4, 8):
            b.fill_rect(sx, gy + gh + 4, 4, 2, (118, 156, 212))
        for sy in range(gy - 8, gy + gh + 2, 8):
            b.fill_rect(gx - 5, sy, 2, 4, (118, 156, 212))
            b.fill_rect(gx + gw + 3, sy, 2, 4, (118, 156, 212))
        # Cremallera dorada superior
        b.fill_rect(gx - 6, gy - 12, gw + 12, 6, (224, 178, 56))
        for zx in range(gx - 2, gx + gw + 2, 6):
            b.fill_rect(zx, gy - 10, 2, 2, (98, 72, 24))
        b.fill_rect(gx + gw // 2 - 4, gy - 14, 8, 10, (248, 212, 92))

        # Celdas 6x4
        for row in range(BACKPACK_ROWS):
            for col in range(BACKPACK_COLS):
                cx = gx + col * cell_px
                cy = gy + row * cell_px
                b.fill_rect(cx, cy, cell_px, cell_px, (18, 26, 40))
                b.rect_outline(cx, cy, cell_px, cell_px, (52, 70, 98))

        holding_uid = int(self.bp_holding["uid"]) if self.bp_holding is not None else None
        for entry in self.backpack_items:
            ex = int(entry["x"])
            ey = int(entry["y"])
            ew = int(entry["w"])
            eh = int(entry["h"])
            bx_i = gx + ex * cell_px + 2
            by_i = gy + ey * cell_px + 2
            bw_i = ew * cell_px - 4
            bh_i = eh * cell_px - 4
            if holding_uid == int(entry["uid"]):
                b.fill_rect(bx_i, by_i, bw_i, bh_i, (34, 46, 66), 140)
                b.rect_outline(bx_i, by_i, bw_i, bh_i, UI_MUTED)
                continue
            bg_c, brd_c = self._backpack_item_colors(str(entry["item_id"]))
            b.fill_rect(bx_i + 2, by_i + 2, bw_i, bh_i, (10, 14, 22), 180)
            b.fill_rect(bx_i, by_i, bw_i, bh_i, bg_c)
            b.rect_outline(bx_i, by_i, bw_i, bh_i, brd_c)
            b.blit_texture(
                self._get_item_icon(str(entry["item_id"])),
                bx_i + (bw_i - 24) // 2,
                by_i + (bh_i - 24) // 2,
            )

        # Vista previa verde/roja del bloque sostenido
        if self.bp_holding is not None:
            h = self.bp_holding
            hx, hy, hw, hh = int(h["x"]), int(h["y"]), int(h["w"]), int(h["h"])
            valid = self._can_place_in_backpack(hx, hy, hw, hh, ignore_uid=int(h["uid"]))
            px_i = gx + hx * cell_px + 2
            py_i = gy + hy * cell_px + 2
            pw_i = hw * cell_px - 4
            ph_i = hh * cell_px - 4
            tint_c = (46, 134, 72) if valid else (142, 42, 48)
            brd_c = UI_GREEN if valid else UI_RED
            b.fill_rect(px_i, py_i, pw_i, ph_i, tint_c, 220)
            b.rect_outline(px_i, py_i, pw_i, ph_i, brd_c)
            b.rect_outline(px_i + 1, py_i + 1, pw_i - 2, ph_i - 2, UI_WHITE)
            b.blit_texture(
                self._get_item_icon(str(h["item_id"])),
                px_i + (pw_i - 24) // 2,
                py_i + (ph_i - 24) // 2,
            )
        elif focused:
            cur_x = gx + self.bp_cx * cell_px
            cur_y = gy + self.bp_cy * cell_px
            b.rect_outline(cur_x, cur_y, cell_px, cell_px, UI_ACCENT)
            b.rect_outline(cur_x + 1, cur_y + 1, cell_px - 2, cell_px - 2, UI_ACCENT)
