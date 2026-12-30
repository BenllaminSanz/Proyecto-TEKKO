"""Tabla de despacho de interacciones de mundo para Slacker U.

Extraído de world.py para mantener _interact_with modular y extensible
de cara al Capítulo 2+ (nuevos muebles, NPCs y roles interactivos).
"""

from __future__ import annotations

import random
from typing import Any, Callable

from .constants import (
    BARISTA_MAX_SHIFTS_PER_DAY,
    DEADLINE_DAY,
    UI_RED,
)


def _interact_door(game: Any, obj: dict) -> None:
    game.room_id = obj["target_room"]
    game.px = float(obj["target_x"])
    game.py = float(obj["target_y"])
    game.active_bark_npc = None
    game.active_bark_ttl = 0.0
    game.camera_focus_target = None
    game.camera_pos = None
    game.camera_smooth_active = False
    game._sync_npc_schedules()
    game._get_room_visual(game.room_id)
    game.room_flash_ttl = 1.8
    game._check_room_events()


def _interact_dog(game: Any, _obj: dict) -> None:
    game._start_tuesday_dog_event()


def _build_npc_special_choice(game: Any, npc_id: str) -> dict[str, Any] | None:
    if npc_id == "maya" and game.can_trigger_route2_nerd():
        return {
            "text": "Entregar proyecto con Club Nerd (Final 2)",
            "reply": (
                "¡Rúbrica verificada y bibliografía sin Wikipedia! Con nuestras gráficas y tu borrador, "
                "el Prof. Salgado va a sospechar… pero no tendrá excusa para no ponernos 10."
            ),
            "effects": {"trigger_ending": "ruta2_nerd"},
        }
    if npc_id == "bruno" and game.can_trigger_route3_espresso():
        return {
            "text": "Cerrar entrega gourmet con Ensayo (Final 3)",
            "reply": (
                "¡Paz, espresso y un ensayo legendario maquillado con aroma a grano tostado! "
                "Cuando 'El Filtro' abra esto junto a su café doble, nos gradúa por aplausos."
            ),
            "effects": {"trigger_ending": "ruta3_espresso"},
        }
    if npc_id in ("leo", "valeria") and game.can_trigger_route4_slacker():
        return {
            "text": "Activar excusa VIP legendaria (Final 4)",
            "reply": (
                "¡El plan maestro está listo! Con el Pase VIP, la distracción de Leo y el chisme "
                "estratégico de Valeria, Salgado va a firmar de recibido sin abrir el PDF."
            ),
            "effects": {"trigger_ending": "ruta4_slacker"},
        }
    return None


def _salgado_greeting(game: Any) -> str:
    hw = game.stats.get("homework", 0)
    if hw >= 100:
        return (
            "¡Milagro en el campus! Me aparece su archivo al 100%. "
            "Vaya a su laptop en Cuarto 204 y súbalo antes de las 18:00."
        )
    if hw >= 50:
        return (
            f"Lleva {hw}% de avance. No es pésimo, pero tampoco se confíe: "
            "el miércoles a las 18:00 no hay prórroga."
        )
    if hw > 0:
        return f"¿Solo {hw}% del ensayo? Con ese ritmo nos vemos muy pronto en el extraordinario."
    return "0% de avance en 'Ensayo_FINAL_v1.docx'. ¿Piensa entregar su nombre en fuente 72?"


