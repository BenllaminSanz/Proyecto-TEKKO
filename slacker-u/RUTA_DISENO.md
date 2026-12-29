# Slacker U — Documento Maestro de Diseño

Documento maestro vivo para guiar el diseño y desarrollo incremental de **Slacker U** en **Windows** (`Tkinter/PIL`) y **TEKKO ONE** (`640x480`, `libSDL2` 2.0.9, Python 3.11, ARM32).

> **Regla de trabajo:** Primero consolidamos la **Edición Definitiva del Capítulo 1** antes de desarrollar en código los Capítulos 2–6.

---

## 1. Visión, Pilares y Estado Actual

- **Concepto:** Comedia universitaria isométrica estilo *Habbo Hotel* inspirada en *Crazy Campus* (Gameloft, 2007). Sobrevive a la universidad hasta graduarte **haciendo el menor esfuerzo posible**… aunque siempre existe el camino correcto (estudiar / hacerlo tú mismo), que es el más exigente frente a las rutas de amistad, dinero y travesuras.
- **Tono:** Comedia ligera universitaria con corazón, rivalidades absurdas y oportunidad de ser gamberro.
- **Estructura:** Campaña por capítulos (~6 capítulos hasta la graduación), con rejugabilidad por finales, reputación de tribus y relaciones con tus mejores amigos.

### Base ya implementada en Capítulo 1 *(verificada, 27/27 tests)*
- Motor dual Windows (`Tkinter/PIL`) + TEKKO ONE (`libSDL2` 2.0.9, mando `micro_gamepad` con `Start=9`, `Select+Start` salida limpia).
- **3 salas isométricas:** Cuarto 204, Patio Central y Cafetería *El Grano Tostado*, con caminata 8 direcciones y colisiones AABB.
- **4 NPCs clásicos:** Leo (Slackers), Maya (Nerds), Bruno (Hippies) y Valeria (Populars), con menú social (*Charlar, Chiste/Broma, Halagar, Regalo/Soborno, Pedir Favor*), diálogos de 3 días (`LUN–MIE`) y barks reactivos.
- **Gestión diaria y reloj por acciones:** `ENE`, `HAM`, `ANI`, `$`, reloj `LUN 09:00 → MIE 18:00`, desmayos, inventario y minijuego **Barista Exprés**.
- **5 finales del Cap. 1** y premisa narrativa unificada (**Prof. Rigoberto Salgado "El Filtro"**, ensayo de 30 páginas en APA 9.ª ed., `Ensayo_FINAL_v1.docx`).
- **Guardado v4 por ranura (3 ranuras independientes):** `saves/slot1..3.json` con **finales descubiertos exclusivos de cada ranura** (retrocompatible con v1–v3) y **borrado de ranura con modal de confirmación** (`[V]` PC / `[Y]` TEKKO).
- **UI nativa 1:1 `640x480`:** Menú principal con logo pixel-art *"SLACKER U"* (sin contador global de finales), pantalla de final en resolución nativa, icono de smartphone moderno en el HUD y mensajes de teléfono desplazables.

---

## 2. Arco Completo por Capítulos (~6 Capítulos hasta la Graduación)

- **Cap. 1 — La Tarea Imposible:** Introducción a las mecánicas base (gestión diaria, reloj por acciones, relaciones, minijuego Barista y 5 finales). *Se actualizará con la Edición Definitiva antes de abrir Cap. 2+.*
- **Cap. 2 — La Clase Somnífera:** Presenta el **Salón de Clases**, la mecánica de **materias estilo *Crazy Campus***, el debut de **Max Herrera** y **Annie Delgado** (*Mejores Amigos*), y el debut de las 3 nuevas tribus (**Frikis, Emos y Fiesteros**).
- **Cap. 3 — Sobreviviendo la Semana:** Hay que recolectar la **renta mensual**, comprar **materiales escolares** y pagar una **deuda** a la antagonista **Mónica Montalvo**. Introduce **nuevas zonas** y los **4 trabajos con minijuego propio**.
- **Cap. 4 — La Fiesta Clandestina:** Presenta al resto de personajes secundarios de las 7 tribus, desarrolla a fondo la historia con **Max** y **Annie**, y escala el choque directo con **Mónica Montalvo** (que quiere cazar la fiesta).
- **Cap. 5–6 — Crisis de Parciales / Beca → Operación Graduación:** Recta final con **finales variables** según desempeño académico, progreso con las 7 tribus y **finales extra con los Mejores Amigos** (Max, Annie o los 3 juntos si ambos llegan al máximo de corazones), además de la posibilidad de reprobar/recursar.

