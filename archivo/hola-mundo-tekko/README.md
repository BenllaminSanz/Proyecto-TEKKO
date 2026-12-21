# PoC gráfica «Hola Mundo» — TEKKO ONE

**Archivo de prueba.** Esta PoC quedó en `archivo/hola-mundo-tekko/`. Ya no forma parte del listado visible de Ports.

Prueba mínima del ciclo EmulationStation → script de `ports_scripts` → SDL2 → botón físico → retorno al menú. **No se entrega un binario**: el entorno de trabajo no tiene compilador cruzado ARM ni cabeceras SDL2 del sistema de destino. No intentes ejecutar el fuente como si fuera binario.

Para añadir el carrusel **Ports** con las entradas Stardew Valley y Hola Mundo, sigue [`GUIA-PORTS.md`](GUIA-PORTS.md). Incluye los fragmentos de `es_systems.cfg` y `gamelist.xml`.

## Auditoría basada en evidencia

- La unidad ejecuta userspace EmuELEC 4.7 personalizado, 32 bits `armhf`, sobre A33/Mali-400 MP2; las cadenas RK3326 de arranque no describen su userspace.
- La imagen examinada contiene bibliotecas SDL2 en `/usr/lib`: `libSDL2-2.0.so.0`, SDL2_image, SDL2_mixer, SDL2_ttf y SDL2_gfx. Eso confirma bibliotecas runtime, **no** que existan SDL headers, `sdl2-config`, compilador o Pygame/Python en el dispositivo.
- El entorno local tampoco tiene `arm-linux-gnueabihf-gcc` ni `sdl2-config` disponibles. El prototipo SDL2_mixer anterior no se llegó a compilar/ejecutar en la consola.
- Se encontró `/storage/roms/ports_scripts/gamelist.xml` y un lanzador `.sh` que EmulationStation presenta como juego/puerto. Por eso esta PoC usa el sistema existente `ports_scripts`: no propone sustituir `es_systems.cfg`.
- La evidencia previa registró una entrada de juego con ruta relativa `./...sh` en ese `gamelist.xml`, y un script shell asociado. El ejemplo conserva ese patrón; el nombre del sistema ya debe existir en la configuración de EmulationStation.
- La interfaz física se lee con SDL2 GameController/Joystick. Los hallazgos previos no confirman qué evento genera el botón FN; la PoC cierra con **cualquier botón SDL detectado**, además de una tecla/evento de ventana.
- Se ha observado que la raíz `/storage/roms` es FAT32. El atributo ejecutable POSIX puede no persistir en esa partición: el XML debe invocar el script mediante `bash` si la configuración del sistema acepta comandos por juego; también se incluye el `chmod` orientativo para el caso de filesystem que lo soporte.

## Archivos fuente

- `hola-mundo.c`: SDL2 fullscreen, fondo blanco, texto bitmap «Hola Mundo» centrado, lectura de eventos SDL2 y salida ordenada.
- `hola-mundo.sh`: log acumulativo junto al lanzador, inventario de entorno, SDL/libs, `/proc/bus/input/devices`, `ldd` y diagnóstico del cargador dinámico; copia el binario desde FAT32 a `/tmp` para ejecutarlo desde un filesystem con permisos POSIX y espera el código de salida.
- `gamelist-entry.xml`: fragmento exacto para añadir a la lista del sistema existente.

## Compilación

El destino debe ser **Linux ARM hard-float de 32 bits (armhf)** y enlazar SDL2 compatible con el runtime de la consola. No sirve un ejecutable compilado para Windows, x86_64, Android ni un userspace aarch64.

Con un sysroot/SDK del firmware y toolchain compatible:

```sh
arm-linux-gnueabihf-gcc --sysroot="$SYSROOT" \
  -O2 -Wall -Wextra -o hola-mundo hola-mundo.c \
  -I"$SYSROOT/usr/include/SDL2" \
  -L"$SYSROOT/usr/lib" -Wl,-rpath,/usr/lib \
  -lSDL2
```

La disposición del sysroot puede variar; antes hay que comprobar que tenga `SDL.h`, bibliotecas enlazables y ABI compatibles. No hace falta SDL2_ttf: el texto se dibuja con una pequeña fuente bitmap incluida en el C.

