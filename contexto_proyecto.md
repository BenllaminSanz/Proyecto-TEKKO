# Estructura del Proyecto

Nota de 2026-12-28: este volcado conserva rutas históricas y no es la referencia vigente. Usar `README.md`, `docs/MEMORIA_TECNICA_IA.md`, `docs/PARTICION_LINUX.md`, `docs/SYSTEM.md` y `docs/USO-Y-EMULACION.md`. En reproductores, `reproductor-mp3/reproductor-v4` está completamente confirmado en consola física (Parche Audio v3.1, volumen unificado `0–100%`, ahorro de pantalla con `X >= 0.7 s`, carátulas con `libturbojpeg`/`libpng16` y `BTN_START=9`), `reproductor-v3` se conserva intacta como estable anterior y `reproductor-v1` como rollback; la suite vigente vive en `tests/test_reproductor_v4.py`, `tests/test_optimizacion_reproductor.py` y `tests/test_consola_tekko.py`.
```
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\docs
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\hola-mundo-tekko
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\reproductor-mp3
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\tests
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\.gitignore
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\CHANGELOG.md
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\contexto_proyecto.md
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\README.md
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\docs\analisis-arranque-tekko.md
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\docs\ARQUITECTURA_Y_ACCESO_TEKKO.md
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\docs\GUIA_RESTAURACION_Y_MIGRACION.md
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\docs\HALLAZGOS-PERSONALIZACION.md
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\docs\MEMORIA_TECNICA_IA.md
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\docs\USO-Y-EMULACION.md
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\hola-mundo-tekko\gamelist-entry.xml
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\hola-mundo-tekko\GUIA-PORTS.md
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\hola-mundo-tekko\hola-mundo.c
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\hola-mundo-tekko\hola-mundo.sh
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\hola-mundo-tekko\ports-gamelist.xml
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\hola-mundo-tekko\ports-system-entry.xml
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\hola-mundo-tekko\README.md
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\reproductor-mp3\hola-audio-entry.xml
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\reproductor-mp3\hola-audio-launcher.sh
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\reproductor-mp3\hola-audio.py
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\reproductor-mp3\play.sh
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\reproductor-mp3\probar-audio-sdl.sh
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\reproductor-mp3\probe_sdl_mixer.py
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\reproductor-mp3\README.md
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\reproductor-mp3\reproductor-v1-entry.xml
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\reproductor-mp3\reproductor-v1-launcher.sh
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\reproductor-mp3\reproductor-v1-README.md
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\reproductor-mp3\reproductor-v1.py
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\reproductor-mp3\reproductor-v2-entry.xml
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\reproductor-mp3\reproductor-v2-launcher.sh
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\reproductor-mp3\reproductor-v2-README.md
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\reproductor-mp3\reproductor-v2.py
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\reproductor-mp3\test-mp3-README.txt
C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\tests\test_optional_sdl_symbol.py
```


---
## Archivo: C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\docs\analisis-arranque-tekko.md
```
# AnÃ¡lisis tÃ©cnico de la TEKKO ONE

## Resumen

Este informe documenta el anÃ¡lisis de solo lectura de una imagen de la microSD incluida con una consola TEKKO ONE y de las fotografÃ­as del equipo. La placa muestra la revisiÃ³n `GA36-MB V1.2-20260416`. La fotografÃ­a permite leer Rockchip RK3326; una inspecciÃ³n posterior de los binarios identificÃ³ el userspace como Allwinner A33, segÃºn la actualizaciÃ³n al final. El usuario confirmÃ³ que una copia de la imagen, grabada en otra microSD y ampliada para usar su capacidad, inicia correctamente en la consola.

El firmware analizado contiene U-Boot 2017.09, un kernel Linux dentro de un contenedor Android `boot`, initramfs y un sistema raÃ­z SquashFS. El userspace se identifica como **EmuELEC 4.7-Nexus de desarrollo**, personalizado por el proveedor. La palabra `ARKOS` aparece en etiquetas y en el identificador OEM, pero no identifica el userspace como una instalaciÃ³n estÃ¡ndar de ArkOS.

El informe no incluye imÃ¡genes de disco, firmware, ROMs, BIOS, fotos ni extracciÃ³n del sistema. Los detalles proceden de la inspecciÃ³n de archivos aportados por el usuario; no son una imagen de firmware para instalar.

## Procedencia e integridad de las imÃ¡genes

- La imagen `Tekko_Original - copia.img` fue obtenida por el usuario de la microSD incluida con la consola.
- TamaÃ±o: **53 726 937 088 bytes**, 104 935 424 sectores de 512 bytes.
- `Tekko_Original.img` tiene el mismo tamaÃ±o. Se calculÃ³ SHA-256 integral en ambas y coincidiÃ³: `947aedeb4e1295985a7f50563fcc3bc1b7c506617da5fa51a339b9387e8409d5`. Los archivos examinados son idÃ©nticos byte por byte.
- El usuario grabÃ³ una copia en otra microSD, ampliÃ³ la particiÃ³n de usuario y confirmÃ³ que la consola arranca desde esa tarjeta.
- Las imÃ¡genes y los archivos extraÃ­dos se excluyeron de este repositorio; se documentan aquÃ­ los resultados, no los artefactos fuente.

## Mapa de particiones observado

Sectores de 512 bytes. La numeraciÃ³n p1â€“p8 se infiere de las referencias `mmcblk0pN` de la lÃ­nea de comandos del kernel. Los tamaÃ±os son aproximados.

| ParticiÃ³n | Inicio LBA | Sectores | TamaÃ±o aprox. | Formato/contenido | FunciÃ³n observada o probable |
|---|---:|---:|---:|---|---|
| p1 | 3 383 336 | 99 026 903 | 47,22 GiB | FAT32, tipo MBR `0x0B`; raÃ­z con directorios de sistemas/juegos, `BIOS`, `TOOLS`, `UPDATE` y `SYSTEM` | `UDISK` en la lÃ­nea del kernel; el initramfs la monta como `/storage/roms` |
| p2 | 73 728 | 65 536 | 32 MiB | FAT16, tipo `0x06`, activa; etiqueta `Volumn`; contiene recursos como fuentes, logo y carpeta `BAT` | Volumen auxiliar; no se determinÃ³ su funciÃ³n exacta |
| p3 | 1 | 3 383 336 | 1,61 GiB | Contenedor extendido tipo `0x85` | Encadena las particiones lÃ³gicas; geometrÃ­a no convencional, descrita abajo |
| p5 | 139 264 | 32 768 | 16 MiB | Entrada lÃ³gica tipo `0x83`; bloque de entorno con variables legibles de U-Boot | Entorno persistente probable |
| p6 | 172 032 | 65 536 | 32 MiB | Encabezado Android `ANDROID!`; kernel de 10 729 636 bytes y ramdisk gzip de 3 104 502 bytes | Kernel e initramfs |
| p7 | 237 568 | 1 048 576 | 512 MiB | FAT16, etiqueta `ARKOS`; contiene `SYSTEM`, un SquashFS 4.0/LZO | El initramfs monta el volumen como `/flash` y el archivo como raÃ­z SquashFS de solo lectura |
| p8 | 1 286 144 | 2 097 192 | 1,00 GiB | ext4 | Almacenamiento persistente; el initramfs lo monta como `/storage` |

La cadena EBR enlaza p5â€“p8. No se encontrÃ³ cabecera GPT. El sector 0 no termina con la firma MBR habitual `55 aa` (los bytes finales observados son `c3 5a`), aunque la tabla se pudo decodificar y la cadena EBR recorrer. El contenedor extendido empieza en LBA 1 y termina en el LBA exclusivo 3 383 337; p1 comienza en LBA 3 383 336, por lo que existe un solapamiento declarado de un sector. Esta geometrÃ­a y la firma atÃ­pica deben tratarse como observaciones, no como prueba de corrupciÃ³n: la consola iniciÃ³ desde la tarjeta de trabajo segÃºn la prueba del usuario. No reescribir la tabla basÃ¡ndose solo en este informe.

## Cadena de inicio y sistema instalado

1. **U-Boot:** en la regiÃ³n cruda anterior a p2 se identificaron cadenas de `U-Boot 2017.09-g05bceb2-dirty #lxl (Jul 14 2025 - 11:58:12 +0800)`, ademÃ¡s de referencias a `sunxi_flash`, `env_sunxi_flash.c` y funciones de recuperaciÃ³n. El binario parece proporcionar ese comando; no se desensamblÃ³ ni verificÃ³ criptogrÃ¡ficamente.
2. **Entorno:** p5 contiene valores como `bootdelay=0`, `bootcmd=run setargs_mmc boot_normal`, `console=ttyS2,115200`, `mmc_root=/dev/mmcblk0p7` y `disk=/dev/mmcblk0p8`. En el binario de U-Boot aparecen valores por defecto distintos, entre ellos una ruta NAND y `console=ttyS0,115200`; el entorno persistente puede sustituir los valores compilados.
3. **Kernel e initramfs:** p6 es un contenedor Android `boot`. Los argumentos hacen referencia a p7 (`root`) y p8 (`disk`). El initramfs inspeccionado monta p7 en `/flash`, monta `SYSTEM` como loop SquashFS de solo lectura en `/sysroot`, monta p8 en `/storage` y configura p1 para ROMs en `/storage/roms`, antes de ejecutar `switch_root`.
4. **IdentificaciÃ³n del userspace:** `/etc/os-release` y `/etc/issue` identifican `EmuELEC 4.7-Nexus_devel_20260811171003`. La configuraciÃ³n incluye `boardType=g80` y `system.version=GA36C-UDT-ARKOS-TF-R-20260811`. Estos son datos de la imagen personalizada; la etiqueta `ARKOS` no cambia la identificaciÃ³n explÃ­cita de EmuELEC en el sistema extraÃ­do.
5. **SoC y discrepancia de nomenclatura:** la foto permite leer `Rockchip RK3326`. La imagen contiene U-Boot con nombres y comandos `sunxi_flash`. El nombre puede pertenecer a una adaptaciÃ³n del fabricante, pero el anÃ¡lisis no estableciÃ³ su relaciÃ³n exacta con el RK3326. No se concluye incompatibilidad ni se recomienda sustituir U-Boot por el de otra placa. Una inspecciÃ³n posterior de los binarios resolviÃ³ el userspace a favor de Allwinner A33; vÃ©ase la actualizaciÃ³n al final de este documento.

## Hallazgos sobre FN y la ranura TF2

### BotÃ³n FN

En los archivos de sistema inspeccionados no se encontrÃ³ una definiciÃ³n explÃ­cita para la revisiÃ³n GA36 ni una asignaciÃ³n nombrada como `FN`. SÃ­ aparecen un dispositivo `micro_gamepad`, asignaciones de EmulationStation en las que `hotkeyenable` y `select` usan el botÃ³n 8, servicios UDT de teclas especiales y scripts heredados para dispositivos Odroid GO Advance/Super.

**ConclusiÃ³n:** los archivos disponibles no permiten confirmar si el botÃ³n fÃ­sico FN genera el botÃ³n 8, si el controlador lo ignora o si su comportamiento depende de configuraciÃ³n que no se inspeccionÃ³. La ausencia de la palabra `FN` en los scripts no prueba que el botÃ³n estÃ© desconectado.

### Segunda ranura TF2

La configuraciÃ³n activa analizada fija el medio de sistema en `mmcblk0`: raÃ­z/archivo de sistema en p7, almacenamiento en p8 y ROMs en p1. Hay comentarios que mencionan una alternativa `mmcblk1p1`, pero la ruta activa del initramfs analizado usa `mmcblk0p1`. Un script genÃ©rico puede buscar medios externos con sistemas de archivos compatibles; eso no confirma detecciÃ³n o uso automÃ¡tico de una ranura TF2.

**ConclusiÃ³n:** la imagen no demuestra soporte especÃ­fico para TF2 ni demuestra que el lector no funcione. Hace falta una comprobaciÃ³n en el equipo con una tarjeta prescindible y lectura de los dispositivos de bloque detectados.

## Validaciones prÃ¡cticas comunicadas por el usuario

- La microSD duplicada y ampliada iniciÃ³ correctamente en la consola.
- Una variante conservadora del tema JEBES, basada en conservar estructura y recursos del tema original y cambiar colores explÃ­citos, cargÃ³ correctamente segÃºn el usuario.
- Una primera adaptaciÃ³n del tema dejÃ³ la interfaz cargando indefinidamente. No se obtuvieron registros que permitan establecer una causa. La variante funcional no se distribuye en este repositorio, para evitar incluir materiales con permisos de redistribuciÃ³n no confirmados.

Son resultados comunicados por el usuario, no pruebas reproducibles ejecutadas desde este repositorio.

## Seguridad y lÃ­mites

- El anÃ¡lisis fue de lectura; no se reparÃ³ ni escribiÃ³ sobre las imÃ¡genes fuente.
- Se compararon hashes integrales de las dos imÃ¡genes. Se extrajeron y revisaron el ramdisk, metadatos de SquashFS, scripts y configuraciones seleccionados. Esto no certifica todos los bloques de todos los sistemas de archivos ni la integridad de la microSD fÃ­sica.
- U-Boot se identificÃ³ mediante cadenas legibles; no se desensamblÃ³, validÃ³ una firma ni se confirmÃ³ el Ã¡rbol de dispositivo. No se hizo un anÃ¡lisis completo del kernel o de su compatibilidad con el hardware.
- No se determinÃ³ por quÃ© el sector 0 carece de la firma usual ni se verificÃ³ el efecto del solapamiento en todos los cargadores. El arranque de la tarjeta duplicada sÃ­ fue confirmado por el usuario.
- No se probaron FN ni TF2 en el hardware. La wiki general de EmuELEC para otras consolas no demuestra su comportamiento en la TEKKO ONE.
- No se deben distribuir ROMs, BIOS, mÃºsica del usuario, imÃ¡genes de firmware ni archivos extraÃ­dos del sistema sin verificar licencias y permisos. Las recomendaciones de comprobaciÃ³n deben hacerse sobre una tarjeta de trabajo, no sobre la original.

## PrÃ³ximas comprobaciones recomendadas

1. **FN:** observar eventos de entrada con una herramienta de solo lectura como `evtest` mientras se pulsa FN, y comparar con SELECT. Un resultado sin eventos no diferencia por sÃ­ solo entre cableado, kernel y controlador.
2. **TF2:** apagar el equipo, probar una tarjeta prescindible en TF2 y observar si aparece un segundo dispositivo de bloque (por ejemplo, `mmcblk1`) y si el sistema lo monta. No extraer tarjetas en caliente ni aceptar reparaciones/formateos automÃ¡ticos.
3. **Firmware:** para aclarar las referencias `sunxi_flash`, contrastar con documentaciÃ³n oficial de la revisiÃ³n de placa o capturar informaciÃ³n de arranque por UART con la tarjeta de trabajo. No flashear bootloaders de otros modelos.
4. Mantener una copia Ã­ntegra verificable de la tarjeta original y separar cualquier experimento futuro en otra tarjeta.

## ActualizaciÃ³n del 2026-12-12

Los binarios del userspace inspeccionados despuÃ©s de este informe son ARM de 32 bits con coma flotante hardware (`armhf`, `ld-linux-armhf.so.3`). El archivo de arquitectura del sistema indica `A33` y la GPU presente es Mali-400 MP2. EmulationStation se identifica como un fork de ArkOS/EmuELEC de 32 bits, no como un sistema RK3326 de 64 bits. Las cadenas RK3326 del arranque no describen el sistema que ejecuta los emuladores: una imagen hecha para RK3326 enciende y queda en negro en esta unidad.

Esa conclusiÃ³n no cambia el mapa de particiones de arriba ni autoriza a sustituir U-Boot. El uso de menÃºs y emuladores sobre la tarjeta de pruebas estÃ¡ en [Uso de la consola y emuladores](USO-Y-EMULACION.md).


```

---
## Archivo: C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\docs\ARQUITECTURA_Y_ACCESO_TEKKO.md
```
# Arquitectura y acceso fÃ­sico de la TEKKO ONE

**AuditorÃ­a de solo lectura, 2026-12-15.** Referencia para futuras sesiones, en particular el reproductor MP3. La fuente principal fue la microSD de pruebas conectada por USB al PC y expuesta al kernel Ubuntu de WSL2. Se contrastaron las particiones/archivos activos con el anÃ¡lisis histÃ³rico de una imagen y los registros del proyecto. No se ejecutaron binarios del firmware ARM, no se arrancÃ³ la consola en este anÃ¡lisis y no se escribieron archivos en la microSD. Las Ãºnicas escrituras fueron temporales dentro de Ubuntu/Windows para hacer el montaje de solo lectura y el punto de loopback.

## Resumen verificado

- Lector: dispositivo USB de 64 GB, modelo `Storage Device`, serie `121220160204`; hoy Ubuntu lo enumerÃ³ como **`/dev/sdf`**, no `/dev/sde`.
- Tabla MBR y geometrÃ­a observadas en vivo: 59.48 GiB, 124,735,488 sectores de 512 bytes, disk ID `0x2e7a4787`, siete particiones numeradas (no hay p4).
- Particiones montadas durante el anÃ¡lisis: `/dev/sdf1` FAT32 (datos/ROMs), `/dev/sdf2` FAT16 (volumen auxiliar de arranque), `/dev/sdf7` FAT16 `ARKOS` (fichero `SYSTEM`) y `/dev/sdf8` ext4 (persistencia `/storage`). Todas se montaron `ro`; en ext4 se comprobÃ³ `ro,norecovery` (sin replay del journal).
- El root de userspace **no es el contenido de sde8/sdf8**. EstÃ¡ dentro de `SYSTEM`, en sde7/sdf7, como SquashFS 4.0 LZO de solo lectura; el sistema persistente y configuraciÃ³n mutable estÃ¡n en ext4.
- El firmware es una imagen personalizada de **EmuELEC 4.7-Nexus devel**, userspace ARMv7 hard-float 32 bits (`armhf`) para Allwinner `A33`, con GPU Mali-400. El `LIBREELEC_ARCH` dice `OdroidGoAdvance.aarch64`, pero los ejecutables reales observados son ELF ARM EABI5 32-bit hard-float y `/ee_arch` dice `A33`. No usar imÃ¡genes 64-bit/RK3326 por ese nombre de arquitectura discrepante.
- Arranque: U-Boot con entorno persistente -> kernel + initramfs en particiÃ³n 6 -> initramfs monta p7 como `/flash`, `SYSTEM` como `/sysroot`, p8 como `/storage`, p1 como `/storage/roms`; `switch_root` a systemd. El target de systemd es `emuelec.target`; el servicio `emustation.service` arranca EmulationStation y reinicia si termina.
- `EmulationStation` y el reproductor MP3 usan el userspace del firmware, no la distro Ubuntu del PC. No estÃ¡n definidos globalmente `SDL_VIDEODRIVER` ni `SDL_AUDIODRIVER` en el environment del frontend; varios launchers de emuladores exportan explÃ­citamente `SDL_AUDIODRIVER=alsa`.
- MP3: estÃ¡n incluidos `mpg123 1.28.2`, FFmpeg/libav, ALSA (`aplay`, `amixer`, `libasound`) y las runtime SDL2/SDL2_mixer/SDL2_ttf. **No** se encontraron compilador, `sdl2-config`, pkg-config ni cabeceras SDL; Python 3.11 y el paquete `evdev` sÃ­ estÃ¡n, `pygame` no. La presencia de libs no demuestra que SDL2_mixer funcione con el cÃ³dec de esta placa.
- No existen nodos de audio PCM ni `/dev/input` en el Ã¡rbol SquashFS offline; la estructura `SYSTEM/dev` estÃ¡ vacÃ­a/ mÃ­nima. La inspecciÃ³n offline no permite afirmar quÃ© nodos se crean al arrancar el kernel en hardware.

## 1. Acceso fÃ­sico: Windows + WSL2 Ubuntu

### Cadena usada y evidencia real de esta sesiÃ³n

1. En PowerShell listar dispositivos con la ruta instalada de `usbipd-win` (en este PC el comando no estaba en `PATH`):

   ```powershell
   & 'C:\Program Files\usbipd-win\usbipd.exe' list
   ```

   El lector se vio como `BUSID 2-2`, VID:PID `14cd:1212`, `Dispositivo de almacenamiento USB`, estado `Shared`.

2. El dispositivo ya estaba adjunto cuando comenzÃ³ la auditorÃ­a: al ejecutar `usbipd attach --wsl --busid 2-2`, usbipd contestÃ³ que ya estaba conectado a un cliente. No se efectuÃ³ un attach nuevo. El mensaje de la persona confirmÃ³ que aparecÃ­a en Ubuntu como `/dev/sdf` (la letra de bloque puede variar entre sesiones). No asumir `sde` aunque asÃ­ apareciera la vez anterior.

3. Ubuntu confirmÃ³ con `lsblk -b -o NAME,PATH,TYPE,SIZE,FSTYPE,LABEL,UUID,PARTUUID,MOUNTPOINTS,MODEL,SERIAL` el dispositivo de 63,864,569,856 bytes, modelo `Storage Device`, serie `121220160204`. Identidad adicional `udevadm`: `ID_BUS=usb`, `ID_MODEL=Storage_Device`, `ID_SERIAL=Mass_Storage_Device_121220160204-0:0`.

4. La primera comprobaciÃ³n del agente encontrÃ³ `sudo -n` sin privilegio y el lector ausente; despuÃ©s, la persona autorizÃ³ temporalmente acceso directo y configurÃ³ en Ubuntu una regla sudoers sin contraseÃ±a. A continuaciÃ³n `sudo -n true` funcionÃ³ y el disco estaba conectado. **CorrecciÃ³n importante:** adjuntar un USB a WSL, que Ubuntu lo enumere, y permitir `sudo` son estados distintos. En adelante, confirmar ambos en cada sesiÃ³n. La ruta estÃ¡ndar de conexiÃ³n cuando no estÃ¡ adjunto es:

   ```powershell
   & 'C:\Program Files\usbipd-win\usbipd.exe' attach --wsl --busid 2-2
   ```

   Si responde â€œalready attachedâ€, no forzar cambios: mirar `lsblk` en Ubuntu. Antes de empezar confirmar el lector por modelo/serie/capacidad/UUID de las particiones, nunca solo por `/dev/sdX`.

5. Para acceso de auditorÃ­a, crear mountpoints en el filesystem de WSL, luego montar solo lectura. Se usaron `/dev/sdf8` â†’ `/mnt/teko_sys` (`ext4`, opciones verificadas `ro,norecovery`), `/dev/sdf7` â†’ `/mnt/teko_arkos` (`vfat -o ro`) y `/dev/sdf1` â†’ `/mnt/teko_data` (`vfat -o ro`). `norecovery` (equivalente de ext4 a `noload`) evita replay/escritura del journal. Se creÃ³ ademÃ¡s un loop read-only temporal sobre `/mnt/teko_arkos/SYSTEM` y se montÃ³ SquashFS en `/var/tmp/tekko-root`; la propia imagen en disco permaneciÃ³ sin modificar.

6. Para un flujo de **modificaciÃ³n** autorizado (no fue este anÃ¡lisis), preferir imagen/backup de la tarjeta y una polÃ­tica de escritura explÃ­cita. Al cerrar, primero desmontar el root loop y liberar loop; despuÃ©s `sync`; luego `umount` de los montajes externos en orden datos, ARKOS y ext4; confirmar con `findmnt` que no aparecen; finalmente, en PowerShell:

   ```powershell
   & 'C:\Program Files\usbipd-win\usbipd.exe' detach --busid 2-2
   & 'C:\Program Files\usbipd-win\usbipd.exe' list
   ```

   Solo entonces desconectar el lector. Durante la sesiÃ³n auditada aÃºn no se ha realizado el desmontaje final; se harÃ¡ despuÃ©s de guardar/verificar este informe. El `detach` es una operaciÃ³n de Windows aparte del `umount` de Linux y requiere que el dispositivo estÃ© en el estado apropiado. No se ejecutÃ³ en esta sesiÃ³n.

### Variaciones/correcciones del procedimiento anterior

- La sesiÃ³n de Ports del 15 de diciembre vio el mismo lector como `/dev/sde`; esta sesiÃ³n lo vio como `/dev/sdf`. Ambos identificadores corresponden a la misma serie/UUID/capacidad, y los puntos `/mnt/teko_*` pueden quedar en el namespace WSL tras un cambio de nombre. Antes de desmontar hay que comprobar el `SOURCE` real por `findmnt`, no copiar comandos antiguos.
- `usbipd` no estaba disponible como comando corto dentro de PowerShell; invocarlo por `C:\Program Files\usbipd-win\usbipd.exe` funcionÃ³.
- `sudo -n` no estÃ¡ garantizado al iniciar WSL ni es equivalente a â€œdispositivo adjuntoâ€. La persona habilitÃ³ acceso temporal explÃ­citamente; retirarlo/revocar sudo es responsabilidad del usuario despuÃ©s del cierre.
- No usar una instrucciÃ³n genÃ©rica `sudo mount /dev/sdX8 ...` para auditorÃ­a: ext4 puede reproducir el journal. Usar `ro,norecovery` (o `ro,noload`) y comprobar en `findmnt` que las opciones indican `ro`.

## 2. Particiones, montajes y roles

### Tabla observada (`fdisk -l /dev/sdf`, `lsblk -f`)

Sectores de 512 bytes. Nombres/UUID de la salida en esta sesiÃ³n:

| Nodo | Inicio | Fin | Sectores | TamaÃ±o | Tipo MBR | Fs/etiqueta | UUID | Papel comprobado o derivado del initramfs |
|---|---:|---:|---:|---:|---|---|---|---|
| `/dev/sdf1` (p1) | 3,383,336 | 124,735,487 | 121,352,152 | 57.9 GiB | `0x0b` FAT32 | vfat, sin etiqueta | `000A-BB56` | UDISK/ROMs; el initramfs monta el dispositivo primario `mmcblk0p1` en `/storage/roms`. |
| `/dev/sdf2` (p2) | 73,728 | 139,263 | 65,536 | 32 MiB | `0x06` FAT16, bootable | FAT16 `Volumn` | sin UUID mostrado | Volumen auxiliar de arranque. Contiene fonts, logo, carpeta `bat/`, archivos de personalizaciÃ³n y `magic.bin`; no es el kernel ni el SquashFS. |
| `/dev/sdf3` (p3) | 1 | 3,383,336 | 3,383,336 | 1.6 GiB | `0x85` extended | contenedor MBR | â€” | Contiene p5â€“p8 como lÃ³gicas. Tabla no ordenada por LBA. |
| `/dev/sdf5` (p5) | 139,264 | 172,031 | 32,768 | 16 MiB | `0x83` Linux | datos/entorno U-Boot | â€” | Entorno persistente de U-Boot; strings leÃ­dos incluyen bootcmd/args (ver abajo). |
| `/dev/sdf6` (p6) | 172,032 | 237,567 | 65,536 | 32 MiB | `0x83` Linux | contenedor Android `boot` | â€” | Encabezado `ANDROID!`, kernel 10,729,636 bytes y ramdisk gzip 3,104,502 bytes, pÃ¡gina 2048. La cabecera contiene cmdline para root p7 y disk p8. |
| `/dev/sdf7` (p7) | 237,568 | 1,286,143 | 1,048,576 | 512 MiB | `0x83` Linux | FAT16 `ARKOS`, UUID `1108-1713` | `1108-1713` | Volumen boot/flash del initramfs; incluye `/SYSTEM` (421,666,816 bytes) y `low_pwr.bmp`. Montado en `/flash`; `/flash/SYSTEM` es root SquashFS. |
| `/dev/sdf8` (p8) | 1,286,144 | 3,383,335 | 2,097,192 | 1 GiB | `0x83` Linux | ext4 | `a83fb961-c639-4521-9722-37c79eccb2c9` | Almacenamiento persistente, montado `/storage`; configura y guarda user data, etc. |