### Continuidad entre capítulos
- Los capítulos posteriores duran el tiempo necesario salvo cuando un capítulo defina plazos o límites específicos (ej. fecha de renta).
- Al cerrar cada capítulo se muestra un **mensaje de intro/adelanto** del siguiente capítulo.
- **Progreso real heredable en la misma ranura:** se conservan **dinero, decorativos/mejoras del Cuarto 204, ropa, los 4 atributos, relaciones con Max/Annie y niveles de tribus**, además del **bono particular** que otorga el final obtenido en el capítulo anterior.
- **Rejugabilidad de capítulos:** el jugador puede regresar a capítulos anteriores para desbloquear otros finales, pero la línea principal continúa siempre tomando el **último final obtenido** en el capítulo anterior.

---

## 3. Protagonista, Cuarto 204, Mecánicas Sims, Clases y Trabajos

### Creación de personaje y Armario
- Al iniciar nueva partida se define: **nombre del personaje**, **género (Hombre / Mujer)** y **vestuario inicial**.
- La ropa/apariencia puede cambiarse después desde el **Armario** del Cuarto 204.

### Cuarto 204 evolutivo (sin editor libre)
- El cuarto mejora conforme ganas dinero comprando en la **Tienda de Baratijas y Muebles**: cada compra coloca o mejora objetos en espacios fijos del cuarto, elevando su apariencia y otorgando beneficios reales estilo *Los Sims* (sin necesidad de un editor complejo).
- **Economía de mejoras:** los **decorativos/baratijas** son relativamente baratos; las **mejoras funcionales de muebles** son caras.
- **Base permanente (siempre presente):** cama, computadora/escritorio, mini-refri y armario.
- **Inicio "universitario fachoso":** bote de basura, latas y ropa tirada en el suelo, **pósters "calientes" (cambian según si elegiste hombre o mujer)** y la **consola TEKKO**.
- **Bonos pasivos reales estilo Sims:** mejor cama = mejor recuperación de energía; mejor PC = estudiar más rápido; cartuchos TEKKO = recuperar ánimo más rápido; refri surtido = comida barata en casa; armario/espejo = Facha/Carisma.

### Necesidades estilo Sims (4 barras) y penalizaciones
- **Energía (`ENE`):** al llegar a `0` o pasar de medianoche (`00:00`) → desmayo (despiertas tarde en tu cuarto con penalización de Ánimo).
- **Ánimo (`ANI`):** al llegar a `0` → bajona universitaria (rindes la mitad estudiando; la consola TEKKO, amigos o actividades lo recuperan).
- **Hambre (`HAM`):** al llegar a `0` → no te puedes concentrar (impide estudiar o trabajar hasta comer).
- **Higiene / Facha (`HIG`):** al llegar a `0` → nubecita verde estilo *Los Sims*; Mónica y los Populares te regañan/evitan y **no puedes trabajar de Barista ni Bartender** hasta bañarte en el **Baño Compartido** del pasillo (a Slackers y Hippies les da igual o incluso les caes mejor).

### 4 Atributos acumulativos
Suben con pequeños aumentos durante toda la partida y se conservan entre capítulos:
- **Intelecto** *(PC, estudiar, Biblioteca, clases dedicadas)* → mejor rendimiento académico y mejor paga como Asesor.
- **Carisma** *(armario/facha, socializar)* → mejores propinas en Barista/Bartender y facilidad social/romance.
- **Colmillo** *(consola TEKKO, Slackers, calle)* → mejor desempeño en modo Flojo de clases, mejores tratos en la Tienda de Baratijas y esquivar a Mónica.
- **Fitness** *(actividad física, Gimnasio y Canchas)* → aumenta **fuerza y velocidad al caminar**.

