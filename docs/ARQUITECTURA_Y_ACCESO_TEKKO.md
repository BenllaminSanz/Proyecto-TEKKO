# Arquitectura y acceso físico de la TEKKO ONE

**Auditoría de solo lectura, 2026-12-15.** Referencia para futuras sesiones, en particular el reproductor MP3. La fuente principal fue la microSD de pruebas conectada por USB al PC y expuesta al kernel Ubuntu de WSL2. Se contrastaron las particiones/archivos activos con el análisis histórico de una imagen y los registros del proyecto. No se ejecutaron binarios del firmware ARM, no se arrancó la consola en este análisis y no se escribieron archivos en la microSD. Las únicas escrituras fueron temporales dentro de Ubuntu/Windows para hacer el montaje de solo lectura y el punto de loopback.

## Resumen verificado

- Lector: dispositivo USB de 64 GB, modelo `Storage Device`, serie `121220160204`; hoy Ubuntu lo enumeró como **`/dev/sdf`**, no `/dev/sde`.
- Tabla MBR y geometría observadas en vivo: 59.48 GiB, 124,735,488 sectores de 512 bytes, disk ID `0x2e7a4787`, siete particiones numeradas (no hay p4).
- Particiones montadas durante el análisis: `/dev/sdf1` FAT32 (datos/ROMs), `/dev/sdf2` FAT16 (volumen auxiliar de arranque), `/dev/sdf7` FAT16 `ARKOS` (fichero `SYSTEM`) y `/dev/sdf8` ext4 (persistencia `/storage`). Todas se montaron `ro`; en ext4 se comprobó `ro,norecovery` (sin replay del journal).
- El root de userspace **no es el contenido de sde8/sdf8**. Está dentro de `SYSTEM`, en sde7/sdf7, como SquashFS 4.0 LZO de solo lectura; el sistema persistente y configuración mutable están en ext4. La lectura vigente de `SYSTEM` está en [SYSTEM](SYSTEM.md). El inventario vigente de p8 está en [Partición Linux](PARTICION_LINUX.md).
- El firmware es una imagen personalizada de **EmuELEC 4.7-Nexus devel**, userspace ARMv7 hard-float 32 bits (`armhf`) para Allwinner `A33`, con GPU Mali-400. El `LIBREELEC_ARCH` dice `OdroidGoAdvance.aarch64`, pero los ejecutables reales observados son ELF ARM EABI5 32-bit hard-float y `/ee_arch` dice `A33`. No usar imágenes 64-bit/RK3326 por ese nombre de arquitectura discrepante.
- Arranque: U-Boot con entorno persistente -> kernel + initramfs en partición 6 -> initramfs monta p7 como `/flash`, `SYSTEM` como `/sysroot`, p8 como `/storage`, p1 como `/storage/roms`; `switch_root` a systemd. El target de systemd es `emuelec.target`; el servicio `emustation.service` arranca EmulationStation y reinicia si termina.
- `EmulationStation` y el reproductor MP3 usan el userspace del firmware, no la distro Ubuntu del PC. No están definidos globalmente `SDL_VIDEODRIVER` ni `SDL_AUDIODRIVER` en el environment del frontend; varios launchers de emuladores exportan explícitamente `SDL_AUDIODRIVER=alsa`.
- MP3: están incluidos `mpg123 1.28.2`, FFmpeg/libav, ALSA (`aplay`, `amixer`, `libasound`) y las runtime SDL2/SDL2_mixer/SDL2_ttf. **No** se encontraron compilador, `sdl2-config`, pkg-config ni cabeceras SDL; Python 3.11 y el paquete `evdev` sí están, `pygame` no. La auditoría de 2026-12-15 solo comprobó que las bibliotecas estaban presentes. Después, el reproductor SDL2_mixer sí produjo audio en hardware.
- No existen nodos de audio PCM ni `/dev/input` en el árbol SquashFS offline; la estructura `SYSTEM/dev` está vacía/ mínima. La inspección offline no permite afirmar qué nodos se crean al arrancar el kernel en hardware.

