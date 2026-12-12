# Proyecto TEKKO ONE

Documentación técnica del análisis de una TEKKO ONE con placa `GA36-MB V1.2-20260416`. La serigrafía y algunas cadenas de arranque dicen Rockchip RK3326; el userspace de esta unidad es Allwinner A33. También recoge las pruebas de personalización y de emuladores hechas por el usuario.

## Documentos

- [Análisis técnico de la imagen de arranque](analisis-arranque-tekko.md): identificación del sistema, mapa de particiones, cadena de inicio, hallazgos sobre FN/TF2, límites y comprobaciones seguras.
- [Hallazgos de personalización](docs/HALLAZGOS-PERSONALIZACION.md): resultado del tema JEBES, incidencia de la primera variante y estado de las pruebas posteriores.
- [Uso de la consola y emuladores](docs/USO-Y-EMULACION.md): menús confirmados, PSP, GBA, Super Nintendo, Nintendo DS con DraStic, formatos de PlayStation y límites de Dreamcast.
- [Cambios de esta limpieza](CHANGELOG.md): alcance de la depuración para publicar una versión documental.

## Alcance y seguridad

Este repositorio contiene informes, no un firmware instalable ni una imagen de tarjeta. Se retiraron imágenes de disco, extracción del sistema operativo, recursos de tema, respaldos y archivos personales. No contiene ROMs, BIOS, música ni binarios para flashear.

Las conclusiones distinguen entre observaciones de archivos, pruebas comunicadas por el usuario e hipótesis aún no confirmadas. Cualquier prueba en el dispositivo debe hacerse sobre una tarjeta de trabajo; conservar intactas la tarjeta original y su copia de respaldo. No flashear cargadores de otros modelos.

## Publicación

Revisar el contenido y el estado de Git antes de publicar. La rama publicada es `main`.
