# Slacker U

Comedia universitaria isométrica 2D inspirada en *Crazy Campus* (Gameloft, 2007), diseñada con un único código base para ejecutarse tanto en **Windows** (`Tkinter/PIL`) como en la consola **TEKKO ONE** (`640x480`, Python 3.11 + `libSDL2` 2.0.9, ARM32).

> Documento maestro de campaña, capítulos y mecánicas: [`RUTA_DISENO.md`](RUTA_DISENO.md).  
> Motor de edición de personajes, muebles y salas: [`../slacker-studio/`](../slacker-studio/README.md).

## Estado actual (Capítulo 1 — *La Tarea Imposible*)

- **3 salas isométricas conectadas:** Cuarto 204 (dormitorio), Patio Central (campus) y Cafetería *El Grano Tostado*, con caminata en 8 direcciones, orden isométrico por profundidad y colisiones AABB.
- **Arte pixel art modular (`40x72`, bustos `96x112`, minis `12x14`):** paleta oficial de 42 colores, sprites con contorno limpio y 4 orientaciones (`SE/SW/NE/NW`), alimentados desde `slacker_u/data/modular_chars.json` (generado por [`slacker-studio`](../slacker-studio/README.md)).
- **4 personajes / tribus en Cap. 1:** Leo (*Slackers*), Maya (*Nerds*), Bruno (*Hippies*) y Valeria (*Populars*), más el Prof. Rigoberto Salgado ("El Filtro"), con menú social, diálogos de 3 días (`LUN–MIE`) y globos ambientales.
- **Gestión diaria, inventario y minijuego:** barras de Energía (`ENE`), Hambre (`HAM`), Ánimo (`ANI`) y dinero (`$`), mochila `6x4`, mini-refri, teléfono móvil desplazable y trabajo **Barista Exprés**.
- **5 finales del Capítulo 1** y sistema de **guardado v4 con 3 ranuras independientes** (`saves/slot1..3.json`, borrado con confirmación).
- **UI nativa `640x480` 1:1** con tipografía pixel art propia (`ui_font.py`) y soporte de mando `micro_gamepad` (`Start=9`, `Select+Start` salida limpia).

## Arquitectura interna (`slacker_u/`)

`engine.py` y `pixel_art.py` actúan como fachadas sobre módulos temáticos:

- **Lógica y estado:** `constants.py`, `world.py`, `inventory.py`, `minigames.py`, `menus.py`, `saves.py`.
- **Renderizado:** `render_world.py`, `render_phone.py`, `render_overlays.py`, `backends.py`, `ui_font.py`, `font.py`.
- **Arte y assets:** `art_surface.py`, `art_modular.py`, `art_characters.py`, `art_world.py`, `art_icons.py`, `art_ui.py`.
- **Datos JSON:** `data/rooms.json`, `data/npcs.json`, `data/items.json`, `data/modular_chars.json`.

## Cómo jugar en Windows

Haz doble clic en `jugar-en-windows.bat` o ejecuta desde esta carpeta:

```powershell
python .\slacker-u.py --backend windows --scale 2
```

En Windows, al arrancar `slacker-u.py`, el juego comprueba si existen cambios más recientes en `../slacker-studio/` y sincroniza `modular_chars.json` automáticamente.

### Pruebas automatizadas

```powershell
python -m unittest discover -s tests -p "test_*.py"
```

### Controles

| Acción | Windows (teclado) | TEKKO ONE (mando) |
|---|---|---|
| Caminar (8 direcciones) | Flechas o `WASD` | Cruceta o stick izquierdo |
| Interactuar / Aceptar | `Z`, `Enter` o `Espacio` | `A` |
| Cancelar / Cerrar menú | `X` o `Backspace` | `B` |
| Teléfono (tribus, contactos, meta) | `C` o `Tab` | `X` |
| Mochila / Borrar ranura (en menú de slots) | `I` / `V` | `Y` |
| Pausa / Guardar partida | `Esc` o `P` | `Start` |
| Salida rápida a EmulationStation | Cerrar ventana | `Select + Start` |

## Despliegue en TEKKO ONE

Esta carpeta (`slacker-u/`) es autocontenida y no depende de `slacker-studio/` en tiempo de ejecución:
1. Respaldar la microSD de trabajo antes de copiar.
2. Copiar `slacker-u/` a `F:\ports_scripts\slacker-u\` (sin incluir `saves/` si deseas iniciar limpio).
3. Anexar el fragmento de `slacker-u-entry.xml` dentro de `<gameList>` en `F:\ports_scripts\gamelist.xml` sin sobrescribir las demás entradas.
