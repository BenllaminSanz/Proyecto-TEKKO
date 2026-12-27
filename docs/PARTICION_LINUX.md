# Partición Linux de la TEKKO ONE

Esta nota describe la partición ext4 de persistencia. Sirve para que otra sesión sepa qué hay ahí, qué no hay, y qué no debe copiarse al repositorio. La lectura es de la tarjeta de trabajo, serie `121220160204`, tamaño `63864569856` bytes.

La última lectura completa de p8 es la del 2026-12-26, después de probar R2 en la consola. El SHA-256 de esa partición era `51dcf6a274dc13f4c20a03970a6430cfd28e5afafc6be4ab9cb4604867c8bacd`. Después se escribió solo `drastic.cfg` para poner Swap Screens en L2. Esa escritura no volvió a hashear p8 entero. El volcado queda fuera de este repositorio. Un arranque posterior puede cambiar logs, volumen, brillo y el último sistema abierto.

Lecturas anteriores, para no confundir hashes:

| Lectura | SHA-256 | Qué representa |
|---|---|---|
| 2026-12-19, 11:53 | `1d3bad3b3969d0ed320c0bfe2276fab562b3985481117fadeed8351b52abd506` | Después de homologar las pantallas de carga y antes de la prueba de consola de esa noche. |
| 2026-12-19, noche | `08ce975fc5b5561e209cbbe8da53c21a0151ba8c639a8c1d854db922aad58deb` | Después de esa prueba. Brillo 70, volumen 35, último sistema `favorites`. |
| 2026-12-26, mañana | `f3f025af6d5ea18f12d3a8c615320f49b32da895bbf43bf52d3fb6c7b055babe` | Lectura en vivo antes del ajuste de DraStic. |
| 2026-12-26, después del ajuste de la tapa | `67f3a20b43dfb346fabc5d78bfdddbcc8423389cc1ebbcce9a90a0f1c83f1603` | Solo cambió Swap Orientation B del mando. |
| 2026-12-26, después de la prueba en consola | `791c57b55cc05d8da1b34d806f124952edf45be2838f3c02618ab9405a1282cf` | El uso cambió p8. `drastic.cfg` seguía con R2 en Swap Orientation A. |
| 2026-12-26, después de reasignar R2 | `d8b8778ced75bdcd819421cd2639b4a4e0a862390f89725d3c7b5b23c182d71e` | Escritura verificada. R2 quedó en Swap Orientation B. |
| 2026-12-26, después de probar R2 | `51dcf6a274dc13f4c20a03970a6430cfd28e5afafc6be4ab9cb4604867c8bacd` | Última lectura completa de p8. El uso cambió p8. `drastic.cfg` no cambió. |
| 2026-12-26, después de poner Swap Screens en L2 | No se hasheó p8 entero | Solo cambió `drastic.cfg`. Relectura del archivo: `b2fcd77abb8d031fe26bf92a1682ecd804458daf318e8a13511c3537667ea07f`. |

La raíz `SYSTEM` se documenta en [SYSTEM](SYSTEM.md).

## Qué es esta partición

p8 es ext4, UUID `a83fb961-c639-4521-9722-37c79eccb2c9`. Empieza en el byte `658505728` y mide `1073762304` bytes. En la consola se monta como `/storage`. Windows no le asigna letra.

No es el sistema raíz. El raíz está en el SquashFS `SYSTEM`, dentro de p7. p8 guarda configuración, cores, BIOS de emulador, partidas y pantallas de carga. La carpeta `roms` de p8 está vacía: en el arranque, p1 se monta encima de `/storage/roms`. Por eso Windows ve los juegos en `F:` y no ve esta partición.

Datos del sistema de archivos en la lectura del 2026-12-26:

| Dato | Valor |
|---|---|
| Etiqueta | ninguna |
| Último montaje registrado | `/sysroot/storage` |
| Estado | clean |
| Bloque | 4096 |
| Inodos | 65664, libres 60869 |
| Bloques libres | 46446 |
| Espacio | 974 MiB, unos 115 MiB libres |
| Creado | 2025-05-12 21:33:49, reloj de la consola |
| Última escritura | 1970-01-15 15:03:15, reloj de la consola |
| Contador de montajes | 95 |
| Journal | 32 MiB |

El reloj de la consola no es la fecha del PC. En la lectura del 19 de diciembre por la noche el contador de montajes era 86 y los bloques libres eran 46449.

Para leerla sin escribir el journal: montar solo lectura con `ro,norecovery`. No ejecutar `fsck` ni reparar.

