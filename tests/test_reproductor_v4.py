import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "reproductor-mp3" / "reproductor-v4.py"
SPEC = importlib.util.spec_from_file_location("reproductor_v4", SOURCE)
v4 = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(v4)

JPEG = b"\xff\xd8\xff\xe0" + b"\x00" * 16 + b"\xff\xd9"
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 16


def synchsafe(size: int) -> bytes:
    return bytes([(size >> 21) & 0x7F, (size >> 14) & 0x7F, (size >> 7) & 0x7F, size & 0x7F])


def id3_frame(frame_id: bytes, payload: bytes) -> bytes:
    return frame_id + len(payload).to_bytes(4, "big") + b"\x00\x00" + payload


def write_id3_with_cover(path: Path, image: bytes, mime: bytes = b"image/jpeg") -> None:
    text = id3_frame(b"TIT2", b"\x03Night Drive")
    apic = b"\x00" + mime + b"\x00" + b"\x03" + b"cover\x00" + image
    body = text + id3_frame(b"APIC", apic)
    path.write_bytes(b"ID3\x03\x00\x00" + synchsafe(len(body)) + body + b"\x00\x00")


class ReproductorV4Tests(unittest.TestCase):
    def test_saved_volume_accepts_only_app_range(self):
        self.assertEqual(v4.saved_volume_target({"volume": 0}), 0)
        self.assertEqual(v4.saved_volume_target({"volume": 40}), 40)
        self.assertEqual(v4.saved_volume_target({"volume": 52}), 52)
        self.assertEqual(v4.saved_volume_target({"volume": 100}), 100)
        self.assertIsNone(v4.saved_volume_target({}))
        self.assertIsNone(v4.saved_volume_target({"volume": -1}))
        self.assertIsNone(v4.saved_volume_target({"volume": 101}))
        self.assertIsNone(v4.saved_volume_target({"volume": True}))
        self.assertIsNone(v4.saved_volume_target({"volume": "40"}))

    def test_snapshot_includes_volume(self):
        player = v4.Player(Path("."), Path("state.json"))
        player.volume_target = 35
        self.assertEqual(player.snapshot_state()["volume"], 35)

    def test_extracts_id3_jpeg_cover(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "tema.mp3"
            write_id3_with_cover(path, JPEG)
            self.assertEqual(v4.read_cover(path), JPEG)
            self.assertEqual(v4.read_tags(path)["title"], "Night Drive")

    def test_folder_cover_when_mp3_has_no_image(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            track = folder / "tema.mp3"
            track.write_bytes(b"\x00\x01")
            (folder / "cover.jpg").write_bytes(JPEG)
            self.assertEqual(v4.read_cover(track), JPEG)

    def test_rejects_non_image_cover_bytes(self):
        self.assertEqual(v4.extract_cover_bytes(b"ID3\x03\x00\x00\x00\x00\x00\x00"), b"")
        self.assertEqual(v4._apic_image(b"\x00image/jpeg\x00\x03x\x00not-an-image"), b"")

    def test_l2_r2_stay_unmapped(self):
        self.assertNotIn("L2", v4.RAW_ACTIONS.values())
        self.assertNotIn("R2", v4.RAW_ACTIONS.values())
        self.assertNotIn(6, v4.RAW_ACTIONS)
        self.assertNotIn(7, v4.RAW_ACTIONS)
        self.assertEqual(v4.BTN_SELECT, 8)
        self.assertEqual(v4.BTN_START, 9)
        self.assertEqual(v4.RAW_ACTIONS[v4.BTN_START], "START")
        self.assertEqual(v4.STATE_NAME, "reproductor-v4.state.json")

    def test_homologated_colors(self):
        self.assertEqual(v4.COLOR_BG, (18, 28, 26))
        self.assertEqual(v4.COLOR_ACCENT, (125, 194, 147))

    def test_cover_decoder_uses_libjpeg_and_libpng(self):
        text = SOURCE.read_text(encoding="utf-8")
        self.assertIn("libturbojpeg.so.0", text)
        self.assertIn("libpng16.so.16", text)
        self.assertIn("decode_cover_rgb", text)
        self.assertNotIn("IMG_Load_RW", text)
        self.assertEqual(v4.CONTEXT_NAME, "reproductor-v4-contexto.log")

    def test_v3_source_still_present(self):
        v3 = ROOT / "reproductor-mp3" / "reproductor-v3.py"
        self.assertTrue(v3.is_file())
        text = v3.read_text(encoding="utf-8")
        self.assertIn("reproductor-v3.state.json", text)
        self.assertNotIn("extract_cover_bytes", text)

    def test_system_volume_helpers(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "tekko-audio.target"
            self.assertIsNone(v4.read_system_volume_raw(target))
            self.assertFalse(v4.write_system_volume_raw(30, target))

            target.write_text("38\n", encoding="utf-8")
            self.assertEqual(v4.read_system_volume_raw(target), 38)
            self.assertTrue(v4.write_system_volume_raw(24, target))
            self.assertEqual(v4.read_system_volume_raw(target), 24)

            target.write_text("0\n", encoding="utf-8")
            self.assertEqual(v4.read_system_volume_raw(target), 0)

            target.write_text("99\n", encoding="utf-8")
            self.assertIsNone(v4.read_system_volume_raw(target))

            target.write_text("bad\n", encoding="utf-8")
            self.assertIsNone(v4.read_system_volume_raw(target))

        self.assertEqual(v4.percent_to_system_raw(0), 0)
        self.assertEqual(v4.percent_to_system_raw(50), 24)
        self.assertEqual(v4.percent_to_system_raw(80), 38)
        self.assertEqual(v4.percent_to_system_raw(100), 48)
        self.assertEqual(v4.system_raw_to_percent(0), 0)
        self.assertEqual(v4.system_raw_to_percent(24), 50)
        self.assertEqual(v4.system_raw_to_percent(38), 79)
        self.assertEqual(v4.system_raw_to_percent(48), 100)
        self.assertEqual(v4.system_raw_to_percent(63), 100)

    def test_backlight_and_screen_off_helpers(self):
        self.assertEqual(v4.x_release_action(0.2), "shuffle")
        self.assertEqual(v4.x_release_action(0.7), "screen_off")
        self.assertEqual(v4.x_release_action(1.5), "screen_off")
        with tempfile.TemporaryDirectory() as tmp:
            bl = Path(tmp) / "lcd_bl"
            self.assertIsNone(v4.read_backlight(bl))
            bl.write_text("179\n", encoding="utf-8")
            self.assertEqual(v4.read_backlight(bl), 179)
            self.assertTrue(v4.write_backlight(0, bl))
            self.assertEqual(v4.read_backlight(bl), 0)
            self.assertTrue(v4.write_backlight(300, bl))
            self.assertEqual(v4.read_backlight(bl), 255)
            bl.write_text("bad\n", encoding="utf-8")
            self.assertIsNone(v4.read_backlight(bl))

    def test_h2w_state_and_route_prime_logic(self):
        with tempfile.TemporaryDirectory() as tmp:
            h2w = Path(tmp) / "state"
            self.assertIsNone(v4.read_h2w_state(h2w))
            h2w.write_text("2\n", encoding="utf-8")
            self.assertEqual(v4.read_h2w_state(h2w), "2")
            h2w.write_text("0\n", encoding="utf-8")
            self.assertEqual(v4.read_h2w_state(h2w), "0")
            h2w.write_text("9\n", encoding="utf-8")
            self.assertIsNone(v4.read_h2w_state(h2w))

        calls = []
        orig_run = v4.subprocess.run
        try:
            def fake_run(cmd, **kwargs):
                calls.append(cmd)
                return None

            v4.subprocess.run = fake_run
            with tempfile.TemporaryDirectory() as tmp:
                h2w = Path(tmp) / "state"
                h2w.write_text("2\n", encoding="utf-8")
                self.assertEqual(v4.prime_audio_route(h2w), "spk")
                self.assertEqual(
                    calls,
                    [
                        ["amixer", "-c", "0", "cset", "name=Speaker Function", "headset"],
                        ["amixer", "-c", "0", "cset", "name=Speaker Function", "spk"],
                    ],
                )
                calls.clear()
                h2w.write_text("0\n", encoding="utf-8")
                self.assertEqual(v4.prime_audio_route(h2w), "headset")
                self.assertEqual(
                    calls,
                    [["amixer", "-c", "0", "cset", "name=Speaker Function", "headset"]],
                )
        finally:
            v4.subprocess.run = orig_run

    def test_v4_launcher_integrates_parche_audio_without_touching_switches(self):
        launcher = ROOT / "reproductor-mp3" / "reproductor-v4-launcher.sh"
        raw = launcher.read_bytes()
        self.assertNotIn(b"\r\n", raw)
        text = raw.decode("utf-8")
        self.assertIn("tekko-audio-vol.sh", text)
        self.assertIn("/run/tekko-audio.target", text)
        self.assertIn("/sys/class/switch/h2w/state", text)
        self.assertIn("prime_route_from_h2w", text)
        self.assertIn("restore_mixer()", text)
        self.assertIn("trap restore_mixer EXIT", text)
        for forbidden in (
            "sset 'Audio speaker out'",
            "cset name='Audio speaker out'",
            "sset 'Audio speaker out left'",
            "cset name='Audio speaker out left'",
            "sset 'Audio headphone out'",
            "cset name='Audio headphone out'",
            "sset 'Audio headphone out left'",
            "cset name='Audio headphone out left'",
            "sset 'Speaker Function' spk",
        ):
            self.assertNotIn(forbidden, text)


if __name__ == "__main__":
    unittest.main()