### Sistema de Materias y Bloque de Clases (Cap. 2+)
- **Un solo bloque de clases por la mañana, de Lunes a Viernes**, con **una materia diferente cada día** (5 materias persistentes a lo largo de la carrera que deben aprobarse para graduarse).
- **El mismo Prof. Rigoberto Salgado** imparte todas las materias (broma recurrente por recortes de presupuesto).
- Al entrar a clase se juega un **minijuego que cambia según el estilo de alumno elegido**:
  - **Dedicado** *(vibra Annie)*: mayor nota, consume más energía/ánimo.
  - **Flojo** *(vibra Max)*: conserva energía/ánimo con riesgo de ser descubierto por Salgado.
- Al terminar el minijuego se sale al **Salón de Clases** para interactuar con los compañeros y con el Prof. Salgado.
- **Saltarse la clase ("pinta"):** deja la mañana libre para trabajar o avanzar con tribus, a cambio de penalización académica y riesgo de reporte/multa si **Mónica Montalvo** te atrapa rondando en horario escolar.

### Los 4 trabajos (minijuegos internos autocontenidos)
1. **Barista** *(Cafetería)* — *Barista Exprés* *(implementado)*.
2. **Bartender** *(Bar "El Sótano", Cap. 3+)* — preparar la bebida correcta antes de que el cliente pierda paciencia y se vaya *(escala con Carisma)*.
3. **Asesor / Tutor** *(Biblioteca, Cap. 3+)* — calificar exámenes a contrarreloj (`BIEN` / `MAL`) con preguntas sencillas de matemáticas/cultura general y respuestas cómicas de universitarios *(escala con Intelecto)*.
4. **Mandadero** *(Bodega de Limpieza en el Pasillo de la Residencia, Cap. 3+)* — minijuego interno en un **minimapa** donde corres del punto A al punto B antes de que se agote el tiempo *(escala con Fitness)*.

---

## 4. Navegación, Mapa General, Ritmo del Tiempo y Teléfono

### Navegación híbrida y Mapa General
- **Puertas físicas** dentro de áreas contiguas + **Mapa General** accesible desde su botón directo o la pestaña del teléfono.
- **Funcionamiento del Mapa General:** marca tu ubicación actual, muestra en **gris** las zonas/áreas aún no accesibles, coloca un **ícono en cada zona** cuando hay una misión o evento activo, y permite elegir **Zona → Área específica** mostrando el **costo de tiempo en minutos** (estilo *Crazy Campus*). Comprar patineta/bici o subir nivel con los **Slackers** reduce el tiempo de traslado.

### Ritmo del reloj
- **Pausado** al hablar con NPCs, consultar el mapa o usar el teléfono.
- **Lento** al caminar explorando.
- **Avanza por bloques** al viajar entre zonas o ejecutar acciones.

### Las 5 Zonas del Mapa General
1. **Residencia Estudiantil** *(activa en Cap. 1)*
   - **Cuarto 204** *(Cap. 1)*: base del jugador (cama, PC, refri, armario, consola TEKKO, baratijas y mejoras).
   - **Pasillo y Baño Compartido** *(Cap. 1)*: regadera para **Higiene**, vida de vecinos y puerta a la **Bodega de Limpieza** *(trabajo de Mandadero en Cap. 3+)*.
   - **Azotea** *(gris en Cap. 1 → Cap. 2+)*: pláticas con amigos y eventos nocturnos.