## 1. Acceso físico: Windows + WSL2 Ubuntu

### Cadena usada y evidencia real de esta sesión

1. En PowerShell listar dispositivos con la ruta instalada de `usbipd-win` (en este PC el comando no estaba en `PATH`):

   ```powershell
   & 'C:\Program Files\usbipd-win\usbipd.exe' list
   ```

   El lector se vio como `BUSID 2-2`, VID:PID `14cd:1212`, `Dispositivo de almacenamiento USB`, estado `Shared`.

2. El dispositivo ya estaba adjunto cuando comenzó la auditoría: al ejecutar `usbipd attach --wsl --busid 2-2`, usbipd contestó que ya estaba conectado a un cliente. No se efectuó un attach nuevo. El mensaje de la persona confirmó que aparecía en Ubuntu como `/dev/sdf` (la letra de bloque puede variar entre sesiones). No asumir `sde` aunque así apareciera la vez anterior.

3. Ubuntu confirmó con `lsblk -b -o NAME,PATH,TYPE,SIZE,FSTYPE,LABEL,UUID,PARTUUID,MOUNTPOINTS,MODEL,SERIAL` el dispositivo de 63,864,569,856 bytes, modelo `Storage Device`, serie `121220160204`. Identidad adicional `udevadm`: `ID_BUS=usb`, `ID_MODEL=Storage_Device`, `ID_SERIAL=Mass_Storage_Device_121220160204-0:0`.

4. La primera comprobación del agente encontró `sudo -n` sin privilegio y el lector ausente; después, la persona autorizó temporalmente acceso directo y configuró en Ubuntu una regla sudoers sin contraseña. A continuación `sudo -n true` funcionó y el disco estaba conectado. **Corrección importante:** adjuntar un USB a WSL, que Ubuntu lo enumere, y permitir `sudo` son estados distintos. En adelante, confirmar ambos en cada sesión. La ruta estándar de conexión cuando no está adjunto es:

   ```powershell
   & 'C:\Program Files\usbipd-win\usbipd.exe' attach --wsl --busid 2-2
   ```

   Si responde “already attached”, no forzar cambios: mirar `lsblk` en Ubuntu. Antes de empezar confirmar el lector por modelo/serie/capacidad/UUID de las particiones, nunca solo por `/dev/sdX`.

5. Para acceso de auditoría, crear mountpoints en el filesystem de WSL, luego montar solo lectura. Se usaron `/dev/sdf8` → `/mnt/teko_sys` (`ext4`, opciones verificadas `ro,norecovery`), `/dev/sdf7` → `/mnt/teko_arkos` (`vfat -o ro`) y `/dev/sdf1` → `/mnt/teko_data` (`vfat -o ro`). `norecovery` (equivalente de ext4 a `noload`) evita replay/escritura del journal. Se creó además un loop read-only temporal sobre `/mnt/teko_arkos/SYSTEM` y se montó SquashFS en `/var/tmp/tekko-root`; la propia imagen en disco permaneció sin modificar.

6. Para un flujo de **modificación** autorizado (no fue este análisis), preferir imagen/backup de la tarjeta y una política de escritura explícita. Al cerrar, primero desmontar el root loop y liberar loop; después `sync`; luego `umount` de los montajes externos en orden datos, ARKOS y ext4; confirmar con `findmnt` que no aparecen; finalmente, en PowerShell:

   ```powershell
   & 'C:\Program Files\usbipd-win\usbipd.exe' detach --busid 2-2
   & 'C:\Program Files\usbipd-win\usbipd.exe' list
   ```

   Solo entonces desconectar el lector. Durante la sesión auditada aún no se ha realizado el desmontaje final; se hará después de guardar/verificar este informe. El `detach` es una operación de Windows aparte del `umount` de Linux y requiere que el dispositivo esté en el estado apropiado. No se ejecutó en esta sesión.

