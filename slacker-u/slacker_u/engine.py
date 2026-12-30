"""Nucleo modular y fachada retrocompatible del motor de Slacker U (640x480)."""
from __future__ import annotations

import json
import math
import random
import time
from collections import OrderedDict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

from .data_validation import validate_game_data

from .constants import (
    ATTR_LABELS,
    BACKPACK_COLS,
    BACKPACK_ROWS,
    BARISTA_DURATION,
    BARISTA_INPUT_MAP,
    BARISTA_LABELS,
    BARISTA_MAX_PAY_PER_SHIFT,
    BARISTA_MAX_SHIFTS_PER_DAY,
    BARISTA_MAX_TIP,
    BUBBLE_BG,
    BUBBLE_BORDER,
    CHAR_KB_ROWS,
    DAYS,
    DAY_START_MINUTES,
    DEADLINE_DAY,
    DEADLINE_MINUTES,
    DIRECTIONS_8,
    ENDINGS_META,
    FRIDGE_MAX_PER_ITEM,
    FRIDGE_MAX_TOTAL,
    FURNITURE_FOOTPRINTS,
    HUD_ORANGE_BOT,
    HUD_ORANGE_DARK,
    HUD_ORANGE_MID,
    HUD_ORANGE_TOP,
    LOW_ENERGY_THRESHOLD,
    LOW_HUNGER_THRESHOLD,
    LOW_HYGIENE_THRESHOLD,
    LOW_MOOD_THRESHOLD,
    MAX_PLAYER_SNACKS,
    NPC_HALF,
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
    PLAYER_ACCESSORIES,
    PLAYER_BOTTOM_COLORS,
    PLAYER_GENDERS,
    PLAYER_HAIR_COLORS,
    PLAYER_HAIR_STYLES,
    PLAYER_HALF,
    PLAYER_NAME_PRESETS,
    PLAYER_OUTFITS,
    PLAYER_SKIN_PRESETS,
    PLAYER_TOP_COLORS,
    SCREEN_H,
    SCREEN_W,
    SLOT_COUNT,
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
    WALK_CLOCK_SECONDS_PER_MIN,
    WALK_FITNESS_SECONDS,
    WALK_STEP_INTERVAL,
    WORLD_MAP_ADJACENCY,
    WORLD_MAP_ZONES,
    FloatingToast,
    InputState,
    RenderBackend,
    StatPopup,
    _LCD_SEGMENTS,
    _SCREEN_DIR_TO_FACING,
    _WALK_CYCLE_4,
)
from .inventory import InventoryEconomyMixin
from .menus import MenusPhoneMixin
from .minigames import MinigamesMixin
from .pixel_art import (
    BARISTA_ICON_KINDS,
    ITEM_ICON_KINDS,
    UI_ICON_KINDS,
    WORLD_MAP_BUILDING_IDS,
    PixelSurface,
    build_barista_icon,
    build_character_portrait,
    build_character_sprites,
    build_furniture_sprite,
    build_item_icon,
    build_player_bust,
    build_player_full_preview,
    build_player_mini,
    build_title_logo,
    build_ui_icon,
    build_world_map_bg,
    build_world_map_building,
    grid_to_iso,
    render_room_background,
)
from .render_overlays import RenderOverlaysMixin
from .render_phone import RenderPhoneMixin
from .render_world import RenderWorldMixin
from .saves import SaveSystemMixin
from .ui_font import ui_line_height, ui_text_width, ui_wrap_text
from .world import WorldGameplayMixin


