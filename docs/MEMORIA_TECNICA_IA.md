# Memoria técnica operativa para futuras sesiones de IA

**Proyecto:** TEKKO ONE / consola R36S · **Revisión de placa referida:** `GA36-MB V1.2-20260416` · **Actualizada:** 2026-12-29.

Esta memoria resume hechos del repositorio, logs de hardware aportados y estado Git inspeccionado. Antes de modificar hardware, volver a comprobar la identidad y el estado de la tarjeta: no asumir que las letras de unidad o `/dev/sdX` persisten entre sesiones.

## 1. Estado ejecutivo y evidencia

- El reproductor SDL2_mixer **sí produjo audio en hardware**. Los logs de `reproductor-v1` confirman `Mix_Init=0x8`, `Mix_PlayMusic rc=0`, controlador SDL `alsa`, salida y retorno limpios. El usuario informó sonido audible, controles A/B y restauración ALSA.
- Una ejecución intermedia v1 terminó con `NameError: SDL_KEYDOWN`; ese error se corrigió antes de la prueba final exitosa. No restaurar esa iteración intermedia como si fuera la versión validada.
- La ejecución real registró SDL `2.0.9`, SDL_mixer enlazado `2.7.0`, pantalla fullscreen `640x480` con driver `mali`, y mixer `44100 Hz`, `format=0x8010`, 2 canales. No usar esas cifras como inferencia del host: proceden de la consola.
- El driver de audio SDL abierto fue `alsa`; la tarjeta/PCM se identifica como `audiocodec` / `SUNXI-CODEC sndcodec-0`. La receta probada dirigió el audio a altavoces y restauró los controles al salir.
- El 2026-12-28 el usuario reportó que Windows **ya no muestra `HealthStatus: Warning`** en `F:` (tarjeta física USB serie `121220160204`, 64 GB nominales), tras un `chkdsk F:` en solo lectura 100% limpio. El clonado/respaldo completo queda como tarea preventiva pendiente para más adelante.
- **Estado de Git observado:** rama activa `feat/mp3-v2-ui` (con `main` y `backup-pruebas` disponibles). El comando local `git tag --list` no mostró etiquetas; por tanto `v1.0-audio-ok` no está presente en el conjunto de tags observado. No crear tags ni hacer checkout de ese tag sin comprobarlo.
- El repo tiene `reproductor-v4` (actual confirmado), `reproductor-v3` (estable anterior), `reproductor-v1` (rollback) y el archivo de pruebas en `reproductor-mp3/archivo/` (`hola-audio`, v2, sondas y `play.sh`). En consola física quedaron **totalmente confirmados en `reproductor-v4`**: integración con Parche Audio v3.1 (transición `headset -> spk` y retorno limpio a EmulationStation), volumen unificado `0–100%` (`raw 0..48` sincronizado con `/run/tekko-audio.target` y `Vol+/Vol-`), modo ahorro de pantalla manteniendo `X >= 0.7 s` (`lcd_bl = 0`), **carátulas visibles decodificadas con `libturbojpeg` y `libpng16`** y corrección de `BTN_START = 9` (`L2=6`, `R2=7` sin asignar). Los registros físicos entregados no se versionan en el repo. No copiar canciones ni logs con rutas/nombres privados al repositorio.

## 2. Hardware, SDL y audio validados

### Video y runtime

| Elemento | Valor observado |
|---|---|
| Consola/placa referida | TEKKO ONE, `GA36-MB V1.2-20260416` |
| Identificación de userspace en auditoría | EmuELEC 4.7 personalizado, ABI ARM 32-bit `armhf`, target declarado Allwinner A33, GPU Mali-400; algunas cadenas históricas de boot/placa muestran RK3326. No confundir el nombre de placa/strings con ABI ejecutada. |
| SDL runtime | SDL 2.0.9, `/usr/lib/libSDL2-2.0.so` |
| Pantalla | fullscreen nativo `640x480`, driver SDL `mali` |
| Renderer | la app usa SDL renderer software sobre la salida observada; no cambiar backend global del frontend para adaptar el reproductor |