### Variaciones/correcciones del procedimiento anterior

- La sesión de Ports del 15 de diciembre vio el mismo lector como `/dev/sde`; esta sesión lo vio como `/dev/sdf`. Ambos identificadores corresponden a la misma serie/UUID/capacidad, y los puntos `/mnt/teko_*` pueden quedar en el namespace WSL tras un cambio de nombre. Antes de desmontar hay que comprobar el `SOURCE` real por `findmnt`, no copiar comandos antiguos.
- `usbipd` no estaba disponible como comando corto dentro de PowerShell; invocarlo por `C:\Program Files\usbipd-win\usbipd.exe` funcionó.
- `sudo -n` no está garantizado al iniciar WSL ni es equivalente a “dispositivo adjunto”. La persona habilitó acceso temporal explícitamente; retirarlo/revocar sudo es responsabilidad del usuario después del cierre.
- No usar una instrucción genérica `sudo mount /dev/sdX8 ...` para auditoría: ext4 puede reproducir el journal. Usar `ro,norecovery` (o `ro,noload`) y comprobar en `findmnt` que las opciones indican `ro`.

## 2. Particiones, montajes y roles

### Tabla observada (`fdisk -l /dev/sdf`, `lsblk -f`)

Sectores de 512 bytes. Nombres/UUID de la salida en esta sesión:

| Nodo | Inicio | Fin | Sectores | Tamaño | Tipo MBR | Fs/etiqueta | UUID | Papel comprobado o derivado del initramfs |
|---|---:|---:|---:|---:|---|---|---|---|
| `/dev/sdf1` (p1) | 3,383,336 | 124,735,487 | 121,352,152 | 57.9 GiB | `0x0b` FAT32 | vfat, sin etiqueta | `000A-BB56` | UDISK/ROMs; el initramfs monta el dispositivo primario `mmcblk0p1` en `/storage/roms`. |
| `/dev/sdf2` (p2) | 73,728 | 139,263 | 65,536 | 32 MiB | `0x06` FAT16, bootable | FAT16 `Volumn` | sin UUID mostrado | Volumen auxiliar de arranque. Contiene fonts, logo, carpeta `bat/`, archivos de personalización y `magic.bin`; no es el kernel ni el SquashFS. |
| `/dev/sdf3` (p3) | 1 | 3,383,336 | 3,383,336 | 1.6 GiB | `0x85` extended | contenedor MBR | — | Contiene p5–p8 como lógicas. Tabla no ordenada por LBA. |
| `/dev/sdf5` (p5) | 139,264 | 172,031 | 32,768 | 16 MiB | `0x83` Linux | datos/entorno U-Boot | — | Entorno persistente de U-Boot; strings leídos incluyen bootcmd/args (ver abajo). |
| `/dev/sdf6` (p6) | 172,032 | 237,567 | 65,536 | 32 MiB | `0x83` Linux | contenedor Android `boot` | — | Encabezado `ANDROID!`, kernel 10,729,636 bytes y ramdisk gzip 3,104,502 bytes, página 2048. La cabecera contiene cmdline para root p7 y disk p8. |
| `/dev/sdf7` (p7) | 237,568 | 1,286,143 | 1,048,576 | 512 MiB | `0x83` Linux | FAT16 `ARKOS`, UUID `1108-1713` | `1108-1713` | Volumen boot/flash del initramfs; incluye `/SYSTEM` (421,666,816 bytes) y `low_pwr.bmp`. Montado en `/flash`; `/flash/SYSTEM` es root SquashFS. La lectura vigente está en [SYSTEM](SYSTEM.md). |
| `/dev/sdf8` (p8) | 1,286,144 | 3,383,335 | 2,097,192 | 1 GiB | `0x83` Linux | ext4 | `a83fb961-c639-4521-9722-37c79eccb2c9` | Almacenamiento persistente, montado `/storage`. El inventario está en [Partición Linux](PARTICION_LINUX.md). |

