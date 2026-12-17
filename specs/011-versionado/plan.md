# Plan · SPEC-011

## Resumen técnico

La versión del producto sigue siendo la constante `VERSION` de `core/common.py`. Se añade una regla de incremento por tipo de especificación, dos campos en la cabecera de `spec.md` (`Incremento` y `Versión`), un registro de cambios organizado por versión y comprobaciones en `tests/test_docs.py` que mantienen coherentes la constante, el registro, las cabeceras y la documentación. Los cambios ya integrados reciben su versión retroactiva en orden de integración, y `VERSION` pasa a `2.5.0`. La versión se asigna en el commit de convergencia, que la auditoría final revisa. No cambia ninguna lógica del supervisor.

## Contexto arquitectónico

- `core/common.py`: `VERSION`, leída por `core/httpd.py` (panel, API y arranque de `serve`). `core/update.py` no la usa.
- `tests/test_docs.py`: `HEADER_FIELDS` y `check_header` validan la cabecera de `spec.md`. `check_spec` valida el índice, las tareas y las revisiones. No hay comprobaciones del registro de cambios más allá de los enlaces.
- `CHANGELOG.md`: secciones por fecha con los commits de cada especificación, y en su línea 5 la afirmación de que `VERSION` no se incrementa.
- `docs/development/release-process.md`: la afirmación de que no se incrementa y la nota de que `CHANGELOG.md` aún no existe.
- `specs/qa-policy.md`: solo admite como administrativos de un commit de registro el estado, la casilla, `Commit`, `QA` y el índice.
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
| VI. Verificación independiente | La versión se asigna en el commit de convergencia, que la auditoría final revisa, y la comprueba la suite. |
| VII. Compatibilidad | Solo cambia el valor del campo `version`. La cabecera de las especificaciones no legadas gana dos campos. |
| VIII. Calidad y pruebas | Pruebas con casos válidos e inválidos de cada comprobación. |
| IX. Trazabilidad | Cada versión enlaza su especificación y sus commits. |
| X. Autonomía controlada | La regla es una decisión de proceso del responsable, registrada con fecha. No se modifica la constitución. |
| XI. Git y publicación | Sin etiquetas ni releases. Commits locales. Publicar requiere autorización expresa. |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `core/common.py` | `VERSION` pasa de `2.0.0` a `2.5.0`. |
| `tests/test_docs.py` | Comprobaciones de versión, cabecera, registro, saltos y documentación, con sus pruebas. |
| `tests/test_core.py` | Prueba que `/api/state` y `/api/ping` devuelven `VERSION`. |
| `specs/workflow.md`, `specs/definition-of-done.md`, `specs/templates/spec-template.md` | La regla con sus fases, el criterio 13 y los campos de la cabecera. |
| `specs/qa-policy.md` | Excepción limitada a los metadatos de versión y a la retirada de una sección por cancelación. |
| `docs/development/release-process.md`, `AGENTS.md`, `specs/roadmap.md`, `specs/index.md` | Describen la política, retiran la decisión pendiente y actualizan la nota de SPEC-004. |
| `docs/reference/configuration.md` | El valor de `VERSION`. |
| `docs/development/validation.md` | Una nota fechada sobre el recuento de criterios de la Definition of Done, sin reescribir el registro histórico. |
| `CHANGELOG.md` | Secciones por versión, de `2.5.0` a `2.0.0`, y la corrección de su línea 5. |
| Cabecera de las especificaciones 004 a 011 | `Incremento` y `Versión`. |

## Diseño propuesto

