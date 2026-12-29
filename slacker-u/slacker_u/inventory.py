"""Mochila espacial 6x4, mini-refri, tienda y uso de items."""
from __future__ import annotations

from typing import Any

from .constants import (
    BACKPACK_COLS,
    BACKPACK_ROWS,
    FRIDGE_MAX_PER_ITEM,
    FRIDGE_MAX_TOTAL,
    MAX_PLAYER_SNACKS,
    UI_ACCENT,
    UI_CYAN,
    UI_GREEN,
    UI_ORANGE,
    UI_RED,
)


class InventoryEconomyMixin:
    """Mixin de SlackerUGame: Mochila espacial 6x4, mini-refri, tienda y uso de items."""

    def is_snack_item(self, item_id: str) -> bool:
        item = self.items_by_id.get(item_id, {})
        return item.get("category") == "snack" or bool(item.get("goes_to_fridge", False))

    def backpack_snack_count(self) -> int:
        return sum(1 for e in self.backpack_items if self.is_snack_item(e["item_id"]))

    def backpack_used_cells(self) -> int:
        return sum(int(e["w"]) * int(e["h"]) for e in self.backpack_items)

    def fridge_total_count(self) -> int:
        return sum(max(0, int(v)) for v in self.fridge_inventory.values())

    def item_grid_size(self, item_id: str) -> tuple[int, int]:
        raw = self.items_by_id.get(item_id, {}).get("grid_size", [1, 1])
        return (
            max(1, min(BACKPACK_COLS, int(raw[0]))),
            max(1, min(BACKPACK_ROWS, int(raw[1]))),
        )

    def _sync_inventory_from_backpack(self) -> None:
        counts: dict[str, int] = {}
        for entry in self.backpack_items:
            iid = str(entry["item_id"])
            counts[iid] = counts.get(iid, 0) + 1
        self.inventory = counts

    def _can_place_in_backpack(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        ignore_uid: int | None = None,
        items: list[dict[str, Any]] | None = None,
    ) -> bool:
        if x < 0 or y < 0 or w <= 0 or h <= 0:
            return False
        if x + w > BACKPACK_COLS or y + h > BACKPACK_ROWS:
            return False
        pool = self.backpack_items if items is None else items
        for entry in pool:
            if ignore_uid is not None and entry["uid"] == ignore_uid:
                continue
            ex, ey, ew, eh = int(entry["x"]), int(entry["y"]), int(entry["w"]), int(entry["h"])
            if x < ex + ew and x + w > ex and y < ey + eh and y + h > ey:
                return False
        return True

    def _find_backpack_slot(
        self,
        w: int,
        h: int,
        items: list[dict[str, Any]] | None = None,
    ) -> tuple[int, int, int, int, bool] | None:
        orientations = [(w, h, False)]
        if w != h:
            orientations.append((h, w, True))
        for rw, rh, rot in orientations:
            for cy in range(BACKPACK_ROWS - rh + 1):
                for cx in range(BACKPACK_COLS - rw + 1):
                    if self._can_place_in_backpack(cx, cy, rw, rh, items=items):
                        return (cx, cy, rw, rh, rot)
        return None

    def _backpack_item_at(self, cx: int, cy: int) -> dict[str, Any] | None:
        for entry in self.backpack_items:
            ex, ey, ew, eh = int(entry["x"]), int(entry["y"]), int(entry["w"]), int(entry["h"])
            if ex <= cx < ex + ew and ey <= cy < ey + eh:
                return entry
        return None

    def count_item(self, item_id: str) -> int:
        return max(0, int(self.inventory.get(item_id, 0)))

    def add_item(self, item_id: str, qty: int = 1) -> bool:
        if qty <= 0 or item_id not in self.items_by_id:
            return False
        item = self.items_by_id[item_id]
        max_owned = int(item.get("max_owned", 0))
        if max_owned > 0 and self.count_item(item_id) + qty > max_owned:
            return False
        if self.is_snack_item(item_id) and self.backpack_snack_count() + qty > MAX_PLAYER_SNACKS:
            return False
        bw, bh = self.item_grid_size(item_id)
        staged = [dict(e) for e in self.backpack_items]
        next_uid = self._next_bp_uid
        for _ in range(qty):
            slot = self._find_backpack_slot(bw, bh, items=staged)
            if slot is None:
                return False
            x, y, w, h, rot = slot
            staged.append(
                {
                    "uid": next_uid,
                    "item_id": item_id,
                    "x": x,
                    "y": y,
                    "w": w,
                    "h": h,
                    "rotated": rot,
                }
            )
            next_uid += 1
        self.backpack_items = staged
        self._next_bp_uid = next_uid
        self._sync_inventory_from_backpack()
        return True

    def remove_backpack_uid(self, uid: int) -> dict[str, Any] | None:
        for idx, entry in enumerate(self.backpack_items):
            if entry["uid"] == uid:
                removed = self.backpack_items.pop(idx)
                self._sync_inventory_from_backpack()
                return removed
        return None

    def remove_item(self, item_id: str, qty: int = 1) -> bool:
        if qty <= 0 or self.count_item(item_id) < qty:
            return False
        left = qty
        for idx in range(len(self.backpack_items) - 1, -1, -1):
            if self.backpack_items[idx]["item_id"] == item_id:
                self.backpack_items.pop(idx)
                left -= 1
                if left == 0:
                    break
        self._sync_inventory_from_backpack()
        return True

    def auto_sort_backpack(self) -> None:
        ordered = sorted(
            self.backpack_items,
            key=lambda e: (-(int(e["w"]) * int(e["h"])), -max(int(e["w"]), int(e["h"])), str(e["item_id"]), int(e["uid"])),
        )
        packed: list[dict[str, Any]] = []
        for entry in ordered:
            bw, bh = self.item_grid_size(entry["item_id"])
            slot = self._find_backpack_slot(bw, bh, items=packed)
            if slot is None:
                return
            x, y, w, h, rot = slot
            packed.append(
                {
                    "uid": int(entry["uid"]),
                    "item_id": str(entry["item_id"]),
                    "x": x,
                    "y": y,
                    "w": w,
                    "h": h,
                    "rotated": rot,
                }
            )
        self.backpack_items = packed
        self._sync_inventory_from_backpack()

    def count_fridge_item(self, item_id: str) -> int:
        return max(0, int(self.fridge_inventory.get(item_id, 0)))

    def add_fridge_item(self, item_id: str, qty: int = 1) -> bool:
        if qty <= 0 or item_id not in self.items_by_id:
            return False
        cur = self.count_fridge_item(item_id)
        if cur + qty > FRIDGE_MAX_PER_ITEM:
            return False
        if self.fridge_total_count() + qty > FRIDGE_MAX_TOTAL:
            return False
        self.fridge_inventory[item_id] = cur + qty
        return True

    def remove_fridge_item(self, item_id: str, qty: int = 1) -> bool:
        cur = self.count_fridge_item(item_id)
        if qty <= 0 or cur < qty:
            return False
        nxt = cur - qty
        if nxt <= 0:
            self.fridge_inventory.pop(item_id, None)
        else:
            self.fridge_inventory[item_id] = nxt
        return True

    def move_fridge_to_backpack(self, item_id: str) -> bool:
        if self.count_fridge_item(item_id) <= 0:
            return False
        if self.is_snack_item(item_id) and self.backpack_snack_count() >= MAX_PLAYER_SNACKS:
            self.add_toast(f"Max {MAX_PLAYER_SNACKS} bocadillos en mochila!", UI_ORANGE)
            return False
        if not self.add_item(item_id, 1):
            self.add_toast("Sin espacio en mochila 6x4!", UI_ORANGE)
            return False
        self.remove_fridge_item(item_id, 1)
        self.add_toast(f"A mochila: {self.items_by_id[item_id]['name']}", UI_GREEN)
        return True

    def move_backpack_uid_to_fridge(self, uid: int) -> bool:
        entry = next((e for e in self.backpack_items if e["uid"] == uid), None)
        if entry is None:
            return False
        item_id = str(entry["item_id"])
        if not self.is_snack_item(item_id):
            self.add_toast("Solo bocadillos/bebidas al refri!", UI_ORANGE)
            return False
        if not self.add_fridge_item(item_id, 1):
            self.add_toast("Mini-refri lleno!", UI_ORANGE)
            return False
        self.remove_backpack_uid(uid)
        self.add_toast(f"Al refri: {self.items_by_id[item_id]['name']}", UI_CYAN)
        return True

    def eat_from_fridge(self, item_id: str) -> bool:
        if self.count_fridge_item(item_id) <= 0:
            return False
        item = self.items_by_id.get(item_id)
        if item is None or not bool(item.get("consumable", False)):
            return False
        self.remove_fridge_item(item_id, 1)
        effects = item.get("effects", {})
        is_study = int(effects.get("homework", 0)) > 0
        self.add_toast(str(item.get("use_message") or f"Comido: {item['name']}"), UI_GREEN)
        self.apply_effects(effects, is_study=is_study)
        return True

    def _fridge_items_list(self) -> list[tuple[str, int, dict]]:
        result: list[tuple[str, int, dict]] = []
        for item_id, item in self.items_by_id.items():
            qty = self.count_fridge_item(item_id)
            if qty > 0:
                result.append((item_id, qty, item))
        return result

    def open_fridge(self) -> None:
        self.toasts.clear()
        self.modal_status_ttl = 0.0
        self.bp_holding = None
        self.fridge_focus = "fridge"
        self.fridge_cursor = 0
        self.mode = "fridge"

    def has_upgrade(self, item_id: str) -> bool:
        owned = self.flags.get("owned_upgrades", [])
        return isinstance(owned, list) and item_id in owned

    def get_item_effective_price(self, item: dict[str, Any]) -> int:
        base = max(0, int(item.get("price", 0)))
        if base <= 0:
            return 0
        if item.get("shop") == "baratijas":
            col = max(1, int(self.attributes.get("streetwise", 1)))
            disc = min(0.25, (col - 1) * 0.05)
            if self.get_tribe_tier("Slackers")[1] >= 2:
                disc = min(0.30, disc + 0.05)
            return max(1, int(round(base * (1.0 - disc))))
        return base

    def buy_item(self, item_id: str) -> bool:
        item = self.items_by_id.get(item_id)
        if item is None:
            return False
        if bool(item.get("permanent", False)):
            if self.has_upgrade(item_id):
                self.add_toast(f"Ya tienes {item['name']}", UI_ORANGE)
                return False
            price = self.get_item_effective_price(item)
            if self.stats["money"] < price:
                self.add_toast(f"Falta dinero (${price})", UI_RED)
                return False
            self.stats["money"] -= price
            owned = self.flags.setdefault("owned_upgrades", [])
            if isinstance(owned, list) and item_id not in owned:
                owned.append(item_id)
            self._room_cache.pop("dorm", None)
            extra_pop = [("hud_dollar", f"-${price}", UI_RED)]
            eff = item.get("effects", {})
            if eff:
                self.apply_effects(eff, extra_popup_items=extra_pop)
            else:
                self.push_stat_popup(extra_pop)
            self.add_toast(f"Comprado: {item['name']} (-${price})", UI_GREEN)
            return True
        daily_buy_limit = int(item.get("daily_buy_limit", 0))
        daily_uses = self.flags.setdefault("daily_uses", {})
        buy_key = f"{self.day_index}:buy_{item_id}"
        if daily_buy_limit > 0 and int(daily_uses.get(buy_key, 0)) >= daily_buy_limit:
            self.add_toast(f"Limite hoy: {daily_buy_limit} {item['name']}", UI_ORANGE)
            return False
        max_owned = int(item.get("max_owned", 0))
        if max_owned > 0 and self.count_item(item_id) >= max_owned:
            self.add_toast(f"Ya tienes {item['name']} (max {max_owned})", UI_ORANGE)
            return False
        price = self.get_item_effective_price(item)
        if self.stats["money"] < price:
            self.add_toast(f"Falta dinero (${price})", UI_RED)
            return False
        if bool(item.get("goes_to_fridge", False)):
            if not self.add_fridge_item(item_id, 1):
                self.add_toast("Mini-refri lleno!", UI_ORANGE)
                return False
            self.stats["money"] -= price
            if daily_buy_limit > 0:
                daily_uses[buy_key] = int(daily_uses.get(buy_key, 0)) + 1
            self.push_stat_popup([("hud_dollar", f"-${price}", UI_RED)])
            self.add_toast(f"Al Mini-refri: {item['name']} (-${price})", UI_GREEN)
            return True
        if not self.add_item(item_id, 1):
            self.add_toast("Sin espacio en mochila 6x4!", UI_ORANGE)
            return False
        self.stats["money"] -= price
        if daily_buy_limit > 0:
            daily_uses[buy_key] = int(daily_uses.get(buy_key, 0)) + 1
        self.push_stat_popup([("hud_dollar", f"-${price}", UI_RED)])
        self.add_toast(f"A mochila: {item['name']} (-${price})", UI_GREEN)
        return True

    def buy_and_eat_item(self, item_id: str) -> bool:
        item = self.items_by_id.get(item_id)
        if item is None or not bool(item.get("consumable", False)) or not bool(item.get("goes_to_fridge", False)):
            return False
        price = max(0, int(item.get("price", 0)))
        if self.stats["money"] < price:
            self.add_toast(f"Falta dinero (${price})", UI_RED)
            return False
        self.stats["money"] -= price
        self.apply_effects(
            item.get("effects", {}),
            is_study=False,
            extra_popup_items=[("hud_dollar", f"-${price}", UI_RED)],
        )
        if self.mode == "shop":
            self.modal_status_text = f"Comido: {item['name']} (-${price})"
            self.modal_status_color = UI_GREEN
            self.modal_status_ttl = 2.8
        return True

    def _key_item_status_message(self, item_id: str) -> tuple[str, tuple[int, int, int]]:
        if item_id == "ensayo_reciclado":
            if self.can_trigger_route3_espresso():
                return ("Listo! Habla con Bruno para Final 3", UI_GREEN)
            missing = []
            shifts = int(self.flags.get("barista_shifts", 0))
            if shifts < 2:
                missing.append(f"Turnos {shifts}/2")
            if self.npc_affinity.get("bruno", 0) < 45:
                missing.append(f"Bruno {self.npc_affinity.get('bruno', 0)}/45%")
            if self.tribe_rep.get("Hippies", 0) < 35:
                missing.append(f"Hippies {self.tribe_rep.get('Hippies', 0)}/35%")
            return ("Falta: " + ", ".join(missing), UI_ACCENT)
        if item_id == "pase_vip":
            if self.can_trigger_route4_slacker():
                return ("Listo! Habla con Leo o Valeria (Final 4)", UI_GREEN)
            missing = []
            if self.npc_affinity.get("leo", 0) < 35:
                missing.append(f"Leo {self.npc_affinity.get('leo', 0)}/35%")
            if self.npc_affinity.get("valeria", 0) < 35:
                missing.append(f"Valeria {self.npc_affinity.get('valeria', 0)}/35%")
            return ("Falta: " + ", ".join(missing), UI_ACCENT)
        return ("Objeto clave / para regalo", UI_CYAN)

    def use_item(self, item_id: str, uid: int | None = None) -> bool:
        item = self.items_by_id.get(item_id)
        if item is None or self.count_item(item_id) <= 0:
            return False
        if item_id in ("ensayo_reciclado", "pase_vip"):
            msg, col = self._key_item_status_message(item_id)
            self.add_toast(msg, col)
            return False
        if item.get("category") == "trash":
            self.add_toast("Tíralo en el bote de basura del Cuarto 204", UI_ORANGE)
            return False
        if not bool(item.get("consumable", False)):
            self.add_toast("Objeto clave / para regalo", UI_CYAN)
            return False
        if uid is not None:
            entry = self.remove_backpack_uid(uid)
            if entry is None:
                return False
        else:
            if not self.remove_item(item_id, 1):
                return False
        effects = item.get("effects", {})
        is_study = int(effects.get("homework", 0)) > 0
        self.add_toast(str(item.get("use_message") or f"Usado: {item['name']}"), UI_GREEN)
        self.apply_effects(effects, is_study=is_study)
        return True

    def _owned_inventory_items(self) -> list[tuple[str, int, dict]]:
        result: list[tuple[str, int, dict]] = []
        for item_id, item in self.items_by_id.items():
            qty = self.count_item(item_id)
            if qty > 0:
                result.append((item_id, qty, item))
        return result

    def open_shop(self, shop_id: str = "cafe") -> None:
        self.shop_id = shop_id
        self.shop_items = [
            dict(it) for it in self.items_by_id.values() if it.get("shop") == shop_id
        ]
        self.shop_cursor = 0
        self.toasts.clear()
        self.modal_status_ttl = 0.0
        self.mode = "shop"

    @staticmethod
    def _format_effects_summary(effects: dict[str, Any]) -> str:
        parts: list[str] = []
        for key, tag in (("energy", "ENE"), ("hunger", "HAM"), ("mood", "ANI"), ("homework", "TAR")):
            val = int(effects.get(key, 0))
            if val != 0:
                sign = "+" if val > 0 else ""
                parts.append(f"{sign}{val} {tag}")
        t_val = int(effects.get("time", 0))
        if t_val > 0:
            parts.append(f"+{t_val}m")
        return "  ".join(parts)
