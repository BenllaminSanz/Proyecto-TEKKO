# Mapa del Proyecto TEKKO ONE

Índice compacto y vigente de la estructura del repositorio. Para el detalle técnico operativo consulta [`docs/MEMORIA_TECNICA_IA.md`](docs/MEMORIA_TECNICA_IA.md) y el [`README.md`](README.md) principal.

## Árbol principal

```text
Proyecto-TEKKO/
├── README.md                    # Portada general del monorepo
├── CHANGELOG.md                 # Historial cronológico de cambios y hitos
├── contexto_proyecto.md         # Este mapa rápido del repositorio
├── docs/                        # Documentación técnica de hardware, arranque y emulación
│   ├── MEMORIA_TECNICA_IA.md    # Referencia técnica viva (hardware, audio, controles, Git)
│   ├── ARQUITECTURA_Y_ACCESO_TEKKO.md
│   ├── GUIA_RESTAURACION_Y_MIGRACION.md
│   ├── USO-Y-EMULACION.md
│   ├── PARTICION_LINUX.md
│   ├── SYSTEM.md
│   ├── IMAGENES_DE_ARRANQUE.md
│   ├── HALLAZGOS-PERSONALIZACION.md
│   └── analisis-arranque-tekko.md
├── reproductor-mp3/             # Línea Ports del reproductor MP3 nativo
│   ├── README.md
│   ├── reproductor-v4.*         # Versión actual confirmada en consola física
│   ├── reproductor-v3.*         # Versión estable anterior (intacta)
│   ├── reproductor-v1.*         # Punto de reversión validado en hardware
│   └── archivo/                 # Experimentos y sondas anteriores (hola-audio, v2, play.sh)
├── slacker-u/                   # Videojuego isométrico Slacker U (Windows + TEKKO ONE)
│   ├── README.md
│   ├── RUTA_DISENO.md           # Documento maestro de campaña (Caps. 1–6)
│   ├── slacker-u.py             # Punto de entrada dual (Tkinter/PIL y libSDL2)
│   ├── jugar-en-windows.bat     # Lanzador portable en Windows
│   ├── slacker-u-launcher.sh    # Lanzador Ports en TEKKO ONE (LF)
│   ├── slacker-u-entry.xml      # Fragmento XML para gamelist.xml
│   ├── slacker_u/               # Motor modular, renderizado, arte y data/*.json
│   └── tests/                   # Suite unitaria de Slacker U
├── slacker-studio/              # Motor de edición local de pixel art modular y salas
│   ├── README.md
│   ├── abrir-editor.bat         # Inicia servidor web del estudio unificado
│   ├── sincronizar-juego.bat    # Exporta assets -> slacker-u/slacker_u/data/modular_chars.json
│   ├── fase0_base/              # Paleta oficial 42 colores y bases
│   ├── gen2_hijo2_base/         # Referencias base 40x72
│   └── modular_v1/              # Scripts Python, room_editor.js, modules/, furniture/, recipes/
├── tests/                       # Pruebas unitarias de reproductores MP3 y consola
└── archivo/                     # Prototipos históricos aislados (hola-mundo-tekko)
```

## Resumen de estado vigente

- **Hardware TEKKO ONE:** placa `GA36-MB V1.2-20260416`, Allwinner A33 (`armhf`, Python 3.11), GPU Mali-400, panel `640x480`, EmuELEC 4.7. Botón `FN` descartado por ausencia de señal eléctrica en PCB.
- **Reproductor MP3:** `reproductor-v4` validado en consola física (Parche Audio v3.1, volumen unificado `0–100%`, ahorro de pantalla con `X >= 0.7 s`, carátulas con `libturbojpeg`/`libpng16`, `BTN_START=9`).
- **Slacker U:** Cap. 1 activo con motor modularizado (`engine.py` y `pixel_art.py` como fachadas), arte `40x72` en paleta oficial de 42 colores, 3 ranuras v4 y 5 finales.
- **Slacker Studio:** integrado en el repositorio con rutas portables y sincronización directa hacia `slacker-u/`.