2. **Campus Central** *(activa en Cap. 1)*
   - **Explanada / Patio** *(Cap. 1)*: zona grande y abierta que cumple la función de patio y área verde, con rotación de varios NPCs según día y hora (ej. **perrito el martes por la mañana** y **Hippies**).
   - **Cafetería** *(Cap. 1)*: comida, básicos para el refri, trabajo de **Barista** y **Prof. Salgado** en las mañanas.
   - **Biblioteca** *(Cap. 1)*: estudio, **Nerds** y trabajo de **Asesor** *(Cap. 3+)*.
   - **Salón de Clases** *(gris en Cap. 1 → Cap. 2+)*: bloque matutino L–V con Salgado e interacción post-clase.
3. **Zona Deportiva** *(toda en gris en Cap. 1 → Cap. 2+)*
   - **Gimnasio**
   - **Canchas**
   - **Gradas** *(Emos y eventos discretos)*
4. **Avenida Comercial** *(activa en Cap. 1 solo la Tienda)*
   - **Tienda de Baratijas y Muebles** *(Cap. 1)*: decorativos baratos, mejoras caras para el cuarto, cartuchos TEKKO y patineta/bici.
   - **Local Friki (Arcade & Cómics)** *(gris en Cap. 1 → Cap. 2+)*: **Frikis**, torneos y trama cosplay de Mónica.
5. **El Bulevar** *(toda en gris en Cap. 1 → Cap. 3–4+)*
   - **Bar "El Sótano"** *(Cap. 3+)*: trabajo de **Bartender** y **Fiesteros**.
   - **Edificio Abandonado** *(Cap. 4+)*: la fiesta clandestina y eventos nocturnos.

### Eventos especiales
- Al entrar a una zona dentro de un día y horario definido cumpliendo los requisitos (algunos desbloqueados solo al mejorar la relación con las tribus), se dispara automáticamente el evento especial.

### Orden oficial de pestañas del Teléfono (6 pestañas propias)
1. **Mensajes**
2. **Stats** *(necesidades, 4 atributos y calificaciones de materias)*
3. **Relaciones / Contactos** *(pestaña propia: corazones de Max/Annie y barra general de las 7 tribus)*
4. **Mochila** *(inventario)*
5. **Mapa**
6. **Sistema** *(Guardar / Cargar / Volver al título)*

---

## 5. Personajes Principales Fuera de Tribus

### Mejores Amigos *(sección aparte — no pertenecen a ninguna tribu)*
Acompañan al protagonista durante toda la historia y funcionan como sus dos mitades (**flojo + dedicado**). Ambos tienen **romance opcional** dentro del tono de comedia universitaria.
- **Max Herrera:** Flojo/friki de gran corazón, cero mala intención, un poco lento. No sabe cómo llegó tan lejos en la uni, pero sí sabe que es gracias a sus amigos. *(Complemento flojo).*
- **Annie Delgado:** Rara/e-girl pero dedicada; cuida mucho de sus amigos y siempre busca dar lo mejor de sí aunque le cueste. *(Complemento dedicado).*
- **Finales extra de Mejores Amigos:**
  - Máximo de corazones con **Max** → final con Max.
  - Máximo de corazones con **Annie** → final con Annie.
  - Máximo de corazones con **ambos** → final **los 3 juntos**.

### Antagonista — Mónica Montalvo *(Monitora del Campus)*
- Vibra tipo *Draco Malfoy* mujer: estricta, clasista con el reglamento y siempre lista para multarte o cobrarte la deuda.
- **Independiente de las tribus** (autoridad del campus), aunque puede entrelazarse con ellas según lo pida la trama.
- **Secreto vergonzoso:** Es **friki de clóset** y asiste a convenciones haciendo **cosplay** a escondidas para que nadie sepa que es ella, porque cree que le bajaría estatus.

### Profesor recurrente — Prof. Rigoberto Salgado ("El Filtro")
- **Imparte todas las materias** de la carrera (broma recurrente por recortes de presupuesto).
- Presencia física caminando/estacionado por horarios en el campus (ej. **Cafetería por las mañanas**, **Explanada / Patio** más tarde).
- Diálogos reactivos según tu progreso académico y si ya entregaste o no tus trabajos.

---

## 6. Las 7 Tribus Universitarias

