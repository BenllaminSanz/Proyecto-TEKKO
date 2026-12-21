# Prototipo mínimo «Hola Audio» — TEKKO ONE

**Archivo de prueba.** Los archivos de esta PoC quedaron en `reproductor-mp3/archivo/`.

**Estado: PoC actualizada tras la primera ejecución física; salida de audio y controles aún no validados.** El primer log detectó que SDL2 runtime del firmware no exporta `SDL_GameControllerAddMappingsFromFile`; la PoC ahora maneja ese símbolo opcional sin abortar en la carga. Esta iteración aísla SDL2_mixer en el userspace armhf confirmado y todavía no es el reproductor completo.

## Qué hace

- Busca primero `/storage/roms/music/test.mp3`. Si no existe, escoge el primer MP3 de la carpeta de Música en orden alfabético y anota la alternativa en el log.
- Abre SDL2/SDL2_mixer desde las bibliotecas ya instaladas. No necesita cabeceras, compilador ni módulos Python adicionales: `hola-audio.py` llama las bibliotecas runtime con `ctypes` del Python 3.11 incluido. Tolera que builds antiguos del firmware no exporten `SDL_GameControllerAddMappingsFromFile`; en ese caso anota el aviso y continúa con el mapeo integrado de SDL.
- Registra en `hola-audio.log` las rutas de las bibliotecas cargadas, versión runtime, presencia del decodificador MP3, resultado de `Mix_OpenAudio`, frecuencia/formato/canales, `SDL_AUDIODRIVER`, dispositivo ALSA anunciado, entorno PulseAudio, joystick/controladores detectados y eventos recibidos. No fija el driver en la primera ejecución, para observar la elección real de SDL.
- Abre ventana fullscreen sencilla con texto bitmap: «REPRODUCIENDO», «PAUSADO» o «FIN DE PISTA», más el nombre del archivo.
- Botón **A** pausa/reanuda. **B** o **Start** paran la pista, cierran SDL_mixer y salen al frontend. Al finalizar la canción permanece en la pantalla de estado hasta B/Start.
- Conserva `stdout` y `stderr` juntos en `/storage/roms/ports_scripts/hola-audio/hola-audio.log`. No cambia controles ALSA ni fuerza PulseAudio/ALSA. Si SDL no abre audio, registra el error y vuelve al frontend sin intentar otras salidas automáticamente.

## Archivos del prototipo

- `hola-audio.py`: programa SDL2/SDL2_mixer y UI mínima.
- `hola-audio-launcher.sh`: lanzador de Ports que selecciona `test.mp3` o, como alternativa, el primer MP3 de Música, captura diagnóstico y ejecuta Python.
- `hola-audio-entry.xml`: fragmento para anexar como `<game>` al `gamelist.xml` ya existente.
- `test-mp3-README.txt`: indica el nombre que debe tener la pista de prueba; aporta el propio MP3 desde tu colección.

## Preparación segura en microSD de pruebas

1. Hazlo **solo con una microSD duplicada/de pruebas**, nunca con la original. Apaga EmulationStation y expulsa la tarjeta limpiamente.
2. En la partición FAT32 visible desde Windows, crea `F:\ports_scripts\hola-audio` y copia allí `hola-audio.py` y `hola-audio-launcher.sh`.
3. El launcher crea `F:\ports_scripts\hola-audio\hola-audio.log` al iniciar; no hace falta crear un archivo extra.
4. Copia un MP3 corto tuyo a `F:\music\test.mp3`. El contenido puede llamarse de otra forma; para la selección automática inicial debe llamarse exactamente `test.mp3`. Si no lo copias, el launcher escogerá el primer MP3 que encuentre en `F:\music`.
5. Añade una entrada de juego al `gamelist.xml` ya existente del sistema Ports, usando como ruta `./hola-audio/hola-audio-launcher.sh` y el fragmento de `hola-audio-entry.xml`. **No reemplaces** el `gamelist.xml` ni quites las entradas Stardew/Hola Mundo.
6. La configuración conocida del sistema `tekko_ports` invoca las rutas `.sh` mediante `/bin/bash`. El fragmento es solo una entrada `<game>` para el `gamelist.xml` de Ports: no incluye un `<command>` (la invocación la hace la configuración existente). No edites `es_systems.cfg` para esta PoC.
7. Expulsa la tarjeta, vuelve a arrancar EmulationStation, entra en **Ports** y lanza **Hola Audio** una sola vez.

