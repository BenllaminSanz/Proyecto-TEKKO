# Análisis técnico de la TEKKO ONE

## Resumen

Este informe documenta el análisis de solo lectura de una imagen de la microSD incluida con una consola TEKKO ONE y de las fotografías del equipo. La placa muestra la revisión `GA36-MB V1.2-20260416`. La fotografía permite leer Rockchip RK3326; una inspección posterior de los binarios identificó el userspace como Allwinner A33, según la actualización al final. El usuario confirmó que una copia de la imagen, grabada en otra microSD y ampliada para usar su capacidad, inicia correctamente en la consola.

El firmware analizado contiene U-Boot 2017.09, un kernel Linux dentro de un contenedor Android `boot`, initramfs y un sistema raíz SquashFS. El userspace se identifica como **EmuELEC 4.7-Nexus de desarrollo**, personalizado por el proveedor. La palabra `ARKOS` aparece en etiquetas y en el identificador OEM, pero no identifica el userspace como una instalación estándar de ArkOS.

El informe no incluye imágenes de disco, firmware, ROMs, BIOS, fotos ni extracción del sistema. Los detalles proceden de la inspección de archivos aportados por el usuario; no son una imagen de firmware para instalar.

## Procedencia e integridad de las imágenes

- La imagen `Tekko_Original - copia.img` fue obtenida por el usuario de la microSD incluida con la consola.
- Tamaño: **53 726 937 088 bytes**, 104 935 424 sectores de 512 bytes.
- `Tekko_Original.img` tiene el mismo tamaño. Se calculó SHA-256 integral en ambas y coincidió: `947aedeb4e1295985a7f50563fcc3bc1b7c506617da5fa51a339b9387e8409d5`. Los archivos examinados son idénticos byte por byte.
- El usuario grabó una copia en otra microSD, amplió la partición de usuario y confirmó que la consola arranca desde esa tarjeta.
- Las imágenes y los archivos extraídos se excluyeron de este repositorio; se documentan aquí los resultados, no los artefactos fuente.

## Mapa de particiones observado

Sectores de 512 bytes. La numeración p1–p8 se infiere de las referencias `mmcblk0pN` de la línea de comandos del kernel. Los tamaños son aproximados.

| Partición | Inicio LBA | Sectores | Tamaño aprox. | Formato/contenido | Función observada o probable |
|---|---:|---:|---:|---|---|
| p1 | 3 383 336 | 99 026 903 | 47,22 GiB | FAT32, tipo MBR `0x0B`; raíz con directorios de sistemas/juegos, `BIOS`, `TOOLS`, `UPDATE` y `SYSTEM` | `UDISK` en la línea del kernel; el initramfs la monta como `/storage/roms` |
| p2 | 73 728 | 65 536 | 32 MiB | FAT16, tipo `0x06`, activa; etiqueta `Volumn`; contiene recursos como fuentes, logo y carpeta `BAT` | Volumen auxiliar; no se determinó su función exacta |
| p3 | 1 | 3 383 336 | 1,61 GiB | Contenedor extendido tipo `0x85` | Encadena las particiones lógicas; geometría no convencional, descrita abajo |
| p5 | 139 264 | 32 768 | 16 MiB | Entrada lógica tipo `0x83`; bloque de entorno con variables legibles de U-Boot | Entorno persistente probable |
| p6 | 172 032 | 65 536 | 32 MiB | Encabezado Android `ANDROID!`; kernel de 10 729 636 bytes y ramdisk gzip de 3 104 502 bytes | Kernel e initramfs |
| p7 | 237 568 | 1 048 576 | 512 MiB | FAT16, etiqueta `ARKOS`; contiene `SYSTEM`, un SquashFS 4.0/LZO | El initramfs monta el volumen como `/flash` y el archivo como raíz SquashFS de solo lectura |
| p8 | 1 286 144 | 2 097 192 | 1,00 GiB | ext4 | Almacenamiento persistente; el initramfs lo monta como `/storage` |

