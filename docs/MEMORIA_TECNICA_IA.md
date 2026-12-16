# Memoria técnica operativa para futuras sesiones de IA

**Proyecto:** TEKKO ONE / consola R36S · **Revisión de placa referida:** `GA36-MB V1.2-20260416` · **Actualizada:** 2026-12-16.

Esta memoria resume hechos del repositorio, logs de hardware aportados y estado Git inspeccionado. Antes de modificar hardware, volver a comprobar la identidad y el estado de la tarjeta: no asumir que las letras de unidad o `/dev/sdX` persisten entre sesiones.

## 1. Estado ejecutivo y evidencia

- El reproductor SDL2_mixer **sí produjo audio en hardware**. Los logs de `reproductor-v1` confirman `Mix_Init=0x8`, `Mix_PlayMusic rc=0`, controlador SDL `alsa`, salida y retorno limpios. El usuario informó sonido audible, controles A/B y restauración ALSA.
- Una ejecución intermedia v1 terminó con `NameError: SDL_KEYDOWN`; ese error se corrigió antes de la prueba final exitosa. No restaurar esa iteración intermedia como si fuera la versión validada.
- La ejecución real registró SDL `2.0.9`, SDL_mixer enlazado `2.7.0`, pantalla fullscreen `640x480` con driver `mali`, y mixer `44100 Hz`, `format=0x8010`, 2 canales. No usar esas cifras como inferencia del host: proceden de la consola.
- El driver de audio SDL abierto fue `alsa`; la tarjeta/PCM se identifica como `audiocodec` / `SUNXI-CODEC sndcodec-0`. La receta probada dirigió el audio a altavoces y restauró los controles al salir.
- El registro de la tarjeta de trabajo contiene `HealthStatus: Warning` para `F:` (volumen FAT32, tarjeta física USB serie `121220160204`, 64 GB nominales). Tratarlo como señal para clonar pronto, no como prueba de causa concreta ni como diagnóstico de celdas; evitar escrituras innecesarias hasta crear y verificar imagen completa.
- **Estado de Git observado en este checkout:** rama actual `feat/mp3-v2-ui`, commit `e585286` (“añade una v2 aislada…”), con `main` en `baff261` y `backup-pruebas` disponible. El comando local `git tag --list` no mostró etiquetas; por tanto `v1.0-audio-ok` está solicitada/referida como punto de rollback, pero **no está presente en el conjunto de tags observado**. Verificar de nuevo en cualquier sesión antes de hacer checkout.
- El repo tiene fuentes y fragmentos para `hola-audio`, `reproductor-v1` y `reproductor-v2`; los registros físicos entregados se localizaron en la carpeta privada `/local/Proyecto-Tekko/`, no como logs versionados en el repo. No copiar canciones ni logs con rutas/nombres privados al repositorio.

## 2. Hardware, SDL y audio validados

### Video y runtime

| Elemento | Valor observado |
|---|---|
| Consola/placa referida | TEKKO ONE, `GA36-MB V1.2-20260416` |
| Identificación de userspace en auditoría | EmuELEC 4.7 personalizado, ABI ARM 32-bit `armhf`, target declarado Allwinner A33, GPU Mali-400; algunas cadenas históricas de boot/placa muestran RK3326. No confundir el nombre de placa/strings con ABI ejecutada. |
| SDL runtime | SDL 2.0.9, `/usr/lib/libSDL2-2.0.so` |
| Pantalla | fullscreen nativo `640x480`, driver SDL `mali` |
| Renderer | la app usa SDL renderer software sobre la salida observada; no cambiar backend global del frontend para adaptar el reproductor |

### Audio SDL_mixer / ALSA

| Elemento | Valor de log |
|---|---|
| Runtime mixer | SDL_mixer 2.7.0, `/usr/lib/libSDL2_mixer-2.0.so` |
| Backend SDL actual | `alsa` (`SDL_GetCurrentAudioDriver`) |
| Tarjeta y PCM | tarjeta `audiocodec`; `SUNXI-CODEC sndcodec-0`, tarjeta 0 / dispositivo 0 |
| Apertura | `44100 Hz`, formato `0x8010` (`AUDIO_S16SYS` en little endian), 2 canales |
| Decodificación | `Mix_Init` devolvió `0x8` (MP3); `Mix_PlayMusic` devolvió 0 en la prueba v1 |
| PulseAudio | no fue el backend SDL abierto en la ejecución exitosa. No forzarlo. |

