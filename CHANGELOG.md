# Registro de cambios

## 2026-12-15 — Separación del prototipo MP3

- Se mantiene la documentación de análisis del arranque y personalización como parte general del proyecto.
- Se documenta `reproductor-mp3/` como línea experimental separada y en pausa (IATUS); no se presenta como reproductor funcional.
- Se resguardaron los prototipos y pruebas locales anteriores en la rama `backup-pruebas`.

## 2026-12-11 — Limpieza documental para GitHub

- Se reorganizó el contenido como documentación del análisis de TEKKO ONE, con un README de entrada y documentos separados para análisis técnico y hallazgos de personalización.
- Se consolidaron resultados verificados y límites del análisis: hashes idénticos de las imágenes, identificación de EmuELEC, disposición observada de particiones, secuencia de montaje, dudas sobre `sunxi_flash`, FN y TF2, además de resultados de pruebas comunicados por el usuario.
- Se retiraron del árbol de publicación la extracción del firmware y el sistema de archivos, copias de imágenes SquashFS/ramdisk, temas y recursos gráficos, fuentes, archivos de audio del usuario, respaldos, vistas previas y reportes auxiliares ligados a la tarjeta personal.
- Se dejó constancia de que no se modificó ni se subió ninguna imagen fuente y de que los resultados de hardware comunicados no equivalen a pruebas reproducibles incluidas en este repositorio.
- Se añadió `.gitignore` para evitar incorporar accidentalmente imágenes de disco, extracciones, medios personales y archivos generados en cambios posteriores.

La limpieza de archivos del repositorio no elimina ni modifica las fuentes que el usuario conserva fuera de este repositorio.