### Audio SDL_mixer / ALSA

| Elemento | Valor de log |
|---|---|
| Runtime mixer | SDL_mixer 2.7.0, `/usr/lib/libSDL2_mixer-2.0.so` |
| Backend SDL actual | `alsa` (`SDL_GetCurrentAudioDriver`) |
| Tarjeta y PCM | tarjeta `audiocodec`; `SUNXI-CODEC sndcodec-0`, tarjeta 0 / dispositivo 0 |
| Apertura | `44100 Hz`, formato `0x8010` (`AUDIO_S16SYS` en little endian), 2 canales |
| Decodificación | `Mix_Init` devolvió `0x8` (MP3); `Mix_PlayMusic` devolvió 0 en la prueba v1 |
| PulseAudio | no fue el backend SDL abierto en la ejecución exitosa. No forzarlo. |

**Reglas confirmadas de audio / Parche Audio v3.1 y modo ahorro en `reproductor-v4`:**

- **Transición obligatoria de `Speaker Function` en Allwinner A33:** si `Speaker Function` ya está en `spk`, escribir `spk` de nuevo no despierta el amplificador de bocina. Tanto `reproductor-v4.py` (`prime_audio_route()` tras `Mix_OpenAudio()`) como `reproductor-v4-launcher.sh` (`prime_route_from_h2w` y re-disparo tras `sleep 0.8` en `restore_mixer()`) fuerzan `headset -> spk` cuando `/sys/class/switch/h2w/state` es `1|2` y `headset` cuando es `0`, sin tocar los 4 switches ALSA (`Audio speaker/headphone out*`).
- **Volumen unificado del sistema (`0–100%` <-> `raw 0..48`):** `/storage/.config/tekko-audio-vol.sh` y `/run/tekko-audio.target` usan `raw 0..48` mapeado a `0–100%` (aunque el códec reporta máximo `63`). `reproductor-v4` lee/escribe `raw` directamente, sincroniza cada `0.5 s` (`1.5 s` con pantalla apagada) con `Vol+/Vol-` físicos y muestra `VOL 0% MUTE` en `0%`.
- **Receta standalone (v1/v3 y fallback sin Parche Audio v3.1):** capturar `Master`, `Speaker Function`, `Audio speaker out` y `Audio speaker out left`, aplicar `Master=10%` + altavoz activo y restaurar exactamente los cuatro valores al salir. No tocar `Audio headphone out` ni ajustes globales de EmulationStation.
- **Backlight LCD confirmado en hardware:** `/sys/devices/virtual/disp/disp/attr/lcd_bl` (`0` apaga, `20..255` restaura; valor por defecto `179`). En `reproductor-v4`, mantener `X >= 0.7 s` apaga el panel, pausa el render SDL y espacia el bucle a `60 ms` manteniendo la música; cualquier botón restaura el brillo previo (absorbiendo ese primer toque) con respaldo de restauración en `finally:` y `restore_mixer()`.

### `ctypes` y mando

- En este firmware `SDL_GameControllerAddMappingsFromFile` **no existe como símbolo exportado** en `libSDL2-2.0.so`. En `ctypes` debe buscarse como símbolo opcional; si falta, registrar aviso y continuar, sin fallar en la carga de bindings.
- SDL presenta el mando como joystick raw `micro_gamepad`: `game_controller=False`, 17 botones, 4 ejes y `hats=0`. Usar eventos/lecturas de joystick raw; no basar controles en `SDL_CONTROLLERBUTTON*` exclusivamente.
- Mapa físico confirmado en la prueba v2/hardware:

