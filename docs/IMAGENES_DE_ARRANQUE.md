# Imágenes de arranque de la TEKKO ONE

Este documento explica qué archivo produce cada pantalla que aparece al encender la consola, qué se comprobó el 2026-12-19 y cómo respaldar ese arranque. La evidencia sale de la tarjeta de trabajo, serie `121220160204`, y de las pruebas comunicadas por el usuario. No incluye firmware, imágenes de disco ni los recursos gráficos.

## Qué aparece al encender

En esta unidad hay dos pantallas distintas antes del menú:

1. **Primera imagen.** Es `bootlogo.bmp`, en la partición FAT16 `Volumn`. Windows la muestra como `E:` cuando esa letra corresponde a la tarjeta de trabajo. El usuario confirmó el logotipo JEBES y, el 2026-12-19, el mismo logotipo en modo oscuro.
2. **Segunda imagen.** Es `/usr/config/splash/splash-1080.raw`, dentro del SquashFS `SYSTEM`. El usuario confirmó en consola que la pantalla verde de prueba sustituyó al logotipo TEKKO. Esa confirmación cierra la prueba: la segunda imagen sale de `SYSTEM`. Después confirmó que la versión TEKKO con el subtítulo `Modificada` funciona y que el sistema arranca.

Después de esas pantallas el arranque sigue hasta EmulationStation. Un aviso de batería baja usa `low_pwr.bmp` y no es la segunda imagen de encendido.

## Dónde vive cada pieza

| Pieza | Ubicación | Papel observado |
|---|---|---|
| Primera imagen | p2 FAT16 `Volumn`, archivo `bootlogo.bmp` | Pantalla temprana. Se puede sustituir desde Windows si `E:` es esa partición. |
| Raíz del sistema | p7 FAT16 `ARKOS`, archivo `SYSTEM` | SquashFS de solo lectura. El initramfs lo monta y `switch_root` entra en ese sistema. |
| Segunda imagen | dentro de `SYSTEM`, ruta `/usr/config/splash/splash-1080.raw` | Imagen cruda de 640×480, RGB24, 921600 bytes. |
| Guion que la muestra | `/usr/bin/lsb_release` | En esta imagen es un guion de 574 bytes, no la herramienta habitual de versión. |
| Servicio | `show-version.service` | `oneshot`, `ExecStart=/usr/bin/lsb_release`, pedido por `basic.target`. |
| Copia persistente | p8 ext4, `/storage/.config/splash/splash-1080.raw` | Copia creada por `userconfig-setup`. El arranque lee la ruta del SquashFS. |
| Aviso de batería | p7, `low_pwr.bmp` | Lo usa el control de batería. |
| Pantallas de carga de Ports | `F:\launchimages` | JPG, GIF y MP4 de carga. No cambian la segunda imagen de encendido. |
| Carga al abrir un juego | p8, `/storage/.config/splash/loading-game.png` | `emuelecRunEmu.sh` la muestra con `mpv`. Se sustituyó la imagen R36S por una pantalla TEKKO `Cargando`. |

`SYSTEM` en la tarjeta de trabajo mide 421666816 bytes. Es SquashFS 4.0, compresión LZO `lzo1x_999` nivel 9, bloque 524288. `/usr/config` es un directorio real dentro de ese SquashFS. p7 no tiene espacio para dejar el `SYSTEM` anterior junto al nuevo.

## Cómo se dibuja la segunda imagen

Cuando systemd llega a `basic.target`, arranca `show-version.service`. Ese servicio ejecuta `/usr/bin/lsb_release`. El guion leído en la tarjeta hace esto:

1. Carga los módulos `disp.ko`, `lcd.ko` y `mali.ko`.
2. Ejecuta `ffplay -f rawvideo -autoexit -video_size 640x480 -pixel_format rgb24 /usr/config/splash/splash-1080.raw`.
3. Deja comentadas la escritura directa a `/dev/fb0` y la reproducción de `splash-1080.png` con `mpv`.
4. Escribe el brillo `204` en el atributo de retroiluminación.

Los PNG del mismo directorio pueden cambiar sin alterar esa pantalla. En la tarjeta original de esta sesión, `splash-1080.png`, `splash-std.png` y `loading-game.png` eran una imagen “Please Wait” de R36S, y el RAW seguía siendo el logotipo TEKKO sobre fondo blanco.

`show_splash.sh start` está comentado en `emuelec_autostart.sh`. Ese guion no es el camino activo de la segunda imagen de encendido.

Al abrir un juego, `emuelecRunEmu.sh` ejecuta `mpv /storage/.config/splash/loading-game.png`. Esa ruta está en la partición ext4 de storage, montada como `/storage`. `userconfig-setup` copia `/usr/config` con `--ignore-existing`, así que el PNG que ya existe en storage es el que se ve. Cambiar solo el PNG dentro de `SYSTEM` no cambia esa pantalla mientras la copia de storage siga ahí. El RAW de arranque no interviene en esta carga.

## Por qué no basta con cambiar la copia de storage

