# Revisión de T001 · SPEC-028

## Ronda 1 · 2026-12-22

- Especificación: SPEC-028
- Alcance: T001
- Fecha: 2026-12-22
- Revisor: Claude Code, subagente con contexto nuevo
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: specs/028-creacion-guiada/ (spec, plan, tasks y la última ronda de reviews/spec-review.md), core/authoring.py, core/spec.py, core/office.py, tests/test_authoring.py, tests/test_core.py, tests/test_audit.py y docs/integrations/coding-agents.md
- Commit revisado: 577e4d8f3719

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` | HEAD es 6d1821e, que sobre el commit revisado solo cambia tasks.md. Árbol limpio antes de este informe |
| Todos los módulos de `tests/` en procesos simultáneos, con `CUSTODIA_DATA` y `CUSTODIA_ROOT` temporales | 23 módulos correctos: 657 pruebas, 1 omitida y 0 fallos |
| `git diff da31183 577e4d8` sobre `core/net.py`, `core/sandbox.py` y `core/agents.py` | Sin cambios. `core/authoring.py` solo importa la biblioteca estándar |
| Lectura del diff de `core/spec.py` | `validate`, `fingerprints` y `SCHEMA` no cambian. `sections` conserva su resultado sin `fences` |
| Lectura de `core/sandbox.py` (`isolated`) | `/work/.git` se monta en solo lectura: el agente no puede confirmar ni preparar archivos para eludir la comprobación de ajenos |
| Lectura de los límites de las comprobaciones | Las 4 horas y los 60 minutos del encargo coinciden con `CHECK_CAP` y `CHECK_SILENCE` |
| Sondas con repositorios sintéticos temporales sobre `problems`, `OPEN`, `context` y `deliver` | Reproducen R1-01 a R1-04 y R1-06 |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | HIGH | `core/authoring.py:269`, `core/authoring.py:340` | SPEC-028-FR-012 | `assumptions` recorta a 4.000 caracteres y `gaps` compara los textos recortados. Si los supuestos anteriores superan ese tamaño, añadir decisiones al final no cambia el texto comparado y Custodia responde «añade a «## Supuestos»». Reproducido con 6.153 caracteres previos y una línea nueva. Cada ampliación acumula supuestos, así que la documentación correcta agotaría los ocho intentos | Comparar la sección completa (o su huella) y recortar solo lo que se muestre. Añadir una prueba con una sección previa larga |
| R1-02 | HIGH | `core/spec.py:76`, `core/spec.py:409-410` | SPEC-028-FR-015, NFR-001 | `lines` toma como apertura de bloque cualquier línea que empiece por tres comillas invertidas, también el código en línea (por ejemplo, tres comillas, `npm test`, tres comillas y más texto). El bloque no se cierra y las secciones siguientes desaparecen: reproducido, `context` de T002 devuelve una cadena vacía donde antes devolvía su sección. Es una regresión para el implementador en cualquier proyecto SDD, incluidos los importados. En documentación generada produce además errores falsos de apartados ausentes y oculta prosa a la búsqueda de expresiones abiertas | Seguir CommonMark: una valla de comillas invertidas no admite otra comilla invertida en el resto de la línea. Añadir la prueba de regresión |
| R1-03 | MEDIUM | `core/authoring.py:312`, `core/authoring.py:358`, `core/authoring.py:459` | SPEC-028-FR-012, FR-020 | La deuda R3-02 de la especificación queda resuelta solo en el texto del encargo. Con plan manual y un manifiesto válido en el repositorio, `kept` sigue exigiendo ambos: conservar T001 da «pertenece al plan anterior» y quitarlo da «ya está completada y no puede desaparecer», sin salida posible. Además, el encargo da como primer identificador libre el del plan manual (T002), que puede estar en `base.ids`: una tarea nueva T002 con solo «Hacer.» no produce ningún hueco. El mensaje del commit da R3-02 por resuelto | Al ampliar un plan manual, ignorar el manifiesto anterior también en `kept` y `gaps` (o no construir `base`), o calcular los identificadores libres sobre ambos sin reservar los comunes. Probar el caso |
| R1-04 | MEDIUM | `core/authoring.py:55-67` | SPEC-028-FR-012 | `OPEN` rechaza descripciones de comportamiento que no dejan ninguna decisión: «La palabra se elegirá al azar de la lista», «El ganador se determinará por la puntuación mayor», «El botón ayuda a determinar el ganador», «Borra lo que creas durante la prueba». Son frases habituales en juegos y aplicaciones y consumen intentos (riesgo ya señalado en el plan) | Limitar «se elegirá», «se determinará», «a determinar» y similares a sus usos sin criterio (por ejemplo, seguidos de «más adelante» o «durante la implementación», o al final de la frase) y sacar «creas» de «lo que creas». Añadir estas frases como casos que no deben fallar |
| R1-05 | LOW | `docs/reference/managed-sdd-contract.md:21`, `docs/architecture/orchestration.md:14`, `docs/architecture/overview.md:12` | SPEC-028-FR-015, FR-019 | Siguen diciendo que el límite es de 9.000 caracteres y que `core/spec.py` contiene el encargo de documentación. AGENTS.md pide actualizar la documentación en el mismo cambio | Aceptable como deuda: los tres documentos están entre los archivos de T004. Comprobar esas líneas al cerrarla |
| R1-06 | LOW | `core/authoring.py:165`, `core/authoring.py:638-646` | SPEC-028-NFR-003, FR-022 | Un sustituto suelto en `scripts` de `package.json` (escape `\ud800`) sobrevive a `plain` y `deliver` lanza `UnicodeEncodeError`, que no está entre las excepciones tratadas. Además, `write_text` no usa las protecciones de las notas de tarea que pide el plan (`O_NOFOLLOW`, `O_NONBLOCK`, archivo regular): un FIFO en `.custodia/encargo.md` bloquearía el turno | Sustituir también los sustitutos en `plain`, y abrir el archivo de entrega con las mismas protecciones que `notes` |

Sin hallazgos CRITICAL.

Los criterios AC-007 a AC-011, AC-013, AC-022 (parte del encargo), AC-025 y AC-028 se cumplen en las pruebas y en la lectura del código. AC-012 se cumple en los casos probados, con las reservas de R1-01, R1-03 y R1-04. AC-015 se cumple en sus ejemplos, pero R1-02 introduce una regresión en la extracción. En AC-020 la prueba cambiada de `tests/test_audit.py` corresponde a la regla nueva de marcas de FR-012, no al contrato ni a la importación.

### Limitaciones

- En este commit `Office` todavía no asigna `kind`, `base` ni `plan`, que corresponden a T002. Toda documentación se trata como proyecto nuevo y las ampliaciones solo se han probado llamando a `core/authoring.py`. Hasta T002, una carpeta adoptada con tareas `"done": true` recibe el rechazo de la marca. No bloquea T001.
- Ruff no está disponible en este entorno: no se comprobó la cifra de avisos del mensaje del commit. No bloquea.
- No se usaron agentes reales ni inferencia, así que no se midió la eficacia del encargo. No bloquea.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-22

- Especificación: SPEC-028
- Alcance: T001
- Fecha: 2026-12-22
- Revisor: Claude Code, subagente con contexto nuevo (el mismo de la ronda 1)
- Modelo: Claude Sonnet 5.6
- Documentos evaluados: specs/028-creacion-guiada/ (spec, plan, data-model, tasks), core/authoring.py, core/spec.py, tests/test_authoring.py, docs/architecture/orchestration.md, docs/architecture/overview.md y docs/reference/managed-sdd-contract.md
- Commit revisado: 457ca3908a64

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD`, `git status --short` | HEAD es f1dca75, que sobre el commit revisado solo cambia tasks.md. Árbol limpio antes de esta ronda |
| Todos los módulos de `tests/` en procesos simultáneos, con datos temporales | 23 módulos correctos: 658 pruebas, 1 omitida y 0 fallos |
| `git diff da31183 457ca39` sobre `core/net.py`, `core/sandbox.py` y `core/agents.py` | Sin cambios |
| `git show 457ca39` | Los cambios se ajustan a los hallazgos. `sections` sin `fences`, `validate`, `fingerprints` y `SCHEMA` conservan su resultado. El cambio de `data-model.md` (huella de los supuestos) es un detalle de persistencia que no altera requisitos ni criterios |
| Sondas con repositorios sintéticos temporales | Repetidos los casos de la ronda 1 y medidos los tiempos de `spec.sections` con vallas sin cierre |

