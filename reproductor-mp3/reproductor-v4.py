#!/usr/bin/python3
"""Reproductor MP3 v4 TEKKO ONE.

Parte de v3, que sigue intacta como versión aprobada. Añade volumen
guardado, carátula e interfaz con los colores de la consola.
La carátula se decodifica con libjpeg-turbo y libpng: en esta consola
libSDL2 no exporta SDL_RWseek y SDL2_image no carga.
L2/R2 siguen sin asignar: el log del reproductor no confirmó esos índices.
"""
from __future__ import annotations

import ctypes
import glob
import json
import os
import random
import re
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

SDL_INIT_TIMER = 0x00000001
SDL_INIT_AUDIO = 0x00000010
SDL_INIT_VIDEO = 0x00000020
SDL_INIT_JOYSTICK = 0x00000200
SDL_INIT_GAMECONTROLLER = 0x00002000
SDL_INIT_EVENTS = 0x00004000
SDL_WINDOW_FULLSCREEN_DESKTOP = 0x00001001
SDL_RENDERER_SOFTWARE = 0x00000001
SDL_QUIT = 0x00000100
SDL_KEYDOWN = 0x00000300
SDL_JOYAXISMOTION = 0x00000600
SDL_JOYHATMOTION = 0x00000602
SDL_JOYBUTTONDOWN = 0x00000605
SDL_CONTROLLERBUTTONDOWN = 0x00000651
MIX_INIT_MP3 = 0x00000008
AUDIO_S16SYS = 0x8010

# Mapa raw confirmado en hardware. SELECT=8 está observado en evtest/RetroArch.
# No se asignan L2/R2 ni otros índices no confirmados: se registran como UNMAPPED.
BTN_A = 0
BTN_B = 1
BTN_X = 2
BTN_Y = 3
BTN_L1 = 4
BTN_R1 = 5
BTN_START = 6
BTN_SELECT = 8
BTN_UP = 13
BTN_DOWN = 14
BTN_LEFT = 15
BTN_RIGHT = 16

RAW_ACTIONS = {
    BTN_A: "A",
    BTN_B: "B",
    BTN_X: "X",
    BTN_Y: "Y",
    BTN_L1: "L1",
    BTN_R1: "R1",
    BTN_START: "START",
    BTN_SELECT: "SELECT",
    BTN_UP: "DPAD_UP",
    BTN_DOWN: "DPAD_DOWN",
    BTN_LEFT: "DPAD_LEFT",
    BTN_RIGHT: "DPAD_RIGHT",
}

REPEAT_CYCLE = ("OFF", "ALL", "ONE")
SLEEP_CYCLE = (0, 15, 30, 60)
SLEEP_HOLD_SECONDS = 0.7
SCREEN_OFF_HOLD_SECONDS = 0.7
SEEK_STEP = 10.0
STATE_NAME = "reproductor-v4.state.json"
CONTEXT_NAME = "reproductor-v4-contexto.log"
LCD_BACKLIGHT_PATH = Path("/sys/devices/virtual/disp/disp/attr/lcd_bl")
DEFAULT_BACKLIGHT = 179
MIN_WAKE_BACKLIGHT = 20
COVER_MAX_BYTES = 1500000
COVER_MAX_SIDE = 2048
SDL_PIXELFORMAT_RGB24 = 0x17101803
PNG_IMAGE_VERSION = 1
PNG_FORMAT_RGB = 0x02
TJPF_RGB = 0
COLOR_BG = (18, 28, 26)
COLOR_PANEL = (28, 46, 42)
COLOR_ACCENT = (125, 194, 147)
COLOR_TEXT = (228, 235, 232)
COLOR_MUTED = (156, 176, 168)
COLOR_SELECT = (36, 68, 58)
VOLUME_MIN = 0
VOLUME_MAX = 100
VOLUME_STEP = 5
# Hardware Master is 0-63; TEKKO system scale is raw 0-48 mapped to 0-100%
# (matches /storage/.config/tekko-audio-vol.sh).
VOLUME_READBACK_SLACK = 1
SYSTEM_VOL_TARGET_PATH = Path("/run/tekko-audio.target")
H2W_STATE_PATH = Path("/sys/class/switch/h2w/state")
SYSTEM_VOL_RAW_MAX = 48
CODEC_MASTER_RAW_MAX = 63

GLYPHS = {
    "A": (14, 17, 17, 31, 17, 17, 17), "B": (30, 17, 17, 30, 17, 17, 30),
    "C": (14, 17, 16, 16, 16, 17, 14), "D": (30, 17, 17, 17, 17, 17, 30),
    "E": (31, 16, 16, 30, 16, 16, 31), "F": (31, 16, 16, 30, 16, 16, 16),
    "G": (14, 17, 16, 23, 17, 17, 15), "H": (17, 17, 17, 31, 17, 17, 17),
    "I": (14, 4, 4, 4, 4, 4, 14), "J": (7, 2, 2, 2, 18, 18, 12),
    "K": (17, 18, 20, 24, 20, 18, 17), "L": (16, 16, 16, 16, 16, 16, 31),
    "M": (17, 27, 21, 21, 17, 17, 17), "N": (17, 25, 25, 21, 19, 19, 17),
    "O": (14, 17, 17, 17, 17, 17, 14), "P": (30, 17, 17, 30, 16, 16, 16),
    "Q": (14, 17, 17, 17, 21, 18, 13), "R": (30, 17, 17, 30, 20, 18, 17),
    "S": (15, 16, 16, 14, 1, 1, 30), "T": (31, 4, 4, 4, 4, 4, 4),
    "U": (17, 17, 17, 17, 17, 17, 14), "V": (17, 17, 17, 17, 17, 10, 4),
    "W": (17, 17, 17, 21, 21, 21, 10), "X": (17, 17, 10, 4, 10, 17, 17),
    "Y": (17, 17, 10, 4, 4, 4, 4), "Z": (31, 1, 2, 4, 8, 16, 31),
    "0": (14, 17, 19, 21, 25, 17, 14), "1": (4, 12, 4, 4, 4, 4, 14),
    "2": (14, 17, 1, 2, 4, 8, 31), "3": (30, 1, 1, 14, 1, 1, 30),
    "4": (2, 6, 10, 18, 31, 2, 2), "5": (31, 16, 16, 30, 1, 1, 30),
    "6": (14, 16, 16, 30, 17, 17, 14), "7": (31, 1, 2, 4, 8, 8, 8),
    "8": (14, 17, 17, 14, 17, 17, 14), "9": (14, 17, 17, 15, 1, 1, 14),
    " ": (0, 0, 0, 0, 0, 0, 0), ".": (0, 0, 0, 0, 0, 12, 12),
    ",": (0, 0, 0, 0, 4, 4, 8), "-": (0, 0, 0, 31, 0, 0, 0),
    "_": (0, 0, 0, 0, 0, 0, 31), ":": (0, 12, 12, 0, 12, 12, 0),
    "/": (1, 2, 2, 4, 8, 8, 16), "(": (2, 4, 8, 8, 8, 4, 2),
    ")": (8, 4, 2, 2, 2, 4, 8), "?": (14, 17, 1, 2, 4, 0, 4),
    "'": (4, 4, 2, 0, 0, 0, 0), "+": (0, 4, 4, 31, 4, 4, 0),
    "%": (25, 26, 4, 8, 19, 3, 0), "[": (14, 8, 8, 8, 8, 8, 14),
    "]": (14, 2, 2, 2, 2, 2, 14), ">": (16, 8, 4, 2, 4, 8, 16),
    "<": (1, 2, 4, 8, 4, 2, 1), "*": (0, 17, 10, 4, 10, 17, 0),
}


class SDLVersion(ctypes.Structure):
    _fields_ = [("major", ctypes.c_uint8), ("minor", ctypes.c_uint8), ("patch", ctypes.c_uint8)]


class SDLRect(ctypes.Structure):
    _fields_ = [("x", ctypes.c_int), ("y", ctypes.c_int), ("w", ctypes.c_int), ("h", ctypes.c_int)]


class ControllerButton(ctypes.Structure):
    _fields_ = [
        ("type", ctypes.c_uint32), ("timestamp", ctypes.c_uint32), ("which", ctypes.c_int32),
        ("button", ctypes.c_uint8), ("state", ctypes.c_uint8),
        ("padding1", ctypes.c_uint8), ("padding2", ctypes.c_uint8),
    ]


