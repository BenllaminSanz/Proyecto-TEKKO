#!/usr/bin/python3
"""Punto de entrada de Slacker U (Windows Tkinter/PIL y TEKKO ONE SDL2)."""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from slacker_u.backends import PILCanvasBackend, TekkoSDL2Backend, WindowsTkBackend
from slacker_u.constants import ENDINGS_META, UI_GREEN, InputState
from slacker_u.engine import SlackerUGame, run_game_loop


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Slacker U — Comedia universitaria isometrica")
    parser.add_argument(
        "--backend",
        choices=("auto", "windows", "tekko", "headless"),
        default="auto",
        help="Backend grafico (auto elige windows en Win32 y tekko en Linux)",
    )
    parser.add_argument("--scale", type=float, default=0.0, help="Escala ventana Windows (0=autoajuste, 1=640x480, 1.5=960x720)")
    parser.add_argument("--fps", type=int, default=30, help="FPS objetivo (por defecto 30)")
    parser.add_argument(
        "--no-asset-sync",
        action="store_true",
        help="No sincroniza automaticamente PNGs modulares en Windows al iniciar",
    )
    parser.add_argument("--screenshot", type=Path, default=None, help="Renderiza captura PNG y sale (modo headless)")
    parser.add_argument(
        "--scene",
        choices=(
            "title",
            "dorm",
            "quad",
            "cafe",
            "dialogue",
            "phone",
            "shop",
            "fridge",
            "inventory",
            "barista",
            "barista_summary",
            "controls",
            "slots",
            "ending",
        ),
        default="quad",
    )
    return parser.parse_args(argv)


def _sync_modular_assets_if_needed(data_dir: Path) -> None:
    """En Windows, re-exporta modular_chars.json si hay PNGs fuente mas recientes."""
    if os.name != "nt":
        return
    art_root = Path(__file__).resolve().parent.parent / "slacker-studio"
    export_script = art_root / "modular_v1" / "export_to_game.py"
    if not export_script.is_file():
        return
    target_json = data_dir / "modular_chars.json"
    target_mtime = target_json.stat().st_mtime if target_json.is_file() else -1.0
    newest_src = -1.0
    sources: list[Path] = []
    mod_dir = art_root / "modular_v1" / "modules"
    if mod_dir.is_dir():
        sources.extend(mod_dir.rglob("*.png"))
    rec_dir = art_root / "modular_v1" / "recipes"
    if rec_dir.is_dir():
        sources.extend(rec_dir.glob("*.json"))
    f0_dir = art_root / "fase0_base"
    if f0_dir.is_dir():
        sources.extend(f0_dir.glob("*_96x112.png"))
        sources.extend(f0_dir.glob("*_12x14.png"))
    for p in sources:
        try:
            mt = p.stat().st_mtime
        except OSError:
            continue
        if mt > newest_src:
            newest_src = mt
    if newest_src > target_mtime:
        subprocess.run(
            [sys.executable, str(export_script), "--source", "auto_launch", "--no-ingame-shots"],
            cwd=str(export_script.parent),
            check=False,
        )


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    data_dir = BASE_DIR / "slacker_u" / "data"
    saves_dir = BASE_DIR / "saves"
    if not args.no_asset_sync and args.backend != "tekko":
        _sync_modular_assets_if_needed(data_dir)

    if args.screenshot is not None or args.backend == "headless":
        backend = PILCanvasBackend()
        game = SlackerUGame(data_dir, saves_dir, backend)
        if args.scene == "title":
            game.mode = "title"
        elif args.scene == "slots":
            game._open_slots("load", "title")
        else:
            game.reset_new_game()
            if args.scene == "quad":
                game.room_id = "quad"
                game.px, game.py = 4.5, 4.0
                game.facing = "SE"
                game.active_bark_npc = "leo"
                game.active_bark_text = "Alguien vio mi tarea?"
                game.active_bark_ttl = 3.0
            elif args.scene == "cafe":
                game.room_id = "cafe"
                game.px, game.py = 4.0, 4.0
                game.facing = "SE"
                game.active_bark_npc = "valeria"
                game.active_bark_text = "No vas a creer lo que paso!"
                game.active_bark_ttl = 3.0
            elif args.scene == "dialogue":
                game.room_id = "quad"
                game.px, game.py = 2.5, 3.0
                game.facing = "NW"
                game._interact_with("npc", game.npcs["leo"])
            elif args.scene == "phone":
                game.mode = "phone"
            elif args.scene == "shop":
                game.room_id = "cafe"
                game.toasts.clear()
                game.open_shop("cafe")
            elif args.scene == "fridge":
                game.room_id = "dorm"
                game.add_item("pizza_fria", 1)
                game.add_item("apuntes", 1)
                game.open_fridge()
            elif args.scene == "inventory":
                game.toasts.clear()
                game.add_item("apuntes", 1)
                game.add_item("pizza_fria", 1)
                game.add_item("cafe_gourmet", 1)
                game.add_item("pase_vip", 1)
                game.mode = "phone"
                game.phone_tab = 1
            elif args.scene == "barista":
                game.room_id = "cafe"
                game.start_barista_minigame(seed=42)
                game.barista.update(
                    {
                        "orders_done": 2,
                        "streak": 2,
                        "best_streak": 2,
                        "base_pay": 10,
                        "tips_pay": 1,
                        "step": 1,
                        "time_left": 31.0,
                        "feedback_text": "Pedido listo! +$6",
                        "feedback_color": UI_GREEN,
                        "feedback_ttl": 1.0,
                    }
                )
            elif args.scene == "barista_summary":
                game.room_id = "cafe"
                game.start_barista_minigame(seed=42)
                game.barista.update(
                    {
                        "stage": "summary",
                        "time_left": 0.0,
                        "orders_done": 5,
                        "streak": 3,
                        "best_streak": 3,
                        "base_pay": 29,
                        "tips_pay": 6,
                    }
                )
            elif args.scene == "controls":
                game._open_controls("play")
            elif args.scene == "ending":
                game.day_index = 2
                game.minutes = 16 * 60 + 45
                game.stats["homework"] = 100
                game.stats["money"] = 42
                game.profile = {
                    **game.profile,
                    "endings_unlocked": ["ruta1_milagro"],
                    "medals": [ENDINGS_META["ruta1_milagro"]["medal"]],
                }
                game.current_ending = {
                    **ENDINGS_META["ruta1_milagro"],
                    "custom_note": ENDINGS_META["ruta1_milagro"]["description"],
                }
                game.mode = "ending"
        game.render()
        if args.screenshot is not None:
            backend.save_png(args.screenshot)
        backend.close()
        return 0

    chosen = args.backend
    if chosen == "auto":
        chosen = "windows" if os.name == "nt" else "tekko"

    backend = WindowsTkBackend(scale=args.scale) if chosen == "windows" else TekkoSDL2Backend()
    try:
        game = SlackerUGame(data_dir, saves_dir, backend)
        run_game_loop(game, backend.poll_input, target_fps=args.fps)
    finally:
        backend.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
