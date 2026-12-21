# Archivo de versiones de prueba

Esta carpeta guarda las pruebas anteriores del reproductor MP3. Se conservan para consulta y diagnóstico. La versión actual del repositorio es `reproductor-v3`. El rollback validado en hardware es `reproductor-v1`.

| Pieza | Motivo del archivo |
|---|---|
| `hola-audio.*` y `hola-audio-README.md` | PoC de diagnóstico SDL2_mixer |
| `test-mp3-README.txt` | Nota de la pista de prueba de Hola Audio |
| `probar-audio-sdl.sh`, `probe_sdl_mixer.py` | Sondas previas de audio |
| `play.sh` | Ruta `mpg123`; decodificaba, pero ALSA devolvió `rc=133` y no hubo audio |
| `reproductor-v2.*` | UI intermedia; no sustituye a v1 ni a v3 |

En la microSD de trabajo pueden seguir instaladas las carpetas `ports_scripts/hola-audio/` y `ports_scripts/reproductor-v2/`. Este archivo del repositorio no las borra de la tarjeta.

Si hace falta reinstalar una prueba, copiar desde aquí a su carpeta Ports original y anexar solo su fragmento XML. No reemplazar `gamelist.xml` completo.
