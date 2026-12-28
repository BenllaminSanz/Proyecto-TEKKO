# Proyecto TEKKO ONE

Repositorio del proyecto TEKKO ONE. Documenta el análisis técnico, las pruebas de personalización y el uso de emuladores realizado por el usuario. La unidad se identifica por su placa `GA36-MB V1.2-20260416`; el userspace observado es Allwinner A33. Algunas cadenas de arranque mencionan RK3326, pero se registran como texto observado y no como identificación confirmada del SoC.

## Proyecto general

- [Memoria técnica operativa para futuras sesiones de IA](docs/MEMORIA_TECNICA_IA.md): hardware de audio/video validado, controles físicos, flujo de despliegue, estructura/versiones y cautelas de Git.
- [Guía de restauración y migración](docs/GUIA_RESTAURACION_Y_MIGRACION.md): rollback del reproductor, clonación preventiva de microSD y reconstrucción sobre firmware compatible.
- [Arquitectura y acceso físico de la TEKKO ONE](docs/ARQUITECTURA_Y_ACCESO_TEKKO.md): auditoría de solo lectura de la tarjeta conectada, procedimiento Windows/WSL2, particiones, arranque, servicios y stack MP3. Es la referencia actualizada; el análisis histórico de abajo conserva contexto de las imágenes previas.
- [Análisis técnico del arranque](docs/analisis-arranque-tekko.md): identificación del sistema, mapa de particiones, cadena de inicio, hallazgos sobre FN/TF2 y recomendaciones seguras.
- [Hallazgos de personalización](docs/HALLAZGOS-PERSONALIZACION.md): pruebas de tema, bootlogo, iconos y pantallas de carga, con sus límites y resultados comunicados.
- [Imágenes de arranque](docs/IMAGENES_DE_ARRANQUE.md): primera imagen en `bootlogo.bmp`, segunda imagen en `SYSTEM`, prueba confirmada en consola y respaldo de la región de arranque.
- [Partición Linux](docs/PARTICION_LINUX.md): contenido de p8, montada como `/storage`, releído el 2026-12-26 después de probar R2 en la consola. No es el sistema raíz.
- [SYSTEM](docs/SYSTEM.md): raíz SquashFS de solo lectura, cuentas, servicios `udt`, revisión de secretos del fabricante y lo que esta imagen guarda fuera de `/storage`.
- [Uso de la consola y emuladores](docs/USO-Y-EMULACION.md): menús confirmados, PSP, GBA, Super Nintendo, Nintendo DS con DraStic (incluye el mapeo base recomendado y cómo reasignar el cambio de pantalla por juego sin romper los controles), formatos de PlayStation y límites de Dreamcast.
- [Registro de cambios](CHANGELOG.md): historial de la organización documental.

## Reproductores MP3 — línea aislada

El directorio [`reproductor-mp3/`](reproductor-mp3/README.md) documenta la línea Ports del reproductor. **Reproductor v4** ([notas](reproductor-mp3/reproductor-v4-README.md)) está validado en consola física: audio con Parche Audio v3.1, volumen unificado `0–100%`, ahorro de pantalla manteniendo `X >= 0.7 s`, carátulas visibles (`libturbojpeg`/`libpng16`), interfaz homologada y `Start=9`. **Reproductor v3** ([notas](reproductor-mp3/reproductor-v3-README.md)) se conserva intacta como versión estable anterior y **Reproductor v1** sigue siendo el punto de reversión validado en hardware. Hola Audio, v2, las sondas de audio y la ruta `mpg123` quedaron en [`reproductor-mp3/archivo/`](reproductor-mp3/archivo/README.md). Hola Mundo quedó en [`archivo/hola-mundo-tekko/`](archivo/hola-mundo-tekko/README.md). Consulta la [memoria operativa](docs/MEMORIA_TECNICA_IA.md) y el [playbook de recuperación](docs/GUIA_RESTAURACION_Y_MIGRACION.md) antes de desplegar o restaurar.

## Alcance y seguridad

Este repositorio contiene informes, no un firmware instalable ni una imagen de tarjeta. Se retiraron imágenes de disco, extracción del sistema operativo, recursos de tema, respaldos y archivos personales. No contiene ROMs, BIOS, música ni binarios para flashear.

Las conclusiones distinguen entre observaciones de archivos, pruebas comunicadas por el usuario e hipótesis aún no confirmadas. Cualquier prueba en el dispositivo debe hacerse sobre una tarjeta de trabajo; conservar intactas la tarjeta original y su copia de respaldo. No flashear cargadores de otros modelos.

## Publicación

Revisar el contenido y el estado de Git antes de publicar. La rama publicada es `main`.