MBR disk ID `0x2e7a4787`, `lsblk` informa PARTUUIDs `2e7a4787-01` â€¦ `-08`. La tabla se declara con p1 solapando el Ãºltimo sector del contenedor extendido (p1 comienza en 3,383,336 y p3 termina en 3,383,336 inclusive); el layout es atÃ­pico pero la tarjeta arranca segÃºn pruebas previas del usuario. No reparar/reparticionar por esta observaciÃ³n.

### `/etc/fstab` y puntos temporales

- En el root SquashFS, `/etc/fstab` existe y mide **0 bytes**. No hay definiciones estÃ¡ticas de montaje allÃ­. Initramfs realiza las monturas antes de `switch_root`, y systemd usa targets/unidades para el resto.
- El ext4 p8 se monta en el equipo como `/storage`. Un symlink en el root apunta `/storage/.config/emulationstation` para la configuraciÃ³n de ES; el filesystem p8 es el lugar persistente real.
- Durante esta auditorÃ­a en WSL, los mounts equivalentes fueron `/mnt/teko_sys` para p8, `/mnt/teko_arkos` para p7 y `/mnt/teko_data` para p1, todos solo lectura. Esos nombres no son mountpoints nativos de la consola.

### IdentificaciÃ³n observada y correcciÃ³n

`/etc/os-release`: EmuELEC `4.7-Nexus_devel_20260811171003`, `COREELEC_PROJECT=Allwinner`, `COREELEC_DEVICE=A33`, aunque sus etiquetas `LIBREELEC_ARCH`/`COREELEC_ARCH` dicen `OdroidGoAdvance.aarch64`. `/ee_arch` contiene `A33`. EmulationStation es ELF32 ARM EABI5 con intÃ©rprete `ld-linux-armhf.so.3`; tambiÃ©n lo son `bash`, `mpg123`, `ffmpeg`, `python3.11`. Por tanto la ABI ejecutada es armhf, no AArch64.

El `ISSUE` genÃ©rico describe EmuELEC como basado en CoreELEC para dispositivos Amlogic, pero la identificaciÃ³n concreta de esta compilaciÃ³n nombra Allwinner A33. Las cadenas histÃ³ricas RK3326/Rockchip y el alias `aarch64` no son evidencia suficiente para inferir el SoC o ABI del userspace.

## 3. Boot chain hasta EmulationStation

### Firmware y initramfs

1. **Bootloader/entorno:** la particiÃ³n p5 contiene strings legibles de configuraciÃ³n:

   ```text
   bootcmd=run setargs_mmc boot_normal
   console=ttyS2,115200
   mmc_root=/dev/mmcblk0p7
   disk=/dev/mmcblk0p8
   boot_normal=sunxi_flash read 40007800 boot;boota 40007800
   ```

   El MBR marca p2 bootable, pero la evidencia no autoriza atribuir por sÃ­ sola el cÃ³digo U-Boot a p2 ni reconstruir todas las operaciones del bootloader. Es registro persistente, no prueba de secuencia ejecutada en esta inspecciÃ³n.

2. **Kernel/ramdisk:** cabecera Android `boot` en p6. Cmdline estÃ¡tica leÃ­da:

   ```text
   console=ttyS2,115200 root=/dev/mmcblk0p7 init=/init disk=/dev/mmcblk0p8
   ion_cma_512m=8m ion_cma_1g=176m ion_carveout_512m=0m ion_carveout_1g=150m
   coherent_pool=4m loglevel=4 partitions=bootloader@mmcblk0p2:env@mmcblk0p5:
   boot@mmcblk0p6:rootfs@mmcblk0p7:storage@mmcblk0p8:UDISK@mmcblk0p1
   boot_type=1 config_size=0
   ```

3. **Initramfs:** gzip extraÃ­do en un directorio temporal de Ubuntu para inspecciÃ³n (no se altera p6). `/init` monta proc/sys/devtmpfs/run; espera a que exista `root`; ejecuta en este orden `check_disks`, `mount_flash`, `mount_sysroot`, `mount_storage`, `mount_roms`, `prepare_sysroot`.
   - `root=/dev/mmcblk0p7` se monta de solo lectura en `/flash`.
   - `/flash/SYSTEM` se monta como loop `ro` en `/sysroot` (SquashFS).
   - `disk=/dev/mmcblk0p8` se monta `rw,noatime` en `/storage` en el arranque normal.
   - `mount_roms()` fija el path activo `/dev/mmcblk0p1` y monta vfat `utf8` en `/storage/roms`. El comentario â€œquien primero registre serÃ¡ mmcblk0â€ reconoce una dependencia del orden de detecciÃ³n; aunque hay comentarios antiguos de alternativa mmcblk1, la ruta activa es mmcblk0p1.
   - `prepare_sysroot()` mueve `/flash` y `/storage` al root futuro; luego `switch_root` ejecuta `/usr/lib/systemd/systemd`.

4. **Systemd y autostart:** `default.target` enlaza con `emuelec.target`; en `emuelec.target.wants` estÃ¡n `emuelec-autostart.service` y `emustation.service`. El autostart corre `/usr/bin/emuelec_autostart.sh` como oneshot, crea el enlace de `.emulationstation`, aplica ajustes, restaura recursos/configuraciones y ejecuta `mount_romfs.sh` para asegurar `/storage/roms`. Al final selecciona RetroArch o, por defecto, marca `/var/lock/start.games` y hace `systemctl start emustation`.

5. **EmulationStation:** `emustation.service` requiere `/var/lock/start.games`; fija `HOME=/storage`, carga `/storage/.config/emulationstation/scripts/es_env.sh`, corre `emustation-config` y `/usr/bin/killes.sh` como pre-start, luego `emulationstation`; `Restart=always`, `RestartSec=2`. AsÃ­ queda como frontend de control/pantalla al que vuelve un juego cuando sale. No se deduce de estos archivos el reparto de eventos fÃ­sicos en ejecuciÃ³n: depende de input SDL/eventlircd y del propio frontend.

### Autostart personalizado y unidades activas

- `/etc/rc.local`: **no existe** en el root SquashFS.
- `autostart.sh`: existe en el persistente, pero su propio comentario dice que no se usa y que se debe utilizar `custom_start.sh`.
- `/storage/.config/custom_start.sh` contiene ramas `before` y despuÃ©s; ambas salen `0` sin acciones activas. La llamada a custom_start estÃ¡ comentada dentro de `emuelec_autostart.sh`; no afirmar que se ejecute en este build sin una prueba en vivo. El servicio systemd de autostart sÃ­ queda verificado.
- No existe `/home/ark` ni `/usr/local/bin` en este diseÃ±o LibreELEC/EmuELEC. No buscar scripts de arranque allÃ­ como si fuera una distro desktop.
- Unidades habilitadas de interÃ©s para sonido/controles: `envconfig.service`, `pulseaudio.service`, `eventlircd.service`, `udt-headphones.service`, `udt-hotkeys.service`, `udt_battery.service`, `udt_pwr.service`; `emustation.service` y `emuelec-autostart.service`, entre otras. Se examinÃ³ la configuraciÃ³n instalada y los symlinks `.wants`; no se consultÃ³ `systemctl` de un sistema arrancado, por lo que la lista indica **habilitaciÃ³n de imagen**, no estado actual en hardware.

### Variables de entorno relevantes

Fuentes leÃ­das: `/etc/profile.d/98-busybox.conf`, `99-emuelec.conf`, `99-pulseaudio.conf` y la `EnvironmentFile` persistente para EmulationStation.

```text
PATH base: /usr/bin:/usr/sbin
LD_LIBRARY_PATH base: /usr/lib
LD_LIBRARY_PATH EmuELEC: /emuelec/lib:/emuelec/lib32:${LD_LIBRARY_PATH}
PATH EmuELEC: /emuelec/scripts:/emuelec/bin:/usr/bin/batocera:/storage/roms/bios/jdk/bin/:${PATH}
LD_LIBRARY_PATH pulseaudio: ${LD_LIBRARY_PATH}:/usr/lib/pulseaudio
SDL_GAMECONTROLLERCONFIG_FILE=/storage/.config/SDL-GameControllerDB/gamecontrollerdb.txt
EMUELEC=ã€ãƒ„ã€‘
```

`es_env.sh` persistente define `HOME=/storage`, `PATH=/emuelec/scripts:/emuelec/bin:/usr/bin:/usr/sbin:/storage/.config/emulationstation/scripts:/usr/bin/batocera`; deja comentados `LD_LIBRARY_PATH` y `SDL_AUDIODRIVER=alsa`. **No se encontrÃ³ una exportaciÃ³n global activa de `SDL_VIDEODRIVER` ni de `SDL_AUDIODRIVER` en profiles/unidad/environmentfile**. Scripts individuales de PSP, Hatari y varios emuladores sÃ­ hacen `export SDL_AUDIODRIVER=alsa`; `rr_audio.sh` escoge `pulseaudio` o `alsa` segÃºn preferencia. La ausencia de una asignaciÃ³n global significa autodetecciÃ³n para aplicaciones que no la exportan.

## 4. Inventario MP3 / audio-video para la siguiente fase

Inventario del root SquashFS de la tarjeta, sin ejecutar binarios ARM en WSL. Las rutas son dentro del sistema de la consola (`/usr/bin`, `/usr/lib`), no Ubuntu.

| Ãrea | Hecho inspeccionado | Consecuencia para MP3 |
|---|---|---|
| ABI | Ejecutables principales ELF32 ARM, EABI5, `ld-linux-armhf.so.3`; scripts construidos con toolchain Cortex-A7, `-mfloat-abi=hard`, `-mfpu=neon-vfpv4`. | Compilar enlace cruzado como ARM Linux hard-float compatible; no usar binario x86_64/Windows/arm64. |
| SDL2 | Runtime `libSDL2-2.0.so.0` â†’ `.so.0.9.0`; `libSDL2_image` runtime `.0.600.3`; `libSDL2_mixer` `.0.700.0`; `libSDL2_ttf` `.0.18.0`; `libSDL2_gfx` `.0.0.2`; `libSDL2_net` `.0.0.1`. | Libraries runtime comprobadas en `/usr/lib`. No son headers ni garantÃ­a de que un sample mixer abra el dispositivo. |
| SDL1 | `libSDL-1.2.so.0` / `.1.2.69` existe ademÃ¡s de SDL2. | No mezclar ABI SDL1 y SDL2. |
| Audio/ALSA | `aplay`, `amixer`, `alsatplg`, `alsaucm`; `libasound.so.2` â†’ `.2.0.0`. El perfil de compilaciÃ³n de alsa-lib incluye ALSA `1.2.8` (strings de build); no se obtuvo versiÃ³n por ejecuciÃ³n del propio firmware. Persistente `/storage/.config/asound.conf` dirige `default` playback y capture a `hw:0,0`; define `softvol` con control `Master Playback Volume` y un `dmix` con period_size 512, buffer_size 2048. | Hay herramientas/libs, y una configuraciÃ³n directa especÃ­fica de placa. Evitar `default` genÃ©rico/controles supuestos: son relevantes card 0 y los nombres reales del mixer. No escribir mixer ni reproducir durante auditorÃ­as. |
| mpg123 | `/usr/bin/mpg123`, ELF32 ARM. Strings identifican `mpg123 1.28.2`; `libmpg123.so.0` â†’ `.0.46.3`. | Presente, pero el historial de pruebas registra fallo real de salida ALSA `rc=133`; no tratar disponibilidad como funcionamiento. |
| FFmpeg | `/usr/bin/ffmpeg`, `/usr/bin/ffprobe`, ELF32 ARM. Libs instaladas `libavcodec.so.58.134.100`, `libavformat.so.58.76.100`, `libavutil.so.56.70.100`. Cadenas de compilaciÃ³n: target ARM Cortex-A7, hard-float NEON; `--disable-alsa`, `--enable-libmp3lame`, codecs y filtros selectos; `ffplay` habilitado en la configuraciÃ³n de build. | FFmpeg runtime existe, pero no es un backend directo ALSA segÃºn flags de compilaciÃ³n observados. No se pudo obtener `ffmpeg -version` ejecutÃ¡ndolo en el root host (ABI); la versiÃ³n mayor de libavcodec es 58, no reportar una versiÃ³n exacta de ffmpeg sin ejecuciÃ³n/metadata fiable. |
| Python | `python`, `python3` enlazan a `/usr/bin/python3.11`, ELF32 ARM; existe Ã¡rbol `python3.11` y `site-packages` con `evdev 1.6.1`, `PyGObject`, dbus, pyudev. | Hay intÃ©rprete Python; versiÃ³n menor 3.11 comprobada por nombres/rutas. No se confirmÃ³ patchlevel mediante ejecuciÃ³n en la consola. |
| Pygame / dev | No existe directorio `site-packages/pygame`; tampoco `SDL.h`/`SDL_mixer.h`, `sdl2-config`, pkg-config, gcc, cc, clang, make, cmake o ninja en el root examinado. | No hay toolchain de desarrollo local en la consola. Hace falta sysroot/toolchain armhf compatible, no instalar compilador en el sistema raÃ­z. |
| SDL bindings | `evdev` Python existe; Pygame no. | Input Python vÃ­a evdev es posible como direcciÃ³n de investigaciÃ³n en build compatible, pero dispositivo/input real debe validarse en consola. |
| Nodos dispositivos | El SquashFS empaqueta `SYSTEM/dev` vacÃ­o/mÃ­nimo. En el Ubuntu inspector actual, `/dev/snd` solo tiene `timer`; `/dev/input` no existe en el contenedor observado. | Ninguno de esos nodos Ubuntu describe la consola fÃ­sica. La extracciÃ³n offline no contiene device nodes generados por el kernel. Ver en una consola arrancada `/dev/snd`, `/proc/asound/cards`, `/dev/input/event*`, `/proc/bus/input/devices` y mixer; no extrapolar nodos del host. |
| GPU/render | `libEGL`, `libGLESv1_CM`, `libGLESv2`, `libmali`; mÃ³dulos base incluyen `disp.ko`, `mali.ko`, `gpio-sunxi.ko`, `udt_joystick.ko`. | El dispositivo usa ruta grÃ¡fica integrada; SDL driver/renderer y interacciÃ³n con EmulationStation requieren ensayo en dispositivo, no seleccionarlos por suposiciÃ³n. |

### LecciÃ³n especÃ­fica del reproductor MP3

La tarjeta contiene `/storage/roms/music` y el sistema ES ya tiene ese menÃº configurado. La lÃ­nea activa observada para MÃºsica es:

```xml
<path>/storage/roms/music</path>
<command>/bin/bash /storage/roms/music/play.sh "%ROM_RAW%"</command>
```

`/storage/.config/asound.conf` hace `default` un alias ALSA con salida directa `hw:0,0` y ademÃ¡s define `softvol`/`dmix`. Los historiales del reproductor registran que `mpg123` decodifica el MP3 (`decode_test_rc=0`) pero falla al escribir audio por ALSA, aun probando `hw:0,0` y activando mixer, con cÃ³digo 133. La estrategia SDL2_mixer es todavÃ­a una hipÃ³tesis/prototipo no compilado ni probado en la consola. La prÃ³xima prueba debe aislar apertura del dispositivo y salida corta, preservar y restaurar los controles reales, bajar hardware volume si existe, y capturar log; no hacer un bucle de pruebas tras estÃ¡tica, congelamiento o pantalla negra.

Antes de reproducir, en una sesiÃ³n fÃ­sica de consola (no por la microSD montada offline), capturar evidencia de solo lectura: `cat /proc/asound/cards`, `aplay -l`, `aplay -L`, `amixer -c 0 contents`, `/proc/asound/pcm`, `ls -l /dev/snd`, `/proc/bus/input/devices`, `ls -l /dev/input`; revisar salida efectiva de `env` desde un launcher y cargar `ldd`/dependencias del binario armhf. No usar la `alsa-utils` de Ubuntu para inferir rutas de dispositivo de la consola.

## QuÃ© queda obsoleto o corregido respecto a la base anterior

1. **`/dev/sde` no es identidad estable.** El historial anterior verificÃ³ `/dev/sde` con la misma serie; hoy el lector idÃ©ntico fue `/dev/sdf`. Usar modelo + serie + tamaÃ±o + UUID, enumerar particiones y hacer `findmnt` antes de todo mount/unmount.
2. **El mapa p1/p2/p5/p6/p7/p8 histÃ³rico se mantiene**, y hoy se contrastÃ³ con `fdisk`, `lsblk`, UUID, contenido de `/SYSTEM`, ext4 y encabezado Android en la tarjeta fÃ­sica. Se precisa p2 como auxiliar con ficheros de logo/font; p7 como volumen con archivo SYSTEM, no userspace vivo por sÃ­ solo; p8 como persistencia; `/etc/fstab` vacÃ­o.
3. **Sustituir la hipÃ³tesis anterior â€œno sÃ© relaciÃ³n RK3326/Allwinnerâ€** por el hecho actual del userspace: `COREELEC_DEVICE=A33`, `/ee_arch=A33`, ejecutables ARM 32-bit hard-float, GLES/Mali. La lectura del chip fÃ­sico desde esta sesiÃ³n no se hizo; queda como discrepancia hardware/marketing separada.
4. **Corregir la afirmaciÃ³n previa de â€œRK3326 / A33â€**: no es una plataforma userspace RK3326 aarch64. Strings/campos `OdroidGoAdvance.aarch64` son metadatos de build contradictorios; el ELF runtime y `A33` establecen la ABI y target declarado con mayor fuerza.
5. **Boot chain** ya no se documenta como pura inferencia de una imagen: los offsets/UUIDs y contenidos se han leÃ­do de la microSD activa en modo read-only; ademÃ¡s se extrajo el initramfs de p6 y se verificÃ³ su montaje/switch_root. No se inspeccionÃ³ hardware encendido en vivo.
6. **Variables SDL**: que una aplicaciÃ³n de juego haya recibido `SDL_AUDIODRIVER=alsa` no implica que EmulationStation lo exporte globalmente. La ES `EnvironmentFile` lo deja comentado; los scripts individuales son los que lo establecen.
7. **Inventario MP3 previo era incompleto**: Python 3.11 y `evdev` existen; ffmpeg/ffprobe y la pila ALSA runtime estÃ¡n presentes, junto con SDL2_mixer y SDL2_ttf. No estÃ¡n Pygame, cabeceras SDL ni compilador host-target. El prototipo SDL2_mixer no estÃ¡ validado por esta auditorÃ­a.
8. **No se puede documentar un â€œlistado de servicios activosâ€ como observado fÃ­sicamente**: se comprobaron los symlinks `.wants` de la imagen y sus definiciones, no el estado `systemctl` en una consola encendida.
9. **Las rutas de sesiÃ³n `/mnt/teko_sys`, etc. son temporales del PC/WSL.** No deben confundirse con `/storage`, `/flash` y `/storage/roms` de la consola.

## LÃ­mites de evidencia y seguridad

- AuditorÃ­a offline y read-only de una tarjeta; no se capturÃ³ boot log/UART ni se arrancÃ³ la consola. Por eso los device nodes, services runtime, entorno final heredado por un proceso y controles reales de audio quedan por validar en hardware encendido.
- `unsquashfs -s` vio un SquashFS 4.0, LZO, block size 512 KiB, 12,277 inodes, archivo `SYSTEM` 421,666,816 bytes.
- No se reparÃ³ el MBR atÃ­pico, no se ejecutÃ³ `fsck`, no se cambiÃ³ mixer, no se hicieron pruebas de audio y no se alterÃ³ archivo alguno de microSD.
- Tratar nombres, ROMs y canciones de la particiÃ³n de datos como contenido personal. No copiar al repositorio.

## Cierre de acceso de auditorÃ­a

Tras guardar y revisar esta documentaciÃ³n, comprobar con `findmnt` los montajes actuales y sus fuentes, desmontar tambiÃ©n `/var/tmp/tekko-root` y `/var/tmp/tekko-boot` (y el mountpoint accidental `/mnt//mnt/teko_root` si continÃºa), desconectar `/dev/loop0` tras desmontar su filesystem, ejecutar `sync` y desmontar p1, p7, p8. Confirmar que no queda ninguno montado. La persona debe ejecutar `usbipd detach --busid 2-2` desde Windows; no decir que puede retirar el USB antes de esa confirmaciÃ³n.


```

---
## Archivo: C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\docs\GUIA_RESTAURACION_Y_MIGRACION.md
```
# GuÃ­a de restauraciÃ³n y migraciÃ³n

Playbook para volver a una versiÃ³n estable, clonar la microSD o reconstruir el contenido en otra tarjeta. La microSD que muestra `HealthStatus: Warning` debe considerarse en riesgo: prioriza una imagen completa antes de probar software o hacer cambios innecesarios.

## Antes de cualquier recuperaciÃ³n

1. Apaga EmulationStation desde el menÃº y retira la microSD de forma segura.
2. Confirma que estÃ¡s trabajando sobre la tarjeta correcta por modelo/serie/capacidad y etiquetas, no solo por letra de unidad. En una sesiÃ³n documentada el lector era serial `121220160204`, 64 GB nominal; `/dev/sde` y `/dev/sdf` fueron nombres del mismo lector en sesiones distintas.
3. Si la tarjeta todavÃ­a lee, haz primero una imagen sector-a-sector y guÃ¡rdala en otra unidad con espacio suficiente. No uses la tarjeta avisada como destino de una imagen.
4. No formatees particiones Linux, no ejecutes reparaciÃ³n automÃ¡tica y no sustituyas `es_systems.cfg` completo sin conservar copia.

## Escenario A â€” Fallo de software tras actualizar el reproductor (rollback rÃ¡pido)

Este escenario corrige solo la aplicaciÃ³n Ports; no reinstala ni modifica el sistema operativo.

### A1. Revertir en Git

1. Desde el repo, guarda o confirma los cambios que quieras conservar. Revisa `git status --short --branch` antes de cambiar de versiÃ³n.
2. Comprueba si la etiqueta existe: `git tag --list v1.0-audio-ok`. En el checkout inspeccionado la lista de tags estaba vacÃ­a; si no aparece, **no** ejecutes checkout suponiendo que el nombre existe.
3. Si la etiqueta existe y estÃ¡s dispuesto a entrar en detached HEAD, `git checkout v1.0-audio-ok` permite examinar/extraer esa versiÃ³n. Para volver a la rama de trabajo: `git switch feat/mp3-v2-ui`.
4. Si la etiqueta no existe, localiza el commit base en `git log --oneline --decorate --all` y compara con `git show <commit>:reproductor-mp3/reproductor-v1.py`. TambiÃ©n puedes copiar de nuevo los archivos v1 versionados desde la carpeta `reproductor-mp3/`; no uses comandos destructivos como `reset --hard` para una recuperaciÃ³n selectiva.
5. No borres `hola-audio`, `reproductor-v1` ni `gamelist.xml` como conjunto. El fragmento v1 permanece en `reproductor-mp3/reproductor-v1-entry.xml`.

### A2. Restaurar la instalaciÃ³n de la microSD (`F:`)

