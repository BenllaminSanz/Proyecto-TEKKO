"""Control de volumen ALSA/sistema, ruta h2w, backlight LCD y persistencia de estado."""
from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path

from .constants import (
    H2W_STATE_PATH,
    LCD_BACKLIGHT_PATH,
    SCREEN_OFF_HOLD_SECONDS,
    SLEEP_CYCLE,
    SLEEP_HOLD_SECONDS,
    SYSTEM_VOL_RAW_MAX,
    SYSTEM_VOL_TARGET_PATH,
    VOLUME_MAX,
    VOLUME_MIN,
    VOLUME_READBACK_SLACK,
    VOLUME_STEP,
    log,
)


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
    tmp = path.with_name(f".{path.name}.tmp.{os.getpid()}")
    try:
        data = json.dumps(payload, ensure_ascii=True, indent=2)
        with tmp.open("w", encoding="utf-8") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        tmp.replace(path)
        log(f"state saved path={path}")
    except OSError as exc:
        log(f"WARN state not saved: {exc}")
        try:
            tmp.unlink(missing_ok=True)
        except OSError:
            pass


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
