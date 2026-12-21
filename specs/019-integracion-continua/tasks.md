# Tareas · SPEC-019

## Orden y paralelismo

T002 depende de T001 porque comparte el archivo del flujo. T003 depende de ambas para documentar el flujo real. La validación en GitHub de T001 y T002 necesita un push autorizado.

### [ ] T001 — Ejecutar la suite en GitHub Actions

- Estado: BLOCKED
- Bloqueo: la validación exige enviar a GitHub una rama de prueba y abrir con ella una propuesta de cambio contra `main`. Falta la autorización expresa del responsable para ese push y esa propuesta, según la regla XI de la constitución. El flujo está escrito y la suite pasa en local sin configuración global de Git.
- Requisitos: SPEC-019-FR-001, SPEC-019-FR-002, SPEC-019-FR-003, SPEC-019-FR-004, SPEC-019-NFR-001
- Criterios asociados: SPEC-019-AC-001, SPEC-019-AC-002, SPEC-019-AC-003
- Dependencias: ninguna
- Archivos: `.github/workflows/suite.yml`
- Implementación: trabajo `suite` del plan con disparadores, permisos, acciones fijadas, Bubblewrap, OpenCode verificado, suite con datos temporales y comprobación del panel.
- Aceptación: en una propuesta de prueba contra `main`, el flujo pasa con Python 3.11 y 3.14, sin omitir `test_evidence`, y muestra las versiones de las herramientas. Los commits con una prueba que falla a propósito y sin OpenCode hacen fallar el trabajo.
- Validación: `./custodia test` en local y ejecuciones en GitHub en una propuesta de prueba, tras autorizar el push y la propuesta
- Evidencias: enlaces a las ejecuciones y resultado en el commit.
- Commit: pendiente
- QA: pendiente

### [ ] T002 — Ejecutar el recorrido de navegador en GitHub Actions

- Estado: BLOCKED
- Bloqueo: la validación exige enviar a GitHub una rama de prueba y abrir con ella una propuesta de cambio contra `main`. Falta la autorización expresa del responsable para ese push y esa propuesta, según la regla XI de la constitución. El flujo está escrito y la suite pasa en local sin configuración global de Git.
- Requisitos: SPEC-019-FR-005, SPEC-019-NFR-002
- Criterios asociados: SPEC-019-AC-004
- Dependencias: T001
- Archivos: `.github/workflows/suite.yml`, `.github/ci/package.json`, `.github/ci/package-lock.json`
- Implementación: trabajo `browser` con Playwright instalado con `npm ci` desde el archivo de bloqueo, Chromium de esa versión y el recorrido de `tests/panel_reasoning.py`.
- Aceptación: el recorrido pasa en ambos idiomas y anchos, y el flujo completo dura menos de 15 minutos.
- Validación: ejecución en GitHub en la propuesta de prueba
- Evidencias: enlace a la ejecución y duración en el commit.
- Commit: pendiente
- QA: pendiente

### [ ] T003 — Documentar la integración continua

- Estado: PENDING
- Requisitos: SPEC-019-FR-006
- Criterios asociados: SPEC-019-AC-005
- Dependencias: T001, T002
- Archivos: `docs/development/testing.md`, `docs/development/release-process.md`, `docs/development/validation.md`, `specs/roadmap.md`
- Implementación: qué comprueba el flujo, qué omite, cómo reproducir un fallo en local con las mismas órdenes y la consulta del resultado antes de publicar. El roadmap retira la propuesta.
- Aceptación: las órdenes documentadas coinciden con las del flujo y la suite documental pasa.
- Validación: `./custodia test`
- Evidencias: salida de la validación en el commit.
- Commit: pendiente
- QA: pendiente
