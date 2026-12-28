"""Motor de juego isométrico Slacker U (independiente del backend de video/input)."""
from __future__ import annotations

import json
import math
import random
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

from .font import text_width, wrap_text
from .pixel_art import (
    BARISTA_ICON_KINDS,
    ITEM_ICON_KINDS,
    PixelSurface,
    build_barista_icon,
    build_character_portrait,
    build_character_sprites,
    build_furniture_sprite,
    build_item_icon,
    grid_to_iso,
    render_room_background,
)

SCREEN_W = 640
SCREEN_H = 480
DAYS = ("LUN", "MAR", "MIE")
DEADLINE_DAY = 2
DEADLINE_MINUTES = 18 * 60
DAY_START_MINUTES = 8 * 60 + 30
LOW_HUNGER_THRESHOLD = 25
LOW_MOOD_THRESHOLD = 25
SLOT_COUNT = 3
BARISTA_DURATION = 45.0
BARISTA_MAX_SHIFTS_PER_DAY = 2
BARISTA_MAX_TIP = 3
BARISTA_MAX_PAY_PER_SHIFT = 45
BACKPACK_COLS = 6
BACKPACK_ROWS = 4
MAX_PLAYER_SNACKS = 4
FRIDGE_MAX_PER_ITEM = 10
FRIDGE_MAX_TOTAL = 24
BARISTA_INPUT_MAP: dict[str, str] = {
    "DPAD_UP": "coffee",
    "X": "coffee",
    "DPAD_DOWN": "donut",
    "B": "donut",
    "DPAD_LEFT": "ice",
    "Y": "ice",
    "DPAD_RIGHT": "milk",
    "A": "milk",
}
BARISTA_LABELS: dict[str, str] = {
    "coffee": "CAFE",
    "milk": "LECHE",
    "donut": "DONA",
    "ice": "HIELO",
}

ENDINGS_META: dict[str, dict[str, Any]] = {
    "ruta1_milagro": {
        "id": "ruta1_milagro",
        "title": "FINAL 1: MILAGRO APLICADO",
        "subtitle": "La ruta correcta (y mas sufrida)",
        "medal": "Estudiante de Hierro",
        "description": (
            "Completaste el 100% de la tarea a base de cafe, estudio y desvelos. "
            "El Profesor casi llora de emocion al ver tu entrega."
        ),
        "color": (108, 214, 134),
    },
    "ruta2_nerd": {
        "id": "ruta2_nerd",
        "title": "FINAL 2: SOCIO DEL CLUB NERD",
        "subtitle": "El poder de la amistad aplicada",
        "medal": "Cerebro Prestado",
        "description": (
            "Te ganaste a Maya y al club de estudio. "
            "Entregaron una tarea impecable con graficas y margenes perfectos."
        ),
        "color": (104, 204, 232),
    },
    "ruta3_espresso": {
        "id": "ruta3_espresso",
        "title": "FINAL 3: MAGNATE DEL ESPRESSO",
        "subtitle": "Economia creativa del campus",
        "medal": "Barista Ejecutivo",
        "description": (
            "A punta de turnos con Bruno y dinero bien invertido, "
            "resolviste la entrega con estilo gourmet."
        ),
        "color": (248, 204, 72),
    },
    "ruta4_slacker": {
        "id": "ruta4_slacker",
        "title": "FINAL 4: LEYENDA SLACKER",
        "subtitle": "Cero estudio, 100% carisma",
        "medal": "Maestro del Caos",
        "description": (
            "Entre Leo, Valeria y una excusa legendaria, "
            "el Profesor ni se entero de lo que acabas de entregar."
        ),
        "color": (236, 112, 156),
    },
    "final5_reprobado": {
        "id": "final5_reprobado",
        "title": "FINAL 5: REPROBADO",
        "subtitle": "Se acabo el tiempo (MIE 18:00)",
        "medal": "Nos Vemos en Extra",
        "description": (
            "Llego el miercoles a las 18:00 y la tarea no estaba lista. "
            "Toca repetir el Capitulo 1 con mejor estrategia!"
        ),
        "color": (232, 92, 92),
    },
}

DIRECTIONS_8: tuple[str, ...] = ("N", "NE", "E", "SE", "S", "SW", "W", "NW")
_SCREEN_DIR_TO_FACING: dict[tuple[int, int], str] = {
    (0, -1): "N",
    (1, -1): "NE",
    (1, 0): "E",
    (1, 1): "SE",
    (0, 1): "S",
    (-1, 1): "SW",
    (-1, 0): "W",
    (-1, -1): "NW",
}
_WALK_CYCLE_4: tuple[int, ...] = (1, 2, 3, 2)
WALK_STEP_INTERVAL = 0.11

# Huella real en tiles (ancho gx, fondo gy) de cada mueble — coincide con pixel_art.py
FURNITURE_FOOTPRINTS: dict[str, tuple[float, float]] = {
    "bed": (1.85, 0.92),
    "desk": (1.35, 0.80),
    "fridge": (0.74, 0.74),
    "vending": (0.88, 0.72),
    "couch": (1.75, 0.88),
    "cafe_table": (0.96, 0.96),
    "coffee_counter": (1.96, 0.84),
    "bench": (1.45, 0.62),
    "tree": (0.52, 0.52),
    "board": (1.15, 0.34),
    "plant": (0.48, 0.48),
}
PLAYER_HALF = 0.24
NPC_HALF = 0.28

# Paleta UI inspirada en Habbo + TEKKO oscuro legible en pantalla 3.5"
UI_TOP_BG = (20, 26, 38)
UI_TOP_BORDER = (82, 118, 152)
UI_PANEL_BG = (24, 32, 46)
UI_PANEL_ALT = (36, 48, 68)
UI_ACCENT = (248, 204, 72)
UI_CYAN = (104, 204, 232)
UI_GREEN = (108, 214, 134)
UI_PINK = (236, 112, 156)
UI_RED = (232, 92, 92)
UI_ORANGE = (244, 146, 66)
UI_WHITE = (244, 246, 250)
UI_MUTED = (162, 178, 198)
UI_BLACK = (16, 18, 26)
BUBBLE_BG = (250, 250, 246)
BUBBLE_BORDER = (34, 40, 52)


class RenderBackend(Protocol):
    def upload_surface(self, surf: PixelSurface) -> Any: ...
    def clear(self, rgb: tuple[int, int, int]) -> None: ...
    def blit_texture(self, handle: Any, x: int, y: int) -> None: ...
    def fill_rect(self, x: int, y: int, w: int, h: int, rgb: tuple[int, int, int], alpha: int = 255) -> None: ...
    def rect_outline(self, x: int, y: int, w: int, h: int, rgb: tuple[int, int, int]) -> None: ...
    def draw_text(self, text: str, x: int, y: int, rgb: tuple[int, int, int], scale: int = 1, max_x: int = SCREEN_W) -> None: ...
    def present(self) -> None: ...


@dataclass
class InputState:
    up: bool = False
    down: bool = False
    left: bool = False
    right: bool = False
    pressed: set[str] = field(default_factory=set)
    quit_requested: bool = False


@dataclass
class FloatingToast:
    text: str
    color: tuple[int, int, int]
    ttl: float = 2.4


