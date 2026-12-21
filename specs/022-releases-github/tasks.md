# Tareas · SPEC-022

## Orden y paralelismo

T002 depende de T001 porque el flujo usa la herramienta. T003 depende de ambas para documentar las órdenes reales. T004 depende de las tres y necesita la autorización del responsable para enviar las etiquetas y publicar las releases. T004 publica desde el equipo del coordinador con la orden `publicar`, porque el flujo solo existe en `main` tras integrar la especificación. T005 corrige hallazgos menores de la auditoría final en la herramienta y sus pruebas.

## Implementación

### [x] T001 — Extraer las notas y proponer el commit de cada versión

- Estado: VERIFIED
- Requisitos: SPEC-022-FR-001, SPEC-022-FR-002, SPEC-022-NFR-001, SPEC-022-NFR-002
- Criterios asociados: SPEC-022-AC-001, SPEC-022-AC-002
- Dependencias: ninguna
- Archivos: `tests/release_notes.py`, `tests/test_release_notes.py`
- Implementación: órdenes `notas`, `versiones` y `comprobar` del plan, con el destino de los enlaces según exista la ruta en el commit y el aviso de etiqueta en otro commit, con la biblioteca estándar y el analizador de secciones del registro de `tests/test_docs.py` si se puede reutilizar.
- Aceptación: las pruebas cubren los casos de la estrategia de pruebas del plan. `versiones` sobre la historia real propone un commit para cada versión del registro, con la regla `citada` solo en 2.0.0, 2.1.0 y 2.2.0, y con el commit de verificación en las demás.
- Validación: `./custodia test` y `python3 tests/release_notes.py versiones`
- Evidencias: salida de las órdenes en el commit.
- Commit: 17b87abd6978
- QA: [revisión](reviews/T001-review.md)

### [x] T002 — Crear las releases desde GitHub Actions

- Estado: VERIFIED
- Requisitos: SPEC-022-FR-003, SPEC-022-FR-004
- Criterios asociados: SPEC-022-AC-003
- Dependencias: T001
- Archivos: `.github/workflows/release.yml`, `tests/release_notes.py`, `tests/test_release_workflow.py`
- Implementación: orden `publicar` de la herramienta y flujo del plan con disparo por etiqueta y manual sobre `main`, permisos de escritura de contenido, acciones fijadas y la etiqueta por `env`.
- Aceptación: `tests/test_release_workflow.py` cubre los casos de la estrategia de pruebas del plan y pasa en la suite.
- Validación: `./custodia test`
- Evidencias: diff y enlaces a las ejecuciones.
- Commit: 4efe8ac3e094
- QA: [revisión](reviews/T002-review.md)

### [x] T003 — Documentar la publicación de versiones

- Estado: VERIFIED
- Requisitos: SPEC-022-FR-005
- Criterios asociados: SPEC-022-AC-004
- Dependencias: T001, T002
- Archivos: `docs/development/release-process.md`, `docs/development/testing.md`, `CHANGELOG.md`
- Implementación: paso de etiquetar y publicar en la guía, con la petición de autorización que nombra etiqueta, commit y release; mención de la herramienta en la guía de pruebas; y una frase en la introducción del registro que remite a la página de releases.
- Aceptación: las órdenes documentadas coinciden con las de la herramienta y del flujo, y la suite documental pasa.
- Validación: `./custodia test`
- Evidencias: salida de la validación en el commit.
- Commit: 237b2fc5d67c
- QA: [revisión](reviews/T003-review.md)

### [x] T004 — Publicar las versiones existentes

- Estado: VERIFIED
- Requisitos: SPEC-022-FR-006, SPEC-022-NFR-001
- Criterios asociados: SPEC-022-AC-005
- Dependencias: T001, T002, T003
- Archivos: `docs/development/validation.md`
- Implementación: crear las etiquetas anotadas de la tabla de `versiones` para las versiones ya integradas en `origin/main`, pedir la autorización con la tabla y las publicaciones previstas, enviar las etiquetas y ejecutar `python3 tests/release_notes.py --ref origin/main publicar vX.Y.Z` para cada una desde el equipo del coordinador, con `gh` autenticado. Repetir una publicación para comprobar que edita sin duplicar. Registrar la tabla y las publicaciones.
- Aceptación: cada versión del registro tiene su etiqueta en el commit propuesto y su release con el título y las notas de su sección; la mayor está marcada como la más reciente; la repetición no crea otra release.
- Validación: `gh release list` y `git ls-remote --tags origin`
- Evidencias: tabla y enlaces en `validation.md` y en el commit.
- Commit: 80af2cc408a3
- QA: [revisión](reviews/T004-review.md)

### [x] T005 — Corregir los hallazgos menores de la auditoría final

- Estado: VERIFIED
- Requisitos: SPEC-022-FR-001, SPEC-022-FR-003
- Criterios asociados: SPEC-022-AC-001, SPEC-022-AC-003
- Dependencias: T001, T002
- Archivos: `tests/release_notes.py`, `tests/test_release_notes.py`, `tests/test_release_workflow.py`
- Implementación: validar las etiquetas solo con dígitos ASCII (R1-03) y tomar el cuerpo de cada sección del texto íntegro del registro, usando el texto sin bloques ni comentarios solo para localizar los encabezados (R1-04).
- Aceptación: `v٢.1.0` se rechaza; una sección con un bloque de código lo conserva en sus notas; las notas de las versiones actuales no cambian.
- Validación: `./custodia test` y `notas` de las 18 versiones igual que las releases publicadas.
- Evidencias: commit y salida de las pruebas.
- Commit: 13e4f9334fd0
- QA: [revisión](reviews/T005-review.md)
