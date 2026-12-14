# Plan · SPEC-NNN

<!--
Cada apartado se completa o se marca como «No aplica» con su motivo.
El plan debe permitir implementar sin rediseñar. Elimina este comentario.
-->

## Resumen técnico

Enfoque en pocas frases.

## Contexto arquitectónico

Módulos y flujos actuales implicados, con referencias al código.

## Comprobación de la constitución

| Principio | Cumplimiento |
| --- | --- |
| I. Desarrollo dirigido por especificaciones | |
| II. Simplicidad arquitectónica | |
| III. Seguridad y privacidad | |
| IV. Aislamiento de proyectos | |
| V. Resiliencia e integridad | |
| VI. Verificación independiente | |
| VII. Compatibilidad | |
| VIII. Calidad y pruebas | |
| IX. Trazabilidad | |
| X. Autonomía controlada | |
| XI. Git y publicación | |

## Componentes afectados

| Componente | Cambio |
| --- | --- |
| `core/modulo.py` | Descripción |

## Diseño propuesto

Diseño con el detalle necesario para implementarlo. Si una decisión es transversal, crea un ADR en `docs/adr/` y enlázalo.

## Flujo de datos

Secuencia de datos y llamadas. Usa un diagrama Mermaid si aporta claridad.

## Interfaces y contratos

Cambios de CLI, API, configuración, eventos o formatos. Los contratos ejecutables van en `contracts/`.

## Archivos relevantes

- `ruta/archivo`: motivo.

## Dependencias

Dependencias externas y especificaciones previas. Cualquier dependencia nueva requiere justificación.

## Alternativas consideradas

| Alternativa | Motivo para descartarla |
| --- | --- |

## Estrategia de implementación

Orden de las tareas, puntos de extensión que se reutilizan y paralelismo posible.

## Estrategia de pruebas

Pruebas unitarias, de regresión e integración, comprobaciones manuales y en navegador si cambia `web/`.

## Seguridad

Superficie afectada, validación de origen, objeto y destino, y escapado del contenido.

## Privacidad

Datos que se leen, guardan o muestran.

## Rendimiento

Coste esperado y cómo se mide.

## Concurrencia

Bloqueos, turnos de inferencia y acceso simultáneo.

## Persistencia

Archivos de estado, escritura atómica y formato.

## Recuperación

Comportamiento ante reinicios, operaciones incompletas, reintentos e idempotencia.

## Compatibilidad

Contratos que se conservan o cambian.

## Migraciones

Datos o configuración que deben migrarse.

## Rollback

Cómo deshacer el cambio sin perder datos.

## Riesgos

| Riesgo | Mitigación |
| --- | --- |
