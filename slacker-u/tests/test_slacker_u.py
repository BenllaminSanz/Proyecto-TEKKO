"""Pruebas unitarias para Slacker U (Fases 1 y 2)."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from slacker_u.backends import PILCanvasBackend, TekkoSDL2Backend, WindowsTkBackend
from slacker_u.engine import (
    BACKPACK_COLS,
    BACKPACK_ROWS,
    BARISTA_MAX_PAY_PER_SHIFT,
    BARISTA_MAX_SHIFTS_PER_DAY,
    BARISTA_MAX_TIP,
    DAYS,
    DEADLINE_DAY,
    DEADLINE_MINUTES,
    DIRECTIONS_8,
    ENDINGS_META,
    LOW_HUNGER_THRESHOLD,
    LOW_MOOD_THRESHOLD,
    MAX_PLAYER_SNACKS,
    SLOT_COUNT,
    InputState,
    SlackerUGame,
)


class TestSlackerU(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.saves_dir = Path(self.tmp.name) / "saves"
        self.backend = PILCanvasBackend()
        self.game = SlackerUGame(ROOT / "slacker_u" / "data", self.saves_dir, self.backend)

    def tearDown(self) -> None:
        self.backend.close()
        self.tmp.cleanup()

    def test_rooms_and_npcs_loaded(self) -> None:
        self.assertEqual(
            set(self.game.rooms.keys()),
            {"dorm", "hallway", "bathroom", "quad", "cafe", "library", "baratijas"},
        )
        self.assertEqual(set(self.game.npcs.keys()), {"leo", "maya", "bruno", "valeria", "salgado"})
        self.assertEqual(DAYS, ("LUN", "MAR", "MIE"))
        # Verificar que rooms.json y npcs.json ya no usan claves legacy grades/social
        for room in self.game.rooms.values():
            for furn in room.get("furniture", []):
                eff = furn.get("effects", {})
                self.assertNotIn("grades", eff, f"Clave legacy grades en {furn['id']}")
                self.assertNotIn("social", eff, f"Clave legacy social en {furn['id']}")
        for npc in self.game.npcs.values():
            for dlg in npc.get("dialogues", []):
                for ch in dlg.get("choices", []):
                    eff = ch.get("effects", {})
                    self.assertNotIn("grades", eff, f"Clave legacy grades en {npc['id']}")
                    self.assertNotIn("social", eff, f"Clave legacy social en {npc['id']}")

    def test_movement_and_collision(self) -> None:
        self.game.reset_new_game()
        start_x, start_y = self.game.px, self.game.py
        self.game.update(InputState(down=True), 0.1)
        self.assertNotEqual((self.game.px, self.game.py), (start_x, start_y))
        for room_id, room in self.game.rooms.items():
            self.game.room_id = room_id
            for furn in room.get("furniture", []):
                self.assertFalse(
                    self.game.can_walk_to(float(furn["x"]), float(furn["y"])),
                    f"Mueble no bloquea en {room_id}: {furn['id']}",
                )
            for door in room.get("doors", []):
                self.assertTrue(
                    self.game.can_walk_to(float(door["x"]), float(door["y"])),
                    f"Puerta bloqueada en {room_id}: {door['label']}",
                )
                self.game.room_id = door["target_room"]
                self.assertTrue(
                    self.game.can_walk_to(float(door["target_x"]), float(door["target_y"])),
                    f"Destino de puerta bloqueado hacia {door['target_room']}",
                )
                self.game.room_id = room_id
            for npc in self.game.npcs.values():
                if npc["room"] == room_id:
                    self.assertFalse(
                        self.game.can_walk_to(float(npc["x"]), float(npc["y"])),
                        f"NPC no bloquea en {room_id}: {npc['id']}",
                    )
        # Verificar bloqueo de Salgado en horario vespertino (quad)
        self.game.minutes = 15 * 60
        self.game._sync_npc_schedules()
        self.game.room_id = "quad"
        self.assertEqual(self.game.npcs["salgado"]["room"], "quad")
        self.assertFalse(self.game.can_walk_to(self.game.npcs["salgado"]["x"], self.game.npcs["salgado"]["y"]))

    def test_controls_menu_flow(self) -> None:
        self.game.reset_new_game()
        self.game.update(InputState(pressed={"Y"}), 0.03)
        self.assertEqual(self.game.mode, "controls")
        self.game.render()
        self.game.update(InputState(pressed={"B"}), 0.03)
        self.assertEqual(self.game.mode, "play")

    def test_door_transition_and_dialogue_effects(self) -> None:
        self.game.reset_new_game()
        self.game.px, self.game.py = 3.0, 5.0
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.room_id, "hallway")
        self.game.px, self.game.py = 11.0, 2.0
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.room_id, "quad")

        # Hablar con Leo desde una casilla adyacente a su posicion actual en npcs.json
        leo = self.game.npcs["leo"]
        self.game.px, self.game.py = float(leo["x"]), max(1.0, float(leo["y"]) - 0.6)
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "dialogue")
        before_aff = self.game.npc_affinity["leo"]
        self.game.update(InputState(pressed={"A"}), 0.03)
        after_aff = self.game.npc_affinity["leo"]
        self.assertGreater(after_aff, before_aff)
        self.assertEqual(self.game.dialogue_stage, "reply")

        # Cerrar y volver a hablar el mismo dia: cooldown sin farmear amistad
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "play")
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "dialogue")
        self.assertEqual(self.game.dialogue_stage, "reply")
        self.assertEqual(self.game.npc_affinity["leo"], after_aff)

    def test_three_slots_save_load_delete_and_legacy_migration(self) -> None:
        self.game.reset_new_game()
        self.assertFalse(self.game.has_any_save())

        # Guardar en slot 1 y slot 3 con estados distintos
        self.game.room_id = "cafe"
        self.game.stats["homework"] = 48
        self.game.stats["money"] = 39
        self.assertTrue(self.game.save_game(1))

        self.game.room_id = "quad"
        self.game.day_index = 1
        self.game.minutes = 14 * 60 + 30
        self.game.stats["homework"] = 72
        self.assertTrue(self.game.save_game(3))

        self.assertTrue(self.game.has_any_save())
        self.assertTrue(self.game.has_save(1))
        self.assertFalse(self.game.has_save(2))
        self.assertTrue(self.game.has_save(3))

        slots = self.game.list_slots()
        self.assertEqual(len(slots), SLOT_COUNT)
        self.assertTrue(slots[0]["exists"])
        self.assertEqual(slots[0]["summary"]["homework"], 48)
        self.assertFalse(slots[1]["exists"])
        self.assertTrue(slots[2]["exists"])
        self.assertEqual(slots[2]["summary"]["day_str"], "MAR")
        self.assertEqual(slots[2]["summary"]["clock"], "14:30")

        # Cargar en otra instancia
        other = SlackerUGame(ROOT / "slacker_u" / "data", self.saves_dir, self.backend)
        self.assertTrue(other.load_game(1))
        self.assertEqual(other.room_id, "cafe")
        self.assertEqual(other.stats["homework"], 48)
        self.assertEqual(other.stats["money"], 39)

        self.assertTrue(other.load_game(3))
        self.assertEqual(other.room_id, "quad")
        self.assertEqual(other.day_index, 1)
        self.assertEqual(other.stats["homework"], 72)

        # Borrar slot 3
        self.assertTrue(other.delete_slot(3))
        self.assertFalse(other.has_save(3))

        # Migracion limpia de save v1 legacy (grades/social -> homework/hunger)
        legacy_payload = {
            "version": 1,
            "room_id": "dorm",
            "px": 3.0,
            "py": 3.0,
            "facing": "SE",
            "day_index": 4,
            "minutes": 10 * 60,
            "stats": {"energy": 60, "mood": 55, "social": 70, "grades": 80, "money": 15},
            "tribe_rep": {"Slackers": 20},
            "npc_affinity": {"leo": 33},
        }
        other.slot_path(2).write_text(json.dumps(legacy_payload), encoding="utf-8")
        self.assertTrue(other.load_game(2))
        self.assertEqual(other.stats["energy"], 60)
        self.assertEqual(other.stats["money"], 15)
        self.assertIn("hunger", other.stats)
        self.assertIn("homework", other.stats)
        self.assertLessEqual(other.day_index, DEADLINE_DAY)

    def test_slots_ui_flow_from_title_and_pause(self) -> None:
        self.game.reset_new_game()
        # Abrir pausa -> Guardar partida -> elegir slot 2
        self.game.update(InputState(pressed={"START"}), 0.03)
        self.assertEqual(self.game.mode, "pause")
        opts = self.game._pause_options()
        save_idx = opts.index("Guardar partida")
        self.game.pause_cursor = save_idx
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "slots")
        self.game.slots_cursor = 1  # Slot 2
        self.game.render()
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "play")
        self.assertTrue(self.game.has_save(2))

        # Desde titulo -> Cargar partida -> cargar slot 2
        self.game.mode = "title"
        self.game.title_cursor = 0
        self.assertEqual(self.game._title_options()[0], "Cargar partida")
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "slots")
        self.game.slots_cursor = 1
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "play")
        self.assertEqual(self.game.active_slot, 2)

    def test_hunger_and_mood_penalties(self) -> None:
        # Baseline sano
        self.game.reset_new_game()
        self.game.stats["energy"] = 90
        self.game.stats["hunger"] = 80
        self.game.stats["mood"] = 80
        self.game.stats["homework"] = 0
        self.game.apply_effects({"homework": 20, "energy": -20, "time": 60}, is_study=True)
        healthy_hw = self.game.stats["homework"]
        healthy_ene = self.game.stats["energy"]
        self.assertEqual(healthy_hw, 20)
        self.assertEqual(healthy_ene, 70)

        # Con hambre baja (<= 25): gasta mas energia y rinde menos tarea
        self.game.reset_new_game()
        self.game.stats["energy"] = 90
        self.game.stats["hunger"] = LOW_HUNGER_THRESHOLD
        self.game.stats["mood"] = 80
        self.game.stats["homework"] = 0
        self.game.apply_effects({"homework": 20, "energy": -20, "time": 60}, is_study=True)
        self.assertLess(self.game.stats["homework"], healthy_hw)
        self.assertLess(self.game.stats["energy"], healthy_ene)

        # Con animo bajo (<= 25): rinde menos tarea y menos afinidad
        self.game.reset_new_game()
        self.game.stats["hunger"] = 80
        self.game.stats["mood"] = LOW_MOOD_THRESHOLD
        self.game.stats["homework"] = 0
        before_aff = self.game.npc_affinity["leo"]
        self.game.apply_effects({"homework": 20, "affinity": 10, "time": 30}, npc_id="leo", is_study=True)
        self.assertLess(self.game.stats["homework"], healthy_hw)
        self.assertLess(self.game.npc_affinity["leo"] - before_aff, 10)

    def test_faint_daytime_and_nighttime_and_sleep_mode(self) -> None:
        # Desmayo diurno: pierde 4 horas, baja tarea y despierta en dorm
        self.game.reset_new_game()
        self.game.room_id = "cafe"
        self.game.minutes = 12 * 60
        self.game.stats["energy"] = 10
        self.game.stats["homework"] = 30
        self.game.apply_effects({"energy": -20, "time": 30})
        self.assertEqual(self.game.mode, "message")
        self.assertEqual(self.game.room_id, "dorm")
        self.assertEqual(self.game.day_index, 0)
        self.assertEqual(self.game.minutes, 16 * 60 + 30)
        self.assertEqual(self.game.flags["faints_count"], 1)
        self.assertGreater(self.game.stats["energy"], 0)
        self.assertEqual(self.game.stats["homework"], 24)

        # Estudio bloqueado si hambre <= 10 y animo <= 10
        self.game.mode = "play"
        self.game.room_id = "dorm"
        self.game.stats["hunger"] = 5
        self.game.stats["mood"] = 5
        before_min = self.game.minutes
        desk = next(f for f in self.game.rooms["dorm"]["furniture"] if f["id"] == "my_desk")
        self.game._interact_with("furniture", desk)
        self.assertEqual(self.game.mode, "message")
        self.assertEqual(self.game.message_title, "NO TE CONCENTRAS!")
        self.assertEqual(self.game.stats["homework"], 24)
        self.assertEqual(self.game.minutes, before_min)

        # Desmayo nocturno (>= 19:30): salta al dia siguiente 08:30
        self.game.mode = "play"
        self.game.minutes = 20 * 60
        self.game.stats["energy"] = 5
        self.game.apply_effects({"energy": -15, "time": 30})
        self.assertEqual(self.game.day_index, 1)
        self.assertEqual(self.game.minutes, 8 * 60 + 30)
        self.assertEqual(self.game.flags["faints_count"], 2)

        # Cama en horario nocturno (>= 20:00): abre menu estilo dialogo con cursor en "Ir al siguiente dia"
        self.game.mode = "play"
        self.game.room_id = "dorm"
        self.game.day_index = 1
        self.game.minutes = 21 * 60
        self.game.stats["energy"] = 20
        bed = next(f for f in self.game.rooms["dorm"]["furniture"] if f["id"] == "my_bed")
        self.game._interact_with("furniture", bed)
        self.assertEqual(self.game.mode, "sleep_menu")
        self.assertEqual(self.game.sleep_cursor, 1)
        self.game.render()
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.day_index, 2)
        self.assertEqual(self.game.minutes, 8 * 60 + 30)
        self.assertGreaterEqual(self.game.stats["energy"], 85)
        self.assertTrue(self.game.stat_popups)

    def test_fridge_daily_limit_and_board_once_flag(self) -> None:
        self.game.reset_new_game()
        fridge = next(f for f in self.game.rooms["dorm"]["furniture"] if f["id"] == "my_fridge")
        self.assertTrue(bool(fridge.get("open_fridge")))
        self.assertEqual(self.game.count_fridge_item("pizza_fria"), 3)

        # Interactuar abre el modo split-screen "fridge"
        self.game._interact_with("furniture", fridge)
        self.assertEqual(self.game.mode, "fridge")
        self.game.render()

        # Comer 3 rebanadas directo desde el refri con [Y]
        for expected_left in (2, 1, 0):
            self.game.stats["hunger"] = 20
            self.game.update(InputState(pressed={"Y"}), 0.03)
            self.assertEqual(self.game.count_fridge_item("pizza_fria"), expected_left)
            self.assertEqual(self.game.stats["hunger"], 46)

        # Con refri vacio no come ni avanza el tiempo
        h_empty = self.game.stats["hunger"]
        before_min = self.game.minutes
        self.game.update(InputState(pressed={"Y"}), 0.03)
        self.assertEqual(self.game.stats["hunger"], h_empty)
        self.assertEqual(self.game.minutes, before_min)
        self.game.update(InputState(pressed={"B"}), 0.03)
        self.assertEqual(self.game.mode, "play")

        # Tablon: primera lectura da homework, segunda no
        board = next(f for f in self.game.rooms["quad"]["furniture"] if f["id"] == "quad_board")
        self.game.room_id = "quad"
        self.game._interact_with("furniture", board)
        hw_after_first = self.game.stats["homework"]
        self.assertGreater(hw_after_first, 0)
        self.game._interact_with("furniture", board)
        self.assertEqual(self.game.stats["homework"], hw_after_first)

    def test_route1_submit_and_deadline_fail_and_profile_persistence(self) -> None:
        # Ruta 1: llegar a 100% -> confirm_submit -> elegir seguir explorando o entregar
        self.game.reset_new_game()
        self.game.room_id = "dorm"
        self.game.stats["homework"] = 100
        desk = next(f for f in self.game.rooms["dorm"]["furniture"] if f["id"] == "my_desk")
        self.game._interact_with("furniture", desk)
        self.assertEqual(self.game.mode, "confirm_submit")
        self.game.render()
        # Opcion 0 en LUN: seguir explorando
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "play")
        # Volver a abrir y elegir opcion 1: entregar ahora
        self.game._interact_with("furniture", desk)
        self.assertEqual(self.game.mode, "confirm_submit")
        self.game.update(InputState(pressed={"DPAD_DOWN"}), 0.03)
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "event")
        self._advance_closing_cinematic_to_ending()
        self.assertEqual(self.game.mode, "ending")
        self.assertIsNotNone(self.game.current_ending)
        self.assertEqual(self.game.current_ending["id"], "ruta1_milagro")
        self.assertIn("ruta1_milagro", self.game.slot_endings_unlocked)
        self.game.render()

        # Final 5: alcanzar MIE 18:00 con homework < 100 -> Reprobado (en la misma ranura)
        self.game.reset_new_game()
        self.game.day_index = DEADLINE_DAY
        self.game.minutes = DEADLINE_MINUTES - 30
        self.game.stats["homework"] = 45
        self.game.advance_time(60)
        self.assertEqual(self.game.mode, "event")
        self._advance_closing_cinematic_to_ending()
        self.assertEqual(self.game.mode, "ending")
        self.assertIsNotNone(self.game.current_ending)
        self.assertEqual(self.game.current_ending["id"], "final5_reprobado")
        self.assertEqual(
            set(self.game.slot_endings_unlocked),
            {"ruta1_milagro", "final5_reprobado"},
        )
        self.assertEqual(len(ENDINGS_META), 5)

        # Verificar persistencia exclusiva en slot1.json y en list_slots()
        reloaded = SlackerUGame(ROOT / "slacker_u" / "data", self.saves_dir, self.backend)
        self.assertTrue(reloaded.load_game(1))
        self.assertEqual(
            set(reloaded.slot_endings_unlocked),
            {"ruta1_milagro", "final5_reprobado"},
        )
        self.assertGreaterEqual(reloaded.slot_runs_completed, 2)
        slots_info = reloaded.list_slots()
        self.assertEqual(slots_info[0]["summary"]["endings_count"], 2)
        self.assertFalse(slots_info[1]["exists"])

    def test_render_all_modes(self) -> None:
        self.game.reset_new_game()
        bed = next(f for f in self.game.rooms["dorm"]["furniture"] if f["id"] == "my_bed")
        for mode in ("title", "play", "sleep_menu", "phone", "fridge", "controls", "pause", "slots", "char_create", "wardrobe", "ending"):
            if mode == "char_create":
                self.game.open_char_creator()
            elif mode == "wardrobe":
                self.game.open_wardrobe()
            else:
                self.game.mode = mode
            if mode == "sleep_menu":
                self.game.sleep_bed_obj = bed
            elif mode == "ending":
                self.game.current_ending = dict(ENDINGS_META["ruta1_milagro"])
            self.game.render()

    def test_player_sprites_have_eight_directions(self) -> None:
        self.assertTrue(
            set(DIRECTIONS_8).issubset(self.game._char_cache["player"].keys()),
            "Faltan direcciones en el cache de sprites del jugador",
        )

    def test_eight_direction_movement_and_walk_cycle(self) -> None:
        self.assertEqual(set(DIRECTIONS_8), {"N", "NE", "E", "SE", "S", "SW", "W", "NW"})
        self.game.reset_new_game()
        cases = [
            (InputState(up=True), "N"),
            (InputState(up=True, right=True), "NE"),
            (InputState(right=True), "E"),
            (InputState(down=True, right=True), "SE"),
            (InputState(down=True), "S"),
            (InputState(down=True, left=True), "SW"),
            (InputState(left=True), "W"),
            (InputState(up=True, left=True), "NW"),
        ]
        for inp, expected_facing in cases:
            self.game.px, self.game.py = 3.0, 3.0
            self.game.update(inp, 0.05)
            self.assertEqual(self.game.facing, expected_facing)
            self.game.render()

        base_tex = self.game._char_cache["player"]["SE"][0]
        self.game._char_cache["player"]["SE"] = [base_tex] * 4
        self.game.px, self.game.py = 3.0, 3.0
        self.game.update(InputState(), 0.05)
        self.assertEqual(self.game.walk_frame, 0)

        observed_4 = []
        for _ in range(5):
            self.game.px, self.game.py = 3.0, 3.0
            self.game.update(InputState(down=True, right=True), 0.06)
            self.game.update(InputState(down=True, right=True), 0.06)
            observed_4.append(self.game.walk_frame)
        self.assertEqual(observed_4, [1, 2, 3, 2, 1])

        self.game.update(InputState(), 0.03)
        self.assertEqual(self.game.walk_frame, 0)
        self.assertEqual(self.game.walk_timer, 0.0)

        self.game._char_cache["player"]["SE"] = [base_tex] * 3
        observed_3 = []
        for _ in range(4):
            self.game.px, self.game.py = 3.0, 3.0
            self.game.update(InputState(down=True, right=True), 0.06)
            self.game.update(InputState(down=True, right=True), 0.06)
            observed_3.append(self.game.walk_frame)
        self.assertEqual(observed_3, [1, 2, 0, 1])

        # Fallback seguro a SE si una direccion no existe en cache o en save antiguo
        self.game.facing = "INVALID_DIR"
        self.game.render()
        self.game.npcs["leo"]["facing"] = "INVALID_DIR"
        self.game.room_id = "quad"
        self.game.render()

        self.game.facing = "INVALID_DIR"
        self.assertTrue(self.game.save_game(1))
        other = SlackerUGame(ROOT / "slacker_u" / "data", self.saves_dir, self.backend)
        self.assertTrue(other.load_game(1))
        self.assertEqual(other.facing, "SE")

    def test_inventory_buy_use_and_save_compat(self) -> None:
        self.game.reset_new_game()
        self.game._get_barista_icon("coffee")
        self.game._get_item_icon("__fallback__")
        self.assertEqual(len(self.game._barista_icon_cache), 4)
        self.assertIn("__fallback__", self.game._item_icon_cache)
        for item_id in self.game.items_by_id:
            self.assertIsNotNone(self.game._get_item_icon(item_id))
            self.assertIn(item_id, self.game._item_icon_cache)

        # Comprar refresco ($4) va directo al Mini-refri
        self.game.stats["money"] = 40
        for _ in range(5):
            self.assertTrue(self.game.buy_item("refresco"))
        self.assertEqual(self.game.count_fridge_item("refresco"), 5)
        self.assertEqual(self.game.count_item("refresco"), 0)
        self.assertEqual(self.game.stats["money"], 40 - 4 * 5)

        # Mover snacks a la mochila respeta MAX_PLAYER_SNACKS = 4
        for _ in range(MAX_PLAYER_SNACKS):
            self.assertTrue(self.game.move_fridge_to_backpack("refresco"))
        self.assertEqual(self.game.backpack_snack_count(), MAX_PLAYER_SNACKS)
        self.assertFalse(self.game.move_fridge_to_backpack("refresco"))
        self.assertEqual(self.game.count_fridge_item("refresco"), 1)

        # Usar consumible descuenta 1 y aplica efectos
        self.game.stats["energy"] = 50
        self.game.stats["hunger"] = 50
        self.assertTrue(self.game.use_item("refresco"))
        self.assertEqual(self.game.count_item("refresco"), MAX_PLAYER_SNACKS - 1)
        self.assertEqual(self.game.stats["energy"], 62)

        # Objeto clave no se consume y muestra estado de requisitos
        self.assertTrue(self.game.add_item("pase_vip", 1))
        self.assertFalse(self.game.add_item("pase_vip", 1))  # max_owned = 1
        self.assertFalse(self.game.use_item("pase_vip"))
        self.assertEqual(self.game.count_item("pase_vip"), 1)

        # Persistencia v3 en slot y retrocompatibilidad v2 (migra inventory a 6x4 + refri)
        self.assertTrue(self.game.save_game(1))
        other = SlackerUGame(ROOT / "slacker_u" / "data", self.saves_dir, self.backend)
        self.assertTrue(other.load_game(1))
        self.assertEqual(other.count_item("refresco"), MAX_PLAYER_SNACKS - 1)
        self.assertEqual(other.count_fridge_item("refresco"), 1)
        self.assertEqual(other.count_item("pase_vip"), 1)

        slot2 = other.slot_path(2)
        slot2.write_text(
            json.dumps({
                "version": 2,
                "room_id": "dorm",
                "flags": {"stock_uses": {"my_fridge": 1}},
                "inventory": {"refresco": 5, "apuntes": 1},
            }),
            encoding="utf-8",
        )
        self.assertTrue(other.load_game(2))
        self.assertEqual(other.count_item("refresco"), MAX_PLAYER_SNACKS)
        self.assertEqual(other.count_fridge_item("refresco"), 1)  # excedente de snacks al refri
        self.assertEqual(other.count_item("apuntes"), 1)
        self.assertEqual(other.count_fridge_item("pizza_fria"), 2)  # 3 - 1 stock_uses

    def test_phone_tabs_shop_and_bruno_dialogue(self) -> None:
        self.game.reset_new_game()
        self.game.update(InputState(pressed={"X"}), 0.03)
        self.assertEqual(self.game.mode, "phone")
        self.assertEqual(self.game.phone_tab, 0)
        self.game.render()

        # Navegar con R1: 0 (Mensajes) -> 1 (Estadisticas) -> 2 (Relaciones) -> 3 (Mochila vacia)
        self.game.update(InputState(pressed={"R1"}), 0.03)
        self.assertEqual(self.game.phone_tab, 1)
        self.game.render()
        self.game.update(InputState(pressed={"R1"}), 0.03)
        self.assertEqual(self.game.phone_tab, 2)
        self.game.render()
        self.game.update(InputState(pressed={"R1"}), 0.03)
        self.assertEqual(self.game.phone_tab, 3)
        self.game.render()

        # Agregar item (pizza_snack ocupa 2x1 en (0,0)), usar desde la cuadricula 6x4 y cerrar
        self.game.add_item("pizza_snack", 1)
        self.game.stats["hunger"] = 40
        self.game.render()
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.count_item("pizza_snack"), 0)
        self.assertEqual(self.game.stats["hunger"], 72)
        self.game.update(InputState(pressed={"B"}), 0.03)
        self.assertEqual(self.game.mode, "play")

        # Barra de espresso abre tienda: Cafe Gourmet va al Mini-refri
        self.game.room_id = "cafe"
        counter = next(f for f in self.game.rooms["cafe"]["furniture"] if f["id"] == "cafe_counter")
        self.game._interact_with("furniture", counter)
        self.assertEqual(self.game.mode, "shop")
        self.assertEqual(len(self.game.shop_items), 6)
        self.game.render()
        self.game.update(InputState(pressed={"DPAD_DOWN"}), 0.03)  # Fila 1: Cafe Gourmet ($8)
        before_money = self.game.stats["money"]
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.count_fridge_item("cafe_gourmet"), 1)
        self.assertEqual(self.game.count_item("cafe_gourmet"), 0)
        self.assertEqual(self.game.stats["money"], before_money - 8)
        self.game.update(InputState(pressed={"B"}), 0.03)
        self.assertEqual(self.game.mode, "play")

        # Dialogo con Bruno: opcion 0 lanza minijuego tras reply; opcion 1 abre tienda tras reply
        bruno = self.game.npcs["bruno"]
        self.assertIn("filosofamos", bruno["cooldown_reply"])
        self.game._interact_with("npc", bruno)
        self.assertEqual(self.game.mode, "dialogue")
        self.assertIn("(2/2 hoy)", self.game.dialogue_choices[0]["text"])
        self.game.dialogue_cursor = 1  # Ver barra de cafes e items
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.dialogue_stage, "reply")
        self.assertEqual(self.game.mode, "dialogue")
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "shop")

        self.game.mode = "play"
        self.game._interact_with("npc", bruno)
        self.game.dialogue_cursor = 0  # Trabajar turno Barista Expres
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.dialogue_stage, "reply")
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "minigame_barista")

    def test_barista_minigame_flow_and_rewards(self) -> None:
        self.game.reset_new_game()
        # Energia muy baja bloquea el inicio
        self.game.stats["energy"] = 10
        self.assertFalse(self.game.start_barista_minigame(seed=7))
        self.assertEqual(self.game.mode, "message")

        # Inicio normal
        self.game.mode = "play"
        self.game.stats["energy"] = 85
        self.game.stats["money"] = 25
        before_bruno = self.game.npc_affinity["bruno"]
        self.assertTrue(self.game.start_barista_minigame(seed=7))
        self.assertEqual(self.game.mode, "minigame_barista")
        self.assertEqual(len(self.game.barista["order"]), 3)
        self.game.render()

        # Error reinicia paso y racha (layout real TEKKO: X=arriba/cafe, B=abajo/dona, Y=izq/hielo, A=der/leche)
        kind_to_btn = {"coffee": "X", "milk": "A", "donut": "B", "ice": "Y"}
        first_expected = self.game.barista["order"][0]
        wrong_btn = next(b for k, b in kind_to_btn.items() if k != first_expected)
        self.game.update(InputState(pressed={wrong_btn}), 0.05)
        self.assertEqual(self.game.barista["step"], 0)
        self.assertEqual(self.game.barista["streak"], 0)

        # Completar 2 pedidos seguidos (len 3 -> $3 c/u) -> racha 2, propina +$1 y amistad Bruno
        for _ in range(2):
            order = list(self.game.barista["order"])
            for k in order:
                self.game.update(InputState(pressed={kind_to_btn[k]}), 0.05)
        self.assertEqual(self.game.barista["orders_done"], 2)
        self.assertEqual(self.game.barista["streak"], 2)
        self.assertEqual(self.game.barista["base_pay"], 6)
        self.assertEqual(self.game.barista["tips_pay"], 1)

        # START pide confirmacion -> B vuelve a active -> START -> A pasa a summary -> A cobra
        self.game.update(InputState(pressed={"START"}), 0.05)
        self.assertEqual(self.game.barista["stage"], "confirm_exit")
        self.game.render()
        self.game.update(InputState(pressed={"B"}), 0.05)
        self.assertEqual(self.game.barista["stage"], "active")
        self.game.update(InputState(pressed={"START"}), 0.05)
        self.assertEqual(self.game.barista["stage"], "confirm_exit")
        self.game.update(InputState(pressed={"A"}), 0.05)
        self.assertEqual(self.game.barista["stage"], "summary")
        self.game.render()
        self.game.update(InputState(pressed={"A"}), 0.05)
        self.assertEqual(self.game.mode, "play")
        self.assertEqual(self.game.stats["money"], 25 + 7)
        self.assertEqual(self.game.stats["energy"], 85 - 18)
        self.assertEqual(self.game.stats["hunger"], 80 - 10)
        self.assertEqual(self.game.minutes, 9 * 60 + 60)
        self.assertGreater(self.game.npc_affinity["bruno"], before_bruno)
        self.assertEqual(self.game.flags["barista_shifts"], 1)

    def test_large_room_camera_and_negative_blit(self) -> None:
        self.game.reset_new_game()
        # quad (10x10) y cafe (9x8) superan 640x480 y usan scroll de camara
        for rid, pos in (("quad", (1.0, 4.0)), ("quad", (8.5, 8.5)), ("cafe", (1.0, 4.0)), ("cafe", (7.5, 6.0))):
            self.game.room_id = rid
            self.game.px, self.game.py = pos
            tex, ox, oy, rw, rh = self.game._get_room_visual(rid)
            self.assertGreaterEqual(rw, 640)
            self.assertGreaterEqual(rh, 480)
            cam_x, cam_y = self.game._compute_camera(rw, rh, ox, oy)
            self.assertGreaterEqual(cam_x, 0)
            self.assertGreaterEqual(cam_y, 0)
            self.game.render()

    def test_all_five_endings_dialogue_and_deadline(self) -> None:
        # Final 2 via dialogo con Maya (incluso si ya se hablo hoy con ella)
        self.game.reset_new_game()
        self.game.flags["npc_talked_days"]["0:maya"] = True
        self.game.npc_affinity["maya"] = 40
        self.game.tribe_rep["Nerds"] = 30
        self.game.stats["homework"] = 75
        self.assertTrue(self.game.can_trigger_route2_nerd())
        self.game.room_id = "quad"
        self.game._interact_with("npc", self.game.npcs["maya"])
        self.assertEqual(self.game.mode, "dialogue")
        self.assertEqual(self.game.dialogue_stage, "choices")
        self.assertTrue(any("Final 2" in ch["text"] for ch in self.game.dialogue_choices))
        self.game.dialogue_cursor = 0
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.dialogue_stage, "reply")
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "event")
        self._advance_closing_cinematic_to_ending()
        self.assertEqual(self.game.mode, "ending")
        self.assertEqual(self.game.current_ending["id"], "ruta2_nerd")

        # Final 3 via dialogo con Bruno ($48, Bruno >= 45%, Hippies >= 35%)
        self.game.reset_new_game()
        self.assertEqual(int(self.game.items_by_id["ensayo_reciclado"]["price"]), 48)
        self.game.flags["barista_shifts"] = 2
        self.game.npc_affinity["bruno"] = 45
        self.game.tribe_rep["Hippies"] = 35
        self.assertTrue(self.game.add_item("ensayo_reciclado", 1))
        self.assertTrue(self.game.can_trigger_route3_espresso())
        self.game.room_id = "cafe"
        self.game._interact_with("npc", self.game.npcs["bruno"])
        self.game.dialogue_cursor = len(self.game.dialogue_choices) - 1
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "event")
        self._advance_closing_cinematic_to_ending()
        self.assertEqual(self.game.mode, "ending")
        self.assertEqual(self.game.current_ending["id"], "ruta3_espresso")

        # Final 4 via dialogo con Valeria (aunque ya hablaron hoy)
        self.game.reset_new_game()
        self.game.flags["npc_talked_days"]["0:valeria"] = True
        self.game.npc_affinity["leo"] = 35
        self.game.npc_affinity["valeria"] = 35
        self.assertTrue(self.game.add_item("pase_vip", 1))
        self.assertTrue(self.game.can_trigger_route4_slacker())
        self.game._interact_with("npc", self.game.npcs["valeria"])
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "event")
        self._advance_closing_cinematic_to_ending()
        self.assertEqual(self.game.mode, "ending")
        self.assertEqual(self.game.current_ending["id"], "ruta4_slacker")

        # Resolucion automatica en MIE 18:00 con prioridad F1 > F2 > F3 > F4 > F5
        for setup_fn, expected_id in (
            (lambda g: g.stats.__setitem__("homework", 100), "ruta1_milagro"),
            (lambda g: (g.npc_affinity.__setitem__("maya", 45), g.tribe_rep.__setitem__("Nerds", 35), g.stats.__setitem__("homework", 80)), "ruta2_nerd"),
            (lambda g: (g.flags.__setitem__("barista_shifts", 2), g.npc_affinity.__setitem__("bruno", 45), g.tribe_rep.__setitem__("Hippies", 35), g.add_item("ensayo_reciclado", 1)), "ruta3_espresso"),
            (lambda g: (g.npc_affinity.__setitem__("leo", 35), g.npc_affinity.__setitem__("valeria", 35), g.add_item("pase_vip", 1)), "ruta4_slacker"),
            (lambda g: None, "final5_reprobado"),
        ):
            self.game.reset_new_game()
            setup_fn(self.game)
            self.game.day_index = DEADLINE_DAY
            self.game.minutes = DEADLINE_MINUTES - 10
            self.game.advance_time(20)
            self.assertEqual(self.game.mode, "event")
            self._advance_closing_cinematic_to_ending()
            self.assertEqual(self.game.mode, "ending")
            self.assertEqual(self.game.current_ending["id"], expected_id)

    def test_backpack_re4_spatial_move_rotate_cancel_and_autosort(self) -> None:
        self.game.reset_new_game()
        # Colocar ensayo (2x2), pizza_snack (2x1) y refresco (1x1)
        self.assertTrue(self.game.add_item("ensayo_reciclado", 1))
        self.assertTrue(self.game.add_item("pizza_snack", 1))
        self.assertTrue(self.game.add_item("refresco", 1))
        self.assertEqual(self.game.backpack_used_cells(), 4 + 2 + 1)

        # Colision: no puede colocar donde esta ensayo (0,0)-(1,1) ni refresco (4,0), pero si en (0,2)
        self.assertFalse(self.game._can_place_in_backpack(0, 0, 2, 1))
        self.assertFalse(self.game._can_place_in_backpack(4, 0, 2, 2))
        self.assertTrue(self.game._can_place_in_backpack(0, 2, 2, 2))

        # Abrir mochila en telefono (tab 3): agarrar pizza_snack en (2, 0), rotar 90, cancelar con B
        self.game.mode = "phone"
        self.game.phone_tab = 3
        pizza = next(e for e in self.game.backpack_items if e["item_id"] == "pizza_snack")
        orig_pos = (pizza["x"], pizza["y"], pizza["w"], pizza["h"])
        self.game.bp_cx, self.game.bp_cy = pizza["x"], pizza["y"]
        self.game.update(InputState(pressed={"Y"}), 0.03)
        self.assertIsNotNone(self.game.bp_holding)
        self.game.update(InputState(pressed={"X"}), 0.03)  # rotar 2x1 -> 1x2
        self.assertEqual((self.game.bp_holding["w"], self.game.bp_holding["h"]), (1, 2))
        self.game.update(InputState(pressed={"B"}), 0.03)  # cancelar
        self.assertIsNone(self.game.bp_holding)
        self.assertEqual((pizza["x"], pizza["y"], pizza["w"], pizza["h"]), orig_pos)

        # Agarrar, mover a (4, 1), rotar a 1x2 y soltar con A
        self.game.update(InputState(pressed={"Y"}), 0.03)
        self.game.bp_holding["x"] = 4
        self.game.bp_holding["y"] = 1
        self.game.update(InputState(pressed={"Y"}), 0.03)  # rotar a 1x2
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertIsNone(self.game.bp_holding)
        self.assertEqual((pizza["x"], pizza["y"], pizza["w"], pizza["h"]), (4, 1, 1, 2))

        # Auto-ordenar con START reempaqueta limpio en 6x4
        self.game.update(InputState(pressed={"START"}), 0.03)
        for e in self.game.backpack_items:
            self.assertTrue(0 <= e["x"] and e["x"] + e["w"] <= BACKPACK_COLS)
            self.assertTrue(0 <= e["y"] and e["y"] + e["h"] <= BACKPACK_ROWS)

        # Interaccion inversa en refri: guardar bocadillo de mochila de vuelta al refri
        pizza = next(e for e in self.game.backpack_items if e["item_id"] == "pizza_snack")
        self.game.open_fridge()
        self.game.update(InputState(pressed={"X"}), 0.03)
        self.assertEqual(self.game.fridge_focus, "backpack")
        self.game.bp_cx, self.game.bp_cy = pizza["x"], pizza["y"]
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.count_fridge_item("pizza_snack"), 1)
        self.assertEqual(self.game.count_item("pizza_snack"), 0)

    def test_barista_caps_apuntes_limit_and_daily_furniture_limits(self) -> None:
        self.game.reset_new_game()
        # Tope de propina ($3) y tope de paga por turno ($45)
        self.game.stats["energy"] = 90
        self.assertTrue(self.game.start_barista_minigame(seed=11))
        kind_to_btn = {"coffee": "X", "milk": "A", "donut": "B", "ice": "Y"}
        for _ in range(12):
            for k in list(self.game.barista["order"]):
                self.game.update(InputState(pressed={kind_to_btn[k]}), 0.05)
        total_pay = self.game.barista["base_pay"] + self.game.barista["tips_pay"]
        self.assertLessEqual(total_pay, BARISTA_MAX_PAY_PER_SHIFT)
        self.assertEqual(total_pay, BARISTA_MAX_PAY_PER_SHIFT)
        self.game.barista["stage"] = "summary"
        self.game.update(InputState(pressed={"A"}), 0.05)

        # Segundo turno del dia permitido; tercero bloqueado con modal
        self.game.stats["energy"] = 90
        self.assertTrue(self.game.start_barista_minigame(seed=12))
        self.game.barista["stage"] = "summary"
        self.game.update(InputState(pressed={"A"}), 0.05)
        self.game.stats["energy"] = 90
        self.assertFalse(self.game.start_barista_minigame(seed=13))
        self.assertEqual(self.game.mode, "message")
        self.assertEqual(self.game.message_title, "TURNOS AGOTADOS HOY")

        # Maximo 2 Apuntes por dia
        self.game.mode = "play"
        self.game.stats["money"] = 100
        self.assertTrue(self.game.buy_item("apuntes"))
        self.assertTrue(self.game.buy_item("apuntes"))
        self.assertFalse(self.game.buy_item("apuntes"))
        self.assertEqual(self.game.count_item("apuntes"), 2)

        # Escritorio +9% tarea y limites diarios en muebles gratuitos
        self.game.stats["homework"] = 0
        self.game.stats["energy"] = 90
        self.game.stats["hunger"] = 90
        self.game.stats["mood"] = 90
        desk = next(f for f in self.game.rooms["dorm"]["furniture"] if f["id"] == "my_desk")
        self.game._interact_with("furniture", desk)
        self.assertEqual(self.game.stats["homework"], 9)

        plant = next(f for f in self.game.rooms["dorm"]["furniture"] if f["id"] == "dorm_plant")
        self.game._interact_with("furniture", plant)
        mood_after_1 = self.game.stats["mood"]
        self.game._interact_with("furniture", plant)
        self.assertEqual(self.game.stats["mood"], mood_after_1)

        bench = next(f for f in self.game.rooms["quad"]["furniture"] if f["id"] == "quad_bench")
        self.game.room_id = "quad"
        for _ in range(2):
            self.game.stats["energy"] = 50
            self.game._interact_with("furniture", bench)
        e_limit = self.game.stats["energy"]
        self.game._interact_with("furniture", bench)
        self.assertEqual(self.game.stats["energy"], e_limit)

    def test_pause_confirm_bruno_cooldown_and_input_profiles(self) -> None:
        self.game.reset_new_game()
        # Pausa: Volver al titulo pide confirmacion [A] Si / [B] No
        self.game.update(InputState(pressed={"START"}), 0.03)
        self.assertEqual(self.game.mode, "pause")
        opts = self.game._pause_options()
        self.game.pause_cursor = opts.index("Volver al titulo")
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.pause_confirm, "Volver al titulo")
        self.game.render()
        self.game.update(InputState(pressed={"B"}), 0.03)
        self.assertIsNone(self.game.pause_confirm)
        self.assertEqual(self.game.mode, "pause")
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "title")

        # Bruno muestra (Ya charlamos hoy) en opcion 3 tras charlar
        self.game.reset_new_game()
        self.game.room_id = "cafe"
        bruno = self.game.npcs["bruno"]
        self.game._interact_with("npc", bruno)
        self.game.dialogue_cursor = 2
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.game._interact_with("npc", bruno)
        self.assertIn("(Ya charlamos hoy)", self.game.dialogue_choices[2]["text"])
        self.assertTrue(self.game.dialogue_choices[2].get("is_cooldown"))

        # Perfiles de entrada PC vs TEKKO
        self.assertEqual(PILCanvasBackend.input_profile, "tekko")
        self.assertEqual(TekkoSDL2Backend.input_profile, "tekko")
        self.assertEqual(WindowsTkBackend.input_profile, "pc")

    def test_post_playtest_b1_b2_b3_p1b_p3a(self) -> None:
        # B1: cargar ranura vacia en slots activa modal_status_text = "Ranura vacia!" y renderiza limpio
        self.game.reset_new_game()
        self.game._open_slots("load", "title")
        self.assertEqual(self.game.modal_status_text, "")
        self.game.slots_cursor = 2  # Ranura 3 vacia
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "slots")
        self.assertEqual(self.game.modal_status_text, "Ranura vacia!")
        self.assertGreater(self.game.modal_status_ttl, 0.0)
        self.game.render()

        # B3: final5_reprobado con 0 desmayos NO dice "sin desmayarte ni una vez"
        self.game.reset_new_game()
        self.game.flags["faints_count"] = 0
        self.game._trigger_ending("final5_reprobado")
        self.assertNotIn("sin desmayarte ni una vez", self.game.current_ending["custom_note"])
        self._advance_closing_cinematic_to_ending()

        # P3A: pulsar [X] en mode == "ending" reinicia directamente sobre la misma active_slot
        self.game.active_slot = 2
        self.game.update(InputState(pressed={"X"}), 0.03)
        self.assertEqual(self.game.mode, "play")
        self.assertEqual(self.game.day_index, 0)
        self.assertEqual(self.game.active_slot, 2)

        # B2: dorm_plant es alcanzable desde una casilla adyacente a su posicion actual
        self.game.reset_new_game()
        self.game.room_id = "dorm"
        plant = next(f for f in self.game.rooms["dorm"]["furniture"] if f["id"] == "dorm_plant")
        self.game.px, self.game.py = float(plant["x"]) - 0.6, float(plant["y"])
        nearest = self.game.find_nearest_interactable()
        self.assertIsNotNone(nearest)
        self.assertEqual(nearest[0], "furniture")
        self.assertEqual(nearest[1]["id"], "dorm_plant")

        # P1B: en LUN al maximo legal (2 turnos Barista + 1 charla Bruno + ensayo_reciclado), F3 es False;
        # al pasar a MAR y charlar 1 vez mas con Bruno, F3 pasa a True.
        self.game.reset_new_game()
        self.game.room_id = "cafe"
        bruno = self.game.npcs["bruno"]
        # 1 charla en LUN
        self.game._interact_with("npc", bruno)
        self.game.dialogue_cursor = 2
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.game.update(InputState(pressed={"A"}), 0.03)
        # 2 turnos Barista con >= 2 pedidos cada uno
        kind_to_btn = {"coffee": "X", "milk": "A", "donut": "B", "ice": "Y"}
        for seed in (21, 22):
            self.game.stats["energy"] = 90
            self.assertTrue(self.game.start_barista_minigame(seed=seed))
            for _ in range(2):
                for k in list(self.game.barista["order"]):
                    self.game.update(InputState(pressed={kind_to_btn[k]}), 0.05)
            self.game.barista["stage"] = "summary"
            self.game.update(InputState(pressed={"A"}), 0.05)
        self.game.stats["money"] = 48
        self.assertTrue(self.game.buy_item("ensayo_reciclado"))
        self.assertFalse(self.game.can_trigger_route3_espresso())

        # Pasar a MAR y charlar 1 vez mas con Bruno
        self.game.day_index = 1
        self.game._interact_with("npc", bruno)
        self.game.dialogue_cursor = 2
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertTrue(self.game.can_trigger_route3_espresso())

    def test_short_tap_movement_goal_toast_pc_hud_and_profile_label(self) -> None:
        # 1) Toque corto de 1 frame garantiza paso aunque held sea False
        self.game.reset_new_game()
        start_pos = (self.game.px, self.game.py)
        self.game.update(InputState(pressed={"DPAD_DOWN"}), 0.05)
        self.assertNotEqual((self.game.px, self.game.py), start_pos)
        self.assertEqual(self.game.facing, "S")

        # 2A) Toast inicial de objetivo MIE 18:00
        self.game.reset_new_game()
        toast_texts = [t.text for t in self.game.toasts]
        self.assertTrue(any("MIE 18:00" in t for t in toast_texts), toast_texts)

        # 3 & 4) Render en perfil PC y TEKKO sin errores
        for profile in ("pc", "tekko"):
            self.backend.input_profile = profile
            self.game.reset_new_game()
            for mode in ("title", "play", "phone", "ending"):
                self.game.mode = mode
                if mode == "ending":
                    self.game.current_ending = dict(ENDINGS_META["ruta1_milagro"])
                self.game.render()
        self.backend.input_profile = "tekko"

    def test_shop_buy_and_eat_immediately_vs_fridge(self) -> None:
        self.game.reset_new_game()
        self.game.stats["money"] = 20
        self.game.stats["hunger"] = 30
        self.game.stats["energy"] = 50
        self.game.stats["mood"] = 50
        before_fridge = dict(self.game.fridge_inventory)
        before_bp = list(self.game.backpack_items)

        self.game.open_shop("cafe")
        # Fila 1 = Cafe Gourmet ($8, goes_to_fridge=True, consumable=True)
        self.game.shop_cursor = 1
        self.assertEqual(self.game.shop_items[0]["id"], "cafe_gourmet")
        self.game.update(InputState(pressed={"Y"}), 0.03)
        self.assertEqual(self.game.mode, "shop")
        self.assertEqual(self.game.stats["money"], 12)
        self.assertEqual(self.game.stats["energy"], 85)
        self.assertEqual(self.game.stats["hunger"], 40)
        self.assertEqual(self.game.stats["mood"], 62)
        self.assertEqual(self.game.fridge_inventory, before_fridge)
        self.assertEqual(self.game.backpack_items, before_bp)
        self.assertIn("Comido: Cafe Gourmet", self.game.modal_status_text)

        # Sin dinero suficiente no come ni descuenta
        self.game.stats["money"] = 2
        self.assertFalse(self.game.buy_and_eat_item("cafe_gourmet"))
        self.assertEqual(self.game.stats["money"], 2)

        # No aplica a objetos no-comida (Apuntes)
        self.assertFalse(self.game.buy_and_eat_item("apuntes"))

        # Render limpio de shop y fridge en perfil PC
        self.backend.input_profile = "pc"
        self.game.render()
        self.game.mode = "fridge"
        self.game.modal_status_ttl = 0.0
        self.game.render()
        self.backend.input_profile = "tekko"

    def test_ui_font_spanish_and_six_tab_phone_redesign(self) -> None:
        from slacker_u.ui_font import ui_text_width, ui_wrap_text

        # 1) Fuente bitmap 1:1 cubre acentos y enes
        sample = "ÁÉÍÓÚÑáéíóúñü¿¡ • Estadísticas"
        w_sm = ui_text_width(sample, "sm")
        w_md = ui_text_width(sample, "md")
        w_lg = ui_text_width(sample, "lg")
        self.assertTrue(0 < w_sm < w_md < w_lg)
        wrapped = ui_wrap_text("Entrega tu tarea antes del miércoles a las 18:00 en tu laptop.", 180, size="md")
        self.assertGreaterEqual(len(wrapped), 2)
        for line in wrapped:
            self.assertLessEqual(ui_text_width(line, "md"), 180)

        # 2) Alerta de necesidad baja + mensajes no leidos
        self.game.reset_new_game()
        self.assertFalse(self.game._has_low_need_alert())
        self.assertGreater(self.game._unread_message_count(), 0)
        self.game.stats["energy"] = 20
        self.assertTrue(self.game._has_low_need_alert())
        msgs = self.game._build_phone_messages()
        self.assertTrue(any(m["badge"] == "ALERTA" for m in msgs))
        self.game.render()

        # 3) Abrir telefono marca mensajes como leidos y L1/R1 hacen wrap-around en las 6 pestanas
        self.game.update(InputState(pressed={"X"}), 0.03)
        self.assertEqual(self.game.mode, "phone")
        self.assertEqual(self.game.phone_tab, 0)
        self.assertEqual(self.game._unread_message_count(), 0)
        self.game.update(InputState(pressed={"L1"}), 0.03)
        self.assertEqual(self.game.phone_tab, 5)  # Opciones
        self.game.render()
        self.game.update(InputState(pressed={"R1"}), 0.03)
        self.assertEqual(self.game.phone_tab, 0)  # Vuelve a Mensajes

        # 4) Renderizar las 6 pestanas y navegar grupos en Relaciones (tab 2)
        for tab in range(6):
            self.game.phone_tab = tab
            self.game.render()
        self.game.phone_tab = 2
        self.assertEqual(self.game.phone_rel_tribe_idx, 0)
        self.game.update(InputState(pressed={"DPAD_RIGHT"}), 0.03)
        self.assertEqual(self.game.phone_rel_tribe_idx, 1)
        self.game.update(InputState(pressed={"DPAD_LEFT"}), 0.03)
        self.assertEqual(self.game.phone_rel_tribe_idx, 0)
        self.game.update(InputState(pressed={"DPAD_LEFT"}), 0.03)
        self.assertEqual(self.game.phone_rel_tribe_idx, 3)

        # 5) Pestana Opciones (tab 5): seleccion y modal de confirmacion
        self.game.phone_tab = 5
        self.game.phone_opt_cursor = 4  # Volver al titulo
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.phone_opt_confirm, "Volver al titulo")
        self.game.render()
        self.game.update(InputState(pressed={"B"}), 0.03)
        self.assertIsNone(self.game.phone_opt_confirm)
        # B fuera de confirmacion cierra el telefono
        self.game.update(InputState(pressed={"B"}), 0.03)
        self.assertEqual(self.game.mode, "play")

    def test_phase2_popups_critical_alerts_bed_menu_hearts_and_vending(self) -> None:
        from unittest.mock import patch
        from slacker_u.pixel_art import build_ui_icon

        # 1) Pop-up momentaneo de estadisticas y expiracion por TTL
        self.game.reset_new_game()
        self.game.stat_popups.clear()
        self.game.apply_effects({"energy": -10, "homework": 12, "money": 5}, npc_id="leo")
        self.assertEqual(len(self.game.stat_popups), 1)
        pop_texts = [it[1] for it in self.game.stat_popups[0].items]
        self.assertTrue(any("-10 Energía" in t for t in pop_texts), pop_texts)
        self.assertTrue(any("+12 Tarea" in t for t in pop_texts), pop_texts)
        self.assertTrue(any("+$5" in t for t in pop_texts), pop_texts)
        self.game.render()
        # Avanzar suficiente tiempo (en pasos de <=0.1s por cap de dt) hasta expirar TTL
        for _ in range(35):
            self.game.update(InputState(), 0.1)
        self.assertEqual(len(self.game.stat_popups), 0)

        # 2) Alertas criticas persistentes: se quedan hasta subir cada stat > 25
        self.game.stats["energy"] = 20
        self.game.stats["hunger"] = 18
        self.game.stats["mood"] = 25
        crit = self.game.get_critical_needs()
        self.assertEqual([c[1] for c in crit], ["ENERGÍA BAJA", "HAMBRE BAJA", "ÁNIMO BAJO"])
        # Pasar 5 segundos simulados: deben seguir persistiendo
        for _ in range(50):
            self.game.update(InputState(), 0.1)
        self.assertEqual(len(self.game.get_critical_needs()), 3)
        self.game.render()
        # Subir hambre y energia > 25; solo queda ANIMO BAJO
        self.game.stats["energy"] = 26
        self.game.stats["hunger"] = 50
        self.assertEqual([c[1] for c in self.game.get_critical_needs()], ["ÁNIMO BAJO"])
        self.game.stats["mood"] = 60
        self.assertEqual(self.game.get_critical_needs(), [])

        # 3) Menu de cama: dia (cursor 0 -> siesta 2h mismo dia), cancelar con B, y MIE bloqueado
        self.game.reset_new_game()
        self.game.room_id = "dorm"
        self.game.day_index = 0
        self.game.minutes = 11 * 60
        self.game.stats["energy"] = 40
        bed = next(f for f in self.game.rooms["dorm"]["furniture"] if f["id"] == "my_bed")
        self.game._interact_with("furniture", bed)
        self.assertEqual(self.game.mode, "sleep_menu")
        self.assertEqual(self.game.sleep_cursor, 0)
        self.game.render()
        # Siesta corta (opcion 0)
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "message")
        self.assertEqual(self.game.day_index, 0)
        self.assertEqual(self.game.minutes, 13 * 60)
        self.assertGreater(self.game.stats["energy"], 40)
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "play")
        # Cancelar con B
        self.game._interact_with("furniture", bed)
        self.assertEqual(self.game.mode, "sleep_menu")
        self.game.update(InputState(pressed={"B"}), 0.03)
        self.assertEqual(self.game.mode, "play")
        # En MIE, opcion 1 (Ir al siguiente dia) esta bloqueada
        self.game.day_index = DEADLINE_DAY
        self.game.minutes = 12 * 60
        self.game._interact_with("furniture", bed)
        self.assertEqual(self.game.mode, "sleep_menu")
        self.game.update(InputState(pressed={"DPAD_DOWN"}), 0.03)
        self.assertEqual(self.game.sleep_cursor, 1)
        self.game.render()
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "sleep_menu")
        self.assertEqual(self.game.day_index, DEADLINE_DAY)
        self.assertEqual(self.game.minutes, 12 * 60)

        # 4) Corazones pixel art 14x14 y render de Relaciones, Mensajes y Dialogo con NPC
        for hk in ("heart_full", "heart_half", "heart_empty"):
            surf = build_ui_icon(hk)
            self.assertEqual((surf.w, surf.h), (14, 14))
            self.assertTrue(any(surf.buf[i] > 0 for i in range(3, len(surf.buf), 4)))
        self.game.reset_new_game()
        self.game.flags.setdefault("npc_talked_days", {})["0:leo"] = True
        self.game.mode = "phone"
        self.game.phone_tab = 2
        self.game.render()
        self.game.phone_tab = 0
        self.game.render()
        self.game.mode = "play"
        self.game._interact_with("npc", self.game.npcs["leo"])
        self.assertEqual(self.game.mode, "dialogue")
        self.game.render()

        # 5) Maquina de refrescos (cafe_vending): normal vs evento unico de papitas + daily_limit 2
        self.game.reset_new_game()
        self.game.room_id = "cafe"
        self.game.stats["money"] = 30
        vending = next(f for f in self.game.rooms["cafe"]["furniture"] if f["id"] == "cafe_vending")
        with patch("slacker_u.engine.random.random", return_value=0.9):
            self.game._interact_with("furniture", vending)
        self.assertNotIn("papitas", self.game.message_text.lower())
        self.assertFalse(bool(self.game.flags.get("cafe_vending_jackpot")))
        self.assertEqual(self.game.stats["money"], 27)
        # Segundo uso hoy con suerte -> jackpot UNA sola vez
        with patch("slacker_u.engine.random.random", return_value=0.0):
            self.game._interact_with("furniture", vending)
        self.assertIn("papitas", self.game.message_text.lower())
        self.assertTrue(bool(self.game.flags.get("cafe_vending_jackpot")))
        self.assertEqual(self.game.stats["money"], 24)
        # Tercer uso hoy -> bloqueado por daily_limit == 2
        self.game._interact_with("furniture", vending)
        self.assertIn("SIN CAMBIO", self.game.message_text)
        self.assertEqual(self.game.stats["money"], 24)
        # Al dia siguiente, incluso con random=0.0, ya NO repite las papitas
        self.game.day_index = 1
        with patch("slacker_u.engine.random.random", return_value=0.0):
            self.game._interact_with("furniture", vending)
        self.assertNotIn("papitas", self.game.message_text.lower())
        self.assertEqual(self.game.stats["money"], 21)

    def test_slot_endings_isolation_delete_ui_modern_phone_logo_and_narrative(self) -> None:
        from slacker_u.pixel_art import build_title_logo, build_ui_icon

        # 1) Aislamiento de finales entre Ranura 1 y Ranura 2
        self.game.active_slot = 1
        self.game.reset_new_game(preserve_slot_endings=False)
        self.game.save_game(1)
        self.game._trigger_ending("ruta1_milagro")
        self.assertEqual(self.game.slot_endings_unlocked, ["ruta1_milagro"])
        self.assertNotIn("ruta1_milagro", self.game.profile.get("endings_unlocked", []))

        self.game.active_slot = 2
        self.game.reset_new_game(preserve_slot_endings=False)
        self.game.save_game(2)
        self.assertEqual(self.game.slot_endings_unlocked, [])
        slots_info = self.game.list_slots()
        self.assertEqual(slots_info[0]["summary"]["endings_count"], 1)
        self.assertEqual(slots_info[1]["summary"]["endings_count"], 0)

        # 2) UI de borrado de ranura (vacia, cancelar, confirmar)
        self.game._open_slots("load", "title")
        # Ranura 3 esta vacia
        self.game.slots_cursor = 2
        self.game.update(InputState(pressed={"Y"}), 0.03)
        self.assertIsNone(self.game.slots_delete_confirm)
        self.assertIn("vacía", self.game.modal_status_text)
        # Ranura 1 ocupada -> abrir modal -> cancelar con B
        self.game.slots_cursor = 0
        self.game.update(InputState(pressed={"Y"}), 0.03)
        self.assertEqual(self.game.slots_delete_confirm, 1)
        self.game.render()
        self.game.update(InputState(pressed={"B"}), 0.03)
        self.assertIsNone(self.game.slots_delete_confirm)
        self.assertTrue(self.game.has_save(1))
        # Confirmar borrado en Ranura 2 (activa) -> borra archivo y limpia finales en memoria
        self.game.slots_cursor = 1
        self.game.update(InputState(pressed={"Y"}), 0.03)
        self.assertEqual(self.game.slots_delete_confirm, 2)
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertIsNone(self.game.slots_delete_confirm)
        self.assertFalse(self.game.has_save(2))
        self.assertEqual(self.game.slot_endings_unlocked, [])
        self.assertIn("borrada", self.game.modal_status_text)

        # 3) Nueva partida desde Ranuras abre creador de personaje y luego prologo del Cap. 1
        self.game._open_slots("new", "title")
        self.game.slots_cursor = 1  # Ranura 2 vacia
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "char_create")
        self.game.render()
        self.game.update(InputState(pressed={"START"}), 0.03)
        self.assertEqual(self.game.mode, "message")
        self.assertEqual(self.game.message_title, "CAPÍTULO 1: LA TAREA IMPOSIBLE")
        self.assertEqual(self.game.slot_endings_unlocked, [])
        self.game.render()

        # 4) Icono smartphone moderno (24x28 sin antena en y=0, x=16..19) y logo varsity no vacio
        phone = build_ui_icon("hud_phone")
        self.assertEqual((phone.w, phone.h), (24, 28))
        for ax in range(16, 20):
            self.assertEqual(phone.get_px(ax, 0)[3], 0, f"Pixel inesperado en antena ({ax}, 0)")
        logo = build_title_logo()
        self.assertGreater(logo.w, 300)
        self.assertGreater(logo.h, 50)
        self.assertTrue(any(logo.buf[i] > 0 for i in range(3, len(logo.buf), 4)))

        for profile in ("pc", "tekko"):
            self.backend.input_profile = profile
            self.game.mode = "title"
            self.game.render()
            self.game.mode = "slots"
            self.game.render()
            self.game.mode = "ending"
            self.game.current_ending = dict(ENDINGS_META["ruta1_milagro"])
            self.game.render()
        self.backend.input_profile = "tekko"

        # 5) Narrativa de 3 dias y mensajes dinamicos con ventana deslizante (>5 msgs)
        for npc_id, npc in self.game.npcs.items():
            self.assertEqual(len(npc["dialogues"]), 3, f"{npc_id} debe tener 3 dialogos (LUN/MAR/MIE)")
            self.assertGreaterEqual(len(npc.get("barks", [])), 5, f"{npc_id} debe tener >=5 barks")

        self.game.reset_new_game()
        self.game.day_index = 0
        msgs_d0 = [m["body"] for m in self.game._build_phone_messages()]
        self.game.day_index = 2
        msgs_d2 = [m["body"] for m in self.game._build_phone_messages()]
        self.assertNotEqual(msgs_d0, msgs_d2)
        # Forzar >5 mensajes (alerta + ambos objetos clave + leo) y renderizar
        self.game.stats["energy"] = 15
        self.game.add_item("ensayo_reciclado", 1)
        self.game.add_item("pase_vip", 1)
        self.game.npc_affinity["leo"] = 30
        all_msgs = self.game._build_phone_messages()
        self.assertGreater(len(all_msgs), 5)
        self.game.mode = "phone"
        self.game.phone_tab = 0
        self.game.phone_msg_cursor = len(all_msgs) - 1
        self.game.render()

    def test_cap1_hygiene_hallway_library_and_blocks(self) -> None:
        self.game.reset_new_game()
        # Higiene 0 bloquea Barista y muestra alerta + nubecita verde
        self.game.stats["hygiene"] = 0
        self.assertTrue(any(k == "stat_hygiene" for k, _, _, _ in self.game.get_critical_needs()))
        self.assertFalse(self.game.start_barista_minigame(seed=1))
        self.assertIn("bañarte", self.game.message_title.lower())
        self.assertIn("regadera", self.game.message_text.lower())
        self.game.mode = "play"
        self.game.render()

        # Regadera en baño compartido separado restaura higiene
        self.game.room_id = "bathroom"
        shower = next(f for f in self.game.rooms["bathroom"]["furniture"] if f["id"] == "bath_shower")
        self.game._interact_with("furniture", shower)
        self.assertGreater(self.game.stats["hygiene"], 50)
        self.game.render()

        # Hambre 0 bloquea estudio en biblioteca
        self.game.mode = "play"
        self.game.room_id = "library"
        self.game.stats["hunger"] = 0
        desk = next(f for f in self.game.rooms["library"]["furniture"] if f["id"] == "lib_study_desk")
        self.game._interact_with("furniture", desk)
        self.assertIn("hambre", self.game.message_text.lower())
        self.assertEqual(self.game.stats["homework"], 0)
        # Con hambre sana, estudiar en biblioteca sube tarea e Intelecto
        self.game.mode = "play"
        self.game.stats["hunger"] = 80
        self.game._interact_with("furniture", desk)
        self.assertGreater(self.game.stats["homework"], 0)
        self.assertEqual(self.game.attributes["intellect"], 2)
        self.game.render()

    def test_world_map_travel_baratijas_and_transport_discount(self) -> None:
        from slacker_u.engine import WORLD_MAP_ZONES, PHONE_TABS

        self.assertEqual(len(WORLD_MAP_ZONES), 5)
        self.assertEqual(sum(len(z["areas"]) for z in WORLD_MAP_ZONES), 15)

        self.game.reset_new_game()
        # Abrir mapa directo con MAP / L1
        self.game.update(InputState(pressed={"MAP"}), 0.03)
        self.assertEqual(self.game.mode, "phone")
        self.assertEqual(PHONE_TABS[self.game.phone_tab], "map")
        self.game.render()

        # Area Cap. 2+ bloqueada (Azotea = zona 0, area 3)
        self.assertFalse(self.game.travel_to_map_area(0, 3))
        self.assertEqual(self.game.room_id, "dorm")

        # Viajar a Tienda de Baratijas (zona 3, area 0) a pie
        walk_mins = self.game.get_map_travel_minutes("avenida", "tienda_baratijas")
        t_before = self.game.minutes
        self.assertTrue(self.game.travel_to_map_area(3, 0))
        self.assertEqual(self.game.room_id, "baratijas")
        self.assertEqual(self.game.minutes, t_before + walk_mins)
        self.game.render()

        # Abrir tienda de baratijas, aplicar descuento de Colmillo y comprar patineta
        counter = next(f for f in self.game.rooms["baratijas"]["furniture"] if f["id"] == "baratijas_counter")
        self.game._interact_with("furniture", counter)
        self.assertEqual(self.game.mode, "shop")
        self.assertEqual(self.game.shop_id, "baratijas")
        self.game.render()
        self.game.attributes["streetwise"] = 3  # 10% descuento
        pat_item = self.game.items_by_id["patineta"]
        disc_price = self.game.get_item_effective_price(pat_item)
        self.assertLess(disc_price, pat_item["price"])
        self.game.stats["money"] = 30
        self.assertTrue(self.game.buy_item("patineta"))
        self.assertTrue(self.game.has_upgrade("patineta"))
        self.assertEqual(self.game.stats["money"], 30 - disc_price)

        # Con patineta el viaje de vuelta a dorm cuesta menos minutos
        skate_mins = self.game.get_map_travel_minutes("residencia", "cuarto_204")
        self.assertLess(skate_mins, walk_mins)

    def test_attributes_walk_clock_and_v5_save_compat(self) -> None:
        self.game.reset_new_game()
        # Reloj lento al caminar (8s = +1 min) vs pausado en mapa
        self.game.room_id = "quad"
        self.game.px, self.game.py = 4.5, 4.5
        t0 = self.game.minutes
        for _ in range(90):
            self.game.update(InputState(right=True), 0.1)
        self.assertGreater(self.game.minutes, t0)

        # Pausado al estar en mapa/telefono
        self.game.open_world_map()
        t_paused = self.game.minutes
        for _ in range(100):
            self.game.update(InputState(right=True), 0.1)
        self.assertEqual(self.game.minutes, t_paused)

        # Velocidad de caminata aumenta con Fitness
        self.game.mode = "play"
        self.game.px, self.game.py = 4.5, 4.5
        self.game.attributes["fitness"] = 1
        self.game.update(InputState(right=True), 0.1)
        d1 = (self.game.px - 4.5) ** 2 + (self.game.py - 4.5) ** 2
        self.game.px, self.game.py = 4.5, 4.5
        self.game.attributes["fitness"] = 6
        self.game.update(InputState(right=True), 0.1)
        d2 = (self.game.px - 4.5) ** 2 + (self.game.py - 4.5) ** 2
        self.assertGreater(d2, d1)

        # Guardado v5 conserva higiene, atributos y owned_upgrades
        self.game.stats["hygiene"] = 44
        self.game.attributes["intellect"] = 4
        self.game.flags["owned_upgrades"] = ["patineta", "poster_retro"]
        self.assertTrue(self.game.save_game(2))
        saved_json = json.loads(self.game.slot_path(2).read_text(encoding="utf-8"))
        self.assertEqual(saved_json["version"], 5)
        other = SlackerUGame(ROOT / "slacker_u" / "data", self.saves_dir, self.backend)
        self.assertTrue(other.load_game(2))
        self.assertEqual(other.stats["hygiene"], 44)
        self.assertEqual(other.attributes["intellect"], 4)
        self.assertTrue(other.has_upgrade("patineta"))
        self.assertTrue(other.has_upgrade("poster_retro"))

    def test_long_hallway_and_separate_bathroom_doors(self) -> None:
        self.game.reset_new_game()
        self.assertEqual(self.game.rooms["hallway"]["width"], 12)
        self.assertEqual(self.game.rooms["hallway"]["height"], 4)
        self.assertEqual(self.game.rooms["bathroom"]["width"], 6)
        self.assertEqual(self.game.rooms["bathroom"]["height"], 5)

        # dorm -> hallway
        self.game.px, self.game.py = 3.0, 5.0
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.room_id, "hallway")
        self.game.render()

        # hallway -> bathroom (puerta en medio: 6, 0)
        self.game.px, self.game.py = 6.0, 0.0
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.room_id, "bathroom")
        self.game.render()

        # Usar regadera y lavabo (+1 Carisma) en bathroom
        self.game.stats["hygiene"] = 10
        shower = next(f for f in self.game.rooms["bathroom"]["furniture"] if f["id"] == "bath_shower")
        self.game._interact_with("furniture", shower)
        self.assertGreaterEqual(self.game.stats["hygiene"], 75)
        self.game.mode = "play"
        sink = next(f for f in self.game.rooms["bathroom"]["furniture"] if f["id"] == "bath_sink")
        self.game._interact_with("furniture", sink)
        self.assertEqual(self.game.attributes["charisma"], 2)
        self.game.mode = "play"

        # bathroom -> hallway -> quad
        self.game.px, self.game.py = 3.0, 4.0
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.room_id, "hallway")
        self.game.px, self.game.py = 11.0, 2.0
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.room_id, "quad")

        # Viaje por Mapa General hacia Pasillo (0,1) y Baño Compartido (0,2)
        self.assertTrue(self.game.travel_to_map_area(0, 1))
        self.assertEqual(self.game.room_id, "hallway")
        self.assertTrue(self.game.travel_to_map_area(0, 2))
        self.assertEqual(self.game.room_id, "bathroom")

    def test_character_creator_virtual_keyboard_and_save_persistence(self) -> None:
        self.game._open_slots("new", "title")
        self.game.slots_cursor = 0
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "char_create")

        # Abrir teclado virtual en fila 0 (Nombre), limpiar y escribir "So"
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertTrue(self.game.cc_kb_open)
        self.game.render()
        # Ir a CLR (fila 3, col 9)
        self.game.cc_kb_row, self.game.cc_kb_col = 3, 9
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.cc_name_buf, "")
        # Escribir 'S' (1,8) y 'o' (1,4) y pulsar OK (3,8)
        self.game.cc_kb_row, self.game.cc_kb_col = 1, 8
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.game.cc_kb_row, self.game.cc_kb_col = 1, 4
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.game.cc_kb_row, self.game.cc_kb_col = 3, 8
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertFalse(self.game.cc_kb_open)
        self.assertEqual(self.game.player_name, "So")

        # Cambiar género, piel, peinado, color pelo, conjunto, chamarra, pantalón y accesorio
        for _ in range(1, 9):
            self.game.update(InputState(pressed={"DPAD_DOWN"}), 0.03)
            self.game.update(InputState(pressed={"DPAD_RIGHT"}), 0.03)
        self.assertEqual(self.game.player_gender, "mujer")
        self.assertEqual(self.game.player_skin_idx, 1)
        self.assertEqual(self.game.player_hair_color_idx, 1)
        self.assertEqual(self.game.player_outfit_idx, 1)
        # El conjunto 1 pone top=3, bottom=3, acc=0; al pulsar RIGHT pasan a 4, 4, 1
        self.assertEqual(self.game.player_top_color_idx, 4)
        self.assertEqual(self.game.player_bottom_color_idx, 4)
        self.assertEqual(self.game.player_accessory_idx, 1)

        # Activar preview caminando (X), avanzar dt, rotar vista con R1 y probar azar (Y)
        self.game.update(InputState(pressed={"X"}), 0.03)
        self.assertTrue(self.game.cc_walk_preview)
        self.game.update(InputState(), 0.15)
        old_f = self.game.cc_facing_idx
        self.game.update(InputState(pressed={"R1"}), 0.03)
        self.assertEqual(self.game.cc_facing_idx, (old_f + 1) % 8)
        self.game.render()
        self.game.update(InputState(pressed={"Y"}), 0.03)
        # Re-fijar look para aserciones deterministas de guardado
        self.game.player_gender = "mujer"
        self.game.player_outfit_idx = 1
        self.game.player_top_color_idx = 4
        self.game.player_bottom_color_idx = 4
        self.game.player_accessory_idx = 1
        self.game._apply_player_appearance("SE")

        # Confirmar inicio y verificar prólogo + persistencia en Ranura 1
        self.game.update(InputState(pressed={"DPAD_DOWN"}), 0.03)
        self.assertEqual(self.game.cc_cursor, 9)
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "message")
        self.assertIn("So", self.game.message_text)
        self.assertTrue(self.game.save_game(1))

        other = SlackerUGame(ROOT / "slacker_u" / "data", self.saves_dir, self.backend)
        self.assertTrue(other.load_game(1))
        self.assertEqual(other.player_name, "So")
        self.assertEqual(other.player_gender, "mujer")
        self.assertEqual(other.player_outfit_idx, 1)
        self.assertEqual(other.player_top_color_idx, 4)
        self.assertEqual(other.player_bottom_color_idx, 4)
        self.assertEqual(other.player_accessory_idx, 1)
        slots_info = other.list_slots()
        self.assertEqual(slots_info[0]["summary"]["player_name"], "So")

        # Retrocompatibilidad: save v5 sin top/bottom/accessory usa defaults del outfit
        save_p = other.slot_path(1)
        raw = json.loads(save_p.read_text(encoding="utf-8"))
        for k in ("top_color_idx", "bottom_color_idx", "accessory_idx"):
            raw["player_profile"].pop(k, None)
        save_p.write_text(json.dumps(raw), encoding="utf-8")
        legacy = SlackerUGame(ROOT / "slacker_u" / "data", self.saves_dir, self.backend)
        self.assertTrue(legacy.load_game(1))
        self.assertEqual(legacy.player_top_color_idx, 3)
        self.assertEqual(legacy.player_bottom_color_idx, 3)
        self.assertEqual(legacy.player_accessory_idx, 0)

    def test_dorm_wardrobe_outfit_switch_cancel_and_daily_charisma(self) -> None:
        self.game.reset_new_game()
        self.game.room_id = "dorm"
        wardrobe = next(f for f in self.game.rooms["dorm"]["furniture"] if f["id"] == "my_wardrobe")
        self.game.px, self.game.py = float(wardrobe["x"]) + 0.8, float(wardrobe["y"])
        nearest = self.game.find_nearest_interactable()
        self.assertIsNotNone(nearest)
        self.assertEqual(nearest[1]["id"], "my_wardrobe")

        # Abrir armario, cambiar conjunto, pasar a Detalles, cambiar todo y cancelar con B -> restaura todo
        orig_state = (
            self.game.player_outfit_idx,
            self.game.player_hair_style_idx,
            self.game.player_hair_color_idx,
            self.game.player_top_color_idx,
            self.game.player_bottom_color_idx,
            self.game.player_accessory_idx,
        )
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "wardrobe")
        self.assertEqual(self.game.wardrobe_tab, 0)
        self.game.update(InputState(pressed={"DPAD_DOWN"}), 0.03)
        self.game.update(InputState(pressed={"Y"}), 0.03)
        self.game.update(InputState(pressed={"X"}), 0.03)
        self.assertEqual(self.game.wardrobe_tab, 1)
        for _ in range(4):
            self.game.update(InputState(pressed={"DPAD_DOWN"}), 0.03)
            self.game.update(InputState(pressed={"DPAD_RIGHT"}), 0.03)
        self.game.render()
        self.game.update(InputState(pressed={"B"}), 0.03)
        self.assertEqual(self.game.mode, "play")
        self.assertEqual(
            (
                self.game.player_outfit_idx,
                self.game.player_hair_style_idx,
                self.game.player_hair_color_idx,
                self.game.player_top_color_idx,
                self.game.player_bottom_color_idx,
                self.game.player_accessory_idx,
            ),
            orig_state,
        )

        # Abrir de nuevo, confirmar look -> cambia y da +1 Carisma solo 1 vez/día
        self.assertEqual(self.game.attributes["charisma"], 1)
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.game.update(InputState(pressed={"DPAD_DOWN"}), 0.03)
        self.game.update(InputState(pressed={"DPAD_RIGHT"}), 0.03)
        for profile in ("pc", "tekko"):
            self.backend.input_profile = profile
            self.game.render()
        self.backend.input_profile = "tekko"
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "play")
        self.assertEqual(self.game.player_outfit_idx, (orig_state[0] + 1) % 6)
        self.assertEqual(self.game.attributes["charisma"], 2)

        # Segundo cambio mismo día no repite +1 Carisma
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.game.update(InputState(pressed={"DPAD_DOWN"}), 0.03)
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.attributes["charisma"], 2)

    def test_modular_protagonists_sprites_busts_minis_and_palette(self) -> None:
        from slacker_u.art_modular import (
            _load_pack,
            build_modular_bust,
            build_modular_character_sprites,
            build_modular_mini,
        )

        pack = _load_pack()
        valid_rgb = {(c[0], c[1], c[2]) for c in pack["palette"]}
        self.assertEqual(len(valid_rgb), 42)
        self.assertEqual(self.game._char_anchors["player"], (20, 68))

        for base in ("hombre_base", "mujer_base"):
            base_app = {
                "modular_base": base,
                "skin_idx": 0,
                "hair_style": "bob" if base == "mujer_base" else "messy",
                "hair_color_idx": 0,
                "top_color_idx": 0,
                "bottom_color_idx": 0,
                "accessory_idx": 0,
            }
            sprites = build_modular_character_sprites(base_app)
            self.assertEqual(set(sprites.keys()), set(DIRECTIONS_8))
            for d in DIRECTIONS_8:
                self.assertEqual(len(sprites[d]), 4)
                for surf in sprites[d]:
                    self.assertEqual((surf.w, surf.h), (40, 72))
                    # Validar paleta 42 en todos los pixeles opacos (excluyendo sombra semitransparente)
                    for i in range(0, len(surf.buf), 4):
                        a = surf.buf[i + 3]
                        if a == 255:
                            rgb = (surf.buf[i], surf.buf[i + 1], surf.buf[i + 2])
                            self.assertIn(rgb, valid_rgb, f"{base}/{d}: color fuera de paleta {rgb}")

            bust0 = build_modular_bust(base_app)
            self.assertEqual((bust0.w, bust0.h), (96, 112))
            mini0 = build_modular_mini(base_app)
            self.assertEqual((mini0.w, mini0.h), (12, 14))

            # Verificar que cambiar piel, cabello, peinado, top, bottom y accesorio altera pixeles
            mod_app = dict(
                base_app,
                skin_idx=3,
                hair_style="ponytail",
                hair_color_idx=4,
                top_color_idx=7,
                bottom_color_idx=4,
                accessory_idx=2,
            )
            sprites_m = build_modular_character_sprites(mod_app)
            self.assertNotEqual(bytes(sprites["SE"][0].buf), bytes(sprites_m["SE"][0].buf))
            self.assertNotEqual(bytes(bust0.buf), bytes(build_modular_bust(mod_app).buf))
            self.assertNotEqual(bytes(mini0.buf), bytes(build_modular_mini(mod_app).buf))

            # Verificar todos los peinados producen salida valida 40x72 y paleta 42
            for hs in ("messy", "bob", "spiky", "beanie", "ponytail", "hippie", "bun"):
                hs_s = build_modular_character_sprites(dict(base_app, hair_style=hs))["SE"][0]
                self.assertEqual((hs_s.w, hs_s.h), (40, 72))
                for i in range(0, len(hs_s.buf), 4):
                    if hs_s.buf[i + 3] == 255:
                        self.assertIn((hs_s.buf[i], hs_s.buf[i + 1], hs_s.buf[i + 2]), valid_rgb)

    def test_modular_variants_and_bruno_npc(self) -> None:
        from slacker_u.art_characters import build_character_portrait
        from slacker_u.art_modular import _load_pack, build_modular_character_sprites

        pack = _load_pack()
        valid_rgb = {(c[0], c[1], c[2]) for c in pack["palette"]}
        self.game._ensure_char_loaded("bruno")
        self.assertEqual(self.game._char_anchors["bruno"], (20, 68))

        bruno_app = self.game.npcs["bruno"]["appearance"]
        self.assertEqual(bruno_app.get("modular_base"), "hombre_base")
        sprites = build_modular_character_sprites(bruno_app)
        self.assertEqual(set(sprites.keys()), set(DIRECTIONS_8))
        for d in DIRECTIONS_8:
            self.assertEqual(len(sprites[d]), 4)
            for surf in sprites[d]:
                self.assertEqual((surf.w, surf.h), (40, 72))
                for i in range(0, len(surf.buf), 4):
                    if surf.buf[i + 3] == 255:
                        rgb = (surf.buf[i], surf.buf[i + 1], surf.buf[i + 2])
                        self.assertIn(rgb, valid_rgb, f"bruno/{d}: color fuera de paleta {rgb}")

        # Retrato de Bruno 56x56 distinto al de hombre_base default
        base_app = {
            "modular_base": "hombre_base",
            "skin_idx": 0,
            "hair_style": "messy",
            "hair_color_idx": 0,
            "top_color_idx": 0,
            "bottom_color_idx": 0,
            "accessory_idx": 0,
        }
        bruno_port = build_character_portrait(bruno_app)
        base_port = build_character_portrait(base_app)
        self.assertEqual((bruno_port.w, bruno_port.h), (64, 64))
        self.assertNotEqual(bytes(bruno_port.buf), bytes(base_port.buf))

        # Reutilizacion: variantes combinadas con distintos colores/pieles
        reuse_a = {
            "modular_base": "hombre_base",
            "skin_idx": 0,
            "hair_style": "hippie",
            "hair_color_idx": 2,
            "facial_hair": "goatee",
            "torso_style": "apron",
            "arm_style": "rolled",
            "bottom_style": "baggy",
            "shoe_style": "boots",
            "top_color_idx": 3,
            "bottom_color_idx": 1,
            "accessory_idx": 0,
        }
        reuse_b = dict(reuse_a, skin_idx=3, hair_color_idx=0, top_color_idx=5, bottom_color_idx=6)
        sa = build_modular_character_sprites(reuse_a)["SE"][0]
        sb = build_modular_character_sprites(reuse_b)["SE"][0]
        self.assertEqual((sa.w, sa.h), (40, 72))
        self.assertEqual((sb.w, sb.h), (40, 72))
        self.assertNotEqual(bytes(sa.buf), bytes(sb.buf))
        for surf in (sa, sb):
            for i in range(0, len(surf.buf), 4):
                if surf.buf[i + 3] == 255:
                    self.assertIn((surf.buf[i], surf.buf[i + 1], surf.buf[i + 2]), valid_rgb)

    def test_modular_maya_npc_and_female_variants(self) -> None:
        from slacker_u.art_characters import build_character_portrait
        from slacker_u.art_modular import (
            _load_pack,
            build_modular_bust,
            build_modular_character_sprites,
        )

        pack = _load_pack()
        valid_rgb = {(c[0], c[1], c[2]) for c in pack["palette"]}
        self.game._ensure_char_loaded("maya")
        self.assertEqual(self.game._char_anchors["maya"], (20, 68))

        maya_app = self.game.npcs["maya"]["appearance"]
        self.assertEqual(maya_app.get("modular_base"), "mujer_base")
        self.assertEqual(maya_app.get("bust_id"), "maya")
        self.assertEqual(maya_app.get("skin_idx"), 1)
        sprites = build_modular_character_sprites(maya_app)
        self.assertEqual(set(sprites.keys()), set(DIRECTIONS_8))
        for d in DIRECTIONS_8:
            self.assertEqual(len(sprites[d]), 4)
            for surf in sprites[d]:
                self.assertEqual((surf.w, surf.h), (40, 72))
                for i in range(0, len(surf.buf), 4):
                    if surf.buf[i + 3] == 255:
                        rgb = (surf.buf[i], surf.buf[i + 1], surf.buf[i + 2])
                        self.assertIn(rgb, valid_rgb, f"maya/{d}: color fuera de paleta {rgb}")

        base_app = {
            "modular_base": "mujer_base",
            "skin_idx": 0,
            "hair_style": "bob",
            "hair_color_idx": 0,
            "top_color_idx": 0,
            "bottom_color_idx": 0,
            "accessory_idx": 0,
        }
        maya_bust = build_modular_bust(maya_app)
        maya_port = build_character_portrait(maya_app)
        self.assertEqual((maya_bust.w, maya_bust.h), (96, 112))
        self.assertEqual((maya_port.w, maya_port.h), (64, 64))
        self.assertNotEqual(bytes(maya_bust.buf), bytes(build_modular_bust(base_app).buf))
        self.assertNotEqual(bytes(maya_port.buf), bytes(build_character_portrait(base_app).buf))

        # Reutilizacion: variantes femeninas con distintos colores/pieles
        reuse_a = {
            "modular_base": "mujer_base",
            "skin_idx": 0,
            "hair_style": "bun",
            "hair_color_idx": 3,
            "torso_style": "cardigan",
            "arm_style": "cardigan",
            "bottom_style": "slacks",
            "shoe_style": "loafers",
            "top_color_idx": 3,
            "bottom_color_idx": 1,
            "accessory_idx": 1,
        }
        reuse_b = dict(reuse_a, bottom_color_idx=5)
        spr_a = build_modular_character_sprites(reuse_a)["SE"][0]
        spr_b = build_modular_character_sprites(reuse_b)["SE"][0]
        self.assertNotEqual(bytes(spr_a.buf), bytes(spr_b.buf))
        # Base mujer_base sigue respondiendo a skin_idx
        skin_0 = build_modular_character_sprites(base_app)["SE"][0]
        skin_1 = build_modular_character_sprites(dict(base_app, skin_idx=1))["SE"][0]
        self.assertNotEqual(bytes(skin_0.buf), bytes(skin_1.buf))

    def test_modular_salgado_npc(self) -> None:
        from slacker_u.art_characters import build_character_portrait
        from slacker_u.art_modular import _load_pack, build_modular_character_sprites

        pack = _load_pack()
        valid_rgb = {(c[0], c[1], c[2]) for c in pack["palette"]}
        self.game._ensure_char_loaded("salgado")
        self.assertEqual(self.game._char_anchors["salgado"], (20, 68))

        sal_app = self.game.npcs["salgado"]["appearance"]
        self.assertEqual(sal_app.get("modular_base"), "hombre_base")
        sprites = build_modular_character_sprites(sal_app)
        self.assertEqual(set(sprites.keys()), set(DIRECTIONS_8))
        for d in ("SE", "SW", "NE", "NW"):
            self.assertEqual(len(sprites[d]), 4)
            for surf in sprites[d]:
                self.assertEqual((surf.w, surf.h), (40, 72))
                for i in range(0, len(surf.buf), 4):
                    if surf.buf[i + 3] == 255:
                        rgb = (surf.buf[i], surf.buf[i + 1], surf.buf[i + 2])
                        self.assertIn(rgb, valid_rgb, f"salgado/{d}: color fuera de paleta {rgb}")

        base_app = {
            "modular_base": "hombre_base",
            "skin_idx": 0,
            "hair_style": "messy",
            "hair_color_idx": 0,
            "top_color_idx": 0,
            "bottom_color_idx": 0,
            "accessory_idx": 0,
        }
        sal_port = build_character_portrait(sal_app)
        base_port = build_character_portrait(base_app)
        bruno_port = build_character_portrait(self.game.npcs["bruno"]["appearance"])
        self.assertEqual((sal_port.w, sal_port.h), (64, 64))
        self.assertNotEqual(bytes(sal_port.buf), bytes(base_port.buf))
        self.assertNotEqual(bytes(sal_port.buf), bytes(bruno_port.buf))

    def test_modular_leo_npc(self) -> None:
        from slacker_u.art_characters import build_character_portrait
        from slacker_u.art_modular import _load_pack, build_modular_bust, build_modular_character_sprites

        pack = _load_pack()
        valid_rgb = {(c[0], c[1], c[2]) for c in pack["palette"]}
        self.game._ensure_char_loaded("leo")
        self.assertEqual(self.game._char_anchors["leo"], (20, 68))

        leo_app = self.game.npcs["leo"]["appearance"]
        self.assertEqual(leo_app.get("modular_base"), "hombre_base")
        self.assertEqual(leo_app.get("bust_id"), "leo")
        self.assertEqual(leo_app.get("hair_style"), "beanie")
        self.assertEqual(leo_app.get("torso_style"), "hoodie")
        self.assertEqual(leo_app.get("arm_style"), "hoodie")
        self.assertEqual(leo_app.get("bottom_style"), "baggy")
        sprites = build_modular_character_sprites(leo_app)
        self.assertEqual(set(sprites.keys()), set(DIRECTIONS_8))
        for d in DIRECTIONS_8:
            self.assertEqual(len(sprites[d]), 4)
            for surf in sprites[d]:
                self.assertEqual((surf.w, surf.h), (40, 72))
                for i in range(0, len(surf.buf), 4):
                    if surf.buf[i + 3] == 255:
                        rgb = (surf.buf[i], surf.buf[i + 1], surf.buf[i + 2])
                        self.assertIn(rgb, valid_rgb, f"leo/{d}: color fuera de paleta {rgb}")

        base_app = {
            "modular_base": "hombre_base",
            "skin_idx": 0,
            "hair_style": "messy",
            "hair_color_idx": 0,
            "top_color_idx": 0,
            "bottom_color_idx": 0,
            "accessory_idx": 0,
        }
        leo_bust = build_modular_bust(leo_app)
        leo_port = build_character_portrait(leo_app)
        self.assertEqual((leo_bust.w, leo_bust.h), (96, 112))
        self.assertEqual((leo_port.w, leo_port.h), (64, 64))
        self.assertNotEqual(bytes(leo_bust.buf), bytes(build_modular_bust(base_app).buf))
        self.assertNotEqual(bytes(leo_port.buf), bytes(build_character_portrait(base_app).buf))
        self.assertNotEqual(bytes(leo_port.buf), bytes(build_character_portrait(self.game.npcs["bruno"]["appearance"]).buf))
        self.assertNotEqual(bytes(leo_port.buf), bytes(build_character_portrait(self.game.npcs["salgado"]["appearance"]).buf))

        # Reutilizacion: cambiar top_color_idx recolorea hoodie; cambiar hair_color_idx deja el beanie rojo intacto
        leo_alt_top = build_modular_character_sprites(dict(leo_app, top_color_idx=4))["SE"][0]
        leo_orig = sprites["SE"][0]
        self.assertNotEqual(bytes(leo_orig.buf), bytes(leo_alt_top.buf))
        leo_alt_hair = build_modular_character_sprites(dict(leo_app, hair_color_idx=2))["SE"][0]
        # El rojo base del beanie (#EC273F) debe conservar el mismo conteo exacto en la zona del gorro (y=2..10)
        red_rgb = (236, 39, 63)
        def count_beanie_red(s) -> int:
            return sum(
                1
                for y in range(2, 11)
                for x in range(40)
                if s.get_px(x, y)[:3] == red_rgb and s.get_px(x, y)[3] == 255
            )
        self.assertGreater(count_beanie_red(leo_orig), 20)
        self.assertEqual(count_beanie_red(leo_orig), count_beanie_red(leo_alt_hair))

    def test_modular_valeria_npc(self) -> None:
        from slacker_u.art_characters import build_character_portrait
        from slacker_u.art_modular import _load_pack, build_modular_bust, build_modular_character_sprites

        pack = _load_pack()
        valid_rgb = {(c[0], c[1], c[2]) for c in pack["palette"]}
        self.game._ensure_char_loaded("valeria")
        self.assertEqual(self.game._char_anchors["valeria"], (20, 68))

        val_app = self.game.npcs["valeria"]["appearance"]
        self.assertEqual(val_app.get("modular_base"), "mujer_base")
        self.assertEqual(val_app.get("bust_id"), "valeria")
        self.assertEqual(val_app.get("hair_style"), "ponytail")
        self.assertEqual(val_app.get("hair_color_idx"), 2)
        self.assertEqual(val_app.get("torso_style"), "pop_top")
        self.assertEqual(val_app.get("arm_style"), "short")
        self.assertEqual(val_app.get("top_color_idx"), 9)
        sprites = build_modular_character_sprites(val_app)
        self.assertEqual(set(sprites.keys()), set(DIRECTIONS_8))
        for d in DIRECTIONS_8:
            self.assertEqual(len(sprites[d]), 4)
            for surf in sprites[d]:
                self.assertEqual((surf.w, surf.h), (40, 72))
                for i in range(0, len(surf.buf), 4):
                    if surf.buf[i + 3] == 255:
                        rgb = (surf.buf[i], surf.buf[i + 1], surf.buf[i + 2])
                        self.assertIn(rgb, valid_rgb, f"valeria/{d}: color fuera de paleta {rgb}")

        # Piel rosada consistente: cero #DAB163 ni #CE9248 en brazos/piernas (y >= 24)
        ochre_rgb = {(218, 177, 99), (206, 146, 72)}
        val_se = sprites["SE"][0]
        for y in range(24, 72):
            for x in range(40):
                px = val_se.get_px(x, y)
                if px[3] == 255:
                    self.assertNotIn(px[:3], ochre_rgb, f"valeria SE: tono ocre prohibido en ({x},{y})")

        base_app = {
            "modular_base": "mujer_base",
            "skin_idx": 0,
            "hair_style": "bob",
            "hair_color_idx": 0,
            "top_color_idx": 0,
            "bottom_color_idx": 0,
            "accessory_idx": 0,
        }
        val_bust = build_modular_bust(val_app)
        val_port = build_character_portrait(val_app)
        self.assertEqual((val_bust.w, val_bust.h), (96, 112))
        self.assertEqual((val_port.w, val_port.h), (64, 64))
        self.assertNotEqual(bytes(val_bust.buf), bytes(build_modular_bust(base_app).buf))
        self.assertNotEqual(bytes(val_port.buf), bytes(build_character_portrait(base_app).buf))
        self.assertNotEqual(bytes(val_port.buf), bytes(build_character_portrait(self.game.npcs["maya"]["appearance"]).buf))

        # Reutilizacion: cambiar top_color_idx recolorea top; cambiar hair_color_idx preserva coletero dorado (#F3A833)
        val_alt_top = build_modular_character_sprites(dict(val_app, top_color_idx=3))["SE"][0]
        self.assertNotEqual(bytes(val_se.buf), bytes(val_alt_top.buf))
        val_alt_hair = build_modular_character_sprites(dict(val_app, hair_color_idx=1))["SE"][0]
        gold_rgb = (243, 168, 51)
        def count_scrunchie_gold(s) -> int:
            return sum(
                1
                for y in range(6, 12)
                for x in range(6, 15)
                if s.get_px(x, y)[:3] == gold_rgb and s.get_px(x, y)[3] == 255
            )
        self.assertGreaterEqual(count_scrunchie_gold(val_se), 1)
        self.assertEqual(count_scrunchie_gold(val_se), count_scrunchie_gold(val_alt_hair))

    def test_dorm_clutter_to_backpack_trash_bin_and_tekko_console(self) -> None:
        self.game.reset_new_game()
        self.game.room_id = "dorm"
        self.game.stats["energy"] = 90
        self.game.stats["mood"] = 50
        self.game.stats["hygiene"] = 85

        # Recoger latas (1x1), ropa (2x1) y caja (2x2) -> gastan energia y van a mochila 6x4
        for fid, iid in (("clutter_cans", "basura_latas"), ("clutter_clothes", "basura_ropa"), ("clutter_pizza_box", "basura_caja")):
            obj = next(f for f in self.game.rooms["dorm"]["furniture"] if f["id"] == fid)
            self.game.mode = "play"
            before_e = self.game.stats["energy"]
            self.game._interact_with("furniture", obj)
            self.assertEqual(self.game.count_item(iid), 1)
            self.assertLess(self.game.stats["energy"], before_e)
            self.assertFalse(self.game._is_furniture_active(obj))

        # No se puede usar basura directamente
        self.assertFalse(self.game.use_item("basura_latas"))
        self.assertEqual(self.game.backpack_used_cells(), 1 + 2 + 4)

        # Tirar todo en el bote de basura -> libera espacio y da bono dorm_clean (+1 Carisma)
        trash_bin = next(f for f in self.game.rooms["dorm"]["furniture"] if f["id"] == "my_trash_bin")
        self.game.mode = "play"
        self.game._interact_with("furniture", trash_bin)
        self.assertEqual(self.game.backpack_used_cells(), 0)
        self.assertTrue(self.game.flags["dorm_clean"])
        self.assertEqual(self.game.attributes["charisma"], 2)
        self.assertEqual(self.game.flags["trashed_clutter_count"], 3)

        # Consola TEKKO: sube animo y +1 Colmillo; mejora con cartucho_tekko
        tekko = next(f for f in self.game.rooms["dorm"]["furniture"] if f["id"] == "my_tekko")
        self.game.mode = "play"
        self.game.stats["mood"] = 40
        self.game._interact_with("furniture", tekko)
        self.assertEqual(self.game.stats["mood"], 56)
        self.assertEqual(self.game.attributes["streetwise"], 2)
        self.game.flags["owned_upgrades"].append("cartucho_tekko")
        self.game.mode = "play"
        self.game.stats["mood"] = 40
        self.game._interact_with("furniture", tekko)
        self.assertEqual(self.game.stats["mood"], 64)

    def test_dorm_sims_upgrades_and_gender_posters(self) -> None:
        self.game.reset_new_game()
        self.game.stats["money"] = 200
        for uid in ("lampara_lava", "espejo_led", "colchon_ortopedico", "pc_gamer"):
            self.assertTrue(self.game.buy_item(uid))
            self.assertTrue(self.game.has_upgrade(uid))

        # Estudio en escritorio mejora con PC Gamer (+3% tarea, -15 min)
        desk = next(f for f in self.game.rooms["dorm"]["furniture"] if f["id"] == "my_desk")
        self.game.stats["homework"] = 0
        self.game.stats["energy"] = 90
        self.game.stats["hunger"] = 90
        self.game.stats["mood"] = 90
        t0 = self.game.minutes
        self.game._interact_with("furniture", desk)
        self.assertEqual(self.game.stats["homework"], 12)
        self.assertEqual(self.game.minutes, t0 + 90)

        # Siesta mejora con colchon_ortopedico (+15 ENE) y lampara_lava (+2 ANI)
        bed = next(f for f in self.game.rooms["dorm"]["furniture"] if f["id"] == "my_bed")
        self.game.mode = "play"
        self.game.stats["energy"] = 20
        self.game.stats["mood"] = 40
        self.game._interact_with("furniture", bed)
        self.game.sleep_cursor = 0
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.stats["energy"], 20 + 42 + 15)
        self.assertEqual(self.game.stats["mood"], 40 + 10 + 4 + 2)

        # Cambiar género regenera dorm sin error
        self.game.player_gender = "mujer"
        self.game._apply_player_appearance()
        self.game.mode = "play"
        self.game.render()

    def test_salgado_schedule_and_automatic_events(self) -> None:
        self.game.reset_new_game()
        # Mañana: Salgado en Cafetería
        self.game.minutes = 10 * 60
        self.game._sync_npc_schedules()
        self.assertEqual(self.game.npcs["salgado"]["room"], "cafe")
        self.game.room_id = "cafe"
        self.game._interact_with("npc", self.game.npcs["salgado"])
        self.assertEqual(self.game.mode, "dialogue")
        self.assertIn("0%", self.game.dialogue_text)
        self.game.stats["homework"] = 60
        self.game.mode = "play"
        self.game._interact_with("npc", self.game.npcs["salgado"])
        self.assertIn("60%", self.game.dialogue_text)

        # Tarde: Salgado en Explanada
        self.game.minutes = 14 * 60 + 30
        self.game._sync_npc_schedules()
        self.assertEqual(self.game.npcs["salgado"]["room"], "quad")

        # Perrito el martes por la mañana en Explanada: NO salta al entrar; tiene colisión, animación e interacción
        self.game.mode = "play"
        self.game.day_index = 1
        self.game.minutes = 10 * 60
        self.game.room_id = "quad"
        self.assertTrue(self.game._is_tuesday_dog_visible())
        self.game._check_room_events()
        self.assertEqual(self.game.mode, "play")
        self.assertFalse(self.game.flags["event_tuesday_dog"])
        # Colisión AABB real del perrito
        self.assertFalse(self.game.can_walk_to(self.game.dog_x, self.game.dog_y))
        # Animación 4 frames SE/SW + volteo hacia el jugador
        self.game._ensure_dog_frames()
        self.assertEqual(len(self.game._dog_frames.get("SE", [])), 4)
        self.assertEqual(len(self.game._dog_frames.get("SW", [])), 4)
        self.game.px, self.game.py = self.game.dog_x - 0.65, self.game.dog_y
        self.game.update(InputState(), 0.25)
        self.assertEqual(self.game.dog_facing, "SW")
        # Interacción manual al acercarse y pulsar [A]
        target = self.game.find_nearest_interactable()
        self.assertIsNotNone(target)
        self.assertEqual(target[0], "dog")
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "event")
        self.assertEqual(self.game.event_stage, "choreo")
        self.assertIn("PERRITO", self.game.active_event["title"])
        self.game.render()
        # Avanzar choreo -> dialogue (2 líneas) -> choices -> reply -> play
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.event_stage, "dialogue")
        self.game.render()
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.event_stage, "dialogue")
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.event_stage, "choices")
        self.game.render()
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.event_stage, "reply")
        self.game.render()
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "play")
        self.assertTrue(self.game.flags["event_tuesday_dog"])
        # Segunda interacción tras el evento muestra saludo amistoso
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "message")
        self.assertIn("PERRITO", self.game.message_title)
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "play")

        # Evento circunstancial: Debate en Cafetería >= 12:00 requiere haber hablado con Maya y Valeria
        self.game.minutes = 12 * 60 + 30
        self.game.room_id = "cafe"
        self.game._check_room_events()
        self.assertEqual(self.game.mode, "play")
        self.game.flags["talked_npcs"] = ["maya", "valeria"]
        self.game._check_room_events()
        self.assertEqual(self.game.mode, "event")
        self.assertEqual(self.game.event_stage, "choreo")
        self.assertIn("DEBATE", self.game.active_event["title"])

    def test_tribe_tiers_carryover_and_cap2_teaser(self) -> None:
        self.game.reset_new_game()
        self.assertEqual(self.game.get_tribe_tier("Nerds"), ("Conocido", 0))
        self.game.tribe_rep["Nerds"] = 40
        self.assertEqual(self.game.get_tribe_tier("Nerds"), ("Compa", 1))
        self.game.tribe_rep["Slackers"] = 75
        self.assertEqual(self.game.get_tribe_tier("Slackers"), ("Honorario", 2))

        # Bono pasivo Nerds Compa (+1 TAR al estudiar)
        self.game.stats["homework"] = 0
        self.game.stats["energy"] = 90
        self.game.stats["hunger"] = 90
        self.game.stats["mood"] = 90
        self.game.apply_effects({"homework": 10, "time": 20}, is_study=True)
        self.assertEqual(self.game.stats["homework"], 11)

        # Cierre heredable sigue SIEMPRE el último final obtenido
        self.game._trigger_ending("ruta1_milagro")
        self.assertEqual(self.game.chapter_progress["cap1_last_ending"], "ruta1_milagro")
        self.game._trigger_ending("ruta4_slacker")
        self.assertEqual(self.game.chapter_progress["cap1_last_ending"], "ruta4_slacker")
        self.assertEqual(self.game.chapter_progress["cap1_carryover"]["last_ending"], "ruta4_slacker")
        self._advance_closing_cinematic_to_ending()

        # Pantalla Adelanto Cap. 2 con Y
        self.game.render()
        self.game.update(InputState(pressed={"Y"}), 0.03)
        self.assertTrue(self.game.ending_show_teaser)
        self.game.render()

        # Persistencia en ranura
        other = SlackerUGame(ROOT / "slacker_u" / "data", self.saves_dir, self.backend)
        self.assertTrue(other.load_game(1))
        self.assertEqual(other.chapter_progress["cap1_last_ending"], "ruta4_slacker")

    def test_wardrobe_catalog_and_dynamic_accessory_rendering(self) -> None:
        from slacker_u import art_modular

        cat = art_modular.get_wardrobe_catalog()
        self.assertIsInstance(cat, dict)
        self.assertIn("components", cat)
        comps = cat["components"]
        self.assertIn("hombre_base:acc:glasses", comps)
        self.assertIn("hombre_base:torso:hoodie", comps)
        self.assertIn("mujer_base:torso:cardigan", comps)

        player_h_acc = art_modular.list_player_components("hombre_base", "acc")
        self.assertTrue(any(c["slug"] == "glasses" for c in player_h_acc))
        # El saco tweed de Salgado no debe aparecer como habilitado para el jugador
        player_h_torso = art_modular.list_player_components("hombre_base", "torso")
        self.assertFalse(any(c["slug"] == "tweed" for c in player_h_torso))

        base_app = {
            "modular_base": "hombre_base",
            "skin_idx": 0,
            "hair_style": "beanie",
            "hair_color_idx": 0,
            "top_color_idx": 0,
            "bottom_color_idx": 0,
            "accessory_id": "none",
            "accessory_idx": 0,
        }
        acc_app = dict(base_app, accessory_id="glasses")
        sp_none = art_modular.build_modular_character_sprites(base_app)
        sp_glasses = art_modular.build_modular_character_sprites(acc_app)
        self.assertNotEqual(bytes(sp_none["SE"][0].buf), bytes(sp_glasses["SE"][0].buf))

        # Verificar que variantes modulares de ropa y calzado funcionan en ambas bases
        for b, hs, ts, arms, bs, ss in (
            ("hombre_base", "beanie", "hoodie", "hoodie", "baggy", "boots"),
            ("mujer_base", "bun", "cardigan", "cardigan", "slacks", "loafers"),
        ):
            app_v = {
                "modular_base": b,
                "skin_idx": 1,
                "hair_style": hs,
                "hair_color_idx": 2,
                "torso_style": ts,
                "arm_style": arms,
                "bottom_style": bs,
                "shoe_style": ss,
                "top_color_idx": 3,
                "bottom_color_idx": 3,
                "accessory_id": "glasses",
            }
            spr = art_modular.build_modular_character_sprites(app_v)
            self.assertEqual(set(spr.keys()), {"N", "NE", "E", "SE", "S", "SW", "W", "NW"})
            self.assertEqual(len(spr["SE"]), 4)

    def test_mujer_base_waist_separation_and_slacks_combo(self) -> None:
        from slacker_u import art_modular

        pack = art_modular._load_pack()
        modules = pack["modules"]
        for rel in (
            "mujer_base/se/se_waist.png",
            "mujer_base/ne/ne_waist.png",
            "mujer_base/variants/leg_slacks/se/se_waist.png",
            "mujer_base/variants/leg_slacks/ne/ne_waist.png",
        ):
            self.assertIn(rel, modules)

        self.assertEqual(
            art_modular._resolve_variant_rel(
                "mujer_base/se/se_waist.png", "waist", "mujer_base", "se", "default", "default", "slacks", "default"
            ),
            "mujer_base/variants/leg_slacks/se/se_waist.png",
        )

        # default + slacks y pop_top + slacks no deben mostrar el vuelo lateral de la falda (x=28..29, y=45..46)
        # y deben coincidir en forma de piernas/pantalon con cardigan + slacks en y=42..47
        ref_card_slacks = art_modular.build_modular_character_sprites({
            "modular_base": "mujer_base",
            "torso_style": "cardigan",
            "arm_style": "cardigan",
            "bottom_style": "slacks",
        })["SE"][0]
        for torso_style in ("default", "pop_top"):
            sp_slacks = art_modular.build_modular_character_sprites({
                "modular_base": "mujer_base",
                "torso_style": torso_style,
                "bottom_style": "slacks",
            })["SE"][0]
            for x, y in ((28, 45), (29, 45), (28, 46)):
                self.assertEqual(sp_slacks.get_px(x, y)[3], 0, f"{torso_style}+slacks alpha!=0 at ({x},{y})")
            for y in range(42, 48):
                for x in range(40):
                    self.assertEqual(
                        sp_slacks.get_px(x, y)[3] > 0,
                        ref_card_slacks.get_px(x, y)[3] > 0,
                        f"{torso_style}+slacks silhouette mismatch at ({x},{y})",
                    )

        # cardigan + falda y cardigan + slacks (Maya) no deben tener huecos en el centro de la cintura (y=35..45)
        for bottom_style in ("default", "slacks"):
            for d in ("SE", "NE"):
                sp = art_modular.build_modular_character_sprites({
                    "modular_base": "mujer_base",
                    "torso_style": "cardigan",
                    "arm_style": "cardigan",
                    "bottom_style": bottom_style,
                })[d][0]
                for y in range(35, 46):
                    for x in range(18, 23):
                        self.assertEqual(
                            sp.get_px(x, y)[3], 255, f"cardigan+{bottom_style} {d} gap at ({x},{y})"
                        )

    def test_dorm_remastered_furniture_pack_and_rendering(self) -> None:
        from slacker_u import art_modular, art_world

        expected = {
            "bed": (104, 88, 52, 62),
            "desk": (92, 84, 46, 60),
            "fridge": (64, 78, 32, 58),
            "wardrobe": (74, 102, 37, 78),
            "plant": (48, 64, 24, 48),
            "trash_bin": (58, 70, 29, 52),
            "tekko_console": (76, 86, 38, 62),
            "clutter_cans": (56, 46, 28, 30),
            "clutter_clothes": (58, 46, 29, 30),
            "clutter_box": (60, 48, 30, 32),
            "poster_hombre_north": (32, 64, 16, 62),
            "poster_hombre_west": (32, 64, 16, 62),
            "poster_mujer_north": (32, 64, 16, 62),
            "poster_mujer_west": (32, 64, 16, 62),
            "poster_retro": (36, 64, 18, 62),
        }
        pack = art_modular._load_pack()
        furn_pack = pack.get("furniture", {})
        for kind, (ew, eh, eax, eay) in expected.items():
            self.assertIn(kind, furn_pack, f"Falta mueble '{kind}' en modular_chars.json")
            custom = art_modular.build_modular_furniture_sprite(kind)
            self.assertIsNotNone(custom, f"build_modular_furniture_sprite('{kind}') devolvio None")
            surf, ax, ay = custom
            self.assertEqual((surf.w, surf.h, ax, ay), (ew, eh, eax, eay), f"Dimensiones/ancla inesperadas en {kind}")
            self.assertTrue(any(surf.buf[i] > 0 for i in range(3, len(surf.buf), 4)), f"Sprite vacio: {kind}")
            w_surf, w_ax, w_ay = art_world.build_furniture_sprite(kind)
            self.assertEqual((w_surf.w, w_surf.h, w_ax, w_ay), (ew, eh, eax, eay))

        # Clutter debe renderizar sombra suave debajo (alpha intermedio)
        for ckind in ("clutter_cans", "clutter_clothes", "clutter_box"):
            csurf, _ax, _ay = art_modular.build_modular_furniture_sprite(ckind)
            alphas = set(csurf.buf[3::4])
            self.assertTrue(any(0 < a < 255 for a in alphas), f"Falta sombra suave en {ckind}")

        # Render completo de dorm con los 10 muebles remasterizados sin errores
        self.game.reset_new_game()
        self.game.room_id = "dorm"
        self.game.mode = "play"
        self.game.render()

    def test_cap1_remastered_campus_furniture_and_dog(self) -> None:
        from slacker_u import art_modular, art_world

        expected = {
            "board": (72, 86, 36, 66),
            "shower": (78, 106, 39, 82),
            "sink": (74, 96, 37, 72),
            "tree": (84, 112, 42, 92),
            "bench": (92, 66, 46, 46),
            "bookshelf": (92, 108, 46, 84),
            "shop_counter": (112, 96, 56, 70),
            "coffee_counter": (112, 92, 56, 66),
            "vending": (76, 102, 38, 80),
            "cafe_table": (88, 82, 44, 58),
            "couch": (104, 82, 52, 58),
            "dog": (60, 58, 30, 44),
            "storage_locker": (68, 100, 34, 76),
            "hall_lockers": (96, 100, 48, 76),
            "toilet": (64, 82, 32, 60),
            "towel_rack": (52, 72, 26, 52),
            "bench_se": (92, 66, 46, 46),
            "lamp_post": (52, 108, 26, 88),
            "bush": (62, 58, 31, 42),
            "study_table": (98, 86, 49, 62),
            "book_cart": (72, 80, 36, 58),
            "arcade_cabinet": (72, 108, 36, 84),
            "thrift_table": (88, 78, 44, 54),
            "couch_se": (104, 82, 52, 58),
            "menu_aframe": (56, 72, 28, 54),
        }
        pack = art_modular._load_pack()
        furn_pack = pack.get("furniture", {})
        for kind, (ew, eh, eax, eay) in expected.items():
            self.assertIn(kind, furn_pack, f"Falta '{kind}' en modular_chars.json")
            custom = art_modular.build_modular_furniture_sprite(kind)
            self.assertIsNotNone(custom)
            surf, ax, ay = custom
            self.assertEqual((surf.w, surf.h, ax, ay), (ew, eh, eax, eay), f"Dimensiones inesperadas en {kind}")
            self.assertTrue(any(surf.buf[i] > 0 for i in range(3, len(surf.buf), 4)))
            w_surf, w_ax, w_ay = art_world.build_furniture_sprite(kind)
            self.assertEqual((w_surf.w, w_surf.h, w_ax, w_ay), (ew, eh, eax, eay))

        for skind in ("tree", "lamp_post", "bush", "menu_aframe", "dog"):
            ssurf, _ax, _ay = art_modular.build_modular_furniture_sprite(skind)
            alphas = set(ssurf.buf[3::4])
            self.assertTrue(any(0 < a < 255 for a in alphas), f"Falta sombra suave en {skind}")

        # Renderizar las 6 salas del campus (incluyendo perrito del martes en quad)
        self.game.reset_new_game()
        self.game.mode = "play"
        for rid in ("hallway", "bathroom", "quad", "library", "baratijas", "cafe"):
            self.game.room_id = rid
            self.game.render()

    def test_furniture_flip_x_aabb_and_anchor(self) -> None:
        """flip_x en muebles debe intercambiar huella (fw, fd) y reflejar el ancla horizontal."""
        f_norm = {"id": "t_bed", "kind": "bed", "x": 2.0, "y": 2.0}
        f_flip = {"id": "t_bed", "kind": "bed", "x": 2.0, "y": 2.0, "flip_x": True}
        b_norm = self.game._furniture_aabb(f_norm)
        b_flip = self.game._furniture_aabb(f_flip)
        self.assertAlmostEqual(b_norm[2] - b_norm[0], b_flip[3] - b_flip[1], places=4)
        self.assertAlmostEqual(b_norm[3] - b_norm[1], b_flip[2] - b_flip[0], places=4)

        tex_n, ax_n, ay_n = self.game._get_furniture_tex("bed", False)
        tex_f, ax_f, ay_f = self.game._get_furniture_tex("bed", True)
        self.assertEqual(ay_n, ay_f)
        w_n, _h_n = self.game._tex_size(tex_n)
        self.assertEqual(ax_f, w_n - 1 - ax_n)
        self.assertIsNot(tex_n, tex_f)

    def test_community_bathroom_sequence_no_overlap(self) -> None:
        """El baño comunitario debe tener inodoros y lavabos en secuencia sin solapes AABB."""
        furns = self.game.rooms["bathroom"]["furniture"]
        toilets = [f for f in furns if f["kind"] == "toilet"]
        sinks = [f for f in furns if f["kind"] == "sink"]
        self.assertGreaterEqual(len(toilets), 3)
        self.assertGreaterEqual(len(sinks), 2)
        for i in range(len(furns)):
            bi = self.game._furniture_aabb(furns[i])
            for j in range(i + 1, len(furns)):
                bj = self.game._furniture_aabb(furns[j])
                self.assertFalse(
                    self.game._aabb_overlap(bi, bj),
                    f"Solape en bathroom entre {furns[i]['id']} y {furns[j]['id']}",
                )

    def test_talked_npcs_persistence_and_event_conditions_evaluator(self) -> None:
        """Registra talked_npcs al hablar, persiste en save/load y evalúa condiciones genéricas Cap. 2+."""
        self.game.reset_new_game()
        self.assertEqual(self.game.flags["talked_npcs"], [])

        # Hablar con Maya y Valeria los registra en talked_npcs sin duplicados
        self.game._interact_with("npc", self.game.npcs["maya"])
        self.game.mode = "play"
        self.game._interact_with("npc", self.game.npcs["maya"])
        self.game.mode = "play"
        self.game._interact_with("npc", self.game.npcs["valeria"])
        self.game.mode = "play"
        self.assertEqual(self.game.flags["talked_npcs"], ["maya", "valeria"])

        # Persistencia save/load en ranura 1
        self.assertTrue(self.game.save_game(1))
        self.game.reset_new_game()
        self.assertEqual(self.game.flags["talked_npcs"], [])
        self.assertTrue(self.game.load_game(1))
        self.assertEqual(self.game.flags["talked_npcs"], ["maya", "valeria"])

        # Evaluador genérico _event_conditions_met
        self.game.room_id = "cafe"
        self.game.day_index = 2
        self.game.minutes = 13 * 60 + 15
        self.game.npc_affinity["maya"] = 35
        self.game.tribe_rep["Nerds"] = 45
        self.assertTrue(
            self.game._event_conditions_met(
                {
                    "room": "cafe",
                    "day": 2,
                    "min_day": 1,
                    "max_day": 3,
                    "min_minutes": 12 * 60,
                    "max_minutes": 15 * 60,
                    "talked_npcs": ["maya", "valeria"],
                    "min_npc_affinity": {"maya": 30},
                    "min_tribe_rep": {"Nerds": 40},
                    "forbidden_flags": ["event_cafe_clash"],
                }
            )
        )
        # Fallo por afinidad insuficiente
        self.assertFalse(self.game._event_conditions_met({"min_npc_affinity": {"maya": 50}}))
        # Fallo por reputación de tribu insuficiente
        self.assertFalse(self.game._event_conditions_met({"min_tribe_rep": {"Nerds": 60}}))
        # Fallo por NPC no conversado
        self.assertFalse(self.game._event_conditions_met({"talked_npcs": ["maya", "bruno"]}))
        # Fallo por sala y horario
        self.assertFalse(self.game._event_conditions_met({"room": "quad"}))
        self.assertFalse(self.game._event_conditions_met({"min_minutes": 14 * 60}))
        self.assertFalse(self.game._event_conditions_met({"max_minutes": 13 * 60}))

    def test_cinematic_full_flow_cafe_clash_and_dog_event(self) -> None:
        """Cinemáticas completas choreo -> dialogue -> choices -> reply -> play con reloj pausado y restore."""
        self.game.reset_new_game()
        # --- Evento 1: event_cafe_clash ---
        maya_orig = (self.game.npcs["maya"]["room"], self.game.npcs["maya"]["x"], self.game.npcs["maya"]["y"])
        val_orig = (self.game.npcs["valeria"]["room"], self.game.npcs["valeria"]["x"], self.game.npcs["valeria"]["y"])
        self.game.room_id = "cafe"
        self.game.px, self.game.py = 1.2, 4.0
        self.game.minutes = 12 * 60 + 20
        self.game.flags["talked_npcs"] = ["maya", "valeria"]
        self.game._check_room_events()
        self.assertEqual(self.game.mode, "event")
        self.assertEqual(self.game.event_stage, "choreo")
        self.assertEqual(self.game.npcs["maya"]["room"], "cafe")
        self.assertEqual(self.game.npcs["valeria"]["room"], "cafe")
        self.assertIsNotNone(self.game.camera_focus_target)
        self.assertTrue(self.game.event_emotes)

        # Avanzar choreo con dt y verificar animación de caminata de NPC y reloj pausado
        mins_before = self.game.minutes
        self.game.update(InputState(), 0.20)
        self.assertEqual(self.game.minutes, mins_before)
        self.assertIn("maya", self.game.npc_walk_frames)
        self.game.render()

        # Terminar choreo por tiempo -> dialogue
        for _ in range(10):
            if self.game.event_stage != "choreo":
                break
            self.game.update(InputState(), 0.1)
        self.assertEqual(self.game.event_stage, "dialogue")
        self.assertEqual(self.game.minutes, mins_before)
        self.game.render()

        # Recorrer las 3 líneas de diálogo con [A] -> choices
        for _ in range(3):
            self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.event_stage, "choices")
        self.game.render()

        # Elegir opción 0 (Maya) -> reply con popups y efectos
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.event_stage, "reply")
        self.assertGreater(self.game.tribe_rep["Nerds"], 0)
        self.game.render()

        # Cerrar cinemática -> play y actores restaurados
        self.game.update(InputState(pressed={"A"}), 0.03)
        self.assertEqual(self.game.mode, "play")
        self.assertIsNone(self.game.active_event)
        self.assertIsNone(self.game.camera_focus_target)
        self.assertEqual(self.game.npcs["maya"]["room"], maya_orig[0])
        self.assertAlmostEqual(self.game.npcs["maya"]["x"], maya_orig[1], places=2)
        self.assertAlmostEqual(self.game.npcs["valeria"]["x"], val_orig[1], places=2)

    def test_barks_spacing_and_auto_hide_near_npc_or_event(self) -> None:
        """Barks espaciados 7-9 s, máximo 1 activo, ocultos al acercarse a NPC o en modo event."""
        self.game.reset_new_game()
        self.game.room_id = "cafe"
        # Posición lejos de NPCs
        self.game.px, self.game.py = 3.0, 4.0
        self.game.mode = "play"
        self.game.bark_timer = 0.05
        self.game.active_bark_npc = None
        self.game.active_bark_ttl = 0.0

        self.game.update(InputState(), 0.06)
        self.assertIsNotNone(self.game.active_bark_npc)
        self.assertGreaterEqual(self.game.bark_timer, 7.0)
        self.assertLessEqual(self.game.bark_timer, 9.0)
        self.game.render()

        # Acercarse a Valeria (lista para hablar) oculta el bark automáticamente
        val = self.game.npcs["valeria"]
        self.game.px, self.game.py = float(val["x"]) - 0.6, float(val["y"])
        self.game.update(InputState(), 0.05)
        self.assertIsNone(self.game.active_bark_npc)
        self.assertEqual(self.game.active_bark_ttl, 0.0)

        # No dispara nuevos barks mientras está junto al NPC
        self.game.bark_timer = 0.01
        self.game.update(InputState(), 0.05)
        self.assertIsNone(self.game.active_bark_npc)

        # En modo event tampoco hay barks activos
        self.game.px, self.game.py = 3.0, 4.0
        self.game.bark_timer = 0.01
        self.game.update(InputState(), 0.05)
        self.assertIsNotNone(self.game.active_bark_npc)
        self.game.mode = "event"
        self.game.update(InputState(), 0.05)
        self.assertIsNone(self.game.active_bark_npc)

    def _advance_closing_cinematic_to_ending(self, max_steps: int = 30) -> None:
        steps = 0
        while self.game.mode == "event" and steps < max_steps:
            self.game.update(InputState(pressed={"A"}), 0.05)
            steps += 1
        self.assertEqual(self.game.mode, "ending", f"La cinemática de cierre no llegó a 'ending' en {max_steps} pasos")

    def test_cap1_closing_cinematic_all_five_endings_and_transition(self) -> None:
        """Bloque 2: Los 5 finales pasan por la escena en Cafetería con Salgado+compañeros y veredictos únicos."""
        expected_ids = (
            "ruta1_milagro",
            "ruta2_nerd",
            "ruta3_espresso",
            "ruta4_slacker",
            "final5_reprobado",
        )
        verdict_signatures: dict[str, tuple[str, ...]] = {}

        for eid in expected_ids:
            self.game.reset_new_game(preserve_slot_endings=False)
            self.game.player_name = "Alex"
            self.game.room_id = "dorm"
            self.game.minutes = 15 * 60
            self.game._trigger_ending(eid)

            # Entra en modo event en la Cafetería con el reparto completo del Cap. 1
            self.assertEqual(self.game.mode, "event")
            self.assertEqual(self.game.room_id, "cafe")
            self.assertIsNotNone(self.game.active_event)
            self.assertTrue(self.game.active_event.get("transition_to_ending"))
            self.assertEqual(self.game.event_stage, "choreo")
            for nid in ("salgado", "leo", "maya", "bruno", "valeria"):
                self.assertEqual(
                    self.game.npcs[nid]["room"],
                    "cafe",
                    f"{nid} debe estar en cafe durante la escena de cierre ({eid})",
                )

            # El reloj permanece pausado durante la cinemática de cierre
            mins_before = self.game.minutes
            self.game.advance_time(120)
            self.assertEqual(self.game.minutes, mins_before)
            self.assertEqual(self.game.mode, "event")

            lines = self.game.active_event.get("dialogue_lines", [])
            self.assertGreaterEqual(len(lines), 8)
            verdict_texts = tuple(str(ln["text"]) for ln in lines[5:])
            self.assertTrue(any("Alex" in t for t in verdict_texts), f"El veredicto de {eid} debe incluir player_name")
            verdict_signatures[eid] = verdict_texts

            # Renderiza en choreo, diálogo intermedio y última línea antes de transicionar
            self.game.render()
            while self.game.mode == "event" and self.game.event_stage == "choreo":
                self.game.update(InputState(pressed={"A"}), 0.05)
            self.assertEqual(self.game.event_stage, "dialogue")
            self.game.render()

            # Avanzar hasta completar y comprobar transición limpia a mode == "ending"
            self._advance_closing_cinematic_to_ending()
            self.assertEqual(self.game.mode, "ending")
            self.assertIsNone(self.game.active_event)
            self.assertEqual(self.game.current_ending["id"], eid)
            self.assertIn(eid, self.game.slot_endings_unlocked)
            self.game.render()

        # Verificar que cada final tiene líneas de veredicto distintas (sin duplicados entre finales)
        self.assertEqual(len(set(verdict_signatures.values())), len(expected_ids))

    def test_cu_illustrated_world_map_assets_and_render(self) -> None:
        from slacker_u.constants import PHONE_TABS, WORLD_MAP_ZONES
        from slacker_u.pixel_art import (
            WORLD_MAP_BUILDING_IDS,
            build_world_map_bg,
            build_world_map_building,
        )

        # Fondo 330x274 opaco
        bg = build_world_map_bg(330, 274)
        self.assertEqual((bg.w, bg.h), (330, 274))
        self.assertEqual(bg.get_px(165, 132)[3], 255)

        # 5 edificios en variantes normal y locked (carga bajo demanda al abrir mapa)
        self.game._ensure_world_map_assets()
        self.assertEqual(len(WORLD_MAP_BUILDING_IDS), 5)
        for zid in WORLD_MAP_BUILDING_IDS:
            s_norm = build_world_map_building(zid, locked=False)
            s_lock = build_world_map_building(zid, locked=True)
            self.assertEqual((s_norm.w, s_norm.h), (s_lock.w, s_lock.h))
            self.assertGreater(s_norm.w, 40)
            self.assertGreater(s_norm.h, 40)
            self.assertNotEqual(bytes(s_norm.buf), bytes(s_lock.buf))
            self.assertIn((zid, False), self.game._world_map_bldg_cache)
            self.assertIn((zid, True), self.game._world_map_bldg_cache)

        # Renderizar las 5 zonas en el telefono sin error
        self.game.mode = "phone"
        self.game.phone_tab = PHONE_TABS.index("map")
        for zi in range(len(WORLD_MAP_ZONES)):
            self.game.map_zone_idx = zi
            self.game.map_area_idx = 0
            self.game.render()

    def test_validate_game_data_passes_and_detects_broken_refs(self) -> None:
        from slacker_u.data_validation import validate_game_data

        self.assertEqual(
            validate_game_data(self.game.rooms_cfg, self.game.npcs_cfg, self.game.items_cfg),
            [],
        )
        bad_rooms = json.loads(json.dumps(self.game.rooms_cfg))
        bad_rooms["rooms"]["dorm"]["doors"][0]["target_room"] = "sala_fantasma"
        errs = validate_game_data(bad_rooms, self.game.npcs_cfg, self.game.items_cfg)
        self.assertTrue(any("sala_fantasma" in e for e in errs))

    def test_save_migration_v1_and_rejects_future_version(self) -> None:
        # Payload v1 legacy con 'grades' en vez de 'homework' y sin fridge_inventory
        slot_path = self.game.slot_path(2)
        slot_path.parent.mkdir(parents=True, exist_ok=True)
        legacy_v1 = {
            "version": 1,
            "room_id": "dorm",
            "px": 3.0,
            "py": 3.0,
            "stats": {"energy": 70, "hunger": 60, "mood": 65, "hygiene": 80, "grades": 45, "money": 30},
            "flags": {"stock_uses": {"my_fridge": 1}, "npc_talked_days": {"0:maya": True}},
        }
        slot_path.write_text(json.dumps(legacy_v1), encoding="utf-8")
        self.assertTrue(self.game.load_game(2))
        self.assertEqual(self.game.stats["homework"], 45)
        self.assertEqual(self.game.fridge_inventory.get("pizza_fria"), 2)
        self.assertIn("maya", self.game.flags["talked_npcs"])

        # Payload de version futura (> SAVE_SCHEMA_VERSION) debe rechazarse
        future_payload = {"version": 99, "room_id": "dorm"}
        slot_path.write_text(json.dumps(future_payload), encoding="utf-8")
        self.assertFalse(self.game.load_game(2))

    def test_room_cache_lru_evicts_and_destroys_old_textures(self) -> None:
        destroyed: list[object] = []
        orig_destroy = self.game.backend.destroy_texture
        self.game.backend.destroy_texture = lambda h: destroyed.append(h)  # type: ignore[method-assign]
        try:
            self.game._room_cache_max = 2
            room_ids = list(self.game.rooms.keys())[:4]
            for rid in room_ids:
                self.game._get_room_visual(rid)
            self.assertLessEqual(len(self.game._room_cache), 2)
            self.assertGreaterEqual(len(destroyed), 2)
        finally:
            self.game.backend.destroy_texture = orig_destroy  # type: ignore[method-assign]

    def test_tekko_sdl2_short_press_menu_autorepeat_and_static_render(self) -> None:
        from slacker_u.backends import BTN_A, BTN_DOWN, SDL_JOYBUTTONDOWN

        # 1) TekkoSDL2Backend.poll_input captura pulsaciones cortas via SDL_JOYBUTTONDOWN
        #    aunque SDL_JoystickGetButton ya reporte 0 al consultar el estado instantaneo.
        events = [(SDL_JOYBUTTONDOWN, BTN_A), (SDL_JOYBUTTONDOWN, BTN_DOWN)]

        class _FakeSDL:
            def SDL_PollEvent(self, ev_ptr) -> int:
                if not events:
                    return 0
                etype, btn = events.pop(0)
                ev = ev_ptr._obj
                ev.type = etype
                ev.jbutton.button = btn
                return 1

            def SDL_JoystickUpdate(self) -> None:
                return None

            def SDL_JoystickGetButton(self, joy, idx) -> int:
                return 0

            def SDL_JoystickGetAxis(self, joy, idx) -> int:
                return 0

        fake_backend = TekkoSDL2Backend.__new__(TekkoSDL2Backend)
        fake_backend.sdl = _FakeSDL()
        fake_backend.joystick = 1
        fake_backend._prev_buttons = {}
        inp = fake_backend.poll_input()
        self.assertIn("A", inp.pressed)
        self.assertIn("DPAD_DOWN", inp.pressed)
        self.assertTrue(inp.down)
        # Siguiente frame sin eventos -> limpio
        inp2 = fake_backend.poll_input()
        self.assertEqual(inp2.pressed, set())
        self.assertFalse(inp2.down)

        # 2) Auto-repeat suave en menus (titulo y telefono)
        self.game.mode = "title"
        self.game.title_cursor = 0
        # Primer flanco: avanza 1
        self.game.update(InputState(down=True, pressed={"DPAD_DOWN"}), 0.03)
        self.assertEqual(self.game.title_cursor, 1)
        # Mantener < 0.35s: no repite todavia
        for _ in range(3):
            self.game.update(InputState(down=True), 0.1)
        self.assertEqual(self.game.title_cursor, 1)
        # Pasar 0.35s: dispara primer repeat
        self.game.update(InputState(down=True), 0.08)
        self.assertEqual(self.game.title_cursor, 2)
        # Pasar 0.11s mas: dispara segundo repeat (wrap a 0 en 3 opciones sin save)
        self.game.update(InputState(down=True), 0.1)
        self.game.update(InputState(down=True), 0.03)
        self.assertEqual(self.game.title_cursor, 0)
        # Soltar resetea el timer
        self.game.update(InputState(), 0.03)
        self.assertIsNone(self.game._repeat_dir)

        # 3) Cache de has_any_save() se invalida al guardar y borrar
        self.assertFalse(self.game.has_any_save())
        self.game.reset_new_game()
        self.assertTrue(self.game.save_game(1))
        self.assertTrue(self.game.has_any_save())
        self.assertTrue(self.game.delete_slot(1))
        self.assertFalse(self.game.has_any_save())

        # 4) Clave de render estatico activa en title/phone y desactivada en play o con toasts
        self.game.toasts.clear()
        self.game.stat_popups.clear()
        self.game.room_flash_ttl = 0.0
        self.game.modal_status_ttl = 0.0
        self.game.mode = "title"
        k_title_1 = self.game._static_render_key()
        self.assertIsNotNone(k_title_1)
        self.game.title_cursor = 1
        self.assertNotEqual(k_title_1, self.game._static_render_key())
        self.game.mode = "phone"
        self.assertIsNotNone(self.game._static_render_key())
        self.game.mode = "play"
        self.assertIsNone(self.game._static_render_key())

        # 5) Escala de fuente exclusiva de consola y pantalla de carga animada
        from slacker_u.ui_font import is_console_font_boost, set_console_font_boost, ui_line_height

        self.assertFalse(is_console_font_boost())
        self.assertEqual(ui_line_height("sm"), 13)
        self.assertEqual(ui_line_height("md"), 16)
        try:
            set_console_font_boost(True)
            self.assertTrue(is_console_font_boost())
            self.assertEqual(ui_line_height("sm"), 16)
            self.assertEqual(ui_line_height("md"), 19)
            self.assertEqual(ui_line_height("lg"), 19)
            self.game._render_loading_screen("Cargando campus", 0.5, 1)
        finally:
            set_console_font_boost(False)
        self.assertFalse(is_console_font_boost())


if __name__ == "__main__":
    unittest.main()
