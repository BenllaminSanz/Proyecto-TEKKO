"""Estado de reproducción y controlador testeable de máquina de estados para Reproductor MP3 v4."""
from __future__ import annotations

import time
from pathlib import Path
from typing import Any, Callable

from .alsa_sys import (
    load_state,
    next_sleep_minutes,
    read_backlight,
    save_state,
    sleep_expired,
    write_backlight,
)
from .constants import (
    DEFAULT_BACKLIGHT,
    MIN_WAKE_BACKLIGHT,
    REPEAT_CYCLE,
    log,
)
from .media_meta import (
    is_mp3,
    list_folder_entries,
    list_mp3s,
    next_queue_index,
    read_tags,
)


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


class PlaybackController:
    """Máquina de estados desacoplada para pause, skip, screen_off, sleep y save_state.

    Permite probar las transiciones clave con mocks puros de SDL_mixer/backlight sin hardware.
    """

    def __init__(
        self,
        player: Player,
        mixer: Any,
        *,
        load_track_fn: Callable[[Path, bool], bool],
        read_bl_fn: Callable[[], int | None] = read_backlight,
        write_bl_fn: Callable[[int], bool] = write_backlight,
        save_state_fn: Callable[[Path, dict], None] = save_state,
        clock_fn: Callable[[], float] = time.monotonic,
    ):
        self.player = player
        self.mixer = mixer
        self.load_track_fn = load_track_fn
        self.read_bl_fn = read_bl_fn
        self.write_bl_fn = write_bl_fn
        self.save_state_fn = save_state_fn
        self.clock_fn = clock_fn

    def toggle_pause(self) -> str:
        p = self.player
        if p.state == "PLAY":
            self.mixer.Mix_PauseMusic()
            p.state = "PAUSE"
            p.pause_started = self.clock_fn()
            return p.state
        if p.state == "PAUSE":
            self.mixer.Mix_ResumeMusic()
            if p.pause_started:
                p.paused_total += max(0.0, self.clock_fn() - p.pause_started)
                p.pause_started = 0.0
            p.state = "PLAY"
            return p.state
        if p.current is not None:
            self.load_track_fn(p.current, True)
        return p.state

    def skip(self, direction: int, auto: bool = False) -> bool:
        p = self.player
        if not p.queue:
            return False
        nxt = next_queue_index(p.queue_index, len(p.queue), direction, p.shuffle, p.repeat)
        if nxt is None:
            self.mixer.Mix_HaltMusic()
            p.state = "STOP"
            return False
        p.queue_index = nxt
        return self.load_track_fn(p.queue[nxt], True)

    def enter_screen_off(self) -> bool:
        p = self.player
        if p.screen_off:
            return True
        current_bl = self.read_bl_fn()
        if current_bl is not None and current_bl > 0:
            p.saved_backlight = current_bl
        elif p.saved_backlight is None:
            p.saved_backlight = DEFAULT_BACKLIGHT
        if not self.write_bl_fn(0):
            return False
        p.screen_off = True
        return True

    def wake_screen(self) -> bool:
        p = self.player
        if not p.screen_off:
            return False
        restore_bl = p.saved_backlight if p.saved_backlight is not None else DEFAULT_BACKLIGHT
        restore_bl = max(MIN_WAKE_BACKLIGHT, min(255, int(restore_bl)))
        self.write_bl_fn(restore_bl)
        p.screen_off = False
        return True

    def cycle_sleep(self) -> int:
        p = self.player
        p.sleep_minutes = next_sleep_minutes(p.sleep_minutes)
        p.sleep_deadline = self.clock_fn() + p.sleep_minutes * 60 if p.sleep_minutes > 0 else 0.0
        return p.sleep_minutes

    def check_sleep(self) -> bool:
        p = self.player
        now = self.clock_fn()
        if sleep_expired(p.sleep_deadline, now) and p.state in ("PLAY", "PAUSE"):
            self.mixer.Mix_HaltMusic()
            p.state = "STOP"
            p.sleep_minutes = 0
            p.sleep_deadline = 0.0
            self.persist_state()
            return True
        return False

    def persist_state(self) -> dict:
        snap = self.player.snapshot_state()
        self.save_state_fn(self.player.state_path, snap)
        return snap
