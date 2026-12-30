"""Guardado y carga JSON en 3 slots clasicos y profile.json."""
from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any

from .constants import (
    DAYS,
    DEADLINE_DAY,
    DIRECTIONS_8,
    ENDINGS_META,
    FRIDGE_MAX_PER_ITEM,
    MAX_PLAYER_SNACKS,
    SLOT_COUNT,
    UI_ACCENT,
    UI_CYAN,
    UI_GREEN,
    UI_MUTED,
    UI_RED,
)


class SaveSystemMixin:
    """Mixin de SlackerUGame: Guardado y carga JSON en 3 slots clasicos y profile.json."""

    SAVE_SCHEMA_VERSION: int = 5

    def _read_slot_json(self, path: Path) -> dict[str, Any]:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("save payload debe ser un objeto JSON")
        return data

    def _migrate_save_payload(self, raw_data: dict[str, Any]) -> dict[str, Any]:
        """Normaliza y migra payloads de guardado desde v1 hasta SAVE_SCHEMA_VERSION."""
        raw_ver = raw_data.get("version", 1)
        try:
            ver = int(raw_ver)
        except (ValueError, TypeError) as exc:
            raise ValueError("version_invalida") from exc
        if ver < 1 or ver > self.SAVE_SCHEMA_VERSION:
            raise ValueError(f"unsupported_version:{ver}")

        data = dict(raw_data)
        if ver < 2:
            raw_stats = dict(data.get("stats", {})) if isinstance(data.get("stats"), dict) else {}
            if "homework" not in raw_stats and "grades" in raw_stats:
                raw_stats["homework"] = raw_stats["grades"]
            data["stats"] = raw_stats
            ver = 2
        if ver < 3:
            raw_flags = dict(data.get("flags", {})) if isinstance(data.get("flags"), dict) else {}
            if "fridge_inventory" not in data:
                used_fridge = int(raw_flags.get("stock_uses", {}).get("my_fridge", 0)) if isinstance(raw_flags.get("stock_uses"), dict) else 0
                rem_pizza = max(0, 3 - used_fridge)
                data["fridge_inventory"] = {"pizza_fria": rem_pizza} if rem_pizza > 0 else {}
            ver = 3
        if ver < 4:
            raw_flags = dict(data.get("flags", {})) if isinstance(data.get("flags"), dict) else {}
            derived_talked = list(raw_flags.get("talked_npcs", [])) if isinstance(raw_flags.get("talked_npcs"), list) else []
            talked_days = raw_flags.get("npc_talked_days", {})
            if isinstance(talked_days, dict):
                for dk, dv in talked_days.items():
                    if dv and ":" in str(dk):
                        nid = str(dk).split(":", 1)[1]
                        if nid and nid not in derived_talked:
                            derived_talked.append(nid)
            raw_flags["talked_npcs"] = derived_talked
            data["flags"] = raw_flags
            ver = 4
        if ver < 5:
            if not isinstance(data.get("chapter_progress"), dict):
                data["chapter_progress"] = {"current_chapter": 1, "cap1_last_ending": None, "cap1_carryover": None}
            ver = 5
        data["version"] = self.SAVE_SCHEMA_VERSION
        return data

    def slot_path(self, slot: int) -> Path:
        idx = max(1, min(SLOT_COUNT, int(slot)))
        return self.saves_dir / f"slot{idx}.json"

    def profile_path(self) -> Path:
        return self.saves_dir / "profile.json"

    def load_profile(self) -> dict[str, Any]:
        default: dict[str, Any] = {
            "version": 1,
            "endings_unlocked": [],
            "medals": [],
            "runs_completed": 0,
            "faints_total": 0,
            "last_slot": 1,
        }
        ppath = self.profile_path()
        if not ppath.is_file():
            self.profile = dict(default)
            return self.profile
        try:
            data = json.loads(ppath.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError("Perfil invalido")
            endings = [str(e) for e in data.get("endings_unlocked", []) if isinstance(e, str)]
            medals = [str(m) for m in data.get("medals", []) if isinstance(m, str)]
            last_slot = int(data.get("last_slot", 1))
            if not (1 <= last_slot <= SLOT_COUNT):
                last_slot = 1
            self.profile = {
                "version": 1,
                "endings_unlocked": endings,
                "medals": medals,
                "runs_completed": max(0, int(data.get("runs_completed", 0))),
                "faints_total": max(0, int(data.get("faints_total", 0))),
                "last_slot": last_slot,
            }
            return self.profile
        except (OSError, ValueError, TypeError):
            self.profile = dict(default)
            return self.profile

    def _atomic_write_json(self, path: Path, payload: dict[str, Any]) -> None:
        self.saves_dir.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".json.tmp")
        with tmp.open("w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2, ensure_ascii=False)
            fh.flush()
            os.fsync(fh.fileno())
        tmp.replace(path)

    def save_profile(self) -> bool:
        try:
            self._atomic_write_json(self.profile_path(), self.profile)
            return True
        except OSError:
            return False

    def has_save(self, slot: int | None = None) -> bool:
        target = self.active_slot if slot is None else int(slot)
        if self.slot_path(target).is_file():
            return True
        if slot is None and self._legacy_save_path is not None and self._legacy_save_path.is_file():
            return True
        return False

    def _invalidate_save_cache(self) -> None:
        self._has_any_save_cache = None

    def has_any_save(self) -> bool:
        cached = getattr(self, "_has_any_save_cache", None)
        if cached is not None:
            return bool(cached)
        res = any(self.slot_path(i).is_file() for i in range(1, SLOT_COUNT + 1)) or (
            self._legacy_save_path is not None and self._legacy_save_path.is_file()
        )
        self._has_any_save_cache = res
        return res

    def _sanitize_endings_list(self, raw: Any) -> list[str]:
        if not isinstance(raw, list):
            return []
        out: list[str] = []
        for item in raw:
            if isinstance(item, str) and item in ENDINGS_META and item not in out:
                out.append(item)
        return out

    def _read_slot_meta(self, slot: int) -> tuple[list[str], list[str], int]:
        spath = self.slot_path(slot)
        if not spath.is_file():
            return ([], [], 0)
        try:
            data = json.loads(spath.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                return ([], [], 0)
            endings = self._sanitize_endings_list(data.get("endings_unlocked", []))
            raw_medals = data.get("medals", [])
            medals: list[str] = []
            if isinstance(raw_medals, list):
                for m in raw_medals:
                    if isinstance(m, str) and m not in medals:
                        medals.append(m)
            runs = max(0, int(data.get("runs_completed", 0)))
            return (endings, medals, runs)
        except (OSError, ValueError, TypeError):
            return ([], [], 0)

    def _persist_slot_endings(self, slot: int) -> bool:
        target_slot = max(1, min(SLOT_COUNT, int(slot)))
        spath = self.slot_path(target_slot)
        try:
            self.saves_dir.mkdir(parents=True, exist_ok=True)
            if spath.is_file():
                try:
                    payload = json.loads(spath.read_text(encoding="utf-8"))
                    if not isinstance(payload, dict):
                        payload = {}
                except (OSError, ValueError, TypeError):
                    payload = {}
                merged_endings = self._sanitize_endings_list(payload.get("endings_unlocked", []))
                for eid in self.slot_endings_unlocked:
                    if eid in ENDINGS_META and eid not in merged_endings:
                        merged_endings.append(eid)
                merged_medals: list[str] = []
                for m in list(payload.get("medals", [])) + list(self.slot_medals):
                    if isinstance(m, str) and m not in merged_medals:
                        merged_medals.append(m)
                merged_runs = max(int(payload.get("runs_completed", 0)), int(self.slot_runs_completed))
                if not payload:
                    payload = self._build_initial_slot_payload(target_slot)
                payload["endings_unlocked"] = merged_endings
                payload["medals"] = merged_medals
                payload["runs_completed"] = merged_runs
                payload["chapter_progress"] = dict(self.chapter_progress)
                if "version" not in payload or int(payload.get("version", 0)) < 5:
                    payload["version"] = 5
            else:
                payload = self._build_initial_slot_payload(target_slot)
                payload["endings_unlocked"] = list(self.slot_endings_unlocked)
                payload["medals"] = list(self.slot_medals)
                payload["runs_completed"] = int(self.slot_runs_completed)
                payload["chapter_progress"] = dict(self.chapter_progress)

            self._atomic_write_json(spath, payload)
            self.slot_endings_unlocked = self._sanitize_endings_list(payload["endings_unlocked"])
            self.slot_medals = list(payload["medals"])
            self.slot_runs_completed = int(payload["runs_completed"])
            return True
        except (OSError, ValueError, TypeError):
            return False

    def _build_initial_slot_payload(self, target_slot: int) -> dict[str, Any]:
        return {
            "version": 5,
            "slot": target_slot,
            "saved_at": time.strftime("%Y-%m-%d %H:%M"),
            "room_id": self.rooms_cfg["start_room"],
            "px": round(float(self.rooms_cfg["start_pos"][0]), 3),
            "py": round(float(self.rooms_cfg["start_pos"][1]), 3),
            "facing": "SE",
            "day_index": 0,
            "minutes": 9 * 60,
            "stats": self._default_stats(),
            "attributes": self._default_attributes(),
            "tribe_rep": {name: 10 for name in self.tribes_meta},
            "npc_affinity": {npc["id"]: 15 for npc in self.npcs_cfg["npcs"]},
            "flags": self._default_flags(),
            "backpack_items": [],
            "fridge_inventory": {"pizza_fria": 3},
            "inventory": {},
            "player_profile": self._export_player_profile(),
            "chapter_progress": dict(self.chapter_progress),
            "endings_unlocked": [],
            "medals": [],
            "runs_completed": 0,
        }

    def list_slots(self) -> list[dict[str, Any]]:
        result: list[dict[str, Any]] = []
        for idx in range(1, SLOT_COUNT + 1):
            spath = self.slot_path(idx)
            if not spath.is_file():
                result.append({"slot": idx, "exists": False, "summary": None})
                continue
            try:
                data = json.loads(spath.read_text(encoding="utf-8"))
                d_idx = max(0, min(len(DAYS) - 1, int(data.get("day_index", 0))))
                mins = int(data.get("minutes", 9 * 60))
                rid = str(data.get("room_id", "dorm"))
                room_short = self.rooms[rid]["short_name"] if rid in self.rooms else "Cuarto 204"
                raw_stats = data.get("stats", {})
                hw = int(raw_stats.get("homework", raw_stats.get("grades", 0)))
                endings = self._sanitize_endings_list(data.get("endings_unlocked", []))
                raw_pp = data.get("player_profile")
                p_name = str(raw_pp.get("name", "Alex")).strip() if isinstance(raw_pp, dict) else "Alex"
                p_gender = str(raw_pp.get("gender", "hombre")) if isinstance(raw_pp, dict) else "hombre"
                summary = {
                    "player_name": p_name or "Alex",
                    "player_gender": p_gender,
                    "day_str": DAYS[d_idx],
                    "clock": f"{(mins // 60) % 24:02d}:{mins % 60:02d}",
                    "room_short": room_short,
                    "money": max(0, int(raw_stats.get("money", 25))),
                    "homework": max(0, min(100, hw)),
                    "energy": max(0, min(100, int(raw_stats.get("energy", 85)))),
                    "hunger": max(0, min(100, int(raw_stats.get("hunger", 80)))),
                    "mood": max(0, min(100, int(raw_stats.get("mood", 75)))),
                    "saved_at": str(data.get("saved_at", "")),
                    "endings_unlocked": endings,
                    "endings_count": len(endings),
                }
                result.append({"slot": idx, "exists": True, "summary": summary})
            except (OSError, ValueError, TypeError):
                result.append({"slot": idx, "exists": False, "summary": None})
        return result

    def save_game(self, slot: int | None = None) -> bool:
        target_slot = self.active_slot if slot is None else int(slot)
        if not (1 <= target_slot <= SLOT_COUNT):
            self.add_toast("Ranura invalida", UI_RED)
            return False
        target_path = self.slot_path(target_slot)
        self._sync_inventory_from_backpack()
        payload = {
            "version": 5,
            "slot": target_slot,
            "saved_at": time.strftime("%Y-%m-%d %H:%M"),
            "room_id": self.room_id,
            "px": round(self.px, 3),
            "py": round(self.py, 3),
            "facing": self.facing,
            "day_index": self.day_index,
            "minutes": self.minutes,
            "stats": dict(self.stats),
            "attributes": dict(self.attributes),
            "tribe_rep": dict(self.tribe_rep),
            "npc_affinity": dict(self.npc_affinity),
            "flags": dict(self.flags),
            "backpack_items": [dict(entry) for entry in self.backpack_items],
            "fridge_inventory": dict(self.fridge_inventory),
            "inventory": dict(self.inventory),
            "player_profile": self._export_player_profile(),
            "chapter_progress": dict(self.chapter_progress),
            "endings_unlocked": list(self.slot_endings_unlocked),
            "medals": list(self.slot_medals),
            "runs_completed": int(self.slot_runs_completed),
        }
        try:
            self._atomic_write_json(target_path, payload)
            self._invalidate_save_cache()
            self.active_slot = target_slot
            self.save_path = target_path
            self.profile["last_slot"] = target_slot
            self.save_profile()
            self.add_toast(f"Guardado en Ranura {target_slot}!", UI_GREEN)
            return True
        except OSError:
            self.add_toast("No se pudo guardar", UI_RED)
            return False

    def load_game(self, slot: int | None = None) -> bool:
        target_slot = self.active_slot if slot is None else int(slot)
        if not (1 <= target_slot <= SLOT_COUNT):
            self.add_toast("Ranura invalida", UI_RED)
            return False
        target_path = self.slot_path(target_slot)
        if not target_path.is_file():
            if slot is None and self._legacy_save_path is not None and self._legacy_save_path.is_file():
                target_path = self._legacy_save_path
            else:
                self.add_toast("Sin partida guardada", UI_MUTED)
                return False
        try:
            raw_data = self._read_slot_json(target_path)
            data = self._migrate_save_payload(raw_data)
            return self._apply_save_state(data, target_slot)
        except ValueError as exc:
            if str(exc).startswith("unsupported_version:"):
                self.add_toast("Partida de version mas nueva", UI_RED)
            else:
                self.add_toast("Error al cargar", UI_RED)
            return False
        except (OSError, TypeError):
            self.add_toast("Error al cargar", UI_RED)
            return False

    def _apply_save_state(self, data: dict[str, Any], target_slot: int) -> bool:
        rid = data.get("room_id", self.rooms_cfg["start_room"])
        if rid not in self.rooms:
            rid = self.rooms_cfg["start_room"]
        self.room_id = rid
        self.px = float(data.get("px", self.rooms_cfg["start_pos"][0]))
        self.py = float(data.get("py", self.rooms_cfg["start_pos"][1]))
        loaded_facing = str(data.get("facing", "SE"))
        self.facing = loaded_facing if loaded_facing in DIRECTIONS_8 else "SE"
        self._reset_walk_anim()
        raw_day = int(data.get("day_index", 0))
        self.day_index = max(0, min(DEADLINE_DAY, raw_day))
        self.minutes = max(0, int(data.get("minutes", 9 * 60)))

        raw_stats = data.get("stats", {})
        if not isinstance(raw_stats, dict):
            raw_stats = {}
        defaults = self._default_stats()
        self.stats = {
            "energy": max(0, min(100, int(raw_stats.get("energy", defaults["energy"])))),
            "hunger": max(0, min(100, int(raw_stats.get("hunger", defaults["hunger"])))),
            "mood": max(0, min(100, int(raw_stats.get("mood", defaults["mood"])))),
            "hygiene": max(0, min(100, int(raw_stats.get("hygiene", defaults["hygiene"])))),
            "homework": max(0, min(100, int(raw_stats.get("homework", raw_stats.get("grades", defaults["homework"]))))),
            "money": max(0, int(raw_stats.get("money", defaults["money"]))),
        }
        raw_attrs = data.get("attributes", {})
        attr_defaults = self._default_attributes()
        self.attributes = {
            k: max(1, min(10, int(raw_attrs.get(k, attr_defaults[k])))) if isinstance(raw_attrs, dict) else attr_defaults[k]
            for k in attr_defaults
        }
        self._load_player_profile(data.get("player_profile"))
        raw_tribes = data.get("tribe_rep", {})
        if isinstance(raw_tribes, dict):
            for k in self.tribe_rep:
                if k in raw_tribes:
                    self.tribe_rep[k] = max(0, min(100, int(raw_tribes[k])))
        raw_aff = data.get("npc_affinity", {})
        if isinstance(raw_aff, dict):
            for k in self.npc_affinity:
                if k in raw_aff:
                    self.npc_affinity[k] = max(0, min(100, int(raw_aff[k])))

        loaded_flags = self._default_flags()
        raw_flags = data.get("flags", {})
        if isinstance(raw_flags, dict):
            for fk, fv in raw_flags.items():
                if fk == "daily_uses" and isinstance(fv, dict):
                    loaded_flags["daily_uses"] = {str(uk): int(uv) for uk, uv in fv.items()}
                elif fk == "stock_uses" and isinstance(fv, dict):
                    loaded_flags["stock_uses"] = {str(uk): int(uv) for uk, uv in fv.items()}
                elif fk == "npc_talked_days" and isinstance(fv, dict):
                    loaded_flags["npc_talked_days"] = {str(uk): bool(uv) for uk, uv in fv.items()}
                elif fk == "talked_npcs" and isinstance(fv, list):
                    loaded_flags["talked_npcs"] = list(dict.fromkeys(str(n) for n in fv))
                elif fk == "faints_count":
                    loaded_flags["faints_count"] = max(0, int(fv))
                elif fk == "homework_submitted":
                    loaded_flags["homework_submitted"] = bool(fv)
                elif fk == "barista_shifts":
                    loaded_flags["barista_shifts"] = max(0, int(fv))
                elif fk == "owned_upgrades" and isinstance(fv, list):
                    loaded_flags["owned_upgrades"] = [str(u) for u in fv]
                elif fk == "picked_clutter" and isinstance(fv, list):
                    loaded_flags["picked_clutter"] = [str(c) for c in fv]
                elif fk == "trashed_clutter_count":
                    loaded_flags["trashed_clutter_count"] = max(0, int(fv))
                elif fk in ("dorm_clean", "event_tuesday_dog", "event_cafe_clash"):
                    loaded_flags[fk] = bool(fv)
                else:
                    loaded_flags[str(fk)] = fv
        derived_talked = list(loaded_flags.get("talked_npcs", []))
        for dk, dv in loaded_flags.get("npc_talked_days", {}).items():
            if dv and ":" in str(dk):
                nid = str(dk).split(":", 1)[1]
                if nid and nid not in derived_talked:
                    derived_talked.append(nid)
        loaded_flags["talked_npcs"] = derived_talked
        self.flags = loaded_flags
        old_dorm = self._room_cache.pop("dorm", None)
        if old_dorm is not None:
            self._destroy_tex(old_dorm[0])
        raw_cp = data.get("chapter_progress")
        if isinstance(raw_cp, dict):
            self.chapter_progress = {
                "current_chapter": int(raw_cp.get("current_chapter", 1)),
                "cap1_last_ending": raw_cp.get("cap1_last_ending"),
                "cap1_carryover": raw_cp.get("cap1_carryover"),
            }
        else:
            self.chapter_progress = {"current_chapter": 1, "cap1_last_ending": None, "cap1_carryover": None}
        self._sync_npc_schedules()

        self.backpack_items = []
        self._next_bp_uid = 1
        self.fridge_inventory = {}
        self.inventory = {}
        self.bp_holding = None
        self.pause_confirm = None
        self.sleep_bed_obj = None
        self.sleep_cursor = 0
        self.stat_popups.clear()
        self.room_flash_ttl = 0.0
        self.modal_status_text = ""
        self.modal_status_ttl = 0.0

        raw_fridge = data.get("fridge_inventory")
        if isinstance(raw_fridge, dict):
            for ik, iv in raw_fridge.items():
                sid = str(ik)
                if sid in self.items_by_id:
                    qty = max(0, min(FRIDGE_MAX_PER_ITEM, int(iv)))
                    if qty > 0:
                        self.add_fridge_item(sid, qty)

        raw_bp = data.get("backpack_items")
        if isinstance(raw_bp, list):
            max_uid = 0
            for raw_entry in raw_bp:
                if not isinstance(raw_entry, dict):
                    continue
                sid = str(raw_entry.get("item_id", ""))
                if sid not in self.items_by_id:
                    continue
                item_meta = self.items_by_id[sid]
                max_owned = int(item_meta.get("max_owned", 0))
                if max_owned > 0 and self.count_item(sid) >= max_owned:
                    continue
                if self.is_snack_item(sid) and self.backpack_snack_count() >= MAX_PLAYER_SNACKS:
                    continue
                bw, bh = self.item_grid_size(sid)
                rotated = bool(raw_entry.get("rotated", False))
                w = int(raw_entry.get("w", bh if rotated else bw))
                h = int(raw_entry.get("h", bw if rotated else bh))
                if {w, h} != {bw, bh}:
                    w, h = bw, bh
                    rotated = False
                x = int(raw_entry.get("x", 0))
                y = int(raw_entry.get("y", 0))
                if not self._can_place_in_backpack(x, y, w, h):
                    slot_pos = self._find_backpack_slot(bw, bh)
                    if slot_pos is None:
                        continue
                    x, y, w, h, rotated = slot_pos
                uid = max(1, int(raw_entry.get("uid", max_uid + 1)))
                while any(e["uid"] == uid for e in self.backpack_items):
                    uid += 1
                max_uid = max(max_uid, uid)
                self.backpack_items.append(
                    {"uid": uid, "item_id": sid, "x": x, "y": y, "w": w, "h": h, "rotated": rotated}
                )
                self._sync_inventory_from_backpack()
            self._next_bp_uid = max_uid + 1
        else:
            raw_inv = data.get("inventory", {})
            if isinstance(raw_inv, dict):
                for ik, iv in raw_inv.items():
                    sid = str(ik)
                    if sid in self.items_by_id:
                        qty = max(0, min(self.max_item_stack, int(iv)))
                        for _ in range(qty):
                            if not self.add_item(sid, 1) and self.is_snack_item(sid):
                                self.add_fridge_item(sid, 1)
            self._sync_inventory_from_backpack()

        self.active_slot = target_slot
        self.save_path = self.slot_path(target_slot)
        self.slot_endings_unlocked = self._sanitize_endings_list(data.get("endings_unlocked", []))
        raw_medals = data.get("medals", [])
        loaded_medals: list[str] = []
        if isinstance(raw_medals, list):
            for m in raw_medals:
                if isinstance(m, str) and m not in loaded_medals:
                    loaded_medals.append(m)
        self.slot_medals = loaded_medals
        self.slot_runs_completed = max(0, int(data.get("runs_completed", 0)))
        self.profile["last_slot"] = target_slot
        self.save_profile()
        self.add_toast(f"Ranura {target_slot} cargada!", UI_CYAN)
        return True

    def delete_slot(self, slot: int) -> bool:
        target_slot = int(slot)
        if not (1 <= target_slot <= SLOT_COUNT):
            return False
        spath = self.slot_path(target_slot)
        if not spath.is_file():
            return False
        try:
            spath.unlink()
            self._invalidate_save_cache()
            if target_slot == self.active_slot:
                self.slot_endings_unlocked = []
                self.slot_medals = []
                self.slot_runs_completed = 0
            return True
        except OSError:
            return False

    def reset_new_game(self, preserve_slot_endings: bool = True, preserve_player_profile: bool = False) -> None:
        if not preserve_slot_endings:
            self.slot_endings_unlocked = []
            self.slot_medals = []
            self.slot_runs_completed = 0
        if not preserve_player_profile:
            self.player_appearance = self._build_player_appearance()
        self.slots_delete_confirm = None
        self.room_id = self.rooms_cfg["start_room"]
        self.px = float(self.rooms_cfg["start_pos"][0])
        self.py = float(self.rooms_cfg["start_pos"][1])
        self.facing = "SE"
        self._reset_walk_anim()
        self.day_index = 0
        self.minutes = 9 * 60
        self.stats = self._default_stats()
        self.attributes = self._default_attributes()
        self.flags = self._default_flags()
        self._room_cache.pop("dorm", None)
        self.active_event = None
        self.event_stage = "choices"
        self.event_cursor = 0
        self.event_choreo_idx = 0
        self.event_choreo_timer = 0.0
        self.event_choreo_starts = {}
        self.event_dialogue_idx = 0
        self.event_emotes = {}
        self.npc_walk_frames = {}
        self._event_actor_restore = {}
        self.camera_focus_target = None
        self.camera_pos = None
        self.camera_smooth_active = False
        self.bark_timer = 7.5
        self.active_bark_npc = None
        self.active_bark_ttl = 0.0
        self.ending_show_teaser = False
        self._sync_npc_schedules()
        self._walk_clock_accum = 0.0
        self._walk_fitness_accum = 0.0
        self.map_zone_idx = 0
        self.map_area_idx = 0
        self.backpack_items = []
        self._next_bp_uid = 1
        self.fridge_inventory = {"pizza_fria": 3}
        self.inventory = {}
        self.phone_tab = 0
        self.phone_inv_cursor = 0
        self.phone_msg_cursor = 0
        self.phone_rel_tribe_idx = 0
        self.phone_rel_npc_cursor = 0
        self.phone_opt_cursor = 0
        self.phone_opt_confirm = None
        self.bp_cx = 0
        self.bp_cy = 0
        self.bp_holding = None
        self.fridge_focus = "fridge"
        self.fridge_cursor = 0
        self.pause_confirm = None
        self.shop_cursor = 0
        self.pending_post_dialogue = None
        self.barista = {}
        self.tribe_rep = {name: 10 for name in self.tribes_meta}
        self.npc_affinity = {npc["id"]: 15 for npc in self.npcs_cfg["npcs"]}
        self.current_ending = None
        self.active_bark_npc = None
        self.active_bark_ttl = 0.0
        self.sleep_bed_obj = None
        self.sleep_cursor = 0
        self.toasts.clear()
        self.stat_popups.clear()
        self.room_flash_ttl = 0.0
        self.modal_status_text = ""
        self.modal_status_ttl = 0.0
        self.mode = "play"
        cel_key = "C" if getattr(self.backend, "input_profile", "tekko") == "pc" else "X"
        self.add_toast("Bienvenido a Slacker U!", UI_ACCENT, ttl=3.2)
        self.add_toast(f"Meta: entrega MIE 18:00 ([{cel_key}] Cel)", UI_CYAN, ttl=4.5)
