"""Renderizado de overlays de refri, tienda, barista, pausa, slots, creador, eventos, final y titulo."""
from __future__ import annotations

import math

from .constants import (
    BACKPACK_COLS,
    BARISTA_DURATION,
    BARISTA_LABELS,
    BARISTA_MAX_PAY_PER_SHIFT,
    BARISTA_MAX_SHIFTS_PER_DAY,
    CHAR_KB_ROWS,
    DIRECTIONS_8,
    ENDINGS_META,
    FRIDGE_MAX_PER_ITEM,
    FRIDGE_MAX_TOTAL,
    HUD_ORANGE_DARK,
    HUD_ORANGE_MID,
    MAX_PLAYER_SNACKS,
    PLAYER_ACCESSORIES,
    PLAYER_BOTTOM_COLORS,
    PLAYER_HAIR_COLORS,
    PLAYER_HAIR_STYLES,
    PLAYER_OUTFITS,
    PLAYER_SKIN_PRESETS,
    PLAYER_TOP_COLORS,
    SCREEN_H,
    SCREEN_W,
    UI_ACCENT,
    UI_BLACK,
    UI_CYAN,
    UI_GREEN,
    UI_MUTED,
    UI_ORANGE,
    UI_PANEL_ALT,
    UI_PANEL_BG,
    UI_PINK,
    UI_RED,
    UI_TOP_BG,
    UI_TOP_BORDER,
    UI_WHITE,
    RenderBackend,
)
from .font import text_width, wrap_text
from .ui_font import ui_text_width, ui_wrap_text


