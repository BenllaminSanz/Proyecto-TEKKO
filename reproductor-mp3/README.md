# Reproductores MP3 — TEKKO ONE

Línea aislada de aplicaciones Ports. **Reproductor MP3 v4** está completamente confirmado en consola física (audio Parche v3.1, volumen unificado `0–100%`, ahorro de pantalla con `X >= 0.7 s`, carátulas `libturbojpeg`/`libpng16` y `Start=9`). **Reproductor MP3 v3** se conserva intacta como versión estable anterior y el punto de reversión validado en hardware sigue siendo **Reproductor MP3 v1**.

## Versión actual confirmada

- [Reproductor MP3 v4](reproductor-v4-README.md): volumen unificado `0–100%` (`raw 0..48`), integración con Parche Audio v3.1, ahorro de pantalla manteniendo `X >= 0.7 s`, carátulas decodificadas con `libturbojpeg`/`libpng16`, interfaz homologada y `Start=9`. L2=6 y R2=7 siguen sin asignar.
- Archivos: `reproductor-v4.py`, `reproductor-v4-launcher.sh`, `reproductor-v4-entry.xml`.
- Confirmada en consola física TEKKO ONE (incluyendo carátulas y ahorro de pantalla). No sustituye a v3. Al abrir, v4 escribe `contexto-consola.log` y `reproductor-v4-contexto.log`.

## Versión estable anterior

- [Reproductor MP3 v3](reproductor-v3-README.md): biblioteca por carpetas, Ahora suena, progreso, búsqueda, shuffle/repetición, reinicio de pista y temporizador.
- Archivos: `reproductor-v3.py`, `reproductor-v3-launcher.sh`, `reproductor-v3-entry.xml`.
- En la microSD de trabajo: `ports_scripts/reproductor-v3/`.
- Se conserva intacta como respaldo funcional anterior (sin modificar).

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
