# Slacker U — Ruta de Diseño por Fases (Demo · Capítulo 1)

Documento maestro de diseño para organizar el desarrollo incremental de **Slacker U** en **Windows** y **TEKKO ONE** (`640x480`, `libSDL2` 2.0.9, Python 3.11), manteniendo las **3 salas actuales** (Cuarto 204, Patio Central y Cafetería *El Grano Tostado*) para la demo.

---

## 1. Visión y Pilares del Juego

- **Concepto:** Comedia universitaria isométrica estilo *Habbo Hotel* inspirada en *Crazy Campus* (Gameloft, 2007). Eres un universitario al final del semestre que busca cumplir logros académicos hasta graduarse **haciendo el menor esfuerzo posible**… aunque siempre existe la opción de **hacer lo correcto (estudiar / hacerla tú mismo)**, que es el camino más duro y exigente frente a las rutas creativas de amistad, dinero y travesuras.
- **Tono:** Comedia ligera universitaria con oportunidad de ser gamberro.
- **Estructura general:** Por capítulos (cada capítulo plantea una problemática universitaria distinta y desbloquea logros hacia la graduación).
- **Alcance de la Demo (Capítulo 1):**
  - **Objetivo:** *"Entregar la tarea a tiempo al Profesor… idealmente sin hacerla."*
  - **Duración objetivo:** ~20 minutos por partida, altamente rejugable para descubrir los 5 finales.
  - **Plazo y reloj:** 3 días (**LUN 09:00 → MIE 18:00**), con **reloj por acciones** (avanza solo al interactuar, charlar, trabajar o estudiar; sin presión en tiempo real mientras caminas o lees).

---

## 2. Mecánicas Acordadas del Capítulo 1

### A. Gestión del personaje principal
- **Barras diarias:** `ENE` (Energía), `HAM` (Hambre), `ANI` (Ánimo) + **`$` (Dinero)**.
- **Seguimiento de misión:** Progreso de la tarea (`0–100%` o estado del plan) y amistades visibles en el HUD / Teléfono.
- **Consecuencias claras pero divertidas:**
  - `ENE = 0`: desmayo de sueño → despiertas horas después (o al día siguiente) en Cuarto 204 perdiendo tiempo valioso.
  - `HAM` baja: las acciones consumen más `ENE` y rinden menos (obliga a usar mini-refri, máquina expendedora o cafetería).
  - `ANI` bajo: fallan chistes/favores con más facilidad y estudiar "en serio" se vuelve cuesta arriba.
- **Hacer lo correcto = más difícil:** trabajar la tarea en el escritorio/mesa avanza el progreso real, pero consume mucha `ENE`, da `HAM` y baja `ANI`, exigiendo buena gestión de horarios, comida y descanso.

### B. El Profesor y los 4 estudiantes (3 salas vivas)
- **Nuevo 5.º NPC — El Profesor:** aparece en **Cafetería** o **Patio Central** según franja horaria (mañana / tarde / noche), y está **fijo el `MIE 15:00–18:00` en el Patio Central** recibiendo tareas en persona. Si terminaste la tarea por tu cuenta, también puedes entregarla desde la laptop en Cuarto 204 o en mano.
- **Rotación ligera:** Leo (Slackers), Maya (Nerds), Bruno (Hippies) y Valeria (Populars) varían ubicación/diálogos según momento del día para dar vida a las 3 salas.

### C. Sistema social estilo *Crazy Campus*
Al hablar con un NPC se despliega el menú social:
1. **Charlar** (seguro, sube poca amistad, da pistas del campus).
2. **Chiste / Broma** (elegir tono ligero o gamberro; gusta o incomoda según la tribu).
3. **Halagar** (efectivo según personalidad y estado de ánimo).
4. **Regalo / Soborno** (entregar ítems comprados/conseguidos o dinero `$` para subir amistad rápido o ablandar al Profesor).
5. **Pedir Favor** (se destraba al alcanzar afinidad suficiente o avanzar un paso de ruta).

### D. Las 4 rutas para resolver la tarea (Capítulo 1)
1. **Ruta 1 — Correcta / Difícil (*"Milagro Aplicado"*):** hacer la tarea del `0%` al `100%` en tu laptop / mesa de estudio equilibrando `ENE`, `HAM`, `ANI` y dinero para comida/café.
2. **Ruta 2 — Nerd (*"Socio del Club Nerd"*):** ganarte a **Maya** y cumplirle un favor / regalo clave para que te ayude a resolver o pulir la tarea.
3. **Ruta 3 — Dinero / Cafetería (*"Magnate del Espresso"*):** trabajar turnos en **Barista Exprés** con **Bruno**, juntar `$` y comprar un ensayo reciclado o sobornar con café gourmet al Profesor.
4. **Ruta 4 — Gamberra (*"Leyenda Slacker"*):** aliarte con **Leo** y **Valeria** para armar una distracción/excusa brillante y colar una entrega falsa al Profesor.

*(+ **5.º Final — Reprobado:** llegar a `MIE 18:00` sin entregar o fallar el engaño).*

### E. Minijuego: *Barista Exprés* (Cafetería con Bruno)
- Turno corto (~45 s) ideal para cruceta y botones (`A/B/X/Y`) en TEKKO ONE.
- Llegan clientes con pedidos visuales de **3 a 4 ingredientes/bebidas** en secuencia; armarlos en orden suma paga base + **propina por racha**.
- Consume `ENE`/`HAM` y avanza tiempo en el reloj (ej. 60 min por turno).

