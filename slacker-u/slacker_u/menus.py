"""Controladores de telefono/PDA, mapa, menus, slots, creador y guardarropa."""
from __future__ import annotations

import random
from typing import Any

from .art_characters import build_player_full_preview
from .constants import (
    BACKPACK_COLS,
    BACKPACK_ROWS,
    BARISTA_MAX_PAY_PER_SHIFT,
    BARISTA_MAX_SHIFTS_PER_DAY,
    CHAR_KB_ROWS,
    DEADLINE_DAY,
    DIRECTIONS_8,
    LOW_ENERGY_THRESHOLD,
    LOW_HUNGER_THRESHOLD,
    LOW_HYGIENE_THRESHOLD,
    LOW_MOOD_THRESHOLD,
    PHONE_TABS,
    PLAYER_ACCESSORIES,
    PLAYER_BOTTOM_COLORS,
    PLAYER_HAIR_COLORS,
    PLAYER_HAIR_STYLES,
    PLAYER_NAME_PRESETS,
    PLAYER_OUTFITS,
    PLAYER_SKIN_PRESETS,
    PLAYER_TOP_COLORS,
    SLOT_COUNT,
    UI_CYAN,
    UI_GREEN,
    UI_ORANGE,
    UI_RED,
    WALK_STEP_INTERVAL,
    WORLD_MAP_ADJACENCY,
    WORLD_MAP_ZONES,
    InputState,
    _WALK_CYCLE_4,
)


