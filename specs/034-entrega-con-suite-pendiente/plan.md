# Plan · SPEC-034

## Resumen técnico

Una frase condicionada en el recibo, una comparación entre dos commits al terminar un `YIELD` y un aviso en la nota que recibe la sesión siguiente.

## Contexto arquitectónico

[Orquestación](../../docs/architecture/orchestration.md#reparto-de-las-pruebas) describe el reparto de las pruebas y [Vigilancia y recuperación](../../docs/architecture/recovery.md#recuperación), los límites.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. Desarrollo dirigido por especificaciones | Sigue esta especificación |
| II. Simplicidad arquitectónica | Reutiliza `check_order`, `TRACKING` y `stalls` |
| III. Seguridad y privacidad | Sin permisos nuevos. El ensayo usa un proyecto sintético |
| IV. Aislamiento de proyectos | Sin cambios |
| V. Resiliencia e integridad | Los checkpoints se conservan y la cadena de relevos queda acotada |
| VI. Verificación independiente | La comprobación y QA siguen siendo obligatorias |
| VII. Compatibilidad | Sin campos nuevos |
| VIII. Calidad y pruebas | Pruebas de regresión y ensayo con un modelo real |
| IX. Trazabilidad | Cada tarea cita requisitos y criterios |
| X. Autonomía controlada | Una tarea atascada termina bloqueada y visible |
| XI. Git y publicación | Commits locales. La publicación requiere autorización |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `core/office.py` | `receipt`, `brief`, `nudge`, `only_tracking`, `stalled_note`, `Office.execute` y `Office.finish` |
| `tests/test_review_first.py` | Textos y recuento |
| `docs/` | Recibo, recuento y resultado del ensayo |

## Diseño propuesto

1. `receipt` gana `pending=False`. Con `True`, tras «No emitas OK si no has comprobado el resultado.» añade: «Si el comando completo dura 10 minutos o más y solo falta la ejecución que hace Custodia, emite OK: ese OK es lo que la inicia. YIELD es para trabajo tuyo sin terminar o si falta algo externo.».
2. `brief` y `nudge` pasan `bool(check_order(p, t))`.
3. `only_tracking(work, before, after)` lee `git diff --raw -z --no-renames --no-abbrev --ignore-submodules=none before after`. Devuelve `True` si hay cambios y todos son de estado `M`, con el mismo modo de archivo regular en los dos lados y una extensión de `TRACKING`. Ante un error de Git devuelve `False`.
4. `Office.execute` calcula `out["tracking"]` después del último checkpoint de una sesión de desarrollo o corrección que termina con `YIELD`, tiene comando y cambió el HEAD. Así la lectura de Git queda fuera de la sección crítica de `finish`.
5. En `finish`, un `YIELD` cuenta como avance si `changed` y no `out.get("tracking")`. `ROTATE` conserva `changed`.
6. Tras un `YIELD` sin avance, con comando o sin él, en desarrollo y corrección, `finish` guarda en `t["note"]` el resultado de `stalled_note(note, saved)`: el aviso seguido de la nota del agente. `brief` ya la muestra en «Continuidad o defecto anterior», `escalate` la conserva y cualquier turno posterior la sustituye. El historial y el relevo registran la nota original.
   - Con trabajo guardado (`t["wip"]`): «Ese relevo no cambió código ni pruebas. Si el criterio está cumplido, no cambies de estrategia: haz una comprobación breve y entrega con OK. Si falta algo, complétalo en esta sesión.».
   - Sin él: «Ese relevo no cambió código ni pruebas. Completa en esta sesión lo que falte del criterio.». Un `OK` sin cambios acabaría en `NOCHANGE`.

## Flujo de datos

`out["tracking"]` solo vive entre `execute` y `finish`. No se guarda.

## Interfaces y contratos

Sin cambios.

## Archivos relevantes

- `core/office.py`, `tests/test_review_first.py`.
- `docs/architecture/orchestration.md`, `docs/architecture/recovery.md`, `docs/reference/configuration.md`, `docs/development/validation.md`.

## Dependencias

SPEC-032, que introdujo el aviso.

## Alternativas consideradas

| Alternativa | Motivo para descartarla |
| --- | --- |
| Tratar como entrega un `YIELD` que mencione la suite | Interpretar texto libre es frágil y entregaría trabajo a medias |
| Lanzar la comprobación tras varios relevos sin avance | Gasta la suite larga en trabajo que quizá no está terminado |
| Limitar el total de relevos | Castiga tareas largas que sí avanzan |
| Retirar la prohibición de emitir `OK` sin comprobar | Es la garantía que pide evidencia al agente |

## Estrategia de implementación

Dos tareas: el texto y el recuento. La segunda parte de la primera, porque las dos modifican `core/office.py` y el ensayo final las cubre juntas.

## Estrategia de pruebas

- Textos: todas las combinaciones de fase, modo, comando y duración, comparadas con `check_order`.
- Recuento: turnos completos con agente simulado y repositorios reales, uno por cada tipo de cambio.
- [Ensayo sintético](quickstart.md) con el modelo del responsable, en Bubblewrap, sin Internet y con el motor libre. Con el texto publicado, 4 de 5 sesiones terminaron con `YIELD`. Un prototipo sin la condición de los 10 minutos ni el aviso dio 10 `OK` de 10. Se repite con el texto definitivo tras T001 y con el cambio completo tras T002.
- Las pruebas del aviso recorren las secuencias de R1-01, R1-02 y R1-08.

## Seguridad

Sin superficie nueva. `git diff --raw` no ejecuta filtros ni conversores externos.

## Privacidad

El ensayo solo usa datos sintéticos y el motor local.

## Rendimiento

Una consulta de Git por cada `YIELD` con cambios.

## Concurrencia

La consulta se hace con el bloqueo del repositorio y sin el candado del supervisor.

## Persistencia

Sin cambios.

## Recuperación

Un reinicio conserva `stalls` y la nota.

## Compatibilidad

Sin cambios de contratos.

## Migraciones

No aplica.

## Rollback

Revertir los commits de las tareas.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Tras abrir una ronda, el aviso convive con `RECOVERY`, que pide cambiar de estrategia | El aviso dice que no se cambie si el criterio está cumplido |
| El modelo entrega con `OK` trabajo a medias | Lo contrastan la comprobación y QA. El recibo reserva `YIELD` para ese caso |
| Una tarea que solo edita documentos entra en recuperación | Espera acotada, y crear archivos cuenta como avance |
