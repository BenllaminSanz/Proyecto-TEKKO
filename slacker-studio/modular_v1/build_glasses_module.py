#!/usr/bin/env python3
"""Genera exclusivamente el modulo editable acc_glasses ({se,ne}_glasses.png)
en 40x72, paleta oficial 42 colores, alfa binario {0,255}, sin tocar los
sprites ya pulidos de Bruno o Prof. Salgado.
"""
from __future__ import annotations

from pathlib import Path
from typing import List, Tuple

from PIL import Image

W, H = 40, 72
ROOT = Path(__file__).resolve().parent.parent
PALETTE_HEX_FILE = ROOT / "fase0_base" / "slacker_u_paleta_42.hex"
OUT_DIR = ROOT / "modular_v1" / "modules" / "hombre_base" / "variants" / "acc_glasses"


def load_palette() -> List[Tuple[int, int, int]]:
    colors: List[Tuple[int, int, int]] = []
    for line in PALETTE_HEX_FILE.read_text(encoding="utf-8").splitlines():
        s = line.strip().lstrip("#")
        if len(s) == 6:
            colors.append((int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)))
    if len(colors) != 42:
        raise ValueError(f"Se esperaban 42 colores, se leyeron {len(colors)}")
    return colors


PAL = load_palette()
PAL_SET = set(PAL)


def px(idx: int) -> Tuple[int, int, int, int]:
    r, g, b = PAL[idx]
    return (r, g, b, 255)


def validate_and_save(im: Image.Image, path: Path) -> None:
    p = im.load()
    opaque = 0
    for y in range(H):
        for x in range(W):
            r, g, b, a = p[x, y]
            assert a in (0, 255), f"{path}: alfa no binario {a} en ({x},{y})"
            if a == 255:
                assert (r, g, b) in PAL_SET, f"{path}: color fuera de paleta {(r,g,b)} en ({x},{y})"
                opaque += 1
    assert opaque > 0, f"{path}: vacio"
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, format="PNG")


def main() -> None:
    # SE: montura fina y abierta sobre los ojos (no tapa pupilas 20..21/24..25 ni toca bigote y=18)
    se = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ps = se.load()
    # Barra superior izq y der (y=15)
    for x in (19, 20, 21, 24, 25, 26):
        ps[x, 15] = px(0)
    # Patilla lateral izquierda (y=16, x=16..18)
    for x in (16, 17, 18):
        ps[x, 16] = px(0)
    # Marco exterior izq (x=19) y der (x=26), puente central (x=22..23)
    ps[19, 16] = px(0)
    ps[19, 17] = px(25)
    ps[22, 16] = px(0)
    ps[23, 16] = px(0)
    ps[26, 16] = px(0)
    ps[26, 17] = px(25)
    validate_and_save(se, OUT_DIR / "se" / "se_glasses.png")

    # NE: patillas discretas en los costados
    ne = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pn = ne.load()
    for x in (14, 15, 25, 26):
        pn[x, 16] = px(0)
    validate_and_save(ne, OUT_DIR / "ne" / "ne_glasses.png")

    print(f"[OK] Generados se_glasses.png y ne_glasses.png en {OUT_DIR}")


if __name__ == "__main__":
    main()
