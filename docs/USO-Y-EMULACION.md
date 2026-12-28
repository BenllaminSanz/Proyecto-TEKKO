# Uso de la consola y emuladores

Registro de uso de la microSD de pruebas de la TEKKO ONE. La tarjeta original y las imágenes de respaldo no se modificaron. Lo que el usuario confirmó en el aparato se distingue de lo leído en la partición Linux. El 2026-12-28 se cerró la prueba del mapeo de DraStic con la decisión de conservar el mapeo base original y ajustar el cambio de pantalla por juego directamente desde el menú de DraStic.

Este documento no incluye ROMs, BIOS, configuraciones completas ni archivos del sistema.

## Menús confirmados en la consola

- Pulsar abajo lanza el juego. Mantener abajo abre las opciones de ese juego: borrar el archivo, ocultarlo, editar sus datos, la carátula y las partidas.
- Select, en el listado, abre las opciones de la lista (orden, filtro y vista). No borra el juego.
- Start abre el menú del sistema: volumen, brillo, tema y Quit. Apagar se hace con Start y luego Quit.
- Arriba abre las partidas guardadas. Mantener arriba marca el juego como favorito.

Dentro de un juego que usa el hotkey de EmulationStation:

- Select + Start vuelve al menú.
- Select + R guarda el estado.
- Select + L carga el estado.

El administrador de archivos de la entrada Options abre en negro y regresa al menú. No hace falta forzarlo: borrar un juego ya se hace manteniendo abajo.

## PSP

En la partición de juegos, los perfiles que usa el lanzador SDL quedaron así, y el usuario confirmó que un juego va bien:

- 4 hilos de trabajo.
- Resolución interna 1x.
- Velocidad de CPU emulada en el valor de fábrica, sin subirla.
- Lectura de vuelta de la GPU desactivada.

El otro perfil de la misma carpeta ya estaba en 4 hilos y no se tocó.

## GBA y Super Nintendo

El usuario cambió GBA de mGBA a gpSP en Select, opciones avanzadas del sistema, y un juego corrió. Esa elección queda en el almacenamiento Linux, no en la carpeta visible de ROMs.

También cambió el emulador de Super Nintendo en la consola y confirmó que funciona. El core recompilado aparte para este A33 no se instaló: en medidas anteriores el ahorro no se veía en pantalla.

## Nintendo DS

El sistema Nintendo DS existe en la definición de EmulationStation y el usuario lo dejó fuera del carrusel. Los juegos igual arrancan. El lanzador no usa RetroArch para esa plataforma: ignora el core elegido y abre DraStic. Un zip con un solo archivo `.nds` es el formato que ya está en la tarjeta. DeSmuME y melonDS aparecen como fichas, sin biblioteca cargable. Este arranque se deja como está.

DraStic y su configuración viven en la partición Linux, no en la carpeta de ROMs que Windows muestra. En la copia del 3 de diciembre el perfil ya es el ligero:

- Salto de cuadros automático, hasta 3.
- 3D de alta resolución apagado.
- 3D en un hilo aparte.
- Reloj al ritmo de una DS.
- El marcado de bordes del 3D, apagado.
- El contador de cuadros, encendido. Apagarlo limpia la imagen y no cambia la velocidad.

Ese perfil es más ligero que el preparado para otras consolas portátiles, que vuelve a marcar los bordes y coloca las pantallas de otra forma. No se editó el archivo desde el PC. Si un juego 3D concreto va justo, el salto de cuadros se sube en el menú de DraStic para ese juego.

### Controles de DraStic

Prueba del 2026-12-26 y decisión vigente del 2026-12-28: al probar el mapeo con `Swap Screens` en `L2` y `Touch Cursor Press` sin asignar, el usuario confirmó que los botones responden bien, pero **queda sin mapear el clic del lápiz táctil**. Dado que no quedan botones libres y la necesidad cambia según cada juego de DS, la decisión vigente es **conservar/volver al mapeo base original** (manteniendo el clic del lápiz en `L2`) y que el usuario reasigne el cambio de pantalla por juego cuando lo necesite.

