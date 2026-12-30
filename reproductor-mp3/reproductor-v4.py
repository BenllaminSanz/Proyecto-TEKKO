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
import os
import random
import subprocess
import sys
import time
from pathlib import Path

_APP_DIR = str(Path(__file__).resolve().parent)
if _APP_DIR not in sys.path:
    sys.path.insert(0, _APP_DIR)

# Referencia explícita de librerías de decodificación de carátula en TEKKO ONE.
COVER_LIBS = ("libturbojpeg.so.0", "libpng16.so.16")

from tekko_mp3.constants import (
    AUDIO_S16SYS,
    BTN_A,
    BTN_B,
    BTN_DOWN,
    BTN_L1,
    BTN_LEFT,
    BTN_R1,
    BTN_RIGHT,
    BTN_SELECT,
    BTN_START,
    BTN_UP,
    BTN_X,
    BTN_Y,
    CODEC_MASTER_RAW_MAX,
    COLOR_ACCENT,
    COLOR_BG,
    COLOR_MUTED,
    COLOR_PANEL,
    COLOR_SELECT,
    COLOR_TEXT,
    CONTEXT_NAME,
    COVER_MAX_BYTES,
    COVER_MAX_SIDE,
    DEFAULT_BACKLIGHT,
    GLYPHS,
    H2W_STATE_PATH,
    LCD_BACKLIGHT_PATH,
    MIN_WAKE_BACKLIGHT,
    MIX_INIT_MP3,
    PNG_FORMAT_RGB,
    PNG_IMAGE_VERSION,
    RAW_ACTIONS,
    REPEAT_CYCLE,
    SCREEN_OFF_HOLD_SECONDS,
    SDL_CONTROLLERBUTTONDOWN,
    SDL_INIT_AUDIO,
    SDL_INIT_EVENTS,
    SDL_INIT_GAMECONTROLLER,
    SDL_INIT_JOYSTICK,
    SDL_INIT_TIMER,
    SDL_INIT_VIDEO,
    SDL_JOYAXISMOTION,
    SDL_JOYBUTTONDOWN,
    SDL_JOYHATMOTION,
    SDL_KEYDOWN,
    SDL_PIXELFORMAT_RGB24,
    SDL_QUIT,
    SDL_RENDERER_SOFTWARE,
    SDL_WINDOW_FULLSCREEN_DESKTOP,
    SEEK_STEP,
    SLEEP_CYCLE,
    SLEEP_HOLD_SECONDS,
    STATE_NAME,
    SYSTEM_VOL_RAW_MAX,
    SYSTEM_VOL_TARGET_PATH,
    TJPF_RGB,
    VOLUME_MAX,
    VOLUME_MIN,
    VOLUME_READBACK_SLACK,
    VOLUME_STEP,
    log,
)
from tekko_mp3.sdl_ctypes import (
    ControllerButton,
    JoyAxis,
    JoyButton,
    JoyHat,
    PngImage,
    SDLEvent,
    SDLRect,
    SDLVersion,
    bind_mixer,
    bind_optional,
    bind_sdl,
    draw_text,
    fill,
    fit_text,
    load_library,
    sdl_error,
)
from tekko_mp3.media_meta import (
    _apic_image,
    _decode_id3_text,
    _id3_body,
    _id3v2_size,
    _synchsafe,
    bind_cover_libs,
    clean_title,
    decode_cover_rgb,
    decode_jpeg_rgb,
    decode_png_rgb,
    display,
    estimate_mp3_duration,
    extract_cover_bytes,
    folder_cover_bytes,
    folder_has_mp3,
    format_time,
    is_mp3,
    list_folder_entries,
    list_mp3s,
    next_queue_index,
    read_cover as _read_cover_impl,
    read_id3v1,
    read_id3v2,
    read_tags,
)
from tekko_mp3.alsa_sys import (
    clamp_volume_step,
    displayed_volume,
    load_state,
    next_sleep_minutes,
    next_volume_target,
    percent_to_system_raw,
    prime_audio_route,
    read_backlight,
    read_h2w_state,
    read_master_percent,
    read_master_raw,
    read_system_volume_raw,
    same_track,
    save_state,
    saved_volume_target,
    set_master_percent,
    should_open_now_without_restart,
    sleep_expired,
    system_raw_to_percent,
    volume_target_from_readback,
    write_backlight,
    write_context_log,
    write_master_percent,
    write_master_raw,
    write_system_volume_raw,
    x_release_action,
    y_release_action,
)
from tekko_mp3.player_state import PlaybackController, Player


def read_cover(path: Path) -> bytes:
    """Extrae carátula embebida (ID3 APIC) o cover/folder de la carpeta."""
    return _read_cover_impl(path)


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
    write_context_log(app_dir / CONTEXT_NAME, [
        "reproductor-v4 contexto",
        f"python={sys.version.split()[0]}",
        f"sdl2={sdl_path}",
        f"sdl2_mixer={mixer_path}",
        f"libjpeg={cover_libs['jpeg_path'] or 'no'}",
        f"libpng={cover_libs['png_path'] or 'no'}",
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
    last_amixer_poll = 0.0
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

        def sync_volume_from_hardware(force_amixer: bool = False) -> None:
            nonlocal last_amixer_poll
            now_mono = time.monotonic()
            sys_raw = read_system_volume_raw()
            # Evitar fork+exec a amixer cada 0.5s: si /run/tekko-audio.target existe
            # y no cambió, solo verificamos Master real cada 5s (protección contra kernel 0).
            if not force_amixer and sys_raw is not None and player.volume_raw is not None:
                if sys_raw == player.volume_raw and (now_mono - last_amixer_poll) < 5.0:
                    return
            elif not force_amixer and sys_raw is None and player.volume_raw is not None:
                if (now_mono - last_amixer_poll) < 2.5:
                    return
            last_amixer_poll = now_mono
            actual_raw = read_master_raw()
            if actual_raw is None:
                return
            if actual_raw == 0:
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
                sdl.SDL_Delay(100 if player.screen_off else 30)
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
