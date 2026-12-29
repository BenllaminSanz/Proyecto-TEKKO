"""Logica del minijuego Barista Expres."""
from __future__ import annotations

import random

from .art_icons import BARISTA_ICON_KINDS
from .constants import (
    BARISTA_DURATION,
    BARISTA_INPUT_MAP,
    BARISTA_MAX_PAY_PER_SHIFT,
    BARISTA_MAX_SHIFTS_PER_DAY,
    BARISTA_MAX_TIP,
    InputState,
    UI_ACCENT,
    UI_GREEN,
    UI_RED,
)


class MinigamesMixin:
    """Mixin de SlackerUGame: Logica del minijuego Barista Expres."""

    def start_barista_minigame(self, seed: int | None = None) -> bool:
        shift_key = f"{self.day_index}:barista_shift"
        used_shifts = int(self.flags.get("daily_uses", {}).get(shift_key, 0))
        if used_shifts >= BARISTA_MAX_SHIFTS_PER_DAY:
            self.message_title = "TURNOS AGOTADOS HOY"
            self.message_text = (
                "Ya trabajaste 2 turnos de Barista hoy. "
                "Bruno dice que descanses y vuelvas manana por mas cafe!"
            )
            self.toasts.clear()
            self.mode = "message"
            return False
        if self.stats["energy"] <= 10:
            self.message_title = "ESTAS AGOTADO!"
            self.message_text = (
                "Necesitas comer o dormir antes de trabajar un turno en la barra. "
                "Recupera algo de energia primero!"
            )
            self.toasts.clear()
            self.mode = "message"
            return False
        if self.stats.get("hunger", 100) <= 0:
            self.message_title = "¡MUCHA HAMBRE!"
            self.message_text = (
                "Con el estómago en cero no aguantas un turno en la barra. "
                "Come algo antes de trabajar!"
            )
            self.toasts.clear()
            self.mode = "message"
            return False
        if self.stats.get("hygiene", 100) <= 0:
            self.message_title = "¡NECESITAS BAÑARTE!"
            self.message_text = (
                "No puedes trabajar de Barista así. "
                "Usa la regadera del Baño Compartido en el pasillo primero!"
            )
            self.toasts.clear()
            self.mode = "message"
            return False
        self.barista = {
            "rng": random.Random(seed),
            "stage": "active",
            "time_left": BARISTA_DURATION,
            "orders_done": 0,
            "streak": 0,
            "best_streak": 0,
            "base_pay": 0,
            "tips_pay": 0,
            "feedback_text": "",
            "feedback_color": UI_GREEN,
            "feedback_ttl": 0.0,
            "flash_kind": None,
            "flash_ttl": 0.0,
            "order": [],
            "step": 0,
            "customer": {"name": "Cliente", "quote": "Algo rapido por favor!"},
        }
        self._barista_next_order()
        self.toasts.clear()
        self.mode = "minigame_barista"
        return True

    def _barista_next_order(self) -> None:
        b = self.barista
        rng: random.Random = b["rng"]
        n_steps = 3 if b["orders_done"] < 2 else rng.choice((3, 4))
        order: list[str] = []
        for _ in range(n_steps):
            choices = list(BARISTA_ICON_KINDS)
            if len(order) >= 2 and order[-1] == order[-2]:
                choices = [c for c in choices if c != order[-1]]
            order.append(rng.choice(choices))
        b["order"] = order
        b["step"] = 0
        if self.barista_customers:
            b["customer"] = dict(rng.choice(self.barista_customers))
        else:
            b["customer"] = {"name": "Cliente", "quote": "Algo rapido por favor!"}

    def _update_barista(self, inp: InputState, dt: float) -> None:
        b = self.barista
        if b.get("stage") == "active":
            b["time_left"] -= dt
            if b["time_left"] <= 0:
                b["time_left"] = 0.0
                b["stage"] = "summary"
                return
            if b["feedback_ttl"] > 0:
                b["feedback_ttl"] = max(0.0, b["feedback_ttl"] - dt)
            if b["flash_ttl"] > 0:
                b["flash_ttl"] = max(0.0, b["flash_ttl"] - dt)
                if b["flash_ttl"] <= 0:
                    b["flash_kind"] = None
            if "START" in inp.pressed:
                b["stage"] = "confirm_exit"
                return
            chosen: str | None = None
            for btn, kind in BARISTA_INPUT_MAP.items():
                if btn in inp.pressed:
                    chosen = kind
                    break
            if chosen is not None:
                b["flash_kind"] = chosen
                b["flash_ttl"] = 0.16
                order = b["order"]
                step = int(b["step"])
                if step < len(order) and chosen == order[step]:
                    step += 1
                    b["step"] = step
                    if step >= len(order):
                        b["orders_done"] += 1
                        b["streak"] += 1
                        b["best_streak"] = max(b["best_streak"], b["streak"])
                        order_base = 3 if len(order) == 3 else 4
                        order_tip = min(BARISTA_MAX_TIP, b["streak"] - 1) if b["streak"] >= 2 else 0
                        cur_total = int(b["base_pay"]) + int(b["tips_pay"])
                        room_left = max(0, BARISTA_MAX_PAY_PER_SHIFT - cur_total)
                        add_base = min(order_base, room_left)
                        room_left -= add_base
                        add_tip = min(order_tip, room_left)
                        b["base_pay"] += add_base
                        b["tips_pay"] += add_tip
                        if int(b["base_pay"]) + int(b["tips_pay"]) >= BARISTA_MAX_PAY_PER_SHIFT:
                            b["feedback_text"] = f"Tope turno (${BARISTA_MAX_PAY_PER_SHIFT}) alcanzado!"
                            b["feedback_color"] = UI_ACCENT
                        else:
                            b["feedback_text"] = f"Pedido listo! +${add_base + add_tip}"
                            b["feedback_color"] = UI_GREEN
                        b["feedback_ttl"] = 1.1
                        self._barista_next_order()
                else:
                    b["streak"] = 0
                    b["step"] = 0
                    b["feedback_text"] = "Ups! Pedido reiniciado"
                    b["feedback_color"] = UI_RED
                    b["feedback_ttl"] = 1.0
        elif b.get("stage") == "confirm_exit":
            if "A" in inp.pressed or "START" in inp.pressed:
                b["stage"] = "summary"
            elif "B" in inp.pressed:
                b["stage"] = "active"
        else:
            if "A" in inp.pressed or "B" in inp.pressed or "START" in inp.pressed:
                self._finish_barista_shift()

    def _finish_barista_shift(self) -> None:
        b = self.barista
        orders_done = int(b.get("orders_done", 0))
        car_bonus = min(4, max(0, int(self.attributes.get("charisma", 1)) - 1)) if orders_done >= 1 else 0
        pop_tier = self.get_tribe_tier("Populars")[1]
        pop_bonus = pop_tier if orders_done >= 1 else 0
        raw_pay = int(b.get("base_pay", 0)) + int(b.get("tips_pay", 0)) + car_bonus + pop_bonus
        total_pay = min(BARISTA_MAX_PAY_PER_SHIFT + car_bonus + pop_bonus, raw_pay)
        daily_uses = self.flags.setdefault("daily_uses", {})
        shift_key = f"{self.day_index}:barista_shift"
        daily_uses[shift_key] = int(daily_uses.get(shift_key, 0)) + 1
        if orders_done >= 1:
            self.flags["barista_shifts"] = int(self.flags.get("barista_shifts", 0)) + 1
        self.mode = "play"
        mood_delta = 4 if orders_done >= 3 else (0 if orders_done >= 1 else -4)
        effects: dict[str, int] = {
            "money": total_pay,
            "energy": -18,
            "hunger": -10,
            "mood": mood_delta,
            "hygiene": -8,
            "time": 60,
        }
        if orders_done >= 2:
            effects["affinity"] = 6
            effects["tribe_rep"] = 5
            self.apply_effects(effects, npc_id="bruno")
        else:
            self.apply_effects(effects)
