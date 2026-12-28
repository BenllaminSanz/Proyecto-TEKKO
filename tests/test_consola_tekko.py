import ast
import ctypes
import importlib.util
import py_compile
import subprocess
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAYER_DIR = ROOT / "reproductor-mp3"
DRASTIC_CFG = Path(r"C:\Tekko-R36S\respaldos-arranque\20261226-drastic-swap\drastic.cfg.despues")
WORK_SERIAL = "121220160204"
WORK_SIZE = 63864569856


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def launcher_bytes(path: Path) -> bytes:
    return path.read_bytes()


class ConsolaTekkoTests(unittest.TestCase):
    def test_player_sources_compile(self):
        for name in ("reproductor-v1.py", "reproductor-v3.py", "reproductor-v4.py"):
            py_compile.compile(str(PLAYER_DIR / name), doraise=True)

    def test_sdl_event_layout_matches_firmware(self):
        v3 = load_module("reproductor_v3_layout", PLAYER_DIR / "reproductor-v3.py")
        v4 = load_module("reproductor_v4_layout", PLAYER_DIR / "reproductor-v4.py")
        self.assertEqual(ctypes.sizeof(v3.SDLEvent), 56)
        self.assertEqual(ctypes.sizeof(v4.SDLEvent), 56)

    def test_confirmed_raw_map_and_unmapped_triggers(self):
        for filename in ("reproductor-v3.py", "reproductor-v4.py"):
            module = load_module(filename, PLAYER_DIR / filename)
            self.assertEqual(module.BTN_A, 0)
            self.assertEqual(module.BTN_B, 1)
            self.assertEqual(module.BTN_X, 2)
            self.assertEqual(module.BTN_Y, 3)
            self.assertEqual(module.BTN_L1, 4)
            self.assertEqual(module.BTN_R1, 5)
            self.assertEqual(module.BTN_SELECT, 8)
            self.assertEqual(
                [module.BTN_UP, module.BTN_DOWN, module.BTN_LEFT, module.BTN_RIGHT],
                [13, 14, 15, 16],
            )
            if filename == "reproductor-v3.py":
                self.assertEqual(module.BTN_START, 6)
                self.assertNotIn(7, module.RAW_ACTIONS)
                self.assertNotIn(9, module.RAW_ACTIONS)
            else:
                self.assertEqual(module.BTN_START, 9)
                self.assertNotIn(6, module.RAW_ACTIONS)
                self.assertNotIn(7, module.RAW_ACTIONS)
            self.assertNotIn("L2", module.RAW_ACTIONS.values())
            self.assertNotIn("R2", module.RAW_ACTIONS.values())

    def test_launchers_keep_alsa_restore_and_lf(self):
        for name in (
            "reproductor-v1-launcher.sh",
            "reproductor-v3-launcher.sh",
            "reproductor-v4-launcher.sh",
        ):
            path = PLAYER_DIR / name
            data = launcher_bytes(path)
            self.assertNotIn(b"\r\n", data, name)
            text = data.decode("utf-8")
            self.assertIn("restore_mixer()", text)
            self.assertIn("amixer -c 0 sset Master 10%", text)
            self.assertIn("trap restore_mixer EXIT", text)
            self.assertNotIn("Audio headphone out' on", text)
            if name == "reproductor-v4-launcher.sh":
                self.assertIn("tekko-audio-vol.sh", text)
                self.assertNotIn("sset 'Audio speaker out'", text)
                self.assertNotIn("sset 'Audio speaker out left'", text)
                self.assertNotIn("sset 'Audio headphone out'", text)
                self.assertNotIn("sset 'Audio headphone out left'", text)

    def test_ports_xml_fragments_parse(self):
        for name in (
            "reproductor-v1-entry.xml",
            "reproductor-v3-entry.xml",
            "reproductor-v4-entry.xml",
        ):
            root = ET.parse(PLAYER_DIR / name).getroot()
            self.assertEqual(root.tag, "game")
            self.assertTrue(root.findtext("path", "").startswith("./reproductor-"))
            self.assertTrue(root.findtext("name"))

    def test_v4_loads_sdl_symbols_globally_for_covers(self):
        source = (PLAYER_DIR / "reproductor-v4.py").read_text(encoding="utf-8")
        self.assertIn("libturbojpeg.so.0", source)
        self.assertIn("libpng16.so.16", source)
        self.assertIn("contexto-consola.log", (PLAYER_DIR / "reproductor-v4-launcher.sh").read_text(encoding="utf-8"))
        tree = ast.parse(source)
        self.assertTrue(any(isinstance(node, ast.FunctionDef) and node.name == "read_cover" for node in tree.body))

    def test_v3_rollback_file_stays_without_cover_loader(self):
        text = (PLAYER_DIR / "reproductor-v3.py").read_text(encoding="utf-8")
        self.assertIn("reproductor-v3.state.json", text)
        self.assertNotIn("extract_cover_bytes", text)

    def test_drastic_backup_mapping(self):
        if not DRASTIC_CFG.is_file():
            self.skipTest("no esta el respaldo de drastic.cfg")
        values = {}
        for line in DRASTIC_CFG.read_text(encoding="utf-8", errors="replace").splitlines():
            if "=" not in line or line.startswith("firmware."):
                continue
            key, raw = [part.strip() for part in line.split("=", 1)]
            values[key] = raw
        self.assertEqual(values["controls_b[CONTROL_INDEX_MENU]"], "1035")
        self.assertEqual(values["controls_b[CONTROL_INDEX_HINGE]"], "1036")
        self.assertEqual(values["controls_a[CONTROL_INDEX_HINGE]"], "1036")
        self.assertEqual(values["controls_b[CONTROL_INDEX_SWAP_ORIENTATION_B]"], "1031")
        self.assertEqual(values["controls_b[CONTROL_INDEX_SWAP_SCREENS]"], "1030")
        self.assertEqual(values["controls_b[CONTROL_INDEX_SWAP_ORIENTATION_A]"], "65535")
        self.assertEqual(values["controls_a[CONTROL_INDEX_TOUCH_CURSOR_PRESS]"], "65535")
        self.assertEqual(values["controls_b[CONTROL_INDEX_TOUCH_CURSOR_PRESS]"], "65535")
        self.assertEqual(values["frameskip_type"], "2")
        self.assertEqual(values["threaded_3d"], "1")
        self.assertEqual(values["hires_3d"], "0")

    def test_bash_syntax_of_launchers(self):
        for name in ("reproductor-v3-launcher.sh", "reproductor-v4-launcher.sh"):
            path = PLAYER_DIR / name
            wsl_path = "/mnt/c/" + str(path).replace("\\", "/").split(":/", 1)[-1]
            result = subprocess.run(
                ["bash", "-n", wsl_path],
                capture_output=True,
                text=True,
            )
            if result.returncode != 0 and "No such file" in (result.stderr or ""):
                result = subprocess.run(["bash", "-n", str(path)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)


class TarjetaTrabajoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.card = None
        try:
            output = subprocess.check_output(
                [
                    "powershell",
                    "-NoProfile",
                    "-Command",
                    "Get-Disk | Where-Object { $_.SerialNumber -eq '121220160204' -and $_.Size -eq 63864569856 } | Select-Object -ExpandProperty Number",
                ],
                text=True,
                timeout=20,
            ).strip()
        except (OSError, subprocess.SubprocessError):
            output = ""
        music = Path(r"F:\music")
        ports = Path(r"F:\ports_scripts\gamelist.xml")
        if output and music.is_dir() and ports.is_file():
            cls.card = {"disk": output, "music": music, "ports": ports}

    def require_card(self):
        if not self.card:
            self.skipTest("tarjeta de trabajo no montada")

    def test_ports_gamelist_keeps_v3_and_adds_v4(self):
        self.require_card()
        root = ET.parse(self.card["ports"]).getroot()
        paths = [game.findtext("path") for game in root.findall("game")]
        names = [game.findtext("name") for game in root.findall("game")]
        self.assertIn("./reproductor-v3/reproductor-v3-launcher.sh", paths)
        self.assertIn("./reproductor-v4/reproductor-v4-launcher.sh", paths)
        self.assertIn("Reproductor MP3", names)
        self.assertIn("Reproductor MP3 v4", names)
        self.assertEqual(len(paths), len(set(paths)))

    def test_deployed_players_match_expected_roles(self):
        self.require_card()
        v3 = Path(r"F:\ports_scripts\reproductor-v3\reproductor-v3.py")
        v4 = Path(r"F:\ports_scripts\reproductor-v4\reproductor-v4.py")
        self.assertTrue(v3.is_file())
        self.assertTrue(v4.is_file())
        self.assertNotIn("extract_cover_bytes", v3.read_text(encoding="utf-8"))
        deployed = v4.read_text(encoding="utf-8")
        self.assertIn("decode_cover_rgb", deployed)
        repo = (PLAYER_DIR / "reproductor-v4.py").read_text(encoding="utf-8")
        self.assertEqual(deployed, repo)

    def test_music_library_is_foldered_and_gamelist_resolves(self):
        self.require_card()
        music = self.card["music"]
        root_mp3 = list(music.glob("*.mp3"))
        all_mp3 = list(music.rglob("*.mp3"))
        playable = [path for path in all_mp3 if path.stat().st_size > 0]
        self.assertEqual(root_mp3, [])
        self.assertGreaterEqual(len(playable), 90)
        artist_dirs = [path for path in music.iterdir() if path.is_dir()]
        self.assertGreaterEqual(len(artist_dirs), 8)
        root = ET.parse(music / "gamelist.xml").getroot()
        missing = []
        for game in root.findall("game"):
            rel = (game.findtext("path") or "").lstrip("./")
            if not (music / rel).is_file():
                missing.append(rel)
        self.assertEqual(missing, [])
        self.assertEqual(len(root.findall("game")), len(all_mp3))
        self.assertEqual(len(all_mp3) - len(playable), 1)

    def test_live_library_scan_budget(self):
        self.require_card()
        v4 = load_module("reproductor_v4_live", PLAYER_DIR / "reproductor-v4.py")
        import time
        started = time.perf_counter()
        entries = v4.list_folder_entries(self.card["music"], self.card["music"])
        elapsed = time.perf_counter() - started
        self.assertGreaterEqual(len(entries), 8)
        self.assertLess(elapsed, 2.5)


if __name__ == "__main__":
    unittest.main()
