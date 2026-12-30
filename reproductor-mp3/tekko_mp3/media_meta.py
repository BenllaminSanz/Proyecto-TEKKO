"""Metadatos ID3, estimación de duración MP3, carátulas y escaneo de carpetas."""
from __future__ import annotations

import ctypes
import os
import random
import re
import unicodedata
from pathlib import Path

from .constants import (
    COVER_MAX_BYTES,
    COVER_MAX_SIDE,
    GLYPHS,
    PNG_FORMAT_RGB,
    PNG_IMAGE_VERSION,
    TJPF_RGB,
    log,
)
from .sdl_ctypes import PngImage, load_library

# MPEG Layer III bitrates (kbps). Index 0 and 15 are invalid.
_MP3_BITRATE_V1_L3 = (0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320, 0)
_MP3_BITRATE_V2_L3 = (0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160, 0)
_MP3_SAMPLE_RATES = {
    3: (44100, 48000, 32000),  # MPEG-1
    2: (22050, 24000, 16000),  # MPEG-2
    0: (11025, 12000, 8000),   # MPEG-2.5
}


def clean_title(text: str) -> str:
    text = Path(text).stem
    text = re.sub(r"\s*\(MP3[_ -]?\d{2,3}K\)", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*\[(?:MP3[_ -]?)?\d{2,3}K\]", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*\(OFFICIAL (?:AUDIO|VIDEO)\)", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s+", " ", text).strip(" -_")
    return text or "SIN NOMBRE"


def display(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii").upper()
    return "".join(char if char in GLYPHS else "?" for char in text) or "(SIN NOMBRE)"


def format_time(seconds: float | None) -> str:
    if seconds is None or seconds < 0:
        return "--:--"
    total = int(seconds)
    return f"{total // 60:02d}:{total % 60:02d}"


def _synchsafe(raw: bytes) -> int:
    return (raw[0] << 21) | (raw[1] << 14) | (raw[2] << 7) | raw[3]


def _id3v2_size(header: bytes) -> int:
    if len(header) < 10 or header[:3] != b"ID3":
        return 0
    return 10 + _synchsafe(header[6:10])


def estimate_mp3_duration(path: Path) -> float | None:
    """Estima la duración desde el archivo sin consultar a SDL_mixer."""
    try:
        size = path.stat().st_size
        with path.open("rb") as handle:
            header = handle.read(10)
            offset = _id3v2_size(header)
            handle.seek(offset)
            window = handle.read(64 * 1024)
    except OSError as exc:
        log(f"WARN duration unreadable path={path} error={exc}")
        return None
    if len(window) < 4:
        return None
    sync = -1
    for index in range(len(window) - 4):
        if window[index] == 0xFF and (window[index + 1] & 0xE0) == 0xE0:
            sync = index
            break
    if sync < 0:
        return None
    b1, b2, b3 = window[sync + 1], window[sync + 2], window[sync + 3]
    version_id = (b1 >> 3) & 0x03
    layer = (b1 >> 1) & 0x03
    bitrate_index = (b2 >> 4) & 0x0F
    sample_index = (b2 >> 2) & 0x03
    if layer != 1 or sample_index == 3 or version_id == 1:
        return None
    rates = _MP3_SAMPLE_RATES.get(version_id)
    table = _MP3_BITRATE_V1_L3 if version_id == 3 else _MP3_BITRATE_V2_L3
    if not rates:
        return None
    bitrate = table[bitrate_index] * 1000
    sample_rate = rates[sample_index]
    if bitrate <= 0 or sample_rate <= 0:
        return None
    samples_per_frame = 1152 if version_id == 3 else 576
    side_info = 17 if ((b3 >> 6) & 0x03) == 3 else 32
    if version_id != 3:
        side_info = 9 if ((b3 >> 6) & 0x03) == 3 else 17
    xing_at = sync + 4 + side_info
    tag = window[xing_at:xing_at + 4]
    if tag in (b"Xing", b"Info") and xing_at + 12 <= len(window):
        flags = int.from_bytes(window[xing_at + 4:xing_at + 8], "big")
        if flags & 0x1:
            frames = int.from_bytes(window[xing_at + 8:xing_at + 12], "big")
            if frames > 0:
                return frames * samples_per_frame / sample_rate
    audio_bytes = max(0, size - offset - sync)
    return audio_bytes * 8 / bitrate


def _decode_id3_text(payload: bytes) -> str:
    if not payload:
        return ""
    encoding = payload[0]
    data = payload[1:]
    try:
        if encoding == 0:
            text = data.split(b"\x00", 1)[0].decode("latin-1", "replace")
        elif encoding == 1:
            text = data.decode("utf-16", "replace")
        elif encoding == 2:
            text = data.decode("utf-16-be", "replace")
        else:
            text = data.split(b"\x00", 1)[0].decode("utf-8", "replace")
    except UnicodeError:
        text = data.decode("latin-1", "replace")
    return text.replace("\x00", "").strip()


def read_id3v2(data: bytes) -> dict[str, str]:
    tags: dict[str, str] = {}
    if len(data) < 10 or data[:3] != b"ID3":
        return tags
    version = data[3]
    flags = data[5]
    size = _synchsafe(data[6:10])
    body = data[10:10 + size]
    if flags & 0x40:
        if len(body) < 4:
            return tags
        ext = _synchsafe(body[:4]) if version == 4 else int.from_bytes(body[:4], "big")
        body = body[4 + ext:]
    offset = 0
    wanted = {b"TIT2": "title", b"TPE1": "artist", b"TALB": "album"}
    while offset + 10 <= len(body):
        frame_id = body[offset:offset + 4]
        if frame_id == b"\x00\x00\x00\x00":
            break
        if version == 4:
            frame_size = _synchsafe(body[offset + 4:offset + 8])
        else:
            frame_size = int.from_bytes(body[offset + 4:offset + 8], "big")
        offset += 10
        if frame_size <= 0 or offset + frame_size > len(body):
            break
        key = wanted.get(frame_id)
        if key:
            tags[key] = _decode_id3_text(body[offset:offset + frame_size])
        offset += frame_size
    return tags


def read_id3v1(data: bytes) -> dict[str, str]:
    if len(data) < 128 or data[-128:-125] != b"TAG":
        return {}
    block = data[-128:]

    def field(start: int, end: int) -> str:
        return block[start:end].split(b"\x00", 1)[0].decode("latin-1", "replace").strip()

    tags = {}
    title, artist, album = field(3, 33), field(33, 63), field(63, 93)
    if title:
        tags["title"] = title
    if artist:
        tags["artist"] = artist
    if album:
        tags["album"] = album
    return tags


def _id3_body(data: bytes) -> tuple[int, bytes]:
    if len(data) < 10 or data[:3] != b"ID3":
        return 0, b""
    version = data[3]
    flags = data[5]
    size = _synchsafe(data[6:10])
    body = data[10:10 + size]
    if flags & 0x40:
        if len(body) < 4:
            return version, b""
        ext = _synchsafe(body[:4]) if version == 4 else int.from_bytes(body[:4], "big")
        body = body[4 + ext:]
    return version, body


def _apic_image(payload: bytes) -> bytes:
    if len(payload) < 4:
        return b""
    encoding = payload[0]
    rest = payload[1:]
    mime_end = rest.find(b"\x00")
    if mime_end < 0 or mime_end + 2 > len(rest):
        return b""
    rest = rest[mime_end + 2:]
    if encoding in (1, 2):
        desc_end = 0
        while desc_end + 1 < len(rest):
            if rest[desc_end] == 0 and rest[desc_end + 1] == 0:
                desc_end += 2
                break
            desc_end += 1
        else:
            return b""
        image = rest[desc_end:]
    else:
        desc_end = rest.find(b"\x00")
        if desc_end < 0:
            return b""
        image = rest[desc_end + 1:]
    if image.startswith(b"\xff\xd8") or image.startswith(b"\x89PNG"):
        return image
    return b""


def extract_cover_bytes(data: bytes) -> bytes:
    version, body = _id3_body(data)
    if not body:
        return b""
    offset = 0
    while offset + 10 <= len(body):
        frame_id = body[offset:offset + 4]
        if frame_id == b"\x00\x00\x00\x00":
            break
        if version == 4:
            frame_size = _synchsafe(body[offset + 4:offset + 8])
        else:
            frame_size = int.from_bytes(body[offset + 4:offset + 8], "big")
        offset += 10
        if frame_size <= 0 or offset + frame_size > len(body):
            break
        if frame_id == b"APIC":
            image = _apic_image(body[offset:offset + frame_size])
            if image:
                return image
        offset += frame_size
    return b""


def folder_cover_bytes(path: Path) -> bytes:
    for name in ("cover.jpg", "cover.png", "folder.jpg", "folder.png"):
        candidate = path.parent / name
        try:
            if candidate.is_file() and 0 < candidate.stat().st_size <= COVER_MAX_BYTES:
                data = candidate.read_bytes()
                if data.startswith(b"\xff\xd8") or data.startswith(b"\x89PNG"):
                    return data
        except OSError:
            continue
    return b""


def read_cover(path: Path) -> bytes:
    try:
        with path.open("rb") as handle:
            header = handle.read(10)
            if len(header) == 10 and header[:3] == b"ID3":
                tag_size = 10 + _synchsafe(header[6:10])
                if 10 < tag_size <= 4_000_000:
                    handle.seek(0)
                    data = handle.read(tag_size)
                    image = extract_cover_bytes(data)
                    if image and len(image) <= COVER_MAX_BYTES:
                        return image
    except OSError as exc:
        log(f"WARN cover unreadable path={path} error={exc}")
    return folder_cover_bytes(path)


def bind_cover_libs() -> dict:
    libs = {"jpeg": None, "png": None, "jpeg_path": "", "png_path": ""}
    try:
        jpeg, jpeg_path = load_library(
            "libjpeg",
            ("libturbojpeg.so.0", "libturbojpeg.so", "libjpeg.so.8", "libjpeg.so"),
            ("/usr/lib/libturbojpeg*.so*", "/usr/lib/libjpeg*.so*"),
        )
        jpeg.tjInitDecompress.restype = ctypes.c_void_p
        jpeg.tjDestroy.argtypes = [ctypes.c_void_p]
        jpeg.tjDestroy.restype = ctypes.c_int
        jpeg.tjDecompressHeader3.argtypes = [
            ctypes.c_void_p, ctypes.c_void_p, ctypes.c_ulong,
            ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int),
            ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int),
        ]
        jpeg.tjDecompressHeader3.restype = ctypes.c_int
        jpeg.tjDecompress2.argtypes = [
            ctypes.c_void_p, ctypes.c_void_p, ctypes.c_ulong, ctypes.c_void_p,
            ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
        ]
        jpeg.tjDecompress2.restype = ctypes.c_int
        jpeg.tjGetErrorStr2.argtypes = [ctypes.c_void_p]
        jpeg.tjGetErrorStr2.restype = ctypes.c_char_p
        libs["jpeg"] = jpeg
        libs["jpeg_path"] = jpeg_path
        log(f"libjpeg={jpeg_path}")
    except (RuntimeError, AttributeError) as exc:
        log(f"WARN libjpeg unavailable: {exc}")
    try:
        png, png_path = load_library(
            "libpng",
            ("libpng16.so.16", "libpng16.so", "libpng.so"),
            ("/usr/lib/libpng*.so*",),
        )
        png.png_image_begin_read_from_memory.argtypes = [
            ctypes.POINTER(PngImage), ctypes.c_void_p, ctypes.c_size_t,
        ]
        png.png_image_begin_read_from_memory.restype = ctypes.c_int
        png.png_image_finish_read.argtypes = [
            ctypes.POINTER(PngImage), ctypes.c_void_p, ctypes.c_void_p,
            ctypes.c_int32, ctypes.c_void_p,
        ]
        png.png_image_finish_read.restype = ctypes.c_int
        png.png_image_free.argtypes = [ctypes.POINTER(PngImage)]
        libs["png"] = png
        libs["png_path"] = png_path
        log(f"libpng={png_path}")
    except (RuntimeError, AttributeError) as exc:
        log(f"WARN libpng unavailable: {exc}")
    return libs


