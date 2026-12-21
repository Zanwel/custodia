# Tareas · SPEC-019

## Orden y paralelismo

T002 depende de T001 porque comparte el archivo del flujo. T003 depende de ambas para documentar el flujo real. T004 no depende de ninguna, pero la aceptación de T001 en GitHub necesita que T004 esté en la propuesta de prueba. La validación en GitHub de T001 y T002 necesita un push autorizado.

### [x] T001 — Ejecutar la suite en GitHub Actions

- Estado: VERIFIED
- Requisitos: SPEC-019-FR-001, SPEC-019-FR-002, SPEC-019-FR-003, SPEC-019-FR-004, SPEC-019-NFR-001
- Criterios asociados: SPEC-019-AC-001, SPEC-019-AC-002, SPEC-019-AC-003
- Dependencias: ninguna
- Archivos: `.github/workflows/suite.yml`
- Implementación: trabajo `suite` del plan con disparadores, permisos, acciones fijadas, Bubblewrap, OpenCode verificado, suite con datos temporales y comprobación del panel.
- Aceptación: en una propuesta de prueba contra `main`, el flujo pasa con Python 3.11 y 3.14, sin omitir `test_evidence`, y muestra las versiones de las herramientas. Los commits con una prueba que falla a propósito y sin OpenCode hacen fallar el trabajo.
- Validación: `./custodia test` en local y ejecuciones en GitHub en una propuesta de prueba, tras autorizar el push y la propuesta
- Evidencias: enlaces a las ejecuciones y resultado en el commit.
- Commit: e505719e739d
- QA: [revisión](reviews/T001-review.md)

### [x] T002 — Ejecutar el recorrido de navegador en GitHub Actions

- Estado: VERIFIED
- Requisitos: SPEC-019-FR-005, SPEC-019-NFR-002
- Criterios asociados: SPEC-019-AC-004
- Dependencias: T001
- Archivos: `.github/workflows/suite.yml`, `.github/ci/package.json`, `.github/ci/package-lock.json`
- Implementación: trabajo `browser` con Playwright instalado con `npm ci` desde el archivo de bloqueo, Chromium de esa versión y el recorrido de `tests/panel_reasoning.py`.
- Aceptación: el recorrido pasa en ambos idiomas y anchos, y el flujo completo dura menos de 15 minutos.
- Validación: ejecución en GitHub en la propuesta de prueba
- Evidencias: enlace a la ejecución y duración en el commit.
- Commit: e505719e739d
- QA: [revisión](reviews/T002-review.md)

### [x] T003 — Documentar la integración continua

- Estado: VERIFIED
- Requisitos: SPEC-019-FR-006
- Criterios asociados: SPEC-019-AC-005
- Dependencias: T001, T002
- Archivos: `docs/development/testing.md`, `docs/development/release-process.md`, `docs/development/validation.md`, `specs/roadmap.md`
- Implementación: qué comprueba el flujo, qué omite, cómo reproducir un fallo en local con las mismas órdenes y la consulta del resultado antes de publicar. El roadmap retira la propuesta.
- Aceptación: las órdenes documentadas coinciden con las del flujo y la suite documental pasa.
- Validación: `./custodia test`
- Evidencias: salida de la validación en el commit.
- Commit: fb4370d2a348
- QA: [revisión](reviews/T003-review.md)

### [x] T004 — Hacer portable la prueba de estructuras inesperadas

- Estado: VERIFIED
- Requisitos: SPEC-019-FR-007, SPEC-019-NFR-001
- Criterios asociados: SPEC-019-AC-006
- Dependencias: ninguna
- Archivos: `tests/test_review_cost.py`
- Implementación: con el `motor.json` muy anidado, la prueba exige el código 1 y un mensaje de cierre que nombre `motor.json`, tanto si el análisis termina como si lanza `RecursionError`. Un caso nuevo sustituye `json.loads` por un doble que lanza `RecursionError` y exige «Falta el motor.json». El producto y los ensayos no cambian.
- Aceptación: la prueba pasa en local con Python 3.11 y 3.14 y en el ejecutor con ambas versiones. El caso con el doble falla si se elimina `RecursionError` de la captura de `tests/live_review.py`.
- Validación: `./custodia test` en local y la ejecución en la propuesta de prueba
- Evidencias: salida local, la comprobación de la mutación y el enlace a la ejecución en el commit.
- Commit: 4a1c48c7c9a9
- QA: [revisión](reviews/T004-review.md)

### [x] T005 — Atender los hallazgos de la auditoría final

- Estado: VERIFIED
- Requisitos: SPEC-019-FR-001, SPEC-019-FR-002
- Criterios asociados: SPEC-019-AC-001, SPEC-019-AC-003
- Dependencias: T001, T002
- Archivos: `.github/workflows/suite.yml`, `specs/019-integracion-continua/plan.md`
- Implementación: R1-01 (HIGH): las ejecuciones que no vienen de una propuesta de cambio usan un grupo de concurrencia propio con `github.run_id`, de modo que ningún envío a `main` ni ejecución manual cancela otra, ni en curso ni pendiente. Las propuestas siguen agrupadas por referencia y cancelan su ejecución anterior. El plan describe ese grupo. R1-03 (LOW): el ajuste de AppArmor solo se aplica si la clave existe en el ejecutor, y la comprobación de Bubblewrap sigue dando el mensaje claro si falla.
- Aceptación: el grupo de un envío a `main` es único por ejecución y el de una propuesta es estable por referencia, según la documentación de concurrencia de GitHub Actions. La primera ejecución en `main` tras publicar termina en verde.
- Validación: `./custodia test` y lectura del flujo; la ejecución en `main` se comprueba después de publicar, con autorización
- Evidencias: diff y enlace a la ejecución de `main` en el registro de validación.
- Commit: 5c846ea64490
- QA: [revisión](reviews/T005-review.md)

