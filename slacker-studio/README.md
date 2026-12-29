# Slacker Studio — Motor de Edición de Slacker U

Herramienta local de creación y edición visual para **Slacker U**. Combina un **Estudio de Pixel Art Modular** (personajes `40x72`, bustos `96x112`, minis `12x14` y muebles isométricos con la paleta oficial de 42 colores) y un **Editor de Salas Isométricas** conectado directamente con los datos del juego (`../slacker-u/slacker_u/data/`).

## Cómo abrir el estudio (Windows)

Haz doble clic en [`abrir-editor.bat`](abrir-editor.bat) o ejecuta desde `modular_v1/`:

```powershell
python iniciar_editor.py
```

El servidor local regenera la interfaz web (`editor_slacker_u.html`, ignorada por Git) y la abre en el navegador. Los cambios guardados desde la interfaz escriben los PNG/JSON fuente y pueden sincronizarse directo al juego.

Para sincronizar manualmente todos los personajes y muebles hacia `../slacker-u/slacker_u/data/modular_chars.json`, haz doble clic en [`sincronizar-juego.bat`](sincronizar-juego.bat) o ejecuta:

```powershell
python modular_v1\export_to_game.py --source cli --force-validation
```

## Estructura de carpetas

```text
slacker-studio/
├── abrir-editor.bat          # Lanza el servidor local del estudio web
├── sincronizar-juego.bat     # Exporta módulos/recetas -> slacker-u/slacker_u/data/modular_chars.json
├── fase0_base/               # Paleta oficial de 42 colores (.gpl, .hex, swatch) y plantillas base
├── gen2_hijo2_base/          # Referencias base 40x72 (hombre/mujer)
└── modular_v1/
    ├── iniciar_editor.py     # Servidor HTTP local + API de guardado/exportación/historial
    ├── build_pixel_editor.py # Generador de la interfaz HTML/Canvas del estudio unificado
    ├── room_editor.js        # Editor interactivo de salas isométricas (tiles, muebles, AABB, puertas)
    ├── studio_catalog.py     # Catálogo de capas, variantes, bustos, muebles y salas del juego
    ├── export_to_game.py     # Compilador de PNGs + recetas -> modular_chars.json (compacto)
    ├── compose_sprites.py    # Composición por capas con verificación de paleta oficial
    ├── char_history.py       # Versionado local y tiras de evolución (artefactos locales ignorados en Git)
    ├── apply_editor_export.py# Aplicación por CLI de exportaciones JSON del editor
    ├── build_*_parts.py      # Generadores procedurales de piezas por personaje/base
    ├── build_*_furniture.py  # Generadores de muebles isométricos (dormitorio y campus)
    ├── modules/              # Capas PNG modulares por base y variantes
    ├── furniture/            # Sprites PNG fuente de muebles y assets isométricos
    └── recipes/              # Recetas JSON de personajes y catálogo de muebles
```

## Convenciones técnicas y arte

- **Paleta estricta:** 42 colores oficiales definidos en `fase0_base/slacker_u_paleta_42.hex` y `.gpl`.
- **Dimensiones estándar:** sprites `40x72` sobre losa isométrica `64x32` (proporción 2:1), bustos de diálogo `96x112`, retratos mini `12x14`.
- **Artefactos locales ignorados en Git:** `modular_v1/editor_*.html`, `backups/`, `history/`, `validation/` y `assembled/` se regeneran localmente al usar el estudio o exportar y no ensucian el repositorio.
- **Portabilidad:** todos los scripts usan rutas relativas al repositorio (`../slacker-u`), sin rutas locales fijas.
