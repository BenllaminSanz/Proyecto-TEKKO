"""Renderizado isometrico del mundo, HUD, prompts, dialogos, alertas y toasts."""
from __future__ import annotations

import math
from typing import Any

from .art_surface import grid_to_iso
from .constants import (
    BUBBLE_BG,
    BUBBLE_BORDER,
    DAYS,
    DEADLINE_DAY,
    DEADLINE_MINUTES,
    HUD_ORANGE_BOT,
    HUD_ORANGE_DARK,
    HUD_ORANGE_MID,
    HUD_ORANGE_TOP,
    PDA_INK,
    PLAYER_HALF,
    SCREEN_H,
    SCREEN_W,
    UI_ACCENT,
    UI_CYAN,
    UI_GREEN,
    UI_MUTED,
    UI_ORANGE,
    UI_PANEL_ALT,
    UI_PANEL_BG,
    UI_RED,
    UI_TOP_BG,
    UI_TOP_BORDER,
    UI_WHITE,
    RenderBackend,
    _LCD_SEGMENTS,
)
from .font import text_width, wrap_text
from .ui_font import ui_line_height, ui_text_width, ui_wrap_text


class RenderWorldMixin:
    """Mixin de SlackerUGame: Renderizado isometrico del mundo, HUD, prompts, dialogos, alertas y toasts."""

    @staticmethod
    def _sort_iso_drawables(
        items: list[tuple[tuple[float, float, float, float], Any, int, int]]
    ) -> list[tuple[tuple[float, float, float, float], Any, int, int]]:
        """Ordenamiento topologico isométrico exacto por huella AABB (evita solapes con muebles largos)."""
        n = len(items)
        if n <= 1:
            return items
        # A debe dibujarse ANTES que B si A está detrás de B en X o en Y sin sobreponerse delante
        adj: list[list[int]] = [[] for _ in range(n)]
        indeg = [0] * n
        eps = 1e-4
        for i in range(n):
            ax0, ay0, ax1, ay1 = items[i][0]
            for j in range(n):
                if i == j:
                    continue
                bx0, by0, bx1, by1 = items[j][0]
                a_behind_b = (ax1 <= bx0 + eps or ay1 <= by0 + eps)
                b_behind_a = (bx1 <= ax0 + eps or by1 <= ay0 + eps)
                if a_behind_b and not b_behind_a:
                    adj[i].append(j)
                    indeg[j] += 1

        def center_key(idx: int) -> tuple[float, float]:
            b = items[idx][0]
            return ((b[0] + b[2]) * 0.5 + (b[1] + b[3]) * 0.5, (b[0] + b[2]) * 0.5)

        ready = sorted([i for i in range(n) if indeg[i] == 0], key=center_key)
        order: list[int] = []
        while ready:
            u = ready.pop(0)
            order.append(u)
            for v in adj[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    ready.append(v)
            ready.sort(key=center_key)

        if len(order) < n:
            seen = set(order)
            rest = sorted([i for i in range(n) if i not in seen], key=center_key)
            order.extend(rest)
        return [items[i] for i in order]

    def render(self) -> None:
        b = self.backend
        if self.mode == "minigame_barista":
            self._render_barista()
            b.present()
            return

        room_tex, ox, oy, room_w, room_h = self._get_room_visual(self.room_id)
        cam_x, cam_y = self._compute_camera(room_w, room_h, ox, oy)
        b.blit_texture(room_tex, -cam_x, -cam_y)
        draw_ox = ox - cam_x
        draw_oy = oy - cam_y

        # Lista de dibujables ordenados topológicamente por huella AABB
        drawables: list[tuple[tuple[float, float, float, float], Any, int, int]] = []
        room = self.rooms[self.room_id]

        for furn in room.get("furniture", []):
            if not self._is_furniture_active(furn):
                continue
            tex, ax, ay = self._get_furniture_tex(
                self._effective_furniture_kind(furn),
                bool(furn.get("flip_x", False)),
            )
            sx, sy = grid_to_iso(float(furn["x"]), float(furn["y"]), draw_ox, draw_oy)
            drawables.append((self._furniture_aabb(furn), tex, sx - ax, sy - ay))

        # Perrito del martes en la Explanada / Patio (animado en SE/SW)
        if self._is_tuesday_dog_visible():
            dframes = self._dog_frames.get(self.dog_facing) or self._dog_frames.get("SE")
            if dframes:
                dtex, dax, day = dframes[self.dog_anim_frame % len(dframes)]
            elif "dog" in self._furn_cache:
                dtex, dax, day = self._furn_cache["dog"]
            else:
                dtex = None
            if dtex is not None:
                dsx, dsy = grid_to_iso(self.dog_x, self.dog_y, draw_ox, draw_oy)
                drawables.append((self._dog_aabb(), dtex, dsx - dax, dsy - day))

        # NPCs de la sala actual (con soporte de caminata dinámica durante cinemáticas)
        for npc in self.npcs.values():
            if npc["room"] != self.room_id:
                continue
            npc_frame = int(self.npc_walk_frames.get(npc["id"], 0))
            tex = self._get_char_texture(npc["id"], str(npc.get("facing", "SE")), npc_frame)
            nax, nay = self._char_anchors.get(npc["id"], (19, 58))
            sx, sy = grid_to_iso(float(npc["x"]), float(npc["y"]), draw_ox, draw_oy)
            drawables.append((self._npc_aabb(npc), tex, sx - nax, sy - nay))

        # Jugador
        p_tex = self._get_char_texture("player", self.facing, self.walk_frame)
        pax, pay = self._char_anchors.get("player", (20, 68))
        psx, psy = grid_to_iso(self.px, self.py, draw_ox, draw_oy)
        pbox = (self.px - PLAYER_HALF, self.py - PLAYER_HALF, self.px + PLAYER_HALF, self.py + PLAYER_HALF)
        drawables.append((pbox, p_tex, psx - pax, psy - pay))

        for _, tex, dx, dy in self._sort_iso_drawables(drawables):
            b.blit_texture(tex, dx, dy)

        # Nubecita verde estilo Los Sims cuando higiene llega a 0
        if self.stats.get("hygiene", 100) <= 0:
            bob = int(math.sin(self.elapsed * 4.0) * 2)
            for cx_o, cy_o, sz in ((-8, -64, 5), (0, -68 + bob, 6), (8, -63, 4), (-2, -73 - bob, 4)):
                b.fill_rect(psx + cx_o, psy + cy_o, sz, sz, (112, 206, 78), 210)

        # Etiquetas de puertas discretas + globo Habbo sobre NPC
        self._render_world_overlays(draw_ox, draw_oy)

        # HUD superior (oculto en titulo, final, ranuras, controles y creador)
        show_hud = self.mode not in ("title", "ending", "slots", "controls", "char_create")
        if show_hud:
            self._render_hud()

        # Capas según modo
        if self.mode == "title":
            self._render_title_overlay()
        elif self.mode == "play":
            self._render_interact_prompt()
        elif self.mode == "dialogue":
            self._render_dialogue_box()
        elif self.mode == "message":
            self._render_message_box()
        elif self.mode == "sleep_menu":
            self._render_sleep_menu()
        elif self.mode == "confirm_submit":
            self._render_confirm_submit()
        elif self.mode == "phone":
            self._render_phone_overlay()
        elif self.mode == "fridge":
            self._render_fridge_overlay()
        elif self.mode == "shop":
            self._render_shop_overlay()
        elif self.mode == "controls":
            self._render_controls_overlay()
        elif self.mode == "pause":
            self._render_pause_overlay()
        elif self.mode == "slots":
            self._render_slots_overlay()
        elif self.mode == "char_create":
            self._render_char_create_overlay()
        elif self.mode == "wardrobe":
            self._render_wardrobe_overlay()
        elif self.mode == "event":
            self._render_event_overlay()
        elif self.mode == "ending":
            self._render_ending_overlay()

        if self.mode in ("play", "dialogue", "message", "sleep_menu"):
            self._render_critical_alerts()
            self._render_stat_popups()
            self._render_toasts()
        elif self.mode == "event":
            self._render_stat_popups()

        b.present()

    def _draw_emote_bubble(self, sx: int, sy: int, symbol: str) -> None:
        """Dibuja un gesto/icono flotante estilo pixel-art/UI sobre un personaje en cinemática."""
        b = self.backend
        bob = int(math.sin(self.elapsed * 6.0) * 2)
        sym = str(symbol)
        bw = 30 if sym == "..." else 24
        bh = 22
        bx = max(8, min(SCREEN_W - bw - 8, sx - bw // 2))
        by = max(56, sy - bh + bob)
        border_col = BUBBLE_BORDER
        if sym == "heart":
            border_col = (218, 66, 128)
        elif sym == "!":
            border_col = UI_ORANGE
        elif sym == "?":
            border_col = UI_CYAN
        elif sym == "star":
            border_col = UI_ACCENT
        b.fill_rect(bx, by, bw, bh, BUBBLE_BG, 248)
        b.rect_outline(bx, by, bw, bh, border_col)
        # Piquito inferior
        tip_x = max(bx + 6, min(bx + bw - 8, sx))
        b.fill_rect(tip_x - 2, by + bh, 5, 3, BUBBLE_BG, 248)
        b.fill_rect(tip_x - 1, by + bh + 3, 3, 2, border_col, 248)
        if sym == "heart":
            htex = self._ui_icon_cache.get("heart_full")
            if htex is not None:
                hw, hh = self._ui_icon_sizes.get("heart_full", (12, 12))
                b.blit_texture(htex, bx + (bw - hw) // 2, by + (bh - hh) // 2)
            else:
                # Corazón pixel-art compacto de respaldo
                cx, cy = bx + bw // 2, by + bh // 2
                col = (224, 58, 118)
                b.fill_rect(cx - 4, cy - 3, 3, 3, col)
                b.fill_rect(cx + 1, cy - 3, 3, 3, col)
                b.fill_rect(cx - 5, cy - 1, 10, 3, col)
                b.fill_rect(cx - 3, cy + 2, 6, 2, col)
                b.fill_rect(cx - 1, cy + 4, 2, 2, col)
        elif sym == "star":
            # Estrella pixel-art dorada limpia
            cx, cy = bx + bw // 2, by + bh // 2
            col = (232, 168, 22)
            hi = (255, 228, 110)
            b.fill_rect(cx - 1, cy - 5, 2, 10, col)
            b.fill_rect(cx - 5, cy - 1, 10, 2, col)
            b.fill_rect(cx - 3, cy - 3, 6, 6, col)
            b.fill_rect(cx - 1, cy - 2, 2, 4, hi)
            b.fill_rect(cx - 2, cy - 1, 4, 2, hi)
        else:
            tcol = border_col if sym in ("!", "?") else BUBBLE_BORDER
            tw = text_width(sym, 2)
            b.draw_text(sym, bx + (bw - tw) // 2, by + 4, tcol, 2)

    def _render_world_overlays(self, ox: int, oy: int) -> None:
        b = self.backend
        # Globos ambientales (barks) sobre NPCs en sala (sin nombres flotantes fijos)
        if self.mode == "play" and self.active_bark_npc and self.active_bark_ttl > 0:
            npc = self.npcs.get(self.active_bark_npc)
            if npc is not None and npc["room"] == self.room_id:
                sx, sy = grid_to_iso(float(npc["x"]), float(npc["y"]), ox, oy)
                msg = self.active_bark_text
                lines = wrap_text(msg, 360, scale=2)[:2]
                bw = max((text_width(ln, 2) for ln in lines), default=0) + 16
                bh = 24 if len(lines) <= 1 else 42
                bx = max(8, min(SCREEN_W - bw - 8, sx - bw // 2))
                by = max(58, sy - 76 - bh)
                b.fill_rect(bx, by, bw, bh, BUBBLE_BG, 245)
                b.rect_outline(bx, by, bw, bh, BUBBLE_BORDER)
                # Piquito inferior del globo Habbo
                px_tip = max(bx + 8, min(bx + bw - 10, sx))
                b.fill_rect(px_tip - 2, by + bh, 5, 3, BUBBLE_BG, 245)
                b.fill_rect(px_tip - 1, by + bh + 3, 3, 2, BUBBLE_BORDER, 245)
                ly = by + 5
                for ln in lines:
                    b.draw_text(ln, bx + 8, ly, BUBBLE_BORDER, 2, bx + bw - 4)
                    ly += 18

        # Gestos/iconos flotantes de cinemática sobre personajes
        if self.event_emotes:
            for actor_id, em in self.event_emotes.items():
                if float(em.get("ttl", 0.0)) <= 0:
                    continue
                if actor_id == "player":
                    ex, ey = grid_to_iso(self.px, self.py, ox, oy)
                    self._draw_emote_bubble(ex, ey - 74, str(em.get("symbol", "!")))
                elif actor_id == "dog" and self._is_tuesday_dog_visible():
                    ex, ey = grid_to_iso(self.dog_x, self.dog_y, ox, oy)
                    self._draw_emote_bubble(ex, ey - 48, str(em.get("symbol", "!")))
                elif actor_id in self.npcs and self.npcs[actor_id]["room"] == self.room_id:
                    anpc = self.npcs[actor_id]
                    ex, ey = grid_to_iso(float(anpc["x"]), float(anpc["y"]), ox, oy)
                    self._draw_emote_bubble(ex, ey - 74, str(em.get("symbol", "!")))

    def _draw_lcd_digit(self, b: RenderBackend, ch: str, x: int, y: int, col: tuple[int, int, int]) -> None:
        seg = _LCD_SEGMENTS.get(ch)
        if not seg:
            return
        # Digito 8x16 nitido tipo LCD 7 segmentos
        if seg[0]:
            b.fill_rect(x + 1, y, 6, 2, col)
        if seg[1]:
            b.fill_rect(x + 6, y + 1, 2, 6, col)
        if seg[2]:
            b.fill_rect(x + 6, y + 9, 2, 6, col)
        if seg[3]:
            b.fill_rect(x + 1, y + 14, 6, 2, col)
        if seg[4]:
            b.fill_rect(x, y + 9, 2, 6, col)
        if seg[5]:
            b.fill_rect(x, y + 1, 2, 6, col)
        if seg[6]:
            b.fill_rect(x + 1, y + 7, 6, 2, col)

    def _draw_lcd_time(self, b: RenderBackend, x: int, y: int, hour: int, minute: int, day_str: str) -> int:
        # Caja LCD negra estilo reloj digital Crazy Campus
        lcd_w = 64
        lcd_h = 26
        b.fill_rect(x, y, lcd_w, lcd_h, (10, 12, 16))
        b.rect_outline(x, y, lcd_w, lcd_h, (48, 36, 16))
        b.fill_rect(x + 1, y + lcd_h - 1, lcd_w - 2, 1, (242, 206, 86))
        col = (248, 224, 96) if self.day_index < DEADLINE_DAY else (255, 168, 72)
        hh = f"{hour:02d}"
        mm = f"{minute:02d}"
        dx = x + 6
        dy = y + 5
        self._draw_lcd_digit(b, hh[0], dx, dy, col)
        self._draw_lcd_digit(b, hh[1], dx + 11, dy, col)
        # Dos puntos LCD
        b.fill_rect(dx + 22, dy + 4, 2, 2, col)
        b.fill_rect(dx + 22, dy + 10, 2, 2, col)
        self._draw_lcd_digit(b, mm[0], dx + 27, dy, col)
        self._draw_lcd_digit(b, mm[1], dx + 38, dy, col)
        # Dia al lado derecho en negro de alto contraste sobre la barra naranja
        day_col = (140, 16, 16) if self.day_index == DEADLINE_DAY else PDA_INK
        b.draw_ui_text(day_str, x + lcd_w + 8, y + 4, day_col, size="lg", shadow=(255, 184, 96))
        return lcd_w + 8 + ui_text_width(day_str, "lg")

    def _draw_hearts(self, b: RenderBackend, x: int, y: int, half_hearts: int, gap: int = 15) -> None:
        score = max(0, min(10, int(half_hearts)))
        for idx in range(5):
            rem = score - idx * 2
            if rem >= 2:
                ic = self._get_ui_icon("heart_full")
            elif rem == 1:
                ic = self._get_ui_icon("heart_half")
            else:
                ic = self._get_ui_icon("heart_empty")
            if ic is not None:
                b.blit_texture(ic, x + idx * gap, y)

    def _draw_stars(self, b: RenderBackend, x: int, y: int, half_stars: int, gap: int = 15) -> None:
        score = max(0, min(10, int(half_stars)))
        for idx in range(5):
            rem = score - idx * 2
            if rem >= 2:
                ic = self._get_ui_icon("star_full")
            elif rem == 1:
                ic = self._get_ui_icon("star_half")
            else:
                ic = self._get_ui_icon("star_empty")
            if ic is not None:
                b.blit_texture(ic, x + idx * gap, y)

    def _render_hud(self) -> None:
        b = self.backend
        # Franja naranja degradada estilo Crazy Campus (42px de alto)
        b.fill_rect(0, 0, SCREEN_W, 4, HUD_ORANGE_TOP)
        b.fill_rect(0, 4, SCREEN_W, 28, HUD_ORANGE_MID)
        b.fill_rect(0, 32, SCREEN_W, 8, HUD_ORANGE_BOT)
        b.fill_rect(0, 40, SCREEN_W, 2, HUD_ORANGE_DARK)

        # Izquierda: icono $ + dinero + pildora de sala actual
        dollar_ic = self._get_ui_icon("hud_dollar")
        if dollar_ic is not None:
            b.blit_texture(dollar_ic, 10, 9)
        money_str = str(self.stats["money"])
        b.draw_ui_text(money_str, 35, 11, PDA_INK, size="lg", max_x=110, shadow=(255, 200, 112))

        room_title = self.rooms[self.room_id]["short_name"].upper()
        pill_x = max(84, 42 + ui_text_width(money_str, "lg") + 10)
        pill_w = min(136, ui_text_width(room_title, "sm") + 18)
        if self.room_flash_ttl > 0:
            b.fill_rect(pill_x, 9, pill_w, 22, (24, 58, 92))
            b.rect_outline(pill_x, 9, pill_w, 22, UI_CYAN)
            b.draw_ui_text(room_title, pill_x + 9, 13, UI_CYAN, size="sm", max_x=pill_x + pill_w - 4)
        else:
            b.fill_rect(pill_x, 9, pill_w, 22, (46, 26, 12), 195)
            b.rect_outline(pill_x, 9, pill_w, 22, (164, 78, 18))
            b.draw_ui_text(room_title, pill_x + 9, 13, (255, 240, 198), size="sm", max_x=pill_x + pill_w - 4)

        # Centro: reloj digital LCD + dia
        hour = max(0, min(23, self.minutes // 60))
        minute = max(0, min(59, self.minutes % 60))
        day_str = DAYS[min(self.day_index, len(DAYS) - 1)]
        total_clock_w = 64 + 8 + ui_text_width(day_str, "lg")
        clock_x = (SCREEN_W - total_clock_w) // 2
        self._draw_lcd_time(b, clock_x, 7, hour, minute, day_str)

        # Derecha: atajo Ayuda + insignia destacada del Telefono con badges de alerta
        is_pc = getattr(self.backend, "input_profile", "tekko") == "pc"
        help_lbl = "[V] Ayuda" if is_pc else "[Y] Ayuda"
        cel_key = "C" if is_pc else "X"

        help_w = ui_text_width(help_lbl, "sm") + 16
        phone_bx = SCREEN_W - 10 - 90
        help_bx = phone_bx - 8 - help_w
        b.fill_rect(help_bx, 9, help_w, 22, (36, 48, 72))
        b.rect_outline(help_bx, 9, help_w, 22, (20, 28, 48))
        b.draw_ui_text(help_lbl, help_bx + 8, 13, UI_WHITE, size="sm")

        # Boton insignia del Telefono (azul/amarillo estilo Crazy Campus)
        low_alert = self._has_low_need_alert()
        unread = self._unread_message_count()
        b.fill_rect(phone_bx, 4, 90, 32, (20, 30, 68))
        b.rect_outline(phone_bx, 4, 90, 32, UI_RED if low_alert else (248, 214, 72))
        b.rect_outline(phone_bx + 1, 5, 88, 30, (44, 92, 224))
        b.fill_rect(phone_bx + 2, 6, 86, 28, (30, 68, 168))

        phone_ic = self._get_ui_icon("hud_phone")
        if phone_ic is not None:
            b.blit_texture(phone_ic, phone_bx + 6, 6)
        b.draw_ui_text(f"[{cel_key}] CEL", phone_bx + 34, 11, (255, 232, 102), size="md", shadow=(16, 24, 52))

        # Badge rojo '!' si alguna necesidad esta <= 25%
        if low_alert:
            ax, ay = phone_bx - 6, 2
            b.fill_rect(ax, ay, 16, 16, (218, 42, 42))
            b.rect_outline(ax, ay, 16, 16, (255, 248, 214))
            b.draw_ui_text("!", ax + 6, ay + 1, UI_WHITE, size="sm")
        # Badge dorado de mensajes sin leer
        elif unread > 0:
            ux, uy = phone_bx - 6, 2
            b.fill_rect(ux, uy, 16, 16, (248, 204, 56))
            b.rect_outline(ux, uy, 16, 16, PDA_INK)
            cnt_s = str(min(9, unread))
            b.draw_ui_text(cnt_s, ux + (16 - ui_text_width(cnt_s, "sm")) // 2, uy + 1, PDA_INK, size="sm")

    def _render_interact_prompt(self) -> None:
        b = self.backend
        is_pc = getattr(self.backend, "input_profile", "tekko") == "pc"
        act_lbl = "[Z]" if is_pc else "[A]"
        target = self.find_nearest_interactable()
        if target is None:
            hint = "[Z] Acción   [C] Cel   [V] Ayuda   [Esc] Pausa" if is_pc else "[A] Acción   [X] Cel   [Y] Ayuda   [ST] Pausa"
            hw = ui_text_width(hint, "sm") + 24
            hx = (SCREEN_W - hw) // 2
            hy = SCREEN_H - 30
            b.fill_rect(hx, hy, hw, 24, UI_TOP_BG, 224)
            b.rect_outline(hx, hy, hw, 24, UI_TOP_BORDER)
            b.draw_ui_text(hint, hx + 12, hy + 5, UI_MUTED, size="sm")
            return

        kind, obj = target
        if kind == "npc":
            label = f"{act_lbl} Hablar con {obj['name']} ({obj['tribe']})"
            short_label = f"{act_lbl} Hablar: {obj['name']}"
            border = self._tribe_color(obj["tribe"])
        elif kind == "dog":
            label = f"{act_lbl} {obj['action']}"
            short_label = label
            border = UI_ACCENT
        elif kind == "door":
            label = f"{act_lbl} {obj['label']}"
            short_label = label
            border = UI_ACCENT
        elif (bool(obj.get("submit_action")) or obj.get("id") == "my_desk") and self.stats["homework"] >= 100:
            sub_txt = obj["submit_action"] if isinstance(obj.get("submit_action"), str) else "Entregar tarea (100%)"
            label = f"{act_lbl} {obj['label']}: {sub_txt}"
            short_label = f"{act_lbl} {sub_txt}"
            border = UI_GREEN
        elif int(obj.get("stock_limit", 0)) > 0:
            limit = int(obj["stock_limit"])
            used = int(self.flags.get("stock_uses", {}).get(obj["id"], 0))
            left = max(0, limit - used)
            if left > 0:
                label = f"{act_lbl} {obj['label']}: {obj['action']} ({left}/{limit})"
                short_label = f"{act_lbl} {obj['action']} ({left}/{limit})"
                border = UI_CYAN
            else:
                label = f"{act_lbl} {obj['label']}: Vacio (solo mostaza)"
                short_label = f"{act_lbl} Vacio (solo mostaza)"
                border = UI_MUTED
        elif int(obj.get("daily_limit", 0)) > 0 and int(self.flags.get("daily_uses", {}).get(f"{self.day_index}:{obj['id']}", 0)) >= int(obj["daily_limit"]):
            label = f"{act_lbl} {obj['label']}: {obj['action']} (agotado hoy)"
            short_label = f"{act_lbl} {obj['action']} (agotado)"
            border = UI_MUTED
        else:
            label = f"{act_lbl} {obj['label']}: {obj['action']}"
            short_label = f"{act_lbl} {obj['action']}"
            border = UI_CYAN

        max_box_w = SCREEN_W - 24
        if ui_text_width(label, "md") + 28 > max_box_w:
            label = short_label

        if ui_text_width(label, "md") + 28 <= max_box_w:
            pw = ui_text_width(label, "md") + 28
            px = (SCREEN_W - pw) // 2
            py = SCREEN_H - 36
            ph = 30
            b.fill_rect(px, py, pw, ph, UI_PANEL_BG, 240)
            b.rect_outline(px, py, pw, ph, border)
            b.draw_ui_text(label, px + 14, py + 7, UI_WHITE, size="md")
        else:
            lines = ui_wrap_text(label, max_box_w - 28, size="md")[:2]
            pw = max((ui_text_width(ln, "md") for ln in lines), default=0) + 28
            px = (SCREEN_W - pw) // 2
            ph = 44
            py = SCREEN_H - 50
            b.fill_rect(px, py, pw, ph, UI_PANEL_BG, 240)
            b.rect_outline(px, py, pw, ph, border)
            ly = py + 6
            for ln in lines:
                b.draw_ui_text(ln, px + 14, ly, UI_WHITE, size="md")
                ly += 16

    def _render_dialogue_box(self) -> None:
        b = self.backend
        npc = self.npcs[self.active_npc_id] if self.active_npc_id else None
        many_choices = self.dialogue_stage == "choices" and len(self.dialogue_choices) >= 4
        if many_choices:
            bx, by, bw, bh = 10, 174, 620, 298
        else:
            bx, by, bw, bh = 10, 214, 620, 258
        b.fill_rect(bx, by, bw, bh, UI_PANEL_BG, 244)
        b.rect_outline(bx, by, bw, bh, UI_ACCENT)
        b.rect_outline(bx + 2, by + 2, bw - 4, bh - 4, UI_TOP_BORDER)

        pw = 0
        if npc is not None:
            b.blit_texture(self._portrait_cache[npc["id"]], bx + 10, by + 10)
            pw, _ph = self._portrait_sizes.get(npc["id"], (64, 64))
            tcol = self._tribe_color(npc["tribe"])
            aff = self.npc_affinity.get(npc["id"], 0)
            aff_s = f"{aff}%"
            aff_w = ui_text_width(aff_s, "md")
            hearts_x = bx + bw - 14 - aff_w - 6 - 5 * 15
            header = f"{npc['name'].upper()} ({npc['tribe']})"
            tx = bx + 10 + pw + 10
            b.draw_ui_text(header, tx, by + 8, tcol, size="lg", max_x=hearts_x - 8)
            self._draw_hearts(b, hearts_x, by + 10, self._npc_stars_score(npc["id"]), gap=15)
            b.draw_ui_text(aff_s, bx + bw - 14 - aff_w, by + 9, (255, 238, 128), size="md")
        else:
            tx = bx + 14

        ty = by + 30
        max_text_lines = 3 if many_choices else 4
        wrap_w = bw - (tx - bx) - 16
        for line in ui_wrap_text(self.dialogue_text, wrap_w, size="md")[:max_text_lines]:
            b.draw_ui_text(line, tx, ty, UI_WHITE, size="md", max_x=bx + bw - 12)
            ty += 17

        if self.dialogue_stage == "choices":
            cy = by + (96 if many_choices else 112)
            row_h = 40 if many_choices else 42
            step_y = 44 if many_choices else 46
            for i, ch in enumerate(self.dialogue_choices):
                sel = i == self.dialogue_cursor
                is_cd = bool(ch.get("is_cooldown"))
                is_end = "trigger_ending" in ch.get("effects", {})
                row_bg = UI_PANEL_ALT if sel else (20, 26, 38)
                b.fill_rect(bx + 12, cy, bw - 24, row_h, row_bg, 255)
                if sel:
                    b.rect_outline(bx + 12, cy, bw - 24, row_h, UI_GREEN if is_end else UI_ACCENT)
                elif is_end:
                    b.rect_outline(bx + 12, cy, bw - 24, row_h, UI_GREEN)
                prefix = "▸ " if sel else "  "
                c_lines = ui_wrap_text(prefix + ch["text"], bw - 48, size="md")[:2]
                if is_cd:
                    c_col = UI_MUTED
                elif is_end:
                    c_col = UI_GREEN
                else:
                    c_col = UI_ACCENT if sel else UI_WHITE
                if len(c_lines) <= 1:
                    b.draw_ui_text(c_lines[0] if c_lines else prefix, bx + 18, cy + (row_h - 16) // 2, c_col, size="md", max_x=bx + bw - 18)
                else:
                    b.draw_ui_text(c_lines[0], bx + 18, cy + 4, c_col, size="md", max_x=bx + bw - 18)
                    b.draw_ui_text(c_lines[1], bx + 18, cy + 21, c_col, size="md", max_x=bx + bw - 18)
                cy += step_y
        else:
            is_pc_d = getattr(self.backend, "input_profile", "tekko") == "pc"
            cta = "[Z] Continuar" if is_pc_d else "[A] Continuar"
            b.draw_ui_text(cta, bx + bw - 16 - ui_text_width(cta, "md"), by + bh - 25, UI_ACCENT, size="md")

    def _render_message_box(self) -> None:
        b = self.backend
        bx, by, bw, bh = 24, 250, 592, 194
        b.fill_rect(bx, by, bw, bh, UI_PANEL_BG, 246)
        b.rect_outline(bx, by, bw, bh, UI_CYAN)
        b.draw_ui_text(self.message_title, bx + 18, by + 12, UI_ACCENT, size="lg", max_x=bx + bw - 18)
        ty = by + 38
        for line in ui_wrap_text(self.message_text, bw - 36, size="md")[:7]:
            b.draw_ui_text(line, bx + 18, ty, UI_WHITE, size="md", max_x=bx + bw - 18)
            ty += 18
        is_pc_m = getattr(self.backend, "input_profile", "tekko") == "pc"
        cta = "[Z] Aceptar" if is_pc_m else "[A] Aceptar"
        b.draw_ui_text(cta, bx + bw - 18 - ui_text_width(cta, "md"), by + bh - 26, UI_CYAN, size="md")

    def _render_sleep_menu(self) -> None:
        b = self.backend
        bx, by, bw, bh = 10, 214, 620, 258
        b.fill_rect(bx, by, bw, bh, UI_PANEL_BG, 244)
        b.rect_outline(bx, by, bw, bh, UI_ACCENT)
        b.rect_outline(bx + 2, by + 2, bw - 4, bh - 4, UI_TOP_BORDER)

        # Panel izquierdo 56x56 tipo retrato de dialogo con icono de Energia
        px, py = bx + 10, by + 10
        b.fill_rect(px, py, 56, 56, (24, 38, 66))
        b.rect_outline(px, py, 56, 56, UI_CYAN)
        e_ic = self._get_ui_icon("stat_energy")
        if e_ic is not None:
            ew, _ = self._get_ui_icon_size("stat_energy")
            b.blit_texture(e_ic, px + (56 - ew) // 2, py + 9)
        e_txt = f"{self.stats['energy']}%"
        b.draw_ui_text(e_txt, px + (56 - ui_text_width(e_txt, "sm")) // 2, py + 36, UI_CYAN, size="sm")

        obj = self.sleep_bed_obj or {}
        bed_title = str(obj.get("label", "Cama sin tender")).upper()
        header = f"{bed_title}  •  {self.format_clock()}"
        b.draw_ui_text(header, bx + 76, by + 8, UI_CYAN, size="lg", max_x=bx + bw - 14)

        is_last_day = self.day_index >= DEADLINE_DAY
        is_night = self.minutes >= 20 * 60
        if is_last_day:
            desc = "Hoy es miércoles y la entrega vence a las 18:00. Solo puedes echar una siesta corta."
        elif is_night:
            desc = "Ya es de noche en el dormitorio. ¿Echas una siesta corta o duermes hasta mañana?"
        else:
            desc = "Puedes tomar una siesta corta o dormir de largo hasta la mañana siguiente."

        ty = by + 32
        for line in ui_wrap_text(desc, bw - 92, size="md")[:2]:
            b.draw_ui_text(line, bx + 76, ty, UI_WHITE, size="md", max_x=bx + bw - 14)
            ty += 17

        eff = obj.get("effects", {"energy": 42, "hunger": -10, "mood": 10, "time": 120})
        nap_e = int(eff.get("energy", 42))
        nap_m = int(eff.get("mood", 10))
        nap_h = int(eff.get("hunger", -10))
        nap_t = int(eff.get("time", 120))
        nap_h_str = f"{nap_h}" if nap_h < 0 else f"+{nap_h}"
        nap_lbl = f"Descansar (siesta {max(1, nap_t // 60)}h) – +{nap_e} Energía, +{nap_m} Ánimo, {nap_h_str} Hambre"
        if is_last_day and self.minutes + nap_t >= DEADLINE_MINUTES:
            nap_lbl = f"Descansar ({max(1, nap_t // 60)}h) – ¡Límite MIE 18:00!"

        if is_last_day:
            next_lbl = "Ir al siguiente día – Bloqueado (entrega hoy MIE 18:00)"
        else:
            next_day_name = DAYS[self.day_index + 1]
            next_lbl = f"Ir al siguiente día ({next_day_name} 08:30) – Energía al máximo, +12 Ánimo"

        options = (
            (nap_lbl, False),
            (next_lbl, is_last_day),
            ("Seguir despierto (Cancelar)", False),
        )

        cy = by + 104
        row_h = 42
        step_y = 46
        for i, (label, is_disabled) in enumerate(options):
            sel = i == self.sleep_cursor
            row_bg = UI_PANEL_ALT if sel else (20, 26, 38)
            b.fill_rect(bx + 12, cy, bw - 24, row_h, row_bg, 255)
            if sel:
                b.rect_outline(bx + 12, cy, bw - 24, row_h, UI_ORANGE if is_disabled else UI_ACCENT)
            prefix = "> " if sel else "  "
            c_col = UI_MUTED if is_disabled else (UI_ACCENT if sel else UI_WHITE)
            c_lines = ui_wrap_text(prefix + label, bw - 48, size="md")[:2]
            if len(c_lines) <= 1:
                b.draw_ui_text(c_lines[0] if c_lines else prefix, bx + 18, cy + (row_h - 16) // 2, c_col, size="md", max_x=bx + bw - 18)
            else:
                b.draw_ui_text(c_lines[0], bx + 18, cy + 4, c_col, size="md", max_x=bx + bw - 18)
                b.draw_ui_text(c_lines[1], bx + 18, cy + 21, c_col, size="md", max_x=bx + bw - 18)
            cy += step_y

        is_pc_s = getattr(self.backend, "input_profile", "tekko") == "pc"
        hint = "[Z] Elegir   [X / Esc] Cancelar" if is_pc_s else "[A] Elegir   [B] Cancelar"
        b.draw_ui_text(hint, bx + bw - 16 - ui_text_width(hint, "sm"), by + bh - 16, UI_MUTED, size="sm")

    def _render_confirm_submit(self) -> None:
        b = self.backend
        bx, by, bw, bh = 24, 200, 592, 232
        b.fill_rect(bx, by, bw, bh, UI_PANEL_BG, 248)
        b.rect_outline(bx, by, bw, bh, UI_GREEN)
        b.draw_ui_text("¡TAREA LISTA AL 100%!", bx + 18, by + 12, UI_GREEN, size="lg", max_x=bx + bw - 18)
        desc = (
            "Puedes seguir explorando hasta el MIE 18:00 o entregar ya para cerrar el Capítulo 1."
            if self.day_index < DEADLINE_DAY
            else "¡Ya es miércoles! ¿Quieres enviar el PDF final ahora y cerrar el Capítulo 1?"
        )
        ty = by + 40
        for line in ui_wrap_text(desc, bw - 36, size="md")[:3]:
            b.draw_ui_text(line, bx + 18, ty, UI_WHITE, size="md", max_x=bx + bw - 18)
            ty += 18
        opts = self._confirm_submit_options()
        cy = by + 108
        for i, (_, lbl) in enumerate(opts):
            sel = i == self.confirm_submit_cursor
            b.fill_rect(bx + 18, cy, bw - 36, 40, UI_PANEL_ALT if sel else (18, 24, 36))
            if sel:
                b.rect_outline(bx + 18, cy, bw - 36, 40, UI_ACCENT)
            b.draw_ui_text(("▸ " if sel else "  ") + lbl, bx + 28, cy + 11, UI_ACCENT if sel else UI_WHITE, size="md", max_x=bx + bw - 24)
            cy += 48
        is_pc_cs = getattr(self.backend, "input_profile", "tekko") == "pc"
        cs_hint = "[Z] Confirmar   •   [X] Cancelar" if is_pc_cs else "[A] Confirmar   •   [B] Cancelar"
        b.draw_ui_text(cs_hint, bx + 18, by + bh - 26, UI_CYAN, size="md")

    def _render_critical_alerts(self) -> None:
        alerts = self.get_critical_needs()
        if not alerts:
            return
        b = self.backend
        pulse = (int(self.elapsed * 2.5) % 2) == 0
        y = 48
        for icon_kind, label, val, crit_col in alerts:
            text = f"¡{label}! {val}%"
            tw = ui_text_width(text, "sm")
            w = 34 + tw + 10
            h = 26
            x = 10
            border = (255, 212, 82) if pulse else crit_col
            b.fill_rect(x, y, w, h, (44, 14, 18), 236)
            b.rect_outline(x, y, w, h, border)
            ic = self._get_ui_icon(icon_kind)
            if ic is not None:
                _, ih = self._get_ui_icon_size(icon_kind)
                b.blit_texture(ic, x + 4, y + (h - ih) // 2)
            b.draw_ui_text(text, x + 31, y + 6, (255, 232, 224), size="sm")
            y += h + 4

    def _render_stat_popups(self) -> None:
        if not self.stat_popups:
            return
        b = self.backend
        top_y = 48
        for popup in reversed(self.stat_popups):
            items = popup.items
            if not items:
                continue
            has_pos = any(it[1].startswith("+") for it in items)
            has_neg = any(it[1].startswith("-") for it in items)
            if has_pos and not has_neg:
                border = UI_GREEN
            elif has_neg and not has_pos:
                border = UI_RED
            else:
                border = UI_ACCENT

            use_two_cols = len(items) >= 4
            row_h = 24
            if use_two_cols:
                cols = 2
                rows = (len(items) + 1) // 2
                col_ws = [0, 0]
                for idx, (_, txt, _) in enumerate(items):
                    cw = 28 + ui_text_width(txt, "sm") + 8
                    c_idx = idx % cols
                    if cw > col_ws[c_idx]:
                        col_ws[c_idx] = cw
                card_w = 10 + col_ws[0] + 8 + col_ws[1] + 6
                card_h = 8 + rows * row_h + 2
            else:
                rows = len(items)
                max_cw = max(28 + ui_text_width(txt, "sm") + 8 for _, txt, _ in items)
                card_w = 10 + max_cw + 6
                card_h = 8 + rows * row_h + 2

            if top_y + card_h > 170:
                break
            cx = max(10, SCREEN_W - card_w - 10)
            b.fill_rect(cx, top_y, card_w, card_h, UI_PANEL_BG, 238)
            b.rect_outline(cx, top_y, card_w, card_h, border)

            if use_two_cols:
                for idx, (ic_kind, txt, col) in enumerate(items):
                    r_idx = idx // 2
                    c_idx = idx % 2
                    ix = cx + 8 + (0 if c_idx == 0 else col_ws[0] + 8)
                    iy = top_y + 5 + r_idx * row_h
                    ic = self._get_ui_icon(ic_kind)
                    if ic is not None:
                        iw, ih = self._get_ui_icon_size(ic_kind)
                        b.blit_texture(ic, ix + (22 - iw) // 2, iy + (row_h - ih) // 2)
                    b.draw_ui_text(txt, ix + 26, iy + 5, col, size="sm")
            else:
                for idx, (ic_kind, txt, col) in enumerate(items):
                    ix = cx + 8
                    iy = top_y + 5 + idx * row_h
                    ic = self._get_ui_icon(ic_kind)
                    if ic is not None:
                        iw, ih = self._get_ui_icon_size(ic_kind)
                        b.blit_texture(ic, ix + (22 - iw) // 2, iy + (row_h - ih) // 2)
                    b.draw_ui_text(txt, ix + 26, iy + 5, col, size="sm")
            top_y += card_h + 4

    def _render_toasts(self) -> None:
        b = self.backend
        if self.mode in ("dialogue", "message", "sleep_menu"):
            bottom_y = 206 if self.mode != "dialogue" or len(self.dialogue_choices) < 4 else 166
            min_y = 116
        else:
            bottom_y = SCREEN_H - 58
            min_y = 146
        for toast in reversed(self.toasts):
            lines = ui_wrap_text(toast.text, SCREEN_W - 40, size="sm")[:2]
            tw = max((ui_text_width(ln, "sm") for ln in lines), default=0) + 18
            lh = ui_line_height("sm") + 2
            th = 10 + len(lines) * lh - 2
            ty = bottom_y - th
            if ty < min_y:
                break
            tx = max(8, SCREEN_W - tw - 10)
            b.fill_rect(tx, ty, tw, th, UI_PANEL_BG, 232)
            b.rect_outline(tx, ty, tw, th, toast.color)
            ly = ty + 5
            for ln in lines:
                b.draw_ui_text(ln, tx + 9, ly, toast.color, size="sm", max_x=tx + tw - 4)
                ly += lh
            bottom_y = ty - 4
