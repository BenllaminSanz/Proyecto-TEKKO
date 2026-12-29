#!/usr/bin/env python3
"""Re-importa un JSON exportado por el Estudio Unificado (slacker_u_studio_edits_v2)
o por los editores legacy (*_base_*_edits.json) hacia modular_v1 y modular_chars.json.

Uso:
  apply_editor_export.py [ruta_al_json] [--dry-run] [--no-dialog]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import List, Optional, Tuple

MOD_ROOT = Path(__file__).resolve().parent
if str(MOD_ROOT) not in sys.path:
    sys.path.insert(0, str(MOD_ROOT))

import studio_catalog  # noqa: E402


def get_search_dirs() -> List[Path]:
    raw_dirs: List[Path] = [studio_catalog.MOD_ROOT, studio_catalog.ROOT, Path.cwd()]
    if os.name == "nt":
        try:
            import winreg

            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders",
            ) as key:
                dl_val, _ = winreg.QueryValueEx(key, "{374DE290-123F-4565-9164-39C4925E467B}")
                if dl_val:
                    raw_dirs.append(Path(os.path.expandvars(str(dl_val))))
        except OSError:
            pass
    userprofile = os.environ.get("USERPROFILE")
    if userprofile:
        up = Path(userprofile)
        raw_dirs.extend(
            [
                up / "Downloads",
                up / "Descargas",
                up / "OneDrive" / "Downloads",
                up / "OneDrive" / "Descargas",
                up / "Desktop",
                up / "OneDrive" / "Desktop",
            ]
        )
    unique_dirs: List[Path] = []
    seen: set[str] = set()
    for d in raw_dirs:
        try:
            if not d.is_dir():
                continue
            key_str = os.path.normcase(str(d.resolve()))
        except OSError:
            continue
        if key_str not in seen:
            seen.add(key_str)
            unique_dirs.append(d)
    return unique_dirs


def pick_json_dialog() -> Optional[Path]:
    try:
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        try:
            chosen = filedialog.askopenfilename(
                title="Selecciona slacker_u_studio_edits.json o *_edits.json",
                filetypes=[("Archivos JSON", "*.json"), ("Todos los archivos", "*.*")],
                initialdir=str(studio_catalog.MOD_ROOT),
            )
        finally:
            root.destroy()
        return Path(chosen) if chosen else None
    except Exception:
        return None


def find_latest_json(allow_dialog: bool = True) -> Tuple[Optional[Path], List[Path]]:
    search_dirs = get_search_dirs()
    candidates: List[Path] = []
    for d in search_dirs:
        try:
            candidates.extend(d.glob("slacker_u_studio_edits*.json"))
            candidates.extend(d.glob("*_base_*_edits*.json"))
        except OSError:
            pass
    if candidates:
        candidates.sort(key=lambda p: p.stat().st_mtime, reverse=True)
        return candidates[0], search_dirs
    if allow_dialog:
        chosen = pick_json_dialog()
        if chosen is not None:
            return chosen, search_dirs
    return None, search_dirs


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Aplica cambios JSON del Estudio Unificado de Slacker U a modular_v1 y el juego."
    )
    parser.add_argument("json_path", nargs="?", help="Ruta al archivo JSON de cambios (opcional).")
    parser.add_argument("--dry-run", action="store_true", help="Valida y muestra diferencias sin escribir.")
    parser.add_argument("--no-dialog", action="store_true", help="No abre selector grafico si falta JSON.")
    args = parser.parse_args()

    if args.json_path:
        json_path = Path(args.json_path)
    else:
        found, dirs = find_latest_json(allow_dialog=not args.no_dialog)
        if found is None:
            print("[AVISO] No se encontro ningun JSON de cambios.")
            for d in dirs:
                print(f"  - {d}")
            raise SystemExit(1)
        json_path = found

    if not json_path.is_file():
        print(f"[ERROR] No existe el archivo: {json_path}")
        raise SystemExit(1)

    print(f"[READ] {json_path}")
    payload = json.loads(json_path.read_text(encoding="utf-8"))
    res = studio_catalog.apply_studio_edits(payload, dry_run=args.dry_run, rebuild_html=not args.dry_run)

    cm = res["changed_modules"]
    cb = res["changed_busts"]
    cc = res.get("changed_crops") or {}
    print(
        f"[CHECK] {res['validated_modules']} modulos ({len(cm)} con cambios), "
        f"{res['validated_busts']} bustos ({len(cb)} con cambios), "
        f"{len(cc)} encuadres de retrato modificados."
    )
    for rel, diff in cm.items():
        print(f"  - [MOD] {rel}: {diff} px")
    for rel, diff in cb.items():
        print(f"  - [BUST] {rel}: {diff} px")
    for bid, crop in cc.items():
        print(f"  - [CROP] {bid}: {crop}")

    if args.dry_run:
        print("[DRY-RUN] Sin escrituras en disco.")
        return
    if not cm and not cb and not cc:
        print("[OK] Sin diferencias respecto a los archivos actuales.")
        return

    print(f"[BACKUP] {res['backup_dir']}")
    print(f"[OK] modular_chars.json actualizado ({res['game_json_kb']} KB) y editor_slacker_u.html regenerado.")


if __name__ == "__main__":
    main()