La cadena EBR enlaza p5–p8. No se encontró cabecera GPT. El sector 0 no termina con la firma MBR habitual `55 aa` (los bytes finales observados son `c3 5a`), aunque la tabla se pudo decodificar y la cadena EBR recorrer. El contenedor extendido empieza en LBA 1 y termina en el LBA exclusivo 3 383 337; p1 comienza en LBA 3 383 336, por lo que existe un solapamiento declarado de un sector. Esta geometría y la firma atípica deben tratarse como observaciones, no como prueba de corrupción: la consola inició desde la tarjeta de trabajo según la prueba del usuario. No reescribir la tabla basándose solo en este informe.

## Cadena de inicio y sistema instalado

1. **U-Boot:** en la región cruda anterior a p2 se identificaron cadenas de `U-Boot 2017.09-g05bceb2-dirty #lxl (Jul 14 2025 - 11:58:12 +0800)`, además de referencias a `sunxi_flash`, `env_sunxi_flash.c` y funciones de recuperación. El binario parece proporcionar ese comando; no se desensambló ni verificó criptográficamente.
2. **Entorno:** p5 contiene valores como `bootdelay=0`, `bootcmd=run setargs_mmc boot_normal`, `console=ttyS2,115200`, `mmc_root=/dev/mmcblk0p7` y `disk=/dev/mmcblk0p8`. En el binario de U-Boot aparecen valores por defecto distintos, entre ellos una ruta NAND y `console=ttyS0,115200`; el entorno persistente puede sustituir los valores compilados.
3. **Kernel e initramfs:** p6 es un contenedor Android `boot`. Los argumentos hacen referencia a p7 (`root`) y p8 (`disk`). El initramfs inspeccionado monta p7 en `/flash`, monta `SYSTEM` como loop SquashFS de solo lectura en `/sysroot`, monta p8 en `/storage` y configura p1 para ROMs en `/storage/roms`, antes de ejecutar `switch_root`.
4. **Identificación del userspace:** `/etc/os-release` y `/etc/issue` identifican `EmuELEC 4.7-Nexus_devel_20260811171003`. La configuración incluye `boardType=g80` y `system.version=GA36C-UDT-ARKOS-TF-R-20260811`. Estos son datos de la imagen personalizada; la etiqueta `ARKOS` no cambia la identificación explícita de EmuELEC en el sistema extraído.
5. **SoC y discrepancia de nomenclatura:** la foto permite leer `Rockchip RK3326`. La imagen contiene U-Boot con nombres y comandos `sunxi_flash`. El nombre puede pertenecer a una adaptación del fabricante, pero el análisis no estableció su relación exacta con el RK3326. No se concluye incompatibilidad ni se recomienda sustituir U-Boot por el de otra placa. Una inspección posterior de los binarios resolvió el userspace a favor de Allwinner A33; véase la actualización al final de este documento.

## Hallazgos sobre FN y la ranura TF2

### Botón FN

En los archivos de sistema inspeccionados no se encontró una definición explícita para la revisión GA36 ni una asignación nombrada como `FN`. Sí aparecen un dispositivo `micro_gamepad`, asignaciones de EmulationStation en las que `hotkeyenable` y `select` usan el botón 8, servicios UDT de teclas especiales y scripts heredados para dispositivos Odroid GO Advance/Super.

**Conclusión:** los archivos disponibles no permiten confirmar si el botón físico FN genera el botón 8, si el controlador lo ignora o si su comportamiento depende de configuración que no se inspeccionó. La ausencia de la palabra `FN` en los scripts no prueba que el botón esté desconectado.

### Segunda ranura TF2

La configuración activa analizada fija el medio de sistema en `mmcblk0`: raíz/archivo de sistema en p7, almacenamiento en p8 y ROMs en p1. Hay comentarios que mencionan una alternativa `mmcblk1p1`, pero la ruta activa del initramfs analizado usa `mmcblk0p1`. Un script genérico puede buscar medios externos con sistemas de archivos compatibles; eso no confirma detección o uso automático de una ranura TF2.

**Conclusión:** la imagen no demuestra soporte específico para TF2 ni demuestra que el lector no funcione. Hace falta una comprobación en el equipo con una tarjeta prescindible y lectura de los dispositivos de bloque detectados.

## Validaciones prácticas comunicadas por el usuario