1. Apaga consola y conecta Ãºnicamente la tarjeta de trabajo. Verifica identidad y volumen FAT32 `F:` antes de escribir.
2. En `F:\ports_scripts\reproductor-v1\`, renombra los archivos actuales con sufijo de fecha o restaura los `.bak` mÃ¡s recientes de `reproductor-v1.py` y `reproductor-v1-launcher.sh`. Copia luego la versiÃ³n v1 validada desde el repo/local de confianza. Si la v2 estaba instalada como aplicaciÃ³n separada, no necesitas tocar v1.
3. Si falla solo el catÃ¡logo, abre `F:\ports_scripts\gamelist.xml`, restaura `gamelist.xml.bak` fechado y conserva todas las demÃ¡s entradas. Valida el XML completo; no reemplaces el archivo por el fragmento `.xml` de una app.
4. Alternativamente, para diagnÃ³stico/reproducciÃ³n mÃ­nima, vuelve a la entrada y carpeta `hola-audio` (archivos en `reproductor-mp3/`) sin cambiar `es_systems.cfg`, el sistema operativo ni el `play.sh` de MÃºsica. `Hola Audio` es una app de Ports aparte.
5. Expulsa limpiamente la tarjeta. Arranca una vez y verifica pantalla/sonido. Si el audio falla de nuevo, conserva el log completo y no repitas tras estÃ¡tica, pantalla negra o bloqueo.

**Control de audio al salir:** un cierre normal debe terminar con `app_exit_code=0` y el launcher debe registrar la lectura de vuelta de los controles ALSA restaurados. Si el cierre fue por pÃ©rdida de energÃ­a, el firmware puede haber quedado con mixer distinto; comprueba EmulationStation antes de asumir que el cÃ³digo de rollback es defectuoso.

## Escenario B â€” ClonaciÃ³n preventiva a microSD nueva (recomendado ante `HealthStatus: Warning`)

La clonaciÃ³n completa conserva mÃ¡s que los archivos visibles: MBR, tabla extendida, Ã¡reas reservadas/bootloader, particiones FAT32/FAT16/ARKOS/ext4, logo y datos de usuario. La imagen de 64 GB debe caber en la tarjeta destino; Win32 Disk Imager no debe configurarse para escribir mÃ¡s allÃ¡ de la capacidad real de la tarjeta.

### B1. Leer y verificar la tarjeta origen

1. Usa un lector estable y conecta la microSD fuente. En Windows, identifica su disco por tamaÃ±o, modelo y serial; cierra ventanas y procesos que mantengan archivos abiertos. No aceptar prompts de â€œinicializarâ€, â€œformatearâ€ o â€œrepararâ€ volÃºmenes desconocidos.
2. Inicia **Win32 Disk Imager** como usuario con acceso al lector. En `Image File`, elige una ruta en el disco interno con al menos 64 GB libres, por ejemplo `D:\Backups\TEKKO_64GB_2026-12-16.img`.
3. Selecciona la letra asociada a la tarjeta origen (la letra `F:` es solo una referencia de sesiones previas; vuelve a verificar). Pulsa **Read** y crea el `.img` en el disco interno. Al terminar, comprueba el tamaÃ±o del `.img` contra la capacidad completa del dispositivo, incluida la tabla MBR y las Ã¡reas reservadas; si el programa leyÃ³ solo un volumen/particiÃ³n o el tamaÃ±o no representa la tarjeta entera, ese archivo **no es un clon completo** y no continÃºes como si preservara el arranque.
4. Espera a que finalice sin desconectar el lector. Conserva el archivo original, registra tamaÃ±o y calcula SHA-256 desde Windows (`Get-FileHash -Algorithm SHA256`) cuando sea posible. La capacidad observada previamente era 63,864,569,856 bytes (~59.5 GiB binarios), aunque se vende como 64 GB. Confirma que el `.img` resultante incluye datos hasta el tamaÃ±o de disco esperado, no solo la FAT32 visible.
5. Si la lectura da errores, se congela o la tarjeta desaparece, no repitas muchas veces; conserva el resultado parcial aparte y evalÃºa recuperaciÃ³n con lectura controlada. No uses `Write` sobre el origen.

### B2. Grabar una tarjeta nueva de igual tamaÃ±o

1. Conecta la tarjeta destino y confirma modelo/capacidad; **Write destruye todo su contenido**. Verifica dos veces que no estÃ¡ seleccionada la tarjeta original.
2. En Win32 Disk Imager selecciona el `.img` reciÃ©n creado, el dispositivo destino completo (verifica que la operaciÃ³n abarca la tarjeta completa, no solo la FAT32) y pulsa **Write**.
3. Espera el fin, expulsa y vuelve a insertar. Si Windows ofrece formatear la particiÃ³n ARKOS/ext4, cancela.
4. Revisa que la particiÃ³n FAT32 de datos abra, las carpetas y el catÃ¡logo de Ports estÃ©n presentes. DespuÃ©s, arranca la consola y verifica boot, audio y mÃºsica sin tocar la tarjeta origen.
5. Comprueba que se conservan las 101 canciones MP3 que aparecÃ­an en el inventario/log validado (Ã­ndices 0â€“100), si esos archivos seguÃ­an presentes en la tarjeta fuente al clonar. Es una referencia histÃ³rica, no una forma de recuperar archivos ausentes.

### B3. Usar tarjeta nueva de 128 GB o mayor

1. Primero escribe la imagen de 64 GB con Win32 Disk Imager tal como en B2. La capacidad adicional queda sin asignar; no intentes ampliar la imagen `.img` antes de grabarla.
2. Abre la tarjeta destino en **DiskGenius** y confirma de nuevo el dispositivo fÃ­sico por capacidad y modelo. Examina el mapa completo antes de mover o redimensionar particiones. La disposiciÃ³n es MBR con particiones fuera de orden y extendidas; no â€œreparesâ€ la tabla ni conviertas a GPT.
3. Usa **Resize Partition** para ampliar Ãºnicamente la particiÃ³n de datos FAT32 (`p1`, visible como la unidad grande con `roms`, si DiskGenius confirma que es esa particiÃ³n). Conserva el comienzo/offset y lÃ­mites de las particiones de sistema. No redimensiones `ARKOS`/`SYSTEM`, entorno U-Boot, kernel ni ext4 de forma improvisada.
4. Aplica y pulsa **Save All**. No desconectes durante la operaciÃ³n. Espera a que DiskGenius termine y expulsa la tarjeta de forma segura.
5. Verifica capacidad ampliada, que FAT32 abra, que las canciones existentes sigan presentes y que EmulationStation encuentre ROMs/mÃºsica. La prueba final de arranque es necesaria: redimensionar una particiÃ³n de datos no certifica sectores reservados ni bootloader.

Una clonaciÃ³n byte a byte preserva MBR â€œdesbloqueadoâ€/no estÃ¡ndar, tabla y particiones tal como estÃ¡n. No intentes corregir el MBR atÃ­pico observado por herramientas: la tarjeta existente arranca y su geometrÃ­a debe preservarse.

## Escenario C â€” ReconstrucciÃ³n sobre imagen limpia si la tarjeta fuente muere antes de clonarla

Este escenario es el Ãºltimo recurso. **No flashear firmware genÃ©rico de R36S/RK3326/Allwinner solo por similitud del nombre.** La evidencia disponible es mixta: placa rotulada `GA36-MB V1.2-20260416`, auditorÃ­a del userspace ARM `armhf` declarada Allwinner A33 y cadenas de U-Boot con `sunxi_flash`. Usa exclusivamente un paquete verificado como compatible con esa revisiÃ³n exacta y conserva su documentaciÃ³n/hash. Si no se puede verificar, detenerse y obtener la imagen original de fuente fiable antes de escribir.

### C1. Flashear firmware base compatible

1. Prepara una tarjeta nueva, no la original daÃ±ada. Descarga/ubica una imagen limpia cuya compatibilidad con `GA36-MB V1.2-20260416` se haya confirmado. Verifica tamaÃ±o y SHA-256 publicado por la fuente.
2. Usa la herramienta de escritura indicada por ese firmware; si es una imagen de disco `.img` compatible con Win32 Disk Imager, elige el dispositivo destino correcto y pulsa **Write**. Esto borra el destino.
3. No uses una imagen de otra placa ni un bootloader separado â€œparecidoâ€. Arranca primero la imagen limpia sin personalizaciones, para comprobar pantalla, audio y Ports.

### C2. Restaurar splash/logo y configuraciÃ³n Linux por WSL2

1. Apaga el equipo y conecta la tarjeta de trabajo. Comparte/adjunta el lector a WSL2 con `usbipd attach --wsl --busid 2-2` cuando ese sea el bus ID vigente. Comprueba en Windows y luego en Ubuntu modelo, serie, tamaÃ±o y particiones con `lsblk`/`findmnt`.
2. No copies comandos antiguos suponiendo `/dev/sde8`: el mismo lector se enumerÃ³ tambiÃ©n como `/dev/sdf`. La p8 ext4 de `/storage` es la particiÃ³n que contiene la configuraciÃ³n persistente; los mountpoints `/mnt/teko_*` dependen de la sesiÃ³n.
3. Monta la ext4 en `/mnt/teko_sys` (o mountpoint elegido) solo despuÃ©s de confirmar origen/dispositivo y contar con imagen de respaldo. El primer examen se hace read-only; solo remonta en escritura con autorizaciÃ³n para restaurar.
4. Si existe una copia compatible de `es_systems.cfg`, consÃ©rvala como `es_systems.cfg.bak` antes de editar y combina/restaura solo la definiciÃ³n Ports. MantÃ©n `/storage/roms/ports_scripts` y `/bin/bash "%ROM_RAW%"` si son los valores de esa imagen. Si no hay copia compatible, conserva la configuraciÃ³n limpia: el repositorio no incluye un `es_systems.cfg` completo para reemplazarla.
5. Restaura el boot logo de **640Ã—480 BMP** solo desde un respaldo del usuario o una fuente confirmada para esa placa; no estÃ¡ versionado en Git. Identifica quÃ© fichero y particiÃ³n consume el firmware: la auditorÃ­a encontrÃ³ `BOOTLOGO.BMP` en p2 FAT16 y `/flash/low_pwr.bmp` en p7 y no demuestra que sean el mismo splash. Haz respaldo fechado antes de sustituirlo; no conviertas ni cambies dimensiones a ciegas.
6. DespuÃ©s de cambios: `sync`, `umount` del filesystem, verifica que no quede montado con `findmnt` y ejecuta `usbipd detach --busid 2-2`. No retires la tarjeta antes del desmontaje.

### C3. Restaurar scripts, catÃ¡logo y mÃºsica por FAT32 (`F:`)

1. Desconecta de WSL de forma limpia y vuelve a Windows. Identifica la FAT32 de datos; asÃ­gnale `F:` solo si la letra estÃ¡ libre y corresponde a la tarjeta correcta.
2. Copia desde la rama/commit de Git elegido los archivos `hola-audio`, `reproductor-v1` y, si quieres probarlo, `reproductor-v2` a sus subcarpetas bajo `F:\ports_scripts\`. No mezcles nombres ni reemplaces una versiÃ³n funcional sin guardar `.bak` fechados.
3. Restaura o reconstruye `F:\ports_scripts\gamelist.xml` combinando las entradas `<game>` necesarias con el contenido original de la imagen. Los fragmentos de cada app estÃ¡n en el repositorio; no copies un fragmento como archivo `gamelist.xml` completo.
4. Restaura mÃºsica desde un respaldo personal a `F:\music\`. El repo no contiene audio y no puede reconstruir la colecciÃ³n del usuario. La sesiÃ³n histÃ³rica vio 101 pistas; usa tu copia actual, no esa cifra como fuente de archivos.
5. Expulsa con seguridad. Arranca primero con una app conocida (Hola Audio o v1) y volumen fÃ­sico bajo. Comprueba que B sale con cÃ³digo 0 y que el launcher deja ALSA exactamente como estaba antes; despuÃ©s prueba v2 por separado.

### C4. ValidaciÃ³n posterior

- Confirma que la unidad arranca hasta EmulationStation sin bucle o pantalla negra.
- Confirma que `Ports` existe y aparecen Ãºnicamente las entradas agregadas, sin duplicados.
- Revisa logs nuevos y no reutilices logs de la tarjeta vieja como si fueran de la nueva.
- Comprueba audio y botones con una sola prueba breve a volumen inicial 10%; restaura mixer al salir.
- MantÃ©n la tarjeta anterior y su imagen sin cambios hasta que la nueva haya pasado varias sesiones normales.

## Archivos versionados que sirven como fuente

- [Memoria tÃ©cnica operativa](MEMORIA_TECNICA_IA.md)
- [README de reproductores](../reproductor-mp3/README.md)
- [Reproductor v1](../reproductor-mp3/reproductor-v1-README.md)
- [Reproductor v2](../reproductor-mp3/reproductor-v2-README.md)
- [Arquitectura y acceso fÃ­sico](ARQUITECTURA_Y_ACCESO_TEKKO.md)


```

---
## Archivo: C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\docs\HALLAZGOS-PERSONALIZACION.md
```
# Hallazgos de personalizaciÃ³n

Registro de las iteraciones de interfaz realizadas por el usuario en una microSD de trabajo. No se incluyen aquÃ­ los recursos modificados, porque parte del material es personal o tiene condiciones de redistribuciÃ³n no verificadas.

## Tema JEBES

- La primera adaptaciÃ³n del tema aÃ±adiÃ³ fuentes Space Grotesk y un overlay de logotipo, ademÃ¡s de cambios de color. Al seleccionarla, la consola quedÃ³ cargando indefinidamente y el usuario tuvo que apagarla. No hay registros de consola; **la causa exacta no se conoce**.
- Se observaron riesgos posibles en diferencias de XML/rutas, el elemento de imagen aÃ±adido, atributos, compatibilidad del tema o transferencia de archivos. No hay evidencia suficiente para atribuir el bloqueo a uno de esos factores.
- Se preparÃ³ una variante conservadora a partir del tema incluido de fÃ¡brica: conserva su estructura, recursos y tipografÃ­as, y limita el cambio visual a los colores explÃ­citos del XML principal. El usuario confirmÃ³ que esta variante carga correctamente.
- La versiÃ³n conservadora confirmada no se empaqueta aquÃ­. El tema de base declara CC BY-NC-SA 4.0 y hay recursos de terceros; las fuentes JEBES proceden de material local. No se verificaron todos los derechos necesarios para redistribuciÃ³n pÃºblica.

## Otros cambios comunicados

- El usuario confirmÃ³ que el bootlogo JEBES ampliado se visualiza en su consola.
- Los archivos de iconos de baterÃ­a se sustituyeron en la tarjeta de prueba; quedÃ³ pendiente validar visualmente los niveles/estados de baterÃ­a. No se modificaron fuentes SFT propietarias.
- Se sustituyeron en la tarjeta de prueba los archivos JPG y GIF de la pantalla de carga. No quedÃ³ confirmada la selecciÃ³n efectiva de cada recurso por el sistema.
- Se copiaron tres MP3 aportados por el usuario a su tarjeta de trabajo. Son archivos personales y no forman parte de esta publicaciÃ³n.
- La tarjeta original y sus imÃ¡genes de respaldo debÃ­an permanecer intactas; las pruebas se realizaron sobre una tarjeta duplicada.

## GuÃ­a para continuar con seguridad

1. Mantener el tema conservador funcional y probar cada cambio nuevo en otra copia.
2. Cambiar una sola clase de recurso por iteraciÃ³n, anotar ruta/nombre y validar la consola antes de seguir.
3. Conservar respaldos fuera del repositorio y no publicar canciones, ROMs, BIOS, fuentes ni recursos de terceros sin permisos confirmados.
4. Ante un bloqueo de tema, volver al tema funcional desde la tarjeta de trabajo; no reparar ni reflashear particiones de arranque para corregir un problema de interfaz.

Los resultados de esta pÃ¡gina proceden de confirmaciones del usuario y del informe de la sesiÃ³n. No se proporcionan aquÃ­ artefactos para repetir las pruebas.


```

---
## Archivo: C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\docs\MEMORIA_TECNICA_IA.md
```
# Memoria tÃ©cnica operativa para futuras sesiones de IA

**Proyecto:** TEKKO ONE / consola R36S Â· **RevisiÃ³n de placa referida:** `GA36-MB V1.2-20260416` Â· **Actualizada:** 2026-12-16.

Esta memoria resume hechos del repositorio, logs de hardware aportados y estado Git inspeccionado. Antes de modificar hardware, volver a comprobar la identidad y el estado de la tarjeta: no asumir que las letras de unidad o `/dev/sdX` persisten entre sesiones.

## 1. Estado ejecutivo y evidencia

- El reproductor SDL2_mixer **sÃ­ produjo audio en hardware**. Los logs de `reproductor-v1` confirman `Mix_Init=0x8`, `Mix_PlayMusic rc=0`, controlador SDL `alsa`, salida y retorno limpios. El usuario informÃ³ sonido audible, controles A/B y restauraciÃ³n ALSA.
- Una ejecuciÃ³n intermedia v1 terminÃ³ con `NameError: SDL_KEYDOWN`; ese error se corrigiÃ³ antes de la prueba final exitosa. No restaurar esa iteraciÃ³n intermedia como si fuera la versiÃ³n validada.
- La ejecuciÃ³n real registrÃ³ SDL `2.0.9`, SDL_mixer enlazado `2.7.0`, pantalla fullscreen `640x480` con driver `mali`, y mixer `44100 Hz`, `format=0x8010`, 2 canales. No usar esas cifras como inferencia del host: proceden de la consola.
- El driver de audio SDL abierto fue `alsa`; la tarjeta/PCM se identifica como `audiocodec` / `SUNXI-CODEC sndcodec-0`. La receta probada dirigiÃ³ el audio a altavoces y restaurÃ³ los controles al salir.
- El registro de la tarjeta de trabajo contiene `HealthStatus: Warning` para `F:` (volumen FAT32, tarjeta fÃ­sica USB serie `121220160204`, 64 GB nominales). Tratarlo como seÃ±al para clonar pronto, no como prueba de causa concreta ni como diagnÃ³stico de celdas; evitar escrituras innecesarias hasta crear y verificar imagen completa.
- **Estado de Git observado en este checkout:** rama actual `feat/mp3-v2-ui`, commit `e585286` (â€œaÃ±ade una v2 aisladaâ€¦â€), con `main` en `baff261` y `backup-pruebas` disponible. El comando local `git tag --list` no mostrÃ³ etiquetas; por tanto `v1.0-audio-ok` estÃ¡ solicitada/referida como punto de rollback, pero **no estÃ¡ presente en el conjunto de tags observado**. Verificar de nuevo en cualquier sesiÃ³n antes de hacer checkout.
- El repo tiene fuentes y fragmentos para `hola-audio`, `reproductor-v1` y `reproductor-v2`; los registros fÃ­sicos entregados se localizaron en la carpeta privada `/local/Proyecto-Tekko/`, no como logs versionados en el repo. No copiar canciones ni logs con rutas/nombres privados al repositorio.

## 2. Hardware, SDL y audio validados

### Video y runtime

| Elemento | Valor observado |
|---|---|
| Consola/placa referida | TEKKO ONE, `GA36-MB V1.2-20260416` |
| IdentificaciÃ³n de userspace en auditorÃ­a | EmuELEC 4.7 personalizado, ABI ARM 32-bit `armhf`, target declarado Allwinner A33, GPU Mali-400; algunas cadenas histÃ³ricas de boot/placa muestran RK3326. No confundir el nombre de placa/strings con ABI ejecutada. |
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
| DecodificaciÃ³n | `Mix_Init` devolviÃ³ `0x8` (MP3); `Mix_PlayMusic` devolviÃ³ 0 en la prueba v1 |
| PulseAudio | no fue el backend SDL abierto en la ejecuciÃ³n exitosa. No forzarlo. |

**Receta temporal obligatoria para el launcher del reproductor:**

1. Antes de tocar ALSA, capturar y validar los valores actuales de `Master`, `Speaker Function`, `Audio speaker out` y `Audio speaker out left`. Si una lectura falta, no modificar mixer ni iniciar la reproducciÃ³n.
2. Aplicar `Master=10%` como nivel de arranque seguro (lÃ­mite operativo del control de volumen en la app: `5%â€“80%`), `Speaker Function=spk`, `Audio speaker out=on` y `Audio speaker out left=on`; verificar lectura de vuelta antes de abrir audio.
3. Al terminar normalmente o recibir seÃ±ales atrapables, restaurar exactamente los cuatro valores capturados, en orden seguro, y leerlos de vuelta. Registrar cualquier discrepancia. Un corte de energÃ­a o bloqueo duro no puede garantizar que el trap se ejecute.
4. No tocar `Audio headphone out` ni los ajustes globales de EmulationStation. La restauraciÃ³n exacta evita que el reproductor deje silenciado o cambie la salida que necesita EmulationStation.

La rutina estÃ¡ implementada en los launchers v1/v2; la receta de prueba aislada aparece tambiÃ©n en `reproductor-mp3/probar-audio-sdl.sh`. No debe convertirse en una configuraciÃ³n global persistente. El log de audio inicial observÃ³ `Master=0%` y salidas de altavoz apagadas; no establecer esos valores globalmente.

### `ctypes` y mando

- En este firmware `SDL_GameControllerAddMappingsFromFile` **no existe como sÃ­mbolo exportado** en `libSDL2-2.0.so`. En `ctypes` debe buscarse como sÃ­mbolo opcional; si falta, registrar aviso y continuar, sin fallar en la carga de bindings.
- SDL presenta el mando como joystick raw `micro_gamepad`: `game_controller=False`, 17 botones, 4 ejes y `hats=0`. Usar eventos/lecturas de joystick raw; no basar controles en `SDL_CONTROLLERBUTTON*` exclusivamente.
- Mapa fÃ­sico confirmado en la prueba v2/hardware:

| Ãndice raw | Control | AcciÃ³n |
|---:|---|---|
| 0 | A | Play / pausa / reanudar |
| 1 | B | detener y salir limpiamente; el launcher registrÃ³ `app_exit_code=0` |
| 2 / 3 | X / Y | alternar modo `SEQ` / `SHUFFLE` |
| 4 / 5 | L1 / R1 | pista anterior / siguiente |
| 13 / 14 | D-Pad arriba / abajo | navegaciÃ³n de lista |
| 15 / 16 | D-Pad izquierda / derecha | volumen `Master` |

`axis 1` es respaldo probado para arriba/abajo. Los hats son cero. No reasignar botones por suposiciÃ³n; el log raw de v1 inicial no identificaba semÃ¡nticamente las direcciones, pero el mapa se precisÃ³ despuÃ©s y se aporta aquÃ­ como resultado validado.

### Estado del botÃ³n FN y parches externos en `/storage`

- **Procedencia:** segÃºn el informe del usuario, en una sesiÃ³n externa de Ubuntu WSL se trabajÃ³ fuera de este repositorio, desde `~/R36S-GA36-V1.2-MODS-FIX/features`, sobre las imÃ¡genes locales `~/tekko_limpia/Tekko_Base_Limpia.img` y `~/tekko_libre/Tekko_100_Libre.img`. Estos archivos e imÃ¡genes no estÃ¡n disponibles en este checkout para inspecciÃ³n independiente.
- **Referencia de fÃ¡brica reportada:** en `/usr/bin/emuelecRunEmu.sh`, lÃ­nea 628, el usuario observÃ³ comentada la instrucciÃ³n `#echo "464" > /sys/devices/platform/micro_gamepad/fn_key`. Se registra como hallazgo comunicado de aquella sesiÃ³n, no como lectura repetida aquÃ­ del firmware original.
- **InyecciÃ³n preparada reportada para p8 (`/storage`):** `/storage/.config/r36/fn-remapeia`, `brilho-aplica` y `brilho-leitor`; `/storage/joypads/micro_gamepad.cfg`; y `/storage/.config/custom_start.sh`, apuntando a `/sys/class/backlight/backlight/brightness`.
- **Estado y lÃ­mites:** esto documenta trabajo externo comunicado; no incorpora esos parches al repositorio ni certifica sus contenidos, que se aplicaran a una tarjeta fÃ­sica, que la microSD de pruebas actual conserve la p8 modificada, ni que FN haya emitido un evento o funcionado en hardware. La presencia y el comportamiento en la tarjeta actual siguen pendientes de confirmaciÃ³n. No clasificar FN como validado en hardware hasta comprobarlo en el dispositivo.
- **VerificaciÃ³n pendiente:** identificar y montar de forma segura la tarjeta de pruebas correcta, inspeccionar en su p8 las rutas anteriores y leer los archivos de vuelta; despuÃ©s arrancar y observar con una herramienta de entrada como `evtest` los eventos al pulsar FN, comparÃ¡ndolos con SELECT. Un resultado sin eventos no distingue por sÃ­ solo entre cableado, kernel y controlador. No modificar la tarjeta original ni asumir que las imÃ¡genes citadas corresponden a la tarjeta actualmente conectada.

## 3. CÃ³digo, estructura del repo y operaciÃ³n

### Rutas versionadas

```text
reproductor-mp3/
  hola-audio.py, hola-audio-launcher.sh, hola-audio-entry.xml
  reproductor-v1.py, reproductor-v1-launcher.sh, reproductor-v1-entry.xml
  reproductor-v2.py, reproductor-v2-launcher.sh, reproductor-v2-entry.xml
  probar-audio-sdl.sh, probe_sdl_mixer.py, README y notas de cada versiÃ³n
docs/
  ARQUITECTURA_Y_ACCESO_TEKKO.md
  HALLAZGOS-PERSONALIZACION.md
  USO-Y-EMULACION.md
```

### Destinos observados en la microSD

- ParticiÃ³n FAT32 de datos visible desde Windows como `F:` en sesiones documentadas; contiene `/storage/roms` y `ports_scripts`. En Linux la letra no existe. Se desplegaron apps Ports en `F:\ports_scripts\hola-audio\` y `F:\ports_scripts\reproductor-v1\`; la v2 del repo usa carpeta separada `F:\ports_scripts\reproductor-v2\`.
- Rutas relativas declaradas por los fragmentos versionados: `./hola-audio/hola-audio-launcher.sh`, `./reproductor-v1/reproductor-v1-launcher.sh` y `./reproductor-v2/reproductor-v2-launcher.sh`. La entrada v2 estÃ¡ en el repo; el historial confirma instalaciÃ³n de Hola Audio y Reproductor MP3 v1, no permite asegurar que v2 estÃ© inscrita hoy en el `gamelist.xml` fÃ­sico. Hubo una lectura histÃ³rica de 4 juegos en el gamelist, pero no se debe extrapolar su estado actual.
- La carpeta de mÃºsica en runtime es `/storage/roms/music` y en Windows `F:\music`. El log de inventario de v1 vio 101 MP3 (Ã­ndices `0..100`) en una sesiÃ³n; no es una promesa de que la colecciÃ³n actual conserve la misma cantidad.
- Las entradas XML son **fragmentos** que se anexan a `F:\ports_scripts\gamelist.xml`; nunca reemplazar el gamelist completo ni borrar las entradas existentes. ConfiguraciÃ³n conocida de `tekko_ports`: llama las rutas `.sh` por `/bin/bash`; no es necesario editar `es_systems.cfg` para instalar reproductores.
- Logs de runtime: `F:\ports_scripts\hola-audio\hola-audio.log`, `F:\ports_scripts\reproductor-v1\reproductor-v1.log` y `F:\ports_scripts\reproductor-v2\reproductor-v2.log`.
- Los logs fuente `hola-audio.log` y `reproductor-v1.log` se validaron fÃ­sicamente segÃºn la persona. En el checkout actual no estÃ¡n versionados; hay una nota local del primer fallo de Hola Audio en `diagnostico-hola-audio-2026-12-16.txt`. Mantener logs originales en la tarjeta/local del usuario, no inventar sus rutas dentro del repo.

### Flujos de despliegue

**Ruta rÃ¡pida â€” Windows/FAT32:** usarla para Python, `.sh`, entradas XML (`gamelist.xml`) y mÃºsica. Apagar consola, confirmar que `F:` corresponde a la tarjeta de trabajo por modelo/serie/capacidad y comprobar estado de salud. Antes de reemplazar, crear `.bak` fechado (por ejemplo `reproductor-v1.py.bak-YYYYMMDD-HHMMSS`) en la misma carpeta y preservar el gamelist completo. Validar `python -m py_compile` cuando se use Python local, `bash -n` para los launchers y XML parseado; copiar solo archivos necesarios; leerlos de vuelta/hash si la plataforma lo permite. Al terminar, vaciar cachÃ© con mecanismo Windows de flush/eject seguro y expulsar la unidad antes de retirar. Nunca editar mientras EmulationStation estÃ¡ en ejecuciÃ³n.

**Ruta de sistema â€” WSL2 Ubuntu + `usbipd`:** solo para archivos de particiÃ³n Linux `ext4`, como `es_systems.cfg` o boot splash/logo que realmente estÃ©n ahÃ­. La auditorÃ­a encontrÃ³ p8 como ext4 `/storage`, y p2 FAT16 auxiliar con recursos; confirmar ubicaciÃ³n del fichero antes de elegir mÃ©todo. Conectar con `usbipd attach --wsl --busid 2-2` si corresponde al lector conectado, confirmar disco por serial/capacidad y dispositivo/particiones con `lsblk`, sin confiar en `/dev/sde` (en otra sesiÃ³n fue `/dev/sdf`). Montar en `/mnt/teko_*`, usar `sync`, desmontar con `umount`, comprobar `findmnt` y luego `usbipd detach`. No usar WSL para editar scripts/FAT accesibles por `F:`; no ejecutar `fsck`, no reparar automÃ¡ticamente, y no montar ext4 en escritura sin autorizaciÃ³n y respaldo.

## 4. Git: convenciones y cautelas

- Checkout verificado: `feat/mp3-v2-ui`; el repo ademÃ¡s tenÃ­a `main`, `backup-pruebas` y refs remotas. La documentaciÃ³n solicitada debe vivir en esta rama del repositorio.
- El tag de rollback `v1.0-audio-ok` no apareciÃ³ al ejecutar `git tag --list` en este checkout. **No afirmar que existe ni usar `git checkout v1.0-audio-ok` sin comprobarlo**; si no estÃ¡ local/remoto, restaurar archivos desde `reproductor-mp3/` del commit de base apropiado o seleccionar el commit con evidencia. No crear tags sin peticiÃ³n explÃ­cita.
- `reproductor-v1` corresponde al reproductor funcional y punto de reversiÃ³n tÃ©cnico; la rama `feat/mp3-v2-ui` aÃ±ade v2 aislada. Las carpetas/entradas de las tres apps deben permanecer independientes.
- Repo limpio antes de esta tarea (en status de inicio no habÃ­a modificaciones); no hacer pull automÃ¡tico. Un intento previo de fast-forward se abortÃ³ porque cambios locales en `README.md` y `CHANGELOG.md` iban a ser sobrescritos.

## 5. Referencias de respaldo y lÃ­mites conocidos

- No hay logs de hardware en el tree versionado que permitan revalidar hoy su contenido lÃ­nea por lÃ­nea; se usaron las referencias de conversaciones y la documentaciÃ³n disponible. No presentar como observado lo que solo estÃ¡ en un archivo de la carpeta personal sin indicar procedencia.
- `HealthStatus: Warning` estÃ¡ observado en una lectura de Windows del volumen FAT32. Las lecturas posteriores citadas para otras sesiones dieron `Healthy`; el estado puede depender de sesiÃ³n, lector, montaje o herramientas. Mientras la advertencia exista, la decisiÃ³n prudente es imagen sector-a-sector y verificaciÃ³n, no operar muchas horas sobre la tarjeta.
- AuditorÃ­a de sistema previa: MBR y particiones p1 FAT32 (datos), p2 FAT16 auxiliar, p3 extendida, p5 entorno, p6 Android boot/kernel/initramfs, p7 FAT16 `ARKOS` con `SYSTEM` SquashFS, p8 ext4 `/storage`. Los nombres fÃ­sicos de dispositivo varÃ­an por sesiÃ³n.
- No copiar ROMs, BIOS, MP3, imÃ¡genes completas, logs con informaciÃ³n privada o recursos personales a Git.

## 6. Lista de inicio para una IA nueva

1. Lee esta memoria, el README de raÃ­z y el README de la app que vayas a tocar; para cambios de audio consulta ademÃ¡s `docs/ARQUITECTURA_Y_ACCESO_TEKKO.md`.
2. Ejecuta `git status --short --branch`, `git branch --list`, `git tag --list` y confirma quÃ© commit contiene el Ãºltimo comportamiento conocido.
3. Separa â€œcÃ³digo versionadoâ€ de â€œlo que efectivamente estÃ¡ desplegado en la SDâ€. No dar por hecho que v2 ya estÃ¡ en hardware solo porque existe en Git.
4. Para ALSA aplica snapshot â†’ ajuste temporal verificado â†’ restauraciÃ³n exacta, con `Master` inicial a 10%.
5. Si hay escritura fÃ­sica, confirmar identidad y respaldo de la tarjeta antes de copiar; la advertencia de salud favorece clonar primero.


```

