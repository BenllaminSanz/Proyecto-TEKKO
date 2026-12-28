# Slacker U — Prototipo Fase 1

Comedia universitaria isométrica 2D inspirada en *Crazy Campus* (Gameloft, 2007) con estética de personajes estilo **Habbo Hotel**, diseñada para correr con el mismo código en **Windows** y en la consola **TEKKO ONE** (`640x480`, Python 3.11 + `libSDL2` 2.0.9).

## Qué incluye esta Fase 1
- **3 salas isométricas conectadas:** Cuarto 204 (dormitorio), Patio Central (campus) y Cafetería *El Grano Tostado*.
- **Personajes estilo Habbo** generados en *pixel art* (`38x68` con contorno 1px, 4 direcciones `SE/SW/NE/NW`, animación de caminata y retratos en diálogo).
- **4 estudiantes de 4 tribus** (*Slackers*, *Nerds*, *Hippies*, *Populars*) con globos ambientales estilo Habbo y diálogos con 3 opciones que afectan afinidad, reputación, notas, ánimo, energía y dinero.
- **Muebles interactivos:** cama, escritorio con laptop, mini-refri, banca, tablón de anuncios, barra de espresso, máquina expendedora y sofá.
- **Guardado JSON** en `saves/save1.json`.

## Cómo probar en Windows (sin tocar la microSD)
Haz doble clic en `jugar-en-windows.bat` o ejecuta:

```powershell
& "$env:LOCALAPPDATA\Python\pythoncore-3.14-64\python.exe" .\slacker-u.py --backend windows --scale 2
```

### Controles

| Acción | Windows (teclado) | TEKKO ONE (mando) |
|---|---|---|
| Caminar (8 direcciones isométricas) | Flechas o `WASD` | Cruceta o stick izquierdo |
| Interactuar / Aceptar | `Z`, `Enter` o `Espacio` | `A` |
| Cancelar / Cerrar menú | `X` o `Backspace` | `B` |
| Teléfono (tribus, contactos, meta) | `C` o `Tab` | `X` |
| Pausa / Guardar partida | `Esc` o `P` | `Start` |
| Salida rápida a EmulationStation | Cerrar ventana | `Select + Start` |

## Despliegue futuro en TEKKO ONE
Cuando quieras probarlo en hardware (tras respaldar la microSD):
1. Copiar `slacker-u/` completo a `F:\ports_scripts\slacker-u\`.
2. Anexar el fragmento de `slacker-u-entry.xml` dentro de `<gameList>` en `F:\ports_scripts\gamelist.xml` (sin sobrescribir las demás entradas).