- La microSD duplicada y ampliada inició correctamente en la consola.
- Una variante conservadora del tema JEBES, basada en conservar estructura y recursos del tema original y cambiar colores explícitos, cargó correctamente según el usuario.
- Una primera adaptación del tema dejó la interfaz cargando indefinidamente. No se obtuvieron registros que permitan establecer una causa. La variante funcional no se distribuye en este repositorio, para evitar incluir materiales con permisos de redistribución no confirmados.

Son resultados comunicados por el usuario, no pruebas reproducibles ejecutadas desde este repositorio.

## Seguridad y límites

- El análisis fue de lectura; no se reparó ni escribió sobre las imágenes fuente.
- Se compararon hashes integrales de las dos imágenes. Se extrajeron y revisaron el ramdisk, metadatos de SquashFS, scripts y configuraciones seleccionados. Esto no certifica todos los bloques de todos los sistemas de archivos ni la integridad de la microSD física.
- U-Boot se identificó mediante cadenas legibles; no se desensambló, validó una firma ni se confirmó el árbol de dispositivo. No se hizo un análisis completo del kernel o de su compatibilidad con el hardware.
- No se determinó por qué el sector 0 carece de la firma usual ni se verificó el efecto del solapamiento en todos los cargadores. El arranque de la tarjeta duplicada sí fue confirmado por el usuario.
- No se probaron FN ni TF2 en el hardware. La wiki general de EmuELEC para otras consolas no demuestra su comportamiento en la TEKKO ONE.
- No se deben distribuir ROMs, BIOS, música del usuario, imágenes de firmware ni archivos extraídos del sistema sin verificar licencias y permisos. Las recomendaciones de comprobación deben hacerse sobre una tarjeta de trabajo, no sobre la original.

## Próximas comprobaciones recomendadas

1. **FN:** observar eventos de entrada con una herramienta de solo lectura como `evtest` mientras se pulsa FN, y comparar con SELECT. Un resultado sin eventos no diferencia por sí solo entre cableado, kernel y controlador.
2. **TF2:** apagar el equipo, probar una tarjeta prescindible en TF2 y observar si aparece un segundo dispositivo de bloque (por ejemplo, `mmcblk1`) y si el sistema lo monta. No extraer tarjetas en caliente ni aceptar reparaciones/formateos automáticos.
3. **Firmware:** para aclarar las referencias `sunxi_flash`, contrastar con documentación oficial de la revisión de placa o capturar información de arranque por UART con la tarjeta de trabajo. No flashear bootloaders de otros modelos.
4. Mantener una copia íntegra verificable de la tarjeta original y separar cualquier experimento futuro en otra tarjeta.

## Actualización del 2026-12-12

Los binarios del userspace inspeccionados después de este informe son ARM de 32 bits con coma flotante hardware (`armhf`, `ld-linux-armhf.so.3`). El archivo de arquitectura del sistema indica `A33` y la GPU presente es Mali-400 MP2. EmulationStation se identifica como un fork de ArkOS/EmuELEC de 32 bits, no como un sistema RK3326 de 64 bits. Las cadenas RK3326 del arranque no describen el sistema que ejecuta los emuladores: una imagen hecha para RK3326 enciende y queda en negro en esta unidad.

Esa conclusión no cambia el mapa de particiones de arriba ni autoriza a sustituir U-Boot. El uso de menús y emuladores sobre la tarjeta de pruebas está en [Uso de la consola y emuladores](USO-Y-EMULACION.md).

## Actualización del 2026-12-19

En la tarjeta de trabajo, la primera imagen de encendido es `bootlogo.bmp` de la partición `Volumn`. La segunda imagen es `/usr/config/splash/splash-1080.raw` dentro del SquashFS `SYSTEM` de p7. `show-version.service` ejecuta `/usr/bin/lsb_release`, y ese guion reproduce el RAW con `ffplay` a 640×480 RGB24.

Los archivos de `launchimages` no produjeron la segunda pantalla en la prueba del usuario. El usuario confirmó después que la pantalla verde escrita en `SYSTEM` sí aparece como segunda imagen, y que la versión TEKKO con el subtítulo `Modificada` funciona y el sistema arranca. El detalle y el respaldo del arranque están en [Imágenes de arranque](IMAGENES_DE_ARRANQUE.md).
