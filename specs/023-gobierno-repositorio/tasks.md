# Tareas · SPEC-023

## Orden y paralelismo

Las cuatro tareas son independientes y tocan archivos distintos. Se hacen en orden para revisarlas por separado. Si la API rechaza la activación de T002, T003 y T004 siguen adelante.

## Implementación

### [x] T001 — Declarar la licencia MIT

- Estado: VERIFIED
- Requisitos: SPEC-023-FR-001, SPEC-023-NFR-001
- Criterios asociados: SPEC-023-AC-001
- Dependencias: ninguna
- Archivos: `LICENSE`, `README.md`, `README.en.md`, `CONTRIBUTING.md`
- Implementación: punto 1 del diseño.
- Aceptación: `LICENSE` contiene el texto MIT estándar con el año y el titular; los README la mencionan igual en los dos idiomas; `CONTRIBUTING.md` no remite a una decisión pendiente. La detección de GitHub se comprueba tras publicar `main`.
- Validación: `./custodia test`
- Evidencias: diff y salida de la suite en el commit.
- Commit: f8c7be22df2c
- QA: [revisión](reviews/T001-review.md)

### [x] T002 — Activar el aviso privado de vulnerabilidades

- Estado: VERIFIED
- Requisitos: SPEC-023-FR-002, SPEC-023-NFR-001
- Criterios asociados: SPEC-023-AC-002
- Dependencias: ninguna
- Archivos: `SECURITY.md`
- Implementación: punto 2 del diseño. La activación se hace con `gh api` y su resultado se cita en el commit.
- Aceptación: la API devuelve `{"enabled":true}`; `SECURITY.md` explica el aviso y las versiones con soporte, sin remitir a decisiones pendientes ni contener datos personales.
- Validación: `./custodia test` y `gh api repos/Zanwel/custodia/private-vulnerability-reporting`
- Evidencias: respuesta de la API y salida de la suite en el commit.
- Commit: 2ba0dbbf9917
- QA: [revisión](reviews/T002-review.md)

### [x] T003 — Definir el procedimiento privado de conducta

- Estado: VERIFIED
- Requisitos: SPEC-023-FR-003, SPEC-023-NFR-001
- Criterios asociados: SPEC-023-AC-003
- Dependencias: ninguna
- Archivos: `CODE_OF_CONDUCT.md`
- Implementación: punto 3 del diseño.
- Aceptación: el apartado de aplicación describe el issue sin detalles, el repositorio privado temporal, su eliminación, los límites y el caso del responsable implicado, sin datos personales ni remisiones a decisiones pendientes.
- Validación: `./custodia test`
- Evidencias: diff y salida de la suite en el commit.
- Commit: 35b4c19b0552
- QA: [revisión](reviews/T003-review.md)

### [x] T004 — Excluir CLAUDE.local.md y cerrar las decisiones del roadmap

- Estado: VERIFIED
- Requisitos: SPEC-023-FR-004, SPEC-023-FR-005, SPEC-023-FR-006, SPEC-023-NFR-001
- Criterios asociados: SPEC-023-AC-004, SPEC-023-AC-005
- Dependencias: ninguna
- Archivos: `.gitignore`, `docs/development/claude-code.md`, `docs/development/codex.md`, `docs/development/opencode.md`, `specs/README.md`, `specs/roadmap.md`
- Implementación: puntos 4 y 5 del diseño.
- Aceptación: `git check-ignore` ignora `CLAUDE.local.md` en la raíz y en una subcarpeta; `.gitignore` conserva las exclusiones de perfiles; el roadmap no tiene decisiones pendientes y registra la de los perfiles; la búsqueda de SPEC-023-AC-005 no da resultados.
- Validación: `./custodia test`, `git check-ignore` y la búsqueda de SPEC-023-AC-005
- Evidencias: salida de las comprobaciones en el commit.
- Commit: eecdf5bf6b1d
- QA: [revisión](reviews/T004-review.md)