### Reglas generales de tribus
- Todos los personajes llevan **nombre y apellido** (salvo quienes se identifican con sobrenombre, que lo combinan con apellido).
- Cada tribu cuenta con **1 Líder + 1 Mano Derecha + 3 Extras** (2–3 extras según sala/capítulo).
- **Misiones secundarias:** Solo los **líderes** otorgan misiones/historias secundarias opcionales; los **extras** solo ofrecen interacciones (diálogos/chismes) y únicamente intervienen en una misión si el líder lo requiere. No todos los personajes deben aparecer en todos los capítulos.
- **Barra general de tribu (3 niveles: Conocido → Compa → Honorario):** Sube interactuando con **todos** los miembros de la tribu, completando sus misiones secundarias y participando en las principales donde se involucren. Cada subida otorga una ventaja pasiva equilibrada que **no rompe la línea principal** del capítulo.

### Roster oficial

| # | Tribu | Líder (misiones) | Mano derecha | Extras (3) — solo interacción | Perfil | Ventaja pasiva por nivel |
|---|---|---|---|---|---|---|
| 1 | **Slackers** | **Leo "El Siesta" Paredes** | **Tito "Chambas" Morales** | Recursador eterno (7 años), dormilón con lentes oscuros, calculadora exacta del `6.0` | Línea cómica principal; hacer lo mínimo indispensable para terminar la uni | Ahorro de tiempo / descuentos en baratijas y atajos |
| 2 | **Nerds** | **Maya Castellanos** | **Sebas Quintero** *(enamorado en secreto de Maya; no se anima)* | Purista "cero IA", lector de tomos de 800 págs., espía secreto de historias de Valeria | Inteligentes y algo pretenciosos; se creen superiores por **no usar IA**, critican a Populares pero quieren integrarse | Bono al estudiar y avanzar tareas |
| 3 | **Hippies** | **Bruno Solís** | **Luna "Amatista" Ríos** | Del ukelele invasivo, pachecón olvidadizo, diagnostica "bloqueo energético" | Vanguardia new age, remedios alternativos, medio pachecos; tan buena onda que a veces incomodan | Mejor recuperación de energía al descansar y comer |
| 4 | **Populares** | **Valeria Del Valle** | **Mateo "Teo" Villalobos** | Influencer *"no entreguen tarea"*, capitán deportivo optimista y despistado, fashionista que recibe todo gratis | Bien parecidos, lo saben y le sacan provecho; agradables en general, a veces un poco tontos | Más propinas en trabajos y mejor trato/precios |
| 5 | **Frikis** *(incluye gamers, otakus, rol/cómics)* | **Rafa "Pixel" Mendoza** *(Gamer)* | **Kira "Neko" Tanaka** *(Otaku)* | Jugador de cartas/rol en el pasillo, speedrunner de consola en sudadera, cosplayer de cartón | Modas extrañas, pero los más genuinos y leales del campus | Ventaja en minijuegos y extras/cartuchos para la consola TEKKO |
| 6 | **Emos** | **Damián Blackwood** *(Hombre)* | **Vera Noctis** *(Mujer)* | Poeta de libreta negra, audífonos gigantes (*"meh"*), customizadora de estoperoles | Dramáticos, poéticos, sarcásticos, banda garage y muy leales | Menor pérdida de ánimo/estrés ante tropiezos y accesos discretos |
| 7 | **Fiesteros** | **Camila "Cami" Rueda** *(Mujer)* | **Santi "DJ Bass" Estrada** *(Hombre)* | Pierde un zapato en cada fiesta, dueño del carro con bocinas gigantes, fotógrafa comprometedora | Alma de la fiesta, logística clandestina, cero planes a futuro, 100% anécdotas | Sube más rápido ánimo/social y contactos nocturnos (*bartender*) |

