# Hola Mundo para Tekko R36S / EmuELEC

Base SDL2 para pantalla 640×480. Dibujo software, fuente bitmap 5×7 integrada y ninguna dependencia de fuente externa. Muestra **Hola Mundo**, sale con cualquier botón/tecla que SDL detecte y tiene timeout de seguridad de 15 segundos.

## ABI verificada en el rootfs real

`~/tekko_reversing/rootfs_extraido/ee_arch` contiene `A33`. Sus binarios `libc.so.6`, SDL2 y EmulationStation son ELF32 ARM EABI5 **hard-float**; `readelf -A libc.so.6` indica ARMv7-A, VFPv4, NEON y argumentos VFP por registros. El intérprete disponible es `/usr/lib/ld-linux-armhf.so.3`. La aplicación se enlaza contra el SDL2 exacto de esa extracción. SDL2 es monolítico en este firmware y declara solo `libm.so.6` y `libc.so.6`; el binario de aplicación usa SDL2, libc y el intérprete dinámico. El compilador se configura para no introducir requisitos innecesarios de GLIBC nuevos del host. La imagen del ejecutable es PIE con hashes GNU+SysV para compatibilidad con el enlazador de EmuELEC.

## Compilar y verificar

`build.sh` usa `arm-linux-gnueabihf-gcc`, las cabeceras públicas SDL2 incluidas y el rootfs objetivo. Produce `paquete-ROMS/options/hola_mundo_armhf` y escribe `VERIFICACION.txt`; la compilación se detiene si la ABI, el intérprete o las versiones GLIBC requeridas no coinciden con el rootfs.

## Instalar

La carpeta lista para copiar es `paquete-ROMS/options/`. Copia su contenido a `/storage/roms/options/` en la microSD de pruebas. No copies a la microSD original, a `/storage` real ni a la raíz SquashFS. FAT32 no guarda permisos Unix: `Hola_Mundo.sh` copia el ejecutable a un directorio temporal en `/tmp`, lo marca ejecutable, lo ejecuta y lo elimina al salir. El lanzador comprueba además que `/tmp` no figure como `noexec`; si lo está, falla explícitamente en lugar de intentar modificar montajes.

En la extracción inspeccionada, `es_systems.cfg` no declara `options`. También hay un lanzador de ejemplo en `ports_scripts`, pero esa carpeta es un overlay sobre scripts del sistema: no consta que EmulationStation la liste directamente. Por eso la solución de menú depende de que la entrada `options` personalizada ya existente apunte a `/storage/roms/options` e invoque `.sh` mediante un shell; ese fichero no estaba presente en la partición FAT32 cuando se buscó. No hay microSD conectada/disponible en esta sesión; no se escribió en ninguna tarjeta. SDL/gamepad/framebuffer deben probarse en el dispositivo real; WSL no emula el hardware.

Fragmento para integrar el sistema en la configuración activa: `paquete-ROMS/es_systems-options-snippet.xml`. Se debe añadir el bloque dentro del `<systemList>` de la configuración que usa EmulationStation; no reemplazar el fichero entero ni copiar el fragmento a `ROMS/options` esperando que lo detecte automáticamente. Para el sistema `ports_scripts`, se preparó una variante de lanzador y el fragmento de gamelist en `paquete-ROMS/ports_scripts/`; solo funcionan si la configuración de EmulationStation contiene ese sistema y ruta.
