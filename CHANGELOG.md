# Registro de cambios

## 2026-12-29 — Integración de Slacker Studio, Slacker U modular y homologación documental

- **Motor de edición integrado (`slacker-studio/`):**
  - Integrado el Estudio Unificado de Pixel Art Modular y Editor de Salas Isométricas en `slacker-studio/` (scripts Python, `room_editor.js`, `modules/`, `furniture/`, `recipes/`, paleta oficial de 42 colores en `fase0_base/` y referencias `gen2_hijo2_base/`).
  - Eliminadas rutas locales absolutas en todos los scripts y `.bat` (`abrir-editor.bat`, `sincronizar-juego.bat`, `export_to_game.py`, `studio_catalog.py`, `char_history.py`, `build_*.py` y `_sync_modular_assets_if_needed` en `slacker-u/slacker-u.py`) para operar 100% con rutas relativas al repositorio.
  - Excluidos en `.gitignore` los artefactos locales regenerables (`editor_*.html`, `backups/`, `history/`, `validation/`, `assembled/`).
- **Slacker U (`slacker-u/`):**
  - Consolidada la arquitectura modular de `slacker_u/` (`engine.py` y `pixel_art.py` como fachadas sobre `constants.py`, `world.py`, `inventory.py`, `minigames.py`, `menus.py`, `saves.py`, `render_*`, `art_*` y `ui_font.py`) junto con el catálogo de sprites modulares `data/modular_chars.json`.
  - Mantenida la carpeta `slacker-u/` autocontenida para despliegue limpio en `ports_scripts/slacker-u/` en la consola TEKKO ONE.
- **Homologación documental y privacidad:**
  - Actualizados `README.md`, `slacker-u/README.md`, `docs/MEMORIA_TECNICA_IA.md` y creado `slacker-studio/README.md`.
  - Reemplazado `contexto_proyecto.md` (volcado histórico con rutas privadas y codificación rota) por un mapa compacto y limpio del monorepo.
  - Integración de la rama `feat/mp3-v2-ui` en `main` para publicar el estado unificado en GitHub.

## 2026-12-28 — Reproductor MP3 v4 confirmado con carátulas, guía DraStic y estado de hardware

- **Reproductor MP3 v4 confirmado al completo en consola física TEKKO ONE:**
  - Confirmadas visualmente las **carátulas** decodificadas con `libturbojpeg`/`libpng16`, el **modo ahorro de pantalla** manteniendo `X >= 0.7 s`, el audio con Parche Audio v3.1 y el volumen unificado `0–100%` (`raw 0..48`).
  - Corregido `BTN_START = 9` en `reproductor-v4.py` (`L2=6` y `R2=7` sin asignar) y alineadas las pruebas en `tests/test_reproductor_v4.py` y `tests/test_consola_tekko.py` (sin tocar `reproductor-v3` ni `reproductor-v1`).
  - Actualizados `reproductor-mp3/reproductor-v4-README.md`, `reproductor-mp3/README.md`, `README.md`, `contexto_proyecto.md` y `docs/MEMORIA_TECNICA_IA.md`.
- **DraStic (Nintendo DS):**
  - Probada la variante con `Swap Screens` en `L2`: los botones responden bien, pero deja sin mapear el clic del lápiz táctil.
  - Decisión vigente: conservar/volver al **mapeo base original** (con clic táctil en `L2`) y documentada en `docs/USO-Y-EMULACION.md` la guía paso a paso (`Configure Controls -> Extra Controls`, `Save for current game`) para reasignar el cambio de pantalla por juego sin romper el mapeo.
- **Estado de hardware y pendientes:**
  - La microSD `F:` ya no reporta `HealthStatus: Warning` en Windows (`chkdsk` limpio); el respaldo completo queda diferido como tarea preventiva.
  - Botón **FN** descartado definitivamente por ausencia de señal eléctrica en PCB `GA36-MB V1.2`.
  - Stardew Valley (requiere Mono `armhf` 32-bit) y Dreamcast (faltan `dc_boot.bin` y `dc_flash.bin`) se mantienen como pendientes de baja prioridad.
  - `slacker-u` (Cap. 1) sigue en pruebas locales en Windows fuera de este commit.