---
## Archivo: C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\docs\USO-Y-EMULACION.md
```
# Uso de la consola y emuladores

Registro del 12 de diciembre de 2026 sobre la microSD de pruebas de la TEKKO ONE. La tarjeta original y las imÃ¡genes de respaldo no se modificaron. Lo que el usuario confirmÃ³ en el aparato se distingue de lo leÃ­do en una copia del almacenamiento Linux del 3 de diciembre de 2026. Esa copia puede no coincidir con la tarjeta si despuÃ©s se cambiÃ³ algo desde un menÃº.

Este documento no incluye ROMs, BIOS, configuraciones completas ni archivos del sistema.

## MenÃºs confirmados en la consola

- Pulsar abajo lanza el juego. Mantener abajo abre las opciones de ese juego: borrar el archivo, ocultarlo, editar sus datos, la carÃ¡tula y las partidas.
- Select, en el listado, abre las opciones de la lista (orden, filtro y vista). No borra el juego.
- Start abre el menÃº del sistema: volumen, brillo, tema y Quit. Apagar se hace con Start y luego Quit.
- Arriba abre las partidas guardadas. Mantener arriba marca el juego como favorito.

Dentro de un juego que usa el hotkey de EmulationStation:

- Select + Start vuelve al menÃº.
- Select + R guarda el estado.
- Select + L carga el estado.

El administrador de archivos de la entrada Options abre en negro y regresa al menÃº. No hace falta forzarlo: borrar un juego ya se hace manteniendo abajo.

## PSP

En la particiÃ³n de juegos, los perfiles que usa el lanzador SDL quedaron asÃ­, y el usuario confirmÃ³ que un juego va bien:

- 4 hilos de trabajo.
- ResoluciÃ³n interna 1x.
- Velocidad de CPU emulada en el valor de fÃ¡brica, sin subirla.
- Lectura de vuelta de la GPU desactivada.

El otro perfil de la misma carpeta ya estaba en 4 hilos y no se tocÃ³.

## GBA y Super Nintendo

El usuario cambiÃ³ GBA de mGBA a gpSP en Select, opciones avanzadas del sistema, y un juego corriÃ³. Esa elecciÃ³n queda en el almacenamiento Linux, no en la carpeta visible de ROMs.

TambiÃ©n cambiÃ³ el emulador de Super Nintendo en la consola y confirmÃ³ que funciona. El core recompilado aparte para este A33 no se instalÃ³: en medidas anteriores el ahorro no se veÃ­a en pantalla.

## Nintendo DS

El sistema Nintendo DS existe en la definiciÃ³n de EmulationStation y el usuario lo dejÃ³ fuera del carrusel. Los juegos igual arrancan. El lanzador no usa RetroArch para esa plataforma: ignora el core elegido y abre DraStic. Un zip con un solo archivo `.nds` es el formato que ya estÃ¡ en la tarjeta. DeSmuME y melonDS aparecen como fichas, sin biblioteca cargable. Este arranque se deja como estÃ¡.

DraStic y su configuraciÃ³n viven en la particiÃ³n Linux, no en la carpeta de ROMs que Windows muestra. En la copia del 3 de diciembre el perfil ya es el ligero:

- Salto de cuadros automÃ¡tico, hasta 3.
- 3D de alta resoluciÃ³n apagado.
- 3D en un hilo aparte.
- Reloj al ritmo de una DS.
- El marcado de bordes del 3D, apagado.
- El contador de cuadros, encendido. Apagarlo limpia la imagen y no cambia la velocidad.

Ese perfil es mÃ¡s ligero que el preparado para otras consolas portÃ¡tiles, que vuelve a marcar los bordes y coloca las pantallas de otra forma. No se editÃ³ el archivo desde el PC. Si un juego 3D concreto va justo, el salto de cuadros se sube en el menÃº de DraStic para ese juego.

### Controles de DraStic

LeÃ­dos en esa misma copia, sobre el mando `micro_gamepad`:

| AcciÃ³n en la DS | BotÃ³n de la TEKKO |
|---|---|
| A, B, X, Y, L, R, Select, Start y la cruceta | Los mismos botones |
| Toque del lÃ¡piz | Gatillo izquierdo (L2) |
| Cambiar el acomodo de las dos pantallas | Gatillo derecho (R2) |
| Otro acomodo de pantallas | Gatillo derecho (R2). **Swap Orientation B** quedÃ³ en Â«noneÂ» |
| Abrir el menÃº de DraStic | Clic del stick izquierdo |
| Cerrar la tapa | Clic del stick derecho (`Hinge Shut`) |

### Tapa

El usuario confirmÃ³ el 12 de diciembre de 2026 que **Hinge Shut** en el clic del stick derecho cierra la tapa y que, al pulsarlo otra vez, la abre. Ese clic tambiÃ©n tenÃ­a **Swap Orientation B**. Lo quitÃ³ con **Unmap** hasta dejarlo en Â«noneÂ» y guardÃ³ el cambio. Desde entonces el clic solo abre y cierra la tapa. El gatillo derecho sigue cambiando el acomodo de las pantallas. El gatillo izquierdo sigue siendo el lÃ¡piz y el clic del stick izquierdo sigue abriendo el menÃº.

Si ese mapeo queda inservible y el menÃº de DraStic ya no se puede recorrer, se apaga la consola con el botÃ³n de encendido. El archivo es `drastic.cfg`, en la particiÃ³n Linux, no en la carpeta de juegos. Se restaura solo ese archivo desde una copia de la tarjeta hecha cuando el mapeo funcionaba. Los juegos no se tocan. **Restore default controls**, dentro de DraStic, vuelve al mapeo genÃ©rico y es lo que suele dejar el menÃº inutilizable. La rueda Options de esta consola no incluye la entrada Â«Restore Default Drastic SettingsÂ» que aparece en otros R36S.

## PlayStation

Un `.cue` suelto arranca cuando nombra el `.bin` que estÃ¡ en la misma carpeta, con la misma pista. Un zip o 7z que meta los dos juntos suele aparecer en la lista y no arranca, porque el cue busca el bin a su lado. `.chd` y `.pbp` son los formatos que esta tarjeta ya reproduce. El usuario dejÃ³ asÃ­ un par de juegos y confirmÃ³ que el conjunto de la consola iba bien.

## Espacio en la particiÃ³n de juegos

Con su autorizaciÃ³n se borraron las carpetas `sfc` y `megadrive`. No salÃ­an en el menÃº: Super Nintendo sigue en `snes` y Mega Drive en `genesis`. Esa limpieza liberÃ³ unos 12,7 GB. No se tocaron `psp`, `psx` ni `gba`.

## Dreamcast

Hay tres juegos y Flycast ya estÃ¡ en 320x240, sin ampliar la imagen. En la carpeta de BIOS de Dreamcast no estÃ¡n `dc_boot.bin` ni `dc_flash.bin`. El usuario no tiene esos archivos. Sin ellos los juegos no arrancan. Este repositorio no indica dÃ³nde conseguirlos.

## LÃ­mites

- Las pruebas van en la microSD de trabajo. Antes de escribir, comprobar que es la ampliada y que su particiÃ³n de juegos contiene `psp`, `gba` y `psx`. La del tamaÃ±o de la imagen original se conectÃ³ por error el mismo dÃ­a y no debe escribirse.
- No modificar el cargador, el kernel ni el sistema de solo lectura para un ajuste de emulador o de menÃº.
- No flashear imÃ¡genes de otros modelos. En esta unidad el userspace es de 32 bits y se identifica como Allwinner A33, con GPU Mali-400. Las cadenas RK3326 del arranque son cosmÃ©ticas: una imagen hecha para RK3326 enciende y queda en negro. El detalle estÃ¡ al final de [anÃ¡lisis de arranque](analisis-arranque-tekko.md).
- No hay Wi-Fi Ãºtil en esta placa. Sacar la microSD a mano.
- Los resultados de juego de esta pÃ¡gina los confirmÃ³ el usuario en la consola. Los valores de DraStic salen de la copia del 3 de diciembre, no de una lectura de la particiÃ³n Linux en vivo.

## Cierre de esta etapa

Quedan en uso el tema que ya carga, los menÃºs de la consola y los ajustes de PSP, GBA, Super Nintendo y Nintendo DS descritos arriba. La variante de tema que dejÃ³ la interfaz cargando sin parar no se vuelve a instalar.

Los iconos de baterÃ­a se sustituyeron en la tarjeta de prueba y todavÃ­a no se han mirado en la pantalla. Esa comprobaciÃ³n se hace con la microSD en la consola.


```

---
## Archivo: C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\hola-mundo-tekko\GUIA-PORTS.md
```
# MenÃº Â«PortsÂ» de EmulationStation

Estos archivos preparan un sistema visible llamado **Ports**, que lista dos scripts ubicados en la carpeta ya observada `/storage/roms/ports_scripts`:

1. `æ˜Ÿéœ²è°·ç‰©è¯­` (Stardew Valley), mostrado con su nombre chino pero ejecutando `Stardew Valley.sh`.
2. `Hola Mundo`, que ejecuta `hola-mundo.sh`.

## QuÃ© copiar a la tarjeta de pruebas

En la particiÃ³n FAT32 visible como `F:`:

```text
F:\ports_scripts\Stardew Valley.sh     (ya estaba en la tarjeta analizada)
F:\ports_scripts\hola-mundo.sh        (launcher de esta PoC)
F:\ports_scripts\hola-mundo           (binario ARMHF; necesario para que abra la pantalla SDL)
F:\ports_scripts\gamelist.xml         (listado de las dos entradas)
```

El nombre chino solo es el texto que aparece en la interfaz. El hallazgo previo encontrÃ³ ese juego como `æ˜Ÿéœ²è°·ç‰©è¯­`, y encontrÃ³ el archivo real `Stardew Valley.sh`; por eso el listado nuevo usa el nombre de archivo observado y conserva el nombre chino de presentaciÃ³n. **Antes de reemplazar el gamelist, comprueba en tu tarjeta que el script se llame realmente `Stardew Valley.sh`.** Si la tarjeta de trabajo tiene un nombre distinto, cambia solo el valor de `<path>` para que coincida exactamente.

## AÃ±adir el sistema de menÃº

1. Apaga la consola desde EmulationStation y trabaja Ãºnicamente con la microSD de pruebas.
2. Haz copias de seguridad de `F:\ports_scripts\gamelist.xml` y del archivo `es_systems.cfg` que usa esa instalaciÃ³n.
3. AÃ±ade el bloque de [`ports-system-entry.xml`](ports-system-entry.xml) dentro del `<systemList>` activo de `es_systems.cfg`. No reemplaces el archivo completo. Este archivo estÃ¡ en la parte Linux del sistema, no necesariamente en `F:`; si no tienes acceso a una herramienta de configuraciÃ³n del sistema desde EmulationStation, los archivos copiados a `F:\ports_scripts` por sÃ­ solos no pueden crear un elemento nuevo del carrusel.
4. El nombre interno `tekko_ports` es deliberadamente Ãºnico; el nombre mostrado es `Ports`. Si ya existe un sistema con `<name>tekko_ports</name>`, no dupliques la entrada: revisa la existente y adapta una sola definiciÃ³n.
5. Copia `ports-gamelist.xml` como `F:\ports_scripts\gamelist.xml` si quieres el listado exacto con esas dos entradas. Si el listado de la tarjeta contiene otros juegos, conserva sus entradas y agrega solo los dos bloques `<game>` del ejemplo.
6. Asegura que los scripts sean ejecutables si el montaje lo permite:

   ```sh
   chmod +x /storage/roms/ports_scripts/Stardew\ Valley.sh
   chmod +x /storage/roms/ports_scripts/hola-mundo.sh
   chmod +x /storage/roms/ports_scripts/hola-mundo
   ```

    El comando `bash "%ROM%"` permite lanzar scripts de la particiÃ³n FAT32 aunque no conserve el bit ejecutable y conserva el nombre de Stardew, que contiene espacios. Se usa Bash porque el lanzador de Stardew existente tiene sintaxis Bash.

7. Enciende la consola. Si EmulationStation no actualiza la lista por sÃ­ mismo, reinÃ­ciala desde el menÃº o apaga y vuelve a encender. Debe aparecer **Ports** en el carrusel. Si ya tienes una entrada de sistema `ports` en el carrusel, no agregues una definiciÃ³n duplicada: puedes adaptar esa existente para que apunte a `ports_scripts`.

## Sobre Hola Mundo

El fuente C y el lanzador estÃ¡n en este paquete. **El binario ARMHF no estÃ¡ incluido ni se compila al copiar los archivos**: la PoC aÃºn necesita compilarse para Linux armhf compatible con la consola. Si se instala solo el script, el elemento aparecerÃ¡ pero registrarÃ¡ que falta el ejecutable en `F:\ports_scripts\hola-mundo.log` y volverÃ¡ al menÃº. No uses un binario de Windows o de PC.

## Si Stardew no aparece o no inicia

- Comprueba que `Stardew Valley.sh` existe exactamente con ese nombre, incluidos espacios y mayÃºsculas.
- Comprueba que `ports-gamelist.xml` se haya copiado como `F:\ports_scripts\gamelist.xml`, no como `ports-gamelist.xml`.
- La entrada previa que encontramos apuntaba a `./æ˜Ÿéœ²è°·ç‰©è¯­.sh`, mientras que el archivo observado se llamaba `Stardew Valley.sh`; la diferencia puede haber dejado obsoleta aquella entrada.
- Para revertir, restaura `es_systems.cfg` y `gamelist.xml` desde sus copias de seguridad.

El fragmento `es_systems.cfg` es una propuesta concreta, no una lectura de la configuraciÃ³n activa: el archivo activo de la particiÃ³n Linux no estaba disponible para confirmar las reglas de comando, ubicaciÃ³n del archivo ni si ya existe un sistema Ports. No se ha escrito nada en la consola. No sobrescribas la definiciÃ³n general ni otras entradas del sistema. Si no tienes un mÃ©todo desde la propia consola para editar este archivo, necesitarÃ¡s acceso a la microSD de trabajo o una vÃ­a de administraciÃ³n de archivos; no puedo hacer que el menÃº cambie directamente desde este repositorio.


```

---
## Archivo: C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\hola-mundo-tekko\README.md
```
# PoC grÃ¡fica Â«Hola MundoÂ» â€” TEKKO ONE

Prueba mÃ­nima del ciclo EmulationStation â†’ script de `ports_scripts` â†’ SDL2 â†’ botÃ³n fÃ­sico â†’ retorno al menÃº. **No se entrega un binario**: el entorno de trabajo no tiene compilador cruzado ARM ni cabeceras SDL2 del sistema de destino. No intentes ejecutar el fuente como si fuera binario.

Para aÃ±adir el carrusel **Ports** con las entradas Stardew Valley y Hola Mundo, sigue [`GUIA-PORTS.md`](GUIA-PORTS.md). Incluye los fragmentos de `es_systems.cfg` y `gamelist.xml`.

## AuditorÃ­a basada en evidencia

- La unidad ejecuta userspace EmuELEC 4.7 personalizado, 32 bits `armhf`, sobre A33/Mali-400 MP2; las cadenas RK3326 de arranque no describen su userspace.
- La imagen examinada contiene bibliotecas SDL2 en `/usr/lib`: `libSDL2-2.0.so.0`, SDL2_image, SDL2_mixer, SDL2_ttf y SDL2_gfx. Eso confirma bibliotecas runtime, **no** que existan SDL headers, `sdl2-config`, compilador o Pygame/Python en el dispositivo.
- El entorno local tampoco tiene `arm-linux-gnueabihf-gcc` ni `sdl2-config` disponibles. El prototipo SDL2_mixer anterior no se llegÃ³ a compilar/ejecutar en la consola.
- Se encontrÃ³ `/storage/roms/ports_scripts/gamelist.xml` y un lanzador `.sh` que EmulationStation presenta como juego/puerto. Por eso esta PoC usa el sistema existente `ports_scripts`: no propone sustituir `es_systems.cfg`.
- La evidencia previa registrÃ³ una entrada de juego con ruta relativa `./...sh` en ese `gamelist.xml`, y un script shell asociado. El ejemplo conserva ese patrÃ³n; el nombre del sistema ya debe existir en la configuraciÃ³n de EmulationStation.
- La interfaz fÃ­sica se lee con SDL2 GameController/Joystick. Los hallazgos previos no confirman quÃ© evento genera el botÃ³n FN; la PoC cierra con **cualquier botÃ³n SDL detectado**, ademÃ¡s de una tecla/evento de ventana.
- Se ha observado que la raÃ­z `/storage/roms` es FAT32. El atributo ejecutable POSIX puede no persistir en esa particiÃ³n: el XML debe invocar el script mediante `bash` si la configuraciÃ³n del sistema acepta comandos por juego; tambiÃ©n se incluye el `chmod` orientativo para el caso de filesystem que lo soporte.

## Archivos fuente

- `hola-mundo.c`: SDL2 fullscreen, fondo blanco, texto bitmap Â«Hola MundoÂ» centrado, lectura de eventos SDL2 y salida ordenada.
- `hola-mundo.sh`: log acumulativo junto al lanzador, inventario de entorno, SDL/libs, `/proc/bus/input/devices`, `ldd` y diagnÃ³stico del cargador dinÃ¡mico; copia el binario desde FAT32 a `/tmp` para ejecutarlo desde un filesystem con permisos POSIX y espera el cÃ³digo de salida.
- `gamelist-entry.xml`: fragmento exacto para aÃ±adir a la lista del sistema existente.

## CompilaciÃ³n

El destino debe ser **Linux ARM hard-float de 32 bits (armhf)** y enlazar SDL2 compatible con el runtime de la consola. No sirve un ejecutable compilado para Windows, x86_64, Android ni un userspace aarch64.

Con un sysroot/SDK del firmware y toolchain compatible:

```sh
arm-linux-gnueabihf-gcc --sysroot="$SYSROOT" \
  -O2 -Wall -Wextra -o hola-mundo hola-mundo.c \
  -I"$SYSROOT/usr/include/SDL2" \
  -L"$SYSROOT/usr/lib" -Wl,-rpath,/usr/lib \
  -lSDL2
```

La disposiciÃ³n del sysroot puede variar; antes hay que comprobar que tenga `SDL.h`, bibliotecas enlazables y ABI compatibles. No hace falta SDL2_ttf: el texto se dibuja con una pequeÃ±a fuente bitmap incluida en el C.

Si la consola llegara a tener compilador y cabeceras, el equivalente allÃ­ serÃ­a `cc -O2 -Wall -Wextra -o hola-mundo hola-mundo.c $(sdl2-config --cflags --libs)`, **solo despuÃ©s de comprobar esas herramientas**. No instalar paquetes en la particiÃ³n del sistema para esta PoC.

## InstalaciÃ³n en una microSD de pruebas

Apagar y trabajar solo con la tarjeta duplicada/de pruebas. La carpeta de destino corresponde a la FAT32 de ROMs (`F:` en Windows, segÃºn la evidencia):

```text
F:\ports_scripts\hola-mundo.sh
F:\ports_scripts\hola_mundo_armhf      (binario ARMHF compatible)
F:\ports_scripts\gamelist.xml           (se modifica: aÃ±adir el fragmento)
```

El fuente C es opcional en la consola. El script copia el binario armhf junto a sÃ­ mismo a `/tmp`, le pone modo 700 allÃ­ y ejecuta desde ese filesystem para no depender de permisos POSIX en FAT32. El log `hola-mundo.log` queda junto al script. Conserva las demÃ¡s entradas del `gamelist.xml`, verifica la ruta real de Stardew y actualiza EmulationStation.

En el fragmento, la ruta `./hola-mundo.sh` identifica el lanzador incluido en el listado. La imagen observada ya incluye una entrada `.sh` en el mismo sistema de menÃº, pero no se pudo recuperar aquÃ­ el `es_systems.cfg` completo ni verificar su lÃ­nea `<command>`. Si la opciÃ³n aparece pero no inicia, confirma que `ports_scripts` ejecuta scripts `.sh` vÃ­a shell. Si requiere invocaciÃ³n explÃ­cita, ajusta el elemento a la sintaxis `%ROM%` que muestre el `es_systems.cfg` instalado (por ejemplo un command que invoque `/bin/bash %ROM%` solo si encaja exactamente con esa definiciÃ³n); no reemplaces ni inventes una definiciÃ³n global.

En una terminal Linux, si FAT/permisos lo permiten:

```sh
chmod +x /storage/roms/ports_scripts/hola-mundo.sh
chmod +x /storage/roms/ports_scripts/hola_mundo_armhf
```

El launcher ejecuta el binario en primer plano; al pulsar cualquier botÃ³n SDL termina la app, destruye renderer/ventana, llama a `SDL_Quit()`, registra el retorno y finaliza el script. No deja un daemon ni un proceso auxiliar.

## DiagnÃ³stico

Lee `F:\ports_scripts\hola-mundo.log` tras salir (el fichero se acumula; comparte el tramo entre `Hola Mundo start/end`).

- **`ERROR: falta el binario`**: no se copiÃ³ el archivo o no es ejecutable. En este caso no se inicia SDL.
- **`Exec format error` / ELF class o mÃ¡quina incorrectos** en log: binario de arquitectura/ABI equivocada; recompilar para armhf.
- **`not found` en `ldd` o salida `LD_DEBUG=libs`**: dependencia ausente o ruta de bibliotecas incorrecta. Revisa sobre todo `libSDL2-2.0.so.0`; no copies librerÃ­as del host al azar.
- **`SDL_Init`**: inicializaciÃ³n/video SDL fallÃ³; revisa `SDL_VIDEODRIVER`, `SDL_GetError` y `SDL video_driver`.
- **`SDL_CreateWindow` / `SDL_CreateRenderer`**: backend fullscreen/render no disponible; el error SDL queda en el log. No se intenta cambiar el driver del sistema automÃ¡ticamente.
- **Fondo/texto aparece, pero botÃ³n no sale**: revisa `SDL joystick_count`, lista de `/proc/bus/input/devices` y evento fÃ­sico. El botÃ³n FN no estÃ¡ mapeado con certeza. Teclado `KEYDOWN` tambiÃ©n cierra como respaldo.
- **`app_exit_code=0` y `normal exit`**: ciclo grÃ¡fico y retorno normal; un cÃ³digo no cero indica error o terminaciÃ³n por seÃ±al (por ejemplo 130/143).
- **MenÃº vuelve inmediatamente**: examina error previo, `ldd` y `app_exit_code`; SDL podrÃ­a no inicializar o el ELF no ejecutar. Si no hay siquiera cabecera de log, el frontend no invocÃ³ el script o la ruta/permisos del script fallÃ³ antes de entrar.
- **Pantalla negra**: espera unos segundos, intenta el botÃ³n de salida y luego revisa el log desde el PC. Si no vuelve al menÃº, no reinicies repetidamente: apaga de forma segura si es posible y retira la tarjeta de trabajo para consultar el log. `LD_DEBUG=libs` puede generar bastante texto, pero permite ver resoluciÃ³n de bibliotecas.

Esta entrega prepara y audita los archivos, pero la compilaciÃ³n armhf, el SDL backend concreto, el permiso de ejecuciÃ³n en el montaje real y la detecciÃ³n del botÃ³n necesitan validaciÃ³n fÃ­sica en la consola.


```

