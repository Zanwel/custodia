# Plan · SPEC-031

## Resumen técnico

Correcciones pequeñas en el punto donde nace cada fallo: el panel (`web/app.js`), la cola (`core/office.py`) y las validaciones (`core/spec.py` y `core/common.py`).

## Contexto arquitectónico

[Frontend](../../docs/architecture/frontend.md), [Vigilancia y recuperación](../../docs/architecture/recovery.md) y [Planificación y concurrencia](../../docs/architecture/scheduling-and-concurrency.md) describen los flujos afectados.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. Desarrollo dirigido por especificaciones | Las correcciones siguen esta especificación |
| II. Simplicidad arquitectónica | Sin módulos, estados ni campos nuevos |
| III. Seguridad y privacidad | Reduce los envíos a la nube. Los textos nuevos del panel pasan por `t()` y `esc()` |
| IV. Aislamiento de proyectos | Sin cambios. Pruebas con repositorios temporales |
| V. Resiliencia e integridad | El HEAD solo se adopta con el bloqueo del repositorio y tras una acción del usuario |
| VI. Verificación independiente | Revisión de especificación, de cada tarea y auditoría final |
| VII. Compatibilidad | Se conservan los contratos. FR-006 precisa `custodia-sdd/1` con su análisis en la sección de compatibilidad de `spec.md`, como pide VII.3 |
| VIII. Calidad y pruebas | Una regresión por fallo |
| IX. Trazabilidad | Las tareas citan requisitos y criterios |
| X. Autonomía controlada | No necesita autorizaciones |
| XI. Git y publicación | Commits locales. La publicación requiere autorización |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `web/app.js` | Filtro **Todas**, acciones de la ficha, contador de la cola y título |
| `core/office.py` | `project_action`, `claim` y `settle` |
| `core/spec.py` | Título de los hitos |
| `core/common.py` | Forma del identificador del modelo |

## Diseño propuesto

1. **Todas.** En `sift()`, el valor predeterminado de un desplegable pasa a ser abierto. Los grupos sin filas visibles ya se ocultan, así que solo afecta a **Todas**, **Aprobadas** y la búsqueda. Al pulsar un filtro del plan, `showAll` toma el valor verdadero si es **Todas**, y se llama a `sift()` después de `render()`, porque `swap()` no hace nada si el HTML es el mismo. `folds` sigue guardando lo que cierre el usuario.
2. **Acciones.** `detail()` e `inspect()` añaden la condición `p.stage !== 'docs'`. `inspect()` añade también `!p.external`.
3. **Contador.** Una función `turns()` devuelve los proyectos activos y en espera. La usan `queue()` y `side()`.
4. **Textos.** `t('Proyecto')` y las dos cadenas del aviso en `EN`. Se retira el bloque vacío que rodea a `swap($('#bar'), bar0)`.
5. **Reintentar.** Un método `adopt_head(p)`, llamado por `resume` antes de cambiar las tareas si el proyecto o alguna tarea está bloqueada. Si existe `.git`, toma `lock(work, False)`, lee el HEAD y, si es distinto, llama a `import_spec` en los proyectos SDD, actualiza `p["head"]` y registra un evento `git` con los 8 primeros caracteres de cada commit. Un `Fault` sale sin haber cambiado nada, porque `import_spec` valida antes de escribir.
6. **Hitos.** `validate` añade `{id} necesita title.` si `title` no es `str`.
7. **Escalado.** Un método `revoke(p)`, llamado por `claim` para cada proyecto sin turno. Si la consulta está en cola y su agente no es `conf["escalate"]`, pasa a `stopped`, pone `retry=0` y `escalated=False` en la tarea, registra el evento y guarda el estado.
8. **Pausar los demás.** Un método `suspend(p, reason)` reúne lo que hace hoy la acción `pause`: con una sesión activa marca `pause` y activa la señal de parada, y sin ella deja el proyecto en pausa. Un método `stop_queue(p)` lo aplica a los demás proyectos en cola o en ejecución que no tengan ya la pausa pedida. Lo llaman `settle` y la rama de `claim` que bloquea un proyecto cuando no puede reservar su carpeta.
9. **Modelo.** La expresión pasa a `[a-zA-Z0-9._-]+(?:/[a-zA-Z0-9._:@-]+)+`.