Si la consola llegara a tener compilador y cabeceras, el equivalente allí sería `cc -O2 -Wall -Wextra -o hola-mundo hola-mundo.c $(sdl2-config --cflags --libs)`, **solo después de comprobar esas herramientas**. No instalar paquetes en la partición del sistema para esta PoC.

## Instalación en una microSD de pruebas

Apagar y trabajar solo con la tarjeta duplicada/de pruebas. La carpeta de destino corresponde a la FAT32 de ROMs (`F:` en Windows, según la evidencia):

```text
F:\ports_scripts\hola-mundo.sh
F:\ports_scripts\hola_mundo_armhf      (binario ARMHF compatible)
F:\ports_scripts\gamelist.xml           (se modifica: añadir el fragmento)
```

El fuente C es opcional en la consola. El script copia el binario armhf junto a sí mismo a `/tmp`, le pone modo 700 allí y ejecuta desde ese filesystem para no depender de permisos POSIX en FAT32. El log `hola-mundo.log` queda junto al script. Conserva las demás entradas del `gamelist.xml`, verifica la ruta real de Stardew y actualiza EmulationStation.

En el fragmento, la ruta `./hola-mundo.sh` identifica el lanzador incluido en el listado. La imagen observada ya incluye una entrada `.sh` en el mismo sistema de menú, pero no se pudo recuperar aquí el `es_systems.cfg` completo ni verificar su línea `<command>`. Si la opción aparece pero no inicia, confirma que `ports_scripts` ejecuta scripts `.sh` vía shell. Si requiere invocación explícita, ajusta el elemento a la sintaxis `%ROM%` que muestre el `es_systems.cfg` instalado (por ejemplo un command que invoque `/bin/bash %ROM%` solo si encaja exactamente con esa definición); no reemplaces ni inventes una definición global.

En una terminal Linux, si FAT/permisos lo permiten:

```sh
chmod +x /storage/roms/ports_scripts/hola-mundo.sh
chmod +x /storage/roms/ports_scripts/hola_mundo_armhf
```

El launcher ejecuta el binario en primer plano; al pulsar cualquier botón SDL termina la app, destruye renderer/ventana, llama a `SDL_Quit()`, registra el retorno y finaliza el script. No deja un daemon ni un proceso auxiliar.

## Diagnóstico

Lee `F:\ports_scripts\hola-mundo.log` tras salir (el fichero se acumula; comparte el tramo entre `Hola Mundo start/end`).

- **`ERROR: falta el binario`**: no se copió el archivo o no es ejecutable. En este caso no se inicia SDL.
- **`Exec format error` / ELF class o máquina incorrectos** en log: binario de arquitectura/ABI equivocada; recompilar para armhf.
- **`not found` en `ldd` o salida `LD_DEBUG=libs`**: dependencia ausente o ruta de bibliotecas incorrecta. Revisa sobre todo `libSDL2-2.0.so.0`; no copies librerías del host al azar.
- **`SDL_Init`**: inicialización/video SDL falló; revisa `SDL_VIDEODRIVER`, `SDL_GetError` y `SDL video_driver`.
- **`SDL_CreateWindow` / `SDL_CreateRenderer`**: backend fullscreen/render no disponible; el error SDL queda en el log. No se intenta cambiar el driver del sistema automáticamente.
- **Fondo/texto aparece, pero botón no sale**: revisa `SDL joystick_count`, lista de `/proc/bus/input/devices` y evento físico. El botón FN no está mapeado con certeza. Teclado `KEYDOWN` también cierra como respaldo.
- **`app_exit_code=0` y `normal exit`**: ciclo gráfico y retorno normal; un código no cero indica error o terminación por señal (por ejemplo 130/143).
- **Menú vuelve inmediatamente**: examina error previo, `ldd` y `app_exit_code`; SDL podría no inicializar o el ELF no ejecutar. Si no hay siquiera cabecera de log, el frontend no invocó el script o la ruta/permisos del script falló antes de entrar.
- **Pantalla negra**: espera unos segundos, intenta el botón de salida y luego revisa el log desde el PC. Si no vuelve al menú, no reinicies repetidamente: apaga de forma segura si es posible y retira la tarjeta de trabajo para consultar el log. `LD_DEBUG=libs` puede generar bastante texto, pero permite ver resolución de bibliotecas.

Esta entrega prepara y audita los archivos, pero la compilación armhf, el SDL backend concreto, el permiso de ejecución en el montaje real y la detección del botón necesitan validación física en la consola.
