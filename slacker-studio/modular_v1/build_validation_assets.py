#!/usr/bin/env python3
"""Genera laminas de validacion visual y GIFs de caminata SE/SW para Hombre BASE (HIJO 2)."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Tuple

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
MOD_ROOT = ROOT / "modular_v1"
VAL_DIR = MOD_ROOT / "validation"
RECIPE_PATH = MOD_ROOT / "recipes" / "hombre_base_se_sw.json"

BG_DARK = (30, 36, 48, 255)
CARD_BG = (44, 52, 68, 255)
CARD_BORDER = (92, 108, 134, 255)
TXT_LIGHT = (240, 244, 250, 255)
TXT_DIM = (176, 190, 212, 255)
TXT_ACCENT = (248, 204, 72, 255)
TILE_FILL = (96, 118, 104, 255)
TILE_EDGE = (56, 72, 64, 255)
TILE_HI = (132, 158, 140, 255)


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for cand in (
        r"C:\Windows\Fonts\consola.ttf",
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
    ):
        p = Path(cand)
        if p.exists():
            return ImageFont.truetype(str(p), size=size)
    return ImageFont.load_default()


def draw_iso_tile(w: int, h: int, cx: int, cy: int, scale: int = 1) -> Image.Image:
    """Dibuja losa isometrica 64x32 escalada por scale (centrada en cx, cy)."""
    tile = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    hw = 32 * scale
    hh = 16 * scale
    pts = [(cx, cy - hh), (cx + hw, cy), (cx, cy + hh), (cx - hw, cy)]
    d.polygon(pts, fill=TILE_FILL, outline=TILE_EDGE)
    # Brillo sutil superior izquierda
    d.line([(cx - hw + scale, cy), (cx, cy - hh + scale), (cx + hw - scale, cy)], fill=TILE_HI, width=max(1, scale))
    return tile


def draw_anchor_cross(im: Image.Image, ax: int, ay: int, col: Tuple[int, int, int, int] = (255, 80, 120, 220)) -> None:
    d = ImageDraw.Draw(im)
    d.line([(ax - 3, ay), (ax + 3, ay)], fill=col, width=1)
    d.line([(ax, ay - 3), (ax, ay + 3)], fill=col, width=1)


def make_modules_sheet(recipe: dict, recipe_key: str = "se_sw", out_val_dir: Path = VAL_DIR) -> Path:
    char_id = recipe["character"]
    char_title = char_id.replace("_", " ").upper()
    d_low = "ne" if recipe_key == "ne_nw" else "se"
    d_up = d_low.upper()
    items = [
        ("shadow_base", "shared/shadow_base.png"),
        (f"{d_low}_head_bald", f"{char_id}/{d_low}/{d_low}_head_bald.png"),
        (f"{d_low}_hair", f"{char_id}/{d_low}/{d_low}_hair.png"),
        (f"{d_low}_torso", f"{char_id}/{d_low}/{d_low}_torso.png"),
        (f"{d_low}_shoe_far", f"{char_id}/{d_low}/{d_low}_shoe_far.png"),
        (f"{d_low}_shoe_near", f"{char_id}/{d_low}/{d_low}_shoe_near.png"),
        *(
            [
                ("ne_shoe_step_fwd", f"{char_id}/ne/ne_shoe_step_fwd.png"),
                ("ne_shoe_step_back", f"{char_id}/ne/ne_shoe_step_back.png"),
            ]
            if recipe_key == "ne_nw"
            else []
        ),
        (f"{d_low}_arm_far_idle", f"{char_id}/{d_low}/{d_low}_arm_far_idle.png"),
        (f"{d_low}_arm_far_fwd", f"{char_id}/{d_low}/{d_low}_arm_far_fwd.png"),
        (f"{d_low}_arm_far_back", f"{char_id}/{d_low}/{d_low}_arm_far_back.png"),
        (f"{d_low}_arm_near_idle", f"{char_id}/{d_low}/{d_low}_arm_near_idle.png"),
        (f"{d_low}_arm_near_fwd", f"{char_id}/{d_low}/{d_low}_arm_near_fwd.png"),
        (f"{d_low}_arm_near_back", f"{char_id}/{d_low}/{d_low}_arm_near_back.png"),
        (f"{d_low}_leg_far_idle", f"{char_id}/{d_low}/{d_low}_leg_far_idle.png"),
        (f"{d_low}_leg_far_fwd", f"{char_id}/{d_low}/{d_low}_leg_far_fwd.png"),
        (f"{d_low}_leg_far_back", f"{char_id}/{d_low}/{d_low}_leg_far_back.png"),
        (f"{d_low}_leg_near_idle", f"{char_id}/{d_low}/{d_low}_leg_near_idle.png"),
        (f"{d_low}_leg_near_fwd", f"{char_id}/{d_low}/{d_low}_leg_near_fwd.png"),
        (f"{d_low}_leg_near_back", f"{char_id}/{d_low}/{d_low}_leg_near_back.png"),
    ]
    cols = 6
    rows = (len(items) + cols - 1) // cols
    scale = 3  # 40x72 -> 120x216
    cw, ch = 148, 256
    pad = 16
    hdr = 52
    sw = pad + cols * (cw + pad)
    sh = hdr + pad + rows * (ch + pad)
    sheet = Image.new("RGBA", (sw, sh), BG_DARK)
    draw = ImageDraw.Draw(sheet)
    f_title = load_font(20)
    f_lbl = load_font(12)
    f_sub = load_font(11)
    draw.text((pad, 14), f"SLACKER U - {len(items)} MODULOS ORIGINALES {char_title} (GEN 2 HIJO 2) - {d_up} 40x72 a 3x", fill=TXT_ACCENT, font=f_title)

    # Fondo damero sutil en cada tarjeta para leer siluetas
    for idx, (label, rel) in enumerate(items):
        r, c = divmod(idx, cols)
        x = pad + c * (cw + pad)
        y = hdr + pad + r * (ch + pad)
        draw.rectangle([x, y, x + cw, y + ch], fill=CARD_BG, outline=CARD_BORDER)

        # Mini damero donde va el lienzo 40x72 a 3x
        ox, oy = x + (cw - 40 * scale) // 2, y + 26
        chk = Image.new("RGBA", (40 * scale, 72 * scale), (54, 62, 78, 255))
        cd = ImageDraw.Draw(chk)
        step = 12
        for cy in range(0, chk.height, step):
            for cx in range(0, chk.width, step):
                if ((cx // step) + (cy // step)) % 2 == 0:
                    cd.rectangle([cx, cy, cx + step - 1, cy + step - 1], fill=(64, 74, 92, 255))
        mod = Image.open(MOD_ROOT / "modules" / rel).convert("RGBA")
        # Para que se note el bbox real del modulo, marco 1px tenue
        mod_up = mod.resize((40 * scale, 72 * scale), Image.NEAREST)
        chk = Image.alpha_composite(chk, mod_up)
        sheet.alpha_composite(chk, (ox, oy))
        draw.rectangle([ox, oy, ox + 40 * scale - 1, oy + 72 * scale - 1], outline=(82, 96, 120, 255))
        # Cruz de ancla (20,68)
        draw_anchor_cross(sheet, ox + 20 * scale, oy + 68 * scale)

        draw.text((x + 8, y + 6), label, fill=TXT_LIGHT, font=f_lbl)
        bbox = mod.getbbox()
        btxt = f"bbox {bbox[0]},{bbox[1]}..{bbox[2]-1},{bbox[3]-1}" if bbox else "empty"
        draw.text((x + 8, y + ch - 14), btxt, fill=TXT_DIM, font=f_sub)

    out = out_val_dir / f"modules_{d_low}_sheet.png"
    sheet.save(out)
    return out


def render_on_tile(frame_im: Image.Image, scale: int, pad_x: int = 16, pad_y: int = 10) -> Image.Image:
    """Coloca sprite 40x72 con ancla (20, 68) sobre centro de losa isometrica 64x32."""
    tw = 64 * scale + pad_x * 2
    th = 80 * scale + pad_y * 2
    cx = tw // 2
    cy = pad_y + 68 * scale
    bg = Image.new("RGBA", (tw, th), CARD_BG)
    tile = draw_iso_tile(tw, th, cx, cy, scale=scale)
    bg = Image.alpha_composite(bg, tile)
    sp = frame_im.resize((40 * scale, 72 * scale), Image.NEAREST)
    bg = Image.alpha_composite(
        bg,
        _place(sp, (tw, th), cx - 20 * scale, cy - 68 * scale),
    )
    return bg


def _place(src: Image.Image, size: Tuple[int, int], x: int, y: int) -> Image.Image:
    buf = Image.new("RGBA", size, (0, 0, 0, 0))
    buf.paste(src, (x, y))
    return buf


def make_walk_sheet(recipe: dict, recipe_key: str = "se_sw", out_val_dir: Path = VAL_DIR) -> Path:
    char_id = recipe["character"]
    char_title = char_id.replace("_", " ").upper()
    if recipe_key == "ne_nw":
        p_low, m_low = "ne", "nw"
        ref = Image.open(MOD_ROOT / "assembled" / char_id / "se" / "f0.png").convert("RGBA")
        cmp_title = "SE f0 vs NE f0"
        cmp_sub = "(altura / silueta)"
        ref_lbl, mod_lbl = "SE 2x", "NE 2x"
    else:
        p_low, m_low = "se", "sw"
        ref = Image.open(ROOT / recipe["source_ref"]).convert("RGBA")
        cmp_title = "REF HIJO 2 vs SE f0"
        cmp_sub = "(0 px diff cuerpo)"
        ref_lbl, mod_lbl = "REF 2x", "MOD 2x"
    p_up, m_up = p_low.upper(), m_low.upper()

    primary = {fn: Image.open(MOD_ROOT / "assembled" / char_id / p_low / f"{fn}_shadow.png").convert("RGBA") for fn in ("f0", "f1", "f2", "f3")}
    mirror = {fn: Image.open(MOD_ROOT / "assembled" / char_id / m_low / f"{fn}_shadow.png").convert("RGBA") for fn in ("f0", "f1", "f2", "f3")}
    body_f0 = Image.open(MOD_ROOT / "assembled" / char_id / p_low / "f0.png").convert("RGBA")

    f_title = load_font(20)
    f_lbl = load_font(13)
    f_sub = load_font(11)

    labels = [("f0", "f0 idle"), ("f1", "f1 step_a"), ("f2", "f2 pass (bob -1)"), ("f3", "f3 step_b")]

    scale = 3
    cell_im_sample = render_on_tile(primary["f0"], scale=scale, pad_x=10, pad_y=6)
    cw, ch = cell_im_sample.size
    pad = 14
    hdr = 52
    side_w = 220

    sw_px = side_w + pad + 4 * (cw + pad)
    sh_px = hdr + pad + 2 * (ch + 32 + pad) + 144

    sheet = Image.new("RGBA", (sw_px, sh_px), BG_DARK)
    draw = ImageDraw.Draw(sheet)
    draw.text((pad, 14), f"SLACKER U - VALIDACION CAMINATA MODULAR {char_title} ({p_up} -> ESPEJO {m_up}) - 3x sobre losa 64x32", fill=TXT_ACCENT, font=f_title)

    # Panel izquierdo: comparacion + fila 1x
    draw.rectangle([pad, hdr + pad, side_w - pad, sh_px - pad], fill=CARD_BG, outline=CARD_BORDER)
    draw.text((pad + 10, hdr + pad + 8), cmp_title, fill=TXT_ACCENT, font=f_lbl)
    draw.text((pad + 10, hdr + pad + 26), cmp_sub, fill=TXT_DIM, font=f_sub)
    ref_2x = ref.resize((80, 144), Image.NEAREST)
    f0_2x = body_f0.resize((80, 144), Image.NEAREST)
    sheet.alpha_composite(ref_2x, (pad + 14, hdr + pad + 52))
    sheet.alpha_composite(f0_2x, (pad + 100, hdr + pad + 52))
    draw.text((pad + 30, hdr + pad + 200), ref_lbl, fill=TXT_DIM, font=f_sub)
    draw.text((pad + 118, hdr + pad + 200), mod_lbl, fill=TXT_DIM, font=f_sub)

    # Muestras 1x reales
    y1x = hdr + pad + 240
    draw.text((pad + 10, y1x), "Escala real 1x (640x480):", fill=TXT_LIGHT, font=f_lbl)
    for i, (fn, _) in enumerate(labels):
        sheet.alpha_composite(primary[fn], (pad + 10 + i * 44, y1x + 26))
        sheet.alpha_composite(mirror[fn], (pad + 10 + i * 44, y1x + 108))
    draw.text((pad + 10, y1x + 188), f"Arriba: {p_up}  |  Abajo: {m_up}", fill=TXT_DIM, font=f_sub)
    draw.text((pad + 10, y1x + 210), "Ciclo: [f1, f2, f3, f2]", fill=TXT_ACCENT, font=f_sub)
    draw.text((pad + 10, y1x + 228), "Paso: 110 ms (~9 FPS)", fill=TXT_DIM, font=f_sub)

    # Filas primary y mirror a 3x
    for row_idx, (dir_name, frames_map) in enumerate([(f"{p_up} (original)", primary), (f"{m_up} (espejo flip_x)", mirror)]):
        ry = hdr + pad + row_idx * (ch + 32 + pad)
        draw.text((side_w + pad, ry), dir_name, fill=TXT_ACCENT, font=f_lbl)
        for col_idx, (fn, lbl) in enumerate(labels):
            cx = side_w + pad + col_idx * (cw + pad)
            cy = ry + 22
            card = render_on_tile(frames_map[fn], scale=scale, pad_x=10, pad_y=6)
            sheet.alpha_composite(card, (cx, cy))
            draw.rectangle([cx, cy, cx + cw, cy + ch], outline=CARD_BORDER)
            draw.text((cx + 8, cy + ch + 4), lbl, fill=TXT_LIGHT, font=f_sub)

    # Tira inferior: secuencia de animacion [f1, f2, f3, f2] a 1x
    ty = hdr + pad + 2 * (ch + 32 + pad) + 6
    draw.rectangle([side_w + pad, ty, sw_px - pad, sh_px - pad], fill=CARD_BG, outline=CARD_BORDER)
    draw.text((side_w + pad + 14, ty + 10), "SECUENCIA WALK [f1 -> f2 -> f3 -> f2] (ancla 20,68 | Z-order: shadow..hair)", fill=TXT_LIGHT, font=f_lbl)
    for idx, fn in enumerate(("f1", "f2", "f3", "f2")):
        sheet.alpha_composite(primary[fn], (side_w + pad + 20 + idx * 54, ty + 34))
        sheet.alpha_composite(mirror[fn], (side_w + pad + 280 + idx * 54, ty + 34))
    draw.text((side_w + pad + 20, ty + 106), f"{p_up} 1x", fill=TXT_DIM, font=f_sub)
    draw.text((side_w + pad + 280, ty + 106), f"{m_up} 1x (espejo)", fill=TXT_DIM, font=f_sub)

    out = out_val_dir / f"walk_{recipe_key}_sheet.png"
    sheet.save(out)
    return out


def make_gifs(recipe: dict, recipe_key: str = "se_sw", out_val_dir: Path = VAL_DIR) -> None:
    char_id = recipe["character"]
    seq = recipe["animations"]["walk"]
    step_ms = int(recipe["animations"]["step_ms"])
    p_low, m_low = ("ne", "nw") if recipe_key == "ne_nw" else ("se", "sw")
    p_up, m_up = p_low.upper(), m_low.upper()

    primary = {fn: Image.open(MOD_ROOT / "assembled" / char_id / p_low / f"{fn}_shadow.png").convert("RGBA") for fn in ("f0", "f1", "f2", "f3")}
    mirror = {fn: Image.open(MOD_ROOT / "assembled" / char_id / m_low / f"{fn}_shadow.png").convert("RGBA") for fn in ("f0", "f1", "f2", "f3")}

    def save_gif(frames: list[Image.Image], path: Path) -> None:
        pal_frames = [f.convert("RGB") for f in frames]
        pal_frames[0].save(
            path,
            save_all=True,
            append_images=pal_frames[1:],
            duration=step_ms,
            loop=0,
            disposal=2,
        )

    # 4x y 1x individuales
    for label, fmap in ((p_low, primary), (m_low, mirror)):
        f4 = [render_on_tile(fmap[fn], scale=4, pad_x=12, pad_y=8) for fn in seq]
        save_gif(f4, out_val_dir / f"walk_{label}_4x.gif")
        f1 = [render_on_tile(fmap[fn], scale=1, pad_x=8, pad_y=6) for fn in seq]
        save_gif(f1, out_val_dir / f"walk_{label}_1x.gif")

    # 4x combinado lado a lado
    combo = []
    for fn in seq:
        a = render_on_tile(primary[fn], scale=4, pad_x=10, pad_y=8)
        b = render_on_tile(mirror[fn], scale=4, pad_x=10, pad_y=8)
        c = Image.new("RGBA", (a.width + b.width + 16, a.height + 30), BG_DARK)
        c.alpha_composite(a, (0, 26))
        c.alpha_composite(b, (a.width + 16, 26))
        d = ImageDraw.Draw(c)
        fl = load_font(14)
        d.text((14, 6), f"{p_up} ({fn})", fill=TXT_ACCENT, font=fl)
        d.text((a.width + 30, 6), f"{m_up} espejo ({fn})", fill=TXT_ACCENT, font=fl)
        combo.append(c)
    save_gif(combo, out_val_dir / f"walk_{recipe_key}_4x.gif")


def main() -> None:
    parser = argparse.ArgumentParser(description="Genera laminas y GIFs de validacion Slacker U.")
    parser.add_argument(
        "--character",
        choices=("hombre_base", "mujer_base"),
        default="hombre_base",
        help="Personaje modular a validar (default: hombre_base).",
    )
    parser.add_argument(
        "--recipe",
        choices=("se_sw", "ne_nw"),
        default="se_sw",
        help="Par diagonal a validar (default: se_sw).",
    )
    args = parser.parse_args()

    out_val_dir = VAL_DIR if args.character == "hombre_base" else VAL_DIR / args.character
    out_val_dir.mkdir(parents=True, exist_ok=True)
    recipe_path = MOD_ROOT / "recipes" / f"{args.character}_{args.recipe}.json"
    recipe = json.loads(recipe_path.read_text(encoding="utf-8"))
    p_mod = make_modules_sheet(recipe, args.recipe, out_val_dir)
    p_walk = make_walk_sheet(recipe, args.recipe, out_val_dir)
    make_gifs(recipe, args.recipe, out_val_dir)
    print(f"Sheets: {p_mod}, {p_walk}")
    print(f"GIFs creados en {out_val_dir}")


if __name__ == "__main__":
    main()
