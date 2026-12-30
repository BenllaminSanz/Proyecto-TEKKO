"""Validacion estructural e integridad referencial de los JSON de Slacker U."""
from __future__ import annotations

from typing import Any

from .constants import WORLD_MAP_ZONES


def validate_game_data(
    rooms_cfg: dict[str, Any],
    npcs_cfg: dict[str, Any],
    items_cfg: dict[str, Any],
) -> list[str]:
    """Valida rooms.json, npcs.json e items.json. Devuelve lista de errores (vacia = OK)."""
    errors: list[str] = []

    rooms = rooms_cfg.get("rooms")
    if not isinstance(rooms, dict) or not rooms:
        errors.append("rooms.json: falta diccionario 'rooms' no vacio")
        return errors

    start_room = rooms_cfg.get("start_room")
    if start_room not in rooms:
        errors.append(f"rooms.json: start_room '{start_room}' no existe en rooms")
    else:
        sp = rooms_cfg.get("start_pos")
        r0 = rooms[start_room]
        if not (isinstance(sp, list) and len(sp) == 2):
            errors.append("rooms.json: start_pos debe ser [x, y]")
        else:
            sx, sy = float(sp[0]), float(sp[1])
            if not (0.0 <= sx <= float(r0.get("width", 0)) and 0.0 <= sy <= float(r0.get("height", 0))):
                errors.append(f"rooms.json: start_pos {sp} fuera de limites de '{start_room}'")

    items_list = items_cfg.get("items", [])
    items_by_id: dict[str, dict[str, Any]] = {}
    shops_known: set[str] = set()
    for it in items_list:
        iid = str(it.get("id", ""))
        if not iid:
            errors.append("items.json: item sin 'id'")
            continue
        if iid in items_by_id:
            errors.append(f"items.json: id duplicado '{iid}'")
        items_by_id[iid] = it
        shop_id = it.get("shop")
        if isinstance(shop_id, str) and shop_id:
            shops_known.add(shop_id)

    for rid, rdata in rooms.items():
        cols = float(rdata.get("width", 0))
        rows = float(rdata.get("height", 0))
        if cols <= 0 or rows <= 0:
            errors.append(f"rooms.json: sala '{rid}' con dimensiones invalidas ({cols}x{rows})")
        for door in rdata.get("doors", []):
            target = door.get("target_room")
            if target not in rooms:
                errors.append(f"rooms.json: puerta en '{rid}' apunta a sala inexistente '{target}'")
                continue
            tr = rooms[target]
            if "target_x" not in door or "target_y" not in door:
                errors.append(f"rooms.json: puerta en '{rid}' hacia '{target}' sin target_x/target_y")
            else:
                tx, ty = float(door["target_x"]), float(door["target_y"])
                if not (0.0 <= tx <= float(tr.get("width", 0)) and 0.0 <= ty <= float(tr.get("height", 0))):
                    errors.append(
                        f"rooms.json: puerta en '{rid}' -> '{target}' target=({tx},{ty}) fuera de limites"
                    )

        for furn in rdata.get("furniture", []):
            clutter_id = furn.get("clutter_item_id")
            if clutter_id and clutter_id not in items_by_id:
                errors.append(
                    f"rooms.json: mueble '{furn.get('id')}' en '{rid}' referencia clutter_item_id inexistente '{clutter_id}'"
                )
            open_shop = furn.get("open_shop")
            if open_shop and open_shop not in shops_known:
                errors.append(
                    f"rooms.json: mueble '{furn.get('id')}' en '{rid}' abre tienda sin items '{open_shop}'"
                )

    tribes = npcs_cfg.get("tribes", {})
    valid_tribes = set(tribes.keys()) | {"Facultad"}
    seen_npcs: set[str] = set()
    for npc in npcs_cfg.get("npcs", []):
        nid = str(npc.get("id", ""))
        if not nid:
            errors.append("npcs.json: NPC sin 'id'")
            continue
        if nid in seen_npcs:
            errors.append(f"npcs.json: NPC duplicado '{nid}'")
        seen_npcs.add(nid)
        tribe = npc.get("tribe")
        if tribe and tribe not in valid_tribes:
            errors.append(f"npcs.json: NPC '{nid}' tiene tribu desconocida '{tribe}'")
        for slot in npc.get("schedule", []):
            sroom = slot.get("room")
            if sroom not in rooms:
                errors.append(f"npcs.json: horario de '{nid}' apunta a sala inexistente '{sroom}'")

    for zone in WORLD_MAP_ZONES:
        for area in zone.get("areas", ()):
            if int(area.get("unlock_chapter", 99)) == 1:
                arid = area.get("room_id")
                if arid not in rooms:
                    errors.append(f"constants.WORLD_MAP_ZONES: area Cap.1 '{area.get('id')}' apunta a '{arid}' inexistente")
                    continue
                spawn = area.get("spawn")
                ar = rooms[arid]
                if not (isinstance(spawn, (list, tuple)) and len(spawn) == 2):
                    errors.append(f"constants.WORLD_MAP_ZONES: area '{area.get('id')}' sin spawn valido")
                else:
                    sx, sy = float(spawn[0]), float(spawn[1])
                    if not (0.0 <= sx <= float(ar.get("width", 0)) and 0.0 <= sy <= float(ar.get("height", 0))):
                        errors.append(f"constants.WORLD_MAP_ZONES: spawn {spawn} fuera de limites en '{arid}'")

    return errors