Mapeo base recomendado (mando `micro_gamepad`):

| Acción en la DS | Botón de la TEKKO |
|---|---|
| A, B, X, Y, L, R, Select, Start y la cruceta | Los mismos botones |
| Toque del lápiz (`Touch Cursor Press`) | Gatillo izquierdo (`L2`, código `1030`). Los sticks siguen moviendo el cursor |
| Ver las dos pantallas o una sola (`Swap Orientation A`/`B`) | Gatillo derecho (`R2`, código `1031`) |
| Pasar de una pantalla a la otra (`Swap Screens`) | Sin asignar por defecto (se asigna por juego si se requiere) |
| Abrir el menú de DraStic (`Menu`) | Clic del stick izquierdo (`L3`, código `1035`) |
| Cerrar la tapa (`Hinge Shut`) | Clic del stick derecho (`R3`, código `1036`, sin duplicar `Swap Orientation B`) |

La variante probada el 2026-12-26 (que deja `Swap Screens` en `L2` y `Touch Cursor Press` en `65535`) queda documentada en el respaldo externo `20261226-drastic-swap` por si se desea usar en juegos sin pantalla táctil.

### Tapa

El usuario confirmó el 12 de diciembre de 2026 que **Hinge Shut** en el clic del stick derecho cierra la tapa y que, al pulsarlo otra vez, la abre. Ese clic también tenía **Swap Orientation B**. Lo quitó con **Unmap** hasta dejarlo en «none» y guardó el cambio. Desde entonces el clic solo abre y cierra la tapa. El gatillo izquierdo sigue siendo el lápiz y el clic del stick izquierdo sigue abriendo el menú.

La lectura posterior de `drastic.cfg` mostró que Swap Orientation B del mando había vuelto a quedar en el mismo clic de la tapa. El 2026-12-26 se dejó otra vez sin asignar, con valor `65535`. El usuario probó después los controles y los dio por buenos, salvo el gatillo derecho: ese botón seguía cambiando las dos pantallas de vertical a horizontal.

Ese mismo día se reasignó el gatillo derecho. En el mando, Swap Orientation A quedó en `65535` y Swap Orientation B quedó en `1031`, el código de R2. La tapa sigue en el clic del stick derecho, el menú en el clic del stick izquierdo y el lápiz en L2. El usuario probó R2: el botón responde y pasa de las dos pantallas a solo la de arriba, y luego vuelve a las dos. No pasa a la pantalla de abajo. Después se asignó Swap Screens a L2. Falta probar ese cambio en la consola.

### Cambio de pantallas

El 2026-12-26 se revisaron los botones confirmados. No queda un botón libre. El menú de DraStic tiene que seguir en un botón del mando: Select + Start vuelve al menú de la consola y no abre el menú de DraStic. El botón de encendido suspende o reanuda la consola; DraStic no lo lee como botón del mando.

Ese mismo día se escribió y probó la variante con `Swap Screens` en `1030` (`L2`) y `Touch Cursor Press` en `65535` (dejando el menú en `1035`, la tapa en `1036` y `R2` en `1031`). El usuario confirmó el 2026-12-28 que los botones responden bien, pero **sin clic táctil**, por lo que se opta por mantener el mapeo base original y reasignar el cambio de pantalla por juego directamente desde DraStic. En esta consola no está confirmado que la pantalla responda al dedo.

### Cómo asignar el cambio de pantalla por juego sin romper el mapeo

