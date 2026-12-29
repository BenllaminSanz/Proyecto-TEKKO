#!/usr/bin/env python3
"""Generador del Estudio Unificado de Pixel Art de Slacker U (editor_slacker_u.html).

Un solo programa offline/online donde puedes:
  - Elegir cualquier personaje (Hombre BASE, Mujer BASE y NPCs modulares en npcs.json).
  - Alternar entre Sprite SE/SW (40x72), Sprite NE/NW (40x72) y Busto (96x112 + retrato 56x56).
  - Ver los NPCs con sus colores reales de juego mientras editas modulos reutilizables.
  - Guardar y actualizar el juego directamente (via iniciar_editor.py) o exportar JSON offline.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

MOD_ROOT = Path(__file__).resolve().parent
if str(MOD_ROOT) not in sys.path:
    sys.path.insert(0, str(MOD_ROOT))

import studio_catalog  # noqa: E402

OUT_HTML = MOD_ROOT / "editor_slacker_u.html"

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Slacker U · Estudio Unificado de Pixel Art</title>
<style>
  :root {
    --bg: #11141d;
    --panel: #191d29;
    --panel-2: #212636;
    --border: #2f364d;
    --text: #e6e9f2;
    --muted: #9aa3b8;
    --accent: #5ab552;
    --accent-2: #36c5f4;
    --warn: #f3a833;
    --danger: #ec273f;
    --radius: 8px;
  }
  * { box-sizing: border-box; }
  html, body {
    margin: 0; padding: 0; height: 100vh;
    background: var(--bg); color: var(--text);
    font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
    font-size: 13px;
  }
  body {
    display: flex; flex-direction: column; overflow: hidden;
  }
  canvas { image-rendering: pixelated; image-rendering: crisp-edges; }
  button, select, input[type="range"] { font-family: inherit; font-size: 12px; }
  button {
    background: var(--panel-2); color: var(--text);
    border: 1px solid var(--border); border-radius: 6px;
    padding: 5px 9px; cursor: pointer;
    transition: background .12s, border-color .12s;
  }
  button:hover:not(:disabled) { background: #2b3146; border-color: #465070; }
  button:disabled { opacity: .45; cursor: not-allowed; }
  button.active { background: #26482b; border-color: var(--accent); color: #dff8da; }
  button.primary { background: #1e5232; border-color: var(--accent); color: #e8ffe4; font-weight: 600; }
  button.primary:hover:not(:disabled) { background: #266940; }
  button.accent-blue { background: #1b3d5c; border-color: var(--accent-2); color: #e4f7ff; font-weight: 600; }
  button.accent-blue:hover:not(:disabled) { background: #22507a; }
  button.danger-btn:hover:not(:disabled) { border-color: var(--danger); color: #ffd0d5; }
  select {
    background: var(--panel-2); color: var(--text);
    border: 1px solid var(--border); border-radius: 6px;
    padding: 4px 7px;
  }

  header {
    display: flex; align-items: center; justify-content: space-between;
    gap: 10px; padding: 8px 14px;
    background: var(--panel); border-bottom: 1px solid var(--border);
    flex-wrap: wrap;
  }
  header .title-row { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
  header h1 { margin: 0; font-size: 15px; font-weight: 700; letter-spacing: .2px; }
  .badge {
    font-size: 11px; padding: 2px 8px; border-radius: 999px;
    background: #232a3e; border: 1px solid var(--border); color: var(--muted);
    white-space: nowrap;
  }
  .badge.online { background: #183622; border-color: var(--accent); color: #c7f7be; }
  .badge.offline { background: #362a16; border-color: var(--warn); color: #ffe0a3; }
  .badge.dirty { background: #3b2a10; border-color: var(--warn); color: #ffd88a; }

  .char-bar {
    display: flex; align-items: center; gap: 8px; flex-wrap: wrap;
    padding: 7px 14px; background: #151924; border-bottom: 1px solid var(--border);
  }
  .char-bar select { min-width: 240px; font-weight: 600; color: #f6e8e0; }
  .view-tabs { display: flex; gap: 4px; margin-left: 6px; }
  .view-tabs button { padding: 5px 12px; font-weight: 600; }
  .view-tabs button.active { background: #1b3d5c; border-color: var(--accent-2); color: #e4f7ff; }
  .header-actions { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }

  .workspace {
    display: grid;
    grid-template-columns: 272px minmax(280px, 1fr) 364px;
    flex: 1;
    min-height: 0;
  }
  .workspace.hide-left { grid-template-columns: minmax(280px, 1fr) 364px; }
  .workspace.hide-left #leftPanel { display: none; }
  .workspace.hide-right { grid-template-columns: 272px minmax(280px, 1fr); }
  .workspace.hide-right #rightPanel { display: none; }
  .workspace.hide-left.hide-right { grid-template-columns: 1fr; }
  .panel {
    background: var(--panel); border-right: 1px solid var(--border);
    display: flex; flex-direction: column; overflow: hidden;
    min-width: 0; min-height: 0;
  }
  .panel:last-child { border-right: none; border-left: 1px solid var(--border); }
  .panel-title {
    display: flex; align-items: center; justify-content: space-between;
    gap: 6px;
    padding: 6px 10px; font-size: 11px; font-weight: 700;
    text-transform: uppercase; letter-spacing: .5px; color: var(--muted);
    border-bottom: 1px solid var(--border); background: #161a24;
    flex-shrink: 0;
  }
  .panel-title-actions { display: flex; align-items: center; gap: 4px; }
  .mini-btn {
    padding: 2px 6px; font-size: 11px; line-height: 1.2;
    border-radius: 5px;
  }
  .icon-btn {
    display: inline-flex; align-items: center; justify-content: center;
    width: 28px; height: 28px; padding: 0; flex-shrink: 0;
  }
  .icon-btn svg { width: 16px; height: 16px; display: block; }
  .icon-btn.sm { width: 24px; height: 24px; }
  .icon-btn.sm svg { width: 14px; height: 14px; }
  button.erase-toggle {
    padding: 0 7px; height: 28px; font-size: 11px; font-weight: 600;
    color: var(--muted); display: inline-flex; align-items: center; gap: 4px;
  }
  button.erase-toggle.active {
    background: #5a1f29; border-color: var(--danger); color: #ffd9de;
  }
  .char-bar-right {
    margin-left: auto; display: flex; align-items: center; gap: 5px; flex-wrap: wrap;
  }
  .menu-wrap { position: relative; }
  .dropdown-menu {
    position: absolute; right: 0; top: calc(100% + 5px);
    min-width: 268px; padding: 8px;
    background: #1b2030; border: 1px solid #404a6b; border-radius: 8px;
    box-shadow: 0 12px 32px #000b; z-index: 200;
    display: flex; flex-direction: column; gap: 4px;
  }
  .menu-section-title {
    font-size: 10px; font-weight: 700; text-transform: uppercase;
    letter-spacing: .5px; color: var(--muted); padding: 4px 4px 2px;
  }
  .menu-item {
    display: flex; align-items: center; gap: 7px;
    padding: 4px 6px; border-radius: 5px; cursor: pointer;
    font-size: 12px; color: var(--text); user-select: none;
  }
  .menu-item:hover { background: #262e45; }
  .menu-item.sub { padding-left: 22px; color: #c7d0e4; font-size: 11px; }
  .menu-item input[type="checkbox"] { margin: 0; cursor: pointer; }
  .menu-sep { height: 1px; background: var(--border); margin: 4px 0; }
  .sub-header {
    display: flex; align-items: center; justify-content: space-between;
    gap: 6px; padding: 5px 8px;
    background: #171b27; border-bottom: 1px solid var(--border);
    font-size: 10px; font-weight: 700; text-transform: uppercase;
    letter-spacing: .5px; color: var(--muted);
    cursor: pointer; user-select: none;
  }
  .sub-header:hover { background: #1d2232; color: var(--text); }
  .sub-header .sh-left { display: flex; align-items: center; gap: 6px; min-width: 0; }
  .sub-header .sh-right { display: flex; align-items: center; gap: 5px; }
  .mini-swatch-pill {
    display: inline-flex; align-items: center; gap: 4px;
    font-family: monospace; font-size: 10px; color: var(--text);
    text-transform: none; letter-spacing: 0;
  }
  .mini-swatch-dot {
    width: 11px; height: 11px; border-radius: 3px; border: 1px solid #fff4;
    display: inline-block;
  }
  .sec-card {
    border: 1px solid var(--border); border-radius: 6px; overflow: hidden;
    background: #151924; flex-shrink: 0;
  }
  .sec-card .sec-body { padding: 8px; }
  .sec-card .sub-header { border-bottom: 1px solid var(--border); }
  .sec-card.collapsed .sub-header { border-bottom: none; }
  .sec-card.collapsed .sec-body { display: none; }

  /* Panel izquierdo */
  .left-body { display: flex; flex-direction: column; flex: 1; overflow: hidden; }
  .modules-scroll { flex: 1; overflow-y: auto; padding: 6px; min-height: 0; }
  .mod-group-title {
    font-size: 10px; text-transform: uppercase; letter-spacing: .6px;
    color: var(--muted); padding: 6px 4px 3px; font-weight: 700;
  }
  .mod-item {
    display: flex; align-items: center; gap: 8px;
    padding: 4px 6px; border-radius: 6px;
    border: 1px solid transparent; cursor: pointer; margin-bottom: 2px;
  }
  .mod-item:hover { background: var(--panel-2); }
  .mod-item.active { background: #1f2e42; border-color: var(--accent-2); }
  .mod-thumb-wrap {
    width: 30px; height: 40px; flex-shrink: 0;
    display: flex; align-items: center; justify-content: center;
    background: repeating-conic-gradient(#242a3a 0% 25%, #1c202d 0% 50%) 0 0 / 8px 8px;
    border-radius: 4px; border: 1px solid var(--border); overflow: hidden;
  }
  .mod-thumb-wrap.bust-thumb { width: 34px; height: 40px; }
  .mod-thumb-wrap.furn-thumb { width: 44px; height: 38px; padding: 2px; }
  .mod-thumb { max-width: 100%; max-height: 100%; object-fit: contain; }
  .mod-meta { min-width: 0; flex: 1; }
  .mod-name { font-size: 12px; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .mod-id { font-size: 10px; color: var(--muted); display: flex; align-items: center; gap: 4px; }
  .tag-pill {
    font-size: 9px; padding: 1px 4px; border-radius: 3px;
    background: #2b3248; color: #b9c4dc;
  }
  .tag-pill.var { background: #264430; color: #aeeab0; }
  .tag-pill.shared { background: #3b2d18; color: #ffd48a; }
  .mod-dot {
    width: 8px; height: 8px; border-radius: 50%;
    background: var(--warn); flex-shrink: 0; opacity: 0;
  }
  .mod-item.dirty .mod-dot { opacity: 1; }

  .palette-box {
    border-top: 1px solid var(--border); background: #151822; flex-shrink: 0;
  }
  .palette-box.collapsed .sub-header { border-bottom: none; }
  .palette-box.collapsed .palette-content { display: none; }
  .palette-content { padding: 8px; }
  .palette-active { display: flex; align-items: center; gap: 8px; margin-bottom: 6px; }
  .active-swatch {
    width: 28px; height: 28px; border-radius: 6px;
    border: 2px solid #fff3; flex-shrink: 0;
  }
  .active-color-hex { font-family: monospace; font-weight: 700; font-size: 13px; }
  .active-color-sub { font-size: 10px; color: var(--muted); }
  .palette-grid { display: grid; grid-template-columns: repeat(7, 1fr); gap: 3px; }
  .swatch {
    height: 22px; border-radius: 4px; border: 1px solid #0008;
    cursor: pointer; position: relative;
  }
  .swatch.active { outline: 2px solid #fff; outline-offset: -1px; z-index: 2; }
  .swatch.recolored::before {
    content: ""; position: absolute; left: 2px; top: 2px;
    width: 4px; height: 4px; border-radius: 50%;
    background: #36c5f4; box-shadow: 0 0 2px #000;
  }
  .swatch.used::after {
    content: ""; position: absolute; right: 2px; bottom: 2px;
    width: 5px; height: 5px; border-radius: 50%;
    background: #fff; box-shadow: 0 0 2px #000;
  }

  /* Panel central */
  .toolbar {
    display: flex; align-items: center; gap: 6px; flex-wrap: wrap;
    padding: 5px 10px; background: #161a24; border-bottom: 1px solid var(--border);
    flex-shrink: 0;
  }
  .tb-group { display: flex; align-items: center; gap: 3px; }
  .tb-sep { width: 1px; height: 20px; background: var(--border); margin: 0 2px; }
  .tb-label { font-size: 11px; color: var(--muted); margin-right: 2px; }
  .canvas-stage {
    flex: 1; overflow: auto; display: flex;
    padding: 16px; background: #0e1118;
    min-width: 0; min-height: 0;
  }
  .canvas-frame {
    margin: auto; flex-shrink: 0;
    border: 1px solid var(--border); box-shadow: 0 8px 28px #0008;
    background: repeating-conic-gradient(#242a3a 0% 25%, #1c202d 0% 50%) 0 0 / 16px 16px;
    line-height: 0;
  }
  #editorCanvas { cursor: crosshair; display: block; }
  .status-bar {
    display: flex; gap: 14px; padding: 5px 12px; font-size: 11px;
    background: #141822; border-top: 1px solid var(--border); color: var(--muted);
    flex-wrap: wrap;
  }
  .status-bar strong { color: var(--text); font-family: monospace; }

  /* Panel derecho */
  .right-scroll { flex: 1; overflow-y: auto; padding: 10px; display: flex; flex-direction: column; gap: 10px; min-height: 0; }
  .preview-pair { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
  .preview-card {
    background: #141822; border: 1px solid var(--border); border-radius: 6px;
    padding: 6px; text-align: center;
  }
  .preview-card canvas { max-width: 100%; height: auto; border-radius: 4px; }
  .preview-card .cap { font-size: 10px; color: var(--muted); margin-top: 4px; }
  .bust-preview-main {
    background: #141822; border: 1px solid var(--border); border-radius: 6px;
    padding: 8px; text-align: center;
  }
  .furn-preview-main {
    background: #141822; border: 1px solid var(--border); border-radius: 6px;
    padding: 6px; text-align: center;
  }
  .furn-preview-main canvas { max-width: 100%; height: auto; border-radius: 4px; display: block; margin: 0 auto; }
  .furn-preview-1x-box {
    display: flex; align-items: center; justify-content: center;
    min-height: 76px; padding: 6px;
    background: #141822; border: 1px solid var(--border); border-radius: 6px;
  }
  .furn-preview-1x-box canvas { max-width: 100%; height: auto; }
  input[type="number"] {
    background: var(--panel-2); color: var(--text);
    border: 1px solid var(--border); border-radius: 5px; padding: 2px 5px;
    font-family: monospace; font-size: 11px;
  }
  .furniture-bar {
    display: flex; align-items: center; gap: 7px; flex-wrap: wrap;
    padding: 7px 14px; background: #151924; border-bottom: 1px solid var(--border);
    flex-shrink: 0;
  }
  .furniture-bar select { max-width: 240px; font-weight: 600; color: #f6e8e0; }
  .furn-num-pair { display: inline-flex; align-items: center; gap: 5px; }
  .furn-num-pair input[type="number"] { width: 58px; }
  .furn-num-pair span { color: var(--muted); font-size: 11px; }
  /* Rooms Layout Editor */
  .rooms-bar {
    display: flex; align-items: center; gap: 8px; flex-wrap: wrap;
    padding: 7px 14px; background: #151924; border-bottom: 1px solid var(--border);
    flex-shrink: 0;
  }
  .rooms-bar select { max-width: 240px; font-weight: 600; color: #f6e8e0; }
  .rooms-workspace {
    display: grid; grid-template-columns: 260px 1fr 290px;
    flex: 1; min-height: 0; overflow: hidden;
  }
  .rooms-panel {
    background: var(--panel); border-right: 1px solid var(--border);
    display: flex; flex-direction: column; min-height: 0; overflow: hidden;
  }
  .rooms-panel.right { border-right: none; border-left: 1px solid var(--border); }
  .rooms-scroll { flex: 1; overflow-y: auto; padding: 8px; display: flex; flex-direction: column; gap: 5px; min-height: 0; }
  .room-furn-item {
    display: flex; align-items: center; gap: 6px; padding: 6px 8px;
    background: #141822; border: 1px solid var(--border); border-radius: 6px;
    cursor: pointer; font-size: 11px; transition: border-color .1s, background .1s;
  }
  .room-furn-item:hover { border-color: #466088; background: #192130; }
  .room-furn-item.active { border-color: var(--accent-2); background: #1b2d44; }
  .room-furn-item .rfi-main { flex: 1; min-width: 0; }
  .room-furn-item .rfi-title { font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .room-furn-item .rfi-sub { font-size: 10px; color: var(--muted); font-family: monospace; }
  .room-furn-item .rfi-flip {
    font-size: 10px; padding: 1px 5px; border-radius: 4px;
    background: #283a58; color: #8ad8ff; font-weight: 700;
  }
  .rooms-center {
    display: flex; flex-direction: column; min-width: 0; min-height: 0;
    background: #0d1017;
  }
  .rooms-toolbar {
    display: flex; align-items: center; gap: 7px; flex-wrap: wrap;
    padding: 6px 10px; background: #141824; border-bottom: 1px solid var(--border);
    font-size: 11px;
  }
  .rooms-toolbar label { display: inline-flex; align-items: center; gap: 4px; cursor: pointer; color: #cfd8ea; }
  .rooms-stage {
    flex: 1; overflow: auto; display: flex; align-items: center; justify-content: center;
    padding: 16px; position: relative;
    background: radial-gradient(circle at 50% 45%, #161d2c 0%, #0b0e15 100%);
  }
  #roomCanvas {
    image-rendering: pixelated; border: 1px solid #28334a; border-radius: 6px;
    box-shadow: 0 10px 30px rgba(0,0,0,.45); cursor: grab;
  }
  #roomCanvas.dragging { cursor: grabbing; }
  .rooms-status {
    padding: 5px 12px; background: #131722; border-top: 1px solid var(--border);
    font-size: 11px; color: var(--muted); display: flex; justify-content: space-between; gap: 10px; flex-wrap: wrap;
  }
  .room-insp-box { padding: 10px; display: flex; flex-direction: column; gap: 9px; overflow-y: auto; flex: 1; }
  .room-field { display: flex; flex-direction: column; gap: 3px; font-size: 11px; }
  .room-field label { color: var(--muted); font-weight: 600; font-size: 10px; text-transform: uppercase; letter-spacing: .04em; }
  .room-field input[type="text"], .room-field input[type="number"], .room-field select, .room-field textarea {
    background: var(--panel-2); color: var(--text); border: 1px solid var(--border);
    border-radius: 5px; padding: 5px 7px; font-size: 11px; font-family: inherit;
  }
  .room-field textarea { resize: vertical; min-height: 48px; }
  .room-xy-row { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
  .room-dpad {
    display: grid; grid-template-columns: 1fr 1fr; gap: 5px;
  }
  .room-dpad button { font-size: 11px; padding: 5px 6px; }
  .room-warn {
    font-size: 11px; color: #ffd4d4; background: #3b1c24; border: 1px solid #8a3545;
    border-radius: 6px; padding: 6px 8px; line-height: 1.35;
  }
  .room-decos-box {
    border-top: 1px solid var(--border); padding: 8px; background: #131722;
    max-height: 170px; overflow-y: auto; display: flex; flex-direction: column; gap: 5px;
  }
  .room-deco-row {
    display: flex; align-items: center; gap: 4px; font-size: 10px;
    background: #181e2c; border: 1px solid var(--border); border-radius: 5px; padding: 4px 5px;
  }
  .room-deco-row select, .room-deco-row input[type="number"] {
    padding: 2px 4px; font-size: 10px; height: 22px;
  }
  .bust-preview-row {
    display: grid; grid-template-columns: 1fr 1fr; gap: 8px;
  }
  .portrait-frame {
    display: inline-block; padding: 2px; background: #202a3a;
    border: 2px solid #82b9d2; box-shadow: inset 0 0 0 1px #14161e;
    line-height: 0;
  }
  .ctrl-box {
    background: #151924; border: 1px solid var(--border); border-radius: 6px;
    padding: 8px; display: flex; flex-direction: column; gap: 7px;
  }
  .sec-body .ctrl-box:last-child { margin-bottom: 0; }
  #exportSection .ctrl-box { border: none; padding: 0; background: transparent; }
  .ctrl-row { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; font-size: 11px; }
  .strip { display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px; }
  .strip-item {
    background: #141822; border: 1px solid var(--border); border-radius: 6px;
    padding: 4px; text-align: center; cursor: pointer;
  }
  .strip-item.active { border-color: var(--accent-2); background: #1c293a; }
  .strip-item canvas { width: 100%; height: auto; }
  .strip-item span { font-size: 10px; color: var(--muted); }
  .export-grid { display: flex; flex-direction: column; gap: 5px; }
  .hint { font-size: 11px; color: var(--muted); line-height: 1.4; }
  .hint code { background: #232a3e; padding: 1px 4px; border-radius: 4px; color: #b9e6ff; font-size: 10px; }
  .note-box {
    font-size: 11px; color: #d6e6ff; background: #1a2436;
    border: 1px solid #2e456b; border-radius: 6px; padding: 6px 8px; line-height: 1.35;
  }
  .hidden { display: none !important; }
  .toast {
    position: fixed; bottom: 16px; left: 50%; transform: translateX(-50%) translateY(20px);
    background: #1e283b; border: 1px solid var(--accent-2); color: #eef7ff;
    padding: 8px 16px; border-radius: 8px; font-weight: 600;
    opacity: 0; pointer-events: none; transition: opacity .18s, transform .18s; z-index: 999;
    box-shadow: 0 8px 24px #000a;
  }
  .toast.show { opacity: 1; transform: translateX(-50%) translateY(0); }

  /* Navegación principal 3 secciones */
  .studio-nav {
    display: flex; align-items: center; gap: 6px;
    padding: 5px 14px; background: #121620;
    border-bottom: 1px solid var(--border); flex-shrink: 0;
  }
  .studio-nav button {
    padding: 5px 12px; font-weight: 600; font-size: 12px;
    border-radius: 6px; background: #1a1f2e; border: 1px solid var(--border);
    color: var(--muted); display: inline-flex; align-items: center; gap: 6px;
  }
  .studio-nav button.active {
    background: #1f334a; border-color: var(--accent-2); color: #eef9ff;
  }
  .studio-nav button .soon-pill {
    font-size: 9px; padding: 1px 5px; border-radius: 999px;
    background: #2f2a1b; border: 1px solid #6b5424; color: #f6cf78;
    font-weight: 700; text-transform: uppercase;
  }
  .studio-nav-right {
    margin-left: auto; display: flex; align-items: center; gap: 5px;
  }
  .char-bar { flex-shrink: 0; }
  .wardrobe-bar {
    display: flex; align-items: center; gap: 7px; flex-wrap: wrap;
    padding: 7px 14px; background: #151924; border-bottom: 1px solid var(--border);
    flex-shrink: 0;
  }
  .wardrobe-bar select { max-width: 240px; font-weight: 600; color: #f6e8e0; }
  .seg-toggle { display: inline-flex; border: 1px solid var(--border); border-radius: 6px; overflow: hidden; }
  .seg-toggle button { border: none; border-radius: 0; padding: 4px 10px; font-size: 11px; font-weight: 600; }
  .seg-toggle button + button { border-left: 1px solid var(--border); }
  .seg-toggle button.active { background: #1b3d5c; color: #e4f7ff; }

  .comp-summary {
    margin: 6px 6px 2px; padding: 7px 8px;
    background: #141925; border: 1px solid var(--border); border-radius: 6px;
    display: flex; flex-direction: column; gap: 4px; font-size: 11px; flex-shrink: 0;
  }
  .comp-summary-top { display: flex; align-items: center; justify-content: space-between; gap: 6px; }
  .comp-summary-title { font-weight: 700; color: #eef3ff; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .comp-summary-meta { color: var(--muted); font-size: 10px; line-height: 1.35; }
  .comp-summary-badges { display: flex; gap: 4px; flex-wrap: wrap; }
  .tag-pill.player { background: #1d4428; color: #b7f5be; }
  .tag-pill.npc { background: #473218; color: #ffd48a; }
  .tag-pill.info { background: #1d354f; color: #9be0ff; }
  .tag-pill.off { background: #36252b; color: #e8b3bd; }

  .mannequin-grid {
    display: grid; grid-template-columns: 76px 1fr; gap: 5px 8px; align-items: center;
    font-size: 11px;
  }
  .mannequin-grid label { color: var(--muted); font-size: 11px; }
  .mannequin-grid select { width: 100%; height: 24px; padding: 2px 5px; font-size: 11px; }
  .mannequin-sub {
    font-size: 10px; font-weight: 700; text-transform: uppercase;
    letter-spacing: .5px; color: var(--accent-2); margin: 8px 0 4px;
    display: flex; align-items: center; justify-content: space-between;
  }
  .mannequin-sub:first-child { margin-top: 0; }

  .placeholder-stage {
    flex: 1; display: flex; align-items: center; justify-content: center;
    padding: 28px; background: #0e1118;
  }
  .placeholder-card {
    max-width: 520px; width: 100%;
    background: var(--panel); border: 1px solid var(--border);
    border-radius: 12px; padding: 26px 28px; text-align: center;
    box-shadow: 0 14px 40px #0008;
  }
  .placeholder-card h2 { margin: 0 0 8px; font-size: 18px; color: #eef3ff; }
  .placeholder-card p { margin: 6px 0; color: var(--muted); line-height: 1.5; font-size: 13px; }
  .placeholder-chips { display: flex; justify-content: center; gap: 6px; flex-wrap: wrap; margin-top: 14px; }

  .modal-backdrop {
    position: fixed; inset: 0; background: rgba(7, 9, 14, 0.76);
    display: flex; align-items: center; justify-content: center;
    z-index: 400; padding: 16px;
  }
  .modal-card {
    width: 100%; max-width: 470px;
    background: var(--panel); border: 1px solid #404a6b; border-radius: 10px;
    box-shadow: 0 18px 48px #000c; overflow: hidden;
  }
  .modal-head {
    display: flex; align-items: center; justify-content: space-between;
    padding: 10px 14px; background: #151924; border-bottom: 1px solid var(--border);
  }
  .modal-head h3 { margin: 0; font-size: 14px; color: #f2f5fc; }
  .modal-body { padding: 14px; display: flex; flex-direction: column; gap: 10px; max-height: 72vh; overflow-y: auto; }
  .modal-foot {
    display: flex; align-items: center; justify-content: space-between; gap: 8px;
    padding: 10px 14px; background: #151924; border-top: 1px solid var(--border);
  }
  .form-row { display: grid; grid-template-columns: 124px 1fr; gap: 8px; align-items: center; font-size: 12px; }
  .form-row label { color: var(--muted); font-weight: 600; }
  .form-row input[type="text"], .form-row select {
    background: var(--panel-2); color: var(--text);
    border: 1px solid var(--border); border-radius: 6px; padding: 5px 8px; width: 100%;
    font-family: inherit; font-size: 12px;
  }
  .form-row input[type="text"]:focus, .form-row select:focus { outline: none; border-color: var(--accent-2); }
  .form-check {
    display: flex; align-items: center; gap: 7px; font-size: 12px; color: var(--text);
    cursor: pointer; user-select: none;
  }
  .form-error {
    font-size: 11px; color: #ffb3bd; background: #3b1c24; border: 1px solid var(--danger);
    border-radius: 6px; padding: 6px 9px;
  }
  .danger-zone {
    border-top: 1px solid var(--border); padding-top: 10px; margin-top: 2px;
    display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap;
  }
  button.danger-solid { background: #5a1f29; border-color: var(--danger); color: #ffd9de; font-weight: 600; }
  button.danger-solid:hover:not(:disabled) { background: #752734; }
</style>
</head>
<body>

<header>
  <div class="title-row">
    <h1>Slacker U · Estudio Unificado de Pixel Art</h1>
    <span class="badge offline" id="serverBadge">Modo offline (JSON)</span>
    <span class="badge dirty hidden" id="dirtyBadge">0 cambios pendientes</span>
  </div>
  <div class="header-actions">
    <button id="btnUndo" title="Deshacer (Ctrl+Z)" disabled>↶ Deshacer</button>
    <button id="btnRedo" title="Rehacer (Ctrl+Y)" disabled>↷ Rehacer</button>
    <button id="btnReloadDisk" class="hidden" title="Recargar catálogo e imágenes frescas desde el disco">↻ Recargar</button>
    <button id="btnSaveDirect" class="primary hidden" title="Guarda PNGs con respaldo automático y actualiza modular_chars.json del juego">💾 Guardar y actualizar juego</button>
    <button id="btnClearDraft" class="danger-btn" title="Descarta todos los cambios locales y vuelve a disco">Descartar cambios</button>
  </div>
</header>

<nav class="studio-nav">
  <button id="secCharacters" class="active">👤 Personajes</button>
  <button id="secWardrobe">🧥 Accesorios y Ropa</button>
  <button id="secFurniture">🛋 Muebles y Assets</button>
  <button id="secRooms">🏠 Habitaciones</button>
  <div class="studio-nav-right" id="navControls">
    <button id="btnToggleLeftPanel" class="icon-btn active" title="Mostrar/ocultar panel izquierdo (Módulos y colores)" aria-label="Alternar panel izquierdo">
      <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="1.5" y="2.5" width="13" height="11" rx="1.5"/><line x1="5.5" y1="2.5" x2="5.5" y2="13.5"/><rect x="2" y="3" width="3" height="10" fill="currentColor" stroke="none" opacity="0.45"/></svg>
    </button>
    <button id="btnToggleRightPanel" class="icon-btn active" title="Mostrar/ocultar panel derecho (Vista previa)" aria-label="Alternar panel derecho">
      <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="1.5" y="2.5" width="13" height="11" rx="1.5"/><line x1="10.5" y1="2.5" x2="10.5" y2="13.5"/><rect x="11" y="3" width="3" height="10" fill="currentColor" stroke="none" opacity="0.45"/></svg>
    </button>
    <div class="menu-wrap" id="toolsMenuWrap">
      <button id="btnToolsMenu" title="Elegir qué herramientas y paneles mostrar">⚙ Herramientas ▾</button>
      <div class="dropdown-menu hidden" id="toolsDropdown">
        <div class="menu-section-title">Barras de herramientas</div>
        <label class="menu-item"><input type="checkbox" id="chkUiMove" checked> Mover y voltear (← ↑ ↓ → / Espejo)</label>
        <label class="menu-item"><input type="checkbox" id="chkUiGhost" checked> Fantasma (sobreponer partes)</label>
        <label class="menu-item"><input type="checkbox" id="chkUiCalca"> Calca / Referencia externa (+ PNG)</label>
        <div class="menu-sep"></div>
        <div class="menu-section-title">Paneles laterales</div>
        <label class="menu-item"><input type="checkbox" id="chkUiLeft" checked> Panel izquierdo (Módulos y paleta)</label>
        <label class="menu-item sub"><input type="checkbox" id="chkUiModules" checked> Lista de módulos / bustos</label>
        <label class="menu-item sub"><input type="checkbox" id="chkUiPalette" checked> Paleta de colores (42)</label>
        <label class="menu-item"><input type="checkbox" id="chkUiRight" checked> Panel derecho (Vista previa)</label>
        <label class="menu-item sub"><input type="checkbox" id="chkUiPreview" checked> Sprite caminando / Retrato</label>
        <label class="menu-item sub"><input type="checkbox" id="chkUiExport" checked> Exportar / Importar</label>
        <div class="menu-sep"></div>
        <button id="btnResetUi">Restaurar vista por defecto</button>
      </div>
    </div>
  </div>
</nav>

<div class="char-bar" id="charBar">
  <span class="tb-label" style="font-weight:700">Personaje:</span>
  <select id="charSelect"></select>
  <span class="badge" id="charInfoBadge">-</span>
  <div class="view-tabs">
    <button id="tabSE" class="active">Sprite SE / SW</button>
    <button id="tabNE">Sprite NE / NW</button>
    <button id="tabBust">Busto 96x112</button>
  </div>
</div>

<div class="wardrobe-bar hidden" id="wardrobeBar">
  <span class="tb-label" style="font-weight:700">Maniquí:</span>
  <div class="seg-toggle">
    <button id="btnMannequinH" class="active">Hombre BASE</button>
    <button id="btnMannequinM">Mujer BASE</button>
  </div>
  <select id="compCatSelect" title="Filtrar por categoría"></select>
  <select id="compSelect" title="Seleccionar componente"></select>
  <button id="btnNewComp" class="primary" title="Crear nuevo componente personalizable">+ Nuevo</button>
  <button id="btnPropsComp" title="Editar propiedades, duplicar o eliminar componente">⚙ Props</button>
  <div class="view-tabs">
    <button id="wTabSE" class="active">Sprite SE / SW</button>
    <button id="wTabNE">Sprite NE / NW</button>
  </div>
</div>

<div class="furniture-bar hidden" id="furnitureBar">
  <span class="tb-label" style="font-weight:700">Sala:</span>
  <select id="furnRoomSelect" title="Filtrar por sala"></select>
  <select id="furnCatSelect" title="Filtrar por categoría"></select>
  <select id="furnSelect" title="Seleccionar mueble o asset"></select>
  <button id="btnNewFurn" class="primary" title="Crear nuevo mueble o asset">+ Nuevo</button>
  <button id="btnPropsFurn" title="Editar propiedades, ancla, sombra, duplicar o eliminar">⚙ Props</button>
  <span class="badge" id="furnInfoBadge">-</span>
</div>

<div class="rooms-bar hidden" id="roomsBar">
  <span class="tb-label" style="font-weight:700">Habitación:</span>
  <select id="roomSelect" title="Elegir habitación del campus"></select>
  <span class="badge" id="roomInfoBadge">-</span>
  <span class="badge dirty hidden" id="roomDirtyBadge">Cambios sin guardar</span>
  <div style="margin-left:auto;display:flex;gap:6px;align-items:center;flex-wrap:wrap">
    <button id="btnRoomUndo" title="Deshacer en habitaciones (Ctrl+Z)" disabled>↶ Deshacer</button>
    <button id="btnRoomRedo" title="Rehacer en habitaciones (Ctrl+Y)" disabled>↷ Rehacer</button>
    <button id="btnRoomReload" title="Recargar rooms.json desde disco">↻ Recargar</button>
    <button id="btnRoomExportJson" title="Descargar rooms.json modificado (útil en modo offline)">⬇ JSON</button>
    <button id="btnRoomSave" class="primary" title="Guardar habitaciones y posiciones de NPCs directo en disco (requiere abrir-editor.bat)">💾 Guardar habitaciones</button>
  </div>
</div>

<div class="workspace" id="workspace">
  <!-- PANEL IZQUIERDO -->
  <section class="panel" id="leftPanel">
    <div class="panel-title">
      <span id="leftTitle">Módulos</span>
      <div class="panel-title-actions">
        <button id="btnToggleModulesList" class="mini-btn" title="Mostrar/ocultar lista de módulos">▾</button>
        <button id="btnRestoreAsset" class="mini-btn" title="Restaura solo el elemento activo a su versión en disco">Restaurar</button>
        <button id="btnCollapseLeft" class="mini-btn" title="Ocultar panel izquierdo">◀</button>
      </div>
    </div>
    <div class="left-body">
      <div class="comp-summary hidden" id="compSummaryCard"></div>
      <div class="modules-scroll" id="assetList"></div>
      <div class="palette-box" id="paletteBox">
        <div class="sub-header" id="paletteHeader" title="Mostrar/ocultar paleta de colores">
          <div class="sh-left">
            <span>Paleta (42)</span>
          </div>
          <div class="sh-right">
            <span class="mini-swatch-pill hidden" id="paletteMiniPreview">
              <span class="mini-swatch-dot" id="paletteMiniDot"></span>
              <span id="paletteMiniHex">#10121C</span>
            </span>
            <button id="btnTogglePaletteBox" class="mini-btn" title="Mostrar/ocultar paleta de colores">▾</button>
          </div>
        </div>
        <div class="palette-content">
          <div class="palette-active">
            <div class="active-swatch" id="activeSwatch"></div>
            <div>
              <div class="active-color-hex" id="activeColorHex">#10121C</div>
              <div class="active-color-sub" id="activeColorSub">Color 1 / 42 · punto = usado aquí</div>
            </div>
          </div>
          <div class="palette-grid" id="paletteGrid"></div>
        </div>
      </div>
    </div>
  </section>

  <!-- PANEL CENTRAL -->
  <section class="panel">
    <div class="toolbar" id="mainToolbar">
      <div class="tb-group">
        <button id="toolBrush" class="icon-btn active" title="Pincel (B) · [ / ] tamaño · clic derecho borra" aria-label="Pincel">
          <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M11.5 2.5l2 2L5.5 12.5 2.5 13.5 3.5 10.5z"/><path d="M9.8 4.2l2 2"/></svg>
        </button>
        <button id="toolEraser" class="icon-btn" title="Borrador (E) · [ / ] tamaño" aria-label="Borrador">
          <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M2.5 10.2l5.8-5.8a1.4 1.4 0 0 1 2 0l3.2 3.2a1.4 1.4 0 0 1 0 2L9.4 13.7H5.5z"/><line x1="5.8" y1="6.9" x2="9.8" y2="10.9"/><line x1="9" y1="13.7" x2="13.5" y2="13.7"/></svg>
        </button>
        <select id="toolSizeSelect" title="Tamaño de pincel y borrador ([ / ])" style="padding:3px 4px;height:28px;">
          <option value="1" selected>1×1</option>
          <option value="2">2×2</option>
          <option value="3">3×3</option>
          <option value="4">4×4</option>
          <option value="5">5×5</option>
          <option value="6">6×6</option>
          <option value="8">8×8</option>
        </select>
        <button id="toolDropper" class="icon-btn" title="Gotero (I / Alt+clic)" aria-label="Gotero">
          <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M10.5 2.5l3 3-1.8 1.8-3-3z"/><path d="M8.7 4.3L3.8 9.2l-1.3 4.3 4.3-1.3 4.9-4.9"/></svg>
        </button>
        <button id="toolFill" class="icon-btn" title="Relleno 4-conectado (G)" aria-label="Relleno">
          <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M7.5 2.5L3 7l4.5 4.5L12 7z"/><path d="M5 5L3.5 3.5"/><path d="M12.5 9.5c1 1.4 1.5 2.3 1.5 3a1.5 1.5 0 0 1-3 0c0-.7.5-1.6 1.5-3z" fill="currentColor" stroke="none"/></svg>
        </button>
        <div class="tb-sep" style="margin:0 1px"></div>
        <button id="toolLine" class="icon-btn" title="Línea recta (L) · Shift: 0°/45°/90°/iso 2:1 · clic derecho borra" aria-label="Línea recta">
          <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><line x1="2.5" y1="13.5" x2="13.5" y2="2.5"/></svg>
        </button>
        <button id="toolRect" class="icon-btn" title="Rectángulo borde (R) · Shift: cuadrado · clic derecho borra" aria-label="Rectángulo">
          <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6"><rect x="2.5" y="3.5" width="11" height="9" rx="0.5"/></svg>
        </button>
        <button id="toolRectFill" class="icon-btn" title="Rectángulo relleno (Shift+R) · Shift: cuadrado · clic derecho borra" aria-label="Rectángulo relleno">
          <svg viewBox="0 0 16 16" fill="currentColor"><rect x="2.5" y="3.5" width="11" height="9" rx="0.5"/></svg>
        </button>
        <button id="toolEllipse" class="icon-btn" title="Elipse borde (O) · Shift: círculo · clic derecho borra" aria-label="Elipse">
          <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6"><ellipse cx="8" cy="8" rx="5.5" ry="4.5"/></svg>
        </button>
        <button id="toolEllipseFill" class="icon-btn" title="Elipse rellena (Shift+O) · Shift: círculo · clic derecho borra" aria-label="Elipse rellena">
          <svg viewBox="0 0 16 16" fill="currentColor"><ellipse cx="8" cy="8" rx="5.5" ry="4.5"/></svg>
        </button>
        <button id="btnShapeErase" class="erase-toggle" title="Modo borrar para línea y figuras (también puedes usar clic derecho)">⌫ Borrar</button>
        <div class="tb-sep" style="margin:0 1px"></div>
        <button id="toolSelect" class="icon-btn" title="Seleccionar y mover (M) · Arrastra, flechas, Ctrl+X/C/V, Enter, Esc, Delete" aria-label="Seleccionar">
          <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-dasharray="2.5 2"><rect x="2.5" y="2.5" width="11" height="11" rx="1"/></svg>
        </button>
        <button id="toolCrop" class="icon-btn hidden" title="Mover encuadre del retrato (C) · Arrastra el marco cian o usa flechas" aria-label="Encuadre retrato">
          <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><path d="M4 2v10h10"/><path d="M2 4h10v10"/></svg>
        </button>
      </div>
      <div class="tb-sep" id="moveToolSep"></div>
      <div class="tb-group" id="moveToolGroup">
        <button id="btnShiftLeft" class="icon-btn sm" title="Mover izquierda">←</button>
        <button id="btnShiftUp" class="icon-btn sm" title="Mover arriba">↑</button>
        <button id="btnShiftDown" class="icon-btn sm" title="Mover abajo">↓</button>
        <button id="btnShiftRight" class="icon-btn sm" title="Mover derecha">→</button>
        <button id="btnFlipSelH" class="icon-btn sm" title="Espejo horizontal (X)" aria-label="Espejo horizontal">
          <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><line x1="8" y1="2" x2="8" y2="14" stroke-dasharray="2 2"/><path d="M6 4.5L2.5 11.5H6z"/><path d="M10 4.5L13.5 11.5H10z" fill="currentColor" opacity="0.45"/></svg>
        </button>
        <button id="btnFlipSelV" class="icon-btn sm" title="Espejo vertical (Shift+X)" aria-label="Espejo vertical">
          <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><line x1="2" y1="8" x2="14" y2="8" stroke-dasharray="2 2"/><path d="M4.5 6L11.5 2.5V6z"/><path d="M4.5 10L11.5 13.5V10z" fill="currentColor" opacity="0.45"/></svg>
        </button>
      </div>
      <div class="tb-sep"></div>
      <div class="tb-group" style="margin-left:auto">
        <span class="tb-label" title="Zoom">🔍</span>
        <select id="zoomSelect" title="Nivel de zoom" style="height:28px;">
          <option value="4">4x</option>
          <option value="5">5x</option>
          <option value="6">6x</option>
          <option value="8">8x</option>
          <option value="10" selected>10x</option>
          <option value="12">12x</option>
          <option value="16">16x</option>
        </select>
        <button id="btnGrid" class="icon-btn active" title="Mostrar/ocultar cuadrícula (H)" aria-label="Cuadrícula">
          <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4"><rect x="2" y="2" width="12" height="12" rx="1"/><line x1="6" y1="2" x2="6" y2="14"/><line x1="10" y1="2" x2="10" y2="14"/><line x1="2" y1="6" x2="14" y2="6"/><line x1="2" y1="10" x2="14" y2="10"/></svg>
        </button>
        <button id="btnGuide" class="icon-btn active" title="Mostrar/ocultar guía de anclaje" aria-label="Guía">
          <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><circle cx="8" cy="8" r="4"/><line x1="8" y1="1.5" x2="8" y2="4"/><line x1="8" y1="12" x2="8" y2="14.5"/><line x1="1.5" y1="8" x2="4" y2="8"/><line x1="12" y1="8" x2="14.5" y2="8"/></svg>
        </button>
      </div>
    </div>

    <div class="toolbar" id="ghostBar">
      <div class="tb-group">
        <span class="tb-label">Fantasma:</span>
        <select id="ghostFrame">
          <option value="none">Ninguna</option>
          <option value="f0" selected>f0 (Idle)</option>
          <option value="f1">f1 (Paso A)</option>
          <option value="f2">f2 (Paso medio)</option>
          <option value="f3">f3 (Paso B)</option>
        </select>
      </div>
      <div class="tb-group">
        <span class="tb-label">Opac.:</span>
        <input type="range" id="ghostOpacity" min="0" max="100" value="45" style="width:82px">
        <span id="ghostOpacityVal" style="width:30px;font-size:11px;color:var(--muted)">45%</span>
      </div>
      <label style="display:flex;align-items:center;gap:4px;font-size:11px;color:var(--muted);cursor:pointer;">
        <input type="checkbox" id="chkUpperLayers" checked> Capas superiores
      </label>
      <span class="badge" id="offsetBadge" style="margin-left:auto">dx=0, dy=0</span>
      <button id="btnHideGhostBar" class="mini-btn" title="Ocultar barra Fantasma (puedes volver a mostrarla en ⚙ Herramientas)">✕</button>
    </div>

    <div class="toolbar hidden" id="calcaBar">
      <div class="tb-group">
        <span class="tb-label">Calca / Ref:</span>
        <select id="calcaSelect" style="max-width:210px"><option value="none">Ninguna</option></select>
      </div>
      <div class="tb-group">
        <span class="tb-label">Opac.:</span>
        <input type="range" id="calcaOpacity" min="0" max="100" value="40" style="width:72px">
        <span id="calcaOpacityVal" style="width:28px;font-size:11px;color:var(--muted)">40%</span>
      </div>
      <label style="display:flex;align-items:center;gap:3px;font-size:11px;color:var(--muted);cursor:pointer;"><input type="checkbox" id="chkCalcaGray" checked> Gris</label>
      <label style="display:flex;align-items:center;gap:3px;font-size:11px;color:var(--muted);cursor:pointer;"><input type="checkbox" id="chkCalcaFlip"> Espejo H</label>
      <label style="display:flex;align-items:center;gap:3px;font-size:11px;color:var(--muted);cursor:pointer;"><input type="checkbox" id="chkCalcaTop"> Encima</label>
      <button id="btnLoadCalcaPng" title="Cargar PNG externo como calca">+ PNG</button>
      <input type="file" id="calcaPngFile" accept="image/png,image/*" style="display:none">
      <button id="btnHideCalcaBar" class="mini-btn" style="margin-left:auto" title="Ocultar barra Calca / Ref (puedes volver a mostrarla en ⚙ Herramientas)">✕</button>
    </div>

    <div class="canvas-stage">
      <div class="canvas-frame">
        <canvas id="editorCanvas" width="400" height="720"></canvas>
      </div>
    </div>

    <div class="status-bar">
      <span>Pos: <strong id="stPos">-, -</strong></span>
      <span>Color: <strong id="stColor">-</strong></span>
      <span>Lienzo: <strong id="stSize">40x72</strong></span>
      <span>Opacos: <strong id="stOpaque">0</strong></span>
      <span>Editados (global): <strong id="stDirty">0</strong></span>
    </div>
  </section>

  <!-- PANEL DERECHO -->
  <section class="panel" id="rightPanel">
    <div class="panel-title">
      <span id="rightTitle">Vista previa SE / SW (4x)</span>
      <div class="panel-title-actions">
        <span id="prevFrameLabel" style="color:var(--accent-2)">f1</span>
        <button id="btnCollapseRight" class="mini-btn" title="Ocultar panel derecho">▶</button>
      </div>
    </div>
    <div class="right-scroll">
      <!-- Sección plegable: Vista previa / Animación -->
      <div class="sec-card" id="previewSection">
        <div class="sub-header" id="previewSecHeader" title="Mostrar/ocultar vista previa y animación">
          <div class="sh-left"><span>Vista previa / Animación</span></div>
          <div class="sh-right"><button id="btnTogglePreviewSec" class="mini-btn" title="Mostrar/ocultar vista previa">▾</button></div>
        </div>
        <div class="sec-body">
          <!-- Vista SPRITE -->
          <div id="spritePreviewPane">
            <div class="preview-pair">
              <div class="preview-card">
                <canvas id="prevPrimary" width="160" height="288"></canvas>
                <div class="cap" id="capPrimary">SE (original)</div>
              </div>
              <div class="preview-card">
                <canvas id="prevMirror" width="160" height="288"></canvas>
                <div class="cap" id="capMirror">SW (espejo auto)</div>
              </div>
            </div>

            <div class="ctrl-box" style="margin-top:8px">
              <div class="ctrl-row">
                <button id="btnPlay" class="primary">⏸ Pausa (Espacio)</button>
                <button id="btnModeWalk" class="active">Caminar</button>
                <button id="btnModeIdle">Idle</button>
              </div>
              <div class="ctrl-row">
                <span class="tb-label">Paso:</span>
                <input type="range" id="speedRange" min="60" max="300" step="10" value="110" style="flex:1">
                <span id="speedVal" style="width:48px;text-align:right;font-size:11px;color:var(--muted)">110 ms</span>
              </div>
              <div class="ctrl-row">
                <label><input type="checkbox" id="chkShadow" checked> Sombra</label>
                <label id="lblNpcColors" style="margin-left:6px"><input type="checkbox" id="chkNpcColors" checked> Colores NPC</label>
                <select id="bgMode" style="margin-left:auto">
                  <option value="iso" selected>Losa iso</option>
                  <option value="dark">Oscuro</option>
                  <option value="light">Claro</option>
                </select>
              </div>
            </div>

            <div class="strip" id="frameStrip" style="margin-top:8px"></div>
            <div class="note-box hidden" id="sharedNote" style="margin-top:8px"></div>
          </div>

          <!-- Vista BUSTO -->
          <div id="bustPreviewPane" class="hidden">
            <div class="bust-preview-main">
              <canvas id="prevBust2x" width="192" height="224"></canvas>
              <div class="cap" id="capBustMain">Busto 2x (192x224)</div>
            </div>
            <div class="bust-preview-row" style="margin-top:8px">
              <div class="preview-card">
                <canvas id="prevBust1x" width="96" height="112"></canvas>
                <div class="cap">Busto 1x (96x112)</div>
              </div>
              <div class="preview-card">
                <div class="portrait-frame">
                  <canvas id="prevPortrait1x" width="52" height="52"></canvas>
                </div>
                <div class="cap">Retrato diálogo 1x</div>
              </div>
            </div>
            <div class="preview-card" style="margin-top:8px">
              <div class="portrait-frame">
                <canvas id="prevPortrait2x" width="120" height="120"></canvas>
              </div>
              <div class="cap" id="capPortraitCrop">Retrato diálogo 2x (recorte 60x60)</div>
            </div>
            <div class="ctrl-box" style="margin-top:8px">
              <div style="font-size:11px;font-weight:600;color:var(--accent);margin-bottom:6px">Encuadre retrato (juego)</div>
              <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap;font-size:11px">
                <label>X <input id="cropInputX" type="number" min="0" max="48" style="width:48px"></label>
                <label>Y <input id="cropInputY" type="number" min="0" max="64" style="width:48px"></label>
                <label>Tam
                  <select id="cropSizeSelect" style="height:24px">
                    <option value="52">52</option>
                    <option value="56">56</option>
                    <option value="60" selected>60 ★</option>
                    <option value="64">64</option>
                  </select>
                </label>
              </div>
              <div style="display:flex;gap:4px;margin-top:6px;align-items:center">
                <button id="btnCropLeft" class="mini-btn" title="Izquierda (1px)">←</button>
                <button id="btnCropUp" class="mini-btn" title="Arriba (1px)">↑</button>
                <button id="btnCropDown" class="mini-btn" title="Abajo (1px)">↓</button>
                <button id="btnCropRight" class="mini-btn" title="Derecha (1px)">→</button>
                <button id="btnCropReset" class="mini-btn" style="margin-left:auto" title="Restaurar encuadre guardado">Restaurar</button>
              </div>
            </div>
          </div>

          <!-- Vista MUEBLE / ASSET -->
          <div id="furnPreviewPane" class="hidden">
            <div class="furn-preview-main">
              <canvas id="prevFurn2x" width="260" height="240"></canvas>
              <div class="cap" id="capFurnMain">Vista isométrica 2x sobre losa 64×32</div>
            </div>
            <div class="furn-preview-1x-box" style="margin-top:8px;flex-direction:column;gap:4px">
              <canvas id="prevFurn1x" width="104" height="88"></canvas>
              <div class="cap" id="capFurn1x" style="font-size:10px;color:var(--muted)">Escala real en juego (1x)</div>
            </div>
            <div class="ctrl-box hidden" id="petAnimControls" style="margin-top:8px">
              <div style="display:flex;align-items:center;justify-content:space-between;gap:6px;margin-bottom:4px">
                <span style="font-size:11px;font-weight:600;color:var(--accent)">Animación de mascota</span>
                <span id="petAnimFrameBadge" style="font-size:10px;color:var(--muted)">f0</span>
              </div>
              <div class="ctrl-row" style="gap:6px;flex-wrap:wrap">
                <button id="btnPetPlay" class="mini-btn active" title="Reproducir/Pausar animación (Espacio)">⏸ Pausa</button>
                <select id="petAnimDir" style="height:24px;padding:1px 4px">
                  <option value="BOTH" selected>SE + SW</option>
                  <option value="SE">SE (Der)</option>
                  <option value="SW">SW (Izq)</option>
                </select>
                <label style="display:flex;align-items:center;gap:4px;margin-left:auto;font-size:10px">Vel:
                  <input id="petAnimSpeed" type="range" min="80" max="450" step="20" value="240" style="width:62px">
                  <span id="petAnimSpeedVal">240ms</span>
                </label>
              </div>
            </div>
            <div class="ctrl-box" style="margin-top:8px">
              <div class="ctrl-row">
                <label><input type="checkbox" id="chkFurnShadow" checked> Sombra</label>
                <label style="display:flex;align-items:center;gap:4px;margin-left:4px">Ref:
                  <select id="furnRefChar" style="height:24px;padding:1px 4px">
                    <option value="none">Ninguna</option>
                    <option value="hombre_base">Hombre BASE</option>
                    <option value="mujer_base">Mujer BASE</option>
                  </select>
                </label>
                <select id="furnBgMode" style="margin-left:auto;height:24px">
                  <option value="iso" selected>Losa iso</option>
                  <option value="dark">Oscuro</option>
                  <option value="light">Claro</option>
                </select>
              </div>
              <div style="font-size:11px;font-weight:600;color:var(--accent);margin-top:2px">Ancla (centro de tile base)</div>
              <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap;font-size:11px">
                <label>X <input id="furnAnchorX" type="number" min="0" max="160" style="width:52px"></label>
                <label>Y <input id="furnAnchorY" type="number" min="0" max="160" style="width:52px"></label>
                <div style="display:flex;gap:3px;margin-left:auto">
                  <button id="btnFurnAncLeft" class="mini-btn" title="Ancla izquierda (1px)">←</button>
                  <button id="btnFurnAncUp" class="mini-btn" title="Ancla arriba (1px)">↑</button>
                  <button id="btnFurnAncDown" class="mini-btn" title="Ancla abajo (1px)">↓</button>
                  <button id="btnFurnAncRight" class="mini-btn" title="Ancla derecha (1px)">→</button>
                  <button id="btnFurnAncReset" class="mini-btn" title="Restaurar ancla guardada">↺</button>
                </div>
              </div>
              <div id="furnMetaSummary" style="font-size:10px;color:var(--muted);line-height:1.35">-</div>
            </div>
          </div>
        </div>
      </div>

      <!-- Sección plegable: Probador de Maniquí (solo en Accesorios y Ropa) -->
      <div class="sec-card hidden" id="mannequinSection">
        <div class="sub-header" id="mannequinSecHeader" title="Mostrar/ocultar probador de maniquí">
          <div class="sh-left"><span>Probador de Maniquí</span></div>
          <div class="sh-right"><button id="btnToggleMannequinSec" class="mini-btn">▾</button></div>
        </div>
        <div class="sec-body">
          <div class="mannequin-sub">
            <span>Colores en vivo</span>
            <button id="btnResetMannequin" class="mini-btn" title="Restaurar colores y prendas por defecto">Reset</button>
          </div>
          <div class="mannequin-grid">
            <label for="mqSkin">Piel</label><select id="mqSkin"></select>
            <label for="mqHairCol">Pelo</label><select id="mqHairCol"></select>
            <label for="mqTopCol">Top</label><select id="mqTopCol"></select>
            <label for="mqBotCol">Pantalón</label><select id="mqBotCol"></select>
          </div>
          <div class="mannequin-sub"><span>Combinar con prendas</span></div>
          <div class="mannequin-grid">
            <label for="mqExtraHair">Cabello</label><select id="mqExtraHair"></select>
            <label for="mqExtraTorso">Torso</label><select id="mqExtraTorso"></select>
            <label for="mqExtraLeg">Piernas</label><select id="mqExtraLeg"></select>
            <label for="mqExtraShoe">Calzado</label><select id="mqExtraShoe"></select>
            <label for="mqExtraAcc">Accesorio</label><select id="mqExtraAcc"></select>
            <label for="mqExtraFacial">Vello f.</label><select id="mqExtraFacial"></select>
          </div>
        </div>
      </div>

      <!-- Sección plegable: Exportar / Importar -->
      <div class="sec-card" id="exportSection">
        <div class="sub-header" id="exportSecHeader" title="Mostrar/ocultar opciones de exportación">
          <div class="sh-left"><span>Exportar / Importar</span></div>
          <div class="sh-right"><button id="btnToggleExportSec" class="mini-btn" title="Mostrar/ocultar exportar/importar">▾</button></div>
        </div>
        <div class="sec-body">
          <div class="ctrl-box">
            <div class="export-grid">
              <button id="btnExportJson" class="accent-blue">Exportar cambios (JSON v2)</button>
              <button id="btnImportJson">Importar JSON</button>
              <input type="file" id="importFile" accept=".json,application/json" style="display:none">
              <button id="btnExportActivePng">PNG elemento actual (1x)</button>
              <button id="btnExportFramePng">PNG frame actual / retrato (1x)</button>
            </div>
            <div class="hint" id="footerHint">
              Con <code>abrir-editor.bat</code> el botón verde guarda directo en disco y actualiza <code>modular_chars.json</code>. En modo offline usa <code>apply_editor_export.py</code>.
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>
</div>

<!-- WORKSPACE: EDITOR DE HABITACIONES -->
<div class="rooms-workspace hidden" id="roomsWorkspace">
  <section class="rooms-panel" id="roomLeftPanel">
    <div class="panel-title">
      <span>Muebles en la sala</span>
      <div class="panel-title-actions">
        <button id="btnRoomAddFurn" class="mini-btn primary" title="Agregar un mueble del catálogo a esta sala">+ Agregar</button>
      </div>
    </div>
    <div style="padding:7px 8px 0">
      <input type="text" id="roomFurnSearch" placeholder="Filtrar muebles..." style="width:100%;background:var(--panel-2);color:var(--text);border:1px solid var(--border);border-radius:5px;padding:4px 7px;font-size:11px">
    </div>
    <div class="rooms-scroll" id="roomFurnList"></div>
    <div class="room-decos-box" style="max-height:190px">
      <div style="display:flex;align-items:center;justify-content:space-between;font-size:11px;font-weight:700;color:#cfd8ea">
        <span>👤 Personajes y Spawns</span>
        <span class="hint" style="margin:0">Arrastra en mapa</span>
      </div>
      <div id="roomActorsList" style="display:flex;flex-direction:column;gap:4px"></div>
    </div>
    <div class="room-decos-box">
      <div style="display:flex;align-items:center;justify-content:space-between;font-size:11px;font-weight:700;color:#cfd8ea">
        <span>Paredes (ventanas / posters)</span>
        <button id="btnRoomAddDeco" class="mini-btn" title="Agregar ventana o poster a la pared">+ Deco</button>
      </div>
      <div id="roomWallDecosList" style="display:flex;flex-direction:column;gap:4px"></div>
    </div>
  </section>

  <section class="rooms-center">
    <div class="rooms-toolbar">
      <span class="tb-label">Zoom:</span>
      <select id="roomZoomSelect">
        <option value="1">1x</option>
        <option value="1.5" selected>1.5x</option>
        <option value="2">2x</option>
      </select>
      <span class="tb-label">Paso:</span>
      <select id="roomSnapSelect" title="Tamaño de paso al arrastrar o mover con flechas">
        <option value="0.05">0.05 (Libre)</option>
        <option value="0.1" selected>0.10</option>
        <option value="0.25">0.25</option>
        <option value="0.5">0.50</option>
        <option value="1">1.00 (Tile)</option>
      </select>
      <label><input type="checkbox" id="chkRoomGrid" checked> Rejilla</label>
      <label><input type="checkbox" id="chkRoomHitbox" checked> Hitboxes</label>
      <label><input type="checkbox" id="chkRoomDoors" checked> Puertas</label>
      <label><input type="checkbox" id="chkRoomNpcs" checked> Personajes</label>
      <div style="margin-left:auto;display:flex;gap:5px">
        <button id="btnRoomFlip" title="Girar / voltear horizontalmente el mueble seleccionado (R o F)">⇄ Girar</button>
        <button id="btnRoomDupTop" title="Duplicar mueble seleccionado (D)">⧉ Duplicar</button>
        <button id="btnRoomDelTop" class="danger-btn" title="Quitar mueble seleccionado (Supr)">🗑 Quitar</button>
      </div>
    </div>
    <div class="rooms-stage" id="roomStage">
      <canvas id="roomCanvas" width="640" height="480"></canvas>
    </div>
    <div class="rooms-status">
      <span id="roomCursorCoords">Tile: -</span>
      <span>Arrastra: mover · <code>R</code>/<code>F</code>: girar · Flechas: ajuste fino · <code>D</code>: duplicar · <code>Supr</code>: quitar</span>
    </div>
  </section>

  <section class="rooms-panel right" id="roomRightPanel">
    <div class="panel-title">
      <span id="roomInspTitle">Inspector</span>
      <span class="badge" id="rfFootprintBadge">-</span>
    </div>
    <div class="room-insp-box" id="roomInspectorEmpty">
      <div class="note-box">
        Haz clic en cualquier <b>mueble</b>, <b>NPC</b> o <b>spawn del jugador</b> del mapa o de la lista izquierda para moverlo o girarlo.<br><br>
        • Arrastra con el ratón sobre el piso isométrico.<br>
        • Pulsa <b>R</b> para voltear muebles o rotar la mirada del personaje (SE/SW/NW/NE).<br>
        • Las hitboxes en <b>rojo</b> te avisan si un personaje choca con un mueble.
      </div>
    </div>
    <div class="room-insp-box hidden" id="roomActorInspectorForm">
      <div id="raOverlapWarn" class="room-warn hidden"></div>
      <div class="note-box" style="padding:7px 9px">
        <div id="raTitle" style="font-weight:700;color:#f6e8e0;font-size:12px">-</div>
        <div id="raSub" style="font-size:10px;color:var(--muted);margin-top:2px">-</div>
      </div>
      <div class="room-field" id="raRoomWrap">
        <label for="raRoom">Habitación asignada</label>
        <select id="raRoom"></select>
      </div>
      <div class="room-xy-row">
        <div class="room-field">
          <label for="raX">Posición X</label>
          <input type="number" id="raX" step="0.1">
        </div>
        <div class="room-field">
          <label for="raY">Posición Y</label>
          <input type="number" id="raY" step="0.1">
        </div>
      </div>
      <div class="room-dpad">
        <button id="btnRaYMinus" title="Mover hacia Norte (-Y)">↖ Norte (-Y)</button>
        <button id="btnRaXPlus" title="Mover hacia Este (+X)">↗ Este (+X)</button>
        <button id="btnRaXMinus" title="Mover hacia Oeste (-X)">↙ Oeste (-X)</button>
        <button id="btnRaYPlus" title="Mover hacia Sur (+Y)">↘ Sur (+Y)</button>
      </div>
      <div class="room-field" id="raFacingWrap">
        <label for="raFacing">Dirección de mirada (Facing)</label>
        <div style="display:flex;gap:6px">
          <select id="raFacing" style="flex:1">
            <option value="SE">SE (Frente derecha)</option>
            <option value="SW">SW (Frente izquierda)</option>
            <option value="NW">NW (Espalda izquierda)</option>
            <option value="NE">NE (Espalda derecha)</option>
          </select>
          <button id="btnRaRotate" class="primary" title="Rotar dirección (R)">↻ Rotar</button>
        </div>
      </div>
    </div>
    <div class="room-insp-box hidden" id="roomInspectorForm">
      <div id="rfOverlapWarn" class="room-warn hidden"></div>
      <div class="room-field">
        <label for="rfId">ID único</label>
        <input type="text" id="rfId">
      </div>
      <div class="room-field">
        <label for="rfKind">Asset / Tipo (kind)</label>
        <select id="rfKind"></select>
      </div>
      <div class="room-field">
        <label for="rfLabel">Etiqueta visible</label>
        <input type="text" id="rfLabel">
      </div>
      <div class="room-xy-row">
        <div class="room-field">
          <label for="rfX">Posición X</label>
          <input type="number" id="rfX" step="0.1">
        </div>
        <div class="room-field">
          <label for="rfY">Posición Y</label>
          <input type="number" id="rfY" step="0.1">
        </div>
      </div>
      <div class="room-dpad">
        <button id="btnRfYMinus" title="Mover hacia pared Norte (-Y)">↖ Norte (-Y)</button>
        <button id="btnRfXPlus" title="Mover hacia Este (+X)">↗ Este (+X)</button>
        <button id="btnRfXMinus" title="Mover hacia pared Oeste (-X)">↙ Oeste (-X)</button>
        <button id="btnRfYPlus" title="Mover hacia Sur (+Y)">↘ Sur (+Y)</button>
      </div>
      <button id="btnRoomFlipBig" class="primary" title="Voltear horizontalmente el sprite e intercambiar huella AABB (R)">⇄ Girar / Voltear (Normal)</button>
      <div class="room-field">
        <label for="rfAction">Acción al interactuar (opcional)</label>
        <input type="text" id="rfAction" placeholder="Ej: Usar baño, Ver maceta...">
      </div>
      <div class="room-field">
        <label for="rfMessage">Mensaje al interactuar</label>
        <textarea id="rfMessage" placeholder="Texto que aparece al interactuar..."></textarea>
      </div>
      <div style="display:flex;gap:6px;margin-top:4px">
        <button id="btnRoomDupInsp" style="flex:1">⧉ Duplicar</button>
        <button id="btnRoomDelInsp" class="danger-btn" style="flex:1">🗑 Eliminar</button>
      </div>
    </div>
  </section>
</div>

<!-- Modal: Agregar mueble a la habitación -->
<div class="modal-backdrop hidden" id="addRoomFurnModal">
  <div class="modal-card">
    <div class="modal-head">
      <h3>+ Agregar mueble / asset a la habitación</h3>
      <button class="mini-btn" id="btnCloseAddRoomFurnModal">✕</button>
    </div>
    <div class="modal-body">
      <div class="form-row">
        <label for="arfKind">Mueble del catálogo</label>
        <select id="arfKind"></select>
      </div>
      <div class="form-row">
        <label for="arfLabel">Etiqueta visible</label>
        <input type="text" id="arfLabel" placeholder="Ej: Inodoro #4, Maceta extra...">
      </div>
      <label class="form-check">
        <input type="checkbox" id="arfFlipX"> Colocar girado / volteado (flip_x)
      </label>
      <div style="display:flex;justify-content:center;padding:8px;background:#121620;border:1px solid var(--border);border-radius:6px">
        <canvas id="arfPreviewCanvas" width="128" height="128" style="image-rendering:pixelated"></canvas>
      </div>
    </div>
    <div class="modal-foot">
      <button id="btnCancelAddRoomFurnModal">Cancelar</button>
      <button id="btnSubmitAddRoomFurn" class="primary">Agregar a la sala</button>
    </div>
  </div>
</div>

<div class="toast" id="toast"></div>

<!-- Modal: Nuevo componente -->
<div class="modal-backdrop hidden" id="newCompModal">
  <div class="modal-card">
    <div class="modal-head">
      <h3>+ Nuevo componente de ropa / accesorio</h3>
      <button class="mini-btn" id="btnCloseNewModal">✕</button>
    </div>
    <div class="modal-body">
      <div class="form-row">
        <label for="ncCategory">Categoría</label>
        <select id="ncCategory"></select>
      </div>
      <div class="form-row">
        <label for="ncBases">Base(s)</label>
        <select id="ncBases">
          <option value="current">Solo base actual</option>
          <option value="both">Ambas bases (Hombre y Mujer)</option>
        </select>
      </div>
      <div class="form-row">
        <label for="ncName">Nombre visible</label>
        <input type="text" id="ncName" placeholder="Ej: Gorra roja, Chamarra varsity..." maxlength="40">
      </div>
      <div class="form-row">
        <label for="ncSlug">ID / carpeta</label>
        <input type="text" id="ncSlug" placeholder="gorra_roja" maxlength="32">
      </div>
      <div class="form-row">
        <label for="ncTemplate">Plantilla inicial</label>
        <select id="ncTemplate"></select>
      </div>
      <div id="ncAccOptions" class="hidden" style="display:flex;flex-direction:column;gap:8px">
        <div class="form-row">
          <label for="ncAnchor">Capa / Anclaje</label>
          <select id="ncAnchor">
            <option value="head">Sobre cabeza (bajo cabello)</option>
            <option value="over_hair">Encima del cabello (gorra/audífonos)</option>
            <option value="torso">Sobre torso (mochila/bufanda)</option>
          </select>
        </div>
        <div class="form-row">
          <label for="ncRecolor">Recoloreo</label>
          <select id="ncRecolor">
            <option value="none">Ninguno (colores fijos)</option>
            <option value="top">Seguir color Top / Chamarra</option>
            <option value="hair">Seguir color Cabello</option>
            <option value="bottom">Seguir color Pantalón</option>
          </select>
        </div>
      </div>
      <label class="form-check hidden" id="ncPairedArmWrap">
        <input type="checkbox" id="ncCreatePairedArm" checked> Crear también brazos emparejados (12 PNGs)
      </label>
      <label class="form-check">
        <input type="checkbox" id="ncPlayerEnabled" checked> Disponible para el jugador
      </label>
      <div class="form-error hidden" id="ncError"></div>
    </div>
    <div class="modal-foot">
      <button id="btnCancelNewModal">Cancelar</button>
      <button id="btnSubmitNewComp" class="primary">Crear y editar</button>
    </div>
  </div>
</div>

<!-- Modal: Propiedades del componente -->
<div class="modal-backdrop hidden" id="propsCompModal">
  <div class="modal-card">
    <div class="modal-head">
      <h3 id="pcTitle">Propiedades del componente</h3>
      <button class="mini-btn" id="btnClosePropsModal">✕</button>
    </div>
    <div class="modal-body">
      <div class="form-row">
        <label>Clave / Carpeta</label>
        <div id="pcKeyInfo" style="font-family:monospace;font-size:11px;color:var(--accent-2)">-</div>
      </div>
      <div class="form-row">
        <label for="pcName">Nombre visible</label>
        <input type="text" id="pcName" maxlength="40">
      </div>
      <div id="pcAccOptions" class="hidden" style="display:flex;flex-direction:column;gap:8px">
        <div class="form-row">
          <label for="pcAnchor">Capa / Anclaje</label>
          <select id="pcAnchor">
            <option value="head">Sobre cabeza (bajo cabello)</option>
            <option value="over_hair">Encima del cabello</option>
            <option value="torso">Sobre torso</option>
          </select>
        </div>
        <div class="form-row">
          <label for="pcRecolor">Recoloreo</label>
          <select id="pcRecolor">
            <option value="none">Ninguno (colores fijos)</option>
            <option value="top">Seguir color Top / Chamarra</option>
            <option value="hair">Seguir color Cabello</option>
            <option value="bottom">Seguir color Pantalón</option>
          </select>
        </div>
      </div>
      <div class="form-row hidden" id="pcPairedArmRow">
        <label for="pcPairedArm">Brazos vinculados</label>
        <select id="pcPairedArm"></select>
      </div>
      <label class="form-check">
        <input type="checkbox" id="pcPlayerEnabled"> Disponible para el jugador
      </label>
      <div style="display:flex;gap:6px;flex-wrap:wrap">
        <button id="btnDupFromProps">Duplicar como nuevo...</button>
        <button id="btnCloneOtherBase" class="hidden">Crear versión para otra base</button>
      </div>
      <div class="danger-zone">
        <span id="pcDeleteNote" class="hint" style="margin:0;flex:1">Se mueve a <code>backups/deleted_*/</code> (recuperable).</span>
        <button id="btnDeleteComp" class="danger-solid">Eliminar</button>
      </div>
      <div class="form-error hidden" id="pcError"></div>
    </div>
    <div class="modal-foot">
      <button id="btnCancelPropsModal">Cerrar</button>
      <button id="btnSubmitPropsComp" class="primary">Guardar propiedades</button>
    </div>
  </div>
</div>

<!-- Modal: Nuevo mueble / asset -->
<div class="modal-backdrop hidden" id="newFurnModal">
  <div class="modal-card">
    <div class="modal-head">
      <h3>+ Nuevo mueble / asset</h3>
      <button class="mini-btn" id="btnCloseNewFurnModal">✕</button>
    </div>
    <div class="modal-body">
      <div class="form-row">
        <label for="nfName">Nombre visible</label>
        <input type="text" id="nfName" placeholder="Ej: Lámpara de piso, Poster indie..." maxlength="40">
      </div>
      <div class="form-row">
        <label for="nfSlug">ID / archivo</label>
        <input type="text" id="nfSlug" placeholder="lampara_piso" maxlength="32">
      </div>
      <div class="form-row">
        <label for="nfRoom">Sala</label>
        <select id="nfRoom"></select>
      </div>
      <div class="form-row">
        <label for="nfCategory">Categoría</label>
        <select id="nfCategory"></select>
      </div>
      <div class="form-row">
        <label for="nfTemplate">Plantilla inicial</label>
        <select id="nfTemplate"></select>
      </div>
      <div class="form-row" id="nfSizeRow">
        <label>Lienzo (16..160)</label>
        <div class="furn-num-pair">
          <span>W</span><input type="number" id="nfW" min="16" max="160" value="64">
          <span>H</span><input type="number" id="nfH" min="16" max="160" value="72">
        </div>
      </div>
      <div class="form-row">
        <label>Tiles (ocupación)</label>
        <div class="furn-num-pair">
          <span>X</span><input type="number" id="nfTilesW" min="1" max="4" value="1">
          <span>Y</span><input type="number" id="nfTilesD" min="1" max="4" value="1">
        </div>
      </div>
      <div class="form-row">
        <label>Ancla inicial</label>
        <div class="furn-num-pair">
          <span>X</span><input type="number" id="nfAncX" min="0" max="160" value="32">
          <span>Y</span><input type="number" id="nfAncY" min="0" max="160" value="52">
        </div>
      </div>
      <div class="form-error hidden" id="nfError"></div>
    </div>
    <div class="modal-foot">
      <button id="btnCancelNewFurnModal">Cancelar</button>
      <button id="btnSubmitNewFurn" class="primary">Crear y editar</button>
    </div>
  </div>
</div>

<!-- Modal: Propiedades del mueble / asset -->
<div class="modal-backdrop hidden" id="propsFurnModal">
  <div class="modal-card">
    <div class="modal-head">
      <h3 id="pfTitle">Propiedades del mueble</h3>
      <button class="mini-btn" id="btnClosePropsFurnModal">✕</button>
    </div>
    <div class="modal-body">
      <div class="form-row">
        <label>ID / archivo</label>
        <div id="pfKeyInfo" style="font-family:monospace;font-size:11px;color:var(--accent-2)">-</div>
      </div>
      <div class="form-row">
        <label for="pfName">Nombre visible</label>
        <input type="text" id="pfName" maxlength="40">
      </div>
      <div class="form-row">
        <label for="pfRoom">Sala</label>
        <select id="pfRoom"></select>
      </div>
      <div class="form-row">
        <label for="pfCategory">Categoría</label>
        <select id="pfCategory"></select>
      </div>
      <div class="form-row">
        <label>Tiles (ocupación)</label>
        <div class="furn-num-pair">
          <span>X</span><input type="number" id="pfTilesW" min="1" max="4" value="1">
          <span>Y</span><input type="number" id="pfTilesD" min="1" max="4" value="1">
        </div>
      </div>
      <div class="form-row">
        <label>Ancla base</label>
        <div class="furn-num-pair">
          <span>X</span><input type="number" id="pfAncX" min="0" max="160" value="32">
          <span>Y</span><input type="number" id="pfAncY" min="0" max="160" value="52">
        </div>
      </div>
      <label class="form-check">
        <input type="checkbox" id="pfShadowOn"> Sombra suave en el suelo (runtime)
      </label>
      <div class="form-row" id="pfShadowRow">
        <label>Elipse sombra</label>
        <div class="furn-num-pair" style="flex-wrap:wrap">
          <span>rx</span><input type="number" id="pfShRx" min="1" max="80" value="16" style="width:46px">
          <span>ry</span><input type="number" id="pfShRy" min="1" max="40" value="7" style="width:46px">
          <span>dx</span><input type="number" id="pfShDx" min="-60" max="60" value="0" style="width:46px">
          <span>dy</span><input type="number" id="pfShDy" min="-60" max="60" value="2" style="width:46px">
        </div>
      </div>
      <div style="display:flex;gap:6px;flex-wrap:wrap">
        <button id="btnDupFromFurnProps">Duplicar como nuevo...</button>
      </div>
      <div class="danger-zone">
        <span class="hint" style="margin:0;flex:1">Se mueve a <code>backups/deleted_furn_*/</code> (recuperable).</span>
        <button id="btnDeleteFurn" class="danger-solid">Eliminar</button>
      </div>
      <div class="form-error hidden" id="pfError"></div>
    </div>
    <div class="modal-foot">
      <button id="btnCancelPropsFurnModal">Cerrar</button>
      <button id="btnSubmitPropsFurn" class="primary">Guardar propiedades</button>
    </div>
  </div>
</div>

<script>
const EMBEDDED_CATALOG = __STUDIO_DATA_JSON__;

(() => {
  "use strict";

  let CATALOG = EMBEDDED_CATALOG;
  let STORAGE_KEY = "slacker_u_studio_v2_" + (CATALOG.build_hash || "init");
  let serverOnline = false;

  // Palette precompute
  let PALETTE = CATALOG.palette;
  let PAL_RGB = [null];
  let PAL_GRAY = [null];
  function rebuildPaletteCache() {
    PALETTE = CATALOG.palette;
    PAL_RGB = [null];
    PAL_GRAY = [null];
    for (const hex of PALETTE) {
      const h = hex.replace("#", "");
      const r = parseInt(h.slice(0, 2), 16);
      const g = parseInt(h.slice(2, 4), 16);
      const b = parseInt(h.slice(4, 6), 16);
      PAL_RGB.push([r, g, b]);
      const l = Math.round(0.299 * r + 0.587 * g + 0.114 * b);
      PAL_GRAY.push("rgb(" + l + "," + l + "," + l + ")");
    }
  }
  rebuildPaletteCache();

  // Shared multi-character asset maps (keyed by relative path)
  const origModules = new Map();
  const currModules = new Map();
  const origBusts = new Map();
  const currBusts = new Map();
  const origCrops = new Map();
  const currCrops = new Map();
  const origFurniture = new Map();
  const currFurniture = new Map();
  const origFurnMeta = new Map();
  const currFurnMeta = new Map();
  const refFrameMap = new Map();
  const thumbCanvasMap = new Map();

  function loadCatalogIntoMaps(cat, preserveDirty) {
    const dirtyMods = new Map();
    const dirtyBusts = new Map();
    const dirtyCrops = new Map();
    const dirtyFurn = new Map();
    const dirtyFurnMeta = new Map();
    if (preserveDirty) {
      for (const [k, v] of currModules.entries()) {
        if (origModules.has(k) && !arraysEqual(v, origModules.get(k))) dirtyMods.set(k, v);
      }
      for (const [k, v] of currBusts.entries()) {
        if (origBusts.has(k) && !arraysEqual(v, origBusts.get(k))) dirtyBusts.set(k, v);
      }
      for (const [k, v] of currCrops.entries()) {
        const o = origCrops.get(k);
        if (o && (o[0] !== v[0] || o[1] !== v[1] || o[2] !== v[2] || o[3] !== v[3])) dirtyCrops.set(k, v.slice());
      }
      for (const [k, v] of currFurniture.entries()) {
        if (origFurniture.has(k) && !arraysEqual(v, origFurniture.get(k))) dirtyFurn.set(k, v);
      }
      for (const [k, v] of currFurnMeta.entries()) {
        const o = origFurnMeta.get(k);
        if (o && (o[0] !== v[0] || o[1] !== v[1])) dirtyFurnMeta.set(k, v.slice());
      }
    }
    origModules.clear(); currModules.clear();
    origBusts.clear(); currBusts.clear();
    origCrops.clear(); currCrops.clear();
    origFurniture.clear(); currFurniture.clear();
    origFurnMeta.clear(); currFurnMeta.clear();
    refFrameMap.clear();
    CATALOG = cat;
    STORAGE_KEY = "slacker_u_studio_v2_" + (CATALOG.build_hash || "init");
    rebuildPaletteCache();
    for (const [rel, arr] of Object.entries(CATALOG.assets_modules || {})) {
      const orig = new Uint8Array(arr);
      origModules.set(rel, orig);
      currModules.set(rel, dirtyMods.has(rel) ? dirtyMods.get(rel) : new Uint8Array(orig));
    }
    for (const [rel, arr] of Object.entries(CATALOG.assets_busts || {})) {
      const orig = new Uint8Array(arr);
      origBusts.set(rel, orig);
      currBusts.set(rel, dirtyBusts.has(rel) ? dirtyBusts.get(rel) : new Uint8Array(orig));
    }
    for (const [fid, arr] of Object.entries(CATALOG.assets_furniture || {})) {
      const orig = new Uint8Array(arr);
      origFurniture.set(fid, orig);
      currFurniture.set(fid, dirtyFurn.has(fid) ? dirtyFurn.get(fid) : new Uint8Array(orig));
    }
    for (const it of (CATALOG.furniture_items || [])) {
      const baseAnc = (it.anchor || [Math.floor(it.w / 2), Math.floor(it.h * 0.72)]).map((v) => Number(v));
      origFurnMeta.set(it.id, baseAnc.slice());
      currFurnMeta.set(it.id, dirtyFurnMeta.has(it.id) ? dirtyFurnMeta.get(it.id) : baseAnc.slice());
    }
    for (const ch of (CATALOG.characters || [])) {
      if (ch.is_pet) {
        const pframes = (ch.pet_frames && ch.pet_frames.length) ? ch.pet_frames : [ch];
        for (const pf of pframes) {
          const baseAnc = (pf.anchor || [Math.floor(pf.w / 2), Math.floor(pf.h * 0.72)]).map((v) => Number(v));
          origFurnMeta.set(pf.id, baseAnc.slice());
          currFurnMeta.set(pf.id, dirtyFurnMeta.has(pf.id) ? dirtyFurnMeta.get(pf.id) : baseAnc.slice());
        }
        continue;
      }
      if (!ch.bust) continue;
      const bid = ch.bust.id;
      const baseCrop = ch.bust.portrait_crop.map((v) => Number(v));
      origCrops.set(bid, baseCrop.slice());
      currCrops.set(bid, dirtyCrops.has(bid) ? dirtyCrops.get(bid) : baseCrop.slice());
    }
    for (const rf of (CATALOG.ref_frames || [])) {
      refFrameMap.set(rf.id, new Uint8Array(rf.pixels));
    }
  }

  // Active state
  let studioSection = "characters"; // "characters" | "wardrobe" | "furniture"
  let activeCharId = CATALOG.characters[0].id;
  let activeView = "se_sw"; // "se_sw" | "ne_nw" | "bust"
  let activeRel = "";
  let W = 40, H = 72;

  // Wardrobe studio state
  let mannequinBase = "hombre_base";
  let compFilterCat = "all";
  let activeCompKey = "";
  let mannequinColors = { skin: 0, hair: 0, top: 0, bottom: 0 };
  let mannequinExtras = { hair: "default", torso: "default", leg: "default", shoe: "default", acc: "none", facial: "none" };
  let slugTouched = false;

  // Furniture studio state
  let furnFilterRoom = "all";
  let furnFilterCat = "all";
  let activeFurnId = "";
  let furnZoom = 6;
  let furnShowShadow = true;
  let furnRefChar = "none";
  let furnSlugTouched = false;
  let activeColor = 1;
  let activeTool = "brush";
  let toolSize = 1;
  const TOOL_SIZES = [1, 2, 3, 4, 5, 6, 8];
  const SHAPE_TOOLS = ["line", "rect", "rectFill", "ellipse", "ellipseFill"];
  let shapeEraseMode = false;
  let shapeDrag = null; // { tool, x0, y0, x1, y1, color }
  const UI_PREFS_KEY = "slacker_u_studio_ui_prefs_v1";
  const DEFAULT_UI_PREFS = {
    showLeftPanel: true,
    showModulesList: true,
    showPaletteBox: true,
    showRightPanel: true,
    showPreviewSection: true,
    showExportSection: true,
    showMoveGroup: true,
    showGhostBar: true,
    showCalcaBar: false,
    toolSize: 1,
  };
  let uiPrefs = Object.assign({}, DEFAULT_UI_PREFS);
  try {
    const savedUi = JSON.parse(localStorage.getItem(UI_PREFS_KEY) || "null");
    if (savedUi && typeof savedUi === "object") {
      for (const k of Object.keys(DEFAULT_UI_PREFS)) {
        if (typeof savedUi[k] === typeof DEFAULT_UI_PREFS[k]) uiPrefs[k] = savedUi[k];
      }
      const rawSz = (typeof savedUi.toolSize === "number")
        ? savedUi.toolSize
        : (typeof savedUi.eraserSize === "number" ? savedUi.eraserSize : 1);
      uiPrefs.toolSize = TOOL_SIZES.includes(rawSz) ? rawSz : 1;
      toolSize = uiPrefs.toolSize;
    }
  } catch (_) {}
  function saveUiPrefs() {
    try { localStorage.setItem(UI_PREFS_KEY, JSON.stringify(uiPrefs)); } catch (_) {}
  }
  let spriteZoom = 10;
  let bustZoom = 5;
  let showGrid = true;
  let showGuide = true;
  let ghostFrame = "f0";
  let ghostOpacity = 0.45;
  let showUpperLayers = true;
  let useNpcColors = true;
  let calcaKey = "none";
  let calcaOpacity = 0.40;
  let calcaGray = true;
  let calcaFlipX = false;
  let calcaOnTop = false;
  let customCalcaRgba = null;
  let customCalcaSize = null;
  let customCalcaName = "";

  // Selection state
  let selRect = null;
  let selFloat = null;
  let selMode = "none";
  let selAnchor = null;
  let selClipboard = null;

  // Undo / Redo (stores kind: "mod"|"bust", rel, before, after)
  const MAX_HISTORY = 100;
  let undoStack = [];
  let redoStack = [];
  let strokeBefore = null;
  let isDrawing = false;
  let drawButton = 0;
  let lastDrawPt = null;
  let hoverPt = null;

  // Preview animation state
  let playing = true;
  let playMode = "walk";
  let manualFrame = "f0";
  let walkIdx = 0;
  let stepMs = 110;
  let showShadow = true;
  let bgMode = "iso";
  let animTimer = null;
  let petAnimPlaying = true;
  let petAnimDir = "BOTH";
  let petAnimIdx = 0;
  let petStepMs = 240;
  let petAnimTimer = null;

  // DOM refs
  const serverBadge = document.getElementById("serverBadge");
  const dirtyBadge = document.getElementById("dirtyBadge");
  const btnUndo = document.getElementById("btnUndo");
  const btnRedo = document.getElementById("btnRedo");
  const btnReloadDisk = document.getElementById("btnReloadDisk");
  const btnSaveDirect = document.getElementById("btnSaveDirect");
  const secCharacters = document.getElementById("secCharacters");
  const secWardrobe = document.getElementById("secWardrobe");
  const secFurniture = document.getElementById("secFurniture");
  const secRooms = document.getElementById("secRooms");
  const charBar = document.getElementById("charBar");
  const wardrobeBar = document.getElementById("wardrobeBar");
  const furnitureBar = document.getElementById("furnitureBar");
  const roomsBar = document.getElementById("roomsBar");
  const roomsWorkspace = document.getElementById("roomsWorkspace");
  const furnRoomSelect = document.getElementById("furnRoomSelect");
  const furnCatSelect = document.getElementById("furnCatSelect");
  const furnSelect = document.getElementById("furnSelect");
  const btnNewFurn = document.getElementById("btnNewFurn");
  const btnPropsFurn = document.getElementById("btnPropsFurn");
  const furnInfoBadge = document.getElementById("furnInfoBadge");
  const furnPreviewPane = document.getElementById("furnPreviewPane");
  const prevFurn2x = document.getElementById("prevFurn2x");
  const prevFurn1x = document.getElementById("prevFurn1x");
  const capFurnMain = document.getElementById("capFurnMain");
  const capFurn1x = document.getElementById("capFurn1x");
  const chkFurnShadow = document.getElementById("chkFurnShadow");
  const furnRefCharSel = document.getElementById("furnRefChar");
  const furnBgModeSel = document.getElementById("furnBgMode");
  const furnAnchorX = document.getElementById("furnAnchorX");
  const furnAnchorY = document.getElementById("furnAnchorY");
  const furnMetaSummary = document.getElementById("furnMetaSummary");
  const petAnimControls = document.getElementById("petAnimControls");
  const btnPetPlay = document.getElementById("btnPetPlay");
  const petAnimDirSel = document.getElementById("petAnimDir");
  const petAnimSpeed = document.getElementById("petAnimSpeed");
  const petAnimSpeedVal = document.getElementById("petAnimSpeedVal");
  const petAnimFrameBadge = document.getElementById("petAnimFrameBadge");
  const newFurnModal = document.getElementById("newFurnModal");
  const nfName = document.getElementById("nfName");
  const nfSlug = document.getElementById("nfSlug");
  const nfRoom = document.getElementById("nfRoom");
  const nfCategory = document.getElementById("nfCategory");
  const nfTemplate = document.getElementById("nfTemplate");
  const nfSizeRow = document.getElementById("nfSizeRow");
  const nfW = document.getElementById("nfW");
  const nfH = document.getElementById("nfH");
  const nfTilesW = document.getElementById("nfTilesW");
  const nfTilesD = document.getElementById("nfTilesD");
  const nfAncX = document.getElementById("nfAncX");
  const nfAncY = document.getElementById("nfAncY");
  const nfError = document.getElementById("nfError");
  const propsFurnModal = document.getElementById("propsFurnModal");
  const pfTitle = document.getElementById("pfTitle");
  const pfKeyInfo = document.getElementById("pfKeyInfo");
  const pfName = document.getElementById("pfName");
  const pfRoom = document.getElementById("pfRoom");
  const pfCategory = document.getElementById("pfCategory");
  const pfTilesW = document.getElementById("pfTilesW");
  const pfTilesD = document.getElementById("pfTilesD");
  const pfAncX = document.getElementById("pfAncX");
  const pfAncY = document.getElementById("pfAncY");
  const pfShadowOn = document.getElementById("pfShadowOn");
  const pfShadowRow = document.getElementById("pfShadowRow");
  const pfShRx = document.getElementById("pfShRx");
  const pfShRy = document.getElementById("pfShRy");
  const pfShDx = document.getElementById("pfShDx");
  const pfShDy = document.getElementById("pfShDy");
  const pfError = document.getElementById("pfError");
  const btnDeleteFurn = document.getElementById("btnDeleteFurn");
  const btnMannequinH = document.getElementById("btnMannequinH");
  const btnMannequinM = document.getElementById("btnMannequinM");
  const compCatSelect = document.getElementById("compCatSelect");
  const compSelect = document.getElementById("compSelect");
  const btnNewComp = document.getElementById("btnNewComp");
  const btnPropsComp = document.getElementById("btnPropsComp");
  const wTabSE = document.getElementById("wTabSE");
  const wTabNE = document.getElementById("wTabNE");
  const compSummaryCard = document.getElementById("compSummaryCard");
  const mannequinSection = document.getElementById("mannequinSection");
  const mannequinSecHeader = document.getElementById("mannequinSecHeader");
  const btnToggleMannequinSec = document.getElementById("btnToggleMannequinSec");
  const btnResetMannequin = document.getElementById("btnResetMannequin");
  const mqSkin = document.getElementById("mqSkin");
  const mqHairCol = document.getElementById("mqHairCol");
  const mqTopCol = document.getElementById("mqTopCol");
  const mqBotCol = document.getElementById("mqBotCol");
  const mqExtraHair = document.getElementById("mqExtraHair");
  const mqExtraTorso = document.getElementById("mqExtraTorso");
  const mqExtraLeg = document.getElementById("mqExtraLeg");
  const mqExtraShoe = document.getElementById("mqExtraShoe");
  const mqExtraAcc = document.getElementById("mqExtraAcc");
  const mqExtraFacial = document.getElementById("mqExtraFacial");

  const newCompModal = document.getElementById("newCompModal");
  const ncCategory = document.getElementById("ncCategory");
  const ncBases = document.getElementById("ncBases");
  const ncName = document.getElementById("ncName");
  const ncSlug = document.getElementById("ncSlug");
  const ncTemplate = document.getElementById("ncTemplate");
  const ncAccOptions = document.getElementById("ncAccOptions");
  const ncAnchor = document.getElementById("ncAnchor");
  const ncRecolor = document.getElementById("ncRecolor");
  const ncPairedArmWrap = document.getElementById("ncPairedArmWrap");
  const ncCreatePairedArm = document.getElementById("ncCreatePairedArm");
  const ncPlayerEnabled = document.getElementById("ncPlayerEnabled");
  const ncError = document.getElementById("ncError");
  const propsCompModal = document.getElementById("propsCompModal");
  const pcTitle = document.getElementById("pcTitle");
  const pcKeyInfo = document.getElementById("pcKeyInfo");
  const pcName = document.getElementById("pcName");
  const pcAccOptions = document.getElementById("pcAccOptions");
  const pcAnchor = document.getElementById("pcAnchor");
  const pcRecolor = document.getElementById("pcRecolor");
  const pcPairedArmRow = document.getElementById("pcPairedArmRow");
  const pcPairedArm = document.getElementById("pcPairedArm");
  const pcPlayerEnabled = document.getElementById("pcPlayerEnabled");
  const pcDeleteNote = document.getElementById("pcDeleteNote");
  const pcError = document.getElementById("pcError");
  const btnDeleteComp = document.getElementById("btnDeleteComp");
  const btnCloneOtherBase = document.getElementById("btnCloneOtherBase");

  const charSelect = document.getElementById("charSelect");
  const charInfoBadge = document.getElementById("charInfoBadge");
  const tabSE = document.getElementById("tabSE");
  const tabNE = document.getElementById("tabNE");
  const tabBust = document.getElementById("tabBust");
  const leftTitle = document.getElementById("leftTitle");
  const btnRestoreAsset = document.getElementById("btnRestoreAsset");
  const workspaceEl = document.getElementById("workspace");
  const btnToggleLeftPanel = document.getElementById("btnToggleLeftPanel");
  const btnToggleRightPanel = document.getElementById("btnToggleRightPanel");
  const btnCollapseLeft = document.getElementById("btnCollapseLeft");
  const btnCollapseRight = document.getElementById("btnCollapseRight");
  const btnToggleModulesList = document.getElementById("btnToggleModulesList");
  const paletteBox = document.getElementById("paletteBox");
  const paletteHeader = document.getElementById("paletteHeader");
  const btnTogglePaletteBox = document.getElementById("btnTogglePaletteBox");
  const paletteMiniPreview = document.getElementById("paletteMiniPreview");
  const paletteMiniDot = document.getElementById("paletteMiniDot");
  const paletteMiniHex = document.getElementById("paletteMiniHex");
  const previewSection = document.getElementById("previewSection");
  const previewSecHeader = document.getElementById("previewSecHeader");
  const btnTogglePreviewSec = document.getElementById("btnTogglePreviewSec");
  const exportSection = document.getElementById("exportSection");
  const exportSecHeader = document.getElementById("exportSecHeader");
  const btnToggleExportSec = document.getElementById("btnToggleExportSec");
  const toolsMenuWrap = document.getElementById("toolsMenuWrap");
  const btnToolsMenu = document.getElementById("btnToolsMenu");
  const toolsDropdown = document.getElementById("toolsDropdown");
  const moveToolGroup = document.getElementById("moveToolGroup");
  const moveToolSep = document.getElementById("moveToolSep");
  const toolSizeSelect = document.getElementById("toolSizeSelect");
  const btnShapeErase = document.getElementById("btnShapeErase");
  const calcaBar = document.getElementById("calcaBar");
  const btnHideGhostBar = document.getElementById("btnHideGhostBar");
  const btnHideCalcaBar = document.getElementById("btnHideCalcaBar");
  const chkUiMove = document.getElementById("chkUiMove");
  const chkUiGhost = document.getElementById("chkUiGhost");
  const chkUiCalca = document.getElementById("chkUiCalca");
  const chkUiLeft = document.getElementById("chkUiLeft");
  const chkUiModules = document.getElementById("chkUiModules");
  const chkUiPalette = document.getElementById("chkUiPalette");
  const chkUiRight = document.getElementById("chkUiRight");
  const chkUiPreview = document.getElementById("chkUiPreview");
  const chkUiExport = document.getElementById("chkUiExport");
  const btnResetUi = document.getElementById("btnResetUi");

  const assetListEl = document.getElementById("assetList");
  const paletteGridEl = document.getElementById("paletteGrid");
  const activeSwatchEl = document.getElementById("activeSwatch");
  const activeColorHexEl = document.getElementById("activeColorHex");
  const activeColorSubEl = document.getElementById("activeColorSub");
  const editorCanvas = document.getElementById("editorCanvas");
  const editorCtx = editorCanvas.getContext("2d");
  const zoomSelect = document.getElementById("zoomSelect");
  const ghostBar = document.getElementById("ghostBar");
  const ghostFrameSel = document.getElementById("ghostFrame");
  const ghostOpacityEl = document.getElementById("ghostOpacity");
  const ghostOpacityVal = document.getElementById("ghostOpacityVal");
  const chkUpperLayers = document.getElementById("chkUpperLayers");
  const offsetBadge = document.getElementById("offsetBadge");
  const calcaSelect = document.getElementById("calcaSelect");
  const calcaOpacityEl = document.getElementById("calcaOpacity");
  const calcaOpacityVal = document.getElementById("calcaOpacityVal");
  const chkCalcaGray = document.getElementById("chkCalcaGray");
  const chkCalcaFlip = document.getElementById("chkCalcaFlip");
  const chkCalcaTop = document.getElementById("chkCalcaTop");
  const btnLoadCalcaPng = document.getElementById("btnLoadCalcaPng");
  const calcaPngFile = document.getElementById("calcaPngFile");
  const stPos = document.getElementById("stPos");
  const stColor = document.getElementById("stColor");
  const stSize = document.getElementById("stSize");
  const stOpaque = document.getElementById("stOpaque");
  const stDirty = document.getElementById("stDirty");
  const rightTitle = document.getElementById("rightTitle");
  const prevFrameLabel = document.getElementById("prevFrameLabel");
  const spritePreviewPane = document.getElementById("spritePreviewPane");
  const bustPreviewPane = document.getElementById("bustPreviewPane");
  const prevPrimary = document.getElementById("prevPrimary");
  const prevMirror = document.getElementById("prevMirror");
  const capPrimary = document.getElementById("capPrimary");
  const capMirror = document.getElementById("capMirror");
  const prevBust2x = document.getElementById("prevBust2x");
  const prevBust1x = document.getElementById("prevBust1x");
  const prevPortrait1x = document.getElementById("prevPortrait1x");
  const prevPortrait2x = document.getElementById("prevPortrait2x");
  const capPortraitCrop = document.getElementById("capPortraitCrop");
  const frameStripEl = document.getElementById("frameStrip");
  const sharedNote = document.getElementById("sharedNote");
  const btnPlay = document.getElementById("btnPlay");
  const btnModeWalk = document.getElementById("btnModeWalk");
  const btnModeIdle = document.getElementById("btnModeIdle");
  const speedRange = document.getElementById("speedRange");
  const speedVal = document.getElementById("speedVal");
  const chkShadow = document.getElementById("chkShadow");
  const chkNpcColors = document.getElementById("chkNpcColors");
  const lblNpcColors = document.getElementById("lblNpcColors");
  const bgModeSel = document.getElementById("bgMode");
  const toastEl = document.getElementById("toast");

  const stripCanvases = {};
  const stripItems = {};
  const compCanvas = document.createElement("canvas");
  compCanvas.width = 40; compCanvas.height = 72;
  const compCtx = compCanvas.getContext("2d");

  let toastTimer = null;
  function toast(msg) {
    toastEl.textContent = msg;
    toastEl.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toastEl.classList.remove("show"), 2800);
  }

  function arraysEqual(a, b) {
    if (!a || !b || a.length !== b.length) return false;
    for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return false;
    return true;
  }

  function getChar() {
    return CATALOG.characters.find((c) => c.id === activeCharId) || CATALOG.characters[0];
  }

  function isWardrobeMode() { return studioSection === "wardrobe"; }
  function isFurnitureMode() { return studioSection === "furniture"; }
  function isPetMode() { return studioSection === "characters" && Boolean(getChar().is_pet); }
  function isFurnOrPetMode() { return isFurnitureMode() || isPetMode(); }
  function isBustMode() { return studioSection === "characters" && !isPetMode() && activeView === "bust"; }
  function activeKind() { return isBustMode() ? "bust" : (isFurnOrPetMode() ? "furn" : "mod"); }
  function isModalOpen() {
    return !newCompModal.classList.contains("hidden")
      || !propsCompModal.classList.contains("hidden")
      || !newFurnModal.classList.contains("hidden")
      || !propsFurnModal.classList.contains("hidden")
      || !document.getElementById("addRoomFurnModal").classList.contains("hidden");
  }

  function getFurnitureList() { return CATALOG.furniture_items || []; }
  function getPetFrames(ch) {
    if (!ch || !ch.is_pet) return [];
    if (Array.isArray(ch.pet_frames) && ch.pet_frames.length) return ch.pet_frames;
    return [ch];
  }
  function getFurnItem(id) {
    const f = getFurnitureList().find((x) => x.id === id);
    if (f) return f;
    for (const c of (CATALOG.characters || [])) {
      if (!c.is_pet) continue;
      if (c.id === id) return c;
      const pf = (c.pet_frames || []).find((x) => x.id === id);
      if (pf) return pf;
    }
    return null;
  }
  function getActiveFurnItem() {
    if (isPetMode()) {
      const ch = getChar();
      const pf = getPetFrames(ch).find((x) => x.id === activeRel);
      return pf || ch;
    }
    let it = getFurnItem(activeFurnId);
    if (it && !it.is_pet) return it;
    const filtered = getFurnitureList().filter((x) =>
      (furnFilterRoom === "all" || x.room === furnFilterRoom)
      && (furnFilterCat === "all" || x.category === furnFilterCat)
    );
    it = filtered[0] || getFurnitureList()[0] || null;
    if (it) activeFurnId = it.id;
    return it;
  }
  function getFurnRoomLabel(roomId) {
    const f = (CATALOG.furniture_rooms || []).find((x) => x.id === roomId);
    return f ? f.label : roomId;
  }
  function getFurnCatLabel(catId) {
    const f = (CATALOG.furniture_categories || []).find((x) => x.id === catId);
    return f ? f.label : catId;
  }
  function getFurnAnchor(id) {
    const it = getFurnItem(id);
    if (!it) return [0, 0];
    return currFurnMeta.get(id) || it.anchor.slice();
  }
  function isFurnMetaDirty(id) {
    const c = currFurnMeta.get(id);
    const o = origFurnMeta.get(id);
    if (!c || !o) return false;
    return c[0] !== o[0] || c[1] !== o[1];
  }
  function setFurnAnchor(id, ax, ay) {
    const it = getFurnItem(id);
    if (!it) return;
    const nx = Math.max(0, Math.min(it.w, Math.round(ax)));
    const ny = Math.max(0, Math.min(it.h, Math.round(ay)));
    currFurnMeta.set(id, [nx, ny]);
    it.anchor = [nx, ny];
    syncFurnAnchorInputs();
    updateDirtyUI();
    renderEditor();
    renderPreviews();
  }
  function syncFurnAnchorInputs() {
    const it = getActiveFurnItem();
    if (!it) return;
    const [ax, ay] = getFurnAnchor(it.id);
    furnAnchorX.max = String(it.w);
    furnAnchorY.max = String(it.h);
    furnAnchorX.value = String(ax);
    furnAnchorY.value = String(ay);
    const sh = it.floor_shadow ? ("[" + it.floor_shadow.join(", ") + "]") : "ninguna";
    furnMetaSummary.textContent = it.w + "×" + it.h + " · tiles " + it.tiles[0] + "×" + it.tiles[1] + " · sombra: " + sh + " · " + it.rel;
    furnInfoBadge.textContent = it.w + "×" + it.h + " · " + it.tiles[0] + "×" + it.tiles[1] + "t";
  }

  function getWardrobeList() { return CATALOG.wardrobe_components || []; }
  function getComp(key) {
    return getWardrobeList().find((c) => c.key === key) || null;
  }
  function getActiveComp() {
    let c = getComp(activeCompKey);
    if (c && c.base === mannequinBase) return c;
    c = getWardrobeList().find((x) => x.base === mannequinBase && (compFilterCat === "all" || x.category === compFilterCat));
    if (!c) c = getWardrobeList().find((x) => x.base === mannequinBase) || null;
    if (c) activeCompKey = c.key;
    return c;
  }
  function getCatLabel(catId) {
    const found = (CATALOG.component_categories || []).find((x) => x.id === catId);
    return found ? found.label : catId;
  }
  function guessModuleRole(rel) {
    const name = rel.split("/").pop();
    if (name.includes("shadow")) return "shadow";
    if (name.includes("head_bald")) return "head";
    if (name.includes("glasses")) return "glasses";
    if (rel.includes("/variants/acc_")) return "acc";
    if (name.includes("facial_hair")) return "facial_hair";
    if (name.includes("hair")) return "hair";
    if (name.includes("waist")) return "waist";
    if (name.includes("torso")) return "torso";
    if (name.includes("arm")) return "arm";
    if (name.includes("leg")) return "leg";
    if (name.includes("shoe")) return "shoe";
    return "other";
  }

  function makeRoleLut(role, recolorModeOverride) {
    const rp = (CATALOG.recolor_presets || {})[mannequinBase];
    if (!rp) return null;
    const sk = rp.skin[mannequinColors.skin]?.map || {};
    const hr = rp.hair[mannequinColors.hair]?.map || {};
    const tp = rp.top[mannequinColors.top]?.map || {};
    const bt = rp.bottom[mannequinColors.bottom]?.map || {};
    const noColor = (mannequinColors.skin === 0 && mannequinColors.hair === 0 && mannequinColors.top === 0 && mannequinColors.bottom === 0);
    if (noColor) return null;
    const lut = new Array(43).fill(0);
    for (let i = 1; i <= 42; i++) {
      const ci = i - 1;
      const ks = String(i);
      let out = i;
      if (role === "head") out = ci === 41 ? 42 : (sk[ks] || i);
      else if (role === "hair" || role === "facial_hair") out = hr[ks] || i;
      else if (role === "torso") {
        if (mannequinBase === "hombre_base") out = tp[ks] ? tp[ks] : ((ci === 25 || ci === 30) && bt[ks] ? bt[ks] : i);
        else {
          if ([1, 25, 30, 31, 34].includes(ci)) out = bt[ks] || i;
          else if ([2, 3, 5, 6, 37].includes(ci)) out = tp[ks] || i;
          else if (ci === 38 || ci === 39) out = sk[ks] || i;
        }
      } else if (role === "arm") {
        if (mannequinBase === "hombre_base") out = [11, 12, 13, 14].includes(ci) ? (sk[ks] || i) : (tp[ks] || i);
        else out = [38, 39, 40].includes(ci) ? (sk[ks] || i) : (tp[ks] || i);
      } else if (role === "waist") {
        if (mannequinBase === "hombre_base") out = bt[ks] || i;
        else if ([1, 25, 30, 31, 34].includes(ci)) out = bt[ks] || i;
        else if ([38, 39, 40].includes(ci)) out = sk[ks] || i;
      } else if (role === "leg") {
        if (mannequinBase === "hombre_base") out = bt[ks] || i;
        else out = [1, 25, 30, 31, 34].includes(ci) ? (bt[ks] || i) : (sk[ks] || i);
      } else if (role === "acc" || role === "glasses") {
        if (recolorModeOverride === "top") out = tp[ks] || i;
        else if (recolorModeOverride === "hair") out = hr[ks] || i;
        else if (recolorModeOverride === "bottom") out = bt[ks] || i;
      }
      lut[i] = out;
    }
    return lut;
  }

  function buildVirtualWardrobeView() {
    const viewKey = activeView === "ne_nw" ? "ne_nw" : "se_sw";
    const baseRecipes = (CATALOG.base_recipes || {})[mannequinBase];
    if (!baseRecipes || !baseRecipes[viewKey]) return getChar().views[viewKey];
    const rec = baseRecipes[viewKey];
    const primaryDir = viewKey === "ne_nw" ? "NE" : "SE";
    const mirrorDir = viewKey === "ne_nw" ? "NW" : "SW";
    const dLow = primaryDir.toLowerCase();
    const comp = getActiveComp();

    // Resolver que variante va en cada ranura (el componente activo prevalece sobre el probador)
    let hairSlug = mannequinExtras.hair !== "default" ? mannequinExtras.hair : null;
    let torsoSlug = mannequinExtras.torso !== "default" ? mannequinExtras.torso : null;
    let armSlug = null;
    let legSlug = mannequinExtras.leg !== "default" ? mannequinExtras.leg : null;
    let shoeSlug = mannequinExtras.shoe !== "default" ? mannequinExtras.shoe : null;
    let accSlug = mannequinExtras.acc !== "none" ? mannequinExtras.acc : null;
    let facialSlug = mannequinExtras.facial !== "none" ? mannequinExtras.facial : null;

    if (torsoSlug) {
      const tc = getComp(mannequinBase + ":torso:" + torsoSlug);
      if (tc && tc.paired_arm) armSlug = tc.paired_arm;
    }

    let pairedArmComp = null;
    if (comp) {
      if (comp.category === "hair") hairSlug = comp.slug;
      else if (comp.category === "torso") {
        torsoSlug = comp.slug;
        if (comp.paired_arm) {
          const pc = getComp(mannequinBase + ":arm:" + comp.paired_arm);
          if (pc) { armSlug = comp.paired_arm; pairedArmComp = pc; }
        }
      } else if (comp.category === "arm") armSlug = comp.slug;
      else if (comp.category === "leg") legSlug = comp.slug;
      else if (comp.category === "shoe") shoeSlug = comp.slug;
      else if (comp.category === "acc") accSlug = comp.slug;
      else if (comp.category === "facial") facialSlug = comp.slug;
    }

    const resolveRel = (origRel, role) => {
      const fname = origRel.split("/").pop();
      const map = { hair: hairSlug, torso: torsoSlug, arm: armSlug, leg: legSlug, waist: legSlug, shoe: shoeSlug };
      const slug = map[role];
      if (!slug) return origRel;
      const folderPfx = role === "waist" ? "leg" : role;
      const cand = mannequinBase + "/variants/" + folderPfx + "_" + slug + "/" + dLow + "/" + fname;
      return currModules.has(cand) ? cand : origRel;
    };

    const accComp = accSlug ? getComp(mannequinBase + ":acc:" + accSlug) : null;
    let accRel = null;
    let accAnchor = "head";
    let accRecolor = "none";
    if (accComp) {
      const fl = accComp.files[viewKey] || [];
      if (fl.length > 0) {
        accRel = fl[0].rel;
        accAnchor = accComp.layer_anchor || "head";
        accRecolor = accComp.recolor_mode || "none";
      }
    }
    const facialRel = (primaryDir === "SE" && facialSlug)
      ? (getComp(mannequinBase + ":facial:" + facialSlug)?.files.se_sw[0]?.rel || null)
      : null;

    const effFrames = {};
    const relRoles = {};
    for (const [dName, framesDict] of Object.entries(rec.frames || {})) {
      effFrames[dName] = {};
      for (const [fn, layers] of Object.entries(framesDict)) {
        const outLayers = [];
        for (const entry of layers) {
          const role = guessModuleRole(entry.module);
          const effRel = resolveRel(entry.module, role);
          relRoles[effRel] = role;
          outLayers.push({ module: effRel, dx: entry.dx || 0, dy: entry.dy || 0, flip_x: Boolean(entry.flip_x), alpha: entry.alpha, role });
          if (accRel && ((accAnchor === "head" && role === "head") || (accAnchor === "over_hair" && role === "hair") || (accAnchor === "torso" && role === "torso"))) {
            relRoles[accRel] = "acc";
            outLayers.push({ module: accRel, dx: entry.dx || 0, dy: entry.dy || 0, flip_x: Boolean(entry.flip_x), role: "acc" });
          }
          if (facialRel && role === "head") {
            relRoles[facialRel] = "facial_hair";
            outLayers.push({ module: facialRel, dx: entry.dx || 0, dy: entry.dy || 0, flip_x: Boolean(entry.flip_x), role: "facial_hair" });
          }
        }
        effFrames[dName][fn] = outLayers;
      }
    }

    const modItems = [];
    if (comp) {
      for (const f of (comp.files[viewKey] || [])) {
        modItems.push({ rel: f.rel, id: f.id, group: comp.name + " (" + comp.folder + ")", label: f.label, role: f.role, is_variant: true, shared: comp.npc_users && comp.npc_users.length > 0 });
      }
      if (pairedArmComp) {
        for (const f of (pairedArmComp.files[viewKey] || [])) {
          modItems.push({ rel: f.rel, id: f.id, group: "Brazos vinculados (" + pairedArmComp.folder + ")", label: f.label, role: f.role, is_variant: true, shared: pairedArmComp.npc_users && pairedArmComp.npc_users.length > 0 });
        }
      }
    }

    const hasRecolor = (mannequinColors.skin !== 0 || mannequinColors.hair !== 0 || mannequinColors.top !== 0 || mannequinColors.bottom !== 0);
    const luts = {};
    if (hasRecolor) {
      for (const [rel, role] of Object.entries(relRoles)) {
        const l = makeRoleLut(role, rel === accRel ? accRecolor : undefined);
        if (l) luts[rel] = l;
      }
    }

    return {
      recipe_key: viewKey,
      primary_dir: primaryDir,
      mirror_dir: mirrorDir,
      z_order: rec.z_order || [],
      animations: rec.animations || { walk: ["f1", "f2", "f3", "f2"], step_ms: 110 },
      frames: effFrames,
      modules: modItems,
      has_recolor: hasRecolor,
      recolor_luts: hasRecolor ? luts : null,
    };
  }

  function getViewObj() {
    if (isWardrobeMode()) return buildVirtualWardrobeView();
    const ch = getChar();
    return activeView === "bust" ? null : ch.views[activeView];
  }

  function getZoom() { return isBustMode() ? bustZoom : (isFurnOrPetMode() ? furnZoom : spriteZoom); }
  function activeCurrMap() { return isBustMode() ? currBusts : (isFurnOrPetMode() ? currFurniture : currModules); }
  function activeOrigMap() { return isBustMode() ? origBusts : (isFurnOrPetMode() ? origFurniture : origModules); }
  function activeArr() { return activeCurrMap().get(activeRel); }

  function getActiveLut() {
    if (isBustMode() || isFurnOrPetMode() || !useNpcColors) return null;
    const view = getViewObj();
    if (!view || !view.has_recolor || !view.recolor_luts) return null;
    return view.recolor_luts[activeRel] || null;
  }

  function applyUiPrefs() {
    workspaceEl.classList.toggle("hide-left", !uiPrefs.showLeftPanel);
    workspaceEl.classList.toggle("hide-right", !uiPrefs.showRightPanel);
    btnToggleLeftPanel.classList.toggle("active", uiPrefs.showLeftPanel);
    btnToggleRightPanel.classList.toggle("active", uiPrefs.showRightPanel);

    assetListEl.classList.toggle("hidden", !uiPrefs.showModulesList);
    btnToggleModulesList.textContent = uiPrefs.showModulesList ? "▾" : "▸";

    paletteBox.classList.toggle("collapsed", !uiPrefs.showPaletteBox);
    btnTogglePaletteBox.textContent = uiPrefs.showPaletteBox ? "▾" : "▸";
    paletteMiniPreview.classList.toggle("hidden", uiPrefs.showPaletteBox);

    previewSection.classList.toggle("collapsed", !uiPrefs.showPreviewSection);
    btnTogglePreviewSec.textContent = uiPrefs.showPreviewSection ? "▾" : "▸";

    exportSection.classList.toggle("collapsed", !uiPrefs.showExportSection);
    btnToggleExportSec.textContent = uiPrefs.showExportSection ? "▾" : "▸";

    moveToolGroup.classList.toggle("hidden", !uiPrefs.showMoveGroup);
    moveToolSep.classList.toggle("hidden", !uiPrefs.showMoveGroup);

    ghostBar.classList.toggle("hidden", isBustMode() || isFurnOrPetMode() || !uiPrefs.showGhostBar);
    calcaBar.classList.toggle("hidden", !uiPrefs.showCalcaBar);

    chkUiMove.checked = uiPrefs.showMoveGroup;
    chkUiGhost.checked = uiPrefs.showGhostBar;
    chkUiCalca.checked = uiPrefs.showCalcaBar;
    chkUiLeft.checked = uiPrefs.showLeftPanel;
    chkUiModules.checked = uiPrefs.showModulesList;
    chkUiPalette.checked = uiPrefs.showPaletteBox;
    chkUiRight.checked = uiPrefs.showRightPanel;
    chkUiPreview.checked = uiPrefs.showPreviewSection;
    chkUiExport.checked = uiPrefs.showExportSection;

    if (TOOL_SIZES.includes(uiPrefs.toolSize)) {
      toolSize = uiPrefs.toolSize;
      toolSizeSelect.value = String(toolSize);
    }
  }

  function isAssetDirty(kind, rel) {
    if (kind === "furn") {
      return !arraysEqual(currFurniture.get(rel), origFurniture.get(rel)) || isFurnMetaDirty(rel);
    }
    const isBust = (kind === true || kind === "bust");
    const c = (isBust ? currBusts : currModules).get(rel);
    const o = (isBust ? origBusts : origModules).get(rel);
    return !arraysEqual(c, o);
  }

  function isCropDirty(bustId) {
    const c = currCrops.get(bustId);
    const o = origCrops.get(bustId);
    if (!c || !o) return false;
    return c[0] !== o[0] || c[1] !== o[1] || c[2] !== o[2] || c[3] !== o[3];
  }

  function getActiveCrop() {
    const ch = getChar();
    const bid = ch.bust.id;
    return currCrops.get(bid) || ch.bust.portrait_crop.slice();
  }

  function setActiveCrop(nx, ny, nsize) {
    const ch = getChar();
    const bid = ch.bust.id;
    const prev = getActiveCrop();
    const sz = Math.max(48, Math.min(68, Math.round(nsize != null ? nsize : prev[2])));
    const cx = Math.max(0, Math.min(96 - sz, Math.round(nx != null ? nx : prev[0])));
    const cy = Math.max(0, Math.min(112 - sz, Math.round(ny != null ? ny : prev[1])));
    const next = [cx, cy, sz, sz];
    currCrops.set(bid, next);
    ch.bust.portrait_crop = next.slice();
    syncCropInputs();
    updateDirtyUI();
    renderEditor();
    renderPreviews();
  }

  function syncCropInputs() {
    const c = getActiveCrop();
    const ix = document.getElementById("cropInputX");
    const iy = document.getElementById("cropInputY");
    const isz = document.getElementById("cropSizeSelect");
    if (ix) { ix.max = String(96 - c[2]); ix.value = String(c[0]); }
    if (iy) { iy.max = String(112 - c[3]); iy.value = String(c[1]); }
    if (isz) isz.value = String(c[2]);
    capPortraitCrop.textContent = "Retrato diálogo 2x (crop " + c[0] + "," + c[1] + " " + c[2] + "x" + c[3] + ")";
  }

  function countDirtyGlobal() {
    let n = 0;
    for (const rel of currModules.keys()) if (isAssetDirty("mod", rel)) n++;
    for (const rel of currBusts.keys()) if (isAssetDirty("bust", rel)) n++;
    for (const bid of currCrops.keys()) if (isCropDirty(bid)) n++;
    for (const fid of currFurniture.keys()) if (isAssetDirty("furn", fid)) n++;
    return n;
  }

  function countOpaque(arr) {
    if (!arr) return 0;
    let n = 0;
    for (let i = 0; i < arr.length; i++) if (arr[i] !== 0) n++;
    return n;
  }

  function saveDraft() {
    try {
      const modDirty = {};
      const bustDirty = {};
      const furnDirty = {};
      const furnMetaDirty = {};
      for (const [rel, arr] of currModules.entries()) {
        if (isAssetDirty("mod", rel)) modDirty[rel] = Array.from(arr);
      }
      for (const [rel, arr] of currBusts.entries()) {
        if (isAssetDirty("bust", rel)) bustDirty[rel] = Array.from(arr);
      }
      for (const [fid, arr] of currFurniture.entries()) {
        if (!arraysEqual(arr, origFurniture.get(fid))) furnDirty[fid] = Array.from(arr);
      }
      for (const [fid, anc] of currFurnMeta.entries()) {
        if (isFurnMetaDirty(fid)) furnMetaDirty[fid] = { anchor: anc.slice() };
      }
      if (!Object.keys(modDirty).length && !Object.keys(bustDirty).length && !Object.keys(furnDirty).length && !Object.keys(furnMetaDirty).length) {
        localStorage.removeItem(STORAGE_KEY);
      } else {
        localStorage.setItem(STORAGE_KEY, JSON.stringify({ version: 2, modules: modDirty, busts: bustDirty, furniture: furnDirty, furniture_meta: furnMetaDirty }));
      }
    } catch (_) {}
  }

  function loadDraft() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return 0;
      const parsed = JSON.parse(raw);
      let loaded = 0;
      for (const [rel, arr] of Object.entries(parsed.modules || {})) {
        if (currModules.has(rel) && Array.isArray(arr) && arr.length === 40 * 72) {
          currModules.set(rel, new Uint8Array(arr));
          loaded++;
        }
      }
      for (const [rel, arr] of Object.entries(parsed.busts || {})) {
        if (currBusts.has(rel) && Array.isArray(arr) && arr.length === 96 * 112) {
          currBusts.set(rel, new Uint8Array(arr));
          loaded++;
        }
      }
      for (const [fid, arr] of Object.entries(parsed.furniture || {})) {
        const it = getFurnItem(fid);
        if (it && currFurniture.has(fid) && Array.isArray(arr) && arr.length === it.w * it.h) {
          currFurniture.set(fid, new Uint8Array(arr));
          loaded++;
        }
      }
      for (const [fid, meta] of Object.entries(parsed.furniture_meta || {})) {
        const it = getFurnItem(fid);
        if (it && meta && Array.isArray(meta.anchor) && meta.anchor.length === 2) {
          currFurnMeta.set(fid, meta.anchor.map((v) => Number(v)));
          it.anchor = meta.anchor.map((v) => Number(v));
          loaded++;
        }
      }
      return loaded;
    } catch (_) { return 0; }
  }

  function updateHistoryButtons() {
    btnUndo.disabled = undoStack.length === 0;
    btnRedo.disabled = redoStack.length === 0;
  }

  function pushHistory(kind, rel, before, after) {
    if (arraysEqual(before, after)) return;
    undoStack.push({ kind, rel, before: new Uint8Array(before), after: new Uint8Array(after) });
    if (undoStack.length > MAX_HISTORY) undoStack.shift();
    redoStack = [];
    updateHistoryButtons();
    saveDraft();
  }

  function updateDirtyUI() {
    const n = countDirtyGlobal();
    stDirty.textContent = String(n);
    dirtyBadge.textContent = n + (n === 1 ? " cambio pendiente" : " cambios pendientes");
    dirtyBadge.classList.toggle("hidden", n === 0);
    for (const el of assetListEl.querySelectorAll(".mod-item")) {
      const rel = el.dataset.rel;
      el.classList.toggle("dirty", isAssetDirty(activeKind(), rel));
      el.classList.toggle("active", rel === activeRel);
    }
  }

  function updateSharedNote() {
    if (isBustMode() || isFurnOrPetMode()) { sharedNote.classList.add("hidden"); return; }
    if (isWardrobeMode()) {
      const comp = getActiveComp();
      if (comp && comp.npc_users && comp.npc_users.length > 0) {
        sharedNote.textContent = "Usado por NPC(s): " + comp.npc_users.join(", ") + ". Al guardar se actualizarán también.";
        sharedNote.classList.remove("hidden");
      } else if (comp && comp.category === "acc") {
        sharedNote.textContent = "Accesorio · Capa: " + comp.layer_anchor + " · Recoloreo: " + comp.recolor_mode + ". Se guarda en paleta canónica.";
        sharedNote.classList.remove("hidden");
      } else {
        sharedNote.classList.add("hidden");
      }
      return;
    }
    const view = getViewObj();
    const m = view.modules.find((x) => x.rel === activeRel);
    if (m && m.shared) {
      sharedNote.textContent = "Módulo compartido: al editarlo se actualiza en todos los personajes que lo reutilizan.";
      sharedNote.classList.remove("hidden");
    } else if (m && m.is_variant) {
      sharedNote.textContent = "Variante reutilizable: los colores del NPC se aplican en la vista previa; el PNG se guarda en paleta canónica.";
      sharedNote.classList.remove("hidden");
    } else {
      sharedNote.classList.add("hidden");
    }
  }

  function drawThumb(rel) {
    const c = thumbCanvasMap.get(rel);
    if (!c) return;
    if (isFurnOrPetMode()) {
      const it = getFurnItem(rel);
      const arr = currFurniture.get(rel);
      if (!it || !arr) return;
      if (c.width !== it.w || c.height !== it.h) { c.width = it.w; c.height = it.h; }
      const ctx = c.getContext("2d");
      const img = ctx.createImageData(it.w, it.h);
      for (let i = 0; i < it.w * it.h; i++) {
        const idx = arr[i];
        if (idx === 0) continue;
        const rgb = PAL_RGB[idx];
        const o = i * 4;
        img.data[o] = rgb[0]; img.data[o + 1] = rgb[1]; img.data[o + 2] = rgb[2]; img.data[o + 3] = 255;
      }
      ctx.putImageData(img, 0, 0);
      return;
    }
    const isBust = isBustMode();
    const tw = isBust ? 96 : 40;
    const th = isBust ? 112 : 72;
    if (c.width !== tw || c.height !== th) { c.width = tw; c.height = th; }
    const ctx = c.getContext("2d");
    const img = ctx.createImageData(tw, th);
    const arr = (isBust ? currBusts : currModules).get(rel);
    if (!arr) return;
    const view = getViewObj();
    const lut = (!isBust && view && view.has_recolor && useNpcColors && view.recolor_luts) ? view.recolor_luts[rel] : null;
    for (let i = 0; i < tw * th; i++) {
      let idx = arr[i];
      if (idx === 0) continue;
      if (lut && idx < lut.length) idx = lut[idx];
      const rgb = PAL_RGB[idx];
      const o = i * 4;
      img.data[o] = rgb[0]; img.data[o + 1] = rgb[1]; img.data[o + 2] = rgb[2]; img.data[o + 3] = 255;
    }
    ctx.putImageData(img, 0, 0);
  }

  function buildCompCatSelect() {
    compCatSelect.innerHTML = '<option value="all">Todas las categorías</option>';
    for (const c of (CATALOG.component_categories || [])) {
      const opt = document.createElement("option");
      opt.value = c.id;
      opt.textContent = c.label;
      compCatSelect.appendChild(opt);
    }
    compCatSelect.value = compFilterCat;
  }

  function buildCompSelect() {
    compSelect.innerHTML = "";
    const filtered = getWardrobeList().filter((c) => c.base === mannequinBase && (compFilterCat === "all" || c.category === compFilterCat));
    for (const c of filtered) {
      const opt = document.createElement("option");
      opt.value = c.key;
      const flags = [];
      if (c.player_enabled) flags.push("★ Jug.");
      if (c.npc_users && c.npc_users.length) flags.push("NPC: " + c.npc_users.join(", "));
      opt.textContent = c.name + " (" + c.folder + ")" + (flags.length ? " · " + flags.join(" · ") : "");
      compSelect.appendChild(opt);
    }
    if (!filtered.length) {
      const opt = document.createElement("option");
      opt.value = "";
      opt.textContent = "Sin componentes en esta categoría";
      compSelect.appendChild(opt);
      btnPropsComp.disabled = true;
    } else {
      btnPropsComp.disabled = false;
      if (!filtered.some((x) => x.key === activeCompKey)) activeCompKey = filtered[0].key;
      compSelect.value = activeCompKey;
    }
  }

  function buildFurnFilterSelects() {
    furnRoomSelect.innerHTML = '<option value="all">Todas las salas</option>';
    for (const r of (CATALOG.furniture_rooms || [])) {
      const opt = document.createElement("option");
      opt.value = r.id; opt.textContent = r.label;
      furnRoomSelect.appendChild(opt);
    }
    furnRoomSelect.value = furnFilterRoom;

    furnCatSelect.innerHTML = '<option value="all">Todas las categorías</option>';
    for (const c of (CATALOG.furniture_categories || [])) {
      const opt = document.createElement("option");
      opt.value = c.id; opt.textContent = c.label;
      furnCatSelect.appendChild(opt);
    }
    furnCatSelect.value = furnFilterCat;
  }

  function buildFurnSelect() {
    furnSelect.innerHTML = "";
    const filtered = getFurnitureList().filter((x) =>
      (furnFilterRoom === "all" || x.room === furnFilterRoom)
      && (furnFilterCat === "all" || x.category === furnFilterCat)
    );
    for (const it of filtered) {
      const opt = document.createElement("option");
      opt.value = it.id;
      opt.textContent = it.name + " (" + it.id + " · " + it.w + "×" + it.h + ")";
      furnSelect.appendChild(opt);
    }
    if (!filtered.length) {
      const opt = document.createElement("option");
      opt.value = ""; opt.textContent = "Sin muebles en este filtro";
      furnSelect.appendChild(opt);
      btnPropsFurn.disabled = true;
    } else {
      btnPropsFurn.disabled = false;
      if (!filtered.some((x) => x.id === activeFurnId)) activeFurnId = filtered[0].id;
      furnSelect.value = activeFurnId;
    }
  }

  function renderCompSummary() {
    if (isFurnOrPetMode()) {
      const it = getActiveFurnItem();
      if (!it) { compSummaryCard.classList.add("hidden"); return; }
      compSummaryCard.classList.remove("hidden");
      const [ax, ay] = getFurnAnchor(it.id);
      const badges = [
        '<span class="tag-pill info">' + it.w + '×' + it.h + '</span>',
        '<span class="tag-pill var">' + it.tiles[0] + '×' + it.tiles[1] + ' tiles</span>',
        '<span class="tag-pill">ancla ' + ax + ',' + ay + '</span>',
      ];
      if (it.floor_shadow) badges.push('<span class="tag-pill player">sombra</span>');
      compSummaryCard.innerHTML =
        '<div class="comp-summary-top"><span class="comp-summary-title">' + it.name + '</span><span class="tag-pill">' + it.id + '</span></div>' +
        '<div class="comp-summary-meta">' + getFurnRoomLabel(it.room) + ' · ' + getFurnCatLabel(it.category) + '</div>' +
        '<div class="comp-summary-badges">' + badges.join("") + '</div>';
      return;
    }
    if (!isWardrobeMode()) { compSummaryCard.classList.add("hidden"); return; }
    const comp = getActiveComp();
    if (!comp) { compSummaryCard.classList.add("hidden"); return; }
    compSummaryCard.classList.remove("hidden");
    const baseLbl = comp.base === "mujer_base" ? "Mujer BASE" : "Hombre BASE";
    const badges = [];
    badges.push(comp.player_enabled ? '<span class="tag-pill player">★ Jugador</span>' : '<span class="tag-pill off">Solo NPC/Estudio</span>');
    if (comp.category === "acc") {
      badges.push('<span class="tag-pill info">capa: ' + comp.layer_anchor + '</span>');
      badges.push('<span class="tag-pill info">color: ' + comp.recolor_mode + '</span>');
    }
    if (!comp.has_ne) badges.push('<span class="tag-pill info">Solo SE</span>');
    if (comp.npc_users && comp.npc_users.length) {
      badges.push('<span class="tag-pill npc">NPC: ' + comp.npc_users.join(", ") + '</span>');
    }
    compSummaryCard.innerHTML =
      '<div class="comp-summary-top"><span class="comp-summary-title">' + comp.name + '</span><span class="tag-pill">' + comp.folder + '</span></div>' +
      '<div class="comp-summary-meta">' + getCatLabel(comp.category) + ' · ' + baseLbl + (comp.paired_arm ? ' · brazos: arm_' + comp.paired_arm : '') + '</div>' +
      '<div class="comp-summary-badges">' + badges.join("") + '</div>';
  }

  function buildMannequinControls() {
    const rp = (CATALOG.recolor_presets || {})[mannequinBase];
    const fillColorSel = (sel, list, val) => {
      sel.innerHTML = "";
      for (const item of (list || [])) {
        const opt = document.createElement("option");
        opt.value = String(item.idx);
        opt.textContent = item.label;
        sel.appendChild(opt);
      }
      sel.value = String(val);
    };
    if (rp) {
      fillColorSel(mqSkin, rp.skin, mannequinColors.skin);
      fillColorSel(mqHairCol, rp.hair, mannequinColors.hair);
      fillColorSel(mqTopCol, rp.top, mannequinColors.top);
      fillColorSel(mqBotCol, rp.bottom, mannequinColors.bottom);
    }

    const comp = getActiveComp();
    const activeCat = comp ? comp.category : "";
    const fillExtra = (sel, cat, defVal, defLabel, curVal) => {
      sel.innerHTML = '<option value="' + defVal + '">' + defLabel + '</option>';
      const list = getWardrobeList().filter((c) => c.base === mannequinBase && c.category === cat);
      for (const c of list) {
        const opt = document.createElement("option");
        opt.value = c.slug;
        opt.textContent = c.name;
        sel.appendChild(opt);
      }
      const valid = Array.from(sel.options).some((o) => o.value === curVal);
      sel.value = valid ? curVal : defVal;
      sel.disabled = (activeCat === cat);
      sel.title = activeCat === cat ? "Estás editando esta categoría" : "";
    };
    fillExtra(mqExtraHair, "hair", "default", "Base original", mannequinExtras.hair);
    fillExtra(mqExtraTorso, "torso", "default", "Base original", mannequinExtras.torso);
    fillExtra(mqExtraLeg, "leg", "default", mannequinBase === "mujer_base" ? "Base original (falda)" : "Base original", mannequinExtras.leg);
    fillExtra(mqExtraShoe, "shoe", "default", "Base original", mannequinExtras.shoe);
    fillExtra(mqExtraAcc, "acc", "none", "Ninguno", mannequinExtras.acc);
    fillExtra(mqExtraFacial, "facial", "none", "Ninguno", mannequinExtras.facial);
  }

  function buildCharSelect() {
    charSelect.innerHTML = "";
    for (const ch of CATALOG.characters) {
      const opt = document.createElement("option");
      opt.value = ch.id;
      opt.textContent = ch.name + " — " + ch.subtitle;
      charSelect.appendChild(opt);
    }
    charSelect.value = activeCharId;
  }

  function buildAssetList() {
    assetListEl.innerHTML = "";
    thumbCanvasMap.clear();
    if (isFurnitureMode()) {
      const filtered = getFurnitureList().filter((x) =>
        (furnFilterRoom === "all" || x.room === furnFilterRoom)
        && (furnFilterCat === "all" || x.category === furnFilterCat)
      );
      leftTitle.textContent = "Muebles y Assets (" + filtered.length + ")";
      btnRestoreAsset.textContent = "Restaurar asset";
      let lastCat = null;
      for (const it of filtered) {
        const gLabel = getFurnRoomLabel(it.room) + " · " + getFurnCatLabel(it.category);
        if (gLabel !== lastCat) {
          const gt = document.createElement("div");
          gt.className = "mod-group-title";
          gt.textContent = gLabel;
          assetListEl.appendChild(gt);
          lastCat = gLabel;
        }
        const item = document.createElement("div");
        item.className = "mod-item";
        item.dataset.rel = it.id;
        const wrap = document.createElement("div");
        wrap.className = "mod-thumb-wrap furn-thumb";
        const c = document.createElement("canvas");
        c.width = it.w; c.height = it.h; c.className = "mod-thumb";
        wrap.appendChild(c); thumbCanvasMap.set(it.id, c);
        const meta = document.createElement("div"); meta.className = "mod-meta";
        const nm = document.createElement("div"); nm.className = "mod-name"; nm.textContent = it.name;
        const id = document.createElement("div"); id.className = "mod-id";
        id.textContent = it.id + " · " + it.w + "×" + it.h + " · " + it.tiles[0] + "×" + it.tiles[1] + "t";
        meta.appendChild(nm); meta.appendChild(id);
        const dot = document.createElement("div"); dot.className = "mod-dot";
        item.appendChild(wrap); item.appendChild(meta); item.appendChild(dot);
        item.addEventListener("click", () => switchFurnitureContext(it.id));
        assetListEl.appendChild(item);
        drawThumb(it.id);
      }
      return;
    }
    if (isPetMode()) {
      const pet = getChar();
      const frames = getPetFrames(pet);
      leftTitle.textContent = frames.length > 1
        ? ("Mascota (" + frames.length + " frames)")
        : "Mascota (1)";
      btnRestoreAsset.textContent = frames.length > 1 ? "Restaurar frame" : "Restaurar mascota";
      for (const fr of frames) {
        const item = document.createElement("div");
        item.className = "mod-item";
        item.dataset.rel = fr.id;
        const wrap = document.createElement("div");
        wrap.className = "mod-thumb-wrap furn-thumb";
        const c = document.createElement("canvas");
        c.width = fr.w; c.height = fr.h; c.className = "mod-thumb";
        wrap.appendChild(c); thumbCanvasMap.set(fr.id, c);
        const meta = document.createElement("div"); meta.className = "mod-meta";
        const nm = document.createElement("div"); nm.className = "mod-name";
        nm.textContent = fr.label || fr.name || fr.id;
        const id = document.createElement("div"); id.className = "mod-id";
        id.textContent = fr.id + " · " + fr.w + "×" + fr.h + " · mascota";
        meta.appendChild(nm); meta.appendChild(id);
        const dot = document.createElement("div"); dot.className = "mod-dot";
        item.appendChild(wrap); item.appendChild(meta); item.appendChild(dot);
        item.addEventListener("click", () => selectAsset(fr.id));
        assetListEl.appendChild(item);
        drawThumb(fr.id);
      }
      return;
    }
    if (isBustMode()) {
      leftTitle.textContent = "Bustos (" + CATALOG.busts_list.length + ")";
      btnRestoreAsset.textContent = "Restaurar busto";
      for (const b of CATALOG.busts_list) {
        const item = document.createElement("div");
        item.className = "mod-item";
        item.dataset.rel = b.rel;
        const wrap = document.createElement("div");
        wrap.className = "mod-thumb-wrap bust-thumb";
        const c = document.createElement("canvas");
        c.width = 96; c.height = 112; c.className = "mod-thumb";
        wrap.appendChild(c); thumbCanvasMap.set(b.rel, c);
        const meta = document.createElement("div"); meta.className = "mod-meta";
        const nm = document.createElement("div"); nm.className = "mod-name"; nm.textContent = b.label;
        const id = document.createElement("div"); id.className = "mod-id"; id.textContent = b.id + " · 96x112";
        meta.appendChild(nm); meta.appendChild(id);
        const dot = document.createElement("div"); dot.className = "mod-dot";
        item.appendChild(wrap); item.appendChild(meta); item.appendChild(dot);
        item.addEventListener("click", () => {
          const chOwner = CATALOG.characters.find((x) => x.bust && x.bust.rel === b.rel);
          if (chOwner && chOwner.id !== activeCharId) {
            activeCharId = chOwner.id;
            charSelect.value = activeCharId;
            syncCharInfo();
          }
          selectAsset(b.rel);
        });
        assetListEl.appendChild(item);
        drawThumb(b.rel);
      }
      return;
    }

    const view = getViewObj();
    leftTitle.textContent = isWardrobeMode()
      ? ("Archivos " + view.primary_dir + " (" + view.modules.length + ")")
      : ("Módulos " + view.primary_dir + " (" + view.modules.length + ")");
    btnRestoreAsset.textContent = "Restaurar módulo";
    let lastGroup = null;
    for (const m of view.modules) {
      if (m.group !== lastGroup) {
        const gt = document.createElement("div");
        gt.className = "mod-group-title";
        gt.textContent = m.group;
        assetListEl.appendChild(gt);
        lastGroup = m.group;
      }
      const item = document.createElement("div");
      item.className = "mod-item";
      item.dataset.rel = m.rel;
      const wrap = document.createElement("div"); wrap.className = "mod-thumb-wrap";
      const c = document.createElement("canvas"); c.width = 40; c.height = 72; c.className = "mod-thumb";
      wrap.appendChild(c); thumbCanvasMap.set(m.rel, c);
      const meta = document.createElement("div"); meta.className = "mod-meta";
      const nm = document.createElement("div"); nm.className = "mod-name"; nm.textContent = m.label;
      const id = document.createElement("div"); id.className = "mod-id";
      id.innerHTML = "<span>" + m.id + "</span>" +
        (m.is_variant ? '<span class="tag-pill var">var</span>' : "") +
        (m.shared ? '<span class="tag-pill shared">comp.</span>' : "");
      meta.appendChild(nm); meta.appendChild(id);
      const dot = document.createElement("div"); dot.className = "mod-dot";
      item.appendChild(wrap); item.appendChild(meta); item.appendChild(dot);
      item.addEventListener("click", () => selectAsset(m.rel));
      assetListEl.appendChild(item);
      drawThumb(m.rel);
    }
  }

  function buildPalette() {
    paletteGridEl.innerHTML = "";
    PALETTE.forEach((hex, i) => {
      const idx = i + 1;
      const sw = document.createElement("div");
      sw.className = "swatch";
      sw.style.background = hex;
      sw.title = idx + ": " + hex;
      sw.dataset.idx = String(idx);
      sw.addEventListener("click", () => setActiveColor(idx));
      paletteGridEl.appendChild(sw);
    });
    updatePaletteUI();
  }

  function setActiveColor(idx) {
    activeColor = Math.max(1, Math.min(PALETTE.length, idx));
    updatePaletteUI();
  }

  function updatePaletteUI() {
    const lut = getActiveLut();
    const dispActive = (lut && activeColor < lut.length) ? lut[activeColor] : activeColor;
    const activeHex = PALETTE[dispActive - 1];
    const rawHex = PALETTE[activeColor - 1];
    activeSwatchEl.style.background = activeHex;
    activeColorHexEl.textContent = activeHex;
    paletteMiniDot.style.background = activeHex;
    paletteMiniHex.textContent = activeHex;
    if (dispActive !== activeColor) {
      activeColorSubEl.textContent = "NPC " + activeHex + " (base #" + activeColor + " " + rawHex + ") · punto = usado";
    } else {
      activeColorSubEl.textContent = "Color " + activeColor + " / " + PALETTE.length + " · punto = usado aquí";
    }
    const used = new Set();
    const arr = activeArr();
    if (arr) for (let i = 0; i < arr.length; i++) if (arr[i] !== 0) used.add(arr[i]);
    for (const el of paletteGridEl.children) {
      const ci = Number(el.dataset.idx);
      const dispCi = (lut && ci < lut.length) ? lut[ci] : ci;
      const dHex = PALETTE[dispCi - 1];
      const rHex = PALETTE[ci - 1];
      el.style.background = dHex;
      el.title = dispCi !== ci
        ? ("#" + ci + " → NPC " + dHex + " (base " + rHex + ")")
        : (ci + ": " + rHex);
      el.classList.toggle("active", ci === activeColor);
      el.classList.toggle("used", used.has(ci));
      el.classList.toggle("recolored", dispCi !== ci);
    }
  }

  function buildCalcaSelect() {
    const prev = calcaKey;
    calcaSelect.innerHTML = '<option value="none">Ninguna</option>';
    if (isFurnitureMode()) {
      const grp = document.createElement("optgroup");
      grp.label = "Otros muebles y assets";
      for (const it of getFurnitureList()) {
        const opt = document.createElement("option");
        opt.value = "furn:" + it.id;
        opt.textContent = it.name + " (" + it.w + "×" + it.h + ")";
        grp.appendChild(opt);
      }
      calcaSelect.appendChild(grp);
    } else if (isBustMode()) {
      const grp = document.createElement("optgroup");
      grp.label = "Otros bustos (96x112)";
      for (const b of CATALOG.busts_list) {
        const opt = document.createElement("option");
        opt.value = "bust:" + b.rel;
        opt.textContent = b.label;
        grp.appendChild(opt);
      }
      calcaSelect.appendChild(grp);
    } else {
      const grpRef = document.createElement("optgroup");
      grpRef.label = "Frames de referencia";
      for (const rf of (CATALOG.ref_frames || [])) {
        const opt = document.createElement("option");
        opt.value = "ref:" + rf.id;
        opt.textContent = rf.label;
        grpRef.appendChild(opt);
      }
      calcaSelect.appendChild(grpRef);
      const grpMod = document.createElement("optgroup");
      grpMod.label = "Módulos de esta vista";
      for (const m of getViewObj().modules) {
        const opt = document.createElement("option");
        opt.value = "mod:" + m.rel;
        opt.textContent = m.label;
        grpMod.appendChild(opt);
      }
      calcaSelect.appendChild(grpMod);
    }
    if (customCalcaRgba) {
      const opt = document.createElement("option");
      opt.value = "custom";
      opt.textContent = "PNG: " + customCalcaName;
      calcaSelect.appendChild(opt);
    }
    const valid = Array.from(calcaSelect.options).some((o) => o.value === prev);
    calcaKey = valid ? prev : "none";
    calcaSelect.value = calcaKey;
  }

  function buildFrameStrip() {
    frameStripEl.innerHTML = "";
    for (const fn of ["f0", "f1", "f2", "f3"]) {
      const item = document.createElement("div");
      item.className = "strip-item";
      item.dataset.frame = fn;
      const c = document.createElement("canvas");
      c.width = 40; c.height = 72;
      const lbl = document.createElement("span");
      lbl.textContent = fn;
      item.appendChild(c); item.appendChild(lbl);
      item.addEventListener("click", () => {
        playing = false; playMode = "manual"; manualFrame = fn;
        updatePlayUI(); renderPreviews(); renderEditor();
      });
      frameStripEl.appendChild(item);
      stripCanvases[fn] = c;
      stripItems[fn] = item;
    }
  }

  function syncCharInfo() {
    const ch = getChar();
    if (ch.is_pet) {
      charInfoBadge.textContent = "Mascota · " + ch.w + "×" + ch.h;
    } else {
      charInfoBadge.textContent = ch.is_npc ? ("NPC · base " + ch.base) : "Protagonista base";
    }
  }

  function switchContext(newCharId, newView) {
    commitSelection(true);
    activeCharId = newCharId;
    activeView = newView;
    const ch = getChar();
    syncCharInfo();
    const isPet = Boolean(ch.is_pet);
    tabSE.classList.toggle("hidden", isPet);
    tabNE.classList.toggle("hidden", isPet);
    tabBust.classList.toggle("hidden", isPet);
    tabSE.classList.toggle("active", !isPet && activeView === "se_sw");
    tabNE.classList.toggle("active", !isPet && activeView === "ne_nw");
    tabBust.classList.toggle("active", !isPet && activeView === "bust");

    const toolCropBtn = document.getElementById("toolCrop");
    if (isPet) {
      const frames = getPetFrames(ch);
      W = ch.w; H = ch.h;
      if (!frames.some((f) => f.id === activeRel)) {
        activeRel = frames[0] ? frames[0].id : (ch.furn_id || ch.id);
      }
      if (toolCropBtn) toolCropBtn.classList.add("hidden");
      if (activeTool === "crop") setTool("brush");
      spritePreviewPane.classList.add("hidden");
      bustPreviewPane.classList.add("hidden");
      furnPreviewPane.classList.remove("hidden");
      petAnimControls.classList.toggle("hidden", frames.length <= 1);
      rightTitle.textContent = "Vista previa " + ch.name + " (2× / 1×)";
      zoomSelect.value = String(furnZoom);
      document.getElementById("btnGuide").title = "Mostrar/ocultar losa isométrica y ancla";
      syncFurnAnchorInputs();
    } else if (isBustMode()) {
      W = 96; H = 112;
      activeRel = ch.bust.rel;
      spritePreviewPane.classList.add("hidden");
      bustPreviewPane.classList.remove("hidden");
      furnPreviewPane.classList.add("hidden");
      if (toolCropBtn) toolCropBtn.classList.remove("hidden");
      rightTitle.textContent = "Vista previa Busto y Retrato";
      prevFrameLabel.textContent = "96x112";
      zoomSelect.value = String(bustZoom);
      document.getElementById("btnGuide").title = "Mostrar/ocultar marco retrato";
      syncCropInputs();
    } else {
      W = 40; H = 72;
      if (toolCropBtn) toolCropBtn.classList.add("hidden");
      if (activeTool === "crop") setTool("brush");
      const view = getViewObj();
      const firstEditable = view.modules.find((m) => m.rel === activeRel) || view.modules[0];
      activeRel = firstEditable.rel;
      spritePreviewPane.classList.remove("hidden");
      bustPreviewPane.classList.add("hidden");
      furnPreviewPane.classList.add("hidden");
      rightTitle.textContent = "Vista previa " + view.primary_dir + " / " + view.mirror_dir + " (4x)";
      capPrimary.textContent = view.primary_dir + " (original)";
      capMirror.textContent = view.mirror_dir + " (espejo auto)";
      lblNpcColors.classList.toggle("hidden", !view.has_recolor);
      zoomSelect.value = String(spriteZoom);
      document.getElementById("btnGuide").title = "Mostrar/ocultar guía de anclaje";
      buildFrameStrip();
    }
    applyUiPrefs();
    stSize.textContent = W + "x" + H;
    renderCompSummary();
    buildAssetList();
    buildCalcaSelect();
    updatePaletteUI();
    updateSharedNote();
    updateDirtyUI();
    stOpaque.textContent = String(countOpaque(activeArr()));
    updateOffsetBadge();
    renderEditor();
    renderPreviews();
  }

  function switchWardrobeContext(newBase, newCompKey, newView) {
    commitSelection(true);
    if (newBase && newBase !== mannequinBase) {
      mannequinBase = newBase;
      mannequinExtras = { hair: "default", torso: "default", leg: "default", shoe: "default", acc: "none", facial: "none" };
    }
    btnMannequinH.classList.toggle("active", mannequinBase === "hombre_base");
    btnMannequinM.classList.toggle("active", mannequinBase === "mujer_base");
    buildCompCatSelect();
    if (newCompKey) activeCompKey = newCompKey;
    buildCompSelect();
    const comp = getActiveComp();
    activeView = (newView === "ne_nw" && comp && comp.has_ne) ? "ne_nw" : "se_sw";
    wTabSE.classList.toggle("active", activeView === "se_sw");
    wTabNE.classList.toggle("active", activeView === "ne_nw");
    wTabNE.disabled = Boolean(comp && !comp.has_ne);
    wTabNE.title = (comp && !comp.has_ne) ? "Este componente solo tiene vista SE/SW" : "";

    W = 40; H = 72;
    const toolCropBtn = document.getElementById("toolCrop");
    if (toolCropBtn) toolCropBtn.classList.add("hidden");
    if (activeTool === "crop") setTool("brush");
    spritePreviewPane.classList.remove("hidden");
    bustPreviewPane.classList.add("hidden");
    furnPreviewPane.classList.add("hidden");
    lblNpcColors.classList.toggle("hidden", false);
    zoomSelect.value = String(spriteZoom);
    document.getElementById("btnGuide").title = "Mostrar/ocultar guía de anclaje";

    const view = getViewObj();
    rightTitle.textContent = "Maniquí " + view.primary_dir + " / " + view.mirror_dir + " (4x)";
    capPrimary.textContent = view.primary_dir + " (original)";
    capMirror.textContent = view.mirror_dir + " (espejo auto)";
    const firstMod = view.modules.find((m) => m.rel === activeRel) || view.modules[0];
    activeRel = firstMod ? firstMod.rel : "";
    buildFrameStrip();
    buildMannequinControls();
    applyUiPrefs();
    stSize.textContent = W + "x" + H;
    renderCompSummary();
    buildAssetList();
    buildCalcaSelect();
    updatePaletteUI();
    updateSharedNote();
    updateDirtyUI();
    stOpaque.textContent = String(countOpaque(activeArr()));
    updateOffsetBadge();
    renderEditor();
    renderPreviews();
  }

  function switchFurnitureContext(newFurnId) {
    commitSelection(true);
    buildFurnFilterSelects();
    const prevId = activeFurnId;
    if (newFurnId) activeFurnId = newFurnId;
    buildFurnSelect();
    const it = getActiveFurnItem();
    const toolCropBtn = document.getElementById("toolCrop");
    if (toolCropBtn) toolCropBtn.classList.add("hidden");
    if (activeTool === "crop") setTool("brush");
    spritePreviewPane.classList.add("hidden");
    bustPreviewPane.classList.add("hidden");
    furnPreviewPane.classList.remove("hidden");
    furnBgModeSel.value = bgMode;
    chkFurnShadow.checked = furnShowShadow;
    furnRefCharSel.value = furnRefChar;

    if (it) {
      W = it.w; H = it.h;
      activeRel = it.id;
      const mx = Math.max(W, H);
      if (prevId !== it.id || !prevId) {
        furnZoom = mx >= 90 ? 6 : (mx >= 60 ? 8 : 10);
      }
      rightTitle.textContent = "Vista previa Mueble (2x / 1x)";
      prevFrameLabel.textContent = it.w + "×" + it.h;
      zoomSelect.value = String(furnZoom);
      document.getElementById("btnGuide").title = "Mostrar/ocultar losa isométrica y ancla";
      syncFurnAnchorInputs();
    } else {
      W = 64; H = 64;
      activeRel = "";
      rightTitle.textContent = "Vista previa Mueble";
      prevFrameLabel.textContent = "-";
    }
    applyUiPrefs();
    stSize.textContent = W + "x" + H;
    renderCompSummary();
    buildAssetList();
    buildCalcaSelect();
    updatePaletteUI();
    updateSharedNote();
    updateDirtyUI();
    stOpaque.textContent = String(countOpaque(activeArr()));
    offsetBadge.textContent = "";
    renderEditor();
    renderPreviews();
  }

  function switchSection(section) {
    commitSelection(true);
    studioSection = section;
    secCharacters.classList.toggle("active", section === "characters");
    secWardrobe.classList.toggle("active", section === "wardrobe");
    secFurniture.classList.toggle("active", section === "furniture");
    secRooms.classList.toggle("active", section === "rooms");

    charBar.classList.toggle("hidden", section !== "characters");
    wardrobeBar.classList.toggle("hidden", section !== "wardrobe");
    furnitureBar.classList.toggle("hidden", section !== "furniture");
    roomsBar.classList.toggle("hidden", section !== "rooms");

    const isRooms = (section === "rooms");
    workspaceEl.classList.toggle("hidden", isRooms);
    roomsWorkspace.classList.toggle("hidden", !isRooms);
    document.getElementById("navControls").classList.toggle("hidden", isRooms);

    if (isRooms) {
      enterRoomsSection();
      return;
    }

    mannequinSection.classList.toggle("hidden", section !== "wardrobe");
    compSummaryCard.classList.toggle("hidden", section === "characters");

    if (section === "characters") {
      switchContext(activeCharId, activeView === "bust" ? "bust" : activeView);
    } else if (section === "wardrobe") {
      switchWardrobeContext(mannequinBase, activeCompKey, activeView === "ne_nw" ? "ne_nw" : "se_sw");
    } else if (section === "furniture") {
      switchFurnitureContext(activeFurnId);
    }
  }

  function selectAsset(rel) {
    commitSelection(true);
    activeRel = rel;
    if (isPetMode()) {
      const it = getActiveFurnItem();
      if (it) { W = it.w; H = it.h; }
      syncFurnAnchorInputs();
    }
    updateDirtyUI();
    updatePaletteUI();
    updateSharedNote();
    stOpaque.textContent = String(countOpaque(activeArr()));
    updateOffsetBadge();
    renderEditor();
    if (isPetMode()) renderPreviews();
  }

  function getActiveOffset(fn) {
    if (isBustMode()) return { dx: 0, dy: 0 };
    const view = getViewObj();
    const layers = view.frames[view.primary_dir][fn] || [];
    const hit = layers.find((l) => l.module === activeRel);
    return hit ? { dx: hit.dx || 0, dy: hit.dy || 0 } : { dx: 0, dy: 0 };
  }

  function updateOffsetBadge() {
    if (isBustMode() || isFurnOrPetMode()) { offsetBadge.textContent = ""; return; }
    const fn = getCurrentPreviewFrame();
    const o = getActiveOffset(fn);
    offsetBadge.textContent = fn + ": dx=" + o.dx + ", dy=" + o.dy;
  }

  function getCurrentPreviewFrame() {
    if (playMode === "idle") return "f0";
    if (playMode === "manual") return manualFrame;
    const view = getViewObj();
    const seq = (view && view.animations.walk) || ["f1", "f2", "f3", "f2"];
    return seq[walkIdx % seq.length];
  }

  function composeFrameToImageData(direction, fn, includeShadow) {
    const view = getViewObj();
    const layers = view.frames[direction][fn] || [];
    const img = compCtx.createImageData(40, 72);
    const data = img.data;
    const applyLut = view.has_recolor && useNpcColors && view.recolor_luts;

    for (const entry of layers) {
      const rel = entry.module;
      const isSh = rel.includes("shadow");
      if (isSh && !includeShadow) continue;
      const arr = currModules.get(rel);
      if (!arr) continue;
      const dx = entry.dx || 0;
      const dy = entry.dy || 0;
      const flip = Boolean(entry.flip_x);
      const alpha = isSh ? (entry.alpha || 120) : 255;
      const lut = (applyLut && !isSh) ? view.recolor_luts[rel] : null;
      for (let sy = 0; sy < 72; sy++) {
        const ty = sy + dy;
        if (ty < 0 || ty >= 72) continue;
        for (let sx = 0; sx < 40; sx++) {
          let idx = arr[sy * 40 + sx];
          if (idx === 0) continue;
          const tx = (flip ? (39 - sx) : sx) + dx;
          if (tx < 0 || tx >= 40) continue;
          if (lut && idx < lut.length) idx = lut[idx];
          const rgb = PAL_RGB[idx];
          const o = (ty * 40 + tx) * 4;
          if (alpha === 255) {
            data[o] = rgb[0]; data[o + 1] = rgb[1]; data[o + 2] = rgb[2]; data[o + 3] = 255;
          } else {
            const sa = alpha / 255;
            const da = data[o + 3] / 255;
            const oa = sa + da * (1 - sa);
            if (oa > 0) {
              data[o] = Math.round((rgb[0] * sa + data[o] * da * (1 - sa)) / oa);
              data[o + 1] = Math.round((rgb[1] * sa + data[o + 1] * da * (1 - sa)) / oa);
              data[o + 2] = Math.round((rgb[2] * sa + data[o + 2] * da * (1 - sa)) / oa);
              data[o + 3] = Math.round(oa * 255);
            }
          }
        }
      }
    }
    return img;
  }

  function drawPreviewCanvas(canvas, imgData, scale) {
    const ctx = canvas.getContext("2d");
    const cw = canvas.width, ch = canvas.height;
    ctx.imageSmoothingEnabled = false;
    if (bgMode === "light") ctx.fillStyle = "#e8e3d5";
    else ctx.fillStyle = "#1d2432";
    ctx.fillRect(0, 0, cw, ch);
    if (bgMode === "iso") {
      const cx = 20 * scale, cy = 68 * scale;
      const hw = 18 * scale, hh = 8 * scale;
      ctx.beginPath();
      ctx.moveTo(cx, cy - hh); ctx.lineTo(cx + hw, cy);
      ctx.lineTo(cx, cy + hh); ctx.lineTo(cx - hw, cy);
      ctx.closePath();
      ctx.fillStyle = "#5b7364"; ctx.fill();
      ctx.strokeStyle = "#88ab94"; ctx.lineWidth = Math.max(1, scale * 0.4); ctx.stroke();
    }
    compCtx.putImageData(imgData, 0, 0);
    ctx.drawImage(compCanvas, 0, 0, 40, 72, 0, 0, 40 * scale, 72 * scale);
  }

  function drawIsoFootprint(ctx, cx, cy, tw, td, scale, strokeCol, fillCol, dashed) {
    // Vectores de losa 64x32: eje +X=(+32,+16), eje +Y=(-32,+16)
    const uX = 32 * scale, uY = 16 * scale;
    const vX = -32 * scale, vY = 16 * scale;
    const hx = tw / 2, hy = td / 2;
    const pts = [
      [cx - hx * uX - hy * vX, cy - hx * uY - hy * vY],
      [cx + hx * uX - hy * vX, cy + hx * uY - hy * vY],
      [cx + hx * uX + hy * vX, cy + hx * uY + hy * vY],
      [cx - hx * uX + hy * vX, cy - hx * uY + hy * vY],
    ];
    ctx.save();
    if (dashed) ctx.setLineDash([4, 3]);
    ctx.beginPath();
    ctx.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i < 4; i++) ctx.lineTo(pts[i][0], pts[i][1]);
    ctx.closePath();
    if (fillCol) { ctx.fillStyle = fillCol; ctx.fill(); }
    if (strokeCol) { ctx.strokeStyle = strokeCol; ctx.lineWidth = Math.max(1, scale * 0.45); ctx.stroke(); }
    ctx.restore();
  }

  function composeRefBaseIdle(baseId) {
    const baseRec = ((CATALOG.base_recipes || {})[baseId] || {}).se_sw;
    if (!baseRec) return null;
    const layers = ((baseRec.frames || {}).SE || {}).f0 || [];
    const c = document.createElement("canvas"); c.width = 40; c.height = 72;
    const ctx = c.getContext("2d");
    const img = ctx.createImageData(40, 72);
    const data = img.data;
    for (const entry of layers) {
      const rel = entry.module;
      const isSh = rel.includes("shadow");
      const arr = currModules.get(rel);
      if (!arr) continue;
      const dx = entry.dx || 0, dy = entry.dy || 0;
      const flip = Boolean(entry.flip_x);
      const alpha = isSh ? (entry.alpha || 120) : 255;
      for (let sy = 0; sy < 72; sy++) {
        const ty = sy + dy; if (ty < 0 || ty >= 72) continue;
        for (let sx = 0; sx < 40; sx++) {
          const idx = arr[sy * 40 + sx]; if (idx === 0) continue;
          const tx = (flip ? (39 - sx) : sx) + dx; if (tx < 0 || tx >= 40) continue;
          const rgb = PAL_RGB[idx]; const o = (ty * 40 + tx) * 4;
          if (alpha === 255) {
            data[o] = rgb[0]; data[o + 1] = rgb[1]; data[o + 2] = rgb[2]; data[o + 3] = 255;
          } else {
            const sa = alpha / 255, da = data[o + 3] / 255, oa = sa + da * (1 - sa);
            if (oa > 0) {
              data[o] = Math.round((rgb[0] * sa + data[o] * da * (1 - sa)) / oa);
              data[o + 1] = Math.round((rgb[1] * sa + data[o + 1] * da * (1 - sa)) / oa);
              data[o + 2] = Math.round((rgb[2] * sa + data[o + 2] * da * (1 - sa)) / oa);
              data[o + 3] = Math.round(oa * 255);
            }
          }
        }
      }
    }
    ctx.putImageData(img, 0, 0);
    return c;
  }

  function renderPreviews() {
    if (isFurnOrPetMode()) {
      const isPet = isPetMode();
      const petFrames = isPet ? getPetFrames(getChar()) : [];
      const hasPetAnim = isPet && petFrames.length > 1;
      petAnimControls.classList.toggle("hidden", !hasPetAnim);

      let it = getActiveFurnItem();
      let arr = activeArr();
      let activeFrameLabel = "";
      if (hasPetAnim && petAnimPlaying) {
        const pf = petFrames[petAnimIdx % petFrames.length];
        if (pf && currFurniture.has(pf.id)) {
          it = pf;
          arr = currFurniture.get(pf.id);
          activeFrameLabel = pf.label || pf.id;
        }
      } else if (hasPetAnim && it) {
        activeFrameLabel = it.label || it.id;
      }
      if (hasPetAnim) {
        petAnimFrameBadge.textContent = activeFrameLabel + (petAnimPlaying ? " ▶" : " ⏸");
      }

      const ctx2 = prevFurn2x.getContext("2d");
      const pw = prevFurn2x.width, ph = prevFurn2x.height;
      ctx2.imageSmoothingEnabled = false;
      ctx2.fillStyle = bgMode === "light" ? "#e8e3d5" : "#1d2432";
      ctx2.fillRect(0, 0, pw, ph);
      if (!it || !arr) return;

      const tmp = document.createElement("canvas"); tmp.width = it.w; tmp.height = it.h;
      const tctx = tmp.getContext("2d");
      const img = tctx.createImageData(it.w, it.h);
      for (let i = 0; i < it.w * it.h; i++) {
        const idx = arr[i]; if (idx === 0) continue;
        const rgb = PAL_RGB[idx]; const o = i * 4;
        img.data[o] = rgb[0]; img.data[o + 1] = rgb[1]; img.data[o + 2] = rgb[2]; img.data[o + 3] = 255;
      }
      tctx.putImageData(img, 0, 0);

      const [ax, ay] = getFurnAnchor(it.id);
      const sc = 2;
      const tw = it.tiles[0] || 1, td = it.tiles[1] || 1;

      const drawFurnSprite2x = (ox, oy, flipX) => {
        if (bgMode === "iso") {
          drawIsoFootprint(ctx2, ox, oy, tw, td, sc, "#88ab94", "#496354", false);
          if (tw > 1 || td > 1) drawIsoFootprint(ctx2, ox, oy, 1, 1, sc, "rgba(180,235,205,0.55)", null, true);
        }
        if (furnShowShadow && it.floor_shadow) {
          const [rx, ry, dx, dy] = it.floor_shadow;
          ctx2.save();
          ctx2.fillStyle = "rgba(16,18,28,0.47)";
          ctx2.beginPath();
          ctx2.ellipse(ox + (flipX ? -dx : dx) * sc, oy + dy * sc, rx * sc, ry * sc, 0, 0, Math.PI * 2);
          ctx2.fill();
          ctx2.restore();
        }
        if (flipX) {
          const fax = it.w - 1 - ax;
          ctx2.save();
          ctx2.translate(ox - fax * sc + it.w * sc, oy - ay * sc);
          ctx2.scale(-1, 1);
          ctx2.drawImage(tmp, 0, 0, it.w, it.h, 0, 0, it.w * sc, it.h * sc);
          ctx2.restore();
        } else {
          ctx2.drawImage(tmp, 0, 0, it.w, it.h, ox - ax * sc, oy - ay * sc, it.w * sc, it.h * sc);
        }
      };

      const ox = Math.round(pw / 2);
      const oy = Math.min(ph - Math.max(16, (it.h - ay) * sc + 8), Math.max(ay * sc + 8, 178));

      if (hasPetAnim && petAnimDir === "BOTH") {
        const oyDual = Math.min(ph - 30, Math.max(ay * sc + 10, 152));
        drawFurnSprite2x(Math.round(pw * 0.28), oyDual, false);
        drawFurnSprite2x(Math.round(pw * 0.72), oyDual, true);
        ctx2.fillStyle = bgMode === "light" ? "#2c3444" : "#9db1c9";
        ctx2.font = "bold 10px ui-monospace, monospace";
        ctx2.textAlign = "center";
        ctx2.fillText("SE", Math.round(pw * 0.28), oyDual + 30);
        ctx2.fillText("SW", Math.round(pw * 0.72), oyDual + 30);
        ctx2.textAlign = "start";
      } else {
        drawFurnSprite2x(ox, oy, hasPetAnim && petAnimDir === "SW");
      }

      if (furnRefChar !== "none" && !(hasPetAnim && petAnimDir === "BOTH")) {
        const rc = composeRefBaseIdle(furnRefChar);
        if (rc) {
          const rcx = Math.min(pw - 36, ox + Math.round(Math.max(46, (it.w - ax) * sc * 0.72 + 12)));
          const rcy = Math.min(ph - 10, oy + 14);
          if (bgMode === "iso") drawIsoFootprint(ctx2, rcx, rcy, 1, 1, sc * 0.7, "rgba(54,197,244,0.65)", "rgba(54,197,244,0.12)", true);
          ctx2.drawImage(rc, 0, 0, 40, 72, rcx - 20 * sc, rcy - 68 * sc, 40 * sc, 72 * sc);
        }
      }
      capFurnMain.textContent = hasPetAnim
        ? ("Animación 2x (" + activeFrameLabel + " · ancla " + ax + "," + ay + ")")
        : ("Vista isométrica 2x (" + tw + "×" + td + " tiles · ancla " + ax + "," + ay + ")");

      if (prevFurn1x.width !== it.w || prevFurn1x.height !== it.h) {
        prevFurn1x.width = it.w; prevFurn1x.height = it.h;
      }
      const ctx1 = prevFurn1x.getContext("2d");
      ctx1.imageSmoothingEnabled = false;
      ctx1.fillStyle = bgMode === "light" ? "#e8e3d5" : "#1d2432";
      ctx1.fillRect(0, 0, it.w, it.h);
      if (furnShowShadow && it.floor_shadow) {
        const [rx, ry, dx, dy] = it.floor_shadow;
        ctx1.save();
        ctx1.fillStyle = "rgba(16,18,28,0.47)";
        ctx1.beginPath();
        ctx1.ellipse(ax + dx, ay + dy, rx, ry, 0, 0, Math.PI * 2);
        ctx1.fill();
        ctx1.restore();
      }
      if (hasPetAnim && petAnimDir === "SW") {
        ctx1.save();
        ctx1.translate(it.w, 0);
        ctx1.scale(-1, 1);
        ctx1.drawImage(tmp, 0, 0);
        ctx1.restore();
      } else {
        ctx1.drawImage(tmp, 0, 0);
      }
      capFurn1x.textContent = "Escala real 1x (" + it.w + "×" + it.h + " px)";
      return;
    }
    if (isBustMode()) {
      const arr = activeArr();
      if (!arr) return;
      const tmp = document.createElement("canvas"); tmp.width = 96; tmp.height = 112;
      const tctx = tmp.getContext("2d");
      const img = tctx.createImageData(96, 112);
      for (let i = 0; i < 96 * 112; i++) {
        const idx = arr[i]; if (idx === 0) continue;
        const rgb = PAL_RGB[idx]; const o = i * 4;
        img.data[o] = rgb[0]; img.data[o + 1] = rgb[1]; img.data[o + 2] = rgb[2]; img.data[o + 3] = 255;
      }
      tctx.putImageData(img, 0, 0);

      for (const [cv, sc] of [[prevBust2x, 2], [prevBust1x, 1]]) {
        const ctx = cv.getContext("2d");
        ctx.imageSmoothingEnabled = false;
        ctx.fillStyle = bgMode === "light" ? "#e8e3d5" : "#222938";
        ctx.fillRect(0, 0, cv.width, cv.height);
        ctx.drawImage(tmp, 0, 0, 96, 112, 0, 0, 96 * sc, 112 * sc);
      }

      const [cx, cy, cw, ch] = getActiveCrop();
      for (const [cv, sc] of [[prevPortrait1x, 1], [prevPortrait2x, 2]]) {
        if (cv.width !== cw * sc || cv.height !== ch * sc) {
          cv.width = cw * sc;
          cv.height = ch * sc;
        }
        const ctx = cv.getContext("2d");
        ctx.imageSmoothingEnabled = false;
        ctx.fillStyle = "#2e3e54"; ctx.fillRect(0, 0, cv.width, cv.height);
        ctx.fillStyle = "#3a4e6a"; ctx.fillRect(0, 0, cv.width, Math.round((ch / 3 + 2) * sc));
        ctx.drawImage(tmp, cx, cy, cw, ch, 0, 0, cw * sc, ch * sc);
      }
      return;
    }

    const view = getViewObj();
    const fn = getCurrentPreviewFrame();
    prevFrameLabel.textContent = fn;
    drawPreviewCanvas(prevPrimary, composeFrameToImageData(view.primary_dir, fn, showShadow), 4);
    drawPreviewCanvas(prevMirror, composeFrameToImageData(view.mirror_dir, fn, showShadow), 4);
    for (const f of ["f0", "f1", "f2", "f3"]) {
      const c = stripCanvases[f];
      if (!c) continue;
      const ctx = c.getContext("2d");
      ctx.clearRect(0, 0, 40, 72);
      ctx.fillStyle = "#1d2432"; ctx.fillRect(0, 0, 40, 72);
      compCtx.putImageData(composeFrameToImageData(view.primary_dir, f, false), 0, 0);
      ctx.drawImage(compCanvas, 0, 0);
      stripItems[f].classList.toggle("active", f === fn);
    }
    updateOffsetBadge();
  }

  function drawIndexedOverlay(pixels, ow, oh, z, alpha, gray, flipX, lut) {
    editorCtx.save();
    editorCtx.globalAlpha = alpha;
    for (let y = 0; y < oh && y < H; y++) {
      for (let x = 0; x < ow && x < W; x++) {
        const sx = flipX ? (ow - 1 - x) : x;
        let idx = pixels[y * ow + sx];
        if (idx === 0) continue;
        if (lut && idx < lut.length) idx = lut[idx];
        editorCtx.fillStyle = gray ? PAL_GRAY[idx] : PALETTE[idx - 1];
        editorCtx.fillRect(x * z, y * z, z, z);
      }
    }
    editorCtx.restore();
  }

  function drawCalca(z) {
    if (calcaKey === "none" || calcaOpacity <= 0) return;
    if (calcaKey === "custom" && customCalcaRgba && customCalcaSize) {
      const [cw, ch] = customCalcaSize;
      editorCtx.save();
      editorCtx.globalAlpha = calcaOpacity;
      for (let y = 0; y < ch && y < H; y++) {
        for (let x = 0; x < cw && x < W; x++) {
          const sx = calcaFlipX ? (cw - 1 - x) : x;
          const o = (y * cw + sx) * 4;
          const a = customCalcaRgba[o + 3];
          if (a === 0) continue;
          const r = customCalcaRgba[o], g = customCalcaRgba[o + 1], b = customCalcaRgba[o + 2];
          if (calcaGray) {
            const l = Math.round(0.299 * r + 0.587 * g + 0.114 * b);
            editorCtx.fillStyle = "rgb(" + l + "," + l + "," + l + ")";
          } else {
            editorCtx.fillStyle = "rgb(" + r + "," + g + "," + b + ")";
          }
          editorCtx.fillRect(x * z, y * z, z, z);
        }
      }
      editorCtx.restore();
      return;
    }
    if (calcaKey.startsWith("furn:")) {
      const fid = calcaKey.slice(5);
      const fit = getFurnItem(fid);
      const arr = currFurniture.get(fid);
      if (fit && arr) drawIndexedOverlay(arr, fit.w, fit.h, z, calcaOpacity, calcaGray, calcaFlipX);
    } else if (calcaKey.startsWith("bust:")) {
      const arr = currBusts.get(calcaKey.slice(5));
      if (arr) drawIndexedOverlay(arr, 96, 112, z, calcaOpacity, calcaGray, calcaFlipX);
    } else if (calcaKey.startsWith("ref:")) {
      const arr = refFrameMap.get(calcaKey.slice(4));
      if (arr) drawIndexedOverlay(arr, 40, 72, z, calcaOpacity, calcaGray, calcaFlipX);
    } else if (calcaKey.startsWith("mod:")) {
      const modRel = calcaKey.slice(4);
      const arr = currModules.get(modRel);
      const view = getViewObj();
      const modLut = (!calcaGray && view && view.has_recolor && useNpcColors && view.recolor_luts) ? view.recolor_luts[modRel] : null;
      if (arr) drawIndexedOverlay(arr, 40, 72, z, calcaOpacity, calcaGray, calcaFlipX, modLut);
    }
  }

  function renderEditor() {
    const z = getZoom();
    if (editorCanvas.width !== W * z || editorCanvas.height !== H * z) {
      editorCanvas.width = W * z;
      editorCanvas.height = H * z;
    }
    editorCtx.clearRect(0, 0, editorCanvas.width, editorCanvas.height);

    // 1. Calca debajo
    if (!calcaOnTop) drawCalca(z);

    // 2. Fantasma de capas inferiores (solo sprite)
    if (!isBustMode() && !isFurnOrPetMode() && ghostFrame !== "none" && ghostOpacity > 0) {
      const view = getViewObj();
      const layers = view.frames[view.primary_dir][ghostFrame] || [];
      const activeIdx = layers.findIndex((l) => l.module === activeRel);
      const actOff = getActiveOffset(ghostFrame);
      editorCtx.save();
      editorCtx.globalAlpha = ghostOpacity;
      layers.forEach((entry, li) => {
        if (li === activeIdx) return;
        if (!showUpperLayers && activeIdx !== -1 && li > activeIdx) return;
        const arr = currModules.get(entry.module);
        if (!arr) return;
        const dx = (entry.dx || 0) - actOff.dx;
        const dy = (entry.dy || 0) - actOff.dy;
        const isSh = entry.module.includes("shadow");
        const lut = (view.has_recolor && useNpcColors && view.recolor_luts && !isSh) ? view.recolor_luts[entry.module] : null;
        for (let y = 0; y < 72; y++) {
          const ty = y + dy; if (ty < 0 || ty >= 72) continue;
          for (let x = 0; x < 40; x++) {
            let idx = arr[y * 40 + x]; if (idx === 0) continue;
            const tx = x + dx; if (tx < 0 || tx >= 40) continue;
            if (lut && idx < lut.length) idx = lut[idx];
            editorCtx.fillStyle = isSh ? "#10121c" : PALETTE[idx - 1];
            editorCtx.fillRect(tx * z, ty * z, z, z);
          }
        }
      });
      editorCtx.restore();
    }

    // 3. Asset activo (base si hay seleccion flotante)
    const activeLut = getActiveLut();
    const drawArr = selFloat ? selFloat.base : activeArr();
    if (drawArr) {
      for (let y = 0; y < H; y++) {
        for (let x = 0; x < W; x++) {
          const idx = drawArr[y * W + x];
          if (idx === 0) continue;
          const dispIdx = (activeLut && idx < activeLut.length) ? activeLut[idx] : idx;
          editorCtx.fillStyle = PALETTE[dispIdx - 1];
          editorCtx.fillRect(x * z, y * z, z, z);
        }
      }
    }

    // 4. Seleccion flotante
    if (selFloat) {
      for (let y = 0; y < selFloat.h; y++) {
        for (let x = 0; x < selFloat.w; x++) {
          const idx = selFloat.pixels[y * selFloat.w + x];
          if (idx === 0) continue;
          const tx = selFloat.x + x, ty = selFloat.y + y;
          if (tx < 0 || tx >= W || ty < 0 || ty >= H) continue;
          const dispIdx = (activeLut && idx < activeLut.length) ? activeLut[idx] : idx;
          editorCtx.fillStyle = PALETTE[dispIdx - 1];
          editorCtx.fillRect(tx * z, ty * z, z, z);
        }
      }
    }

    // 5. Calca encima
    if (calcaOnTop) drawCalca(z);

    // 5b. Vista previa de linea / figura geometrica en arrastre
    if (shapeDrag) {
      const mask = new Uint8Array(W * H);
      rasterizeShape(mask, shapeDrag.x0, shapeDrag.y0, shapeDrag.x1, shapeDrag.y1, shapeDrag.tool, 1, toolSize);
      const isErasing = shapeDrag.color === 0;
      const dispPrev = (!isErasing && activeLut && shapeDrag.color < activeLut.length) ? activeLut[shapeDrag.color] : shapeDrag.color;
      editorCtx.save();
      editorCtx.fillStyle = isErasing ? "rgba(236,39,63,0.52)" : PALETTE[dispPrev - 1];
      editorCtx.globalAlpha = isErasing ? 1.0 : 0.92;
      for (let y = 0; y < H; y++) {
        const row = y * W;
        for (let x = 0; x < W; x++) {
          if (mask[row + x]) editorCtx.fillRect(x * z, y * z, z, z);
        }
      }
      if (isErasing && z >= 4) {
        editorCtx.strokeStyle = "rgba(255,200,208,0.85)";
        editorCtx.lineWidth = 1;
        for (let y = 0; y < H; y++) {
          const row = y * W;
          for (let x = 0; x < W; x++) {
            if (mask[row + x]) editorCtx.strokeRect(x * z + 0.5, y * z + 0.5, z - 1, z - 1);
          }
        }
      }
      editorCtx.restore();
    }

    // 6. Cuadricula
    if (showGrid && z >= 4) {
      editorCtx.strokeStyle = "rgba(255,255,255,0.08)";
      editorCtx.lineWidth = 1;
      editorCtx.beginPath();
      for (let x = 0; x <= W; x++) { editorCtx.moveTo(x * z + 0.5, 0); editorCtx.lineTo(x * z + 0.5, H * z); }
      for (let y = 0; y <= H; y++) { editorCtx.moveTo(0, y * z + 0.5); editorCtx.lineTo(W * z, y * z + 0.5); }
      editorCtx.stroke();
    }

    // 7. Guia: Anclaje (20,68), Marco retrato, o Losa iso + ancla mueble
    if (showGuide || (isBustMode() && activeTool === "crop")) {
      editorCtx.save();
      if (isFurnOrPetMode()) {
        const it = getActiveFurnItem();
        if (it) {
          const [fx, fy] = getFurnAnchor(it.id);
          const tw = it.tiles[0] || 1, td = it.tiles[1] || 1;
          const ax = fx * z, ay = fy * z;
          if (tw > 1 || td > 1) {
            drawIsoFootprint(editorCtx, ax, ay, tw, td, z, "rgba(90,181,82,0.85)", "rgba(90,181,82,0.08)", true);
          }
          drawIsoFootprint(editorCtx, ax, ay, 1, 1, z, "rgba(54,197,244,0.85)", "rgba(54,197,244,0.06)", true);
          editorCtx.strokeStyle = "rgba(255,80,120,0.92)";
          editorCtx.lineWidth = 1.8;
          editorCtx.beginPath();
          editorCtx.moveTo(ax - 9, ay); editorCtx.lineTo(ax + 9, ay);
          editorCtx.moveTo(ax, ay - 9); editorCtx.lineTo(ax, ay + 9);
          editorCtx.stroke();
        }
      } else if (isBustMode()) {
        const [cx, cy, cw, ch] = getActiveCrop();
        const isCropActive = activeTool === "crop";
        editorCtx.strokeStyle = isCropActive ? "#5ce1ff" : "rgba(54,197,244,0.9)";
        editorCtx.lineWidth = isCropActive ? 2.5 : 2;
        editorCtx.setLineDash(isCropActive ? [6, 3] : [5, 4]);
        editorCtx.strokeRect(cx * z + 1, cy * z + 1, cw * z - 2, ch * z - 2);
        if (isCropActive) {
          editorCtx.setLineDash([]);
          editorCtx.fillStyle = "#5ce1ff";
          const hs = 6;
          for (const [hx, hy] of [[cx * z, cy * z], [(cx + cw) * z - hs, cy * z], [cx * z, (cy + ch) * z - hs], [(cx + cw) * z - hs, (cy + ch) * z - hs]]) {
            editorCtx.fillRect(hx, hy, hs, hs);
          }
        }
      } else {
        const ax = 20 * z + z * 0.5, ay = 68 * z + z * 0.5;
        editorCtx.strokeStyle = "rgba(255,80,120,0.85)";
        editorCtx.lineWidth = 1.5;
        editorCtx.beginPath();
        editorCtx.moveTo(ax - 8, ay); editorCtx.lineTo(ax + 8, ay);
        editorCtx.moveTo(ax, ay - 8); editorCtx.lineTo(ax, ay + 8);
        editorCtx.stroke();
      }
      editorCtx.restore();
    }

    // 8. Recuadro de seleccion
    const box = selFloat || selRect;
    if (box) {
      editorCtx.save();
      editorCtx.strokeStyle = "#36c5f4";
      editorCtx.lineWidth = 2;
      editorCtx.setLineDash([4, 3]);
      editorCtx.strokeRect(box.x * z + 1, box.y * z + 1, box.w * z - 2, box.h * z - 2);
      editorCtx.restore();
    }

    // 9. Hover
    if (!shapeDrag && hoverPt && hoverPt.x >= 0 && hoverPt.x < W && hoverPt.y >= 0 && hoverPt.y < H && activeTool !== "select") {
      if (activeTool === "eraser" || activeTool === "brush" || isShapeTool(activeTool)) {
        const erasingHover = activeTool === "eraser" || (isShapeTool(activeTool) && shapeEraseMode);
        const half = Math.floor((toolSize - 1) / 2);
        const x0 = Math.max(0, hoverPt.x - half);
        const y0 = Math.max(0, hoverPt.y - half);
        const x1 = Math.min(W, hoverPt.x - half + toolSize);
        const y1 = Math.min(H, hoverPt.y - half + toolSize);
        const bw = (x1 - x0) * z;
        const bh = (y1 - y0) * z;
        if (erasingHover) {
          editorCtx.fillStyle = "rgba(236, 39, 63, 0.16)";
          editorCtx.fillRect(x0 * z, y0 * z, bw, bh);
          editorCtx.strokeStyle = "rgba(255, 120, 136, 0.9)";
        } else {
          if (toolSize > 1) {
            editorCtx.fillStyle = "rgba(255, 255, 255, 0.12)";
            editorCtx.fillRect(x0 * z, y0 * z, bw, bh);
          }
          editorCtx.strokeStyle = "rgba(255, 255, 255, 0.85)";
        }
        editorCtx.lineWidth = 1.5;
        editorCtx.strokeRect(x0 * z + 0.5, y0 * z + 0.5, bw - 1, bh - 1);
      } else {
        editorCtx.strokeStyle = "rgba(255,255,255,0.8)";
        editorCtx.lineWidth = 1.5;
        editorCtx.strokeRect(hoverPt.x * z + 0.5, hoverPt.y * z + 0.5, z - 1, z - 1);
      }
    }
  }

  function refreshAfterChange() {
    drawThumb(activeRel);
    updateDirtyUI();
    updatePaletteUI();
    stOpaque.textContent = String(countOpaque(activeArr()));
    renderEditor();
    renderPreviews();
  }

  // Drawing primitives
  function eventToPx(e) {
    const rect = editorCanvas.getBoundingClientRect();
    const z = getZoom();
    return {
      x: Math.floor((e.clientX - rect.left) / z),
      y: Math.floor((e.clientY - rect.top) / z),
    };
  }

  function stampAt(arr, cx, cy, colorIdx, size) {
    const s = Math.max(1, size | 0);
    const half = Math.floor((s - 1) / 2);
    for (let dy = 0; dy < s; dy++) {
      const py = cy - half + dy;
      if (py < 0 || py >= H) continue;
      const row = py * W;
      for (let dx = 0; dx < s; dx++) {
        const px = cx - half + dx;
        if (px < 0 || px >= W) continue;
        arr[row + px] = colorIdx;
      }
    }
  }

  function drawLine(arr, x0, y0, x1, y1, colorIdx, size = 1) {
    let dx = Math.abs(x1 - x0), sx = x0 < x1 ? 1 : -1;
    let dy = -Math.abs(y1 - y0), sy = y0 < y1 ? 1 : -1;
    let err = dx + dy;
    while (true) {
      stampAt(arr, x0, y0, colorIdx, size);
      if (x0 === x1 && y0 === y1) break;
      const e2 = 2 * err;
      if (e2 >= dy) { err += dy; x0 += sx; }
      if (e2 <= dx) { err += dx; y0 += sy; }
    }
  }

  function isShapeTool(t) { return SHAPE_TOOLS.includes(t); }

  function snapShapeEnd(x0, y0, x1, y1, tool) {
    const dx = x1 - x0;
    const dy = y1 - y0;
    if (tool === "line") {
      // Snap a 0°, 90°, 45° y pendiente isometrica 2:1 (ideal para Slacker U)
      const candidates = [
        [1, 0], [0, 1], [1, 1], [1, -1], [2, 1], [2, -1],
      ];
      let best = [x1, y1], bestDist = Infinity;
      for (const [ux, uy] of candidates) {
        const len2 = ux * ux + uy * uy;
        const t = (dx * ux + dy * uy) / len2;
        let px, py;
        if (Math.abs(ux) === 2 && Math.abs(uy) === 1) {
          // Paso isometrico 2:1 entero exacto
          const k = Math.round(t);
          px = x0 + k * ux;
          py = y0 + k * uy;
        } else {
          px = x0 + Math.round(t * ux);
          py = y0 + Math.round(t * uy);
        }
        const d2 = (px - x1) * (px - x1) + (py - y1) * (py - y1);
        if (d2 < bestDist) { bestDist = d2; best = [px, py]; }
      }
      return { x: best[0], y: best[1] };
    }
    const side = Math.max(Math.abs(dx), Math.abs(dy));
    return {
      x: x0 + (dx < 0 ? -side : side),
      y: y0 + (dy < 0 ? -side : side),
    };
  }

  function rasterizeShape(arr, x0, y0, x1, y1, tool, colorIdx, size) {
    if (tool === "line") {
      drawLine(arr, x0, y0, x1, y1, colorIdx, size);
      return;
    }
    const lx = Math.min(x0, x1), rx = Math.max(x0, x1);
    const ty = Math.min(y0, y1), by = Math.max(y0, y1);
    if (tool === "rect") {
      drawLine(arr, lx, ty, rx, ty, colorIdx, size);
      drawLine(arr, rx, ty, rx, by, colorIdx, size);
      drawLine(arr, rx, by, lx, by, colorIdx, size);
      drawLine(arr, lx, by, lx, ty, colorIdx, size);
      return;
    }
    if (tool === "rectFill") {
      const y0c = Math.max(0, ty), y1c = Math.min(H - 1, by);
      const x0c = Math.max(0, lx), x1c = Math.min(W - 1, rx);
      for (let y = y0c; y <= y1c; y++) {
        const row = y * W;
        for (let x = x0c; x <= x1c; x++) arr[row + x] = colorIdx;
      }
      return;
    }
    const cx = (lx + rx) / 2;
    const cy = (ty + by) / 2;
    const erx = (rx - lx) / 2;
    const ery = (by - ty) / 2;
    if (tool === "ellipseFill") {
      const y0c = Math.max(0, ty), y1c = Math.min(H - 1, by);
      const x0c = Math.max(0, lx), x1c = Math.min(W - 1, rx);
      for (let y = y0c; y <= y1c; y++) {
        const ny = ery > 0 ? (y - cy) / (ery + 0.35) : 0;
        const row = y * W;
        for (let x = x0c; x <= x1c; x++) {
          const nx = erx > 0 ? (x - cx) / (erx + 0.35) : 0;
          if (nx * nx + ny * ny <= 1.0) arr[row + x] = colorIdx;
        }
      }
      return;
    }
    if (tool === "ellipse") {
      if (erx < 0.5 || ery < 0.5) {
        drawLine(arr, lx, ty, rx, by, colorIdx, size);
        return;
      }
      const steps = Math.max(24, Math.ceil(2 * Math.PI * Math.max(erx, ery) * 1.5));
      let px = Math.round(cx + erx);
      let py = Math.round(cy);
      for (let i = 1; i <= steps; i++) {
        const a = (i / steps) * Math.PI * 2;
        const nx = Math.round(cx + erx * Math.cos(a));
        const ny = Math.round(cy + ery * Math.sin(a));
        drawLine(arr, px, py, nx, ny, colorIdx, size);
        px = nx; py = ny;
      }
    }
  }

  function floodFill(arr, sx, sy, newColor) {
    if (sx < 0 || sx >= W || sy < 0 || sy >= H) return false;
    const target = arr[sy * W + sx];
    if (target === newColor) return false;
    const stack = [[sx, sy]];
    while (stack.length) {
      const [x, y] = stack.pop();
      if (x < 0 || x >= W || y < 0 || y >= H) continue;
      if (arr[y * W + x] !== target) continue;
      arr[y * W + x] = newColor;
      stack.push([x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]);
    }
    return true;
  }

  function shiftAsset(dx, dy) {
    commitSelection(true);
    const arr = activeArr();
    const before = new Uint8Array(arr);
    const next = new Uint8Array(W * H);
    for (let y = 0; y < H; y++) {
      for (let x = 0; x < W; x++) {
        const nx = x + dx, ny = y + dy;
        if (nx >= 0 && nx < W && ny >= 0 && ny < H) next[ny * W + nx] = arr[y * W + x];
      }
    }
    arr.set(next);
    pushHistory(activeKind(), activeRel, before, arr);
    refreshAfterChange();
  }

  // Selection helpers
  function ptInBox(pt, box) {
    return box && pt.x >= box.x && pt.x < box.x + box.w && pt.y >= box.y && pt.y < box.y + box.h;
  }
  function liftSelection() {
    if (selFloat || !selRect) return;
    const arr = activeArr();
    const before = new Uint8Array(arr);
    const base = new Uint8Array(arr);
    const pix = new Uint8Array(selRect.w * selRect.h);
    for (let y = 0; y < selRect.h; y++) {
      for (let x = 0; x < selRect.w; x++) {
        const sx = selRect.x + x, sy = selRect.y + y;
        pix[y * selRect.w + x] = arr[sy * W + sx];
        base[sy * W + sx] = 0;
      }
    }
    selFloat = { x: selRect.x, y: selRect.y, w: selRect.w, h: selRect.h, pixels: pix, base, before };
    selRect = null;
  }
  function commitSelection(silent) {
    if (!selFloat) { selRect = null; return; }
    const merged = new Uint8Array(selFloat.base);
    for (let y = 0; y < selFloat.h; y++) {
      for (let x = 0; x < selFloat.w; x++) {
        const idx = selFloat.pixels[y * selFloat.w + x];
        if (idx === 0) continue;
        const tx = selFloat.x + x, ty = selFloat.y + y;
        if (tx >= 0 && tx < W && ty >= 0 && ty < H) merged[ty * W + tx] = idx;
      }
    }
    const arr = activeArr();
    arr.set(merged);
    pushHistory(activeKind(), activeRel, selFloat.before, arr);
    selFloat = null; selRect = null; selMode = "none";
    refreshAfterChange();
    if (!silent) toast("Selección asentada.");
  }
  function cancelSelection() {
    if (selFloat) activeArr().set(selFloat.before);
    selFloat = null; selRect = null; selMode = "none";
    renderEditor();
  }
  function moveSelection(dx, dy) {
    if (!selFloat && selRect) liftSelection();
    if (!selFloat) return;
    selFloat.x += dx; selFloat.y += dy;
    renderEditor();
  }
  function deleteSelection() {
    if (!selFloat && selRect) liftSelection();
    if (!selFloat) return;
    const arr = activeArr();
    arr.set(selFloat.base);
    pushHistory(activeKind(), activeRel, selFloat.before, arr);
    selFloat = null; selRect = null;
    refreshAfterChange();
  }
  function flipSelection(axis) {
    if (selFloat || selRect) {
      if (!selFloat) liftSelection();
      const out = new Uint8Array(selFloat.w * selFloat.h);
      for (let y = 0; y < selFloat.h; y++) {
        for (let x = 0; x < selFloat.w; x++) {
          const sx = axis === "h" ? (selFloat.w - 1 - x) : x;
          const sy = axis === "v" ? (selFloat.h - 1 - y) : y;
          out[y * selFloat.w + x] = selFloat.pixels[sy * selFloat.w + sx];
        }
      }
      selFloat.pixels = out;
      renderEditor();
      return;
    }
    const arr = activeArr();
    const before = new Uint8Array(arr);
    const out = new Uint8Array(W * H);
    for (let y = 0; y < H; y++) {
      for (let x = 0; x < W; x++) {
        const sx = axis === "h" ? (W - 1 - x) : x;
        const sy = axis === "v" ? (H - 1 - y) : y;
        out[y * W + x] = arr[sy * W + sx];
      }
    }
    arr.set(out);
    pushHistory(activeKind(), activeRel, before, arr);
    refreshAfterChange();
  }

  let cropDragging = false;
  let cropDragOffset = { dx: 0, dy: 0 };

  function setTool(t) {
    if (t !== "select") commitSelection(true);
    shapeDrag = null;
    activeTool = t;
    const map = {
      brush: "toolBrush",
      eraser: "toolEraser",
      dropper: "toolDropper",
      fill: "toolFill",
      line: "toolLine",
      rect: "toolRect",
      rectFill: "toolRectFill",
      ellipse: "toolEllipse",
      ellipseFill: "toolEllipseFill",
      select: "toolSelect",
      crop: "toolCrop",
    };
    for (const [k, id] of Object.entries(map)) {
      const el = document.getElementById(id);
      if (el) el.classList.toggle("active", k === t);
    }
    editorCanvas.style.cursor = t === "select" ? "default" : (t === "crop" ? "move" : "crosshair");
    renderEditor();
  }

  // Canvas events
  editorCanvas.addEventListener("contextmenu", (e) => e.preventDefault());
  editorCanvas.addEventListener("mousedown", (e) => {
    const pt = eventToPx(e);
    if (pt.x < 0 || pt.x >= W || pt.y < 0 || pt.y >= H) return;
    if (isBustMode() && activeTool === "crop") {
      const c = getActiveCrop();
      cropDragging = true;
      if (pt.x >= c[0] && pt.x < c[0] + c[2] && pt.y >= c[1] && pt.y < c[1] + c[3]) {
        cropDragOffset = { dx: pt.x - c[0], dy: pt.y - c[1] };
      } else {
        cropDragOffset = { dx: Math.floor(c[2] / 2), dy: Math.floor(c[3] / 2) };
        setActiveCrop(pt.x - cropDragOffset.dx, pt.y - cropDragOffset.dy, c[2]);
      }
      return;
    }
    if (e.altKey || activeTool === "dropper") {
      const picked = activeArr()[pt.y * W + pt.x];
      if (picked > 0) setActiveColor(picked);
      return;
    }
    if (activeTool === "select") {
      if (selFloat && ptInBox(pt, selFloat)) {
        selMode = "dragging"; selAnchor = { dx: pt.x - selFloat.x, dy: pt.y - selFloat.y }; return;
      }
      if (selRect && ptInBox(pt, selRect)) {
        liftSelection(); selMode = "dragging"; selAnchor = { dx: pt.x - selFloat.x, dy: pt.y - selFloat.y }; return;
      }
      commitSelection(true);
      selMode = "selecting"; selAnchor = pt; selRect = { x: pt.x, y: pt.y, w: 1, h: 1 };
      renderEditor(); return;
    }
    if (activeTool === "fill" && e.button === 0) {
      const arr = activeArr();
      const before = new Uint8Array(arr);
      if (floodFill(arr, pt.x, pt.y, activeColor)) {
        pushHistory(activeKind(), activeRel, before, arr);
        refreshAfterChange();
      }
      return;
    }
    if (isShapeTool(activeTool)) {
      const col = (e.button === 2 || shapeEraseMode) ? 0 : activeColor;
      shapeDrag = { tool: activeTool, x0: pt.x, y0: pt.y, x1: pt.x, y1: pt.y, color: col };
      renderEditor();
      return;
    }
    isDrawing = true; drawButton = e.button; lastDrawPt = pt;
    strokeBefore = new Uint8Array(activeArr());
    const col = (e.button === 2 || activeTool === "eraser") ? 0 : activeColor;
    const sz = (activeTool === "brush" || activeTool === "eraser") ? toolSize : 1;
    stampAt(activeArr(), pt.x, pt.y, col, sz);
    renderEditor(); renderPreviews();
  });

  window.addEventListener("mousemove", (e) => {
    const pt = eventToPx(e);
    if (pt.x >= 0 && pt.x < W && pt.y >= 0 && pt.y < H) {
      hoverPt = pt;
      stPos.textContent = pt.x + ", " + pt.y;
      const ci = activeArr() ? activeArr()[pt.y * W + pt.x] : 0;
      if (ci === 0) {
        stColor.textContent = "Transp.";
      } else {
        const lut = getActiveLut();
        const dispCi = (lut && ci < lut.length) ? lut[ci] : ci;
        stColor.textContent = dispCi !== ci
          ? (ci + " " + PALETTE[dispCi - 1] + " (base " + PALETTE[ci - 1] + ")")
          : (ci + " " + PALETTE[ci - 1]);
      }
    } else {
      hoverPt = null;
    }
    if (cropDragging && isBustMode()) {
      const c = getActiveCrop();
      setActiveCrop(pt.x - cropDragOffset.dx, pt.y - cropDragOffset.dy, c[2]);
      return;
    }
    if (selMode === "selecting" && selAnchor) {
      const x0 = Math.max(0, Math.min(W - 1, Math.min(selAnchor.x, pt.x)));
      const y0 = Math.max(0, Math.min(H - 1, Math.min(selAnchor.y, pt.y)));
      const x1 = Math.max(0, Math.min(W - 1, Math.max(selAnchor.x, pt.x)));
      const y1 = Math.max(0, Math.min(H - 1, Math.max(selAnchor.y, pt.y)));
      selRect = { x: x0, y: y0, w: x1 - x0 + 1, h: y1 - y0 + 1 };
      renderEditor(); return;
    }
    if (selMode === "dragging" && selFloat && selAnchor) {
      selFloat.x = pt.x - selAnchor.dx; selFloat.y = pt.y - selAnchor.dy;
      renderEditor(); return;
    }
    if (shapeDrag) {
      const endPt = e.shiftKey ? snapShapeEnd(shapeDrag.x0, shapeDrag.y0, pt.x, pt.y, shapeDrag.tool) : pt;
      shapeDrag.x1 = endPt.x;
      shapeDrag.y1 = endPt.y;
      const dw = Math.abs(shapeDrag.x1 - shapeDrag.x0) + 1;
      const dh = Math.abs(shapeDrag.y1 - shapeDrag.y0) + 1;
      stPos.textContent = dw + "×" + dh + " (" + (shapeDrag.x1 - shapeDrag.x0) + "," + (shapeDrag.y1 - shapeDrag.y0) + ")";
      renderEditor();
      return;
    }
    if (isDrawing) {
      const col = (drawButton === 2 || activeTool === "eraser") ? 0 : activeColor;
      const sz = (activeTool === "brush" || activeTool === "eraser") ? toolSize : 1;
      drawLine(activeArr(), lastDrawPt.x, lastDrawPt.y, pt.x, pt.y, col, sz);
      lastDrawPt = pt;
      renderEditor(); renderPreviews();
      return;
    }
    if (hoverPt) renderEditor();
  });

  window.addEventListener("mouseup", () => {
    if (cropDragging) { cropDragging = false; return; }
    if (shapeDrag) {
      const sd = shapeDrag;
      shapeDrag = null;
      const arr = activeArr();
      if (arr) {
        const before = new Uint8Array(arr);
        rasterizeShape(arr, sd.x0, sd.y0, sd.x1, sd.y1, sd.tool, sd.color, toolSize);
        pushHistory(activeKind(), activeRel, before, arr);
        refreshAfterChange();
      } else {
        renderEditor();
      }
      return;
    }
    if (selMode === "selecting" || selMode === "dragging") { selMode = "none"; renderEditor(); }
    if (isDrawing) {
      isDrawing = false;
      pushHistory(activeKind(), activeRel, strokeBefore, activeArr());
      strokeBefore = null;
      refreshAfterChange();
    }
  });

  // History undo/redo
  function mapForKind(kind) {
    return kind === "bust" ? currBusts : (kind === "furn" ? currFurniture : currModules);
  }
  function applyUndo() {
    commitSelection(true);
    if (!undoStack.length) return;
    const en = undoStack.pop();
    mapForKind(en.kind).set(en.rel, new Uint8Array(en.before));
    redoStack.push(en);
    updateHistoryButtons(); saveDraft();
    if (en.kind === "bust" && !isBustMode()) switchContext(activeCharId, "bust");
    if (en.kind === "furn" && !isFurnOrPetMode()) {
      if (getFurnItem(en.rel) && getFurnItem(en.rel).is_pet) switchContext(en.rel, activeView);
      else { activeFurnId = en.rel; switchSection("furniture"); }
    }
    if (en.kind === activeKind()) drawThumb(en.rel);
    updateDirtyUI(); updatePaletteUI();
    stOpaque.textContent = String(countOpaque(activeArr()));
    renderEditor(); renderPreviews();
    toast("Deshecho.");
  }
  function applyRedo() {
    commitSelection(true);
    if (!redoStack.length) return;
    const en = redoStack.pop();
    mapForKind(en.kind).set(en.rel, new Uint8Array(en.after));
    undoStack.push(en);
    updateHistoryButtons(); saveDraft();
    if (en.kind === activeKind()) drawThumb(en.rel);
    updateDirtyUI(); updatePaletteUI();
    stOpaque.textContent = String(countOpaque(activeArr()));
    renderEditor(); renderPreviews();
    toast("Rehecho.");
  }

  // Export / Import / Direct Save
  function buildEditsPayload(onlyDirty) {
    commitSelection(true);
    const modules = {};
    const busts = {};
    const portrait_crops = {};
    const furniture = {};
    const furniture_meta = {};
    for (const [rel, arr] of currModules.entries()) {
      if (!onlyDirty || isAssetDirty("mod", rel)) modules[rel] = Array.from(arr);
    }
    for (const [rel, arr] of currBusts.entries()) {
      if (!onlyDirty || isAssetDirty("bust", rel)) busts[rel] = Array.from(arr);
    }
    for (const [bid, c] of currCrops.entries()) {
      if (!onlyDirty || isCropDirty(bid)) portrait_crops[bid] = c.slice();
    }
    for (const [fid, arr] of currFurniture.entries()) {
      if (!onlyDirty || !arraysEqual(arr, origFurniture.get(fid))) furniture[fid] = Array.from(arr);
    }
    for (const [fid, anc] of currFurnMeta.entries()) {
      if (!onlyDirty || isFurnMetaDirty(fid)) furniture_meta[fid] = { anchor: anc.slice() };
    }
    return { format: "slacker_u_studio_edits_v2", palette: PALETTE, modules, busts, portrait_crops, furniture, furniture_meta };
  }

  function downloadBlob(blob, filename) {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob); a.download = filename; a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1500);
  }

  async function saveDirectToGame() {
    const payload = buildEditsPayload(true);
    const mc = Object.keys(payload.modules).length;
    const bc = Object.keys(payload.busts).length;
    const cc = Object.keys(payload.portrait_crops || {}).length;
    const fc = Object.keys(payload.furniture || {}).length;
    const fmc = Object.keys(payload.furniture_meta || {}).length;
    if (mc === 0 && bc === 0 && cc === 0 && fc === 0 && fmc === 0) { toast("No hay cambios pendientes por guardar."); return; }
    btnSaveDirect.disabled = true;
    btnSaveDirect.textContent = "Guardando...";
    try {
      const resp = await fetch("/api/save", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const res = await resp.json();
      if (!resp.ok || !res.ok) throw new Error(res.error || "Error al guardar");
      for (const rel of Object.keys(payload.modules)) origModules.set(rel, new Uint8Array(currModules.get(rel)));
      for (const rel of Object.keys(payload.busts)) origBusts.set(rel, new Uint8Array(currBusts.get(rel)));
      for (const bid of Object.keys(payload.portrait_crops || {})) origCrops.set(bid, currCrops.get(bid).slice());
      for (const fid of Object.keys(payload.furniture || {})) origFurniture.set(fid, new Uint8Array(currFurniture.get(fid)));
      for (const fid of Object.keys(payload.furniture_meta || {})) origFurnMeta.set(fid, currFurnMeta.get(fid).slice());
      try { localStorage.removeItem(STORAGE_KEY); } catch (_) {}
      updateDirtyUI();
      toast("Guardado! " + mc + " mód. / " + bc + " bustos / " + cc + " enc. / " + (fc + fmc) + " muebles · modular_chars.json (" + res.game_json_kb + " KB)");
    } catch (err) {
      alert("Error al guardar: " + err.message);
    } finally {
      btnSaveDirect.disabled = false;
      btnSaveDirect.textContent = "💾 Guardar y actualizar juego";
    }
  }

  async function checkServerAndSync() {
    if (!location.protocol.startsWith("http")) return;
    try {
      const r = await fetch("/api/catalog", { cache: "no-store" });
      if (!r.ok) return;
      const cat = await r.json();
      if (cat && cat.format === "slacker_u_studio_catalog_v2") {
        serverOnline = true;
        loadCatalogIntoMaps(cat, true);
        serverBadge.textContent = "Conectado · Guardado directo";
        serverBadge.className = "badge online";
        btnSaveDirect.classList.remove("hidden");
        btnReloadDisk.classList.remove("hidden");
        buildCharSelect();
        if (isWardrobeMode()) switchWardrobeContext(mannequinBase, activeCompKey, activeView);
        else if (isFurnitureMode()) switchFurnitureContext(activeFurnId);
        else switchContext(activeCharId, activeView);
      }
    } catch (_) {}
  }

  function slugify(txt) {
    return String(txt || "")
      .toLowerCase()
      .normalize("NFD").replace(/[\u0300-\u036f]/g, "")
      .replace(/[^a-z0-9]+/g, "_")
      .replace(/^_+|_+$/g, "")
      .slice(0, 32);
  }

  function refreshNewModalTemplates() {
    const cat = ncCategory.value;
    const spec = (CATALOG.component_categories || []).find((x) => x.id === cat);
    ncTemplate.innerHTML = '<option value="empty">Vacío (40×72 transparente)</option>';
    if (spec && spec.copy_from_base) {
      ncTemplate.innerHTML += '<option value="base">Copiar de la base (' + mannequinBase + ')</option>';
    }
    const clones = getWardrobeList().filter((c) => c.category === cat);
    if (clones.length) {
      const grp = document.createElement("optgroup");
      grp.label = "Clonar variante existente";
      for (const c of clones) {
        const opt = document.createElement("option");
        opt.value = "clone:" + c.key;
        opt.textContent = c.name + " (" + c.base.replace("_base", "") + " · " + c.folder + ")";
        grp.appendChild(opt);
      }
      ncTemplate.appendChild(grp);
    }
    ncAccOptions.classList.toggle("hidden", cat !== "acc");
    ncPairedArmWrap.classList.toggle("hidden", cat !== "torso");
    if (spec) {
      ncAnchor.value = spec.default_anchor || "head";
      ncRecolor.value = spec.default_recolor || "none";
    }
  }

  function openNewCompModal(prefill) {
    if (!serverOnline) {
      alert("Para crear componentes nuevos abre el editor con abrir-editor.bat (modo conectado).");
      return;
    }
    ncError.classList.add("hidden");
    ncCategory.innerHTML = "";
    for (const c of (CATALOG.component_categories || [])) {
      const opt = document.createElement("option");
      opt.value = c.id;
      opt.textContent = c.label;
      ncCategory.appendChild(opt);
    }
    const defCat = (prefill && prefill.category) || (compFilterCat !== "all" ? compFilterCat : "acc");
    ncCategory.value = defCat;
    ncBases.value = (prefill && prefill.bases) || "current";
    ncName.value = (prefill && prefill.name) || "";
    ncSlug.value = (prefill && prefill.slug) || "";
    slugTouched = Boolean(prefill && prefill.slug);
    ncPlayerEnabled.checked = true;
    ncCreatePairedArm.checked = true;
    refreshNewModalTemplates();
    if (prefill && prefill.template) ncTemplate.value = prefill.template;
    if (prefill && prefill.layer_anchor) ncAnchor.value = prefill.layer_anchor;
    if (prefill && prefill.recolor_mode) ncRecolor.value = prefill.recolor_mode;
    newCompModal.classList.remove("hidden");
    ncName.focus();
  }

  async function submitNewComp() {
    ncError.classList.add("hidden");
    const cat = ncCategory.value;
    const bases = ncBases.value === "both" ? ["hombre_base", "mujer_base"] : [mannequinBase];
    const body = {
      category: cat,
      bases,
      name: ncName.value.trim(),
      slug: ncSlug.value.trim().toLowerCase(),
      template: ncTemplate.value,
      player_enabled: ncPlayerEnabled.checked,
      layer_anchor: ncAnchor.value,
      recolor_mode: ncRecolor.value,
      create_paired_arm: cat === "torso" && ncCreatePairedArm.checked,
    };
    const btn = document.getElementById("btnSubmitNewComp");
    btn.disabled = true; btn.textContent = "Creando...";
    try {
      const resp = await fetch("/api/components/create", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      const res = await resp.json();
      if (!resp.ok || !res.ok) throw new Error(res.error || "No se pudo crear el componente");
      loadCatalogIntoMaps(res.catalog, true);
      buildCharSelect();
      const firstKey = (res.created_keys || []).find((k) => k.startsWith(mannequinBase + ":")) || (res.created_keys || [])[0];
      newCompModal.classList.add("hidden");
      if (firstKey) {
        const nextBase = firstKey.split(":")[0];
        compFilterCat = "all";
        switchWardrobeContext(nextBase, firstKey, "se_sw");
      }
      toast("Componente creado y sincronizado con el juego.");
    } catch (err) {
      ncError.textContent = err.message;
      ncError.classList.remove("hidden");
    } finally {
      btn.disabled = false; btn.textContent = "Crear y editar";
    }
  }

  function openPropsCompModal() {
    if (!serverOnline) {
      alert("Para editar propiedades o eliminar componentes abre el editor con abrir-editor.bat (modo conectado).");
      return;
    }
    const comp = getActiveComp();
    if (!comp) return;
    pcError.classList.add("hidden");
    pcTitle.textContent = "Propiedades: " + comp.name;
    pcKeyInfo.textContent = comp.key + "  (" + comp.folder + ")";
    pcName.value = comp.name;
    pcPlayerEnabled.checked = Boolean(comp.player_enabled);
    pcAccOptions.classList.toggle("hidden", comp.category !== "acc");
    pcAnchor.value = comp.layer_anchor || "head";
    pcRecolor.value = comp.recolor_mode || "none";
    pcPairedArmRow.classList.toggle("hidden", comp.category !== "torso");
    if (comp.category === "torso") {
      pcPairedArm.innerHTML = '<option value="none">Ninguno (brazos base)</option>';
      for (const a of getWardrobeList().filter((x) => x.base === comp.base && x.category === "arm")) {
        const opt = document.createElement("option");
        opt.value = a.slug;
        opt.textContent = a.name + " (arm_" + a.slug + ")";
        pcPairedArm.appendChild(opt);
      }
      pcPairedArm.value = comp.paired_arm || "none";
    }
    const otherBase = comp.base === "hombre_base" ? "mujer_base" : "hombre_base";
    const otherKey = otherBase + ":" + comp.category + ":" + comp.slug;
    const hasOther = getWardrobeList().some((x) => x.key === otherKey);
    btnCloneOtherBase.classList.toggle("hidden", hasOther);
    btnCloneOtherBase.textContent = "Crear versión para " + (otherBase === "mujer_base" ? "Mujer BASE" : "Hombre BASE");
    btnCloneOtherBase.dataset.targetBase = otherBase;

    const lockedByNpc = comp.npc_users && comp.npc_users.length > 0;
    btnDeleteComp.disabled = lockedByNpc;
    pcDeleteNote.textContent = lockedByNpc
      ? ("Protegido: usado por NPC(s) " + comp.npc_users.join(", ") + ".")
      : "Se mueve a backups/deleted_*/ (recuperable).";
    propsCompModal.classList.remove("hidden");
  }

  async function submitPropsComp() {
    const comp = getActiveComp();
    if (!comp) return;
    pcError.classList.add("hidden");
    const body = {
      key: comp.key,
      name: pcName.value.trim(),
      player_enabled: pcPlayerEnabled.checked,
    };
    if (comp.category === "acc") {
      body.layer_anchor = pcAnchor.value;
      body.recolor_mode = pcRecolor.value;
    }
    if (comp.category === "torso") {
      body.paired_arm = pcPairedArm.value === "none" ? null : pcPairedArm.value;
    }
    const btn = document.getElementById("btnSubmitPropsComp");
    btn.disabled = true;
    try {
      const resp = await fetch("/api/components/update", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      const res = await resp.json();
      if (!resp.ok || !res.ok) throw new Error(res.error || "No se pudo actualizar");
      loadCatalogIntoMaps(res.catalog, true);
      buildCharSelect();
      propsCompModal.classList.add("hidden");
      switchWardrobeContext(mannequinBase, comp.key, activeView);
      toast("Propiedades guardadas.");
    } catch (err) {
      pcError.textContent = err.message;
      pcError.classList.remove("hidden");
    } finally {
      btn.disabled = false;
    }
  }

  async function deleteActiveComp() {
    const comp = getActiveComp();
    if (!comp) return;
    if (!confirm("¿Mover '" + comp.name + "' (" + comp.folder + ") a la carpeta de respaldo y quitarlo del juego?")) return;
    pcError.classList.add("hidden");
    try {
      const resp = await fetch("/api/components/delete", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ key: comp.key }),
      });
      const res = await resp.json();
      if (!resp.ok || !res.ok) throw new Error(res.error || "No se pudo eliminar");
      loadCatalogIntoMaps(res.catalog, true);
      buildCharSelect();
      propsCompModal.classList.add("hidden");
      activeCompKey = "";
      switchWardrobeContext(mannequinBase, "", "se_sw");
      toast("Componente movido a backups.");
    } catch (err) {
      pcError.textContent = err.message;
      pcError.classList.remove("hidden");
    }
  }

  function loadCalcaPng(file) {
    const img = new Image();
    img.onload = () => {
      const c = document.createElement("canvas"); c.width = W; c.height = H;
      const ctx = c.getContext("2d"); ctx.imageSmoothingEnabled = false;
      ctx.drawImage(img, 0, 0, W, H);
      customCalcaRgba = ctx.getImageData(0, 0, W, H).data;
      customCalcaSize = [W, H];
      customCalcaName = file.name;
      calcaKey = "custom";
      buildCalcaSelect();
      renderEditor();
      URL.revokeObjectURL(img.src);
    };
    img.src = URL.createObjectURL(file);
  }

  function fillFurnMetaSelects(roomSel, catSel) {
    roomSel.innerHTML = "";
    for (const r of (CATALOG.furniture_rooms || [])) {
      const opt = document.createElement("option");
      opt.value = r.id; opt.textContent = r.label;
      roomSel.appendChild(opt);
    }
    catSel.innerHTML = "";
    for (const c of (CATALOG.furniture_categories || [])) {
      const opt = document.createElement("option");
      opt.value = c.id; opt.textContent = c.label;
      catSel.appendChild(opt);
    }
  }

  function refreshNewFurnModalTemplate() {
    const isClone = nfTemplate.value.startsWith("clone:");
    nfSizeRow.classList.toggle("hidden", isClone);
    if (isClone) {
      const src = getFurnItem(nfTemplate.value.slice(6));
      if (src) {
        nfTilesW.value = String(src.tiles[0] || 1);
        nfTilesD.value = String(src.tiles[1] || 1);
        nfAncX.value = String(src.anchor[0]);
        nfAncY.value = String(src.anchor[1]);
      }
    }
  }

  function openNewFurnModal(prefill) {
    if (!serverOnline) {
      alert("Para crear muebles o assets nuevos abre el editor con abrir-editor.bat (modo conectado).");
      return;
    }
    nfError.classList.add("hidden");
    fillFurnMetaSelects(nfRoom, nfCategory);
    nfRoom.value = (prefill && prefill.room) || (furnFilterRoom !== "all" ? furnFilterRoom : "dorm");
    nfCategory.value = (prefill && prefill.category) || (furnFilterCat !== "all" ? furnFilterCat : "furniture");
    nfName.value = (prefill && prefill.name) || "";
    nfSlug.value = (prefill && prefill.slug) || "";
    furnSlugTouched = Boolean(prefill && prefill.slug);
    nfTemplate.innerHTML = '<option value="empty">Vacío (transparente W×H)</option>';
    const list = getFurnitureList();
    if (list.length) {
      const grp = document.createElement("optgroup");
      grp.label = "Clonar mueble existente";
      for (const it of list) {
        const opt = document.createElement("option");
        opt.value = "clone:" + it.id;
        opt.textContent = it.name + " (" + it.id + " · " + it.w + "×" + it.h + ")";
        grp.appendChild(opt);
      }
      nfTemplate.appendChild(grp);
    }
    nfW.value = "64"; nfH.value = "72";
    nfTilesW.value = "1"; nfTilesD.value = "1";
    nfAncX.value = "32"; nfAncY.value = "52";
    if (prefill && prefill.template) nfTemplate.value = prefill.template;
    refreshNewFurnModalTemplate();
    newFurnModal.classList.remove("hidden");
    nfName.focus();
  }

  async function submitNewFurn() {
    nfError.classList.add("hidden");
    const isClone = nfTemplate.value.startsWith("clone:");
    const body = {
      name: nfName.value.trim(),
      slug: nfSlug.value.trim().toLowerCase(),
      room: nfRoom.value,
      category: nfCategory.value,
      template: nfTemplate.value,
      tiles: [Number(nfTilesW.value) || 1, Number(nfTilesD.value) || 1],
      anchor: [Number(nfAncX.value) || 0, Number(nfAncY.value) || 0],
    };
    if (!isClone) { body.w = Number(nfW.value) || 64; body.h = Number(nfH.value) || 72; }
    const btn = document.getElementById("btnSubmitNewFurn");
    btn.disabled = true; btn.textContent = "Creando...";
    try {
      const resp = await fetch("/api/furniture/create", {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
      });
      const res = await resp.json();
      if (!resp.ok || !res.ok) throw new Error(res.error || "No se pudo crear el mueble");
      loadCatalogIntoMaps(res.catalog, true);
      newFurnModal.classList.add("hidden");
      furnFilterRoom = "all"; furnFilterCat = "all";
      switchFurnitureContext(res.created_id);
      toast("Mueble/asset creado y sincronizado con el juego.");
    } catch (err) {
      nfError.textContent = err.message;
      nfError.classList.remove("hidden");
    } finally {
      btn.disabled = false; btn.textContent = "Crear y editar";
    }
  }

  function openPropsFurnModal() {
    if (!serverOnline) {
      alert("Para editar propiedades o eliminar muebles abre el editor con abrir-editor.bat (modo conectado).");
      return;
    }
    const it = getActiveFurnItem();
    if (!it) return;
    pfError.classList.add("hidden");
    fillFurnMetaSelects(pfRoom, pfCategory);
    pfTitle.textContent = "Propiedades: " + it.name;
    pfKeyInfo.textContent = it.id + "  (" + it.rel + " · " + it.w + "×" + it.h + ")";
    pfName.value = it.name;
    pfRoom.value = it.room;
    pfCategory.value = it.category;
    pfTilesW.value = String(it.tiles[0] || 1);
    pfTilesD.value = String(it.tiles[1] || 1);
    const [ax, ay] = getFurnAnchor(it.id);
    pfAncX.max = String(it.w); pfAncY.max = String(it.h);
    pfAncX.value = String(ax); pfAncY.value = String(ay);
    const hasSh = Array.isArray(it.floor_shadow) && it.floor_shadow.length === 4;
    pfShadowOn.checked = hasSh;
    pfShadowRow.classList.toggle("hidden", !hasSh);
    pfShRx.value = hasSh ? String(it.floor_shadow[0]) : "16";
    pfShRy.value = hasSh ? String(it.floor_shadow[1]) : "7";
    pfShDx.value = hasSh ? String(it.floor_shadow[2]) : "0";
    pfShDy.value = hasSh ? String(it.floor_shadow[3]) : "2";
    propsFurnModal.classList.remove("hidden");
  }

  async function submitPropsFurn() {
    const it = getActiveFurnItem();
    if (!it) return;
    pfError.classList.add("hidden");
    const body = {
      id: it.id,
      name: pfName.value.trim(),
      room: pfRoom.value,
      category: pfCategory.value,
      tiles: [Number(pfTilesW.value) || 1, Number(pfTilesD.value) || 1],
      anchor: [Number(pfAncX.value) || 0, Number(pfAncY.value) || 0],
      floor_shadow: pfShadowOn.checked
        ? [Number(pfShRx.value) || 1, Number(pfShRy.value) || 1, Number(pfShDx.value) || 0, Number(pfShDy.value) || 0]
        : null,
    };
    const btn = document.getElementById("btnSubmitPropsFurn");
    btn.disabled = true;
    try {
      const resp = await fetch("/api/furniture/update", {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
      });
      const res = await resp.json();
      if (!resp.ok || !res.ok) throw new Error(res.error || "No se pudo actualizar");
      loadCatalogIntoMaps(res.catalog, true);
      // Sincronizar ancla guardada con el nuevo valor del servidor
      const updated = getFurnItem(it.id);
      if (updated) {
        origFurnMeta.set(it.id, updated.anchor.slice());
        currFurnMeta.set(it.id, updated.anchor.slice());
      }
      propsFurnModal.classList.add("hidden");
      switchFurnitureContext(it.id);
      toast("Propiedades del mueble guardadas.");
    } catch (err) {
      pfError.textContent = err.message;
      pfError.classList.remove("hidden");
    } finally {
      btn.disabled = false;
    }
  }

  async function deleteActiveFurn() {
    const it = getActiveFurnItem();
    if (!it) return;
    if (!confirm("¿Mover '" + it.name + "' (" + it.rel + ") a backups y quitarlo del juego?")) return;
    pfError.classList.add("hidden");
    try {
      const resp = await fetch("/api/furniture/delete", {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ id: it.id }),
      });
      const res = await resp.json();
      if (!resp.ok || !res.ok) throw new Error(res.error || "No se pudo eliminar");
      loadCatalogIntoMaps(res.catalog, true);
      propsFurnModal.classList.add("hidden");
      activeFurnId = "";
      switchFurnitureContext("");
      toast("Mueble movido a backups.");
    } catch (err) {
      pfError.textContent = err.message;
      pfError.classList.remove("hidden");
    }
  }

  function exportActivePng() {
    commitSelection(true);
    const c = document.createElement("canvas"); c.width = W; c.height = H;
    const ctx = c.getContext("2d");
    const img = ctx.createImageData(W, H);
    const arr = activeArr();
    if (!arr) return;
    for (let i = 0; i < W * H; i++) {
      const idx = arr[i]; if (idx === 0) continue;
      const rgb = PAL_RGB[idx]; const o = i * 4;
      img.data[o] = rgb[0]; img.data[o + 1] = rgb[1]; img.data[o + 2] = rgb[2]; img.data[o + 3] = 255;
    }
    ctx.putImageData(img, 0, 0);
    const fname = isFurnOrPetMode() ? (activeRel + ".png") : activeRel.split("/").pop();
    c.toBlob((b) => { if (b) downloadBlob(b, fname); toast("PNG exportado: " + fname); }, "image/png");
  }

  function exportFrameOrPortraitPng() {
    if (isFurnOrPetMode()) { exportActivePng(); return; }
    commitSelection(true);
    const ch = getChar();
    if (isBustMode()) {
      const [cx, cy, cw, chp] = ch.bust.portrait_crop;
      const c = document.createElement("canvas"); c.width = cw; c.height = chp;
      const ctx = c.getContext("2d");
      const tmp = document.createElement("canvas"); tmp.width = 96; tmp.height = 112;
      const tctx = tmp.getContext("2d");
      const img = tctx.createImageData(96, 112);
      const arr = activeArr();
      for (let i = 0; i < 96 * 112; i++) {
        const idx = arr[i]; if (idx === 0) continue;
        const rgb = PAL_RGB[idx]; const o = i * 4;
        img.data[o] = rgb[0]; img.data[o + 1] = rgb[1]; img.data[o + 2] = rgb[2]; img.data[o + 3] = 255;
      }
      tctx.putImageData(img, 0, 0);
      ctx.drawImage(tmp, cx, cy, cw, chp, 0, 0, cw, chp);
      c.toBlob((b) => { if (b) downloadBlob(b, ch.id + "_retrato_52x52.png"); toast("Retrato exportado."); }, "image/png");
      return;
    }
    const fn = getCurrentPreviewFrame();
    const view = getViewObj();
    const c = document.createElement("canvas"); c.width = 40; c.height = 72;
    c.getContext("2d").putImageData(composeFrameToImageData(view.primary_dir, fn, false), 0, 0);
    c.toBlob((b) => { if (b) downloadBlob(b, ch.id + "_" + view.primary_dir.toLowerCase() + "_" + fn + ".png"); }, "image/png");
  }

  function importEditsJson(file) {
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const data = JSON.parse(String(reader.result));
        if (data.format !== "slacker_u_studio_edits_v2" && data.format !== "slacker_u_modular_edits_v1") {
          throw new Error("Formato no compatible.");
        }
        let n = 0;
        for (const [rel, arr] of Object.entries(data.modules || {})) {
          if (currModules.has(rel) && Array.isArray(arr) && arr.length === 40 * 72) {
            currModules.set(rel, new Uint8Array(arr)); n++;
          }
        }
        for (const [rel, arr] of Object.entries(data.busts || {})) {
          if (currBusts.has(rel) && Array.isArray(arr) && arr.length === 96 * 112) {
            currBusts.set(rel, new Uint8Array(arr)); n++;
          }
        }
        for (const [fid, arr] of Object.entries(data.furniture || {})) {
          const it = getFurnItem(fid);
          if (it && currFurniture.has(fid) && Array.isArray(arr) && arr.length === it.w * it.h) {
            currFurniture.set(fid, new Uint8Array(arr)); n++;
          }
        }
        saveDraft(); buildAssetList(); updateDirtyUI(); renderEditor(); renderPreviews();
        toast("JSON importado (" + n + " assets).");
      } catch (err) { alert("Error al importar JSON: " + err.message); }
    };
    reader.readAsText(file);
  }

  // Event bindings
  secCharacters.addEventListener("click", () => switchSection("characters"));
  secWardrobe.addEventListener("click", () => switchSection("wardrobe"));
  secFurniture.addEventListener("click", () => switchSection("furniture"));
  secRooms.addEventListener("click", () => switchSection("rooms"));
  furnRoomSelect.addEventListener("change", () => { furnFilterRoom = furnRoomSelect.value; switchFurnitureContext(""); });
  furnCatSelect.addEventListener("change", () => { furnFilterCat = furnCatSelect.value; switchFurnitureContext(""); });
  furnSelect.addEventListener("change", () => { if (furnSelect.value) switchFurnitureContext(furnSelect.value); });
  btnNewFurn.addEventListener("click", () => openNewFurnModal());
  btnPropsFurn.addEventListener("click", openPropsFurnModal);
  chkFurnShadow.addEventListener("change", () => { furnShowShadow = chkFurnShadow.checked; renderPreviews(); });
  furnRefCharSel.addEventListener("change", () => { furnRefChar = furnRefCharSel.value; renderPreviews(); });
  furnBgModeSel.addEventListener("change", () => { bgMode = furnBgModeSel.value; bgModeSel.value = bgMode; renderPreviews(); });
  function updatePetPlayUI() {
    btnPetPlay.textContent = petAnimPlaying ? "⏸ Pausa" : "▶ Animar";
    btnPetPlay.classList.toggle("active", petAnimPlaying);
  }
  function restartPetTimer() {
    clearInterval(petAnimTimer);
    petAnimTimer = setInterval(() => {
      if (!petAnimPlaying || !isPetMode()) return;
      const frames = getPetFrames(getChar());
      if (frames.length <= 1) return;
      petAnimIdx = (petAnimIdx + 1) % frames.length;
      renderPreviews();
    }, petStepMs);
  }
  btnPetPlay.addEventListener("click", () => { petAnimPlaying = !petAnimPlaying; updatePetPlayUI(); renderPreviews(); });
  petAnimDirSel.addEventListener("change", () => { petAnimDir = petAnimDirSel.value; renderPreviews(); });
  petAnimSpeed.addEventListener("input", () => { petStepMs = Number(petAnimSpeed.value); petAnimSpeedVal.textContent = petStepMs + "ms"; restartPetTimer(); });
  restartPetTimer();
  function activeFurnAnchorId() {
    const it = getActiveFurnItem();
    return it ? it.id : activeFurnId;
  }
  furnAnchorX.addEventListener("change", () => { const fid = activeFurnAnchorId(); if (fid) setFurnAnchor(fid, Number(furnAnchorX.value), getFurnAnchor(fid)[1]); });
  furnAnchorY.addEventListener("change", () => { const fid = activeFurnAnchorId(); if (fid) setFurnAnchor(fid, getFurnAnchor(fid)[0], Number(furnAnchorY.value)); });
  document.getElementById("btnFurnAncLeft").addEventListener("click", () => { const fid = activeFurnAnchorId(); if (fid) { const [x, y] = getFurnAnchor(fid); setFurnAnchor(fid, x - 1, y); } });
  document.getElementById("btnFurnAncRight").addEventListener("click", () => { const fid = activeFurnAnchorId(); if (fid) { const [x, y] = getFurnAnchor(fid); setFurnAnchor(fid, x + 1, y); } });
  document.getElementById("btnFurnAncUp").addEventListener("click", () => { const fid = activeFurnAnchorId(); if (fid) { const [x, y] = getFurnAnchor(fid); setFurnAnchor(fid, x, y - 1); } });
  document.getElementById("btnFurnAncDown").addEventListener("click", () => { const fid = activeFurnAnchorId(); if (fid) { const [x, y] = getFurnAnchor(fid); setFurnAnchor(fid, x, y + 1); } });
  document.getElementById("btnFurnAncReset").addEventListener("click", () => {
    const fid = activeFurnAnchorId();
    const o = origFurnMeta.get(fid);
    if (o) setFurnAnchor(fid, o[0], o[1]);
  });
  document.getElementById("btnCloseNewFurnModal").addEventListener("click", () => newFurnModal.classList.add("hidden"));
  document.getElementById("btnCancelNewFurnModal").addEventListener("click", () => newFurnModal.classList.add("hidden"));
  nfName.addEventListener("input", () => { if (!furnSlugTouched) nfSlug.value = slugify(nfName.value); });
  nfSlug.addEventListener("input", () => { furnSlugTouched = nfSlug.value.length > 0; });
  nfTemplate.addEventListener("change", refreshNewFurnModalTemplate);
  nfW.addEventListener("change", () => { nfAncX.value = String(Math.floor((Number(nfW.value) || 64) / 2)); });
  nfH.addEventListener("change", () => { nfAncY.value = String(Math.floor((Number(nfH.value) || 72) * 0.72)); });
  document.getElementById("btnSubmitNewFurn").addEventListener("click", submitNewFurn);
  document.getElementById("btnClosePropsFurnModal").addEventListener("click", () => propsFurnModal.classList.add("hidden"));
  document.getElementById("btnCancelPropsFurnModal").addEventListener("click", () => propsFurnModal.classList.add("hidden"));
  document.getElementById("btnSubmitPropsFurn").addEventListener("click", submitPropsFurn);
  pfShadowOn.addEventListener("change", () => pfShadowRow.classList.toggle("hidden", !pfShadowOn.checked));
  btnDeleteFurn.addEventListener("click", deleteActiveFurn);
  document.getElementById("btnDupFromFurnProps").addEventListener("click", () => {
    const it = getActiveFurnItem();
    if (!it) return;
    propsFurnModal.classList.add("hidden");
    openNewFurnModal({ name: it.name + " Copia", slug: slugify(it.id + "_v2"), room: it.room, category: it.category, template: "clone:" + it.id });
  });
  btnMannequinH.addEventListener("click", () => switchWardrobeContext("hombre_base", "", activeView));
  btnMannequinM.addEventListener("click", () => switchWardrobeContext("mujer_base", "", activeView));
  compCatSelect.addEventListener("change", () => { compFilterCat = compCatSelect.value; switchWardrobeContext(mannequinBase, "", activeView); });
  compSelect.addEventListener("change", () => { if (compSelect.value) switchWardrobeContext(mannequinBase, compSelect.value, activeView); });
  wTabSE.addEventListener("click", () => switchWardrobeContext(mannequinBase, activeCompKey, "se_sw"));
  wTabNE.addEventListener("click", () => switchWardrobeContext(mannequinBase, activeCompKey, "ne_nw"));
  btnNewComp.addEventListener("click", () => openNewCompModal());
  btnPropsComp.addEventListener("click", openPropsCompModal);

  mannequinSecHeader.addEventListener("click", () => {
    const collapsed = mannequinSection.classList.toggle("collapsed");
    btnToggleMannequinSec.textContent = collapsed ? "▸" : "▾";
  });
  const refreshMannequin = () => { buildAssetList(); updatePaletteUI(); renderEditor(); renderPreviews(); };
  mqSkin.addEventListener("change", () => { mannequinColors.skin = Number(mqSkin.value); refreshMannequin(); });
  mqHairCol.addEventListener("change", () => { mannequinColors.hair = Number(mqHairCol.value); refreshMannequin(); });
  mqTopCol.addEventListener("change", () => { mannequinColors.top = Number(mqTopCol.value); refreshMannequin(); });
  mqBotCol.addEventListener("change", () => { mannequinColors.bottom = Number(mqBotCol.value); refreshMannequin(); });
  mqExtraHair.addEventListener("change", () => { mannequinExtras.hair = mqExtraHair.value; refreshMannequin(); });
  mqExtraTorso.addEventListener("change", () => { mannequinExtras.torso = mqExtraTorso.value; refreshMannequin(); });
  mqExtraLeg.addEventListener("change", () => { mannequinExtras.leg = mqExtraLeg.value; refreshMannequin(); });
  mqExtraShoe.addEventListener("change", () => { mannequinExtras.shoe = mqExtraShoe.value; refreshMannequin(); });
  mqExtraAcc.addEventListener("change", () => { mannequinExtras.acc = mqExtraAcc.value; refreshMannequin(); });
  mqExtraFacial.addEventListener("change", () => { mannequinExtras.facial = mqExtraFacial.value; refreshMannequin(); });
  btnResetMannequin.addEventListener("click", () => {
    mannequinColors = { skin: 0, hair: 0, top: 0, bottom: 0 };
    mannequinExtras = { hair: "default", torso: "default", leg: "default", shoe: "default", acc: "none", facial: "none" };
    buildMannequinControls();
    refreshMannequin();
  });

  // Modals bindings
  document.getElementById("btnCloseNewModal").addEventListener("click", () => newCompModal.classList.add("hidden"));
  document.getElementById("btnCancelNewModal").addEventListener("click", () => newCompModal.classList.add("hidden"));
  ncCategory.addEventListener("change", refreshNewModalTemplates);
  ncName.addEventListener("input", () => { if (!slugTouched) ncSlug.value = slugify(ncName.value); });
  ncSlug.addEventListener("input", () => { slugTouched = ncSlug.value.length > 0; });
  document.getElementById("btnSubmitNewComp").addEventListener("click", submitNewComp);

  document.getElementById("btnClosePropsModal").addEventListener("click", () => propsCompModal.classList.add("hidden"));
  document.getElementById("btnCancelPropsModal").addEventListener("click", () => propsCompModal.classList.add("hidden"));
  document.getElementById("btnSubmitPropsComp").addEventListener("click", submitPropsComp);
  btnDeleteComp.addEventListener("click", deleteActiveComp);
  document.getElementById("btnDupFromProps").addEventListener("click", () => {
    const comp = getActiveComp();
    if (!comp) return;
    propsCompModal.classList.add("hidden");
    openNewCompModal({
      category: comp.category,
      name: comp.name + " Copia",
      slug: slugify(comp.slug + "_v2"),
      template: "clone:" + comp.key,
      layer_anchor: comp.layer_anchor,
      recolor_mode: comp.recolor_mode,
    });
  });
  btnCloneOtherBase.addEventListener("click", () => {
    const comp = getActiveComp();
    if (!comp) return;
    const tb = btnCloneOtherBase.dataset.targetBase;
    propsCompModal.classList.add("hidden");
    if (tb && tb !== mannequinBase) {
      mannequinBase = tb;
      btnMannequinH.classList.toggle("active", mannequinBase === "hombre_base");
      btnMannequinM.classList.toggle("active", mannequinBase === "mujer_base");
    }
    openNewCompModal({
      category: comp.category,
      name: comp.name,
      slug: comp.slug,
      template: "clone:" + comp.key,
      layer_anchor: comp.layer_anchor,
      recolor_mode: comp.recolor_mode,
    });
  });

  charSelect.addEventListener("change", () => switchContext(charSelect.value, activeView));
  tabSE.addEventListener("click", () => switchContext(activeCharId, "se_sw"));
  tabNE.addEventListener("click", () => switchContext(activeCharId, "ne_nw"));
  tabBust.addEventListener("click", () => switchContext(activeCharId, "bust"));
  btnSaveDirect.addEventListener("click", saveDirectToGame);
  btnReloadDisk.addEventListener("click", async () => {
    if (!confirm("¿Recargar todo desde el disco? Se descartarán cambios sin guardar.")) return;
    const r = await fetch("/api/catalog", { cache: "no-store" });
    if (r.ok) {
      loadCatalogIntoMaps(await r.json(), false);
      undoStack = []; redoStack = []; updateHistoryButtons();
      try { localStorage.removeItem(STORAGE_KEY); } catch (_) {}
      buildCharSelect();
      if (isWardrobeMode()) switchWardrobeContext(mannequinBase, activeCompKey, activeView);
      else if (isFurnitureMode()) switchFurnitureContext(activeFurnId);
      else switchContext(activeCharId, activeView);
      toast("Catálogo recargado desde disco.");
    }
  });
  document.getElementById("btnClearDraft").addEventListener("click", () => {
    if (!confirm("¿Descartar todos los cambios locales y volver al disco?")) return;
    for (const [k, v] of origModules.entries()) currModules.set(k, new Uint8Array(v));
    for (const [k, v] of origBusts.entries()) currBusts.set(k, new Uint8Array(v));
    for (const [k, v] of origFurniture.entries()) currFurniture.set(k, new Uint8Array(v));
    for (const [k, v] of origFurnMeta.entries()) {
      currFurnMeta.set(k, v.slice());
      const it = getFurnItem(k); if (it) it.anchor = v.slice();
    }
    undoStack = []; redoStack = []; selFloat = null; selRect = null;
    updateHistoryButtons();
    try { localStorage.removeItem(STORAGE_KEY); } catch (_) {}
    if (isFurnOrPetMode()) syncFurnAnchorInputs();
    buildAssetList(); updateDirtyUI(); updatePaletteUI(); renderEditor(); renderPreviews();
    toast("Cambios descartados.");
  });
  btnRestoreAsset.addEventListener("click", () => {
    const kind = activeKind();
    if (!isAssetDirty(kind, activeRel)) { toast("Sin cambios en este elemento."); return; }
    const before = new Uint8Array(activeArr());
    const orig = new Uint8Array(activeOrigMap().get(activeRel));
    activeArr().set(orig);
    if (kind === "furn" && origFurnMeta.has(activeRel)) {
      const oa = origFurnMeta.get(activeRel).slice();
      currFurnMeta.set(activeRel, oa);
      const it = getFurnItem(activeRel); if (it) it.anchor = oa.slice();
      syncFurnAnchorInputs();
    }
    pushHistory(kind, activeRel, before, orig);
    refreshAfterChange();
    toast("Restaurado desde disco.");
  });

  document.getElementById("toolBrush").addEventListener("click", () => setTool("brush"));
  document.getElementById("toolEraser").addEventListener("click", () => setTool("eraser"));
  document.getElementById("toolDropper").addEventListener("click", () => setTool("dropper"));
  document.getElementById("toolFill").addEventListener("click", () => setTool("fill"));
  document.getElementById("toolLine").addEventListener("click", () => setTool("line"));
  document.getElementById("toolRect").addEventListener("click", () => setTool("rect"));
  document.getElementById("toolRectFill").addEventListener("click", () => setTool("rectFill"));
  document.getElementById("toolEllipse").addEventListener("click", () => setTool("ellipse"));
  document.getElementById("toolEllipseFill").addEventListener("click", () => setTool("ellipseFill"));
  btnShapeErase.addEventListener("click", () => {
    shapeEraseMode = !shapeEraseMode;
    btnShapeErase.classList.toggle("active", shapeEraseMode);
    if (shapeEraseMode && !isShapeTool(activeTool)) setTool("line");
    else renderEditor();
    toast(shapeEraseMode ? "Modo borrar forma: ON" : "Modo borrar forma: OFF");
  });
  document.getElementById("toolSelect").addEventListener("click", () => setTool("select"));
  document.getElementById("btnShiftLeft").addEventListener("click", () => (selFloat || selRect) ? moveSelection(-1, 0) : shiftAsset(-1, 0));
  document.getElementById("btnShiftRight").addEventListener("click", () => (selFloat || selRect) ? moveSelection(1, 0) : shiftAsset(1, 0));
  document.getElementById("btnShiftUp").addEventListener("click", () => (selFloat || selRect) ? moveSelection(0, -1) : shiftAsset(0, -1));
  document.getElementById("btnShiftDown").addEventListener("click", () => (selFloat || selRect) ? moveSelection(0, 1) : shiftAsset(0, 1));
  document.getElementById("btnFlipSelH").addEventListener("click", () => flipSelection("h"));
  document.getElementById("btnFlipSelV").addEventListener("click", () => flipSelection("v"));
  btnUndo.addEventListener("click", applyUndo);
  btnRedo.addEventListener("click", applyRedo);
  zoomSelect.addEventListener("change", () => {
    const val = Number(zoomSelect.value);
    if (isBustMode()) bustZoom = val;
    else if (isFurnOrPetMode()) furnZoom = val;
    else spriteZoom = val;
    renderEditor();
  });
  document.getElementById("btnGrid").addEventListener("click", (e) => { showGrid = !showGrid; e.currentTarget.classList.toggle("active", showGrid); renderEditor(); });
  document.getElementById("btnGuide").addEventListener("click", (e) => { showGuide = !showGuide; e.currentTarget.classList.toggle("active", showGuide); renderEditor(); });
  ghostFrameSel.addEventListener("change", () => { ghostFrame = ghostFrameSel.value; renderEditor(); });
  ghostOpacityEl.addEventListener("input", () => { ghostOpacity = Number(ghostOpacityEl.value) / 100; ghostOpacityVal.textContent = ghostOpacityEl.value + "%"; renderEditor(); });
  chkUpperLayers.addEventListener("change", () => { showUpperLayers = chkUpperLayers.checked; renderEditor(); });
  calcaSelect.addEventListener("change", () => { calcaKey = calcaSelect.value; renderEditor(); });
  calcaOpacityEl.addEventListener("input", () => { calcaOpacity = Number(calcaOpacityEl.value) / 100; calcaOpacityVal.textContent = calcaOpacityEl.value + "%"; renderEditor(); });
  chkCalcaGray.addEventListener("change", () => { calcaGray = chkCalcaGray.checked; renderEditor(); });
  chkCalcaFlip.addEventListener("change", () => { calcaFlipX = chkCalcaFlip.checked; renderEditor(); });
  chkCalcaTop.addEventListener("change", () => { calcaOnTop = chkCalcaTop.checked; renderEditor(); });
  btnLoadCalcaPng.addEventListener("click", () => { calcaPngFile.value = ""; calcaPngFile.click(); });
  calcaPngFile.addEventListener("change", () => { if (calcaPngFile.files[0]) loadCalcaPng(calcaPngFile.files[0]); });

  function updatePlayUI() {
    btnPlay.textContent = playing ? "⏸ Pausa (Espacio)" : "▶ Reproducir (Espacio)";
    btnModeWalk.classList.toggle("active", playMode === "walk");
    btnModeIdle.classList.toggle("active", playMode === "idle");
  }
  function restartTimer() {
    clearInterval(animTimer);
    animTimer = setInterval(() => {
      if (!playing || playMode !== "walk" || isBustMode() || isFurnOrPetMode()) return;
      walkIdx = (walkIdx + 1) % 4;
      renderPreviews();
    }, stepMs);
  }
  btnPlay.addEventListener("click", () => { playing = !playing; if (playing && playMode === "manual") playMode = "walk"; updatePlayUI(); });
  btnModeWalk.addEventListener("click", () => { playMode = "walk"; playing = true; updatePlayUI(); renderPreviews(); });
  btnModeIdle.addEventListener("click", () => { playMode = "idle"; updatePlayUI(); renderPreviews(); renderEditor(); });
  speedRange.addEventListener("input", () => { stepMs = Number(speedRange.value); speedVal.textContent = stepMs + " ms"; restartTimer(); });
  chkShadow.addEventListener("change", () => { showShadow = chkShadow.checked; renderPreviews(); });
  chkNpcColors.addEventListener("change", () => { useNpcColors = chkNpcColors.checked; buildAssetList(); updatePaletteUI(); renderEditor(); renderPreviews(); });
  bgModeSel.addEventListener("change", () => { bgMode = bgModeSel.value; furnBgModeSel.value = bgMode; renderPreviews(); });

  // UI panels, collapsible sections, tools menu & shared brush/eraser size
  function setToolSize(sz, showMsg) {
    const valid = TOOL_SIZES.includes(sz) ? sz : 1;
    toolSize = valid;
    uiPrefs.toolSize = valid;
    toolSizeSelect.value = String(valid);
    saveUiPrefs();
    renderEditor();
    if (showMsg) toast("Tamaño pincel/borrador: " + valid + "×" + valid);
  }
  toolSizeSelect.addEventListener("change", () => {
    setToolSize(Number(toolSizeSelect.value), false);
  });
  function togglePref(key, parentKey) {
    uiPrefs[key] = !uiPrefs[key];
    if (parentKey && uiPrefs[key]) uiPrefs[parentKey] = true;
    saveUiPrefs(); applyUiPrefs();
  }
  btnToggleLeftPanel.addEventListener("click", () => togglePref("showLeftPanel"));
  btnCollapseLeft.addEventListener("click", () => { uiPrefs.showLeftPanel = false; saveUiPrefs(); applyUiPrefs(); });
  btnToggleRightPanel.addEventListener("click", () => togglePref("showRightPanel"));
  btnCollapseRight.addEventListener("click", () => { uiPrefs.showRightPanel = false; saveUiPrefs(); applyUiPrefs(); });
  btnToggleModulesList.addEventListener("click", () => togglePref("showModulesList", "showLeftPanel"));
  paletteHeader.addEventListener("click", () => togglePref("showPaletteBox", "showLeftPanel"));
  previewSecHeader.addEventListener("click", () => togglePref("showPreviewSection", "showRightPanel"));
  exportSecHeader.addEventListener("click", () => togglePref("showExportSection", "showRightPanel"));
  btnHideGhostBar.addEventListener("click", () => { uiPrefs.showGhostBar = false; saveUiPrefs(); applyUiPrefs(); });
  btnHideCalcaBar.addEventListener("click", () => { uiPrefs.showCalcaBar = false; saveUiPrefs(); applyUiPrefs(); });

  btnToolsMenu.addEventListener("click", (e) => {
    e.stopPropagation();
    const opening = toolsDropdown.classList.contains("hidden");
    toolsDropdown.classList.toggle("hidden", !opening);
    btnToolsMenu.classList.toggle("active", opening);
  });
  toolsDropdown.addEventListener("click", (e) => e.stopPropagation());
  document.addEventListener("click", (e) => {
    if (!toolsMenuWrap.contains(e.target)) {
      toolsDropdown.classList.add("hidden");
      btnToolsMenu.classList.remove("active");
    }
  });
  chkUiMove.addEventListener("change", () => { uiPrefs.showMoveGroup = chkUiMove.checked; saveUiPrefs(); applyUiPrefs(); });
  chkUiGhost.addEventListener("change", () => { uiPrefs.showGhostBar = chkUiGhost.checked; saveUiPrefs(); applyUiPrefs(); });
  chkUiCalca.addEventListener("change", () => { uiPrefs.showCalcaBar = chkUiCalca.checked; saveUiPrefs(); applyUiPrefs(); });
  chkUiLeft.addEventListener("change", () => { uiPrefs.showLeftPanel = chkUiLeft.checked; saveUiPrefs(); applyUiPrefs(); });
  chkUiModules.addEventListener("change", () => {
    uiPrefs.showModulesList = chkUiModules.checked;
    if (uiPrefs.showModulesList) uiPrefs.showLeftPanel = true;
    saveUiPrefs(); applyUiPrefs();
  });
  chkUiPalette.addEventListener("change", () => {
    uiPrefs.showPaletteBox = chkUiPalette.checked;
    if (uiPrefs.showPaletteBox) uiPrefs.showLeftPanel = true;
    saveUiPrefs(); applyUiPrefs();
  });
  chkUiRight.addEventListener("change", () => { uiPrefs.showRightPanel = chkUiRight.checked; saveUiPrefs(); applyUiPrefs(); });
  chkUiPreview.addEventListener("change", () => {
    uiPrefs.showPreviewSection = chkUiPreview.checked;
    if (uiPrefs.showPreviewSection) uiPrefs.showRightPanel = true;
    saveUiPrefs(); applyUiPrefs();
  });
  chkUiExport.addEventListener("change", () => {
    uiPrefs.showExportSection = chkUiExport.checked;
    if (uiPrefs.showExportSection) uiPrefs.showRightPanel = true;
    saveUiPrefs(); applyUiPrefs();
  });
  btnResetUi.addEventListener("click", () => {
    uiPrefs = Object.assign({}, DEFAULT_UI_PREFS);
    saveUiPrefs(); applyUiPrefs(); renderEditor();
    toast("Vista restaurada por defecto.");
  });

  document.getElementById("btnExportJson").addEventListener("click", () => {
    const payload = buildEditsPayload(true);
    const total = Object.keys(payload.modules).length + Object.keys(payload.busts).length
      + Object.keys(payload.furniture || {}).length + Object.keys(payload.furniture_meta || {}).length;
    if (total === 0) {
      if (!confirm("No hay cambios pendientes. ¿Exportar todos los assets igualmente?")) return;
    }
    const finalPayload = total === 0 ? buildEditsPayload(false) : payload;
    downloadBlob(new Blob([JSON.stringify(finalPayload)], { type: "application/json" }), "slacker_u_studio_edits.json");
    toast("JSON exportado: slacker_u_studio_edits.json");
  });
  document.getElementById("btnImportJson").addEventListener("click", () => { document.getElementById("importFile").value = ""; document.getElementById("importFile").click(); });
  document.getElementById("importFile").addEventListener("change", (e) => { if (e.target.files[0]) importEditsJson(e.target.files[0]); });
  document.getElementById("btnExportActivePng").addEventListener("click", exportActivePng);
  document.getElementById("btnExportFramePng").addEventListener("click", exportFrameOrPortraitPng);

  // Keyboard shortcuts
  window.addEventListener("keydown", (e) => {
    if (isModalOpen()) {
      if (e.key === "Escape") {
        newCompModal.classList.add("hidden");
        propsCompModal.classList.add("hidden");
        newFurnModal.classList.add("hidden");
        propsFurnModal.classList.add("hidden");
        document.getElementById("addRoomFurnModal").classList.add("hidden");
      }
      return;
    }
    if (e.target.tagName === "INPUT" || e.target.tagName === "SELECT" || e.target.tagName === "TEXTAREA") return;
    if (studioSection === "rooms") {
      if (handleRoomKeydown(e)) return;
      return;
    }
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "s") {
      e.preventDefault();
      if (serverOnline) saveDirectToGame(); else document.getElementById("btnExportJson").click();
      return;
    }
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "z") { e.preventDefault(); e.shiftKey ? applyRedo() : applyUndo(); return; }
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "y") { e.preventDefault(); applyRedo(); return; }
    if ((e.ctrlKey || e.metaKey) && (e.key.toLowerCase() === "c" || e.key.toLowerCase() === "x") && (selFloat || selRect)) {
      e.preventDefault();
      if (!selFloat) liftSelection();
      selClipboard = { w: selFloat.w, h: selFloat.h, pixels: new Uint8Array(selFloat.pixels) };
      if (e.key.toLowerCase() === "x") deleteSelection(); else toast("Selección copiada.");
      return;
    }
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "v" && selClipboard) {
      e.preventDefault();
      commitSelection(true); setTool("select");
      const before = new Uint8Array(activeArr());
      selFloat = {
        x: Math.max(0, Math.floor((W - selClipboard.w) / 2)),
        y: Math.max(0, Math.floor((H - selClipboard.h) / 2)),
        w: selClipboard.w, h: selClipboard.h,
        pixels: new Uint8Array(selClipboard.pixels), base: new Uint8Array(before), before,
      };
      renderEditor(); toast("Selección pegada."); return;
    }
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const k = e.key.toLowerCase();
    if (k === "b") setTool("brush");
    else if (k === "e") setTool("eraser");
    else if (k === "i") setTool("dropper");
    else if (k === "g") setTool("fill");
    else if (k === "l") setTool("line");
    else if (k === "r") setTool(e.shiftKey ? "rectFill" : "rect");
    else if (k === "o") setTool(e.shiftKey ? "ellipseFill" : "ellipse");
    else if (k === "m") setTool("select");
    else if (k === "c" && isBustMode()) setTool("crop");
    else if (k === "[") {
      const idx = Math.max(0, TOOL_SIZES.indexOf(toolSize) - 1);
      setToolSize(TOOL_SIZES[idx], true);
    }
    else if (k === "]") {
      const idx = Math.min(TOOL_SIZES.length - 1, TOOL_SIZES.indexOf(toolSize) + 1);
      setToolSize(TOOL_SIZES[idx], true);
    }
    else if (k === "h") { showGrid = !showGrid; document.getElementById("btnGrid").classList.toggle("active", showGrid); renderEditor(); }
    else if (k === "x" && (selFloat || selRect)) { e.preventDefault(); flipSelection(e.shiftKey ? "v" : "h"); }
    else if (e.key === "Enter" && (selFloat || selRect)) { e.preventDefault(); commitSelection(); }
    else if (e.key === "Escape") {
      if (shapeDrag) { e.preventDefault(); shapeDrag = null; renderEditor(); return; }
      if (!toolsDropdown.classList.contains("hidden")) {
        toolsDropdown.classList.add("hidden");
        btnToolsMenu.classList.remove("active");
        return;
      }
      if (selFloat || selRect) { e.preventDefault(); cancelSelection(); }
    }
    else if ((e.key === "Delete" || e.key === "Backspace") && (selFloat || selRect)) { e.preventDefault(); deleteSelection(); }
    else if (e.key === "ArrowLeft" && isBustMode() && activeTool === "crop") { e.preventDefault(); const c = getActiveCrop(); setActiveCrop(c[0] - (e.shiftKey ? 4 : 1), c[1], c[2]); }
    else if (e.key === "ArrowRight" && isBustMode() && activeTool === "crop") { e.preventDefault(); const c = getActiveCrop(); setActiveCrop(c[0] + (e.shiftKey ? 4 : 1), c[1], c[2]); }
    else if (e.key === "ArrowUp" && isBustMode() && activeTool === "crop") { e.preventDefault(); const c = getActiveCrop(); setActiveCrop(c[0], c[1] - (e.shiftKey ? 4 : 1), c[2]); }
    else if (e.key === "ArrowDown" && isBustMode() && activeTool === "crop") { e.preventDefault(); const c = getActiveCrop(); setActiveCrop(c[0], c[1] + (e.shiftKey ? 4 : 1), c[2]); }
    else if (e.key === "ArrowLeft" && (selFloat || selRect)) { e.preventDefault(); moveSelection(-1, 0); }
    else if (e.key === "ArrowRight" && (selFloat || selRect)) { e.preventDefault(); moveSelection(1, 0); }
    else if (e.key === "ArrowUp" && (selFloat || selRect)) { e.preventDefault(); moveSelection(0, -1); }
    else if (e.key === "ArrowDown" && (selFloat || selRect)) { e.preventDefault(); moveSelection(0, 1); }
    else if (e.code === "Space" && isPetMode() && getPetFrames(getChar()).length > 1) { e.preventDefault(); btnPetPlay.click(); }
    else if (e.code === "Space" && !isBustMode() && !isFurnOrPetMode()) { e.preventDefault(); btnPlay.click(); }
  });

__ROOM_EDITOR_JS__

  // Boot
  const _btnCrop = document.getElementById("toolCrop");
  if (_btnCrop) _btnCrop.addEventListener("click", () => { if (isBustMode()) setTool("crop"); });
  const _ix = document.getElementById("cropInputX");
  const _iy = document.getElementById("cropInputY");
  const _isz = document.getElementById("cropSizeSelect");
  if (_ix) _ix.addEventListener("change", () => setActiveCrop(Number(_ix.value), null, null));
  if (_iy) _iy.addEventListener("change", () => setActiveCrop(null, Number(_iy.value), null));
  if (_isz) _isz.addEventListener("change", () => setActiveCrop(null, null, Number(_isz.value)));
  const _bcl = document.getElementById("btnCropLeft"); if (_bcl) _bcl.addEventListener("click", () => { const c = getActiveCrop(); setActiveCrop(c[0] - 1, c[1], c[2]); });
  const _bcr = document.getElementById("btnCropRight"); if (_bcr) _bcr.addEventListener("click", () => { const c = getActiveCrop(); setActiveCrop(c[0] + 1, c[1], c[2]); });
  const _bcu = document.getElementById("btnCropUp"); if (_bcu) _bcu.addEventListener("click", () => { const c = getActiveCrop(); setActiveCrop(c[0], c[1] - 1, c[2]); });
  const _bcd = document.getElementById("btnCropDown"); if (_bcd) _bcd.addEventListener("click", () => { const c = getActiveCrop(); setActiveCrop(c[0], c[1] + 1, c[2]); });
  const _bcrs = document.getElementById("btnCropReset"); if (_bcrs) _bcrs.addEventListener("click", () => {
    const bid = getChar().bust.id;
    const o = origCrops.get(bid);
    if (o) setActiveCrop(o[0], o[1], o[2]);
  });
  loadCatalogIntoMaps(EMBEDDED_CATALOG, false);
  const restored = loadDraft();
  buildPalette();
  buildCharSelect();
  switchContext(CATALOG.characters[0].id, "se_sw");
  updateHistoryButtons();
  updatePlayUI();
  restartTimer();
  if (restored > 0) toast("Borrador local recuperado (" + restored + " elementos).");
  checkServerAndSync();
})();
</script>
</body>
</html>
"""


