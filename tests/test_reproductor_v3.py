import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "reproductor-mp3" / "reproductor-v3.py"
SPEC = importlib.util.spec_from_file_location("reproductor_v3", SOURCE)
v3 = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(v3)


def write_id3v2(path: Path, title: str, artist: str, album: str) -> None:
    def frame(frame_id: bytes, text: str) -> bytes:
        payload = b"\x03" + text.encode("utf-8")
        return frame_id + len(payload).to_bytes(4, "big") + b"\x00\x00" + payload

    body = frame(b"TIT2", title) + frame(b"TPE1", artist) + frame(b"TALB", album)
    size = len(body)
    header = b"ID3\x03\x00\x00" + bytes([
        (size >> 21) & 0x7F, (size >> 14) & 0x7F, (size >> 7) & 0x7F, size & 0x7F,
    ])
    path.write_bytes(header + body + b"\x00\x00")


class ReproductorV3Tests(unittest.TestCase):
    def test_clean_title_strips_quality_suffix(self):
        self.assertEqual(v3.clean_title("Daft Punk (MP3_128K).mp3"), "Daft Punk")
        self.assertEqual(v3.clean_title("Song [160K].mp3"), "Song")

    def test_format_time(self):
        self.assertEqual(v3.format_time(None), "--:--")
        self.assertEqual(v3.format_time(75), "01:15")

    def test_estimate_mp3_duration_from_cbr_frames(self):
        # MPEG-1 Layer III, 128 kbps, 44.1 kHz, stereo.
        frame = bytes([0xFF, 0xFB, 0x90, 0x00])
        payload = frame + (b"\x00" * 159996)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "cbr.mp3"
            path.write_bytes(payload)
            duration = v3.estimate_mp3_duration(path)
            self.assertIsNotNone(duration)
            self.assertAlmostEqual(duration, 10.0, places=1)

    def test_id3v2_and_filename_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            tagged = Path(tmp) / "archivo.mp3"
            write_id3v2(tagged, "Night Drive", "Tekko Band", "Road")
            tags = v3.read_tags(tagged)
            self.assertEqual(tags["title"], "Night Drive")
            self.assertEqual(tags["artist"], "Tekko Band")
            self.assertEqual(tags["album"], "Road")
            plain = Path(tmp) / "Solo Nombre (MP3_128K).mp3"
            plain.write_bytes(b"\x00\x01")
            self.assertEqual(v3.read_tags(plain)["title"], "Solo Nombre")

    def test_library_lists_folders_and_tracks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            album = root / "Album"
            album.mkdir()
            (album / "uno.mp3").write_bytes(b"abc")
            (root / "suelta.mp3").write_bytes(b"abc")
            (root / "vacia").mkdir()
            (root / "nota.txt").write_text("x", encoding="utf-8")
            entries = v3.list_folder_entries(root, root)
            kinds = [entry["kind"] for entry in entries]
            labels = [entry["label"] for entry in entries]
            self.assertEqual(kinds[0], "all")
            self.assertIn("dir", kinds)
            self.assertIn("track", kinds)
            self.assertIn("Album", labels)
            self.assertNotIn("vacia", labels)
            nested = v3.list_folder_entries(root, album)
            self.assertEqual([entry["kind"] for entry in nested], ["track"])

    def test_queue_advance_respects_repeat(self):
        self.assertEqual(v3.next_queue_index(0, 3, 1, False, "OFF"), 1)
        self.assertIsNone(v3.next_queue_index(2, 3, 1, False, "OFF"))
        self.assertEqual(v3.next_queue_index(2, 3, 1, False, "ALL"), 0)
        self.assertEqual(v3.next_queue_index(1, 3, 1, False, "ONE"), 1)
        self.assertEqual(v3.next_queue_index(0, 3, -1, False, "OFF"), 2)

    def test_volume_steps_ignore_alsa_readback_rounding(self):
        self.assertEqual(v3.next_volume_target(10, 5), 15)
        self.assertEqual(v3.next_volume_target(15, 5), 20)
        self.assertEqual(v3.next_volume_target(80, 5), 80)
        self.assertEqual(v3.next_volume_target(5, -5), 5)
        self.assertEqual(v3.volume_target_from_readback(14, 15), 15)
        self.assertEqual(v3.volume_target_from_readback(20, 15), 20)
        self.assertEqual(v3.displayed_volume(15, 14), 15)

    def test_reselecting_current_track_does_not_restart(self):
        current = Path("Album/uno.mp3")
        self.assertTrue(v3.should_open_now_without_restart(current, "PLAY", Path("Album/uno.mp3")))
        self.assertTrue(v3.should_open_now_without_restart(current, "PAUSE", Path("Album/uno.mp3")))
        self.assertFalse(v3.should_open_now_without_restart(current, "STOP", Path("Album/uno.mp3")))
        self.assertFalse(v3.should_open_now_without_restart(current, "PLAY", Path("Album/dos.mp3")))

    def test_sleep_timer_cycle_and_expiry(self):
        self.assertEqual(v3.next_sleep_minutes(0), 15)
        self.assertEqual(v3.next_sleep_minutes(15), 30)
        self.assertEqual(v3.next_sleep_minutes(30), 60)
        self.assertEqual(v3.next_sleep_minutes(60), 0)
        self.assertFalse(v3.sleep_expired(0, 10))
        self.assertFalse(v3.sleep_expired(20, 19.9))
        self.assertTrue(v3.sleep_expired(20, 20))

    def test_y_hold_selects_sleep_timer(self):
        self.assertEqual(v3.y_release_action(0.2), "repeat")
        self.assertEqual(v3.y_release_action(0.7), "sleep")

    def test_state_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "state.json"
            payload = {"folder": "Album", "shuffle": True, "repeat": "ALL", "selected": 2}
            v3.save_state(path, payload)
            loaded = v3.load_state(path)
            self.assertEqual(loaded["folder"], "Album")
            self.assertTrue(loaded["shuffle"])
            self.assertEqual(v3.load_state(Path(tmp) / "missing.json"), {})


if __name__ == "__main__":
    unittest.main()
