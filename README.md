# Proyecto TEKKO ONE

Repositorio del proyecto TEKKO ONE. Documenta el análisis técnico, las pruebas de personalización y el uso de emuladores realizado por el usuario. La unidad se identifica por su placa `GA36-MB V1.2-20260416`; el userspace observado es Allwinner A33. Algunas cadenas de arranque mencionan RK3326, pero se registran como texto observado y no como identificación confirmada del SoC.

## Proyecto general

- [Arquitectura y acceso físico de la TEKKO ONE](docs/ARQUITECTURA_Y_ACCESO_TEKKO.md): auditoría de solo lectura de la tarjeta conectada, procedimiento Windows/WSL2, particiones, arranque, servicios y stack MP3. Es la referencia actualizada; el análisis histórico de abajo conserva contexto de las imágenes previas.
- [Análisis técnico del arranque](analisis-arranque-tekko.md): identificación del sistema, mapa de particiones, cadena de inicio, hallazgos sobre FN/TF2 y recomendaciones seguras.
- [Hallazgos de personalización](docs/HALLAZGOS-PERSONALIZACION.md): pruebas de tema, bootlogo, iconos y pantallas de carga, con sus límites y resultados comunicados.
- [Uso de la consola y emuladores](docs/USO-Y-EMULACION.md): menús confirmados, PSP, GBA, Super Nintendo, Nintendo DS con DraStic, formatos de PlayStation y límites de Dreamcast.
- [Registro de cambios](CHANGELOG.md): historial de la organización documental.

## Prototipo MP3 — en pausa (IATUS)

El directorio [`reproductor-mp3/`](reproductor-mp3/README.md) queda aislado como línea experimental independiente. Incluye ahora la PoC **Hola Audio** con SDL2_mixer, Python `ctypes`, estado en pantalla y controles mínimos. Aún no se ha probado en la consola: instalar únicamente en una microSD de pruebas y no tratar como reproductor validado hasta revisar su log. La variante anterior basada en `mpg123` falló al escribir audio.

## Alcance y seguridad

Este repositorio contiene informes, no un firmware instalable ni una imagen de tarjeta. Se retiraron imágenes de disco, extracción del sistema operativo, recursos de tema, respaldos y archivos personales. No contiene ROMs, BIOS, música ni binarios para flashear.

Las conclusiones distinguen entre observaciones de archivos, pruebas comunicadas por el usuario e hipótesis aún no confirmadas. Cualquier prueba en el dispositivo debe hacerse sobre una tarjeta de trabajo; conservar intactas la tarjeta original y su copia de respaldo. No flashear cargadores de otros modelos.

## Publicación

Revisar el contenido y el estado de Git antes de publicar. La rama publicada es `main`.