def _interact_npc(game: Any, obj: dict) -> None:
    npc_id = obj["id"]
    game.active_npc_id = npc_id
    game.active_bark_npc = None
    game.active_bark_ttl = 0.0
    talked_list = game.flags.setdefault("talked_npcs", [])
    if isinstance(talked_list, list) and npc_id not in talked_list:
        talked_list.append(npc_id)
    day_key = f"{game.day_index}:{npc_id}"
    talked = game.flags.setdefault("npc_talked_days", {})
    dlgs = obj.get("dialogues", [])
    dlg = dlgs[min(game.day_index, len(dlgs) - 1)]
    base_choices = [dict(ch) for ch in dlg.get("choices", [])]

    special_choice = _build_npc_special_choice(game, npc_id)

    if npc_id == "bruno":
        shifts_used = int(game.flags.get("daily_uses", {}).get(f"{game.day_index}:barista_shift", 0))
        shifts_left = max(0, BARISTA_MAX_SHIFTS_PER_DAY - shifts_used)
        already_chatted = bool(talked.get(day_key))
        for ch in base_choices:
            eff = ch.get("effects", {})
            if "start_minigame" in eff:
                suffix = f" ({shifts_left}/2 hoy)" if shifts_left > 0 else " (Agotado hoy)"
                ch["text"] = str(ch["text"]) + suffix
            elif "open_shop" not in eff and already_chatted:
                ch["text"] = str(ch["text"]) + " (Ya charlamos hoy)"
                ch["is_cooldown"] = True

    has_functional = any(
        "start_minigame" in ch.get("effects", {}) or "open_shop" in ch.get("effects", {})
        for ch in base_choices
    )
    game.pending_post_dialogue = None
    if not has_functional and talked.get(day_key):
        if special_choice is not None:
            game.dialogue_text = "Tienes todo listo para cerrar el Capitulo 1!"
            game.dialogue_choices = [special_choice]
            game.dialogue_stage = "choices"
            game.dialogue_cursor = 0
            game.mode = "dialogue"
            return
        game.dialogue_text = str(
            obj.get(
                "cooldown_reply",
                "Ya platicamos hoy! Sigue dandole a la tarea y manana seguimos.",
            )
        )
        game.dialogue_choices = []
        game.dialogue_stage = "reply"
        game.dialogue_cursor = 0
        game.mode = "dialogue"
        return

    if special_choice is not None:
        base_choices.append(special_choice)
    game.dialogue_text = _salgado_greeting(game) if npc_id == "salgado" else dlg["greeting"]
    game.dialogue_choices = base_choices
    game.dialogue_stage = "choices"
    game.dialogue_cursor = 0
    game.mode = "dialogue"


def _handle_fridge(game: Any, _obj: dict) -> None:
    game.open_fridge()


def _handle_wardrobe(game: Any, _obj: dict) -> None:
    game.open_wardrobe()


def _handle_shop(game: Any, obj: dict) -> None:
    game.open_shop(str(obj["open_shop"]))


def _handle_clutter(game: Any, obj: dict) -> None:
    cid = str(obj["clutter_item_id"])
    cost = int(obj.get("clutter_energy_cost", 6))
    ctime = int(obj.get("clutter_time", 5))
    if game.stats["energy"] <= cost:
        game.message_title = "SIN ENERGÍA"
        game.message_text = "Estás demasiado cansado para levantar esto ahora. Descansa o toma un café primero."
        game.mode = "message"
        return
    if not game.add_item(cid, 1):
        game.message_title = "MOCHILA LLENA"
        game.message_text = (
            "No te cabe en la mochila 6x4. Tira la basura que traes en el bote del Cuarto 204 "
            "o acomoda tus cosas antes de recoger más."
        )
        game.mode = "message"
        return
    picked = game.flags.setdefault("picked_clutter", [])
    if isinstance(picked, list) and obj["id"] not in picked:
        picked.append(obj["id"])
    game.message_title = obj["label"].upper()
    game.message_text = str(obj.get("message", "Lo guardas en tu mochila. Tíralo en el bote de basura."))
    game.mode = "message"
    game.apply_effects({"energy": -cost, "hygiene": -2, "time": ctime})


