# Plan · SPEC-011

## Resumen técnico

La versión del producto sigue siendo la constante `VERSION` de `core/common.py`. Se añade una regla de incremento por tipo de especificación, dos campos en la cabecera de `spec.md` (`Incremento` y `Versión`), un registro de cambios organizado por versión y comprobaciones en `tests/test_docs.py` que mantienen coherentes la constante, el registro, las cabeceras y la documentación. Las especificaciones ya verificadas reciben su versión retroactiva en orden de verificación, y `VERSION` pasa a `2.4.0`. No cambia ninguna lógica del supervisor.

## Contexto arquitectónico

- `core/common.py`: `VERSION`, leída por `core/httpd.py` (panel, API y arranque de `serve`). `core/update.py` no la usa.
- `tests/test_docs.py`: `HEADER_FIELDS` y `check_header` validan la cabecera de `spec.md`. `check_spec` valida el índice, las tareas y las revisiones. No hay comprobaciones del registro de cambios más allá de los enlaces.
- `CHANGELOG.md`: secciones por fecha con los commits de cada especificación.
- `specs/workflow.md`, `specs/definition-of-done.md`, `specs/templates/spec-template.md`, `docs/development/release-process.md` y `AGENTS.md`: describen hoy que la versión no se incrementa.
- `docs/reference/configuration.md`: tabla con el valor de `VERSION`.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. Desarrollo dirigido por especificaciones | Cambio significativo de proceso con especificación, plan, tareas, análisis y revisión independiente. |
| II. Simplicidad arquitectónica | Sin dependencias ni estado nuevo. Una constante, una regla de tres niveles y comprobaciones sobre archivos versionados. |
| III. Seguridad y privacidad | Sin datos privados: solo versiones, identificadores de especificación y commits públicos. |
| IV. Aislamiento de proyectos | No aplica: no toca proyectos gestionados. |
| V. Resiliencia e integridad | No aplica: no cambia la recuperación ni los turnos. |
| VI. Verificación independiente | La versión se asigna tras la auditoría final `APPROVED` y la comprueba la suite. |
| VII. Compatibilidad | Solo cambia el valor del campo `version`. La cabecera de las especificaciones no legadas gana dos campos. |
| VIII. Calidad y pruebas | Pruebas con casos válidos e inválidos de cada comprobación. |
| IX. Trazabilidad | Cada versión enlaza su especificación y sus commits. |
| X. Autonomía controlada | La regla es una decisión de proceso del responsable, registrada con fecha. No se modifica la constitución. |
| XI. Git y publicación | Sin etiquetas ni releases. Commits locales. Publicar requiere autorización expresa. |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `core/common.py` | `VERSION` pasa de `2.0.0` a `2.4.0`. |
| `tests/test_docs.py` | Comprobaciones de versión, cabecera, registro, saltos y documentación, con sus pruebas. |
| `specs/workflow.md`, `specs/definition-of-done.md`, `specs/templates/spec-template.md` | La regla, el criterio 13 y los campos de la cabecera. |
| `docs/development/release-process.md`, `AGENTS.md`, `specs/roadmap.md` | Describen la política y retiran la decisión pendiente. |
| `docs/reference/configuration.md`, `docs/development/validation.md` | El valor de `VERSION` y el recuento de criterios. |
| `CHANGELOG.md` | Secciones por versión, de `2.4.0` a `2.0.0`. |
| Cabecera de las especificaciones 004 a 010 | `Incremento` y, si están verificadas, `Versión`. |

## Diseño propuesto