| Índice raw | Control | Acción |
|---:|---|---|
| 0 | A | Play / pausa / reanudar |
| 1 | B | detener y salir limpiamente; el launcher registró `app_exit_code=0` |
| 2 / 3 | X / Y | alternar modo `SEQ` / `SHUFFLE` |
| 4 / 5 | L1 / R1 | pista anterior / siguiente |
| 6 / 7 | L2 / R2 | sin asignar en `reproductor-v4` |
| 8 | Select | abrir Ahora suena / reiniciar pista |
| 9 | Start | salir (`reproductor-v4`; en `v3` heredado permaneció en `6`) |
| 13 / 14 | D-Pad arriba / abajo | navegación de lista |
| 15 / 16 | D-Pad izquierda / derecha | volumen `Master` |

`axis 1` es respaldo probado para arriba/abajo. Los hats son cero. No reasignar botones por suposición; el log raw de v1 inicial no identificaba semánticamente las direcciones, pero el mapa se precisó después y se aporta aquí como resultado validado.

### Estado del botón FN y parches externos en `/storage`

- **Procedencia previa comunicada:** en una sesión externa de Ubuntu WSL se preparó trabajo fuera de este repositorio, desde `~/R36S-GA36-V1.2-MODS-FIX/features`, sobre las imágenes locales `~/tekko_limpia/Tekko_Base_Limpia.img` y `~/tekko_libre/Tekko_100_Libre.img`. El usuario informó que FN seguía inactivo en la MicroSD de pruebas antes de esta intervención.
- **Referencia de fábrica reportada:** en `/usr/bin/emuelecRunEmu.sh`, línea 628, se había observado comentada la instrucción `#echo "464" > /sys/devices/platform/micro_gamepad/fn_key`. Es un hallazgo reportado de la inspección anterior, no una lectura del sistema raíz realizada en esta intervención.
- **Inyección realizada el 2026-12-16:** se identificó el lector USB por serie `121220160204` y tamaño `63864569856` bytes; en Ubuntu WSL2 apareció como `/dev/sde`. Se montó **solo** `/dev/sde8` (ext4, 1 GiB, UUID `a83fb961-c639-4521-9722-37c79eccb2c9`) en `/mnt/sd_storage`; no se montó ni modificó p7 (FAT16 `ARKOS`/`SYSTEM`, SquashFS dentro de la imagen). La escritura quedó limitada a p8.
- **Inicio activo comprobado:** `/storage/.config/autostart.sh` dice en su cabecera que no debe modificarse y que se use `/storage/.config/custom_start.sh`. Se conservaron los contenidos previos con copias `custom_start.sh.bak-20261216-124639` y `joypads/micro_gamepad.cfg.bak-20261216-124639`. En la rama posterior a EmulationStation de `custom_start.sh` se añadió, en este orden, `/storage/.config/r36/fn-remapeia` en primer plano, `/storage/.config/r36/brilho-aplica boot &` y `/storage/.config/r36/brilho-leitor &`.
- **Archivos instalados en p8 desde los módulos locales:** `.config/r36/fn-remapeia` (feature `20-controle-posicional`) y `.config/r36/brilho-aplica`, `brilho-leitor`, `brilho-es-sync` (feature `62-brilho-fn`), más `joypads/micro_gamepad.cfg` de la feature 20. Los cuatro scripts tienen modo 755. Se reescribieron rutas `/usr/lib/r36` a `/storage/.config/r36` donde aparecían, y en `brilho-aplica` se cambió el destino de brillo a `/sys/class/backlight/backlight/brightness`. No se instalaron módulos opcionales de zram ni batería.
- **Configuración preservada y validaciones de archivos:** `es_systems.cfg` y `emuelec.conf` no se editaron; `es_systems.cfg` conserva la ruta `<path>/storage/roms/ports_scripts</path>`. Pasaron `bash -n` para los tres scripts shell y `custom_start.sh`, análisis AST para `brilho-es-sync`, comprobación de rutas de brillo y ausencia de las rutas antiguas en los scripts instalados. El `micro_gamepad.cfg` de la feature conserva `input_select_btn = "8"`; `fn-remapeia` cambia `input_enable_hotkey_btn` a `"10"` solo si logra escribir 316 en `fn_key`, y lo deja en `"8"` si falla.
- **Prueba posterior en consola (reportada por el usuario):** la tarjeta arrancó normalmente al menú, pero FN + D-pad arriba/abajo no ajustó el brillo y FN + X no abrió RetroArch; Select + X sí abrió RetroArch. Esto confirma que la inyección anterior no restituyó FN en esta tarjeta. El resultado concuerda con que `fn-remapeia` no haya aplicado `316` ni dejado `input_enable_hotkey_btn = "10"`; esos valores deben comprobarse directamente en la siguiente sesión mediante diagnóstico, no inferirse solo por el síntoma.
- **Lectura posterior de `custom_start.sh`:** el archivo en p8 ya espera el nodo `fn_key`, hasta 40 intentos de 0,5 s, y después llama a `fn-remapeia`, `brilho-aplica` y `brilho-leitor`. `autostart.sh` sigue diciendo que no tiene efecto. `micro_gamepad.cfg` conserva `input_enable_hotkey_btn = "8"`. Esa espera no demuestra que FN funcione. La prueba física anterior siguió sin eventos de FN.
- **Estado actual:** los archivos de p8 están instalados y `custom_start.sh` conserva la espera, pero tras la validación física con `evtest` (ver sección final) el botón **FN queda descartado definitivamente** por ausencia de eventos eléctricos en el PCB `GA36-MB V1.2`.