def _handle_trash_bin(game: Any, _obj: dict) -> None:
    trash_entries = [
        e for e in game.backpack_items
        if game.items_by_id.get(e["item_id"], {}).get("category") == "trash"
    ]
    if not trash_entries:
        picked = game.flags.get("picked_clutter", [])
        game.message_title = "BOTE DE BASURA"
        if isinstance(picked, list) and len(picked) >= 3:
            game.message_text = "¡Tu Cuarto 204 ya brilla! Hasta tu mamá sospecharía que estás estudiando."
        else:
            game.message_text = "No traes basura en la mochila. Recoge las latas, ropa o caja del suelo y vuelve aquí."
        game.mode = "message"
        return
    count_t = len(trash_entries)
    for e in trash_entries:
        game.remove_backpack_uid(int(e["uid"]))
    game.flags["trashed_clutter_count"] = int(game.flags.get("trashed_clutter_count", 0)) + count_t
    eff: dict[str, int] = {"mood": 6 * count_t, "time": 5}
    picked = game.flags.get("picked_clutter", [])
    if isinstance(picked, list) and len(picked) >= 3 and not game.flags.get("dorm_clean"):
        game.flags["dorm_clean"] = True
        eff["mood"] += 10
        eff["charisma"] = 1
        msg = f"¡Tiraste {count_t} cosa(s)! ¡Cuarto 204 limpio por fin! (+1 Carisma, +{eff['mood']} Ánimo)"
    else:
        msg = f"Tiraste {count_t} objeto(s) de basura y liberaste espacio en tu mochila 6x4."
    game.message_title = "BOTE DE BASURA"
    game.message_text = msg
    game.mode = "message"
    game.apply_effects(eff)


def _handle_tekko_console(game: Any, obj: dict) -> None:
    daily_limit = int(obj.get("daily_limit", 2))
    daily_key = f"{game.day_index}:{obj['id']}"
    daily_uses = game.flags.setdefault("daily_uses", {})
    used_today = int(daily_uses.get(daily_key, 0))
    if used_today >= daily_limit:
        game.message_title = obj["label"].upper()
        game.message_text = obj.get("limit_message", "Ya jugaste suficiente hoy!")
        game.mode = "message"
        return
    daily_uses[daily_key] = used_today + 1
    eff_t = dict(obj.get("effects", {"mood": 16, "energy": -6, "time": 25}))
    if game.has_upgrade("cartucho_tekko"):
        eff_t["mood"] = int(eff_t.get("mood", 16)) + 8
    if used_today == 0:
        eff_t["streetwise"] = 1
    game.message_title = obj["label"].upper()
    extra_txt = " (¡con Cartucho Retro!)" if game.has_upgrade("cartucho_tekko") else ""
    game.message_text = str(obj.get("message", "Buena partida en tu TEKKO.")) + extra_txt
    game.mode = "message"
    game.apply_effects(eff_t)


# Roles de mueble evaluados por orden de prioridad antes del flujo genérico
FURNITURE_ROLE_HANDLERS: list[tuple[str, Callable[[Any, dict], None]]] = [
    ("open_fridge", _handle_fridge),
    ("open_wardrobe", _handle_wardrobe),
    ("clutter_item_id", _handle_clutter),
    ("is_trash_bin", _handle_trash_bin),
    ("is_tekko_console", _handle_tekko_console),
    ("open_shop", _handle_shop),
]