**Receta temporal obligatoria para el launcher del reproductor:**

1. Antes de tocar ALSA, capturar y validar los valores actuales de `Master`, `Speaker Function`, `Audio speaker out` y `Audio speaker out left`. Si una lectura falta, no modificar mixer ni iniciar la reproducción.
2. Aplicar `Master=10%` como nivel de arranque seguro (límite operativo del control de volumen en la app: `5%–80%`), `Speaker Function=spk`, `Audio speaker out=on` y `Audio speaker out left=on`; verificar lectura de vuelta antes de abrir audio.
3. Al terminar normalmente o recibir señales atrapables, restaurar exactamente los cuatro valores capturados, en orden seguro, y leerlos de vuelta. Registrar cualquier discrepancia. Un corte de energía o bloqueo duro no puede garantizar que el trap se ejecute.
4. No tocar `Audio headphone out` ni los ajustes globales de EmulationStation. La restauración exacta evita que el reproductor deje silenciado o cambie la salida que necesita EmulationStation.

La rutina está implementada en los launchers v1/v2; la receta de prueba aislada aparece también en `reproductor-mp3/probar-audio-sdl.sh`. No debe convertirse en una configuración global persistente. El log de audio inicial observó `Master=0%` y salidas de altavoz apagadas; no establecer esos valores globalmente.

### `ctypes` y mando

- En este firmware `SDL_GameControllerAddMappingsFromFile` **no existe como símbolo exportado** en `libSDL2-2.0.so`. En `ctypes` debe buscarse como símbolo opcional; si falta, registrar aviso y continuar, sin fallar en la carga de bindings.
- SDL presenta el mando como joystick raw `micro_gamepad`: `game_controller=False`, 17 botones, 4 ejes y `hats=0`. Usar eventos/lecturas de joystick raw; no basar controles en `SDL_CONTROLLERBUTTON*` exclusivamente.
- Mapa físico confirmado en la prueba v2/hardware:

| Índice raw | Control | Acción |
|---:|---|---|
| 0 | A | Play / pausa / reanudar |
| 1 | B | detener y salir limpiamente; el launcher registró `app_exit_code=0` |
| 2 / 3 | X / Y | alternar modo `SEQ` / `SHUFFLE` |
| 4 / 5 | L1 / R1 | pista anterior / siguiente |
| 13 / 14 | D-Pad arriba / abajo | navegación de lista |
| 15 / 16 | D-Pad izquierda / derecha | volumen `Master` |

`axis 1` es respaldo probado para arriba/abajo. Los hats son cero. No reasignar botones por suposición; el log raw de v1 inicial no identificaba semánticamente las direcciones, pero el mapa se precisó después y se aporta aquí como resultado validado.

### Estado del botón FN y parches externos en `/storage`

