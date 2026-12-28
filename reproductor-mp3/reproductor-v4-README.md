# Reproductor MP3 v4 para TEKKO ONE

Evolución sobre la v3 aprobada. Conserva SDL2 + SDL2_mixer por `ctypes`, joystick raw `micro_gamepad` e integra el Parche Audio v3.1 sin tocar los 4 switches ALSA. **v3 no se sustituye** (queda como versión estable anterior) y el punto de reversión sigue siendo v1.

**Estado:** completamente confirmado en consola física TEKKO ONE: audio con Parche Audio v3.1 (salida por bocina y retorno limpio a EmulationStation), volumen unificado `0–100%` con botones físicos, modo ahorro de pantalla manteniendo `X >= 0.7 s`, **carátulas visibles** decodificadas con `libturbojpeg` y `libpng16` (porque `libSDL2` no exporta `SDL_RWseek` para `SDL2_image`) y corrección de `Start=9` (`L2=6` y `R2=7` sin asignar).

## Qué añade

- **Volumen unificado (`0–100%` -> `raw 0..48`):** escala idéntica a `/storage/.config/tekko-audio-vol.sh`, con lectura/escritura directa en `raw`, etiqueta `VOL 0% MUTE` en `0%`, sincronización cada `0.5 s` con `/run/tekko-audio.target` y respuesta limpia a los botones físicos `Vol+/Vol-` sin saltos ni recortes (además de conservar el ajuste por cruceta). Guarda el volumen en `reproductor-v4.state.json` para fallback standalone.
- **Modo ahorro de pantalla:** mantener `X >= 0.7 s` apaga el backlight (`/sys/devices/virtual/disp/disp/attr/lcd_bl = 0`), pausa el renderizado SDL y espacia el bucle a `60 ms` mientras la música sigue sonando. Cualquier botón despierta la pantalla restaurando el brillo previo (absorbiendo ese primer toque); doble red de seguridad al salir en `finally:` y en `restore_mixer()`.
- **Carátula e interfaz homologada:** muestra la carátula ID3 (JPEG/PNG) o `cover.jpg`/`cover.png`/`folder.jpg`/`folder.png` en la misma carpeta usando `libturbojpeg.so.0` y `libpng16.so.16`. Fondo `rgb(18, 28, 26)` y acento `rgb(125, 194, 147)`.
- L2/R2 siguen sin asignar.

El resto de controles y funciones es el de v3: biblioteca por carpetas, Ahora suena, progreso sin consultar `Mix_GetMusicPosition` durante la reproducción, búsqueda, shuffle, repetición, reinicio y temporizador.

## Controles confirmados

| Control | Biblioteca | Ahora suena |
|---|---|---|
| Cruceta arriba/abajo o eje 1 | Navegar | Arriba sube volumen, abajo lo baja, pasos de 5% (`0–100%`) |
| Cruceta izquierda | Subir carpeta; en la raíz baja volumen | Retroceder 10 s |
| Cruceta derecha | Entrar / reproducir | Avanzar 10 s |
| A | Abrir carpeta o reproducir pista | Pausa / reanudar |
| B | Atrás; en la raíz sale | Volver a biblioteca |
| Start | Salir | Salir |
| Select | Ir a Ahora suena si hay pista | Reiniciar la pista actual |
| X corto | Shuffle | Shuffle |
| X mantenido (`>= 0.7 s`) | Apagar pantalla (ahorro) | Apagar pantalla (ahorro) |
| Y corto | Ciclar repetición | Ciclar repetición |
| Y mantenido (`>= 0.7 s`) | Ciclar temporizador 15/30/60/OFF | Ciclar temporizador 15/30/60/OFF |
| L1 / R1 | Pista anterior / siguiente | Pista anterior / siguiente |
| Vol+ / Vol- físicos | Sincronizados con la app (`0–100%`) | Sincronizados con la app (`0–100%`) |

Los índices raw siguen el mapa confirmado en `/storage/joypads/micro_gamepad.cfg`: A=0, B=1, X=2, Y=3, L1=4, R1=5, Select=8, Start=9, cruceta 13–16. L2=6 y R2=7 quedan sin asignar; cualquier otro botón se registra como `UNMAPPED`.

## Audio y restauración

En el códec Allwinner A33, escribir `Speaker Function=spk` cuando ya figura como `spk` no reactiva la bocina. Por ello `reproductor-v4.py` ejecuta `prime_audio_route()` justo tras `Mix_OpenAudio()` y `reproductor-v4-launcher.sh` ejecuta `prime_route_from_h2w` (más re-disparo desacoplado tras `sleep 0.8` en `restore_mixer()` al volver a EmulationStation): hace la transición real `headset -> spk` cuando `/sys/class/switch/h2w/state` es `1|2` y alinea a `headset` cuando es `0`, sin tocar los 4 switches ALSA. Si existe `/storage/.config/tekko-audio-vol.sh`, sincroniza y restaura `Master` desde `/run/tekko-audio.target`; si no existe, aplica el fallback standalone (`Master=10%` y restauración al salir).

## Instalación

Archivos aislados bajo `ports_scripts/reproductor-v4/`. Anexar `reproductor-v4-entry.xml` al `gamelist.xml` de Ports existente. No sustituir v3, v1 ni el `gamelist.xml` completo.

Logs en la tarjeta, para recuperar contexto al reconectar:
- `F:\ports_scripts\reproductor-v4\reproductor-v4.log`
- `F:\ports_scripts\reproductor-v4\contexto-consola.log`
- `F:\ports_scripts\reproductor-v4\reproductor-v4-contexto.log`

## Estado de cierre y versiones

La carátula (ID3 y archivo de carpeta), el modo ahorro de pantalla, el volumen unificado y el audio con Parche Audio v3.1 quedaron confirmados en consola física. **v3** se conserva intacta como versión estable anterior (**Reproductor MP3**) y **v1** permanece como punto de reversión validado en hardware.
