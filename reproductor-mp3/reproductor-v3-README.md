# Reproductor MP3 v3 para TEKKO ONE

Versión actual del reproductor nativo Ports. Conserva la ruta de audio ya validada en hardware: SDL2 + SDL2_mixer por `ctypes`, joystick raw `micro_gamepad` y launcher ALSA temporal. El punto de reversión sigue siendo v1. Las pruebas anteriores están en [`archivo/`](archivo/README.md).

**Estado:** el usuario probó y aprobó esta versión en consola, incluidos el reinicio de pista, el temporizador y el volumen. En la microSD de trabajo, Ports muestra esta versión como **Reproductor MP3**.

## Qué hace

- Biblioteca por carpetas, con entrada `[TODAS LAS PISTAS]`.
- Vista **Ahora suena**: título, artista y álbum si el MP3 trae ID3; si no, el nombre de archivo. Muestra estado en español, tiempo restante, siguiente pista, volumen pedido y temporizador si está activo.
- Barra de progreso y tiempos, calculados en la app. En esta consola, consultar `Mix_GetMusicPosition` / `Mix_MusicDuration` durante la reproducción provoca underruns de ALSA.
- El volumen de la app avanza por el nivel pedido (10, 15, 20… hasta 80). En este códec, pedir 15% puede leerse como 14%; la app no usa esa lectura para el siguiente paso. Los botones físicos de volumen siguen mandando y la pantalla se sincroniza con ellos.
- Si la pista actual está en reproducción o pausa, A o derecha en la lista abre Ahora suena y no la reinicia.
- En Ahora suena, **Select** reinicia la pista actual desde el principio.
- **Y** corto cicla repetición `OFF` / `ALL` / `ONE`. **Y** mantenido unos 0,7 s cicla el temporizador `OFF` / `15` / `30` / `60` minutos. Al cumplirse, se detiene la reproducción y la app permanece abierta.
- Búsqueda ±10 s con izquierda/derecha en Ahora suena, si existe `Mix_SetMusicPosition`.
- Shuffle con X.
- Recuerda carpeta, pista, vista y modos en `reproductor-v3.state.json` junto a la app. No guarda el volumen global ni el temporizador.
- Al abrir, reanuda la última pista si sigue existiendo; si no, espera en la biblioteca.

## Controles confirmados

| Control | Biblioteca | Ahora suena |
|---|---|---|
| Cruceta arriba/abajo o eje 1 | Navegar | Arriba sube volumen, abajo lo baja, pasos de 5% (5–80%) |
| Cruceta izquierda | Subir carpeta; en la raíz baja volumen | Retroceder 10 s |
| Cruceta derecha | Entrar / reproducir | Avanzar 10 s |
| A | Abrir carpeta o reproducir pista | Pausa / reanudar |
| B | Atrás; en la raíz sale | Volver a biblioteca |
| Start | Salir | Salir |
| Select | Ir a Ahora suena si hay pista | Reiniciar la pista actual |
| X | Shuffle | Shuffle |
| Y corto | Ciclar repetición | Ciclar repetición |
| Y mantenido | Ciclar temporizador 15/30/60/OFF | Ciclar temporizador 15/30/60/OFF |
| L1 / R1 | Pista anterior / siguiente | Pista anterior / siguiente |

Los índices raw siguen el mapa ya observado: A=0, B=1, X=2, Y=3, L1=4, R1=5, Start=6, Select=8, cruceta 13–16. Cualquier otro botón se registra como `UNMAPPED`. No se asignan L2/R2 porque esos índices no están confirmados en el log del reproductor.

## Audio y restauración

El launcher aplica solo durante esta sesión la receta ya probada: captura Master y salidas de altavoz, deja Master en 10%, verifica lecturas y restaura al salir. No toca auriculares ni EmulationStation. Un corte de energía no puede garantizar esa restauración.

## Instalación

Archivos aislados bajo `ports_scripts/reproductor-v3/`. Anexar `reproductor-v3-entry.xml` al `gamelist.xml` de Ports existente. No sustituir v1 ni el `gamelist.xml` completo.

Log: `F:\ports_scripts\reproductor-v3\reproductor-v3.log`.

## Prueba en consola

El usuario aprobó en consola el reinicio de pista, el temporizador, el volumen y el resto de la v3. Esta es la versión que queda visible en Ports.
