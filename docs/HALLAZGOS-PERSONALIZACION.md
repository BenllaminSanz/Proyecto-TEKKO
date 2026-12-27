# Hallazgos de personalización

Registro de las iteraciones de interfaz realizadas por el usuario en una microSD de trabajo. No se incluyen aquí los recursos modificados, porque parte del material es personal o tiene condiciones de redistribución no verificadas.

## Tema JEBES

- La primera adaptación del tema añadió fuentes Space Grotesk y un overlay de logotipo, además de cambios de color. Al seleccionarla, la consola quedó cargando indefinidamente y el usuario tuvo que apagarla. No hay registros de consola; **la causa exacta no se conoce**.
- Se observaron riesgos posibles en diferencias de XML/rutas, el elemento de imagen añadido, atributos, compatibilidad del tema o transferencia de archivos. No hay evidencia suficiente para atribuir el bloqueo a uno de esos factores.
- Se preparó una variante conservadora a partir del tema incluido de fábrica: conserva su estructura, recursos y tipografías, y limita el cambio visual a los colores explícitos del XML principal. El usuario confirmó que esta variante carga correctamente.
- La versión conservadora confirmada no se empaqueta aquí. El tema de base declara CC BY-NC-SA 4.0 y hay recursos de terceros; las fuentes JEBES proceden de material local. No se verificaron todos los derechos necesarios para redistribución pública.

## Otros cambios comunicados

- El usuario confirmó que el bootlogo JEBES ampliado se visualiza en su consola. El 2026-12-19 también confirmó que la primera imagen cambió al pasar ese mismo `bootlogo.bmp` a modo oscuro.
- El usuario confirmó que los iconos de batería ya se ven en la pantalla. Después se homologaron al tema oscuro en `E:\bat`. No se modificaron fuentes SFT propietarias.
- Los archivos de `launchimages` se usaron primero como prueba de arranque. Esa prueba no cambia la segunda imagen de encendido. Después se sustituyeron por versiones oscuras del arte JEBES de carga, para alinearlos con el bootlogo actual.
- Al abrir un juego, la pantalla “R36S / Please Wait” salía de `/storage/.config/splash/loading-game.png`. `emuelecRunEmu.sh` la muestra con `mpv`. El mismo PNG de R36S estaba también en `loading-game-std.png`, `retroarch.png`, `splash-1080.png` y `splash-std.png`. Esos PNG se sustituyeron en storage por una pantalla TEKKO `Cargando`. No son la segunda imagen de encendido. El usuario confirmó después que la homologación se ve bien. Esa pantalla de carga es una imagen fija.
- La segunda imagen es `splash-1080.raw` dentro de `SYSTEM`. El usuario confirmó en consola la pantalla verde de prueba y, después, la versión TEKKO con el subtítulo `Modificada` y los colores del bootlogo oscuro. En esa última prueba el sistema arrancó. El mecanismo y el respaldo están en [Imágenes de arranque](IMAGENES_DE_ARRANQUE.md). La raíz de solo lectura está en [SYSTEM](SYSTEM.md). El mapeo de DraStic está en [Uso de la consola y emuladores](USO-Y-EMULACION.md).
- Se copiaron tres MP3 aportados por el usuario a su tarjeta de trabajo. Son archivos personales y no forman parte de esta publicación.
- La tarjeta original y sus imágenes de respaldo debían permanecer intactas; las pruebas se realizaron sobre una tarjeta duplicada.

## Guía para continuar con seguridad

1. Mantener el tema conservador funcional y probar cada cambio nuevo en otra copia.
2. Cambiar una sola clase de recurso por iteración, anotar ruta/nombre y validar la consola antes de seguir.
3. Conservar respaldos fuera del repositorio y no publicar canciones, ROMs, BIOS, fuentes ni recursos de terceros sin permisos confirmados.
4. Ante un bloqueo de tema, volver al tema funcional desde la tarjeta de trabajo; no reparar ni reflashear particiones de arranque para corregir un problema de interfaz.

Los resultados de esta página proceden de confirmaciones del usuario y del informe de la sesión. No se proporcionan aquí artefactos para repetir las pruebas.