def decode_jpeg_rgb(jpeg: ctypes.CDLL, blob: bytes) -> tuple[int, int, bytes] | None:
    handle = jpeg.tjInitDecompress()
    if not handle:
        return None
    try:
        width, height = ctypes.c_int(), ctypes.c_int()
        subsamp, colorspace = ctypes.c_int(), ctypes.c_int()
        raw = ctypes.create_string_buffer(blob)
        if jpeg.tjDecompressHeader3(
            handle, raw, len(blob),
            ctypes.byref(width), ctypes.byref(height),
            ctypes.byref(subsamp), ctypes.byref(colorspace),
        ) != 0:
            err = jpeg.tjGetErrorStr2(handle)
            log(f"WARN jpeg header failed error=[{err.decode() if err else '?'}]")
            return None
        if width.value <= 0 or height.value <= 0 or width.value > COVER_MAX_SIDE or height.value > COVER_MAX_SIDE:
            log(f"WARN jpeg size rejected {width.value}x{height.value}")
            return None
        pixels = (ctypes.c_ubyte * (width.value * height.value * 3))()
        if jpeg.tjDecompress2(
            handle, raw, len(blob), pixels,
            width.value, width.value * 3, height.value, TJPF_RGB, 0,
        ) != 0:
            err = jpeg.tjGetErrorStr2(handle)
            log(f"WARN jpeg decode failed error=[{err.decode() if err else '?'}]")
            return None
        return width.value, height.value, bytes(pixels)
    finally:
        jpeg.tjDestroy(handle)


