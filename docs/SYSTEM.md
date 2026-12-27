# SYSTEM de la TEKKO ONE

Esta nota describe el SquashFS raíz de la tarjeta de trabajo, serie `121220160204`. La lectura es del 2026-12-26. El hash en vivo de `SYSTEM` coincidió con el respaldo de la segunda imagen `Modificada`:

`11b2a7baa04761ab40418463ef6f7cadf9dfa8f1257fde36f7d8ad85db885e2a`

`SYSTEM` mide 421666816 bytes y vive en p7. No es la partición de juegos ni `/storage`. Esta revisión no copió BIOS, claves ni hashes al repositorio.

## Qué es

Es SquashFS 4.0, LZO `lzo1x_999`, bloque 524288. El initramfs lo monta como raíz de solo lectura. La configuración que cambia con el uso está en p8.

`/etc/os-release` dice EmuELEC `4.7-Nexus_devel_20260811171003`, proyecto Allwinner, dispositivo `A33`. `LIBREELEC_ARCH` sigue diciendo `OdroidGoAdvance.aarch64`. Esa cadena no cambia la ABI observada: los binarios revisados son ARM 32 bits.

`BUG_REPORT_URL` apunta a `git@192.168.0.55:emuelec/emuelec`. Es una dirección de red privada del armado, no un servicio que esta consola publique.

## Cuentas y acceso

`/etc/passwd` tiene `root` con shell `/bin/sh` y casa `/storage`. Las demás cuentas son de servicio y no son de uso interactivo.

`/etc/shadow` no está dentro de `SYSTEM`. Es un enlace a `/storage/.cache/shadow`. En la lectura de p8, `root` tiene contraseña definida. Esa contraseña no coincidió con una lista corta de valores habituales de LibreELEC, CoreELEC, EmuELEC y nombres de esta placa. El hash no se publica aquí.

No aparecieron `sshd`, `dropbear` ni claves de host SSH. Sí están `curl`, `wget`, `nc`, `telnet` y `smbclient`. Tener el cliente no significa que haya un servidor SSH.

`debug-shell.service` puede abrir una shell de root en `/dev/ttyS2`, y solo si ese puerto serie existe.

## Servicios propios de esta placa

Además de los servicios habituales de EmuELEC, esta imagen arranca piezas `udt`:

| Servicio | Qué hace |
|---|---|
| `udt_battery.service` | Lee voltaje y carga. Si la batería baja, apaga y muestra `/flash/low_pwr.bmp`. |
| `udt_pwr.service` | Atiende el botón de encendido y suspende o reanuda. Ese botón no es un control de DraStic. |
| `udt-hotkeys.service` | Sube y baja el volumen con los botones físicos. El tope del control es 48. |
| `udt-headphones.service` | Detecta auriculares. |

`show-version.service` sigue ejecutando `/usr/bin/lsb_release`, que muestra la segunda imagen de arranque.

`userconfig-setup` copia `/usr/config` a `/storage/.config` con `--ignore-existing`. Un archivo que ya existe en storage no se pisa al arrancar.

## Red y Samba

`SYSTEM` trae `smb.conf` y `samba-config`. El recurso `[Storage]` está marcado como público y escribible. En esta imagen no aparecieron `smbd`, `nmbd` ni una unidad systemd de Samba. Hay bibliotecas de Samba y el cliente `smbclient`. Con lo leído, esta raíz no muestra un servidor Samba en marcha.

Cron solo arranca si existe `/storage/.cache/services/crond.conf`. Ese archivo existe y está vacío.

## DraStic dentro de SYSTEM

La copia de fábrica en `/usr/config/emulationstation/scripts/drastic/config/drastic.cfg` no es la que usa la consola si p8 ya tiene su propio archivo.

En esa copia de `SYSTEM`:

- la tapa está sin asignar (`65535`);
- Swap Orientation B del mando vale `1036`, el clic del stick derecho;
- el menú vale `1035`, el clic del stick izquierdo;
- Swap Orientation A vale `1031`, el gatillo derecho.

En p8, antes del ajuste del 2026-12-26, la tapa ya estaba en `1036` y Swap Orientation B seguía también en `1036`. Por eso el mismo clic podía cerrar la tapa y cambiar el acomodo. Ese ajuste dejó Swap Orientation B del mando en `65535`. Después se reasignó R2: en p8, Swap Orientation A quedó en `65535` y Swap Orientation B quedó en `1031`. La copia de `SYSTEM` no se modificó.

`install_drastic.sh` descarga un paquete desde GitHub. Esta nota no indica cómo obtener BIOS de otros sistemas.

## Secretos del fabricante

La revisión del 2026-12-26 se hizo sobre la copia extraída de este mismo `SYSTEM`, hash `11b2a7baa04761ab40418463ef6f7cadf9dfa8f1257fde36f7d8ad85db885e2a`. No se escribió la tarjeta. No se publican valores de contraseñas, hashes ni archivos de identidad.

- Los scripts y el binario `udt` de esta placa no contienen contraseñas, tokens ni claves.
- No hay claves SSH de host, claves privadas de usuario ni archivos WireGuard u OpenVPN con credenciales. Solo está el ejemplo `openvpn.service.sample`.
- Los certificados encontrados son almacenes públicos de autoridades, no claves de esta consola.
- `/etc/shadow` y `/etc/machine-id` son enlaces a `/storage/.cache`. La identidad vive en p8, no dentro de `SYSTEM`.
- En la copia de fábrica, `global.retroachievements.password` está vacío. Los scripts de WiFi piden o leen la clave; no traen una red fija.
- Los ejemplos de montaje CIFS traen usuario y contraseña de muestra. No son una cuenta en uso de esta consola.
- `smb.conf` marca recursos como públicos. En esta imagen no apareció un servidor Samba en marcha.
- `SYSTEM` incluye un `auth.log.1` de fábrica. No se copia al repositorio.
- `/usr/bin/lrz` es ejecutable y escribible por cualquiera. No es un secreto, pero conviene no tratarlo como archivo de confianza.

La contraseña de `root` sigue solo en p8. Esta revisión no la publica.

## Límites

- No se ejecutaron binarios ARM de esta imagen.
- No se reconstruyó `SYSTEM`.
- No se publican hashes de contraseña, BIOS ni archivos de identidad.
- Un cambio en `SYSTEM` pide respaldo de arranque y no forma parte de este ajuste de DraStic.
- La revisión de secretos del fabricante no autoriza a copiar logs, claves ni hashes al repositorio.
