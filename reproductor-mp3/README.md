# Prototipo propio de reproductor MP3 TEKKO ONE

> **Estado: en pausa (IATUS).** Este directorio es una línea experimental separada del proyecto general. No es un reproductor funcional listo para instalar: la ruta SDL2_mixer no se ha compilado ni probado en la consola, y el reproductor anterior con `mpg123` falló al escribir audio. No se recomienda ejecutar pruebas de reproducción hasta retomar el diagnóstico.

## Diagnóstico del fallo

El `play.sh` y `play.log` adjuntos muestran que `mpg123` sí abre la canción y reconoce sus metadatos y formato, pero falla al escribir el audio:

```text
Error in writing audio ... (Success?)!
Deep trouble! Cannot flush to my output anymore!
mpg123_rc=133
```

También aparece `aplay: ... write error: Input/output error`. El problema observado es la **salida ALSA/dispositivo de audio**, no una canción mal seleccionada ni prueba de MP3 corrupto. El script antiguo cambia `Speaker Function` y activa/silencia controles según `h2w`; el registro muestra esa ruta ambigua y luego el error persiste. No se debe seguir probando ese script: la estática y el bloqueo de imagen coinciden con el fallo del proceso de audio.

### Diagnóstico actualizado

El informe nuevo confirma que el MP3 decodifica sin errores (`decode_test_rc=0`), hay una sola tarjeta ALSA (`audiocodec`) y un solo PCM de reproducción (`SUNXI-CODEC`, tarjeta 0/dispositivo 0). `aplay -L` anuncia `sysdefault:CARD=audiocodec`; no lista un PCM genérico `default`. El mezclador leído durante el diagnóstico muestra `Master` en 0 %, `Speaker Function` en `spk`, `Audio speaker out` apagado y `Audio speaker out left` apagado. No hay un estado PCM ocupado en esa instantánea.

La ejecución más reciente confirma que `amixer sset` en la tarjeta 0 sí funcionó: `Master` llegó a 10 % y ambas salidas de altavoz quedaron encendidas durante el intento. Aun así, `mpg123` volvió a fallar al escribir en ALSA (`wrote only 3584 of 4608`, código 133). Al salir, el script restauró `Master` a 0 % y apagó las salidas. Por tanto, el cambio de mezclador no soluciona el error de salida, incluso con el PCM directo `hw:0,0`. **Esta variante no es una solución funcional y no se deben hacer más pruebas de reproducción con ella.**

## Resultado de `mpg123`

- Última prueba: mixer verificado a 10 % y salidas encendidas; el PCM `hw:0,0` siguió fallando con código 133.
- El script restaura los controles, pero se conserva solo como artefacto de diagnóstico/referencia; no instalar ni volver a probar hasta cambiar de enfoque.
- Si se selecciona el marcador `00_DIAGNOSTICO_AUDIO.mp3`, sale sin reproducirlo; tampoco lo incluye en la lista de canciones.
- Conserva la lista de canciones, teclas de mpg123/gptokeyb y un log con el código de salida.
- Si la salida vuelve a fallar, muestra el código y termina en vez de aparentar que reproduce.

Archivo listo para probar: [`play.sh`](play.sh).

## Nueva vía: SDL2_mixer

La imagen examinada contiene `libSDL2`, `libSDL2_mixer` y `libmpg123`. Para dejar de depender del ejecutable `mpg123`, este repositorio incorpora un prototipo en C que usa SDL2_mixer para abrir el dispositivo y decodificar/reproducir una sola pista durante un máximo de cinco segundos. Incluye el lanzador `play.sh` y el controlador de prueba `probar-audio-sdl.sh`; no constituyen todavía el reproductor completo.

### Compilación

El host de esta sesión no tiene un compilador cruzado ARM ni un sysroot de desarrollo, y el listado de la imagen muestra bibliotecas compartidas, no cabeceras. `probe_sdl_mixer.py` compila el prototipo cuando se le proporciona un sysroot y un compilador ARM compatibles:

```sh
python3 probe_sdl_mixer.py --sysroot /ruta/al/sysroot --cc arm-linux-gnueabihf-gcc --output sdl-audio-probe
```

La arquitectura/ABI del ejecutable debe coincidir con la imagen. La función del script es construir un binario de prueba; **aún no se ha podido compilar aquí ni ejecutar en la consola**.

### Prueba cuando haya binario compatible

1. Usa solo la microSD de pruebas y conserva `play.sh.antes-de-corregir`.
2. Copia `play.sh`, `probar-audio-sdl.sh` y el ejecutable `sdl-audio-probe` a `F:\music`, conservando los MP3 y `mpg123.gptk`.
3. El lanzador que ya ejecuta **Música** debe apuntar a `/storage/roms/music/play.sh`. No se reemplaza `mpg123` ni se modifican particiones de arranque.
4. Antes de la prueba, baja el volumen físico al mínimo si existe. Selecciona una canción una sola vez. El prototipo verifica `Master` a 10 %, enciende temporalmente los altavoces y restaura los valores tras el test, que dura como máximo cinco segundos.
5. Si hay estática, congelamiento, pantalla negra o silencio, apaga y no repitas. Comparte `F:\music\sdl-audio-probe.log`; para volver atrás restaura el script guardado. **No pruebes con el binario de esta arquitectura sin verificar que es compatible.**

## Límite de la corrección

La interfaz completa con lista navegable, pausa, anterior/siguiente y volumen queda pendiente. Primero necesitamos que el prototipo SDL2_mixer abra el dispositivo y entregue sonido en esta consola. No se atribuye que usar SDL por sí solo arregle el driver: es una hipótesis distinta que hay que validar con la prueba mínima antes de construir la aplicación.
