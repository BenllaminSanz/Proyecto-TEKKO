"""Fachada de sprites de personajes de Slacker U.

Delega la generación de sprites isométricos 40x72, retratos 64x64,
vistas previas 2x, bustos 96x112 y minis 12x14 al sistema modular
(`art_modular.py`).
"""

from __future__ import annotations

from .art_modular import (
    build_modular_bust,
    build_modular_character_sprites,
    build_modular_mini,
    build_modular_portrait,
    build_modular_preview,
)
from .art_surface import PixelSurface


def _ensure_modular_appearance(appearance: dict) -> dict:
    """Garantiza un `modular_base` válido incluso si llega un dict heredado."""
    if appearance.get("modular_base") in ("hombre_base", "mujer_base"):
        return appearance
    normalized = dict(appearance)
    normalized["modular_base"] = "mujer_base" if appearance.get("gender") == "F" else "hombre_base"
    return normalized


def build_character_sprites(appearance: dict) -> dict[str, list[PixelSurface]]:
    """Genera las 8 direcciones (N, NE, E, SE, S, SW, W, NW) × 4 frames en 40x72."""
    return build_modular_character_sprites(_ensure_modular_appearance(appearance))


def build_character_portrait(appearance: dict) -> PixelSurface:
    """Retrato pixel art 64x64 para la caja de diálogo y relaciones."""
    return build_modular_portrait(_ensure_modular_appearance(appearance))


def build_player_full_preview(
    appearance: dict,
    facing: str = "SE",
    walk_frame: int = 0,
) -> PixelSurface:
    """Vista previa de cuerpo entero del jugador escalada 2x nítida en cualquiera de las 8 direcciones."""
    return build_modular_preview(
        _ensure_modular_appearance(appearance),
        facing=facing,
        walk_frame=walk_frame,
    )


def build_player_bust(appearance: dict) -> PixelSurface:
    """Busto original 96x112 recoloreado para creador de personaje y armario."""
    return build_modular_bust(_ensure_modular_appearance(appearance))


def build_player_mini(appearance: dict) -> PixelSurface:
    """Mini original 12x14 recoloreado para Mapa General y vistas compactas."""
    return build_modular_mini(_ensure_modular_appearance(appearance))