1. Dentro del juego de DS, abre el menú de DraStic con **clic del stick izquierdo (`L3`)**.
2. Ve a **`Configure Controls`** → **`Extra Controls`**.
3. Modifica únicamente la acción necesaria según el juego (`Swap Screens` para alternar entre pantalla superior/inferior en vista de una sola pantalla, `Swap Orientation A`/`B` para cambiar la disposición, o `Touch Cursor Press` si el juego no requiere lápiz y quieres ceder `L2`/`R2`). **No toques `Menu` (`L3`).**
4. Si necesitas limpiar una acción para evitar conflictos, usa **`Unmap`** solo sobre esa acción.
5. Guarda con **`Save for current game`** (recomendado para no alterar otros juegos) o **`Save for all games`** si lo quieres aplicar de forma global.
6. **No pulses `Restore default controls`**: vuelve al mapeo genérico y suele dejar el menú de DraStic inaccesible.

Si ese mapeo queda inservible y el menú de DraStic ya no se puede recorrer, se apaga la consola con el botón de encendido. El archivo es `drastic.cfg`, en la partición Linux, no en la carpeta de juegos. Se restaura solo ese archivo desde una copia de la tarjeta hecha cuando el mapeo funcionaba. Los juegos no se tocan. La rueda Options de esta consola no incluye la entrada «Restore Default Drastic Settings» que aparece en otros R36S.

## PlayStation

Un `.cue` suelto arranca cuando nombra el `.bin` que está en la misma carpeta, con la misma pista. Un zip o 7z que meta los dos juntos suele aparecer en la lista y no arranca, porque el cue busca el bin a su lado. `.chd` y `.pbp` son los formatos que esta tarjeta ya reproduce. El usuario dejó así un par de juegos y confirmó que el conjunto de la consola iba bien.

## Espacio en la partición de juegos

Con su autorización se borraron las carpetas `sfc` y `megadrive`. No salían en el menú: Super Nintendo sigue en `snes` y Mega Drive en `genesis`. Esa limpieza liberó unos 12,7 GB. No se tocaron `psp`, `psx` ni `gba`.

## Dreamcast

Hay tres juegos y Flycast ya está en 320x240, sin ampliar la imagen. En la carpeta de BIOS de Dreamcast no están `dc_boot.bin` ni `dc_flash.bin`. El usuario no tiene esos archivos. Sin ellos los juegos no arrancan. Este repositorio no indica dónde conseguirlos.

## Límites

- Las pruebas van en la microSD de trabajo. Antes de escribir, comprobar que es la ampliada y que su partición de juegos contiene `psp`, `gba` y `psx`. La del tamaño de la imagen original se conectó por error el mismo día y no debe escribirse.
- No modificar el cargador, el kernel ni el sistema de solo lectura para un ajuste de emulador o de menú.
- No flashear imágenes de otros modelos. En esta unidad el userspace es de 32 bits y se identifica como Allwinner A33, con GPU Mali-400. Las cadenas RK3326 del arranque son cosméticas: una imagen hecha para RK3326 enciende y queda en negro. El detalle está al final de [análisis de arranque](analisis-arranque-tekko.md).
- No hay Wi-Fi útil en esta placa. Sacar la microSD a mano.
- Los resultados de juego de esta página los confirmó el usuario en la consola. El mapeo de DraStic se contrastó con `drastic.cfg` de la partición Linux. Tras probar `L2` como `Swap Screens` y `R2` en orientación/una pantalla (2026-12-28), la recomendación vigente es conservar el mapeo base (con clic táctil en `L2`) y ajustar el cambio de pantalla por juego desde `Configure Controls -> Extra Controls`.

## Cierre de esta etapa

Quedan en uso el tema que ya carga, los menús de la consola y los ajustes de PSP, GBA, Super Nintendo y Nintendo DS descritos arriba. La variante de tema que dejó la interfaz cargando sin parar no se vuelve a instalar.

El usuario confirmó que los iconos de batería ya se ven en la pantalla. Después se homologaron al tema oscuro: fondo `rgb(18, 28, 26)` y trazo `rgb(125, 194, 147)`. Esa homologación quedó escrita en `E:\bat` y en el aviso `/flash/low_pwr.bmp`. Al abrir un juego, la carga usa ahora la pantalla TEKKO `Cargando`. El usuario confirmó que la homologación se ve bien. Esa pantalla es una imagen fija.
