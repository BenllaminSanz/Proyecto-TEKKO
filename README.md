# Proyecto TEKKO ONE

Repositorio documental y de pruebas para una consola TEKKO ONE basada en EmuELEC. Reúne el análisis técnico de la unidad, el acceso a sus particiones, hallazgos de personalización y pruebas de uso de emuladores. También incluye prototipos experimentales de una pantalla SDL2 y reproducción MP3.

La unidad analizada se identifica por su placa `GA36-MB V1.2-20260416`; el userspace observado es EmuELEC 4.7 en Linux ARM hard-float de 32 bits (`armhf`) sobre Allwinner A33. Algunas cadenas de arranque mencionan RK3326, pero se conservan como texto observado y no como identificación confirmada del SoC. Este repositorio no contiene firmware instalable, ROMs, BIOS, música, imágenes de disco ni binarios preparados para flashear.

## Instalación y preparación

No hay una aplicación ni un gestor de dependencias central: el contenido principal son documentos Markdown, fuentes C/Python y scripts Shell/XML. Para consultar el proyecto no hace falta instalar paquetes.

Para reproducir las pruebas:

1. Trabaja siempre sobre una microSD duplicada o de pruebas, no sobre la tarjeta original. Conserva una copia de respaldo antes de modificarla.
2. Si vas a acceder a la tarjeta desde Windows y WSL2, sigue `docs/ARQUITECTURA_Y_ACCESO_TEKKO.md`. Describe cómo montar las particiones en modo de solo lectura y identifica el lector por modelo, serie y capacidad antes de escribir.
3. Las pruebas de hardware deben seguir la documentación de su prototipo. Los ejecutables deben ser compatibles con Linux ARMv7 hard-float; no usar binarios Windows, x86_64 o AArch64.

La consola no contiene las cabeceras SDL2, `sdl2-config`, compilador ni Pygame observados por el repositorio. La compilación armhf del ejemplo «Hola Mundo» requiere un SDK/sysroot y una toolchain compatibles según `hola-mundo-tekko/README.md`.

## Ejecución

No existe un comando global de arranque. Cada prueba se ejecuta por su propia ruta:

- En EmulationStation, los scripts de `ports_scripts` pueden registrarse como entradas del sistema **Ports** siguiendo `hola-mundo-tekko/GUIA-PORTS.md`.
- `hola-mundo-tekko/hola-mundo.c` muestra una pantalla SDL2 mínima. El binario armhf no está incluido y debe compilarse fuera del repositorio con una toolchain compatible.
- `reproductor-mp3/reproductor-v2-launcher.sh` abre el prototipo MP3 v2 y ejecuta `reproductor-v2.py` con la carpeta `/storage/roms/music`. Su instalación, logs y límites están en `reproductor-mp3/README.md`.

Las pruebas físicas pueden fallar por backend SDL/ALSA, ABI, permisos de una partición FAT32 o mapeo de botones.

## Contenido del proyecto

- [Arquitectura y acceso físico de la TEKKO ONE](docs/ARQUITECTURA_Y_ACCESO_TEKKO.md): auditoría de solo lectura de la tarjeta conectada, procedimiento Windows/WSL2, particiones, arranque, servicios y stack de audio/video.
- [Análisis técnico del arranque](analisis-arranque-tekko.md): identificación del sistema, mapa de particiones, cadena de inicio, hallazgos sobre FN/TF2 y recomendaciones seguras.
- [Hallazgos de personalización](docs/HALLAZGOS-PERSONALIZACION.md): pruebas de tema, bootlogo, iconos y pantallas de carga, con sus límites y resultados comunicados.
- [Uso de la consola y emuladores](docs/USO-Y-EMULACION.md): menús confirmados, PSP, GBA, Super Nintendo, Nintendo DS con DraStic, formatos de PlayStation y límites de Dreamcast.
- [`hola-mundo-tekko/`](hola-mundo-tekko/README.md): fuente C SDL2, lanzador, fragmentos XML y guía del menú Ports.
- [`reproductor-mp3/`](reproductor-mp3/README.md): prototipos MP3, scripts de prueba y documentación de instalación. La línea experimental está en pausa (IATUS).
- [Registro de cambios](CHANGELOG.md): historial de la organización documental.

## Prototipo MP3 — en pausa (IATUS)

El directorio [`reproductor-mp3/`](reproductor-mp3/README.md) queda aislado como línea experimental independiente. Incluye ahora la PoC **Hola Audio** con SDL2_mixer, Python `ctypes`, estado en pantalla y controles mínimos. Aún no se ha probado en la consola: instalar únicamente en una microSD de pruebas y no tratar como reproductor validado hasta revisar su log. La variante anterior basada en `mpg123` falló al escribir audio.

## Alcance y seguridad

Este repositorio contiene informes, no un firmware instalable ni una imagen de tarjeta. Se retiraron imágenes de disco, extracción del sistema operativo, recursos de tema, respaldos y archivos personales. No contiene ROMs, BIOS, música ni binarios para flashear.

Las conclusiones distinguen entre observaciones de archivos, pruebas comunicadas por el usuario e hipótesis aún no confirmadas. Cualquier prueba en el dispositivo debe hacerse sobre una tarjeta de trabajo; conservar intactas la tarjeta original y su copia de respaldo. No flashear cargadores de otros modelos.

## Publicación

Revisar el contenido y el estado de Git antes de publicar. La rama publicada es `main`.
