# Registro de cambios

## 2026-12-19 — Partición Linux

- El usuario confirmó en consola que la homologación visual se ve bien. La pantalla de carga al abrir un juego es una imagen fija.
- Se documentó p8, la partición ext4 montada como `/storage`, en `docs/PARTICION_LINUX.md`. La lectura corresponde al volcado del 2026-12-19 a las 11:53. La tarjeta no estaba conectada al redactar la nota.
- `SYSTEM` no se exploró en esta pasada.

## 2026-12-19 — Homologación visual

- El usuario confirmó que los iconos de batería ya se ven y que el arranque con la segunda imagen `Modificada` quedó bien.
- Los BMP de `E:\bat` se homologaron al fondo y al verde del bootlogo oscuro. La copia anterior quedó fuera del repositorio.
- `F:\launchimages` dejó las pantallas de prueba `SEGUNDA IMAGEN` y pasó a versiones oscuras del arte JEBES de carga.
- La pantalla R36S al abrir un juego corresponde a `/storage/.config/splash/loading-game.png`. Se sustituyó por una pantalla TEKKO `Cargando` con los colores del tema oscuro. La relectura de storage coincidió con la imagen preparada. `SYSTEM` conservó la segunda imagen `Modificada`.
- El aviso de batería baja `/flash/low_pwr.bmp` también se homologó a esos colores. La relectura de ARKOS coincidió con la partición preparada.
- `F:\options` conservaba `Hola_Mundo.sh` y `hola_mundo_armhf`. Se movieron a `F:\archivo-ports\20261219-homologacion\options`.

## 2026-12-19 — Imágenes de arranque

- La primera imagen de encendido es `bootlogo.bmp` en la partición `Volumn`. El usuario confirmó el cambio a modo oscuro.
- La segunda imagen es `/usr/config/splash/splash-1080.raw` dentro de `SYSTEM`. La muestra `show-version.service` mediante `/usr/bin/lsb_release` y `ffplay`.
- El usuario confirmó en consola la pantalla verde de prueba. `F:\launchimages` y los PNG de splash no son esa segunda pantalla.
- Después se escribió una segunda imagen TEKKO con el subtítulo `Modificada` y los colores del bootlogo oscuro. El usuario confirmó que funciona y que el sistema arranca.
- El arranque se respalda leyendo y verificando los primeros `1732268032` bytes, fuera de este repositorio. El detalle está en `docs/IMAGENES_DE_ARRANQUE.md`.

## 2026-12-19 — Ports: solo el reproductor MP3 actual

- El usuario aprobó en consola el reinicio de pista, el temporizador y el volumen de v3.
- En la microSD de trabajo, `ports_scripts` deja visible Reproductor MP3, Stardew Valley y el diagnóstico FN. Hola Mundo, Hola Audio, v1 y v2 se movieron a `F:\archivo-ports\`.
- El nombre de Stardew Valley en el listado de Ports pasó de caracteres chinos a `Stardew Valley`. El último arranque registrado falló: el log dice `cannot execute binary file: Exec format error` al lanzar Mono aarch64 en este userspace ARM de 32 bits.
- Hola Mundo quedó archivado en `archivo/hola-mundo-tekko/`.

## 2026-12-19 — Reproductor MP3 v3: reinicio, temporizador y archivo de pruebas

- En Ahora suena, Select reinicia la pista actual. En la biblioteca, Select sigue abriendo Ahora suena.
- Y corto cicla la repetición. Y mantenido cicla el temporizador 15/30/60 minutos y OFF; al cumplirse se detiene la reproducción y la app sigue abierta.
- La versión actual documentada es v3. v1 permanece como punto de reversión validado en hardware.
- Hola Audio, las sondas de audio, `play.sh` y v2 quedaron en `reproductor-mp3/archivo/`. El archivo del repositorio no borra esas apps de la microSD.

## 2026-12-18 — Reproductor MP3 v3

- Se añade `reproductor-v3` como aplicación Ports aislada: biblioteca por carpetas, vista ahora suena, progreso, búsqueda, shuffle/repetición y lectura ID3.
- Se conservan Hola Audio, v1 y v2. La v3 reutiliza la ruta SDL2_mixer y la receta ALSA temporal ya usadas por el reproductor validado.
- La v3 queda pendiente de prueba física en la microSD de trabajo.
- Tras la primera prueba en consola: la vista ahora suena deja de consultar duración/posición del mixer en cada frame, el volumen de sesión se reaplica a 10% si SDL lo deja en 0%, y arriba/abajo quedan como subir/bajar volumen.
- Tras la segunda prueba: el volumen de la app deja de quedarse en 14% porque el siguiente paso parte del nivel pedido, no de la lectura redondeada de ALSA. Reseleccionar la pista actual abre Ahora suena sin reiniciarla. Esa vista añade estado en español, tiempo restante, siguiente pista y sincronía con los botones físicos de volumen.

## 2026-12-15 — Separación del prototipo MP3

- Se mantiene la documentación de análisis del arranque y personalización como parte general del proyecto.
- Se documenta `reproductor-mp3/` como línea experimental separada y en pausa (IATUS); no se presenta como reproductor funcional.
- Se resguardaron los prototipos y pruebas locales anteriores en la rama `backup-pruebas`.

## 2026-12-12 — Uso de la consola y emuladores

- Se documentó lo confirmado en la microSD de pruebas: menús para borrar un juego, atajos dentro del juego, PSP, GBA en gpSP, Super Nintendo y el arranque de Nintendo DS con DraStic.
- Se dejó constancia de que el perfil de DraStic leído en la copia del 3 de diciembre ya es el ligero. El usuario confirmó la tapa en el clic del stick derecho y que, tras quitar Swap Orientation B, ese clic ya no cambia las pantallas.
- En esa fecha los iconos de batería todavía no se habían visto en la consola. El tema que carga se conserva.
- Si el mapeo de DraStic queda inservible, se documentó apagar y restaurar solo `drastic.cfg` desde una copia buena. La entrada de restaurar DraStic que muestran otros R36S no está en Options.
- Se anotó el formato de PlayStation que arranca, la limpieza de carpetas duplicadas y que Dreamcast no inicia sin sus archivos de sistema, sin indicar dónde conseguirlos.
- Se precisó que el userspace de esta unidad es Allwinner A33. Las referencias a RK3326 en el arranque se conservan como cadenas observadas, no como identificación confirmada del SoC.

## 2026-12-11 — Limpieza documental para GitHub

- Se reorganizó el contenido como documentación del análisis de TEKKO ONE, con un README de entrada y documentos separados para análisis técnico y hallazgos de personalización.
- Se consolidaron resultados verificados y límites del análisis: hashes idénticos de las imágenes, identificación de EmuELEC, disposición observada de particiones, secuencia de montaje, dudas sobre `sunxi_flash`, FN y TF2, además de resultados de pruebas comunicados por el usuario.
- Se retiraron del árbol de publicación la extracción del firmware y el sistema de archivos, copias de imágenes SquashFS/ramdisk, temas y recursos gráficos, fuentes, archivos de audio del usuario, respaldos, vistas previas y reportes auxiliares ligados a la tarjeta personal.
- Se dejó constancia de que no se modificó ni se subió ninguna imagen fuente y de que los resultados de hardware comunicados no equivalen a pruebas reproducibles incluidas en este repositorio.
- Se añadió `.gitignore` para evitar incorporar accidentalmente imágenes de disco, extracciones, medios personales y archivos generados en cambios posteriores.

La limpieza de archivos del repositorio no elimina ni modifica las fuentes que el usuario conserva fuera de este repositorio.