class MenusPhoneMixin:
    """Mixin de SlackerUGame: Controladores de telefono/PDA, mapa, menus, slots, creador y guardarropa."""

    def _open_controls(self, return_mode: str) -> None:
        self.toasts.clear()
        self.stat_popups.clear()
        self.controls_return_mode = return_mode
        self.mode = "controls"

    def _open_slots(self, action: str, return_mode: str) -> None:
        self.toasts.clear()
        self.stat_popups.clear()
        self.modal_status_text = ""
        self.modal_status_ttl = 0.0
        self.slots_delete_confirm = None
        self.slots_action = action
        self.slots_return_mode = return_mode
        self.slots_cursor = max(0, min(SLOT_COUNT - 1, self.active_slot - 1))
        self.mode = "slots"

    def _update_title(self, inp: InputState) -> None:
        options = self._title_options()
        if self.title_cursor >= len(options):
            self.title_cursor = 0
        if "DPAD_UP" in inp.pressed:
            self.title_cursor = (self.title_cursor - 1) % len(options)
        elif "DPAD_DOWN" in inp.pressed:
            self.title_cursor = (self.title_cursor + 1) % len(options)
        elif "Y" in inp.pressed:
            self._open_controls("title")
        elif "A" in inp.pressed or "START" in inp.pressed:
            choice = options[self.title_cursor]
            if choice == "Cargar partida":
                self._open_slots("load", "title")
            elif choice == "Nueva partida":
                self._open_slots("new", "title")
            elif choice == "Controles":
                self._open_controls("title")
            elif choice == "Salir":
                self.running = False
        elif "B" in inp.pressed:
            self.running = False

    def _title_options(self) -> list[str]:
        opts = []
        if self.has_any_save():
            opts.append("Cargar partida")
        opts.extend(["Nueva partida", "Controles", "Salir"])
        return opts

    def _handle_backpack_grid_input(
        self,
        inp: InputState,
        on_left_edge,
        on_close,
        on_action_at,
    ) -> None:
        if self.bp_holding is not None:
            h = self.bp_holding
            if "DPAD_UP" in inp.pressed:
                h["y"] = max(0, int(h["y"]) - 1)
                self.bp_cx, self.bp_cy = int(h["x"]), int(h["y"])
            elif "DPAD_DOWN" in inp.pressed:
                h["y"] = min(BACKPACK_ROWS - int(h["h"]), int(h["y"]) + 1)
                self.bp_cx, self.bp_cy = int(h["x"]), int(h["y"])
            elif "DPAD_LEFT" in inp.pressed:
                h["x"] = max(0, int(h["x"]) - 1)
                self.bp_cx, self.bp_cy = int(h["x"]), int(h["y"])
            elif "DPAD_RIGHT" in inp.pressed:
                h["x"] = min(BACKPACK_COLS - int(h["w"]), int(h["x"]) + 1)
                self.bp_cx, self.bp_cy = int(h["x"]), int(h["y"])
            elif "Y" in inp.pressed or "X" in inp.pressed:
                nw, nh = int(h["h"]), int(h["w"])
                h["w"], h["h"] = nw, nh
                h["rotated"] = not bool(h["rotated"])
                h["x"] = min(int(h["x"]), BACKPACK_COLS - nw)
                h["y"] = min(int(h["y"]), BACKPACK_ROWS - nh)
                self.bp_cx, self.bp_cy = int(h["x"]), int(h["y"])
            elif "A" in inp.pressed:
                if self._can_place_in_backpack(int(h["x"]), int(h["y"]), int(h["w"]), int(h["h"]), ignore_uid=int(h["uid"])):
                    for entry in self.backpack_items:
                        if entry["uid"] == h["uid"]:
                            entry["x"] = int(h["x"])
                            entry["y"] = int(h["y"])
                            entry["w"] = int(h["w"])
                            entry["h"] = int(h["h"])
                            entry["rotated"] = bool(h["rotated"])
                            break
                    self.bp_holding = None
                else:
                    self.add_toast("Espacio ocupado!", UI_RED)
            elif "B" in inp.pressed:
                self.bp_cx = int(h["orig_x"])
                self.bp_cy = int(h["orig_y"])
                self.bp_holding = None
            elif "START" in inp.pressed:
                self.bp_holding = None
                on_close()
            return

        if "START" in inp.pressed:
            self.auto_sort_backpack()
            self.add_toast("Mochila ordenada!", UI_CYAN)
        elif "DPAD_UP" in inp.pressed:
            self.bp_cy = (self.bp_cy - 1) % BACKPACK_ROWS
        elif "DPAD_DOWN" in inp.pressed:
            self.bp_cy = (self.bp_cy + 1) % BACKPACK_ROWS
        elif "DPAD_LEFT" in inp.pressed:
            if self.bp_cx == 0:
                on_left_edge()
            else:
                self.bp_cx -= 1
        elif "DPAD_RIGHT" in inp.pressed:
            self.bp_cx = min(BACKPACK_COLS - 1, self.bp_cx + 1)
        elif "Y" in inp.pressed:
            entry = self._backpack_item_at(self.bp_cx, self.bp_cy)
            if entry is not None:
                self.bp_holding = {
                    "uid": int(entry["uid"]),
                    "item_id": str(entry["item_id"]),
                    "x": int(entry["x"]),
                    "y": int(entry["y"]),
                    "w": int(entry["w"]),
                    "h": int(entry["h"]),
                    "rotated": bool(entry["rotated"]),
                    "orig_x": int(entry["x"]),
                    "orig_y": int(entry["y"]),
                }
                self.bp_cx, self.bp_cy = int(entry["x"]), int(entry["y"])
        elif "A" in inp.pressed:
            entry = self._backpack_item_at(self.bp_cx, self.bp_cy)
            if entry is not None:
                on_action_at(entry)
        elif "B" in inp.pressed:
            on_close()

    def _get_ui_icon(self, kind: str) -> Any:
        cached = self._ui_icon_cache.get(kind)
        if cached is not None:
            return cached
        from .pixel_art import UI_ICON_KINDS, build_ui_icon

        if kind not in UI_ICON_KINDS:
            return None
        usurf = build_ui_icon(kind)
        tex = self.backend.upload_surface(usurf)
        self._ui_icon_cache[kind] = tex
        self._ui_icon_sizes[kind] = (usurf.w, usurf.h)
        return tex

    def _get_ui_icon_size(self, kind: str) -> tuple[int, int]:
        self._get_ui_icon(kind)
        return self._ui_icon_sizes.get(kind, (22, 22))

    def get_critical_needs(self) -> list[tuple[str, str, int, tuple[int, int, int]]]:
        alerts: list[tuple[str, str, int, tuple[int, int, int]]] = []
        if self.stats["energy"] <= LOW_ENERGY_THRESHOLD:
            alerts.append(("stat_energy", "ENERGÍA BAJA", self.stats["energy"], (242, 68, 68)))
        if self.stats["hunger"] <= LOW_HUNGER_THRESHOLD:
            alerts.append(("stat_hunger", "HAMBRE BAJA", self.stats["hunger"], (248, 134, 48)))
        if self.stats["mood"] <= LOW_MOOD_THRESHOLD:
            alerts.append(("stat_mood", "ÁNIMO BAJO", self.stats["mood"], (236, 82, 136)))
        if self.stats.get("hygiene", 100) <= LOW_HYGIENE_THRESHOLD:
            alerts.append(("stat_hygiene", "HIGIENE BAJA", self.stats["hygiene"], (92, 206, 118)))
        return alerts

    def _find_map_location_for_room(self, room_id: str) -> tuple[int, int]:
        for zi, zone in enumerate(WORLD_MAP_ZONES):
            for ai, area in enumerate(zone["areas"]):
                if area.get("room_id") == room_id:
                    return zi, ai
        return 0, 0

    def open_world_map(self) -> None:
        zi, ai = self._find_map_location_for_room(self.room_id)
        self.map_zone_idx = zi
        self.map_area_idx = ai
        self.toasts.clear()
        self.stat_popups.clear()
        self.modal_status_ttl = 0.0
        self.bp_holding = None
        self.phone_opt_confirm = None
        self.phone_tab = PHONE_TABS.index("map")
        self.mode = "phone"

    def _map_zone_has_event(self, zone: dict[str, Any]) -> bool:
        zid = zone["id"]
        if zid == "residencia" and (self.stats.get("homework", 0) < 100 or not self.flags.get("dorm_clean")):
            return True
        if zid == "campus":
            if self.day_index == 1 and self.minutes < 13 * 60 and not self.flags.get("event_tuesday_dog"):
                return True
            if self.minutes >= 12 * 60 and not self.flags.get("event_cafe_clash"):
                return True
            if self.stats.get("homework", 0) < 100:
                return True
        if zid == "avenida" and not self.has_upgrade("patineta") and not self.has_upgrade("bicicleta"):
            return True
        return False

    def get_map_travel_minutes(self, target_zone_id: str, target_area_id: str) -> int:
        cur_zi, _ = self._find_map_location_for_room(self.room_id)
        cur_zone_id = WORLD_MAP_ZONES[cur_zi]["id"]
        for zone in WORLD_MAP_ZONES:
            if zone["id"] != target_zone_id:
                continue
            for area in zone["areas"]:
                if area["id"] != target_area_id:
                    continue
                if area.get("room_id") == self.room_id:
                    return 0
                if target_zone_id == cur_zone_id:
                    base = 5.0
                elif target_zone_id in WORLD_MAP_ADJACENCY.get(cur_zone_id, ()):
                    base = 15.0
                else:
                    base = 25.0
                if self.has_upgrade("bicicleta"):
                    base *= 0.50
                elif self.has_upgrade("patineta"):
                    base *= 0.67
                slacker_rep = int(self.tribe_rep.get("Slackers", 0))
                if slacker_rep >= 75:
                    base *= 0.75
                elif slacker_rep >= 40:
                    base *= 0.85
                return max(2, int(round(base)))
        return 15

    def travel_to_map_area(self, zone_idx: int, area_idx: int) -> bool:
        zone = WORLD_MAP_ZONES[zone_idx % len(WORLD_MAP_ZONES)]
        areas = zone["areas"]
        area = areas[area_idx % len(areas)]
        unlock_cap = int(area.get("unlock_chapter", 1))
        target_room = area.get("room_id")
        if unlock_cap > 1 or not target_room or target_room not in self.rooms:
            self.add_toast(f"Bloqueado: se abre en Cap. {unlock_cap}+", UI_ORANGE)
            return False
        if target_room == self.room_id:
            self.add_toast("Ya estás aquí", UI_CYAN)
            return False
        cur_zi, _ = self._find_map_location_for_room(self.room_id)
        changed_zone = (zone["id"] != WORLD_MAP_ZONES[cur_zi]["id"])
        mins = self.get_map_travel_minutes(zone["id"], area["id"])
        sx, sy = area["spawn"]
        self.room_id = str(target_room)
        self.px = float(sx)
        self.py = float(sy)
        self._reset_walk_anim()
        self.active_bark_npc = None
        self.active_bark_ttl = 0.0
        self.camera_focus_target = None
        self.camera_pos = None
        self.camera_smooth_active = False
        self._get_room_visual(self.room_id)
        self.room_flash_ttl = 1.8
        self.mode = "play"
        self._sync_npc_schedules()
        if changed_zone and not self.has_upgrade("patineta") and not self.has_upgrade("bicicleta"):
            self.stats["hygiene"] = max(0, int(self.stats.get("hygiene", 85)) - 2)
        self.advance_time(mins)
        if self.mode == "play":
            self.add_toast(f"Viajaste a {area['name']} (-{mins}m)", UI_GREEN)
            self._check_room_events()
        return True

    def _has_low_need_alert(self) -> bool:
        return bool(self.get_critical_needs())

    def _seen_msgs_list(self) -> list[str]:
        raw = self.flags.get("seen_msgs")
        if not isinstance(raw, list):
            raw = []
            self.flags["seen_msgs"] = raw
        return raw

    def _npc_stars_score(self, npc_id: str) -> int:
        aff = max(0, min(100, int(self.npc_affinity.get(npc_id, 0))))
        # Retorna medias estrellas 0..10 (5 estrellas = 100%)
        return max(0, min(10, round(aff / 10)))

    def _build_phone_messages(self) -> list[dict[str, Any]]:
        shifts_used = int(self.flags.get("daily_uses", {}).get(f"{self.day_index}:barista_shift", 0))
        has_ensayo = self.count_item("ensayo_reciclado") > 0
        has_pase = self.count_item("pase_vip") > 0
        cache_key = (
            self.day_index,
            self.minutes,
            self.stats["homework"],
            self.stats["energy"],
            self.stats["hunger"],
            self.stats["mood"],
            shifts_used,
            has_ensayo,
            has_pase,
            int(self.npc_affinity.get("leo", 0)),
            int(self.npc_affinity.get("valeria", 0)),
            int(self.npc_affinity.get("maya", 0)),
            int(self.npc_affinity.get("bruno", 0)),
            int(self.tribe_rep.get("Slackers", 0)),
            int(self.tribe_rep.get("Nerds", 0)),
            int(self.tribe_rep.get("Populares", 0)),
            int(self.tribe_rep.get("Cafeteros", 0)),
        )
        cached = getattr(self, "_phone_msgs_cache", None)
        if cached is not None and cached[0] == cache_key:
            return cached[1]

        msgs: list[dict[str, Any]] = []
        hw = self.stats["homework"]
        rem = self.minutes_until_deadline()
        if hw >= 100:
            obj_body = (
                "Tu ensayo de Metodología ya llegó al 100%. "
                "Vuelve a tu laptop en el Cuarto 204 para subir el PDF antes de que el portal "
                "del Prof. Salgado se congele.\n\n"
                "Si aún te sobra tiempo antes del MIE 18:00, puedes explorar o charlar con tus amigos."
            )
            obj_tag = "LISTA"
        else:
            if self.day_index == 0:
                urgency = (
                    "Asunto: Ensayo Final (30 págs., APA 9.ª ed., prohibido citar Wikipedia).\n"
                    f"Cierre del portal: MIÉRCOLES 18:00 (quedan {rem // 60}h {rem % 60:02d}m).\n"
                )
            elif self.day_index == 1:
                urgency = (
                    "Recordatorio: mañana miércoles a las 18:00 cierra la entrega de Metodología. "
                    f"Te quedan {rem // 60}h {rem % 60:02d}m y llevas {hw}%.\n"
                )
            else:
                urgency = (
                    f"ÚLTIMO AVISO: hoy a las 18:00 cierra sin prórroga ({rem // 60}h {rem % 60:02d}m). "
                    f"Tu archivo 'Ensayo_FINAL_v1.docx' marca {hw}%.\n"
                )
            obj_body = (
                f"{urgency}\n"
                "Rutas abiertas en el campus:\n"
                "• Por la buena: laptop (Cuarto 204), tablón del Patio y mesas de la Cafetería.\n"
                "• Club Nerd: apoya a Maya y compra Apuntes.\n"
                "• Dinero / VIP: junta $48 (Ensayo Reciclado) o $18 (Pase VIP) con Bruno."
            )
            obj_tag = f"{hw}%"
        msgs.append({
            "id": f"obj_cap1_ready" if hw >= 100 else f"obj_cap1_d{self.day_index}",
            "sender": "PROF. SALGADO",
            "subject": "Ensayo Metodología",
            "badge": obj_tag,
            "npc_id": None,
            "gender": None,
            "body": obj_body,
        })

        low_list: list[str] = []
        if self.stats["energy"] <= 25:
            low_list.append(f"Energía ({self.stats['energy']}): duerme en tu cama.")
        if self.stats["hunger"] <= LOW_HUNGER_THRESHOLD:
            low_list.append(f"Hambre ({self.stats['hunger']}): revisa el Mini-refri o tu Mochila.")
        if self.stats["mood"] <= LOW_MOOD_THRESHOLD:
            low_list.append(f"Ánimo ({self.stats['mood']}): descansa en el sofá o charla.")
        if low_list:
            msgs.append({
                "id": "alert_needs_" + "_".join(s.split()[0] for s in low_list),
                "sender": "RECORDATORIO",
                "subject": "¡Necesidad baja!",
                "badge": "ALERTA",
                "npc_id": None,
                "gender": None,
                "body": "Cuida tus necesidades antes de desmayarte frente al teclado:\n\n• " + "\n• ".join(low_list),
            })

        shifts_used = int(self.flags.get("daily_uses", {}).get(f"{self.day_index}:barista_shift", 0))
        shifts_left = max(0, BARISTA_MAX_SHIFTS_PER_DAY - shifts_used)
        msgs.append({
            "id": "job_barista",
            "sender": "BRUNO",
            "subject": "Turno Barista",
            "badge": f"{shifts_left}/2 hoy",
            "npc_id": "bruno",
            "gender": "M",
            "body": (
                "Hermano, la fila de zombis por espresso ya dio la vuelta al mostrador. "
                "¿Necesitas feria para apuntes o el Ensayo Reciclado?\n\n"
                f"Pago: $3–$4 por pedido + propina (tope ${BARISTA_MAX_PAY_PER_SHIFT}/turno).\n"
                f"Turnos hoy: {shifts_left}/{BARISTA_MAX_SHIFTS_PER_DAY}  •  -18 ENE, -10 HAM, +60 min."
            ),
        })

        # Chisme del día de Valeria (varía en LUN / MAR / MIE)
        gossip_by_day = (
            (
                "chisme_d0",
                "Chisme de lunes",
                "Alguien vio al Prof. Salgado afilando su pluma roja en la Cafetería. "
                "Dicen que Bruno guarda un 'Ensayo Reciclado' en la barra ($48)… y un Pase VIP ($18) "
                "por si prefieres improvisar con estilo.",
            ),
            (
                "chisme_d1",
                "Chisme de martes",
                "Pánico oficial en el campus: medio salón no pasa de la portada y la impresora del club "
                "ya pidió auxilio. Si ya llevas buena amistad con Maya, Leo o Bruno, ¡ve preparando tu plan B!",
            ),
            (
                "chisme_d2",
                "Última hora",
                "¡HOY ES EL DÍA! Salgado anda cazando excusas baratas por el patio. "
                "Antes de las 18:00 entrega en tu laptop, cierra con Maya/Bruno o activa tu excusa VIP con Leo y conmigo.",
            ),
        )
        g_id, g_subj, g_body = gossip_by_day[min(self.day_index, len(gossip_by_day) - 1)]
        msgs.append({
            "id": g_id,
            "sender": "VALERIA",
            "subject": g_subj,
            "badge": "CHISME",
            "npc_id": "valeria",
            "gender": "F",
            "body": g_body,
        })

        # Pistas de objetos clave o rutas
        if self.count_item("ensayo_reciclado") > 0:
            kmsg, _ = self._key_item_status_message("ensayo_reciclado")
            msgs.append({
                "id": "tip_ensayo",
                "sender": "MAYA",
                "subject": "Ensayo listo",
                "badge": "CLAVE",
                "npc_id": "maya",
                "gender": "F",
                "body": f"Me enteré de que conseguiste el Ensayo Reciclado.\n\n{kmsg}",
            })
        if self.count_item("pase_vip") > 0:
            kmsg, _ = self._key_item_status_message("pase_vip")
            msgs.append({
                "id": "tip_pase",
                "sender": "VALERIA",
                "subject": "Pase VIP",
                "badge": "CLAVE",
                "npc_id": "valeria",
                "gender": "F",
                "body": f"¡Qué envidia ese Pase VIP!\n\n{kmsg}",
            })
        if self.npc_affinity.get("leo", 0) >= 25 or self.tribe_rep.get("Slackers", 0) >= 20:
            msgs.append({
                "id": "tip_leo",
                "sender": "LEO",
                "subject": "Pacto Slacker",
                "badge": "RUTA",
                "npc_id": "leo",
                "gender": "M",
                "body": (
                    "Oye socio, si se nos echa encima 'El Filtro', todavía tenemos el plan "
                    "maestro: Pase VIP + amistad con Valeria y conmigo (35% c/u). ¡Cero pánico!"
                ),
            })
        else:
            msgs.append({
                "id": "tip_campus",
                "sender": "MAYA",
                "subject": "Tip rápido",
                "badge": "INFO",
                "npc_id": "maya",
                "gender": "F",
                "body": (
                    "El Mini-refri del Cuarto 204 guarda tus snacks sin gastar tiempo al abrirlo. "
                    "Y en la Mochila (6x4) puedes llevar Apuntes y objetos clave. "
                    "¡Lee la rúbrica del tablón en el Patio Central para arrancar!"
                ),
            })
        self._phone_msgs_cache = (cache_key, msgs)
        return msgs

    def _unread_message_count(self) -> int:
        seen = set(self._seen_msgs_list())
        return sum(1 for m in self._build_phone_messages() if m["id"] not in seen)

    def _mark_messages_seen(self) -> None:
        seen = self._seen_msgs_list()
        seen_set = set(seen)
        for m in self._build_phone_messages():
            mid = str(m["id"])
            if mid not in seen_set:
                seen.append(mid)
                seen_set.add(mid)

    def _update_phone(self, inp: InputState) -> None:
        # Submodal de confirmacion en pestana Opciones
        if self.phone_opt_confirm is not None:
            if "A" in inp.pressed:
                action = self.phone_opt_confirm
                self.phone_opt_confirm = None
                if action == "Volver al titulo":
                    self._reset_walk_anim()
                    self.toasts.clear()
                    self.title_cursor = 0
                    self.mode = "title"
                elif action == "Reiniciar":
                    self.reset_new_game()
                elif action == "Salir":
                    self.running = False
            elif "B" in inp.pressed or "START" in inp.pressed:
                self.phone_opt_confirm = None
            return

        # Cierre rapido con B o X cuando no se esta moviendo un bloque de la Mochila
        if self.bp_holding is None and ("B" in inp.pressed or "X" in inp.pressed):
            self.mode = "play"
            return

        # Cambio de las 6 pestanas con L1 / R1 (Q / E en PC)
        if self.bp_holding is None:
            if "L1" in inp.pressed:
                self.phone_tab = (self.phone_tab - 1) % len(PHONE_TABS)
                if self.phone_tab == 0:
                    self._mark_messages_seen()
                return
            if "R1" in inp.pressed:
                self.phone_tab = (self.phone_tab + 1) % len(PHONE_TABS)
                if self.phone_tab == 0:
                    self._mark_messages_seen()
                return

        tab_id = PHONE_TABS[self.phone_tab]
        if tab_id == "messages":
            msgs = self._build_phone_messages()
            if msgs:
                self.phone_msg_cursor = max(0, min(len(msgs) - 1, self.phone_msg_cursor))
                if "DPAD_UP" in inp.pressed:
                    self.phone_msg_cursor = (self.phone_msg_cursor - 1) % len(msgs)
                elif "DPAD_DOWN" in inp.pressed:
                    self.phone_msg_cursor = (self.phone_msg_cursor + 1) % len(msgs)
            if "START" in inp.pressed:
                self.mode = "play"
            return

        if tab_id == "stats":
            if "START" in inp.pressed:
                self.mode = "play"
            return

        if tab_id == "backpack":
            self._handle_backpack_grid_input(
                inp,
                on_left_edge=lambda: None,
                on_close=lambda: setattr(self, "mode", "play"),
                on_action_at=lambda entry: self.use_item(str(entry["item_id"]), uid=int(entry["uid"])),
            )
            return

        if tab_id == "relations":
            tribes = list(self.tribes_meta.keys())
            if tribes:
                if "DPAD_LEFT" in inp.pressed:
                    self.phone_rel_tribe_idx = (self.phone_rel_tribe_idx - 1) % len(tribes)
                    self.phone_rel_npc_cursor = 0
                    return
                if "DPAD_RIGHT" in inp.pressed:
                    self.phone_rel_tribe_idx = (self.phone_rel_tribe_idx + 1) % len(tribes)
                    self.phone_rel_npc_cursor = 0
                    return
                cur_tribe = tribes[self.phone_rel_tribe_idx]
                t_npcs = [n for n in self.npcs.values() if n["tribe"] == cur_tribe]
                if t_npcs:
                    self.phone_rel_npc_cursor = max(0, min(len(t_npcs) - 1, self.phone_rel_npc_cursor))
                    if "DPAD_UP" in inp.pressed:
                        self.phone_rel_npc_cursor = (self.phone_rel_npc_cursor - 1) % len(t_npcs)
                    elif "DPAD_DOWN" in inp.pressed:
                        self.phone_rel_npc_cursor = (self.phone_rel_npc_cursor + 1) % len(t_npcs)
            if "START" in inp.pressed:
                self.mode = "play"
            return

        if tab_id == "map":
            if "DPAD_LEFT" in inp.pressed:
                self.map_zone_idx = (self.map_zone_idx - 1) % len(WORLD_MAP_ZONES)
                self.map_area_idx = 0
            elif "DPAD_RIGHT" in inp.pressed:
                self.map_zone_idx = (self.map_zone_idx + 1) % len(WORLD_MAP_ZONES)
                self.map_area_idx = 0
            elif "DPAD_UP" in inp.pressed:
                areas = WORLD_MAP_ZONES[self.map_zone_idx]["areas"]
                self.map_area_idx = (self.map_area_idx - 1) % len(areas)
            elif "DPAD_DOWN" in inp.pressed:
                areas = WORLD_MAP_ZONES[self.map_zone_idx]["areas"]
                self.map_area_idx = (self.map_area_idx + 1) % len(areas)
            elif "A" in inp.pressed:
                self.travel_to_map_area(self.map_zone_idx, self.map_area_idx)
            elif "START" in inp.pressed:
                self.mode = "play"
            return

        if tab_id == "options":
            opts = self._pause_options()
            if "DPAD_UP" in inp.pressed:
                self.phone_opt_cursor = (self.phone_opt_cursor - 1) % len(opts)
            elif "DPAD_DOWN" in inp.pressed:
                self.phone_opt_cursor = (self.phone_opt_cursor + 1) % len(opts)
            elif "START" in inp.pressed:
                self.mode = "play"
            elif "A" in inp.pressed:
                sel = opts[self.phone_opt_cursor]
                if sel == "Continuar":
                    self.mode = "play"
                elif sel == "Controles":
                    self._open_controls("phone")
                elif sel == "Guardar partida":
                    self._open_slots("save", "phone")
                elif sel == "Cargar partida":
                    self._open_slots("load", "phone")
                elif sel in ("Volver al titulo", "Reiniciar", "Salir"):
                    self.phone_opt_confirm = sel

    def _update_fridge(self, inp: InputState) -> None:
        if self.bp_holding is None and "X" in inp.pressed:
            self.fridge_focus = "backpack" if self.fridge_focus == "fridge" else "fridge"
            return
        if self.fridge_focus == "fridge":
            items = self._fridge_items_list()
            if items:
                self.fridge_cursor = max(0, min(len(items) - 1, self.fridge_cursor))
            else:
                self.fridge_cursor = 0
            if "B" in inp.pressed or "START" in inp.pressed:
                self.mode = "play"
                return
            if "DPAD_RIGHT" in inp.pressed:
                self.fridge_focus = "backpack"
                self.bp_cx = 0
                return
            if not items:
                return
            if "DPAD_UP" in inp.pressed:
                self.fridge_cursor = (self.fridge_cursor - 1) % len(items)
            elif "DPAD_DOWN" in inp.pressed:
                self.fridge_cursor = (self.fridge_cursor + 1) % len(items)
            elif "A" in inp.pressed:
                item_id = items[self.fridge_cursor][0]
                self.move_fridge_to_backpack(item_id)
                new_items = self._fridge_items_list()
                self.fridge_cursor = max(0, min(len(new_items) - 1, self.fridge_cursor)) if new_items else 0
            elif "Y" in inp.pressed:
                item_id = items[self.fridge_cursor][0]
                self.eat_from_fridge(item_id)
                new_items = self._fridge_items_list()
                self.fridge_cursor = max(0, min(len(new_items) - 1, self.fridge_cursor)) if new_items else 0
            return

        self._handle_backpack_grid_input(
            inp,
            on_left_edge=lambda: setattr(self, "fridge_focus", "fridge"),
            on_close=lambda: setattr(self, "mode", "play"),
            on_action_at=lambda entry: self.move_backpack_uid_to_fridge(int(entry["uid"])),
        )

    def _update_shop(self, inp: InputState) -> None:
        if "B" in inp.pressed or "START" in inp.pressed:
            self.mode = "play"
            return
        if self.shop_id == "cafe":
            total_rows = 1 + len(self.shop_items)
            if self.shop_cursor >= total_rows:
                self.shop_cursor = 0
            if "DPAD_UP" in inp.pressed:
                self.shop_cursor = (self.shop_cursor - 1) % total_rows
            elif "DPAD_DOWN" in inp.pressed:
                self.shop_cursor = (self.shop_cursor + 1) % total_rows
            elif "A" in inp.pressed:
                if self.shop_cursor == 0:
                    self.start_barista_minigame()
                else:
                    item = self.shop_items[self.shop_cursor - 1]
                    self.buy_item(str(item["id"]))
            elif "Y" in inp.pressed:
                if 1 <= self.shop_cursor <= len(self.shop_items):
                    item = self.shop_items[self.shop_cursor - 1]
                    if bool(item.get("consumable", False)) and bool(item.get("goes_to_fridge", False)):
                        self.buy_and_eat_item(str(item["id"]))
        else:
            total_rows = len(self.shop_items)
            if total_rows <= 0:
                return
            if self.shop_cursor >= total_rows:
                self.shop_cursor = 0
            if "DPAD_UP" in inp.pressed:
                self.shop_cursor = (self.shop_cursor - 1) % total_rows
            elif "DPAD_DOWN" in inp.pressed:
                self.shop_cursor = (self.shop_cursor + 1) % total_rows
            elif "A" in inp.pressed:
                item = self.shop_items[self.shop_cursor]
                self.buy_item(str(item["id"]))

    def _confirm_submit_options(self) -> tuple[tuple[str, str], tuple[str, str]]:
        if self.day_index < DEADLINE_DAY:
            return (
                ("explore", "Seguir explorando hasta el miercoles"),
                ("submit", "Entregar ahora y cerrar Capitulo 1"),
            )
        return (
            ("submit", "Entregar tarea y cerrar Capitulo 1"),
            ("explore", "Esperar un poco mas"),
        )

    def _update_confirm_submit(self, inp: InputState) -> None:
        if "DPAD_UP" in inp.pressed or "DPAD_DOWN" in inp.pressed:
            self.confirm_submit_cursor = 1 - self.confirm_submit_cursor
        elif "B" in inp.pressed:
            self.mode = "play"
        elif "A" in inp.pressed or "START" in inp.pressed:
            opts = self._confirm_submit_options()
            action, _ = opts[self.confirm_submit_cursor]
            if action == "submit":
                self.flags["homework_submitted"] = True
                self._trigger_ending("ruta1_milagro", custom_note=self.pending_submit_message)
            else:
                self.mode = "play"

    def _pause_options(self) -> tuple[str, ...]:
        return ("Continuar", "Controles", "Guardar partida", "Cargar partida", "Volver al titulo", "Reiniciar", "Salir")

    def _update_pause(self, inp: InputState) -> None:
        if self.pause_confirm is not None:
            if "A" in inp.pressed:
                action = self.pause_confirm
                self.pause_confirm = None
                if action == "Volver al titulo":
                    self._reset_walk_anim()
                    self.toasts.clear()
                    self.title_cursor = 0
                    self.mode = "title"
                elif action == "Reiniciar":
                    self.reset_new_game()
                elif action == "Salir":
                    self.running = False
            elif "B" in inp.pressed or "START" in inp.pressed:
                self.pause_confirm = None
            return

        opts = self._pause_options()
        if "DPAD_UP" in inp.pressed:
            self.pause_cursor = (self.pause_cursor - 1) % len(opts)
        elif "DPAD_DOWN" in inp.pressed:
            self.pause_cursor = (self.pause_cursor + 1) % len(opts)
        elif "B" in inp.pressed or "START" in inp.pressed:
            self.mode = "play"
        elif "A" in inp.pressed:
            sel = opts[self.pause_cursor]
            if sel == "Continuar":
                self.mode = "play"
            elif sel == "Controles":
                self._open_controls("pause")
            elif sel == "Guardar partida":
                self._open_slots("save", "pause")
            elif sel == "Cargar partida":
                self._open_slots("load", "pause")
            elif sel in ("Volver al titulo", "Reiniciar", "Salir"):
                self.pause_confirm = sel

    def _update_slots(self, inp: InputState) -> None:
        if self.slots_delete_confirm is not None:
            if "A" in inp.pressed or "START" in inp.pressed:
                del_slot = self.slots_delete_confirm
                self.slots_delete_confirm = None
                if self.delete_slot(del_slot):
                    self.modal_status_text = f"Ranura {del_slot} borrada."
                    self.modal_status_color = UI_GREEN
                    self.modal_status_ttl = 2.4
                else:
                    self.modal_status_text = "No se pudo borrar la ranura."
                    self.modal_status_color = UI_RED
                    self.modal_status_ttl = 2.4
            elif "B" in inp.pressed:
                self.slots_delete_confirm = None
            return

        if "DPAD_UP" in inp.pressed:
            self.slots_cursor = (self.slots_cursor - 1) % SLOT_COUNT
        elif "DPAD_DOWN" in inp.pressed:
            self.slots_cursor = (self.slots_cursor + 1) % SLOT_COUNT
        elif "Y" in inp.pressed:
            slot_num = self.slots_cursor + 1
            if self.has_save(slot_num):
                self.slots_delete_confirm = slot_num
            else:
                self.modal_status_text = "Esa ranura ya está vacía."
                self.modal_status_color = UI_ORANGE
                self.modal_status_ttl = 2.2
        elif "B" in inp.pressed:
            self.mode = self.slots_return_mode
            if self.slots_return_mode == "title":
                opts = self._title_options()
                self.title_cursor = max(0, min(len(opts) - 1, self.title_cursor))
        elif "A" in inp.pressed or "START" in inp.pressed:
            slot_num = self.slots_cursor + 1
            if self.slots_action == "save":
                self.save_game(slot_num)
                self.mode = "play"
            elif self.slots_action == "load":
                if not self.has_save(slot_num):
                    self.modal_status_text = "Ranura vacia!"
                    self.modal_status_color = UI_ORANGE
                    self.modal_status_ttl = 2.4
                    return
                if self.load_game(slot_num):
                    self.mode = "play"
            elif self.slots_action == "new":
                self.active_slot = slot_num
                self.save_path = self.slot_path(slot_num)
                endings, medals, runs = self._read_slot_meta(slot_num)
                self.slot_endings_unlocked = endings
                self.slot_medals = medals
                self.slot_runs_completed = runs
                self.open_char_creator()

    def open_char_creator(self) -> None:
        self.toasts.clear()
        self.stat_popups.clear()
        self.modal_status_ttl = 0.0
        self.cc_cursor = 0
        self.cc_facing_idx = 3  # SE
        self.cc_walk_preview = False
        self.cc_walk_timer = 0.0
        self.cc_walk_step = 0
        self.cc_walk_frame = 0
        self.cc_kb_open = False
        self.cc_kb_row = 0
        self.cc_kb_col = 0
        if not self.player_name.strip():
            self.player_name = "Alex"
        self.cc_name_buf = self.player_name
        self.mode = "char_create"
        self._apply_player_appearance(DIRECTIONS_8[self.cc_facing_idx])

    def _confirm_char_create(self) -> None:
        name = self.player_name.strip()[:12]
        self.player_name = name if name else "Alex"
        self.cc_walk_preview = False
        self.cc_walk_frame = 0
        self._apply_player_appearance("SE")
        self.reset_new_game(preserve_slot_endings=True, preserve_player_profile=True)
        self.message_title = "CAPÍTULO 1: LA TAREA IMPOSIBLE"
        self.message_text = (
            f"¡Bienvenido, {self.player_name}! Correo urgente del Prof. Rigoberto Salgado ('El Filtro'): "
            "30 páginas de Metodología del Pensamiento Crítico, APA 9.ª edición, "
            "cero Wikipedia. Entrega: MIÉRCOLES 18:00.\n"
            "Tu archivo 'Ensayo_FINAL_v1.docx' solo tiene tu nombre. "
            "¿Lo sufres en tu laptop o buscas un plan B con Leo, Maya, Bruno y Valeria?"
        )
        self.mode = "message"

    def _randomize_player_appearance(self) -> None:
        self.player_skin_idx = random.randrange(len(PLAYER_SKIN_PRESETS))
        self.player_hair_style_idx = random.randrange(len(PLAYER_HAIR_STYLES))
        self.player_hair_color_idx = random.randrange(len(PLAYER_HAIR_COLORS))
        self.player_top_color_idx = random.randrange(len(PLAYER_TOP_COLORS))
        self.player_bottom_color_idx = random.randrange(len(PLAYER_BOTTOM_COLORS))
        self.player_accessory_idx = random.randrange(len(PLAYER_ACCESSORIES))
        self._apply_player_appearance(DIRECTIONS_8[self.cc_facing_idx])

    def _update_char_create(self, inp: InputState, dt: float = 0.0) -> None:
        if self.cc_walk_preview and dt > 0.0 and not self.cc_kb_open:
            self.cc_walk_timer += dt
            if self.cc_walk_timer >= WALK_STEP_INTERVAL:
                while self.cc_walk_timer >= WALK_STEP_INTERVAL:
                    self.cc_walk_timer -= WALK_STEP_INTERVAL
                    self.cc_walk_frame = _WALK_CYCLE_4[self.cc_walk_step % len(_WALK_CYCLE_4)]
                    self.cc_walk_step = (self.cc_walk_step + 1) % len(_WALK_CYCLE_4)
                self._replace_tex(
                    "cc_preview_tex",
                    build_player_full_preview(
                        self.player_appearance,
                        DIRECTIONS_8[self.cc_facing_idx],
                        self.cc_walk_frame,
                    ),
                )

        if self.cc_kb_open:
            rows = CHAR_KB_ROWS
            if "DPAD_UP" in inp.pressed:
                self.cc_kb_row = (self.cc_kb_row - 1) % len(rows)
            elif "DPAD_DOWN" in inp.pressed:
                self.cc_kb_row = (self.cc_kb_row + 1) % len(rows)
            elif "DPAD_LEFT" in inp.pressed:
                self.cc_kb_col = (self.cc_kb_col - 1) % len(rows[self.cc_kb_row])
            elif "DPAD_RIGHT" in inp.pressed:
                self.cc_kb_col = (self.cc_kb_col + 1) % len(rows[self.cc_kb_row])
            elif "Y" in inp.pressed:
                self.cc_name_buf = self.cc_name_buf[:-1]
            elif "B" in inp.pressed:
                self.cc_kb_open = False
            elif "START" in inp.pressed:
                clean = self.cc_name_buf.strip()[:12]
                self.player_name = clean if clean else "Alex"
                self.cc_kb_open = False
            elif "A" in inp.pressed:
                key = rows[self.cc_kb_row][self.cc_kb_col]
                if key == "BORR":
                    self.cc_name_buf = self.cc_name_buf[:-1]
                elif key == "CLR":
                    self.cc_name_buf = ""
                elif key == "ESP":
                    if len(self.cc_name_buf) < 12 and self.cc_name_buf and not self.cc_name_buf.endswith(" "):
                        self.cc_name_buf += " "
                elif key == "OK":
                    clean = self.cc_name_buf.strip()[:12]
                    self.player_name = clean if clean else "Alex"
                    self.cc_kb_open = False
                else:
                    if len(self.cc_name_buf) < 12:
                        ch = key if (not self.cc_name_buf or self.cc_name_buf.endswith(" ")) else key.lower()
                        self.cc_name_buf += ch
            return

        if "DPAD_UP" in inp.pressed:
            self.cc_cursor = (self.cc_cursor - 1) % 10
        elif "DPAD_DOWN" in inp.pressed:
            self.cc_cursor = (self.cc_cursor + 1) % 10
        elif "L1" in inp.pressed:
            self.cc_facing_idx = (self.cc_facing_idx - 1) % len(DIRECTIONS_8)
            wf = self.cc_walk_frame if self.cc_walk_preview else 0
            self._replace_tex(
                "cc_preview_tex",
                build_player_full_preview(self.player_appearance, DIRECTIONS_8[self.cc_facing_idx], wf),
            )
        elif "R1" in inp.pressed:
            self.cc_facing_idx = (self.cc_facing_idx + 1) % len(DIRECTIONS_8)
            wf = self.cc_walk_frame if self.cc_walk_preview else 0
            self._replace_tex(
                "cc_preview_tex",
                build_player_full_preview(self.player_appearance, DIRECTIONS_8[self.cc_facing_idx], wf),
            )
        elif "Y" in inp.pressed:
            self._randomize_player_appearance()
        elif "X" in inp.pressed:
            self.cc_walk_preview = not self.cc_walk_preview
            self.cc_walk_timer = 0.0
            self.cc_walk_step = 0
            self.cc_walk_frame = 1 if self.cc_walk_preview else 0
            self._replace_tex(
                "cc_preview_tex",
                build_player_full_preview(
                    self.player_appearance,
                    DIRECTIONS_8[self.cc_facing_idx],
                    self.cc_walk_frame,
                ),
            )
        elif "DPAD_LEFT" in inp.pressed or "DPAD_RIGHT" in inp.pressed:
            step = 1 if "DPAD_RIGHT" in inp.pressed else -1
            self._cycle_char_create_row(self.cc_cursor, step)
        elif "A" in inp.pressed:
            if self.cc_cursor == 0:
                self.cc_name_buf = self.player_name
                self.cc_kb_row = 0
                self.cc_kb_col = 0
                self.cc_kb_open = True
            elif self.cc_cursor == 9:
                self._confirm_char_create()
            else:
                self._cycle_char_create_row(self.cc_cursor, 1)
        elif "START" in inp.pressed:
            self._confirm_char_create()
        elif "B" in inp.pressed:
            self.cc_walk_preview = False
            self.mode = "slots"

    def _cycle_char_create_row(self, row: int, step: int) -> None:
        if row == 0:
            presets = PLAYER_NAME_PRESETS.get(self.player_gender, PLAYER_NAME_PRESETS["hombre"])
            idx = presets.index(self.player_name) if self.player_name in presets else 0
            self.player_name = presets[(idx + step) % len(presets)]
        elif row == 1:
            old_g = self.player_gender
            self.player_gender = "mujer" if old_g == "hombre" else "hombre"
            # Ajuste suave al peinado remasterizado por defecto de cada género
            if self.player_gender == "mujer" and self.player_hair_style_idx == 0:
                self.player_hair_style_idx = 3  # bob (melena remasterizada)
            elif self.player_gender == "hombre" and self.player_hair_style_idx == 3:
                self.player_hair_style_idx = 0  # messy (despeinado remasterizado)
        elif row == 2:
            self.player_skin_idx = (self.player_skin_idx + step) % len(PLAYER_SKIN_PRESETS)
        elif row == 3:
            self.player_hair_style_idx = (self.player_hair_style_idx + step) % len(PLAYER_HAIR_STYLES)
        elif row == 4:
            self.player_hair_color_idx = (self.player_hair_color_idx + step) % len(PLAYER_HAIR_COLORS)
        elif row == 5:
            self.player_outfit_idx = (self.player_outfit_idx + step) % len(PLAYER_OUTFITS)
            of_meta = PLAYER_OUTFITS[self.player_outfit_idx]
            self.player_top_color_idx = int(of_meta.get("top_color_idx", 0))
            self.player_bottom_color_idx = int(of_meta.get("bottom_color_idx", 0))
            self.player_accessory_idx = int(of_meta.get("accessory_idx", 0))
        elif row == 6:
            self.player_top_color_idx = (self.player_top_color_idx + step) % len(PLAYER_TOP_COLORS)
        elif row == 7:
            self.player_bottom_color_idx = (self.player_bottom_color_idx + step) % len(PLAYER_BOTTOM_COLORS)
        elif row == 8:
            self.player_accessory_idx = (self.player_accessory_idx + step) % len(PLAYER_ACCESSORIES)
        else:
            return
        self._apply_player_appearance(DIRECTIONS_8[self.cc_facing_idx])

    def _apply_outfit_preset(self, outfit_idx: int) -> None:
        self.player_outfit_idx = outfit_idx % len(PLAYER_OUTFITS)
        of_meta = PLAYER_OUTFITS[self.player_outfit_idx]
        self.player_top_color_idx = int(of_meta.get("top_color_idx", 0))
        self.player_bottom_color_idx = int(of_meta.get("bottom_color_idx", 0))
        self.player_accessory_idx = int(of_meta.get("accessory_idx", 0))

    def open_wardrobe(self) -> None:
        self.toasts.clear()
        self.stat_popups.clear()
        self.wardrobe_orig = (
            self.player_outfit_idx,
            self.player_hair_style_idx,
            self.player_hair_color_idx,
            self.player_top_color_idx,
            self.player_bottom_color_idx,
            self.player_accessory_idx,
        )
        self.wardrobe_tab = 0
        self.wardrobe_cursor = self.player_outfit_idx
        self.wardrobe_detail_cursor = 0
        self.wardrobe_facing_idx = 3  # SE
        self.mode = "wardrobe"
        self._replace_tex(
            "wardrobe_preview_tex",
            build_player_full_preview(self.player_appearance, DIRECTIONS_8[self.wardrobe_facing_idx], 0),
        )

    def _cycle_wardrobe_detail(self, row: int, step: int) -> None:
        if row == 0:
            self.player_hair_style_idx = (self.player_hair_style_idx + step) % len(PLAYER_HAIR_STYLES)
        elif row == 1:
            self.player_hair_color_idx = (self.player_hair_color_idx + step) % len(PLAYER_HAIR_COLORS)
        elif row == 2:
            self.player_top_color_idx = (self.player_top_color_idx + step) % len(PLAYER_TOP_COLORS)
        elif row == 3:
            self.player_bottom_color_idx = (self.player_bottom_color_idx + step) % len(PLAYER_BOTTOM_COLORS)
        elif row == 4:
            self.player_accessory_idx = (self.player_accessory_idx + step) % len(PLAYER_ACCESSORIES)
        self._apply_player_appearance(DIRECTIONS_8[self.wardrobe_facing_idx])

    def _update_wardrobe(self, inp: InputState) -> None:
        if "X" in inp.pressed:
            self.wardrobe_tab = 1 - self.wardrobe_tab
            return
        if "L1" in inp.pressed:
            self.wardrobe_facing_idx = (self.wardrobe_facing_idx - 1) % len(DIRECTIONS_8)
            self._replace_tex(
                "wardrobe_preview_tex",
                build_player_full_preview(self.player_appearance, DIRECTIONS_8[self.wardrobe_facing_idx], 0),
            )
            return
        if "R1" in inp.pressed:
            self.wardrobe_facing_idx = (self.wardrobe_facing_idx + 1) % len(DIRECTIONS_8)
            self._replace_tex(
                "wardrobe_preview_tex",
                build_player_full_preview(self.player_appearance, DIRECTIONS_8[self.wardrobe_facing_idx], 0),
            )
            return

        if "B" in inp.pressed:
            (
                self.player_outfit_idx,
                self.player_hair_style_idx,
                self.player_hair_color_idx,
                self.player_top_color_idx,
                self.player_bottom_color_idx,
                self.player_accessory_idx,
            ) = self.wardrobe_orig
            self.mode = "play"
            self._apply_player_appearance("SE")
            return

        if "A" in inp.pressed or "START" in inp.pressed:
            if self.wardrobe_tab == 0:
                self._apply_outfit_preset(self.wardrobe_cursor)
            self.mode = "play"
            self._apply_player_appearance("SE")
            of_name = PLAYER_OUTFITS[self.player_outfit_idx]["name"]
            daily_key = f"{self.day_index}:wardrobe_style"
            daily_uses = self.flags.setdefault("daily_uses", {})
            if int(daily_uses.get(daily_key, 0)) < 1:
                daily_uses[daily_key] = 1
                w_eff = {"charisma": 1, "mood": 4, "hygiene": 8, "time": 10}
                if self.has_upgrade("espejo_led"):
                    w_eff["mood"] += 4
                    w_eff["hygiene"] += 6
                self.add_toast(f"¡Look renovado: {of_name}! +1 Carisma", UI_GREEN)
                self.apply_effects(w_eff)
            else:
                self.add_toast(f"Outfit cambiado: {of_name}", UI_CYAN)
            return

        if self.wardrobe_tab == 0:
            if "DPAD_UP" in inp.pressed:
                self.wardrobe_cursor = (self.wardrobe_cursor - 1) % len(PLAYER_OUTFITS)
                self._apply_outfit_preset(self.wardrobe_cursor)
                self._apply_player_appearance(DIRECTIONS_8[self.wardrobe_facing_idx])
            elif "DPAD_DOWN" in inp.pressed:
                self.wardrobe_cursor = (self.wardrobe_cursor + 1) % len(PLAYER_OUTFITS)
                self._apply_outfit_preset(self.wardrobe_cursor)
                self._apply_player_appearance(DIRECTIONS_8[self.wardrobe_facing_idx])
            elif "DPAD_LEFT" in inp.pressed:
                self.wardrobe_facing_idx = (self.wardrobe_facing_idx - 1) % len(DIRECTIONS_8)
                self._replace_tex(
                    "wardrobe_preview_tex",
                    build_player_full_preview(self.player_appearance, DIRECTIONS_8[self.wardrobe_facing_idx], 0),
                )
            elif "DPAD_RIGHT" in inp.pressed:
                self.wardrobe_facing_idx = (self.wardrobe_facing_idx + 1) % len(DIRECTIONS_8)
                self._replace_tex(
                    "wardrobe_preview_tex",
                    build_player_full_preview(self.player_appearance, DIRECTIONS_8[self.wardrobe_facing_idx], 0),
                )
            elif "Y" in inp.pressed:
                self.player_hair_style_idx = (self.player_hair_style_idx + 1) % len(PLAYER_HAIR_STYLES)
                self._apply_player_appearance(DIRECTIONS_8[self.wardrobe_facing_idx])
        else:
            if "DPAD_UP" in inp.pressed:
                self.wardrobe_detail_cursor = (self.wardrobe_detail_cursor - 1) % 5
            elif "DPAD_DOWN" in inp.pressed:
                self.wardrobe_detail_cursor = (self.wardrobe_detail_cursor + 1) % 5
            elif "DPAD_LEFT" in inp.pressed:
                self._cycle_wardrobe_detail(self.wardrobe_detail_cursor, -1)
            elif "DPAD_RIGHT" in inp.pressed:
                self._cycle_wardrobe_detail(self.wardrobe_detail_cursor, 1)
            elif "Y" in inp.pressed:
                self._cycle_wardrobe_detail(self.wardrobe_detail_cursor, 1)

    def _update_ending(self, inp: InputState) -> None:
        if "Y" in inp.pressed:
            self.ending_show_teaser = not self.ending_show_teaser
        elif "A" in inp.pressed or "START" in inp.pressed:
            if not self.ending_show_teaser:
                self.ending_show_teaser = True
            else:
                self.title_cursor = 0
                self.ending_show_teaser = False
                self.mode = "title"
        elif "X" in inp.pressed:
            self.ending_show_teaser = False
            self.reset_new_game()