No hace falta sustituir el actual `play.sh` de Música ni copiar `SDL-audio-probe`, `probar-audio-sdl.sh`, un binario compilado, cabeceras o librerías nuevas. La prueba queda separada en su propio subdirectorio. El log crece con cada sesión: conserva el resultado, o trúncalo solo después de guardarlo.

## Cómo observar los backends

La primera ejecución deja `SDL_AUDIODRIVER` sin alterar. En `F:\ports_scripts\hola-audio\hola-audio.log`, revisa:

- `SDL_GetCurrentAudioDriver=...`: backend efectivamente abierto por SDL (por ejemplo `alsa` o `pulseaudio`).
- `aplay -L`: nombres PCM que anuncia el sistema; sirve para documentar ALSA, no para atribuirlo a SDL si el backend abierto es PulseAudio.
- `PULSE_SERVER`, proceso `pulseaudio` y `LD_LIBRARY_PATH`: entorno presente al lanzar desde EmulationStation. El script conserva nombres de pista y rutas del usuario tal cual en el log.
- `Mix_Init ... MP3`, `Mix_OpenAudio`, `Mix_QuerySpec`, `Mix_LoadMUS`: etapas de decodificación y salida, separadas en el registro.

El campo `SDL_AUDIODRIVER` dice si había override solicitado; solo `SDL_GetCurrentAudioDriver` dice cuál quedó abierto. El log captura el entorno y enumera procesos, pero no observa un dispositivo ALSA abierto por otro proceso durante toda la reproducción.

La ruta principal de botones es SDL GameController con la base de mapeos de EmuELEC. Si el mando no tiene un mapeo SDL reconocido, el fallback de joystick registra los índices físicos; en ese camino se supone A=0, B=1, Start=6. Ese mapeo raw **no está confirmado en hardware**: si los botones no responden, comparte el log antes de editar los índices.

Si hay un error o estática, B/Start debe cerrar el test si la UI sigue respondiendo. Si la pantalla se congela, aparece ruido fuerte o no vuelve el menú, no insistas: apaga la consola si es posible y no repitas. El prototipo **no** toca mixer ni cambia el nivel; comprueba/baja previamente el volumen físico.

## Reversión y diagnóstico a compartir

Para revertir, apaga la consola y elimina del `gamelist.xml` solo la entrada Hola Audio y la carpeta `F:\ports_scripts\hola-audio`; no cambies la configuración global de Ports. Comparte el tramo completo `===== Hola Audio start =====` / `===== Hola Audio end =====` de `F:\ports_scripts\hola-audio\hola-audio.log`, incluso si termina con código distinto de cero. El registro incluye el nombre y ruta de la pista seleccionada; revisa el archivo antes de compartirlo si quieres ocultar información personal. Si el problema fue una salida de audio anormal, descríbela aparte; conserva el último log antes de repetir.

## Límite técnico

El firmware contiene las bibliotecas SDL runtime, Python 3.11 y `evdev`, pero no se hallaron SDL headers, pygame ni compilador. Esta PoC hace un enlace dinámico mediante `ctypes`; no demuestra que el símbolo/ABI de SDL2_mixer, la biblioteca MP3 decodificadora, el driver de sonido o el mapeo de botones sean funcionales hasta ejecutarla en la consola. Si A/B/Start no generan los botones SDL esperados, el log mostrará `joystick_count`, nombres e índices de botones recibidos; habrá que ajustar mapeo con evidencia, no adivinar.