class SlackerUGame:
    """Estado completo y lógica de Slacker U."""

    def __init__(self, data_dir: Path, save_path: Path, backend: RenderBackend) -> None:
        self.data_dir = data_dir
        self.saves_dir: Path = save_path.parent if save_path.suffix == ".json" else save_path
        self._legacy_save_path: Path | None = save_path if save_path.suffix == ".json" else None
        self.active_slot: int = 1
        self.save_path: Path = self.slot_path(self.active_slot)
        self.backend = backend

        self.rooms_cfg = json.loads((data_dir / "rooms.json").read_text(encoding="utf-8"))
        self.npcs_cfg = json.loads((data_dir / "npcs.json").read_text(encoding="utf-8"))
        self.items_cfg = json.loads((data_dir / "items.json").read_text(encoding="utf-8"))
        self.rooms: dict[str, dict] = self.rooms_cfg["rooms"]
        self.tribes_meta: dict[str, dict] = self.npcs_cfg["tribes"]
        self.max_item_stack: int = max(1, int(self.items_cfg.get("max_stack", 5)))
        self.items_by_id: dict[str, dict] = {
            str(it["id"]): dict(it) for it in self.items_cfg.get("items", [])
        }
        self.barista_customers: list[dict] = [
            dict(c) for c in self.items_cfg.get("barista_customers", [])
        ]

        # Caché de recursos subidos al backend
        self._room_cache: dict[str, tuple[Any, int, int, int, int]] = {}
        self._furn_cache: dict[str, tuple[Any, int, int]] = {}
        self._char_cache: dict[str, dict[str, list[Any]]] = {}
        self._portrait_cache: dict[str, Any] = {}
        self._barista_icon_cache: dict[str, Any] = {}
        self._item_icon_cache: dict[str, Any] = {}

        # Estado del jugador y mundo
        self.mode: str = "title"  # title | play | dialogue | phone | shop | minigame_barista | confirm_submit | pause | message | controls | slots | ending
        self.confirm_submit_cursor: int = 0
        self.pending_submit_message: str | None = None
        self.controls_return_mode: str = "play"
        self.slots_action: str = "load"  # load | new | save
        self.slots_return_mode: str = "title"
        self.slots_cursor: int = 0
        self.room_id: str = self.rooms_cfg["start_room"]
        self.px: float = float(self.rooms_cfg["start_pos"][0])
        self.py: float = float(self.rooms_cfg["start_pos"][1])
        self.facing: str = "SE"
        self.walk_timer: float = 0.0
        self.walk_frame: int = 0
        self._walk_step: int = 0

        self.day_index: int = 0
        self.minutes: int = 9 * 60  # LUN 09:00
        self.stats: dict[str, int] = self._default_stats()
        self.flags: dict[str, Any] = self._default_flags()
        self.backpack_items: list[dict[str, Any]] = []
        self._next_bp_uid: int = 1
        self.fridge_inventory: dict[str, int] = {"pizza_fria": 3}
        self.inventory: dict[str, int] = {}
        self.tribe_rep: dict[str, int] = {name: 10 for name in self.tribes_meta}
        self.npc_affinity: dict[str, int] = {npc["id"]: 15 for npc in self.npcs_cfg["npcs"]}
        self.npcs: dict[str, dict] = {npc["id"]: dict(npc) for npc in self.npcs_cfg["npcs"]}
        self.profile: dict[str, Any] = self.load_profile()
        self.current_ending: dict[str, Any] | None = None

        # Diálogos, menús, telefono, tienda, refri, mochila, minijuego y globos estilo Habbo
        self.title_cursor: int = 0
        self.pause_cursor: int = 0
        self.pause_confirm: str | None = None
        self.phone_tab: int = 0
        self.phone_inv_cursor: int = 0
        self.bp_cx: int = 0
        self.bp_cy: int = 0
        self.bp_holding: dict[str, Any] | None = None
        self.fridge_focus: str = "fridge"
        self.fridge_cursor: int = 0
        self.shop_id: str = "cafe"
        self.shop_cursor: int = 0
        self.shop_items: list[dict] = []
        self.pending_post_dialogue: tuple[str, str] | None = None
        self.barista: dict[str, Any] = {}
        self.active_npc_id: str | None = None
        self.dialogue_stage: str = "choices"  # choices | reply
        self.dialogue_cursor: int = 0
        self.dialogue_text: str = ""
        self.dialogue_choices: list[dict] = []
        self.message_title: str = ""
        self.message_text: str = ""
        self.toasts: list[FloatingToast] = []
        self.room_flash_ttl: float = 0.0
        self.modal_status_text: str = ""
        self.modal_status_color: tuple[int, int, int] = UI_ACCENT
        self.modal_status_ttl: float = 0.0

        # Bocadillos ambientales Habbo sobre NPCs
        self.bark_timer: float = 1.8
        self.active_bark_npc: str | None = None
        self.active_bark_text: str = ""
        self.active_bark_ttl: float = 0.0
        self._bark_counter: int = 0
        self.running: bool = True
        self.elapsed: float = 0.0

        self._preload_assets()

    @staticmethod
    def _default_stats() -> dict[str, int]:
        return {
            "energy": 85,
            "hunger": 80,
            "mood": 75,
            "homework": 0,
            "money": 25,
        }

    @staticmethod
    def _default_flags() -> dict[str, Any]:
        return {
            "faints_count": 0,
            "homework_submitted": False,
            "barista_shifts": 0,
            "daily_uses": {},
            "stock_uses": {},
            "npc_talked_days": {},
        }

    # ------------------------------------------------------------------
    # Precarga de sprites y salas (una sola vez -> 30-60 FPS en A33)
    # ------------------------------------------------------------------

    def _preload_assets(self) -> None:
        # Jugador
        self._upload_character("player", self.npcs_cfg["player_appearance"])
        # NPCs
        for npc in self.npcs_cfg["npcs"]:
            self._upload_character(npc["id"], npc["appearance"])
        # Muebles presentes en todas las salas
        seen_kinds: set[str] = set()
        for room in self.rooms.values():
            for furn in room.get("furniture", []):
                seen_kinds.add(furn["kind"])
        for kind in sorted(seen_kinds):
            surf, ax, ay = build_furniture_sprite(kind)
            self._furn_cache[kind] = (self.backend.upload_surface(surf), ax, ay)
        # Iconos de Barista Expres e items de inventario/tienda
        for kind in BARISTA_ICON_KINDS:
            self._barista_icon_cache[kind] = self.backend.upload_surface(build_barista_icon(kind))
        for item_id in tuple(ITEM_ICON_KINDS) + tuple(self.items_by_id.keys()):
            if item_id not in self._item_icon_cache:
                self._item_icon_cache[item_id] = self.backend.upload_surface(build_item_icon(item_id))
        self._item_icon_cache["__fallback__"] = self.backend.upload_surface(build_item_icon("__fallback__"))
        # Sala inicial pre-horneada
        self._get_room_visual(self.room_id)

    def _get_item_icon(self, item_id: str) -> Any:
        return self._item_icon_cache.get(item_id) or self._item_icon_cache["__fallback__"]

    def _upload_character(self, char_id: str, appearance: dict) -> None:
        dirs = build_character_sprites(appearance)
        uploaded: dict[str, list[Any]] = {}
        for d_name, frames in dirs.items():
            uploaded[d_name] = [self.backend.upload_surface(f) for f in frames]
        self._char_cache[char_id] = uploaded
        portrait = build_character_portrait(appearance)
        self._portrait_cache[char_id] = self.backend.upload_surface(portrait)

    def _reset_walk_anim(self) -> None:
        self.walk_frame = 0
        self.walk_timer = 0.0
        self._walk_step = 0

    def _get_char_frames(self, char_id: str, facing: str) -> list[Any]:
        dirs = self._char_cache.get(char_id, {})
        frames = dirs.get(facing)
        if frames:
            return frames
        frames = dirs.get("SE")
        if frames:
            return frames
        return next(iter(dirs.values()), [])

    def _get_char_texture(self, char_id: str, facing: str, frame_idx: int = 0) -> Any:
        frames = self._get_char_frames(char_id, facing)
        if not frames:
            raise KeyError(f"Sin sprites cargados para {char_id}")
        idx = frame_idx if 0 <= frame_idx < len(frames) else 0
        return frames[idx]

    def _get_room_visual(self, room_id: str) -> tuple[Any, int, int, int, int]:
        if room_id not in self._room_cache:
            surf, ox, oy = render_room_background(self.rooms[room_id])
            self._room_cache[room_id] = (self.backend.upload_surface(surf), ox, oy, surf.w, surf.h)
        return self._room_cache[room_id]

    def _compute_camera(self, room_w: int, room_h: int, ox: int, oy: int) -> tuple[int, int]:
        if self.mode == "title":
            return 0, 0
        max_x = max(0, room_w - SCREEN_W)
        max_y = max(0, room_h - SCREEN_H)
        if max_x == 0 and max_y == 0:
            return 0, 0
        psx, psy = grid_to_iso(self.px, self.py, ox, oy)
        cam_x = max(0, min(max_x, psx - SCREEN_W // 2))
        cam_y = max(0, min(max_y, psy - (SCREEN_H + 34) // 2))
        return cam_x, cam_y

    # ------------------------------------------------------------------
    # Guardado / Carga JSON (3 slots clasicos + profile.json)
    # ------------------------------------------------------------------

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

    def save_profile(self) -> bool:
        try:
            self.saves_dir.mkdir(parents=True, exist_ok=True)
            ppath = self.profile_path()
            tmp = ppath.with_suffix(".json.tmp")
            tmp.write_text(json.dumps(self.profile, indent=2, ensure_ascii=False), encoding="utf-8")
            tmp.replace(ppath)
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

    def has_any_save(self) -> bool:
        if any(self.slot_path(i).is_file() for i in range(1, SLOT_COUNT + 1)):
            return True
        return self._legacy_save_path is not None and self._legacy_save_path.is_file()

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
                summary = {
                    "day_str": DAYS[d_idx],
                    "clock": f"{(mins // 60) % 24:02d}:{mins % 60:02d}",
                    "room_short": room_short,
                    "money": max(0, int(raw_stats.get("money", 25))),
                    "homework": max(0, min(100, hw)),
                    "energy": max(0, min(100, int(raw_stats.get("energy", 85)))),
                    "hunger": max(0, min(100, int(raw_stats.get("hunger", 80)))),
                    "mood": max(0, min(100, int(raw_stats.get("mood", 75)))),
                    "saved_at": str(data.get("saved_at", "")),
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
            "version": 3,
            "slot": target_slot,
            "saved_at": time.strftime("%Y-%m-%d %H:%M"),
            "room_id": self.room_id,
            "px": round(self.px, 3),
            "py": round(self.py, 3),
            "facing": self.facing,
            "day_index": self.day_index,
            "minutes": self.minutes,
            "stats": dict(self.stats),
            "tribe_rep": dict(self.tribe_rep),
            "npc_affinity": dict(self.npc_affinity),
            "flags": dict(self.flags),
            "backpack_items": [dict(entry) for entry in self.backpack_items],
            "fridge_inventory": dict(self.fridge_inventory),
            "inventory": dict(self.inventory),
        }
        try:
            self.saves_dir.mkdir(parents=True, exist_ok=True)
            tmp = target_path.with_suffix(".json.tmp")
            tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
            tmp.replace(target_path)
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
            data = json.loads(target_path.read_text(encoding="utf-8"))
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
            defaults = self._default_stats()
            self.stats = {
                "energy": max(0, min(100, int(raw_stats.get("energy", defaults["energy"])))),
                "hunger": max(0, min(100, int(raw_stats.get("hunger", defaults["hunger"])))),
                "mood": max(0, min(100, int(raw_stats.get("mood", defaults["mood"])))),
                "homework": max(0, min(100, int(raw_stats.get("homework", raw_stats.get("grades", defaults["homework"]))))),
                "money": max(0, int(raw_stats.get("money", defaults["money"]))),
            }
            for k in self.tribe_rep:
                if k in data.get("tribe_rep", {}):
                    self.tribe_rep[k] = max(0, min(100, int(data["tribe_rep"][k])))
            for k in self.npc_affinity:
                if k in data.get("npc_affinity", {}):
                    self.npc_affinity[k] = max(0, min(100, int(data["npc_affinity"][k])))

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
                    elif fk == "faints_count":
                        loaded_flags["faints_count"] = max(0, int(fv))
                    elif fk == "homework_submitted":
                        loaded_flags["homework_submitted"] = bool(fv)
                    elif fk == "barista_shifts":
                        loaded_flags["barista_shifts"] = max(0, int(fv))
                    else:
                        loaded_flags[str(fk)] = fv
            self.flags = loaded_flags

            self.backpack_items = []
            self._next_bp_uid = 1
            self.fridge_inventory = {}
            self.inventory = {}
            self.bp_holding = None
            self.pause_confirm = None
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
            else:
                used_fridge = int(loaded_flags.get("stock_uses", {}).get("my_fridge", 0))
                rem_pizza = max(0, 3 - used_fridge)
                if rem_pizza > 0:
                    self.fridge_inventory["pizza_fria"] = rem_pizza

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
            self.profile["last_slot"] = target_slot
            self.save_profile()
            self.add_toast(f"Ranura {target_slot} cargada!", UI_CYAN)
            return True
        except (OSError, ValueError, TypeError):
            self.add_toast("Error al cargar", UI_RED)
            return False

    def delete_slot(self, slot: int) -> bool:
        target_slot = int(slot)
        if not (1 <= target_slot <= SLOT_COUNT):
            return False
        spath = self.slot_path(target_slot)
        if not spath.is_file():
            return False
        try:
            spath.unlink()
            return True
        except OSError:
            return False

    def reset_new_game(self) -> None:
        self.room_id = self.rooms_cfg["start_room"]
        self.px = float(self.rooms_cfg["start_pos"][0])
        self.py = float(self.rooms_cfg["start_pos"][1])
        self.facing = "SE"
        self._reset_walk_anim()
        self.day_index = 0
        self.minutes = 9 * 60
        self.stats = self._default_stats()
        self.flags = self._default_flags()
        self.backpack_items = []
        self._next_bp_uid = 1
        self.fridge_inventory = {"pizza_fria": 3}
        self.inventory = {}
        self.phone_tab = 0
        self.phone_inv_cursor = 0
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
        self.toasts.clear()
        self.room_flash_ttl = 0.0
        self.modal_status_text = ""
        self.modal_status_ttl = 0.0
        self.mode = "play"
        self.add_toast("Bienvenido a Slacker U!", UI_ACCENT)

    # ------------------------------------------------------------------
    # Mochila Escolar 6x4 (estilo Resident Evil), Mini-refri y Tienda
    # ------------------------------------------------------------------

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

    def buy_item(self, item_id: str) -> bool:
        item = self.items_by_id.get(item_id)
        if item is None:
            return False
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
        price = max(0, int(item.get("price", 0)))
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
            self.add_toast(f"Al Mini-refri: {item['name']} (-${price})", UI_GREEN)
            return True
        if not self.add_item(item_id, 1):
            self.add_toast("Sin espacio en mochila 6x4!", UI_ORANGE)
            return False
        self.stats["money"] -= price
        if daily_buy_limit > 0:
            daily_uses[buy_key] = int(daily_uses.get(buy_key, 0)) + 1
        self.add_toast(f"A mochila: {item['name']} (-${price})", UI_GREEN)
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

    # ------------------------------------------------------------------
    # Minijuego Barista Expres
    # ------------------------------------------------------------------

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
        total_pay = min(BARISTA_MAX_PAY_PER_SHIFT, int(b.get("base_pay", 0)) + int(b.get("tips_pay", 0)))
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
            "time": 60,
        }
        if orders_done >= 2:
            effects["affinity"] = 6
            effects["tribe_rep"] = 5
            self.apply_effects(effects, npc_id="bruno")
        else:
            self.apply_effects(effects)

    # ------------------------------------------------------------------
    # Utilidades de juego, reloj, colisiones y efectos
    # ------------------------------------------------------------------

    def add_toast(self, text: str, color: tuple[int, int, int] = UI_ACCENT) -> None:
        if self.mode in ("phone", "shop", "fridge"):
            self.modal_status_text = text
            self.modal_status_color = color
            self.modal_status_ttl = 2.6
            return
        self.toasts.append(FloatingToast(text=text, color=color, ttl=2.4))
        if len(self.toasts) > 4:
            self.toasts.pop(0)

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
        best_id, best_val = max(self.npc_affinity.items(), key=lambda kv: kv[1], default=("leo", 0))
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
            parts.append(f"Entregaste con {hrs}h de ventaja!")
        elif self.stats.get("homework", 0) >= 100:
            parts.append("Entregaste literalmente sobre la hora.")
        return " ".join(parts)

    def _trigger_ending(self, ending_id: str, custom_note: str | None = None) -> None:
        meta = ENDINGS_META.get(ending_id, ENDINGS_META["final5_reprobado"])
        eid = str(meta["id"])
        profile = self.load_profile()
        unlocked = list(profile.get("endings_unlocked", []))
        if eid not in unlocked:
            unlocked.append(eid)
        medals = list(profile.get("medals", []))
        medal = str(meta["medal"])
        if medal not in medals:
            medals.append(medal)
        profile["endings_unlocked"] = unlocked
        profile["medals"] = medals
        profile["runs_completed"] = int(profile.get("runs_completed", 0)) + 1
        profile["faints_total"] = int(profile.get("faints_total", 0)) + int(self.flags.get("faints_count", 0))
        self.profile = profile
        self.save_profile()
        epilogue = self._build_ending_epilogue(custom_note or str(meta["description"]), ending_id=eid)
        self.current_ending = {
            **meta,
            "custom_note": epilogue,
        }
        self.toasts.clear()
        self._reset_walk_anim()
        self.mode = "ending"

    def apply_effects(self, effects: dict, npc_id: str | None = None, is_study: bool = False) -> None:
        low_hunger = self.stats["hunger"] <= LOW_HUNGER_THRESHOLD
        low_mood = self.stats["mood"] <= LOW_MOOD_THRESHOLD

        energy_delta = int(effects.get("energy", 0))
        hunger_delta = int(effects.get("hunger", 0))
        mood_delta = int(effects.get("mood", 0))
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

        if hw_delta > 0 and (low_hunger or low_mood):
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

        if hunger_triggered:
            self.add_toast("Hambre! +ENE -rend.", UI_ORANGE)
        if mood_triggered:
            self.add_toast("Animo bajo! Rindes menos", UI_RED)

        deltas = (
            ("energy", energy_delta, "ENE", UI_CYAN),
            ("hunger", hunger_delta, "HAM", UI_GREEN),
            ("mood", mood_delta, "ANI", UI_ACCENT),
            ("homework", hw_delta, "TAR", UI_GREEN),
            ("money", money_delta, "$", UI_ACCENT),
        )
        for key, delta, tag, col in deltas:
            if delta == 0:
                continue
            if key == "money":
                self.stats[key] = max(0, self.stats[key] + delta)
                sign = "+" if delta > 0 else ""
                self.add_toast(f"{sign}${delta}", col if delta > 0 else UI_RED)
            else:
                self.stats[key] = max(0, min(100, self.stats[key] + delta))
                sign = "+" if delta > 0 else ""
                self.add_toast(f"{sign}{delta} {tag}", col if delta > 0 else UI_RED)

        if npc_id and "affinity" in effects and aff_delta != 0:
            self.npc_affinity[npc_id] = max(0, min(100, self.npc_affinity.get(npc_id, 0) + aff_delta))
            sign = "+" if aff_delta > 0 else ""
            self.add_toast(f"{sign}{aff_delta} Amistad", UI_PINK if aff_delta > 0 else UI_RED)

        if npc_id and "tribe_rep" in effects:
            tribe = self.npcs[npc_id]["tribe"]
            delta = int(effects["tribe_rep"])
            self.tribe_rep[tribe] = max(0, min(100, self.tribe_rep.get(tribe, 0) + delta))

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
        self.minutes += delta_minutes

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
            self.message_title = "NUEVO DIA EN SLACKER U"
            self.message_text = (
                "Te vencio la noche y amaneciste a las 08:30 en el Cuarto 204. "
                "Nuevo dia para avanzar la tarea antes del miercoles 18:00!"
            )
            self.mode = "message"

    def _furniture_aabb(self, furn: dict) -> tuple[float, float, float, float]:
        fw, fd = FURNITURE_FOOTPRINTS.get(furn["kind"], (0.75, 0.75))
        fx = float(furn["x"])
        fy = float(furn["y"])
        return (fx - fw * 0.5, fy - fd * 0.5, fx + fw * 0.5, fy + fd * 0.5)

    def _npc_aabb(self, npc: dict) -> tuple[float, float, float, float]:
        nx = float(npc["x"])
        ny = float(npc["y"])
        return (nx - NPC_HALF, ny - NPC_HALF, nx + NPC_HALF, ny + NPC_HALF)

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
            if self._aabb_overlap(pbox, self._furniture_aabb(furn)):
                return False
        for npc in self.npcs.values():
            if npc["room"] == self.room_id and self._aabb_overlap(pbox, self._npc_aabb(npc)):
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

        # 3) Muebles interactivos (distancia al borde real del mueble)
        for furn in room.get("furniture", []):
            if not furn.get("action"):
                continue
            d = self._dist_point_to_aabb(self.px, self.py, self._furniture_aabb(furn))
            if d < 0.85 and d < best_dist:
                best_dist = d
                best = ("furniture", furn)

        return best

    # ------------------------------------------------------------------
    # Actualización frame a frame
    # ------------------------------------------------------------------

    def update(self, inp: InputState, dt: float) -> None:
        if inp.quit_requested:
            self.running = False
            return

        dt = min(dt, 0.1)
        self.elapsed += dt

        # Actualizar toasts, flash de sala y estado modal
        for t in self.toasts:
            t.ttl -= dt
        self.toasts = [t for t in self.toasts if t.ttl > 0]
        if self.room_flash_ttl > 0:
            self.room_flash_ttl = max(0.0, self.room_flash_ttl - dt)
        if self.modal_status_ttl > 0:
            self.modal_status_ttl = max(0.0, self.modal_status_ttl - dt)

        if self.mode == "title":
            self._update_title(inp)
        elif self.mode == "play":
            self._update_play(inp, dt)
        elif self.mode == "dialogue":
            self._update_dialogue(inp)
        elif self.mode == "message":
            if "A" in inp.pressed or "B" in inp.pressed:
                self.mode = "play"
        elif self.mode == "phone":
            self._update_phone(inp)
        elif self.mode == "fridge":
            self._update_fridge(inp)
        elif self.mode == "shop":
            self._update_shop(inp)
        elif self.mode == "minigame_barista":
            self._update_barista(inp, dt)
        elif self.mode == "confirm_submit":
            self._update_confirm_submit(inp)
        elif self.mode == "controls":
            if "B" in inp.pressed or "Y" in inp.pressed or "A" in inp.pressed or "START" in inp.pressed:
                self.mode = self.controls_return_mode
        elif self.mode == "pause":
            self._update_pause(inp)
        elif self.mode == "slots":
            self._update_slots(inp)
        elif self.mode == "ending":
            self._update_ending(inp)

    def _open_controls(self, return_mode: str) -> None:
        self.toasts.clear()
        self.controls_return_mode = return_mode
        self.mode = "controls"

    def _open_slots(self, action: str, return_mode: str) -> None:
        self.toasts.clear()
        self.modal_status_text = ""
        self.modal_status_ttl = 0.0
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

    def _update_play(self, inp: InputState, dt: float) -> None:
        if "START" in inp.pressed:
            self._reset_walk_anim()
            self.toasts.clear()
            self.pause_cursor = 0
            self.pause_confirm = None
            self.mode = "pause"
            return
        if "X" in inp.pressed:
            self._reset_walk_anim()
            self.toasts.clear()
            self.modal_status_ttl = 0.0
            self.bp_holding = None
            self.mode = "phone"
            return
        if "Y" in inp.pressed:
            self._reset_walk_anim()
            self._open_controls("play")
            return

        # Movimiento isométrico alineado a pantalla (cruceta intuitiva)
        sx = (1 if inp.right else 0) - (1 if inp.left else 0)
        sy = (1 if inp.down else 0) - (1 if inp.up else 0)

        if sx != 0 or sy != 0:
            # Convertir dirección de pantalla (sx, sy) a grilla (gx, gy):
            # +sx -> (+gx, -gy) ; +sy -> (+gx, +gy)
            dgx = float(sx + sy)
            dgy = float(sy - sx)
            length = math.hypot(dgx, dgy)
            if length > 0:
                dgx /= length
                dgy /= length
            speed = 2.9 * dt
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

        # Globos ambientales estilo Habbo
        self._update_barks(dt)

        # Interacción con [A]
        if "A" in inp.pressed:
            target = self.find_nearest_interactable()
            if target is not None:
                self._interact_with(target[0], target[1])

    def _update_barks(self, dt: float) -> None:
        if self.active_bark_ttl > 0:
            self.active_bark_ttl -= dt
            if self.active_bark_ttl <= 0:
                self.active_bark_npc = None
        room_npcs = [n for n in self.npcs.values() if n["room"] == self.room_id and n.get("barks")]
        if not room_npcs:
            return
        self.bark_timer -= dt
        if self.bark_timer <= 0:
            self.bark_timer = 4.2
            npc = room_npcs[self._bark_counter % len(room_npcs)]
            barks = npc["barks"]
            self.active_bark_npc = npc["id"]
            self.active_bark_text = barks[(self._bark_counter // len(room_npcs)) % len(barks)]
            self.active_bark_ttl = 3.2
            self._bark_counter += 1

    def _interact_with(self, kind: str, obj: dict) -> None:
        if kind == "door":
            self.room_id = obj["target_room"]
            self.px = float(obj["target_x"])
            self.py = float(obj["target_y"])
            self.active_bark_npc = None
            self.active_bark_ttl = 0.0
            self._get_room_visual(self.room_id)
            self.room_flash_ttl = 1.8
            return

        if kind == "npc":
            npc_id = obj["id"]
            self.active_npc_id = npc_id
            day_key = f"{self.day_index}:{npc_id}"
            talked = self.flags.setdefault("npc_talked_days", {})
            dlgs = obj.get("dialogues", [])
            dlg = dlgs[min(self.day_index, len(dlgs) - 1)]
            base_choices = [dict(ch) for ch in dlg.get("choices", [])]

            special_choice: dict[str, Any] | None = None
            if npc_id == "maya" and self.can_trigger_route2_nerd():
                special_choice = {
                    "text": "Entregar proyecto con Club Nerd (Final 2)",
                    "reply": "Todo verificado! Nuestras graficas y tu investigacion hacen un proyecto de 10. Vamos a entregarlo!",
                    "effects": {"trigger_ending": "ruta2_nerd"},
                }
            elif npc_id == "bruno" and self.can_trigger_route3_espresso():
                special_choice = {
                    "text": "Cerrar entrega gourmet con Ensayo (Final 3)",
                    "reply": "Paz, espresso y un ensayo legendario! El Profe va a recordar esta entrega todo el semestre.",
                    "effects": {"trigger_ending": "ruta3_espresso"},
                }
            elif npc_id in ("leo", "valeria") and self.can_trigger_route4_slacker():
                special_choice = {
                    "text": "Activar excusa VIP legendaria (Final 4)",
                    "reply": "Con ese Pase VIP y nuestro carisma combinado, el Profesor nos va a aplaudir sin abrir el archivo!",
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

            cost = int(obj.get("cost", 0))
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
                self.add_toast(f"-${cost}", UI_RED)

            if stock_limit > 0:
                stock_uses[obj["id"]] = int(stock_uses.get(obj["id"], 0)) + 1

            if daily_limit > 0:
                daily_uses[daily_key] = int(daily_uses.get(daily_key, 0)) + 1

            if obj.get("sleep_mode") and self.minutes >= 20 * 60 and self.day_index < DEADLINE_DAY:
                self.day_index += 1
                self.minutes = DAY_START_MINUTES
                self.stats["energy"] = min(100, max(82, self.stats["energy"] + 65))
                self.stats["mood"] = min(100, self.stats["mood"] + 12)
                self.stats["hunger"] = max(0, self.stats["hunger"] - 15)
                self.message_title = obj["label"].upper()
                self.message_text = obj.get(
                    "night_message",
                    "Duermes toda la noche profundamente. Amaneces a las 08:30 listo para otro dia!",
                )
                self.add_toast(f"{DAYS[self.day_index]} 08:30", UI_CYAN)
                self.mode = "message"
                return

            self.message_title = obj["label"].upper()
            self.message_text = obj.get("message", "Listo!")
            self.mode = "message"
            self.apply_effects(effects, is_study=is_study)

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

    def _update_phone(self, inp: InputState) -> None:
        if self.bp_holding is None and ("B" in inp.pressed or "X" in inp.pressed):
            self.mode = "play"
            return
        if self.phone_tab == 0:
            if "START" in inp.pressed:
                self.mode = "play"
                return
            if "DPAD_LEFT" in inp.pressed or "DPAD_RIGHT" in inp.pressed:
                self.phone_tab = 1
                self.bp_holding = None
            return

        self._handle_backpack_grid_input(
            inp,
            on_left_edge=lambda: setattr(self, "phone_tab", 0),
            on_close=lambda: setattr(self, "mode", "play"),
            on_action_at=lambda entry: self.use_item(str(entry["item_id"]), uid=int(entry["uid"])),
        )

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
        total_rows = 1 + len(self.shop_items)
        if self.shop_cursor >= total_rows:
            self.shop_cursor = 0
        if "B" in inp.pressed or "START" in inp.pressed:
            self.mode = "play"
            return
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
        if "DPAD_UP" in inp.pressed:
            self.slots_cursor = (self.slots_cursor - 1) % SLOT_COUNT
        elif "DPAD_DOWN" in inp.pressed:
            self.slots_cursor = (self.slots_cursor + 1) % SLOT_COUNT
        elif "B" in inp.pressed:
            self.mode = self.slots_return_mode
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
                self.reset_new_game()

    def _update_ending(self, inp: InputState) -> None:
        if "A" in inp.pressed or "START" in inp.pressed:
            self.title_cursor = 0
            self.mode = "title"
        elif "X" in inp.pressed:
            self.reset_new_game()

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

    # ------------------------------------------------------------------
    # Renderizado 640x480
    # ------------------------------------------------------------------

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
            tex, ax, ay = self._furn_cache[furn["kind"]]
            sx, sy = grid_to_iso(float(furn["x"]), float(furn["y"]), draw_ox, draw_oy)
            drawables.append((self._furniture_aabb(furn), tex, sx - ax, sy - ay))

        # NPCs de la sala actual
        for npc in self.npcs.values():
            if npc["room"] != self.room_id:
                continue
            tex = self._get_char_texture(npc["id"], str(npc.get("facing", "SE")), 0)
            sx, sy = grid_to_iso(float(npc["x"]), float(npc["y"]), draw_ox, draw_oy)
            drawables.append((self._npc_aabb(npc), tex, sx - 19, sy - 58))

        # Jugador
        p_tex = self._get_char_texture("player", self.facing, self.walk_frame)
        psx, psy = grid_to_iso(self.px, self.py, draw_ox, draw_oy)
        pbox = (self.px - PLAYER_HALF, self.py - PLAYER_HALF, self.px + PLAYER_HALF, self.py + PLAYER_HALF)
        drawables.append((pbox, p_tex, psx - 19, psy - 58))

        for _, tex, dx, dy in self._sort_iso_drawables(drawables):
            b.blit_texture(tex, dx, dy)

        # Etiquetas de puertas discretas + globo Habbo sobre NPC
        self._render_world_overlays(draw_ox, draw_oy)

        # HUD superior (oculto en titulo, final, ranuras y controles)
        show_hud = self.mode not in ("title", "ending", "slots", "controls")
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
        elif self.mode == "ending":
            self._render_ending_overlay()

        if self.mode in ("play", "dialogue", "message"):
            self._render_toasts()

        b.present()

    def _render_world_overlays(self, ox: int, oy: int) -> None:
        b = self.backend
        # Nombres legibles sobre NPCs en la sala
        for npc in self.npcs.values():
            if npc["room"] != self.room_id:
                continue
            sx, sy = grid_to_iso(float(npc["x"]), float(npc["y"]), ox, oy)
            name = npc["name"]
            nw = text_width(name, 2) + 12
            nx = max(4, min(SCREEN_W - nw - 4, sx - nw // 2))
            ny = max(58, sy - 76)
            b.fill_rect(nx, ny, nw, 20, UI_PANEL_BG, 215)
            b.rect_outline(nx, ny, nw, 20, tuple(self.tribes_meta[npc["tribe"]]["color"]))
            b.draw_text(name, nx + 6, ny + 3, UI_WHITE, 2)

            # Globo de charla estilo Habbo
            if self.mode == "play" and self.active_bark_npc == npc["id"] and self.active_bark_ttl > 0:
                msg = self.active_bark_text
                lines = wrap_text(msg, 360, scale=2)[:2]
                bw = max((text_width(ln, 2) for ln in lines), default=0) + 16
                bh = 24 if len(lines) <= 1 else 42
                bx = max(8, min(SCREEN_W - bw - 8, sx - bw // 2))
                by = max(58, ny - bh - 5)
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

    def _render_hud(self) -> None:
        b = self.backend
        b.fill_rect(0, 0, SCREEN_W, 54, UI_TOP_BG, 240)
        b.fill_rect(0, 52, SCREEN_W, 2, UI_TOP_BORDER, 255)

        # Izquierda: sala, reloj y dinero (x=8..176)
        room_title = self.rooms[self.room_id]["short_name"].upper()
        if self.room_flash_ttl > 0:
            rw_box = min(172, text_width(room_title, 2) + 8)
            b.fill_rect(5, 3, rw_box, 20, (34, 62, 86))
            b.rect_outline(5, 3, rw_box, 20, UI_CYAN)
            b.draw_text(room_title, 9, 6, UI_CYAN, 2, 176)
        else:
            b.draw_text(room_title, 8, 6, UI_ACCENT, 2, 176)
        clock_str = self.format_clock()
        clock_col = UI_ORANGE if self.day_index == DEADLINE_DAY else UI_WHITE
        b.draw_text(clock_str, 8, 28, clock_col, 2, 120)
        money_x = 8 + text_width(clock_str, 2) + 10
        b.draw_text(f"${self.stats['money']}", money_x, 28, UI_ACCENT, 2, 178)

        # Centro: 4 barras de 90px de paso (ancho 84px)
        bars = [
            ("ENE", self.stats["energy"], UI_CYAN, True),
            ("HAM", self.stats["hunger"], UI_GREEN, True),
            ("ANI", self.stats["mood"], UI_ACCENT, True),
            ("TAR", self.stats["homework"], UI_PINK, False),
        ]
        bx = 184
        for label, val, base_col, low_alert in bars:
            if low_alert and val <= LOW_HUNGER_THRESHOLD:
                col = UI_RED
                lbl_col = UI_RED
            elif not low_alert and val >= 100:
                col = (82, 246, 138)
                lbl_col = col
            else:
                col = base_col
                lbl_col = UI_MUTED
            val_col = UI_RED if (low_alert and val <= 25) else UI_WHITE
            val_s = str(val)
            b.draw_text(label, bx, 6, lbl_col, 2)
            b.draw_text(val_s, bx + 84 - text_width(val_s, 2), 6, val_col, 2)
            b.fill_rect(bx, 28, 84, 16, (12, 16, 24))
            b.rect_outline(bx, 28, 84, 16, UI_RED if (low_alert and val <= 25) else (70, 86, 108))
            fill_w = max(0, min(80, int(80 * val / 100)))
            if fill_w > 0:
                b.fill_rect(bx + 2, 30, fill_w, 12, col)
            bx += 90

        # Derecha: atajos rapidos legibles (x=552..634)
        b.draw_text("[X]Cel", 554, 6, UI_CYAN, 2)
        b.draw_text("[Y]Ayu", 554, 28, UI_ACCENT, 2)

    def _render_interact_prompt(self) -> None:
        b = self.backend
        target = self.find_nearest_interactable()
        if target is None:
            hint = "[A]Accion  [X]Cel  [Y]Ayuda  [ST]Pausa"
            hw = text_width(hint, 2) + 24
            hx = (SCREEN_W - hw) // 2
            hy = SCREEN_H - 32
            b.fill_rect(hx, hy, hw, 28, UI_TOP_BG, 220)
            b.draw_text(hint, hx + 12, hy + 7, UI_MUTED, 2)
            return

        kind, obj = target
        if kind == "npc":
            label = f"[A] Hablar con {obj['name']} ({obj['tribe']})"
            short_label = f"[A] Hablar: {obj['name']}"
            border = tuple(self.tribes_meta[obj["tribe"]]["color"])
        elif kind == "door":
            label = f"[A] {obj['label']}"
            short_label = label
            border = UI_ACCENT
        elif (bool(obj.get("submit_action")) or obj.get("id") == "my_desk") and self.stats["homework"] >= 100:
            sub_txt = obj["submit_action"] if isinstance(obj.get("submit_action"), str) else "Entregar tarea (100%)"
            label = f"[A] {obj['label']}: {sub_txt}"
            short_label = f"[A] {sub_txt}"
            border = UI_GREEN
        elif int(obj.get("stock_limit", 0)) > 0:
            limit = int(obj["stock_limit"])
            used = int(self.flags.get("stock_uses", {}).get(obj["id"], 0))
            left = max(0, limit - used)
            if left > 0:
                label = f"[A] {obj['label']}: {obj['action']} ({left}/{limit})"
                short_label = f"[A] {obj['action']} ({left}/{limit})"
                border = UI_CYAN
            else:
                label = f"[A] {obj['label']}: Vacio (solo mostaza)"
                short_label = "[A] Vacio (solo mostaza)"
                border = UI_MUTED
        elif int(obj.get("daily_limit", 0)) > 0 and int(self.flags.get("daily_uses", {}).get(f"{self.day_index}:{obj['id']}", 0)) >= int(obj["daily_limit"]):
            label = f"[A] {obj['label']}: {obj['action']} (agotado hoy)"
            short_label = f"[A] {obj['action']} (agotado)"
            border = UI_MUTED
        else:
            label = f"[A] {obj['label']}: {obj['action']}"
            short_label = f"[A] {obj['action']}"
            border = UI_CYAN

        max_box_w = SCREEN_W - 24
        if text_width(label, 2) + 24 > max_box_w:
            label = short_label

        if text_width(label, 2) + 24 <= max_box_w:
            pw = text_width(label, 2) + 24
            px = (SCREEN_W - pw) // 2
            py = SCREEN_H - 38
            ph = 32
            b.fill_rect(px, py, pw, ph, UI_PANEL_BG, 235)
            b.rect_outline(px, py, pw, ph, border)
            b.draw_text(label, px + 12, py + 9, UI_WHITE, 2)
        else:
            lines = wrap_text(label, max_box_w - 24, scale=2)[:2]
            pw = max((text_width(ln, 2) for ln in lines), default=0) + 24
            px = (SCREEN_W - pw) // 2
            ph = 48
            py = SCREEN_H - 52
            b.fill_rect(px, py, pw, ph, UI_PANEL_BG, 235)
            b.rect_outline(px, py, pw, ph, border)
            ly = py + 7
            for ln in lines:
                b.draw_text(ln, px + 12, ly, UI_WHITE, 2)
                ly += 18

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

        if npc is not None:
            b.blit_texture(self._portrait_cache[npc["id"]], bx + 10, by + 10)
            tcol = tuple(self.tribes_meta[npc["tribe"]]["color"])
            aff = self.npc_affinity.get(npc["id"], 0)
            header = f"{npc['name'].upper()} ({npc['tribe']}) {aff}%"
            b.draw_text(header, bx + 76, by + 10, tcol, 2, bx + bw - 10)

        tx = bx + 76
        ty = by + 32
        max_text_lines = 3 if many_choices else 4
        for line in wrap_text(self.dialogue_text, bw - 88, scale=2)[:max_text_lines]:
            b.draw_text(line, tx, ty, UI_WHITE, 2, bx + bw - 10)
            ty += 18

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
                prefix = "> " if sel else "  "
                c_lines = wrap_text(prefix + ch["text"], bw - 40, scale=2)[:2]
                if is_cd:
                    c_col = UI_MUTED
                elif is_end:
                    c_col = UI_GREEN
                else:
                    c_col = UI_ACCENT if sel else UI_WHITE
                if len(c_lines) <= 1:
                    b.draw_text(c_lines[0] if c_lines else prefix, bx + 18, cy + (row_h - 14) // 2, c_col, 2, bx + bw - 18)
                else:
                    b.draw_text(c_lines[0], bx + 18, cy + 4, c_col, 2, bx + bw - 18)
                    b.draw_text(c_lines[1], bx + 18, cy + 21, c_col, 2, bx + bw - 18)
                cy += step_y
        else:
            cta = "[A] Continuar"
            b.draw_text(cta, bx + bw - 16 - text_width(cta, 2), by + bh - 24, UI_ACCENT, 2)

    def _render_message_box(self) -> None:
        b = self.backend
        bx, by, bw, bh = 24, 250, 592, 194
        b.fill_rect(bx, by, bw, bh, UI_PANEL_BG, 245)
        b.rect_outline(bx, by, bw, bh, UI_CYAN)
        b.draw_text(self.message_title, bx + 16, by + 14, UI_ACCENT, 2, bx + bw - 16)
        ty = by + 40
        for line in wrap_text(self.message_text, bw - 32, scale=2)[:6]:
            b.draw_text(line, bx + 16, ty, UI_WHITE, 2, bx + bw - 16)
            ty += 20
        cta = "[A] Aceptar"
        b.draw_text(cta, bx + bw - 16 - text_width(cta, 2), by + bh - 26, UI_CYAN, 2)

    def _render_confirm_submit(self) -> None:
        b = self.backend
        bx, by, bw, bh = 24, 200, 592, 232
        b.fill_rect(bx, by, bw, bh, UI_PANEL_BG, 248)
        b.rect_outline(bx, by, bw, bh, UI_GREEN)
        b.draw_text("TAREA LISTA AL 100%!", bx + 18, by + 14, UI_GREEN, 2, bx + bw - 18)
        desc = (
            "Puedes seguir explorando hasta el MIE 18:00 o entregar ya para cerrar el Capitulo 1."
            if self.day_index < DEADLINE_DAY
            else "Ya es miercoles! Quieres enviar el PDF final ahora y cerrar el Capitulo 1?"
        )
        ty = by + 42
        for line in wrap_text(desc, bw - 36, scale=2)[:3]:
            b.draw_text(line, bx + 18, ty, UI_WHITE, 2, bx + bw - 18)
            ty += 19
        opts = self._confirm_submit_options()
        cy = by + 108
        for i, (_, lbl) in enumerate(opts):
            sel = i == self.confirm_submit_cursor
            b.fill_rect(bx + 18, cy, bw - 36, 40, UI_PANEL_ALT if sel else (18, 24, 36))
            if sel:
                b.rect_outline(bx + 18, cy, bw - 36, 40, UI_ACCENT)
            b.draw_text(("> " if sel else "  ") + lbl, bx + 28, cy + 12, UI_ACCENT if sel else UI_WHITE, 2, bx + bw - 24)
            cy += 48
        b.draw_text("[A] Confirmar   [B] Cancelar", bx + 18, by + bh - 26, UI_CYAN, 2)

    def _render_phone_overlay(self) -> None:
        b = self.backend
        bx, by, bw, bh = 12, 58, 616, 414
        b.fill_rect(bx, by, bw, bh, UI_PANEL_BG, 246)
        b.rect_outline(bx, by, bw, bh, UI_CYAN)
        b.draw_text("TELEFONO - SLACKER U", bx + 16, by + 8, UI_ACCENT, 2, bx + bw - 16)
        b.fill_rect(bx + 14, by + 28, bw - 28, 2, UI_TOP_BORDER)

        # Barra de 2 pestanas: [ESTADO] / [MOCHILA(N)]
        total_items = sum(self.inventory.values())
        tab_y = by + 34
        tab0_sel = self.phone_tab == 0
        tab1_sel = self.phone_tab == 1
        b.fill_rect(bx + 16, tab_y, 114, 24, UI_PANEL_ALT if tab0_sel else (18, 24, 36))
        b.rect_outline(bx + 16, tab_y, 114, 24, UI_ACCENT if tab0_sel else UI_TOP_BORDER)
        b.draw_text("[ESTADO]", bx + 26, tab_y + 5, UI_ACCENT if tab0_sel else UI_MUTED, 2)

        tab1_lbl = f"[MOCHILA({total_items})]"
        tab1_w = max(156, text_width(tab1_lbl, 2) + 20)
        b.fill_rect(bx + 138, tab_y, tab1_w, 24, UI_PANEL_ALT if tab1_sel else (18, 24, 36))
        b.rect_outline(bx + 138, tab_y, tab1_w, 24, UI_ACCENT if tab1_sel else UI_TOP_BORDER)
        b.draw_text(tab1_lbl, bx + 148, tab_y + 5, UI_ACCENT if tab1_sel else UI_MUTED, 2)

        hint_lbl = "<IZQ/DER>"
        b.draw_text(hint_lbl, bx + bw - 16 - text_width(hint_lbl, 2), tab_y + 5, UI_CYAN, 2)

        if self.phone_tab == 0:
            # Progreso de tarea y alertas de estado
            hw = self.stats["homework"]
            b.fill_rect(bx + 16, by + 66, bw - 32, 78, UI_PANEL_ALT)
            b.rect_outline(bx + 16, by + 66, bw - 32, 78, UI_GREEN if hw >= 100 else UI_TOP_BORDER)
            b.draw_text(f"TAREA: {hw}%", bx + 26, by + 74, UI_GREEN if hw >= 100 else UI_ACCENT, 2)

            bar_x, bar_y, bar_w = bx + 178, by + 74, bw - 206
            b.fill_rect(bar_x, bar_y, bar_w, 14, (14, 18, 28))
            b.rect_outline(bar_x, bar_y, bar_w, 14, (70, 86, 108))
            hw_fill = max(0, min(bar_w - 4, int((bar_w - 4) * hw / 100)))
            if hw_fill > 0:
                b.fill_rect(bar_x + 2, bar_y + 2, hw_fill, 10, UI_GREEN if hw >= 100 else UI_PINK)

            if hw >= 100:
                status_txt = "Lista para entregar en laptop!"
                status_col = UI_GREEN
            else:
                rem = self.minutes_until_deadline()
                status_txt = f"Plazo MIE 18:00 (faltan {rem // 60}h {rem % 60:02d}m)"
                status_col = UI_ORANGE if self.day_index == DEADLINE_DAY else UI_WHITE
            b.draw_text(status_txt, bx + 26, by + 98, status_col, 2, bx + bw - 24)

            alerts: list[str] = []
            if self.stats["energy"] <= 25:
                alerts.append("ENE baja")
            if self.stats["hunger"] <= LOW_HUNGER_THRESHOLD:
                alerts.append("Hambre")
            if self.stats["mood"] <= LOW_MOOD_THRESHOLD:
                alerts.append("Animo bajo")
            if alerts:
                b.draw_text("ALERTA: " + " / ".join(alerts), bx + 26, by + 120, UI_RED, 2, bx + bw - 24)
            else:
                b.draw_text("En forma para el campus!", bx + 26, by + 120, UI_CYAN, 2, bx + bw - 24)

            # Columna izquierda: Tribus
            b.draw_text("TRIBUS", bx + 16, by + 154, UI_CYAN, 2)
            ty = by + 178
            for t_name, meta in self.tribes_meta.items():
                rep = self.tribe_rep.get(t_name, 0)
                col = tuple(meta["color"])
                rep_s = f"{rep}%"
                b.draw_text(t_name, bx + 16, ty, UI_WHITE, 2)
                b.draw_text(rep_s, bx + 246 - text_width(rep_s, 2), ty, col, 2)
                b.fill_rect(bx + 16, ty + 18, 230, 10, (14, 18, 28))
                b.rect_outline(bx + 16, ty + 18, 230, 10, (70, 86, 108))
                fill_w = max(0, min(226, int(226 * rep / 100)))
                if fill_w > 0:
                    b.fill_rect(bx + 18, ty + 20, fill_w, 6, col)
                ty += 46

            # Columna derecha: Amigos / NPCs
            rx = bx + 292
            b.draw_text("AMIGOS", rx, by + 154, UI_PINK, 2)
            ny = by + 178
            for npc in list(self.npcs.values())[:4]:
                aff = self.npc_affinity.get(npc["id"], 0)
                room_short = self.rooms[npc["room"]]["short_name"]
                aff_s = f"{aff}%"
                b.draw_text(f"{npc['name']} ({npc['tribe']})", rx, ny, UI_WHITE, 2, bx + bw - 68)
                b.draw_text(aff_s, bx + bw - 18 - text_width(aff_s, 2), ny, UI_ACCENT, 2)
                b.draw_text(f"Lugar: {room_short}", rx, ny + 18, UI_MUTED, 2, bx + bw - 18)
                ny += 46
        else:
            # Pestana 1: Mochila Escolar 6x4 estilo Resident Evil 4
            snack_cnt = self.backpack_snack_count()
            used_cells = self.backpack_used_cells()
            b.draw_text(f"BOCADILLOS: {snack_cnt}/{MAX_PLAYER_SNACKS}", bx + 20, by + 64, UI_GREEN if snack_cnt < MAX_PLAYER_SNACKS else UI_ORANGE, 2)

            gx, gy, cell_px = bx + 24, by + 98, 48
            self._render_backpack_grid(gx, gy, cell_px, focused=True)
            b.draw_text(f"CELDAS: {used_cells}/24", bx + 20, gy + BACKPACK_ROWS * cell_px + 12, UI_CYAN, 2)

            # Ficha derecha del objeto bajo el cursor o agarrado
            rx = gx + BACKPACK_COLS * cell_px + 20
            ry = by + 64
            rw = bx + bw - 14 - rx
            rh = 308
            b.fill_rect(rx, ry, rw, rh, (18, 24, 36))
            b.rect_outline(rx, ry, rw, rh, UI_TOP_BORDER)

            active_entry = self.bp_holding if self.bp_holding is not None else self._backpack_item_at(self.bp_cx, self.bp_cy)
            if active_entry is not None:
                iid = str(active_entry["item_id"])
                item = self.items_by_id.get(iid, {})
                b.blit_texture(self._get_item_icon(iid), rx + 10, ry + 10)
                name_lines = wrap_text(str(item.get("name", iid)), rw - 50, scale=2)[:2]
                ny = ry + 14 if len(name_lines) == 1 else ry + 6
                for nline in name_lines:
                    b.draw_text(nline, rx + 40, ny, UI_ACCENT, 2, rx + rw - 10)
                    ny += 16
                sz_lbl = f"{active_entry['w']}x{active_entry['h']}"
                sz_w = text_width(sz_lbl, 2)
                b.draw_text(str(item.get("tag", "")), rx + 10, ry + 40, UI_PINK, 2, rx + rw - 18 - sz_w)
                b.draw_text(sz_lbl, rx + rw - 10 - sz_w, ry + 40, UI_CYAN, 2)

                ty = ry + 62
                for line in wrap_text(str(item.get("description", "")), rw - 20, scale=2)[:4]:
                    b.draw_text(line, rx + 10, ty, UI_WHITE, 2, rx + rw - 10)
                    ty += 18

                if iid in ("ensayo_reciclado", "pase_vip"):
                    kmsg, kcol = self._key_item_status_message(iid)
                    ky = ry + 142
                    for line in wrap_text(kmsg, rw - 20, scale=2)[:3]:
                        b.draw_text(line, rx + 10, ky, kcol, 2, rx + rw - 10)
                        ky += 18
                elif item.get("consumable"):
                    eff_str = self._format_effects_summary(item.get("effects", {}))
                    if eff_str:
                        ey = ry + 146
                        for line in wrap_text(eff_str, rw - 20, scale=2)[:2]:
                            b.draw_text(line, rx + 10, ey, UI_GREEN, 2, rx + rw - 10)
                            ey += 18

                b.fill_rect(rx + 10, ry + 206, rw - 20, 2, UI_TOP_BORDER)
                if self.bp_holding is not None:
                    b.draw_text("MOVIENDO OBJETO", rx + 10, ry + 212, UI_ACCENT, 2, rx + rw - 10)
                    b.draw_text("[DPAD] Mover", rx + 10, ry + 231, UI_WHITE, 2, rx + rw - 10)
                    b.draw_text("[Y/X] Rotar 90", rx + 10, ry + 250, UI_CYAN, 2, rx + rw - 10)
                    b.draw_text("[A] Soltar", rx + 10, ry + 269, UI_GREEN, 2, rx + rw - 10)
                    b.draw_text("[B] Cancelar", rx + 10, ry + 288, UI_MUTED, 2, rx + rw - 10)
                else:
                    if item.get("consumable"):
                        b.draw_text("[A] Usar objeto", rx + 10, ry + 216, UI_GREEN, 2)
                    else:
                        b.draw_text("[A] Ver pista", rx + 10, ry + 216, UI_ACCENT, 2)
                    b.draw_text("[Y] Mover / Rotar", rx + 10, ry + 238, UI_CYAN, 2)
                    b.draw_text("[ST] Auto-ordenar", rx + 10, ry + 258, UI_WHITE, 2)
                    b.draw_text("[B/X] Cerrar", rx + 10, ry + 278, UI_MUTED, 2)
            else:
                b.draw_text("MOCHILA ESCOLAR", rx + 10, ry + 16, UI_ACCENT, 2)
                msg = (
                    "Tu mochila 6x4 esta vacia! Compra apuntes en Cafeteria o abre el Mini-refri."
                    if not self.backpack_items
                    else "Mueve el cursor sobre un bloque para usar o acomodar."
                )
                ty = ry + 48
                for line in wrap_text(msg, rw - 20, scale=2)[:5]:
                    b.draw_text(line, rx + 10, ty, UI_WHITE, 2, rx + rw - 10)
                    ty += 18
                b.draw_text("[ST] Auto-ordenar", rx + 10, ry + 254, UI_CYAN, 2)
                b.draw_text("[IZQ] Volver a Estado", rx + 10, ry + 276, UI_MUTED, 2)

        # Pie con estado modal o finales descubiertos
        unlocked_count = len(self.profile.get("endings_unlocked", []))
        b.fill_rect(bx + 14, by + bh - 32, bw - 28, 2, UI_TOP_BORDER)
        close_lbl = "[B/X] Cerrar"
        close_w = text_width(close_lbl, 2)
        if self.modal_status_ttl > 0 and self.modal_status_text:
            b.draw_text(self.modal_status_text, bx + 16, by + bh - 24, self.modal_status_color, 2, bx + bw - close_w - 28)
        else:
            b.draw_text(f"FINALES: {unlocked_count}/5", bx + 16, by + bh - 24, UI_ACCENT, 2)
        b.draw_text(close_lbl, bx + bw - 16 - close_w, by + bh - 24, UI_CYAN, 2)

    def _backpack_item_colors(self, item_id: str) -> tuple[tuple[int, int, int], tuple[int, int, int]]:
        cat = str(self.items_by_id.get(item_id, {}).get("category", "snack"))
        if cat == "key":
            return (126, 78, 34), UI_ACCENT
        if cat == "study":
            return (44, 86, 142), UI_CYAN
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

    def _render_fridge_overlay(self) -> None:
        b = self.backend
        bx, by, bw, bh = 12, 58, 616, 414
        b.fill_rect(bx, by, bw, bh, UI_PANEL_BG, 248)
        b.rect_outline(bx, by, bw, bh, UI_CYAN)
        b.draw_text("MINI-REFRI (CUARTO 204)", bx + 16, by + 8, UI_ACCENT, 2)
        tot_s = f"REFRI: {self.fridge_total_count()}/{FRIDGE_MAX_TOTAL}"
        b.draw_text(tot_s, bx + bw - 16 - text_width(tot_s, 2), by + 8, UI_CYAN, 2)
        b.fill_rect(bx + 14, by + 28, bw - 28, 2, UI_TOP_BORDER)

        # Panel izquierdo: contenido del Mini-refri
        lx, ly, lw, lh = bx + 10, by + 36, 274, 336
        f_active = self.fridge_focus == "fridge"
        b.fill_rect(lx, ly, lw, lh, (18, 24, 36))
        b.rect_outline(lx, ly, lw, lh, UI_ACCENT if f_active else UI_TOP_BORDER)
        b.draw_text("BOCADILLOS EN REFRI", lx + 10, ly + 8, UI_ACCENT if f_active else UI_CYAN, 2)

        fridge_list = self._fridge_items_list()
        if not fridge_list:
            b.draw_text("Refri vacio!", lx + 14, ly + 72, UI_MUTED, 2)
            for line in wrap_text("Compra snacks en la Cafeteria para llenarlo.", lw - 28, scale=2)[:3]:
                b.draw_text(line, lx + 14, ly + 102, UI_WHITE, 2, lx + lw - 10)
                ly += 18
        else:
            cursor = max(0, min(len(fridge_list) - 1, self.fridge_cursor))
            start_idx = max(0, min(cursor - 3, max(0, len(fridge_list) - 6)))
            ry = ly + 32
            for idx, (item_id, qty, item) in enumerate(fridge_list[start_idx:start_idx + 6], start=start_idx):
                sel = f_active and idx == cursor
                b.fill_rect(lx + 8, ry, lw - 16, 32, UI_PANEL_ALT if sel else (24, 32, 46))
                b.rect_outline(lx + 8, ry, lw - 16, 32, UI_ACCENT if sel else (52, 68, 92))
                b.blit_texture(self._get_item_icon(item_id), lx + 12, ry + 4)
                b.draw_text(str(item["name"]), lx + 42, ry + 9, UI_ACCENT if sel else UI_WHITE, 2, lx + lw - 48)
                q_s = f"x{qty}"
                b.draw_text(q_s, lx + lw - 14 - text_width(q_s, 2), ry + 9, UI_GREEN, 2)
                ry += 35

            _, _, sel_item = fridge_list[cursor]
            eff = self._format_effects_summary(sel_item.get("effects", {})) or "Comestible"
            b.fill_rect(lx + 8, ly + 244, lw - 16, 62, (24, 32, 46))
            b.rect_outline(lx + 8, ly + 244, lw - 16, 62, UI_TOP_BORDER)
            b.draw_text(str(sel_item["name"]), lx + 14, ly + 250, UI_ACCENT, 2, lx + lw - 14)
            ey = ly + 270
            for line in wrap_text(eff, lw - 28, scale=2)[:2]:
                b.draw_text(line, lx + 14, ey, UI_CYAN, 2, lx + lw - 14)
                ey += 16
            b.draw_text("[A]Mochila [Y]Comer", lx + 12, ly + 312, UI_GREEN, 2, lx + lw - 10)

        # Panel derecho: Mochila Escolar 6x4 en vivo
        rx, ry, rw, rh = bx + 292, by + 36, 314, 336
        bp_active = self.fridge_focus == "backpack"
        b.fill_rect(rx, ry, rw, rh, (18, 24, 36))
        b.rect_outline(rx, ry, rw, rh, UI_ACCENT if bp_active else UI_TOP_BORDER)
        b.draw_text("MOCHILA ESCOLAR 6x4", rx + 10, ry + 8, UI_ACCENT if bp_active else UI_CYAN, 2)
        snack_cnt = self.backpack_snack_count()
        used_cells = self.backpack_used_cells()
        b.draw_text(f"BOC:{snack_cnt}/{MAX_PLAYER_SNACKS}", rx + 10, ry + 28, UI_GREEN if snack_cnt < MAX_PLAYER_SNACKS else UI_ORANGE, 2)
        b.draw_text(f"CELDAS:{used_cells}/24", rx + 160, ry + 28, UI_CYAN, 2)

        gx = rx + (rw - BACKPACK_COLS * 44) // 2
        gy = ry + 64
        self._render_backpack_grid(gx, gy, 44, focused=bp_active)

        active_entry = self.bp_holding if self.bp_holding is not None else self._backpack_item_at(self.bp_cx, self.bp_cy)
        if active_entry is not None:
            it = self.items_by_id.get(str(active_entry["item_id"]), {})
            b.draw_text(f"{it.get('name', '')} ({active_entry['w']}x{active_entry['h']})", rx + 12, ry + 264, UI_WHITE, 2, rx + rw - 12)
        else:
            b.draw_text("Casilla vacia", rx + 12, ry + 264, UI_MUTED, 2)

        if self.bp_holding is not None:
            b.draw_text("[Y/X]Rot [A]Pon [B]Can", rx + 12, ry + 312, UI_ACCENT, 2, rx + rw - 12)
        else:
            b.draw_text("[A]Refri [Y]Mov [ST]Ord", rx + 12, ry + 312, UI_CYAN, 2, rx + rw - 12)

        # Pie con franja fija de estado
        b.fill_rect(bx + 14, by + bh - 32, bw - 28, 2, UI_TOP_BORDER)
        close_lbl = "[B] Cerrar"
        close_w = text_width(close_lbl, 2)
        if self.modal_status_ttl > 0 and self.modal_status_text:
            b.draw_text(self.modal_status_text, bx + 16, by + bh - 24, self.modal_status_color, 2, bx + bw - close_w - 28)
        else:
            b.draw_text("[X] Cambiar panel", bx + 16, by + bh - 24, UI_ACCENT, 2)
        b.draw_text(close_lbl, bx + bw - 16 - close_w, by + bh - 24, UI_CYAN, 2)

    def _render_shop_overlay(self) -> None:
        b = self.backend
        bx, by, bw, bh = 12, 58, 616, 414
        b.fill_rect(bx, by, bw, bh, UI_PANEL_BG, 248)
        b.rect_outline(bx, by, bw, bh, UI_ACCENT)
        b.draw_text("CAFETERIA", bx + 16, by + 10, UI_ACCENT, 2)
        money_str = f"DINERO: ${self.stats['money']}"
        b.draw_text(money_str, bx + bw - 16 - text_width(money_str, 2), by + 10, UI_GREEN, 2)
        b.fill_rect(bx + 14, by + 30, bw - 28, 2, UI_TOP_BORDER)

        # Fila 0: Turno Barista Expres
        ry = by + 38
        sel0 = self.shop_cursor == 0
        shifts_used = int(self.flags.get("daily_uses", {}).get(f"{self.day_index}:barista_shift", 0))
        shifts_left = max(0, BARISTA_MAX_SHIFTS_PER_DAY - shifts_used)
        b.fill_rect(bx + 16, ry, bw - 32, 32, UI_PANEL_ALT if sel0 else (28, 34, 48))
        b.rect_outline(bx + 16, ry, bw - 32, 32, UI_ACCENT if sel0 else UI_TOP_BORDER)
        prefix0 = "> " if sel0 else "  "
        b.draw_text(prefix0 + "TRABAJO: BARISTA EXPRES", bx + 24, ry + 9, UI_ACCENT if sel0 else UI_WHITE, 2, bx + bw - 150)
        shift_lbl = f"({shifts_left}/2 hoy)" if shifts_left > 0 else "(Agotado hoy)"
        b.draw_text(shift_lbl, bx + bw - 24 - text_width(shift_lbl, 2), ry + 9, UI_GREEN if shifts_left > 0 else UI_MUTED, 2)
        ry += 34

        # Filas 1..N: items de cafe
        for idx, item in enumerate(self.shop_items, start=1):
            sel = self.shop_cursor == idx
            item_id = str(item["id"])
            price = int(item.get("price", 0))
            goes_fridge = bool(item.get("goes_to_fridge", False))
            owned_qty = self.count_fridge_item(item_id) if goes_fridge else self.count_item(item_id)
            dest_tag = "->REFRI" if goes_fridge else "->MOCH"
            can_afford = self.stats["money"] >= price

            b.fill_rect(bx + 16, ry, bw - 32, 32, UI_PANEL_ALT if sel else (18, 24, 36))
            b.rect_outline(bx + 16, ry, bw - 32, 32, UI_ACCENT if sel else UI_TOP_BORDER)
            b.blit_texture(self._get_item_icon(item_id), bx + 22, ry + 4)
            b.draw_text(str(item["name"]), bx + 54, ry + 9, UI_ACCENT if sel else UI_WHITE, 2, bx + 260)
            b.draw_text(dest_tag, bx + 270, ry + 9, UI_CYAN if goes_fridge else UI_PINK, 2, bx + bw - 138)
            price_s = f"${price}"
            b.draw_text(price_s, bx + bw - 82 - text_width(price_s, 2), ry + 9, UI_GREEN if can_afford else UI_RED, 2)
            qty_s = f"x{owned_qty}"
            b.draw_text(qty_s, bx + bw - 24 - text_width(qty_s, 2), ry + 9, UI_CYAN if owned_qty > 0 else UI_MUTED, 2)
            ry += 34

        # Panel inferior descriptivo
        dbox_y = by + 282
        b.fill_rect(bx + 16, dbox_y, bw - 32, 92, (18, 24, 36))
        b.rect_outline(bx + 16, dbox_y, bw - 32, 92, UI_TOP_BORDER)
        profile = getattr(self.backend, "input_profile", "tekko")
        if self.shop_cursor == 0:
            ctrl_hint = (
                "Sirve pedidos con WASD/Flechas o C/Z/X/V."
                if profile == "pc"
                else "Sirve pedidos con Cruceta o X/A/B/Y."
            )
            b.draw_text(f"TURNO BARISTA ({shifts_left}/2 hoy, 45s)", bx + 24, dbox_y + 8, UI_ACCENT, 2, bx + bw - 24)
            b.draw_text(ctrl_hint, bx + 24, dbox_y + 28, UI_WHITE, 2, bx + bw - 24)
            b.draw_text(f"Gana $3-$4 + propinas (max ${BARISTA_MAX_PAY_PER_SHIFT})!", bx + 24, dbox_y + 48, UI_WHITE, 2, bx + bw - 24)
            b.draw_text("Coste: -18 ENE  -10 HAM  +60m", bx + 24, dbox_y + 68, UI_CYAN, 2, bx + bw - 24)
        elif 1 <= self.shop_cursor <= len(self.shop_items):
            sel_item = self.shop_items[self.shop_cursor - 1]
            sel_id = str(sel_item["id"])
            goes_fridge = bool(sel_item.get("goes_to_fridge", False))
            ty = dbox_y + 8
            for line in wrap_text(str(sel_item.get("description", "")), bw - 52, scale=2)[:2]:
                b.draw_text(line, bx + 24, ty, UI_WHITE, 2, bx + bw - 24)
                ty += 18
            if sel_item.get("consumable"):
                eff_str = self._format_effects_summary(sel_item.get("effects", {}))
                b.draw_text(eff_str, bx + 24, dbox_y + 48, UI_CYAN, 2, bx + bw - 24)
            else:
                b.draw_text("Objeto clave para desbloquear Final", bx + 24, dbox_y + 48, UI_PINK, 2, bx + bw - 24)

            price = int(sel_item.get("price", 0))
            daily_limit = int(sel_item.get("daily_buy_limit", 0))
            bought_today = int(self.flags.get("daily_uses", {}).get(f"{self.day_index}:buy_{sel_id}", 0))
            max_owned = int(sel_item.get("max_owned", 0))
            if daily_limit > 0 and bought_today >= daily_limit:
                status_s, status_c = f"Limite hoy alcanzado ({bought_today}/{daily_limit})", UI_ORANGE
            elif max_owned > 0 and self.count_item(sel_id) >= max_owned:
                status_s, status_c = f"Ya lo llevas en mochila (max {max_owned})", UI_ORANGE
            elif goes_fridge and (self.count_fridge_item(sel_id) >= FRIDGE_MAX_PER_ITEM or self.fridge_total_count() >= FRIDGE_MAX_TOTAL):
                status_s, status_c = "Mini-refri lleno!", UI_ORANGE
            elif self.stats["money"] < price:
                status_s, status_c = f"Falta dinero (tienes ${self.stats['money']})", UI_RED
            elif goes_fridge:
                status_s, status_c = f"[A] Comprar ${price} -> REFRI (hay {self.count_fridge_item(sel_id)})", UI_GREEN
            else:
                lim_txt = f" ({bought_today}/{daily_limit} hoy)" if daily_limit > 0 else ""
                status_s, status_c = f"[A] Comprar ${price} -> MOCHILA{lim_txt}", UI_GREEN
            b.draw_text(status_s, bx + 24, dbox_y + 68, status_c, 2, bx + bw - 24)

        b.fill_rect(bx + 14, by + bh - 32, bw - 28, 2, UI_TOP_BORDER)
        exit_lbl = "[B] Salir"
        exit_w = text_width(exit_lbl, 2)
        if self.modal_status_ttl > 0 and self.modal_status_text:
            b.draw_text(self.modal_status_text, bx + 16, by + bh - 24, self.modal_status_color, 2, bx + bw - exit_w - 28)
        else:
            b.draw_text("[A] Elegir/Comprar", bx + 16, by + bh - 24, UI_ACCENT, 2)
        b.draw_text(exit_lbl, bx + bw - 16 - exit_w, by + bh - 24, UI_CYAN, 2)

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
        bx, by, bw, bh = 12, 18, 616, 444
        b.fill_rect(bx, by, bw, bh, UI_PANEL_BG, 248)
        b.rect_outline(bx, by, bw, bh, UI_ACCENT)
        b.draw_text("CONTROLES - SLACKER U", bx + 18, by + 12, UI_ACCENT, 2)
        b.fill_rect(bx + 14, by + 34, bw - 28, 2, UI_TOP_BORDER)

        # Cabecera tabla
        y = by + 44
        b.draw_text("ACCION", bx + 20, y, UI_CYAN, 2)
        b.draw_text("PC", bx + 216, y, UI_CYAN, 2)
        b.draw_text("TEKKO", bx + 412, y, UI_CYAN, 2)
        y += 24

        rows = [
            ("Caminar", "Flechas/WASD", "Cruceta/Stick"),
            ("Accion/OK", "Z / Enter", "Boton A"),
            ("Volver", "X / Backsp", "Boton B"),
            ("Telefono", "C / Tab", "Boton X"),
            ("Controles", "V / H / F1", "Boton Y"),
            ("Pausa", "Esc / P", "START"),
            ("Salir", "Cerrar win", "SELECT+START"),
            ("Pantalla", "1 / 2 / F", "640x480 Full"),
        ]
        for idx, (act, win_k, tek_k) in enumerate(rows):
            if idx % 2 == 0:
                b.fill_rect(bx + 14, y, bw - 28, 34, UI_PANEL_ALT, 180)
            b.draw_text(act, bx + 20, y + 10, UI_WHITE, 2, bx + 210)
            b.draw_text(win_k, bx + 216, y + 10, UI_ACCENT, 2, bx + 406)
            b.draw_text(tek_k, bx + 412, y + 10, UI_GREEN, 2, bx + bw - 16)
            y += 36

        b.fill_rect(bx + 14, by + bh - 68, bw - 28, 30, (18, 24, 36))
        b.rect_outline(bx + 14, by + bh - 68, bw - 28, 30, UI_TOP_BORDER)
        tip = "Acercate a puertas/muebles/NPCs y pulsa [A/Z]"
        b.draw_text(tip, bx + (bw - text_width(tip, 2)) // 2, by + bh - 60, UI_MUTED, 2)
        close_lbl = "[A/B/Y] Cerrar"
        b.draw_text(close_lbl, bx + (bw - text_width(close_lbl, 2)) // 2, by + bh - 26, UI_ACCENT, 2)

    def _render_pause_overlay(self) -> None:
        b = self.backend
        opts = self._pause_options()
        bx, by, bw, bh = 150, 60, 340, 330
        b.fill_rect(bx, by, bw, bh, UI_PANEL_BG, 246)
        b.rect_outline(bx, by, bw, bh, UI_ACCENT)
        title = "PAUSA"
        b.draw_text(title, bx + (bw - text_width(title, 3)) // 2, by + 14, UI_ACCENT, 3)
        cy = by + 52
        for i, label in enumerate(opts):
            sel = i == self.pause_cursor
            b.fill_rect(bx + 20, cy, bw - 40, 32, UI_PANEL_ALT if sel else (18, 24, 36))
            if sel:
                b.rect_outline(bx + 20, cy, bw - 40, 32, UI_ACCENT)
            b.draw_text(("> " if sel else "  ") + label, bx + 32, cy + 9, UI_ACCENT if sel else UI_WHITE, 2)
            cy += 38

        if self.pause_confirm is not None:
            mx, my, mw, mh = 130, 166, 380, 128
            b.fill_rect(mx, my, mw, mh, UI_PANEL_BG, 250)
            b.rect_outline(mx, my, mw, mh, UI_RED)
            q_txt = f"Seguro: {self.pause_confirm}?"
            b.draw_text(q_txt, mx + (mw - text_width(q_txt, 2)) // 2, my + 24, UI_ACCENT, 2, mx + mw - 14)
            sub_txt = "Perderas progreso no guardado"
            b.draw_text(sub_txt, mx + (mw - text_width(sub_txt, 2)) // 2, my + 52, UI_MUTED, 2, mx + mw - 14)
            btn_txt = "[A] Si    [B] No"
            b.draw_text(btn_txt, mx + (mw - text_width(btn_txt, 2)) // 2, my + 88, UI_GREEN, 2)

    def _render_slots_overlay(self) -> None:
        b = self.backend
        bx, by, bw, bh = 16, 28, 608, 428
        b.fill_rect(bx, by, bw, bh, UI_PANEL_BG, 246)
        b.rect_outline(bx, by, bw, bh, UI_ACCENT)

        titles = {
            "save": "GUARDAR - ELIGE RANURA",
            "load": "CARGAR - ELIGE RANURA",
            "new": "NUEVA - ELIGE RANURA",
        }
        b.draw_text(titles.get(self.slots_action, "RANURAS DE GUARDADO"), bx + 18, by + 12, UI_ACCENT, 2, bx + bw - 18)
        b.fill_rect(bx + 14, by + 34, bw - 28, 2, UI_TOP_BORDER)

        slots = self.list_slots()
        cy = by + 44
        for idx, slot_info in enumerate(slots):
            slot_num = int(slot_info["slot"])
            sel = idx == self.slots_cursor
            card_bg = UI_PANEL_ALT if sel else (18, 24, 36)
            b.fill_rect(bx + 18, cy, bw - 36, 104, card_bg)
            b.rect_outline(bx + 18, cy, bw - 36, 104, UI_ACCENT if sel else UI_TOP_BORDER)

            header = f"{'> ' if sel else '  '}RANURA {slot_num}"
            b.draw_text(header, bx + 28, cy + 10, UI_ACCENT if sel else UI_WHITE, 2)
            if slot_num == self.active_slot:
                badge_lbl = "[ACTUAL]"
                badge_w = text_width(badge_lbl, 2) + 12
                badge_x = bx + bw - 28 - badge_w
                b.fill_rect(badge_x, cy + 6, badge_w, 22, UI_TOP_BG)
                b.rect_outline(badge_x, cy + 6, badge_w, 22, UI_CYAN)
                b.draw_text(badge_lbl, badge_x + 6, cy + 10, UI_CYAN, 2)

            if slot_info["exists"] and slot_info["summary"] is not None:
                s = slot_info["summary"]
                line1 = f"{s['day_str']} {s['clock']} - {s['room_short']} - ${s['money']}"
                line2 = f"TAR:{s['homework']}% ENE:{s['energy']} HAM:{s['hunger']} ANI:{s['mood']}"
                b.draw_text(line1, bx + 32, cy + 34, UI_CYAN, 2, bx + bw - 28)
                b.draw_text(line2, bx + 32, cy + 56, UI_WHITE, 2, bx + bw - 28)
                # Barra de tarea
                b.fill_rect(bx + 32, cy + 80, 260, 10, (12, 16, 24))
                b.rect_outline(bx + 32, cy + 80, 260, 10, (70, 86, 108))
                fill_w = max(0, min(256, int(256 * s["homework"] / 100)))
                if fill_w > 0:
                    b.fill_rect(bx + 34, cy + 82, fill_w, 6, UI_GREEN if s["homework"] >= 100 else UI_PINK)
                if s.get("saved_at"):
                    ts = str(s["saved_at"])
                    b.draw_text(ts, bx + bw - 28 - text_width(ts, 2), cy + 78, UI_MUTED, 2)
            else:
                b.draw_text("-- RANURA VACIA --", bx + 32, cy + 48, UI_MUTED, 2)
            cy += 112

        if self.modal_status_ttl > 0 and self.modal_status_text:
            sy = by + bh - 52
            b.fill_rect(bx + 18, sy, bw - 36, 22, (28, 22, 18))
            b.rect_outline(bx + 18, sy, bw - 36, 22, self.modal_status_color)
            b.draw_text(
                self.modal_status_text,
                bx + (bw - text_width(self.modal_status_text, 2)) // 2,
                sy + 4,
                self.modal_status_color,
                2,
                bx + bw - 22,
            )

        b.draw_text("[A] Confirmar", bx + 20, by + bh - 26, UI_ACCENT, 2)
        back_lbl = "[B] Volver"
        b.draw_text(back_lbl, bx + bw - 20 - text_width(back_lbl, 2), by + bh - 26, UI_CYAN, 2)

    def _render_ending_overlay(self) -> None:
        b = self.backend
        ending = self.current_ending or ENDINGS_META["final5_reprobado"]
        col = tuple(ending["color"])
        bx, by, bw, bh = 16, 20, 608, 440
        b.fill_rect(bx, by, bw, bh, UI_PANEL_BG, 248)
        b.rect_outline(bx, by, bw, bh, col)
        b.rect_outline(bx + 2, by + 2, bw - 4, bh - 4, UI_TOP_BORDER)

        b.draw_text(str(ending["title"]), bx + 20, by + 16, col, 2, bx + bw - 20)
        b.draw_text(str(ending["subtitle"]), bx + 20, by + 38, UI_WHITE, 2, bx + bw - 20)
        b.fill_rect(bx + 14, by + 60, bw - 28, 2, UI_TOP_BORDER)

        # Medalla desbloqueada
        b.fill_rect(bx + 20, by + 68, bw - 40, 32, UI_PANEL_ALT)
        b.rect_outline(bx + 20, by + 68, bw - 40, 32, UI_ACCENT)
        b.draw_text(f"MEDALLA: {str(ending['medal']).upper()}", bx + 30, by + 77, UI_ACCENT, 2, bx + bw - 28)

        # Descripcion / epilogo dinamico (hasta 4 lineas)
        ty = by + 106
        for line in wrap_text(str(ending.get("custom_note") or ending["description"]), bw - 44, scale=2)[:4]:
            b.draw_text(line, bx + 22, ty, UI_WHITE, 2, bx + bw - 22)
            ty += 18

        # Resumen de partida
        b.fill_rect(bx + 20, by + 186, bw - 40, 108, (18, 24, 36))
        b.rect_outline(bx + 20, by + 186, bw - 40, 108, UI_TOP_BORDER)
        b.draw_text("RESUMEN CAPITULO 1", bx + 32, by + 194, UI_CYAN, 2)
        b.draw_text(f"Dia/Hora: {self.format_clock()}", bx + 32, by + 218, UI_WHITE, 2)
        b.draw_text(f"Tarea: {self.stats['homework']}%", bx + 330, by + 218, UI_GREEN if self.stats["homework"] >= 100 else UI_WHITE, 2)
        b.draw_text(f"Dinero: ${self.stats['money']}", bx + 32, by + 242, UI_ACCENT, 2)
        faints = self.flags.get("faints_count", 0)
        b.draw_text(f"Desmayos: {faints}", bx + 330, by + 242, UI_RED if faints > 0 else UI_MUTED, 2)
        best_name, best_aff = self._best_friend_summary()
        top_tribe, _ = self._top_tribe_summary()
        b.draw_text(f"Mejor amigo: {best_name} ({best_aff}%)", bx + 32, by + 266, UI_PINK, 2, bx + 320)
        b.draw_text(f"Tribu: {top_tribe}", bx + 330, by + 266, UI_CYAN, 2, bx + bw - 28)

        # Contador y 5 cajitas indicadoras de finales
        unlocked = list(self.profile.get("endings_unlocked", []))
        b.draw_text(f"FINALES: {len(unlocked)}/5", bx + 20, by + 306, UI_ACCENT, 2)
        box_x = bx + 21
        for idx, (eid, emeta) in enumerate(ENDINGS_META.items(), start=1):
            is_un = eid in unlocked
            ec = tuple(emeta["color"])
            b.fill_rect(box_x, by + 332, 106, 40, UI_PANEL_ALT if is_un else (14, 18, 26))
            b.rect_outline(box_x, by + 332, 106, 40, ec if is_un else (64, 74, 92))
            tag = f"F{idx}:OK" if is_un else f"F{idx}:--"
            b.draw_text(tag, box_x + (106 - text_width(tag, 2)) // 2, by + 345, ec if is_un else UI_MUTED, 2)
            box_x += 115

        b.draw_text("[A] Titulo", bx + 22, by + bh - 30, UI_ACCENT, 2)
        new_lbl = "[X] Nueva"
        b.draw_text(new_lbl, bx + bw - 22 - text_width(new_lbl, 2), by + bh - 30, UI_CYAN, 2)

    def _render_title_overlay(self) -> None:
        b = self.backend
        # Banda superior estilizada sobre el dormitorio en vivo
        b.fill_rect(0, 26, SCREEN_W, 124, UI_PANEL_BG, 226)
        b.fill_rect(0, 26, SCREEN_W, 3, UI_ACCENT)
        b.fill_rect(0, 148, SCREEN_W, 3, UI_CYAN)

        title = "SLACKER U"
        tw = text_width(title, 4)
        b.draw_text(title, (SCREEN_W - tw) // 2 + 2, 40, UI_BLACK, 4)
        b.draw_text(title, (SCREEN_W - tw) // 2, 38, UI_ACCENT, 4)

        sub = "CAPITULO 1 - DEMO FASE 3"
        sw = text_width(sub, 2)
        b.draw_text(sub, (SCREEN_W - sw) // 2, 80, UI_WHITE, 2)

        unlocked_count = len(self.profile.get("endings_unlocked", []))
        sub2 = f"FINALES: {unlocked_count}/5  -  TEKKO & PC"
        sw2 = text_width(sub2, 2)
        b.draw_text(sub2, (SCREEN_W - sw2) // 2, 110, UI_CYAN, 2)

        opts = self._title_options()
        bw = 310
        bh = 22 + len(opts) * 42
        bx = (SCREEN_W - bw) // 2
        by = 266 if len(opts) >= 4 else 288
        b.fill_rect(bx, by, bw, bh, UI_PANEL_BG, 238)
        b.rect_outline(bx, by, bw, bh, UI_ACCENT)
        cy = by + 14
        for i, label in enumerate(opts):
            sel = i == self.title_cursor
            b.fill_rect(bx + 16, cy, bw - 32, 36, UI_PANEL_ALT if sel else (18, 24, 36))
            if sel:
                b.rect_outline(bx + 16, cy, bw - 32, 36, UI_ACCENT)
            b.draw_text(("> " if sel else "  ") + label, bx + 26, cy + 11, UI_ACCENT if sel else UI_WHITE, 2)
            cy += 42

    def _render_toasts(self) -> None:
        b = self.backend
        bottom_y = SCREEN_H - 58
        for toast in reversed(self.toasts):
            lines = wrap_text(toast.text, SCREEN_W - 40, scale=2)[:2]
            tw = max((text_width(ln, 2) for ln in lines), default=0) + 16
            th = 10 + len(lines) * 18 - 4
            ty = bottom_y - th
            if ty < 60:
                break
            tx = max(8, SCREEN_W - tw - 10)
            b.fill_rect(tx, ty, tw, th, UI_PANEL_BG, 228)
            b.rect_outline(tx, ty, tw, th, toast.color)
            ly = ty + 5
            for ln in lines:
                b.draw_text(ln, tx + 8, ly, toast.color, 2, tx + tw - 4)
                ly += 18
            bottom_y = ty - 4


def run_game_loop(game: SlackerUGame, poll_input, target_fps: int = 30) -> None:
    """Bucle principal a paso estable (30 FPS por defecto para cuidar CPU/batería en A33)."""
    frame_dt = 1.0 / float(target_fps)
    last = time.monotonic()
    while game.running:
        now = time.monotonic()
        dt = now - last
        last = now
        inp = poll_input()
        game.update(inp, dt)
        if not game.running:
            break
        game.render()
        spent = time.monotonic() - now
        if spent < frame_dt:
            time.sleep(frame_dt - spent)
