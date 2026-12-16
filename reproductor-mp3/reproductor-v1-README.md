# Reproductor MP3 v2 para TEKKO ONE

## Qué contiene

- `reproductor-v1.py`: reproductor SDL2/SDL2_mixer con playlist recursiva, navegación mejorada, volumen y modo shuffle.
- `reproductor-v1-launcher.sh`: activa temporalmente la ruta ALSA del test funcional a volumen inicial bajo y restaura controles al salir.
- La app permanece en la carpeta registrada por Ports; la v2 reemplaza solo estos archivos después de respaldarlos.
- `reproductor-v1-entry.xml`: fragmento `<game>` que se anexa a `ports_scripts/gamelist.xml`.

`Hola Audio` y sus archivos permanecen separados e intactos.

## Controles

- Cruceta arriba/abajo: índices crudos 13/14 (`DPAD_UP`/`DPAD_DOWN`); se conserva el eje analógico vertical 1 como alternativa. Izquierda/derecha, índices crudos 15/16, bajan/suben volumen.
- La primera pista seleccionada empieza automáticamente al abrir la app; A (índice 0) pausa o reanuda.
- L1/R1 (índices crudos 4/5, confirmados por el log v1): pista anterior/siguiente.
- Cruceta izquierda/derecha en los índices crudos 15/16 baja/sube `Master` en pasos de 5%, limitado a 5–80%. En cada cambio se lee de vuelta y el launcher restaura el volumen guardado al salir.
- X (índice crudo 2) alterna reproducción continua/aleatoria (*shuffle*); en shuffle, R1 y el avance automático eligen otra pista aleatoria. Los botones no reconocidos quedan registrados como `UNMAPPED` con su índice.
- B índice 1 o Start índice 6: detener, cerrar SDL_mixer y volver a EmulationStation.
- Al terminar la pista, avanza a la siguiente automáticamente.

La pantalla mantiene la selección centrada en la ventana desplazable, limpia sufijos repetitivos como `(MP3_128K)`, y muestra pista/total, estado, volumen y modo. El texto bitmap evita fuentes/dependencias adicionales. En cada sesión los botones crudos desconocidos se registran como `UNMAPPED` con su índice para poder ampliar el mapeo con evidencia.

## Estado ALSA / seguridad

La auditoría describe `/storage/.config/asound.conf` como configuración persistente `default` → `hw:0,0`, `softvol` y `dmix`, pero **no documenta una política general de `alsactl` o `amixer` al iniciar emuladores**. La v2 usa una secuencia temporal solo para esta app.

El repositorio sí contiene `probar-audio-sdl.sh`, una receta local que activa `Master=10%`, `Speaker Function=spk` y las dos salidas de altavoz. No demuestra una política global de EmuELEC. La v2 la aplica temporalmente para la sesión porque el usuario confirmó que el audio sonó en hardware. Lee y verifica la ruta, limita el volumen inicial a 10% y restaura al salir los valores previos de Master y salidas de altavoz (salvo caída brusca/pérdida de energía); nunca cambia la salida de audífonos. El control in-app toca solo `Master`, en incrementos acotados de 5–80%.

## Despliegue en microSD

La v2 usa la carpeta ya registrada `F:\ports_scripts\reproductor-v1\`: respalda y reemplaza sus dos archivos (`reproductor-v1.py` y `reproductor-v1-launcher.sh`); no cambia el `gamelist.xml`, `hola-audio`, `play.sh` ni `es_systems.cfg`.

Log: `F:\ports_scripts\reproductor-v1\reproductor-v1.log`.
