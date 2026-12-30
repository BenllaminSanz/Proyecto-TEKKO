# Test de hardware físico: USB-C OTG y segunda ranura TF2

Diagnóstico **100 % de solo lectura** sobre el hardware para validar en la consola **TEKKO ONE / R36S (`GA36-MB V1.2-20260416`, Allwinner A33, EmuELEC 4.7)** si el puerto **USB-C OTG** y la ranura **TF2-GAME** funcionan físicamente y en qué modo operan.

No formatea tarjetas, no monta particiones en escritura ni modifica la configuración del sistema; únicamente escribe `RESUMEN.txt` y `test-otg-tf2.log` en su propia carpeta.

---

## 1. Qué necesitas antes de empezar

1. **Para probar TF2:** una microSD **prescindible** (sin datos importantes) formateada en **FAT32** con al menos un archivo cualquiera dentro.
2. **Para probar OTG (modo Host):**
   - Un adaptador **USB-C a USB-A OTG**.
   - Un **ratón USB con luz óptica** o un **pendrive USB en FAT32** (mejor si tiene LED indicador: si el LED ni siquiera enciende al conectarlo, ya sabrás al instante que el puerto no entrega 5 V).
   - *(Opcional pero muy útil si el LED no enciende)*: un **hub USB con alimentación externa** para distinguir si solo faltan los 5 V de salida o si tampoco existen las líneas de datos `D+/D-`.
3. **Para probar OTG (modo Device hacia PC, prueba separada):** un cable **USB-C de datos** (no solo de carga) y tu laptop con Windows.

---

## 2. Instalación en la microSD principal (`TF1-OS`)

> **Seguridad:** apaga la consola por completo antes de retirar la microSD. En Windows, confirma que la unidad `F:` corresponde a tu tarjeta de trabajo (serie `121220160204`, ~64 GB) antes de copiar.

1. Crea la carpeta `F:\ports_scripts\test-otg-tf2\`.
2. Copia dentro el archivo:
   - `test-otg-tf2-launcher.sh`
3. Abre `F:\ports_scripts\gamelist.xml` (haz primero una copia de respaldo `gamelist.xml.bak`) y **anexa** el bloque de `test-otg-tf2-entry.xml` justo antes de `</gameList>` (**no reemplaces** el archivo completo):

```xml
<game>
  <path>./test-otg-tf2/test-otg-tf2-launcher.sh</path>
  <name>Test Hardware OTG + TF2</name>
  <desc>Diagnostico fisico de solo lectura para validar si el puerto USB-C OTG y la segunda ranura TF2 funcionan en la TEKKO ONE.</desc>
</game>
```

4. Expulsa la microSD de forma segura desde Windows e insértala de nuevo en `TF1-OS`.

---

## 3. Cómo ejecutar las pruebas en la consola

### Prueba A — Detección en frío + Hotplug (OTG Host y TF2)

1. Con la consola **apagada**:
   - Inserta la microSD prescindible (FAT32) en la ranura **TF2**.
   - Conecta el adaptador **USB-C OTG** + **ratón USB o pendrive** en el puerto **OTG** (fíjate si enciende algún LED en el ratón/pendrive).
2. Enciende la consola y entra a **Ports -> Test Hardware OTG + TF2**.
3. El script hará automáticamente:
   - **Fase 1 (0–2 s):** captura todo el estado inicial de controladores MMC (`TF2`), controladores USB/OTG, `dmesg`, particiones y dispositivos conectados.
   - **Fase 2 (15 s de vigilancia en vivo):** durante esos ~15 segundos, **desconecta y vuelve a conectar** el adaptador OTG (y si puedes, saca y vuelve a meter la microSD de TF2) para verificar si el kernel detecta inserción en caliente (*hotplug*).
   - **Fase 3 (3 s):** guarda `RESUMEN.txt` y `test-otg-tf2.log` y regresa solo a EmulationStation.
   *(Nota: si la pantalla se ve negra mientras corre, es normal en algunos modos de EmuELEC; espera ~20 segundos hasta volver automáticamente al menú).*

### Prueba B — Modo Device (consola conectada a PC Windows)

Esta prueba comprueba si el puerto USB-C OTG sirve para datos en modo **dispositivo** (ADB, MTP o almacenamiento masivo hacia la PC):

1. Enciende la consola normalmente (hasta el menú de EmulationStation).
2. Conecta el puerto **OTG** de la consola a tu PC Windows usando un **cable USB-C de datos**.
3. En Windows, abre el **Administrador de dispositivos** (`Win + X -> Administrador de dispositivos`) o ejecuta en PowerShell:
   ```powershell
   Get-PnpDevice -PresentOnly | Where-Object { $_.InstanceId -like 'USB*' } | Format-Table Status, Class, FriendlyName, InstanceId -AutoSize
   ```
4. Anota si Windows emite sonido de conexión USB o aparece algún dispositivo nuevo (Android/ADB, Allwinner, MTP, dispositivo desconocido, o **absolutamente nada**).

---

## 4. Cómo leer e interpretar los resultados

Apaga la consola, inserta la microSD de `TF1-OS` en Windows y abre:
- `F:\ports_scripts\test-otg-tf2\RESUMEN.txt` (veredicto rápido).
- `F:\ports_scripts\test-otg-tf2\test-otg-tf2.log` (evidencia técnica completa: `sysfs`, `dmesg` y cambios *hotplug*).

### Interpretación rápida

| Componente | Resultado en el log | Qué significa físicamente |
|---|---|---|
| **TF2** | Aparece `/dev/mmcblk1` (y/o `mmc1:...` o `mmc2:...`) | **Funciona físicamente.** Solo faltaría configurar/montar si EmuELEC no la monta sola. |
| **TF2** | Existen `mmc0` y `mmc1`/`mmc2` en `/sys/class/mmc_host`, pero sin `/dev/mmcblk1` y sin eventos en `dmesg` | El kernel tiene el controlador, pero la ranura física está desconectada, sin pines o sin señal *Card Detect*. |
| **TF2** | Solo existe `mmc0` en `/sys/class/mmc_host` y cero menciones a `mmc1`/`mmc2` | El firmware/kernel actual ni siquiera habilita un segundo bus SD (o el PCB no lo cablea). |
| **OTG** | Aparece un dispositivo externo (`VID:PID` distinto de `1d6b`) en `/sys/bus/usb/devices` o `/dev/sd*` / `/dev/input/event*` | **Funciona en modo Host.** Puedes usar mandos USB, teclados, pendrives o adaptadores compatibles. |
| **OTG** | Hay `root hub` (`usb1`/`usb2`), pero el LED del ratón/pendrive **no enciende** y no hay eventos en `dmesg` | El puerto probablemente **no suministra 5 V (VBUS boost)**. Repite la prueba con un **hub USB con alimentación externa**. |
| **OTG** | No enciende el LED, cero cambios en `dmesg` (ni con hub alimentado) y Windows no detecta nada en Prueba B | Puerto USB-C cableado **solo para carga** (sin líneas `D+/D-` o controlador deshabilitado en PCB/kernel). |
| **OTG** | No funciona como Host, pero en Prueba B Windows sí detecta un dispositivo USB | Funciona **solo en modo Device/Gadget** (hacia PC), no como Host OTG. |

Cuando tengas `RESUMEN.txt` y `test-otg-tf2.log`, compárteme su contenido (sin datos privados) y te confirmo con exactitud qué soporta el hardware y si se puede aprovechar en EmuELEC.