def _interact_furniture(game: Any, obj: dict) -> None:
    if (bool(obj.get("submit_action")) or obj.get("id") == "my_desk") and game.stats["homework"] >= 100:
        game.pending_submit_message = obj.get("submit_message")
        game.confirm_submit_cursor = 0
        game.toasts.clear()
        game.mode = "confirm_submit"
        return

    for role_key, handler in FURNITURE_ROLE_HANDLERS:
        if obj.get(role_key):
            handler(game, obj)
            return

    stock_limit = int(obj.get("stock_limit", 0))
    stock_uses = game.flags.setdefault("stock_uses", {})
    if stock_limit > 0 and int(stock_uses.get(obj["id"], 0)) >= stock_limit:
        game.message_title = obj["label"].upper()
        game.message_text = obj.get(
            "limit_message",
            "Ya no queda nada aqui. Busca en la cafeteria!",
        )
        game.mode = "message"
        return

    daily_limit = int(obj.get("daily_limit", 0))
    daily_key = f"{game.day_index}:{obj['id']}"
    daily_uses = game.flags.setdefault("daily_uses", {})
    if daily_limit > 0 and int(daily_uses.get(daily_key, 0)) >= daily_limit:
        game.message_title = obj["label"].upper()
        game.message_text = obj.get(
            "limit_message",
            "Ya usaste esto por hoy. Vuelve manana!",
        )
        game.mode = "message"
        return

    effects = obj.get("effects", {})
    is_study = (
        bool(obj.get("is_study"))
        or obj.get("id") in ("my_desk", "cafe_table_1", "cafe_table_2")
        or int(effects.get("homework", 0)) > 0
    )
    if is_study and game.stats["homework"] < 100 and game.stats["hunger"] <= 0:
        game.message_title = "¡MUCHA HAMBRE!"
        game.message_text = "¡Mucha hambre! Come algo antes de estudiar."
        game.mode = "message"
        return
    if is_study and game.stats["homework"] < 100 and game.stats["hunger"] <= 10 and game.stats["mood"] <= 10:
        game.message_title = "NO TE CONCENTRAS!"
        game.message_text = (
            "Con hambre extrema y animo en cero solo miras el cursor parpadear. "
            "Come algo o despejate primero!"
        )
        game.mode = "message"
        return

    once_flag = obj.get("once_flag")
    if once_flag:
        if game.flags.get(str(once_flag)):
            game.message_title = obj["label"].upper()
            game.message_text = obj.get("repeat_message", obj.get("message", "Nada nuevo por aqui."))
            game.mode = "message"
            game.advance_time(5)
            return
        game.flags[str(once_flag)] = True

    if obj.get("sleep_mode"):
        game.sleep_bed_obj = obj
        game.sleep_cursor = 1 if (game.minutes >= 20 * 60 and game.day_index < DEADLINE_DAY) else 0
        game.mode = "sleep_menu"
        return

    cost = int(obj.get("cost", 0))
    extra_popup: list[tuple[str, str, tuple[int, int, int]]] | None = None
    if cost > 0:
        if game.stats["money"] < cost:
            game.message_title = obj["label"].upper()
            game.message_text = (
                f"Necesitas ${cost} para esto y solo traes ${game.stats['money']}. "
                "Habla con Bruno en la cafeteria para ganar monedas!"
            )
            game.mode = "message"
            return
        game.stats["money"] -= cost
        extra_popup = [("hud_dollar", f"-${cost}", UI_RED)]

    if stock_limit > 0:
        stock_uses[obj["id"]] = int(stock_uses.get(obj["id"], 0)) + 1

    if daily_limit > 0:
        daily_uses[daily_key] = int(daily_uses.get(daily_key, 0)) + 1

    msg_text = obj.get("message", "Listo!")
    chosen_effects = dict(effects)
    if obj.get("id") == "my_desk" and game.has_upgrade("pc_gamer"):
        chosen_effects["homework"] = int(chosen_effects.get("homework", 9)) + 3
        chosen_effects["time"] = max(30, int(chosen_effects.get("time", 105)) - 15)
        msg_text += " (PC Gamer: +3% tarea, -15 min)"
    lucky_flag = obj.get("lucky_flag")
    if lucky_flag and not game.flags.get(str(lucky_flag)):
        if random.random() < float(obj.get("lucky_chance", 0.25)):
            game.flags[str(lucky_flag)] = True
            chosen_effects = obj.get("lucky_effects", effects)
            msg_text = obj.get("lucky_message", msg_text)

    game.message_title = obj["label"].upper()
    game.message_text = msg_text
    game.mode = "message"
    game.apply_effects(chosen_effects, is_study=is_study, extra_popup_items=extra_popup)


INTERACT_HANDLERS: dict[str, Callable[[Any, dict], None]] = {
    "door": _interact_door,
    "dog": _interact_dog,
    "npc": _interact_npc,
    "furniture": _interact_furniture,
}


def dispatch_interaction(game: Any, kind: str, obj: dict) -> None:
    """Despacha la interacción con un objeto del mundo según su tipo."""
    handler = INTERACT_HANDLERS.get(kind)
    if handler is not None:
        handler(game, obj)