class JoyButton(ctypes.Structure):
    _fields_ = [
        ("type", ctypes.c_uint32), ("timestamp", ctypes.c_uint32), ("which", ctypes.c_int32),
        ("button", ctypes.c_uint8), ("state", ctypes.c_uint8),
        ("padding1", ctypes.c_uint8), ("padding2", ctypes.c_uint8),
    ]


class JoyHat(ctypes.Structure):
    _fields_ = [
        ("type", ctypes.c_uint32), ("timestamp", ctypes.c_uint32), ("which", ctypes.c_int32),
        ("hat", ctypes.c_uint8), ("value", ctypes.c_uint8),
        ("padding1", ctypes.c_uint8), ("padding2", ctypes.c_uint8),
    ]


class JoyAxis(ctypes.Structure):
    _fields_ = [
        ("type", ctypes.c_uint32), ("timestamp", ctypes.c_uint32), ("which", ctypes.c_int32),
        ("axis", ctypes.c_uint8), ("padding1", ctypes.c_uint8),
        ("padding2", ctypes.c_uint8), ("padding3", ctypes.c_uint8), ("value", ctypes.c_int16),
    ]


class PngImage(ctypes.Structure):
    _fields_ = [
        ("opaque", ctypes.c_void_p),
        ("version", ctypes.c_uint32),
        ("width", ctypes.c_uint32),
        ("height", ctypes.c_uint32),
        ("format", ctypes.c_uint32),
        ("flags", ctypes.c_uint32),
        ("colormap_entries", ctypes.c_uint32),
        ("warning_or_error", ctypes.c_uint32),
        ("message", ctypes.c_char * 64),
    ]


class SDLEvent(ctypes.Union):
    _fields_ = [
        ("type", ctypes.c_uint32), ("cbutton", ControllerButton), ("jbutton", JoyButton),
        ("jhat", JoyHat), ("jaxis", JoyAxis), ("padding", ctypes.c_uint8 * 56),
    ]


def log(message: str) -> None:
    print(f"[reproductor-v4] {message}", file=sys.stderr, flush=True)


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


# MPEG Layer III bitrates (kbps). Index 0 and 15 are invalid.
_MP3_BITRATE_V1_L3 = (0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320, 0)
_MP3_BITRATE_V2_L3 = (0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160, 0)
_MP3_SAMPLE_RATES = {
    3: (44100, 48000, 32000),  # MPEG-1
    2: (22050, 24000, 16000),  # MPEG-2
    0: (11025, 12000, 8000),   # MPEG-2.5
}


def _id3v2_size(header: bytes) -> int:
    if len(header) < 10 or header[:3] != b"ID3":
        return 0
    return 10 + _synchsafe(header[6:10])


def estimate_mp3_duration(path: Path) -> float | None:
    """Estimate duration from the file, without calling SDL_mixer.

    Mix_MusicDuration/Mix_GetMusicPosition on this firmware stall the audio
    thread when queried during playback, so the progress bar uses this value
    plus a monotonic clock.
    """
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


def _synchsafe(raw: bytes) -> int:
    return (raw[0] << 21) | (raw[1] << 14) | (raw[2] << 7) | raw[3]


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


def write_context_log(path: Path, lines: list[str]) -> None:
    try:
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        log(f"context log written path={path}")
    except OSError as exc:
        log(f"WARN context log not written: {exc}")


def saved_volume_target(data: dict) -> int | None:
    value = data.get("volume")
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    if value < VOLUME_MIN or value > VOLUME_MAX:
        return None
    return int(value)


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
    try:
        for item in folder.rglob("*"):
            if is_mp3(item):
                return True
    except OSError:
        return False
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


def load_state(path: Path) -> dict:
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError) as exc:
        log(f"WARN state unreadable: {exc}")
        return {}


def save_state(path: Path, payload: dict) -> None:
    try:
        path.write_text(json.dumps(payload, ensure_ascii=True, indent=2), encoding="utf-8")
        log(f"state saved path={path}")
    except OSError as exc:
        log(f"WARN state not saved: {exc}")


def read_system_volume_raw(path: Path = SYSTEM_VOL_TARGET_PATH) -> int | None:
    try:
        raw_text = path.read_text(encoding="utf-8").strip()
    except OSError:
        return None
    if not raw_text.isdigit():
        return None
    value = int(raw_text)
    if 0 <= value <= SYSTEM_VOL_RAW_MAX:
        return value
    return None


def percent_to_system_raw(percent: int) -> int:
    pct = max(VOLUME_MIN, min(VOLUME_MAX, int(percent)))
    raw = (pct * SYSTEM_VOL_RAW_MAX + 50) // 100
    return max(0, min(SYSTEM_VOL_RAW_MAX, raw))