1. **Regla.** El incremento mínimo es `MINOR` para Funcionalidad y Arquitectura, y `PATCH` para el resto. Una especificación puede subir el nivel con justificación en Compatibilidad, y `MAJOR` solo con incompatibilidad declarada. `MAJOR` pone a cero `MINOR` y `PATCH`, y `MINOR` pone a cero `PATCH`.
2. **Cabecera.** Tras `Relacionadas`, las líneas `- Incremento: X` y `- Versión: pendiente` o `- Versión: X.Y.Z`. Las legadas (001 a 004 en formato antiguo) no las llevan. SPEC-004 sí, porque su carpeta ya tiene `spec.md`.
3. **Cierre.** El commit que pasa a `VERIFIED` hace tres cosas: aplica el incremento a `VERSION`, escribe `Versión: X.Y.Z` y añade la sección al registro con la especificación y sus commits, y actualiza la tabla de `configuration.md`. La auditoría final comprueba el incremento declarado y la suite comprueba la coherencia del conjunto.
4. **Registro.** `## X.Y.Z · AAAA-MM-DD`, de la más reciente a la más antigua. Cada sección lista una especificación, salvo la `2.1.0`, que agrupa a SPEC-002 y SPEC-003, y la `2.0.0`, que es la base.
5. **Comprobaciones.** En una sola función de `tests/test_docs.py`: `VERSION` es SemVer, coincide con la primera sección del registro, cada especificación no legada `VERIFIED` tiene incremento válido, versión y sección, el incremento no es inferior al de su tipo, `MAJOR` y los incrementos superiores al tipo exigen una frase en Compatibilidad que contenga «incompatible» o «justificación», y cada salto entre secciones consecutivas es el incremento de la especificación de la sección más nueva.
6. **Concurrencia.** Si `main` avanza de versión antes de integrar, la rama que se integra después recalcula la suya en un commit propio, como la renumeración de [Numeración](../workflow.md#numeración).
7. **Retroactiva.** Orden por la fecha del commit de la auditoría final: SPEC-005 y SPEC-006 (2026-12-15), SPEC-009, SPEC-007 y SPEC-008 (2026-12-17), tras `2.1.0` de SPEC-002 y SPEC-003 (2026-12-14).

## Flujo de datos

```mermaid
flowchart LR
    A[Auditoría final APPROVED] --> C[Commit de cierre]
    C --> V[VERSION en core/common.py]
    C --> H[Versión en spec.md]
    C --> L[Sección en CHANGELOG.md]
    C --> D[configuration.md]
    V --> T[./custodia test]
    H --> T
    L --> T
    D --> T
```

## Interfaces y contratos

El único contrato observable es el campo `version` de la API del panel, que cambia de valor. La cabecera de `spec.md` y las secciones del registro son formatos de documentación que interpreta `tests/test_docs.py`.

## Archivos relevantes

- `core/common.py`, `tests/test_docs.py`, `CHANGELOG.md`.
- `specs/workflow.md`, `specs/definition-of-done.md`, `specs/templates/spec-template.md`, `specs/roadmap.md`, `specs/index.md`.
- `docs/development/release-process.md`, `docs/development/validation.md`, `docs/reference/configuration.md`, `AGENTS.md`.

## Dependencias

Ninguna externa. No depende de otras especificaciones. SPEC-004 y SPEC-010 recibirán su campo `Incremento`.

## Alternativas consideradas

| Alternativa | Motivo para descartarla |
| --- | --- |
| Subir la versión con cada tarea o commit | Una especificación cancelada dejaría versiones huecas y habría una versión por commit sin significado. |
| Versionar por fecha (CalVer) | No expresa la proporcionalidad que pide el responsable entre corrección, función e incompatibilidad. |
| Una columna de versión en el índice de especificaciones | Cambia el formato del índice que comprueban pruebas y documentos, sin aportar más que la cabecera. |
| Etiquetas de Git por versión | Publicar etiquetas requiere autorización expresa, y `custodia update` no las usa. |
| Que los cambios editoriales suban `PATCH` | Aumenta el ruido sin cambiar el producto y no pasan por una especificación. |

## Estrategia de implementación

T001 escribe la regla y los formatos en el flujo de trabajo, la plantilla y los demás documentos. T002 aplica la asignación retroactiva (cabeceras, registro, `VERSION` y documentación) y es el único que toca los datos. T003 añade las comprobaciones, que pasan sobre los datos de T002. Secuencial, porque las tres comparten el registro, las cabeceras y `tests/test_docs.py`.

## Estrategia de pruebas

- **Datos:** `./custodia test` con `CUSTODIA_ROOT` y `CUSTODIA_DATA` temporales sobre el repositorio real.
- **Comprobaciones:** pruebas en `tests/test_docs.py` con árboles sintéticos para cada caso de AC-002, AC-003 y AC-006, válidos e inválidos, como ya hace la suite con otros artefactos.
- **Panel y API:** `core/httpd.py` ya devuelve la constante. Una comprobación sencilla confirma que la respuesta contiene `VERSION` (AC-001).
- **Sin navegador:** no cambia `web/`.

## Seguridad

Sin superficie nueva. Las comprobaciones leen solo archivos versionados y no ejecutan código del repositorio analizado.

## Privacidad

Solo versiones, identificadores de especificación y commits públicos.

## Rendimiento

Una lectura más de `CHANGELOG.md` y de las cabeceras en la suite documental, despreciable.

## Concurrencia

No hay estado compartido. La asignación en ramas paralelas se resuelve al integrar (FR-008).

## Persistencia

Sin archivos de estado nuevos. La versión vive en el código y en los documentos versionados.

## Recuperación

Si un cierre queda a medias (por ejemplo, `VERSION` actualizada y el registro no), `./custodia test` falla y nombra qué falta. Se corrige completando el commit de cierre.

## Compatibilidad

Se conservan el formato del índice, de las revisiones y de las tareas. La cabecera de `spec.md` admite dos campos más, que solo exigen las no legadas.

## Migraciones

La asignación retroactiva de T002 es la migración: añade los campos a las cabeceras de SPEC-004 y SPEC-005 a SPEC-010 y reordena el registro.

## Rollback

Revertir los commits de las tareas restaura `VERSION` a `2.0.0` y la política anterior. Los datos de proyectos y la API no necesitan migración.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Una especificación olvida su incremento o lo calcula mal | `./custodia test` falla y nombra la especificación, el valor esperado y el encontrado. |
| Dos ramas toman la misma versión | FR-008 obliga a recalcular al integrar, y la suite detecta duplicados. |
| El orden de verificación retroactivo es discutible | Se fija por el commit de la auditoría final y queda en el registro. Es un dato histórico, no una promesa. |
| Una versión alta por especificaciones de proceso sin efecto en el producto | `PATCH` para Proceso y Documentación. El responsable puede cambiar el criterio. |
| El campo `Versión: pendiente` queda en una especificación verificada | La suite lo rechaza. |