---
## Archivo: C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\reproductor-mp3\hola-audio.py
```
#!/usr/bin/python3
"""Prototipo mÃ­nimo TEKKO ONE: SDL2 + SDL2_mixer, sin mÃ³dulos externos.

La consola aporta SDL2, SDL2_mixer y Python 3.11. Esta PoC usa ctypes para
llamar las bibliotecas runtime sin requerir cabeceras ni compilador en la placa.
"""
from __future__ import annotations

import ctypes
import glob
import os
import sys
import time
import unicodedata
from pathlib import Path


SDL_INIT_TIMER = 0x00000001
SDL_INIT_AUDIO = 0x00000010
SDL_INIT_VIDEO = 0x00000020
SDL_INIT_JOYSTICK = 0x00000200
SDL_INIT_GAMECONTROLLER = 0x00002000
SDL_INIT_EVENTS = 0x00004000
SDL_WINDOW_FULLSCREEN_DESKTOP = 0x00001001
SDL_RENDERER_SOFTWARE = 0x00000001
SDL_CONTROLLERBUTTONDOWN = 0x00000651
SDL_QUIT = 0x00000100
SDL_KEYDOWN = 0x00000300
SDL_CONTROLLER_BUTTON_A = 0
SDL_CONTROLLER_BUTTON_B = 1
SDL_CONTROLLER_BUTTON_START = 6
SDL_ENABLE = 1
MIX_INIT_MP3 = 0x00000008
AUDIO_S16SYS = 0x8010  # EmuELEC armhf is little-endian.


class SDLVersion(ctypes.Structure):
    _fields_ = [("major", ctypes.c_uint8), ("minor", ctypes.c_uint8), ("patch", ctypes.c_uint8)]


class SDLRect(ctypes.Structure):
    _fields_ = [("x", ctypes.c_int), ("y", ctypes.c_int), ("w", ctypes.c_int), ("h", ctypes.c_int)]


class SDLControllerButtonEvent(ctypes.Structure):
    _fields_ = [
        ("type", ctypes.c_uint32),
        ("timestamp", ctypes.c_uint32),
        ("which", ctypes.c_int32),
        ("button", ctypes.c_uint8),
        ("state", ctypes.c_uint8),
        ("padding1", ctypes.c_uint8),
        ("padding2", ctypes.c_uint8),
    ]


class SDLEvent(ctypes.Union):
    # SDL_Event is 56 bytes on both the console's 32-bit ABI and desktop SDL2.
    _fields_ = [("type", ctypes.c_uint32), ("cbutton", SDLControllerButtonEvent), ("padding", ctypes.c_uint8 * 56)]


# 5x7 bitmap glyphs make the status display independent of font files/TTF.
GLYPHS = {
    "A": (14, 17, 17, 31, 17, 17, 17), "B": (30, 17, 17, 30, 17, 17, 30),
    "C": (14, 17, 16, 16, 16, 17, 14), "D": (30, 17, 17, 17, 17, 17, 30),
    "E": (31, 16, 16, 30, 16, 16, 31), "F": (31, 16, 16, 30, 16, 16, 16),
    "G": (14, 17, 16, 23, 17, 17, 15), "H": (17, 17, 17, 31, 17, 17, 17),
    "I": (14, 4, 4, 4, 4, 4, 14), "J": (7, 2, 2, 2, 18, 18, 12),
    "K": (17, 18, 20, 24, 20, 18, 17), "L": (16, 16, 16, 16, 16, 16, 31),
    "M": (17, 27, 21, 21, 17, 17, 17), "N": (17, 25, 25, 21, 19, 19, 17),
    "O": (14, 17, 17, 17, 17, 17, 14), "P": (30, 17, 17, 30, 16, 16, 16),
    "Q": (14, 17, 17, 17, 21, 18, 13), "R": (30, 17, 17, 30, 20, 18, 17),
    "S": (15, 16, 16, 14, 1, 1, 30), "T": (31, 4, 4, 4, 4, 4, 4),
    "U": (17, 17, 17, 17, 17, 17, 14), "V": (17, 17, 17, 17, 17, 10, 4),
    "W": (17, 17, 17, 21, 21, 21, 10), "X": (17, 17, 10, 4, 10, 17, 17),
    "Y": (17, 17, 10, 4, 4, 4, 4), "Z": (31, 1, 2, 4, 8, 16, 31),
    "0": (14, 17, 19, 21, 25, 17, 14), "1": (4, 12, 4, 4, 4, 4, 14),
    "2": (14, 17, 1, 2, 4, 8, 31), "3": (30, 1, 1, 14, 1, 1, 30),
    "4": (2, 6, 10, 18, 31, 2, 2), "5": (31, 16, 16, 30, 1, 1, 30),
    "6": (14, 16, 16, 30, 17, 17, 14), "7": (31, 1, 2, 4, 8, 8, 8),
    "8": (14, 17, 17, 14, 17, 17, 14), "9": (14, 17, 17, 15, 1, 1, 14),
    " ": (0, 0, 0, 0, 0, 0, 0), ".": (0, 0, 0, 0, 0, 12, 12),
    ",": (0, 0, 0, 0, 4, 4, 8), "-": (0, 0, 0, 31, 0, 0, 0),
    "_": (0, 0, 0, 0, 0, 0, 31), ":": (0, 12, 12, 0, 12, 12, 0),
    "/": (1, 2, 2, 4, 8, 8, 16), "(": (2, 4, 8, 8, 8, 4, 2),
    ")": (8, 4, 2, 2, 2, 4, 8), "?": (14, 17, 1, 2, 4, 0, 4),
    "'": (4, 4, 2, 0, 0, 0, 0),
}


def log(message: str) -> None:
    print(f"[hola-audio] {message}", file=sys.stderr, flush=True)


def load_library(label: str, names: tuple[str, ...], patterns: tuple[str, ...]) -> tuple[ctypes.CDLL, str]:
    candidates: list[str] = []
    for name in names:
        for base in ("/usr/lib", "/lib", "/usr/lib/arm-linux-gnueabihf", "/lib/arm-linux-gnueabihf"):
            path = os.path.join(base, name)
            if os.path.exists(path) and path not in candidates:
                candidates.append(path)
    for pattern in patterns:
        for path in sorted(glob.glob(pattern)):
            if path not in candidates:
                candidates.append(path)
    errors = []
    for candidate in candidates:
        try:
            return ctypes.CDLL(candidate), candidate
        except OSError as exc:
            errors.append(f"{candidate}: {exc}")
    raise RuntimeError(f"No se pudo cargar {label}; intentos={candidates}; errores={errors}")


def bind_sdl(sdl: ctypes.CDLL) -> None:
    sdl.SDL_Init.argtypes = [ctypes.c_uint32]
    sdl.SDL_Init.restype = ctypes.c_int
    sdl.SDL_GetError.restype = ctypes.c_char_p
    sdl.SDL_ClearError.argtypes = []
    sdl.SDL_GetCurrentVideoDriver.restype = ctypes.c_char_p
    sdl.SDL_GetCurrentAudioDriver.restype = ctypes.c_char_p
    sdl.SDL_GetNumAudioDevices.argtypes = [ctypes.c_int]
    sdl.SDL_GetNumAudioDevices.restype = ctypes.c_int
    sdl.SDL_GetAudioDeviceName.argtypes = [ctypes.c_int, ctypes.c_int]
    sdl.SDL_GetAudioDeviceName.restype = ctypes.c_char_p
    sdl.SDL_GetVersion.argtypes = [ctypes.POINTER(SDLVersion)]
    sdl.SDL_CreateWindow.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint32]
    sdl.SDL_CreateWindow.restype = ctypes.c_void_p
    sdl.SDL_DestroyWindow.argtypes = [ctypes.c_void_p]
    sdl.SDL_CreateRenderer.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_uint32]
    sdl.SDL_CreateRenderer.restype = ctypes.c_void_p
    sdl.SDL_DestroyRenderer.argtypes = [ctypes.c_void_p]
    sdl.SDL_GetRendererOutputSize.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int)]
    sdl.SDL_SetRenderDrawColor.argtypes = [ctypes.c_void_p, ctypes.c_uint8, ctypes.c_uint8, ctypes.c_uint8, ctypes.c_uint8]
    sdl.SDL_RenderClear.argtypes = [ctypes.c_void_p]
    sdl.SDL_RenderFillRect.argtypes = [ctypes.c_void_p, ctypes.POINTER(SDLRect)]
    sdl.SDL_RenderPresent.argtypes = [ctypes.c_void_p]
    sdl.SDL_PollEvent.argtypes = [ctypes.POINTER(SDLEvent)]
    sdl.SDL_PollEvent.restype = ctypes.c_int
    sdl.SDL_FlushEvents.argtypes = [ctypes.c_uint32, ctypes.c_uint32]
    sdl.SDL_Delay.argtypes = [ctypes.c_uint32]
    sdl.SDL_GetTicks.restype = ctypes.c_uint32
    sdl.SDL_NumJoysticks.restype = ctypes.c_int
    sdl.SDL_IsGameController.argtypes = [ctypes.c_int]
    sdl.SDL_IsGameController.restype = ctypes.c_int
    sdl.SDL_JoystickNameForIndex.argtypes = [ctypes.c_int]
    sdl.SDL_JoystickNameForIndex.restype = ctypes.c_char_p
    sdl.SDL_JoystickOpen.argtypes = [ctypes.c_int]
    sdl.SDL_JoystickOpen.restype = ctypes.c_void_p
    sdl.SDL_JoystickClose.argtypes = [ctypes.c_void_p]
    sdl.SDL_JoystickNumButtons.argtypes = [ctypes.c_void_p]
    sdl.SDL_JoystickNumButtons.restype = ctypes.c_int
    sdl.SDL_GameControllerOpen.argtypes = [ctypes.c_int]
    sdl.SDL_GameControllerOpen.restype = ctypes.c_void_p
    sdl.SDL_GameControllerClose.argtypes = [ctypes.c_void_p]
    sdl.SDL_GameControllerEventState.argtypes = [ctypes.c_int]
    sdl.SDL_GameControllerEventState.restype = ctypes.c_int
    # Optional on older/vendor SDL2 builds. Look it up only if a mapping file
    # is present so an absent symbol cannot abort the whole prototype at bind.
    sdl.SDL_JoystickUpdate.argtypes = []
    sdl.SDL_JoystickGetButton.argtypes = [ctypes.c_void_p, ctypes.c_int]
    sdl.SDL_JoystickGetButton.restype = ctypes.c_uint8
    sdl.SDL_Quit.argtypes = []


def bind_mixer(mixer: ctypes.CDLL) -> None:
    mixer.Mix_Init.argtypes = [ctypes.c_int]
    mixer.Mix_Init.restype = ctypes.c_int
    mixer.Mix_Quit.argtypes = []
    mixer.Mix_OpenAudio.argtypes = [ctypes.c_int, ctypes.c_uint16, ctypes.c_int, ctypes.c_int]
    mixer.Mix_OpenAudio.restype = ctypes.c_int
    mixer.Mix_QuerySpec.argtypes = [ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_uint16), ctypes.POINTER(ctypes.c_int)]
    mixer.Mix_QuerySpec.restype = ctypes.c_int
    mixer.Mix_LoadMUS.argtypes = [ctypes.c_char_p]
    mixer.Mix_LoadMUS.restype = ctypes.c_void_p
    mixer.Mix_PlayMusic.argtypes = [ctypes.c_void_p, ctypes.c_int]
    mixer.Mix_PlayMusic.restype = ctypes.c_int
    mixer.Mix_VolumeMusic.argtypes = [ctypes.c_int]
    mixer.Mix_VolumeMusic.restype = ctypes.c_int
    mixer.Mix_PlayingMusic.restype = ctypes.c_int
    mixer.Mix_PausedMusic.restype = ctypes.c_int
    mixer.Mix_PauseMusic.argtypes = []
    mixer.Mix_ResumeMusic.argtypes = []
    mixer.Mix_HaltMusic.argtypes = []
    mixer.Mix_FreeMusic.argtypes = [ctypes.c_void_p]
    mixer.Mix_CloseAudio.argtypes = []
    mixer.Mix_Linked_Version.restype = ctypes.POINTER(SDLVersion)


def error_text(sdl: ctypes.CDLL) -> str:
    raw = sdl.SDL_GetError()
    return raw.decode("utf-8", "replace") if raw else "error SDL sin descripciÃ³n"


def mixer_error(mixer: ctypes.CDLL, sdl: ctypes.CDLL) -> str:
    # SDL_mixer's Mix_GetError is a C macro alias to SDL_GetError, not
    # necessarily an exported dynamic symbol in the library.
    return error_text(sdl)


def normalize_display(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = "".join(ch if ch.upper() in GLYPHS else "?" for ch in text.upper())
    return text or "(SIN NOMBRE)"


def draw_text(sdl: ctypes.CDLL, renderer: int, text: str, x: int, y: int, scale: int, width: int) -> None:
    cursor = x
    for char in text:
        rows = GLYPHS.get(char, GLYPHS["?"])
        for row, bits in enumerate(rows):
            for col in range(5):
                if bits & (1 << (4 - col)):
                    px = cursor + col * scale
                    if px >= width or px + scale <= 0:
                        continue
                    rect = SDLRect(px, y + row * scale, scale, scale)
                    sdl.SDL_RenderFillRect(renderer, ctypes.byref(rect))
        cursor += 6 * scale


def draw_centered(sdl: ctypes.CDLL, renderer: int, text: str, y: int, scale: int, width: int) -> None:
    x = max(8, (width - len(text) * 6 * scale + scale) // 2)
    draw_text(sdl, renderer, text, x, y, scale, width)


def render(sdl: ctypes.CDLL, renderer: int, width: int, height: int, state: str, filename: str) -> None:
    sdl.SDL_SetRenderDrawColor(renderer, 20, 24, 29, 255)
    sdl.SDL_RenderClear(renderer)
    sdl.SDL_SetRenderDrawColor(renderer, 232, 238, 242, 255)
    status_scale = max(2, min(6, width // max(1, len(state) * 6)))
    draw_centered(sdl, renderer, state, height // 3, status_scale, width)
    sdl.SDL_SetRenderDrawColor(renderer, 91, 210, 165, 255)
    name_scale = max(1, min(4, (width - 32) // max(6, len(filename) * 6)))
    name_pixels = len(filename) * 6 * name_scale
    if name_pixels <= width - 32:
        draw_centered(sdl, renderer, filename, height // 2, name_scale, width)
    else:
        span = name_pixels + width
        offset = (sdl.SDL_GetTicks() // 35) % max(1, span)
        draw_text(sdl, renderer, filename, width - offset, height // 2, name_scale, width)
        draw_text(sdl, renderer, filename, width - offset + span, height // 2, name_scale, width)
    sdl.SDL_SetRenderDrawColor(renderer, 174, 185, 196, 255)
    hint = "A PAUSA  B/START SALIR"
    hint_scale = max(1, min(3, (width - 20) // (len(hint) * 6)))
    draw_centered(sdl, renderer, hint, height - 62, hint_scale, width)
    sdl.SDL_RenderPresent(renderer)


def log_audio_environment() -> None:
    for key in (
        "SDL_AUDIODRIVER", "SDL_AUDIO_DEVICE_NAME", "AUDIODEV", "ALSA_CARD",
        "ALSA_PCM_CARD", "ALSA_PCM_DEVICE", "PULSE_SERVER", "LD_LIBRARY_PATH",
        "SDL_GAMECONTROLLERCONFIG_FILE",
    ):
        log(f"env {key}={os.environ.get(key, '(no definido)')}")
    log(f"/proc/asound/cards: {'presente' if Path('/proc/asound/cards').exists() else 'ausente'}")


def run(track: Path) -> int:
    sdl, sdl_path = load_library("SDL2", ("SDL2-2.0", "SDL2"), ("/usr/lib/libSDL2*.so*", "/lib/libSDL2*.so*"))
    mixer, mixer_path = load_library(
        "SDL2_mixer", ("SDL2_mixer", "SDL2-mixer"),
        ("/usr/lib/libSDL2_mixer*.so*", "/usr/lib/*/libSDL2_mixer*.so*", "/lib/libSDL2_mixer*.so*"),
    )
    log(f"SDL2 library={sdl_path}")
    log(f"SDL2_mixer library={mixer_path}")
    bind_sdl(sdl)
    bind_mixer(mixer)

    mapping = os.environ.get("SDL_GAMECONTROLLERCONFIG_FILE")
    if not mapping:
        default_mapping = "/storage/.config/SDL-GameControllerDB/gamecontrollerdb.txt"
        if os.path.isfile(default_mapping):
            os.environ["SDL_GAMECONTROLLERCONFIG_FILE"] = default_mapping
            mapping = default_mapping
    log_audio_environment()

    init_flags = SDL_INIT_TIMER | SDL_INIT_AUDIO | SDL_INIT_VIDEO | SDL_INIT_JOYSTICK | SDL_INIT_GAMECONTROLLER | SDL_INIT_EVENTS
    if sdl.SDL_Init(init_flags) != 0:
        raise RuntimeError(f"SDL_Init fallÃ³: {error_text(sdl)}")

        window = None
    renderer = None
    controller = None
    raw_joystick = None
    music = None
    mixer_open = False
    mixer_initialized = False
    playing = False
    exit_reason = "normal"
    try:
        sdl_version = SDLVersion()
        sdl.SDL_GetVersion(ctypes.byref(sdl_version))
        mix_version_ptr = mixer.Mix_Linked_Version()
        mix_version = mix_version_ptr.contents if mix_version_ptr else SDLVersion(0, 0, 0)
        log(f"SDL version={sdl_version.major}.{sdl_version.minor}.{sdl_version.patch}")
        log(f"SDL_mixer linked_version={mix_version.major}.{mix_version.minor}.{mix_version.patch}")

        if mapping and os.path.isfile(mapping):
            try:
                add_mappings = sdl.SDL_GameControllerAddMappingsFromFile
            except AttributeError:
                log(f"WARN SDL runtime lacks SDL_GameControllerAddMappingsFromFile; using built-in mappings ({mapping} not loaded)")
            else:
                add_mappings.argtypes = [ctypes.c_char_p]
                add_mappings.restype = ctypes.c_int
                mapped = add_mappings(os.fsencode(mapping))
                log(f"controller mapping file={mapping} mappings_added={mapped}")
        sdl.SDL_GameControllerEventState(SDL_ENABLE)
        joystick_count = sdl.SDL_NumJoysticks()
        log(f"SDL joystick_count={joystick_count}")
        for index in range(joystick_count):
            name = sdl.SDL_JoystickNameForIndex(index)
            decoded_name = name.decode("utf-8", "replace") if name else "(sin nombre)"
            is_controller = bool(sdl.SDL_IsGameController(index))
            log(f"joystick[{index}] name={decoded_name!r} game_controller={is_controller}")
            if is_controller and controller is None:
                controller = sdl.SDL_GameControllerOpen(index)
                if controller:
                    log(f"opened game controller index={index}")
                else:
                    log(f"WARN SDL_GameControllerOpen[{index}]: {error_text(sdl)}")
            elif not raw_joystick and not is_controller:
                raw_joystick = sdl.SDL_JoystickOpen(index)
                if raw_joystick:
                    log(f"opened raw joystick index={index} for button fallback")
                else:
                    log(f"WARN SDL_JoystickOpen[{index}]: {error_text(sdl)}")
        if not controller:
            log("WARN no mapped SDL game controller; A/B/Start events may not be available")

        codecs = mixer.Mix_Init(MIX_INIT_MP3)
        mixer_initialized = True
        log(f"Mix_Init requested=MP3 returned=0x{codecs:x}")
        if not (codecs & MIX_INIT_MP3):
            raise RuntimeError(f"SDL2_mixer no confirmÃ³ decodificador MP3: {mixer_error(mixer, sdl)}")

        audio_device_count = sdl.SDL_GetNumAudioDevices(0)
        log(f"SDL playback device_count={audio_device_count}")
        for index in range(max(0, audio_device_count)):
            raw_name = sdl.SDL_GetAudioDeviceName(index, 0)
            device_name = raw_name.decode("utf-8", "replace") if raw_name else "(sin nombre)"
            log(f"SDL playback device[{index}]={device_name!r}")

        if mixer.Mix_OpenAudio(44100, AUDIO_S16SYS, 2, 4096) != 0:
            selected = sdl.SDL_GetCurrentAudioDriver()
            selected_name = selected.decode("ascii", "replace") if selected else "(ninguno)"
            log(f"SDL_GetCurrentAudioDriver after Mix_OpenAudio failure={selected_name}")
            raise RuntimeError(f"Mix_OpenAudio fallÃ³: {mixer_error(mixer, sdl)}")
        mixer_open = True
        audio_driver = sdl.SDL_GetCurrentAudioDriver()
        audio_driver_text = audio_driver.decode("ascii", "replace") if audio_driver else "(none)"
        freq = ctypes.c_int()
        sample_format = ctypes.c_uint16()
        channels = ctypes.c_int()
        have_spec = mixer.Mix_QuerySpec(ctypes.byref(freq), ctypes.byref(sample_format), ctypes.byref(channels))
        log(f"SDL_GetCurrentAudioDriver={audio_driver_text}")
        log(f"Mix_QuerySpec available={have_spec} freq={freq.value} format=0x{sample_format.value:04x} channels={channels.value}")

        previous_music_volume = mixer.Mix_VolumeMusic(128)
        current_music_volume = mixer.Mix_VolumeMusic(-1)
        log(f"Mix_VolumeMusic set=128 previous={previous_music_volume} current={current_music_volume} (SDL_mixer max=128)")

        sdl.SDL_ClearError()
        music = mixer.Mix_LoadMUS(os.fsencode(str(track)))
        music_pointer = ctypes.cast(music, ctypes.c_void_p).value if music else 0
        load_error = mixer_error(mixer, sdl)
        log(f"Mix_LoadMUS returned={music_pointer or 0} pointer=0x{music_pointer:x}" if music_pointer else "Mix_LoadMUS returned=0 pointer=NULL")
        log(f"Mix_GetError after Mix_LoadMUS=[{load_error}]")
        if not music:
            raise RuntimeError(f"Mix_LoadMUS fallÃ³ para {track.name!r}: {load_error}")
        sdl.SDL_ClearError()
        play_result = mixer.Mix_PlayMusic(music, 0)
        play_error = mixer_error(mixer, sdl)
        log(f"Mix_PlayMusic returned={play_result} (0=Ã©xito, -1=error)")
        log(f"Mix_GetError after Mix_PlayMusic=[{play_error}]")
        if play_result != 0:
            raise RuntimeError(f"Mix_PlayMusic devolviÃ³ {play_result}: {play_error}")
        playing = True
        log(f"playing track={str(track)!r}")

        window = sdl.SDL_CreateWindow(
            b"Hola Audio - TEKKO ONE", 0x1FFF0000, 0x1FFF0000, 640, 480, SDL_WINDOW_FULLSCREEN_DESKTOP,
        )
        if not window:
            raise RuntimeError(f"SDL_CreateWindow fallÃ³: {error_text(sdl)}")
        renderer = sdl.SDL_CreateRenderer(window, -1, SDL_RENDERER_SOFTWARE)
        if not renderer:
            raise RuntimeError(f"SDL_CreateRenderer fallÃ³: {error_text(sdl)}")
        width = ctypes.c_int()
        height = ctypes.c_int()
        sdl.SDL_GetRendererOutputSize(renderer, ctypes.byref(width), ctypes.byref(height))
        video_driver = sdl.SDL_GetCurrentVideoDriver()
        video_driver_text = video_driver.decode("ascii", "replace") if video_driver else "(none)"
        log(f"window fullscreen output={width.value}x{height.value} video_driver={video_driver_text}")

        # Discard the menu-confirmation press if it remains held at launch.
        sdl.SDL_Delay(350)
        sdl.SDL_FlushEvents(SDL_QUIT, SDL_CONTROLLERBUTTONDOWN)
        log("controls ready: A pause/resume; B or Start halt, close and return")
        sdl.SDL_Delay(100)
        music_playing = int(mixer.Mix_PlayingMusic())
        log(f"Mix_PlayingMusic initial={music_playing} (1=activo, 0=inactivo)")
        ever_played = bool(music_playing)
        if music_playing:
            log("Mix_PlayingMusic=1: playback is active")
        state = "REPRODUCIENDO" if music_playing else "NO AUDIO"
        if not music_playing:
            log("WARN Mix_PlayMusic returned success but Mix_PlayingMusic is 0; no active music stream detected")
        finished = False
        filename = normalize_display(track.name)
        event = SDLEvent()
        last_draw = 0.0
        last_button_poll = 0.0
        previous_buttons: dict[int, int] = {}
        raw_button_count = sdl.SDL_JoystickNumButtons(raw_joystick) if raw_joystick else 0
        if raw_joystick:
            log(f"raw joystick button_count={raw_button_count}")
            # Baseline: a held menu-confirmation press must not pause/quit
            # immediately after the grace period.
            sdl.SDL_JoystickUpdate()
            for index in range(raw_button_count):
                previous_buttons[index] = int(sdl.SDL_JoystickGetButton(raw_joystick, index))
        should_exit = False
        while not should_exit:
            while sdl.SDL_PollEvent(ctypes.byref(event)):
                if event.type in (SDL_QUIT, SDL_KEYDOWN):
                    log(f"exit event type=0x{event.type:x}")
                    should_exit = True
                    break
                if event.type == SDL_CONTROLLERBUTTONDOWN:
                    button = int(event.cbutton.button)
                    if button == SDL_CONTROLLER_BUTTON_A:
                        if finished:
                            log("button A ignored: track ended")
                        elif mixer.Mix_PausedMusic():
                            mixer.Mix_ResumeMusic()
                            state = "REPRODUCIENDO"
                            log("button A: resumed")
                        else:
                            mixer.Mix_PauseMusic()
                            state = "PAUSADO"
                            log("button A: paused")
                    elif button in (SDL_CONTROLLER_BUTTON_B, SDL_CONTROLLER_BUTTON_START):
                        log(f"button {'B' if button == SDL_CONTROLLER_BUTTON_B else 'Start'}: stopping and returning")
                        exit_reason = "controller_stop"
                        should_exit = True
                        break

            # Some generic SDL joysticks are not mapped to GameController, so
            # they emit no SDL_CONTROLLERBUTTONDOWN. Poll button edges on the
            # raw SDL_Joystick handle as a fallback and log raw indices. The
            # confirmed Tekko gamepad mapping is expected to map A/B/Start to
            # indices 0/1/6; the first hardware trial will verify that.
            now = time.monotonic()
            if raw_joystick and now - last_button_poll >= 0.03:
                sdl.SDL_JoystickUpdate()
                for button_index in range(raw_button_count):
                    is_down = int(sdl.SDL_JoystickGetButton(raw_joystick, button_index))
                    was_down = previous_buttons.get(button_index, 0)
                    previous_buttons[button_index] = is_down
                    if is_down and not was_down:
                        action = {0: "A", 1: "B", 6: "Start"}.get(button_index, "unmapped")
                        log(f"raw joystick button index={button_index} action={action}")
                        if button_index == 0:
                            if not finished and mixer.Mix_PausedMusic():
                                mixer.Mix_ResumeMusic()
                                state = "REPRODUCIENDO"
                                log("raw A: resumed")
                            elif not finished:
                                mixer.Mix_PauseMusic()
                                state = "PAUSADO"
                                log("raw A: paused")
                        elif button_index in (1, 6):
                            exit_reason = "raw_joystick_stop"
                            should_exit = True
                            break
                last_button_poll = now

            if playing and not finished:
                current_playing = int(mixer.Mix_PlayingMusic())
                if current_playing != music_playing:
                    log(f"Mix_PlayingMusic changed {music_playing}->{current_playing}")
                    music_playing = current_playing
                    if current_playing:
                        ever_played = True
                        log("Mix_PlayingMusic=1: playback is active")
                if not current_playing:
                    finished = True
                    state = "FIN DE PISTA" if ever_played else "SIN AUDIO"
                    if ever_played:
                        log("Mix_PlayingMusic=0; stream stopped/track finished, waiting for B/Start")
                    else:
                        log("WARN Mix_PlayingMusic remained 0 after successful Mix_PlayMusic; stream never became active")

            now = time.monotonic()
            if renderer and now - last_draw >= 0.10:
                render(sdl, renderer, width.value or 640, height.value or 480, state, filename)
                last_draw = now
            if not should_exit:
                sdl.SDL_Delay(10)
    finally:
        if mixer_open:
            mixer.Mix_HaltMusic()
        if music:
            mixer.Mix_FreeMusic(music)
        if mixer_open:
            mixer.Mix_CloseAudio()
        if mixer_initialized:
            mixer.Mix_Quit()
        if controller:
            sdl.SDL_GameControllerClose(controller)
        if raw_joystick:
            sdl.SDL_JoystickClose(raw_joystick)
        if renderer:
            sdl.SDL_DestroyRenderer(renderer)
        if window:
            sdl.SDL_DestroyWindow(window)
        sdl.SDL_Quit()
        log(f"cleanup complete reason={exit_reason}")
    return 0


def main() -> int:
    if len(sys.argv) != 2:
        print("Uso: hola-audio.py /storage/roms/music/test.mp3", file=sys.stderr)
        return 2
    track = Path(sys.argv[1])
    if not track.is_file():
        print(f"ERROR: no existe la pista: {track}", file=sys.stderr)
        return 2
    try:
        return run(track)
    except Exception as exc:
        log(f"FATAL {type(exc).__name__}: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())


```