### F. Cierre, rejugabilidad y guardado clásico
- **3 slots clásicos de guardado** (`saves/slot1.json` .. `slot3.json`) con resumen de día, hora, sala y dinero.
- **Perfil global de logros/finales** (`saves/profile.json`): al cerrar el Capítulo 1, muestra la tarjeta del final obtenido, medalla desbloqueada y cuántos finales te faltan (`X/5 descubiertos`), dejando el estado listo para importar en un futuro Capítulo 2.

---

## 3. Plan de Desarrollo por Fases

### Fase 1 — Base técnica y prototipo jugable *(Completada ✅)*
- Motor dual Windows (`Tkinter/PIL`) + TEKKO ONE (`libSDL2` 2.0.9 + `micro_gamepad` con `Start=9`, `Select+Start` salida limpia).
- 3 salas isométricas, caminata 8 direcciones, colisiones, arte estilo Habbo, 4 NPCs y guardado básico.

### Fase 2 — Gestión del personaje, reloj de 3 días y 3 slots clásicos *(Siguiente paso)*
**Objetivo:** Hacer que vivir en el campus durante `LUN 09:00 → MIE 18:00` se sienta como un simulador con peso y ritmo.
- Reemplazar barras del HUD a `ENE`, `HAM`, `ANI` + `$` + reloj (`LUN–MIE`) + indicador de tarea.
- Implementar consecuencias reales de `ENE=0` (desmayo + pérdida de tiempo), `HAM` baja (mayor gasto / menor rendimiento) y `ANI` bajo (penalización social/estudio).
- Rebalancear todos los muebles de las 3 salas (cama, mini-refri, escritorio, café, máquina expendedora, mesa, sofá, banca) en función de `ENE/HAM/ANI/$` y avance de tarea "por la buena".
- Implementar selector de **3 slots clásicos de guardado** (`slot1..3`) + `profile.json`.
- **Criterio de cierre:** Puedes jugar un ciclo completo de 3 días intentando hacer la **Ruta 1 (Correcta/Difícil)**, desmayarte si te pasas, comer/dormir y guardar/cargar en cualquiera de los 3 slots tanto en Windows como en TEKKO ONE.

### Fase 3 — Minijuego *Barista Exprés* e inventario corto de objetos
**Objetivo:** Dar una fuente divertida de dinero (`$`) y objetos para regalos/sobornos.
- Crear modo de juego `minigame_barista` (pantalla dedicada `640x480` con iconos pixel art de café/leche/dona/hielo, secuencia de 3–4 pasos con cruceta o `A/B/X/Y`, temporizador ~45 s, racha y propinas).
- Añadir inventario corto (4–6 ítems comprables/obtenibles: *Café Gourmet*, *Refresco*, *Pizza/Snack*, *Apuntes*, *Ensayo Reciclado*, *Pase VIP*) visible en el teléfono.
- Conectar la barra de la cafetería / Bruno para iniciar turnos de trabajo y comprar ítems.
- **Criterio de cierre:** Minijuego fluido a 30 FPS en TEKKO ONE, entrega monedas reales y permite comprar ítems guardables en slot.

### Fase 4 — Sistema social *Crazy Campus*, Profesor y las 4 rutas del Capítulo 1
**Objetivo:** Convertir la demo en una historia completa de comedia con 5 finales.
- Añadir el **5.º NPC (El Profesor)** con sprite/retrato Habbo y rutina horaria (Cafetería / Patio, fijo `MIE 15:00–18:00`).
- Añadir rutinas por franja horaria (mañana/tarde/noche) a Leo, Maya, Bruno y Valeria.
- Implementar menú social por NPC: `Charlar`, `Chiste/Broma (ligera/gamberra)`, `Halagar`, `Regalo/Soborno` y `Pedir Favor`.
- Escribir e implementar las cadenas de pasos de las **Rutas 2, 3 y 4** (Maya, Bruno/Dinero, Leo+Valeria) junto con la entrega final en mano o laptop.
- Implementar escena de **Evaluación del Profesor**, tarjetas de los **5 finales**, medallas y contador `X/5 finales descubiertos`.
- **Criterio de cierre:** Las 4 rutas + final reprobado son 100% completables de principio a fin (~20 min por run), quedan registrados en `profile.json` y se pueden rejugar en otro slot.

### Fase 5 — Pulido visual, emotes Habbo y audio ligero para TEKKO ONE
**Objetivo:** Elevar la demo a calidad de "juego terminado".
- Emotes pixel art sobre la cabeza al hablar (corazón, risa, gota, enojo, dinero, sueño) y variantes de expresión en retratos.
- Transiciones suaves entre salas / cambio de día (amanecer / atardecer / noche en paleta de fondo).
- SFX retro suaves (pasos/interacción/caja registradora/campana de barista) y música ligera respetando estrictamente el Parche Audio v3.1 de TEKKO ONE (sin tocar los 4 switches ALSA).
- Balance final de tiempos y pruebas completas en consola real.

---

## 4. Reparto sugerido de trabajo (cuando arranquemos cada fase)
- **`slacker-motor`:** reloj `LUN–MIE`, sistema `ENE/HAM/ANI`, 3 slots + `profile.json`, inventario, estado de misiones y minijuego *Barista Exprés*.
- **`slacker-guion`:** diálogos por tono (`Charlar`/`Broma`/`Halagar`/`Regalo`/`Favor`), guion del Profesor, las 4 rutas y textos de los 5 finales.
- **`slacker-arte`:** sprite/retrato del Profesor, iconos del minijuego *Barista Exprés*, ítems, tarjetas de final y emotes Habbo.
- **`slacker-qa`:** pruebas `unittest` de rutas/guardado/minijuego, integridad JSON, compatibilidad Python 3.11/SDL2 y capturas headless.
