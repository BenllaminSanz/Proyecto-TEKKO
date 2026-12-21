# Partición Linux de la TEKKO ONE

Esta nota describe la partición ext4 de persistencia. Sirve para que otra sesión sepa qué hay ahí, qué no hay, y qué no debe copiarse al repositorio. La lectura es de la tarjeta de trabajo, serie `121220160204`, tamaño `63864569856` bytes.

La tarjeta no estaba conectada al PC en el momento de redactar esta nota. El contenido sale de la relectura de p8 hecha el 2026-12-19 a las 11:53, después de homologar las pantallas de carga y antes de la prueba de consola de esa noche. El SHA-256 de esa partición es `1d3bad3b3969d0ed320c0bfe2276fab562b3985481117fadeed8351b52abd506`. Un arranque posterior puede cambiar logs y fechas. La estructura leída sigue siendo la referencia hasta una nueva lectura en vivo.

No se exploró `SYSTEM` en esta pasada. Esa revisión queda aparte.

## Qué es esta partición

p8 es ext4, UUID `a83fb961-c639-4521-9722-37c79eccb2c9`. Empieza en el byte `658505728` y mide `1073762304` bytes. En la consola se monta como `/storage`. Windows no le asigna letra.

No es el sistema raíz. El raíz está en el SquashFS `SYSTEM`, dentro de p7. p8 guarda configuración, cores, BIOS de emulador, partidas y pantallas de carga. La carpeta `roms` de p8 está vacía: en el arranque, p1 se monta encima de `/storage/roms`. Por eso Windows ve los juegos en `F:` y no ve esta partición.

Datos del sistema de archivos en esa lectura:

| Dato | Valor |
|---|---|
| Etiqueta | ninguna |
| Último montaje registrado | `/sysroot/storage` |
| Estado | clean |
| Bloque | 4096 |
| Inodos | 65664, libres 60872 |
| Bloques libres | 46449 |
| Espacio | 974 MiB, 792 MiB usados, 115 MiB libres |
| Creado | 2025-05-12 21:33:49, reloj de la consola |
| Última escritura | 2026-12-19 11:43:09 |
| Journal | 32 MiB |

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

Hay 4446 archivos, 329 directorios y 13 enlaces.

## Configuración en `.config`

`EE_VERSION` dice `4.7`.

Arranque propio:

- `autostart.sh` advierte que no tiene efecto y remite a `custom_start.sh`.
- `custom_start.sh` espera hasta 20 segundos el nodo `/sys/devices/platform/micro_gamepad/fn_key`, luego ejecuta `r36/fn-remapeia`, `r36/brilho-aplica boot` y `r36/brilho-leitor`. También lanza `/storage/roms/autoupdate.sh` si ese archivo existe en la partición de juegos.
- `.config/r36` contiene `fn-remapeia`, `brilho-aplica`, `brilho-leitor` y `brilho-es-sync`.

EmulationStation:

- Tema activo: `theme-JEBES-safe`.
- Idioma: `en_US`.
- `es_systems.cfg` define `tekko_ports` con ruta `/storage/roms/ports_scripts` y comando `/bin/bash "%ROM_RAW%"`.
- Hay una copia `es_systems.cfg.bak` del 12 de diciembre.

Audio:

- `.config/asound.conf` deja `default` como plug hacia `hw:0,0`.
- También define `softvol` y `dmix`.
- `emuelec.conf` está en `.config/emuelec/configs/emuelec.conf`. En esa lectura: `ee_audio_device=spk`, `brightness.level=30`, `audio.volume=36`.

Otras carpetas de `.config`: `retroarch`, `ppsspp`, `amiberry`, `hatari`, `mpv`, `pulse`, `vlc`, `splash`.

## Pantallas en `.config/splash`

| Archivo | Papel |
|---|---|
| `splash-1080.raw` | Copia de storage. El arranque no la usa. El hash sigue siendo el RAW TEKKO original, `b3002508c8039e661d90b060aa87f9e9b0f7ff17db2a16d76308da3c38747bfd`. |
| `loading-game.png` | Pantalla que `emuelecRunEmu.sh` muestra con `mpv` al abrir un juego. Ahora es el PNG TEKKO `Cargando`, 17920 bytes. |
| `loading-game-std.png`, `retroarch.png`, `splash-1080.png`, `splash-std.png` | El mismo PNG TEKKO `Cargando`. |
| `blank.png`, `es_start.mp4`, `twitch-1080.png`, `youtube-1080.png` | Otros recursos de splash. |

`loading-game.png` es una imagen fija. No tiene cuadros ni animación. El GIF y el MP4 de `F:\launchimages` son otros archivos y no son esta pantalla.

## DraStic

DraStic no está en la partición de juegos. Vive en:

`/storage/.config/emulationstation/scripts/drastic/`

Ahí están el binario, `drastic.sh`, los logos y `config/drastic.cfg`. También hay archivos de sistema del emulador en `scripts/drastic/system/`. Esos archivos no se copian al repositorio y esta nota no indica cómo obtenerlos.

`drastic.cfg` leído en esta partición:

- `frameskip_type = 2`
- `frameskip_value = 3`
- `threaded_3d = 1`
- `hires_3d = 0`
- `CONTROL_INDEX_SWAP_ORIENTATION_B = 100`
- Las acciones sin asignar usan `65535`

La guía de uso registra que el 12 de diciembre el usuario dejó Swap Orientation B en none. El archivo leído no usa `65535` en esa acción. Hasta una nueva prueba en consola, el valor del archivo es `100`.

## Mandos

`/storage/joypads/micro_gamepad.cfg` conserva:

- A=0, B=1, X=2, Y=3
- L=4, R=5, L2=6, R2=7
- Select=8, Start=9
- cruceta 13 a 16
- `input_enable_hotkey_btn = "8"`

Eso coincide con Select como hotkey de RetroArch. No demuestra que FN funcione.

## Caché e identidad

`.cache` incluye `hostname` = `UDT`, zona `America/Mexico_City`, un `swapfile` de 314572800 bytes y `connman` vacío.

También están `.cache/shadow`, `.cache/systemd-machine-id` y `.cache/random.data`. Son archivos de identidad del sistema. No se publican aquí. La revisión de secretos del fabricante en `SYSTEM` queda para después.

Los logs de `.config/emuelec/logs` tienen fecha 2025-05-12. Ese reloj no es la fecha real del PC. No se copian al repositorio.

## Cómo volver a leerla

1. Conectar solo la tarjeta de trabajo e identificarla por serie y tamaño.
2. No usar `mountvol /p`.
3. Leer p8 desde el byte `658505728`, tamaño `1073762304`. Hace falta administrador para abrir el disco físico.
4. Copiar el volcado al sistema de archivos de WSL y montarlo `ro,norecovery`.
5. No montar el volcado desde `/mnt/c` o `/mnt/d` si el loop falla.

## Límites

- Esta nota no sustituye una lectura en vivo posterior al último arranque.
- No incluye `SYSTEM`, el kernel ni la partición de juegos.
- No autoriza a escribir p8. Cualquier cambio pide respaldo y una sola clase de archivo por prueba.
