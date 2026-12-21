#!/usr/bin/python3
"""Prototipo mínimo TEKKO ONE: SDL2 + SDL2_mixer, sin módulos externos.

La consola aporta SDL2, SDL2_mixer y Python 3.11. Esta PoC usa ctypes para
llamar las bibliotecas runtime sin requerir cabeceras ni compilador en la placa.
"""
from __future__ import annotations

import ctypes
import glob
import os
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
SDL_CONTROLLERBUTTONDOWN = 0x00000651
SDL_QUIT = 0x00000100
SDL_KEYDOWN = 0x00000300
SDL_CONTROLLER_BUTTON_A = 0
SDL_CONTROLLER_BUTTON_B = 1
SDL_CONTROLLER_BUTTON_START = 6
SDL_ENABLE = 1
MIX_INIT_MP3 = 0x00000008
AUDIO_S16SYS = 0x8010  # EmuELEC armhf is little-endian.


class SDLVersion(ctypes.Structure):
    _fields_ = [("major", ctypes.c_uint8), ("minor", ctypes.c_uint8), ("patch", ctypes.c_uint8)]


class SDLRect(ctypes.Structure):
    _fields_ = [("x", ctypes.c_int), ("y", ctypes.c_int), ("w", ctypes.c_int), ("h", ctypes.c_int)]


class SDLControllerButtonEvent(ctypes.Structure):
    _fields_ = [
        ("type", ctypes.c_uint32),
        ("timestamp", ctypes.c_uint32),
        ("which", ctypes.c_int32),
        ("button", ctypes.c_uint8),
        ("state", ctypes.c_uint8),
        ("padding1", ctypes.c_uint8),
        ("padding2", ctypes.c_uint8),
    ]


class SDLEvent(ctypes.Union):
    # SDL_Event is 56 bytes on both the console's 32-bit ABI and desktop SDL2.
    _fields_ = [("type", ctypes.c_uint32), ("cbutton", SDLControllerButtonEvent), ("padding", ctypes.c_uint8 * 56)]


# 5x7 bitmap glyphs make the status display independent of font files/TTF.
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
    "'": (4, 4, 2, 0, 0, 0, 0),
}


def log(message: str) -> None:
    print(f"[hola-audio] {message}", file=sys.stderr, flush=True)


def load_library(label: str, names: tuple[str, ...], patterns: tuple[str, ...]) -> tuple[ctypes.CDLL, str]:
    candidates: list[str] = []
    for name in names:
        for base in ("/usr/lib", "/lib", "/usr/lib/arm-linux-gnueabihf", "/lib/arm-linux-gnueabihf"):
            path = os.path.join(base, name)
            if os.path.exists(path) and path not in candidates:
                candidates.append(path)
    for pattern in patterns:
        for path in sorted(glob.glob(pattern)):
            if path not in candidates:
                candidates.append(path)
    errors = []
    for candidate in candidates:
        try:
            return ctypes.CDLL(candidate), candidate
        except OSError as exc:
            errors.append(f"{candidate}: {exc}")
    raise RuntimeError(f"No se pudo cargar {label}; intentos={candidates}; errores={errors}")