- **Procedencia previa comunicada:** en una sesión externa de Ubuntu WSL se preparó trabajo fuera de este repositorio, desde `~/R36S-GA36-V1.2-MODS-FIX/features`, sobre las imágenes locales `~/tekko_limpia/Tekko_Base_Limpia.img` y `~/tekko_libre/Tekko_100_Libre.img`. El usuario informó que FN seguía inactivo en la MicroSD de pruebas antes de esta intervención.
- **Referencia de fábrica reportada:** en `/usr/bin/emuelecRunEmu.sh`, línea 628, se había observado comentada la instrucción `#echo "464" > /sys/devices/platform/micro_gamepad/fn_key`. Es un hallazgo reportado de la inspección anterior, no una lectura del sistema raíz realizada en esta intervención.
- **Inyección realizada el 2026-12-16:** se identificó el lector USB por serie `121220160204` y tamaño 63 861 073 920 bytes; en Ubuntu WSL2 apareció como `/dev/sde`. Se montó **solo** `/dev/sde8` (ext4, 1 GiB, UUID `a83fb961-c639-4521-9722-37c79eccb2c9`) en `/mnt/sd_storage`; no se montó ni modificó p7 (FAT16 `ARKOS`/`SYSTEM`, SquashFS dentro de la imagen). La escritura quedó limitada a p8.
- **Inicio activo comprobado:** `/storage/.config/autostart.sh` dice en su cabecera que no debe modificarse y que se use `/storage/.config/custom_start.sh`. Se conservaron los contenidos previos con copias `custom_start.sh.bak-20261216-124639` y `joypads/micro_gamepad.cfg.bak-20261216-124639`. En la rama posterior a EmulationStation de `custom_start.sh` se añadió, en este orden, `/storage/.config/r36/fn-remapeia` en primer plano, `/storage/.config/r36/brilho-aplica boot &` y `/storage/.config/r36/brilho-leitor &`.
- **Archivos instalados en p8 desde los módulos locales:** `.config/r36/fn-remapeia` (feature `20-controle-posicional`) y `.config/r36/brilho-aplica`, `brilho-leitor`, `brilho-es-sync` (feature `62-brilho-fn`), más `joypads/micro_gamepad.cfg` de la feature 20. Los cuatro scripts tienen modo 755. Se reescribieron rutas `/usr/lib/r36` a `/storage/.config/r36` donde aparecían, y en `brilho-aplica` se cambió el destino de brillo a `/sys/class/backlight/backlight/brightness`. No se instalaron módulos opcionales de zram ni batería.
- **Configuración preservada y validaciones de archivos:** `es_systems.cfg` y `emuelec.conf` no se editaron; `es_systems.cfg` conserva la ruta `<path>/storage/roms/ports_scripts</path>`. Pasaron `bash -n` para los tres scripts shell y `custom_start.sh`, análisis AST para `brilho-es-sync`, comprobación de rutas de brillo y ausencia de las rutas antiguas en los scripts instalados. El `micro_gamepad.cfg` de la feature conserva `input_select_btn = "8"`; `fn-remapeia` cambia `input_enable_hotkey_btn` a `"10"` solo si logra escribir 316 en `fn_key`, y lo deja en `"8"` si falla.
- **Prueba posterior en consola (reportada por el usuario):** la tarjeta arrancó normalmente al menú, pero FN + D-pad arriba/abajo no ajustó el brillo y FN + X no abrió RetroArch; Select + X sí abrió RetroArch. Esto confirma que la inyección anterior no restituyó FN en esta tarjeta. El resultado concuerda con que `fn-remapeia` no haya aplicado `316` ni dejado `input_enable_hotkey_btn = "10"`; esos valores deben comprobarse directamente en la siguiente sesión mediante diagnóstico, no inferirse solo por el síntoma.
- **Corrección preparada para la próxima conexión, aún no aplicada:** antes de invocar `fn-remapeia`, esperar hasta 15 s al nodo `/sys/devices/platform/micro_gamepad/fn_key` con el bucle solicitado (`for i in $(seq 1 30); do [ -e /sys/devices/platform/micro_gamepad/fn_key ] && break; sleep 0.5; done`). Invocar esta secuencia desde `custom_start.sh` y también desde `autostart.sh` según pide el usuario; sin embargo, la cabecera actualmente leída de `autostart.sh` advierte que ese archivo no tiene efecto y remite a `custom_start.sh`, por lo que no asumir que ambas vías se ejecutan. Crear el marcador vacío `/storage/roms/r36-diagnostico` para que los scripts registren eventos en `/storage/roms/r36-brilho.log`. Antes de editar, releer los archivos actuales de p8, volver a respaldar cualquier configuración existente y preservar `ports_scripts`, `es_systems.cfg` y el resto de `custom_start.sh`. No tocar p7. Tras el montaje, verificar de nuevo los registros de FN, retorno de `fn_key` y `input_enable_hotkey_btn`.
- **Estado actual:** modificación en archivos de p8 aplicada, pero funcionalidad de FN **no confirmada y fallida en la prueba reportada**. La corrección descrita arriba queda pendiente de que el usuario vuelva a adjuntar el lector USB para aplicarla y, después, repetir la prueba en consola.

## 3. Código, estructura del repo y operación

### Rutas versionadas

