"""Reloj, necesidades, finales, colisiones AABB, movimiento, eventos y dialogos."""
from __future__ import annotations

import math
import random
from typing import Any

from .constants import (
    ATTR_LABELS,
    BARISTA_MAX_SHIFTS_PER_DAY,
    DAYS,
    DAY_START_MINUTES,
    DEADLINE_DAY,
    DEADLINE_MINUTES,
    ENDINGS_META,
    FURNITURE_FOOTPRINTS,
    LOW_HUNGER_THRESHOLD,
    LOW_MOOD_THRESHOLD,
    NPC_HALF,
    PLAYER_HALF,
    UI_ACCENT,
    UI_CYAN,
    UI_GREEN,
    UI_ORANGE,
    UI_PINK,
    UI_RED,
    WALK_CLOCK_SECONDS_PER_MIN,
    WALK_FITNESS_SECONDS,
    WALK_STEP_INTERVAL,
    FloatingToast,
    InputState,
    StatPopup,
    _SCREEN_DIR_TO_FACING,
    _WALK_CYCLE_4,
)


class WorldGameplayMixin:
    """Mixin de SlackerUGame: Reloj, necesidades, finales, colisiones AABB, movimiento, eventos y dialogos."""

    def add_toast(self, text: str, color: tuple[int, int, int] = UI_ACCENT, ttl: float = 2.4) -> None:
        if self.mode in ("phone", "shop", "fridge"):
            self.modal_status_text = text
            self.modal_status_color = color
            self.modal_status_ttl = max(2.6, ttl)
            return
        self.toasts.append(FloatingToast(text=text, color=color, ttl=ttl))
        if len(self.toasts) > 4:
            self.toasts.pop(0)

    def push_stat_popup(
        self,
        items: list[tuple[str, str, tuple[int, int, int]]],
        ttl: float = 2.8,
    ) -> None:
        if not items:
            return
        self.stat_popups.append(StatPopup(items=list(items), ttl=ttl))
        if len(self.stat_popups) > 2:
            self.stat_popups.pop(0)

    def format_clock(self) -> str:
        day = DAYS[max(0, min(len(DAYS) - 1, self.day_index))]
        hh = (self.minutes // 60) % 24
        mm = self.minutes % 60
        return f"{day} {hh:02d}:{mm:02d}"

    def minutes_until_deadline(self) -> int:
        rem = (DEADLINE_DAY - self.day_index) * 24 * 60 + (DEADLINE_MINUTES - self.minutes)
        return max(0, rem)

    def is_past_deadline(self) -> bool:
        return self.day_index > DEADLINE_DAY or (
            self.day_index == DEADLINE_DAY and self.minutes >= DEADLINE_MINUTES
        )

    def _best_friend_summary(self) -> tuple[str, int]:
        candidates = [(nid, val) for nid, val in self.npc_affinity.items() if not self.npcs.get(nid, {}).get("is_faculty")]
        best_id, best_val = max(candidates, key=lambda kv: kv[1], default=("leo", 0))
        return str(self.npcs[best_id]["name"]) if best_id in self.npcs else best_id, int(best_val)

    def _top_tribe_summary(self) -> tuple[str, int]:
        best_tribe, best_val = max(self.tribe_rep.items(), key=lambda kv: kv[1], default=("Slackers", 0))
        return str(best_tribe), int(best_val)

    def _build_ending_epilogue(self, base_note: str, ending_id: str | None = None) -> str:
        parts = [base_note.strip()]
        faints = int(self.flags.get("faints_count", 0))
        rem_min = self.minutes_until_deadline()
        if faints == 0:
            if ending_id != "final5_reprobado":
                parts.append("Lograste cerrar sin desmayarte ni una vez.")
        elif faints == 1:
            parts.append("Sobreviviste con 1 desmayo frente al teclado.")
        else:
            parts.append(f"Sobreviviste a {faints} desmayos dignos de leyenda.")
        if self.stats.get("homework", 0) >= 100 and rem_min >= 60:
            hrs = rem_min // 60
            parts.append(f"¡Entregaste con {hrs}h de ventaja!")
        elif self.stats.get("homework", 0) >= 100:
            parts.append("Entregaste literalmente sobre la hora.")
        return " ".join(parts)

    def _trigger_ending(self, ending_id: str, custom_note: str | None = None) -> None:
        meta = ENDINGS_META.get(ending_id, ENDINGS_META["final5_reprobado"])
        eid = str(meta["id"])
        disk_endings, disk_medals, disk_runs = self._read_slot_meta(self.active_slot)
        unlocked = self._sanitize_endings_list(list(disk_endings) + list(self.slot_endings_unlocked))
        if eid not in unlocked:
            unlocked.append(eid)
        medals: list[str] = []
        for m in list(disk_medals) + list(self.slot_medals):
            if m not in medals:
                medals.append(m)
        medal = str(meta["medal"])
        if medal not in medals:
            medals.append(medal)
        self.slot_endings_unlocked = unlocked
        self.slot_medals = medals
        self.slot_runs_completed = max(int(disk_runs), int(self.slot_runs_completed)) + 1
        self.chapter_progress = {
            "current_chapter": 1,
            "cap1_last_ending": eid,
            "cap1_carryover": {
                "last_ending": eid,
                "ending_bonus": str(meta.get("carryover_bonus", "")),
                "money": int(self.stats.get("money", 0)),
                "attributes": dict(self.attributes),
                "owned_upgrades": list(self.flags.get("owned_upgrades", [])),
                "player_profile": self._export_player_profile(),
                "tribe_rep": dict(self.tribe_rep),
            },
        }
        self.ending_show_teaser = False
        self._persist_slot_endings(self.active_slot)
        self.profile["last_slot"] = self.active_slot
        self.save_profile()
        epilogue = self._build_ending_epilogue(custom_note or str(meta["description"]), ending_id=eid)
        self.current_ending = {
            **meta,
            "custom_note": epilogue,
        }
        self.toasts.clear()
        self.stat_popups.clear()
        self._reset_walk_anim()
        self._start_cap1_closing_cinematic(eid)

    def apply_effects(
        self,
        effects: dict,
        npc_id: str | None = None,
        is_study: bool = False,
        extra_popup_items: list[tuple[str, str, tuple[int, int, int]]] | None = None,
    ) -> None:
        low_hunger = self.stats["hunger"] <= LOW_HUNGER_THRESHOLD
        low_mood = self.stats["mood"] <= LOW_MOOD_THRESHOLD

        energy_delta = int(effects.get("energy", 0))
        hunger_delta = int(effects.get("hunger", 0))
        mood_delta = int(effects.get("mood", 0))
        hygiene_delta = int(effects.get("hygiene", -3 if is_study else 0))
        hw_delta = int(effects.get("homework", 0))
        money_delta = int(effects.get("money", 0))
        aff_delta = int(effects.get("affinity", 0)) if npc_id else 0

        hunger_triggered = False
        mood_triggered = False

        if low_hunger:
            if energy_delta < 0:
                energy_delta = min(int(math.floor(energy_delta * 1.5)), energy_delta - 4)
                hunger_triggered = True
            if hw_delta > 0:
                hunger_triggered = True

        if hw_delta > 0:
            intellect_bonus = max(0, (int(self.attributes.get("intellect", 1)) - 1) // 2)
            nerd_bonus = self.get_tribe_tier("Nerds")[1] if is_study else 0
            if is_study and (intellect_bonus > 0 or nerd_bonus > 0):
                hw_delta += intellect_bonus + nerd_bonus
            if self.stats["mood"] <= 0:
                hw_delta = max(2, hw_delta // 2)
                mood_triggered = True
            elif low_hunger or low_mood:
                mult = 1.0
                if low_hunger:
                    mult *= 0.7
                if low_mood:
                    mult *= 0.7
                    mood_triggered = True
                hw_delta = max(4, int(round(hw_delta * mult)))

        if npc_id and aff_delta > 0 and low_mood:
            aff_delta = max(1, int(round(aff_delta * 0.65)))
            mood_triggered = True
        elif low_mood and is_study:
            mood_triggered = True

        if npc_id and aff_delta > 0 and self.stats.get("hygiene", 100) <= 0:
            npc_tribe = self.npcs.get(npc_id, {}).get("tribe")
            if npc_tribe == "Populars":
                aff_delta = max(0, aff_delta - 5)
                self.add_toast("¡Higiene en 0! Valeria arruga la nariz", UI_ORANGE)

        if hunger_triggered:
            self.add_toast("Hambre! +ENE -rend.", UI_ORANGE)
        if mood_triggered:
            self.add_toast("Ánimo bajo! Rindes menos", UI_RED)

        popup_items: list[tuple[str, str, tuple[int, int, int]]] = []
        if extra_popup_items:
            popup_items.extend(extra_popup_items)

        deltas = (
            ("energy", energy_delta, "stat_energy", "Energía", UI_CYAN),
            ("hunger", hunger_delta, "stat_hunger", "Hambre", UI_GREEN),
            ("mood", mood_delta, "stat_mood", "Ánimo", UI_ACCENT),
            ("hygiene", hygiene_delta, "stat_hygiene", "Higiene", UI_CYAN),
            ("homework", hw_delta, "stat_homework", "Tarea", UI_GREEN),
            ("money", money_delta, "hud_dollar", "$", UI_ACCENT),
        )
        for key, delta, icon_kind, label, col in deltas:
            if delta == 0:
                continue
            if key == "money":
                self.stats[key] = max(0, self.stats[key] + delta)
                txt = f"+${delta}" if delta > 0 else f"-${abs(delta)}"
                popup_items.append((icon_kind, txt, col if delta > 0 else UI_RED))
            else:
                self.stats[key] = max(0, min(100, self.stats.get(key, 0) + delta))
                sign = "+" if delta > 0 else ""
                popup_items.append((icon_kind, f"{sign}{delta} {label}", col if delta > 0 else UI_RED))

        for attr_key, attr_short, attr_col in ATTR_LABELS:
            ad = int(effects.get(attr_key, 0))
            if ad != 0:
                cur_a = int(self.attributes.get(attr_key, 1))
                new_a = max(1, min(10, cur_a + ad))
                if new_a != cur_a:
                    self.attributes[attr_key] = new_a
                    popup_items.append(("star_full", f"+{new_a - cur_a} {attr_short}", attr_col))

        if npc_id and "affinity" in effects and aff_delta != 0:
            self.npc_affinity[npc_id] = max(0, min(100, self.npc_affinity.get(npc_id, 0) + aff_delta))
            sign = "+" if aff_delta > 0 else ""
            npc_name = self.npcs[npc_id]["name"]
            popup_items.append((
                "heart_full" if aff_delta > 0 else "heart_empty",
                f"{sign}{aff_delta} {npc_name}",
                UI_PINK if aff_delta > 0 else UI_RED,
            ))

        if npc_id and "tribe_rep" in effects:
            tribe = self.npcs[npc_id]["tribe"]
            delta = int(effects["tribe_rep"])
            if delta != 0 and tribe in self.tribes_meta:
                self.tribe_rep[tribe] = max(0, min(100, self.tribe_rep.get(tribe, 0) + delta))
                sign = "+" if delta > 0 else ""
                tcol = tuple(self.tribes_meta[tribe]["color"]) if delta > 0 else UI_RED
                popup_items.append((f"tribe_{tribe}", f"{sign}{delta} {tribe}", tcol))

        self.push_stat_popup(popup_items)

        dt_min = int(effects.get("time", 0))
        if dt_min > 0:
            self.advance_time(dt_min)

    def _wake_up_in_dorm(self) -> None:
        self.room_id = "dorm"
        self.px, self.py = 3.0, 3.0
        self.facing = "SE"
        self._reset_walk_anim()
        self.active_bark_npc = None
        self.active_bark_ttl = 0.0
        self._get_room_visual("dorm")

    def can_trigger_route2_nerd(self) -> bool:
        return (
            self.npc_affinity.get("maya", 0) >= 40
            and self.tribe_rep.get("Nerds", 0) >= 30
            and self.stats.get("homework", 0) >= 75
        )

    def can_trigger_route3_espresso(self) -> bool:
        return (
            int(self.flags.get("barista_shifts", 0)) >= 2
            and self.npc_affinity.get("bruno", 0) >= 45
            and self.tribe_rep.get("Hippies", 0) >= 35
            and self.count_item("ensayo_reciclado") >= 1
        )

    def can_trigger_route4_slacker(self) -> bool:
        return (
            self.count_item("pase_vip") >= 1
            and self.npc_affinity.get("leo", 0) >= 35
            and self.npc_affinity.get("valeria", 0) >= 35
        )

    def _resolve_deadline(self) -> None:
        if self.stats.get("homework", 0) >= 100 or self.flags.get("homework_submitted"):
            self.flags["homework_submitted"] = True
            self._trigger_ending(
                "ruta1_milagro",
                custom_note=(
                    "Llego el miercoles a las 18:00 y tu tarea ya estaba al 100%! "
                    "La entrega se envio justo a tiempo."
                ),
            )
        elif self.can_trigger_route2_nerd():
            self._trigger_ending("ruta2_nerd")
        elif self.can_trigger_route3_espresso():
            self._trigger_ending("ruta3_espresso")
        elif self.can_trigger_route4_slacker():
            self._trigger_ending("ruta4_slacker")
        else:
            self._trigger_ending("final5_reprobado")

    def advance_time(self, delta_minutes: int) -> None:
        if self.mode == "ending":
            return
        if self.mode == "event" and self.active_event and self.active_event.get("transition_to_ending"):
            return
        self.minutes += delta_minutes
        self._sync_npc_schedules()

        if self.is_past_deadline():
            self._resolve_deadline()
            return

        if self.stats["energy"] <= 0:
            self.flags["faints_count"] = int(self.flags.get("faints_count", 0)) + 1
            hw_loss = 6 if self.stats.get("homework", 0) > 0 else 0
            if hw_loss > 0:
                self.stats["homework"] = max(0, self.stats["homework"] - hw_loss)
            hw_note = f" Cerraste el archivo sin guardar (-{hw_loss}% TAR)." if hw_loss > 0 else ""
            if self.minutes < 19 * 60 + 30:
                self.minutes += 240
                if self.is_past_deadline():
                    self._resolve_deadline()
                    return
                self.stats["energy"] = 45
                self.stats["mood"] = max(0, self.stats["mood"] - 15)
                self.stats["hunger"] = max(0, self.stats["hunger"] - 15)
                self._wake_up_in_dorm()
                self.message_title = "DESMAYO DE SUENO!"
                self.message_text = (
                    "Tu energia llego a 0 y te desplomaste. Perdiste 4 horas y "
                    f"despertaste en el Cuarto 204 con hambre y mal humor!{hw_note}"
                )
                self.mode = "message"
            else:
                self.day_index += 1
                self.minutes = DAY_START_MINUTES
                if self.day_index > DEADLINE_DAY:
                    self._resolve_deadline()
                    return
                self.stats["energy"] = 62
                self.stats["mood"] = max(0, self.stats["mood"] - 15)
                self.stats["hunger"] = max(0, self.stats["hunger"] - 15)
                self._wake_up_in_dorm()
                self.message_title = "DESMAYO DE SUENO!"
                self.message_text = (
                    "Tu energia llego a 0 ya entrada la noche. Dormiste de golpe "
                    f"hasta las 08:30 del dia siguiente en el Cuarto 204!{hw_note}"
                )
                self.mode = "message"
            return

        if self.minutes >= 23 * 60 + 30:
            self.day_index += 1
            self.minutes = DAY_START_MINUTES
            if self.day_index > DEADLINE_DAY:
                self._resolve_deadline()
                return
            self.stats["energy"] = max(68, self.stats["energy"])
            self.stats["hunger"] = max(0, self.stats["hunger"] - 14)
            self._wake_up_in_dorm()
            self.message_title = "NUEVO DÍA EN SLACKER U"
            if self.day_index == 1:
                self.message_text = (
                    "Te venció el sueño y amaneces el MARTES a las 08:30 en el Cuarto 204. "
                    "Los grupos de WhatsApp ya huelen a pánico: mañana a las 18:00 cierra el portal "
                    "del Prof. Salgado."
                )
            else:
                self.message_text = (
                    "Te venció el sueño y amaneces el MIÉRCOLES a las 08:30 en el Cuarto 204. "
                    "Hoy es el día del juicio final: a las 18:00 en punto 'El Filtro' cierra entregas."
                )
            self.mode = "message"

    def _furniture_aabb(self, furn: dict) -> tuple[float, float, float, float]:
        fw, fd = FURNITURE_FOOTPRINTS.get(furn["kind"], (0.75, 0.75))
        if furn.get("flip_x"):
            fw, fd = fd, fw
        fx = float(furn["x"])
        fy = float(furn["y"])
        return (fx - fw * 0.5, fy - fd * 0.5, fx + fw * 0.5, fy + fd * 0.5)

    def _npc_aabb(self, npc: dict) -> tuple[float, float, float, float]:
        nx = float(npc["x"])
        ny = float(npc["y"])
        return (nx - NPC_HALF, ny - NPC_HALF, nx + NPC_HALF, ny + NPC_HALF)

    def _dog_aabb(self) -> tuple[float, float, float, float]:
        half = 0.26
        return (self.dog_x - half, self.dog_y - half, self.dog_x + half, self.dog_y + half)

    @staticmethod
    def _aabb_overlap(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> bool:
        return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]

    @staticmethod
    def _dist_point_to_aabb(px: float, py: float, box: tuple[float, float, float, float]) -> float:
        cx = max(box[0], min(px, box[2]))
        cy = max(box[1], min(py, box[3]))
        return math.hypot(px - cx, py - cy)

    def can_walk_to(self, nx: float, ny: float) -> bool:
        room = self.rooms[self.room_id]
        # Borde interior de la sala (tile 0 va de -0.5 a +0.5; tile w-1 va de w-1.5 a w-0.5)
        if nx - PLAYER_HALF < -0.45 or ny - PLAYER_HALF < -0.45:
            return False
        if nx + PLAYER_HALF > room["width"] - 0.55 or ny + PLAYER_HALF > room["height"] - 0.55:
            return False

        pbox = (nx - PLAYER_HALF, ny - PLAYER_HALF, nx + PLAYER_HALF, ny + PLAYER_HALF)
        for furn in room.get("furniture", []):
            if not self._is_furniture_active(furn):
                continue
            if self._aabb_overlap(pbox, self._furniture_aabb(furn)):
                return False
        for npc in self.npcs.values():
            if npc["room"] == self.room_id and self._aabb_overlap(pbox, self._npc_aabb(npc)):
                return False
        if self._is_tuesday_dog_visible() and self._aabb_overlap(pbox, self._dog_aabb()):
            return False
        return True

    def find_nearest_interactable(self) -> tuple[str, dict] | None:
        """Busca el NPC, puerta o mueble interactivo más cercano al jugador."""
        best_dist = 0.95
        best: tuple[str, dict] | None = None

        # 1) Puertas (si estás parado sobre o junto al tapete)
        room = self.rooms[self.room_id]
        for door in room.get("doors", []):
            d = math.hypot(self.px - float(door["x"]), self.py - float(door["y"]))
            if d < 0.85 and d < best_dist:
                best_dist = d
                best = ("door", door)

        # 2) NPCs en la sala (distancia al borde del avatar)
        for npc in self.npcs.values():
            if npc["room"] != self.room_id:
                continue
            d = self._dist_point_to_aabb(self.px, self.py, self._npc_aabb(npc))
            if d < 0.90 and d < best_dist:
                best_dist = d
                best = ("npc", npc)

        # 2b) Perrito del campus (martes por la mañana en la Explanada)
        if self._is_tuesday_dog_visible():
            d = self._dist_point_to_aabb(self.px, self.py, self._dog_aabb())
            if d < 0.90 and d < best_dist:
                best_dist = d
                best = (
                    "dog",
                    {
                        "id": "dog",
                        "name": "Perrito del campus",
                        "action": (
                            "Saludar al perrito"
                            if not self.flags.get("event_tuesday_dog")
                            else "Acariciar al perrito"
                        ),
                    },
                )

        # 3) Muebles interactivos (distancia al borde real del mueble)
        for furn in room.get("furniture", []):
            if not furn.get("action") or not self._is_furniture_active(furn):
                continue
            d = self._dist_point_to_aabb(self.px, self.py, self._furniture_aabb(furn))
            if d < 0.85 and d < best_dist:
                best_dist = d
                best = ("furniture", furn)

        return best

    def _update_play(self, inp: InputState, dt: float) -> None:
        if "START" in inp.pressed:
            self._reset_walk_anim()
            self.toasts.clear()
            self.stat_popups.clear()
            self.pause_cursor = 0
            self.pause_confirm = None
            self.mode = "pause"
            return
        if "X" in inp.pressed:
            self._reset_walk_anim()
            self.toasts.clear()
            self.stat_popups.clear()
            self.modal_status_ttl = 0.0
            self.bp_holding = None
            self.phone_opt_confirm = None
            if self.phone_tab == 0:
                self._mark_messages_seen()
            self.mode = "phone"
            return
        if "MAP" in inp.pressed or "L1" in inp.pressed:
            self._reset_walk_anim()
            self.open_world_map()
            return
        if "Y" in inp.pressed:
            self._reset_walk_anim()
            self._open_controls("play")
            return

        # Movimiento isométrico alineado a pantalla (cruceta intuitiva; flanco garantiza paso en toque corto)
        sx = (1 if (inp.right or "DPAD_RIGHT" in inp.pressed) else 0) - (1 if (inp.left or "DPAD_LEFT" in inp.pressed) else 0)
        sy = (1 if (inp.down or "DPAD_DOWN" in inp.pressed) else 0) - (1 if (inp.up or "DPAD_UP" in inp.pressed) else 0)

        if sx != 0 or sy != 0:
            # Convertir dirección de pantalla (sx, sy) a grilla (gx, gy):
            # +sx -> (+gx, -gy) ; +sy -> (+gx, +gy)
            dgx = float(sx + sy)
            dgy = float(sy - sx)
            length = math.hypot(dgx, dgy)
            if length > 0:
                dgx /= length
                dgy /= length
            fit_bonus = min(0.8, max(0, int(self.attributes.get("fitness", 1)) - 1) * 0.12)
            speed = (2.9 + fit_bonus) * dt
            nx = self.px + dgx * speed
            ny = self.py + dgy * speed

            if self.can_walk_to(nx, ny):
                self.px, self.py = nx, ny
            elif self.can_walk_to(nx, self.py):
                self.px = nx
            elif self.can_walk_to(self.px, ny):
                self.py = ny

            # Orientación directa a 8 direcciones a partir del vector de pantalla (sx, sy)
            self.facing = _SCREEN_DIR_TO_FACING.get((sx, sy), "SE")

            # Reloj lento al caminar (+1 min cada WALK_CLOCK_SECONDS_PER_MIN)
            self._walk_clock_accum += dt
            while self._walk_clock_accum >= WALK_CLOCK_SECONDS_PER_MIN:
                self._walk_clock_accum -= WALK_CLOCK_SECONDS_PER_MIN
                self.advance_time(1)
                if self.mode != "play":
                    break

            # Pequeño progreso de Fitness al caminar (máx 1 vez/día)
            fit_key = f"{self.day_index}:walk_fitness"
            daily_uses = self.flags.setdefault("daily_uses", {})
            if int(daily_uses.get(fit_key, 0)) < 1:
                self._walk_fitness_accum += dt
                if self._walk_fitness_accum >= WALK_FITNESS_SECONDS:
                    self._walk_fitness_accum = 0.0
                    daily_uses[fit_key] = 1
                    cur_f = int(self.attributes.get("fitness", 1))
                    if cur_f < 10:
                        self.attributes["fitness"] = cur_f + 1
                        self.push_stat_popup([("star_full", "+1 FIT", (72, 198, 98))])
                        self.add_toast("¡Buen cardio! +1 Fitness", UI_GREEN)

            frames = self._get_char_frames("player", self.facing)
            n_frames = len(frames)
            if n_frames <= 1:
                self._reset_walk_anim()
            else:
                self.walk_timer += dt
                while self.walk_timer >= WALK_STEP_INTERVAL:
                    self.walk_timer -= WALK_STEP_INTERVAL
                    if n_frames >= 4:
                        self.walk_frame = _WALK_CYCLE_4[self._walk_step % len(_WALK_CYCLE_4)]
                        self._walk_step = (self._walk_step + 1) % len(_WALK_CYCLE_4)
                    else:
                        self.walk_frame = (self.walk_frame + 1) % n_frames
                if self.walk_frame >= n_frames:
                    self.walk_frame = 0
        else:
            self._reset_walk_anim()

        # Animación del perrito del campus (cola, respiración y mirada hacia el jugador)
        if self._is_tuesday_dog_visible():
            dist_dog = math.hypot(self.px - self.dog_x, self.py - self.dog_y)
            fps = 7.5 if dist_dog < 2.2 else 4.5
            self.dog_anim_timer += dt * fps
            self.dog_anim_frame = int(self.dog_anim_timer) % 4
            if dist_dog < 2.8:
                self.dog_facing = "SE" if self.px >= self.dog_x else "SW"

        # Globos ambientales estilo Habbo
        self._update_barks(dt)

        # Interacción con [A]
        if "A" in inp.pressed:
            target = self.find_nearest_interactable()
            if target is not None:
                self._interact_with(target[0], target[1])

    def _update_barks(self, dt: float) -> None:
        if self.mode != "play":
            self.active_bark_npc = None
            self.active_bark_ttl = 0.0
            return
        # Ocultar barks automáticamente cuando el jugador está junto a un NPC listo para hablar
        target = self.find_nearest_interactable()
        if target is not None and target[0] == "npc":
            self.active_bark_npc = None
            self.active_bark_ttl = 0.0
            return
        if self.active_bark_ttl > 0:
            self.active_bark_ttl -= dt
            if self.active_bark_ttl <= 0:
                self.active_bark_npc = None
                self.active_bark_ttl = 0.0
            return
        room_npcs = [n for n in self.npcs.values() if n["room"] == self.room_id and n.get("barks")]
        if not room_npcs:
            return
        self.bark_timer -= dt
        if self.bark_timer <= 0:
            # Espaciado de 7 a 9 segundos entre barks (7.0, 7.5, 8.0, 8.5, 9.0)
            self.bark_timer = 7.0 + (self._bark_counter % 5) * 0.5
            npc = room_npcs[self._bark_counter % len(room_npcs)]
            barks = npc["barks"]
            self.active_bark_npc = npc["id"]
            self.active_bark_text = barks[(self._bark_counter // len(room_npcs)) % len(barks)]
            self.active_bark_ttl = 3.2
            self._bark_counter += 1

    def _event_conditions_met(self, conds: dict[str, Any]) -> bool:
        """Evaluador genérico de condiciones para disparadores circunstanciales (Cap. 1 y Cap. 2+)."""
        if not isinstance(conds, dict):
            return False
        if "room" in conds and self.room_id != str(conds["room"]):
            return False
        if "day" in conds and self.day_index != int(conds["day"]):
            return False
        if "min_day" in conds and self.day_index < int(conds["min_day"]):
            return False
        if "max_day" in conds and self.day_index > int(conds["max_day"]):
            return False
        if "min_minutes" in conds and self.minutes < int(conds["min_minutes"]):
            return False
        if "max_minutes" in conds and self.minutes > int(conds["max_minutes"]):
            return False
        req_talked = conds.get("talked_npcs")
        if req_talked:
            talked_set = set(self.flags.get("talked_npcs", []))
            for nid in req_talked:
                if str(nid) not in talked_set:
                    return False
        req_aff = conds.get("min_npc_affinity")
        if isinstance(req_aff, dict):
            for nid, min_val in req_aff.items():
                if int(self.npc_affinity.get(str(nid), 0)) < int(min_val):
                    return False
        req_rep = conds.get("min_tribe_rep")
        if isinstance(req_rep, dict):
            for tname, min_val in req_rep.items():
                if int(self.tribe_rep.get(str(tname), 0)) < int(min_val):
                    return False
        for fl in conds.get("required_flags", []) or []:
            if not self.flags.get(str(fl)):
                return False
        for fl in conds.get("forbidden_flags", []) or []:
            if self.flags.get(str(fl)):
                return False
        return True

    def _set_event_camera_focus(self, focus: tuple[float, float] | None) -> None:
        if focus is not None:
            self.camera_focus_target = (float(focus[0]), float(focus[1]))
            self.camera_smooth_active = True
        else:
            self.camera_focus_target = None
            if self.camera_pos is not None:
                self.camera_smooth_active = True

    def _apply_event_emotes(self, emotes: dict[str, tuple[str, float]] | None) -> None:
        if not emotes:
            return
        for actor_id, spec in emotes.items():
            if isinstance(spec, (tuple, list)) and len(spec) >= 2:
                sym, ttl = str(spec[0]), float(spec[1])
            else:
                sym, ttl = str(spec), 1.8
            self.event_emotes[str(actor_id)] = {"symbol": sym, "ttl": max(0.2, ttl)}

    def _apply_event_facings(self, facings: dict[str, str] | None) -> None:
        if not facings:
            return
        for actor_id, face in facings.items():
            aid = str(actor_id)
            fdir = str(face)
            if aid == "player":
                self.facing = fdir
            elif aid == "dog":
                self.dog_facing = "SE" if fdir in ("SE", "E", "S", "NE") else "SW"
            elif aid in self.npcs:
                self.npcs[aid]["facing"] = fdir

    def _actor_pos(self, actor_id: str) -> tuple[float, float] | None:
        if actor_id == "player":
            return (self.px, self.py)
        if actor_id == "dog":
            return (self.dog_x, self.dog_y)
        npc = self.npcs.get(actor_id)
        if npc is not None:
            return (float(npc["x"]), float(npc["y"]))
        return None

    def _set_actor_pos(
        self,
        actor_id: str,
        x: float,
        y: float,
        facing: str | None = None,
        walk_frame: int | None = None,
    ) -> None:
        if actor_id == "player":
            self.px = float(x)
            self.py = float(y)
            if facing is not None:
                self.facing = str(facing)
            if walk_frame is not None:
                self.walk_frame = int(walk_frame)
        elif actor_id == "dog":
            self.dog_x = float(x)
            self.dog_y = float(y)
            if facing is not None:
                self.dog_facing = "SE" if str(facing) in ("SE", "E", "S", "NE") else "SW"
            if walk_frame is not None:
                self.dog_anim_frame = int(walk_frame) % 4
        elif actor_id in self.npcs:
            self.npcs[actor_id]["x"] = float(x)
            self.npcs[actor_id]["y"] = float(y)
            if facing is not None:
                self.npcs[actor_id]["facing"] = str(facing)
            if walk_frame is not None:
                self.npc_walk_frames[actor_id] = int(walk_frame)

    @staticmethod
    def _dir_from_delta(dx: float, dy: float, fallback: str = "SE") -> str:
        if abs(dx) < 1e-4 and abs(dy) < 1e-4:
            return fallback
        if abs(dx) >= abs(dy):
            return "SE" if dx >= 0 else "NW"
        return "SW" if dy >= 0 else "NE"

    def _start_cinematic_event(
        self,
        ev: dict[str, Any],
        actor_restore: dict[str, dict[str, Any]] | None = None,
    ) -> None:
        self.active_bark_npc = None
        self.active_bark_ttl = 0.0
        self.npc_walk_frames = {}
        self.event_emotes = {}
        self._event_actor_restore = dict(actor_restore or {})
        self.active_event = ev
        self.event_cursor = 0
        self.event_reply = ""
        self.event_choreo_idx = 0
        self.event_choreo_timer = 0.0
        self.event_choreo_starts = {}
        self.event_dialogue_idx = 0
        self.mode = "event"
        if ev.get("choreo_steps"):
            self.event_stage = "choreo"
            self._begin_choreo_step(0)
        elif ev.get("dialogue_lines"):
            self.event_stage = "dialogue"
            self._enter_event_dialogue_line(0)
        elif ev.get("choices"):
            self.event_stage = "choices"
        else:
            self._finish_event()

    def _begin_choreo_step(self, idx: int) -> None:
        ev = self.active_event
        if not ev:
            return
        steps = ev.get("choreo_steps", [])
        if idx >= len(steps):
            self.npc_walk_frames.clear()
            if ev.get("dialogue_lines"):
                self.event_stage = "dialogue"
                self._enter_event_dialogue_line(0)
            elif ev.get("choices"):
                self.event_stage = "choices"
            else:
                self._finish_event()
            return
        self.event_choreo_idx = idx
        self.event_choreo_timer = 0.0
        self.event_choreo_starts = {}
        step = steps[idx]
        if "focus" in step:
            self._set_event_camera_focus(step["focus"])
        self._apply_event_facings(step.get("facings"))
        self._apply_event_emotes(step.get("emotes"))
        for mv in step.get("moves", []):
            aid = str(mv["actor"])
            pos = self._actor_pos(aid)
            if pos is not None:
                self.event_choreo_starts[aid] = pos

    def _finish_choreo_step(self, step: dict[str, Any]) -> None:
        for mv in step.get("moves", []):
            aid = str(mv["actor"])
            tx, ty = mv["to"]
            self._set_actor_pos(aid, float(tx), float(ty), mv.get("facing"), 0)
        self._apply_event_facings(step.get("end_facings"))
        self._apply_event_emotes(step.get("end_emotes"))

    def _enter_event_dialogue_line(self, idx: int) -> None:
        ev = self.active_event
        if not ev:
            return
        lines = ev.get("dialogue_lines", [])
        if idx >= len(lines):
            if ev.get("choices"):
                self.event_stage = "choices"
            else:
                self._finish_event()
            return
        self.event_dialogue_idx = idx
        line = lines[idx]
        if ev.get("transition_to_ending") or line.get("clear_emotes"):
            self.event_emotes.clear()
        if "focus" in line:
            self._set_event_camera_focus(line["focus"])
        self._apply_event_facings(line.get("facings"))
        self._apply_event_emotes(line.get("emotes"))

    def _finish_event(self) -> None:
        ev = self.active_event
        transition_to_ending = bool(ev and ev.get("transition_to_ending"))
        # Restaurar actores temporales/coreografiados limpiamente sin atascar al jugador
        for aid, snap in self._event_actor_restore.items():
            if aid == "dog":
                self.dog_x = float(snap["x"])
                self.dog_y = float(snap["y"])
                self.dog_facing = str(snap["facing"])
            elif aid in self.npcs:
                self.npcs[aid]["room"] = str(snap["room"])
                self.npcs[aid]["x"] = float(snap["x"])
                self.npcs[aid]["y"] = float(snap["y"])
                self.npcs[aid]["facing"] = str(snap["facing"])
        self._event_actor_restore = {}
        self.npc_walk_frames.clear()
        self.event_emotes.clear()
        self.active_event = None
        self.event_stage = "choices"
        self._set_event_camera_focus(None)
        self._sync_npc_schedules()
        if transition_to_ending:
            self.mode = "ending"
            return
        # Evitar solape accidental si un NPC restaurado coincidiera con el jugador
        if not self.can_walk_to(self.px, self.py):
            for ox, oy in ((0.0, 0.7), (0.0, -0.7), (-0.7, 0.0), (0.7, 0.0), (0.7, 0.7), (-0.7, -0.7)):
                if self.can_walk_to(self.px + ox, self.py + oy):
                    self.px += ox
                    self.py += oy
                    break
        self.mode = "play"

    def _build_cap1_closing_lines(self, ending_id: str) -> list[dict[str, Any]]:
        pname = (self.player_name or "Novato").strip() or "Novato"
        shared: list[dict[str, Any]] = [
            {
                "speaker": "salgado",
                "name": "PROF. SALGADO",
                "tribe": "Facultad",
                "focus": (4.2, 2.6),
                "facings": {
                    "salgado": "SW",
                    "player": "NE",
                    "leo": "NE",
                    "maya": "NW",
                    "bruno": "SE",
                    "valeria": "NW",
                },
                "emotes": {"salgado": ("!", 2.4)},
                "text": (
                    "Silencio en la Cafetería. Ya tengo las calificaciones definitivas "
                    "de la 'Tarea Imposible' de Metodología."
                ),
            },
            {
                "speaker": "maya",
                "name": "MAYA",
                "tribe": "Nerds",
                "focus": (4.9, 2.6),
                "facings": {"maya": "NW", "salgado": "SE"},
                "emotes": {"maya": ("star", 2.4)},
                "text": (
                    "¡Diez redondo y cero observaciones en formato APA! "
                    "Hasta mis gráficas salieron con mención honorífica."
                ),
            },
            {
                "speaker": "leo",
                "name": "LEO",
                "tribe": "Slackers",
                "focus": (3.4, 3.2),
                "facings": {"leo": "NE", "salgado": "SW"},
                "emotes": {"leo": ("star", 2.4)},
                "text": (
                    "¡SÍ! Seis punto cero quirúrgico. Ni una décima de más, "
                    "ni un segundo de sueño desperdiciado."
                ),
            },
            {
                "speaker": "bruno",
                "name": "BRUNO",
                "tribe": "Hippies",
                "focus": (3.1, 2.5),
                "facings": {"bruno": "SE", "salgado": "NW"},
                "emotes": {"bruno": ("heart", 2.4)},
                "text": (
                    "El profe dijo que mi ensayo olía a grano tostado e incienso... "
                    "pero me puso 8.5 por autenticidad orgánica."
                ),
            },
            {
                "speaker": "valeria",
                "name": "VALERIA",
                "tribe": "Populars",
                "focus": (4.9, 3.2),
                "facings": {"valeria": "NW", "salgado": "SE"},
                "emotes": {"valeria": ("heart", 2.4)},
                "text": (
                    "Con un buen título y mi mejor sonrisa le negocié dos décimas extra. "
                    "Un 9 muy digno, ¿no creen?"
                ),
            },
        ]

        verdicts: dict[str, list[dict[str, Any]]] = {
            "ruta1_milagro": [
                {
                    "speaker": "salgado",
                    "name": "PROF. SALGADO",
                    "tribe": "Facultad",
                    "focus": (4.2, 2.7),
                    "facings": {"salgado": "SW", "player": "NE"},
                    "emotes": {"salgado": ("star", 2.5)},
                    "text": (
                        f"Y ahora, el turno de {pname}. Treinta páginas completas en APA "
                        "perfecto y entregado a tiempo."
                    ),
                },
                {
                    "speaker": "salgado",
                    "name": "PROF. SALGADO",
                    "tribe": "Facultad",
                    "focus": (4.2, 2.7),
                    "emotes": {"salgado": ("star", 2.5), "player": ("star", 2.5)},
                    "text": (
                        "No creí verlo en primer semestre... 10 redondo. "
                        "Te recomiendo para la beca inicial y honores en el Capítulo 2."
                    ),
                },
                {
                    "speaker": "maya",
                    "name": "MAYA",
                    "tribe": "Nerds",
                    "focus": (4.7, 2.8),
                    "facings": {"maya": "SW", "player": "SE"},
                    "emotes": {"maya": ("heart", 2.5), "player": ("star", 2.2)},
                    "text": (
                        f"¡Aplausos, {pname}! Con ese respeto académico, "
                        "en el Capítulo 2 te van a abrir todas las puertas del campus."
                    ),
                },
            ],
            "ruta2_nerd": [
                {
                    "speaker": "salgado",
                    "name": "PROF. SALGADO",
                    "tribe": "Facultad",
                    "focus": (4.2, 2.7),
                    "facings": {"salgado": "SW", "player": "NE"},
                    "emotes": {"salgado": ("?", 2.5)},
                    "text": (
                        f"Pasemos a {pname}. Gráficas impecables, bibliografía quirúrgica "
                        "y mi rúbrica secreta seguida al pie de la letra."
                    ),
                },
                {
                    "speaker": "salgado",
                    "name": "PROF. SALGADO",
                    "tribe": "Facultad",
                    "focus": (4.2, 2.7),
                    "emotes": {"salgado": ("?", 2.5), "player": ("...", 2.2)},
                    "text": (
                        "Demasiado decente para un novato... sospechoso. "
                        "Pero las reglas son las reglas: 10 aprobado."
                    ),
                },
                {
                    "speaker": "maya",
                    "name": "MAYA",
                    "tribe": "Nerds",
                    "focus": (4.7, 2.8),
                    "facings": {"maya": "SW", "player": "SE"},
                    "emotes": {"maya": ("star", 2.5), "player": ("star", 2.2)},
                    "text": (
                        f"Gran jugada, {pname}. El Club Nerd ya te apartó mesa y "
                        "ventaja de Intelecto para arrancar el Capítulo 2."
                    ),
                },
            ],
            "ruta3_espresso": [
                {
                    "speaker": "salgado",
                    "name": "PROF. SALGADO",
                    "tribe": "Facultad",
                    "focus": (4.2, 2.7),
                    "facings": {"salgado": "SW", "player": "NE"},
                    "emotes": {"salgado": ("?", 2.5)},
                    "text": (
                        f"Veamos el ensayo de {pname}... estructura reciclada, sí, "
                        "pero bien maquillado y con un aroma a espresso inconfundible."
                    ),
                },
                {
                    "speaker": "bruno",
                    "name": "BRUNO",
                    "tribe": "Hippies",
                    "focus": (3.3, 2.5),
                    "facings": {"bruno": "SE", "salgado": "NW"},
                    "emotes": {"bruno": ("heart", 2.5), "salgado": ("!", 2.0)},
                    "text": (
                        "Profe, cortesía de la barra: un café doble recién molido "
                        "por nuestro mejor barista ejecutivo del turno."
                    ),
                },
                {
                    "speaker": "salgado",
                    "name": "PROF. SALGADO",
                    "tribe": "Facultad",
                    "focus": (4.2, 2.7),
                    "facings": {"salgado": "SW", "player": "NE"},
                    "emotes": {"salgado": ("star", 2.5), "player": ("star", 2.3)},
                    "text": (
                        f"Mmm... excelente cuerpo. Sello de aprobado, {pname}. "
                        "Guarda esas propinas: tu negocio cafetero pesará en el Cap. 2."
                    ),
                },
            ],
            "ruta4_slacker": [
                {
                    "speaker": "salgado",
                    "name": "PROF. SALGADO",
                    "tribe": "Facultad",
                    "focus": (4.2, 2.7),
                    "facings": {"salgado": "SW", "player": "NE"},
                    "emotes": {"salgado": ("!", 2.5)},
                    "text": (
                        f"¿Y el ensayo de {pname}? Aquí solo viene un Pase VIP "
                        "de coordinación y el plan improvisado de Leo..."
                    ),
                },
                {
                    "speaker": "valeria",
                    "name": "VALERIA",
                    "tribe": "Populars",
                    "focus": (4.9, 3.2),
                    "facings": {"valeria": "NW", "salgado": "SE"},
                    "emotes": {"valeria": ("star", 2.5), "salgado": ("?", 2.0)},
                    "text": (
                        "Profe, el archivo está en validación ejecutiva. "
                        "Si firma de recibido hoy, nos ahorramos todos el trámite."
                    ),
                },
                {
                    "speaker": "salgado",
                    "name": "PROF. SALGADO",
                    "tribe": "Facultad",
                    "focus": (4.2, 2.7),
                    "facings": {"salgado": "SW", "player": "NE"},
                    "emotes": {"salgado": ("...", 2.4), "leo": ("star", 2.4)},
                    "text": (
                        "Tsk... firmado de recibido sin abrir el archivo. "
                        "Pero te voy a vigilar muy de cerca en el próximo capítulo."
                    ),
                },
                {
                    "speaker": "leo",
                    "name": "LEO",
                    "tribe": "Slackers",
                    "focus": (3.4, 3.2),
                    "facings": {"leo": "SE", "player": "SW"},
                    "emotes": {"leo": ("star", 2.5), "player": ("star", 2.5)},
                    "text": (
                        f"¡LEYENDA SLACKER, {pname}! Cero estudio y 100% labia. "
                        "Entras al Capítulo 2 directo al salón de la fama."
                    ),
                },
            ],
            "final5_reprobado": [
                {
                    "speaker": "salgado",
                    "name": "PROF. SALGADO",
                    "tribe": "Facultad",
                    "focus": (4.2, 2.7),
                    "facings": {"salgado": "SW", "player": "NE"},
                    "emotes": {"salgado": ("...", 2.5), "player": ("...", 2.5)},
                    "text": (
                        f"Silencio, por favor. {pname}: dieron las 18:00 y tu portal "
                        "entregó 'Ensayo_FINAL_v1.docx' completamente en blanco."
                    ),
                },
                {
                    "speaker": "salgado",
                    "name": "PROF. SALGADO",
                    "tribe": "Facultad",
                    "focus": (4.2, 2.7),
                    "emotes": {"salgado": ("!", 2.5)},
                    "text": (
                        "Reprobado. No pongas esa cara: nos vemos el sábado "
                        "a primera hora en el examen extraordinario."
                    ),
                },
                {
                    "speaker": "leo",
                    "name": "LEO",
                    "tribe": "Slackers",
                    "focus": (3.4, 3.2),
                    "facings": {"leo": "SE", "player": "SW"},
                    "emotes": {"leo": ("heart", 2.5), "player": ("...", 2.2)},
                    "text": (
                        f"Tranqui, {pname}, yo voy por mi cuarto extra. "
                        "Sobrevivir al sábado te da colmillo de sobra para el Cap. 2."
                    ),
                },
            ],
        }
        return shared + verdicts.get(ending_id, verdicts["final5_reprobado"])

    def _start_cap1_closing_cinematic(self, ending_id: str) -> None:
        # Si había un evento previo activo, restaurar sus actores antes de montar la escena de cierre
        if self._event_actor_restore:
            for aid, snap in self._event_actor_restore.items():
                if aid == "dog":
                    self.dog_x = float(snap["x"])
                    self.dog_y = float(snap["y"])
                    self.dog_facing = str(snap["facing"])
                elif aid in self.npcs:
                    self.npcs[aid]["room"] = str(snap["room"])
                    self.npcs[aid]["x"] = float(snap["x"])
                    self.npcs[aid]["y"] = float(snap["y"])
                    self.npcs[aid]["facing"] = str(snap["facing"])
            self._event_actor_restore = {}

        # Mover la puesta en escena a la Cafetería (área central despejada, sin muebles ni puerta)
        self.room_id = "cafe"
        self._get_room_visual("cafe")
        self.room_flash_ttl = 0.0
        self.camera_focus_target = None
        self.camera_pos = None
        self.camera_smooth_active = False

        cast_ids = ("salgado", "leo", "maya", "bruno", "valeria")
        actor_restore: dict[str, dict[str, Any]] = {}
        for nid in cast_ids:
            npc = self.npcs.get(nid)
            if npc is not None:
                actor_restore[nid] = {
                    "room": str(npc["room"]),
                    "x": float(npc["x"]),
                    "y": float(npc["y"]),
                    "facing": str(npc.get("facing", "SW")),
                }

        # Posiciones caminables en abanico despejado en `cafe` (sin solapes visuales con Salgado ni muebles)
        staging = {
            "salgado": (3.4, 1.4, "SE"),
            "bruno": (2.4, 2.0, "SE"),
            "maya": (5.7, 2.6, "NW"),
            "leo": (2.8, 3.5, "NE"),
            "valeria": (5.3, 4.1, "NW"),
        }
        for nid, (nx, ny, nf) in staging.items():
            if nid in self.npcs:
                self.npcs[nid]["room"] = "cafe"
                self.npcs[nid]["x"] = nx
                self.npcs[nid]["y"] = ny
                self.npcs[nid]["facing"] = nf

        self.px = 4.0
        self.py = 3.6
        self.facing = "NE"
        self.walk_frame = 0

        ev = {
            "id": f"cap1_closing_{ending_id}",
            "title": "CIERRE DEL CAPÍTULO 1 — ENTREGA DE NOTAS",
            "transition_to_ending": True,
            "ending_id": ending_id,
            "choreo_steps": [
                {
                    "duration": 0.70,
                    "focus": (4.2, 2.6),
                    "emotes": {"salgado": ("!", 1.5)},
                    "moves": [
                        {"actor": "salgado", "to": (4.1, 2.0), "facing": "SE"},
                    ],
                },
                {
                    "duration": 0.45,
                    "focus": (4.2, 2.7),
                    "facings": {
                        "salgado": "SW",
                        "player": "NE",
                        "leo": "NE",
                        "maya": "NW",
                        "bruno": "SE",
                        "valeria": "NW",
                    },
                    "emotes": {"leo": ("...", 1.3), "maya": ("!", 1.3)},
                },
            ],
            "dialogue_lines": self._build_cap1_closing_lines(ending_id),
            "choices": [],
        }
        self._start_cinematic_event(ev, actor_restore=actor_restore)

    def _start_tuesday_dog_event(self) -> None:
        if self.flags.get("event_tuesday_dog"):
            self.dog_facing = "SE" if self.px >= self.dog_x else "SW"
            self.message_title = "PERRITO DEL CAMPUS"
            self.message_text = (
                "¡Guau! El perrito mueve la cola feliz al verte otra vez bajo el sol de la Explanada."
            )
            self.mode = "message"
            return

        dog_face = "SE" if self.px >= self.dog_x else "SW"
        self.dog_facing = dog_face
        self.flags["event_tuesday_dog"] = True
        dog_restore = {
            "dog": {"x": self.dog_x, "y": self.dog_y, "facing": dog_face},
        }
        # Acercamiento corto del perrito hacia el jugador sin solaparse
        dx = self.px - self.dog_x
        dy = self.py - self.dog_y
        dist = math.hypot(dx, dy)
        step_scale = min(0.24, max(0.0, dist - 0.55)) / dist if dist > 0.55 else 0.0
        target_dx = self.dog_x + dx * step_scale
        target_dy = self.dog_y + dy * step_scale
        focus_pt = ((self.px + self.dog_x) * 0.5, (self.py + self.dog_y) * 0.5)

        has_snack = any(self.is_snack_item(e["item_id"]) for e in self.backpack_items)
        snack_opt = {
            "text": "Compartir un snack" + (" (1 mochila)" if has_snack else " (agua fresca)"),
            "reply": "¡Mueve la cola como helicóptero! Hasta los Hippies aplauden tu buena vibra.",
            "reply_speaker": "dog",
            "reply_name": "PERRITO DEL CAMPUS",
            "reply_emotes": {"dog": ("heart", 2.5), "player": ("star", 2.0)},
            "consume_snack": has_snack,
            "effects": {"mood": 24, "charisma": 1, "time": 15},
            "tribe_bonus": ("Hippies", 12),
        }
        ev = {
            "id": "event_tuesday_dog",
            "title": "EVENTO: PERRITO EN LA EXPLANADA",
            "desc": (
                "Un perrito universitario con collar rojo se te acerca moviendo la cola "
                "bajo el sol de martes por la mañana. Parece ser el verdadero dueño del campus."
            ),
            "choreo_steps": [
                {
                    "duration": 0.55,
                    "focus": focus_pt,
                    "facings": {"dog": dog_face},
                    "emotes": {"dog": ("!", 0.6)},
                    "moves": [{"actor": "dog", "to": (target_dx, target_dy), "facing": dog_face}],
                    "end_emotes": {"dog": ("heart", 1.8)},
                },
            ],
            "dialogue_lines": [
                {
                    "speaker": "dog",
                    "name": "PERRITO DEL CAMPUS",
                    "text": "¡Guau! Un perrito universitario con collar rojo se te acerca moviendo la cola bajo el sol de la Explanada.",
                    "emotes": {"dog": ("heart", 2.2)},
                },
                {
                    "speaker": "player",
                    "name": self.player_name.upper(),
                    "text": "Parece ser el verdadero dueño del campus... y claramente espera atención.",
                    "emotes": {"player": ("?", 1.8)},
                },
            ],
            "choices": [
                {
                    "text": "Acariciarlo un rato",
                    "reply": "Se echa panza arriba y te reinicia las ganas de terminar el ensayo (+1 Carisma).",
                    "reply_speaker": "dog",
                    "reply_name": "PERRITO DEL CAMPUS",
                    "reply_emotes": {"dog": ("heart", 2.5), "player": ("heart", 2.0)},
                    "effects": {"mood": 16, "charisma": 1, "time": 10},
                },
                snack_opt,
                {
                    "text": "Tomarle foto para el campus",
                    "reply": "Tu historia del perrito explota en likes universitarios (+10 Populars).",
                    "reply_speaker": "player",
                    "reply_name": self.player_name.upper(),
                    "reply_emotes": {"player": ("star", 2.4), "dog": ("!", 2.0)},
                    "effects": {"mood": 10, "time": 10},
                    "tribe_bonus": ("Populars", 10),
                },
            ],
        }
        self._start_cinematic_event(ev, actor_restore=dog_restore)

    def _start_cafe_clash_event(self) -> None:
        self.flags["event_cafe_clash"] = True
        maya = self.npcs["maya"]
        valeria = self.npcs["valeria"]
        bruno = self.npcs["bruno"]
        actor_restore = {
            "maya": {
                "room": str(maya["room"]),
                "x": float(maya["x"]),
                "y": float(maya["y"]),
                "facing": str(maya.get("facing", "SW")),
            },
            "valeria": {
                "room": str(valeria["room"]),
                "x": float(valeria["x"]),
                "y": float(valeria["y"]),
                "facing": str(valeria.get("facing", "SW")),
            },
            "bruno": {
                "room": str(bruno["room"]),
                "x": float(bruno["x"]),
                "y": float(bruno["y"]),
                "facing": str(bruno.get("facing", "SE")),
            },
        }
        # Colocación inicial limpia en pasillo central de Cafetería (sin muebles ni puerta)
        maya["room"] = "cafe"
        maya["x"] = 3.1
        maya["y"] = 3.4
        maya["facing"] = "SE"
        valeria["room"] = "cafe"
        valeria["x"] = 5.9
        valeria["y"] = 3.4
        valeria["facing"] = "SW"

        ev = {
            "id": "event_cafe_clash",
            "title": "EVENTO: DEBATE EN LA CAFETERÍA",
            "desc": (
                "Maya y Valeria discuten si la rúbrica de Salgado vale la pena o si "
                "todo se resuelve con carisma y un buen café. Todos te voltean a ver."
            ),
            "choreo_steps": [
                {
                    "duration": 0.65,
                    "focus": (4.5, 3.4),
                    "emotes": {"maya": ("!", 1.4), "valeria": ("?", 1.4)},
                    "moves": [
                        {"actor": "maya", "to": (4.0, 3.4), "facing": "SE"},
                        {"actor": "valeria", "to": (5.0, 3.4), "facing": "SW"},
                    ],
                },
            ],
            "dialogue_lines": [
                {
                    "speaker": "maya",
                    "name": "MAYA",
                    "tribe": "Nerds",
                    "text": "¡Sin formato APA y fuentes académicas, Salgado ni siquiera abre el ensayo, Valeria!",
                    "emotes": {"maya": ("!", 2.0)},
                },
                {
                    "speaker": "valeria",
                    "name": "VALERIA",
                    "tribe": "Populars",
                    "text": "Ay, Maya, relájate. Un buen título, carisma y un café a tiempo resuelven medio semestre.",
                    "emotes": {"valeria": ("?", 2.0)},
                },
                {
                    "speaker": "maya",
                    "name": "MAYA",
                    "tribe": "Nerds",
                    "text": "A ver, tú que vienes llegando: ¿de qué lado estás en este debate?",
                    "facings": {"maya": "SW", "valeria": "SW"},
                    "emotes": {"maya": ("...", 1.8), "valeria": ("!", 1.8)},
                },
            ],
            "choices": [
                {
                    "text": "Apoyar a Maya (equipo APA)",
                    "reply": "Maya sonríe victoriosa y te pasa un dato de formato (+10 Nerds, +1 INT).",
                    "reply_speaker": "maya",
                    "reply_name": "MAYA",
                    "reply_tribe": "Nerds",
                    "reply_facings": {"maya": "SE", "valeria": "SW"},
                    "reply_emotes": {"maya": ("star", 2.6), "valeria": ("...", 2.0)},
                    "effects": {"intellect": 1, "mood": 4, "time": 10},
                    "tribe_bonus": ("Nerds", 10),
                    "npc_bonus": ("maya", 8),
                },
                {
                    "text": "Apoyar a Valeria (equipo carisma)",
                    "reply": "Valeria te choca los cinco; media cafetería se ríe (+10 Populars, +1 CAR).",
                    "reply_speaker": "valeria",
                    "reply_name": "VALERIA",
                    "reply_tribe": "Populars",
                    "reply_facings": {"valeria": "SW", "maya": "SE"},
                    "reply_emotes": {"valeria": ("heart", 2.6), "maya": ("...", 2.0)},
                    "effects": {"charisma": 1, "mood": 6, "time": 10},
                    "tribe_bonus": ("Populars", 10),
                    "npc_bonus": ("valeria", 8),
                },
                {
                    "text": "Paz, café y cero pleitos",
                    "reply": "Bruno aplaude y Leo asiente desde lejos. ¡Diplomacia de alto nivel!",
                    "reply_speaker": "bruno",
                    "reply_name": "BRUNO",
                    "reply_tribe": "Hippies",
                    "reply_focus": (2.5, 2.5),
                    "reply_facings": {"bruno": "SE", "maya": "NW", "valeria": "NW"},
                    "reply_emotes": {"bruno": ("heart", 2.6), "maya": ("star", 2.0), "valeria": ("star", 2.0)},
                    "effects": {"mood": 8, "time": 10},
                    "tribe_bonus": ("Slackers", 8),
                    "extra_tribe": ("Hippies", 8),
                },
            ],
        }
        self._start_cinematic_event(ev, actor_restore=actor_restore)

    def _check_room_events(self) -> None:
        if self.mode != "play":
            return
        # Disparadores circunstanciales declarativos (Cap. 1: solo Debate en Cafetería; extensible Cap. 2+)
        room_events = (
            {
                "id": "event_cafe_clash",
                "conditions": {
                    "room": "cafe",
                    "min_minutes": 12 * 60,
                    "talked_npcs": ["maya", "valeria"],
                    "forbidden_flags": ["event_cafe_clash"],
                },
                "starter": self._start_cafe_clash_event,
            },
        )
        for spec in room_events:
            if self._event_conditions_met(spec["conditions"]):
                spec["starter"]()
                return

    def _update_event(self, inp: InputState, dt: float = 0.033) -> None:
        ev = self.active_event
        if not ev:
            self.mode = "play"
            return

        # Actualizar TTL de gestos flotantes
        for aid in list(self.event_emotes.keys()):
            self.event_emotes[aid]["ttl"] -= dt
            if self.event_emotes[aid]["ttl"] <= 0:
                del self.event_emotes[aid]

        # Animar la cola del perrito durante su evento
        if ev.get("id") == "event_tuesday_dog":
            self.dog_anim_timer += dt * 7.5
            self.dog_anim_frame = int(self.dog_anim_timer) % 4

        if self.event_stage == "choreo":
            steps = ev.get("choreo_steps", [])
            if self.event_choreo_idx >= len(steps):
                self._begin_choreo_step(len(steps))
                return
            step = steps[self.event_choreo_idx]
            dur = max(0.05, float(step.get("duration", 0.5)))
            if "A" in inp.pressed:
                self._finish_choreo_step(step)
                self._begin_choreo_step(self.event_choreo_idx + 1)
                return
            self.event_choreo_timer += dt
            t = min(1.0, self.event_choreo_timer / dur)
            walk_seq = (1, 0, 2, 0)
            w_idx = walk_seq[int(self.event_choreo_timer * 8.0) % len(walk_seq)]
            for mv in step.get("moves", []):
                aid = str(mv["actor"])
                sx, sy = self.event_choreo_starts.get(aid, self._actor_pos(aid) or (0.0, 0.0))
                tx, ty = float(mv["to"][0]), float(mv["to"][1])
                nx = sx + (tx - sx) * t
                ny = sy + (ty - sy) * t
                fdir = self._dir_from_delta(tx - sx, ty - sy, str(mv.get("facing", "SE")))
                self._set_actor_pos(aid, nx, ny, fdir, w_idx if t < 1.0 else 0)
            if t >= 1.0:
                self._finish_choreo_step(step)
                self._begin_choreo_step(self.event_choreo_idx + 1)
            return

        if self.event_stage == "dialogue":
            if "A" in inp.pressed:
                self._enter_event_dialogue_line(self.event_dialogue_idx + 1)
            return

        if self.event_stage == "choices":
            choices = ev["choices"]
            if "DPAD_UP" in inp.pressed:
                self.event_cursor = (self.event_cursor - 1) % len(choices)
            elif "DPAD_DOWN" in inp.pressed:
                self.event_cursor = (self.event_cursor + 1) % len(choices)
            elif "A" in inp.pressed:
                ch = choices[self.event_cursor]
                if ch.get("consume_snack"):
                    sn = next((e for e in self.backpack_items if self.is_snack_item(e["item_id"])), None)
                    if sn is not None:
                        self.remove_backpack_uid(int(sn["uid"]))
                self.event_reply = str(ch["reply"])
                ev["_reply_choice"] = ch
                if "reply_focus" in ch:
                    self._set_event_camera_focus(ch["reply_focus"])
                self._apply_event_facings(ch.get("reply_facings"))
                self._apply_event_emotes(ch.get("reply_emotes"))
                self.event_stage = "reply"
                extra_pop: list[tuple[str, str, tuple[int, int, int]]] = []
                for tb_key in ("tribe_bonus", "extra_tribe"):
                    tb = ch.get(tb_key)
                    if tb and tb[0] in self.tribes_meta:
                        tname, tdelta = tb
                        self.tribe_rep[tname] = max(0, min(100, self.tribe_rep.get(tname, 0) + int(tdelta)))
                        extra_pop.append((f"tribe_{tname}", f"+{tdelta} {tname}", tuple(self.tribes_meta[tname]["color"])))
                nb = ch.get("npc_bonus")
                if nb and nb[0] in self.npcs:
                    nid, ndelta = nb
                    self.npc_affinity[nid] = max(0, min(100, self.npc_affinity.get(nid, 0) + int(ndelta)))
                    extra_pop.append(("heart_full", f"+{ndelta} {self.npcs[nid]['name']}", UI_PINK))
                self.apply_effects(ch.get("effects", {}), extra_popup_items=extra_pop or None)
            return

        # Etapa "reply" (reacción / remate)
        if "A" in inp.pressed or "B" in inp.pressed or "START" in inp.pressed:
            self._finish_event()

    def _interact_with(self, kind: str, obj: dict) -> None:
        if kind == "door":
            self.room_id = obj["target_room"]
            self.px = float(obj["target_x"])
            self.py = float(obj["target_y"])
            self.active_bark_npc = None
            self.active_bark_ttl = 0.0
            self.camera_focus_target = None
            self.camera_pos = None
            self.camera_smooth_active = False
            self._sync_npc_schedules()
            self._get_room_visual(self.room_id)
            self.room_flash_ttl = 1.8
            self._check_room_events()
            return

        if kind == "dog":
            self._start_tuesday_dog_event()
            return

        if kind == "npc":
            npc_id = obj["id"]
            self.active_npc_id = npc_id
            self.active_bark_npc = None
            self.active_bark_ttl = 0.0
            talked_list = self.flags.setdefault("talked_npcs", [])
            if isinstance(talked_list, list) and npc_id not in talked_list:
                talked_list.append(npc_id)
            day_key = f"{self.day_index}:{npc_id}"
            talked = self.flags.setdefault("npc_talked_days", {})
            dlgs = obj.get("dialogues", [])
            dlg = dlgs[min(self.day_index, len(dlgs) - 1)]
            base_choices = [dict(ch) for ch in dlg.get("choices", [])]

            special_choice: dict[str, Any] | None = None
            if npc_id == "maya" and self.can_trigger_route2_nerd():
                special_choice = {
                    "text": "Entregar proyecto con Club Nerd (Final 2)",
                    "reply": (
                        "¡Rúbrica verificada y bibliografía sin Wikipedia! Con nuestras gráficas y tu borrador, "
                        "el Prof. Salgado va a sospechar… pero no tendrá excusa para no ponernos 10."
                    ),
                    "effects": {"trigger_ending": "ruta2_nerd"},
                }
            elif npc_id == "bruno" and self.can_trigger_route3_espresso():
                special_choice = {
                    "text": "Cerrar entrega gourmet con Ensayo (Final 3)",
                    "reply": (
                        "¡Paz, espresso y un ensayo legendario maquillado con aroma a grano tostado! "
                        "Cuando 'El Filtro' abra esto junto a su café doble, nos gradúa por aplausos."
                    ),
                    "effects": {"trigger_ending": "ruta3_espresso"},
                }
            elif npc_id in ("leo", "valeria") and self.can_trigger_route4_slacker():
                special_choice = {
                    "text": "Activar excusa VIP legendaria (Final 4)",
                    "reply": (
                        "¡El plan maestro está listo! Con el Pase VIP, la distracción de Leo y el chisme "
                        "estratégico de Valeria, Salgado va a firmar de recibido sin abrir el PDF."
                    ),
                    "effects": {"trigger_ending": "ruta4_slacker"},
                }

            if npc_id == "bruno":
                shifts_used = int(self.flags.get("daily_uses", {}).get(f"{self.day_index}:barista_shift", 0))
                shifts_left = max(0, BARISTA_MAX_SHIFTS_PER_DAY - shifts_used)
                already_chatted = bool(talked.get(day_key))
                for ch in base_choices:
                    eff = ch.get("effects", {})
                    if "start_minigame" in eff:
                        suffix = f" ({shifts_left}/2 hoy)" if shifts_left > 0 else " (Agotado hoy)"
                        ch["text"] = str(ch["text"]) + suffix
                    elif "open_shop" not in eff and already_chatted:
                        ch["text"] = str(ch["text"]) + " (Ya charlamos hoy)"
                        ch["is_cooldown"] = True

            has_functional = any(
                "start_minigame" in ch.get("effects", {}) or "open_shop" in ch.get("effects", {})
                for ch in base_choices
            )
            self.pending_post_dialogue = None
            if not has_functional and talked.get(day_key):
                if special_choice is not None:
                    self.dialogue_text = "Tienes todo listo para cerrar el Capitulo 1!"
                    self.dialogue_choices = [special_choice]
                    self.dialogue_stage = "choices"
                    self.dialogue_cursor = 0
                    self.mode = "dialogue"
                    return
                self.dialogue_text = str(
                    obj.get(
                        "cooldown_reply",
                        "Ya platicamos hoy! Sigue dandole a la tarea y manana seguimos.",
                    )
                )
                self.dialogue_choices = []
                self.dialogue_stage = "reply"
                self.dialogue_cursor = 0
                self.mode = "dialogue"
                return

            if special_choice is not None:
                base_choices.append(special_choice)
            if npc_id == "salgado":
                hw = self.stats.get("homework", 0)
                if hw >= 100:
                    greet = "¡Milagro en el campus! Me aparece su archivo al 100%. Vaya a su laptop en Cuarto 204 y súbalo antes de las 18:00."
                elif hw >= 50:
                    greet = f"Lleva {hw}% de avance. No es pésimo, pero tampoco se confíe: el miércoles a las 18:00 no hay prórroga."
                elif hw > 0:
                    greet = f"¿Solo {hw}% del ensayo? Con ese ritmo nos vemos muy pronto en el extraordinario."
                else:
                    greet = "0% de avance en 'Ensayo_FINAL_v1.docx'. ¿Piensa entregar su nombre en fuente 72?"
                self.dialogue_text = greet
            else:
                self.dialogue_text = dlg["greeting"]
            self.dialogue_choices = base_choices
            self.dialogue_stage = "choices"
            self.dialogue_cursor = 0
            self.mode = "dialogue"
            return

        if kind == "furniture":
            if (bool(obj.get("submit_action")) or obj.get("id") == "my_desk") and self.stats["homework"] >= 100:
                self.pending_submit_message = obj.get("submit_message")
                self.confirm_submit_cursor = 0
                self.toasts.clear()
                self.mode = "confirm_submit"
                return

            if obj.get("open_fridge"):
                self.open_fridge()
                return

            if obj.get("open_wardrobe"):
                self.open_wardrobe()
                return

            if obj.get("clutter_item_id"):
                cid = str(obj["clutter_item_id"])
                cost = int(obj.get("clutter_energy_cost", 6))
                ctime = int(obj.get("clutter_time", 5))
                if self.stats["energy"] <= cost:
                    self.message_title = "SIN ENERGÍA"
                    self.message_text = "Estás demasiado cansado para levantar esto ahora. Descansa o toma un café primero."
                    self.mode = "message"
                    return
                if not self.add_item(cid, 1):
                    self.message_title = "MOCHILA LLENA"
                    self.message_text = (
                        "No te cabe en la mochila 6x4. Tira la basura que traes en el bote del Cuarto 204 "
                        "o acomoda tus cosas antes de recoger más."
                    )
                    self.mode = "message"
                    return
                picked = self.flags.setdefault("picked_clutter", [])
                if isinstance(picked, list) and obj["id"] not in picked:
                    picked.append(obj["id"])
                self.message_title = obj["label"].upper()
                self.message_text = str(obj.get("message", "Lo guardas en tu mochila. Tíralo en el bote de basura."))
                self.mode = "message"
                self.apply_effects({"energy": -cost, "hygiene": -2, "time": ctime})
                return

            if obj.get("is_trash_bin"):
                trash_entries = [e for e in self.backpack_items if self.items_by_id.get(e["item_id"], {}).get("category") == "trash"]
                if not trash_entries:
                    picked = self.flags.get("picked_clutter", [])
                    self.message_title = "BOTE DE BASURA"
                    if isinstance(picked, list) and len(picked) >= 3:
                        self.message_text = "¡Tu Cuarto 204 ya brilla! Hasta tu mamá sospecharía que estás estudiando."
                    else:
                        self.message_text = "No traes basura en la mochila. Recoge las latas, ropa o caja del suelo y vuelve aquí."
                    self.mode = "message"
                    return
                count_t = len(trash_entries)
                for e in trash_entries:
                    self.remove_backpack_uid(int(e["uid"]))
                self.flags["trashed_clutter_count"] = int(self.flags.get("trashed_clutter_count", 0)) + count_t
                eff: dict[str, int] = {"mood": 6 * count_t, "time": 5}
                picked = self.flags.get("picked_clutter", [])
                if isinstance(picked, list) and len(picked) >= 3 and not self.flags.get("dorm_clean"):
                    self.flags["dorm_clean"] = True
                    eff["mood"] += 10
                    eff["charisma"] = 1
                    msg = f"¡Tiraste {count_t} cosa(s)! ¡Cuarto 204 limpio por fin! (+1 Carisma, +{eff['mood']} Ánimo)"
                else:
                    msg = f"Tiraste {count_t} objeto(s) de basura y liberaste espacio en tu mochila 6x4."
                self.message_title = "BOTE DE BASURA"
                self.message_text = msg
                self.mode = "message"
                self.apply_effects(eff)
                return

            if obj.get("is_tekko_console"):
                daily_limit = int(obj.get("daily_limit", 2))
                daily_key = f"{self.day_index}:{obj['id']}"
                daily_uses = self.flags.setdefault("daily_uses", {})
                used_today = int(daily_uses.get(daily_key, 0))
                if used_today >= daily_limit:
                    self.message_title = obj["label"].upper()
                    self.message_text = obj.get("limit_message", "Ya jugaste suficiente hoy!")
                    self.mode = "message"
                    return
                daily_uses[daily_key] = used_today + 1
                eff_t = dict(obj.get("effects", {"mood": 16, "energy": -6, "time": 25}))
                if self.has_upgrade("cartucho_tekko"):
                    eff_t["mood"] = int(eff_t.get("mood", 16)) + 8
                if used_today == 0:
                    eff_t["streetwise"] = 1
                self.message_title = obj["label"].upper()
                extra_txt = " (¡con Cartucho Retro!)" if self.has_upgrade("cartucho_tekko") else ""
                self.message_text = str(obj.get("message", "Buena partida en tu TEKKO.")) + extra_txt
                self.mode = "message"
                self.apply_effects(eff_t)
                return

            if obj.get("open_shop"):
                self.open_shop(str(obj["open_shop"]))
                return

            stock_limit = int(obj.get("stock_limit", 0))
            stock_uses = self.flags.setdefault("stock_uses", {})
            if stock_limit > 0 and int(stock_uses.get(obj["id"], 0)) >= stock_limit:
                self.message_title = obj["label"].upper()
                self.message_text = obj.get(
                    "limit_message",
                    "Ya no queda nada aqui. Busca en la cafeteria!",
                )
                self.mode = "message"
                return

            daily_limit = int(obj.get("daily_limit", 0))
            daily_key = f"{self.day_index}:{obj['id']}"
            daily_uses = self.flags.setdefault("daily_uses", {})
            if daily_limit > 0 and int(daily_uses.get(daily_key, 0)) >= daily_limit:
                self.message_title = obj["label"].upper()
                self.message_text = obj.get(
                    "limit_message",
                    "Ya usaste esto por hoy. Vuelve manana!",
                )
                self.mode = "message"
                return

            effects = obj.get("effects", {})
            is_study = (
                bool(obj.get("is_study"))
                or obj.get("id") in ("my_desk", "cafe_table_1", "cafe_table_2")
                or int(effects.get("homework", 0)) > 0
            )
            if is_study and self.stats["homework"] < 100 and self.stats["hunger"] <= 0:
                self.message_title = "¡MUCHA HAMBRE!"
                self.message_text = (
                    "¡Mucha hambre! Come algo antes de estudiar."
                )
                self.mode = "message"
                return
            if is_study and self.stats["homework"] < 100 and self.stats["hunger"] <= 10 and self.stats["mood"] <= 10:
                self.message_title = "NO TE CONCENTRAS!"
                self.message_text = (
                    "Con hambre extrema y animo en cero solo miras el cursor parpadear. "
                    "Come algo o despejate primero!"
                )
                self.mode = "message"
                return

            once_flag = obj.get("once_flag")
            if once_flag:
                if self.flags.get(str(once_flag)):
                    self.message_title = obj["label"].upper()
                    self.message_text = obj.get("repeat_message", obj.get("message", "Nada nuevo por aqui."))
                    self.mode = "message"
                    self.advance_time(5)
                    return
                self.flags[str(once_flag)] = True

            if obj.get("sleep_mode"):
                self.sleep_bed_obj = obj
                self.sleep_cursor = 1 if (self.minutes >= 20 * 60 and self.day_index < DEADLINE_DAY) else 0
                self.mode = "sleep_menu"
                return

            cost = int(obj.get("cost", 0))
            extra_popup: list[tuple[str, str, tuple[int, int, int]]] | None = None
            if cost > 0:
                if self.stats["money"] < cost:
                    self.message_title = obj["label"].upper()
                    self.message_text = (
                        f"Necesitas ${cost} para esto y solo traes ${self.stats['money']}. "
                        "Habla con Bruno en la cafeteria para ganar monedas!"
                    )
                    self.mode = "message"
                    return
                self.stats["money"] -= cost
                extra_popup = [("hud_dollar", f"-${cost}", UI_RED)]

            if stock_limit > 0:
                stock_uses[obj["id"]] = int(stock_uses.get(obj["id"], 0)) + 1

            if daily_limit > 0:
                daily_uses[daily_key] = int(daily_uses.get(daily_key, 0)) + 1

            msg_text = obj.get("message", "Listo!")
            chosen_effects = dict(effects)
            if obj.get("id") == "my_desk" and self.has_upgrade("pc_gamer"):
                chosen_effects["homework"] = int(chosen_effects.get("homework", 9)) + 3
                chosen_effects["time"] = max(30, int(chosen_effects.get("time", 105)) - 15)
                msg_text += " (PC Gamer: +3% tarea, -15 min)"
            lucky_flag = obj.get("lucky_flag")
            if lucky_flag and not self.flags.get(str(lucky_flag)):
                if random.random() < float(obj.get("lucky_chance", 0.25)):
                    self.flags[str(lucky_flag)] = True
                    chosen_effects = obj.get("lucky_effects", effects)
                    msg_text = obj.get("lucky_message", msg_text)

            self.message_title = obj["label"].upper()
            self.message_text = msg_text
            self.mode = "message"
            self.apply_effects(chosen_effects, is_study=is_study, extra_popup_items=extra_popup)

    def _update_sleep_menu(self, inp: InputState) -> None:
        if "DPAD_UP" in inp.pressed:
            self.sleep_cursor = (self.sleep_cursor - 1) % 3
        elif "DPAD_DOWN" in inp.pressed:
            self.sleep_cursor = (self.sleep_cursor + 1) % 3
        elif "B" in inp.pressed:
            self.sleep_bed_obj = None
            self.mode = "play"
        elif "A" in inp.pressed:
            obj = self.sleep_bed_obj or {
                "label": "Cama sin tender",
                "effects": {"energy": 42, "hunger": -10, "mood": 10, "time": 120},
                "message": "Te echas una siesta corta y te despiertas como nuevo!",
            }
            if self.sleep_cursor == 0:
                effects = dict(obj.get("effects", {"energy": 42, "hunger": -10, "mood": 10, "time": 120}))
                if self.has_upgrade("poster_retro"):
                    effects["mood"] = int(effects.get("mood", 0)) + 3
                if self.has_upgrade("lampara_lava"):
                    effects["mood"] = int(effects.get("mood", 0)) + 2
                if self.has_upgrade("colchon_ortopedico"):
                    effects["energy"] = int(effects.get("energy", 0)) + 15
                    effects["mood"] = int(effects.get("mood", 0)) + 4
                hip_tier = self.get_tribe_tier("Hippies")[1]
                if hip_tier > 0:
                    effects["energy"] = int(effects.get("energy", 0)) + hip_tier * 4
                self.sleep_bed_obj = None
                self.message_title = obj["label"].upper()
                self.message_text = obj.get("message", "Te echas una siesta corta y recargas pilas!")
                self.mode = "message"
                self.apply_effects(effects, is_study=False)
            elif self.sleep_cursor == 1:
                if self.day_index >= DEADLINE_DAY:
                    self.add_toast("Hoy es el ultimo dia (limite MIE 18:00)!", UI_ORANGE, ttl=3.0)
                    return
                before_e = self.stats["energy"]
                before_m = self.stats["mood"]
                before_h = self.stats["hunger"]
                before_hy = self.stats.get("hygiene", 85)
                poster_bonus = (3 if self.has_upgrade("poster_retro") else 0) + (2 if self.has_upgrade("lampara_lava") else 0)
                bed_e_bonus = (15 if self.has_upgrade("colchon_ortopedico") else 0) + self.get_tribe_tier("Hippies")[1] * 4
                bed_m_bonus = 4 if self.has_upgrade("colchon_ortopedico") else 0
                self.day_index += 1
                self.minutes = DAY_START_MINUTES
                self.stats["energy"] = min(100, max(90, before_e + 70 + bed_e_bonus))
                self.stats["mood"] = min(100, before_m + 12 + poster_bonus + bed_m_bonus)
                self.stats["hunger"] = max(0, before_h - 15)
                self.stats["hygiene"] = max(0, before_hy - 6)
                de = self.stats["energy"] - before_e
                dm = self.stats["mood"] - before_m
                dh = self.stats["hunger"] - before_h
                dhy = self.stats["hygiene"] - before_hy
                pop_items: list[tuple[str, str, tuple[int, int, int]]] = []
                if de != 0:
                    pop_items.append(("stat_energy", f"+{de} Energía" if de > 0 else f"{de} Energía", UI_CYAN if de > 0 else UI_RED))
                if dm != 0:
                    pop_items.append(("stat_mood", f"+{dm} Ánimo" if dm > 0 else f"{dm} Ánimo", UI_ACCENT if dm > 0 else UI_RED))
                if dh != 0:
                    pop_items.append(("stat_hunger", f"+{dh} Hambre" if dh > 0 else f"{dh} Hambre", UI_GREEN if dh > 0 else UI_RED))
                if dhy != 0:
                    pop_items.append(("stat_hygiene", f"{dhy} Higiene", UI_RED))
                self.push_stat_popup(pop_items)
                self.add_toast(f"{DAYS[self.day_index]} 08:30", UI_CYAN)
                self.sleep_bed_obj = None
                self.message_title = obj["label"].upper()
                if self.day_index == 1:
                    default_night = (
                        "Duermes profundamente y despiertas el MARTES a las 08:30. "
                        "El ensayo del Prof. Salgado sigue esperándote… y el reloj no perdona."
                    )
                else:
                    default_night = (
                        "Amaneces el MIÉRCOLES a las 08:30. Hoy a las 18:00 cierra el portal "
                        "de 'El Filtro'. ¡Es ahora o nos vemos en extraordinario!"
                    )
                self.message_text = obj.get("night_message", default_night)
                self.mode = "message"
            else:
                self.sleep_bed_obj = None
                self.mode = "play"

    def _update_dialogue(self, inp: InputState) -> None:
        if self.dialogue_stage == "choices":
            n = len(self.dialogue_choices)
            if "DPAD_UP" in inp.pressed:
                self.dialogue_cursor = (self.dialogue_cursor - 1) % n
            elif "DPAD_DOWN" in inp.pressed:
                self.dialogue_cursor = (self.dialogue_cursor + 1) % n
            elif "B" in inp.pressed:
                self.pending_post_dialogue = None
                self.mode = "play"
            elif "A" in inp.pressed:
                choice = self.dialogue_choices[self.dialogue_cursor]
                effects = choice.get("effects", {})
                self.pending_post_dialogue = None
                is_functional = False
                if "start_minigame" in effects:
                    self.pending_post_dialogue = ("minigame", str(effects["start_minigame"]))
                    is_functional = True
                elif "open_shop" in effects:
                    self.pending_post_dialogue = ("shop", str(effects["open_shop"]))
                    is_functional = True
                elif "trigger_ending" in effects:
                    self.pending_post_dialogue = ("ending", str(effects["trigger_ending"]))
                    is_functional = True
                if not is_functional and self.active_npc_id:
                    day_key = f"{self.day_index}:{self.active_npc_id}"
                    talked = self.flags.setdefault("npc_talked_days", {})
                    if talked.get(day_key):
                        npc = self.npcs[self.active_npc_id]
                        self.dialogue_text = str(
                            npc.get(
                                "cooldown_reply",
                                "Ya platicamos hoy! Vuelve manana para seguir charlando.",
                            )
                        )
                        self.dialogue_stage = "reply"
                        return
                    talked[day_key] = True
                self.dialogue_text = choice["reply"]
                self.dialogue_stage = "reply"
                self.apply_effects(effects, npc_id=self.active_npc_id)
        else:
            if "A" in inp.pressed or "B" in inp.pressed:
                pending = self.pending_post_dialogue
                self.pending_post_dialogue = None
                if pending is not None:
                    p_kind, p_arg = pending
                    if p_kind == "minigame" and p_arg == "barista":
                        self.mode = "play"
                        self.start_barista_minigame()
                        return
                    if p_kind == "shop":
                        self.open_shop(p_arg)
                        return
                    if p_kind == "ending":
                        self._trigger_ending(p_arg)
                        return
                self.mode = "play"
