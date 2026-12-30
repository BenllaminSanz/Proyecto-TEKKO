"""Constantes, mapa de botones, paleta y fuente bitmap 5x7 para Reproductor MP3 v4."""
from __future__ import annotations

import sys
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

# Mapa raw confirmado en hardware (/storage/joypads/micro_gamepad.cfg):
# L2=6, R2=7 (sin asignar accion en el reproductor), SELECT=8, START=9.
BTN_A = 0
BTN_B = 1
BTN_X = 2
BTN_Y = 3
BTN_L1 = 4
BTN_R1 = 5
BTN_SELECT = 8
BTN_START = 9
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


def log(message: str) -> None:
    print(f"[reproductor-v4] {message}", file=sys.stderr, flush=True)