MBR disk ID `0x2e7a4787`, `lsblk` informa PARTUUIDs `2e7a4787-01` … `-08`. La tabla se declara con p1 solapando el último sector del contenedor extendido (p1 comienza en 3,383,336 y p3 termina en 3,383,336 inclusive); el layout es atípico pero la tarjeta arranca según pruebas previas del usuario. No reparar/reparticionar por esta observación.

### `/etc/fstab` y puntos temporales

- En el root SquashFS, `/etc/fstab` existe y mide **0 bytes**. No hay definiciones estáticas de montaje allí. Initramfs realiza las monturas antes de `switch_root`, y systemd usa targets/unidades para el resto.
- El ext4 p8 se monta en el equipo como `/storage`. Un symlink en el root apunta `/storage/.config/emulationstation` para la configuración de ES; el filesystem p8 es el lugar persistente real.
- Durante esta auditoría en WSL, los mounts equivalentes fueron `/mnt/teko_sys` para p8, `/mnt/teko_arkos` para p7 y `/mnt/teko_data` para p1, todos solo lectura. Esos nombres no son mountpoints nativos de la consola.

### Identificación observada y corrección

`/etc/os-release`: EmuELEC `4.7-Nexus_devel_20260811171003`, `COREELEC_PROJECT=Allwinner`, `COREELEC_DEVICE=A33`, aunque sus etiquetas `LIBREELEC_ARCH`/`COREELEC_ARCH` dicen `OdroidGoAdvance.aarch64`. `/ee_arch` contiene `A33`. EmulationStation es ELF32 ARM EABI5 con intérprete `ld-linux-armhf.so.3`; también lo son `bash`, `mpg123`, `ffmpeg`, `python3.11`. Por tanto la ABI ejecutada es armhf, no AArch64.

El `ISSUE` genérico describe EmuELEC como basado en CoreELEC para dispositivos Amlogic, pero la identificación concreta de esta compilación nombra Allwinner A33. Las cadenas históricas RK3326/Rockchip y el alias `aarch64` no son evidencia suficiente para inferir el SoC o ABI del userspace.

## 3. Boot chain hasta EmulationStation

### Firmware y initramfs

1. **Bootloader/entorno:** la partición p5 contiene strings legibles de configuración:

   ```text
   bootcmd=run setargs_mmc boot_normal
   console=ttyS2,115200
   mmc_root=/dev/mmcblk0p7
   disk=/dev/mmcblk0p8
   boot_normal=sunxi_flash read 40007800 boot;boota 40007800
   ```

   El MBR marca p2 bootable, pero la evidencia no autoriza atribuir por sí sola el código U-Boot a p2 ni reconstruir todas las operaciones del bootloader. Es registro persistente, no prueba de secuencia ejecutada en esta inspección.

2. **Kernel/ramdisk:** cabecera Android `boot` en p6. Cmdline estática leída:

   ```text
   console=ttyS2,115200 root=/dev/mmcblk0p7 init=/init disk=/dev/mmcblk0p8
   ion_cma_512m=8m ion_cma_1g=176m ion_carveout_512m=0m ion_carveout_1g=150m
   coherent_pool=4m loglevel=4 partitions=bootloader@mmcblk0p2:env@mmcblk0p5:
   boot@mmcblk0p6:rootfs@mmcblk0p7:storage@mmcblk0p8:UDISK@mmcblk0p1
   boot_type=1 config_size=0
   ```

3. **Initramfs:** gzip extraído en un directorio temporal de Ubuntu para inspección (no se altera p6). `/init` monta proc/sys/devtmpfs/run; espera a que exista `root`; ejecuta en este orden `check_disks`, `mount_flash`, `mount_sysroot`, `mount_storage`, `mount_roms`, `prepare_sysroot`.
   - `root=/dev/mmcblk0p7` se monta de solo lectura en `/flash`.
   - `/flash/SYSTEM` se monta como loop `ro` en `/sysroot` (SquashFS).
   - `disk=/dev/mmcblk0p8` se monta `rw,noatime` en `/storage` en el arranque normal.
   - `mount_roms()` fija el path activo `/dev/mmcblk0p1` y monta vfat `utf8` en `/storage/roms`. El comentario “quien primero registre será mmcblk0” reconoce una dependencia del orden de detección; aunque hay comentarios antiguos de alternativa mmcblk1, la ruta activa es mmcblk0p1.
   - `prepare_sysroot()` mueve `/flash` y `/storage` al root futuro; luego `switch_root` ejecuta `/usr/lib/systemd/systemd`.

