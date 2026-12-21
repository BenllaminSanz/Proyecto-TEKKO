# Reproductores MP3 — TEKKO ONE

Línea aislada de aplicaciones Ports. La versión actual de trabajo es **Reproductor MP3 v3**. El punto de reversión validado en hardware sigue siendo **Reproductor MP3 v1**.

## Versión actual

- [Reproductor MP3 v3](reproductor-v3-README.md): biblioteca por carpetas, Ahora suena, progreso, búsqueda, shuffle/repetición, reinicio de pista y temporizador.
- Archivos: `reproductor-v3.py`, `reproductor-v3-launcher.sh`, `reproductor-v3-entry.xml`.
- En la microSD de trabajo: `ports_scripts/reproductor-v3/`.
- El usuario confirmó en consola que v3 funciona, incluidos el reinicio, el temporizador y el volumen. En la tarjeta de trabajo, Ports muestra solo esta versión de MP3.

## Punto de reversión

- [Reproductor MP3 v1](reproductor-v1-README.md): audio SDL2_mixer, controles y restauración ALSA confirmados en hardware.
- No sustituir v1 al instalar o probar v3.
- Los archivos v1 de este directorio conservan el nombre `reproductor-v1`, aunque algunas notas internas todavía digan v2.

## Archivo de pruebas

Las versiones de prueba quedaron en [`archivo/`](archivo/README.md):

- Hola Audio y sus notas de diagnóstico
- sondas `probar-audio-sdl.sh` y `probe_sdl_mixer.py`
- `play.sh` de la ruta `mpg123`, que no produjo audio
- Reproductor MP3 v2

Esas copias se conservan para consulta. No son la versión actual ni el rollback recomendado.

## Instalación

Anexar solo el fragmento XML de la app elegida al `gamelist.xml` de Ports. No reemplazar el `gamelist.xml` completo, ni v1, ni las entradas ya instaladas en la tarjeta.
