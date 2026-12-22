# Revisión · SPEC-030

## Ronda 1 · 2026-12-22

- Especificación: SPEC-030
- Alcance: artefactos de la fase 7: `spec.md`, `plan.md`, `tasks.md`, `analysis.md` y `checklists/requirements.md`
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code con contexto nuevo
- Modelo: Claude Opus 5.6
- Documentos evaluados: los cinco artefactos de `specs/030-versiones-agrupadas/`, `AGENTS.md`, `specs/constitution.md`, `specs/workflow.md`, `specs/qa-policy.md`, `specs/definition-of-ready.md`, `specs/definition-of-done.md`, `specs/roadmap.md`, `specs/index.md`, `specs/011-versionado/spec.md`, `docs/development/release-process.md`, `docs/development/testing.md`, `CHANGELOG.md`, `tests/test_docs.py`, `tests/release_notes.py`, `tests/vigencia.py`, `borradores/AGENTS.md` y los `AGENTS.md` de `specs/001` a `specs/004`
- Commit revisado: 1d82653d4d15

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es el commit revisado y el árbol está limpio |
| `./custodia test` | 719 pruebas, OK |
| `python3 tests/vigencia.py` | Código 0, sin candidatos |
| `git ls-files borradores '*AGENTS*'` | Confirma los cinco archivos anidados del contexto |
| Lectura de `borradores/AGENTS.md:10` y de `specs/001-razonamiento-adaptativo/AGENTS.md` | Confirma los problemas 2 y 3. `git show --stat 0b260ad` solo toca SPEC-002, SPEC-003 y SPEC-004 |
| `git show origin/main:CHANGELOG.md` y `python3 tests/release_notes.py --ref origin/main versiones` | `3.0.0`, `3.1.0` y `3.2.0` están publicadas y etiquetadas, todas con fecha 2026-12-22. Confirma el problema 1 |
| `check_release_specs` actual con secciones sintéticas | Rechaza una sección `MINOR` con especificaciones `MINOR` y `PATCH`, como afirma el problema 1 |
| Ensayo del punto 7 en un clon temporal | Los casos de AC-003 y AC-004 dan el resultado esperado, incluida la legada sin cabecera. El diseño es viable |
| Ensayo de los puntos 1, 5, 8 y 9 en el mismo clon | `git diff -M --summary` muestra el renombrado al 100 %. `tests.test_docs` y `tests.test_release_notes` pasan (68 pruebas) y los enlaces de los textos propuestos resuelven |
| Contraste de `propose` y `verified_commit` (`tests/release_notes.py`) | Admite varias especificaciones por sección, y elevar el número no impide encontrar los commits de verificación |
| Contraste de la regla propuesta con el resto de `specs/workflow.md` | Dos contradicciones: R1-01 y R1-02 |
| Trazabilidad | 10 requisitos con criterio y tarea, 9 criterios con tarea. Coincide con `analysis.md` |
| Constitución | Sin incumplimientos. La relajación de SPEC-011-FR-017 está declarada y justificada, como pide VIII.4 |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R1-01 | MEDIUM | `plan.md:123`, `plan.md:55`, `specs/workflow.md:160` | SPEC-030-FR-001, objetivo O1 | La integración de ramas queda sin adaptar. El plan mantiene el recálculo existente: si `main` avanzó, la rama reaplica sus incrementos sobre la versión de `main`. Con dos ramas convergidas y `main` local sin publicar, eso da dos versiones sin publicar, lo contrario de O1 y de la regla nueva. Tampoco se define el caso inverso: la rama incorporó una especificación a una sección con otra, y esa sección se publica desde `main` antes de integrar. La rama quedaría con una especificación añadida a una versión publicada, que FR-001 prohíbe, y el recálculo actual no dice cómo separarla. `analysis.md` y los casos límite no lo recogen | Definir en `spec.md` y en el texto del plan qué se hace al integrar: si la última versión de `main` no está publicada, las especificaciones de la rama se incorporan a su sección. Si está publicada, las que no figuren en ella pasan a una versión nueva. Añadirlo a los casos límite, a un criterio y al apartado Concurrencia |
| R1-02 | MEDIUM | `spec.md:64`, `plan.md:45`, `specs/workflow.md:9` | SPEC-030-FR-004 | El flujo ordena «Divide los cambios grandes en especificaciones independientes y declara sus dependencias». El texto nuevo prefiere una sola especificación «si cubre toda la petición», condición que casi cualquier petición puede cumplir. Las dos reglas normativas quedan enfrentadas y ningún artefacto lo advierte. Además, la recomendación se coloca en Versionado, lejos de donde se decide cuántas especificaciones crear | Precisar cuándo se aplica cada regla, por ejemplo una especificación para cambios pequeños o relacionados y varias para cambios grandes o independientes, y enlazar o ajustar la frase de «Cuándo se necesita una especificación» |
| R1-03 | LOW | `plan.md:55` | SPEC-030-FR-002, SPEC-030-FR-003 | El plan cambia el párrafo de la reapertura, pero ningún requisito ni criterio cubre ese caso. FR-002 solo exige recalcular si eleva el incremento una incorporación | Añadir la reapertura a FR-002 o FR-003 y al criterio correspondiente |
| R1-04 | LOW | `plan.md:50`, `specs/workflow.md:152` | SPEC-030-FR-002 | No se dice qué fecha lleva una sección compartida cuando otra especificación se incorpora otro día. El flujo habla de la «fecha de primera convergencia», que pasa a ser ambigua | Indicar que se conserva la fecha de la primera especificación, o la que se decida |
| R1-05 | LOW | `plan.md:56`, `tests/vigencia.py:27-31` | SPEC-030-FR-006 | La política contará como administrativas las líneas `Incremento` y `Especificaciones` de la sección, pero `vigencia.py` solo descarta el encabezado de `CHANGELOG.md`. Mostrará como candidatos ajustes que la política ya no considera invalidantes en las tareas que citen ese archivo. El coordinador puede descartarlos a mano | Registrarlo como limitación aceptada en `analysis.md` o incluir el ajuste en el alcance |
| R1-06 | LOW | `plan.md:63` | SPEC-030-FR-005 | El punto 7 no dice qué hacer si el incremento de la propia sección falta o no es válido. `parse_changelog` lo entrega como `None`, y compararlo por orden sin tratarlo lanzaría una excepción en lugar de informar «sección ausente» como ahora | Indicar que se conserva el mensaje actual en ese caso y cubrirlo con una prueba |
| R1-07 | LOW | `spec.md:8` | SPEC-030-FR-009 | `Relacionadas` omite SPEC-017, a la que remite FR-009 | Añadirla |

