# Menú «Ports» de EmulationStation

Estos archivos preparan un sistema visible llamado **Ports**, que lista dos scripts ubicados en la carpeta ya observada `/storage/roms/ports_scripts`:

1. `星露谷物语` (Stardew Valley), mostrado con su nombre chino pero ejecutando `Stardew Valley.sh`.
2. `Hola Mundo`, que ejecuta `hola-mundo.sh`.

## Qué copiar a la tarjeta de pruebas

En la partición FAT32 visible como `F:`:

```text
F:\ports_scripts\Stardew Valley.sh     (ya estaba en la tarjeta analizada)
F:\ports_scripts\hola-mundo.sh        (launcher de esta PoC)
F:\ports_scripts\hola-mundo           (binario ARMHF; necesario para que abra la pantalla SDL)
F:\ports_scripts\gamelist.xml         (listado de las dos entradas)
```

El nombre chino solo es el texto que aparece en la interfaz. El hallazgo previo encontró ese juego como `星露谷物语`, y encontró el archivo real `Stardew Valley.sh`; por eso el listado nuevo usa el nombre de archivo observado y conserva el nombre chino de presentación. **Antes de reemplazar el gamelist, comprueba en tu tarjeta que el script se llame realmente `Stardew Valley.sh`.** Si la tarjeta de trabajo tiene un nombre distinto, cambia solo el valor de `<path>` para que coincida exactamente.

## Añadir el sistema de menú

1. Apaga la consola desde EmulationStation y trabaja únicamente con la microSD de pruebas.
2. Haz copias de seguridad de `F:\ports_scripts\gamelist.xml` y del archivo `es_systems.cfg` que usa esa instalación.
3. Añade el bloque de [`ports-system-entry.xml`](ports-system-entry.xml) dentro del `<systemList>` activo de `es_systems.cfg`. No reemplaces el archivo completo. Este archivo está en la parte Linux del sistema, no necesariamente en `F:`; si no tienes acceso a una herramienta de configuración del sistema desde EmulationStation, los archivos copiados a `F:\ports_scripts` por sí solos no pueden crear un elemento nuevo del carrusel.
4. El nombre interno `tekko_ports` es deliberadamente único; el nombre mostrado es `Ports`. Si ya existe un sistema con `<name>tekko_ports</name>`, no dupliques la entrada: revisa la existente y adapta una sola definición.
5. Copia `ports-gamelist.xml` como `F:\ports_scripts\gamelist.xml` si quieres el listado exacto con esas dos entradas. Si el listado de la tarjeta contiene otros juegos, conserva sus entradas y agrega solo los dos bloques `<game>` del ejemplo.
6. Asegura que los scripts sean ejecutables si el montaje lo permite:

   ```sh
   chmod +x /storage/roms/ports_scripts/Stardew\ Valley.sh
   chmod +x /storage/roms/ports_scripts/hola-mundo.sh
   chmod +x /storage/roms/ports_scripts/hola-mundo
   ```

    El comando `bash "%ROM%"` permite lanzar scripts de la partición FAT32 aunque no conserve el bit ejecutable y conserva el nombre de Stardew, que contiene espacios. Se usa Bash porque el lanzador de Stardew existente tiene sintaxis Bash.

7. Enciende la consola. Si EmulationStation no actualiza la lista por sí mismo, reiníciala desde el menú o apaga y vuelve a encender. Debe aparecer **Ports** en el carrusel. Si ya tienes una entrada de sistema `ports` en el carrusel, no agregues una definición duplicada: puedes adaptar esa existente para que apunte a `ports_scripts`.

## Sobre Hola Mundo

El fuente C y el lanzador están en este paquete. **El binario ARMHF no está incluido ni se compila al copiar los archivos**: la PoC aún necesita compilarse para Linux armhf compatible con la consola. Si se instala solo el script, el elemento aparecerá pero registrará que falta el ejecutable en `F:\ports_scripts\hola-mundo.log` y volverá al menú. No uses un binario de Windows o de PC.

## Si Stardew no aparece o no inicia

- Comprueba que `Stardew Valley.sh` existe exactamente con ese nombre, incluidos espacios y mayúsculas.
- Comprueba que `ports-gamelist.xml` se haya copiado como `F:\ports_scripts\gamelist.xml`, no como `ports-gamelist.xml`.
- La entrada previa que encontramos apuntaba a `./星露谷物语.sh`, mientras que el archivo observado se llamaba `Stardew Valley.sh`; la diferencia puede haber dejado obsoleta aquella entrada.
- Para revertir, restaura `es_systems.cfg` y `gamelist.xml` desde sus copias de seguridad.

El fragmento `es_systems.cfg` es una propuesta concreta, no una lectura de la configuración activa: el archivo activo de la partición Linux no estaba disponible para confirmar las reglas de comando, ubicación del archivo ni si ya existe un sistema Ports. No se ha escrito nada en la consola. No sobrescribas la definición general ni otras entradas del sistema. Si no tienes un método desde la propia consola para editar este archivo, necesitarás acceso a la microSD de trabajo o una vía de administración de archivos; no puedo hacer que el menú cambie directamente desde este repositorio.