class RenderOverlaysMixin:
    """Mixin de SlackerUGame: Renderizado de overlays de refri, tienda, barista, pausa, slots, creador, eventos, final y titulo."""

    def _render_fridge_overlay(self) -> None:
        b = self.backend
        bx, by, bw, bh = 12, 48, 616, 422
        b.fill_rect(bx, by, bw, bh, UI_PANEL_BG, 248)
        b.rect_outline(bx, by, bw, bh, UI_CYAN)
        b.draw_ui_text("MINI-REFRI (CUARTO 204)", bx + 16, by + 9, UI_ACCENT, size="lg")
        tot_s = f"Refri: {self.fridge_total_count()}/{FRIDGE_MAX_TOTAL}"
        b.draw_ui_text(tot_s, bx + bw - 16 - ui_text_width(tot_s, "md"), by + 10, UI_CYAN, size="md")
        b.fill_rect(bx + 14, by + 32, bw - 28, 2, UI_TOP_BORDER)

        # Panel izquierdo: contenido del Mini-refri
        lx, ly, lw, lh = bx + 10, by + 40, 274, 340
        f_active = self.fridge_focus == "fridge"
        b.fill_rect(lx, ly, lw, lh, (18, 24, 36))
        b.rect_outline(lx, ly, lw, lh, UI_ACCENT if f_active else UI_TOP_BORDER)
        b.draw_ui_text("BOCADILLOS EN REFRI", lx + 12, ly + 8, UI_ACCENT if f_active else UI_CYAN, size="md")

        fridge_list = self._fridge_items_list()
        if not fridge_list:
            b.draw_ui_text("Refri vacío", lx + 14, ly + 72, UI_MUTED, size="lg")
            msg_y = ly + 100
            for line in ui_wrap_text("Compra bocadillos en la Cafetería para llenarlo.", lw - 28, size="md")[:3]:
                b.draw_ui_text(line, lx + 14, msg_y, UI_WHITE, size="md", max_x=lx + lw - 10)
                msg_y += 18
        else:
            cursor = max(0, min(len(fridge_list) - 1, self.fridge_cursor))
            start_idx = max(0, min(cursor - 3, max(0, len(fridge_list) - 6)))
            ry = ly + 32
            for idx, (item_id, qty, item) in enumerate(fridge_list[start_idx:start_idx + 6], start=start_idx):
                sel = f_active and idx == cursor
                b.fill_rect(lx + 8, ry, lw - 16, 32, UI_PANEL_ALT if sel else (24, 32, 46))
                b.rect_outline(lx + 8, ry, lw - 16, 32, UI_ACCENT if sel else (52, 68, 92))
                b.blit_texture(self._get_item_icon(item_id), lx + 12, ry + 4)
                b.draw_ui_text(str(item["name"]), lx + 42, ry + 8, UI_ACCENT if sel else UI_WHITE, size="md", max_x=lx + lw - 48)
                q_s = f"x{qty}"
                b.draw_ui_text(q_s, lx + lw - 14 - ui_text_width(q_s, "md"), ry + 8, UI_GREEN, size="md")
                ry += 35

            _, _, sel_item = fridge_list[cursor]
            eff = self._format_effects_summary(sel_item.get("effects", {})) or "Comestible"
            b.fill_rect(lx + 8, ly + 244, lw - 16, 62, (24, 32, 46))
            b.rect_outline(lx + 8, ly + 244, lw - 16, 62, UI_TOP_BORDER)
            b.draw_ui_text(str(sel_item["name"]), lx + 14, ly + 250, UI_ACCENT, size="md", max_x=lx + lw - 14)
            ey = ly + 271
            for line in ui_wrap_text(eff, lw - 28, size="sm")[:2]:
                b.draw_ui_text(line, lx + 14, ey, UI_CYAN, size="sm", max_x=lx + lw - 14)
                ey += 15
            act_hint = "[Z] Mochila   [V] Comer ya" if getattr(self.backend, "input_profile", "tekko") == "pc" else "[A] Mochila   [Y] Comer ya"
            b.draw_ui_text(act_hint, lx + 12, ly + 314, UI_GREEN, size="sm", max_x=lx + lw - 10)

        # Panel derecho: Mochila Escolar 6x4 en vivo
        rx, ry, rw, rh = bx + 292, by + 40, 314, 340
        bp_active = self.fridge_focus == "backpack"
        b.fill_rect(rx, ry, rw, rh, (18, 24, 36))
        b.rect_outline(rx, ry, rw, rh, UI_ACCENT if bp_active else UI_TOP_BORDER)
        b.draw_ui_text("MOCHILA ESCOLAR 6x4", rx + 12, ry + 8, UI_ACCENT if bp_active else UI_CYAN, size="md")
        snack_cnt = self.backpack_snack_count()
        used_cells = self.backpack_used_cells()
        b.draw_ui_text(f"Bocadillos: {snack_cnt}/{MAX_PLAYER_SNACKS}", rx + 12, ry + 28, UI_GREEN if snack_cnt < MAX_PLAYER_SNACKS else UI_ORANGE, size="sm")
        b.draw_ui_text(f"Celdas: {used_cells}/24", rx + 170, ry + 28, UI_CYAN, size="sm")

        gx = rx + (rw - BACKPACK_COLS * 44) // 2
        gy = ry + 64
        self._render_backpack_grid(gx, gy, 44, focused=bp_active)

        active_entry = self.bp_holding if self.bp_holding is not None else self._backpack_item_at(self.bp_cx, self.bp_cy)
        if active_entry is not None:
            it = self.items_by_id.get(str(active_entry["item_id"]), {})
            b.draw_ui_text(f"{it.get('name', '')} ({active_entry['w']}x{active_entry['h']})", rx + 12, ry + 268, UI_WHITE, size="md", max_x=rx + rw - 12)
        else:
            b.draw_ui_text("Casilla vacía", rx + 12, ry + 268, UI_MUTED, size="md")

        is_pc_f = getattr(self.backend, "input_profile", "tekko") == "pc"
        if self.bp_holding is not None:
            mv_hint = "[V/C] Rotar   [Z] Soltar   [X] Cancelar" if is_pc_f else "[Y/X] Rotar   [A] Soltar   [B] Cancelar"
            b.draw_ui_text(mv_hint, rx + 12, ry + 314, UI_ACCENT, size="sm", max_x=rx + rw - 12)
        else:
            bp_hint = "[Z] Refri   [V] Mover   [P] Ordenar" if is_pc_f else "[A] Refri   [Y] Mover   [ST] Ordenar"
            b.draw_ui_text(bp_hint, rx + 12, ry + 314, UI_CYAN, size="sm", max_x=rx + rw - 12)

        # Pie con franja fija de estado
        b.fill_rect(bx + 14, by + bh - 34, bw - 28, 2, UI_TOP_BORDER)
        close_lbl = "[X] Cerrar" if is_pc_f else "[B] Cerrar"
        close_w = ui_text_width(close_lbl, "md")
        if self.modal_status_ttl > 0 and self.modal_status_text:
            b.draw_ui_text(self.modal_status_text, bx + 16, by + bh - 26, self.modal_status_color, size="sm", max_x=bx + bw - close_w - 28)
        else:
            b.draw_ui_text("[C] Cambiar panel" if is_pc_f else "[X] Cambiar panel", bx + 16, by + bh - 26, UI_ACCENT, size="sm")
        b.draw_ui_text(close_lbl, bx + bw - 16 - close_w, by + bh - 26, UI_CYAN, size="md")

    def _render_shop_overlay(self) -> None:
        b = self.backend
        bx, by, bw, bh = 12, 48, 616, 422
        b.fill_rect(bx, by, bw, bh, UI_PANEL_BG, 248)
        b.rect_outline(bx, by, bw, bh, UI_ACCENT)
        b.draw_ui_text("TIENDA DE BARATIJAS Y MUEBLES" if self.shop_id == "baratijas" else "CAFETERÍA", bx + 16, by + 9, UI_ACCENT, size="lg")
        money_str = f"Dinero: ${self.stats['money']}"
        b.draw_ui_text(money_str, bx + bw - 16 - ui_text_width(money_str, "md"), by + 10, UI_GREEN, size="md")
        b.fill_rect(bx + 14, by + 32, bw - 28, 2, UI_TOP_BORDER)

        ry = by + 40
        shifts_left = 0
        is_cafe = self.shop_id == "cafe"
        if is_cafe:
            # Fila 0: Turno Barista Expres
            sel0 = self.shop_cursor == 0
            shifts_used = int(self.flags.get("daily_uses", {}).get(f"{self.day_index}:barista_shift", 0))
            shifts_left = max(0, BARISTA_MAX_SHIFTS_PER_DAY - shifts_used)
            b.fill_rect(bx + 16, ry, bw - 32, 32, UI_PANEL_ALT if sel0 else (28, 34, 48))
            b.rect_outline(bx + 16, ry, bw - 32, 32, UI_ACCENT if sel0 else UI_TOP_BORDER)
            prefix0 = "▸ " if sel0 else "  "
            b.draw_ui_text(prefix0 + "TRABAJO: BARISTA EXPRÉS", bx + 24, ry + 8, UI_ACCENT if sel0 else UI_WHITE, size="md", max_x=bx + bw - 150)
            shift_lbl = f"({shifts_left}/2 hoy)" if shifts_left > 0 else "(Agotado hoy)"
            b.draw_ui_text(shift_lbl, bx + bw - 24 - ui_text_width(shift_lbl, "sm"), ry + 9, UI_GREEN if shifts_left > 0 else UI_MUTED, size="sm")
            ry += 35

        # Filas de items
        start_idx = 1 if is_cafe else 0
        for idx, item in enumerate(self.shop_items, start=start_idx):
            sel = self.shop_cursor == idx
            item_id = str(item["id"])
            price = self.get_item_effective_price(item)
            is_perm = bool(item.get("permanent", False))
            owned_perm = is_perm and self.has_upgrade(item_id)
            goes_fridge = bool(item.get("goes_to_fridge", False))
            owned_qty = self.count_fridge_item(item_id) if goes_fridge else self.count_item(item_id)
            dest_tag = "-> Cuarto/Uso" if is_perm else ("-> Refri" if goes_fridge else "-> Mochila")
            can_afford = self.stats["money"] >= price

            b.fill_rect(bx + 16, ry, bw - 32, 32, UI_PANEL_ALT if sel else (18, 24, 36))
            b.rect_outline(bx + 16, ry, bw - 32, 32, UI_ACCENT if sel else UI_TOP_BORDER)
            b.blit_texture(self._get_item_icon(item_id), bx + 22, ry + 4)
            b.draw_ui_text(str(item["name"]), bx + 54, ry + 8, UI_ACCENT if sel else UI_WHITE, size="md", max_x=bx + 290)
            b.draw_ui_text(dest_tag, bx + 300, ry + 9, UI_ACCENT if is_perm else (UI_CYAN if goes_fridge else UI_PINK), size="sm", max_x=bx + bw - 138)
            price_s = "PROPIO" if owned_perm else f"${price}"
            b.draw_ui_text(price_s, bx + bw - 82 - ui_text_width(price_s, "md"), ry + 8, UI_CYAN if owned_perm else (UI_GREEN if can_afford else UI_RED), size="md")
            qty_s = "OK" if owned_perm else f"x{owned_qty}"
            b.draw_ui_text(qty_s, bx + bw - 24 - ui_text_width(qty_s, "md"), ry + 8, UI_CYAN if (owned_perm or owned_qty > 0) else UI_MUTED, size="md")
            ry += 35

        # Panel inferior descriptivo
        dbox_y = by + 290
        b.fill_rect(bx + 16, dbox_y, bw - 32, 92, (18, 24, 36))
        b.rect_outline(bx + 16, dbox_y, bw - 32, 92, UI_TOP_BORDER)
        profile = getattr(self.backend, "input_profile", "tekko")
        sel_item_idx = self.shop_cursor - 1 if is_cafe else self.shop_cursor
        if is_cafe and self.shop_cursor == 0:
            ctrl_hint = (
                "Sirve pedidos con WASD/Flechas o C/Z/X/V."
                if profile == "pc"
                else "Sirve pedidos con Cruceta o X/A/B/Y."
            )
            b.draw_ui_text(f"TURNO BARISTA ({shifts_left}/2 hoy, 45s)", bx + 24, dbox_y + 8, UI_ACCENT, size="md", max_x=bx + bw - 24)
            b.draw_ui_text(ctrl_hint, bx + 24, dbox_y + 29, UI_WHITE, size="sm", max_x=bx + bw - 24)
            b.draw_ui_text(f"Gana $3-$4 + propinas (máx ${BARISTA_MAX_PAY_PER_SHIFT}).", bx + 24, dbox_y + 47, UI_WHITE, size="sm", max_x=bx + bw - 24)
            b.draw_ui_text("Coste: -18 Energía  •  -10 Hambre  •  +60 min", bx + 24, dbox_y + 66, UI_CYAN, size="sm", max_x=bx + bw - 24)
        elif 0 <= sel_item_idx < len(self.shop_items):
            sel_item = self.shop_items[sel_item_idx]
            sel_id = str(sel_item["id"])
            is_perm = bool(sel_item.get("permanent", False))
            goes_fridge = bool(sel_item.get("goes_to_fridge", False))
            ty = dbox_y + 8
            for line in ui_wrap_text(str(sel_item.get("description", "")), bw - 52, size="sm")[:2]:
                b.draw_ui_text(line, bx + 24, ty, UI_WHITE, size="sm", max_x=bx + bw - 24)
                ty += 16
            if is_perm:
                b.draw_ui_text("Mejora permanente • Descuento con Colmillo.", bx + 24, dbox_y + 47, UI_ACCENT, size="sm", max_x=bx + bw - 24)
            elif sel_item.get("consumable"):
                eff_str = self._format_effects_summary(sel_item.get("effects", {}))
                b.draw_ui_text(eff_str, bx + 24, dbox_y + 47, UI_CYAN, size="sm", max_x=bx + bw - 24)
            else:
                b.draw_ui_text("Objeto clave para desbloquear Final.", bx + 24, dbox_y + 47, UI_PINK, size="sm", max_x=bx + bw - 24)

            price = self.get_item_effective_price(sel_item)
            daily_limit = int(sel_item.get("daily_buy_limit", 0))
            bought_today = int(self.flags.get("daily_uses", {}).get(f"{self.day_index}:buy_{sel_id}", 0))
            max_owned = int(sel_item.get("max_owned", 0))
            is_pc_s = profile == "pc"
            k_buy = "Z" if is_pc_s else "A"
            k_eat = "V" if is_pc_s else "Y"
            can_eat_now = goes_fridge and bool(sel_item.get("consumable", False))
            if is_perm and self.has_upgrade(sel_id):
                status_s, status_c = "Ya lo tienes equipado permanentemente.", UI_CYAN
            elif daily_limit > 0 and bought_today >= daily_limit:
                status_s, status_c = f"Límite hoy alcanzado ({bought_today}/{daily_limit})", UI_ORANGE
            elif not is_perm and max_owned > 0 and self.count_item(sel_id) >= max_owned:
                status_s, status_c = f"Ya lo llevas en mochila (máx {max_owned})", UI_ORANGE
            elif self.stats["money"] < price:
                status_s, status_c = f"Falta dinero (tienes ${self.stats['money']})", UI_RED
            elif goes_fridge and (self.count_fridge_item(sel_id) >= FRIDGE_MAX_PER_ITEM or self.fridge_total_count() >= FRIDGE_MAX_TOTAL):
                status_s, status_c = (f"Refri lleno! [{k_eat}] Comer ya ${price}" if can_eat_now else "Mini-refri lleno!"), UI_ORANGE
            elif can_eat_now:
                status_s, status_c = f"[{k_buy}] Al Refri (${price})   •   [{k_eat}] Comer ya", UI_GREEN
            elif is_perm:
                status_s, status_c = f"[{k_buy}] Comprar mejora por ${price}", UI_GREEN
            else:
                lim_txt = f" ({bought_today}/{daily_limit} hoy)" if daily_limit > 0 else ""
                status_s, status_c = f"[{k_buy}] Comprar ${price} -> Mochila{lim_txt}", UI_GREEN
            b.draw_ui_text(status_s, bx + 24, dbox_y + 66, status_c, size="sm", max_x=bx + bw - 24)

        b.fill_rect(bx + 14, by + bh - 34, bw - 28, 2, UI_TOP_BORDER)
        is_pc_s = profile == "pc"
        exit_lbl = "[X] Salir" if is_pc_s else "[B] Salir"
        exit_w = ui_text_width(exit_lbl, "md")
        if self.modal_status_ttl > 0 and self.modal_status_text:
            b.draw_ui_text(self.modal_status_text, bx + 16, by + bh - 26, self.modal_status_color, size="sm", max_x=bx + bw - exit_w - 28)
        elif 1 <= self.shop_cursor <= len(self.shop_items) and bool(self.shop_items[self.shop_cursor - 1].get("goes_to_fridge", False)) and bool(self.shop_items[self.shop_cursor - 1].get("consumable", False)):
            foot_lbl = "[Z] Al Refri   •   [V] Comer ya" if is_pc_s else "[A] Al Refri   •   [Y] Comer ya"
            b.draw_ui_text(foot_lbl, bx + 16, by + bh - 26, UI_ACCENT, size="sm", max_x=bx + bw - exit_w - 28)
        else:
            b.draw_ui_text("[Z] Elegir / Comprar" if is_pc_s else "[A] Elegir / Comprar", bx + 16, by + bh - 26, UI_ACCENT, size="sm")
        b.draw_ui_text(exit_lbl, bx + bw - 16 - exit_w, by + bh - 26, UI_CYAN, size="md")

    @staticmethod
    def _draw_dir_arrow(b: RenderBackend, cx: int, cy: int, direction: str, color: tuple[int, int, int]) -> None:
        if direction == "UP":
            for i in range(5):
                b.fill_rect(cx - i, cy - 5 + i * 2, i * 2 + 1, 2, color)
            b.fill_rect(cx - 2, cy + 4, 5, 5, color)
        elif direction == "DOWN":
            b.fill_rect(cx - 2, cy - 7, 5, 5, color)
            for i in range(5):
                b.fill_rect(cx - (4 - i), cy - 2 + i * 2, (4 - i) * 2 + 1, 2, color)
        elif direction == "LEFT":
            for i in range(5):
                b.fill_rect(cx - 6 + i * 2, cy - i, 2, i * 2 + 1, color)
            b.fill_rect(cx + 3, cy - 2, 5, 5, color)
        elif direction == "RIGHT":
            b.fill_rect(cx - 7, cy - 2, 5, 5, color)
            for i in range(5):
                b.fill_rect(cx - 2 + i * 2, cy - (4 - i), 2, (4 - i) * 2 + 1, color)

    def _render_barista(self) -> None:
        b = self.backend
        st = self.barista
        b.fill_rect(0, 0, SCREEN_W, SCREEN_H, (28, 22, 26))
        # Cabecera estilo cafeteria Habbo (h=58)
        b.fill_rect(0, 0, SCREEN_W, 58, (44, 32, 34))
        b.fill_rect(0, 58, SCREEN_W, 3, (186, 124, 68))

        b.draw_text("BARISTA", 14, 8, UI_ACCENT, 2)
        time_left = max(0.0, float(st.get("time_left", 0.0)))
        secs = int(math.ceil(time_left))
        t_col = UI_RED if secs <= 10 else UI_CYAN
        b.fill_rect(14, 32, 150, 14, (18, 14, 18))
        b.rect_outline(14, 32, 150, 14, t_col)
        t_fill = max(0, min(146, int(146 * time_left / BARISTA_DURATION)))
        if t_fill > 0:
            b.fill_rect(16, 34, t_fill, 10, t_col)
        b.draw_text(f"{secs:2d}s", 172, 32, t_col, 2)

        orders_done = int(st.get("orders_done", 0))
        streak = int(st.get("streak", 0))
        earned = int(st.get("base_pay", 0)) + int(st.get("tips_pay", 0))
        b.draw_text(f"PED:{orders_done}", 244, 20, UI_WHITE, 2)
        b.draw_text(f"R:{streak}", 362, 20, UI_PINK if streak >= 2 else UI_MUTED, 2)
        earn_s = f"$$ {earned}" if earned < 0 else f"${earned}"
        earn_lbl = f"GANA:{earn_s}"
        b.draw_text(earn_lbl, SCREEN_W - 14 - text_width(earn_lbl, 2), 20, UI_GREEN, 2)

        # Panel del cliente y pedido
        px, py, pw, ph = 16, 68, SCREEN_W - 32, 224
        b.fill_rect(px, py, pw, ph, (42, 32, 36))
        b.rect_outline(px, py, pw, ph, (132, 92, 62))
        cust = st.get("customer", {})
        c_name = str(cust.get("name", "Cliente")).upper()
        c_quote = f'"{cust.get("quote", "Un cafe por favor!")}"'
        b.draw_text(c_name, px + 18, py + 10, UI_ACCENT, 2, px + pw - 18)
        qy = py + 32
        for line in wrap_text(c_quote, pw - 36, scale=2)[:2]:
            b.draw_text(line, px + 18, qy, UI_WHITE, 2, px + pw - 18)
            qy += 18
        b.fill_rect(px + 16, py + 70, pw - 32, 2, (92, 68, 56))

        # Fila central de 3-4 casillas grandes
        order: list[str] = list(st.get("order", []))
        step = int(st.get("step", 0))
        slot_w, slot_h, gap = 112, 92, 16
        total_w = len(order) * slot_w + max(0, len(order) - 1) * gap
        sx = (SCREEN_W - total_w) // 2
        sy = py + 96
        for idx, kind in enumerate(order):
            done = idx < step
            active = idx == step
            if done:
                card_bg, border_c, lbl_c = (28, 62, 42), UI_GREEN, UI_GREEN
            elif active:
                card_bg, border_c, lbl_c = (66, 52, 32), UI_ACCENT, UI_ACCENT
            else:
                card_bg, border_c, lbl_c = (26, 20, 24), (86, 70, 74), UI_MUTED

            b.fill_rect(sx, sy, slot_w, slot_h, card_bg)
            b.rect_outline(sx, sy, slot_w, slot_h, border_c)
            if active:
                b.rect_outline(sx + 2, sy + 2, slot_w - 4, slot_h - 4, UI_ACCENT)
                b.draw_text(">>>", sx + (slot_w - text_width(">>>", 2)) // 2, sy - 18, UI_ACCENT, 2)
            elif done:
                b.draw_text("OK", sx + (slot_w - text_width("OK", 2)) // 2, sy - 18, UI_GREEN, 2)

            icon = self._barista_icon_cache.get(kind)
            if icon is not None:
                b.blit_texture(icon, sx + (slot_w - 32) // 2, sy + 14)
            lbl = BARISTA_LABELS.get(kind, kind.upper())
            b.draw_text(lbl, sx + (slot_w - text_width(lbl, 2)) // 2, sy + 60, lbl_c, 2)
            sx += slot_w + gap

        # Mensaje de feedback animado debajo del pedido
        if float(st.get("feedback_ttl", 0.0)) > 0 and st.get("feedback_text"):
            ftxt = str(st["feedback_text"])
            fcol = tuple(st.get("feedback_color", UI_GREEN))
            fw = text_width(ftxt, 2)
            b.draw_text(ftxt, (SCREEN_W - fw) // 2, py + ph - 24, fcol, 2)

        # Panel inferior de 4 controles grandes (flecha + direccion principal + etiqueta PC vs TEKKO)
        profile = getattr(self.backend, "input_profile", "tekko")
        if profile == "pc":
            sec_labels = ("W / [C]", "S / [X]", "A / [V]", "D / [Z]")
        else:
            sec_labels = ("ARR / [X]", "ABA / [B]", "IZQ / [Y]", "DER / [A]")
        controls = (
            ("coffee", "UP", "ARR", sec_labels[0], "CAFE", (224, 162, 92)),
            ("donut", "DOWN", "ABA", sec_labels[1], "DONA", UI_PINK),
            ("ice", "LEFT", "IZQ", sec_labels[2], "HIELO", (138, 224, 248)),
            ("milk", "RIGHT", "DER", sec_labels[3], "LECHE", UI_CYAN),
        )
        cw, ch, cgap = 144, 134, 10
        cx = (SCREEN_W - (4 * cw + 3 * cgap)) // 2
        cy = 304
        flash_kind = st.get("flash_kind") if float(st.get("flash_ttl", 0.0)) > 0 else None
        for kind, arrow_dir, main_dir_lbl, key_lbl, name_lbl, accent in controls:
            lit = flash_kind == kind
            b.fill_rect(cx, cy, cw, ch, (64, 52, 42) if lit else (38, 30, 34))
            b.rect_outline(cx, cy, cw, ch, UI_ACCENT if lit else accent)
            if lit:
                b.rect_outline(cx + 2, cy + 2, cw - 4, ch - 4, UI_WHITE)
            icon = self._barista_icon_cache.get(kind)
            if icon is not None:
                b.blit_texture(icon, cx + (cw - 32) // 2, cy + 10)
            b.draw_text(name_lbl, cx + (cw - text_width(name_lbl, 2)) // 2, cy + 48, accent if not lit else UI_WHITE, 2)
            self._draw_dir_arrow(b, cx + cw // 2 - 24, cy + 79, arrow_dir, UI_WHITE if lit else accent)
            b.draw_text(main_dir_lbl, cx + cw // 2 - 6, cy + 72, UI_WHITE if lit else accent, 2)
            b.draw_text(key_lbl, cx + (cw - text_width(key_lbl, 2)) // 2, cy + 106, UI_WHITE if lit else UI_MUTED, 2)
            cx += cw + cgap

        foot = "[START] Terminar turno"
        b.draw_text(foot, (SCREEN_W - text_width(foot, 2)) // 2, 450, UI_MUTED, 2)

        # Confirmacion al pulsar START durante el turno
        if st.get("stage") == "confirm_exit":
            mx, my, mw, mh = 110, 152, 420, 162
            b.fill_rect(mx, my, mw, mh, UI_PANEL_BG, 248)
            b.rect_outline(mx, my, mw, mh, UI_ACCENT)
            t_txt = "TERMINAR TURNO?"
            b.draw_text(t_txt, mx + (mw - text_width(t_txt, 2)) // 2, my + 22, UI_ACCENT, 2)
            s_txt = f"Pedidos listos: {orders_done}  (Gana: ${earned})"
            b.draw_text(s_txt, mx + (mw - text_width(s_txt, 2)) // 2, my + 60, UI_WHITE, 2)
            c1 = "[A/START] Si, cobrar"
            b.draw_text(c1, mx + (mw - text_width(c1, 2)) // 2, my + 100, UI_GREEN, 2)
            c2 = "[B] Seguir sirviendo"
            b.draw_text(c2, mx + (mw - text_width(c2, 2)) // 2, my + 126, UI_CYAN, 2)

        # Modal de resumen al terminar
        if st.get("stage") == "summary":
            mx, my, mw, mh = 40, 44, 560, 396
            b.fill_rect(mx, my, mw, mh, UI_PANEL_BG, 248)
            b.rect_outline(mx, my, mw, mh, UI_ACCENT)
            b.rect_outline(mx + 2, my + 2, mw - 4, mh - 4, UI_TOP_BORDER)

            title = "TURNO TERMINADO!"
            b.draw_text(title, mx + (mw - text_width(title, 2)) // 2, my + 16, UI_ACCENT, 2)
            b.fill_rect(mx + 20, my + 40, mw - 40, 2, UI_TOP_BORDER)

            best_streak = int(st.get("best_streak", 0))
            base_pay = int(st.get("base_pay", 0))
            tips_pay = int(st.get("tips_pay", 0))
            total_pay = base_pay + tips_pay
            rows = (
                ("Pedidos:", str(orders_done), UI_WHITE),
                ("Mejor racha:", str(best_streak), UI_PINK),
                ("Paga base:", f"${base_pay}", UI_CYAN),
                ("Propinas:", f"${tips_pay}", UI_CYAN),
            )
            ry = my + 56
            for lbl, val, col in rows:
                b.draw_text(lbl, mx + 32, ry, UI_MUTED, 2)
                b.draw_text(val, mx + mw - 32 - text_width(val, 2), ry, col, 2)
                ry += 28

            b.fill_rect(mx + 24, my + 178, mw - 48, 52, UI_PANEL_ALT)
            b.rect_outline(mx + 24, my + 178, mw - 48, 52, UI_GREEN)
            b.draw_text("TOTAL:", mx + 40, my + 194, UI_WHITE, 3)
            tot_s = f"${total_pay}"
            b.draw_text(tot_s, mx + mw - 40 - text_width(tot_s, 3), my + 194, UI_GREEN, 3)

            cost_s = "Coste: -18 ENE  -10 HAM  +60m"
            b.draw_text(cost_s, mx + (mw - text_width(cost_s, 2)) // 2, my + 248, UI_ORANGE, 2)
            if orders_done >= 2:
                b_s = "Bonus Bruno: +6 Amistad +5 Hippies!"
                b_col = UI_PINK
            else:
                b_s = "Tip: 2+ pedidos = bonus con Bruno"
                b_col = UI_MUTED
            b.draw_text(b_s, mx + (mw - text_width(b_s, 2)) // 2, my + 278, b_col, 2)

            cta = "[A / START] Cobrar y salir"
            b.draw_text(cta, mx + (mw - text_width(cta, 2)) // 2, my + mh - 34, UI_ACCENT, 2)

    def _render_controls_overlay(self) -> None:
        b = self.backend
        bx, by, bw, bh = 16, 16, 608, 448
        b.fill_rect(bx, by, bw, bh, UI_PANEL_BG, 248)
        b.rect_outline(bx, by, bw, bh, UI_ACCENT)
        b.draw_ui_text("CONTROLES — SLACKER U", bx + 20, by + 11, UI_ACCENT, size="lg")
        b.fill_rect(bx + 14, by + 35, bw - 28, 2, UI_TOP_BORDER)

        # Cabecera tabla
        y = by + 44
        b.draw_ui_text("ACCIÓN", bx + 22, y, UI_CYAN, size="md")
        b.draw_ui_text("PC (WINDOWS)", bx + 210, y, UI_CYAN, size="md")
        b.draw_ui_text("TEKKO ONE", bx + 408, y, UI_CYAN, size="md")
        y += 22

        rows = [
            ("Caminar", "Flechas / WASD", "Cruceta / Stick"),
            ("Acción / OK", "Z / Enter / Espacio", "Botón A"),
            ("Volver / Cancelar", "X / Backspace", "Botón B"),
            ("Teléfono (Menú)", "C / Tab / I", "Botón X"),
            ("Pestañas del Cel", "Q / E (RePág/AvPág)", "L1 / R1"),
            ("Mapa General rápido", "M", "L1 (en mapa/juego)"),
            ("Ayuda / Mover ítem", "V / H / F1", "Botón Y"),
            ("Pausa / Ordenar", "Esc / P", "START"),
            ("Salir", "Cerrar ventana", "SELECT + START"),
            ("Pantalla", "1 / 2 / F (F11)", "640x480 Full"),
        ]
        for idx, (act, win_k, tek_k) in enumerate(rows):
            if idx % 2 == 0:
                b.fill_rect(bx + 14, y, bw - 28, 30, UI_PANEL_ALT, 190)
            b.draw_ui_text(act, bx + 22, y + 7, UI_WHITE, size="md", max_x=bx + 204)
            b.draw_ui_text(win_k, bx + 210, y + 7, UI_ACCENT, size="md", max_x=bx + 400)
            b.draw_ui_text(tek_k, bx + 408, y + 7, UI_GREEN, size="md", max_x=bx + bw - 18)
            y += 32

        b.fill_rect(bx + 14, by + bh - 68, bw - 28, 28, (18, 24, 36))
        b.rect_outline(bx + 14, by + bh - 68, bw - 28, 28, UI_TOP_BORDER)
        is_pc = getattr(self.backend, "input_profile", "tekko") == "pc"
        tip = "Acércate a puertas, muebles o NPCs y pulsa [Z]" if is_pc else "Acércate a puertas, muebles o NPCs y pulsa [A]"
        b.draw_ui_text(tip, bx + (bw - ui_text_width(tip, "sm")) // 2, by + bh - 61, UI_MUTED, size="sm")
        close_lbl = "[Z / X / V] Cerrar" if is_pc else "[A / B / Y] Cerrar"
        b.draw_ui_text(close_lbl, bx + (bw - ui_text_width(close_lbl, "md")) // 2, by + bh - 28, UI_ACCENT, size="md")

    def _render_pause_overlay(self) -> None:
        b = self.backend
        opts = self._pause_options()
        bx, by, bw, bh = 150, 56, 340, 338
        b.fill_rect(bx, by, bw, bh, UI_PANEL_BG, 246)
        b.rect_outline(bx, by, bw, bh, UI_ACCENT)
        title = "PAUSA"
        b.draw_ui_text(title, bx + (bw - ui_text_width(title, "lg")) // 2, by + 14, UI_ACCENT, size="lg")
        cy = by + 48
        for i, label in enumerate(opts):
            sel = i == self.pause_cursor
            b.fill_rect(bx + 20, cy, bw - 40, 32, UI_PANEL_ALT if sel else (18, 24, 36))
            if sel:
                b.rect_outline(bx + 20, cy, bw - 40, 32, UI_ACCENT)
            b.draw_ui_text(("▸ " if sel else "  ") + label, bx + 34, cy + 8, UI_ACCENT if sel else UI_WHITE, size="md")
            cy += 38

        if self.pause_confirm is not None:
            mx, my, mw, mh = 130, 166, 380, 128
            b.fill_rect(mx, my, mw, mh, UI_PANEL_BG, 250)
            b.rect_outline(mx, my, mw, mh, UI_RED)
            q_txt = f"¿Seguro: {self.pause_confirm}?"
            b.draw_ui_text(q_txt, mx + (mw - ui_text_width(q_txt, "lg")) // 2, my + 22, UI_ACCENT, size="lg", max_x=mx + mw - 14)
            sub_txt = "Perderás progreso no guardado."
            b.draw_ui_text(sub_txt, mx + (mw - ui_text_width(sub_txt, "md")) // 2, my + 52, UI_MUTED, size="md", max_x=mx + mw - 14)
            is_pc_p = getattr(self.backend, "input_profile", "tekko") == "pc"
            btn_txt = "[Z] Sí    •    [X] No" if is_pc_p else "[A] Sí    •    [B] No"
            b.draw_ui_text(btn_txt, mx + (mw - ui_text_width(btn_txt, "md")) // 2, my + 88, UI_GREEN, size="md")

    def _render_slots_overlay(self) -> None:
        b = self.backend
        is_pc = getattr(self.backend, "input_profile", "tekko") == "pc"
        bx, by, bw, bh = 16, 28, 608, 428
        b.fill_rect(bx, by, bw, bh, UI_PANEL_BG, 246)
        b.rect_outline(bx, by, bw, bh, UI_ACCENT)

        titles = {
            "save": "GUARDAR — ELIGE RANURA",
            "load": "CARGAR — ELIGE RANURA",
            "new": "NUEVA PARTIDA — ELIGE RANURA",
        }
        b.draw_ui_text(titles.get(self.slots_action, "RANURAS DE GUARDADO"), bx + 18, by + 10, UI_ACCENT, size="lg", max_x=bx + bw - 18)
        b.fill_rect(bx + 14, by + 34, bw - 28, 2, UI_TOP_BORDER)

        slots = self.list_slots()
        selected_exists = False
        cy = by + 44
        for idx, slot_info in enumerate(slots):
            slot_num = int(slot_info["slot"])
            sel = idx == self.slots_cursor
            if sel:
                selected_exists = bool(slot_info["exists"])
            card_bg = UI_PANEL_ALT if sel else (18, 24, 36)
            b.fill_rect(bx + 18, cy, bw - 36, 104, card_bg)
            b.rect_outline(bx + 18, cy, bw - 36, 104, UI_ACCENT if sel else UI_TOP_BORDER)

            header = f"{'▸ ' if sel else '  '}RANURA {slot_num}"
            b.draw_ui_text(header, bx + 28, cy + 8, UI_ACCENT if sel else UI_WHITE, size="lg")

            # Badges en la esquina superior derecha (sin solapar)
            right_cursor = bx + bw - 28
            if slot_num == self.active_slot:
                badge_lbl = "ACTUAL"
                badge_w = ui_text_width(badge_lbl, "sm") + 14
                badge_x = right_cursor - badge_w
                b.fill_rect(badge_x, cy + 8, badge_w, 20, UI_TOP_BG)
                b.rect_outline(badge_x, cy + 8, badge_w, 20, UI_CYAN)
                b.draw_ui_text(badge_lbl, badge_x + 7, cy + 11, UI_CYAN, size="sm")
                right_cursor = badge_x - 8

            if slot_info["exists"] and slot_info["summary"] is not None:
                s = slot_info["summary"]
                f_cnt = int(s.get("endings_count", 0))
                f_lbl = f"Finales: {f_cnt}/5"
                f_col = UI_GREEN if f_cnt >= 5 else (UI_ACCENT if f_cnt > 0 else UI_MUTED)
                fw = ui_text_width(f_lbl, "sm") + 14
                fx_b = right_cursor - fw
                b.fill_rect(fx_b, cy + 8, fw, 20, (14, 20, 30))
                b.rect_outline(fx_b, cy + 8, fw, 20, f_col)
                b.draw_ui_text(f_lbl, fx_b + 7, cy + 11, f_col, size="sm")

                p_lbl = str(s.get("player_name", "Alex"))
                line1 = f"{p_lbl}  •  {s['day_str']} {s['clock']}  •  {s['room_short']}  •  ${s['money']}"
                line2 = f"Tarea: {s['homework']}%   •   Energía: {s['energy']}   •   Hambre: {s['hunger']}   •   Ánimo: {s['mood']}"
                b.draw_ui_text(line1, bx + 32, cy + 34, UI_CYAN, size="md", max_x=bx + bw - 28)
                b.draw_ui_text(line2, bx + 32, cy + 56, UI_WHITE, size="sm", max_x=bx + bw - 28)
                # Barra de tarea
                b.fill_rect(bx + 32, cy + 80, 260, 10, (12, 16, 24))
                b.rect_outline(bx + 32, cy + 80, 260, 10, (70, 86, 108))
                fill_w = max(0, min(256, int(256 * s["homework"] / 100)))
                if fill_w > 0:
                    b.fill_rect(bx + 34, cy + 82, fill_w, 6, UI_GREEN if s["homework"] >= 100 else UI_PINK)
                if s.get("saved_at"):
                    ts = str(s["saved_at"])
                    b.draw_ui_text(ts, bx + bw - 28 - ui_text_width(ts, "sm"), cy + 78, UI_MUTED, size="sm")
            else:
                b.draw_ui_text("— Ranura vacía —", bx + 32, cy + 46, UI_MUTED, size="md")
            cy += 112

        if self.modal_status_ttl > 0 and self.modal_status_text:
            sy = by + bh - 52
            b.fill_rect(bx + 18, sy, bw - 36, 22, (28, 22, 18))
            b.rect_outline(bx + 18, sy, bw - 36, 22, self.modal_status_color)
            b.draw_ui_text(
                self.modal_status_text,
                bx + (bw - ui_text_width(self.modal_status_text, "sm")) // 2,
                sy + 4,
                self.modal_status_color,
                size="sm",
                max_x=bx + bw - 22,
            )

        ok_lbl = "[Z] Confirmar" if is_pc else "[A] Confirmar"
        del_lbl = "[V] Borrar ranura" if is_pc else "[Y] Borrar ranura"
        back_lbl = "[X] Volver" if is_pc else "[B] Volver"
        b.draw_ui_text(ok_lbl, bx + 20, by + bh - 26, UI_ACCENT, size="md")
        b.draw_ui_text(
            del_lbl,
            bx + (bw - ui_text_width(del_lbl, "md")) // 2,
            by + bh - 26,
            UI_RED if selected_exists else UI_MUTED,
            size="md",
        )
        b.draw_ui_text(back_lbl, bx + bw - 20 - ui_text_width(back_lbl, "md"), by + bh - 26, UI_CYAN, size="md")

        if self.slots_delete_confirm is not None:
            mx, my, mw, mh = 96, 166, 448, 138
            b.fill_rect(mx, my, mw, mh, (18, 22, 34), 252)
            b.rect_outline(mx, my, mw, mh, UI_RED)
            b.rect_outline(mx + 2, my + 2, mw - 4, mh - 4, (120, 42, 46))
            q_txt = f"¿Borrar Ranura {self.slots_delete_confirm}?"
            b.draw_ui_text(q_txt, mx + (mw - ui_text_width(q_txt, "lg")) // 2, my + 22, UI_ACCENT, size="lg", max_x=mx + mw - 14)
            sub_txt = "Se eliminará la partida y sus finales descubiertos."
            b.draw_ui_text(sub_txt, mx + (mw - ui_text_width(sub_txt, "md")) // 2, my + 56, UI_WHITE, size="md", max_x=mx + mw - 14)
            btn_txt = "[Z] Sí, borrar    •    [X] Cancelar" if is_pc else "[A] Sí, borrar    •    [B] Cancelar"
            b.draw_ui_text(btn_txt, mx + (mw - ui_text_width(btn_txt, "md")) // 2, my + 96, UI_RED, size="md")

    def _render_char_create_overlay(self) -> None:
        b = self.backend
        is_pc = getattr(self.backend, "input_profile", "tekko") == "pc"
        b.fill_rect(0, 0, SCREEN_W, SCREEN_H, (12, 16, 26), 215)
        bx, by, bw, bh = 18, 14, 604, 452
        b.fill_rect(bx, by, bw, bh, UI_PANEL_BG, 250)
        b.rect_outline(bx, by, bw, bh, UI_ACCENT)
        b.rect_outline(bx + 2, by + 2, bw - 4, bh - 4, UI_TOP_BORDER)

        title = f"CREAR PERSONAJE  —  RANURA {self.active_slot}"
        b.draw_ui_text(title, bx + 20, by + 10, UI_ACCENT, size="lg", shadow=UI_BLACK)
        b.fill_rect(bx + 14, by + 34, bw - 28, 2, UI_TOP_BORDER)

        # Panel izquierdo: sprite 2x (80x144) + busto 1:1 (96x112) + mini 2x (24x28)
        lx, ly, lw, lh = bx + 14, by + 42, 228, 366
        b.fill_rect(lx, ly, lw, lh, (18, 24, 38))
        b.rect_outline(lx, ly, lw, lh, UI_TOP_BORDER)
        b.fill_rect(lx + 8, ly + 8, lw - 16, 26, HUD_ORANGE_MID)
        b.rect_outline(lx + 8, ly + 8, lw - 16, 26, HUD_ORANGE_DARK)
        p_name = self.player_name.upper()
        b.draw_ui_text(p_name, lx + (lw - ui_text_width(p_name, "md")) // 2, ly + 13, UI_WHITE, size="md", shadow=HUD_ORANGE_DARK)

        # Sprite 2x sobre pedestal a la izquierda
        sp_x, sp_y = lx + 14, ly + 44
        b.fill_rect(sp_x + 2, sp_y + 138, 76, 10, (42, 58, 86))
        b.rect_outline(sp_x + 2, sp_y + 138, 76, 10, UI_CYAN)
        if self.cc_preview_tex is not None:
            pw_s, ph_s = self._tex_size(self.cc_preview_tex)
            b.blit_texture(self.cc_preview_tex, sp_x + (80 - pw_s) // 2, sp_y + max(0, (144 - ph_s) // 2))

        # Busto original 96x112 a 1:1 enmarcado a la derecha
        bu_x, bu_y = lx + 112, ly + 44
        b.fill_rect(bu_x - 2, bu_y - 2, 100, 116, (30, 40, 58))
        b.rect_outline(bu_x - 2, bu_y - 2, 100, 116, UI_CYAN)
        if self._player_bust_tex is not None:
            b.blit_texture(self._player_bust_tex, bu_x, bu_y)

        # Mini 2x (24x28) bajo el busto
        b.fill_rect(bu_x - 2, bu_y + 120, 100, 34, (24, 32, 48))
        b.rect_outline(bu_x - 2, bu_y + 120, 100, 34, (68, 86, 114))
        if self._player_mini_2x_tex is not None:
            b.blit_texture(self._player_mini_2x_tex, bu_x + 8, bu_y + 123)
        b.draw_ui_text("MINI", bu_x + 42, bu_y + 124, UI_MUTED, size="sm")
        b.draw_ui_text("MAPA", bu_x + 42, bu_y + 138, UI_CYAN, size="sm")

        # Vista y animación
        walk_lbl = "CAMINANDO" if self.cc_walk_preview else "QUIETO"
        f_lbl = f"Vista: {DIRECTIONS_8[self.cc_facing_idx]}  •  {walk_lbl}"
        b.draw_ui_text(f_lbl, lx + (lw - ui_text_width(f_lbl, "sm")) // 2, ly + 210, UI_CYAN, size="sm")
        rot_hint = "[Q/E] Rotar  [C] Animar" if is_pc else "[L1/R1] Rotar  [X] Animar"
        b.draw_ui_text(rot_hint, lx + (lw - ui_text_width(rot_hint, "sm")) // 2, ly + 228, UI_MUTED, size="sm")

        # Resumen de paleta activa
        g_lbl = "Hombre" if self.player_gender == "hombre" else "Mujer"
        is_m = self.player_gender == "mujer"
        of_meta = PLAYER_OUTFITS[self.player_outfit_idx]
        skin_rgb = (
            (255, 209, 213)
            if (is_m and self.player_skin_idx == 0)
            else ((232, 210, 130) if (is_m and self.player_skin_idx == 1) else ((255, 209, 213) if (not is_m and self.player_skin_idx == 1) else PLAYER_SKIN_PRESETS[self.player_skin_idx][1]))
        )
        eff_top_rgb = (
            ((222, 93, 58) if is_m else (38, 133, 76))
            if (self.player_top_color_idx == 0 and self.player_outfit_idx == 0)
            else (PLAYER_TOP_COLORS[self.player_top_color_idx][1] if self.player_top_color_idx > 0 else tuple(of_meta["shirt_color"]))
        )
        eff_bot_rgb = (
            ((94, 91, 140) if is_m else (56, 89, 179))
            if (self.player_bottom_color_idx == 0 and self.player_outfit_idx == 0)
            else (PLAYER_BOTTOM_COLORS[self.player_bottom_color_idx][1] if self.player_bottom_color_idx > 0 else tuple(of_meta["pants_color"]))
        )
        b.fill_rect(lx + 10, ly + 252, lw - 20, 74, (24, 32, 48))
        b.rect_outline(lx + 10, ly + 252, lw - 20, 74, (68, 86, 114))
        b.draw_ui_text(f"Base: {g_lbl}", lx + 18, ly + 259, UI_WHITE, size="sm")
        b.draw_ui_text(of_meta["name"], lx + 18, ly + 276, UI_ACCENT, size="sm", max_x=lx + lw - 16)
        b.draw_ui_text("Paleta:", lx + 18, ly + 300, UI_MUTED, size="sm")
        swatches = (
            skin_rgb,
            PLAYER_HAIR_COLORS[self.player_hair_color_idx][1],
            eff_top_rgb,
            eff_bot_rgb,
        )
        sw_x = lx + 68
        for sw_col in swatches:
            b.fill_rect(sw_x, ly + 298, 22, 16, tuple(sw_col))
            b.rect_outline(sw_x, ly + 298, 22, 16, UI_WHITE)
            sw_x += 28

        rand_hint = "[V] Look aleatorio" if is_pc else "[Y] Look aleatorio"
        b.fill_rect(lx + 10, ly + 334, lw - 20, 24, (44, 62, 92))
        b.rect_outline(lx + 10, ly + 334, lw - 20, 24, UI_CYAN)
        b.draw_ui_text(rand_hint, lx + (lw - ui_text_width(rand_hint, "sm")) // 2, ly + 339, UI_WHITE, size="sm")

        # Panel derecho: 9 selectores compactos + botón Comenzar
        rx, ry, rw = lx + lw + 14, ly, bw - lw - 42
        top_label = PLAYER_TOP_COLORS[self.player_top_color_idx][0]
        bot_label = PLAYER_BOTTOM_COLORS[self.player_bottom_color_idx][0]
        rows_data: list[tuple[str, str, tuple[int, int, int] | None]] = [
            ("NOMBRE", f"{self.player_name} ({'Z' if is_pc else 'A'}: teclear)", None),
            ("GÉNERO", g_lbl, None),
            ("PIEL", PLAYER_SKIN_PRESETS[self.player_skin_idx][0], skin_rgb),
            ("PEINADO", PLAYER_HAIR_STYLES[self.player_hair_style_idx][1], None),
            ("COLOR PELO", PLAYER_HAIR_COLORS[self.player_hair_color_idx][0], PLAYER_HAIR_COLORS[self.player_hair_color_idx][1]),
            ("CONJUNTO", of_meta["name"], (222, 93, 58) if (is_m and self.player_outfit_idx == 0) else tuple(of_meta["shirt_color"])),
            ("CHAMARRA", top_label, eff_top_rgb),
            ("PANT/FALDA", bot_label, eff_bot_rgb),
            ("ACCESORIO", PLAYER_ACCESSORIES[self.player_accessory_idx][1], None),
        ]
        cy = ry
        for idx, (lbl, val, swatch) in enumerate(rows_data):
            sel = idx == self.cc_cursor
            b.fill_rect(rx, cy, rw, 29, UI_PANEL_ALT if sel else (20, 26, 38))
            b.rect_outline(rx, cy, rw, 29, UI_ACCENT if sel else (56, 70, 92))
            b.draw_ui_text(lbl, rx + 10, cy + 7, UI_ACCENT if sel else UI_MUTED, size="sm")
            val_x = rx + 106
            if swatch is not None:
                b.fill_rect(val_x, cy + 7, 14, 14, swatch)
                b.rect_outline(val_x, cy + 7, 14, 14, UI_WHITE)
                val_x += 20
            txt_v = f"< {val} >" if sel else val
            b.draw_ui_text(txt_v, val_x, cy + 6, UI_WHITE if sel else UI_CYAN, size="md", max_x=rx + rw - 8)
            cy += 33

        # Botón Comenzar Capítulo 1
        btn_sel = self.cc_cursor == 9
        b.fill_rect(rx, cy + 6, rw, 42, (44, 158, 76) if btn_sel else (28, 86, 48))
        b.rect_outline(rx, cy + 6, rw, 42, UI_ACCENT if btn_sel else UI_GREEN)
        go_txt = "▸ COMENZAR CAPÍTULO 1" if btn_sel else "COMENZAR CAPÍTULO 1"
        b.draw_ui_text(go_txt, rx + (rw - ui_text_width(go_txt, "lg")) // 2, cy + 16, UI_WHITE, size="lg", shadow=UI_BLACK)

        hint = (
            "[IZQ/DER] Cambiar   [Z] Teclear/OK   [V] Azar   [C] Caminar   [P] Empezar   [X] Volver"
            if is_pc
            else "[IZQ/DER] Cambiar   [A] Teclear/OK   [Y] Azar   [X] Caminar   [ST] Empezar   [B] Volver"
        )
        b.draw_ui_text(hint, bx + (bw - ui_text_width(hint, "sm")) // 2, by + bh - 26, UI_MUTED, size="sm")

        # Modal de teclado virtual en pantalla
        if self.cc_kb_open:
            kx, ky, kw, kh = 96, 106, 448, 268
            b.fill_rect(kx, ky, kw, kh, (16, 20, 32), 252)
            b.rect_outline(kx, ky, kw, kh, UI_ACCENT)
            b.rect_outline(kx + 2, ky + 2, kw - 4, kh - 4, UI_CYAN)
            b.draw_ui_text("ESCRIBE TU NOMBRE (MÁX. 12)", kx + 18, ky + 12, UI_ACCENT, size="md")
            b.fill_rect(kx + 18, ky + 36, kw - 36, 30, (244, 246, 250))
            b.rect_outline(kx + 18, ky + 36, kw - 36, 30, UI_CYAN)
            shown = self.cc_name_buf + ("_" if (int(self.elapsed * 3) % 2 == 0) else "")
            b.draw_ui_text(shown, kx + 28, ky + 43, UI_BLACK, size="lg")
            gy = ky + 78
            cell_w, cell_h, gap = 39, 34, 3
            for r_i, row in enumerate(CHAR_KB_ROWS):
                gx = kx + 16
                for c_i, key in enumerate(row):
                    sel_k = (r_i == self.cc_kb_row and c_i == self.cc_kb_col)
                    if key == "OK":
                        bg_k = (48, 162, 76) if sel_k else (32, 98, 52)
                    elif key in ("BORR", "CLR"):
                        bg_k = (178, 58, 58) if sel_k else (98, 36, 40)
                    else:
                        bg_k = HUD_ORANGE_MID if sel_k else (34, 44, 66)
                    b.fill_rect(gx, gy, cell_w, cell_h, bg_k)
                    b.rect_outline(gx, gy, cell_w, cell_h, UI_ACCENT if sel_k else (72, 88, 118))
                    b.draw_ui_text(
                        key,
                        gx + (cell_w - ui_text_width(key, "sm")) // 2,
                        gy + 10,
                        UI_BLACK if (sel_k and key not in ("OK", "BORR", "CLR")) else UI_WHITE,
                        size="sm",
                    )
                    gx += cell_w + gap
                gy += cell_h + 4
            khint = "[Z] Pulsar   [V] Borrar   [P] Guardar   [X] Cerrar" if is_pc else "[A] Pulsar   [Y] Borrar   [ST] Guardar   [B] Cerrar"
            b.draw_ui_text(khint, kx + (kw - ui_text_width(khint, "sm")) // 2, ky + kh - 24, UI_MUTED, size="sm")

    def _render_wardrobe_overlay(self) -> None:
        b = self.backend
        is_pc = getattr(self.backend, "input_profile", "tekko") == "pc"
        bx, by, bw, bh = 22, 48, 596, 414
        b.fill_rect(bx, by, bw, bh, UI_PANEL_BG, 248)
        b.rect_outline(bx, by, bw, bh, UI_CYAN)
        b.rect_outline(bx + 2, by + 2, bw - 4, bh - 4, UI_TOP_BORDER)
        b.draw_ui_text("ARMARIO — CUARTO 204", bx + 18, by + 10, UI_ACCENT, size="lg", shadow=UI_BLACK)
        b.fill_rect(bx + 14, by + 34, bw - 28, 2, UI_TOP_BORDER)

        # Panel izquierdo: sprite 2x + busto 1:1 + mini 2x
        lx, ly, lw, lh = bx + 14, by + 44, 228, 328
        b.fill_rect(lx, ly, lw, lh, (18, 24, 38))
        b.rect_outline(lx, ly, lw, lh, UI_TOP_BORDER)

        sp_x, sp_y = lx + 14, ly + 14
        b.fill_rect(sp_x + 2, sp_y + 138, 76, 10, (42, 58, 86))
        b.rect_outline(sp_x + 2, sp_y + 138, 76, 10, UI_CYAN)
        if self.wardrobe_preview_tex is not None:
            pw_s, ph_s = self._tex_size(self.wardrobe_preview_tex)
            b.blit_texture(self.wardrobe_preview_tex, sp_x + (80 - pw_s) // 2, sp_y + max(0, (144 - ph_s) // 2))

        bu_x, bu_y = lx + 112, ly + 14
        b.fill_rect(bu_x - 2, bu_y - 2, 100, 116, (30, 40, 58))
        b.rect_outline(bu_x - 2, bu_y - 2, 100, 116, UI_CYAN)
        if self._player_bust_tex is not None:
            b.blit_texture(self._player_bust_tex, bu_x, bu_y)

        b.fill_rect(bu_x - 2, bu_y + 120, 100, 34, (24, 32, 48))
        b.rect_outline(bu_x - 2, bu_y + 120, 100, 34, (68, 86, 114))
        if self._player_mini_2x_tex is not None:
            b.blit_texture(self._player_mini_2x_tex, bu_x + 8, bu_y + 123)
        b.draw_ui_text("MINI", bu_x + 42, bu_y + 124, UI_MUTED, size="sm")
        b.draw_ui_text("MAPA", bu_x + 42, bu_y + 138, UI_CYAN, size="sm")

        f_lbl = f"Vista: {DIRECTIONS_8[self.wardrobe_facing_idx]}"
        b.draw_ui_text(f_lbl, lx + (lw - ui_text_width(f_lbl, "sm")) // 2, ly + 186, UI_CYAN, size="sm")
        hs_lbl = f"Peinado: {PLAYER_HAIR_STYLES[self.player_hair_style_idx][1]}"
        b.draw_ui_text(hs_lbl, lx + (lw - ui_text_width(hs_lbl, "sm")) // 2, ly + 206, UI_WHITE, size="sm")
        acc_lbl = f"Accesorio: {PLAYER_ACCESSORIES[self.player_accessory_idx][1]}"
        b.draw_ui_text(acc_lbl, lx + (lw - ui_text_width(acc_lbl, "sm")) // 2, ly + 224, UI_WHITE, size="sm")

        bonus_used = int(self.flags.get("daily_uses", {}).get(f"{self.day_index}:wardrobe_style", 0)) >= 1
        b_txt = "Bono facha ya usado hoy" if bonus_used else "1.er cambio hoy: +1 CAR"
        b_col = UI_MUTED if bonus_used else UI_GREEN
        b.fill_rect(lx + 12, ly + 258, lw - 24, 30, (24, 32, 48))
        b.rect_outline(lx + 12, ly + 258, lw - 24, 30, b_col)
        b.draw_ui_text(b_txt, lx + (lw - ui_text_width(b_txt, "sm")) // 2, ly + 266, b_col, size="sm")
        tab_hint = "[C] Cambiar pestaña" if is_pc else "[X] Cambiar pestaña"
        b.draw_ui_text(tab_hint, lx + (lw - ui_text_width(tab_hint, "sm")) // 2, ly + 298, UI_MUTED, size="sm")

        # Panel derecho: 2 pestañas (CONJUNTOS | DETALLES)
        rx, ry, rw = lx + lw + 14, ly, bw - lw - 42
        tab_w = (rw - 8) // 2
        for ti, tlbl in enumerate(("CONJUNTOS", "DETALLES")):
            tx = rx + ti * (tab_w + 8)
            active_t = self.wardrobe_tab == ti
            b.fill_rect(tx, ry, tab_w, 28, HUD_ORANGE_MID if active_t else (24, 32, 48))
            b.rect_outline(tx, ry, tab_w, 28, UI_ACCENT if active_t else (60, 74, 96))
            b.draw_ui_text(
                tlbl,
                tx + (tab_w - ui_text_width(tlbl, "md")) // 2,
                ry + 6,
                UI_WHITE if active_t else UI_MUTED,
                size="md",
                shadow=UI_BLACK if active_t else None,
            )

        cy = ry + 36
        if self.wardrobe_tab == 0:
            is_m = self.player_gender == "mujer"
            for idx, of in enumerate(PLAYER_OUTFITS):
                sel = idx == self.wardrobe_cursor
                sw_top = (222, 93, 58) if (is_m and idx == 0) else tuple(of["shirt_color"])
                b.fill_rect(rx, cy, rw, 42, UI_PANEL_ALT if sel else (20, 26, 38))
                b.rect_outline(rx, cy, rw, 42, UI_ACCENT if sel else (58, 72, 94))
                b.fill_rect(rx + 10, cy + 11, 18, 20, sw_top)
                b.fill_rect(rx + 19, cy + 11, 9, 20, tuple(of["accent_color"]))
                b.rect_outline(rx + 10, cy + 11, 18, 20, UI_WHITE)
                b.draw_ui_text(of["name"], rx + 36, cy + 5, UI_ACCENT if sel else UI_WHITE, size="md", max_x=rx + rw - 8)
                b.draw_ui_text(of["desc"], rx + 36, cy + 23, UI_MUTED, size="sm", max_x=rx + rw - 8)
                cy += 48
        else:
            is_m = self.player_gender == "mujer"
            of_meta = PLAYER_OUTFITS[self.player_outfit_idx]
            top_lbl, top_rgb = PLAYER_TOP_COLORS[self.player_top_color_idx]
            bot_lbl, bot_rgb = PLAYER_BOTTOM_COLORS[self.player_bottom_color_idx]
            if self.player_top_color_idx == 0:
                top_rgb = (222, 93, 58) if (is_m and self.player_outfit_idx == 0) else tuple(of_meta["shirt_color"])
            if self.player_bottom_color_idx == 0:
                bot_rgb = (94, 91, 140) if (is_m and self.player_outfit_idx == 0) else tuple(of_meta["pants_color"])
            det_rows: list[tuple[str, str, tuple[int, int, int] | None]] = [
                ("PEINADO", PLAYER_HAIR_STYLES[self.player_hair_style_idx][1], None),
                ("COLOR PELO", PLAYER_HAIR_COLORS[self.player_hair_color_idx][0], PLAYER_HAIR_COLORS[self.player_hair_color_idx][1]),
                ("CHAMARRA", top_lbl, top_rgb),
                ("PANT/FALDA", bot_lbl, bot_rgb),
                ("ACCESORIO", PLAYER_ACCESSORIES[self.player_accessory_idx][1], None),
            ]
            for idx, (lbl, val, swatch) in enumerate(det_rows):
                sel = idx == self.wardrobe_detail_cursor
                b.fill_rect(rx, cy, rw, 44, UI_PANEL_ALT if sel else (20, 26, 38))
                b.rect_outline(rx, cy, rw, 44, UI_ACCENT if sel else (58, 72, 94))
                b.draw_ui_text(lbl, rx + 12, cy + 14, UI_ACCENT if sel else UI_MUTED, size="sm")
                val_x = rx + 114
                if swatch is not None:
                    b.fill_rect(val_x, cy + 14, 16, 16, swatch)
                    b.rect_outline(val_x, cy + 14, 16, 16, UI_WHITE)
                    val_x += 24
                txt_v = f"< {val} >" if sel else val
                b.draw_ui_text(txt_v, val_x, cy + 13, UI_WHITE if sel else UI_CYAN, size="md", max_x=rx + rw - 10)
                cy += 52

        hint = (
            "[ARR/ABJ] Elegir   [IZQ/DER] Cambiar/Rotar   [C] Pestaña   [Z] Usar   [X] Cancelar"
            if is_pc
            else "[ARR/ABJ] Elegir   [IZQ/DER] Cambiar/Rotar   [X] Pestaña   [A] Usar   [B] Cancelar"
        )
        b.draw_ui_text(hint, bx + (bw - ui_text_width(hint, "sm")) // 2, by + bh - 26, UI_MUTED, size="sm")

    def _render_event_dialogue_panel(
        self,
        speaker_id: str | None,
        speaker_name: str,
        speaker_tribe: str | None,
        text: str,
        hint: str,
        hint_color: tuple[int, int, int],
        title_badge: str | None = None,
    ) -> None:
        b = self.backend
        bx, by, bw, bh = 12, 312, 616, 156
        b.fill_rect(bx, by, bw, bh, UI_PANEL_BG, 244)
        b.rect_outline(bx, by, bw, bh, UI_ACCENT)
        b.rect_outline(bx + 2, by + 2, bw - 4, bh - 4, UI_TOP_BORDER)

        bust_tex, pw, ph = self._get_bust_texture(speaker_id)
        if bust_tex is not None:
            # Marco del busto a la izquierda
            frame_w = max(72, pw + 8)
            frame_h = max(72, ph + 8)
            fx = bx + 12
            fy = by + (bh - frame_h) // 2
            b.fill_rect(fx, fy, frame_w, frame_h, (20, 28, 42), 255)
            b.rect_outline(fx, fy, frame_w, frame_h, UI_TOP_BORDER)
            b.blit_texture(bust_tex, fx + (frame_w - pw) // 2, fy + (frame_h - ph) // 2)
            tx = fx + frame_w + 14
        else:
            tx = bx + 18

        name_col = self._tribe_color(speaker_tribe) if speaker_tribe else UI_ACCENT
        header = speaker_name if not speaker_tribe else f"{speaker_name} ({speaker_tribe})"
        b.draw_ui_text(header, tx, by + 12, name_col, size="lg", max_x=bx + bw - 18)
        if title_badge:
            tb_w = ui_text_width(title_badge, "sm")
            b.draw_ui_text(title_badge, bx + bw - 16 - tb_w, by + 14, UI_MUTED, size="sm")

        ty = by + 40
        wrap_w = bw - (tx - bx) - 18
        for ln in ui_wrap_text(text, wrap_w, size="md")[:4]:
            b.draw_ui_text(ln, tx, ty, UI_WHITE, size="md", max_x=bx + bw - 16)
            ty += 20

        b.draw_ui_text(hint, bx + bw - 16 - ui_text_width(hint, "sm"), by + bh - 24, hint_color, size="sm")

    def _render_event_overlay(self) -> None:
        ev = self.active_event
        if not ev:
            return
        b = self.backend
        is_pc = getattr(self.backend, "input_profile", "tekko") == "pc"

        if self.event_stage == "choreo":
            # Barra discreta inferior tipo cinemática dejando visible la escena isométrica
            b.fill_rect(0, SCREEN_H - 34, SCREEN_W, 34, (10, 14, 22), 220)
            b.fill_rect(0, SCREEN_H - 34, SCREEN_W, 2, UI_ACCENT)
            b.draw_ui_text(str(ev.get("title", "EVENTO")), 14, SCREEN_H - 25, UI_ACCENT, size="sm", max_x=470)
            skip_lbl = "[Z] Avanzar" if is_pc else "[A] Avanzar"
            b.draw_ui_text(skip_lbl, SCREEN_W - 14 - ui_text_width(skip_lbl, "sm"), SCREEN_H - 25, UI_MUTED, size="sm")
            return

        if self.event_stage == "dialogue":
            lines = ev.get("dialogue_lines", [])
            if 0 <= self.event_dialogue_idx < len(lines):
                ln = lines[self.event_dialogue_idx]
                is_closing = bool(ev.get("transition_to_ending"))
                is_last_line = self.event_dialogue_idx == len(lines) - 1
                if is_closing and is_last_line:
                    hint = "[Z] Ver Resumen" if is_pc else "[A] Ver Resumen"
                    hint_color = UI_GREEN
                elif not ev.get("choices"):
                    hint = "[Z] Siguiente" if is_pc else "[A] Siguiente"
                    hint_color = UI_ACCENT
                else:
                    hint = "[Z] Continuar" if is_pc else "[A] Continuar"
                    hint_color = UI_ACCENT
                badge = (
                    f"CIERRE CAP. 1  {self.event_dialogue_idx + 1}/{len(lines)}"
                    if is_closing
                    else f"{self.event_dialogue_idx + 1}/{len(lines)}"
                )
                self._render_event_dialogue_panel(
                    speaker_id=ln.get("speaker"),
                    speaker_name=str(ln.get("name", "")),
                    speaker_tribe=ln.get("tribe"),
                    text=str(ln.get("text", "")),
                    hint=hint,
                    hint_color=hint_color,
                    title_badge=badge,
                )
            return

        if self.event_stage == "choices":
            bx, by, bw, bh = 22, 218, 596, 248
            b.fill_rect(bx, by, bw, bh, UI_PANEL_BG, 244)
            b.rect_outline(bx, by, bw, bh, UI_ACCENT)
            b.rect_outline(bx + 2, by + 2, bw - 4, bh - 4, UI_CYAN)
            b.draw_ui_text(str(ev["title"]), bx + 16, by + 10, UI_ACCENT, size="lg", max_x=bx + bw - 16)
            b.fill_rect(bx + 12, by + 34, bw - 24, 2, UI_TOP_BORDER)
            ty = by + 42
            for ln in ui_wrap_text(str(ev["desc"]), bw - 32, size="md")[:2]:
                b.draw_ui_text(ln, bx + 16, ty, UI_WHITE, size="md", max_x=bx + bw - 16)
                ty += 18
            cy = by + 88
            for idx, ch in enumerate(ev["choices"]):
                sel = idx == self.event_cursor
                b.fill_rect(bx + 16, cy, bw - 32, 38, UI_PANEL_ALT if sel else (20, 26, 38))
                b.rect_outline(bx + 16, cy, bw - 32, 38, UI_ACCENT if sel else (60, 76, 98))
                prefix = "▸ " if sel else "  "
                b.draw_ui_text(prefix + str(ch["text"]), bx + 26, cy + 10, UI_ACCENT if sel else UI_WHITE, size="md", max_x=bx + bw - 24)
                cy += 44
            hint = "[ARR/ABJ] Elegir   [Z] Confirmar" if is_pc else "[ARR/ABJ] Elegir   [A] Confirmar"
            b.draw_ui_text(hint, bx + bw - 16 - ui_text_width(hint, "sm"), by + bh - 22, UI_MUTED, size="sm")
            return

        # Etapa "reply" (reacción / remate con busto del personaje que responde)
        ch = ev.get("_reply_choice") or {}
        hint = "[Z] Continuar" if is_pc else "[A] Continuar"
        self._render_event_dialogue_panel(
            speaker_id=ch.get("reply_speaker"),
            speaker_name=str(ch.get("reply_name") or ev.get("title", "EVENTO")),
            speaker_tribe=ch.get("reply_tribe"),
            text=self.event_reply,
            hint=hint,
            hint_color=UI_GREEN,
        )

    def _render_ending_overlay(self) -> None:
        b = self.backend
        is_pc = getattr(self.backend, "input_profile", "tekko") == "pc"
        ending = self.current_ending or ENDINGS_META["final5_reprobado"]
        if self.ending_show_teaser:
            bx, by, bw, bh = 28, 36, 584, 408
            b.fill_rect(bx, by, bw, bh, UI_PANEL_BG, 250)
            b.rect_outline(bx, by, bw, bh, UI_CYAN)
            b.rect_outline(bx + 2, by + 2, bw - 4, bh - 4, UI_ACCENT)
            b.draw_ui_text("ADELANTO — CAPÍTULO 2: LA CLASE SOMNÍFERA", bx + 22, by + 18, UI_ACCENT, size="lg")
            b.fill_rect(bx + 18, by + 44, bw - 36, 2, UI_TOP_BORDER)
            teaser_body = (
                "¡Sobreviviste al primer obstáculo del Prof. Salgado! "
                "Tu progreso heredable (dinero, atributos, ropa, mejoras del Cuarto 204 y tribus) "
                "ya quedó guardado en esta ranura.\n\n"
                "Próximamente en Capítulo 2:\n"
                "- Salón de Clases con materias estilo Crazy Campus.\n"
                "- Debut de Max Herrera y Annie Delgado (Mejores Amigos).\n"
                "- Nuevas zonas y tribus: Frikis, Emos y Fiesteros."
            )
            ty = by + 62
            for ln in ui_wrap_text(teaser_body, bw - 48, size="md")[:11]:
                if ln:
                    b.draw_ui_text(ln, bx + 24, ty, UI_WHITE, size="md", max_x=bx + bw - 24)
                ty += 19
            b.fill_rect(bx + 22, by + 292, bw - 44, 52, (20, 32, 46))
            b.rect_outline(bx + 22, by + 292, bw - 44, 52, UI_GREEN)
            bonus_txt = f"BONO HEREDADO: {ending.get('carryover_bonus', '')}"
            b.draw_ui_text(bonus_txt, bx + 32, by + 308, UI_GREEN, size="md", max_x=bx + bw - 32)
            t_lbl = "[Z] Volver al Título" if is_pc else "[A] Volver al Título"
            back_lbl = "[V] Ver Final" if is_pc else "[Y] Ver Final"
            b.draw_ui_text(t_lbl, bx + 24, by + bh - 30, UI_ACCENT, size="md")
            b.draw_ui_text(back_lbl, bx + bw - 24 - ui_text_width(back_lbl, "md"), by + bh - 30, UI_CYAN, size="md")
            return
        col = tuple(ending["color"])
        bx, by, bw, bh = 16, 18, 608, 444
        b.fill_rect(bx, by, bw, bh, UI_PANEL_BG, 248)
        b.rect_outline(bx, by, bw, bh, col)
        b.rect_outline(bx + 2, by + 2, bw - 4, bh - 4, UI_TOP_BORDER)

        b.draw_ui_text(str(ending["title"]), bx + 20, by + 14, col, size="lg", max_x=bx + bw - 20, shadow=UI_BLACK)
        b.draw_ui_text(str(ending["subtitle"]), bx + 20, by + 37, UI_WHITE, size="md", max_x=bx + bw - 20)
        b.fill_rect(bx + 14, by + 58, bw - 28, 2, UI_TOP_BORDER)

        # Medalla desbloqueada
        b.fill_rect(bx + 20, by + 66, bw - 40, 32, UI_PANEL_ALT)
        b.rect_outline(bx + 20, by + 66, bw - 40, 32, UI_ACCENT)
        medal_txt = f"MEDALLA: {str(ending['medal']).upper()}"
        b.draw_ui_text(medal_txt, bx + 32, by + 73, UI_ACCENT, size="lg", max_x=bx + bw - 28)

        # Epílogo narrativo nítido (hasta 4 líneas)
        ty = by + 108
        for line in ui_wrap_text(str(ending.get("custom_note") or ending["description"]), bw - 44, size="md")[:4]:
            b.draw_ui_text(line, bx + 22, ty, UI_WHITE, size="md", max_x=bx + bw - 22)
            ty += 18

        # Resumen de partida
        b.fill_rect(bx + 20, by + 190, bw - 40, 108, (18, 24, 36))
        b.rect_outline(bx + 20, by + 190, bw - 40, 108, UI_TOP_BORDER)
        b.draw_ui_text("RESUMEN CAPÍTULO 1", bx + 32, by + 198, UI_CYAN, size="lg")
        b.draw_ui_text(f"Día/Hora: {self.format_clock()}", bx + 32, by + 224, UI_WHITE, size="md")
        b.draw_ui_text(f"Tarea: {self.stats['homework']}%", bx + 330, by + 224, UI_GREEN if self.stats["homework"] >= 100 else UI_WHITE, size="md")
        b.draw_ui_text(f"Dinero: ${self.stats['money']}", bx + 32, by + 247, UI_ACCENT, size="md")
        faints = self.flags.get("faints_count", 0)
        b.draw_ui_text(f"Desmayos: {faints}", bx + 330, by + 247, UI_RED if faints > 0 else UI_MUTED, size="md")
        best_name, best_aff = self._best_friend_summary()
        top_tribe, _ = self._top_tribe_summary()
        b.draw_ui_text(f"Mejor amigo: {best_name} ({best_aff}%)", bx + 32, by + 270, UI_PINK, size="md", max_x=bx + 320)
        b.draw_ui_text(f"Tribu: {top_tribe}", bx + 330, by + 270, UI_CYAN, size="md", max_x=bx + bw - 28)

        # Contador y 5 cajitas de finales exclusivos de esta ranura
        unlocked = list(self.slot_endings_unlocked)
        b.draw_ui_text(f"FINALES RANURA {self.active_slot}: {len(unlocked)}/5", bx + 20, by + 310, UI_ACCENT, size="lg")
        box_x = bx + 21
        for idx, (eid, emeta) in enumerate(ENDINGS_META.items(), start=1):
            is_un = eid in unlocked
            ec = tuple(emeta["color"])
            b.fill_rect(box_x, by + 338, 106, 46, UI_PANEL_ALT if is_un else (14, 18, 26))
            b.rect_outline(box_x, by + 338, 106, 46, ec if is_un else (64, 74, 92))
            tag = f"F{idx}: OK" if is_un else f"F{idx}: --"
            short_lbl = str(emeta["title"]).split(": ", 1)[-1].split(" ")[0]
            if is_un:
                b.draw_ui_text(tag, box_x + (106 - ui_text_width(tag, "md")) // 2, by + 344, ec, size="md")
                b.draw_ui_text(short_lbl, box_x + (106 - ui_text_width(short_lbl, "sm")) // 2, by + 365, UI_WHITE, size="sm")
            else:
                b.draw_ui_text(tag, box_x + (106 - ui_text_width(tag, "md")) // 2, by + 353, UI_MUTED, size="md")
            box_x += 115

        t_lbl = "[Z] Adelanto Cap. 2" if is_pc else "[A] Adelanto Cap. 2"
        new_lbl = "[C] Nueva partida" if is_pc else "[X] Nueva partida"
        b.draw_ui_text(t_lbl, bx + 22, by + bh - 28, UI_ACCENT, size="md")
        b_txt = str(ending.get("carryover_bonus", ""))
        if b_txt:
            b.draw_ui_text(b_txt, bx + (bw - ui_text_width(b_txt, "sm")) // 2, by + bh - 26, UI_GREEN, size="sm", max_x=bx + bw - 165)
        b.draw_ui_text(new_lbl, bx + bw - 22 - ui_text_width(new_lbl, "md"), by + bh - 28, UI_CYAN, size="md")

    def _render_title_overlay(self) -> None:
        b = self.backend
        is_pc = getattr(self.backend, "input_profile", "tekko") == "pc"
        # Velo suave sobre el dormitorio en vivo para mejorar contraste sin ocultarlo
        b.fill_rect(0, 0, SCREEN_W, SCREEN_H, (10, 14, 24), 100)

        # Panel superior nativo 1:1 con logotipo varsity de alta nitidez
        px, py, pw, ph = 42, 22, 556, 152
        b.fill_rect(px, py, pw, ph, (18, 24, 38), 232)
        b.rect_outline(px, py, pw, ph, UI_ACCENT)
        b.rect_outline(px + 2, py + 2, pw - 4, ph - 4, UI_TOP_BORDER)
        b.fill_rect(px + 1, py + ph - 3, pw - 2, 2, UI_CYAN)

        if self._title_logo_tex is not None:
            lw, _ = self._title_logo_size
            b.blit_texture(self._title_logo_tex, (SCREEN_W - lw) // 2, 34)

        sub = "CAPÍTULO 1  ·  LA TAREA IMPOSIBLE"
        b.draw_ui_text(sub, (SCREEN_W - ui_text_width(sub, "md")) // 2, 122, UI_WHITE, size="md", shadow=UI_BLACK)
        sub2 = "Sobrevive al campus de Lunes a Miércoles 18:00"
        b.draw_ui_text(sub2, (SCREEN_W - ui_text_width(sub2, "sm")) // 2, 145, UI_CYAN, size="sm", shadow=UI_BLACK)

        opts = self._title_options()
        self.title_cursor = max(0, min(len(opts) - 1, self.title_cursor))
        bw = 336
        bh = 24 + len(opts) * 44
        bx = (SCREEN_W - bw) // 2
        by = 236 if len(opts) >= 4 else 258
        b.fill_rect(bx, by, bw, bh, (18, 24, 38), 240)
        b.rect_outline(bx, by, bw, bh, UI_ACCENT)
        b.rect_outline(bx + 2, by + 2, bw - 4, bh - 4, UI_TOP_BORDER)
        cy = by + 14
        for i, label in enumerate(opts):
            sel = i == self.title_cursor
            b.fill_rect(bx + 16, cy, bw - 32, 38, UI_PANEL_ALT if sel else (22, 29, 44))
            if sel:
                b.rect_outline(bx + 16, cy, bw - 32, 38, UI_ACCENT)
                b.fill_rect(bx + 17, cy + 1, 4, 36, UI_ACCENT)
            txt = ("▸ " if sel else "  ") + label
            b.draw_ui_text(txt, bx + 30, cy + 9, UI_ACCENT if sel else UI_WHITE, size="lg", shadow=UI_BLACK)
            cy += 44

        # Barra discreta de controles al pie
        hint = (
            "[Z] Elegir   •   [V] Controles   •   [X] Salir"
            if is_pc
            else "[A] Elegir   •   [Y] Controles   •   [B] Salir"
        )
        hw = ui_text_width(hint, "sm") + 28
        hx = (SCREEN_W - hw) // 2
        hy = 446
        b.fill_rect(hx, hy, hw, 24, (14, 18, 28), 220)
        b.rect_outline(hx, hy, hw, 24, UI_TOP_BORDER)
        b.draw_ui_text(hint, hx + 14, hy + 5, UI_MUTED, size="sm")