class SlackerUGame(
    SaveSystemMixin,
    InventoryEconomyMixin,
    MinigamesMixin,
    WorldGameplayMixin,
    MenusPhoneMixin,
    RenderWorldMixin,
    RenderPhoneMixin,
    RenderOverlaysMixin,
):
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
        data_errors = validate_game_data(self.rooms_cfg, self.npcs_cfg, self.items_cfg)
        if data_errors:
            raise ValueError("Datos de juego invalidos: " + "; ".join(data_errors[:5]))
        self.rooms: dict[str, dict] = self.rooms_cfg["rooms"]
        self.tribes_meta: dict[str, dict] = self.npcs_cfg["tribes"]
        self.max_item_stack: int = max(1, int(self.items_cfg.get("max_stack", 5)))
        self.items_by_id: dict[str, dict] = {
            str(it["id"]): dict(it) for it in self.items_cfg.get("items", [])
        }
        self.barista_customers: list[dict] = [
            dict(c) for c in self.items_cfg.get("barista_customers", [])
        ]

        # Caché de recursos subidos al backend (salas con LRU para 512 MB RAM)
        self._room_cache: OrderedDict[str, tuple[Any, int, int, int, int]] = OrderedDict()
        self._room_cache_max: int = 4
        self._phone_msgs_cache: tuple[tuple[Any, ...], list[dict[str, Any]]] | None = None
        self._furn_cache: dict[str, tuple[Any, int, int]] = {}
        self._furn_cache_flipped: dict[str, tuple[Any, int, int]] = {}
        self._dog_frames: dict[str, list[tuple[Any, int, int]]] = {}
        self.dog_x: float = 5.2
        self.dog_y: float = 6.2
        self.dog_facing: str = "SE"
        self.dog_anim_timer: float = 0.0
        self.dog_anim_frame: int = 0
        self._char_cache: dict[str, dict[str, list[Any]]] = {}
        self._char_anchors: dict[str, tuple[int, int]] = {}
        self._portrait_cache: dict[str, Any] = {}
        self._portrait_sizes: dict[str, tuple[int, int]] = {}
        self._barista_icon_cache: dict[str, Any] = {}
        self._item_icon_cache: dict[str, Any] = {}
        self._ui_icon_cache: dict[str, Any] = {}
        self._ui_icon_sizes: dict[str, tuple[int, int]] = {}
        self._player_preview_tex: Any | None = None
        self._player_bust_tex: Any | None = None
        self._player_mini_tex: Any | None = None
        self._player_mini_2x_tex: Any | None = None
        self._title_logo_tex: Any | None = None
        self._title_logo_size: tuple[int, int] = (448, 78)
        self._world_map_bg_tex: Any | None = None
        self._world_map_bldg_cache: dict[tuple[str, bool], tuple[Any, int, int]] = {}

        # Estado del jugador y mundo
        self.mode: str = "title"  # title | play | dialogue | phone | shop | minigame_barista | confirm_submit | pause | message | controls | slots | ending
        self.confirm_submit_cursor: int = 0
        self.pending_submit_message: str | None = None
        self.controls_return_mode: str = "play"
        self.slots_action: str = "load"  # load | new | save
        self.slots_return_mode: str = "title"
        self.slots_cursor: int = 0
        self.slots_delete_confirm: int | None = None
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
        self.attributes: dict[str, int] = self._default_attributes()
        self.flags: dict[str, Any] = self._default_flags()
        self._walk_clock_accum: float = 0.0
        self._walk_fitness_accum: float = 0.0
        self.map_zone_idx: int = 0
        self.map_area_idx: int = 0
        self.backpack_items: list[dict[str, Any]] = []
        self._next_bp_uid: int = 1
        self.fridge_inventory: dict[str, int] = {"pizza_fria": 3}
        self.inventory: dict[str, int] = {}
        self.tribe_rep: dict[str, int] = {name: 10 for name in self.tribes_meta}
        self.npc_affinity: dict[str, int] = {npc["id"]: 15 for npc in self.npcs_cfg["npcs"]}
        self.npcs: dict[str, dict] = {npc["id"]: dict(npc) for npc in self.npcs_cfg["npcs"]}
        self.profile: dict[str, Any] = self.load_profile()
        self.slot_endings_unlocked: list[str] = []
        self.slot_medals: list[str] = []
        self.slot_runs_completed: int = 0
        self.current_ending: dict[str, Any] | None = None

        # Diálogos, menús, telefono, tienda, refri, mochila, minijuego y globos estilo Habbo
        self.title_cursor: int = 0
        self.pause_cursor: int = 0
        self.pause_confirm: str | None = None
        self.phone_tab: int = 0
        self.phone_inv_cursor: int = 0
        self.phone_msg_cursor: int = 0
        self.phone_rel_tribe_idx: int = 0
        self.phone_rel_npc_cursor: int = 0
        self.phone_opt_cursor: int = 0
        self.phone_opt_confirm: str | None = None
        self.bp_cx: int = 0
        self.bp_cy: int = 0
        self.bp_holding: dict[str, Any] | None = None
        self.fridge_focus: str = "fridge"
        self.fridge_cursor: int = 0
        self.shop_id: str = "cafe"
        self.shop_cursor: int = 0
        self.shop_items: list[dict] = []

        # Perfil personalizable del protagonista (Creador + Armario)
        self.player_name: str = "Alex"
        self.player_gender: str = "hombre"
        self.player_skin_idx: int = 0
        self.player_hair_style_idx: int = 0
        self.player_hair_color_idx: int = 0
        self.player_outfit_idx: int = 0
        self.player_top_color_idx: int = 0
        self.player_bottom_color_idx: int = 0
        self.player_accessory_idx: int = 0
        self.player_appearance: dict[str, Any] = self._build_player_appearance()
        self.cc_cursor: int = 0
        self.cc_facing_idx: int = 3  # SE
        self.cc_walk_preview: bool = False
        self.cc_walk_timer: float = 0.0
        self.cc_walk_step: int = 0
        self.cc_walk_frame: int = 0
        self.cc_kb_open: bool = False
        self.cc_kb_row: int = 0
        self.cc_kb_col: int = 0
        self.cc_name_buf: str = "Alex"
        self.cc_preview_tex: Any | None = None
        self.wardrobe_tab: int = 0  # 0 = Conjuntos, 1 = Detalles
        self.wardrobe_cursor: int = 0
        self.wardrobe_detail_cursor: int = 0
        self.wardrobe_facing_idx: int = 3  # SE
        self.wardrobe_orig: tuple[int, int, int, int, int, int] = (0, 0, 0, 0, 0, 0)
        self.wardrobe_preview_tex: Any | None = None

        # Eventos automáticos, cinemáticas in-engine y continuidad heredable Cap. 1 -> Cap. 2
        self.active_event: dict[str, Any] | None = None
        self.event_cursor: int = 0
        self.event_stage: str = "choices"
        self.event_reply: str = ""
        self.event_choreo_idx: int = 0
        self.event_choreo_timer: float = 0.0
        self.event_choreo_starts: dict[str, tuple[float, float]] = {}
        self.event_dialogue_idx: int = 0
        self.event_emotes: dict[str, dict[str, Any]] = {}
        self.npc_walk_frames: dict[str, int] = {}
        self._event_actor_restore: dict[str, dict[str, Any]] = {}
        self.camera_focus_target: tuple[float, float] | None = None
        self.camera_pos: tuple[float, float] | None = None
        self.camera_smooth_active: bool = False
        self.chapter_progress: dict[str, Any] = {
            "current_chapter": 1,
            "cap1_last_ending": None,
            "cap1_carryover": None,
        }
        self.ending_show_teaser: bool = False
        self.pending_post_dialogue: tuple[str, str] | None = None
        self.barista: dict[str, Any] = {}
        self.active_npc_id: str | None = None
        self.dialogue_stage: str = "choices"  # choices | reply
        self.dialogue_cursor: int = 0
        self.dialogue_text: str = ""
        self.dialogue_choices: list[dict] = []
        self.message_title: str = ""
        self.message_text: str = ""
        self.sleep_cursor: int = 0
        self.sleep_bed_obj: dict[str, Any] | None = None
        self.toasts: list[FloatingToast] = []
        self.stat_popups: list[StatPopup] = []
        self.room_flash_ttl: float = 0.0
        self.modal_status_text: str = ""
        self.modal_status_color: tuple[int, int, int] = UI_ACCENT
        self.modal_status_ttl: float = 0.0

        # Bocadillos ambientales Habbo sobre NPCs (espaciado 7-9 s)
        self.bark_timer: float = 7.5
        self.active_bark_npc: str | None = None
        self.active_bark_text: str = ""
        self.active_bark_ttl: float = 0.0
        self._bark_counter: int = 0
        self.running: bool = True
        self.elapsed: float = 0.0
        self._has_any_save_cache: bool | None = None
        self._repeat_dir: str | None = None
        self._repeat_timer: float = 0.0

        self._preload_assets()

    @staticmethod
    def _default_stats() -> dict[str, int]:
        return {
            "energy": 85,
            "hunger": 80,
            "mood": 75,
            "hygiene": 85,
            "homework": 0,
            "money": 25,
        }

    @staticmethod
    def _default_attributes() -> dict[str, int]:
        return {
            "intellect": 1,
            "charisma": 1,
            "streetwise": 1,
            "fitness": 1,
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
            "talked_npcs": [],
            "seen_msgs": [],
            "owned_upgrades": [],
            "picked_clutter": [],
            "trashed_clutter_count": 0,
            "dorm_clean": False,
            "event_tuesday_dog": False,
            "event_cafe_clash": False,
        }

    def _build_player_appearance(self) -> dict[str, Any]:
        skin_idx = max(0, min(len(PLAYER_SKIN_PRESETS) - 1, int(self.player_skin_idx)))
        hs_idx = max(0, min(len(PLAYER_HAIR_STYLES) - 1, int(self.player_hair_style_idx)))
        hc_idx = max(0, min(len(PLAYER_HAIR_COLORS) - 1, int(self.player_hair_color_idx)))
        of_idx = max(0, min(len(PLAYER_OUTFITS) - 1, int(self.player_outfit_idx)))
        top_idx = max(0, min(len(PLAYER_TOP_COLORS) - 1, int(self.player_top_color_idx)))
        bot_idx = max(0, min(len(PLAYER_BOTTOM_COLORS) - 1, int(self.player_bottom_color_idx)))
        acc_idx = max(0, min(len(PLAYER_ACCESSORIES) - 1, int(self.player_accessory_idx)))
        of = PLAYER_OUTFITS[of_idx]
        hair_style = PLAYER_HAIR_STYLES[hs_idx][0]
        modular_base = "mujer_base" if self.player_gender == "mujer" else "hombre_base"
        app: dict[str, Any] = {
            "name": self.player_name,
            "gender": self.player_gender,
            "modular_base": modular_base,
            "skin_idx": skin_idx,
            "hair_color_idx": hc_idx,
            "top_color_idx": top_idx,
            "bottom_color_idx": bot_idx,
            "accessory_idx": acc_idx,
            "skin": list(PLAYER_SKIN_PRESETS[skin_idx][1]),
            "hair_style": hair_style,
            "hair_color": list(PLAYER_HAIR_COLORS[hc_idx][1]),
            "outfit": of["outfit"],
            "shirt_color": list(PLAYER_TOP_COLORS[top_idx][1] if top_idx > 0 else of["shirt_color"]),
            "accent_color": list(of["accent_color"]),
            "pants_color": list(PLAYER_BOTTOM_COLORS[bot_idx][1] if bot_idx > 0 else of["pants_color"]),
            "shoe_color": list(of["shoe_color"]),
            "glasses": acc_idx > 0,
        }
        if hair_style == "beanie":
            app["hat_color"] = [214, 72, 66] if self.player_gender == "hombre" else [196, 86, 152]
        return app

    def _destroy_tex(self, handle: Any | None) -> None:
        if handle is not None:
            self.backend.destroy_texture(handle)

    def _replace_tex(self, attr_name: str, surf: Any) -> Any:
        old = getattr(self, attr_name, None)
        new_tex = self.backend.upload_surface(surf)
        setattr(self, attr_name, new_tex)
        if old is not None and old is not new_tex:
            self.backend.destroy_texture(old)
        return new_tex

    def _apply_player_appearance(self, preview_facing: str = "SE") -> None:
        self.player_appearance = self._build_player_appearance()
        old_dorm = self._room_cache.pop("dorm", None)
        if old_dorm is not None:
            self._destroy_tex(old_dorm[0])
        self._upload_character("player", self.player_appearance)
        self._replace_tex(
            "_player_preview_tex",
            build_player_full_preview(self.player_appearance, "SE", 0),
        )
        self._replace_tex(
            "_player_bust_tex",
            build_player_bust(self.player_appearance),
        )
        mini_surf = build_player_mini(self.player_appearance)
        self._replace_tex("_player_mini_tex", mini_surf)
        self._replace_tex("_player_mini_2x_tex", mini_surf.scale_nearest(2))
        if self.mode == "char_create":
            wf = self.cc_walk_frame if self.cc_walk_preview else 0
            self._replace_tex(
                "cc_preview_tex",
                build_player_full_preview(self.player_appearance, preview_facing, wf),
            )
        elif self.mode == "wardrobe":
            self._replace_tex(
                "wardrobe_preview_tex",
                build_player_full_preview(self.player_appearance, preview_facing, 0),
            )

    def _export_player_profile(self) -> dict[str, Any]:
        return {
            "name": self.player_name,
            "gender": self.player_gender,
            "skin_idx": self.player_skin_idx,
            "hair_style_idx": self.player_hair_style_idx,
            "hair_color_idx": self.player_hair_color_idx,
            "outfit_idx": self.player_outfit_idx,
            "top_color_idx": self.player_top_color_idx,
            "bottom_color_idx": self.player_bottom_color_idx,
            "accessory_idx": self.player_accessory_idx,
        }

    def _load_player_profile(self, raw: Any) -> None:
        if not isinstance(raw, dict):
            self.player_name = "Alex"
            self.player_gender = "hombre"
            self.player_skin_idx = 0
            self.player_hair_style_idx = 0
            self.player_hair_color_idx = 0
            self.player_outfit_idx = 0
            self.player_top_color_idx = 0
            self.player_bottom_color_idx = 0
            self.player_accessory_idx = 0
            self.player_appearance = self._build_player_appearance()
            return
        name = str(raw.get("name", "Alex")).strip()[:12]
        self.player_name = name if name else "Alex"
        gender = str(raw.get("gender", "hombre")).lower()
        self.player_gender = gender if gender in ("hombre", "mujer") else "hombre"
        self.player_skin_idx = max(0, min(len(PLAYER_SKIN_PRESETS) - 1, int(raw.get("skin_idx", 0))))
        default_hs = 3 if self.player_gender == "mujer" else 0
        self.player_hair_style_idx = max(0, min(len(PLAYER_HAIR_STYLES) - 1, int(raw.get("hair_style_idx", default_hs))))
        self.player_hair_color_idx = max(0, min(len(PLAYER_HAIR_COLORS) - 1, int(raw.get("hair_color_idx", 0))))
        self.player_outfit_idx = max(0, min(len(PLAYER_OUTFITS) - 1, int(raw.get("outfit_idx", 0))))
        of_meta = PLAYER_OUTFITS[self.player_outfit_idx]
        self.player_top_color_idx = max(
            0, min(len(PLAYER_TOP_COLORS) - 1, int(raw.get("top_color_idx", of_meta.get("top_color_idx", 0))))
        )
        self.player_bottom_color_idx = max(
            0, min(len(PLAYER_BOTTOM_COLORS) - 1, int(raw.get("bottom_color_idx", of_meta.get("bottom_color_idx", 0))))
        )
        self.player_accessory_idx = max(
            0, min(len(PLAYER_ACCESSORIES) - 1, int(raw.get("accessory_idx", of_meta.get("accessory_idx", 0))))
        )
        self._apply_player_appearance()

    @staticmethod
    def _tex_size(tex: Any) -> tuple[int, int]:
        if tex is None:
            return (0, 0)
        if hasattr(tex, "width") and hasattr(tex, "height"):
            return (int(tex.width), int(tex.height))
        if isinstance(tex, tuple) and len(tex) >= 3:
            return (int(tex[1]), int(tex[2]))
        return (0, 0)

    def _render_loading_screen(self, step_label: str, progress: float, anim_tick: int = 0) -> None:
        """Pantalla de carga sencilla con animacion de puntos y barra de progreso."""
        b = self.backend
        b.clear((14, 20, 32))
        px, py, pw, ph = 90, 152, 460, 176
        b.fill_rect(px, py, pw, ph, (22, 30, 48))
        b.rect_outline(px, py, pw, ph, UI_ACCENT)
        b.rect_outline(px + 2, py + 2, pw - 4, ph - 4, UI_TOP_BORDER)
        b.fill_rect(px + 2, py + ph - 4, pw - 4, 2, UI_CYAN)

        title = "SLACKER U"
        b.draw_ui_text(title, (SCREEN_W - ui_text_width(title, "lg")) // 2, py + 24, UI_ACCENT, size="lg", shadow=UI_BLACK)
        dots = "." * ((anim_tick % 3) + 1)
        msg = f"{step_label}{dots}"
        b.draw_ui_text(msg, (SCREEN_W - ui_text_width(msg, "md")) // 2, py + 62, UI_WHITE, size="md", shadow=UI_BLACK)

        # Barra de progreso
        bx, by, bw, bh = px + 44, py + 104, pw - 88, 18
        b.fill_rect(bx, by, bw, bh, (12, 16, 26))
        b.rect_outline(bx, by, bw, bh, UI_TOP_BORDER)
        fill_w = max(4, int(round((bw - 4) * max(0.0, min(1.0, progress)))))
        b.fill_rect(bx + 2, by + 2, fill_w, bh - 4, HUD_ORANGE_MID)
        b.fill_rect(bx + 2, by + 2, fill_w, 4, HUD_ORANGE_TOP)

        # Indicador animado de actividad (3 bloques)
        dx0 = (SCREEN_W - 44) // 2
        dy0 = py + 138
        active_dot = anim_tick % 3
        for idx in range(3):
            col = UI_CYAN if idx == active_dot else (64, 78, 102)
            b.fill_rect(dx0 + idx * 18, dy0, 8, 8, col)
        b.present()

    def _preload_assets(self) -> None:
        """Precarga minima para abrir rapido el titulo con pantalla de carga animada; el resto carga bajo demanda."""
        self._render_loading_screen("Cargando protagonista", 0.15, 0)
        self._upload_character("player", self.player_appearance)
        self._player_preview_tex = self.backend.upload_surface(
            build_player_full_preview(self.player_appearance, "SE", 0)
        )
        self._player_bust_tex = self.backend.upload_surface(
            build_player_bust(self.player_appearance)
        )
        mini_surf = build_player_mini(self.player_appearance)
        self._player_mini_tex = self.backend.upload_surface(mini_surf)
        self._player_mini_2x_tex = self.backend.upload_surface(mini_surf.scale_nearest(2))

        self._render_loading_screen("Cargando logotipo", 0.40, 1)
        logo_surf = build_title_logo()
        self._title_logo_tex = self.backend.upload_surface(logo_surf)
        self._title_logo_size = (logo_surf.w, logo_surf.h)

        self._render_loading_screen("Preparando dormitorio", 0.68, 2)
        self._sync_npc_schedules()
        self._get_room_visual(self.room_id)

        self._render_loading_screen("Acomodando campus", 0.90, 3)
        start_room = self.rooms.get(self.room_id, {})
        for furn in start_room.get("furniture", []):
            self._get_furniture_tex(
                self._effective_furniture_kind(furn),
                bool(furn.get("flip_x", False)),
            )
        self._render_loading_screen("Listo", 1.0, 4)

    def _ensure_char_loaded(self, char_id: str) -> None:
        if char_id in self._char_cache:
            return
        if char_id == "player":
            self._upload_character("player", self.player_appearance)
            return
        npc = self.npcs.get(char_id)
        if npc is not None and "appearance" in npc:
            self._upload_character(char_id, npc["appearance"])

    def _ensure_dog_frames(self) -> None:
        if self._dog_frames:
            return
        from .art_world import build_dog_anim_frames

        dog_anim = build_dog_anim_frames()
        self._dog_frames = {
            facing: [(self.backend.upload_surface(sf), dax, day) for sf, dax, day in flist]
            for facing, flist in dog_anim.items()
        }

    def _get_barista_icon(self, kind: str) -> Any:
        if not self._barista_icon_cache:
            for bkind in BARISTA_ICON_KINDS:
                self._barista_icon_cache[bkind] = self.backend.upload_surface(build_barista_icon(bkind))
        return self._barista_icon_cache.get(kind)

    def _ensure_world_map_assets(self) -> None:
        if self._world_map_bg_tex is None:
            self._world_map_bg_tex = self.backend.upload_surface(build_world_map_bg(330, 274))
        if not self._world_map_bldg_cache:
            for zid in WORLD_MAP_BUILDING_IDS:
                for locked in (False, True):
                    bsurf = build_world_map_building(zid, locked=locked)
                    self._world_map_bldg_cache[(zid, locked)] = (
                        self.backend.upload_surface(bsurf),
                        bsurf.w,
                        bsurf.h,
                    )

    def _get_item_icon(self, item_id: str) -> Any:
        cached = self._item_icon_cache.get(item_id)
        if cached is not None:
            return cached
        if item_id in ITEM_ICON_KINDS or item_id in self.items_by_id:
            tex = self.backend.upload_surface(build_item_icon(item_id))
            self._item_icon_cache[item_id] = tex
            return tex
        fb = self._item_icon_cache.get("__fallback__")
        if fb is None:
            fb = self.backend.upload_surface(build_item_icon("__fallback__"))
            self._item_icon_cache["__fallback__"] = fb
        return fb

    def _upload_character(self, char_id: str, appearance: dict) -> None:
        old_dirs = self._char_cache.get(char_id)
        if old_dirs:
            seen_ids: set[int] = set()
            for frames in old_dirs.values():
                for handle in frames:
                    hid = id(handle)
                    if hid not in seen_ids:
                        seen_ids.add(hid)
                        self._destroy_tex(handle)
        old_portrait = self._portrait_cache.get(char_id)
        if old_portrait is not None:
            self._destroy_tex(old_portrait)
        dirs = build_character_sprites(appearance)
        uploaded: dict[str, list[Any]] = {}
        first_surf = next((fs[0] for fs in dirs.values() if fs), None)
        if first_surf is not None and (first_surf.w, first_surf.h) == (40, 72):
            self._char_anchors[char_id] = (20, 68)
        else:
            self._char_anchors[char_id] = (19, 58)
        if appearance.get("modular_base") in ("hombre_base", "mujer_base"):
            # Optimización RAM TEKKO ONE: subir las 4 direcciones únicas y compartir handles
            for d_name in ("SE", "SW", "NE", "NW"):
                uploaded[d_name] = [self.backend.upload_surface(f) for f in dirs[d_name]]
            uploaded["S"] = list(uploaded["SE"])
            uploaded["E"] = list(uploaded["SE"])
            uploaded["W"] = list(uploaded["SW"])
            uploaded["N"] = list(uploaded["NE"])
        else:
            for d_name, frames in dirs.items():
                uploaded[d_name] = [self.backend.upload_surface(f) for f in frames]
        self._char_cache[char_id] = uploaded
        portrait = build_character_portrait(appearance)
        self._portrait_cache[char_id] = self.backend.upload_surface(portrait)
        self._portrait_sizes[char_id] = (portrait.w, portrait.h)

    def _reset_walk_anim(self) -> None:
        self.walk_frame = 0
        self.walk_timer = 0.0
        self._walk_step = 0

    def _get_char_frames(self, char_id: str, facing: str) -> list[Any]:
        self._ensure_char_loaded(char_id)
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

    def _get_bust_texture(self, char_id: str | None) -> tuple[Any | None, int, int]:
        """Devuelve (texture, w, h) del busto/retrato para diálogos y cinemáticas."""
        if not char_id:
            return None, 0, 0
        if char_id == "dog":
            self._ensure_dog_frames()
            dframes = self._dog_frames.get(self.dog_facing) or self._dog_frames.get("SE")
            if dframes:
                dtex, _dax, _day = dframes[self.dog_anim_frame % len(dframes)]
                dw, dh = self._tex_size(dtex)
                return dtex, dw, dh
            return None, 0, 0
        self._ensure_char_loaded(char_id)
        tex = self._portrait_cache.get(char_id)
        if tex is not None:
            w, h = self._portrait_sizes.get(char_id, (64, 64))
            return tex, w, h
        return None, 0, 0

    def _get_room_visual(self, room_id: str) -> tuple[Any, int, int, int, int]:
        if room_id in self._room_cache:
            self._room_cache.move_to_end(room_id)
            return self._room_cache[room_id]
        r_data = self.rooms[room_id]
        if room_id == "dorm":
            r_data = dict(r_data)
            r_data["_player_gender"] = self.player_gender
            r_data["_owned_upgrades"] = list(self.flags.get("owned_upgrades", []))
        surf, ox, oy = render_room_background(r_data)
        entry = (self.backend.upload_surface(surf), ox, oy, surf.w, surf.h)
        self._room_cache[room_id] = entry
        while len(self._room_cache) > self._room_cache_max:
            evicted_id, evicted_entry = self._room_cache.popitem(last=False)
            if evicted_id != room_id:
                self._destroy_tex(evicted_entry[0])
        return entry

    def _tribe_color(self, tribe_name: str) -> tuple[int, int, int]:
        if tribe_name in self.tribes_meta:
            return tuple(self.tribes_meta[tribe_name]["color"])
        if tribe_name == "Facultad":
            return (196, 86, 86)
        return UI_CYAN

    def get_tribe_tier(self, tribe_name: str) -> tuple[str, int]:
        rep = max(0, min(100, int(self.tribe_rep.get(tribe_name, 0))))
        if rep >= 70:
            return ("Honorario", 2)
        if rep >= 35:
            return ("Compa", 1)
        return ("Conocido", 0)

    def _tribe_perk_desc(self, tribe_name: str, level: int) -> str:
        perks = {
            "Slackers": ("Sin bono aún (35+: viaje -15%)", "Viaje mapa -15%", "Viaje -25% y -5% Baratijas"),
            "Nerds": ("Sin bono aún (35+: +1 TAR estudio)", "+1 TAR al estudiar", "+2 TAR al estudiar"),
            "Hippies": ("Sin bono aún (35+: +4 ENE cama)", "+4 ENE al descansar", "+8 ENE al descansar"),
            "Populars": ("Sin bono aún (35+: +$1 Barista)", "+$1 propina Barista", "+$2 propina Barista"),
        }
        row = perks.get(tribe_name)
        if not row:
            return ""
        return row[max(0, min(2, level))]

    def _get_furniture_tex(self, kind: str, flip_x: bool = False) -> tuple[Any, int, int]:
        if not flip_x:
            cached = self._furn_cache.get(kind)
            if cached is not None:
                return cached
            surf, ax, ay = build_furniture_sprite(kind)
            entry = (self.backend.upload_surface(surf), ax, ay)
            self._furn_cache[kind] = entry
            return entry
        cached = self._furn_cache_flipped.get(kind)
        if cached is not None:
            return cached
        surf, ax, ay = build_furniture_sprite(kind)
        fsurf = surf.flip_h()
        entry = (self.backend.upload_surface(fsurf), fsurf.w - 1 - ax, ay)
        self._furn_cache_flipped[kind] = entry
        return entry

    def _effective_furniture_kind(self, furn: dict) -> str:
        fid = furn.get("id")
        if fid == "my_bed" and self.has_upgrade("colchon_ortopedico"):
            return "bed_pro"
        if fid == "my_desk" and self.has_upgrade("pc_gamer"):
            return "desk_pro"
        if fid == "my_wardrobe" and self.has_upgrade("espejo_led"):
            return "wardrobe_pro"
        return str(furn["kind"])

    def _is_furniture_active(self, furn: dict) -> bool:
        if furn.get("clutter_item_id"):
            picked = self.flags.get("picked_clutter", [])
            if isinstance(picked, list) and furn["id"] in picked:
                return False
        return True

    def _sync_npc_schedules(self) -> None:
        for npc in self.npcs.values():
            sched = npc.get("schedule")
            if not isinstance(sched, list) or not sched:
                continue
            for slot in sched:
                if int(slot.get("start", 0)) <= self.minutes < int(slot.get("end", 1440)):
                    npc["room"] = slot["room"]
                    npc["x"] = float(slot["x"])
                    npc["y"] = float(slot["y"])
                    npc["facing"] = str(slot.get("facing", "SW"))
                    break

    def _is_tuesday_dog_visible(self) -> bool:
        return self.room_id == "quad" and self.day_index == 1 and self.minutes < 13 * 60

    def _camera_target_px(self, room_w: int, room_h: int, ox: int, oy: int) -> tuple[int, int]:
        max_x = max(0, room_w - SCREEN_W)
        max_y = max(0, room_h - SCREEN_H)
        if max_x == 0 and max_y == 0:
            return 0, 0
        if self.camera_focus_target is not None:
            fx, fy = self.camera_focus_target
            psx, psy = grid_to_iso(float(fx), float(fy), ox, oy)
        else:
            psx, psy = grid_to_iso(self.px, self.py, ox, oy)
        cam_x = max(0, min(max_x, psx - SCREEN_W // 2))
        cam_y = max(0, min(max_y, psy - (SCREEN_H + 34) // 2))
        return cam_x, cam_y

    def _compute_camera(self, room_w: int, room_h: int, ox: int, oy: int) -> tuple[int, int]:
        if self.mode == "title":
            return 0, 0
        max_x = max(0, room_w - SCREEN_W)
        max_y = max(0, room_h - SCREEN_H)
        if max_x == 0 and max_y == 0:
            self.camera_pos = (0.0, 0.0)
            return 0, 0
        tx, ty = self._camera_target_px(room_w, room_h, ox, oy)
        if self.camera_smooth_active and self.camera_pos is not None:
            cx = max(0, min(max_x, int(round(self.camera_pos[0]))))
            cy = max(0, min(max_y, int(round(self.camera_pos[1]))))
            return cx, cy
        self.camera_pos = (float(tx), float(ty))
        return tx, ty

    def _update_camera_smooth(self, dt: float) -> None:
        if not self.camera_smooth_active or self.mode == "title":
            return
        _tex, ox, oy, room_w, room_h = self._get_room_visual(self.room_id)
        tx, ty = self._camera_target_px(room_w, room_h, ox, oy)
        if self.camera_pos is None:
            self.camera_pos = (float(tx), float(ty))
            if self.camera_focus_target is None:
                self.camera_smooth_active = False
            return
        cx, cy = self.camera_pos
        alpha = min(1.0, dt * 6.5)
        nx = cx + (float(tx) - cx) * alpha
        ny = cy + (float(ty) - cy) * alpha
        if abs(float(tx) - nx) < 1.2 and abs(float(ty) - ny) < 1.2:
            nx, ny = float(tx), float(ty)
            if self.camera_focus_target is None:
                self.camera_smooth_active = False
                self.camera_pos = None
                return
        self.camera_pos = (nx, ny)

    _MENU_REPEAT_MODES: frozenset[str] = frozenset(
        {
            "title",
            "phone",
            "pause",
            "slots",
            "controls",
            "shop",
            "fridge",
            "dialogue",
            "sleep_menu",
            "confirm_submit",
            "wardrobe",
            "char_create",
        }
    )
    _MENU_REPEAT_DELAY: float = 0.35
    _MENU_REPEAT_INTERVAL: float = 0.11

    def _apply_menu_repeat(self, inp: InputState, dt: float) -> InputState:
        """Auto-repeat suave de cruceta en menus/telefono al mantener una direccion."""
        in_menu = self.mode in self._MENU_REPEAT_MODES or (
            self.mode == "event" and self.event_stage == "choices"
        )
        if not in_menu:
            self._repeat_dir = None
            self._repeat_timer = 0.0
            return inp

        held_dirs: list[str] = []
        if inp.up:
            held_dirs.append("DPAD_UP")
        if inp.down:
            held_dirs.append("DPAD_DOWN")
        if inp.left:
            held_dirs.append("DPAD_LEFT")
        if inp.right:
            held_dirs.append("DPAD_RIGHT")

        if len(held_dirs) != 1:
            self._repeat_dir = None
            self._repeat_timer = 0.0
            return inp

        held = held_dirs[0]
        if held != self._repeat_dir or held in inp.pressed:
            self._repeat_dir = held
            self._repeat_timer = self._MENU_REPEAT_DELAY
            return inp

        self._repeat_timer -= dt
        if self._repeat_timer <= 0.0:
            self._repeat_timer += self._MENU_REPEAT_INTERVAL
            return InputState(
                up=inp.up,
                down=inp.down,
                left=inp.left,
                right=inp.right,
                pressed=set(inp.pressed) | {held},
                quit_requested=inp.quit_requested,
            )
        return inp

    def _static_render_key(self) -> tuple[Any, ...] | None:
        """Firma de estado visual para evitar re-renderizar pantallas estaticas sin cambios."""
        if (
            self.toasts
            or self.stat_popups
            or self.room_flash_ttl > 0.0
            or self.modal_status_ttl > 0.0
            or self.camera_smooth_active
            or self.stats.get("hygiene", 100) <= 0
        ):
            return None
        redraw_gen = getattr(self.backend, "_redraw_gen", 0)
        m = self.mode
        if m == "title":
            return (m, self.title_cursor, self.has_any_save(), self.room_id, redraw_gen)
        if m == "phone":
            hold_sig = tuple(sorted(self.bp_holding.items())) if self.bp_holding else None
            return (
                m,
                self.phone_tab,
                self.phone_msg_cursor,
                self.phone_rel_tribe_idx,
                self.phone_rel_npc_cursor,
                self.phone_opt_cursor,
                self.phone_opt_confirm,
                self.bp_cx,
                self.bp_cy,
                hold_sig,
                len(self.backpack_items),
                self.map_zone_idx,
                self.map_area_idx,
                self.active_slot,
                self.room_id,
                redraw_gen,
            )
        if m == "pause":
            return (m, self.pause_cursor, self.pause_confirm, redraw_gen)
        if m == "slots":
            return (m, self.slots_action, self.slots_cursor, self.slots_delete_confirm, self.slots_return_mode, self.active_slot, redraw_gen)
        if m == "controls":
            return (m, self.controls_return_mode, redraw_gen)
        if m == "sleep_menu":
            return (m, self.sleep_cursor, redraw_gen)
        if m == "confirm_submit":
            return (m, self.confirm_submit_cursor, redraw_gen)
        if m == "shop":
            return (m, self.shop_id, self.shop_cursor, self.stats.get("money"), len(self.backpack_items), redraw_gen)
        if m == "fridge":
            hold_sig = tuple(sorted(self.bp_holding.items())) if self.bp_holding else None
            return (m, self.fridge_focus, self.fridge_cursor, self.bp_cx, self.bp_cy, hold_sig, len(self.backpack_items), len(self.fridge_inventory), redraw_gen)
        if m == "dialogue":
            return (m, self.active_npc_id, self.dialogue_stage, self.dialogue_cursor, self.dialogue_text, redraw_gen)
        if m == "message":
            return (m, self.message_title, self.message_text, redraw_gen)
        if m == "ending":
            return (m, self.ending_show_teaser, bool(self.current_ending), redraw_gen)
        return None

    def update(self, inp: InputState, dt: float) -> None:
        if inp.quit_requested:
            self.running = False
            return

        dt = min(dt, 0.1)
        self.elapsed += dt
        inp = self._apply_menu_repeat(inp, dt)

        # Actualizar toasts, pop-ups de stats, flash de sala y estado modal
        for t in self.toasts:
            t.ttl -= dt
        self.toasts = [t for t in self.toasts if t.ttl > 0]
        for p in self.stat_popups:
            p.ttl -= dt
        self.stat_popups = [p for p in self.stat_popups if p.ttl > 0]
        if self.room_flash_ttl > 0:
            self.room_flash_ttl = max(0.0, self.room_flash_ttl - dt)
        if self.modal_status_ttl > 0:
            self.modal_status_ttl = max(0.0, self.modal_status_ttl - dt)
        if self.mode != "play" and (self.active_bark_npc is not None or self.active_bark_ttl > 0):
            self.active_bark_npc = None
            self.active_bark_ttl = 0.0
        self._update_camera_smooth(dt)

        if self.mode == "title":
            self._update_title(inp)
        elif self.mode == "play":
            self._update_play(inp, dt)
        elif self.mode == "dialogue":
            self._update_dialogue(inp)
        elif self.mode == "message":
            if "A" in inp.pressed or "B" in inp.pressed:
                self.mode = "play"
        elif self.mode == "sleep_menu":
            self._update_sleep_menu(inp)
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
        elif self.mode == "char_create":
            self._update_char_create(inp, dt)
        elif self.mode == "wardrobe":
            self._update_wardrobe(inp)
        elif self.mode == "event":
            self._update_event(inp, dt)
        elif self.mode == "ending":
            self._update_ending(inp)


def run_game_loop(game: SlackerUGame, poll_input, target_fps: int = 30) -> None:
    """Bucle principal a paso estable (30 FPS por defecto; 60 Hz de sondeo en menus estaticos)."""
    frame_dt = 1.0 / float(target_fps)
    idle_dt = min(frame_dt, 1.0 / 60.0)
    last = time.monotonic()
    last_static_key: tuple[Any, ...] | None = None
    while game.running:
        now = time.monotonic()
        dt = now - last
        last = now
        inp = poll_input()
        game.update(inp, dt)
        if not game.running:
            break
        static_key = game._static_render_key()
        if not inp.pressed and static_key is not None and static_key == last_static_key:
            spent = time.monotonic() - now
            if spent < idle_dt:
                time.sleep(idle_dt - spent)
            continue
        game.render()
        last_static_key = static_key
        spent = time.monotonic() - now
        if spent < frame_dt:
            time.sleep(frame_dt - spent)
