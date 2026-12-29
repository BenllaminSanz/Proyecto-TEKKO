# Proyecto TEKKO ONE

Monorepo técnico y de software propio para la consola **TEKKO ONE** (placa `GA36-MB V1.2-20260416`, userspace ARM 32-bit `armhf` Allwinner A33, GPU Mali-400, panel `640x480`, EmuELEC 4.7). Reúne el análisis de hardware/sistema, el reproductor MP3 nativo, el videojuego isométrico **Slacker U** y su motor de edición **Slacker Studio**.

> Algunas cadenas de arranque mencionan `RK3326` o `ARKOS`; se registran únicamente como texto observado de fábrica y no como identificación confirmada del SoC ni del userspace.

## Componentes del repositorio

| Carpeta | Propósito | Estado |
|---|---|---|
| [`docs/`](docs/MEMORIA_TECNICA_IA.md) | Auditoría de hardware, arranque, particiones (`p1..p8`), `SYSTEM`, emulación y recuperación | Vigente |
| [`reproductor-mp3/`](reproductor-mp3/README.md) | Reproductor MP3 nativo (`v4` actual, `v3` estable anterior, `v1` rollback) para Ports | Validado en consola |
| [`slacker-u/`](slacker-u/README.md) | Videojuego isométrico universitario **Slacker U** (Windows `Tkinter/PIL` + TEKKO ONE `libSDL2`) | Cap. 1 activo (PC / listo para port) |
| [`slacker-studio/`](slacker-studio/README.md) | **Slacker Studio**: motor de edición web local de pixel art modular (`40x72`, 42 colores) y editor de salas isométricas | Activo y sincronizado con `slacker-u/` |
| [`tests/`](tests/) | Pruebas unitarias de reproductores MP3, símbolos SDL opcionales y configuración de consola | Automatizado (`unittest`) |
| [`archivo/`](archivo/hola-mundo-tekko/README.md) | Pruebas históricas aisladas (`hola-mundo-tekko`) | Archivado |

## Documentación técnica (TEKKO ONE)

- [Memoria técnica operativa](docs/MEMORIA_TECNICA_IA.md): hardware de audio/video validado, controles físicos (`micro_gamepad`), flujo de despliegue, arquitectura y cautelas de Git.
- [Mapa rápido del proyecto](contexto_proyecto.md): índice compacto de componentes, entradas clave y convenciones.
- [Guía de restauración y migración](docs/GUIA_RESTAURACION_Y_MIGRACION.md): rollback del reproductor, clonación preventiva de microSD y reconstrucción sobre firmware compatible.
- [Arquitectura y acceso físico](docs/ARQUITECTURA_Y_ACCESO_TEKKO.md): auditoría de solo lectura de la tarjeta conectada, procedimiento Windows/WSL2, particiones, arranque, servicios y stack MP3.
- [Análisis técnico del arranque](docs/analisis-arranque-tekko.md): identificación del sistema, mapa de particiones, cadena de inicio y límites físicos (FN/TF2).
- [Hallazgos de personalización](docs/HALLAZGOS-PERSONALIZACION.md): pruebas de tema, bootlogo, iconos y pantallas de carga.
- [Imágenes de arranque](docs/IMAGENES_DE_ARRANQUE.md): `bootlogo.bmp` (primera imagen) y `SYSTEM` (segunda imagen), pruebas en consola y respaldo.
- [Partición Linux (`p8`)](docs/PARTICION_LINUX.md): inventario de `/storage`.
- [`SYSTEM` (SquashFS)](docs/SYSTEM.md): sistema raíz de solo lectura, cuentas, servicios `udt` y auditoría de seguridad.
- [Uso de la consola y emuladores](docs/USO-Y-EMULACION.md): menús confirmados, PSP, GBA, SNES, Nintendo DS (DraStic y mapeo por juego), PlayStation y límites de Dreamcast.
- [Registro de cambios](CHANGELOG.md): historial cronológico de hitos y cambios.

## Reproductor MP3 — línea Ports

[`reproductor-mp3/`](reproductor-mp3/README.md) mantiene la línea aislada del reproductor nativo:
- **Reproductor v4** ([notas](reproductor-mp3/reproductor-v4-README.md)): validado en consola física con Parche Audio v3.1, volumen unificado `0–100%`, modo ahorro de pantalla (`X >= 0.7 s`), carátulas (`libturbojpeg`/`libpng16`), interfaz homologada y `Start=9`.
- **Reproductor v3** ([notas](reproductor-mp3/reproductor-v3-README.md)): versión estable anterior conservada intacta.
- **Reproductor v1** ([notas](reproductor-mp3/reproductor-v1-README.md)): punto de reversión validado en hardware.
- Experimentos y sondas anteriores: [`reproductor-mp3/archivo/`](reproductor-mp3/archivo/README.md).

## Slacker U y Slacker Studio

- **[`slacker-u/`](slacker-u/README.md):** comedia universitaria isométrica 2D inspirada en *Crazy Campus* (DS/mobile) con motor modular propio en Python (sin dependencias pesadas), compatible con **Windows** (`Tkinter/PIL`) y **TEKKO ONE** (`640x480`, `libSDL2` 2.0.9). Se mantiene aislada para poder copiarse directamente a `ports_scripts/slacker-u/` en la consola. Consulta la [ruta de diseño](slacker-u/RUTA_DISENO.md) para el arco de capítulos y mecánicas.
- **[`slacker-studio/`](slacker-studio/README.md):** motor de edición local (servidor HTTP + interfaz web HTML/Canvas) para editar sprites modulares por capas (`40x72`, bustos `96x112`, minis `12x14`), muebles isométricos y distribución/colisiones de salas (`rooms.json`), con exportación directa a `slacker-u/slacker_u/data/modular_chars.json`.

## Alcance y seguridad

Este repositorio contiene código propio y documentación técnica; **no** incluye firmware instalable, imágenes de disco, volcados, ROMs, BIOS, MP3, logs privados ni credenciales. Cualquier prueba en la consola debe hacerse sobre una tarjeta de trabajo manteniendo intactas la tarjeta original y su respaldo.