---
## Archivo: C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\reproductor-mp3\probe_sdl_mixer.py
```
#!/usr/bin/env python3
"""Build a tiny SDL2_mixer MP3 probe using libraries from a TEKKO image.

Run on a Linux host with GCC and mount/extract the console's FAT-visible system
libraries, or provide an SDK/sysroot. This intentionally is not the player UI.
"""
from __future__ import annotations

import argparse
import pathlib
import subprocess


SOURCE = r'''#include <SDL.h>
#include <SDL_mixer.h>
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv) {
    if (argc != 2) {
        fprintf(stderr, "Uso: sdl-audio-probe <archivo.mp3>\n");
        return 2;
    }
    if (SDL_Init(SDL_INIT_AUDIO | SDL_INIT_TIMER) != 0) {
        fprintf(stderr, "SDL_Init: %s\n", SDL_GetError());
        return 10;
    }
    int codecs = Mix_Init(MIX_INIT_MP3);
    fprintf(stderr, "SDL_mixer codecs: 0x%x\n", codecs);
    if (!(codecs & MIX_INIT_MP3)) {
        fprintf(stderr, "No hay decodificador MP3: %s\n", Mix_GetError());
        SDL_Quit();
        return 11;
    }
    if (Mix_OpenAudio(44100, AUDIO_S16SYS, 2, 4096) != 0) {
        fprintf(stderr, "Mix_OpenAudio: %s\n", Mix_GetError());
        Mix_Quit();
        SDL_Quit();
        return 12;
    }
    int freq = 0, channels = 0;
    Uint16 format = 0;
    Mix_QuerySpec(&freq, &format, &channels);
    fprintf(stderr, "Audio opened: %d Hz, format=0x%x, channels=%d\n", freq, format, channels);
    Mix_Music *music = Mix_LoadMUS(argv[1]);
    if (!music) {
        fprintf(stderr, "Mix_LoadMUS: %s\n", Mix_GetError());
        Mix_CloseAudio();
        Mix_Quit();
        SDL_Quit();
        return 13;
    }
    /* Keep this smoke test short and make sure the device can submit buffers. */
    if (Mix_PlayMusic(music, 0) != 0) {
        fprintf(stderr, "Mix_PlayMusic: %s\n", Mix_GetError());
        Mix_FreeMusic(music);
        Mix_CloseAudio();
        Mix_Quit();
        SDL_Quit();
        return 14;
    }
    Uint32 started = SDL_GetTicks();
    while (Mix_PlayingMusic() && SDL_GetTicks() - started < 5000) SDL_Delay(50);
    if (Mix_PlayingMusic()) Mix_HaltMusic();
    fprintf(stderr, "SDL2_mixer probe completed after %u ms\n", SDL_GetTicks() - started);
    Mix_FreeMusic(music);
    Mix_CloseAudio();
    Mix_Quit();
    SDL_Quit();
    return 0;
}
'''


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sysroot", required=True, type=pathlib.Path)
    ap.add_argument("--cc", required=True, help="target compiler, e.g. arm-linux-gnueabihf-gcc")
    ap.add_argument("--output", type=pathlib.Path, default=pathlib.Path("sdl-audio-probe"))
    args = ap.parse_args()
    root = args.sysroot.resolve()

    def locate(relatives: tuple[str, ...], label: str) -> pathlib.Path:
        for rel in relatives:
            p = root / rel
            if p.exists():
                return p
        raise SystemExit(f"No encuentro {label} bajo sysroot {root}")

    include = locate(("usr/include/SDL2", "usr/include"), "cabeceras SDL2")
    sdl_inc = include
    mixer_inc = include
    if not (sdl_inc / "SDL.h").exists():
        sdl_inc = locate(("usr/include/SDL2",), "SDL.h")
    if not (mixer_inc / "SDL_mixer.h").exists():
        mixer_inc = locate(("usr/include/SDL2",), "SDL_mixer.h")

    lib_dirs = [root / p for p in ("usr/lib", "lib", "usr/lib/arm-linux-gnueabihf", "usr/lib/arm-linux-gnueabi") if (root / p).is_dir()]
    mixer_lib = next((d / n for d in lib_dirs for n in ("libSDL2_mixer.so", "libSDL2_mixer.so.0", "libSDL2_mixer-2.0.so.0", "libSDL2_mixer-2.0.so.0.700.0") if (d / n).exists()), None)
    if mixer_lib is None:
        mixer_lib = next((p for d in lib_dirs for p in d.glob("libSDL2_mixer*.so.*") if p.is_file()), None)
    sdl_lib = next((d / n for d in lib_dirs for n in ("libSDL2.so", "libSDL2-2.0.so", "libSDL2-2.0.so.0", "libSDL2-2.0.so.0.9.0") if (d / n).exists()), None)
    if sdl_lib is None:
        sdl_lib = next((p for d in lib_dirs for p in d.glob("libSDL2-2.0.so.*") if p.is_file()), None)
    if mixer_lib is None or sdl_lib is None:
        raise SystemExit("Faltan libSDL2_mixer o libSDL2 linkeables en el sysroot; hacen falta sus enlaces .so/.so.0")

    source = args.output.with_suffix(".c")
    source.write_text(SOURCE)
    cmd = [args.cc, f"-I{sdl_inc}", f"-I{mixer_inc}", str(source), str(mixer_lib), str(sdl_lib), "-lm", "-ldl", "-lpthread", "-o", str(args.output)]
    print("Compilando:", " ".join(cmd))
    subprocess.run(cmd, check=True)
    print(f"Prototipo compilado: {args.output.resolve()}")
    print("InstÃ¡lalo solo en la microSD de pruebas; el nombre de salida debe quedar exactamente sdl-audio-probe")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


```

---
## Archivo: C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\reproductor-mp3\README.md
```
# Prototipo mÃ­nimo Â«Hola AudioÂ» â€” TEKKO ONE

**Estado: PoC actualizada tras la primera ejecuciÃ³n fÃ­sica; salida de audio y controles aÃºn no validados.** El primer log detectÃ³ que SDL2 runtime del firmware no exporta `SDL_GameControllerAddMappingsFromFile`; la PoC ahora maneja ese sÃ­mbolo opcional sin abortar en la carga. Esta iteraciÃ³n aÃ­sla SDL2_mixer en el userspace armhf confirmado y todavÃ­a no es el reproductor completo.

## QuÃ© hace

- Busca primero `/storage/roms/music/test.mp3`. Si no existe, escoge el primer MP3 de la carpeta de MÃºsica en orden alfabÃ©tico y anota la alternativa en el log.
- Abre SDL2/SDL2_mixer desde las bibliotecas ya instaladas. No necesita cabeceras, compilador ni mÃ³dulos Python adicionales: `hola-audio.py` llama las bibliotecas runtime con `ctypes` del Python 3.11 incluido. Tolera que builds antiguos del firmware no exporten `SDL_GameControllerAddMappingsFromFile`; en ese caso anota el aviso y continÃºa con el mapeo integrado de SDL.
- Registra en `hola-audio.log` las rutas de las bibliotecas cargadas, versiÃ³n runtime, presencia del decodificador MP3, resultado de `Mix_OpenAudio`, frecuencia/formato/canales, `SDL_AUDIODRIVER`, dispositivo ALSA anunciado, entorno PulseAudio, joystick/controladores detectados y eventos recibidos. No fija el driver en la primera ejecuciÃ³n, para observar la elecciÃ³n real de SDL.
- Abre ventana fullscreen sencilla con texto bitmap: Â«REPRODUCIENDOÂ», Â«PAUSADOÂ» o Â«FIN DE PISTAÂ», mÃ¡s el nombre del archivo.
- BotÃ³n **A** pausa/reanuda. **B** o **Start** paran la pista, cierran SDL_mixer y salen al frontend. Al finalizar la canciÃ³n permanece en la pantalla de estado hasta B/Start.
- Conserva `stdout` y `stderr` juntos en `/storage/roms/ports_scripts/hola-audio/hola-audio.log`. No cambia controles ALSA ni fuerza PulseAudio/ALSA. Si SDL no abre audio, registra el error y vuelve al frontend sin intentar otras salidas automÃ¡ticamente.

## Archivos del prototipo

- `hola-audio.py`: programa SDL2/SDL2_mixer y UI mÃ­nima.
- `hola-audio-launcher.sh`: lanzador de Ports que selecciona `test.mp3` o, como alternativa, el primer MP3 de MÃºsica, captura diagnÃ³stico y ejecuta Python.
- `hola-audio-entry.xml`: fragmento para anexar como `<game>` al `gamelist.xml` ya existente.
- `test-mp3-README.txt`: indica el nombre que debe tener la pista de prueba; aporta el propio MP3 desde tu colecciÃ³n.

## PreparaciÃ³n segura en microSD de pruebas

1. Hazlo **solo con una microSD duplicada/de pruebas**, nunca con la original. Apaga EmulationStation y expulsa la tarjeta limpiamente.
2. En la particiÃ³n FAT32 visible desde Windows, crea `F:\ports_scripts\hola-audio` y copia allÃ­ `hola-audio.py` y `hola-audio-launcher.sh`.
3. El launcher crea `F:\ports_scripts\hola-audio\hola-audio.log` al iniciar; no hace falta crear un archivo extra.
4. Copia un MP3 corto tuyo a `F:\music\test.mp3`. El contenido puede llamarse de otra forma; para la selecciÃ³n automÃ¡tica inicial debe llamarse exactamente `test.mp3`. Si no lo copias, el launcher escogerÃ¡ el primer MP3 que encuentre en `F:\music`.
5. AÃ±ade una entrada de juego al `gamelist.xml` ya existente del sistema Ports, usando como ruta `./hola-audio/hola-audio-launcher.sh` y el fragmento de `hola-audio-entry.xml`. **No reemplaces** el `gamelist.xml` ni quites las entradas Stardew/Hola Mundo.
6. La configuraciÃ³n conocida del sistema `tekko_ports` invoca las rutas `.sh` mediante `/bin/bash`. El fragmento es solo una entrada `<game>` para el `gamelist.xml` de Ports: no incluye un `<command>` (la invocaciÃ³n la hace la configuraciÃ³n existente). No edites `es_systems.cfg` para esta PoC.
7. Expulsa la tarjeta, vuelve a arrancar EmulationStation, entra en **Ports** y lanza **Hola Audio** una sola vez.

No hace falta sustituir el actual `play.sh` de MÃºsica ni copiar `SDL-audio-probe`, `probar-audio-sdl.sh`, un binario compilado, cabeceras o librerÃ­as nuevas. La prueba queda separada en su propio subdirectorio. El log crece con cada sesiÃ³n: conserva el resultado, o trÃºncalo solo despuÃ©s de guardarlo.

## CÃ³mo observar los backends

La primera ejecuciÃ³n deja `SDL_AUDIODRIVER` sin alterar. En `F:\ports_scripts\hola-audio\hola-audio.log`, revisa:

- `SDL_GetCurrentAudioDriver=...`: backend efectivamente abierto por SDL (por ejemplo `alsa` o `pulseaudio`).
- `aplay -L`: nombres PCM que anuncia el sistema; sirve para documentar ALSA, no para atribuirlo a SDL si el backend abierto es PulseAudio.
- `PULSE_SERVER`, proceso `pulseaudio` y `LD_LIBRARY_PATH`: entorno presente al lanzar desde EmulationStation. El script conserva nombres de pista y rutas del usuario tal cual en el log.
- `Mix_Init ... MP3`, `Mix_OpenAudio`, `Mix_QuerySpec`, `Mix_LoadMUS`: etapas de decodificaciÃ³n y salida, separadas en el registro.

El campo `SDL_AUDIODRIVER` dice si habÃ­a override solicitado; solo `SDL_GetCurrentAudioDriver` dice cuÃ¡l quedÃ³ abierto. El log captura el entorno y enumera procesos, pero no observa un dispositivo ALSA abierto por otro proceso durante toda la reproducciÃ³n.

La ruta principal de botones es SDL GameController con la base de mapeos de EmuELEC. Si el mando no tiene un mapeo SDL reconocido, el fallback de joystick registra los Ã­ndices fÃ­sicos; en ese camino se supone A=0, B=1, Start=6. Ese mapeo raw **no estÃ¡ confirmado en hardware**: si los botones no responden, comparte el log antes de editar los Ã­ndices.

Si hay un error o estÃ¡tica, B/Start debe cerrar el test si la UI sigue respondiendo. Si la pantalla se congela, aparece ruido fuerte o no vuelve el menÃº, no insistas: apaga la consola si es posible y no repitas. El prototipo **no** toca mixer ni cambia el nivel; comprueba/baja previamente el volumen fÃ­sico.

## ReversiÃ³n y diagnÃ³stico a compartir

Para revertir, apaga la consola y elimina del `gamelist.xml` solo la entrada Hola Audio y la carpeta `F:\ports_scripts\hola-audio`; no cambies la configuraciÃ³n global de Ports. Comparte el tramo completo `===== Hola Audio start =====` / `===== Hola Audio end =====` de `F:\ports_scripts\hola-audio\hola-audio.log`, incluso si termina con cÃ³digo distinto de cero. El registro incluye el nombre y ruta de la pista seleccionada; revisa el archivo antes de compartirlo si quieres ocultar informaciÃ³n personal. Si el problema fue una salida de audio anormal, descrÃ­bela aparte; conserva el Ãºltimo log antes de repetir.

## LÃ­mite tÃ©cnico

El firmware contiene las bibliotecas SDL runtime, Python 3.11 y `evdev`, pero no se hallaron SDL headers, pygame ni compilador. Esta PoC hace un enlace dinÃ¡mico mediante `ctypes`; no demuestra que el sÃ­mbolo/ABI de SDL2_mixer, la biblioteca MP3 decodificadora, el driver de sonido o el mapeo de botones sean funcionales hasta ejecutarla en la consola. Si A/B/Start no generan los botones SDL esperados, el log mostrarÃ¡ `joystick_count`, nombres e Ã­ndices de botones recibidos; habrÃ¡ que ajustar mapeo con evidencia, no adivinar.


```

---
## Archivo: C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\reproductor-mp3\reproductor-v1-README.md
```
# Reproductor MP3 v2 para TEKKO ONE

## QuÃ© contiene

- `reproductor-v1.py`: reproductor SDL2/SDL2_mixer con playlist recursiva, navegaciÃ³n mejorada, volumen y modo shuffle.
- `reproductor-v1-launcher.sh`: activa temporalmente la ruta ALSA del test funcional a volumen inicial bajo y restaura controles al salir.
- La app permanece en la carpeta registrada por Ports; la v2 reemplaza solo estos archivos despuÃ©s de respaldarlos.
- `reproductor-v1-entry.xml`: fragmento `<game>` que se anexa a `ports_scripts/gamelist.xml`.

`Hola Audio` y sus archivos permanecen separados e intactos.

## Controles

- Cruceta arriba/abajo: Ã­ndices crudos 13/14 (`DPAD_UP`/`DPAD_DOWN`); se conserva el eje analÃ³gico vertical 1 como alternativa. Izquierda/derecha, Ã­ndices crudos 15/16, bajan/suben volumen.
- La primera pista seleccionada empieza automÃ¡ticamente al abrir la app; A (Ã­ndice 0) pausa o reanuda.
- L1/R1 (Ã­ndices crudos 4/5, confirmados por el log v1): pista anterior/siguiente.
- Cruceta izquierda/derecha en los Ã­ndices crudos 15/16 baja/sube `Master` en pasos de 5%, limitado a 5â€“80%. En cada cambio se lee de vuelta y el launcher restaura el volumen guardado al salir.
- X (Ã­ndice crudo 2) alterna reproducciÃ³n continua/aleatoria (*shuffle*); en shuffle, R1 y el avance automÃ¡tico eligen otra pista aleatoria. Los botones no reconocidos quedan registrados como `UNMAPPED` con su Ã­ndice.
- B Ã­ndice 1 o Start Ã­ndice 6: detener, cerrar SDL_mixer y volver a EmulationStation.
- Al terminar la pista, avanza a la siguiente automÃ¡ticamente.

La pantalla mantiene la selecciÃ³n centrada en la ventana desplazable, limpia sufijos repetitivos como `(MP3_128K)`, y muestra pista/total, estado, volumen y modo. El texto bitmap evita fuentes/dependencias adicionales. En cada sesiÃ³n los botones crudos desconocidos se registran como `UNMAPPED` con su Ã­ndice para poder ampliar el mapeo con evidencia.

## Estado ALSA / seguridad

La auditorÃ­a describe `/storage/.config/asound.conf` como configuraciÃ³n persistente `default` â†’ `hw:0,0`, `softvol` y `dmix`, pero **no documenta una polÃ­tica general de `alsactl` o `amixer` al iniciar emuladores**. La v2 usa una secuencia temporal solo para esta app.

El repositorio sÃ­ contiene `probar-audio-sdl.sh`, una receta local que activa `Master=10%`, `Speaker Function=spk` y las dos salidas de altavoz. No demuestra una polÃ­tica global de EmuELEC. La v2 la aplica temporalmente para la sesiÃ³n porque el usuario confirmÃ³ que el audio sonÃ³ en hardware. Lee y verifica la ruta, limita el volumen inicial a 10% y restaura al salir los valores previos de Master y salidas de altavoz (salvo caÃ­da brusca/pÃ©rdida de energÃ­a); nunca cambia la salida de audÃ­fonos. El control in-app toca solo `Master`, en incrementos acotados de 5â€“80%.

## Despliegue en microSD

La v2 usa la carpeta ya registrada `F:\ports_scripts\reproductor-v1\`: respalda y reemplaza sus dos archivos (`reproductor-v1.py` y `reproductor-v1-launcher.sh`); no cambia el `gamelist.xml`, `hola-audio`, `play.sh` ni `es_systems.cfg`.

Log: `F:\ports_scripts\reproductor-v1\reproductor-v1.log`.


```