`userconfig.service` ejecuta `/usr/bin/userconfig-setup`. El guion copia `/usr/config` hacia `/storage/.config` con `rsync -a --ignore-existing`. Si el archivo ya existe en storage, no lo sobrescribe.

`lsb_release` abre `/usr/config/splash/splash-1080.raw`, dentro del SquashFS. La prueba de la pantalla verde dejó intacta la copia de p8 y la consola mostró la imagen nueva. Eso confirma que el arranque no toma la segunda imagen de storage.

## Hallazgos de las pruebas

- Cambiar `E:\bootlogo.bmp` cambia la primera imagen. El usuario lo confirmó con el modo oscuro.
- Cambiar `F:\launchimages` no cambia la segunda imagen. El usuario lo confirmó en consola.
- La pantalla verde de prueba, escrita solo en `SYSTEM`, sí apareció como segunda imagen. El usuario lo confirmó en consola.
- La segunda imagen TEKKO con el subtítulo `Modificada` también funciona. El usuario confirmó que el sistema arranca.
- `low_pwr.bmp` permanece como aviso de batería.
- Reconstruir `SYSTEM` con los mismos parámetros de SquashFS y sustituir solo ese archivo en p7 permite cambiar la segunda imagen sin tocar U-Boot, el kernel ni la tabla de particiones.
- Con esos pasos, y con el respaldo de la región de arranque, el control de las dos pantallas de encendido es mayor que en las pruebas anteriores: se sabe qué archivo cambia cada imagen y se puede volver a un arranque que ya inició.

## Segunda imagen modificada

Después de la prueba verde se escribió esta segunda imagen, y el usuario confirmó que funciona y que el sistema arranca:

- Conserva el logotipo TEKKO y el punto de acento original.
- Añade el subtítulo `Modificada`.
- Usa los colores de la primera imagen oscura: fondo `rgb(18, 28, 26)`, trazo `rgb(125, 194, 147)` y las mismas franjas superior e inferior.

El `SYSTEM` de esa imagen mide 421666816 bytes. SHA-256: `11b2a7baa04761ab40418463ef6f7cadf9dfa8f1257fde36f7d8ad85db885e2a`. El RAW mide 921600 bytes. SHA-256: `edb8d2f167c08666401ec3910d6a56a76a6e325c76d9646dcaabde3fec68c170`. `lsb_release`, `show-version.service` y `low_pwr.bmp` conservaron su hash. La relectura de p7 coincidió con la imagen preparada.

## Cómo respaldar el arranque

El respaldo vive fuera de este repositorio. No se guarda en Git la imagen de disco, `SYSTEM` ni los BMP.

Para guardar un arranque que ya inicia:

1. Apaga la consola y conecta solo la tarjeta de trabajo.
2. Identifícala por serie `121220160204` y tamaño `63864569856` bytes. El número de disco y las letras `E:`/`F:` pueden cambiar.
3. Lee dos veces los primeros `1732268032` bytes. Esa región incluye tabla de particiones, `Volumn`, entorno, kernel, `ARKOS` y storage. La partición de ROMs empieza en el byte `1732268032`.
4. Comprueba que las dos lecturas tienen el mismo SHA-256 y que el archivo guardado mide exactamente `1732268032` bytes.
5. Guarda también copias sueltas de `SYSTEM`, `bootlogo.bmp` y `low_pwr.bmp`, con sus hashes.
6. Conserva un `LEEME` con la fecha, la serie, el tamaño y qué segunda imagen contiene ese respaldo.
7. No uses la tarjeta con `HealthStatus: Warning` como destino de una imagen. Guarda el respaldo en otra unidad.

Hay dos respaldos de esta sesión:

- El de las 10:27 guarda el bootlogo oscuro y la segunda imagen TEKKO original. Sirve para volver al arranque anterior a las pruebas de `SYSTEM`.
- El de las 10:54 guarda el bootlogo oscuro y la segunda imagen TEKKO con el subtítulo `Modificada`. El usuario confirmó después que ese arranque inicia.

## Cómo restaurar solo el arranque

No hace falta reescribir la imagen de 50 GB.

1. Conecta solo la tarjeta de trabajo.
2. Abre PowerShell como administrador.
3. Entra en la carpeta del respaldo que quieras recuperar.
4. Ejecuta `verificar-respaldo.ps1` y confirma `RESPALDO INTEGRO`.
5. Ejecuta `restaurar-arranque.ps1` y escribe `RESTAURAR`.

El restaurador vuelve a identificar la tarjeta por serie y tamaño, comprueba el hash y reescribe únicamente los primeros `1732268032` bytes. Después de restaurar, expulsa la tarjeta y prueba el encendido.

La partición FAT32 de datos seguía en `HealthStatus: Warning` durante estas escrituras. Las escrituras de la segunda imagen se limitaron a p7.

## Límites

- La pantalla verde de prueba y la imagen TEKKO con el subtítulo `Modificada` están confirmadas por el usuario en consola. En ambos casos el sistema arrancó.
- Reconstruir `SYSTEM` cambia la fecha del SquashFS. El contenido de arranque comprobado, salvo el RAW, permaneció igual.
- Este documento no autoriza a flashear otra placa ni a tocar la tarjeta original.