## 3. Código, estructura del repo y operación

### Rutas versionadas

```text
reproductor-mp3/
  reproductor-v1.py, reproductor-v1-launcher.sh, reproductor-v1-entry.xml
  reproductor-v3.py, reproductor-v3-launcher.sh, reproductor-v3-entry.xml
  reproductor-v4.py, reproductor-v4-launcher.sh, reproductor-v4-entry.xml
  README.md, reproductor-v1-README.md, reproductor-v3-README.md, reproductor-v4-README.md
  archivo/   # Hola Audio, v2, sondas, play.sh y sus notas
slacker-u/
  slacker-u.py, jugar-en-windows.bat, slacker-u-launcher.sh, slacker-u-entry.xml
  README.md, RUTA_DISENO.md
  slacker_u/ # Motor modular (constants, world, inventory, minigames, menus, saves,
             # render_*, art_*, ui_font, backends) y data/*.json
  tests/     # Suite unitaria de Slacker U
slacker-studio/
  README.md, abrir-editor.bat, sincronizar-juego.bat
  fase0_base/, gen2_hijo2_base/
  modular_v1/ # Motor de edición web local (pixel art modular + room_editor.js),
              # export_to_game.py, modules/, furniture/, recipes/
docs/
  ARQUITECTURA_Y_ACCESO_TEKKO.md
  GUIA_RESTAURACION_Y_MIGRACION.md
  HALLAZGOS-PERSONALIZACION.md
  IMAGENES_DE_ARRANQUE.md
  USO-Y-EMULACION.md
  PARTICION_LINUX.md
  SYSTEM.md
  MEMORIA_TECNICA_IA.md
  analisis-arranque-tekko.md
tests/
  test_reproductor_v3.py, test_reproductor_v4.py, test_optimizacion_reproductor.py,
  test_optional_sdl_symbol.py, test_consola_tekko.py
archivo/
  hola-mundo-tekko/
```

### Destinos observados en la microSD