R1-01 y R1-02 no incumplen por sí solos un requisito MUST, pero se piden antes de aprobar: el producto de esta especificación es el texto de la regla, el plan lo fija literalmente y corregirlo después de la aprobación exigiría otra revisión. Los hallazgos LOW no condicionan la aprobación.

### Limitaciones

- Las autorizaciones del responsable que citan las aclaraciones proceden de conversaciones no versionadas y no se pudieron contrastar. No bloquea: ningún cambio pertenece a los casos que la constitución reserva al responsable.
- La carga de `AGENTS.md` anidados por cada herramienta no se probó. La suposición de `spec.md` es razonable y el cambio de nombre es reversible.
- El ensayo en el clon usó una implementación propia del revisor. Demuestra la viabilidad del diseño, no la corrección de la implementación futura.

- Veredicto: CHANGES_REQUESTED

## Ronda 2 · 2026-12-22

- Especificación: SPEC-030
- Alcance: artefactos de la fase 7: `spec.md`, `plan.md`, `tasks.md`, `analysis.md` y `checklists/requirements.md`
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code, el mismo de la ronda 1
- Modelo: Claude Opus 5.6
- Documentos evaluados: los cinco artefactos de `specs/030-versiones-agrupadas/` y su diff desde `1d82653d4d15`, `specs/workflow.md`, `specs/qa-policy.md`, `docs/development/release-process.md`, `tests/release_notes.py`, `tests/test_docs.py` y `tests/vigencia.py`
- Commit revisado: 1879d05fddac

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es el commit revisado y el árbol está limpio |
| `git diff --stat 1d82653 HEAD` | Solo cambian los cinco artefactos y el informe |
| `./custodia test` | 719 pruebas, OK |
| `python3 tests/vigencia.py` | Código 0. La revisión de SPEC-030 figura sin aprobación vigente, como corresponde |
| Trazabilidad | 12 requisitos con criterio y tarea, 11 criterios con tarea. Coincide con `analysis.md` |
| Ensayo de FR-010 en un repositorio temporal: una especificación verificada en `main`, otra verificada en una rama, fusión y recálculo a una sola sección sin publicar | `python3 tests/release_notes.py --ref main versiones` responde «2.0.1: los commits de verificación no forman una cadena» y no propone commit para esa versión |
| El mismo historial con una sección por especificación, como en la regla actual | Propone un commit para cada versión |
| Contraste de FR-006 y FR-010 con los estados de `specs/workflow.md` y la invalidación de `specs/qa-policy.md` | Falta el caso de la especificación ya verificada: R2-02 |