---
## Archivo: C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\reproductor-mp3\reproductor-v1.py
```
#!/usr/bin/python3
"""Reproductor MP3 v2 TEKKO ONE: SDL2/SDL2_mixer via ctypes."""
from __future__ import annotations
import ctypes, glob, os, random, re, subprocess, sys, time, unicodedata
from pathlib import Path

SDL_INIT_TIMER=1; SDL_INIT_AUDIO=0x10; SDL_INIT_VIDEO=0x20; SDL_INIT_JOYSTICK=0x200; SDL_INIT_GAMECONTROLLER=0x2000; SDL_INIT_EVENTS=0x4000
SDL_WINDOW_FULLSCREEN_DESKTOP=0x1001; SDL_RENDERER_SOFTWARE=1; SDL_QUIT=0x100; SDL_KEYDOWN=0x300; SDL_CONTROLLERBUTTONDOWN=0x651
SDL_JOYAXISMOTION=0x600; SDL_JOYHATMOTION=0x602; SDL_JOYBUTTONDOWN=0x605
SDL_HAT_UP=1; SDL_HAT_RIGHT=2; SDL_HAT_DOWN=4; SDL_HAT_LEFT=8
MIX_INIT_MP3=8; AUDIO_S16SYS=0x8010
DPAD_BUTTONS={13:-1,14:1}
VOLUME_BUTTONS={15:-5,16:5}
RAW_ACTIONS={0:"A",1:"B",2:"X",3:"Y",4:"L1",5:"R1",6:"START",13:"DPAD_UP",14:"DPAD_DOWN",15:"VOLUME_DOWN",16:"VOLUME_UP"}

class SDLVersion(ctypes.Structure):
    _fields_=[("major",ctypes.c_uint8),("minor",ctypes.c_uint8),("patch",ctypes.c_uint8)]
class SDLRect(ctypes.Structure):
    _fields_=[("x",ctypes.c_int),("y",ctypes.c_int),("w",ctypes.c_int),("h",ctypes.c_int)]
class ControllerButton(ctypes.Structure):
    _fields_=[("type",ctypes.c_uint32),("timestamp",ctypes.c_uint32),("which",ctypes.c_int32),("button",ctypes.c_uint8),("state",ctypes.c_uint8),("padding1",ctypes.c_uint8),("padding2",ctypes.c_uint8)]
class JoyButton(ctypes.Structure):
    _fields_=[("type",ctypes.c_uint32),("timestamp",ctypes.c_uint32),("which",ctypes.c_int32),("button",ctypes.c_uint8),("state",ctypes.c_uint8),("padding1",ctypes.c_uint8),("padding2",ctypes.c_uint8)]
class JoyHat(ctypes.Structure):
    _fields_=[("type",ctypes.c_uint32),("timestamp",ctypes.c_uint32),("which",ctypes.c_int32),("hat",ctypes.c_uint8),("value",ctypes.c_uint8),("padding1",ctypes.c_uint8),("padding2",ctypes.c_uint8)]
class JoyAxis(ctypes.Structure):
    _fields_=[("type",ctypes.c_uint32),("timestamp",ctypes.c_uint32),("which",ctypes.c_int32),("axis",ctypes.c_uint8),("padding1",ctypes.c_uint8),("padding2",ctypes.c_uint8),("padding3",ctypes.c_uint8),("value",ctypes.c_int16)]
class SDLEvent(ctypes.Union):
    _fields_=[("type",ctypes.c_uint32),("cbutton",ControllerButton),("jbutton",JoyButton),("jhat",JoyHat),("jaxis",JoyAxis),("padding",ctypes.c_uint8*56)]

GLYPHS={"A":(14,17,17,31,17,17,17),"B":(30,17,17,30,17,17,30),"C":(14,17,16,16,16,17,14),"D":(30,17,17,17,17,17,30),"E":(31,16,16,30,16,16,31),"F":(31,16,16,30,16,16,16),"G":(14,17,16,23,17,17,15),"H":(17,17,17,31,17,17,17),"I":(14,4,4,4,4,4,14),"J":(7,2,2,2,18,18,12),"K":(17,18,20,24,20,18,17),"L":(16,16,16,16,16,16,31),"M":(17,27,21,21,17,17,17),"N":(17,25,25,21,19,19,17),"O":(14,17,17,17,17,17,14),"P":(30,17,17,30,16,16,16),"Q":(14,17,17,17,21,18,13),"R":(30,17,17,30,20,18,17),"S":(15,16,16,14,1,1,30),"T":(31,4,4,4,4,4,4),"U":(17,17,17,17,17,17,14),"V":(17,17,17,17,17,10,4),"W":(17,17,17,21,21,21,10),"X":(17,17,10,4,10,17,17),"Y":(17,17,10,4,4,4,4),"Z":(31,1,2,4,8,16,31),"0":(14,17,19,21,25,17,14),"1":(4,12,4,4,4,4,14),"2":(14,17,1,2,4,8,31),"3":(30,1,1,14,1,1,30),"4":(2,6,10,18,31,2,2),"5":(31,16,16,30,1,1,30),"6":(14,16,16,30,17,17,14),"7":(31,1,2,4,8,8,8),"8":(14,17,17,14,17,17,14),"9":(14,17,17,15,1,1,14)," ":(0,0,0,0,0,0,0),".":(0,0,0,0,0,12,12),",":(0,0,0,0,4,4,8),"-":(0,0,0,31,0,0,0),"_":(0,0,0,0,0,0,31),":":(0,12,12,0,12,12,0),"/":(1,2,2,4,8,8,16),"(":(2,4,8,8,8,4,2),")":(8,4,2,2,2,4,8),"?":(14,17,1,2,4,0,4),"'":(4,4,2,0,0,0,0)}

def log(message): print(f"[reproductor-v1] {message}",file=sys.stderr,flush=True)
def clean_title(text):
    text=Path(text).stem
    text=re.sub(r"\s*\(MP3[_ -]?\d{2,3}K\)","",text,flags=re.IGNORECASE)
    text=re.sub(r"\s*\[(?:MP3[_ -]?)?\d{2,3}K\]","",text,flags=re.IGNORECASE)
    text=re.sub(r"\s*\(OFFICIAL (?:AUDIO|VIDEO)\)","",text,flags=re.IGNORECASE)
    text=re.sub(r"\s+"," ",text).strip(" -_")
    return text or "SIN NOMBRE"
def display(text):
    text=unicodedata.normalize("NFKD",text).encode("ascii","ignore").decode("ascii").upper()
    return "".join(c if c in GLYPHS else "?" for c in text) or "(SIN NOMBRE)"
def read_master_percent():
    try:
        result=subprocess.run(["amixer","-c","0","sget","Master"],capture_output=True,text=True,timeout=2,check=True)
        match=re.search(r"\[(\d{1,3})%\]",result.stdout)
        return int(match.group(1)) if match else None
    except (OSError,subprocess.SubprocessError,ValueError): return None
def set_master_percent(value):
    value=max(5,min(80,(int(value)//5)*5))
    try:
        subprocess.run(["amixer","-c","0","sset","Master",f"{value}%"],capture_output=True,text=True,timeout=2,check=True)
        actual=read_master_percent()
        if actual is None: log(f"ERROR volume readback unavailable after set {value}%"); return None
        log(f"volume set requested={value}% readback={actual}%")
        return actual
    except (OSError,subprocess.SubprocessError) as exc:
        log(f"ERROR changing volume to {value}%: {exc}"); return None
def snapshot_volume():
    try:
        result=subprocess.run(["amixer","-c","0","sget","Master"],capture_output=True,text=True,timeout=2,check=True)
        match=re.search(r"\[(\d{1,3})%\]",result.stdout)
        return int(match.group(1)) if match else None
    except (OSError,subprocess.SubprocessError,ValueError): return None
def restore_volume(value):
    if value is None: log("WARN no saved Master percentage; skip restore"); return
    try:
        subprocess.run(["amixer","-c","0","sset","Master",f"{value}%"],capture_output=True,text=True,timeout=2,check=True)
        actual=snapshot_volume(); log(f"Master restore requested={value}% readback={actual}%")
        if actual!=value: log("ERROR Master restore readback differs")
    except (OSError,subprocess.SubprocessError) as exc: log(f"ERROR restoring Master: {exc}")
def error(sdl):
    raw=sdl.SDL_GetError(); return raw.decode("utf-8","replace") if raw else "sin error SDL"
def load_library(label,names,patterns):
    paths=[]
    for base in ("/usr/lib","/lib","/usr/lib/arm-linux-gnueabihf","/lib/arm-linux-gnueabihf"):
        for name in names:
            p=os.path.join(base,name)
            if os.path.exists(p) and p not in paths: paths.append(p)
    for pattern in patterns:
        for p in sorted(glob.glob(pattern)):
            if p not in paths: paths.append(p)
    failures=[]
    for p in paths:
        try: return ctypes.CDLL(p),p
        except OSError as exc: failures.append(f"{p}: {exc}")
    raise RuntimeError(f"No se pudo cargar {label}: {failures or paths}")
def bind_sdl(s):
    s.SDL_Init.argtypes=[ctypes.c_uint32]; s.SDL_Init.restype=ctypes.c_int; s.SDL_GetError.restype=ctypes.c_char_p
    s.SDL_ClearError.argtypes=[]; s.SDL_GetCurrentVideoDriver.restype=ctypes.c_char_p; s.SDL_GetCurrentAudioDriver.restype=ctypes.c_char_p
    s.SDL_GetVersion.argtypes=[ctypes.POINTER(SDLVersion)]; s.SDL_CreateWindow.argtypes=[ctypes.c_char_p,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_uint32]; s.SDL_CreateWindow.restype=ctypes.c_void_p
    s.SDL_DestroyWindow.argtypes=[ctypes.c_void_p]; s.SDL_CreateRenderer.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_uint32]; s.SDL_CreateRenderer.restype=ctypes.c_void_p; s.SDL_DestroyRenderer.argtypes=[ctypes.c_void_p]
    s.SDL_GetRendererOutputSize.argtypes=[ctypes.c_void_p,ctypes.POINTER(ctypes.c_int),ctypes.POINTER(ctypes.c_int)]; s.SDL_SetRenderDrawColor.argtypes=[ctypes.c_void_p,ctypes.c_uint8,ctypes.c_uint8,ctypes.c_uint8,ctypes.c_uint8]
    s.SDL_RenderClear.argtypes=[ctypes.c_void_p]; s.SDL_RenderFillRect.argtypes=[ctypes.c_void_p,ctypes.POINTER(SDLRect)]; s.SDL_RenderPresent.argtypes=[ctypes.c_void_p]
    s.SDL_PollEvent.argtypes=[ctypes.POINTER(SDLEvent)]; s.SDL_PollEvent.restype=ctypes.c_int; s.SDL_FlushEvents.argtypes=[ctypes.c_uint32,ctypes.c_uint32]; s.SDL_Delay.argtypes=[ctypes.c_uint32]
    s.SDL_NumJoysticks.restype=ctypes.c_int; s.SDL_IsGameController.argtypes=[ctypes.c_int]; s.SDL_IsGameController.restype=ctypes.c_int; s.SDL_JoystickNameForIndex.argtypes=[ctypes.c_int]; s.SDL_JoystickNameForIndex.restype=ctypes.c_char_p
    s.SDL_JoystickOpen.argtypes=[ctypes.c_int]; s.SDL_JoystickOpen.restype=ctypes.c_void_p; s.SDL_JoystickClose.argtypes=[ctypes.c_void_p]
    s.SDL_JoystickNumButtons.argtypes=[ctypes.c_void_p]; s.SDL_JoystickNumButtons.restype=ctypes.c_int; s.SDL_JoystickNumAxes.argtypes=[ctypes.c_void_p]; s.SDL_JoystickNumAxes.restype=ctypes.c_int; s.SDL_JoystickNumHats.argtypes=[ctypes.c_void_p]; s.SDL_JoystickNumHats.restype=ctypes.c_int
    s.SDL_JoystickUpdate.argtypes=[]; s.SDL_JoystickGetButton.argtypes=[ctypes.c_void_p,ctypes.c_int]; s.SDL_JoystickGetButton.restype=ctypes.c_uint8; s.SDL_JoystickGetAxis.argtypes=[ctypes.c_void_p,ctypes.c_int]; s.SDL_JoystickGetAxis.restype=ctypes.c_int16; s.SDL_JoystickGetHat.argtypes=[ctypes.c_void_p,ctypes.c_int]; s.SDL_JoystickGetHat.restype=ctypes.c_uint8; s.SDL_Quit.argtypes=[]
def bind_mixer(m):
    m.Mix_Init.argtypes=[ctypes.c_int]; m.Mix_Init.restype=ctypes.c_int; m.Mix_Quit.argtypes=[]; m.Mix_OpenAudio.argtypes=[ctypes.c_int,ctypes.c_uint16,ctypes.c_int,ctypes.c_int]; m.Mix_OpenAudio.restype=ctypes.c_int
    m.Mix_LoadMUS.argtypes=[ctypes.c_char_p]; m.Mix_LoadMUS.restype=ctypes.c_void_p; m.Mix_PlayMusic.argtypes=[ctypes.c_void_p,ctypes.c_int]; m.Mix_PlayMusic.restype=ctypes.c_int
    m.Mix_PlayingMusic.restype=ctypes.c_int; m.Mix_PausedMusic.restype=ctypes.c_int; m.Mix_PauseMusic.argtypes=[]; m.Mix_ResumeMusic.argtypes=[]; m.Mix_HaltMusic.argtypes=[]; m.Mix_FreeMusic.argtypes=[ctypes.c_void_p]; m.Mix_CloseAudio.argtypes=[]; m.Mix_VolumeMusic.argtypes=[ctypes.c_int]; m.Mix_VolumeMusic.restype=ctypes.c_int; m.Mix_Linked_Version.restype=ctypes.POINTER(SDLVersion)
def tracks_in(root):
    files=sorted((p for p in root.rglob("*") if p.is_file() and p.suffix.lower()==".mp3"),key=lambda p:str(p.relative_to(root)).casefold())
    tracks=[]
    for path in files:
        if path.stat().st_size==0: log(f"WARN skipping empty MP3 file: {path}")
        else: tracks.append(path)
    return tracks
def draw_text(s,r,text,x,y,scale,right):
    for char in text:
        for row,bits in enumerate(GLYPHS.get(char,GLYPHS["?"])):
            for col in range(5):
                if bits & (1 << (4-col)):
                    px=x+col*scale
                    if px+scale>0 and px<right: s.SDL_RenderFillRect(r,ctypes.byref(SDLRect(px,y+row*scale,scale,scale)))
        x+=6*scale
def fit(s,r,text,x,y,maxw,maxh,right):
    if maxw<6 or maxh<7: return
    scale=max(1,min(4,maxw//max(6,len(text)*6),maxh//7)); text=text[:max(1,maxw//(6*scale))]; draw_text(s,r,text,x,y,scale,right)
def render(s,r,tracks,selected,current,state,width,height,scroll,volume,shuffle):
    width=width or 640; height=height or 480
    s.SDL_SetRenderDrawColor(r,14,20,29,255); s.SDL_RenderClear(r)
    s.SDL_SetRenderDrawColor(r,84,190,164,255); draw_text(s,r,"MUSICA / MP3",24,17,3,width)
    s.SDL_SetRenderDrawColor(r,228,235,240,255); title=display(clean_title(tracks[current].name)) if current is not None else "SELECCIONA UNA PISTA"; fit(s,r,title,24,51,width-48,30,width)
    s.SDL_SetRenderDrawColor(r,145,166,181,255); draw_text(s,r,f"{current+1 if current is not None else 0} / {len(tracks)}",24,83,2,width)
    status=f"{state}  VOL {volume if volume is not None else '--'}%  {'SHUFFLE' if shuffle else 'CONTINUO'}"; draw_text(s,r,status,max(24,width-len(status)*12-24),83,2,width)
    top,row,bottom=112,25,height-37; visible=max(1,(bottom-top)//row); first=max(0,min(max(0,selected-visible//2),max(0,len(tracks)-visible)))
    for line,index in enumerate(range(first,min(len(tracks),first+visible))):
        y=top+line*row
        if index==selected: s.SDL_SetRenderDrawColor(r,49,75,93,255); s.SDL_RenderFillRect(r,ctypes.byref(SDLRect(16,y-3,width-32,row)))
        if index==current: s.SDL_SetRenderDrawColor(r,96,222,162,255)
        else: s.SDL_SetRenderDrawColor(r,225,231,236,255)
        fit(s,r,("> " if index==current else "  ")+display(clean_title(tracks[index].name)),27,y,width-52,row-4,width-20)
    s.SDL_SetRenderDrawColor(r,174,188,198,255); fit(s,r,"DPAD/EJE LISTA  IZQ/DER VOLUMEN  A PAUSA  L/R PISTA  X SHUFFLE  B SALIR",14,height-24,width-28,18,width-8); s.SDL_RenderPresent(r)

def run(root):
    s,sp=load_library("SDL2",("libSDL2-2.0.so","libSDL2.so"),("/usr/lib/libSDL2*.so*","/lib/libSDL2*.so*")); m,mp=load_library("SDL2_mixer",("libSDL2_mixer-2.0.so","libSDL2_mixer.so"),("/usr/lib/libSDL2_mixer*.so*","/usr/lib/*/libSDL2_mixer*.so*","/lib/libSDL2_mixer*.so*"))
    log(f"SDL2={sp} SDL2_mixer={mp}"); bind_sdl(s); bind_mixer(m)
    playlist=tracks_in(root)
    if not playlist: raise RuntimeError(f"No hay MP3 bajo {root}")
    log(f"playlist root={root} total={len(playlist)}")
    for i,p in enumerate(playlist): log(f"playlist[{i}]={p}")
    flags=SDL_INIT_TIMER|SDL_INIT_AUDIO|SDL_INIT_VIDEO|SDL_INIT_JOYSTICK|SDL_INIT_GAMECONTROLLER|SDL_INIT_EVENTS
    if s.SDL_Init(flags)!=0: raise RuntimeError(f"SDL_Init: {error(s)}")
    window=renderer=joystick=music=None; mixer_open=mixer_init=False; exit_reason="normal"; initial_master=None
    try:
        version=SDLVersion(); s.SDL_GetVersion(ctypes.byref(version)); log(f"SDL version={version.major}.{version.minor}.{version.patch}")
        for i in range(s.SDL_NumJoysticks()):
            n=s.SDL_JoystickNameForIndex(i); name=n.decode("utf-8","replace") if n else "?"; log(f"joystick[{i}]={name!r} game_controller={bool(s.SDL_IsGameController(i))}")
            if joystick is None: joystick=s.SDL_JoystickOpen(i)
        if not joystick: log("WARN raw joystick unavailable")
        codecs=m.Mix_Init(MIX_INIT_MP3); mixer_init=True; log(f"Mix_Init=0x{codecs:x}")
        if (codecs & MIX_INIT_MP3)==0: raise RuntimeError(f"MP3 decoder missing: {error(s)}")
        if m.Mix_OpenAudio(44100,AUDIO_S16SYS,2,4096)!=0: raise RuntimeError(f"Mix_OpenAudio: {error(s)}")
        mixer_open=True; drv=s.SDL_GetCurrentAudioDriver(); log(f"audio_driver={drv.decode() if drv else 'none'}")
        old_volume=m.Mix_VolumeMusic(128); log(f"Mix_VolumeMusic=128 previous={old_volume}")
        window=s.SDL_CreateWindow(b"Reproductor MP3 TEKKO",0x1FFF0000,0x1FFF0000,640,480,SDL_WINDOW_FULLSCREEN_DESKTOP)
        if not window: raise RuntimeError(f"SDL_CreateWindow: {error(s)}")
        renderer=s.SDL_CreateRenderer(window,-1,SDL_RENDERER_SOFTWARE)
        if not renderer: raise RuntimeError(f"SDL_CreateRenderer: {error(s)}")
        w,h=ctypes.c_int(),ctypes.c_int(); s.SDL_GetRendererOutputSize(renderer,ctypes.byref(w),ctypes.byref(h)); vd=s.SDL_GetCurrentVideoDriver(); log(f"window={w.value}x{h.value} video={vd.decode() if vd else 'none'}")
        s.SDL_Delay(350); s.SDL_FlushEvents(SDL_QUIT,SDL_CONTROLLERBUTTONDOWN)
        selected=0; current=None; music=None; state="STOP"; track_started=0.0; shuffle=False
        initial_master=snapshot_volume(); volume=initial_master
        log(f"initial Master volume={volume}% saved_for_restore={initial_master}%" if volume is not None else "WARN Master volume unavailable")
        bcount=s.SDL_JoystickNumButtons(joystick) if joystick else 0; acount=s.SDL_JoystickNumAxes(joystick) if joystick else 0; hcount=s.SDL_JoystickNumHats(joystick) if joystick else 0
        log(f"raw counts buttons={bcount} axes={acount} hats={hcount}"); oldb={}; oldh={}; olda={}; last_dpad_nav=0.0; last_axis_nav=0.0
        if joystick:
            s.SDL_JoystickUpdate(); oldb={i:int(s.SDL_JoystickGetButton(joystick,i)) for i in range(bcount)}; oldh={i:int(s.SDL_JoystickGetHat(joystick,i)) for i in range(hcount)}
            for i in range(acount):
                v=int(s.SDL_JoystickGetAxis(joystick,i)); olda[i]=-1 if v < -16000 else 1 if v > 16000 else 0
                if olda[i]: log(f"initial axis index={i} value={v}")
            for i,v in oldh.items():
                if v: log(f"initial hat index={i} value=0x{v:02x}")
        def play(index):
            nonlocal music,current,selected,state,track_started
            index%=len(playlist); selected=index
            if music: m.Mix_HaltMusic(); m.Mix_FreeMusic(music); music=None
            s.SDL_ClearError(); music=m.Mix_LoadMUS(os.fsencode(str(playlist[index]))); ptr=ctypes.cast(music,ctypes.c_void_p).value if music else 0; log(f"Mix_LoadMUS index={index} ptr={ptr or 0} error=[{error(s)}]")
            if not music: current=None; state="ERROR"; return False
            s.SDL_ClearError(); rc=m.Mix_PlayMusic(music,0); log(f"Mix_PlayMusic index={index} rc={rc} error=[{error(s)}]")
            if rc!=0: current=None; state="ERROR"; return False
            current=index; state="PLAY"; track_started=time.monotonic(); log(f"playing index={index} path={playlist[index]}"); return True
        def skip(direction):
            base=current if current is not None else selected
            if shuffle and direction>=0 and len(playlist)>1:
                candidates=[i for i in range(len(playlist)) if i!=base]; random.shuffle(candidates)
            else:
                step=1 if direction>=0 else -1
                candidates=[(base+step*offset)%len(playlist) for offset in range(1,len(playlist)+1)]
            for candidate in candidates:
                if play(candidate): return
            log("ERROR all candidate tracks failed")
        def toggle():
            nonlocal state
            if current is None or selected!=current: play(selected)
            elif m.Mix_PausedMusic(): m.Mix_ResumeMusic(); state="PLAY"; log("A resume")
            else: m.Mix_PauseMusic(); state="PAUSE"; log("A pause")
        def set_volume(delta):
            nonlocal volume
            if volume is None: volume=read_master_percent()
            if volume is None: log("ERROR cannot read Master; volume unchanged"); return
            if volume<5 or volume>80:
                volume=max(5,min(80,(volume//5)*5))
                actual=set_master_percent(volume)
                if actual is None: return
                volume=actual
            new_value=max(5,min(80,volume+delta))
            if new_value==volume: log(f"volume limit reached={volume}%"); return
            actual=set_master_percent(new_value)
            if actual is not None: volume=actual
        def button_action(i):
            nonlocal done,exit_reason,shuffle
            action=RAW_ACTIONS.get(i)
            log(f"raw button index={i} action={action or 'UNMAPPED'}")
            if i==0: toggle()
            elif i in (1,6): exit_reason="raw_stop"; done=True
            elif i==2: shuffle=not shuffle; log(f"shuffle={'ON' if shuffle else 'OFF'}")
            elif i==3: log("Y button reserved")
            elif i==4: skip(-1)
            elif i==5: skip(1)
            elif i in DPAD_BUTTONS: navigate(DPAD_BUTTONS[i],"dpad_button")
            elif i in VOLUME_BUTTONS: set_volume(VOLUME_BUTTONS[i])
        def controller_action(button):
            nonlocal done,exit_reason,shuffle
            log(f"controller button index={button}")
            if button==0: toggle()
            elif button in (1,6): exit_reason="controller_stop"; done=True
            elif button in (9,10): skip(-1 if button==9 else 1)
            elif button==2: shuffle=not shuffle; log(f"shuffle={'ON' if shuffle else 'OFF'}")
            elif button==11: navigate(-1,"controller_dpad_up")
            elif button==12: navigate(1,"controller_dpad_down")
            elif button==13: set_volume(-5)
            elif button==14: set_volume(5)
            else: log(f"controller button index={button} action=UNMAPPED")
        def hat_action(value):
            if value&SDL_HAT_UP: navigate(-1,"hat_up")
            elif value&SDL_HAT_DOWN: navigate(1,"hat_down")
            if value&SDL_HAT_LEFT: set_volume(-5)
            elif value&SDL_HAT_RIGHT: set_volume(5)
        def navigate(delta,source):
            nonlocal selected,last_dpad_nav,last_axis_nav
            now=time.monotonic()
            if source.startswith("axis"):
                if now-last_axis_nav<0.18: return
                last_axis_nav=now
            elif source.startswith("controller"):
                pass
            else:
                if now-last_dpad_nav<0.18: return
                last_dpad_nav=now
            selected=(selected+delta)%len(playlist)
            log(f"navigate source={source} selected={selected}")
        # Start the first selection immediately: audio doesn't depend on mapping.
        play(selected)
        event=SDLEvent(); last_poll=last_draw=0.0; done=False
        log("ready v2: raw button 13=up 14=down 15=volume-down 16=volume-up; X shuffle; B/Start exit")
        while not done:
            while s.SDL_PollEvent(ctypes.byref(event)):
                if event.type==SDL_QUIT: done=True; break
                if event.type==SDL_KEYDOWN: log("keyboard event ignored; B/Start exits")
                elif event.type==SDL_JOYBUTTONDOWN: log(f"event button index={event.jbutton.button}; raw polling handles action")
                elif event.type==SDL_CONTROLLERBUTTONDOWN:
                    controller_action(int(event.cbutton.button))
                    if done: break
                elif event.type==SDL_JOYHATMOTION:
                    log(f"event hat index={event.jhat.hat} value=0x{event.jhat.value:02x}")
                    hat_action(int(event.jhat.value))
                elif event.type==SDL_JOYAXISMOTION: log(f"event axis index={event.jaxis.axis} value={event.jaxis.value}")
            now=time.monotonic()
            if joystick and now-last_poll>=0.035:
                s.SDL_JoystickUpdate()
                for i in range(hcount):
                    v=int(s.SDL_JoystickGetHat(joystick,i)); old=oldh.get(i,0)
                    if v!=old:
                        log(f"raw hat index={i} value=0x{v:02x}")
                        hat_action(v & ~old)
                        oldh[i]=v
                for i in range(acount):
                    v=int(s.SDL_JoystickGetAxis(joystick,i)); direction=-1 if v < -16000 else 1 if v > 16000 else 0; old=olda.get(i,0)
                    if direction!=old:
                        log(f"raw axis index={i} value={v} direction={direction}")
                        if direction and direction!=old and i==1:
                            if direction==-1: navigate(-1,"axis_1_up")
                            else: navigate(1,"axis_1_down")
                        olda[i]=direction
                for i in range(bcount):
                    down=int(s.SDL_JoystickGetButton(joystick,i)); old=oldb.get(i,0)
                    if down and not old: button_action(i)
                    oldb[i]=down
                    if done: break
                last_poll=now
            if current is not None and state=="PLAY" and now-track_started>0.5 and not m.Mix_PlayingMusic(): log(f"track finished index={current}; auto-next"); skip(1)
            if now-last_draw>=0.1:
                scroll=max(0,selected-6); render(s,renderer,playlist,selected,current,state,w.value or 640,h.value or 480,scroll,volume,shuffle); last_draw=now
            if not done: s.SDL_Delay(10)
    finally:
        if mixer_open: m.Mix_HaltMusic()
        if music: m.Mix_FreeMusic(music)
        if mixer_open: m.Mix_CloseAudio()
        restore_volume(initial_master)
        if mixer_init: m.Mix_Quit()
        if joystick: s.SDL_JoystickClose(joystick)
        if renderer: s.SDL_DestroyRenderer(renderer)
        if window: s.SDL_DestroyWindow(window)
        s.SDL_Quit(); log(f"cleanup reason={exit_reason}")
    return 0

def main():
    root=Path(sys.argv[1]) if len(sys.argv)>1 else Path("/storage/roms/music")
    if len(sys.argv)>2 or not root.is_dir():
        print("Uso: reproductor-v1.py [/storage/roms/music]",file=sys.stderr); return 2
    try: return run(root)
    except Exception as exc: log(f"FATAL {type(exc).__name__}: {exc}"); return 1
if __name__=="__main__": raise SystemExit(main())


```

---
## Archivo: C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\reproductor-mp3\reproductor-v2-README.md
```
# Reproductor MP3 v2 para TEKKO ONE

Esta versiÃ³n se instala junto a `reproductor-v1`: no reemplaza el punto de control v1. Utiliza la reproducciÃ³n SDL2/SDL2_mixer probada en hardware.

## Controles

- Cruceta raw: 13 arriba, 14 abajo, 15 izquierda, 16 derecha. El eje analÃ³gico 1 queda como respaldo vertical. En la primera prueba, cada pulsaciÃ³n raw 13â€“16 se registra como `DPAD_CONFIRM` para comprobar el mapeo real.
- Izquierda sube `Master` +5%; derecha lo baja âˆ’5%. LÃ­mites 5â€“80%, con lectura de vuelta.
- X (raw 2) o Y (raw 3) alterna `SEQ`/`SHUFFLE`; el modo actual avanza automÃ¡ticamente al terminar cada pista.
- A pausa/reanuda; L1/R1 cambia pista; B o Start sale.
- La pantalla 640Ã—480 muestra pista actual/total, estado, Master y modo; lista centrada de hasta 12 canciones visibles y tÃ­tulos sin sufijos de calidad comunes.

## Audio y restauraciÃ³n

El launcher aplica solo durante esta sesiÃ³n la ruta de altavoces SDL ya probada: captura Master, `Speaker Function`, salidas de altavoz, verifica lecturas, limita el volumen de inicio a 10% y restaura los valores capturados al salir (incluidos cierres normales/seÃ±ales; un corte de energÃ­a no permite ejecutar restauraciÃ³n). La v2 modifica solo Master durante la reproducciÃ³n y restaura el resto de controles de ALSA mediante el launcher. Comprobar tras salir que el menÃº vuelve a reproducir audio.

## InstalaciÃ³n

Archivos aislados bajo `ports_scripts/reproductor-v2/`; el fragmento XML se agrega a la lista Ports existente. `reproductor-v1`, Hola Audio y las demÃ¡s entradas no se sustituyen.


```

