# Tareas · SPEC-023

## Orden y paralelismo

Las tres tareas son independientes y tocan archivos distintos. Se hacen en orden para revisarlas por separado.

## Implementación

### [ ] T001 — Declarar la licencia MIT

- Estado: PENDING
- Requisitos: SPEC-023-FR-001, SPEC-023-NFR-001
- Criterios asociados: SPEC-023-AC-001
- Dependencias: ninguna
- Archivos: `LICENSE`, `README.md`, `README.en.md`, `CONTRIBUTING.md`
- Implementación: punto 1 del diseño.
- Aceptación: `LICENSE` contiene el texto MIT estándar con el año y el titular; los README la mencionan igual en los dos idiomas; `CONTRIBUTING.md` no remite a una decisión pendiente. La detección de GitHub se comprueba tras publicar `main`.
- Validación: `./custodia test`
- Evidencias: diff y salida de la suite en el commit.
- Commit: pendiente
- QA: pendiente

### [ ] T002 — Abrir los canales privados de seguridad y conducta

- Estado: PENDING
- Requisitos: SPEC-023-FR-002, SPEC-023-FR-003, SPEC-023-NFR-001
- Criterios asociados: SPEC-023-AC-002, SPEC-023-AC-003
- Dependencias: ninguna
- Archivos: `SECURITY.md`, `CODE_OF_CONDUCT.md`
- Implementación: puntos 2 y 3 del diseño. La activación del aviso privado se hace con `gh api` y su resultado se cita en el commit.
- Aceptación: la API devuelve el aviso activado; `SECURITY.md` explica el aviso y las versiones con soporte; `CODE_OF_CONDUCT.md` describe el procedimiento privado y el caso del responsable implicado; ninguno remite a decisiones pendientes ni contiene datos personales.
- Validación: `./custodia test` y `gh api repos/Zanwel/custodia/private-vulnerability-reporting`
- Evidencias: respuesta de la API y salida de la suite en el commit.
- Commit: pendiente
- QA: pendiente

### [ ] T003 — Excluir CLAUDE.local.md y cerrar las decisiones del roadmap

- Estado: PENDING
- Requisitos: SPEC-023-FR-004, SPEC-023-FR-005, SPEC-023-FR-006, SPEC-023-NFR-001
- Criterios asociados: SPEC-023-AC-004, SPEC-023-AC-005
- Dependencias: ninguna
- Archivos: `.gitignore`, `docs/development/claude-code.md`, `specs/roadmap.md`
- Implementación: puntos 4 y 5 del diseño.
- Aceptación: `git check-ignore` ignora `CLAUDE.local.md` en la raíz y en una subcarpeta; `.gitignore` conserva las exclusiones de perfiles; el roadmap no tiene decisiones pendientes; ningún documento vigente remite a ellas.
- Validación: `./custodia test`, `git check-ignore` y `grep -rn "decisión pendiente"` fuera de `borradores/` y de `specs/0*`
- Evidencias: salida de las comprobaciones en el commit.
- Commit: pendiente
- QA: pendiente