def bind_sdl(sdl: ctypes.CDLL) -> None:
    sdl.SDL_Init.argtypes = [ctypes.c_uint32]
    sdl.SDL_Init.restype = ctypes.c_int
    sdl.SDL_GetError.restype = ctypes.c_char_p
    sdl.SDL_ClearError.argtypes = []
    sdl.SDL_GetCurrentVideoDriver.restype = ctypes.c_char_p
    sdl.SDL_GetCurrentAudioDriver.restype = ctypes.c_char_p
    sdl.SDL_GetNumAudioDevices.argtypes = [ctypes.c_int]
    sdl.SDL_GetNumAudioDevices.restype = ctypes.c_int
    sdl.SDL_GetAudioDeviceName.argtypes = [ctypes.c_int, ctypes.c_int]
    sdl.SDL_GetAudioDeviceName.restype = ctypes.c_char_p
    sdl.SDL_GetVersion.argtypes = [ctypes.POINTER(SDLVersion)]
    sdl.SDL_CreateWindow.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint32]
    sdl.SDL_CreateWindow.restype = ctypes.c_void_p
    sdl.SDL_DestroyWindow.argtypes = [ctypes.c_void_p]
    sdl.SDL_CreateRenderer.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_uint32]
    sdl.SDL_CreateRenderer.restype = ctypes.c_void_p
    sdl.SDL_DestroyRenderer.argtypes = [ctypes.c_void_p]
    sdl.SDL_GetRendererOutputSize.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int)]
    sdl.SDL_SetRenderDrawColor.argtypes = [ctypes.c_void_p, ctypes.c_uint8, ctypes.c_uint8, ctypes.c_uint8, ctypes.c_uint8]
    sdl.SDL_RenderClear.argtypes = [ctypes.c_void_p]
    sdl.SDL_RenderFillRect.argtypes = [ctypes.c_void_p, ctypes.POINTER(SDLRect)]
    sdl.SDL_RenderPresent.argtypes = [ctypes.c_void_p]
    sdl.SDL_PollEvent.argtypes = [ctypes.POINTER(SDLEvent)]
    sdl.SDL_PollEvent.restype = ctypes.c_int
    sdl.SDL_FlushEvents.argtypes = [ctypes.c_uint32, ctypes.c_uint32]
    sdl.SDL_Delay.argtypes = [ctypes.c_uint32]
    sdl.SDL_GetTicks.restype = ctypes.c_uint32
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
    sdl.SDL_GameControllerOpen.argtypes = [ctypes.c_int]
    sdl.SDL_GameControllerOpen.restype = ctypes.c_void_p
    sdl.SDL_GameControllerClose.argtypes = [ctypes.c_void_p]
    sdl.SDL_GameControllerEventState.argtypes = [ctypes.c_int]
    sdl.SDL_GameControllerEventState.restype = ctypes.c_int
    # Optional on older/vendor SDL2 builds. Look it up only if a mapping file
    # is present so an absent symbol cannot abort the whole prototype at bind.
    sdl.SDL_JoystickUpdate.argtypes = []
    sdl.SDL_JoystickGetButton.argtypes = [ctypes.c_void_p, ctypes.c_int]
    sdl.SDL_JoystickGetButton.restype = ctypes.c_uint8
    sdl.SDL_Quit.argtypes = []


def bind_mixer(mixer: ctypes.CDLL) -> None:
    mixer.Mix_Init.argtypes = [ctypes.c_int]
    mixer.Mix_Init.restype = ctypes.c_int
    mixer.Mix_Quit.argtypes = []
    mixer.Mix_OpenAudio.argtypes = [ctypes.c_int, ctypes.c_uint16, ctypes.c_int, ctypes.c_int]
    mixer.Mix_OpenAudio.restype = ctypes.c_int
    mixer.Mix_QuerySpec.argtypes = [ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_uint16), ctypes.POINTER(ctypes.c_int)]
    mixer.Mix_QuerySpec.restype = ctypes.c_int
    mixer.Mix_LoadMUS.argtypes = [ctypes.c_char_p]
    mixer.Mix_LoadMUS.restype = ctypes.c_void_p
    mixer.Mix_PlayMusic.argtypes = [ctypes.c_void_p, ctypes.c_int]
    mixer.Mix_PlayMusic.restype = ctypes.c_int
    mixer.Mix_VolumeMusic.argtypes = [ctypes.c_int]
    mixer.Mix_VolumeMusic.restype = ctypes.c_int
    mixer.Mix_PlayingMusic.restype = ctypes.c_int
    mixer.Mix_PausedMusic.restype = ctypes.c_int
    mixer.Mix_PauseMusic.argtypes = []
    mixer.Mix_ResumeMusic.argtypes = []
    mixer.Mix_HaltMusic.argtypes = []
    mixer.Mix_FreeMusic.argtypes = [ctypes.c_void_p]
    mixer.Mix_CloseAudio.argtypes = []
    mixer.Mix_Linked_Version.restype = ctypes.POINTER(SDLVersion)


def error_text(sdl: ctypes.CDLL) -> str:
    raw = sdl.SDL_GetError()
    return raw.decode("utf-8", "replace") if raw else "error SDL sin descripción"


def mixer_error(mixer: ctypes.CDLL, sdl: ctypes.CDLL) -> str:
    # SDL_mixer's Mix_GetError is a C macro alias to SDL_GetError, not
    # necessarily an exported dynamic symbol in the library.
    return error_text(sdl)


