# Guía de restauración y migración

Playbook para volver a una versión estable, clonar la microSD o reconstruir el contenido en otra tarjeta. La microSD que muestra `HealthStatus: Warning` debe considerarse en riesgo: prioriza una imagen completa antes de probar software o hacer cambios innecesarios.

## Antes de cualquier recuperación

1. Apaga EmulationStation desde el menú y retira la microSD de forma segura.
2. Confirma que estás trabajando sobre la tarjeta correcta por modelo/serie/capacidad y etiquetas, no solo por letra de unidad. En una sesión documentada el lector era serial `121220160204`, 64 GB nominal; `/dev/sde` y `/dev/sdf` fueron nombres del mismo lector en sesiones distintas.
3. Si la tarjeta todavía lee, haz primero una imagen sector-a-sector y guárdala en otra unidad con espacio suficiente. No uses la tarjeta avisada como destino de una imagen.
4. No formatees particiones Linux, no ejecutes reparación automática y no sustituyas `es_systems.cfg` completo sin conservar copia.

## Escenario A — Fallo de software tras actualizar el reproductor (rollback rápido)

Este escenario corrige solo la aplicación Ports; no reinstala ni modifica el sistema operativo.

### A1. Revertir en Git

1. Desde el repo, guarda o confirma los cambios que quieras conservar. Revisa `git status --short --branch` antes de cambiar de versión.
2. Comprueba si la etiqueta existe: `git tag --list v1.0-audio-ok`. En el checkout inspeccionado la lista de tags estaba vacía; si no aparece, **no** ejecutes checkout suponiendo que el nombre existe.
3. Si la etiqueta existe y estás dispuesto a entrar en detached HEAD, `git checkout v1.0-audio-ok` permite examinar/extraer esa versión. Para volver a la rama de trabajo: `git switch feat/mp3-v2-ui`.
4. Si la etiqueta no existe, localiza el commit base en `git log --oneline --decorate --all` y compara con `git show <commit>:reproductor-mp3/reproductor-v1.py`. También puedes copiar de nuevo los archivos v1 versionados desde la carpeta `reproductor-mp3/`; no uses comandos destructivos como `reset --hard` para una recuperación selectiva.
5. No borres `hola-audio`, `reproductor-v1` ni `gamelist.xml` como conjunto. El fragmento v1 permanece en `reproductor-mp3/reproductor-v1-entry.xml`. El fragmento actual de v3 está en `reproductor-mp3/reproductor-v3-entry.xml`.

### A2. Restaurar la instalación de la microSD (`F:`)