4. **Systemd y autostart:** `default.target` enlaza con `emuelec.target`; en `emuelec.target.wants` están `emuelec-autostart.service` y `emustation.service`. El autostart corre `/usr/bin/emuelec_autostart.sh` como oneshot, crea el enlace de `.emulationstation`, aplica ajustes, restaura recursos/configuraciones y ejecuta `mount_romfs.sh` para asegurar `/storage/roms`. Al final selecciona RetroArch o, por defecto, marca `/var/lock/start.games` y hace `systemctl start emustation`.

5. **EmulationStation:** `emustation.service` requiere `/var/lock/start.games`; fija `HOME=/storage`, carga `/storage/.config/emulationstation/scripts/es_env.sh`, corre `emustation-config` y `/usr/bin/killes.sh` como pre-start, luego `emulationstation`; `Restart=always`, `RestartSec=2`. Así queda como frontend de control/pantalla al que vuelve un juego cuando sale. No se deduce de estos archivos el reparto de eventos físicos en ejecución: depende de input SDL/eventlircd y del propio frontend.

### Imágenes de encendido

La inspección posterior del 2026-12-19 separa dos pantallas. `bootlogo.bmp` de p2 es la primera imagen. La segunda es `/usr/config/splash/splash-1080.raw` dentro de `SYSTEM`: `show-version.service`, pedido por `basic.target`, ejecuta el guion `/usr/bin/lsb_release`, que reproduce ese RAW con `ffplay`. El usuario confirmó en consola esa segunda ruta con una imagen de prueba y, después, con la versión TEKKO `Modificada`. En esa última prueba el sistema arrancó. La copia de `/storage/.config/splash` no es la ruta que abre ese guion. El detalle y el respaldo están en [Imágenes de arranque](IMAGENES_DE_ARRANQUE.md).

### Autostart personalizado y unidades activas

- `/etc/rc.local`: **no existe** en el root SquashFS.
- `autostart.sh`: existe en el persistente, pero su propio comentario dice que no se usa y que se debe utilizar `custom_start.sh`.
- `/storage/.config/custom_start.sh` contiene ramas `before` y después; ambas salen `0` sin acciones activas. La llamada a custom_start está comentada dentro de `emuelec_autostart.sh`; no afirmar que se ejecute en este build sin una prueba en vivo. El servicio systemd de autostart sí queda verificado.
- No existe `/home/ark` ni `/usr/local/bin` en este diseño LibreELEC/EmuELEC. No buscar scripts de arranque allí como si fuera una distro desktop.
- Unidades habilitadas de interés para sonido/controles: `envconfig.service`, `pulseaudio.service`, `eventlircd.service`, `udt-headphones.service`, `udt-hotkeys.service`, `udt_battery.service`, `udt_pwr.service`; `emustation.service` y `emuelec-autostart.service`, entre otras. Se examinó la configuración instalada y los symlinks `.wants`; no se consultó `systemctl` de un sistema arrancado, por lo que la lista indica **habilitación de imagen**, no estado actual en hardware.

### Variables de entorno relevantes

Fuentes leídas: `/etc/profile.d/98-busybox.conf`, `99-emuelec.conf`, `99-pulseaudio.conf` y la `EnvironmentFile` persistente para EmulationStation.