---
## Archivo: C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\reproductor-mp3\reproductor-v2.py
```
#!/usr/bin/env python3
# Reproductor MP3 v2 TEKKO ONE: SDL2/SDL2_mixer via ctypes.
from __future__ import annotations
import ctypes, glob, os, random, re, subprocess, sys, time, unicodedata
from pathlib import Path

SDL_INIT_TIMER=1; SDL_INIT_AUDIO=0x10; SDL_INIT_VIDEO=0x20; SDL_INIT_JOYSTICK=0x200; SDL_INIT_GAMECONTROLLER=0x2000; SDL_INIT_EVENTS=0x4000
SDL_WINDOW_FULLSCREEN_DESKTOP=0x1001; SDL_RENDERER_SOFTWARE=1; SDL_QUIT=0x100; SDL_KEYDOWN=0x300; SDL_CONTROLLERBUTTONDOWN=0x651
SDL_JOYAXISMOTION=0x600; SDL_JOYHATMOTION=0x602; SDL_JOYBUTTONDOWN=0x605
SDL_HAT_UP=1; SDL_HAT_RIGHT=2; SDL_HAT_DOWN=4; SDL_HAT_LEFT=8
MIX_INIT_MP3=8; AUDIO_S16SYS=0x8010
DPAD_BUTTONS={13:-1,14:1}
VOLUME_BUTTONS={15:5,16:-5}
RAW_ACTIONS={0:"A",1:"B",2:"X",3:"Y",4:"L1",5:"R1",6:"START",13:"DPAD_UP",14:"DPAD_DOWN",15:"DPAD_LEFT",16:"DPAD_RIGHT"}

class SDLVersion(ctypes.Structure): _fields_=[("major",ctypes.c_uint8),("minor",ctypes.c_uint8),("patch",ctypes.c_uint8)]
class SDLRect(ctypes.Structure): _fields_=[("x",ctypes.c_int),("y",ctypes.c_int),("w",ctypes.c_int),("h",ctypes.c_int)]
class ControllerButton(ctypes.Structure): _fields_=[("type",ctypes.c_uint32),("timestamp",ctypes.c_uint32),("which",ctypes.c_int32),("button",ctypes.c_uint8),("state",ctypes.c_uint8),("padding1",ctypes.c_uint8),("padding2",ctypes.c_uint8)]
class JoyButton(ctypes.Structure): _fields_=[("type",ctypes.c_uint32),("timestamp",ctypes.c_uint32),("which",ctypes.c_int32),("button",ctypes.c_uint8),("state",ctypes.c_uint8),("padding1",ctypes.c_uint8),("padding2",ctypes.c_uint8)]
class JoyHat(ctypes.Structure): _fields_=[("type",ctypes.c_uint32),("timestamp",ctypes.c_uint32),("which",ctypes.c_int32),("hat",ctypes.c_uint8),("value",ctypes.c_uint8),("padding1",ctypes.c_uint8),("padding2",ctypes.c_uint8)]
class JoyAxis(ctypes.Structure): _fields_=[("type",ctypes.c_uint32),("timestamp",ctypes.c_uint32),("which",ctypes.c_uint8),("axis",ctypes.c_uint8),("padding1",ctypes.c_uint8),("padding2",ctypes.c_uint8),("padding3",ctypes.c_uint8),("value",ctypes.c_int16)]
class SDLEvent(ctypes.Union): _fields_=[("type",ctypes.c_uint32),("cbutton",ControllerButton),("jbutton",JoyButton),("jhat",JoyHat),("jaxis",JoyAxis),("padding",ctypes.c_uint8*56)]

GLYPHS={"A":(14,17,17,31,17,17,17),"B":(30,17,17,30,17,17,30),"C":(14,17,16,16,16,17,14),"D":(30,17,17,17,17,17,30),"E":(31,16,16,30,16,16,31),"F":(31,16,16,30,16,16,16),"G":(14,17,16,23,17,17,15),"H":(17,17,17,31,17,17,17),"I":(14,4,4,4,4,4,14),"J":(7,2,2,2,18,18,12),"K":(17,18,20,24,20,18,17),"L":(16,16,16,16,16,16,31),"M":(17,27,21,21,17,17,17),"N":(17,25,25,21,19,19,17),"O":(14,17,17,17,17,17,14),"P":(30,17,17,30,16,16,16),"Q":(14,17,17,17,21,18,13),"R":(30,17,17,30,20,18,17),"S":(15,16,16,14,1,1,30),"T":(31,4,4,4,4,4,4),"U":(17,17,17,17,17,17,14),"V":(17,17,17,17,17,10,4),"W":(17,27,21,21,21,21,10),"X":(17,17,10,4,10,17,17),"Y":(17,17,10,4,4,4,4),"Z":(31,1,2,4,8,16,31),"0":(14,17,19,21,25,17,14),"1":(4,12,4,4,4,4,14),"2":(14,17,1,2,4,8,31),"3":(30,1,1,14,1,1,30),"4":(2,6,10,18,31,2,2),"5":(31,16,16,30,1,1,30),"6":(14,16,16,30,17,17,14),"7":(31,1,2,4,8,8,8),"8":(14,17,17,14,17,17,14),"9":(14,17,17,15,1,1,14)," ":(0,0,0,0,0,0,0),".":(0,0,0,0,0,12,12),",":(0,0,0,0,4,4,8),"-":(0,0,0,31,0,0,0),"_":(0,0,0,0,0,0,31),":":(0,12,12,0,12,12,0),"/":(1,2,2,4,8,8,16),"(":(2,4,8,8,8,4,2),")":(8,4,2,2,2,4,8),"?":(14,17,1,2,4,0,4),"'":(4,4,2,0,0,0,0)}
def log(message): print(f"[reproductor-v2] {message}",file=sys.stderr,flush=True)
def clean_title(text):
    text=Path(text).stem
    text=re.sub(r"\s*\(MP3[_ -]?\d{2,3}K\)","",text,flags=re.IGNORECASE);text=re.sub(r"\s*\[(?:MP3[_ -]?)?\d{2,3}K\]","",text,flags=re.IGNORECASE);text=re.sub(r"\s*\(OFFICIAL (?:AUDIO|VIDEO)\)","",text,flags=re.IGNORECASE)
    return re.sub(r"\s+"," ",text).strip(" -_") or "SIN NOMBRE"
def display(text):
    text=unicodedata.normalize("NFKD",text).encode("ascii","ignore").decode("ascii").upper();return "".join(c if c in GLYPHS else "?" for c in text) or "(SIN NOMBRE)"
def read_master_percent():
    try:
        r=subprocess.run(["amixer","-c","0","sget","Master"],capture_output=True,text=True,timeout=2,check=True);m=re.search(r"\[(\d{1,3})%\]",r.stdout);return int(m.group(1)) if m else None
    except (OSError,subprocess.SubprocessError,ValueError):return None
def set_master_percent(value):
    value=max(5,min(80,(int(value)//5)*5))
    try:
        subprocess.run(["amixer","-c","0","sset","Master",f"{value}%"],capture_output=True,text=True,timeout=2,check=True);actual=read_master_percent()
        if actual is None:log(f"ERROR volume readback unavailable after set {value}%");return None
        log(f"volume set requested={value}% readback={actual}%");return actual
    except (OSError,subprocess.SubprocessError) as exc:log(f"ERROR changing volume to {value}%: {exc}");return None
def snapshot_volume():return read_master_percent()
def restore_volume(value):
    if value is None:log("WARN no saved Master percentage; skip restore");return
    try:
        subprocess.run(["amixer","-c","0","sset","Master",f"{value}%"],capture_output=True,text=True,timeout=2,check=True);actual=snapshot_volume();log(f"Master restore requested={value}% readback={actual}%")
        if actual!=value:log("ERROR Master restore readback differs")
    except (OSError,subprocess.SubprocessError) as exc:log(f"ERROR restoring Master: {exc}")
def error(sdl):
    raw=sdl.SDL_GetError();return raw.decode("utf-8","replace") if raw else "sin error SDL"
def load_library(label,names,patterns):
    paths=[]
    for base in ("/usr/lib","/lib","/usr/lib/arm-linux-gnueabihf","/lib/arm-linux-gnueabihf"):
        for name in names:
            p=os.path.join(base,name)
            if os.path.exists(p) and p not in paths:paths.append(p)
    for pattern in patterns:
        for p in sorted(glob.glob(pattern)):
            if p not in paths:paths.append(p)
    failures=[]
    for p in paths:
        try:return ctypes.CDLL(p),p
        except OSError as exc:failures.append(f"{p}: {exc}")
    raise RuntimeError(f"No se pudo cargar {label}: {failures or paths}")
def bind_sdl(s):
    s.SDL_Init.argtypes=[ctypes.c_uint32];s.SDL_Init.restype=ctypes.c_int;s.SDL_GetError.restype=ctypes.c_char_p;s.SDL_ClearError.argtypes=[];s.SDL_GetCurrentVideoDriver.restype=ctypes.c_char_p;s.SDL_GetCurrentAudioDriver.restype=ctypes.c_char_p
    s.SDL_GetVersion.argtypes=[ctypes.POINTER(SDLVersion)];s.SDL_CreateWindow.argtypes=[ctypes.c_char_p,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_uint32];s.SDL_CreateWindow.restype=ctypes.c_void_p;s.SDL_DestroyWindow.argtypes=[ctypes.c_void_p];s.SDL_CreateRenderer.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_uint32];s.SDL_CreateRenderer.restype=ctypes.c_void_p;s.SDL_DestroyRenderer.argtypes=[ctypes.c_void_p]
    s.SDL_GetRendererOutputSize.argtypes=[ctypes.c_void_p,ctypes.POINTER(ctypes.c_int),ctypes.POINTER(ctypes.c_int)];s.SDL_SetRenderDrawColor.argtypes=[ctypes.c_void_p,ctypes.c_uint8,ctypes.c_uint8,ctypes.c_uint8,ctypes.c_uint8];s.SDL_RenderClear.argtypes=[ctypes.c_void_p];s.SDL_RenderFillRect.argtypes=[ctypes.c_void_p,ctypes.POINTER(SDLRect)];s.SDL_RenderPresent.argtypes=[ctypes.c_void_p]
    s.SDL_PollEvent.argtypes=[ctypes.POINTER(SDLEvent)];s.SDL_PollEvent.restype=ctypes.c_int;s.SDL_FlushEvents.argtypes=[ctypes.c_uint32,ctypes.c_uint32];s.SDL_Delay.argtypes=[ctypes.c_uint32];s.SDL_NumJoysticks.restype=ctypes.c_int;s.SDL_IsGameController.argtypes=[ctypes.c_int];s.SDL_IsGameController.restype=ctypes.c_int;s.SDL_JoystickNameForIndex.argtypes=[ctypes.c_int];s.SDL_JoystickNameForIndex.restype=ctypes.c_char_p
    s.SDL_JoystickOpen.argtypes=[ctypes.c_int];s.SDL_JoystickOpen.restype=ctypes.c_void_p;s.SDL_JoystickClose.argtypes=[ctypes.c_void_p];s.SDL_JoystickNumButtons.argtypes=[ctypes.c_void_p];s.SDL_JoystickNumButtons.restype=ctypes.c_int;s.SDL_JoystickNumAxes.argtypes=[ctypes.c_void_p];s.SDL_JoystickNumAxes.restype=ctypes.c_int;s.SDL_JoystickNumHats.argtypes=[ctypes.c_void_p];s.SDL_JoystickNumHats.restype=ctypes.c_int;s.SDL_JoystickUpdate.argtypes=[];s.SDL_JoystickGetButton.argtypes=[ctypes.c_void_p,ctypes.c_int];s.SDL_JoystickGetButton.restype=ctypes.c_uint8;s.SDL_JoystickGetAxis.argtypes=[ctypes.c_void_p,ctypes.c_int];s.SDL_JoystickGetAxis.restype=ctypes.c_int16;s.SDL_JoystickGetHat.argtypes=[ctypes.c_void_p,ctypes.c_int];s.SDL_JoystickGetHat.restype=ctypes.c_uint8;s.SDL_Quit.argtypes=[]
def bind_mixer(m):
    m.Mix_Init.argtypes=[ctypes.c_int];m.Mix_Init.restype=ctypes.c_int;m.Mix_Quit.argtypes=[];m.Mix_OpenAudio.argtypes=[ctypes.c_int,ctypes.c_uint16,ctypes.c_int,ctypes.c_int];m.Mix_OpenAudio.restype=ctypes.c_int;m.Mix_LoadMUS.argtypes=[ctypes.c_char_p];m.Mix_LoadMUS.restype=ctypes.c_void_p;m.Mix_PlayMusic.argtypes=[ctypes.c_void_p,ctypes.c_int];m.Mix_PlayMusic.restype=ctypes.c_int
    m.Mix_PlayingMusic.restype=ctypes.c_int;m.Mix_PausedMusic.restype=ctypes.c_int;m.Mix_PauseMusic.argtypes=[];m.Mix_ResumeMusic.argtypes=[];m.Mix_HaltMusic.argtypes=[];m.Mix_FreeMusic.argtypes=[ctypes.c_void_p];m.Mix_CloseAudio.argtypes=[];m.Mix_VolumeMusic.argtypes=[ctypes.c_int];m.Mix_VolumeMusic.restype=ctypes.c_int;m.Mix_Linked_Version.restype=ctypes.POINTER(SDLVersion)
def tracks_in(root):
    files=sorted((p for p in root.rglob("*") if p.is_file() and p.suffix.lower()==".mp3"),key=lambda p:str(p.relative_to(root)).casefold());tracks=[]
    for p in files:
        if p.stat().st_size==0:log(f"WARN skipping empty MP3 file: {p}")
        else:tracks.append(p)
    return tracks
def draw_text(s,r,text,x,y,scale,right):
    for char in text:
        for row,bits in enumerate(GLYPHS.get(char,GLYPHS["?"])):
            for col in range(5):
                if bits&(1<<(4-col)):
                    px=x+col*scale
                    if px+scale>0 and px<right:s.SDL_RenderFillRect(r,ctypes.byref(SDLRect(px,y+row*scale,scale,scale)))
        x+=6*scale
def fit(s,r,text,x,y,maxw,maxh,right):
    if maxw<6 or maxh<7:return
    scale=max(1,min(4,maxw//max(6,len(text)*6),maxh//7));text=text[:max(1,maxw//(6*scale))];draw_text(s,r,text,x,y,scale,right)
def render(s,r,tracks,selected,current,state,width,height,scroll,volume,shuffle):
    width=width or 640;height=height or 480;s.SDL_SetRenderDrawColor(r,14,20,29,255);s.SDL_RenderClear(r);s.SDL_SetRenderDrawColor(r,84,190,164,255);draw_text(s,r,"MUSICA / MP3",24,17,3,width)
    s.SDL_SetRenderDrawColor(r,228,235,240,255);title=display(clean_title(tracks[current].name)) if current is not None else "SELECCIONA UNA PISTA";fit(s,r,title,24,51,width-48,30,width);s.SDL_SetRenderDrawColor(r,145,166,181,255);draw_text(s,r,f"{selected+1} / {len(tracks)}",24,83,2,width)
    status=f"{state}  VOL {volume if volume is not None else '--'}%  {'SHUFFLE' if shuffle else 'SEQ'}";draw_text(s,r,status,max(24,width-len(status)*12-24),83,2,width)
    top,row,bottom=112,25,height-37;visible=max(1,(bottom-top)//row);first=max(0,min(max(0,selected-visible//2),max(0,len(tracks)-visible)))
    for line,index in enumerate(range(first,min(len(tracks),first+visible))):
        y=top+line*row
        if index==selected:s.SDL_SetRenderDrawColor(r,49,75,93,255);s.SDL_RenderFillRect(r,ctypes.byref(SDLRect(16,y-3,width-32,row)))
        s.SDL_SetRenderDrawColor(r,96,222,162,255) if index==current else s.SDL_SetRenderDrawColor(r,225,231,236,255);fit(s,r,("> " if index==current else "  ")+display(clean_title(tracks[index].name)),27,y,width-52,row-4,width-20)
    s.SDL_SetRenderDrawColor(r,174,188,198,255);fit(s,r,"DPAD/EJE LISTA  IZQ SUBE VOL  DER BAJA VOL  A PAUSA  L/R PISTA  X/Y MODO  B SALIR",14,height-24,width-28,18,width-8);s.SDL_RenderPresent(r)
def run(root):
    s,sp=load_library("SDL2",("libSDL2-2.0.so","libSDL2.so"),("/usr/lib/libSDL2*.so*","/lib/libSDL2*.so*"));m,mp=load_library("SDL2_mixer",("libSDL2_mixer-2.0.so","libSDL2_mixer.so"),("/usr/lib/libSDL2_mixer*.so*","/usr/lib/*/libSDL2_mixer*.so*","/lib/libSDL2_mixer*.so*"));log(f"SDL2={sp} SDL2_mixer={mp}");bind_sdl(s);bind_mixer(m);playlist=tracks_in(root)
    if not playlist:raise RuntimeError(f"No hay MP3 bajo {root}")
    log(f"playlist root={root} total={len(playlist)}")
    for i,p in enumerate(playlist):log(f"playlist[{i}]={p}")
    if s.SDL_Init(SDL_INIT_TIMER|SDL_INIT_AUDIO|SDL_INIT_VIDEO|SDL_INIT_JOYSTICK|SDL_INIT_GAMECONTROLLER|SDL_INIT_EVENTS)!=0:raise RuntimeError(f"SDL_Init: {error(s)}")
    window=renderer=joystick=music=None;mixer_open=mixer_init=False;exit_reason="normal";initial_master=None
    try:
        version=SDLVersion();s.SDL_GetVersion(ctypes.byref(version));log(f"SDL version={version.major}.{version.minor}.{version.patch}")
        for i in range(s.SDL_NumJoysticks()):
            n=s.SDL_JoystickNameForIndex(i);name=n.decode("utf-8","replace") if n else "?";log(f"joystick[{i}]={name!r} game_controller={bool(s.SDL_IsGameController(i))}")
            if joystick is None:joystick=s.SDL_JoystickOpen(i)
        if not joystick:log("WARN raw joystick unavailable")
        codecs=m.Mix_Init(MIX_INIT_MP3);mixer_init=True;log(f"Mix_Init=0x{codecs:x}")
        if not codecs&MIX_INIT_MP3:raise RuntimeError(f"MP3 decoder missing: {error(s)}")
        if m.Mix_OpenAudio(44100,AUDIO_S16SYS,2,4096)!=0:raise RuntimeError(f"Mix_OpenAudio: {error(s)}")
        mixer_open=True;drv=s.SDL_GetCurrentAudioDriver();log(f"audio_driver={drv.decode() if drv else 'none'}");log(f"Mix_VolumeMusic=128 previous={m.Mix_VolumeMusic(128)}")
        window=s.SDL_CreateWindow(b"Reproductor MP3 TEKKO v2",0x1FFF0000,0x1FFF0000,640,480,SDL_WINDOW_FULLSCREEN_DESKTOP)
        if not window:raise RuntimeError(f"SDL_CreateWindow: {error(s)}")
        renderer=s.SDL_CreateRenderer(window,-1,SDL_RENDERER_SOFTWARE)
        if not renderer:raise RuntimeError(f"SDL_CreateRenderer: {error(s)}")
        w,h=ctypes.c_int(),ctypes.c_int();s.SDL_GetRendererOutputSize(renderer,ctypes.byref(w),ctypes.byref(h));vd=s.SDL_GetCurrentVideoDriver();log(f"window={w.value}x{h.value} video={vd.decode() if vd else 'none'}");s.SDL_Delay(350);s.SDL_FlushEvents(SDL_QUIT,SDL_CONTROLLERBUTTONDOWN)
        selected=0;current=None;state="STOP";track_started=0.0;shuffle=False;initial_master=snapshot_volume();volume=initial_master;log(f"initial Master volume={volume}% saved_for_restore={initial_master}%" if volume is not None else "WARN Master volume unavailable")
        bcount=s.SDL_JoystickNumButtons(joystick) if joystick else 0;acount=s.SDL_JoystickNumAxes(joystick) if joystick else 0;hcount=s.SDL_JoystickNumHats(joystick) if joystick else 0;log(f"raw counts buttons={bcount} axes={acount} hats={hcount}");oldb={};oldh={};olda={};last_dpad_nav=0.0;last_axis_nav=0.0
        if joystick:
            s.SDL_JoystickUpdate();oldb={i:int(s.SDL_JoystickGetButton(joystick,i)) for i in range(bcount)};oldh={i:int(s.SDL_JoystickGetHat(joystick,i)) for i in range(hcount)}
            for i in range(acount):
                v=int(s.SDL_JoystickGetAxis(joystick,i));olda[i]=-1 if v< -16000 else 1 if v>16000 else 0
                if olda[i]:log(f"initial axis index={i} value={v}")
        def play(index):
            nonlocal music,current,selected,state,track_started
            index%=len(playlist);selected=index
            if music:m.Mix_HaltMusic();m.Mix_FreeMusic(music);music=None
            s.SDL_ClearError();music=m.Mix_LoadMUS(os.fsencode(str(playlist[index])));log(f"Mix_LoadMUS index={index} ptr={ctypes.cast(music,ctypes.c_void_p).value if music else 0} error=[{error(s)}]")
            if not music:current=None;state="ERROR";return False
            s.SDL_ClearError();rc=m.Mix_PlayMusic(music,0);log(f"Mix_PlayMusic index={index} rc={rc} error=[{error(s)}]")
            if rc:current=None;state="ERROR";return False
            current=index;state="PLAY";track_started=time.monotonic();log(f"playing index={index} path={playlist[index]}");return True
        def skip(direction):
            base=current if current is not None else selected;candidates=[i for i in range(len(playlist)) if i!=base] if shuffle and direction>=0 and len(playlist)>1 else [(base+(1 if direction>=0 else -1)*offset)%len(playlist) for offset in range(1,len(playlist)+1)]
            if shuffle and direction>=0 and len(playlist)>1:random.shuffle(candidates)
            for candidate in candidates:
                if play(candidate):return
            log("ERROR all candidate tracks failed")
        def toggle():
            nonlocal state
            if current is None or selected!=current:play(selected)
            elif m.Mix_PausedMusic():m.Mix_ResumeMusic();state="PLAY";log("A resume")
            else:m.Mix_PauseMusic();state="PAUSE";log("A pause")
        def set_volume(delta):
            nonlocal volume
            if volume is None:volume=read_master_percent()
            if volume is None:log("ERROR cannot read Master; volume unchanged");return
            if volume<5 or volume>80:
                actual=set_master_percent(max(5,min(80,(volume//5)*5)))
                if actual is None:return
                volume=actual
            new=max(5,min(80,volume+delta))
            if new==volume:log(f"volume limit reached={volume}%");return
            actual=set_master_percent(new)
            if actual is not None:volume=actual
        def button_action(i):
            nonlocal done,exit_reason,shuffle
            action=RAW_ACTIONS.get(i,"UNMAPPED");log(f"raw button index={i} action={action}")
            if 13<=i<=16:log(f"DPAD_CONFIRM raw_index={i} mapped={action}")
            if i==0:toggle()
            elif i in (1,6):exit_reason="raw_stop";done=True
            elif i in (2,3):shuffle=not shuffle;log(f"mode={'SHUFFLE' if shuffle else 'SEQ'} toggled_by={action}")
            elif i==4:skip(-1)
            elif i==5:skip(1)
            elif i in DPAD_BUTTONS:navigate(DPAD_BUTTONS[i],"dpad_button")
            elif i in VOLUME_BUTTONS:set_volume(VOLUME_BUTTONS[i])
        def controller_action(button):
            nonlocal done,exit_reason,shuffle
            log(f"controller button index={button}")
            if button==0:toggle()
            elif button in (1,6):exit_reason="controller_stop";done=True
            elif button in (9,10):skip(-1 if button==9 else 1)
            elif button in (2,3):shuffle=not shuffle;log(f"mode={'SHUFFLE' if shuffle else 'SEQ'} toggled_by=controller_{button}")
            elif button==11:navigate(-1,"controller_dpad_up")
            elif button==12:navigate(1,"controller_dpad_down")
            elif button==13:set_volume(5)
            elif button==14:set_volume(-5)
            else:log(f"controller button index={button} action=UNMAPPED")
        def hat_action(value):
            if value&SDL_HAT_UP:navigate(-1,"hat_up")
            elif value&SDL_HAT_DOWN:navigate(1,"hat_down")
            if value&SDL_HAT_LEFT:set_volume(5)
            elif value&SDL_HAT_RIGHT:set_volume(-5)
        def navigate(delta,source):
            nonlocal selected,last_dpad_nav,last_axis_nav
            now=time.monotonic()
            if source.startswith("axis"):
                if now-last_axis_nav<0.18:return
                last_axis_nav=now
            elif not source.startswith("controller"):
                if now-last_dpad_nav<0.18:return
                last_dpad_nav=now
            selected=(selected+delta)%len(playlist);log(f"navigate source={source} selected={selected}")
        play(selected);event=SDLEvent();last_poll=last_draw=0.0;done=False;log("ready v2: raw 13=up 14=down 15=left 16=right; X/Y toggle SEQ/SHUFFLE; axis 1 fallback; left raises volume, right lowers")
        while not done:
            while s.SDL_PollEvent(ctypes.byref(event)):
                if event.type==SDL_QUIT:done=True;break
                if event.type==SDL_KEYDOWN:log("keyboard event ignored; B/Start exits")
                elif event.type==SDL_JOYBUTTONDOWN:log(f"event button index={event.jbutton.button}; raw polling handles action")
                elif event.type==SDL_CONTROLLERBUTTONDOWN:
                    controller_action(int(event.cbutton.button))
                    if done:break
                elif event.type==SDL_JOYHATMOTION:log(f"event hat index={event.jhat.hat} value=0x{event.jhat.value:02x}");hat_action(int(event.jhat.value))
                elif event.type==SDL_JOYAXISMOTION:log(f"event axis index={event.jaxis.axis} value={event.jaxis.value}")
            now=time.monotonic()
            if joystick and now-last_poll>=0.035:
                s.SDL_JoystickUpdate()
                for i in range(hcount):
                    v=int(s.SDL_JoystickGetHat(joystick,i));old=oldh.get(i,0)
                    if v!=old:log(f"raw hat index={i} value=0x{v:02x}");hat_action(v&~old);oldh[i]=v
                for i in range(acount):
                    v=int(s.SDL_JoystickGetAxis(joystick,i));direction=-1 if v< -16000 else 1 if v>16000 else 0;old=olda.get(i,0)
                    if direction!=old:
                        log(f"raw axis index={i} value={v} direction={direction}")
                        if direction and i==1:navigate(direction,"axis_1_up" if direction<0 else "axis_1_down")
                        olda[i]=direction
                for i in range(bcount):
                    down=int(s.SDL_JoystickGetButton(joystick,i));old=oldb.get(i,0)
                    if down and not old:button_action(i)
                    oldb[i]=down
                    if done:break
                last_poll=now
            if current is not None and state=="PLAY" and now-track_started>0.5 and not m.Mix_PlayingMusic():log(f"track finished index={current}; auto-next mode={'SHUFFLE' if shuffle else 'SEQ'}");skip(1)
            if now-last_draw>=0.1:scroll=max(0,selected-6);render(s,renderer,playlist,selected,current,state,w.value or 640,h.value or 480,scroll,volume,shuffle);last_draw=now
            if not done:s.SDL_Delay(10)
    finally:
        if mixer_open:m.Mix_HaltMusic()
        if music:m.Mix_FreeMusic(music)
        if mixer_open:m.Mix_CloseAudio()
        restore_volume(initial_master)
        if mixer_init:m.Mix_Quit()
        if joystick:s.SDL_JoystickClose(joystick)
        if renderer:s.SDL_DestroyRenderer(renderer)
        if window:s.SDL_DestroyWindow(window)
        s.SDL_Quit();log(f"cleanup reason={exit_reason}")
    return 0
def main():
    root=Path(sys.argv[1]) if len(sys.argv)>1 else Path("/storage/roms/music")
    if len(sys.argv)>2 or not root.is_dir():print("Uso: reproductor-v2.py [/storage/roms/music]",file=sys.stderr);return 2
    try:return run(root)
    except Exception as exc:log(f"FATAL {type(exc).__name__}: {exc}");return 1
if __name__=="__main__":raise SystemExit(main())


```

---
## Archivo: C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\tests\test_optional_sdl_symbol.py
```
import ast
import ctypes
from pathlib import Path

repo_root = Path(__file__).resolve().parents[1]
source = (repo_root / "reproductor-mp3" / "hola-audio.py").read_text(encoding="utf-8")
tree = ast.parse(source)
functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in {"bind_sdl", "error_text", "log"}]
namespace = {
    "ctypes": ctypes,
    "SDLVersion": type("SDLVersion", (ctypes.Structure,), {"_fields_": [("major", ctypes.c_uint8), ("minor", ctypes.c_uint8), ("patch", ctypes.c_uint8)]}),
    "SDLEvent": type("SDLEvent", (ctypes.Union,), {"_fields_": [("type", ctypes.c_uint32)]}),
    "SDLRect": type("SDLRect", (ctypes.Structure,), {"_fields_": [("x", ctypes.c_int), ("y", ctypes.c_int), ("w", ctypes.c_int), ("h", ctypes.c_int)]}),
}
exec(compile(ast.Module(body=functions, type_ignores=[]), "hola-audio-test", "exec"), namespace)

class OldSDL:
    def __getattr__(self, name):
        if name == "SDL_GameControllerAddMappingsFromFile":
            raise AttributeError(name)
        def function(*args):
            return 0
        return function

namespace["bind_sdl"](OldSDL())
print("bind_sdl tolerates missing optional symbol")


```

---
## Archivo: C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\CHANGELOG.md
```
# Registro de cambios

## 2026-12-15 â€” SeparaciÃ³n del prototipo MP3

- Se mantiene la documentaciÃ³n de anÃ¡lisis del arranque y personalizaciÃ³n como parte general del proyecto.
- Se documenta `reproductor-mp3/` como lÃ­nea experimental separada y en pausa (IATUS); no se presenta como reproductor funcional.
- Se resguardaron los prototipos y pruebas locales anteriores en la rama `backup-pruebas`.

## 2026-12-12 â€” Uso de la consola y emuladores

- Se documentÃ³ lo confirmado en la microSD de pruebas: menÃºs para borrar un juego, atajos dentro del juego, PSP, GBA en gpSP, Super Nintendo y el arranque de Nintendo DS con DraStic.
- Se dejÃ³ constancia de que el perfil de DraStic leÃ­do en la copia del 3 de diciembre ya es el ligero. El usuario confirmÃ³ la tapa en el clic del stick derecho y que, tras quitar Swap Orientation B, ese clic ya no cambia las pantallas.
- Los iconos de baterÃ­a siguen pendientes de verse en la consola. El tema que carga se conserva.
- Si el mapeo de DraStic queda inservible, se documentÃ³ apagar y restaurar solo `drastic.cfg` desde una copia buena. La entrada de restaurar DraStic que muestran otros R36S no estÃ¡ en Options.
- Se anotÃ³ el formato de PlayStation que arranca, la limpieza de carpetas duplicadas y que Dreamcast no inicia sin sus archivos de sistema, sin indicar dÃ³nde conseguirlos.
- Se precisÃ³ que el userspace de esta unidad es Allwinner A33. Las referencias a RK3326 en el arranque se conservan como cadenas observadas, no como identificaciÃ³n confirmada del SoC.

## 2026-12-11 â€” Limpieza documental para GitHub

- Se reorganizÃ³ el contenido como documentaciÃ³n del anÃ¡lisis de TEKKO ONE, con un README de entrada y documentos separados para anÃ¡lisis tÃ©cnico y hallazgos de personalizaciÃ³n.
- Se consolidaron resultados verificados y lÃ­mites del anÃ¡lisis: hashes idÃ©nticos de las imÃ¡genes, identificaciÃ³n de EmuELEC, disposiciÃ³n observada de particiones, secuencia de montaje, dudas sobre `sunxi_flash`, FN y TF2, ademÃ¡s de resultados de pruebas comunicados por el usuario.
- Se retiraron del Ã¡rbol de publicaciÃ³n la extracciÃ³n del firmware y el sistema de archivos, copias de imÃ¡genes SquashFS/ramdisk, temas y recursos grÃ¡ficos, fuentes, archivos de audio del usuario, respaldos, vistas previas y reportes auxiliares ligados a la tarjeta personal.
- Se dejÃ³ constancia de que no se modificÃ³ ni se subiÃ³ ninguna imagen fuente y de que los resultados de hardware comunicados no equivalen a pruebas reproducibles incluidas en este repositorio.
- Se aÃ±adiÃ³ `.gitignore` para evitar incorporar accidentalmente imÃ¡genes de disco, extracciones, medios personales y archivos generados en cambios posteriores.

La limpieza de archivos del repositorio no elimina ni modifica las fuentes que el usuario conserva fuera de este repositorio.


```

---
## Archivo: C:\Users\jebes\AppData\Local\AMS\u\fd2eadd3\s\ws_d272bd6b4b81\r\Proyecto-TEKKO\README.md
```
# Proyecto TEKKO ONE

Repositorio del proyecto TEKKO ONE. Documenta el anÃ¡lisis tÃ©cnico, las pruebas de personalizaciÃ³n y el uso de emuladores realizado por el usuario. La unidad se identifica por su placa `GA36-MB V1.2-20260416`; el userspace observado es Allwinner A33. Algunas cadenas de arranque mencionan RK3326, pero se registran como texto observado y no como identificaciÃ³n confirmada del SoC.

## Proyecto general

- [Memoria tÃ©cnica operativa para futuras sesiones de IA](docs/MEMORIA_TECNICA_IA.md): hardware de audio/video validado, controles fÃ­sicos, flujo de despliegue, estructura/versiones y cautelas de Git.
- [GuÃ­a de restauraciÃ³n y migraciÃ³n](docs/GUIA_RESTAURACION_Y_MIGRACION.md): rollback del reproductor, clonaciÃ³n preventiva de microSD y reconstrucciÃ³n sobre firmware compatible.
- [Arquitectura y acceso fÃ­sico de la TEKKO ONE](docs/ARQUITECTURA_Y_ACCESO_TEKKO.md): auditorÃ­a de solo lectura de la tarjeta conectada, procedimiento Windows/WSL2, particiones, arranque, servicios y stack MP3. Es la referencia actualizada; el anÃ¡lisis histÃ³rico de abajo conserva contexto de las imÃ¡genes previas.
- [AnÃ¡lisis tÃ©cnico del arranque](docs/analisis-arranque-tekko.md): identificaciÃ³n del sistema, mapa de particiones, cadena de inicio, hallazgos sobre FN/TF2 y recomendaciones seguras.
- [Hallazgos de personalizaciÃ³n](docs/HALLAZGOS-PERSONALIZACION.md): pruebas de tema, bootlogo, iconos y pantallas de carga, con sus lÃ­mites y resultados comunicados.
- [Uso de la consola y emuladores](docs/USO-Y-EMULACION.md): menÃºs confirmados, PSP, GBA, Super Nintendo, Nintendo DS con DraStic, formatos de PlayStation y lÃ­mites de Dreamcast.
- [Registro de cambios](CHANGELOG.md): historial de la organizaciÃ³n documental.

## Reproductores MP3 â€” lÃ­nea aislada

El directorio [`reproductor-mp3/`](reproductor-mp3/README.md) conserva tres aplicaciones Ports independientes: **Hola Audio** para diagnÃ³stico, **Reproductor v1** validado en hardware (audio SDL_mixer, controles y restauraciÃ³n ALSA) y **Reproductor v2** en la rama `feat/mp3-v2-ui`, con UI/funciones ampliadas. La v2 no debe considerarse validada fÃ­sicamente solo por existir en Git. La estrategia anterior basada en `mpg123` fallÃ³ al escribir audio; no es la ruta funcional. Consulta la [memoria operativa](docs/MEMORIA_TECNICA_IA.md) y el [playbook de recuperaciÃ³n](docs/GUIA_RESTAURACION_Y_MIGRACION.md) antes de desplegar o restaurar.

## Alcance y seguridad

Este repositorio contiene informes, no un firmware instalable ni una imagen de tarjeta. Se retiraron imÃ¡genes de disco, extracciÃ³n del sistema operativo, recursos de tema, respaldos y archivos personales. No contiene ROMs, BIOS, mÃºsica ni binarios para flashear.

Las conclusiones distinguen entre observaciones de archivos, pruebas comunicadas por el usuario e hipÃ³tesis aÃºn no confirmadas. Cualquier prueba en el dispositivo debe hacerse sobre una tarjeta de trabajo; conservar intactas la tarjeta original y su copia de respaldo. No flashear cargadores de otros modelos.

## PublicaciÃ³n

Revisar el contenido y el estado de Git antes de publicar. La rama publicada es `main`.


```
