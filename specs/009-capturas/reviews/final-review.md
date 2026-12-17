# Revisión · SPEC-009

## Ronda 1 · 2026-12-17

- Especificación: SPEC-009
- Alcance: auditoría final de T001, T002 y T003, de los seis requisitos obligatorios, de sus criterios de aceptación y de la Definition of Done.
- Fecha: 2026-12-17
- Revisor: subagente de Codex con contexto nuevo respecto del implementador, continuidad de las revisiones de tarea.
- Modelo: GPT-6
- Documentos evaluados: `AGENTS.md`, `specs/{constitution,workflow,index,qa-policy,definition-of-done}.md`, artefactos y revisiones de `specs/009-capturas/`, `docs/README.md`, `docs/architecture/{orchestration,sandbox-and-security}.md`, `docs/development/{setup,testing,validation}.md`, `docs/reference/agent-environment.md`, ambos README y `CHANGELOG.md`.
- Commit revisado: 4310f23e70a5

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| Estado, historial, diff completo y `git diff --check d495023..HEAD` | Se examinó el commit solicitado con árbol limpio y sin errores de formato. Los diffs y la ascendencia de los commits acreditan la vigencia de las aprobaciones. Las incorporaciones posteriores a T001 en `core/office.py` se limitan al diagnóstico después del checkpoint. T003 conservó las pruebas de T002, movió su punto de entrada directo al final y añadió el recorrido de adopción. Tras la última aprobación de T003 solo hubo cambios de registro y de estado. SPEC-006 sigue verificada. |
| `./custodia test` con raíz y datos temporales | 261 pruebas superadas. |
| FR-001 y AC-001, transporte en Bubblewrap con Xvfb temporal y servidor simulado en loopback | Tres procesos escribieron con el mismo nombre en el directorio privado y las ejecuciones separadas no heredaron la captura. La implementación fija la variable dentro del tmpfs de cada invocación aislada, fuera de `/work`. |
| FR-002 y AC-002, comprobación de encargos y recepción visual con OpenCode | El encargo y el recordatorio reservan el destino a diagnósticos y preservan los recursos y las referencias exigidos. La copia auxiliar corresponde a una revisión visual desechable con pantalla y visión. Se comprobó Xvfb activo con `xdpyinfo` y la recepción de los bytes exactos del PNG por el modelo simulado. La lectura directa externa siguió denegada. La copia auxiliar no llegó al original ni a gate y el índice original quedó intacto. Se contrastó la pauta de falta de evidencia con la prueba de lectura fallida de T001, sobre código que permanece idéntico. |
| FR-003 y AC-003, `ImageCheckpoints` en repositorios SHA-1 y SHA-256 | Cinco pruebas superadas. Un PNG añadido y un JPG actualizado de contenido idéntico sumaron dos rutas y un blob de 1024 bytes. Se comprobaron también el renombre, los sufijos en mayúsculas, el salto de línea, los borrados y los enlaces. |
| FR-004 y AC-004, flujo `execute` y `finish` y recorrido `CaptureHistory` | Solo los checkpoints ordinarios DEV y FIX con HEAD nuevo consultan Git. El historial conserva un diagnóstico por commit con imágenes y ningún aviso nuevo por el turno vacío. Se conservaron los umbrales de 128 MiB por checkpoint y 2 GiB de almacén y la deduplicación del aviso físico. |
| FR-005 y AC-005, comando de `quickstart.md` con `CUSTODIA_CAPTURE_HISTORY_DETAIL=1` | El caso reprodujo tres escrituras en Bubblewrap y un turno vacío por variante. La prueba imprimió las cuatro consultas de Git. Ambos repositorios versionaron el recurso. La variante temporal conservó una versión de la referencia y el control llegó a cuatro pese a la exclusión. Las consultas y los recuentos correspondieron a la guía de adopción y a la alternativa temporal fuera de Custodia. |
| NFR-001 y AC-006, diff de Git, pruebas de límites y comparación independiente del fallo con el control | El diagnóstico usa lecturas acotadas con 5 segundos, 2 MiB y 4096 registros. Descarta los destinos que no sean archivos regulares, inhabilita reemplazos y descargas diferidas y descarta stderr. Se verificaron cancelación y plazo sin salida. En DEV y FIX, se obtuvieron el mismo SHA y el mismo resultado del turno con medición normal, error y exceso. Los fallos produjeron el aviso fijo sin rutas ni mensajes de la consulta. |

### Definition of Done

| Criterios | Evidencia |
| --- | --- |
| 1, 3 y 10 | Los seis requisitos y los seis criterios de aceptación se contrastaron con el diff, la suite y las comprobaciones reproducidas en esta ronda. |
| 2, 5 y 11 | T001, T002 y T003 constan como `VERIFIED` con revisiones aprobadas y commits locales comprobados. T002 R1-01 y T003 R1-01 quedaron corregidos. El árbol estaba limpio al comenzar la auditoría. |
| 4, 6 y 7 | La suite completa y la lectura del diff cubren regresiones y los controles de la constitución y de la lista de riesgos. Los montajes, el perfil de permisos, la red, el panel, la reparación de recibos y los contratos estructurales se conservan. Se añade una variable en el entorno aislado y texto a los eventos Git existentes. |
| 8 y 12 | El comportamiento y sus límites se describen en la documentación afectada y en el registro de validación. Ambos README y el registro de versiones reflejan el cambio. |
| 9 | Veredicto de esta auditoría. |

### Hallazgos

Sin hallazgos.

### Limitaciones

Se usaron imágenes y repositorios sintéticos, Bubblewrap, Xvfb y un modelo simulado. No se ejecutó inferencia real ni se midió la adopción en proyectos gestionados. La validación no estima cuánto espacio físico recuperaría un proyecto y no modifica su historial.

- Veredicto: APPROVED
