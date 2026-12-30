"""Constantes, paletas UI, metadatos y tipos base del motor Slacker U."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol

from .art_surface import PixelSurface


SCREEN_W = 640
SCREEN_H = 480
DAYS = ("LUN", "MAR", "MIE")
DEADLINE_DAY = 2
DEADLINE_MINUTES = 18 * 60
DAY_START_MINUTES = 8 * 60 + 30
LOW_ENERGY_THRESHOLD = 25
LOW_HUNGER_THRESHOLD = 25
LOW_MOOD_THRESHOLD = 25
LOW_HYGIENE_THRESHOLD = 20
WALK_CLOCK_SECONDS_PER_MIN = 8.0
WALK_FITNESS_SECONDS = 35.0
SLOT_COUNT = 3
BARISTA_DURATION = 45.0
BARISTA_MAX_SHIFTS_PER_DAY = 2
BARISTA_MAX_TIP = 3
BARISTA_MAX_PAY_PER_SHIFT = 45
BACKPACK_COLS = 6
BACKPACK_ROWS = 4
MAX_PLAYER_SNACKS = 4
FRIDGE_MAX_PER_ITEM = 10
FRIDGE_MAX_TOTAL = 24
PHONE_TABS: tuple[str, ...] = ("messages", "stats", "relations", "backpack", "map", "options")
PHONE_TAB_ICONS: tuple[str, ...] = (
    "tab_messages",
    "tab_stats",
    "tab_relations",
    "tab_backpack",
    "tab_map",
    "tab_options",
)
PHONE_TAB_TITLES: tuple[str, ...] = (
    "MENSAJES",
    "ESTADÍSTICAS",
    "RELACIONES Y TRIBUS",
    "MOCHILA",
    "MAPA GENERAL",
    "SISTEMA",
)

# Mapa General de 5 zonas y 14 áreas (Cap. 1 activas: 7; resto visible en gris)
WORLD_MAP_ZONES: tuple[dict[str, Any], ...] = (
    {
        "id": "residencia",
        "name": "RESIDENCIA ESTUDIANTIL",
        "short": "Residencia",
        "rect": (10, 12, 102, 86),
        "color": (184, 96, 68),
        "areas": (
            {"id": "cuarto_204", "name": "Cuarto 204", "room_id": "dorm", "spawn": (3.0, 3.0), "unlock_chapter": 1, "desc": "Tu base: cama, laptop, mini-refri, armario y consola."},
            {"id": "pasillo", "name": "Pasillo", "room_id": "hallway", "spawn": (5.5, 2.0), "unlock_chapter": 1, "desc": "Pasillo largo con entrada al baño y Bodega (Cap. 3+)."},
            {"id": "bano_compartido", "name": "Baño Compartido", "room_id": "bathroom", "spawn": (3.0, 3.0), "unlock_chapter": 1, "desc": "Regadera (Higiene) y lavabo con espejo (+Carisma)."},
            {"id": "azotea", "name": "Azotea", "room_id": None, "spawn": None, "unlock_chapter": 2, "desc": "Pláticas y eventos nocturnos (se abre en Cap. 2+)."},
        ),
    },
    {
        "id": "campus",
        "name": "CAMPUS CENTRAL",
        "short": "Campus",
        "rect": (116, 48, 98, 110),
        "color": (86, 166, 82),
        "areas": (
            {"id": "explanada", "name": "Explanada / Patio", "room_id": "quad", "spawn": (4.5, 4.5), "unlock_chapter": 1, "desc": "Plaza central con tribus, banca y tablón de Salgado."},
            {"id": "cafeteria", "name": "Cafetería", "room_id": "cafe", "spawn": (1.5, 4.0), "unlock_chapter": 1, "desc": "El Grano Tostado: tienda, café y trabajo de Barista."},
            {"id": "biblioteca", "name": "Biblioteca", "room_id": "library", "spawn": (4.0, 4.0), "unlock_chapter": 1, "desc": "Estudio a fondo, APA 9.ª ed. (+Intelecto) y Asesor C3+."},
            {"id": "salon_clases", "name": "Salón de Clases", "room_id": None, "spawn": None, "unlock_chapter": 2, "desc": "Bloque matutino con Prof. Salgado (se abre en Cap. 2+)."},
        ),
    },
    {
        "id": "deportiva",
        "name": "ZONA DEPORTIVA",
        "short": "Deportiva",
        "rect": (218, 12, 102, 86),
        "color": (72, 134, 198),
        "areas": (
            {"id": "gimnasio", "name": "Gimnasio", "room_id": None, "spawn": None, "unlock_chapter": 2, "desc": "Entrenamiento de Fitness (se abre en Cap. 2+)."},
            {"id": "canchas", "name": "Canchas", "room_id": None, "spawn": None, "unlock_chapter": 2, "desc": "Actividad física y Populares (se abre en Cap. 2+)."},
            {"id": "gradas", "name": "Gradas", "room_id": None, "spawn": None, "unlock_chapter": 2, "desc": "Reunión de Emos y eventos (se abre en Cap. 2+)."},
        ),
    },
    {
        "id": "avenida",
        "name": "AVENIDA COMERCIAL",
        "short": "Av. Comercial",
        "rect": (10, 195, 146, 74),
        "color": (214, 118, 48),
        "areas": (
            {"id": "tienda_baratijas", "name": "Tienda de Baratijas", "room_id": "baratijas", "spawn": (4.0, 4.0), "unlock_chapter": 1, "desc": "Patineta, bici, pósters y cartuchos TEKKO."},
            {"id": "local_friki", "name": "Local Friki", "room_id": None, "spawn": None, "unlock_chapter": 2, "desc": "Arcade, cómics y Frikis (se abre en Cap. 2+)."},
        ),
    },
    {
        "id": "bulevar",
        "name": "EL BULEVAR",
        "short": "El Bulevar",
        "rect": (174, 195, 146, 74),
        "color": (126, 78, 152),
        "areas": (
            {"id": "bar_sotano", "name": "Bar \"El Sótano\"", "room_id": None, "spawn": None, "unlock_chapter": 3, "desc": "Bartender y Fiesteros (se abre en Cap. 3+)."},
            {"id": "edificio_abandonado", "name": "Edificio Abandonado", "room_id": None, "spawn": None, "unlock_chapter": 4, "desc": "Fiesta clandestina (se abre en Cap. 4+)."},
        ),
    },
)

WORLD_MAP_ADJACENCY: dict[str, tuple[str, ...]] = {
    "residencia": ("campus", "avenida"),
    "campus": ("residencia", "deportiva", "avenida", "bulevar"),
    "deportiva": ("campus", "bulevar"),
    "avenida": ("residencia", "campus", "bulevar"),
    "bulevar": ("campus", "deportiva", "avenida"),
}

ATTR_LABELS: tuple[tuple[str, str, tuple[int, int, int]], ...] = (
    ("intellect", "INT", (72, 168, 224)),
    ("charisma", "CAR", (228, 92, 152)),
    ("streetwise", "COL", (242, 168, 48)),
    ("fitness", "FIT", (72, 198, 98)),
)

# Personalización de personaje (Creador al iniciar nueva partida + Armario)
PLAYER_GENDERS: tuple[tuple[str, str], ...] = (
    ("hombre", "Hombre"),
    ("mujer", "Mujer"),
)
PLAYER_NAME_PRESETS: dict[str, tuple[str, ...]] = {
    "hombre": ("Alex", "Mateo", "Diego", "Santi", "Fer", "Lalo", "Nico"),
    "mujer": ("Alex", "Sofi", "Camila", "Vale", "Dany", "Majo", "Fer"),
}
PLAYER_SKIN_PRESETS: tuple[tuple[str, tuple[int, int, int]], ...] = (
    ("Natural", (232, 210, 130)),
    ("Claro Alt.", (255, 209, 213)),
    ("Trigueño", (218, 177, 99)),
    ("Moreno", (206, 146, 72)),
    ("Oscuro", (162, 109, 63)),
)
PLAYER_HAIR_STYLES: tuple[tuple[str, str], ...] = (
    ("messy", "Despeinado"),
    ("spiky", "Puntas"),
    ("beanie", "Gorro"),
    ("bob", "Melena Bob"),
    ("ponytail", "Coleta"),
)
PLAYER_HAIR_COLORS: tuple[tuple[str, tuple[int, int, int]], ...] = (
    ("Castaño", (110, 76, 48)),
    ("Negro", (44, 30, 49)),
    ("Rubio", (218, 177, 99)),
    ("Pelirrojo", (222, 93, 58)),
    ("Azul Indie", (51, 136, 222)),
    ("Rosa Pop", (200, 120, 175)),
    ("Verde Punk", (38, 133, 76)),
    ("Morado Emo", (140, 120, 165)),
)
PLAYER_TOP_COLORS: tuple[tuple[str, tuple[int, int, int]], ...] = (
    ("Original", (38, 133, 76)),
    ("Verde Campus", (38, 133, 76)),
    ("Coral Pop", (222, 93, 58)),
    ("Azul Varsity", (51, 136, 222)),
    ("Rojo Urbano", (236, 39, 63)),
    ("Vino Preppy", (154, 77, 118)),
    ("Rosa Pastel", (255, 162, 172)),
    ("Morado Retro", (140, 120, 165)),
)
PLAYER_BOTTOM_COLORS: tuple[tuple[str, tuple[int, int, int]], ...] = (
    ("Original", (56, 89, 179)),
    ("Mezclilla", (56, 89, 179)),
    ("Índigo", (94, 91, 140)),
    ("Carbón", (44, 30, 49)),
    ("Khaki", (162, 109, 63)),
    ("Borgoña", (107, 38, 67)),
)
PLAYER_ACCESSORIES: tuple[tuple[str, str], ...] = (
    ("none", "Ninguno"),
    ("glasses", "Lentes"),
    ("shades", "Lentes Oscuros"),
)
PLAYER_OUTFITS: tuple[dict[str, Any], ...] = (
    {
        "id": "slacker_classic",
        "name": "Clásico Remaster",
        "desc": "El look insignia remasterizado de tu personaje.",
        "outfit": "hoodie",
        "top_color_idx": 0,
        "bottom_color_idx": 0,
        "accessory_idx": 0,
        "shirt_color": (38, 133, 76),
        "accent_color": (246, 232, 224),
        "pants_color": (56, 89, 179),
        "shoe_color": (222, 206, 237),
        "glasses": False,
    },
    {
        "id": "campus_varsity",
        "name": "Chamarra Campus",
        "desc": "Azul universitario clásico de pasillo.",
        "outfit": "varsity",
        "top_color_idx": 3,
        "bottom_color_idx": 3,
        "accessory_idx": 0,
        "shirt_color": (51, 136, 222),
        "accent_color": (243, 168, 51),
        "pants_color": (44, 30, 49),
        "shoe_color": (255, 255, 255),
        "glasses": False,
    },
    {
        "id": "preppy_vino",
        "name": "Look Preppy",
        "desc": "Da buena impresión frente al Prof. Salgado.",
        "outfit": "sweater",
        "top_color_idx": 5,
        "bottom_color_idx": 4,
        "accessory_idx": 1,
        "shirt_color": (154, 77, 118),
        "accent_color": (232, 210, 130),
        "pants_color": (162, 109, 63),
        "shoe_color": (110, 76, 48),
        "glasses": True,
    },
    {
        "id": "urban_red",
        "name": "Urbano Rojo",
        "desc": "Fresco para cruzar la Explanada con estilo.",
        "outfit": "tshirt",
        "top_color_idx": 4,
        "bottom_color_idx": 1,
        "accessory_idx": 0,
        "shirt_color": (236, 39, 63),
        "accent_color": (246, 232, 224),
        "pants_color": (56, 89, 179),
        "shoe_color": (222, 206, 237),
        "glasses": False,
    },
    {
        "id": "pastel_lofi",
        "name": "Pastel Lofi",
        "desc": "Vibra relajada de cafetería y estudio.",
        "outfit": "hoodie",
        "top_color_idx": 6,
        "bottom_color_idx": 2,
        "accessory_idx": 0,
        "shirt_color": (255, 162, 172),
        "accent_color": (246, 232, 224),
        "pants_color": (94, 91, 140),
        "shoe_color": (255, 255, 255),
        "glasses": False,
    },
    {
        "id": "retro_80s",
        "name": "Look Retro 80s",
        "desc": "Morado con lentes oscuros digno de TEKKO.",
        "outfit": "varsity",
        "top_color_idx": 7,
        "bottom_color_idx": 3,
        "accessory_idx": 2,
        "shirt_color": (140, 120, 165),
        "accent_color": (109, 234, 214),
        "pants_color": (44, 30, 49),
        "shoe_color": (243, 168, 51),
        "glasses": True,
    },
)
CHAR_KB_ROWS: tuple[tuple[str, ...], ...] = (
    ("A", "B", "C", "D", "E", "F", "G", "H", "I", "J"),
    ("K", "L", "M", "N", "O", "P", "Q", "R", "S", "T"),
    ("U", "V", "W", "X", "Y", "Z", "1", "2", "3", "4"),
    ("5", "6", "7", "8", "9", "0", "ESP", "BORR", "OK", "CLR"),
)

# Segmentos LCD 7-segmentos: (a, b, c, d, e, f, g)
_LCD_SEGMENTS: dict[str, tuple[int, ...]] = {
    "0": (1, 1, 1, 1, 1, 1, 0),
    "1": (0, 1, 1, 0, 0, 0, 0),
    "2": (1, 1, 0, 1, 1, 0, 1),
    "3": (1, 1, 1, 1, 0, 0, 1),
    "4": (0, 1, 1, 0, 0, 1, 1),
    "5": (1, 0, 1, 1, 0, 1, 1),
    "6": (1, 0, 1, 1, 1, 1, 1),
    "7": (1, 1, 1, 0, 0, 0, 0),
    "8": (1, 1, 1, 1, 1, 1, 1),
    "9": (1, 1, 1, 1, 0, 1, 1),
}

# Paleta retro PDA / Crazy Campus para HUD superior y telefono
HUD_ORANGE_TOP = (250, 128, 36)
HUD_ORANGE_MID = (242, 106, 22)
HUD_ORANGE_BOT = (198, 70, 12)
HUD_ORANGE_DARK = (128, 38, 8)
PDA_BEZEL_OUT = (16, 20, 32)
PDA_BEZEL_LIGHT = (194, 204, 218)
PDA_BEZEL_MID = (152, 166, 186)
PDA_BEZEL_SH = (108, 122, 144)
PDA_BLUE = (44, 92, 224)
PDA_BLUE_DARK = (26, 56, 146)
PDA_TAB_BG = (232, 226, 206)
PDA_SCREEN_BG = (238, 240, 245)
PDA_CARD_BG = (252, 252, 255)
PDA_CARD_BORDER = (164, 174, 192)
PDA_INK = (22, 26, 38)
PDA_INK_SOFT = (74, 84, 104)
PDA_HEADER_SLATE = (92, 120, 134)
PDA_HEADER_PINK = (182, 114, 148)
PDA_ORANGE_CARD = (252, 144, 34)
PDA_ORANGE_CARD_SEL = (255, 176, 58)
BARISTA_INPUT_MAP: dict[str, str] = {
    "DPAD_UP": "coffee",
    "X": "coffee",
    "DPAD_DOWN": "donut",
    "B": "donut",
    "DPAD_LEFT": "ice",
    "Y": "ice",
    "DPAD_RIGHT": "milk",
    "A": "milk",
}
BARISTA_LABELS: dict[str, str] = {
    "coffee": "CAFE",
    "milk": "LECHE",
    "donut": "DONA",
    "ice": "HIELO",
}

ENDINGS_META: dict[str, dict[str, Any]] = {
    "ruta1_milagro": {
        "id": "ruta1_milagro",
        "title": "FINAL 1: MILAGRO APLICADO",
        "subtitle": "La ruta correcta (y la más sufrida)",
        "medal": "Estudiante de Hierro",
        "description": (
            "Completaste las 30 páginas del ensayo del Prof. Salgado a punta de café, "
            "estudio y desvelos. 'El Filtro' revisó dos veces el APA y casi llora de orgullo."
        ),
        "color": (108, 214, 134),
        "carryover_bonus": "+1 Intelecto y +$15 beca inicial en Cap. 2",
    },
    "ruta2_nerd": {
        "id": "ruta2_nerd",
        "title": "FINAL 2: SOCIO DEL CLUB NERD",
        "subtitle": "El poder de la amistad con gráficas",
        "medal": "Cerebro Prestado",
        "description": (
            "Te ganaste a Maya y al Club de Estudio. Con su rúbrica secreta y tu borrador, "
            "el Prof. Salgado lo leyó en silencio y murmuró: 'Demasiado decente… sospechoso, pero 10.'"
        ),
        "color": (104, 204, 232),
        "carryover_bonus": "+1 Intelecto y +10 rep. Nerds en Cap. 2",
    },
    "ruta3_espresso": {
        "id": "ruta3_espresso",
        "title": "FINAL 3: MAGNATE DEL ESPRESSO",
        "subtitle": "Economía creativa del campus",
        "medal": "Barista Ejecutivo",
        "description": (
            "Entre turnos de Barista con Bruno, propinas y el Ensayo Reciclado bien maquillado, "
            "entregaste una joya con aroma a grano tostado. Hasta Salgado pidió su café doble."
        ),
        "color": (248, 204, 72),
        "carryover_bonus": "+$20 propinas guardadas y +10 Hippies en Cap. 2",
    },
    "ruta4_slacker": {
        "id": "ruta4_slacker",
        "title": "FINAL 4: LEYENDA SLACKER",
        "subtitle": "Cero estudio, 100% carisma",
        "medal": "Maestro del Caos",
        "description": (
            "Con el Pase VIP, el plan maestro de Leo y la labia de Valeria, "
            "'El Filtro' firmó de recibido sin abrir el archivo. Pasaste directo al salón de la fama."
        ),
        "color": (236, 112, 156),
        "carryover_bonus": "+1 Colmillo, +1 Carisma y +10 Slackers en Cap. 2",
    },
    "final5_reprobado": {
        "id": "final5_reprobado",
        "title": "FINAL 5: REPROBADO",
        "subtitle": "Se acabó el tiempo (MIE 18:00)",
        "medal": "Nos Vemos en Extra",
        "description": (
            "El reloj marcó el miércoles a las 18:00 y tu portal seguía con 'Ensayo_FINAL_v1.docx' "
            "en blanco. El Prof. Salgado te espera sonriendo en el extraordinario."
        ),
        "color": (232, 92, 92),
        "carryover_bonus": "+1 Colmillo por sobrevivir al extraordinario en Cap. 2",
    },
}

DIRECTIONS_8: tuple[str, ...] = ("N", "NE", "E", "SE", "S", "SW", "W", "NW")
_SCREEN_DIR_TO_FACING: dict[tuple[int, int], str] = {
    (0, -1): "N",
    (1, -1): "NE",
    (1, 0): "E",
    (1, 1): "SE",
    (0, 1): "S",
    (-1, 1): "SW",
    (-1, 0): "W",
    (-1, -1): "NW",
}
_WALK_CYCLE_4: tuple[int, ...] = (1, 2, 3, 2)
WALK_STEP_INTERVAL = 0.11

# Huella real en tiles (ancho gx, fondo gy) de cada mueble — coincide con pixel_art.py
FURNITURE_FOOTPRINTS: dict[str, tuple[float, float]] = {
    "bed": (1.85, 0.92),
    "desk": (1.35, 0.80),
    "fridge": (0.74, 0.74),
    "vending": (0.88, 0.72),
    "couch": (1.75, 0.88),
    "cafe_table": (0.96, 0.96),
    "coffee_counter": (1.96, 0.84),
    "bench": (1.45, 0.62),
    "tree": (0.52, 0.52),
    "board": (1.15, 0.34),
    "plant": (0.48, 0.48),
    "shower": (0.85, 0.85),
    "sink": (0.80, 0.70),
    "bookshelf": (1.35, 0.65),
    "shop_counter": (1.80, 0.78),
    "wardrobe": (0.76, 0.86),
    "trash_bin": (0.48, 0.48),
    "tekko_console": (0.62, 0.56),
    "clutter_cans": (0.52, 0.44),
    "clutter_clothes": (0.58, 0.46),
    "clutter_box": (0.58, 0.46),
    "dog": (0.52, 0.52),
    "storage_locker": (0.88, 0.42),
    "hall_lockers": (1.54, 0.58),
    "toilet": (0.62, 0.54),
    "towel_rack": (0.58, 0.46),
    "bench_se": (0.62, 1.45),
    "lamp_post": (0.44, 0.44),
    "bush": (0.62, 0.54),
    "study_table": (1.35, 0.86),
    "book_cart": (0.96, 0.52),
    "arcade_cabinet": (0.78, 0.72),
    "thrift_table": (1.24, 0.72),
    "couch_se": (0.86, 1.76),
    "menu_aframe": (0.56, 0.36),
}
PLAYER_HALF = 0.24
NPC_HALF = 0.28

# Paleta UI inspirada en Habbo + TEKKO oscuro legible en pantalla 3.5"
UI_TOP_BG = (20, 26, 38)
UI_TOP_BORDER = (82, 118, 152)
UI_PANEL_BG = (24, 32, 46)
UI_PANEL_ALT = (36, 48, 68)
UI_ACCENT = (248, 204, 72)
UI_CYAN = (104, 204, 232)
UI_GREEN = (108, 214, 134)
UI_PINK = (236, 112, 156)
UI_RED = (232, 92, 92)
UI_ORANGE = (244, 146, 66)
UI_WHITE = (244, 246, 250)
UI_MUTED = (162, 178, 198)
UI_BLACK = (16, 18, 26)
BUBBLE_BG = (250, 250, 246)
BUBBLE_BORDER = (34, 40, 52)


class RenderBackend(Protocol):
    def upload_surface(self, surf: PixelSurface) -> Any: ...
    def destroy_texture(self, handle: Any) -> None: ...
    def clear(self, rgb: tuple[int, int, int]) -> None: ...
    def blit_texture(self, handle: Any, x: int, y: int) -> None: ...
    def fill_rect(self, x: int, y: int, w: int, h: int, rgb: tuple[int, int, int], alpha: int = 255) -> None: ...
    def rect_outline(self, x: int, y: int, w: int, h: int, rgb: tuple[int, int, int]) -> None: ...
    def draw_text(self, text: str, x: int, y: int, rgb: tuple[int, int, int], scale: int = 1, max_x: int = SCREEN_W) -> None: ...
    def draw_ui_text(
        self,
        text: str,
        x: int,
        y: int,
        rgb: tuple[int, int, int],
        size: str = "md",
        max_x: int = SCREEN_W,
        shadow: tuple[int, int, int] | None = None,
    ) -> None: ...
    def present(self) -> None: ...


@dataclass
class InputState:
    up: bool = False
    down: bool = False
    left: bool = False
    right: bool = False
    pressed: set[str] = field(default_factory=set)
    quit_requested: bool = False


@dataclass
class FloatingToast:
    text: str
    color: tuple[int, int, int]
    ttl: float = 2.4


@dataclass
class StatPopup:
    items: list[tuple[str, str, tuple[int, int, int]]]
    ttl: float = 2.8
