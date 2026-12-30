"""Bindings ctypes de SDL2, SDL2_mixer y primitivas de dibujo bitmap."""
from __future__ import annotations

import ctypes
import glob
import os

from .constants import GLYPHS, log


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