def normalize_display(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = "".join(ch if ch.upper() in GLYPHS else "?" for ch in text.upper())
    return text or "(SIN NOMBRE)"


def draw_text(sdl: ctypes.CDLL, renderer: int, text: str, x: int, y: int, scale: int, width: int) -> None:
    cursor = x
    for char in text:
        rows = GLYPHS.get(char, GLYPHS["?"])
        for row, bits in enumerate(rows):
            for col in range(5):
                if bits & (1 << (4 - col)):
                    px = cursor + col * scale
                    if px >= width or px + scale <= 0:
                        continue
                    rect = SDLRect(px, y + row * scale, scale, scale)
                    sdl.SDL_RenderFillRect(renderer, ctypes.byref(rect))
        cursor += 6 * scale


def draw_centered(sdl: ctypes.CDLL, renderer: int, text: str, y: int, scale: int, width: int) -> None:
    x = max(8, (width - len(text) * 6 * scale + scale) // 2)
    draw_text(sdl, renderer, text, x, y, scale, width)


def render(sdl: ctypes.CDLL, renderer: int, width: int, height: int, state: str, filename: str) -> None:
    sdl.SDL_SetRenderDrawColor(renderer, 20, 24, 29, 255)
    sdl.SDL_RenderClear(renderer)
    sdl.SDL_SetRenderDrawColor(renderer, 232, 238, 242, 255)
    status_scale = max(2, min(6, width // max(1, len(state) * 6)))
    draw_centered(sdl, renderer, state, height // 3, status_scale, width)
    sdl.SDL_SetRenderDrawColor(renderer, 91, 210, 165, 255)
    name_scale = max(1, min(4, (width - 32) // max(6, len(filename) * 6)))
    name_pixels = len(filename) * 6 * name_scale
    if name_pixels <= width - 32:
        draw_centered(sdl, renderer, filename, height // 2, name_scale, width)
    else:
        span = name_pixels + width
        offset = (sdl.SDL_GetTicks() // 35) % max(1, span)
        draw_text(sdl, renderer, filename, width - offset, height // 2, name_scale, width)
        draw_text(sdl, renderer, filename, width - offset + span, height // 2, name_scale, width)
    sdl.SDL_SetRenderDrawColor(renderer, 174, 185, 196, 255)
    hint = "A PAUSA  B/START SALIR"
    hint_scale = max(1, min(3, (width - 20) // (len(hint) * 6)))
    draw_centered(sdl, renderer, hint, height - 62, hint_scale, width)
    sdl.SDL_RenderPresent(renderer)


def log_audio_environment() -> None:
    for key in (
        "SDL_AUDIODRIVER", "SDL_AUDIO_DEVICE_NAME", "AUDIODEV", "ALSA_CARD",
        "ALSA_PCM_CARD", "ALSA_PCM_DEVICE", "PULSE_SERVER", "LD_LIBRARY_PATH",
        "SDL_GAMECONTROLLERCONFIG_FILE",
    ):
        log(f"env {key}={os.environ.get(key, '(no definido)')}")
    log(f"/proc/asound/cards: {'presente' if Path('/proc/asound/cards').exists() else 'ausente'}")


def run(track: Path) -> int:
    sdl, sdl_path = load_library("SDL2", ("SDL2-2.0", "SDL2"), ("/usr/lib/libSDL2*.so*", "/lib/libSDL2*.so*"))
    mixer, mixer_path = load_library(
        "SDL2_mixer", ("SDL2_mixer", "SDL2-mixer"),
        ("/usr/lib/libSDL2_mixer*.so*", "/usr/lib/*/libSDL2_mixer*.so*", "/lib/libSDL2_mixer*.so*"),
    )
    log(f"SDL2 library={sdl_path}")
    log(f"SDL2_mixer library={mixer_path}")
    bind_sdl(sdl)
    bind_mixer(mixer)

    mapping = os.environ.get("SDL_GAMECONTROLLERCONFIG_FILE")
    if not mapping:
        default_mapping = "/storage/.config/SDL-GameControllerDB/gamecontrollerdb.txt"
        if os.path.isfile(default_mapping):
            os.environ["SDL_GAMECONTROLLERCONFIG_FILE"] = default_mapping
            mapping = default_mapping
    log_audio_environment()

    init_flags = SDL_INIT_TIMER | SDL_INIT_AUDIO | SDL_INIT_VIDEO | SDL_INIT_JOYSTICK | SDL_INIT_GAMECONTROLLER | SDL_INIT_EVENTS
    if sdl.SDL_Init(init_flags) != 0:
        raise RuntimeError(f"SDL_Init falló: {error_text(sdl)}")

        window = None
    renderer = None
    controller = None
    raw_joystick = None
    music = None
    mixer_open = False
    mixer_initialized = False
    playing = False
    exit_reason = "normal"
    try:
        sdl_version = SDLVersion()
        sdl.SDL_GetVersion(ctypes.byref(sdl_version))
        mix_version_ptr = mixer.Mix_Linked_Version()
        mix_version = mix_version_ptr.contents if mix_version_ptr else SDLVersion(0, 0, 0)
        log(f"SDL version={sdl_version.major}.{sdl_version.minor}.{sdl_version.patch}")
        log(f"SDL_mixer linked_version={mix_version.major}.{mix_version.minor}.{mix_version.patch}")

        if mapping and os.path.isfile(mapping):
            try:
                add_mappings = sdl.SDL_GameControllerAddMappingsFromFile
            except AttributeError:
                log(f"WARN SDL runtime lacks SDL_GameControllerAddMappingsFromFile; using built-in mappings ({mapping} not loaded)")
            else:
                add_mappings.argtypes = [ctypes.c_char_p]
                add_mappings.restype = ctypes.c_int
                mapped = add_mappings(os.fsencode(mapping))
                log(f"controller mapping file={mapping} mappings_added={mapped}")
        sdl.SDL_GameControllerEventState(SDL_ENABLE)
        joystick_count = sdl.SDL_NumJoysticks()
        log(f"SDL joystick_count={joystick_count}")
        for index in range(joystick_count):
            name = sdl.SDL_JoystickNameForIndex(index)
            decoded_name = name.decode("utf-8", "replace") if name else "(sin nombre)"
            is_controller = bool(sdl.SDL_IsGameController(index))
            log(f"joystick[{index}] name={decoded_name!r} game_controller={is_controller}")
            if is_controller and controller is None:
                controller = sdl.SDL_GameControllerOpen(index)
                if controller:
                    log(f"opened game controller index={index}")
                else:
                    log(f"WARN SDL_GameControllerOpen[{index}]: {error_text(sdl)}")
            elif not raw_joystick and not is_controller:
                raw_joystick = sdl.SDL_JoystickOpen(index)
                if raw_joystick:
                    log(f"opened raw joystick index={index} for button fallback")
                else:
                    log(f"WARN SDL_JoystickOpen[{index}]: {error_text(sdl)}")
        if not controller:
            log("WARN no mapped SDL game controller; A/B/Start events may not be available")

        codecs = mixer.Mix_Init(MIX_INIT_MP3)
        mixer_initialized = True
        log(f"Mix_Init requested=MP3 returned=0x{codecs:x}")
        if not (codecs & MIX_INIT_MP3):
            raise RuntimeError(f"SDL2_mixer no confirmó decodificador MP3: {mixer_error(mixer, sdl)}")

        audio_device_count = sdl.SDL_GetNumAudioDevices(0)
        log(f"SDL playback device_count={audio_device_count}")
        for index in range(max(0, audio_device_count)):
            raw_name = sdl.SDL_GetAudioDeviceName(index, 0)
            device_name = raw_name.decode("utf-8", "replace") if raw_name else "(sin nombre)"
            log(f"SDL playback device[{index}]={device_name!r}")

        if mixer.Mix_OpenAudio(44100, AUDIO_S16SYS, 2, 4096) != 0:
            selected = sdl.SDL_GetCurrentAudioDriver()
            selected_name = selected.decode("ascii", "replace") if selected else "(ninguno)"
            log(f"SDL_GetCurrentAudioDriver after Mix_OpenAudio failure={selected_name}")
            raise RuntimeError(f"Mix_OpenAudio falló: {mixer_error(mixer, sdl)}")
        mixer_open = True
        audio_driver = sdl.SDL_GetCurrentAudioDriver()
        audio_driver_text = audio_driver.decode("ascii", "replace") if audio_driver else "(none)"
        freq = ctypes.c_int()
        sample_format = ctypes.c_uint16()
        channels = ctypes.c_int()
        have_spec = mixer.Mix_QuerySpec(ctypes.byref(freq), ctypes.byref(sample_format), ctypes.byref(channels))
        log(f"SDL_GetCurrentAudioDriver={audio_driver_text}")
        log(f"Mix_QuerySpec available={have_spec} freq={freq.value} format=0x{sample_format.value:04x} channels={channels.value}")

        previous_music_volume = mixer.Mix_VolumeMusic(128)
        current_music_volume = mixer.Mix_VolumeMusic(-1)
        log(f"Mix_VolumeMusic set=128 previous={previous_music_volume} current={current_music_volume} (SDL_mixer max=128)")

        sdl.SDL_ClearError()
        music = mixer.Mix_LoadMUS(os.fsencode(str(track)))
        music_pointer = ctypes.cast(music, ctypes.c_void_p).value if music else 0
        load_error = mixer_error(mixer, sdl)
        log(f"Mix_LoadMUS returned={music_pointer or 0} pointer=0x{music_pointer:x}" if music_pointer else "Mix_LoadMUS returned=0 pointer=NULL")
        log(f"Mix_GetError after Mix_LoadMUS=[{load_error}]")
        if not music:
            raise RuntimeError(f"Mix_LoadMUS falló para {track.name!r}: {load_error}")
        sdl.SDL_ClearError()
        play_result = mixer.Mix_PlayMusic(music, 0)
        play_error = mixer_error(mixer, sdl)
        log(f"Mix_PlayMusic returned={play_result} (0=éxito, -1=error)")
        log(f"Mix_GetError after Mix_PlayMusic=[{play_error}]")
        if play_result != 0:
            raise RuntimeError(f"Mix_PlayMusic devolvió {play_result}: {play_error}")
        playing = True
        log(f"playing track={str(track)!r}")

        window = sdl.SDL_CreateWindow(
            b"Hola Audio - TEKKO ONE", 0x1FFF0000, 0x1FFF0000, 640, 480, SDL_WINDOW_FULLSCREEN_DESKTOP,
        )
        if not window:
            raise RuntimeError(f"SDL_CreateWindow falló: {error_text(sdl)}")
        renderer = sdl.SDL_CreateRenderer(window, -1, SDL_RENDERER_SOFTWARE)
        if not renderer:
            raise RuntimeError(f"SDL_CreateRenderer falló: {error_text(sdl)}")
        width = ctypes.c_int()
        height = ctypes.c_int()
        sdl.SDL_GetRendererOutputSize(renderer, ctypes.byref(width), ctypes.byref(height))
        video_driver = sdl.SDL_GetCurrentVideoDriver()
        video_driver_text = video_driver.decode("ascii", "replace") if video_driver else "(none)"
        log(f"window fullscreen output={width.value}x{height.value} video_driver={video_driver_text}")

        # Discard the menu-confirmation press if it remains held at launch.
        sdl.SDL_Delay(350)
        sdl.SDL_FlushEvents(SDL_QUIT, SDL_CONTROLLERBUTTONDOWN)
        log("controls ready: A pause/resume; B or Start halt, close and return")
        sdl.SDL_Delay(100)
        music_playing = int(mixer.Mix_PlayingMusic())
        log(f"Mix_PlayingMusic initial={music_playing} (1=activo, 0=inactivo)")
        ever_played = bool(music_playing)
        if music_playing:
            log("Mix_PlayingMusic=1: playback is active")
        state = "REPRODUCIENDO" if music_playing else "NO AUDIO"
        if not music_playing:
            log("WARN Mix_PlayMusic returned success but Mix_PlayingMusic is 0; no active music stream detected")
        finished = False
        filename = normalize_display(track.name)
        event = SDLEvent()
        last_draw = 0.0
        last_button_poll = 0.0
        previous_buttons: dict[int, int] = {}
        raw_button_count = sdl.SDL_JoystickNumButtons(raw_joystick) if raw_joystick else 0
        if raw_joystick:
            log(f"raw joystick button_count={raw_button_count}")
            # Baseline: a held menu-confirmation press must not pause/quit
            # immediately after the grace period.
            sdl.SDL_JoystickUpdate()
            for index in range(raw_button_count):
                previous_buttons[index] = int(sdl.SDL_JoystickGetButton(raw_joystick, index))
        should_exit = False
        while not should_exit:
            while sdl.SDL_PollEvent(ctypes.byref(event)):
                if event.type in (SDL_QUIT, SDL_KEYDOWN):
                    log(f"exit event type=0x{event.type:x}")
                    should_exit = True
                    break
                if event.type == SDL_CONTROLLERBUTTONDOWN:
                    button = int(event.cbutton.button)
                    if button == SDL_CONTROLLER_BUTTON_A:
                        if finished:
                            log("button A ignored: track ended")
                        elif mixer.Mix_PausedMusic():
                            mixer.Mix_ResumeMusic()
                            state = "REPRODUCIENDO"
                            log("button A: resumed")
                        else:
                            mixer.Mix_PauseMusic()
                            state = "PAUSADO"
                            log("button A: paused")
                    elif button in (SDL_CONTROLLER_BUTTON_B, SDL_CONTROLLER_BUTTON_START):
                        log(f"button {'B' if button == SDL_CONTROLLER_BUTTON_B else 'Start'}: stopping and returning")
                        exit_reason = "controller_stop"
                        should_exit = True
                        break

            # Some generic SDL joysticks are not mapped to GameController, so
            # they emit no SDL_CONTROLLERBUTTONDOWN. Poll button edges on the
            # raw SDL_Joystick handle as a fallback and log raw indices. The
            # confirmed Tekko gamepad mapping is expected to map A/B/Start to
            # indices 0/1/6; the first hardware trial will verify that.
            now = time.monotonic()
            if raw_joystick and now - last_button_poll >= 0.03:
                sdl.SDL_JoystickUpdate()
                for button_index in range(raw_button_count):
                    is_down = int(sdl.SDL_JoystickGetButton(raw_joystick, button_index))
                    was_down = previous_buttons.get(button_index, 0)
                    previous_buttons[button_index] = is_down
                    if is_down and not was_down:
                        action = {0: "A", 1: "B", 6: "Start"}.get(button_index, "unmapped")
                        log(f"raw joystick button index={button_index} action={action}")
                        if button_index == 0:
                            if not finished and mixer.Mix_PausedMusic():
                                mixer.Mix_ResumeMusic()
                                state = "REPRODUCIENDO"
                                log("raw A: resumed")
                            elif not finished:
                                mixer.Mix_PauseMusic()
                                state = "PAUSADO"
                                log("raw A: paused")
                        elif button_index in (1, 6):
                            exit_reason = "raw_joystick_stop"
                            should_exit = True
                            break
                last_button_poll = now

            if playing and not finished:
                current_playing = int(mixer.Mix_PlayingMusic())
                if current_playing != music_playing:
                    log(f"Mix_PlayingMusic changed {music_playing}->{current_playing}")
                    music_playing = current_playing
                    if current_playing:
                        ever_played = True
                        log("Mix_PlayingMusic=1: playback is active")
                if not current_playing:
                    finished = True
                    state = "FIN DE PISTA" if ever_played else "SIN AUDIO"
                    if ever_played:
                        log("Mix_PlayingMusic=0; stream stopped/track finished, waiting for B/Start")
                    else:
                        log("WARN Mix_PlayingMusic remained 0 after successful Mix_PlayMusic; stream never became active")

            now = time.monotonic()
            if renderer and now - last_draw >= 0.10:
                render(sdl, renderer, width.value or 640, height.value or 480, state, filename)
                last_draw = now
            if not should_exit:
                sdl.SDL_Delay(10)
    finally:
        if mixer_open:
            mixer.Mix_HaltMusic()
        if music:
            mixer.Mix_FreeMusic(music)
        if mixer_open:
            mixer.Mix_CloseAudio()
        if mixer_initialized:
            mixer.Mix_Quit()
        if controller:
            sdl.SDL_GameControllerClose(controller)
        if raw_joystick:
            sdl.SDL_JoystickClose(raw_joystick)
        if renderer:
            sdl.SDL_DestroyRenderer(renderer)
        if window:
            sdl.SDL_DestroyWindow(window)
        sdl.SDL_Quit()
        log(f"cleanup complete reason={exit_reason}")
    return 0


def main() -> int:
    if len(sys.argv) != 2:
        print("Uso: hola-audio.py /storage/roms/music/test.mp3", file=sys.stderr)
        return 2
    track = Path(sys.argv[1])
    if not track.is_file():
        print(f"ERROR: no existe la pista: {track}", file=sys.stderr)
        return 2
    try:
        return run(track)
    except Exception as exc:
        log(f"FATAL {type(exc).__name__}: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
