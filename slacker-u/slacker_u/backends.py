"""Backends de video y controles para Slacker U: TEKKO ONE (SDL2 ctypes) y Windows (Tkinter + PIL)."""
from __future__ import annotations

import ctypes
import glob
import os
import sys
from collections import OrderedDict
from pathlib import Path
from typing import Any

from .constants import InputState, SCREEN_H, SCREEN_W
from .font import GLYPHS, sanitize_char
from .art_surface import PixelSurface
from .ui_font import get_glyph as get_ui_glyph, set_console_font_boost

# ---------------------------------------------------------------------------
# Backend Headless / Base PIL (sirve para Windows y para exportar capturas PNG)
# ---------------------------------------------------------------------------

class PILCanvasBackend:
    """Backend 640x480 sobre PIL.Image (usado en modo headless y como base de WindowsTkBackend)."""

    input_profile: str = "tekko"

    def __init__(self) -> None:
        from PIL import Image, ImageDraw

        self._Image = Image
        self._ImageDraw = ImageDraw
        self.frame = Image.new("RGBA", (SCREEN_W, SCREEN_H), (18, 24, 36, 255))
        self.draw = ImageDraw.Draw(self.frame, "RGBA")

    def upload_surface(self, surf: PixelSurface) -> Any:
        return self._Image.frombytes("RGBA", (surf.w, surf.h), bytes(surf.buf))

    def destroy_texture(self, handle: Any) -> None:
        return None

    def clear(self, rgb: tuple[int, int, int]) -> None:
        self.draw.rectangle((0, 0, SCREEN_W, SCREEN_H), fill=(rgb[0], rgb[1], rgb[2], 255))

    def blit_texture(self, handle: Any, x: int, y: int) -> None:
        ix, iy = int(x), int(y)
        if ix >= SCREEN_W or iy >= SCREEN_H or ix + handle.width <= 0 or iy + handle.height <= 0:
            return
        src_x = max(0, -ix)
        src_y = max(0, -iy)
        dst_x = max(0, ix)
        dst_y = max(0, iy)
        self.frame.alpha_composite(handle, (dst_x, dst_y), (src_x, src_y))

    def fill_rect(self, x: int, y: int, w: int, h: int, rgb: tuple[int, int, int], alpha: int = 255) -> None:
        if w <= 0 or h <= 0:
            return
        self.draw.rectangle((int(x), int(y), int(x + w - 1), int(y + h - 1)), fill=(rgb[0], rgb[1], rgb[2], int(alpha)))

    def rect_outline(self, x: int, y: int, w: int, h: int, rgb: tuple[int, int, int]) -> None:
        if w <= 0 or h <= 0:
            return
        self.draw.rectangle((int(x), int(y), int(x + w - 1), int(y + h - 1)), outline=(rgb[0], rgb[1], rgb[2], 255))

    def draw_text(
        self,
        text: str,
        x: int,
        y: int,
        rgb: tuple[int, int, int],
        scale: int = 1,
        max_x: int = SCREEN_W,
    ) -> None:
        col = (rgb[0], rgb[1], rgb[2], 255)
        cx = int(x)
        cy = int(y)
        for raw_ch in text:
            ch = sanitize_char(raw_ch)
            glyph = GLYPHS.get(ch, GLYPHS["?"])
            for row, bits in enumerate(glyph):
                if not bits:
                    continue
                for bit in range(5):
                    if bits & (1 << (4 - bit)):
                        px = cx + bit * scale
                        if px >= max_x:
                            continue
                        py = cy + row * scale
                        if scale == 1:
                            self.draw.point((px, py), fill=col)
                        else:
                            self.draw.rectangle((px, py, px + scale - 1, py + scale - 1), fill=col)
            cx += 6 * scale
            if cx >= max_x:
                break

    def draw_ui_text(
        self,
        text: str,
        x: int,
        y: int,
        rgb: tuple[int, int, int],
        size: str = "md",
        max_x: int = SCREEN_W,
        shadow: tuple[int, int, int] | None = None,
    ) -> None:
        if not text:
            return
        if shadow is not None:
            self.draw_ui_text(text, x + 1, y + 1, shadow, size=size, max_x=max_x, shadow=None)
        col = (rgb[0], rgb[1], rgb[2], 255)
        cx = int(x)
        cy = int(y)
        for raw_ch in text:
            adv, spans = get_ui_glyph(raw_ch, size)
            for sy, sx, sw in spans:
                px0 = cx + sx
                if px0 >= max_x:
                    continue
                px1 = min(max_x - 1, px0 + sw - 1)
                if px1 >= 0:
                    py = cy + sy
                    self.draw.rectangle((max(0, px0), py, px1, py), fill=col)
            cx += adv
            if cx >= max_x:
                break

    def present(self) -> None:
        pass

    def save_png(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.frame.convert("RGB").save(path, format="PNG")

    def close(self) -> None:
        pass


class WindowsTkBackend(PILCanvasBackend):
    """Ventana interactiva en Windows usando Tkinter + Pillow (autoajuste a pantalla + redimensionable)."""

    input_profile: str = "pc"

    def __init__(self, scale: float = 0.0) -> None:
        super().__init__()
        import tkinter as tk
        from PIL import ImageTk

        self._tk = tk
        self._ImageTk = ImageTk

        self.root = tk.Tk()
        self.root.title("Slacker U — Windows (640x480 TEKKO ONE | F1/H: Controles | F11: Fullscreen)")
        self.root.configure(bg="#10141c")

        # Calcular tamaño inicial que SIEMPRE quepa completo en pantalla (dejando margen para barra de tareas)
        scr_w = max(640, self.root.winfo_screenwidth())
        scr_h = max(480, self.root.winfo_screenheight())
        self._auto_scale = min((scr_w - 80) / SCREEN_W, (scr_h - 110) / SCREEN_H)
        self._auto_scale = max(1.0, min(2.0, round(self._auto_scale, 2)))
        init_scale = self._auto_scale if scale <= 0 else max(0.75, min(2.5, float(scale)))

        self.win_w = int(round(SCREEN_W * init_scale))
        self.win_h = int(round(SCREEN_H * init_scale))
        pos_x = max(0, (scr_w - self.win_w) // 2)
        pos_y = max(0, (scr_h - self.win_h - 40) // 2)
        self.root.geometry(f"{self.win_w}x{self.win_h}+{pos_x}+{pos_y}")
        self.root.minsize(SCREEN_W, SCREEN_H)
        self.root.resizable(True, True)
        self._fullscreen = False

        self.canvas = tk.Canvas(self.root, width=self.win_w, height=self.win_h, highlightthickness=0, bg="#10141c")
        self.canvas.pack(fill="both", expand=True)
        self._photo = None
        self._canvas_img = None

        self._held: set[str] = set()
        self._just_pressed: set[str] = set()
        self._closed = False
        self._redraw_gen: int = 0

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.bind("<KeyPress>", self._on_key_down)
        self.root.bind("<KeyRelease>", self._on_key_up)
        self.canvas.bind("<Configure>", self._on_resize)
        self.root.focus_force()

    def _on_close(self) -> None:
        self._closed = True

    def _on_resize(self, event) -> None:
        if event.width > 100 and event.height > 100:
            self.win_w = int(event.width)
            self.win_h = int(event.height)
            self._redraw_gen += 1

    def _set_window_scale(self, factor: float) -> None:
        if self._fullscreen:
            self._toggle_fullscreen()
        w = int(round(SCREEN_W * factor))
        h = int(round(SCREEN_H * factor))
        scr_w = max(640, self.root.winfo_screenwidth())
        scr_h = max(480, self.root.winfo_screenheight())
        px = max(0, (scr_w - w) // 2)
        py = max(0, (scr_h - h - 40) // 2)
        self.root.geometry(f"{w}x{h}+{px}+{py}")

    def _toggle_fullscreen(self) -> None:
        self._fullscreen = not self._fullscreen
        self.root.attributes("-fullscreen", self._fullscreen)
        self._redraw_gen += 1

    def _map_key(self, keysym: str) -> str | None:
        k = keysym.lower()
        mapping = {
            "up": "UP", "w": "UP",
            "down": "DOWN", "s": "DOWN",
            "left": "LEFT", "a": "LEFT",
            "right": "RIGHT", "d": "RIGHT",
            "z": "A", "return": "A", "kp_enter": "A", "space": "A", "j": "A",
            "x": "B", "backspace": "B", "k": "B",
            "c": "X", "tab": "X", "i": "X",
            "v": "Y", "u": "Y", "h": "Y", "f1": "Y",
            "q": "L1", "prior": "L1",
            "e": "R1", "next": "R1",
            "m": "MAP",
            "escape": "START", "p": "START",
        }
        return mapping.get(k)

    def _on_key_down(self, event) -> None:
        k = event.keysym.lower()
        if k in ("f11", "f"):
            self._toggle_fullscreen()
            return
        if k == "1":
            self._set_window_scale(1.0)
            return
        if k == "2":
            self._set_window_scale(self._auto_scale)
            return
        act = self._map_key(event.keysym)
        if not act:
            return
        if act not in self._held:
            self._held.add(act)
            if act in ("UP", "DOWN", "LEFT", "RIGHT"):
                self._just_pressed.add(f"DPAD_{act}")
            else:
                self._just_pressed.add(act)

    def _on_key_up(self, event) -> None:
        act = self._map_key(event.keysym)
        if act:
            self._held.discard(act)

    def poll_input(self) -> InputState:
        if not self._closed:
            try:
                self.root.update_idletasks()
                self.root.update()
            except self._tk.TclError:
                self._closed = True
        pressed = set(self._just_pressed)
        self._just_pressed.clear()
        return InputState(
            up=("UP" in self._held) or ("DPAD_UP" in pressed),
            down=("DOWN" in self._held) or ("DPAD_DOWN" in pressed),
            left=("LEFT" in self._held) or ("DPAD_LEFT" in pressed),
            right=("RIGHT" in self._held) or ("DPAD_RIGHT" in pressed),
            pressed=pressed,
            quit_requested=self._closed,
        )

    def present(self) -> None:
        if self._closed:
            return
        # Mantener relación 4:3 centrada dentro del tamaño actual de ventana
        fit = min(self.win_w / SCREEN_W, self.win_h / SCREEN_H)
        draw_w = max(1, int(round(SCREEN_W * fit)))
        draw_h = max(1, int(round(SCREEN_H * fit)))
        off_x = (self.win_w - draw_w) // 2
        off_y = (self.win_h - draw_h) // 2

        rgb_img = self.frame.convert("RGB")
        if draw_w != SCREEN_W or draw_h != SCREEN_H:
            rgb_img = rgb_img.resize((draw_w, draw_h), resample=self._Image.NEAREST)
        self._photo = self._ImageTk.PhotoImage(rgb_img)
        if self._canvas_img is None:
            self._canvas_img = self.canvas.create_image(off_x, off_y, anchor="nw", image=self._photo)
        else:
            self.canvas.coords(self._canvas_img, off_x, off_y)
            self.canvas.itemconfigure(self._canvas_img, image=self._photo)

    def close(self) -> None:
        if not self._closed:
            self._closed = True
            try:
                self.root.destroy()
            except self._tk.TclError:
                pass


# ---------------------------------------------------------------------------
# Backend TEKKO ONE (Linux ARM 32-bit, libSDL2-2.0.so 2.0.9 + micro_gamepad)
# ---------------------------------------------------------------------------

SDL_INIT_TIMER = 0x00000001
SDL_INIT_VIDEO = 0x00000020
SDL_INIT_JOYSTICK = 0x00000200
SDL_INIT_EVENTS = 0x00004000
SDL_WINDOW_FULLSCREEN_DESKTOP = 0x00001001
SDL_RENDERER_SOFTWARE = 0x00000001
SDL_BLENDMODE_BLEND = 1
SDL_QUIT = 0x00000100
SDL_JOYBUTTONDOWN = 0x00000603

# Mapa raw verificado en hardware TEKKO ONE (/storage/joypads/micro_gamepad.cfg)
BTN_A = 0
BTN_B = 1
BTN_X = 2
BTN_Y = 3
BTN_L1 = 4
BTN_R1 = 5
BTN_L2 = 6
BTN_R2 = 7
BTN_SELECT = 8
BTN_START = 9
BTN_UP = 13
BTN_DOWN = 14
BTN_LEFT = 15
BTN_RIGHT = 16

_BTN_INDEX_TO_ACTION: dict[int, str] = {
    BTN_UP: "DPAD_UP",
    BTN_DOWN: "DPAD_DOWN",
    BTN_LEFT: "DPAD_LEFT",
    BTN_RIGHT: "DPAD_RIGHT",
    BTN_A: "A",
    BTN_B: "B",
    BTN_X: "X",
    BTN_Y: "Y",
    BTN_L1: "L1",
    BTN_R1: "R1",
    BTN_START: "START",
    BTN_SELECT: "SELECT",
}


class _SDLRect(ctypes.Structure):
    _fields_ = [("x", ctypes.c_int), ("y", ctypes.c_int), ("w", ctypes.c_int), ("h", ctypes.c_int)]


class _SDLJoyButtonEvent(ctypes.Structure):
    _fields_ = [
        ("type", ctypes.c_uint32),
        ("timestamp", ctypes.c_uint32),
        ("which", ctypes.c_int32),
        ("button", ctypes.c_uint8),
        ("state", ctypes.c_uint8),
        ("padding1", ctypes.c_uint8),
        ("padding2", ctypes.c_uint8),
    ]


class _SDLEvent(ctypes.Union):
    _fields_ = [
        ("type", ctypes.c_uint32),
        ("jbutton", _SDLJoyButtonEvent),
        ("padding", ctypes.c_uint8 * 56),
    ]


def _load_sdl2() -> tuple[ctypes.CDLL, str]:
    candidates: list[str] = []
    for base in ("/usr/lib", "/lib", "/usr/lib/arm-linux-gnueabihf", "/lib/arm-linux-gnueabihf"):
        for name in ("libSDL2-2.0.so.0", "libSDL2-2.0.so", "libSDL2.so"):
            p = os.path.join(base, name)
            if os.path.exists(p) and p not in candidates:
                candidates.append(p)
    for p in sorted(glob.glob("/usr/lib/libSDL2*.so*")):
        if p not in candidates:
            candidates.append(p)
    errors: list[str] = []
    for p in candidates:
        try:
            return ctypes.CDLL(p, mode=getattr(ctypes, "RTLD_GLOBAL", 0)), p
        except OSError as exc:
            errors.append(f"{p}: {exc}")
            continue
    raise RuntimeError(f"No se pudo cargar libSDL2 en esta maquina (probados: {candidates}; errores: {errors})")


class TekkoSDL2Backend:
    """Backend nativo SDL2 2.0.9 para TEKKO ONE (640x480 fullscreen, joystick raw micro_gamepad)."""

    input_profile: str = "tekko"

    def __init__(self) -> None:
        set_console_font_boost(True)
        self.sdl, self.sdl_path = _load_sdl2()
        self._bind()
        flags = SDL_INIT_TIMER | SDL_INIT_VIDEO | SDL_INIT_JOYSTICK | SDL_INIT_EVENTS
        if self.sdl.SDL_Init(flags) != 0:
            raise RuntimeError(f"SDL_Init fallo: {self._err()}")

        self.window = self.sdl.SDL_CreateWindow(
            b"Slacker U", 0x1FFF0000, 0x1FFF0000, SCREEN_W, SCREEN_H, SDL_WINDOW_FULLSCREEN_DESKTOP
        )
        if not self.window:
            self.sdl.SDL_Quit()
            raise RuntimeError(f"SDL_CreateWindow fallo: {self._err()}")

        self.renderer = self.sdl.SDL_CreateRenderer(self.window, -1, SDL_RENDERER_SOFTWARE)
        if not self.renderer:
            self.sdl.SDL_DestroyWindow(self.window)
            self.sdl.SDL_Quit()
            raise RuntimeError(f"SDL_CreateRenderer fallo: {self._err()}")

        self.sdl.SDL_SetRenderDrawBlendMode(self.renderer, SDL_BLENDMODE_BLEND)

        self.joystick = None
        if self.sdl.SDL_NumJoysticks() > 0:
            self.joystick = self.sdl.SDL_JoystickOpen(0)

        self._textures: set[tuple[int, int, int]] = set()  # (tex_ptr, w, h)
        self._text_cache: OrderedDict[tuple[str, str, tuple[int, int, int], int | None], tuple[int, int, int]] = OrderedDict()
        self._text_cache_max: int = 384
        self._prev_buttons: dict[str, bool] = {}

        # Esperar brevemente y capturar estado inicial del mando para no heredar
        # la pulsacion de A con la que se lanzo desde EmulationStation.
        self.sdl.SDL_Delay(250)
        ev = _SDLEvent()
        while self.sdl.SDL_PollEvent(ctypes.byref(ev)):
            pass
        self._prev_buttons = self._read_buttons()

        out_w, out_h = ctypes.c_int(), ctypes.c_int()
        self.sdl.SDL_GetRendererOutputSize(self.renderer, ctypes.byref(out_w), ctypes.byref(out_h))
        vdrv = self.sdl.SDL_GetCurrentVideoDriver()
        vdrv_s = vdrv.decode("utf-8", "replace") if vdrv else "none"
        print(
            f"[slacker-u] SDL2 ready path={self.sdl_path} video={vdrv_s} "
            f"out={out_w.value}x{out_h.value} joy={bool(self.joystick)}",
            file=sys.stderr,
            flush=True,
        )

    def _err(self) -> str:
        raw = self.sdl.SDL_GetError()
        return raw.decode("utf-8", "replace") if raw else "sin error SDL"

    def _bind(self) -> None:
        s = self.sdl
        s.SDL_Init.argtypes = [ctypes.c_uint32]
        s.SDL_Init.restype = ctypes.c_int
        s.SDL_Quit.argtypes = []
        s.SDL_Quit.restype = None
        s.SDL_GetError.argtypes = []
        s.SDL_GetError.restype = ctypes.c_char_p
        s.SDL_GetCurrentVideoDriver.argtypes = []
        s.SDL_GetCurrentVideoDriver.restype = ctypes.c_char_p
        s.SDL_Delay.argtypes = [ctypes.c_uint32]
        s.SDL_Delay.restype = None
        s.SDL_GetRendererOutputSize.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int)]
        s.SDL_GetRendererOutputSize.restype = ctypes.c_int
        s.SDL_CreateWindow.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint32]
        s.SDL_CreateWindow.restype = ctypes.c_void_p
        s.SDL_DestroyWindow.argtypes = [ctypes.c_void_p]
        s.SDL_CreateRenderer.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_uint32]
        s.SDL_CreateRenderer.restype = ctypes.c_void_p
        s.SDL_DestroyRenderer.argtypes = [ctypes.c_void_p]
        s.SDL_SetRenderDrawBlendMode.argtypes = [ctypes.c_void_p, ctypes.c_int]
        s.SDL_SetRenderDrawBlendMode.restype = ctypes.c_int
        s.SDL_SetRenderDrawColor.argtypes = [ctypes.c_void_p, ctypes.c_uint8, ctypes.c_uint8, ctypes.c_uint8, ctypes.c_uint8]
        s.SDL_RenderClear.argtypes = [ctypes.c_void_p]
        s.SDL_RenderFillRect.argtypes = [ctypes.c_void_p, ctypes.POINTER(_SDLRect)]
        s.SDL_RenderDrawRect.argtypes = [ctypes.c_void_p, ctypes.POINTER(_SDLRect)]
        s.SDL_RenderCopy.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(_SDLRect)]
        s.SDL_RenderCopy.restype = ctypes.c_int
        s.SDL_RenderPresent.argtypes = [ctypes.c_void_p]
        s.SDL_CreateRGBSurfaceFrom.argtypes = [
            ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
            ctypes.c_uint32, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_uint32,
        ]
        s.SDL_CreateRGBSurfaceFrom.restype = ctypes.c_void_p
        s.SDL_CreateTextureFromSurface.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
        s.SDL_CreateTextureFromSurface.restype = ctypes.c_void_p
        s.SDL_SetTextureBlendMode.argtypes = [ctypes.c_void_p, ctypes.c_int]
        s.SDL_SetTextureBlendMode.restype = ctypes.c_int
        s.SDL_FreeSurface.argtypes = [ctypes.c_void_p]
        s.SDL_DestroyTexture.argtypes = [ctypes.c_void_p]
        s.SDL_PollEvent.argtypes = [ctypes.POINTER(_SDLEvent)]
        s.SDL_PollEvent.restype = ctypes.c_int
        s.SDL_NumJoysticks.restype = ctypes.c_int
        s.SDL_JoystickOpen.argtypes = [ctypes.c_int]
        s.SDL_JoystickOpen.restype = ctypes.c_void_p
        s.SDL_JoystickClose.argtypes = [ctypes.c_void_p]
        s.SDL_JoystickUpdate.argtypes = []
        s.SDL_JoystickGetButton.argtypes = [ctypes.c_void_p, ctypes.c_int]
        s.SDL_JoystickGetButton.restype = ctypes.c_uint8
        s.SDL_JoystickGetAxis.argtypes = [ctypes.c_void_p, ctypes.c_int]
        s.SDL_JoystickGetAxis.restype = ctypes.c_int16

    def upload_surface(self, surf: PixelSurface) -> Any:
        raw = ctypes.create_string_buffer(bytes(surf.buf))
        # Orden en memoria little-endian: R, G, B, A
        sdl_surf = self.sdl.SDL_CreateRGBSurfaceFrom(
            raw, surf.w, surf.h, 32, surf.w * 4,
            0x000000FF, 0x0000FF00, 0x00FF0000, 0xFF000000,
        )
        if not sdl_surf:
            raise RuntimeError(f"SDL_CreateRGBSurfaceFrom fallo: {self._err()}")
        try:
            tex = self.sdl.SDL_CreateTextureFromSurface(self.renderer, sdl_surf)
            if not tex:
                raise RuntimeError(f"SDL_CreateTextureFromSurface fallo: {self._err()}")
            self.sdl.SDL_SetTextureBlendMode(tex, SDL_BLENDMODE_BLEND)
        finally:
            self.sdl.SDL_FreeSurface(sdl_surf)
        handle = (tex, surf.w, surf.h)
        self._textures.add(handle)
        return handle

    def destroy_texture(self, handle: Any) -> None:
        if handle is None:
            return
        if handle in self._textures:
            self._textures.discard(handle)
            try:
                self.sdl.SDL_DestroyTexture(handle[0])
            except (ctypes.ArgumentError, OSError) as exc:
                print(f"[slacker-u] WARN destroy_texture fallo: {exc}", file=sys.stderr, flush=True)

    def clear(self, rgb: tuple[int, int, int]) -> None:
        self.sdl.SDL_SetRenderDrawColor(self.renderer, rgb[0], rgb[1], rgb[2], 255)
        self.sdl.SDL_RenderClear(self.renderer)

    def blit_texture(self, handle: Any, x: int, y: int) -> None:
        tex, w, h = handle
        dst = _SDLRect(int(x), int(y), w, h)
        self.sdl.SDL_RenderCopy(self.renderer, tex, None, ctypes.byref(dst))

    def fill_rect(self, x: int, y: int, w: int, h: int, rgb: tuple[int, int, int], alpha: int = 255) -> None:
        if w <= 0 or h <= 0:
            return
        self.sdl.SDL_SetRenderDrawColor(self.renderer, rgb[0], rgb[1], rgb[2], int(alpha))
        self.sdl.SDL_RenderFillRect(self.renderer, ctypes.byref(_SDLRect(int(x), int(y), int(w), int(h))))

    def rect_outline(self, x: int, y: int, w: int, h: int, rgb: tuple[int, int, int]) -> None:
        if w <= 0 or h <= 0:
            return
        self.sdl.SDL_SetRenderDrawColor(self.renderer, rgb[0], rgb[1], rgb[2], 255)
        self.sdl.SDL_RenderDrawRect(self.renderer, ctypes.byref(_SDLRect(int(x), int(y), int(w), int(h))))

    def draw_text(
        self,
        text: str,
        x: int,
        y: int,
        rgb: tuple[int, int, int],
        scale: int = 1,
        max_x: int = SCREEN_W,
    ) -> None:
        self.sdl.SDL_SetRenderDrawColor(self.renderer, rgb[0], rgb[1], rgb[2], 255)
        cx = int(x)
        cy = int(y)
        for raw_ch in text:
            ch = sanitize_char(raw_ch)
            glyph = GLYPHS.get(ch, GLYPHS["?"])
            for row, bits in enumerate(glyph):
                if not bits:
                    continue
                for bit in range(5):
                    if bits & (1 << (4 - bit)):
                        px = cx + bit * scale
                        if 0 <= px < max_x:
                            self.sdl.SDL_RenderFillRect(
                                self.renderer, ctypes.byref(_SDLRect(px, cy + row * scale, scale, scale))
                            )
            cx += 6 * scale
            if cx >= max_x:
                break

    def _get_cached_ui_text_tex(
        self,
        text: str,
        size: str,
        rgb: tuple[int, int, int],
        max_w: int,
    ) -> tuple[int, int, int] | None:
        glyphs = [get_ui_glyph(ch, size) for ch in text]
        full_w = sum(adv for adv, _ in glyphs)
        if full_w <= 0:
            return None
        clipped = full_w > max_w
        key = (text, size, rgb, max_w if clipped else None)
        cached = self._text_cache.get(key)
        if cached is not None:
            self._text_cache.move_to_end(key)
            return cached

        w = min(full_w, max_w)
        max_y = 0
        for _, spans in glyphs:
            for sy, _, _ in spans:
                if sy > max_y:
                    max_y = sy
        h = max_y + 1
        if w <= 0 or h <= 0:
            return None

        buf = bytearray(w * h * 4)
        px_bytes = bytes((rgb[0], rgb[1], rgb[2], 255))
        cx = 0
        for adv, spans in glyphs:
            for sy, sx, sw in spans:
                px0 = cx + sx
                if px0 >= w:
                    continue
                px_start = max(0, px0)
                px_end = min(w, px0 + sw)
                span_w = px_end - px_start
                if span_w > 0:
                    off = (sy * w + px_start) * 4
                    buf[off : off + span_w * 4] = px_bytes * span_w
            cx += adv
            if cx >= w:
                break

        raw = ctypes.create_string_buffer(bytes(buf))
        sdl_surf = self.sdl.SDL_CreateRGBSurfaceFrom(
            raw, w, h, 32, w * 4,
            0x000000FF, 0x0000FF00, 0x00FF0000, 0xFF000000,
        )
        if not sdl_surf:
            return None
        try:
            tex = self.sdl.SDL_CreateTextureFromSurface(self.renderer, sdl_surf)
            if not tex:
                return None
            self.sdl.SDL_SetTextureBlendMode(tex, SDL_BLENDMODE_BLEND)
        finally:
            self.sdl.SDL_FreeSurface(sdl_surf)

        handle = (tex, w, h)
        self._text_cache[key] = handle
        while len(self._text_cache) > self._text_cache_max:
            _, old_handle = self._text_cache.popitem(last=False)
            try:
                self.sdl.SDL_DestroyTexture(old_handle[0])
            except (ctypes.ArgumentError, OSError):
                pass
        return handle

    def draw_ui_text(
        self,
        text: str,
        x: int,
        y: int,
        rgb: tuple[int, int, int],
        size: str = "md",
        max_x: int = SCREEN_W,
        shadow: tuple[int, int, int] | None = None,
    ) -> None:
        if not text:
            return
        if shadow is not None:
            self.draw_ui_text(text, x + 1, y + 1, shadow, size=size, max_x=max_x, shadow=None)
        cx = int(x)
        cy = int(y)
        avail_w = int(max_x) - cx
        if cx >= 0 and avail_w > 0 and len(text) >= 2:
            cached = self._get_cached_ui_text_tex(text, size, rgb, avail_w)
            if cached is not None:
                tex, tw, th = cached
                dst = _SDLRect(cx, cy, tw, th)
                self.sdl.SDL_RenderCopy(self.renderer, tex, None, ctypes.byref(dst))
                return
        self.sdl.SDL_SetRenderDrawColor(self.renderer, rgb[0], rgb[1], rgb[2], 255)
        for raw_ch in text:
            adv, spans = get_ui_glyph(raw_ch, size)
            for sy, sx, sw in spans:
                px0 = cx + sx
                if px0 >= max_x:
                    continue
                px_start = max(0, px0)
                px_end = min(max_x, px0 + sw)
                w = px_end - px_start
                if w > 0:
                    self.sdl.SDL_RenderFillRect(
                        self.renderer, ctypes.byref(_SDLRect(px_start, cy + sy, w, 1))
                    )
            cx += adv
            if cx >= max_x:
                break

    def _read_buttons(self) -> dict[str, bool]:
        self.sdl.SDL_JoystickUpdate()
        if not self.joystick:
            return {}
        btn = lambda idx: bool(self.sdl.SDL_JoystickGetButton(self.joystick, idx))
        ax0 = int(self.sdl.SDL_JoystickGetAxis(self.joystick, 0))
        ax1 = int(self.sdl.SDL_JoystickGetAxis(self.joystick, 1))
        dead = 11000
        return {
            "DPAD_UP": btn(BTN_UP) or ax1 < -dead,
            "DPAD_DOWN": btn(BTN_DOWN) or ax1 > dead,
            "DPAD_LEFT": btn(BTN_LEFT) or ax0 < -dead,
            "DPAD_RIGHT": btn(BTN_RIGHT) or ax0 > dead,
            "A": btn(BTN_A),
            "B": btn(BTN_B),
            "X": btn(BTN_X),
            "Y": btn(BTN_Y),
            "L1": btn(BTN_L1),
            "R1": btn(BTN_R1),
            "START": btn(BTN_START),
            "SELECT": btn(BTN_SELECT),
        }

    def poll_input(self) -> InputState:
        quit_req = False
        event_pressed: set[str] = set()
        ev = _SDLEvent()
        while self.sdl.SDL_PollEvent(ctypes.byref(ev)):
            if ev.type == SDL_QUIT:
                quit_req = True
            elif ev.type == SDL_JOYBUTTONDOWN:
                act = _BTN_INDEX_TO_ACTION.get(int(ev.jbutton.button))
                if act:
                    event_pressed.add(act)

        now = self._read_buttons()
        if now.get("SELECT") and now.get("START"):
            quit_req = True

        polled_pressed = {k for k, v in now.items() if v and not self._prev_buttons.get(k, False)}
        pressed = event_pressed | polled_pressed
        self._prev_buttons = now
        return InputState(
            up=now.get("DPAD_UP", False) or ("DPAD_UP" in event_pressed),
            down=now.get("DPAD_DOWN", False) or ("DPAD_DOWN" in event_pressed),
            left=now.get("DPAD_LEFT", False) or ("DPAD_LEFT" in event_pressed),
            right=now.get("DPAD_RIGHT", False) or ("DPAD_RIGHT" in event_pressed),
            pressed=pressed,
            quit_requested=quit_req,
        )

    def present(self) -> None:
        self.sdl.SDL_RenderPresent(self.renderer)

    def close(self) -> None:
        for tex, _, _ in list(self._textures):
            try:
                self.sdl.SDL_DestroyTexture(tex)
            except (ctypes.ArgumentError, OSError) as exc:
                print(f"[slacker-u] WARN SDL_DestroyTexture fallo: {exc}", file=sys.stderr, flush=True)
        self._textures.clear()
        for tex, _, _ in list(self._text_cache.values()):
            try:
                self.sdl.SDL_DestroyTexture(tex)
            except (ctypes.ArgumentError, OSError):
                pass
        self._text_cache.clear()
        if self.joystick:
            try:
                self.sdl.SDL_JoystickClose(self.joystick)
            except (ctypes.ArgumentError, OSError) as exc:
                print(f"[slacker-u] WARN SDL_JoystickClose fallo: {exc}", file=sys.stderr, flush=True)
        if self.renderer:
            self.sdl.SDL_DestroyRenderer(self.renderer)
        if self.window:
            self.sdl.SDL_DestroyWindow(self.window)
        self.sdl.SDL_Quit()
        set_console_font_boost(False)