## 2026-12-27 — Reproductor MP3 v4: audio v3.1, volumen unificado, ahorro de pantalla y diagnóstico SD

- **Confirmado en consola física TEKKO ONE (`reproductor-v4`):**
  - **Parche Audio v3.1 y transición de altavoz:** sin transición real en `Speaker Function` (`headset -> spk`), el códec Allwinner A33 mantenía la bocina muda al abrir v4 y al volver a EmulationStation. Se resolvió con `prime_audio_route()` en `reproductor-v4.py` (tras `Mix_OpenAudio()`) y `prime_route_from_h2w` + re-disparo desacoplado (`sleep 0.8`) en `reproductor-v4-launcher.sh`, alineando `headset -> spk` para `h2w` `1|2` y `headset` para `0` sin tocar los 4 switches ALSA.
  - **Volumen unificado (`0–100%` -> `raw 0..48`):** escala alineada con `/storage/.config/tekko-audio-vol.sh` y `/run/tekko-audio.target`, lectura/escritura directa en `raw`, sincronización cada `0.5 s` con botones físicos `Vol+/Vol-`, etiqueta `VOL 0% MUTE` en `0%` y conservación del ajuste por cruceta.
  - **Modo ahorro de pantalla:** mantener `X` (`>= 0.7 s`) apaga `/sys/devices/virtual/disp/disp/attr/lcd_bl` (`0`), pausa el renderizado SDL y espacia el bucle a `60 ms` manteniendo la música activa; toque corto `X` mantiene Shuffle. Cualquier botón despierta restaurando el brillo previo (absorbiendo ese primer toque), con doble red de seguridad al salir en `finally:` y en `restore_mixer()`.
- **Verificado en host y tarjeta de trabajo:**
  - `fsutil dirty query F:` reportó bit sucio activo bajo `HealthStatus: Warning`, pero `chkdsk F:` en solo lectura (46,193 archivos y 1,477 carpetas) finalizó 100% limpio sin errores.
  - Suite completa `42/42` OK (`py_compile`, `bash -n` en WSL y `unittest`, incluidos `test_reproductor_v4.py` y `test_consola_tekko.py`).
- **Pendiente en consola física:** confirmar carátula decodificada con `libturbojpeg`/`libpng16`, mapeo de DraStic (`L2` Swap Screens y vista solo pantalla inferior), Stardew Valley (armhf) y Dreamcast (sin BIOS).

## 2026-12-26 — Reproductor MP3 v4 de prueba

- Se añade `reproductor-v4` sin sustituir v3: guarda el volumen, muestra carátula ID3 o de carpeta y usa los colores de la consola.
- L2/R2 siguen sin asignar.
- El usuario probó v4 en consola y la dio por buena. No vio carátula: `SDL2_image` no cargó porque faltaba `SDL_RWseek`. Se cargan las bibliotecas SDL con símbolos globales. Falta confirmar la carátula en consola.
- La biblioteca de `F:\music` se ordenó por artista y álbum, con respaldo del listado fuera del repositorio.
- Se añadieron pruebas unitarias y de optimización del reproductor y de la consola. v4 lee solo la cabecera ID3 al sacar título, artista y álbum.
- En el userspace de la consola, `SDL2_image` no carga porque `libSDL2` no exporta `SDL_RWseek`. v4 decodifica la carátula con `libjpeg` y `libpng`, y al abrir escribe logs de contexto en su carpeta.

## 2026-12-26 — DraStic, Swap Screens en L2

- Se escribió el mapeo comentado: menú en el clic del stick izquierdo, tapa en el clic del stick derecho, R2 para ver las dos pantallas o una sola, L2 para Swap Screens.
- El toque del lápiz quedó sin botón de mando. Los sticks siguen moviendo el cursor.
- Se escribió solo el bloque de `drastic.cfg` y el tamaño del inodo. La relectura coincidió. SHA-256 `b2fcd77abb8d031fe26bf92a1682ecd804458daf318e8a13511c3537667ea07f`.
- Falta probarlo en la consola.
- El detalle está en `docs/USO-Y-EMULACION.md`.