1. **Regla.** El incremento mínimo es `MINOR` para Funcionalidad y Arquitectura, y `PATCH` para el resto. Todo cambio incompatible exige `MAJOR`. Los aumentos sobre el mínimo se justifican en Compatibilidad y el revisor comprueba el motivo y, cuando corresponda, el contrato afectado. `MAJOR` pone a cero `MINOR` y `PATCH`, y `MINOR` pone a cero `PATCH`.
2. **Cabecera.** Tras `Relacionadas`, las líneas `- Incremento: X` y `- Versión: pendiente` o `- Versión: X.Y.Z`. Las legadas (001 a 003, sin `spec.md`) no las llevan. SPEC-004 sí, porque su carpeta tiene `spec.md`.
3. **Asignación.** El commit de primera convergencia aplica el incremento a `VERSION`, escribe `Versión: X.Y.Z`, añade la sección al registro con la especificación y sus commits y actualiza la tabla de `configuration.md`. La auditoría final comprueba ese diff. Una vez asignada, la versión se conserva en las siguientes transiciones, incluido el regreso a revisión de requisitos, y una nueva convergencia reutiliza la asignación.
4. **Registro.** Secciones `## X.Y.Z · AAAA-MM-DD` en orden descendente. Las posteriores a la migración llevan la fecha de primera convergencia y las retroactivas la fecha histórica de integración. Salvo la base `2.0.0`, cada sección exige una sola línea de incremento y otra de identificadores sin Markdown separados por coma y espacio. Los enlaces del cuerpo documentan el contenido con independencia de la lectura estructurada.
5. **Comprobaciones.** `tests/test_docs.py` valida el formato en la cabecera y en el registro, compara `VERSION` con la sección más reciente y con la configuración, y exige la coincidencia entre versión e incremento de la cabecera y de la sección. Aplica la regla de estados de FR-010, conserva la evidencia histórica de auditorías tras una vuelta a revisión de especificación y distingue ese caso de una auditoría prematura. Comprueba el mínimo por tipo y las líneas de justificación, el orden estricto de las secciones y el salto según el incremento declarado.
6. **Concurrencia y cancelación.** Si `main` avanzó, un commit propio documenta la correspondencia al reaplicar los incrementos de la rama sobre la versión actual. La cancelación retira la asignación y reaplica los incrementos de las secciones posteriores sobre el predecesor de la sección retirada. El mismo commit de cancelación sincroniza el registro, las cabeceras, la constante y la configuración. Las reaplicaciones conservan la fecha, la descripción y los informes.
7. **Retroactiva.** `2.1.0` (2026-12-13): SPEC-001 y la orden `custodia update`. `2.2.0` (2026-12-14): SPEC-002 y SPEC-003. `2.2.1` y `2.2.2` (2026-12-15): SPEC-005 y SPEC-006. `2.3.0`, `2.4.0` y `2.5.0` (2026-12-17): SPEC-009, SPEC-007 y SPEC-008, por el orden de sus auditorías finales. SPEC-011 asigna `2.5.1` en su convergencia.

## Flujo de datos

```mermaid
flowchart LR
    A[Commit de convergencia, IN_FINAL_REVIEW] --> C[Aplica la versión]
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

T001 escribe la regla y los formatos y se verifica leyendo los documentos y ejecutando la suite documental vigente. T002 aplica la asignación retroactiva y se verifica con la inspección de los datos migrados y las pruebas de la API. T003 añade las comprobaciones y sus casos sintéticos sobre los datos de T002. Tras verificar las tres tareas, la convergencia de SPEC-011 asigna `2.5.1`, cuyo diff comprueba la auditoría final.

## Estrategia de pruebas

- **Datos:** `./custodia test` con `CUSTODIA_ROOT` y `CUSTODIA_DATA` temporales sobre el repositorio real.
- **Comprobaciones:** pruebas en `tests/test_docs.py` con árboles sintéticos para los casos válidos e inválidos de AC-002 a AC-004, AC-008 a AC-011, AC-016 y AC-017.
- **API (AC-001, AC-015):** `tests/test_core.py` consulta `/api/state` y `/api/ping` en la misma instancia con datos sintéticos fijos, primero sustituyendo temporalmente `core.httpd.VERSION` por `2.0.0` y luego con el valor efectivo. Comprueba los dos valores y compara el resto de campos en ambas rutas. El diff textual de `core/` comprueba que el cambio se limita a la asignación.
- **Sin navegador:** no cambia `web/`.

## Seguridad

Sin superficie nueva. Las comprobaciones leen solo archivos versionados y no ejecutan código del repositorio analizado.

## Privacidad

Solo versiones, identificadores de especificación y commits públicos.

## Rendimiento

Una lectura más de `CHANGELOG.md` y de las cabeceras en la suite documental, despreciable.

## Concurrencia

No hay estado compartido. La asignación en ramas paralelas se resuelve al integrar (FR-013).

## Persistencia

Sin archivos de estado nuevos. La versión vive en el código y en los documentos versionados.

## Recuperación

Si una convergencia queda a medias (por ejemplo, `VERSION` actualizada y el registro no), `./custodia test` falla y nombra qué falta. Se corrige completando el commit de convergencia.

## Compatibilidad

Se conservan el formato del índice, de las revisiones y de las tareas. La cabecera de `spec.md` admite dos campos más, que solo exigen las no legadas.

## Migraciones

La asignación retroactiva de T002 es la migración: añade los campos a las cabeceras de SPEC-004 y SPEC-005 a SPEC-011 y reordena el registro.

## Rollback

Revertir los commits de las tareas restaura `VERSION` a `2.0.0` y la política anterior. Los datos de proyectos y la API no necesitan migración.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
| Una especificación olvida su incremento o lo calcula mal | `./custodia test` falla y nombra la especificación, el valor esperado y el encontrado. |
| Dos ramas toman la misma versión | FR-013 obliga a recalcular al integrar, y la suite detecta duplicados y saltos incoherentes. |
| El orden de verificación retroactivo es discutible | Se fija por el commit de la auditoría final y queda en el registro. Es un dato histórico, no una promesa. |
| Una versión alta por especificaciones de proceso sin efecto en el producto | `PATCH` para Proceso y Documentación. El responsable puede cambiar el criterio. |
| El campo `Versión: pendiente` queda en una especificación en convergencia o verificada | La suite lo rechaza. |
| La auditoría final no puede verificar la versión si se asigna después | Se asigna en el commit de convergencia, que forma parte de lo auditado. |