```text
PATH base: /usr/bin:/usr/sbin
LD_LIBRARY_PATH base: /usr/lib
LD_LIBRARY_PATH EmuELEC: /emuelec/lib:/emuelec/lib32:${LD_LIBRARY_PATH}
PATH EmuELEC: /emuelec/scripts:/emuelec/bin:/usr/bin/batocera:/storage/roms/bios/jdk/bin/:${PATH}
LD_LIBRARY_PATH pulseaudio: ${LD_LIBRARY_PATH}:/usr/lib/pulseaudio
SDL_GAMECONTROLLERCONFIG_FILE=/storage/.config/SDL-GameControllerDB/gamecontrollerdb.txt
EMUELEC=【ツ】
```

`es_env.sh` persistente define `HOME=/storage`, `PATH=/emuelec/scripts:/emuelec/bin:/usr/bin:/usr/sbin:/storage/.config/emulationstation/scripts:/usr/bin/batocera`; deja comentados `LD_LIBRARY_PATH` y `SDL_AUDIODRIVER=alsa`. **No se encontró una exportación global activa de `SDL_VIDEODRIVER` ni de `SDL_AUDIODRIVER` en profiles/unidad/environmentfile**. Scripts individuales de PSP, Hatari y varios emuladores sí hacen `export SDL_AUDIODRIVER=alsa`; `rr_audio.sh` escoge `pulseaudio` o `alsa` según preferencia. La ausencia de una asignación global significa autodetección para aplicaciones que no la exportan.

## 4. Inventario MP3 / audio-video para la siguiente fase

Inventario del root SquashFS de la tarjeta, sin ejecutar binarios ARM en WSL. Las rutas son dentro del sistema de la consola (`/usr/bin`, `/usr/lib`), no Ubuntu.