## 2026-12-26 — Documentación al día

- Se releyó p8 después de la prueba de R2. El SHA-256 vigente es `51dcf6a274dc13f4c20a03970a6430cfd28e5afafc6be4ab9cb4604867c8bacd`. `drastic.cfg` no cambió. `SYSTEM` no cambió.
- `docs/USO-Y-EMULACION.md`, `docs/PARTICION_LINUX.md`, `docs/SYSTEM.md`, `docs/MEMORIA_TECNICA_IA.md` y `README.md` quedan alineados con ese estado.
- Siguen pendientes R2 y la pantalla de abajo, FN, Stardew Valley y Dreamcast.

## 2026-12-26 — DraStic, R2

- El usuario probó los controles y los dio por buenos, salvo R2: ese botón cambiaba las dos pantallas de vertical a horizontal.
- En `drastic.cfg`, R2 pasó de Swap Orientation A a Swap Orientation B. Swap Orientation A y Swap Screens quedaron sin asignar. La tapa, el menú y el lápiz no se cambiaron.
- La relectura de p8 coincidió con la imagen preparada. `SYSTEM` no cambió.
- El usuario probó R2: alterna entre las dos pantallas y solo la de arriba, y vuelve a las dos. No muestra la pantalla de abajo. Ese ajuste queda pendiente.

## 2026-12-26 — DraStic

- En `drastic.cfg`, Swap Orientation B del mando estaba en el clic del stick derecho, el mismo botón de la tapa.
- Se dejó esa acción sin asignar. La relectura de p8 coincidió con la imagen preparada. `SYSTEM` no cambió.
- El usuario confirmó después que los controles iban bien, salvo el comportamiento de R2.

## 2026-12-26 — Secretos en SYSTEM

- Se revisó `SYSTEM` en solo lectura, con el mismo hash `11b2a7baa04761ab40418463ef6f7cadf9dfa8f1257fde36f7d8ad85db885e2a`.
- Los servicios `udt` no traen contraseñas. No hay claves SSH ni claves VPN de esta consola.
- La identidad y la contraseña de `root` siguen en p8. No se publican.
- El detalle está en `docs/SYSTEM.md`.

## 2026-12-26 — SYSTEM

- Se leyó `SYSTEM` en la tarjeta de trabajo. El hash en vivo sigue siendo `11b2a7baa04761ab40418463ef6f7cadf9dfa8f1257fde36f7d8ad85db885e2a`.
- La raíz no trae servidor SSH. `root` tiene contraseña en `/storage/.cache/shadow`. El hash no se publica.
- Los servicios `udt` cubren batería, encendido, volumen y auriculares.
- El detalle está en `docs/SYSTEM.md`.

## 2026-12-26 — Partición Linux en vivo

- Se releyó p8 en la tarjeta de trabajo, en solo lectura. El SHA-256 actual es `f3f025af6d5ea18f12d3a8c615320f49b32da895bbf43bf52d3fb6c7b055babe`.
- La estructura, el tema `theme-JEBES-safe`, la pantalla TEKKO `Cargando`, `custom_start.sh`, DraStic y el mapa de mandos siguen iguales.
- El uso posterior cambió volumen, último sistema y algunos ajustes de RetroArch. Las tres líneas finales de `emuelec.conf` ahora empiezan por `^#`.
- `docs/PARTICION_LINUX.md` queda actualizado con esa lectura. `SYSTEM` no se exploró.

## 2026-12-19 — Partición Linux

- El usuario confirmó en consola que la homologación visual se ve bien. La pantalla de carga al abrir un juego es una imagen fija.
- Se documentó p8, la partición ext4 montada como `/storage`, en `docs/PARTICION_LINUX.md`. Esa primera nota usó el volcado del 2026-12-19 a las 11:53. La lectura vigente es la del 2026-12-26.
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
