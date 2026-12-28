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
        self.assertEqual(set(self.game.rooms.keys()), {"dorm", "quad", "cafe"})
        self.assertEqual(set(self.game.npcs.keys()), {"leo", "maya", "bruno", "valeria"})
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
        self.assertEqual(self.game.room_id, "quad")

        # Hablar con Leo (2.5, 2.2) desde (2.5, 3.0)
        self.game.px, self.game.py = 2.5, 3.0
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

        # Cama en horario nocturno (>= 20:00): duerme hasta el dia siguiente 08:30
        self.game.mode = "play"
        self.game.room_id = "dorm"
        self.game.day_index = 1
        self.game.minutes = 21 * 60
        self.game.stats["energy"] = 20
        bed = next(f for f in self.game.rooms["dorm"]["furniture"] if f["id"] == "my_bed")
        self.game._interact_with("furniture", bed)
        self.assertEqual(self.game.day_index, 2)
        self.assertEqual(self.game.minutes, 8 * 60 + 30)
        self.assertGreaterEqual(self.game.stats["energy"], 80)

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
        self.assertEqual(self.game.mode, "ending")
        self.assertIsNotNone(self.game.current_ending)
        self.assertEqual(self.game.current_ending["id"], "ruta1_milagro")
        self.assertIn("ruta1_milagro", self.game.profile["endings_unlocked"])
        self.game.render()

        # Final 5: alcanzar MIE 18:00 con homework < 100 -> Reprobado
        self.game.reset_new_game()
        self.game.day_index = DEADLINE_DAY
        self.game.minutes = DEADLINE_MINUTES - 30
        self.game.stats["homework"] = 45
        self.game.advance_time(60)
        self.assertEqual(self.game.mode, "ending")
        self.assertIsNotNone(self.game.current_ending)
        self.assertEqual(self.game.current_ending["id"], "final5_reprobado")
        self.assertEqual(
            set(self.game.profile["endings_unlocked"]),
            {"ruta1_milagro", "final5_reprobado"},
        )
        self.assertEqual(len(ENDINGS_META), 5)

        # Verificar persistencia de profile.json en disco
        reloaded = SlackerUGame(ROOT / "slacker_u" / "data", self.saves_dir, self.backend)
        self.assertEqual(
            set(reloaded.profile["endings_unlocked"]),
            {"ruta1_milagro", "final5_reprobado"},
        )
        self.assertGreaterEqual(reloaded.profile["runs_completed"], 2)

    def test_render_all_modes(self) -> None:
        self.game.reset_new_game()
        for mode in ("title", "play", "phone", "fridge", "controls", "pause", "slots", "ending"):
            self.game.mode = mode
            if mode == "ending":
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
        self.assertEqual(len(self.game._barista_icon_cache), 4)
        self.assertIn("__fallback__", self.game._item_icon_cache)
        for item_id in self.game.items_by_id:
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

        # Cambiar a Mochila vacia
        self.game.update(InputState(pressed={"DPAD_RIGHT"}), 0.03)
        self.assertEqual(self.game.phone_tab, 1)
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

        # Abrir mochila en telefono: agarrar pizza_snack en (2, 0), rotar 90, cancelar con B
        self.game.mode = "phone"
        self.game.phone_tab = 1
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

        # P3A: pulsar [X] en mode == "ending" reinicia directamente sobre la misma active_slot
        self.game.active_slot = 2
        self.game.update(InputState(pressed={"X"}), 0.03)
        self.assertEqual(self.game.mode, "play")
        self.assertEqual(self.game.day_index, 0)
        self.assertEqual(self.game.active_slot, 2)

        # B2: dorm_plant en (5.0, 3.5) es alcanzable desde (4.3, 3.5)
        self.game.reset_new_game()
        self.game.room_id = "dorm"
        self.game.px, self.game.py = 4.3, 3.5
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


if __name__ == "__main__":
    unittest.main()