def render_studio_html() -> str:
    catalog = studio_catalog.build_studio_catalog()
    data_json = json.dumps(catalog, ensure_ascii=False, separators=(",", ":")).replace("</", r"<\/")
    room_js = (MOD_ROOT / "room_editor.js").read_text(encoding="utf-8")
    return (
        HTML_TEMPLATE
        .replace("__STUDIO_DATA_JSON__", data_json)
        .replace("__ROOM_EDITOR_JS__", room_js)
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Genera el Estudio Unificado editor_slacker_u.html.")
    parser.add_argument("--character", help="(Legacy opcional) ignorado en el estudio unificado.")
    parser.add_argument("--recipe", help="(Legacy opcional) ignorado en el estudio unificado.")
    parser.parse_args()

    html = render_studio_html()
    OUT_HTML.write_text(html, encoding="utf-8")
    cat = studio_catalog.build_studio_catalog()
    print(f"[OK] Generado Estudio Unificado: {OUT_HTML}")
    print(
        f"     Personajes: {len(cat['characters'])} ({', '.join(c['id'] for c in cat['characters'])}) | "
        f"Modulos unicos: {len(cat['assets_modules'])} | Bustos: {len(cat['assets_busts'])}"
    )
    print(f"     Tamano HTML: {OUT_HTML.stat().st_size:,} bytes ({OUT_HTML.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
