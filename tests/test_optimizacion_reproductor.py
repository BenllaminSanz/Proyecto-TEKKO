import ast
import importlib.util
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "reproductor-mp3" / "reproductor-v4.py"
SPEC = importlib.util.spec_from_file_location("reproductor_v4_opt", SOURCE)
v4 = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(v4)

JPEG = b"\xff\xd8\xff\xe0" + b"\x00" * 32 + b"\xff\xd9"


def synchsafe(size: int) -> bytes:
    return bytes([(size >> 21) & 0x7F, (size >> 14) & 0x7F, (size >> 7) & 0x7F, size & 0x7F])


def write_tagged_mp3(path: Path, title: str, artist: str, album: str, audio_bytes: int = 200_000) -> None:
    def frame(frame_id: bytes, text: str) -> bytes:
        payload = b"\x03" + text.encode("utf-8")
        return frame_id + len(payload).to_bytes(4, "big") + b"\x00\x00" + payload

    apic = b"\x00image/jpeg\x00\x03cover\x00" + JPEG
    body = frame(b"TIT2", title) + frame(b"TPE1", artist) + frame(b"TALB", album)
    body += b"APIC" + len(apic).to_bytes(4, "big") + b"\x00\x00" + apic
    header = b"ID3\x03\x00\x00" + synchsafe(len(body))
    path.write_bytes(header + body + (b"\xff\xfb\x90\x00" + b"\x00" * 100) * max(1, audio_bytes // 104))


class CountingPath:
    def __init__(self, path: Path):
        self.path = path
        self.bytes_read = 0

    def open(self, mode="rb"):
        handle = self.path.open(mode)
        counter = self

        class Wrapper:
            def read(self, size=-1):
                data = handle.read(size)
                counter.bytes_read += len(data)
                return data

            def seek(self, *args):
                return handle.seek(*args)

            def tell(self):
                return handle.tell()

            def __enter__(self):
                return self

            def __exit__(self, *args):
                handle.close()

        return Wrapper()

    def __getattr__(self, name):
        return getattr(self.path, name)


class OptimizacionReproductorTests(unittest.TestCase):
    def test_progress_does_not_query_mixer_clock(self):
        tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
        called = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Subscript):
                called.append(ast.unparse(node.func))
        self.assertNotIn("optional['position']", called)
        self.assertNotIn('optional["position"]', called)
        self.assertNotIn("optional['duration']", called)
        self.assertNotIn('optional["duration"]', called)
        source = SOURCE.read_text(encoding="utf-8")
        self.assertIn("return player.duration", source)
        self.assertNotIn("optional[\"position\"](", source)
        self.assertNotIn("optional['position'](", source)

    def test_tag_read_stays_near_id3_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "tema.mp3"
            write_tagged_mp3(path, "Night Drive", "Tekko Band", "Road", audio_bytes=400_000)
            counted = CountingPath(path)
            tags = v4.read_tags(counted)
            self.assertEqual(tags["title"], "Night Drive")
            self.assertLess(counted.bytes_read, 8_192)
            self.assertLess(counted.bytes_read, path.stat().st_size // 4)

    def test_cover_read_does_not_load_audio_payload(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "tema.mp3"
            write_tagged_mp3(path, "Night Drive", "Tekko Band", "Road", audio_bytes=400_000)
            counted = CountingPath(path)
            cover = v4.read_cover(counted)
            self.assertTrue(cover.startswith(b"\xff\xd8"))
            self.assertLess(counted.bytes_read, 8_192)

    def test_duration_estimate_reads_only_header_window(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "cbr.mp3"
            frame = bytes([0xFF, 0xFB, 0x90, 0x00])
            path.write_bytes(frame + (b"\x00" * 399_996))
            counted = CountingPath(path)
            duration = v4.estimate_mp3_duration(counted)
            self.assertIsNotNone(duration)
            self.assertLess(counted.bytes_read, 70_000)

    def test_library_listing_scales_to_console_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for artist in range(8):
                folder = root / f"Artista{artist}" / "Album"
                folder.mkdir(parents=True)
                for track in range(12):
                    write_tagged_mp3(folder / f"pista{track}.mp3", f"Tema {track}", f"Artista{artist}", "Album", 8_000)
            started = time.perf_counter()
            entries = v4.list_folder_entries(root, root)
            listed = time.perf_counter() - started
            started = time.perf_counter()
            tracks = v4.list_mp3s(root)
            scanned = time.perf_counter() - started
            self.assertEqual(len(entries), 9)
            self.assertEqual(len(tracks), 96)
            self.assertLess(listed, 1.5)
            self.assertLess(scanned, 1.0)


if __name__ == "__main__":
    unittest.main()