| Área | Hecho inspeccionado | Consecuencia para MP3 |
|---|---|---|
| ABI | Ejecutables principales ELF32 ARM, EABI5, `ld-linux-armhf.so.3`; scripts construidos con toolchain Cortex-A7, `-mfloat-abi=hard`, `-mfpu=neon-vfpv4`. | Compilar enlace cruzado como ARM Linux hard-float compatible; no usar binario x86_64/Windows/arm64. |
| SDL2 | Runtime `libSDL2-2.0.so.0` → `.so.0.9.0`; `libSDL2_image` runtime `.0.600.3`; `libSDL2_mixer` `.0.700.0`; `libSDL2_ttf` `.0.18.0`; `libSDL2_gfx` `.0.0.2`; `libSDL2_net` `.0.0.1`. | Libraries runtime comprobadas en `/usr/lib`. No son headers ni garantía de que un sample mixer abra el dispositivo. |
| SDL1 | `libSDL-1.2.so.0` / `.1.2.69` existe además de SDL2. | No mezclar ABI SDL1 y SDL2. |
| Audio/ALSA | `aplay`, `amixer`, `alsatplg`, `alsaucm`; `libasound.so.2` → `.2.0.0`. El perfil de compilación de alsa-lib incluye ALSA `1.2.8` (strings de build); no se obtuvo versión por ejecución del propio firmware. Persistente `/storage/.config/asound.conf` dirige `default` playback y capture a `hw:0,0`; define `softvol` con control `Master Playback Volume` y un `dmix` con period_size 512, buffer_size 2048. | Hay herramientas/libs, y una configuración directa específica de placa. Evitar `default` genérico/controles supuestos: son relevantes card 0 y los nombres reales del mixer. No escribir mixer ni reproducir durante auditorías. |
| mpg123 | `/usr/bin/mpg123`, ELF32 ARM. Strings identifican `mpg123 1.28.2`; `libmpg123.so.0` → `.0.46.3`. | Presente, pero el historial de pruebas registra fallo real de salida ALSA `rc=133`; no tratar disponibilidad como funcionamiento. |
| FFmpeg | `/usr/bin/ffmpeg`, `/usr/bin/ffprobe`, ELF32 ARM. Libs instaladas `libavcodec.so.58.134.100`, `libavformat.so.58.76.100`, `libavutil.so.56.70.100`. Cadenas de compilación: target ARM Cortex-A7, hard-float NEON; `--disable-alsa`, `--enable-libmp3lame`, codecs y filtros selectos; `ffplay` habilitado en la configuración de build. | FFmpeg runtime existe, pero no es un backend directo ALSA según flags de compilación observados. No se pudo obtener `ffmpeg -version` ejecutándolo en el root host (ABI); la versión mayor de libavcodec es 58, no reportar una versión exacta de ffmpeg sin ejecución/metadata fiable. |
| Python | `python`, `python3` enlazan a `/usr/bin/python3.11`, ELF32 ARM; existe árbol `python3.11` y `site-packages` con `evdev 1.6.1`, `PyGObject`, dbus, pyudev. | Hay intérprete Python; versión menor 3.11 comprobada por nombres/rutas. No se confirmó patchlevel mediante ejecución en la consola. |
| Pygame / dev | No existe directorio `site-packages/pygame`; tampoco `SDL.h`/`SDL_mixer.h`, `sdl2-config`, pkg-config, gcc, cc, clang, make, cmake o ninja en el root examinado. | No hay toolchain de desarrollo local en la consola. Hace falta sysroot/toolchain armhf compatible, no instalar compilador en el sistema raíz. |
| SDL bindings | `evdev` Python existe; Pygame no. | Input Python vía evdev es posible como dirección de investigación en build compatible, pero dispositivo/input real debe validarse en consola. |
| Nodos dispositivos | El SquashFS empaqueta `SYSTEM/dev` vacío/mínimo. En el Ubuntu inspector actual, `/dev/snd` solo tiene `timer`; `/dev/input` no existe en el contenedor observado. | Ninguno de esos nodos Ubuntu describe la consola física. La extracción offline no contiene device nodes generados por el kernel. Ver en una consola arrancada `/dev/snd`, `/proc/asound/cards`, `/dev/input/event*`, `/proc/bus/input/devices` y mixer; no extrapolar nodos del host. |
| GPU/render | `libEGL`, `libGLESv1_CM`, `libGLESv2`, `libmali`; módulos base incluyen `disp.ko`, `mali.ko`, `gpio-sunxi.ko`, `udt_joystick.ko`. | El dispositivo usa ruta gráfica integrada; SDL driver/renderer y interacción con EmulationStation requieren ensayo en dispositivo, no seleccionarlos por suposición. |

### Lección específica del reproductor MP3

La tarjeta contiene `/storage/roms/music` y el sistema ES ya tiene ese menú configurado. La línea activa observada para Música es:

```xml
<path>/storage/roms/music</path>
<command>/bin/bash /storage/roms/music/play.sh "%ROM_RAW%"</command>
```

`/storage/.config/asound.conf` hace `default` un alias ALSA con salida directa `hw:0,0` y además define `softvol`/`dmix`. Los historiales del reproductor registran que `mpg123` decodifica el MP3 (`decode_test_rc=0`) pero falla al escribir audio por ALSA, aun probando `hw:0,0` y activando mixer, con código 133. Esa ruta `mpg123` falló. La ruta que sí funcionó en consola es SDL2_mixer, usada por el reproductor v1 y por la v3 actual. El detalle de audio validado está en `docs/MEMORIA_TECNICA_IA.md`.

Antes de reproducir, en una sesión física de consola (no por la microSD montada offline), capturar evidencia de solo lectura: `cat /proc/asound/cards`, `aplay -l`, `aplay -L`, `amixer -c 0 contents`, `/proc/asound/pcm`, `ls -l /dev/snd`, `/proc/bus/input/devices`, `ls -l /dev/input`; revisar salida efectiva de `env` desde un launcher y cargar `ldd`/dependencias del binario armhf. No usar la `alsa-utils` de Ubuntu para inferir rutas de dispositivo de la consola.

## Qué queda obsoleto o corregido respecto a la base anterior