## Raíz de `/storage`

| Ruta | Qué contiene |
|---|---|
| `.config` | Configuración persistente. Es el directorio más importante. |
| `.emulationstation` | Enlace a `/storage/.config/emulationstation`. |
| `.cache` | Caché, swap y archivos de identidad del sistema. |
| `cores` | 365 archivos: 97 cores `.so`, 266 `.info`, más un `.jar` y un `.png`. |
| `joypads` | Perfiles RetroArch, incluido `micro_gamepad.cfg`. |
| `assets`, `overlays`, `shaders`, `database` | Recursos de RetroArch. |
| `system` | Vacío en esta lectura. |
| `savefiles`, `savestates`, `backup` | Vacíos en esta lectura. |
| `mono` | Vacío en esta lectura. |
| `roms` | Vacío en p8. Los juegos viven en p1. |
| `init.log` | Tres líneas de arranque: `fsck.auto` ausente y un montaje de `/run` fallido. |
| `playlists` | Historial de ejecución. No se copia al repositorio. |

Hay 4448 archivos, 329 directorios y 13 enlaces. El 19 de diciembre había 4446 archivos. Los dos archivos nuevos son registros de playlist.

## Configuración en `.config`

`EE_VERSION` dice `4.7`.

Arranque propio:

- `autostart.sh` advierte que no tiene efecto y remite a `custom_start.sh`.
- `custom_start.sh` espera hasta 20 segundos el nodo `/sys/devices/platform/micro_gamepad/fn_key`, luego ejecuta `r36/fn-remapeia`, `r36/brilho-aplica boot` y `r36/brilho-leitor`. También lanza `/storage/roms/autoupdate.sh` si ese archivo existe en la partición de juegos.
- `.config/r36` contiene `fn-remapeia`, `brilho-aplica`, `brilho-leitor` y `brilho-es-sync`.
- `custom_start.sh` no cambió respecto de la lectura del 19 de diciembre por la noche.

EmulationStation:

- Tema activo: `theme-JEBES-safe`.
- Idioma: `en_US`.
- `CollectionSystemsAuto` vale `all,favorites`.
- `LastSystem` vale `nds`. Después de reasignar R2 valía `all`. El 19 de diciembre por la noche valía `favorites`.
- `es_systems.cfg` define `tekko_ports` con ruta `/storage/roms/ports_scripts` y comando `/bin/bash "%ROM_RAW%"`.
- Hay una copia `es_systems.cfg.bak` del 12 de diciembre.

Audio y brillo:

- `.config/asound.conf` deja `default` como plug hacia `hw:0,0`.
- También define `softvol` y `dmix`.
- `emuelec.conf` está en `.config/emuelec/configs/emuelec.conf`. En la lectura del 2026-12-26: `ee_audio_device=spk`, `brightness.level=70`, `audio.volume=46`.
- El 19 de diciembre a las 11:53 esos valores eran brillo 30 y volumen 36. Esa noche el brillo ya era 70 y el volumen 35.

En esa misma lectura, las tres líneas finales de `emuelec.conf` dejaron de empezar por `#`. Ahora empiezan por `^#`:

- `^#netplay.server.ip=`
- `^#netplay.server.port=`
- `^#netplay.mode=`

El 19 de diciembre esas líneas seguían comentadas con `#`. Esta nota no las corrige. Cualquier arreglo pide respaldo y una prueba aparte.

Otras carpetas de `.config`: `retroarch`, `ppsspp`, `amiberry`, `hatari`, `mpv`, `pulse`, `vlc`, `splash`.

`retroarch.cfg` también cambió con el uso: `savestate_directory` apunta a `gba`, `screen_brightness` sigue en `70` y hay más líneas repetidas `video_ctx_scaling = "false"`. Esos valores los reescribe la consola al usarla.

## Pantallas en `.config/splash`

| Archivo | Papel |
|---|---|
| `splash-1080.raw` | Copia de storage. El arranque no la usa. El hash sigue siendo el RAW TEKKO original, `b3002508c8039e661d90b060aa87f9e9b0f7ff17db2a16d76308da3c38747bfd`. |
| `loading-game.png` | Pantalla que `emuelecRunEmu.sh` muestra con `mpv` al abrir un juego. Sigue siendo el PNG TEKKO `Cargando`, SHA-256 `cbf08a44a94f6410724c14f257168129d69bad913d3f25601d2cdb676beca7f8`, 17920 bytes. |
| `loading-game-std.png`, `retroarch.png`, `splash-1080.png`, `splash-std.png` | El mismo PNG TEKKO `Cargando`. |
| `blank.png`, `es_start.mp4`, `twitch-1080.png`, `youtube-1080.png` | Otros recursos de splash. |