def decode_png_rgb(png: ctypes.CDLL, blob: bytes) -> tuple[int, int, bytes] | None:
    image = PngImage()
    image.version = PNG_IMAGE_VERSION
    raw = ctypes.create_string_buffer(blob)
    if png.png_image_begin_read_from_memory(ctypes.byref(image), raw, len(blob)) == 0:
        log(f"WARN png header failed error=[{image.message.decode('utf-8', 'replace')}]")
        return None
    try:
        if image.width <= 0 or image.height <= 0 or image.width > COVER_MAX_SIDE or image.height > COVER_MAX_SIDE:
            log(f"WARN png size rejected {image.width}x{image.height}")
            return None
        image.format = PNG_FORMAT_RGB
        pixels = (ctypes.c_ubyte * (image.width * image.height * 3))()
        if png.png_image_finish_read(ctypes.byref(image), None, pixels, 0, None) == 0:
            log(f"WARN png decode failed error=[{image.message.decode('utf-8', 'replace')}]")
            return None
        return int(image.width), int(image.height), bytes(pixels)
    finally:
        png.png_image_free(ctypes.byref(image))


def decode_cover_rgb(libs: dict, blob: bytes) -> tuple[int, int, bytes] | None:
    if blob.startswith(b"\xff\xd8") and libs.get("jpeg") is not None:
        return decode_jpeg_rgb(libs["jpeg"], blob)
    if blob.startswith(b"\x89PNG") and libs.get("png") is not None:
        return decode_png_rgb(libs["png"], blob)
    return None


