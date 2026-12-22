# Revisión · SPEC-030

## Ronda 1 · 2026-12-22

- Especificación: SPEC-030
- Alcance: la especificación completa, tareas T001 y T002 y versión 3.2.1; diff `f2ced9bc2b16..e14019cb6822`
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: `AGENTS.md`, constitución, flujo de trabajo, política de QA, Definition of Done, `spec.md`, `plan.md`, `tasks.md`, `analysis.md`, `checklists/requirements.md`, las tres revisiones anteriores, `CHANGELOG.md`, `docs/development/release-process.md`, `docs/reference/configuration.md`, `core/common.py`, `tests/test_docs.py`, `tests/release_notes.py`, `borradores/` y `specs/001-razonamiento-adaptativo/AGENTS.md`
- Commit revisado: e14019cb6822c11cdf2b6d1dab3939a40ca24c24

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es el commit revisado y el árbol está limpio |
| `./custodia test` | 721 pruebas, OK |
| `python3 tests/vigencia.py` | Código 0: T001, T002 y la revisión de especificación, vigentes |
| Lectura de Versionado en `specs/workflow.md` | Cumple AC-001, AC-002, AC-010 y AC-011: cuándo se comparte y cuándo está publicada una versión, incremento, sincronización, fecha, cancelación, integración y reapertura, con los ejemplos pedidos. Los números de los ejemplos son correctos |
| Lectura de Invalidación en `specs/qa-policy.md` | Enumera los ajustes por incorporación, cancelación e integración y asigna la incorporación a la auditoría de la que se incorpora (AC-005) |
| Lectura de `AGENTS.md` y de Versión en la guía de publicación | Resumen la regla y enlazan Versionado y Versiones compartidas (AC-006) |
| `check_versions` sobre el registro real en un clon temporal, con SPEC-030 (`PATCH`) incorporada a `3.2.0` (`MINOR`) | Sin problemas (AC-003) |
| La misma sección declarada `PATCH`, con un incremento no válido y sin la línea; y una sección `MINOR` cuya única especificación es `PATCH` | Todas fallan, nombran la sección y los valores y no lanzan excepciones (AC-004) |
| Siete mutaciones de `check_release_specs`: igualdad anterior, sin límite superior, límite estricto, sin límite inferior, mínimo en lugar de máximo, ignorar las legadas y no proteger la cabecera ausente | Todas hacen fallar `tests.test_docs`. La de las legadas confirma el caso de AC-004 con una especificación sin cabecera |
| Ensayo de FR-010 en un repositorio sintético con `tests/release_notes.py versiones` | Una especificación pendiente que integra `main` y comparte su sección obtiene commit propuesto, también si eleva el incremento. Una verificada en una rama paralela, con versión propia, también. Reunir las dos verificaciones paralelas falla porque no forman una cadena, como afirma el flujo |
| `git diff -M --summary 2c37c10^ 2c37c10`, `git ls-files borradores` y objetos de Git | Renombrado al 100 %, mismo objeto antes y después, y `borradores/AGENTS.md` ya no figura (AC-007, FR-008) |
| Enlaces de `borradores/` y de `specs/001-razonamiento-adaptativo/AGENTS.md` | Todos resuelven. El de `borradores/CONTRIBUTING.md` apunta al `AGENTS.md` de la raíz |
| Lectura de `specs/001-razonamiento-adaptativo/AGENTS.md`, contrastada con el índice y el roadmap | Presenta SPEC-001 como implementada y `LEGACY` y remite a SPEC-017 y a la fila del roadmap sobre la medición pendiente (AC-008) |
| `git show --stat e5f3394 2c37c10` | Sin cambios en `core/`, `web/` ni `custodia` (AC-009). `core/common.py` solo cambia en `e14019c`, el ajuste de versión que NFR-001 excluye |
| Versión 3.2.1 | `git ls-remote` sitúa `main` del remoto en `f2ced9b`, que contiene `3.2.0`: abrir una versión nueva es correcto. `PATCH` es el mínimo de Proceso. Coinciden la cabecera, la sección, `VERSION` y Configuración. Los commits que cita la sección existen y su texto describe el cambio |
| Invariantes | Las secciones publicadas del registro son idénticas a las de `f2ced9b`. No cambian la constitución ni `CLAUDE.md` |
| `tests.test_docs` en un clon limpio de `a20c246` | 58 pruebas, OK. El cuerpo de `e14019c` declara que ese commit se creó tras una ejecución con dos fallos. El contenido guardado es correcto |
| Privacidad del diff y de los mensajes de commit | Sin rutas personales, correos privados, credenciales ni identificadores de sesión. `git diff --check` limpio |
| Definition of Done | Criterios 1 a 8 y 10 a 13 cumplidos. El 9 lo acredita este informe. La especificación no tiene `quickstart.md` ni lista de seguridad |

Requisitos MUST: FR-001 a FR-003, FR-005 a FR-011 y NFR-001, satisfechos. FR-004 (SHOULD), también. No hay cambios fuera del alcance ni contratos afectados.

### Estado de los hallazgos anteriores

| Id | Estado |
| --- | --- |
| R3-01 de la revisión de especificación | Aceptado como deuda. FR-010 exige versión propia para la verificada y la suite rechaza una especificación en dos versiones |
| R1-01 de T001 | Aceptado como deuda. El texto que se retira es el de la especificación cancelada y no altera lo auditado de las demás |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | LOW | `docs/development/release-process.md:3` | Ninguno, ajeno al alcance | La guía empieza con «Custodia no genera paquetes ni etiquetas», pero su apartado Releases en GitHub manda crear una etiqueta por versión. Es anterior a esta especificación, que solo edita otro párrafo del archivo | No condiciona la aprobación. Corregir la frase con el procedimiento editorial |

### Limitaciones

- La cancelación y la reapertura de una sección compartida se revisaron por lectura. La integración se ensayó en un repositorio sintético, no en el historial real. No bloquea.
- La suite no comprueba si una versión está publicada, como recoge AN-02. En esta versión se contrastó a mano. No bloquea.
- No se probó qué archivos de instrucciones carga cada herramienta. Consta como suposición en `spec.md` y el cambio de nombre es reversible. No bloquea.
- Las autorizaciones del responsable que citan las aclaraciones proceden de conversaciones no versionadas y no se pudieron contrastar. No bloquea.
- `release_notes.py` aún no propone commit para `3.2.1`, porque SPEC-030 no está `VERIFIED`. Debe comprobarse antes de etiquetar, como indica la guía de publicación.

- Veredicto: APPROVED