1. **`/dev/sde` no es identidad estable.** El historial anterior verificó `/dev/sde` con la misma serie; hoy el lector idéntico fue `/dev/sdf`. Usar modelo + serie + tamaño + UUID, enumerar particiones y hacer `findmnt` antes de todo mount/unmount.
2. **El mapa p1/p2/p5/p6/p7/p8 histórico se mantiene**, y hoy se contrastó con `fdisk`, `lsblk`, UUID, contenido de `/SYSTEM`, ext4 y encabezado Android en la tarjeta física. Se precisa p2 como auxiliar con ficheros de logo/font; p7 como volumen con archivo SYSTEM, no userspace vivo por sí solo; p8 como persistencia; `/etc/fstab` vacío.
3. **Sustituir la hipótesis anterior “no sé relación RK3326/Allwinner”** por el hecho actual del userspace: `COREELEC_DEVICE=A33`, `/ee_arch=A33`, ejecutables ARM 32-bit hard-float, GLES/Mali. La lectura del chip físico desde esta sesión no se hizo; queda como discrepancia hardware/marketing separada.
4. **Corregir la afirmación previa de “RK3326 / A33”**: no es una plataforma userspace RK3326 aarch64. Strings/campos `OdroidGoAdvance.aarch64` son metadatos de build contradictorios; el ELF runtime y `A33` establecen la ABI y target declarado con mayor fuerza.
5. **Boot chain** ya no se documenta como pura inferencia de una imagen: los offsets/UUIDs y contenidos se han leído de la microSD activa en modo read-only; además se extrajo el initramfs de p6 y se verificó su montaje/switch_root. No se inspeccionó hardware encendido en vivo.
6. **Variables SDL**: que una aplicación de juego haya recibido `SDL_AUDIODRIVER=alsa` no implica que EmulationStation lo exporte globalmente. La ES `EnvironmentFile` lo deja comentado; los scripts individuales son los que lo establecen.
7. **Inventario MP3 previo era incompleto**: Python 3.11 y `evdev` existen; ffmpeg/ffprobe y la pila ALSA runtime están presentes, junto con SDL2_mixer y SDL2_ttf. No están Pygame, cabeceras SDL ni compilador host-target. Esta auditoría no validó SDL2_mixer. Las pruebas posteriores de v1 y v3 sí lo validaron en hardware.
8. **No se puede documentar un “listado de servicios activos” como observado físicamente**: se comprobaron los symlinks `.wants` de la imagen y sus definiciones, no el estado `systemctl` en una consola encendida.
9. **Las rutas de sesión `/mnt/teko_sys`, etc. son temporales del PC/WSL.** No deben confundirse con `/storage`, `/flash` y `/storage/roms` de la consola.

## Límites de evidencia y seguridad

- Auditoría offline y read-only de una tarjeta; no se capturó boot log/UART ni se arrancó la consola. Por eso los device nodes, services runtime, entorno final heredado por un proceso y controles reales de audio quedan por validar en hardware encendido.
- `unsquashfs -s` vio un SquashFS 4.0, LZO, block size 512 KiB, 12,277 inodes, archivo `SYSTEM` 421,666,816 bytes.
- No se reparó el MBR atípico, no se ejecutó `fsck`, no se cambió mixer, no se hicieron pruebas de audio y no se alteró archivo alguno de microSD.
- Tratar nombres, ROMs y canciones de la partición de datos como contenido personal. No copiar al repositorio.

## Cierre de acceso de auditoría

Tras guardar y revisar esta documentación, comprobar con `findmnt` los montajes actuales y sus fuentes, desmontar también `/var/tmp/tekko-root` y `/var/tmp/tekko-boot` (y el mountpoint accidental `/mnt//mnt/teko_root` si continúa), desconectar `/dev/loop0` tras desmontar su filesystem, ejecutar `sync` y desmontar p1, p7, p8. Confirmar que no queda ninguno montado. La persona debe ejecutar `usbipd detach --busid 2-2` desde Windows; no decir que puede retirar el USB antes de esa confirmación.