### Estado de los hallazgos anteriores

| Id | Estado |
| --- | --- |
| R1-01 | Corregido en el texto: FR-010, AC-010, los casos límite y el párrafo de integración cubren los dos casos. La solución abre R2-01 y R2-02 |
| R1-02 | Corregido: FR-004, AC-001 y el apartado nuevo distinguen los cambios pequeños de los grandes y enlazan la regla existente |
| R1-03 | Corregido: FR-011 y AC-011 |
| R1-04 | Corregido: FR-002, AC-001 y el texto del plan fijan la fecha |
| R1-05 | Aceptado como deuda: AN-03 y los riesgos del plan. Es suficiente, porque la orden solo propone candidatos y decide el coordinador |
| R1-06 | Corregido: FR-005, AC-004 y el punto 7 |
| R1-07 | Corregido |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R2-01 | HIGH | `spec.md:70`, `spec.md:45`, `plan.md:58`, `plan.md:89`, `tests/release_notes.py:84-128` | SPEC-030-FR-010, objetivo O1 | Reunir en una sección una especificación verificada en `main` y otra verificada en una rama impide publicar su release. `release_notes.py` exige que un commit de verificación descienda de todos los demás. Tras una fusión son hermanos, y el flujo prohíbe el rebase de commits revisados. La guía de publicación manda resolver ese error antes de seguir, y no da ningún medio. Con la regla actual no ocurre, porque cada especificación tiene su sección. `spec.md` y `plan.md` dejan la herramienta fuera de alcance porque «ya admite varias especificaciones», lo que solo es cierto si sus commits forman una cadena | Elegir una solución y recogerla en requisitos, criterios y pruebas. Por ejemplo, incluir `tests/release_notes.py` en el alcance para que proponga el primer commit que contiene todas las verificaciones, o exigir que la rama integre `main` antes de su auditoría final y dar versión propia a las que ya estén verificadas |
| R2-02 | MEDIUM | `spec.md:66`, `spec.md:70`, `plan.md:60` | SPEC-030-FR-006, SPEC-030-FR-010 | Lo habitual es integrar una rama con sus especificaciones ya en `VERIFIED`. FR-010 las incorpora entonces a otra sección, y FR-006 dice que la incorporación forma parte de la auditoría final de la que se incorpora, que ya está cerrada. FR-006 solo declara administrativos los ajustes en las demás. El flujo no permite volver de `VERIFIED` a la auditoría, así que no queda definido si esa aprobación sigue vigente ni quién revisa el cambio | Decir en FR-006 y en el punto 4 del plan que la reunión de secciones al integrar es un ajuste administrativo para las especificaciones ya auditadas, incluidos el traslado literal de su texto y las líneas `Incremento` y `Especificaciones`, y que solo la primera convergencia forma parte de la auditoría. Ampliar AC-005 |

### Limitaciones

- El ensayo usó un repositorio sintético mínimo. El historial real tiene 8 fusiones (`git log --merges`), y las cinco últimas integran `main` u otra especificación en una rama. Si esa integración ocurre antes de la verificación, los commits forman una cadena y R2-01 no se da. El fallo afecta a las ramas que se integran ya verificadas.
- Siguen vigentes las limitaciones de la ronda 1 sobre las autorizaciones citadas y la carga de `AGENTS.md` por cada herramienta. No bloquean.