### Estado de los hallazgos de la ronda 1

| Id | Estado | Comprobación |
| --- | --- | --- |
| R1-01 | Corregido | Con 8.793 caracteres previos, el texto igual se rechaza y al añadir una línea se acepta |
| R1-02 | Corregido | El código en línea y una valla sin cierre ya no ocultan la sección de T002 |
| R1-03 | Corregido | Con plan manual no se aplican reglas del manifiesto anterior: desaparece la contradicción y la tarea nueva T002 sí se comprueba |
| R1-04 | Corregido | Las cuatro frases de la ronda 1 ya no se rechazan y las fórmulas que cita la especificación se siguen detectando. Queda el residuo R2-02 |
| R1-05 | Corregido | Los tres documentos describen el límite y la ubicación actuales |
| R1-06 | Corregido | Un sustituto suelto se reemplaza y un FIFO previo se borra antes de crear el archivo |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | LOW | `core/spec.py:80-83` | NFR-001, principio III.4 | Cada valla sin cierre recorre el resto del documento, así que el coste es cuadrático, también con `fences=False`. Con 160.000 caracteres de líneas que abren sin cerrar, `sections` tarda 17,6 s, y se llama desde la validación y las huellas. Solo ocurre con un contenido patológico | Buscar los cierres en una sola pasada, por ejemplo anotando de antemano las líneas que pueden cerrar y su longitud |
| R2-02 | LOW | `core/authoring.py:57-67` | SPEC-028-FR-012 | Quedan casos límite en `OPEN`: rechaza «El ganador se determinará después de cada ronda», que no aplaza nada, y por el mismo anclaje a fin de línea rechazaría una frase partida tras «se elegirá». No detecta «a definir» en una celda de tabla ni «El color se elegirá por el implementador» | Aceptable como deuda: es una heurística, el mensaje permite reescribir la frase y el repaso cubre lo que no se detecta |
| R2-03 | LOW | `core/authoring.py:391-392`; `plan.md`, apartados 2 y 4 del diseño | SPEC-028-FR-020 | La regla «con plan manual se ignora el manifiesto anterior» es coherente con FR-020, pero no figura en `plan.md` ni en las aclaraciones de `spec.md`, que siguen describiendo la conservación de `base` | Anotarlo como aclaración o en el plan al avanzar T002 |

Sin hallazgos CRITICAL, HIGH ni MEDIUM. Los tres LOW no afectan a la aceptación y se aceptan como deuda técnica. Los criterios asociados a T001 se cumplen en su alcance.

### Limitaciones

- `Office` sigue sin asignar `kind`, `base` ni `plan`, que corresponden a T002, así que las ampliaciones solo se han probado sobre `core/authoring.py`. No bloquea.
- Ruff no está disponible en este entorno. No bloquea.
- No se usaron agentes reales ni inferencia. No bloquea.

- Veredicto: APPROVED