`loading-game.png` es una imagen fija. No tiene cuadros ni animación. El GIF y el MP4 de `F:\launchimages` son otros archivos y no son esta pantalla.

## DraStic

DraStic no está en la partición de juegos. Vive en:

`/storage/.config/emulationstation/scripts/drastic/`

Ahí están el binario, `drastic.sh`, los logos y `config/drastic.cfg`. También hay archivos de sistema del emulador en `scripts/drastic/system/`. Esos archivos no se copian al repositorio y esta nota no indica cómo obtenerlos.

El 2026-12-26, después de probar R2, el SHA-256 de p8 era `51dcf6a274dc13f4c20a03970a6430cfd28e5afafc6be4ab9cb4604867c8bacd` y `drastic.cfg` seguía en `0e0e53738389e7f94a0b482990ae4cbe75ec7966152134a9aa318e279778e3dd`. Más tarde ese mismo día se escribió solo el bloque de `drastic.cfg`. La relectura del archivo dio SHA-256 `b2fcd77abb8d031fe26bf92a1682ecd804458daf318e8a13511c3537667ea07f`. No se volvió a hashear p8 entero.

`drastic.cfg` conserva el perfil ligero y el mapeo escrito:

- `frameskip_type = 2`
- `frameskip_value = 3`
- `threaded_3d = 1`
- `hires_3d = 0`
- `controls_b[CONTROL_INDEX_MENU] = 1035`, clic del stick izquierdo
- `controls_a[CONTROL_INDEX_HINGE] = 1036` y `controls_b[CONTROL_INDEX_HINGE] = 1036`, clic del stick derecho
- `controls_a[CONTROL_INDEX_TOUCH_CURSOR_PRESS] = 65535` y `controls_b[CONTROL_INDEX_TOUCH_CURSOR_PRESS] = 65535`
- `controls_b[CONTROL_INDEX_SWAP_ORIENTATION_A] = 65535`
- `controls_b[CONTROL_INDEX_SWAP_ORIENTATION_B] = 1031`, gatillo derecho
- `controls_b[CONTROL_INDEX_SWAP_SCREENS] = 1030`, gatillo izquierdo
- Las acciones sin asignar usan `65535`

`1031` es R2. `1030` es L2. El usuario todavía no ha probado este mapeo en la consola. El detalle está en [Uso de la consola y emuladores](USO-Y-EMULACION.md).

## Mandos

`/storage/joypads/micro_gamepad.cfg` no cambió y conserva:

- A=0, B=1, X=2, Y=3
- L=4, R=5, L2=6, R2=7
- Select=8, Start=9
- cruceta 13 a 16
- `input_enable_hotkey_btn = "8"`

Eso coincide con Select como hotkey de RetroArch. No demuestra que FN funcione.

## Caché e identidad

`.cache` incluye `hostname` = `UDT`, zona `America/Mexico_City`, un `swapfile` de 314572800 bytes y `connman` vacío.

También están `.cache/shadow`, `.cache/systemd-machine-id` y `.cache/random.data`. Son archivos de identidad del sistema. No se publican aquí. `random.data` cambió entre lecturas, como es esperable. La revisión de secretos del fabricante en `SYSTEM` quedó hecha el 2026-12-26 y está en [SYSTEM](SYSTEM.md). Esos archivos de p8 siguen sin publicarse.

Los logs de `.config/emuelec/logs` tienen fecha 2025-05-12. Ese reloj no es la fecha real del PC. No se copian al repositorio.

## Cómo volver a leerla

1. Conectar solo la tarjeta de trabajo e identificarla por serie y tamaño.
2. No usar `mountvol /p`.
3. Leer p8 desde el byte `658505728`, tamaño `1073762304`. Hace falta administrador para abrir el disco físico.
4. Copiar el volcado al sistema de archivos de WSL y montarlo `ro,norecovery`.
5. No montar el volcado desde `/mnt/c` o `/mnt/d` si el loop falla.

## Límites

- Esta nota describe la relectura del 2026-12-26 después de probar R2 en la consola. Un arranque posterior puede volver a cambiar logs y ajustes de uso.
- No incluye `SYSTEM`, el kernel ni la partición de juegos.
- No autoriza a escribir p8. Cualquier cambio pide respaldo y una sola clase de archivo por prueba.