1. Apaga consola y conecta únicamente la tarjeta de trabajo. Verifica identidad y volumen FAT32 `F:` antes de escribir.
2. En `F:\ports_scripts\reproductor-v1\`, renombra los archivos actuales con sufijo de fecha o restaura los `.bak` más recientes de `reproductor-v1.py` y `reproductor-v1-launcher.sh`. Copia luego la versión v1 validada desde el repo/local de confianza. Si la v2 estaba instalada como aplicación separada, no necesitas tocar v1.
3. Si falla solo el catálogo, abre `F:\ports_scripts\gamelist.xml`, restaura `gamelist.xml.bak` fechado y conserva todas las demás entradas. Valida el XML completo; no reemplaces el archivo por el fragmento `.xml` de una app.
4. Alternativamente, para diagnóstico/reproducción mínima, vuelve a la entrada y carpeta `hola-audio`. En el repositorio esos archivos de prueba están en `reproductor-mp3/archivo/`. En la tarjeta, la carpeta instalada sigue siendo `F:\ports_scripts\hola-audio`. No cambies `es_systems.cfg`, el sistema operativo ni el `play.sh` de Música.
5. Expulsa limpiamente la tarjeta. Arranca una vez y verifica pantalla/sonido. Si el audio falla de nuevo, conserva el log completo y no repitas tras estática, pantalla negra o bloqueo.

**Control de audio al salir:** un cierre normal debe terminar con `app_exit_code=0` y el launcher debe registrar la lectura de vuelta de los controles ALSA restaurados. Si el cierre fue por pérdida de energía, el firmware puede haber quedado con mixer distinto; comprueba EmulationStation antes de asumir que el código de rollback es defectuoso.

## Escenario B — Clonación preventiva a microSD nueva (recomendado ante `HealthStatus: Warning`)

La clonación completa conserva más que los archivos visibles: MBR, tabla extendida, áreas reservadas/bootloader, particiones FAT32/FAT16/ARKOS/ext4, logo y datos de usuario. La imagen de 64 GB debe caber en la tarjeta destino; Win32 Disk Imager no debe configurarse para escribir más allá de la capacidad real de la tarjeta.

### B1. Leer y verificar la tarjeta origen

1. Usa un lector estable y conecta la microSD fuente. En Windows, identifica su disco por tamaño, modelo y serial; cierra ventanas y procesos que mantengan archivos abiertos. No aceptar prompts de “inicializar”, “formatear” o “reparar” volúmenes desconocidos.
2. Inicia **Win32 Disk Imager** como usuario con acceso al lector. En `Image File`, elige una ruta en el disco interno con al menos 64 GB libres, por ejemplo `D:\Backups\TEKKO_64GB_2026-12-16.img`.
3. Selecciona la letra asociada a la tarjeta origen (la letra `F:` es solo una referencia de sesiones previas; vuelve a verificar). Pulsa **Read** y crea el `.img` en el disco interno. Al terminar, comprueba el tamaño del `.img` contra la capacidad completa del dispositivo, incluida la tabla MBR y las áreas reservadas; si el programa leyó solo un volumen/partición o el tamaño no representa la tarjeta entera, ese archivo **no es un clon completo** y no continúes como si preservara el arranque.
4. Espera a que finalice sin desconectar el lector. Conserva el archivo original, registra tamaño y calcula SHA-256 desde Windows (`Get-FileHash -Algorithm SHA256`) cuando sea posible. La capacidad observada previamente era 63,864,569,856 bytes (~59.5 GiB binarios), aunque se vende como 64 GB. Confirma que el `.img` resultante incluye datos hasta el tamaño de disco esperado, no solo la FAT32 visible.
5. Si la lectura da errores, se congela o la tarjeta desaparece, no repitas muchas veces; conserva el resultado parcial aparte y evalúa recuperación con lectura controlada. No uses `Write` sobre el origen.

### B2. Grabar una tarjeta nueva de igual tamaño

1. Conecta la tarjeta destino y confirma modelo/capacidad; **Write destruye todo su contenido**. Verifica dos veces que no está seleccionada la tarjeta original.
2. En Win32 Disk Imager selecciona el `.img` recién creado, el dispositivo destino completo (verifica que la operación abarca la tarjeta completa, no solo la FAT32) y pulsa **Write**.
3. Espera el fin, expulsa y vuelve a insertar. Si Windows ofrece formatear la partición ARKOS/ext4, cancela.
4. Revisa que la partición FAT32 de datos abra, las carpetas y el catálogo de Ports estén presentes. Después, arranca la consola y verifica boot, audio y música sin tocar la tarjeta origen.
5. Comprueba que se conservan las 101 canciones MP3 que aparecían en el inventario/log validado (índices 0–100), si esos archivos seguían presentes en la tarjeta fuente al clonar. Es una referencia histórica, no una forma de recuperar archivos ausentes.

### B3. Usar tarjeta nueva de 128 GB o mayor

1. Primero escribe la imagen de 64 GB con Win32 Disk Imager tal como en B2. La capacidad adicional queda sin asignar; no intentes ampliar la imagen `.img` antes de grabarla.
2. Abre la tarjeta destino en **DiskGenius** y confirma de nuevo el dispositivo físico por capacidad y modelo. Examina el mapa completo antes de mover o redimensionar particiones. La disposición es MBR con particiones fuera de orden y extendidas; no “repares” la tabla ni conviertas a GPT.
3. Usa **Resize Partition** para ampliar únicamente la partición de datos FAT32 (`p1`, visible como la unidad grande con `roms`, si DiskGenius confirma que es esa partición). Conserva el comienzo/offset y límites de las particiones de sistema. No redimensiones `ARKOS`/`SYSTEM`, entorno U-Boot, kernel ni ext4 de forma improvisada.
4. Aplica y pulsa **Save All**. No desconectes durante la operación. Espera a que DiskGenius termine y expulsa la tarjeta de forma segura.
5. Verifica capacidad ampliada, que FAT32 abra, que las canciones existentes sigan presentes y que EmulationStation encuentre ROMs/música. La prueba final de arranque es necesaria: redimensionar una partición de datos no certifica sectores reservados ni bootloader.

Una clonación byte a byte preserva MBR “desbloqueado”/no estándar, tabla y particiones tal como están. No intentes corregir el MBR atípico observado por herramientas: la tarjeta existente arranca y su geometría debe preservarse.

## Escenario C — Reconstrucción sobre imagen limpia si la tarjeta fuente muere antes de clonarla

Este escenario es el último recurso. **No flashear firmware genérico de R36S/RK3326/Allwinner solo por similitud del nombre.** La evidencia disponible es mixta: placa rotulada `GA36-MB V1.2-20260416`, auditoría del userspace ARM `armhf` declarada Allwinner A33 y cadenas de U-Boot con `sunxi_flash`. Usa exclusivamente un paquete verificado como compatible con esa revisión exacta y conserva su documentación/hash. Si no se puede verificar, detenerse y obtener la imagen original de fuente fiable antes de escribir.

### C1. Flashear firmware base compatible

1. Prepara una tarjeta nueva, no la original dañada. Descarga/ubica una imagen limpia cuya compatibilidad con `GA36-MB V1.2-20260416` se haya confirmado. Verifica tamaño y SHA-256 publicado por la fuente.
2. Usa la herramienta de escritura indicada por ese firmware; si es una imagen de disco `.img` compatible con Win32 Disk Imager, elige el dispositivo destino correcto y pulsa **Write**. Esto borra el destino.
3. No uses una imagen de otra placa ni un bootloader separado “parecido”. Arranca primero la imagen limpia sin personalizaciones, para comprobar pantalla, audio y Ports.

### C2. Restaurar splash/logo y configuración Linux por WSL2

1. Apaga el equipo y conecta la tarjeta de trabajo. Comparte/adjunta el lector a WSL2 con `usbipd attach --wsl --busid 2-2` cuando ese sea el bus ID vigente. Comprueba en Windows y luego en Ubuntu modelo, serie, tamaño y particiones con `lsblk`/`findmnt`.
2. No copies comandos antiguos suponiendo `/dev/sde8`: el mismo lector se enumeró también como `/dev/sdf`. La p8 ext4 de `/storage` es la partición que contiene la configuración persistente; los mountpoints `/mnt/teko_*` dependen de la sesión.
3. Monta la ext4 en `/mnt/teko_sys` (o mountpoint elegido) solo después de confirmar origen/dispositivo y contar con imagen de respaldo. El primer examen se hace read-only; solo remonta en escritura con autorización para restaurar.
4. Si existe una copia compatible de `es_systems.cfg`, consérvala como `es_systems.cfg.bak` antes de editar y combina/restaura solo la definición Ports. Mantén `/storage/roms/ports_scripts` y `/bin/bash "%ROM_RAW%"` si son los valores de esa imagen. Si no hay copia compatible, conserva la configuración limpia: el repositorio no incluye un `es_systems.cfg` completo para reemplazarla.
5. Restaura las imágenes de arranque solo desde un respaldo del usuario o una fuente confirmada para esa placa; no están versionadas en Git. La primera imagen es `bootlogo.bmp` de p2, 640×480. La segunda es `splash-1080.raw` dentro de `SYSTEM`, en p7. `low_pwr.bmp` es el aviso de batería. El mecanismo y el procedimiento de respaldo están en [Imágenes de arranque](IMAGENES_DE_ARRANQUE.md). Antes de sustituir cualquiera de esos archivos, guarda y verifica los primeros `1732268032` bytes de la tarjeta de trabajo. Si el arranque falla, restaura esa región en lugar de reescribir la partición de ROMs.
6. Después de cambios: `sync`, `umount` del filesystem, verifica que no quede montado con `findmnt` y ejecuta `usbipd detach --busid 2-2`. No retires la tarjeta antes del desmontaje.

### C3. Restaurar scripts, catálogo y música por FAT32 (`F:`)

1. Desconecta de WSL de forma limpia y vuelve a Windows. Identifica la FAT32 de datos; asígnale `F:` solo si la letra está libre y corresponde a la tarjeta correcta.
2. Copia desde la rama/commit de Git elegido los archivos `hola-audio`, `reproductor-v1` y, si quieres probarlo, `reproductor-v2` a sus subcarpetas bajo `F:\ports_scripts\`. No mezcles nombres ni reemplaces una versión funcional sin guardar `.bak` fechados.
3. Restaura o reconstruye `F:\ports_scripts\gamelist.xml` combinando las entradas `<game>` necesarias con el contenido original de la imagen. Los fragmentos de cada app están en el repositorio; no copies un fragmento como archivo `gamelist.xml` completo.
4. Restaura música desde un respaldo personal a `F:\music\`. El repo no contiene audio y no puede reconstruir la colección del usuario. La sesión histórica vio 101 pistas; usa tu copia actual, no esa cifra como fuente de archivos.
5. Expulsa con seguridad. Arranca primero con una app conocida (Hola Audio o v1) y volumen físico bajo. Comprueba que B sale con código 0 y que el launcher deja ALSA exactamente como estaba antes; después prueba v2 por separado.

### C4. Validación posterior

- Confirma que la unidad arranca hasta EmulationStation sin bucle o pantalla negra.
- Confirma que `Ports` existe y aparecen únicamente las entradas agregadas, sin duplicados.
- Revisa logs nuevos y no reutilices logs de la tarjeta vieja como si fueran de la nueva.
- Comprueba audio y botones con una sola prueba breve a volumen inicial 10%; restaura mixer al salir.
- Mantén la tarjeta anterior y su imagen sin cambios hasta que la nueva haya pasado varias sesiones normales.

## Archivos versionados que sirven como fuente

- [Memoria técnica operativa](MEMORIA_TECNICA_IA.md)
- [README de reproductores](../reproductor-mp3/README.md)
- [Reproductor v1](../reproductor-mp3/reproductor-v1-README.md)
- [Reproductor v3](../reproductor-mp3/reproductor-v3-README.md)
- [Archivo de pruebas](../reproductor-mp3/archivo/README.md)
- [Reproductor v2 archivado](../reproductor-mp3/archivo/reproductor-v2-README.md)
- [Arquitectura y acceso físico](ARQUITECTURA_Y_ACCESO_TEKKO.md)