### Mapa de relaciones y choques entre tribus
- **Crush secreto (Nerds):** **Sebas Quintero → Maya Castellanos**; nunca se anima a invitarla y termina hablando de bibliografía.
- **Romance imposible (Fiesteros ↔ Nerds):** Una chica fiestera y un nerd se ven a escondidas por miedo al qué dirán de sus respectivas tribus.
- **Crítica vs. admiración (Nerds ↔ Populares):** Los Nerds critican a Valeria y Teo por "vivir en modo fácil", pero en secreto desean ser incluidos; los Populares son amables y despistados con ellos.
- **Choque ecológico (Hippies vs. Fiesteros):** Bruno y Luna regañan a Cami y Santi por los vasos y latas en la Explanada / Patio tras cada fiesta… aunque los Hippies suelen colarse si hay música acústica.
- **Choque de vibras (Hippies ↔ Emos):** Los Hippies intentan "sanar el aura" de Damián y Vera con abrazos y cuarzos, sacándolos de quicio.
- **Alianza relajada (Frikis + Slackers + Max):** Leo y Rafa se entienden perfecto porque ninguno quiere sufrir de más; ambos respetan tu consola **TEKKO** al instante.
- **Afinidad cruzada (Annie ↔ Emos / Frikis):** Por su vibra e-girl, Annie conecta con ambos grupos sin pertenecer a ninguna tribu.
- **Todos contra Mónica Montalvo (+ su secreto cosplay):** Cacería constante contra **Fiesteros** (fiesta clandestina) y **Slackers** (faltas), choque de egos académicos con **Maya Castellanos**, y bomba de tiempo cómica si los **Frikis** descubren que es la cosplayer misteriosa de las convenciones.

---

## 7. Plan Inmediato — Edición Definitiva del Capítulo 1 *(antes de codificar Cap. 2+)*

1. **Creación de personaje + Armario:** Elegir nombre, género (**Hombre / Mujer**) y vestuario al empezar nueva partida; cambiar ropa luego en el Armario del Cuarto 204.
2. **Cuarto 204 fachoso + Tienda de Baratijas y Muebles:** Base fija (cama, compu, refri, armario) + arranque fachoso (bote de basura, latas/ropa en el suelo, **pósters según género**, **consola TEKKO**) + **decorativos baratos** y **mejoras caras con bonos reales estilo Sims** en espacios fijos.
3. **Mapa General de 5 zonas + ritmo de reloj:** Activas en Cap. 1: *Cuarto 204*, *Pasillo y Baño Compartido*, *Explanada / Patio* grande, *Cafetería*, *Biblioteca* y *Tienda de Baratijas y Muebles*; el resto visible en **gris**. Selección **Zona → Área** con costo de tiempo, íconos de eventos/misiones y reloj **pausado** en diálogos/mapa/teléfono, **lento** al caminar y por **bloques** al viajar/actuar.
4. **Sistema Sims ligero + Teléfono reordenado:** 4 necesidades (**Energía, Ánimo, Hambre, Higiene**) + 4 atributos (**Intelecto, Carisma, Colmillo, Fitness**) y Teléfono de 6 pestañas en orden oficial: **`Mensajes → Stats → Relaciones → Mochila → Mapa → Sistema`**.
5. **Prof. Rigoberto Salgado con horarios + eventos + cierre heredable:** Apariciones por horario (ej. **Cafetería por las mañanas**, **Explanada / Patio** más tarde), eventos disparados automáticamente por zona/día/hora (ej. **perrito del martes por la mañana en la Explanada / Patio**, cruces de tribus), teaser del Cap. 2, bono heredado y estructura de guardado lista para rejugar capítulos siguiendo el último final.

### Refinamientos acordados del Capítulo 1 *(sesión de diseño — ejecución por bloques)*
Se mantienen sin cambios el ritmo de 3 días (`LUN–MIE`), la dinámica base, el carisma/tono de diálogos, el trabajo de Cafetería, la economía actual (se balanceará al sumar Cap. 2+ y nuevas mecánicas), los finales y la pantalla de **Resumen Capítulo 1**. Se añaden 3 bloques de pulido:

- **Bloque 1 — Limpieza visual + Sistema de eventos y cinemáticas in-engine:**
  - **Sin nombres flotantes sobre NPCs:** se ocultan las etiquetas sobre los personajes en la vista isométrica; el nombre aparece en la caja de diálogo al interactuar.
  - **Globos ambientales (*barks*) controlados:** máximo 1 a la vez, espaciados cada **7–9 s**, y ocultos automáticamente durante cinemáticas o cuando el jugador está junto a un NPC listo para hablar.
  - **Cinemáticas ligeras in-engine:** foco de cámara, NPCs que caminan/giran aprovechando sus animaciones de movimiento, iconos/gestos breves sobre la cabeza, 2–4 líneas de diálogo con bustos, decisión del jugador y breve reacción/remate.
  - **Arquitectura de disparadores circunstanciales (lista para Cap. 2+):** condiciones por sala, día/horario, NPCs con los que ya se habló, afinidad con NPC y reputación de tribu. En Cap. 1 se mantienen los 2 eventos:
    1. *Por interacción:* **Perrito en la Explanada** (martes `< 13:00` en `quad`, `[A]`/`[Z]`).
    2. *Circunstancial:* **Debate en la Cafetería** (`cafe`, `>= 12:00`, requiriendo además haber hablado al menos una vez con **Maya** y **Valeria**).
- **Bloque 2 — Escena de cierre del Capítulo 1 antes del Resumen:**
  - Cinemática compartida en la **Cafetería** con el **Prof. Rigoberto Salgado** y el resto de compañeros del Cap. 1 comentando las notas de todos; al cierre, el veredicto y consecuencia explícita de Salgado hacia el jugador cambia según el final obtenido, enlazando después a la pantalla de **Resumen Capítulo 1**.
- **Bloque 3 — Mapa ilustrado del campus en el Teléfono:**
  - Sustituir las tarjetas rectangulares grandes del mapa por un **mapa ilustrado del campus** con los **5 edificios representativos en pixel art** distribuidos en el plano, navegable con el D-pad y conservando bloqueos de capítulo e insignias de evento/ubicación.

---

## 8. Restricciones Técnicas y Reparto de Subagentes

### Restricciones técnicas (Windows + TEKKO ONE)
- Resolución objetivo: **`640x480`**, sin dependencias de fuentes externas (todo texto UI vía `draw_ui_text` y assets vía `PixelSurface` + `upload_surface`).
- Consola TEKKO ONE: Allwinner A33 (ARM32 `armhf`, **Python 3.11**), 512 MB RAM, **`libSDL2` 2.0.9** sin `SDL_RWseek` ni `libSDL2_image` (usar `libturbojpeg`/`libpng16` o superficies en código).
- Audio: respetar estrictamente el Parche Audio v3.1 de TEKKO ONE (snapshot previo → `Master=10%` + salidas altavoz `on` → restauración exacta al salir).
- Verificación obligatoria tras cambios de código: `py_compile`, `unittest discover`, integridad JSON y capturas PNG headless en `640x480`.

### Reparto de subagentes
- **`slacker-motor`:** creador de personaje, **Mapa General**, ritmo de reloj, **Pasillo/Baño Compartido**, **Tienda de Baratijas y Muebles** / Cuarto 204 evolutivo, **necesidades/atributos**, **pestaña de Relaciones**, horarios del Prof. Salgado, eventos diarios, bonos entre capítulos y nuevos minijuegos.
- **`slacker-guion`:** diálogos de tribus/relaciones, misiones secundarias de líderes, eventos diarios, arco de Max/Annie/Mónica y teasers de capítulo.
- **`slacker-arte`:** sprites/retratos nuevos, variantes Hombre/Mujer y armario, arte del **Mapa General**, **Pasillo/Baño Compartido**, **Tienda de Baratijas y Muebles**, objetos fachosos/mejoras del Cuarto 204, pósters por género, perrito de la Explanada/Patio y UI (incl. pestaña de Relaciones).
- **`slacker-qa` / `slacker-playtester` / `slacker-resolutor`:** pruebas automatizadas, validación de jugabilidad y capturas headless.
