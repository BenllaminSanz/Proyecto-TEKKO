#!/usr/bin/env python3
"""Gestion estandarizada de respaldo, limpieza e historico de evolucion
de personajes modulares de Slacker U (solo Windows/PIL, fuera del juego).

Mantiene:
  - Respaldo de la version anterior del paquete del juego en:
      modular_v1/backups/latest_prev_game/modular_chars.json
  - Limpieza de archivos residuales/temporales dentro de slacker_u/data/
    para que en el juego solo exista el modular_chars.json activo.
  - Registro historico incremental por personaje en:
      modular_v1/history/registry.json
      modular_v1/history/EVOLUCION_PERSONAJES.md
      modular_v1/history/<char_id>/vNNN_YYYYMMDD_HHMMSS/*.png
      modular_v1/history/<char_id>/evolution_strip.png
  - Regeneracion limpia de hojas y capturas en modular_v1/validation/<char_id>/.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent.parent
MOD_ROOT = ROOT / "modular_v1"
FASE0_DIR = ROOT / "fase0_base"
MODULES_DIR = MOD_ROOT / "modules"
BACKUPS_DIR = MOD_ROOT / "backups"
LATEST_PREV_GAME_DIR = BACKUPS_DIR / "latest_prev_game"
HISTORY_DIR = MOD_ROOT / "history"
REGISTRY_PATH = HISTORY_DIR / "registry.json"
EVOLUTION_MD_PATH = HISTORY_DIR / "EVOLUCION_PERSONAJES.md"
VALIDATION_DIR = MOD_ROOT / "validation"
PALETTE_HEX_FILE = FASE0_DIR / "slacker_u_paleta_42.hex"

GAME_ROOT = ROOT.parent / "slacker-u"
GAME_DATA_DIR = GAME_ROOT / "slacker_u" / "data"
GAME_NPCS_JSON = GAME_DATA_DIR / "npcs.json"
GAME_MODULAR_JSON = GAME_DATA_DIR / "modular_chars.json"

if str(GAME_ROOT) not in sys.path:
    sys.path.insert(0, str(GAME_ROOT))

from slacker_u import art_modular as _am  # noqa: E402

_PROTECTED_DATA_FILES = frozenset(
    {"items.json", "npcs.json", "rooms.json", "modular_chars.json"}
)


def _sha256_short(data: bytes, n: int = 16) -> str:
    return hashlib.sha256(data).hexdigest()[:n]


def _sha256_full(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _pixelsurface_to_pil(surf: Any) -> Image.Image:
    return Image.frombytes("RGBA", (surf.w, surf.h), bytes(surf.buf))


def _count_rgba_diffs(a: Image.Image, b: Image.Image) -> int:
    if a.size != b.size:
        return a.width * a.height
    ba = a.convert("RGBA").tobytes()
    bb = b.convert("RGBA").tobytes()
    diffs = 0
    for i in range(0, len(ba), 4):
        if ba[i : i + 4] != bb[i : i + 4]:
            diffs += 1
    return diffs


def _load_palette_map() -> Dict[Tuple[int, int, int], int]:
    pal_map: Dict[Tuple[int, int, int], int] = {}
    idx = 0
    for line in PALETTE_HEX_FILE.read_text(encoding="utf-8").splitlines():
        s = line.strip().lstrip("#")
        if len(s) == 6:
            pal_map[(int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))] = idx
            idx += 1
    if len(pal_map) != 42:
        raise ValueError(f"Se esperaban 42 colores, se leyeron {len(pal_map)}")
    return pal_map


def _encode_png_to_idx_bytes(
    path: Path, pal_map: Dict[Tuple[int, int, int], int], is_shadow: bool = False
) -> Tuple[int, int, bytes]:
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    out = bytearray(w * h)
    px = im.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            if is_shadow:
                out[y * w + x] = 1
                continue
            if a != 255:
                raise ValueError(f"{path}: alfa no binario {a} en ({x},{y})")
            ci = pal_map.get((r, g, b))
            if ci is None:
                raise ValueError(f"{path}: color fuera de paleta {(r, g, b)} en ({x},{y})")
            out[y * w + x] = ci + 1
    return w, h, bytes(out)


def discover_modular_characters() -> List[Dict[str, Any]]:
    """Devuelve protagonistas base y NPCs modulares activos en npcs.json."""
    chars: List[Dict[str, Any]] = [
        {
            "id": "hombre_base",
            "name": "Hombre BASE",
            "role": "Protagonista",
            "tribe": "",
            "room": "dorm",
            "x": 0.0,
            "y": 0.0,
            "facing": "SE",
            "is_npc": False,
            "appearance": {
                "modular_base": "hombre_base",
                "skin_idx": 0,
                "hair_style": "messy",
                "hair_color_idx": 0,
                "top_color_idx": 0,
                "bottom_color_idx": 0,
            },
        },
        {
            "id": "mujer_base",
            "name": "Mujer BASE",
            "role": "Protagonista",
            "tribe": "",
            "room": "dorm",
            "x": 0.0,
            "y": 0.0,
            "facing": "SE",
            "is_npc": False,
            "appearance": {
                "modular_base": "mujer_base",
                "skin_idx": 0,
                "hair_style": "bob",
                "hair_color_idx": 0,
                "top_color_idx": 0,
                "bottom_color_idx": 0,
            },
        },
    ]
    if GAME_NPCS_JSON.is_file():
        data = json.loads(GAME_NPCS_JSON.read_text(encoding="utf-8"))
        for npc in data.get("npcs", []):
            app = npc.get("appearance", {})
            if app.get("modular_base") in ("hombre_base", "mujer_base"):
                chars.append(
                    {
                        "id": str(npc["id"]),
                        "name": str(npc.get("name", npc["id"])),
                        "role": str(npc.get("role", "NPC")),
                        "tribe": str(npc.get("tribe", "")),
                        "room": str(npc.get("room", "quad")),
                        "x": float(npc.get("x", 0.0)),
                        "y": float(npc.get("y", 0.0)),
                        "facing": str(npc.get("facing", "SE")),
                        "is_npc": True,
                        "appearance": dict(app),
                    }
                )
    return chars


def backup_previous_game_pack(new_json_bytes: bytes) -> Dict[str, Any]:
    """Respalda el modular_chars.json anterior FUERA del juego si cambio."""
    new_sha = _sha256_full(new_json_bytes)
    if not GAME_MODULAR_JSON.is_file():
        return {"backed_up": False, "path": None, "prev_sha256": None, "new_sha256": new_sha}
    prev_bytes = GAME_MODULAR_JSON.read_bytes()
    prev_sha = _sha256_full(prev_bytes)
    if prev_sha == new_sha:
        return {"backed_up": False, "path": None, "prev_sha256": prev_sha, "new_sha256": new_sha}

    LATEST_PREV_GAME_DIR.mkdir(parents=True, exist_ok=True)
    dst = LATEST_PREV_GAME_DIR / "modular_chars.json"
    tmp = LATEST_PREV_GAME_DIR / "modular_chars.json.tmp"
    tmp.write_bytes(prev_bytes)
    os.replace(tmp, dst)

    meta = {
        "backed_up_at": datetime.now().isoformat(timespec="seconds"),
        "prev_sha256": prev_sha,
        "new_sha256": new_sha,
        "prev_size_bytes": len(prev_bytes),
        "new_size_bytes": len(new_json_bytes),
    }
    (LATEST_PREV_GAME_DIR / "meta.json").write_text(
        json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return {"backed_up": True, "path": str(dst), "prev_sha256": prev_sha, "new_sha256": new_sha}


def purge_stale_game_char_files() -> List[str]:
    """Elimina cualquier copia vieja, backup o temporal de modular_chars* dentro de slacker_u/data/."""
    removed: List[str] = []
    if not GAME_DATA_DIR.is_dir():
        return removed
    for p in sorted(GAME_DATA_DIR.iterdir()):
        if not p.is_file():
            continue
        if p.name in _PROTECTED_DATA_FILES:
            continue
        low = p.name.lower()
        if low.startswith("modular_chars") or (
            low.endswith((".bak", ".old", ".tmp", ".prev")) and "modular" in low
        ):
            p.unlink(missing_ok=True)
            removed.append(p.name)
    return removed


def rollback_previous_game_pack() -> Dict[str, Any]:
    """Restaura atomicamente backups/latest_prev_game/modular_chars.json al juego."""
    src = LATEST_PREV_GAME_DIR / "modular_chars.json"
    if not src.is_file():
        raise FileNotFoundError(f"No existe respaldo previo en: {src}")
    data = src.read_bytes()
    GAME_DATA_DIR.mkdir(parents=True, exist_ok=True)
    tmp = GAME_MODULAR_JSON.with_suffix(".json.tmp")
    tmp.write_bytes(data)
    os.replace(tmp, GAME_MODULAR_JSON)
    removed = purge_stale_game_char_files()
    _am._PACK = None
    meta_path = LATEST_PREV_GAME_DIR / "meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.is_file() else {}
    return {
        "restored_from": str(src),
        "target": str(GAME_MODULAR_JSON),
        "size_bytes": len(data),
        "sha256": _sha256_full(data),
        "purged": removed,
        "meta": meta,
    }


def render_character_snapshots(
    appearance: Dict[str, Any], pack_override: Optional[Dict[str, Any]] = None
) -> Dict[str, Image.Image]:
    """Renderiza sprites SE/NE f0..f3, busto 96x112 y retrato 56x56 usando art_modular."""
    prev_pack = _am._PACK
    try:
        _am._PACK = pack_override if pack_override is not None else None
        sprites = _am.build_modular_character_sprites(appearance)
        bust = _am.build_modular_bust(appearance)
        portrait = _am.build_modular_portrait(appearance)
        out: Dict[str, Image.Image] = {}
        for i in range(4):
            out[f"se_f{i}"] = _pixelsurface_to_pil(sprites["SE"][i])
            out[f"ne_f{i}"] = _pixelsurface_to_pil(sprites["NE"][i])
        out["bust"] = _pixelsurface_to_pil(bust)
        out["portrait"] = _pixelsurface_to_pil(portrait)
        return out
    finally:
        if pack_override is not None:
            _am._PACK = prev_pack


def _clone_pack(pack: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "palette": list(pack["palette"]),
        "canvas": tuple(pack["canvas"]),
        "anchor": tuple(pack["anchor"]),
        "recipes": pack["recipes"],
        "modules": dict(pack["modules"]),
        "busts": dict(pack["busts"]),
        "minis": dict(pack["minis"]),
    }


def _snapshot_hashes(snaps: Dict[str, Image.Image]) -> Dict[str, str]:
    h_se = _sha256_short(snaps["se_f0"].tobytes())
    h_ne = _sha256_short(snaps["ne_f0"].tobytes())
    h_bust = _sha256_short(snaps["bust"].tobytes())
    h_port = _sha256_short(snaps["portrait"].tobytes())
    combined = _sha256_short(f"{h_se}|{h_ne}|{h_bust}|{h_port}".encode("ascii"))
    return {
        "se_f0": h_se,
        "ne_f0": h_ne,
        "bust": h_bust,
        "portrait": h_port,
        "combined": combined,
    }


def _load_registry() -> Dict[str, Any]:
    if REGISTRY_PATH.is_file():
        return json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    return {"schema": 1, "characters": {}}


def _save_registry(registry: Dict[str, Any]) -> None:
    HISTORY_DIR.mkdir(parents=True, exist_ok=True)
    tmp = REGISTRY_PATH.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(registry, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, REGISTRY_PATH)


def _save_version_entry(
    registry: Dict[str, Any],
    char_info: Dict[str, Any],
    snaps: Dict[str, Image.Image],
    source: str,
    note: str,
    timestamp: Optional[datetime] = None,
) -> Optional[Dict[str, Any]]:
    cid = char_info["id"]
    chars_reg = registry.setdefault("characters", {})
    c_reg = chars_reg.setdefault(
        cid,
        {"name": char_info["name"], "is_npc": bool(char_info["is_npc"]), "versions": []},
    )
    c_reg["name"] = char_info["name"]
    versions: List[Dict[str, Any]] = c_reg["versions"]

    hashes = _snapshot_hashes(snaps)
    if versions and versions[-1]["hashes"]["combined"] == hashes["combined"]:
        return None

    ver_num = len(versions) + 1
    ts = timestamp or datetime.now()
    stamp = ts.strftime("%Y%m%d_%H%M%S")
    folder_name = f"v{ver_num:03d}_{stamp}"
    vdir = HISTORY_DIR / cid / folder_name
    vdir.mkdir(parents=True, exist_ok=True)

    snaps["se_f0"].save(vdir / "se_f0.png", format="PNG")
    snaps["ne_f0"].save(vdir / "ne_f0.png", format="PNG")
    snaps["bust"].save(vdir / "busto_96x112.png", format="PNG")
    snaps["portrait"].save(vdir / "portrait.png", format="PNG")

    diff_from_prev: Optional[Dict[str, int]] = None
    if versions:
        prev_dir = HISTORY_DIR / cid / versions[-1]["folder"]
        if prev_dir.is_dir():
            diff_from_prev = {}
            for key, fname in (
                ("se_f0_px", "se_f0.png"),
                ("ne_f0_px", "ne_f0.png"),
                ("bust_px", "busto_96x112.png"),
            ):
                prev_im = Image.open(prev_dir / fname).convert("RGBA")
                cur_key = "bust" if key == "bust_px" else key.removesuffix("_px")
                diff_from_prev[key] = _count_rgba_diffs(prev_im, snaps[cur_key])

    entry: Dict[str, Any] = {
        "version": ver_num,
        "label": f"v{ver_num:03d}",
        "folder": folder_name,
        "timestamp": ts.isoformat(timespec="seconds"),
        "source": source,
        "note": note,
        "hashes": hashes,
        "diff_from_prev": diff_from_prev,
    }
    versions.append(entry)
    render_evolution_strip(cid, c_reg)
    return entry


def render_evolution_strip(char_id: str, c_reg: Dict[str, Any]) -> Optional[Path]:
    """Genera history/<char_id>/evolution_strip.png comparando v001..vNNN."""
    versions = c_reg.get("versions", [])
    if not versions:
        return None
    col_w = 204
    pad = 16
    header_h = 54
    strip_h = header_h + 44 + 156 + 124 + 82 + pad
    strip_w = max(col_w + pad * 2, pad * 2 + len(versions) * col_w + (len(versions) - 1) * 12)

    canvas = Image.new("RGBA", (strip_w, strip_h), (24, 29, 42, 255))
    draw = ImageDraw.Draw(canvas)
    draw.text(
        (pad, 14),
        f"EVOLUCION: {c_reg.get('name', char_id).upper()} ({char_id}) - {len(versions)} version(es)",
        fill=(248, 204, 72, 255),
    )
    draw.text(
        (pad, 32),
        "Sprites SE/NE a 2x | Busto 96x112 (1x) | Retrato dialogo (1x)",
        fill=(164, 180, 204, 255),
    )

    for i, ver in enumerate(versions):
        cx = pad + i * (col_w + 12)
        cy = header_h
        draw.rectangle(
            [cx, cy, cx + col_w - 1, strip_h - pad],
            fill=(34, 41, 58, 255),
            outline=(72, 86, 114, 255),
        )
        ts_short = str(ver.get("timestamp", ""))[:16].replace("T", " ")
        draw.text((cx + 10, cy + 8), f"{ver['label']}  [{ver.get('source', '')}]", fill=(116, 224, 208, 255))
        draw.text((cx + 10, cy + 24), ts_short, fill=(180, 194, 214, 255))

        vdir = HISTORY_DIR / char_id / ver["folder"]
        se_im = Image.open(vdir / "se_f0.png").convert("RGBA").resize((80, 144), Image.NEAREST)
        ne_im = Image.open(vdir / "ne_f0.png").convert("RGBA").resize((80, 144), Image.NEAREST)
        bust_im = Image.open(vdir / "busto_96x112.png").convert("RGBA")
        port_path = vdir / "portrait.png"
        if not port_path.is_file():
            port_path = vdir / "portrait_56x56.png"
        port_im = Image.open(port_path).convert("RGBA")

        canvas.alpha_composite(se_im, (cx + 12, cy + 48))
        canvas.alpha_composite(ne_im, (cx + 104, cy + 48))

        bust_x = cx + (col_w - bust_im.width) // 2
        bust_y = cy + 204
        draw.rectangle(
            [bust_x - 2, bust_y - 2, bust_x + bust_im.width + 1, bust_y + bust_im.height + 1],
            fill=(46, 56, 78, 255),
            outline=(84, 98, 128, 255),
        )
        canvas.alpha_composite(bust_im, (bust_x, bust_y))

        port_x = cx + 12
        port_y = cy + 328
        canvas.alpha_composite(port_im, (port_x, port_y))

        diff = ver.get("diff_from_prev")
        info_x = port_x + port_im.width + 10
        if diff is None:
            draw.text((info_x, port_y + 6), "Base inicial", fill=(220, 228, 240, 255))
        else:
            draw.text((info_x, port_y + 2), f"SE: {diff.get('se_f0_px', 0)} px", fill=(248, 204, 72, 255))
            draw.text((info_x, port_y + 18), f"NE: {diff.get('ne_f0_px', 0)} px", fill=(248, 204, 72, 255))
            draw.text((info_x, port_y + 34), f"Busto: {diff.get('bust_px', 0)} px", fill=(248, 204, 72, 255))

    out = HISTORY_DIR / char_id / "evolution_strip.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, format="PNG")
    return out


def render_evolution_markdown(registry: Dict[str, Any]) -> Path:
    """Regenera modular_v1/history/EVOLUCION_PERSONAJES.md."""
    chars = registry.get("characters", {})
    lines = [
        "# Evolucion de personajes - Slacker U",
        "",
        "Registro historico automatico (fuera de los archivos del juego).",
        f"Ultima actualizacion: `{datetime.now().isoformat(timespec='seconds')}`",
        "",
        "## Resumen",
        "",
        "| Personaje | ID | Versiones | Ultima version | Fecha | Origen |",
        "|---|---|---|---|---|---|",
    ]
    for cid in sorted(chars.keys()):
        c_reg = chars[cid]
        vs = c_reg.get("versions", [])
        if not vs:
            continue
        last = vs[-1]
        lines.append(
            f"| {c_reg.get('name', cid)} | `{cid}` | {len(vs)} | `{last['label']}` | "
            f"{last['timestamp'].replace('T', ' ')} | `{last['source']}` |"
        )

    for cid in sorted(chars.keys()):
        c_reg = chars[cid]
        vs = c_reg.get("versions", [])
        if not vs:
            continue
        lines.extend(
            [
                "",
                f"## {c_reg.get('name', cid)} (`{cid}`)",
                "",
                f"Tira comparativa: [`{cid}/evolution_strip.png`]({cid}/evolution_strip.png)",
                "",
                "| Version | Fecha | Origen | Diff SE | Diff NE | Diff Busto | Nota |",
                "|---|---|---|---|---|---|---|",
            ]
        )
        for v in vs:
            d = v.get("diff_from_prev")
            if d is None:
                d_se = d_ne = d_b = "-"
            else:
                d_se = f"{d.get('se_f0_px', 0)} px"
                d_ne = f"{d.get('ne_f0_px', 0)} px"
                d_b = f"{d.get('bust_px', 0)} px"
            note = str(v.get("note", "")).replace("|", "/") or "-"
            lines.append(
                f"| `{v['label']}` | {v['timestamp'].replace('T', ' ')} | `{v['source']}` | "
                f"{d_se} | {d_ne} | {d_b} | {note} |"
            )

    HISTORY_DIR.mkdir(parents=True, exist_ok=True)
    EVOLUTION_MD_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return EVOLUTION_MD_PATH


def seed_initial_history_if_empty() -> Dict[str, Any]:
    """Si registry.json aun no existe, reconstruye v001 en memoria desde backups previos."""
    if REGISTRY_PATH.is_file():
        return _load_registry()

    registry = _load_registry()
    chars_by_id = {c["id"]: c for c in discover_modular_characters()}
    try:
        pal_map = _load_palette_map()
        _am._PACK = None
        base_pack = _am._load_pack()
    except Exception as exc:
        print(f"[HIST] Aviso: no se pudo cargar base para seed v001: {exc}")
        return registry

    # Seed v001 de Bruno desde backup studio_20261229_085624 (en memoria, sin tocar disco)
    bkp_bruno = BACKUPS_DIR / "studio_20261229_085624"
    if bkp_bruno.is_dir() and "bruno" in chars_by_id:
        try:
            pack_v1 = _clone_pack(base_pack)
            mod_root = bkp_bruno / "modules"
            changed = 0
            if mod_root.is_dir():
                for mp in sorted(mod_root.rglob("*.png")):
                    rel = "/".join(mp.relative_to(mod_root).parts)
                    if rel in pack_v1["modules"]:
                        pack_v1["modules"][rel] = _encode_png_to_idx_bytes(
                            mp, pal_map, is_shadow="shadow" in rel
                        )
                        changed += 1
            bust_bkp = (
                bkp_bruno
                / "busts"
                / "modular_v1"
                / "modules"
                / "hombre_base"
                / "variants"
                / "busts"
                / "bruno_busto_96x112.png"
            )
            ts_file = bust_bkp if bust_bkp.is_file() else bkp_bruno
            if bust_bkp.is_file():
                bw, bh, braw = _encode_png_to_idx_bytes(bust_bkp, pal_map, is_shadow=False)
                pack_v1["busts"]["bruno"] = (bw, bh, braw, bytes(bw * bh))
                changed += 1
            if changed > 0:
                snaps = render_character_snapshots(chars_by_id["bruno"]["appearance"], pack_override=pack_v1)
                ts = datetime.fromtimestamp(ts_file.stat().st_mtime)
                _save_version_entry(
                    registry,
                    chars_by_id["bruno"],
                    snaps,
                    source="backup_inicial",
                    note="Diseno inicial previo a pulido en Estudio",
                    timestamp=ts,
                )
        except Exception as exc:
            print(f"[HIST] Aviso: seed v001 de bruno omitido: {exc}")

    # Seed v001 de hombre_base desde backup studio_20261229_100014 (+ head de 085624 si existe)
    bkp_hair = BACKUPS_DIR / "studio_20261229_100014"
    if bkp_hair.is_dir() and "hombre_base" in chars_by_id:
        try:
            pack_h1 = _clone_pack(base_pack)
            changed = 0
            ts_ref: Optional[Path] = None
            for bdir in (bkp_bruno, bkp_hair):
                if not bdir.is_dir():
                    continue
                for rel in (
                    "hombre_base/se/se_head_bald.png",
                    "hombre_base/se/se_hair.png",
                ):
                    mp = bdir / "modules" / rel
                    if mp.is_file() and rel in pack_h1["modules"]:
                        pack_h1["modules"][rel] = _encode_png_to_idx_bytes(mp, pal_map)
                        ts_ref = mp
                        changed += 1
            if changed > 0 and ts_ref is not None:
                snaps = render_character_snapshots(
                    chars_by_id["hombre_base"]["appearance"], pack_override=pack_h1
                )
                ts = datetime.fromtimestamp(ts_ref.stat().st_mtime)
                _save_version_entry(
                    registry,
                    chars_by_id["hombre_base"],
                    snaps,
                    source="backup_inicial",
                    note="Diseno inicial previo a pulido en Estudio",
                    timestamp=ts,
                )
        except Exception as exc:
            print(f"[HIST] Aviso: seed v001 de hombre_base omitido: {exc}")

    _save_registry(registry)
    return registry


def record_evolution(source: str = "export", note: str = "") -> Dict[str, Any]:
    """Registra una nueva version por cada personaje cuyo render haya cambiado."""
    registry = seed_initial_history_if_empty()
    _am._PACK = None

    bumped: Dict[str, Dict[str, Any]] = {}
    unchanged: List[str] = []
    for ch in discover_modular_characters():
        snaps = render_character_snapshots(ch["appearance"])
        entry = _save_version_entry(registry, ch, snaps, source=source, note=note)
        if entry is not None:
            bumped[ch["id"]] = entry
        else:
            unchanged.append(ch["id"])

    _save_registry(registry)
    md_path = render_evolution_markdown(registry)
    return {
        "bumped": bumped,
        "unchanged": unchanged,
        "registry_path": str(REGISTRY_PATH),
        "markdown_path": str(md_path),
    }


def _render_walk_sheet(char_info: Dict[str, Any], snaps: Dict[str, Image.Image]) -> Image.Image:
    scale = 3
    fw, fh = 40 * scale, 72 * scale
    pad = 16
    top_h = 44
    cols = 4
    w = pad * 2 + cols * fw + (cols - 1) * 12 + 120
    h = top_h + 2 * (fh + 28) + pad

    sheet = Image.new("RGBA", (w, h), (26, 32, 46, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (pad, 14),
        f"{char_info['name'].upper()} - WALK SHEET (SE/NE f0..f3 a 3x + 1x REAL)",
        fill=(248, 204, 72, 255),
    )

    for row_i, d_low in enumerate(("se", "ne")):
        for col_i in range(4):
            cx = pad + col_i * (fw + 12)
            cy = top_h + row_i * (fh + 28)
            draw.rectangle(
                [cx, cy, cx + fw - 1, cy + fh - 1],
                fill=(38, 46, 66, 255),
                outline=(72, 86, 114, 255),
            )
            im = snaps[f"{d_low}_f{col_i}"].resize((fw, fh), Image.NEAREST)
            sheet.alpha_composite(im, (cx, cy))
            draw.text((cx + 6, cy + fh + 6), f"{d_low.upper()} f{col_i}", fill=(200, 214, 232, 255))

    rx = pad + cols * (fw + 12) + 8
    draw.text((rx, top_h), "1x REAL:", fill=(116, 224, 208, 255))
    one_x = [
        ("SE", snaps["se_f0"]),
        ("SW", ImageOps.mirror(snaps["se_f0"])),
        ("NE", snaps["ne_f0"]),
        ("NW", ImageOps.mirror(snaps["ne_f0"])),
    ]
    for i, (lbl, im) in enumerate(one_x):
        ox = rx + (i % 2) * 52
        oy = top_h + 24 + (i // 2) * 96
        sheet.alpha_composite(im, (ox, oy))
        draw.text((ox + 12, oy + 74), lbl, fill=(180, 194, 214, 255))
    return sheet


def _render_bust_portrait_sheet(char_info: Dict[str, Any], snaps: Dict[str, Image.Image]) -> Image.Image:
    bust = snaps["bust"]
    port = snaps["portrait"]
    pw, ph = port.size
    col3_w = max(148, pw * 2 + 24)
    w = 396 + col3_w + 16
    h = max(304, 62 + ph + 16 + ph * 2 + 34)
    sheet = Image.new("RGBA", (w, h), (26, 32, 46, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (16, 12),
        f"{char_info['name'].upper()} - BUSTO 96x112 Y RETRATO {pw}x{ph}",
        fill=(248, 204, 72, 255),
    )

    draw.rectangle([16, 40, 140, h - 16], fill=(38, 46, 66, 255), outline=(72, 86, 114, 255))
    sheet.alpha_composite(bust, (30, 82))
    draw.text((48, 204), "BUSTO 1x", fill=(200, 214, 232, 255))

    draw.rectangle([156, 40, 380, h - 16], fill=(38, 46, 66, 255), outline=(72, 86, 114, 255))
    bust_2x = bust.resize((192, 224), Image.NEAREST)
    sheet.alpha_composite(bust_2x, (172, 42))
    draw.text((238, 270), "BUSTO 2x", fill=(200, 214, 232, 255))

    rx = 396
    draw.rectangle([rx, 40, rx + col3_w - 1, h - 16], fill=(38, 46, 66, 255), outline=(72, 86, 114, 255))
    px1 = rx + (col3_w - pw - 22) // 2
    sheet.alpha_composite(port, (px1, 56))
    draw.text((px1 + pw + 8, 56 + ph // 2 - 5), "1x", fill=(200, 214, 232, 255))
    port_2x = port.resize((pw * 2, ph * 2), Image.NEAREST)
    px2 = rx + (col3_w - port_2x.width) // 2
    py2 = 56 + ph + 16
    sheet.alpha_composite(port_2x, (px2, py2))
    draw.text((rx + (col3_w - 72) // 2, py2 + port_2x.height + 6), f"RETRATO 2x", fill=(200, 214, 232, 255))
    return sheet


def _capture_npc_ingame(char_info: Dict[str, Any], out_dir: Path) -> List[str]:
    from slacker_u.backends import PILCanvasBackend
    from slacker_u.engine import SlackerUGame

    _am._PACK = None
    saved: List[str] = []
    cid = char_info["id"]
    room_id = char_info["room"]
    with tempfile.TemporaryDirectory(prefix="slacker_val_") as tmp_saves:
        backend = PILCanvasBackend()
        game = SlackerUGame(GAME_DATA_DIR, Path(tmp_saves), backend)
        try:
            game.reset_new_game()
            npc = game.npcs[cid]
            game.room_id = room_id
            # Posicionar al jugador justo frente al NPC segun su orientacion
            tx, ty = float(npc["x"]), float(npc["y"])
            if cid == "bruno" and room_id == "cafe":
                game.px, game.py = 3.5, 2.5
                game.facing = "NE"
            elif cid == "salgado" and room_id == "cafe":
                game.px, game.py = 5.2, 2.5
                game.facing = "NE"
            else:
                game.px, game.py = max(1.0, tx - 1.2), ty
                game.facing = "E"
            game.render()
            p_room = out_dir / f"ingame_{room_id}_{cid}.png"
            backend.save_png(p_room)
            saved.append(p_room.name)

            game._interact_with("npc", npc)
            game.render()
            p_dlg = out_dir / f"ingame_dialogue_{cid}.png"
            backend.save_png(p_dlg)
            saved.append(p_dlg.name)
        finally:
            backend.close()
    return saved


def refresh_character_validation(
    char_ids: List[str], ingame_shots: bool = True
) -> Dict[str, List[str]]:
    """Borra PNGs viejos en validation/<char_id>/ y regenera vistas limpias."""
    chars_by_id = {c["id"]: c for c in discover_modular_characters()}
    _am._PACK = None
    results: Dict[str, List[str]] = {}
    for cid in char_ids:
        ch = chars_by_id.get(cid)
        if ch is None:
            continue
        out_dir = VALIDATION_DIR / cid
        out_dir.mkdir(parents=True, exist_ok=True)
        for old_png in out_dir.glob("*.png"):
            old_png.unlink(missing_ok=True)

        snaps = render_character_snapshots(ch["appearance"])
        files: List[str] = []

        p_bust = out_dir / f"{cid}_busto_96x112.png"
        snaps["bust"].save(p_bust, format="PNG")
        files.append(p_bust.name)

        p_port = out_dir / f"{cid}_portrait.png"
        snaps["portrait"].save(p_port, format="PNG")
        files.append(p_port.name)

        p_walk = out_dir / f"{cid}_walk_sheet.png"
        _render_walk_sheet(ch, snaps).save(p_walk, format="PNG")
        files.append(p_walk.name)

        p_bp = out_dir / f"{cid}_bust_portrait_sheet.png"
        _render_bust_portrait_sheet(ch, snaps).save(p_bp, format="PNG")
        files.append(p_bp.name)

        if ingame_shots and ch["is_npc"]:
            files.extend(_capture_npc_ingame(ch, out_dir))

        results[cid] = files
    return results