def system_raw_to_percent(raw_value: int) -> int:
    clamped = max(0, min(SYSTEM_VOL_RAW_MAX, int(raw_value)))
    return max(0, min(100, (clamped * 100 + (SYSTEM_VOL_RAW_MAX // 2)) // SYSTEM_VOL_RAW_MAX))


def read_h2w_state(path: Path = H2W_STATE_PATH) -> str | None:
    try:
        value = path.read_text(encoding="utf-8").strip()
    except OSError:
        return None
    return value if value in ("0", "1", "2") else None


def read_backlight(path: Path = LCD_BACKLIGHT_PATH) -> int | None:
    try:
        raw = path.read_text(encoding="utf-8").strip()
    except OSError:
        return None
    if not raw.isdigit():
        return None
    value = int(raw)
    return value if 0 <= value <= 255 else None


def write_backlight(value: int, path: Path = LCD_BACKLIGHT_PATH) -> bool:
    clamped = max(0, min(255, int(value)))
    try:
        path.write_text(f"{clamped}\n", encoding="utf-8")
        return True
    except OSError as exc:
        log(f"WARN backlight write failed value={clamped}: {exc}")
        return False


def prime_audio_route(h2w_path: Path = H2W_STATE_PATH) -> str | None:
    state = read_h2w_state(h2w_path)
    if state is None:
        return None
    try:
        if state in ("1", "2"):
            # Allwinner A33 codec ignores cset spk if already spk; toggle headset->spk
            # while PCM is open to wake the speaker amp without touching ALSA switches.
            subprocess.run(
                ["amixer", "-c", "0", "cset", "name=Speaker Function", "headset"],
                capture_output=True, text=True, timeout=2, check=False,
            )
            subprocess.run(
                ["amixer", "-c", "0", "cset", "name=Speaker Function", "spk"],
                capture_output=True, text=True, timeout=2, check=False,
            )
            log(f"audio route primed h2w={state} transition=headset->spk")
            return "spk"
        subprocess.run(
            ["amixer", "-c", "0", "cset", "name=Speaker Function", "headset"],
            capture_output=True, text=True, timeout=2, check=False,
        )
        log("audio route aligned h2w=0 target=headset")
        return "headset"
    except (OSError, subprocess.SubprocessError) as exc:
        log(f"WARN audio route prime failed h2w={state}: {exc}")
        return None


def write_system_volume_raw(raw_value: int, path: Path = SYSTEM_VOL_TARGET_PATH) -> bool:
    if not path.exists():
        return False
    clamped = max(0, min(SYSTEM_VOL_RAW_MAX, int(raw_value)))
    tmp = path.with_name(f".{path.name}.tmp.{os.getpid()}")
    try:
        tmp.write_text(f"{clamped}\n", encoding="utf-8")
        tmp.replace(path)
        return True
    except OSError as exc:
        log(f"WARN system target not updated: {exc}")
        try:
            tmp.unlink(missing_ok=True)
        except OSError:
            pass
        return False


def read_master_raw() -> int | None:
    try:
        result = subprocess.run(
            ["amixer", "-c", "0", "cget", "name=Master Playback Volume"],
            capture_output=True, text=True, timeout=2, check=True,
        )
        text = (result.stdout or "") + "\n" + (result.stderr or "")
        match = re.search(r":\s*values=(\d+)", text)
        return int(match.group(1)) if match else None
    except (OSError, subprocess.SubprocessError, ValueError):
        return None


def write_master_raw(raw_value: int) -> int | None:
    clamped = max(0, min(SYSTEM_VOL_RAW_MAX, int(raw_value)))
    try:
        subprocess.run(
            ["amixer", "-c", "0", "cset", "name=Master Playback Volume", str(clamped)],
            capture_output=True, text=True, timeout=2, check=True,
        )
        actual_raw = read_master_raw()
        if actual_raw is None:
            log(f"ERROR volume readback unavailable after cset raw={clamped}")
            return None
        log(f"volume cset raw={clamped} readback_raw={actual_raw} ({system_raw_to_percent(actual_raw)}%)")
        return actual_raw
    except (OSError, subprocess.SubprocessError) as exc:
        log(f"ERROR changing volume raw={clamped}: {exc}")
        return None


def read_master_percent() -> int | None:
    raw = read_master_raw()
    if raw is not None:
        return system_raw_to_percent(raw)
    try:
        result = subprocess.run(
            ["amixer", "-c", "0", "sget", "Master"],
            capture_output=True, text=True, timeout=2, check=True,
        )
        text = (result.stdout or "") + "\n" + (result.stderr or "")
        match = re.search(r"\[(\d{1,3})%\]", text)
        return int(match.group(1)) if match else None
    except (OSError, subprocess.SubprocessError, ValueError):
        return None


def write_master_percent(value: int) -> int | None:
    actual_raw = write_master_raw(percent_to_system_raw(value))
    return system_raw_to_percent(actual_raw) if actual_raw is not None else None


def clamp_volume_step(value: int) -> int:
    stepped = (int(value) // VOLUME_STEP) * VOLUME_STEP
    return max(VOLUME_MIN, min(VOLUME_MAX, stepped))


def next_volume_target(current_target: int, delta: int) -> int:
    return max(VOLUME_MIN, min(VOLUME_MAX, int(current_target) + int(delta)))


def volume_target_from_readback(readback: int, previous_target: int | None) -> int:
    readback = max(VOLUME_MIN, min(VOLUME_MAX, int(readback)))
    if previous_target is not None and abs(readback - int(previous_target)) <= VOLUME_READBACK_SLACK:
        return int(previous_target)
    return readback


def displayed_volume(target: int | None, readback: int | None) -> int | None:
    if target is not None:
        return target
    return readback


def same_track(left: Path | None, right: Path | None) -> bool:
    if left is None or right is None:
        return False
    try:
        return left.resolve() == right.resolve()
    except OSError:
        return left == right


def should_open_now_without_restart(current: Path | None, state: str, selected: Path) -> bool:
    return same_track(current, selected) and state in ("PLAY", "PAUSE")


def next_sleep_minutes(current: int) -> int:
    try:
        index = SLEEP_CYCLE.index(int(current))
    except ValueError:
        index = 0
    return SLEEP_CYCLE[(index + 1) % len(SLEEP_CYCLE)]


def sleep_expired(deadline: float, now: float) -> bool:
    return deadline > 0 and now >= deadline


def y_release_action(held_seconds: float) -> str:
    return "sleep" if held_seconds >= SLEEP_HOLD_SECONDS else "repeat"


def x_release_action(held_seconds: float) -> str:
    return "screen_off" if held_seconds >= SCREEN_OFF_HOLD_SECONDS else "shuffle"


def set_master_percent(value: int) -> int | None:
    return write_master_percent(clamp_volume_step(value))


def sdl_error(sdl: ctypes.CDLL) -> str:
    raw = sdl.SDL_GetError()
    return raw.decode("utf-8", "replace") if raw else "sin error SDL"


def load_library(label: str, names: tuple[str, ...], patterns: tuple[str, ...]) -> tuple[ctypes.CDLL, str]:
    paths: list[str] = []
    for base in ("/usr/lib", "/lib", "/usr/lib/arm-linux-gnueabihf", "/lib/arm-linux-gnueabihf"):
        for name in names:
            candidate = os.path.join(base, name)
            if os.path.exists(candidate) and candidate not in paths:
                paths.append(candidate)
    for pattern in patterns:
        for candidate in sorted(glob.glob(pattern)):
            if candidate not in paths:
                paths.append(candidate)
    failures = []
    for candidate in paths:
        try:
            # SDL2_image necesita los símbolos de SDL2 ya cargados en el proceso.
            mode = getattr(ctypes, "RTLD_GLOBAL", 0)
            return ctypes.CDLL(candidate, mode=mode), candidate
        except OSError as exc:
            failures.append(f"{candidate}: {exc}")
    raise RuntimeError(f"No se pudo cargar {label}: {failures or paths}")


def bind_optional(lib: ctypes.CDLL, name: str, argtypes, restype):
    try:
        func = getattr(lib, name)
    except AttributeError:
        log(f"WARN optional symbol missing: {name}")
        return None
    func.argtypes = argtypes
    func.restype = restype
    log(f"optional symbol ready: {name}")
    return func


def bind_sdl(sdl: ctypes.CDLL) -> None:
    sdl.SDL_Init.argtypes = [ctypes.c_uint32]
    sdl.SDL_Init.restype = ctypes.c_int
    sdl.SDL_GetError.restype = ctypes.c_char_p
    sdl.SDL_ClearError.argtypes = []
    sdl.SDL_GetCurrentVideoDriver.restype = ctypes.c_char_p
    sdl.SDL_GetCurrentAudioDriver.restype = ctypes.c_char_p
    sdl.SDL_GetVersion.argtypes = [ctypes.POINTER(SDLVersion)]
    sdl.SDL_CreateWindow.argtypes = [
        ctypes.c_char_p, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint32,
    ]
    sdl.SDL_CreateWindow.restype = ctypes.c_void_p
    sdl.SDL_DestroyWindow.argtypes = [ctypes.c_void_p]
    sdl.SDL_CreateRenderer.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_uint32]
    sdl.SDL_CreateRenderer.restype = ctypes.c_void_p
    sdl.SDL_DestroyRenderer.argtypes = [ctypes.c_void_p]
    sdl.SDL_GetRendererOutputSize.argtypes = [
        ctypes.c_void_p, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int),
    ]
    sdl.SDL_SetRenderDrawColor.argtypes = [
        ctypes.c_void_p, ctypes.c_uint8, ctypes.c_uint8, ctypes.c_uint8, ctypes.c_uint8,
    ]
    sdl.SDL_RenderClear.argtypes = [ctypes.c_void_p]
    sdl.SDL_RenderFillRect.argtypes = [ctypes.c_void_p, ctypes.POINTER(SDLRect)]
    sdl.SDL_RenderCopy.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(SDLRect)]
    sdl.SDL_RenderCopy.restype = ctypes.c_int
    sdl.SDL_CreateTextureFromSurface.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    sdl.SDL_CreateTextureFromSurface.restype = ctypes.c_void_p
    sdl.SDL_CreateRGBSurfaceWithFormatFrom.argtypes = [
        ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint32,
    ]
    sdl.SDL_CreateRGBSurfaceWithFormatFrom.restype = ctypes.c_void_p
    sdl.SDL_DestroyTexture.argtypes = [ctypes.c_void_p]
    sdl.SDL_FreeSurface.argtypes = [ctypes.c_void_p]
    sdl.SDL_RWFromConstMem.argtypes = [ctypes.c_void_p, ctypes.c_int]
    sdl.SDL_RWFromConstMem.restype = ctypes.c_void_p
    sdl.SDL_RenderPresent.argtypes = [ctypes.c_void_p]
    sdl.SDL_PollEvent.argtypes = [ctypes.POINTER(SDLEvent)]
    sdl.SDL_PollEvent.restype = ctypes.c_int
    sdl.SDL_FlushEvents.argtypes = [ctypes.c_uint32, ctypes.c_uint32]
    sdl.SDL_Delay.argtypes = [ctypes.c_uint32]
    sdl.SDL_NumJoysticks.restype = ctypes.c_int
    sdl.SDL_IsGameController.argtypes = [ctypes.c_int]
    sdl.SDL_IsGameController.restype = ctypes.c_int
    sdl.SDL_JoystickNameForIndex.argtypes = [ctypes.c_int]
    sdl.SDL_JoystickNameForIndex.restype = ctypes.c_char_p
    sdl.SDL_JoystickOpen.argtypes = [ctypes.c_int]
    sdl.SDL_JoystickOpen.restype = ctypes.c_void_p
    sdl.SDL_JoystickClose.argtypes = [ctypes.c_void_p]
    sdl.SDL_JoystickNumButtons.argtypes = [ctypes.c_void_p]
    sdl.SDL_JoystickNumButtons.restype = ctypes.c_int
    sdl.SDL_JoystickNumAxes.argtypes = [ctypes.c_void_p]
    sdl.SDL_JoystickNumAxes.restype = ctypes.c_int
    sdl.SDL_JoystickNumHats.argtypes = [ctypes.c_void_p]
    sdl.SDL_JoystickNumHats.restype = ctypes.c_int
    sdl.SDL_JoystickUpdate.argtypes = []
    sdl.SDL_JoystickGetButton.argtypes = [ctypes.c_void_p, ctypes.c_int]
    sdl.SDL_JoystickGetButton.restype = ctypes.c_uint8
    sdl.SDL_JoystickGetAxis.argtypes = [ctypes.c_void_p, ctypes.c_int]
    sdl.SDL_JoystickGetAxis.restype = ctypes.c_int16
    sdl.SDL_JoystickGetHat.argtypes = [ctypes.c_void_p, ctypes.c_int]
    sdl.SDL_JoystickGetHat.restype = ctypes.c_uint8
    sdl.SDL_Quit.argtypes = []


def bind_mixer(mixer: ctypes.CDLL) -> dict:
    mixer.Mix_Init.argtypes = [ctypes.c_int]
    mixer.Mix_Init.restype = ctypes.c_int
    mixer.Mix_Quit.argtypes = []
    mixer.Mix_OpenAudio.argtypes = [ctypes.c_int, ctypes.c_uint16, ctypes.c_int, ctypes.c_int]
    mixer.Mix_OpenAudio.restype = ctypes.c_int
    mixer.Mix_LoadMUS.argtypes = [ctypes.c_char_p]
    mixer.Mix_LoadMUS.restype = ctypes.c_void_p
    mixer.Mix_PlayMusic.argtypes = [ctypes.c_void_p, ctypes.c_int]
    mixer.Mix_PlayMusic.restype = ctypes.c_int
    mixer.Mix_PlayingMusic.restype = ctypes.c_int
    mixer.Mix_PausedMusic.restype = ctypes.c_int
    mixer.Mix_PauseMusic.argtypes = []
    mixer.Mix_ResumeMusic.argtypes = []
    mixer.Mix_HaltMusic.argtypes = []
    mixer.Mix_FreeMusic.argtypes = [ctypes.c_void_p]
    mixer.Mix_CloseAudio.argtypes = []
    mixer.Mix_VolumeMusic.argtypes = [ctypes.c_int]
    mixer.Mix_VolumeMusic.restype = ctypes.c_int
    mixer.Mix_Linked_Version.restype = ctypes.POINTER(SDLVersion)
    return {
        "position": bind_optional(mixer, "Mix_GetMusicPosition", [ctypes.c_void_p], ctypes.c_double),
        "duration": bind_optional(mixer, "Mix_MusicDuration", [ctypes.c_void_p], ctypes.c_double),
        "seek": bind_optional(mixer, "Mix_SetMusicPosition", [ctypes.c_double], ctypes.c_int),
    }


def draw_text(sdl, renderer, text: str, x: int, y: int, scale: int, right: int) -> None:
    for char in text:
        for row, bits in enumerate(GLYPHS.get(char, GLYPHS["?"])):
            for col in range(5):
                if bits & (1 << (4 - col)):
                    px = x + col * scale
                    if 0 <= px < right:
                        sdl.SDL_RenderFillRect(renderer, ctypes.byref(SDLRect(px, y + row * scale, scale, scale)))
        x += 6 * scale


def fit_text(sdl, renderer, text: str, x: int, y: int, max_w: int, max_h: int, right: int) -> None:
    if max_w < 6 or max_h < 7:
        return
    scale = max(1, min(4, max_w // max(6, len(text) * 6), max_h // 7))
    clipped = text[: max(1, max_w // (6 * scale))]
    draw_text(sdl, renderer, clipped, x, y, scale, right)


def fill(sdl, renderer, x: int, y: int, w: int, h: int, color: tuple[int, int, int]) -> None:
    sdl.SDL_SetRenderDrawColor(renderer, color[0], color[1], color[2], 255)
    sdl.SDL_RenderFillRect(renderer, ctypes.byref(SDLRect(x, y, w, h)))


class Player:
    def __init__(self, root: Path, state_path: Path):
        self.root = root.resolve()
        self.state_path = state_path
        self.folder = self.root
        self.view = "library"
        self.entries: list[dict] = []
        self.selected = 0
        self.queue: list[Path] = []
        self.queue_index = 0
        self.current: Path | None = None
        self.tags = {"title": "", "artist": "", "album": ""}
        self.state = "STOP"
        self.shuffle = False
        self.repeat = "OFF"
        self.volume: int | None = None
        self.volume_target: int | None = None
        self.volume_raw: int | None = None
        self.next_label = ""
        self.music = None
        self.track_started = 0.0
        self.pause_started = 0.0
        self.paused_total = 0.0
        self.seek_supported = False
        self.all_mode = False
        self.duration: float | None = None
        self.sleep_minutes = 0
        self.sleep_deadline = 0.0
        self.screen_off = False
        self.saved_backlight: int | None = None

    def refresh_entries(self) -> None:
        if self.all_mode:
            tracks = list_mp3s(self.root)
            self.entries = []
            for path in tracks:
                tags = read_tags(path)
                label = tags["title"]
                if tags["artist"]:
                    label = f"{tags['artist']} - {label}"
                self.entries.append({"kind": "track", "label": label, "path": path, "tags": tags})
        else:
            self.entries = list_folder_entries(self.root, self.folder)
        if not self.entries:
            self.selected = 0
        else:
            self.selected = max(0, min(self.selected, len(self.entries) - 1))

    def relative(self, path: Path) -> str:
        try:
            return str(path.resolve().relative_to(self.root)).replace("\\", "/")
        except ValueError:
            return path.name

    def restore_from_state(self) -> Path | None:
        data = load_state(self.state_path)
        if not data:
            return None
        self.shuffle = bool(data.get("shuffle"))
        repeat = str(data.get("repeat", "OFF")).upper()
        self.repeat = repeat if repeat in REPEAT_CYCLE else "OFF"
        folder_rel = str(data.get("folder") or "")
        folder = (self.root / folder_rel).resolve() if folder_rel else self.root
        if folder.is_dir() and str(folder).startswith(str(self.root)):
            self.folder = folder
        self.all_mode = bool(data.get("all_mode"))
        self.refresh_entries()
        selected = data.get("selected")
        if isinstance(selected, int):
            self.selected = selected
            self.refresh_entries()
        track_rel = str(data.get("track") or "")
        if track_rel:
            track = (self.root / track_rel).resolve()
            if is_mp3(track):
                log(f"resume candidate track={track}")
                return track
        return None

    def snapshot_state(self) -> dict:
        return {
            "folder": "" if self.folder == self.root else self.relative(self.folder),
            "all_mode": self.all_mode,
            "selected": self.selected,
            "track": self.relative(self.current) if self.current else "",
            "shuffle": self.shuffle,
            "repeat": self.repeat,
            "view": self.view,
            "volume": self.volume_target,
        }


def run(root: Path) -> int:
    app_dir = Path(__file__).resolve().parent
    state_path = app_dir / STATE_NAME
    sdl, sdl_path = load_library(
        "SDL2", ("libSDL2-2.0.so", "libSDL2.so"), ("/usr/lib/libSDL2*.so*", "/lib/libSDL2*.so*"),
    )
    mixer, mixer_path = load_library(
        "SDL2_mixer",
        ("libSDL2_mixer-2.0.so", "libSDL2_mixer.so"),
        ("/usr/lib/libSDL2_mixer*.so*", "/usr/lib/*/libSDL2_mixer*.so*", "/lib/libSDL2_mixer*.so*"),
    )
    log(f"SDL2={sdl_path} SDL2_mixer={mixer_path}")
    bind_sdl(sdl)
    optional = bind_mixer(mixer)
    cover_libs = bind_cover_libs()
    image_probe = "no-probado"
    try:
        ctypes.CDLL("/usr/lib/libSDL2_image-2.0.so.0")
        image_probe = "cargo"
    except OSError as exc:
        image_probe = str(exc)
    write_context_log(app_dir / CONTEXT_NAME, [
        "reproductor-v4 contexto",
        f"python={sys.version.split()[0]}",
        f"sdl2={sdl_path}",
        f"sdl2_mixer={mixer_path}",
        f"libjpeg={cover_libs['jpeg_path'] or 'no'}",
        f"libpng={cover_libs['png_path'] or 'no'}",
        f"sdl2_image={image_probe}",
        "cover_decoder=libjpeg+libpng",
        "l2_r2=unmapped",
    ])
    player = Player(root, state_path)
    player.seek_supported = optional["seek"] is not None
    resume_track = player.restore_from_state()
    player.refresh_entries()
    all_tracks = list_mp3s(root)
    log(f"library root={root} tracks={len(all_tracks)} folder={player.folder}")
    if not all_tracks:
        raise RuntimeError(f"No hay MP3 bajo {root}")

    flags = (
        SDL_INIT_TIMER | SDL_INIT_AUDIO | SDL_INIT_VIDEO
        | SDL_INIT_JOYSTICK | SDL_INIT_GAMECONTROLLER | SDL_INIT_EVENTS
    )
    if sdl.SDL_Init(flags) != 0:
        raise RuntimeError(f"SDL_Init: {sdl_error(sdl)}")

    window = renderer = joystick = None
    cover_texture = None
    mixer_open = mixer_init = False
    exit_reason = "normal"
    initial_master = None
    try:
        version = SDLVersion()
        sdl.SDL_GetVersion(ctypes.byref(version))
        log(f"SDL version={version.major}.{version.minor}.{version.patch}")
        linked = mixer.Mix_Linked_Version()
        if linked:
            log(f"SDL_mixer linked={linked.contents.major}.{linked.contents.minor}.{linked.contents.patch}")
        for index in range(sdl.SDL_NumJoysticks()):
            name_raw = sdl.SDL_JoystickNameForIndex(index)
            name = name_raw.decode("utf-8", "replace") if name_raw else "?"
            log(f"joystick[{index}]={name!r} game_controller={bool(sdl.SDL_IsGameController(index))}")
            if joystick is None:
                joystick = sdl.SDL_JoystickOpen(index)
        if not joystick:
            log("WARN raw joystick unavailable")

        codecs = mixer.Mix_Init(MIX_INIT_MP3)
        mixer_init = True
        log(f"Mix_Init=0x{codecs:x}")
        if (codecs & MIX_INIT_MP3) == 0:
            raise RuntimeError(f"MP3 decoder missing: {sdl_error(sdl)}")
        if mixer.Mix_OpenAudio(44100, AUDIO_S16SYS, 2, 4096) != 0:
            raise RuntimeError(f"Mix_OpenAudio: {sdl_error(sdl)}")
        mixer_open = True
        driver = sdl.SDL_GetCurrentAudioDriver()
        log(f"audio_driver={driver.decode() if driver else 'none'}")
        previous = mixer.Mix_VolumeMusic(128)
        log(f"Mix_VolumeMusic=128 previous={previous}")

        window = sdl.SDL_CreateWindow(
            b"Reproductor MP3 TEKKO v4", 0x1FFF0000, 0x1FFF0000, 640, 480, SDL_WINDOW_FULLSCREEN_DESKTOP,
        )
        if not window:
            raise RuntimeError(f"SDL_CreateWindow: {sdl_error(sdl)}")
        renderer = sdl.SDL_CreateRenderer(window, -1, SDL_RENDERER_SOFTWARE)
        if not renderer:
            raise RuntimeError(f"SDL_CreateRenderer: {sdl_error(sdl)}")
        width, height = ctypes.c_int(), ctypes.c_int()
        sdl.SDL_GetRendererOutputSize(renderer, ctypes.byref(width), ctypes.byref(height))
        video = sdl.SDL_GetCurrentVideoDriver()
        log(f"window={width.value}x{height.value} video={video.decode() if video else 'none'}")
        sdl.SDL_Delay(350)
        sdl.SDL_FlushEvents(SDL_QUIT, SDL_CONTROLLERBUTTONDOWN)

        prime_audio_route()
        initial_raw = read_master_raw()
        log(
            f"Master after SDL/mixer open raw={initial_raw} ({system_raw_to_percent(initial_raw)}%)"
            if initial_raw is not None else "WARN Master volume unavailable after audio open"
        )
        system_raw = read_system_volume_raw()
        if system_raw is not None:
            restored_raw = write_master_raw(system_raw)
            effective_raw = restored_raw if restored_raw is not None else system_raw
            pct = system_raw_to_percent(effective_raw)
            player.volume_raw = effective_raw
            player.volume = pct
            player.volume_target = pct
            log(f"system volume restored raw={effective_raw} pct={pct}%")
        else:
            # Fallback sin Parche Audio v3.1: SDL/ALSA baja Master a 0 al abrir.
            if initial_raw is None or initial_raw < 2:
                default_raw = percent_to_system_raw(10)
                restored_raw = write_master_raw(default_raw)
                effective_raw = restored_raw if restored_raw is not None else default_raw
                log(f"session Master reset to raw={effective_raw} ({system_raw_to_percent(effective_raw)}%)")
            else:
                effective_raw = initial_raw
            player.volume_raw = effective_raw
            player.volume = system_raw_to_percent(effective_raw)
            player.volume_target = player.volume
            saved_volume = saved_volume_target(load_state(state_path))
            if saved_volume is not None:
                restored_raw = write_master_raw(percent_to_system_raw(saved_volume))
                effective_raw = restored_raw if restored_raw is not None else percent_to_system_raw(saved_volume)
                player.volume_raw = effective_raw
                player.volume = system_raw_to_percent(effective_raw)
                player.volume_target = saved_volume
                log(f"saved volume restored target={saved_volume}% raw={effective_raw} readback={player.volume}%")
        log(f"session Master volume={player.volume}% target={player.volume_target}% raw={player.volume_raw}")

        button_count = sdl.SDL_JoystickNumButtons(joystick) if joystick else 0
        axis_count = sdl.SDL_JoystickNumAxes(joystick) if joystick else 0
        hat_count = sdl.SDL_JoystickNumHats(joystick) if joystick else 0
        log(f"raw counts buttons={button_count} axes={axis_count} hats={hat_count}")
        previous_buttons: dict[int, int] = {}
        previous_axes: dict[int, int] = {}
        last_nav = 0.0
        last_axis = 0.0
        if joystick:
            sdl.SDL_JoystickUpdate()
            previous_buttons = {i: int(sdl.SDL_JoystickGetButton(joystick, i)) for i in range(button_count)}
            for i in range(axis_count):
                value = int(sdl.SDL_JoystickGetAxis(joystick, i))
                previous_axes[i] = -1 if value < -16000 else 1 if value > 16000 else 0

        def music_duration() -> float | None:
            return player.duration

        def music_position() -> float:
            if player.state == "PAUSE":
                value = max(0.0, player.pause_started - player.track_started - player.paused_total)
            elif player.state == "PLAY":
                value = max(0.0, time.monotonic() - player.track_started - player.paused_total)
            else:
                value = 0.0
            if player.duration is not None:
                return min(value, player.duration)
            return value

        def free_music() -> None:
            if player.music:
                mixer.Mix_HaltMusic()
                mixer.Mix_FreeMusic(player.music)
                player.music = None

        def build_queue(paths: list[Path], start: Path | None) -> None:
            player.queue = list(paths)
            if start and start in player.queue:
                player.queue_index = player.queue.index(start)
            else:
                player.queue_index = 0

        def load_cover(path: Path) -> None:
            nonlocal cover_texture
            if cover_texture:
                sdl.SDL_DestroyTexture(cover_texture)
                cover_texture = None
            blob = read_cover(path)
            if not blob:
                log(f"cover missing path={path}")
                return
            decoded = decode_cover_rgb(cover_libs, blob)
            if decoded is None:
                log(f"WARN cover decode failed path={path} bytes={len(blob)}")
                return
            width_px, height_px, rgb = decoded
            pixels = ctypes.create_string_buffer(rgb)
            surface = sdl.SDL_CreateRGBSurfaceWithFormatFrom(
                pixels, width_px, height_px, 24, width_px * 3, SDL_PIXELFORMAT_RGB24,
            )
            if not surface:
                log(f"WARN cover surface failed error=[{sdl_error(sdl)}]")
                return
            cover_texture = sdl.SDL_CreateTextureFromSurface(renderer, surface)
            sdl.SDL_FreeSurface(surface)
            log(
                f"cover ready path={path} bytes={len(blob)} "
                f"size={width_px}x{height_px} texture={bool(cover_texture)}"
            )

        def play_path(path: Path, queue: list[Path] | None = None) -> bool:
            if queue is not None:
                build_queue(queue, path)
            elif path in player.queue:
                player.queue_index = player.queue.index(path)
            else:
                build_queue([path], path)
            free_music()
            sdl.SDL_ClearError()
            handle = mixer.Mix_LoadMUS(os.fsencode(str(path)))
            pointer = ctypes.cast(handle, ctypes.c_void_p).value if handle else 0
            log(f"Mix_LoadMUS path={path} ptr={pointer or 0} error=[{sdl_error(sdl)}]")
            if not handle:
                player.current = None
                player.state = "ERROR"
                return False
            sdl.SDL_ClearError()
            rc = mixer.Mix_PlayMusic(handle, 0)
            log(f"Mix_PlayMusic rc={rc} error=[{sdl_error(sdl)}]")
            if rc != 0:
                mixer.Mix_FreeMusic(handle)
                player.current = None
                player.state = "ERROR"
                return False
            player.music = handle
            player.current = path
            player.tags = read_tags(path)
            load_cover(path)
            player.duration = estimate_mp3_duration(path)
            player.state = "PLAY"
            player.track_started = time.monotonic()
            player.pause_started = 0.0
            player.paused_total = 0.0
            player.view = "now"
            update_next_label()
            log(
                f"playing index={player.queue_index} path={path} title={player.tags['title']!r} "
                f"duration={player.duration}"
            )
            return True

        def update_next_label() -> None:
            if not player.queue or player.current is None:
                player.next_label = ""
                return
            if player.repeat == "ONE":
                player.next_label = "ESTA PISTA"
                return
            if player.shuffle and len(player.queue) > 1:
                player.next_label = "ALEATORIA"
                return
            nxt = next_queue_index(
                player.queue_index, len(player.queue), 1, False, player.repeat,
            )
            if nxt is None:
                player.next_label = "FIN DE LISTA"
                return
            player.next_label = read_tags(player.queue[nxt])["title"]

        def play_queue_index(index: int) -> bool:
            if not player.queue:
                return False
            index %= len(player.queue)
            player.queue_index = index
            return play_path(player.queue[index])

        def skip(direction: int, auto: bool = False) -> None:
            if not player.queue:
                return
            if auto:
                nxt = next_queue_index(
                    player.queue_index, len(player.queue), direction, player.shuffle, player.repeat,
                )
            elif player.shuffle and direction >= 0 and len(player.queue) > 1:
                choices = [index for index in range(len(player.queue)) if index != player.queue_index]
                nxt = random.choice(choices)
            else:
                nxt = (player.queue_index + (1 if direction >= 0 else -1)) % len(player.queue)
            if nxt is None:
                mixer.Mix_HaltMusic()
                player.state = "STOP"
                log("queue finished; repeat=OFF")
                return
            play_queue_index(nxt)

        def toggle_pause() -> None:
            if player.current is None:
                activate_selection()
                return
            if player.state == "STOP":
                play_path(player.current, player.queue or [player.current])
                return
            if player.state == "PAUSE" or mixer.Mix_PausedMusic():
                mixer.Mix_ResumeMusic()
                if player.pause_started:
                    player.paused_total += time.monotonic() - player.pause_started
                player.state = "PLAY"
                log("A resume")
            elif player.state == "PLAY":
                mixer.Mix_PauseMusic()
                player.pause_started = time.monotonic()
                player.state = "PAUSE"
                log("A pause")
            else:
                play_path(player.current, player.queue or [player.current])

        def seek(delta: float) -> None:
            if player.music is None or optional["seek"] is None:
                log("WARN seek unavailable")
                return
            duration = music_duration()
            target = max(0.0, music_position() + delta)
            if duration is not None:
                target = min(target, max(0.0, duration - 0.25))
            rc = int(optional["seek"](float(target)))
            log(f"seek delta={delta} target={target:.2f} rc={rc}")
            if rc == 0:
                player.track_started = time.monotonic() - target
                player.paused_total = 0.0
                if player.state == "PAUSE":
                    player.pause_started = time.monotonic()

        def sync_volume_from_hardware() -> None:
            actual_raw = read_master_raw()
            if actual_raw is None:
                return
            if actual_raw == 0:
                sys_raw = read_system_volume_raw()
                if sys_raw is not None and sys_raw > 0:
                    recovered = write_master_raw(sys_raw)
                    if recovered is not None:
                        actual_raw = recovered
                        log(
                            f"volume recovered from kernel 0 -> raw={actual_raw} "
                            f"({system_raw_to_percent(actual_raw)}%)"
                        )
                elif sys_raw == 0:
                    if player.volume_raw != 0 or player.volume_target != 0:
                        player.volume_raw = 0
                        player.volume = 0
                        player.volume_target = 0
                        log("volume hardware sync raw=0 (0% muted)")
                    return
            if player.volume_raw is None or actual_raw != player.volume_raw:
                pct = system_raw_to_percent(actual_raw)
                player.volume_raw = actual_raw
                player.volume = pct
                player.volume_target = pct
                log(f"volume hardware sync raw={actual_raw} pct={pct}%")

        def change_volume(delta: int) -> None:
            if player.volume_target is None:
                actual_raw = player.volume_raw if player.volume_raw is not None else read_master_raw()
                if actual_raw is None:
                    log("ERROR cannot read Master; volume unchanged")
                    return
                pct = system_raw_to_percent(actual_raw)
                player.volume_raw = actual_raw
                player.volume = pct
                player.volume_target = pct
            new_target = next_volume_target(player.volume_target, delta)
            if new_target == player.volume_target:
                log(f"volume limit reached={player.volume_target}%")
                return
            new_raw = percent_to_system_raw(new_target)
            if player.volume_raw is not None and new_raw == player.volume_raw:
                step_raw = 1 if delta > 0 else -1
                new_raw = max(0, min(SYSTEM_VOL_RAW_MAX, player.volume_raw + step_raw))
            actual_raw = write_master_raw(new_raw)
            if actual_raw is None:
                return
            player.volume_raw = actual_raw
            player.volume = system_raw_to_percent(actual_raw)
            player.volume_target = new_target
            write_system_volume_raw(actual_raw)
            log(f"volume target={new_target}% raw={actual_raw} readback={player.volume}%")
            save_state(state_path, player.snapshot_state())

        def current_folder_tracks() -> list[Path]:
            if player.all_mode:
                return list_mp3s(player.root)
            tracks = [entry["path"] for entry in player.entries if entry["kind"] == "track"]
            return tracks or list_mp3s(player.folder)

        def activate_selection() -> None:
            if not player.entries:
                return
            entry = player.entries[player.selected]
            if entry["kind"] == "all":
                player.all_mode = True
                player.selected = 0
                player.refresh_entries()
                log("enter all-tracks view")
                return
            if entry["kind"] == "dir":
                player.folder = entry["path"]
                player.all_mode = False
                player.selected = 0
                player.refresh_entries()
                log(f"enter folder={player.folder}")
                return
            if should_open_now_without_restart(player.current, player.state, entry["path"]):
                player.view = "now"
                log(f"open now without restart path={entry['path']} state={player.state}")
                return
            play_path(entry["path"], current_folder_tracks())

        def go_back() -> bool:
            nonlocal exit_reason
            if player.view == "now":
                player.view = "library"
                log("view=library")
                return False
            if player.all_mode:
                player.all_mode = False
                player.selected = 0
                player.refresh_entries()
                log("leave all-tracks view")
                return False
            if player.folder != player.root:
                parent = player.folder.parent
                player.folder = parent if str(parent).startswith(str(player.root)) else player.root
                player.selected = 0
                player.refresh_entries()
                log(f"folder up={player.folder}")
                return False
            exit_reason = "library_root_back"
            return True

        def navigate(delta: int, source: str) -> None:
            nonlocal last_nav, last_axis
            now = time.monotonic()
            if source.startswith("axis"):
                if now - last_axis < 0.18:
                    return
                last_axis = now
            else:
                if now - last_nav < 0.18:
                    return
                last_nav = now
            if player.view == "now":
                change_volume(5 if delta < 0 else -5)
                return
            if not player.entries:
                return
            player.selected = (player.selected + delta) % len(player.entries)
            log(f"navigate source={source} selected={player.selected}")

        def cycle_repeat() -> None:
            index = REPEAT_CYCLE.index(player.repeat)
            player.repeat = REPEAT_CYCLE[(index + 1) % len(REPEAT_CYCLE)]
            update_next_label()
            log(f"repeat={player.repeat}")

        def cycle_sleep() -> None:
            player.sleep_minutes = next_sleep_minutes(player.sleep_minutes)
            if player.sleep_minutes:
                player.sleep_deadline = time.monotonic() + player.sleep_minutes * 60
            else:
                player.sleep_deadline = 0.0
            log(f"sleep minutes={player.sleep_minutes}")

        def stop_for_sleep() -> None:
            mixer.Mix_HaltMusic()
            player.state = "STOP"
            player.sleep_minutes = 0
            player.sleep_deadline = 0.0
            log("sleep timer stopped playback")

        def restart_current() -> None:
            if player.current is None:
                log("WARN restart ignored; no current track")
                return
            play_path(player.current, player.queue or [player.current])
            log(f"restart current path={player.current}")

        def sleep_label() -> str:
            if not player.sleep_deadline:
                return ""
            left = max(0.0, player.sleep_deadline - time.monotonic())
            return "TEMP " + format_time(left)

        def button_action(index: int) -> bool:
            action = RAW_ACTIONS.get(index, "UNMAPPED")
            log(f"raw button index={index} action={action} view={player.view}")
            if index == BTN_A:
                if player.view == "library":
                    activate_selection()
                else:
                    toggle_pause()
            elif index == BTN_B:
                return go_back()
            elif index == BTN_START:
                return True
            elif index == BTN_SELECT:
                if player.view == "now" and player.current is not None:
                    restart_current()
                else:
                    player.view = "now" if player.view == "library" and player.current else "library"
                    log(f"view={player.view}")
            elif index == BTN_X:
                return False
            elif index == BTN_Y:
                return False
            elif index == BTN_L1:
                skip(-1)
            elif index == BTN_R1:
                skip(1)
            elif index == BTN_UP:
                navigate(-1, "dpad_up")
            elif index == BTN_DOWN:
                navigate(1, "dpad_down")
            elif index == BTN_LEFT:
                if player.view == "now":
                    seek(-SEEK_STEP)
                elif player.all_mode or player.folder != player.root:
                    go_back()
                else:
                    change_volume(-5)
            elif index == BTN_RIGHT:
                if player.view == "now":
                    seek(SEEK_STEP)
                elif player.view == "library":
                    activate_selection()
            return False

        def render() -> None:
            w = width.value or 640
            h = height.value or 480
            fill(sdl, renderer, 0, 0, w, h, COLOR_BG)
            fill(sdl, renderer, 0, 0, w, 42, COLOR_PANEL)
            sdl.SDL_SetRenderDrawColor(renderer, COLOR_ACCENT[0], COLOR_ACCENT[1], COLOR_ACCENT[2], 255)
            draw_text(sdl, renderer, "TEKKO MUSICA", 20, 12, 3, w)
            sdl.SDL_SetRenderDrawColor(renderer, COLOR_MUTED[0], COLOR_MUTED[1], COLOR_MUTED[2], 255)
            mode = f"{'SHUF' if player.shuffle else 'SEQ'} RPT {player.repeat}"
            sleep_text = sleep_label()
            if sleep_text:
                mode = sleep_text + "  " + mode
            draw_text(sdl, renderer, mode, max(20, w - len(mode) * 12 - 20), 16, 2, w)
            if player.view == "library":
                crumb = "TODAS" if player.all_mode else ("MUSICA" if player.folder == player.root else player.folder.name)
                sdl.SDL_SetRenderDrawColor(renderer, COLOR_TEXT[0], COLOR_TEXT[1], COLOR_TEXT[2], 255)
                fit_text(sdl, renderer, display(crumb), 20, 52, w - 40, 22, w)
                sdl.SDL_SetRenderDrawColor(renderer, COLOR_MUTED[0], COLOR_MUTED[1], COLOR_MUTED[2], 255)
                count = f"{player.selected + 1 if player.entries else 0}/{len(player.entries)}"
                draw_text(sdl, renderer, count, 20, 78, 2, w)
                if player.current:
                    now_label = "SONANDO  " + display(player.tags["title"])
                    fit_text(sdl, renderer, now_label, 90, 78, w - 110, 16, w)
                top, row, bottom = 104, 28, h - 42
                visible = max(1, (bottom - top) // row)
                first = max(0, min(max(0, player.selected - visible // 2), max(0, len(player.entries) - visible)))
                if not player.entries:
                    sdl.SDL_SetRenderDrawColor(renderer, COLOR_TEXT[0], COLOR_TEXT[1], COLOR_TEXT[2], 255)
                    draw_text(sdl, renderer, "SIN PISTAS EN ESTA CARPETA", 24, 150, 2, w)
                for line, index in enumerate(range(first, min(len(player.entries), first + visible))):
                    entry = player.entries[index]
                    y = top + line * row
                    if index == player.selected:
                        fill(sdl, renderer, 14, y - 4, w - 28, row, COLOR_SELECT)
                    playing = entry["kind"] == "track" and same_track(player.current, entry["path"])
                    color = COLOR_ACCENT if playing else COLOR_TEXT
                    sdl.SDL_SetRenderDrawColor(renderer, color[0], color[1], color[2], 255)
                    prefix = "> " if playing else ("+ " if entry["kind"] == "dir" else ("* " if entry["kind"] == "all" else "  "))
                    fit_text(sdl, renderer, prefix + display(entry["label"]), 24, y, w - 48, row - 6, w - 16)
                help_line = "A ABRIR  SELECT AHORA  Y RPT  Y LARGO TEMP  B ATRAS  START SALE"
            else:
                cover = 168
                fill(sdl, renderer, 20, 58, cover, cover, COLOR_PANEL)
                if cover_texture:
                    sdl.SDL_RenderCopy(renderer, cover_texture, None, ctypes.byref(SDLRect(20, 58, cover, cover)))
                else:
                    sdl.SDL_SetRenderDrawColor(renderer, COLOR_ACCENT[0], COLOR_ACCENT[1], COLOR_ACCENT[2], 255)
                    draw_text(sdl, renderer, "SIN", 74, 118, 3, w)
                    draw_text(sdl, renderer, "CARATULA", 48, 146, 2, w)
                text_x = 204
                text_w = w - text_x - 20
                title = display(player.tags["title"] or (player.current.name if player.current else "SIN PISTA"))
                artist = display(player.tags["artist"] or "ARTISTA DESCONOCIDO")
                album = display(player.tags["album"] or "ALBUM DESCONOCIDO")
                sdl.SDL_SetRenderDrawColor(renderer, COLOR_TEXT[0], COLOR_TEXT[1], COLOR_TEXT[2], 255)
                fit_text(sdl, renderer, title, text_x, 62, text_w, 28, w - 12)
                sdl.SDL_SetRenderDrawColor(renderer, COLOR_MUTED[0], COLOR_MUTED[1], COLOR_MUTED[2], 255)
                fit_text(sdl, renderer, artist, text_x, 100, text_w, 18, w - 12)
                fit_text(sdl, renderer, album, text_x, 124, text_w, 18, w - 12)
                status_map = {
                    "PLAY": "REPRODUCIENDO",
                    "PAUSE": "PAUSA",
                    "STOP": "DETENIDO",
                    "ERROR": "ERROR",
                }
                status = (
                    f"{status_map.get(player.state, player.state)}  "
                    f"{player.queue_index + 1 if player.queue else 0}/{len(player.queue) or 0}"
                )
                shown_volume = displayed_volume(player.volume_target, player.volume)
                if shown_volume is None:
                    vol = "VOL --%"
                elif shown_volume == 0:
                    vol = "VOL 0% MUTE"
                else:
                    vol = f"VOL {shown_volume}%"
                sdl.SDL_SetRenderDrawColor(renderer, COLOR_TEXT[0], COLOR_TEXT[1], COLOR_TEXT[2], 255)
                draw_text(sdl, renderer, status, text_x, 156, 2, w)
                draw_text(sdl, renderer, vol, text_x, 180, 2, w)
                fill(sdl, renderer, text_x, 202, text_w, 8, COLOR_PANEL)
                if shown_volume is not None:
                    filled_vol = int(text_w * max(0, min(VOLUME_MAX, shown_volume)) / VOLUME_MAX)
                    fill(sdl, renderer, text_x, 202, filled_vol, 8, COLOR_ACCENT)
                position = music_position() if player.current else 0.0
                duration = music_duration()
                bar_x, bar_y, bar_w, bar_h = 20, 246, w - 40, 14
                fill(sdl, renderer, bar_x, bar_y, bar_w, bar_h, COLOR_PANEL)
                if duration and duration > 0:
                    filled = int(bar_w * min(1.0, position / duration))
                    fill(sdl, renderer, bar_x, bar_y, max(0, filled), bar_h, COLOR_ACCENT)
                remaining = None if duration is None else max(0.0, duration - position)
                sdl.SDL_SetRenderDrawColor(renderer, COLOR_TEXT[0], COLOR_TEXT[1], COLOR_TEXT[2], 255)
                draw_text(sdl, renderer, format_time(position), 20, 270, 2, w)
                remain_text = "-" + format_time(remaining)
                draw_text(sdl, renderer, remain_text, max(20, (w - len(remain_text) * 12) // 2), 270, 2, w)
                draw_text(sdl, renderer, format_time(duration), w - 20 - 5 * 12, 270, 2, w)
                sdl.SDL_SetRenderDrawColor(renderer, COLOR_MUTED[0], COLOR_MUTED[1], COLOR_MUTED[2], 255)
                if player.next_label:
                    fit_text(sdl, renderer, "SIGUIENTE  " + display(player.next_label), 20, 300, w - 40, 18, w)
                seek_note = "IZQ/DER BUSCAR 10S" if player.seek_supported else "BUSQUEDA NO DISPONIBLE"
                draw_text(sdl, renderer, seek_note, 20, 326, 2, w)
                draw_text(sdl, renderer, "ARRIBA SUBE VOL   ABAJO BAJA VOL", 20, 348, 2, w)
                help_line = "A PAUSA  X LARGO PANTALLA  Y RPT/TEMP  B LISTA"
            sdl.SDL_SetRenderDrawColor(renderer, COLOR_MUTED[0], COLOR_MUTED[1], COLOR_MUTED[2], 255)
            fit_text(sdl, renderer, help_line, 12, h - 24, w - 24, 16, w - 8)
            sdl.SDL_RenderPresent(renderer)

        if resume_track is not None:
            queue = list_mp3s(player.folder if not player.all_mode else player.root)
            play_path(resume_track, queue or [resume_track])
            saved = load_state(state_path)
            if saved.get("view") == "library":
                player.view = "library"
        else:
            player.view = "library"
            log("library ready; waiting for A to start playback")

        def enter_screen_off() -> None:
            if player.screen_off:
                return
            current_bl = read_backlight()
            if current_bl is not None and current_bl > 0:
                player.saved_backlight = current_bl
            elif player.saved_backlight is None:
                player.saved_backlight = DEFAULT_BACKLIGHT
            if not write_backlight(0):
                log("WARN screen_off skipped; backlight control unavailable")
                return
            player.screen_off = True
            log(f"screen_off enabled saved_backlight={player.saved_backlight}")

        def wake_screen(reason: str = "button") -> None:
            nonlocal last_draw
            if not player.screen_off:
                return
            restore_bl = player.saved_backlight if player.saved_backlight is not None else DEFAULT_BACKLIGHT
            restore_bl = max(MIN_WAKE_BACKLIGHT, min(255, int(restore_bl)))
            write_backlight(restore_bl)
            player.screen_off = False
            last_draw = 0.0
            log(f"screen_off disabled reason={reason} restored_backlight={restore_bl}")

        event = SDLEvent()
        last_draw = 0.0
        last_poll = 0.0
        last_volume_sync = 0.0
        y_pressed_at = 0.0
        x_pressed_at = 0.0
        x_sleep_triggered = False
        done = False
        log("ready v4: SELECT restart in now view; hold X screen off; hold Y sleep timer")
        while not done:
            while sdl.SDL_PollEvent(ctypes.byref(event)):
                if event.type == SDL_QUIT:
                    done = True
                    break
                if event.type == SDL_KEYDOWN:
                    log("keyboard event ignored")
                elif event.type == SDL_JOYBUTTONDOWN:
                    log(f"event button index={event.jbutton.button}; raw polling handles action")
                elif event.type == SDL_JOYAXISMOTION:
                    log(f"event axis index={event.jaxis.axis} value={event.jaxis.value}")
            now = time.monotonic()
            if joystick and now - last_poll >= 0.035:
                sdl.SDL_JoystickUpdate()
                for i in range(axis_count):
                    value = int(sdl.SDL_JoystickGetAxis(joystick, i))
                    direction = -1 if value < -16000 else 1 if value > 16000 else 0
                    old = previous_axes.get(i, 0)
                    if direction != old:
                        if not player.screen_off:
                            log(f"raw axis index={i} value={value} direction={direction}")
                            if direction and i == 1:
                                navigate(direction, "axis_1")
                        previous_axes[i] = direction
                for i in range(button_count):
                    down = int(sdl.SDL_JoystickGetButton(joystick, i))
                    old = previous_buttons.get(i, 0)
                    if player.screen_off:
                        if i == BTN_X and old and not down and x_sleep_triggered:
                            x_sleep_triggered = False
                        elif down and not old:
                            wake_screen(reason=f"btn_{i}")
                            previous_buttons[i] = down
                            break
                        previous_buttons[i] = down
                        continue
                    if i == BTN_Y:
                        if down and not old:
                            y_pressed_at = now
                            log(f"raw button index={i} action=Y view={player.view}")
                        elif old and not down and y_pressed_at:
                            held = now - y_pressed_at
                            action = y_release_action(held)
                            log(f"Y release held={held:.2f} action={action}")
                            if action == "sleep":
                                cycle_sleep()
                            else:
                                cycle_repeat()
                            y_pressed_at = 0.0
                    elif i == BTN_X:
                        if down and not old:
                            x_pressed_at = now
                            x_sleep_triggered = False
                            log(f"raw button index={i} action=X view={player.view}")
                        elif down and x_pressed_at and not x_sleep_triggered and (now - x_pressed_at) >= SCREEN_OFF_HOLD_SECONDS:
                            x_sleep_triggered = True
                            x_pressed_at = 0.0
                            enter_screen_off()
                        elif old and not down:
                            if x_sleep_triggered:
                                x_sleep_triggered = False
                            elif x_pressed_at:
                                held = now - x_pressed_at
                                x_pressed_at = 0.0
                                action = x_release_action(held)
                                log(f"X release held={held:.2f} action={action}")
                                if action == "screen_off":
                                    enter_screen_off()
                                else:
                                    player.shuffle = not player.shuffle
                                    update_next_label()
                                    log(f"shuffle={'ON' if player.shuffle else 'OFF'}")
                    elif down and not old:
                        if button_action(i):
                            exit_reason = "raw_stop"
                            done = True
                    previous_buttons[i] = down
                    if done:
                        break
                last_poll = now
            if (
                player.current is not None
                and player.state == "PLAY"
                and now - player.track_started > 0.5
                and not mixer.Mix_PlayingMusic()
            ):
                log(f"track finished path={player.current}; auto-next shuffle={player.shuffle} repeat={player.repeat}")
                skip(1, auto=True)
            if sleep_expired(player.sleep_deadline, now) and player.state in ("PLAY", "PAUSE"):
                stop_for_sleep()
            sync_interval = 1.5 if player.screen_off else 0.5
            if now - last_volume_sync >= sync_interval:
                sync_volume_from_hardware()
                last_volume_sync = now
            if not player.screen_off and now - last_draw >= 0.1:
                render()
                last_draw = now
            if not done:
                sdl.SDL_Delay(60 if player.screen_off else 10)
        save_state(state_path, player.snapshot_state())
    finally:
        if player.screen_off:
            restore_bl = player.saved_backlight if player.saved_backlight is not None else DEFAULT_BACKLIGHT
            restore_bl = max(MIN_WAKE_BACKLIGHT, min(255, int(restore_bl)))
            write_backlight(restore_bl)
            player.screen_off = False
            log(f"screen_off restored on cleanup backlight={restore_bl}")
        if mixer_open:
            mixer.Mix_HaltMusic()
        if player.music:
            mixer.Mix_FreeMusic(player.music)
        if mixer_open:
            mixer.Mix_CloseAudio()
        # The launcher restores the pre-session mixer snapshot on EXIT.
        if mixer_init:
            mixer.Mix_Quit()
        if joystick:
            sdl.SDL_JoystickClose(joystick)
        if cover_texture:
            sdl.SDL_DestroyTexture(cover_texture)
        if renderer:
            sdl.SDL_DestroyRenderer(renderer)
        if window:
            sdl.SDL_DestroyWindow(window)
        sdl.SDL_Quit()
        log(f"cleanup reason={exit_reason}")
    return 0


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/storage/roms/music")
    if len(sys.argv) > 2 or not root.is_dir():
        print("Uso: reproductor-v4.py [/storage/roms/music]", file=sys.stderr)
        return 2
    try:
        return run(root)
    except Exception as exc:
        log(f"FATAL {type(exc).__name__}: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