## Flujo de datos

No aplica: no hay flujos nuevos.

## Interfaces y contratos

La API conserva sus acciones. `resume` puede responder ahora con los errores de la especificación o con el aviso de repositorio ocupado.

## Archivos relevantes

- `web/app.js`, `tests/panel_overview.cjs` y `tests/panel_overview.py`.
- `core/office.py`, `core/spec.py`, `core/common.py` y `tests/test_general_audit.py`, que es nuevo.
- `docs/architecture/frontend.md`, `docs/architecture/recovery.md`, `docs/architecture/scheduling-and-concurrency.md`, `docs/reference/api.md`, `docs/reference/configuration.md`, `docs/reference/managed-sdd-contract.md`, `docs/reference/agent-environment.md`, `docs/development/validation.md`, `README.md` y `README.en.md`.

## Dependencias

SPEC-029, verificada.

## Alternativas consideradas

| Alternativa | Motivo para descartarla |
| --- | --- |
| Mostrar las aprobadas dentro de cada hito con **Todas** | Retrasa lo pendiente, que SPEC-029 puso delante |
| Quitar el límite de 40 al abrir la ficha | Aleja el resto de la ficha en un móvil |
| Adoptar el HEAD en cualquier reanudación | El usuario no se enteraría de un commit que no esperaba |
| Retirar la consulta al guardar la configuración | No cubre un `motor.json` cambiado con Custodia detenida |
| Dejar terminar los turnos en ejecución con `stop` | La ficha diría «Pausando…» sin límite de tiempo y sin botón para interrumpir |
| Usar el identificador del hito cuando falta el título | Oculta un error del manifiesto que su autor puede corregir |

## Estrategia de implementación

T001 (panel) es independiente. T003 (validaciones) depende de T002 (cola), que crea el archivo de pruebas que amplía.

## Estrategia de pruebas

`tests/test_general_audit.py` cubre FR-005 a FR-009 con Git real y agentes simulados. El recorrido `panel_overview` cubre FR-001 a FR-004. Cada prueba se ejecuta también contra el código anterior para comprobar que falla.

## Seguridad

No cambian la validación de origen, el token ni el escapado. El carácter `@` y las barras del modelo solo llegan a la configuración de OpenCode y a peticiones JSON, nunca a una ruta ni a un shell.

## Privacidad

FR-007 evita un envío a la nube que el usuario había desactivado.

## Rendimiento

`claim` añade una comparación por proyecto. **Todas** muestra hasta 401 filas ya presentes en la página.

## Concurrencia

`resume` se ejecuta con el cerrojo de la oficina y toma el del repositorio sin esperar, como `reload`. `revoke`, `stop_queue` y `settle` se ejecutan con el cerrojo de la oficina.

## Persistencia

Sin campos nuevos. `pause`, `assist.status` y `escalated` conservan sus valores posibles.

## Recuperación

Si Custodia se reinicia con `pause` marcado, la carga trata el proyecto como cualquier pausa solicitada. `revoke` y `adopt_head` se pueden repetir sin efecto.

## Compatibilidad

Se conservan todos los contratos.

## Migraciones

No aplica.

## Rollback

Revertir los commits de las tareas. Una configuración guardada con un modelo de varias barras volvería a los valores predeterminados.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Adoptar un HEAD que descarta commits de Custodia | Solo tras bloquear y avisar. El historial guarda el commit anterior |
| Una ficha larga con todas las aprobadas abiertas | Van al final, se pueden cerrar y el cierre se recuerda |
| Pruebas anteriores que ponen consultas en cola sin configurar el escalado | Se ajusta su configuración, sin cambiar lo que comprueban |