- Partición FAT32 de datos visible desde Windows como `F:` en sesiones documentadas; contiene `/storage/roms` y `ports_scripts`. En Linux la letra no existe. Se desplegaron apps Ports en `F:\ports_scripts\hola-audio\` y `F:\ports_scripts\reproductor-v1\`; la v2 del repo usa carpeta separada `F:\ports_scripts\reproductor-v2\`.
- Rutas relativas declaradas por los fragmentos versionados: `./hola-audio/hola-audio-launcher.sh`, `./reproductor-v1/reproductor-v1-launcher.sh` y `./reproductor-v2/reproductor-v2-launcher.sh`. La entrada v2 está en el repo; el historial confirma instalación de Hola Audio y Reproductor MP3 v1, no permite asegurar que v2 esté inscrita hoy en el `gamelist.xml` físico. Hubo una lectura histórica de 4 juegos en el gamelist, pero no se debe extrapolar su estado actual.
- La carpeta de música en runtime es `/storage/roms/music` y en Windows `F:\music`. El log de inventario de v1 vio 101 MP3 (índices `0..100`) en una sesión; no es una promesa de que la colección actual conserve la misma cantidad.
- Las entradas XML son **fragmentos** que se anexan a `F:\ports_scripts\gamelist.xml`; nunca reemplazar el gamelist completo ni borrar las entradas existentes. Configuración conocida de `tekko_ports`: llama las rutas `.sh` por `/bin/bash`; no es necesario editar `es_systems.cfg` para instalar reproductores.
- Logs de runtime: `F:\ports_scripts\hola-audio\hola-audio.log`, `F:\ports_scripts\reproductor-v1\reproductor-v1.log` y `F:\ports_scripts\reproductor-v2\reproductor-v2.log`.
- Los logs fuente `hola-audio.log` y `reproductor-v1.log` se validaron físicamente según la persona. En el checkout actual no están versionados; hay una nota local del primer fallo de Hola Audio en `diagnostico-hola-audio-2026-12-16.txt`. Mantener logs originales en la tarjeta/local del usuario, no inventar sus rutas dentro del repo.

### Flujos de despliegue

**Ruta rápida — Windows/FAT32:** usarla para Python, `.sh`, entradas XML (`gamelist.xml`) y música. Apagar consola, confirmar que `F:` corresponde a la tarjeta de trabajo por modelo/serie/capacidad y comprobar estado de salud. Antes de reemplazar, crear `.bak` fechado (por ejemplo `reproductor-v1.py.bak-YYYYMMDD-HHMMSS`) en la misma carpeta y preservar el gamelist completo. Validar `python -m py_compile` cuando se use Python local, `bash -n` para los launchers y XML parseado; copiar solo archivos necesarios; leerlos de vuelta/hash si la plataforma lo permite. Al terminar, vaciar caché con mecanismo Windows de flush/eject seguro y expulsar la unidad antes de retirar. Nunca editar mientras EmulationStation está en ejecución.

**Ruta de sistema — lectura de p7 y p8:** solo para archivos de partición Linux `ext4` o para `SYSTEM`. Identificar la tarjeta por serie `121220160204` y tamaño `63864569856`, no por letra ni número de disco. En este PC, `usbipd attach` a WSL falla. La vía usada es leer el disco físico desde Windows con administrador, copiar el volcado al sistema de archivos de WSL y montarlo `ro,norecovery`. No montar el volcado desde `/mnt/c` si el loop falla. No usar `mountvol /p`. No usar WSL para editar scripts/FAT accesibles por `F:`; no ejecutar `fsck`, no reparar automáticamente, y no montar ext4 en escritura sin autorización y respaldo. Las escrituras completas de p8 se han cortado cerca de los 512 MiB; si solo cambió un archivo pequeño, escribir y releer ese bloque.

## 4. Git: convenciones y cautelas

- Rama principal publicada: `main` (unificada desde `feat/mp3-v2-ui` el 2026-12-29 con `reproductor-v4`, `slacker-u` modular y `slacker-studio`).
- El tag de rollback `v1.0-audio-ok` no apareció al ejecutar `git tag --list` en este checkout. **No afirmar que existe ni usar `git checkout v1.0-audio-ok` sin comprobarlo**; si no está local/remoto, restaurar archivos desde `reproductor-mp3/` del commit de base apropiado o seleccionar el commit con evidencia. No crear tags sin petición explícita.
- `reproductor-v1` corresponde al punto de reversión técnico y sigue versionado. `reproductor-v3` se conserva intacta como versión estable anterior. `reproductor-v4` está **completamente validada en consola** (volumen unificado `0–100%` `raw 0..48`, integración con Parche Audio v3.1, ahorro de pantalla `X >= 0.7 s`, carátulas decodificadas con `libturbojpeg`/`libpng16`, interfaz homologada y `BTN_START = 9`). L2=6 y R2=7 siguen sin asignar en el reproductor. Hola Mundo está en `archivo/hola-mundo-tekko/`. Stardew Valley se listaba como `星露谷物语`. Su último log fue `Exec format error` al ejecutar Mono aarch64; este userspace es ARM de 32 bits.
- No hacer pull automático. No hacer commit salvo que se pida. La documentación del 2026-12-26 puede estar modificada y sin commit.

## 5. Referencias de respaldo y límites conocidos

- No hay logs de hardware en el tree versionado que permitan revalidar hoy su contenido línea por línea; se usaron las referencias de conversaciones y la documentación disponible. No presentar como observado lo que solo está en un archivo de la carpeta personal sin indicar procedencia.
- `HealthStatus: Warning` en el volumen FAT32 (`F:`) se observó previamente; el 2026-12-27 `fsutil dirty query F:` mostró bit sucio activo pero `chkdsk F:` en solo lectura (46,193 archivos y 1,477 carpetas) resultó 100% limpio sin errores, y el 2026-12-28 el usuario confirmó que Windows **ya no reporta `Warning`**. El respaldo/clonación completa queda pendiente como medida preventiva para más adelante.
- Auditoría de sistema previa: MBR y particiones p1 FAT32 (datos), p2 FAT16 auxiliar, p3 extendida, p5 entorno, p6 Android boot/kernel/initramfs, p7 FAT16 `ARKOS` con `SYSTEM` SquashFS, p8 ext4 `/storage`. Los nombres físicos de dispositivo varían por sesión.
- Imágenes de encendido, 2026-12-19: la primera es `bootlogo.bmp` en p2; la segunda es `/usr/config/splash/splash-1080.raw` dentro de `SYSTEM`. El usuario confirmó en consola la pantalla verde de prueba y la segunda imagen TEKKO con el subtítulo `Modificada`. En esa última prueba el sistema arrancó. El detalle y el respaldo de la región de arranque están en `docs/IMAGENES_DE_ARRANQUE.md`. Si el arranque falla, restaurar solo los primeros `1732268032` bytes desde el respaldo externo.
- Carga de juego: `emuelecRunEmu.sh` muestra `/storage/.config/splash/loading-game.png` con `mpv`. Ese PNG era la pantalla R36S “Please Wait” y se sustituyó en storage por la pantalla TEKKO `Cargando`. El usuario confirmó que la homologación se ve bien. La pantalla de carga es una imagen fija. Los iconos de batería visibles están en la partición `Volumn`, carpeta `bat`. El aviso de batería baja usa `/flash/low_pwr.bmp` en p7. Ambos se homologaron al tema oscuro. `SYSTEM` conservó el hash de la segunda imagen `Modificada`.
- Partición Linux: p8 es el ext4 montado como `/storage`. Tras probar R2 en la consola el 2026-12-26, el SHA-256 de p8 es `51dcf6a274dc13f4c20a03970a6430cfd28e5afafc6be4ab9cb4604867c8bacd`. La escritura verificada de R2 había dejado `d8b8778ced75bdcd819421cd2639b4a4e0a862390f89725d3c7b5b23c182d71e`; el uso posterior cambió p8 y no cambió `drastic.cfg`. El inventario está en `docs/PARTICION_LINUX.md`. `roms` dentro de p8 está vacío porque p1 se monta encima. No copiar de ahí logs, BIOS ni archivos de identidad. Los respaldos y volcados viven fuera de este repositorio.
- SYSTEM: la raíz SquashFS del 2026-12-26 está en `docs/SYSTEM.md`. El hash en vivo es `11b2a7baa04761ab40418463ef6f7cadf9dfa8f1257fde36f7d8ad85db885e2a`. No hay servidor SSH. `root` tiene contraseña en p8; no publicar el hash. La revisión de secretos del fabricante no encontró claves ni contraseñas de esta placa dentro de `SYSTEM`.
- DraStic: el 2026-12-26 se dejó Swap Orientation B del mando en `65535`, porque compartía el clic del stick derecho con la tapa. El usuario probó los controles y pidió que R2 dejara de cambiar vertical/horizontal. R2 quedó en Swap Orientation B (`1031`) y Swap Orientation A quedó en `65535`. El usuario probó R2: alterna entre las dos pantallas y solo la de arriba. No llega a la de abajo.
- DraStic, prueba 2026-12-26 / decisión 2026-12-28: la variante con `Swap Screens` en L2 (`1030`), `Touch Cursor Press` en `65535`, menú en clic del stick izquierdo (`1035`), tapa en clic del stick derecho (`1036`) y R2 en `Swap Orientation B` (`1031`, SHA-256 `b2fcd77abb8d031fe26bf92a1682ecd804458daf318e8a13511c3537667ea07f`) respondió bien en los botones, pero dejó sin asignar el clic del lápiz táctil. La decisión vigente es **conservar/volver al mapeo base original** (con clic táctil en `L2`) y ajustar el cambio de pantalla por juego directamente desde `Configure Controls -> Extra Controls` (`Save for current game`). El detalle paso a paso está en `docs/USO-Y-EMULACION.md`.
- Pendiente (baja prioridad): respaldo preventivo de la microSD de trabajo; Stardew Valley (requiere Mono `armhf` 32-bit; no arranca en `aarch64`); Dreamcast (faltan `dc_boot.bin` y `dc_flash.bin`). Este repositorio no indica dónde conseguir esos archivos. **Descartado por hardware:** botón FN (sin eventos eléctricos en PCB `GA36-MB V1.2`). **En desarrollo activo en Windows:** cierre del Capítulo 1 de `slacker-u`.
- No copiar ROMs, BIOS, MP3, imágenes completas, logs con información privada o recursos personales a Git.

## 6. Lista de inicio para una IA nueva

1. Lee esta memoria, el README de raíz y el README de la app que vayas a tocar; para cambios de audio consulta además `docs/ARQUITECTURA_Y_ACCESO_TEKKO.md`. Para el contenido de `/storage`, lee `docs/PARTICION_LINUX.md`. Para la raíz de solo lectura, lee `docs/SYSTEM.md`.
2. Ejecuta `git status --short --branch`, `git branch --list`, `git tag --list` y confirma qué commit contiene el último comportamiento conocido.
3. Separa “código versionado” de “lo que efectivamente está desplegado en la SD”. No dar por hecho que v2 ya está en hardware solo porque existe en Git.
4. Para ALSA aplica snapshot → ajuste temporal verificado → restauración exacta, con `Master` inicial a 10%.
5. Si hay escritura física, confirmar identidad y respaldo de la tarjeta antes de copiar; la advertencia de salud favorece clonar primero.

## Validación física del botón FN (2026-12-16)
- **Hardware probado:** Placa `GA36-MB V1.2-20260416`, panel `JC035-110B`, nodo de entrada `/dev/input/event1` (`micro_gamepad`).
- **Método:** Ejecución directa en consola mediante `/storage/roms/ports_scripts/test-fn.sh` capturando eventos crudos con `evtest` bajo `fn_key=316` (`BTN_MODE`) y `fn_key=464` (`KEY_FN`).
- **Resultado:** `/sys/devices/platform/micro_gamepad/fn_key` reporta valor sin inicializar (`-1089064752`). En ambos intervalos de 5 s, `evtest` registró eventos `EV_KEY` únicamente al pulsar **SELECT**, y cero actividad al pulsar **FN** (coincidiendo con el indicador visual de entrada de EmulationStation).
- **Conclusión técnica:** El botón **FN** está desconectado o sin cableado funcional en el PCB de esta revisión de placa. Se descarta reasignar brillo sobre **SELECT**; el hotkey estándar de RetroArch permanece en **SELECT** (`8`).
