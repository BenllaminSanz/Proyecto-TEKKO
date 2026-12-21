# Reproductor MP3 v2 para TEKKO ONE

**Archivo de prueba.** Esta versión quedó en `reproductor-mp3/archivo/`. La versión actual es v3 y el rollback validado es v1.

Esta versión se instala junto a `reproductor-v1`: no reemplaza el punto de control v1. Utiliza la reproducción SDL2/SDL2_mixer probada en hardware.

## Controles

- Cruceta raw: 13 arriba, 14 abajo, 15 izquierda, 16 derecha. El eje analógico 1 queda como respaldo vertical. En la primera prueba, cada pulsación raw 13–16 se registra como `DPAD_CONFIRM` para comprobar el mapeo real.
- Izquierda sube `Master` +5%; derecha lo baja −5%. Límites 5–80%, con lectura de vuelta.
- X (raw 2) o Y (raw 3) alterna `SEQ`/`SHUFFLE`; el modo actual avanza automáticamente al terminar cada pista.
- A pausa/reanuda; L1/R1 cambia pista; B o Start sale.
- La pantalla 640×480 muestra pista actual/total, estado, Master y modo; lista centrada de hasta 12 canciones visibles y títulos sin sufijos de calidad comunes.

## Audio y restauración

El launcher aplica solo durante esta sesión la ruta de altavoces SDL ya probada: captura Master, `Speaker Function`, salidas de altavoz, verifica lecturas, limita el volumen de inicio a 10% y restaura los valores capturados al salir (incluidos cierres normales/señales; un corte de energía no permite ejecutar restauración). La v2 modifica solo Master durante la reproducción y restaura el resto de controles de ALSA mediante el launcher. Comprobar tras salir que el menú vuelve a reproducir audio.

## Instalación

Archivos aislados bajo `ports_scripts/reproductor-v2/`; el fragmento XML se agrega a la lista Ports existente. `reproductor-v1`, Hola Audio y las demás entradas no se sustituyen.
