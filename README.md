# Proyecto TEKKO ONE

Repositorio del proyecto TEKKO ONE. La documentación general sobre el dispositivo y sus personalizaciones se mantiene separada del prototipo de reproductor MP3, que está **en pausa (IATUS)** y no se considera funcional ni listo para instalar.

## Proyecto general

- [Análisis técnico del arranque](analisis-arranque-tekko.md): identificación del sistema, mapa de particiones, cadena de inicio, hallazgos sobre FN/TF2 y recomendaciones seguras.
- [Hallazgos de personalización](docs/HALLAZGOS-PERSONALIZACION.md): pruebas de tema, bootlogo, iconos y pantallas de carga, con sus límites y resultados comunicados.
- [Registro de cambios](CHANGELOG.md): historial de la organización documental.

## Prototipo MP3 — en pausa (IATUS)

El directorio [`reproductor-mp3/`](reproductor-mp3/README.md) queda aislado como línea experimental independiente. El prototipo SDL2_mixer no se ha compilado ni validado en la consola; la variante anterior basada en `mpg123` falló al escribir audio. No instalarlo ni tratarlo como solución funcional hasta que se reanuden y documenten las pruebas.

## Alcance y seguridad

Este repositorio contiene documentación y código fuente de prototipos, no un firmware instalable ni una imagen de tarjeta. No contiene ROMs, BIOS, música personal, imágenes de disco ni binarios para flashear. Las pruebas en el dispositivo deben hacerse en una tarjeta de trabajo, manteniendo intacta la tarjeta original y sus respaldos. No flashear cargadores de otros modelos.