- Veredicto: CHANGES_REQUESTED

## Ronda 3 · 2026-12-22

- Especificación: SPEC-030
- Alcance: artefactos de la fase 7: `spec.md`, `plan.md`, `tasks.md`, `analysis.md` y `checklists/requirements.md`
- Fecha: 2026-12-22
- Revisor: subagente de Claude Code, el mismo de las rondas anteriores
- Modelo: Claude Opus 5.6
- Documentos evaluados: los cinco artefactos de `specs/030-versiones-agrupadas/` y su diff desde `1879d05fddac`, `specs/workflow.md`, `specs/qa-policy.md`, `tests/release_notes.py` y `tests/test_docs.py`
- Commit revisado: d73bfaea5a22

### Comprobaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| `git rev-parse HEAD` y `git status --short` | HEAD es el commit revisado y el árbol está limpio |
| `git diff --stat 1879d05 HEAD` | Solo cambian `analysis.md`, `plan.md`, `spec.md` y el informe |
| `./custodia test` | 719 pruebas, OK |
| `python3 tests/vigencia.py` | La revisión de SPEC-030 figura sin aprobación vigente, como corresponde antes de esta ronda |
| Ensayo en un repositorio temporal: una especificación pendiente integra `main` antes de verificarse y comparte su sección | `tests/release_notes.py versiones` propone un commit para la versión compartida |
| Ensayo en el mismo repositorio: otra especificación ya verificada en una rama paralela recibe versión propia al integrarse | Propone un commit para cada versión |
| `check_release_specs` con una especificación repetida en dos secciones | Lo detecta: «figura en dos versiones» |
| Trazabilidad | 12 requisitos con criterio y tarea, 11 criterios con tarea. Coincide con `analysis.md` |
| [Definition of Ready](../../definition-of-ready.md) | Criterios 1 a 11 cumplidos. El 12 depende del registro de esta ronda. El 13 consta en las aclaraciones |

### Estado de los hallazgos anteriores

| Id | Estado |
| --- | --- |
| R1-01 | Corregido: FR-010 separa las especificaciones pendientes de las verificadas y cubre la sección publicada en parte |
| R1-02, R1-03, R1-04, R1-06 y R1-07 | Siguen corregidos |
| R1-05 | Sigue aceptado como deuda, con la justificación de AN-03 |
| R2-01 | Corregido: FR-010, AC-010 y el párrafo de integración evitan reunir verificaciones paralelas. O1 se acota en consecuencia y el motivo consta en las aclaraciones. Los ensayos confirman que las dos vías permiten publicar |
| R2-02 | Corregido: FR-006, AC-005 y el punto 4 del plan declaran administrativos los ajustes de la integración, también en una especificación `VERIFIED`, y limitan la auditoría a la incorporación de FR-001 |

### Hallazgos

| Id | Severidad | Ubicación | Requisito | Hallazgo | Acción correctiva |
| --- | --- | --- | --- | --- | --- |
| R3-01 | LOW | `plan.md:61-62` | SPEC-030-FR-010 | La separación de una sección solo se explica si parte de ella «ya está publicada». Dos ramas pueden partir de un `main` con una sección sin publicar, incorporarse a ella y verificarse en paralelo. Al integrar la segunda, su sección repite una especificación que ya figura en la de `main` sin estar publicada. Se deduce que la segunda recibe versión propia sin arrastrar la repetida, pero no se dice | Aceptable como deuda: FR-010 ya exige versión propia para la verificada, y la suite rechaza una especificación en dos versiones. Si se vuelve a editar el texto, conviene decir «ya figura en `main`» en lugar de «ya está publicada» |

### Limitaciones

- Los ensayos usaron repositorios sintéticos mínimos, no el historial real.
- Siguen vigentes las limitaciones de la ronda 1 sobre las autorizaciones citadas y la carga de `AGENTS.md` por cada herramienta. No bloquean.

- Veredicto: APPROVED