```text
reproductor-mp3/
  hola-audio.py, hola-audio-launcher.sh, hola-audio-entry.xml
  reproductor-v1.py, reproductor-v1-launcher.sh, reproductor-v1-entry.xml
  reproductor-v2.py, reproductor-v2-launcher.sh, reproductor-v2-entry.xml
  probar-audio-sdl.sh, probe_sdl_mixer.py, README y notas de cada versión
docs/
  ARQUITECTURA_Y_ACCESO_TEKKO.md
  HALLAZGOS-PERSONALIZACION.md
  USO-Y-EMULACION.md
```

### Destinos observados en la microSD

- Partición FAT32 de datos visible desde Windows como `F:` en sesiones documentadas; contiene `/storage/roms` y `ports_scripts`. En Linux la letra no existe. Se desplegaron apps Ports en `F:\ports_scripts\hola-audio\` y `F:\ports_scripts\reproductor-v1\`; la v2 del repo usa carpeta separada `F:\ports_scripts\reproductor-v2\`.
- Rutas relativas declaradas por los fragmentos versionados: `./hola-audio/hola-audio-launcher.sh`, `./reproductor-v1/reproductor-v1-launcher.sh` y `./reproductor-v2/reproductor-v2-launcher.sh`. La entrada v2 está en el repo; el historial confirma instalación de Hola Audio y Reproductor MP3 v1, no permite asegurar que v2 esté inscrita hoy en el `gamelist.xml` físico. Hubo una lectura histórica de 4 juegos en el gamelist, pero no se debe extrapolar su estado actual.
- La carpeta de música en runtime es `/storage/roms/music` y en Windows `F:\music`. El log de inventario de v1 vio 101 MP3 (índices `0..100`) en una sesión; no es una promesa de que la colección actual conserve la misma cantidad.
- Las entradas XML son **fragmentos** que se anexan a `F:\ports_scripts\gamelist.xml`; nunca reemplazar el gamelist completo ni borrar las entradas existentes. Configuración conocida de `tekko_ports`: llama las rutas `.sh` por `/bin/bash`; no es necesario editar `es_systems.cfg` para instalar reproductores.
- Logs de runtime: `F:\ports_scripts\hola-audio\hola-audio.log`, `F:\ports_scripts\reproductor-v1\reproductor-v1.log` y `F:\ports_scripts\reproductor-v2\reproductor-v2.log`.
- Los logs fuente `hola-audio.log` y `reproductor-v1.log` se validaron físicamente según la persona. En el checkout actual no están versionados; hay una nota local del primer fallo de Hola Audio en `diagnostico-hola-audio-2026-12-16.txt`. Mantener logs originales en la tarjeta/local del usuario, no inventar sus rutas dentro del repo.

### Flujos de despliegue

**Ruta rápida — Windows/FAT32:** usarla para Python, `.sh`, entradas XML (`gamelist.xml`) y música. Apagar consola, confirmar que `F:` corresponde a la tarjeta de trabajo por modelo/serie/capacidad y comprobar estado de salud. Antes de reemplazar, crear `.bak` fechado (por ejemplo `reproductor-v1.py.bak-YYYYMMDD-HHMMSS`) en la misma carpeta y preservar el gamelist completo. Validar `python -m py_compile` cuando se use Python local, `bash -n` para los launchers y XML parseado; copiar solo archivos necesarios; leerlos de vuelta/hash si la plataforma lo permite. Al terminar, vaciar caché con mecanismo Windows de flush/eject seguro y expulsar la unidad antes de retirar. Nunca editar mientras EmulationStation está en ejecución.

**Ruta de sistema — WSL2 Ubuntu + `usbipd`:** solo para archivos de partición Linux `ext4`, como `es_systems.cfg` o boot splash/logo que realmente estén ahí. La auditoría encontró p8 como ext4 `/storage`, y p2 FAT16 auxiliar con recursos; confirmar ubicación del fichero antes de elegir método. Conectar con `usbipd attach --wsl --busid 2-2` si corresponde al lector conectado, confirmar disco por serial/capacidad y dispositivo/particiones con `lsblk`, sin confiar en `/dev/sde` (en otra sesión fue `/dev/sdf`). Montar en `/mnt/teko_*`, usar `sync`, desmontar con `umount`, comprobar `findmnt` y luego `usbipd detach`. No usar WSL para editar scripts/FAT accesibles por `F:`; no ejecutar `fsck`, no reparar automáticamente, y no montar ext4 en escritura sin autorización y respaldo.

## 4. Git: convenciones y cautelas

- Checkout verificado: `feat/mp3-v2-ui`; el repo además tenía `main`, `backup-pruebas` y refs remotas. La documentación solicitada debe vivir en esta rama del repositorio.
- El tag de rollback `v1.0-audio-ok` no apareció al ejecutar `git tag --list` en este checkout. **No afirmar que existe ni usar `git checkout v1.0-audio-ok` sin comprobarlo**; si no está local/remoto, restaurar archivos desde `reproductor-mp3/` del commit de base apropiado o seleccionar el commit con evidencia. No crear tags sin petición explícita.
- `reproductor-v1` corresponde al reproductor funcional y punto de reversión técnico; la rama `feat/mp3-v2-ui` añade v2 aislada. Las carpetas/entradas de las tres apps deben permanecer independientes.
- Repo limpio antes de esta tarea (en status de inicio no había modificaciones); no hacer pull automático. Un intento previo de fast-forward se abortó porque cambios locales en `README.md` y `CHANGELOG.md` iban a ser sobrescritos.

## 5. Referencias de respaldo y límites conocidos

- No hay logs de hardware en el tree versionado que permitan revalidar hoy su contenido línea por línea; se usaron las referencias de conversaciones y la documentación disponible. No presentar como observado lo que solo está en un archivo de la carpeta personal sin indicar procedencia.
- `HealthStatus: Warning` está observado en una lectura de Windows del volumen FAT32. Las lecturas posteriores citadas para otras sesiones dieron `Healthy`; el estado puede depender de sesión, lector, montaje o herramientas. Mientras la advertencia exista, la decisión prudente es imagen sector-a-sector y verificación, no operar muchas horas sobre la tarjeta.
- Auditoría de sistema previa: MBR y particiones p1 FAT32 (datos), p2 FAT16 auxiliar, p3 extendida, p5 entorno, p6 Android boot/kernel/initramfs, p7 FAT16 `ARKOS` con `SYSTEM` SquashFS, p8 ext4 `/storage`. Los nombres físicos de dispositivo varían por sesión.
- No copiar ROMs, BIOS, MP3, imágenes completas, logs con información privada o recursos personales a Git.

## 6. Lista de inicio para una IA nueva

1. Lee esta memoria, el README de raíz y el README de la app que vayas a tocar; para cambios de audio consulta además `docs/ARQUITECTURA_Y_ACCESO_TEKKO.md`.
2. Ejecuta `git status --short --branch`, `git branch --list`, `git tag --list` y confirma qué commit contiene el último comportamiento conocido.
3. Separa “código versionado” de “lo que efectivamente está desplegado en la SD”. No dar por hecho que v2 ya está en hardware solo porque existe en Git.
4. Para ALSA aplica snapshot → ajuste temporal verificado → restauración exacta, con `Master` inicial a 10%.
5. Si hay escritura física, confirmar identidad y respaldo de la tarjeta antes de copiar; la advertencia de salud favorece clonar primero.

## Validación física del botón FN (2026-12-16)
- **Hardware probado:** Placa `GA36-MB V1.2-20260416`, panel `JC035-110B`, nodo de entrada `/dev/input/event1` (`micro_gamepad`).
- **Método:** Ejecución directa en consola mediante `/storage/roms/ports_scripts/test-fn.sh` capturando eventos crudos con `evtest` bajo `fn_key=316` (`BTN_MODE`) y `fn_key=464` (`KEY_FN`).
- **Resultado:** `/sys/devices/platform/micro_gamepad/fn_key` reporta valor sin inicializar (`-1089064752`). En ambos intervalos de 5 s, `evtest` registró eventos `EV_KEY` únicamente al pulsar **SELECT**, y cero actividad al pulsar **FN** (coincidiendo con el indicador visual de entrada de EmulationStation).
- **Conclusión técnica:** El botón **FN** está desconectado o sin cableado funcional en el PCB de esta revisión de placa. Se descarta reasignar brillo sobre **SELECT**; el hotkey estándar de RetroArch permanece en **SELECT** (`8`).