def read_tags(path: Path) -> dict[str, str]:
    tags = {"title": clean_title(path.name), "artist": "", "album": ""}
    try:
        with path.open("rb") as handle:
            header = handle.read(10)
            if len(header) == 10 and header[:3] == b"ID3":
                tag_size = min(10 + _synchsafe(header[6:10]), 256 * 1024)
                handle.seek(0)
                head = handle.read(tag_size)
            else:
                handle.seek(0)
                head = handle.read(4096)
            handle.seek(0, os.SEEK_END)
            size = handle.tell()
            tail = b""
            if size >= 128:
                handle.seek(-128, os.SEEK_END)
                tail = handle.read(128)
    except OSError as exc:
        log(f"WARN tags unreadable path={path} error={exc}")
        return tags
    parsed = read_id3v2(head) or read_id3v1(tail)
    if parsed.get("title"):
        tags["title"] = parsed["title"]
    tags["artist"] = parsed.get("artist", "")
    tags["album"] = parsed.get("album", "")
    return tags


def is_mp3(path: Path) -> bool:
    try:
        return path.is_file() and path.suffix.lower() == ".mp3" and path.stat().st_size > 0
    except OSError:
        return False


def folder_has_mp3(folder: Path) -> bool:
    stack = [folder]
    while stack:
        current = stack.pop()
        try:
            with os.scandir(current) as it:
                for entry in it:
                    try:
                        if entry.is_dir(follow_symlinks=False):
                            stack.append(Path(entry.path))
                        elif entry.is_file(follow_symlinks=False) and entry.name.lower().endswith(".mp3"):
                            if entry.stat(follow_symlinks=False).st_size > 0:
                                return True
                    except OSError:
                        continue
        except OSError:
            continue
    return False


def list_mp3s(root: Path) -> list[Path]:
    files = [path for path in root.rglob("*") if is_mp3(path)]
    files.sort(key=lambda path: str(path.relative_to(root)).casefold())
    return files


def list_folder_entries(root: Path, folder: Path) -> list[dict]:
    entries: list[dict] = []
    try:
        children = sorted(folder.iterdir(), key=lambda path: path.name.casefold())
    except OSError as exc:
        log(f"WARN cannot list folder={folder} error={exc}")
        return entries
    if folder.resolve() == root.resolve():
        entries.append({"kind": "all", "label": "[TODAS LAS PISTAS]", "path": root})
    for child in children:
        if child.is_dir() and folder_has_mp3(child):
            entries.append({"kind": "dir", "label": child.name, "path": child})
        elif is_mp3(child):
            tags = read_tags(child)
            label = tags["title"]
            if tags["artist"]:
                label = f"{tags['artist']} - {label}"
            entries.append({"kind": "track", "label": label, "path": child, "tags": tags})
    return entries


def next_queue_index(current: int, length: int, direction: int, shuffle: bool, repeat: str) -> int | None:
    if length <= 0:
        return None
    if repeat == "ONE" and direction >= 0:
        return current
    if shuffle and direction >= 0 and length > 1:
        choices = [index for index in range(length) if index != current]
        return random.choice(choices)
    nxt = current + (1 if direction >= 0 else -1)
    if 0 <= nxt < length:
        return nxt
    if repeat == "ALL" or direction < 0:
        return nxt % length
    return None
